"""One authored two-page PDF through the private annotation caller.

Offline fixture setup uses the real local PDF and tokenizer test backends.
The caller uses persisted inputs with extraction and chunk building guarded.
The counter supplies a fixed budget value and records the exact payload. The
disposable loopback peer records the HTTP body and supplies a canned reply.
The journal and stores show one accepted publication and current-rights
reopening in the same process. These are point-in-time observations of this
fixture. Live model, installed counter, deployment and quality are untested.
"""

from hashlib import sha256
import json
from pathlib import Path
import time

import pytest

from slaif_raggedized_helper import context_artifacts, context_command_builder, context_worker
from slaif_raggedized_helper import private_online_serving_document_annotation as annotation
from slaif_raggedized_helper.context_bundle_inputs import NativePageBinding
from slaif_raggedized_helper.context_generation import parent_serialization, target_serialization
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.jobs import JOURNAL_DIR
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_serving_annotation_authority import (
    read_approved_serving_annotation_authority,
)
from slaif_raggedized_helper.provenance_records import Restrictions
from test_contextualization_bundle_inputs import fd_count
from test_contextualization_command_input import _write_private
from test_contextualization_native_page_inputs import (
    GRANTS,
    authored_pdf,  # noqa: F401 - dependency of pinned_pdf
    no_pdf_work,
    open_input,
    pdf_stores,  # noqa: F401 - dependency of authored_pdf
    pinned_pdf,  # noqa: F401 - independent native page comparison
)
from test_contextualization_owned_reuse import (
    MODEL_ROUTE,
    POLICY,
    _annotation_json,
    _completed_scenario,
    _journal_root,
    _message_item,
)
from test_parent_request_seam_composition import SAMPLING, TEMPLATE_ID
from test_private_online_serving_document_annotation import (
    CAPACITY,
    PROMPT_COUNT,
    RESPONSES_PATH,
    _attempts,
    _change_authority,
    _gateway_config,
    _inventory,
    _journal,
    _refused,
    _run,
    _unexpected_count,
)
from test_private_online_serving_document_job import independent_plan


@pytest.fixture
def native_document(tmp_path, pinned_pdf, monkeypatch):  # noqa: F811 - imported fixture
    args, verified, pin = pinned_pdf
    target = verified.chunks[0]
    restrictions = Restrictions(schema_version=1, versions=("v1",))
    # The plan is built independently using the stored originals and operator
    # selections. The native pin comes from the separate offline comparison.
    plan = independent_plan(
        verified.revision, verified.dependency, verified.blocks, target, GRANTS, restrictions, None,
    )
    raw = json.dumps({
        "schema": 1,
        "grants": GRANTS.model_dump(mode="json"),
        "restrictions": restrictions.model_dump(mode="json"),
        "template_id": TEMPLATE_ID,
        "policy": POLICY,
        "runtime": None,
    }).encode()
    authority_path = _write_private(tmp_path / "authority", "approval.json", raw)
    journal = _journal_root(tmp_path, "annotation-journal")
    journal_identity = journal.stat()
    approval = annotation.ServingDocumentAnnotationApproval(
        authority_path=authority_path,
        authority_sha256=sha256(raw).hexdigest(),
        job_id=plan.job_id,
        plan_sha256=sha256(plan.plan_bytes).hexdigest(),
        model=MODEL_ROUTE,
        sampling=SAMPLING,
        output_reserve=SAMPLING.max_output_tokens,
        journal_root=str(journal),
        journal_device=journal_identity.st_dev,
        journal_inode=journal_identity.st_ino,
    )
    no_pdf_work(monkeypatch)
    return (args, target, plan, approval), verified, pin


@pytest.fixture
def native_peer(native_document, server):
    _, verified, _ = native_document
    payload = _annotation_json("AAAA", [verified.blocks[0].block_id])
    peer = server(_completed_scenario([_message_item("msg_native_document", payload)]))
    return peer, _gateway_config(peer.port)


def _guard_transport(monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail("the zero-transport witness reached Gateway transport")

    monkeypatch.setattr(GatewayTransport, "post_json", unexpected)
    monkeypatch.setattr(GatewayTransport, "open_stream", unexpected)


def _reopen_accepted(document, pin, receipt, verified):
    args, target, plan, approval = document
    end = time.monotonic() + 20.0
    current = read_approved_serving_annotation_authority(
        approval.authority_path, approval.authority_sha256, end,
    )
    assert current is not None
    with open_input(
        args, grants=current.grants, restrictions=current.restrictions,
        end=end, native_page_sha256=pin,
    ) as inputs:
        assert type(inputs.native_page) is NativePageBinding
        assert inputs.native_page.native_page_sha256 == pin
        assert inputs.revision == verified.revision
        assert inputs.blocks == verified.blocks
    builder = context_command_builder.rebuild_command(
        inputs, plan.plan_bytes, model=approval.model, policy=current.policy,
        runtime=current.runtime, output_reserve=approval.output_reserve, end=end,
    )
    with Store._open_existing(args[1], end=end) as store:
        with context_worker._owned_source_handoff_complete(
            approval.journal_root, plan.plan_bytes, builder,
            original=inputs.revision, registry=inputs.registry, approved_blocks=inputs.blocks,
            target=inputs.target, grants=current.grants, restrictions=current.restrictions,
            template_id=current.template_id, policy=current.policy, runtime=current.runtime,
            policy_observation=current.bind(end), store=store,
        ) as owner:
            assert owner.job_id == receipt.job_id == plan.job_id
            assert owner.target is inputs.target
            assert owner.target == target
            accepted = owner.accepted
            assert accepted.target_chunk_id == target.chunk_id
            plan_record = json.loads(plan.plan_bytes)
            assert accepted.original_view_fingerprint == plan_record["parent_view_fingerprint"]
            assert accepted.support_block_ids == (verified.blocks[0].block_id,)
            assert accepted.context == "AAAA"
            assert accepted.enriched_scope == inputs.scope
            assert accepted.enriched_scope.redistribution_rights == "prohibited"
            snapshot = store.load(receipt.container_id.removeprefix("sha256:"))
            (member,) = snapshot.members
            assert member.data == context_artifacts.encode_accepted(accepted)
            assert sha256(member.data).hexdigest() == receipt.member_sha256


def test_native_pdf_dispatch_publication_and_owner_reuse(native_document, native_peer, monkeypatch):
    document, verified, pin = native_document
    _, target, plan, approval = document
    peer, config = native_peer
    end = time.monotonic() + 20.0
    counted = []
    published = []
    prepared = []
    publish = Store.publish
    prepare = annotation.prepare_serving_document_job

    def count(body, dispatch_end):
        assert time.monotonic() < dispatch_end <= end
        counted.append(body)
        return PROMPT_COUNT

    def observe_publish(store, metadata, members):
        locator = publish(store, metadata, members)
        (member,) = members
        published.append((locator, sha256(member.data).hexdigest()))
        return locator

    def observe_prepare(*args, **kwargs):
        job = prepare(*args, **kwargs)
        prepared.append(job)
        return job

    monkeypatch.setattr(Store, "publish", observe_publish)
    monkeypatch.setattr(annotation, "prepare_serving_document_job", observe_prepare)
    before_original, before_derived = _inventory(document)
    fds = fd_count()

    first = _run(document, config, count, end=end, native_page_sha256=pin)
    assert first.result == first.durable_status == "COMPLETE"
    assert first.resume_path == "dispatch" and first.store_cleanup == "clean"
    assert first.job_id == plan.job_id == approval.job_id
    assert first.plan_sha256 == approval.plan_sha256
    (job,) = prepared
    assert job.plan == plan
    binding = job.inputs.native_page
    assert type(binding) is NativePageBinding
    assert binding.native_page_sha256 == pin and binding.target == target
    assert job.builder._native_page is binding
    assert first.count_invocations == first.adapter_invocations == 1
    assert first.boundary.attempted_template_work == 0
    assert first.boundary.attempted_model_calls == first.boundary.known_responses == 1
    assert first.boundary.remaining_dispatches == 0
    assert first.usage.input_tokens == 111 and first.usage.output_tokens == 6
    assert peer.paths == [RESPONSES_PATH]
    assert counted == [peer.requests[0].body]
    wire = json.loads(counted[0])
    assert wire["model"] == MODEL_ROUTE.name
    assert wire["max_output_tokens"] + PROMPT_COUNT == CAPACITY
    assert wire["text"] == {"format": {"type": "json_object"}}
    assert [(block.page_ref, block.text) for block in verified.blocks] == [
        ("page:1", "AAAA\n"), ("page:2", "BBBBB\n"),
    ]
    assert wire["input"] == [{
        "type": "message",
        "role": "user",
        "content": [
            {"type": "input_text", "text": parent_serialization(
                verified.revision.revision_id, verified.dependency.extraction_id, verified.blocks,
            )},
            {"type": "input_text", "text": target_serialization(target)},
        ],
    }]
    assert published == [(first.container_id.removeprefix("sha256:"), first.member_sha256)]
    completed = _journal(document)
    assert len(_attempts(completed)) == len(completed["outputs"]) == 1
    last = completed["events"][-1]
    assert last["state"]["status"] == "COMPLETE"
    assert last["state"]["output"]["ref"] == first.container_id
    assert last["attempt"]["diagnostic_code"] == "CONTEXT_ACCEPTED"
    after_dispatch = _inventory(document)
    assert after_dispatch[0] == before_original and after_dispatch[1] != before_derived
    assert fd_count() == fds

    _guard_transport(monkeypatch)
    _reopen_accepted(document, pin, first, verified)
    second = _run(document, config, _unexpected_count, call_allowance=0, native_page_sha256=pin)
    assert second.result == second.durable_status == "COMPLETE"
    assert second.resume_path == "reuse" and second.store_cleanup == "clean"
    assert (second.job_id, second.plan_sha256, second.container_id, second.member_sha256) == (
        first.job_id, first.plan_sha256, first.container_id, first.member_sha256,
    )
    assert second.count_invocations == second.adapter_invocations == 0
    assert second.boundary.attempted_model_calls == second.boundary.remaining_dispatches == 0
    assert second.usage is None and peer.paths == [RESPONSES_PATH]
    assert len(published) == 1 and _journal(document) == completed
    assert _inventory(document) == after_dispatch and fd_count() == fds


@pytest.mark.parametrize("native_approval", ["missing", "different"])
def test_native_pdf_requires_exact_approval(
    native_document, native_peer, monkeypatch, native_approval,
):
    document, _, pin = native_document
    _, _, _, approval = document
    peer, config = native_peer
    different_pin = ("0" if pin[0] != "0" else "1") + pin[1:]
    options = {} if native_approval == "missing" else {"native_page_sha256": different_pin}
    _guard_transport(monkeypatch)
    before = _inventory(document)
    fds = fd_count()

    receipt = _run(document, config, _unexpected_count, **options)
    _refused(receipt)
    assert receipt.job_id is None and receipt.plan_sha256 is None
    assert receipt.store_cleanup is None
    assert receipt.count_invocations == receipt.adapter_invocations == 0
    assert receipt.boundary.attempted_model_calls == 0 and not peer.requests
    assert not (Path(approval.journal_root) / JOURNAL_DIR).exists()
    assert _inventory(document) == before and fd_count() == fds


def test_native_pdf_authority_change_during_count_prevents_transport(
    native_document, native_peer, monkeypatch,
):
    document, _, pin = native_document
    _, _, plan, approval = document
    peer, config = native_peer
    _guard_transport(monkeypatch)
    before = _inventory(document)
    fds = fd_count()

    def count(*_):
        _change_authority(approval)
        return PROMPT_COUNT

    receipt = _run(document, config, count, native_page_sha256=pin)
    _refused(receipt)
    assert receipt.job_id == plan.job_id and receipt.plan_sha256 == approval.plan_sha256
    assert receipt.count_invocations == receipt.adapter_invocations == 1
    assert receipt.boundary.attempted_model_calls == receipt.boundary.known_responses == 0
    assert not peer.requests and receipt.usage is None and receipt.store_cleanup == "clean"
    journal = _journal(document)
    assert len(_attempts(journal)) == 1 and not journal["outputs"]
    assert journal["events"][-1]["state"]["status"] != "COMPLETE"
    assert _inventory(document) == before and fd_count() == fds
