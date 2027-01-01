"""Reopen two completed synthetic CLI jobs in separately approved order."""

from contextlib import closing
from dataclasses import FrozenInstanceError
from hashlib import sha256
import json
from pathlib import Path
import time

import pytest

from slaif_raggedized_helper import ingestion_store
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.enriched_retrieval import VerifiedOwnerEvidence
from slaif_raggedized_helper.jobs import AnnotationJournal
from slaif_raggedized_helper.private_document_batch_owner import PreparedDocumentBatchGroup
from slaif_raggedized_helper.private_online_serving_document_annotation import (
    ServingDocumentAnnotationApproval,
)
from slaif_raggedized_helper.private_online_serving_document_packet import (
    prepare_serving_document_packet,
)
from slaif_raggedized_helper.private_online_serving_job_batch_file import (
    read_approved_serving_job_batch,
)
from slaif_raggedized_helper.private_online_serving_job_batch_wire import (
    prepare_serving_job_batch_wire,
)
from slaif_raggedized_helper.source_admission import OriginalStore
from test_contextualization_command_input import _write_private
from test_contextualization_owned_reuse import (
    _annotation_json,
    _completed_scenario,
    _grounded_context,
    _message_item,
    _widest_source_fragment,
)
from test_document_job_count_journey import _snapshot
from test_document_job_review_journey import text_bundle as text_bundle
from test_document_review_command import _invoke, _review, _wire, selection as selection
from test_document_run_journey import _account, _approved, _command, _receipt
from test_private_online_serving_document_annotation import (
    RESPONSES_PATH,
    RUNTIME_SCOPE,
    _gateway_config,
)


def _reply(stored, target, index):
    fragment = _widest_source_fragment(target)
    block = next(block for block in stored.blocks if block.block_id == fragment.block_id)
    response = _annotation_json(_grounded_context(fragment), [f"B{block.order}"])
    return _completed_scenario([_message_item(f"msg_reopen_{index}", response)])


@pytest.fixture
def completed_pair(selection, tmp_path, server):  # noqa: F811 - imported fixture
    bundle, targets, options, payload = selection
    assert len(targets) == 2 and targets[0][1] != targets[1][1]
    raw = _wire(payload)
    input_path = _write_private(tmp_path / "input", "selection.json", raw)
    input_sha256 = sha256(raw).hexdigest()
    result = _review(input_path, input_sha256)
    assert (result.returncode, result.stderr) == (0, b""), result.stderr
    review = json.loads(result.stdout)
    assert result.stdout == _wire(review)
    rows = review["jobs"]
    assert tuple(row["chunk_id"] for row in rows) == tuple(item[0] for item in targets)

    with closing(OriginalStore(bundle[0])) as originals, Store(bundle[1]) as derived:
        stored = ingestion_store.load(originals, derived, bundle[2])
    by_id = {chunk.chunk_id: chunk for chunk in stored.chunks}
    chunks = [by_id[target[0]] for target in targets]
    replies = iter(_reply(stored, chunk, index) for index, chunk in enumerate(chunks))

    def scenario(handler, request):
        next(replies)(handler, request)

    peer = server(scenario)
    config = _gateway_config(peer.port)
    generator = config.generator
    route = generator.route
    caps = route.capabilities.model_copy(update={"reasoning_none": True})
    config = config.model_copy(update={"generator": generator.model_copy(
        update={"route": route.model_copy(update={"capabilities": caps})},
    )})
    commands, approvals, plans, wires = [], [], [], []
    for index, (chunk, target, row) in enumerate(zip(chunks, targets, rows, strict=True)):
        _, journal, device, inode = target
        approval = ServingDocumentAnnotationApproval(
            **options, job_id=row["job_id"], plan_sha256=row["plan_sha256"],
            journal_root=journal, journal_device=device, journal_inode=inode,
        )
        measure = dict(
            input_path=input_path, input_sha256=input_sha256,
            review_sha256=sha256(result.stdout).hexdigest(),
            job_id=approval.job_id, plan_sha256=approval.plan_sha256,
            config=config, expected_runtime_scope=RUNTIME_SCOPE,
        )
        private_root = tmp_path / f"job-{index}"
        private_root.mkdir(mode=0o700)
        approved, wire = _approved(
            (bundle, stored, chunk, approval, None, peer, measure), private_root,
        )
        commands.append(_command(private_root, measure, approved))
        approvals.append(approval)
        plans.append(row["plan"].encode("utf-8"))
        wires.append(wire)
    assert wires[0] != wires[1] and not peer.requests
    receipts = []
    for command, approval in zip(commands, approvals, strict=True):
        receipt = _receipt(_invoke(*command), "COMPLETE", 0, approval)
        assert (receipt["resume_path"], receipt["durable_status"]) == ("dispatch", "COMPLETE")
        _account(receipt, calls=1, responses=1)
        receipts.append(receipt)
    assert peer.paths == [RESPONSES_PATH] * 2
    assert [request.body for request in peer.requests] == wires

    with Store._open_existing(bundle[1], end=time.monotonic() + 20) as store:
        for approval, plan, receipt in zip(approvals, plans, receipts, strict=True):
            with AnnotationJournal(approval.journal_root).verify_complete(plan) as journal:
                assert journal.verified_output(store).ref == receipt["container_id"]
                (member,) = store.load(receipt["container_id"].removeprefix("sha256:")).members
                assert sha256(member.data).hexdigest() == receipt["member_sha256"]
    assert len({receipt["member_sha256"] for receipt in receipts}) == 2
    pins = tuple(
        (command[3], command[7]) for command in commands
    )
    for path, digest in pins:
        assert sha256(Path(path).read_bytes()).hexdigest() == digest
    return bundle, input_path, input_sha256, pins, tuple(approvals), tuple(plans), receipts, peer


@pytest.mark.parametrize("selection", ["text"], indirect=True)
def test_installed_jobs_reopen_in_approved_order_and_refuse_entire_changed_group(
    completed_pair, tmp_path,
):
    from slaif_raggedized_helper.private_document_reopen import (
        DocumentReopenRefused,
        ReopenedDocumentBatch,
        reopen_document_batch,
    )

    bundle, input_path, input_sha256, pins, approvals, plans, receipts, peer = completed_pair
    order = (1, 0)
    approved_pins = tuple(pins[index] for index in order)
    before = _snapshot(tmp_path, bundle)
    with Store._open_existing(bundle[1], end=time.monotonic() + 25) as store:
        borrowed = []
        end = time.monotonic() + 20

        def borrow_store(until):
            borrowed.append(until)
            return store

        reopened = reopen_document_batch(
            input_path, input_sha256, approval_pins=approved_pins,
            borrow_store=borrow_store, end=end,
        )
        assert borrowed == [end]
        assert type(reopened) is ReopenedDocumentBatch and not hasattr(reopened, "__dict__")
        assert type(reopened).__repr__ is object.__repr__
        with pytest.raises(FrozenInstanceError):
            reopened.bundle_id = "changed"
        assert (reopened.original_root, reopened.derived_root, reopened.bundle_id) == bundle
        assert reopened.native_page_sha256 is None
        assert type(reopened.group) is PreparedDocumentBatchGroup
        assert reopened.approvals == tuple(approvals[index] for index in order)
        assert type(reopened.evidence) is tuple
        assert reopened.evidence == tuple(
            VerifiedOwnerEvidence(receipts[index]["job_id"], receipts[index]["plan_sha256"],
                                  receipts[index]["member_sha256"])
            for index in order
        )
        assert _snapshot(tmp_path, bundle) == before and peer.paths == [RESPONSES_PATH] * 2

        references = []
        for index, chunk, approval, request in zip(
            order, reopened.chunk_ids, reopened.approvals, reopened.group.requests, strict=True,
        ):
            assert chunk == request.target.chunk_id
            assert chunk == json.loads(plans[index])["targets"][0]["chunk_id"]
            assert request.store is store and request.plan_bytes == plans[index]
            assert request.journal_root == Path(approval.journal_root)
            packet = prepare_serving_document_packet(
                *bundle, chunk, approval=approval, end=end,
                declaration_path=str(tmp_path / f"packet-{index}" / "declaration.json"),
                plan_path=str(tmp_path / f"packet-{index}" / "plan.json"),
                config_path=str(tmp_path / f"job-{index}" / "run-config" / "config.json"),
                output_root=str(tmp_path / f"output-{index}"),
            )
            assert packet.plan_bytes == plans[index]
            ref = packet.reference
            assert (ref.chunk_id, ref.job_id, ref.plan_sha256, ref.bundle_id) == (
                chunk, receipts[index]["job_id"], receipts[index]["plan_sha256"], bundle[2],
            )
            assert ref.journal_identity == (approval.journal_device, approval.journal_inode)
            assert json.loads(packet.declaration_bytes)["target"] == chunk
            references.append(ref)
        raw, digest = prepare_serving_job_batch_wire(tuple(references))
        assert digest == sha256(raw).hexdigest()
        assert _snapshot(tmp_path, bundle) == before
        path = _write_private(tmp_path / "batch", "jobs.json", raw)
        assert read_approved_serving_job_batch(path, digest, end) == tuple(references)

        def assert_refused():
            unchanged = _snapshot(tmp_path, bundle)
            with pytest.raises(DocumentReopenRefused, match="^private document reopen refused$"):
                reopen_document_batch(
                    input_path, input_sha256, approval_pins=approved_pins,
                    borrow_store=borrow_store, end=time.monotonic() + 10,
                )
            assert _snapshot(tmp_path, bundle) == unchanged and peer.paths == [RESPONSES_PATH] * 2
            assert store.load(bundle[2]).members

        approval_file = Path(approved_pins[-1][0])
        original = approval_file.read_bytes()
        approval_file.write_bytes(original + b"\n")
        assert_refused()
        approval_file.write_bytes(original)

        # The second owner's accepted member has changed while its approval stays pinned.
        digest = receipts[order[-1]]["member_sha256"]
        member_file = Path(bundle[1]) / "derived" / "v1" / "objects" / digest
        member_file.write_bytes(member_file.read_bytes() + b"\nsynthetic changed member")
        assert_refused()
