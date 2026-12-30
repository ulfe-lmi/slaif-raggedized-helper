"""Ordered private owner handoff evidence over one synthetic original document."""

from contextlib import ExitStack
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import time

import pytest

from slaif_raggedized_helper import enriched_embedding_batch_plan as enriched_plan
from slaif_raggedized_helper import enriched_retrieval, ingestion_store
from slaif_raggedized_helper import private_document_batch_owner as batch_owner
from slaif_raggedized_helper import private_online_serving_annotation_authority as authority_reader
from slaif_raggedized_helper import private_online_serving_document_job as document_job
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_online_serving_document_annotation import (
    ServingDocumentAnnotationApproval,
)
from slaif_raggedized_helper.provenance_records import Restrictions
from slaif_raggedized_helper.source_admission import OriginalStore
from test_contextualization_bundle_inputs import GRANTS_OK, fd_count
from test_contextualization_bundle_inputs import fixture as publish_text
from test_contextualization_command_input import _write_private
from test_contextualization_owned_reuse import MODEL_ROUTE, POLICY, _journal_root
from test_parent_request_seam_composition import SAMPLING, TEMPLATE_ID
from test_private_native_annotation_journey import _guard_transport
from test_private_online_serving_document_annotation import (
    PROMPT_COUNT,
    RESPONSES_PATH,
    _change_authority,
    _gateway_config,
    _inventory,
    _peer,
    _run,
)
from test_private_online_serving_document_job import RUNTIME, independent_plan


@pytest.fixture
def documents(tmp_path):
    original, derived, bundle, revision, extracted, produced = publish_text(tmp_path)
    restrictions = Restrictions(schema_version=1, versions=("v1",))
    raw = json.dumps({
        "schema": 1,
        "grants": GRANTS_OK.model_dump(mode="json"),
        "restrictions": restrictions.model_dump(mode="json"),
        "template_id": TEMPLATE_ID,
        "policy": POLICY,
        "runtime": RUNTIME,
    }).encode()
    authority_path = _write_private(tmp_path / "authority", "approval.json", raw)
    cases = []
    # Reverse bundle order so the evidence distinguishes caller order from storage order.
    for index, target in enumerate(reversed(produced.chunks[:2])):
        plan = independent_plan(
            revision, extracted.dependency, extracted.blocks, target, GRANTS_OK, restrictions,
            RUNTIME,
        )
        journal = _journal_root(tmp_path, f"journal-{index}")
        identity = journal.stat()
        approval = ServingDocumentAnnotationApproval(
            authority_path=authority_path,
            authority_sha256=sha256(raw).hexdigest(),
            job_id=plan.job_id,
            plan_sha256=sha256(plan.plan_bytes).hexdigest(),
            model=MODEL_ROUTE,
            sampling=SAMPLING,
            output_reserve=SAMPLING.max_output_tokens,
            journal_root=str(journal),
            journal_device=identity.st_dev,
            journal_inode=identity.st_ino,
        )
        cases.append(((original, derived, bundle, target.chunk_id), target, plan, approval))
    return tuple(cases)


def _prepare(documents, borrow_store, **overrides):
    options = dict(
        target_chunk_ids=tuple(case[1].chunk_id for case in documents),
        approvals=tuple(case[3] for case in documents),
        borrow_store=borrow_store,
        end=time.monotonic() + 20.0,
    )
    return batch_owner.prepare_document_batch_group(*documents[0][0][:3], **(options | overrides))


def _unexpected_borrow(_):
    pytest.fail("the refused group reached store borrowing")


def _unexpected_request(*_, **__):
    pytest.fail("the refused group constructed an owner request")


def _refused(documents, borrow_store=_unexpected_borrow, **overrides):
    with pytest.raises(batch_owner.DocumentBatchOwnerRefused) as refused:
        _prepare(documents, borrow_store, **overrides)
    assert str(refused.value) == "private document batch owner refused"
    assert refused.value.__context__ is None


def _journal_bytes(documents):
    return tuple(
        {str(path.relative_to(root)): path.read_bytes()
         for path in root.rglob("*") if path.is_file()}
        for root in (Path(case[3].journal_root) for case in documents)
    )


def test_group_handoff_consumes_each_exact_complete_in_caller_order(documents, server, monkeypatch):
    peers = [_peer(server, case[1]) for case in documents]
    receipts = [
        _run(case, _gateway_config(peer.port), lambda *_: PROMPT_COUNT)
        for case, peer in zip(documents, peers, strict=True)
    ]
    for receipt in receipts:
        assert receipt.result == receipt.durable_status == "COMPLETE"
        assert receipt.count_invocations == receipt.adapter_invocations == 1
        assert receipt.store_cleanup == "clean"
    assert receipts[0].job_id != receipts[1].job_id
    assert receipts[0].member_sha256 != receipts[1].member_sha256
    journal_bytes = _journal_bytes(documents)
    assert all(journal_bytes)
    inventory = _inventory(documents[0])
    _guard_transport(monkeypatch)

    def unexpected_publish(*_):
        pytest.fail("the group readback test reached publication")

    monkeypatch.setattr(Store, "publish", unexpected_publish)
    real_read = authority_reader.read_approved_serving_annotation_authority
    reads = []

    def checked_read(path, pin, until):
        reads.append(until)
        return real_read(path, pin, until)

    monkeypatch.setattr(
        authority_reader, "read_approved_serving_annotation_authority", checked_read,
    )
    monkeypatch.setattr(batch_owner, "read_approved_serving_annotation_authority", checked_read)

    original, derived, bundle = documents[0][0][:3]
    ids = tuple(case[1].chunk_id for case in documents)
    end = time.monotonic() + 20.0
    fds = fd_count()
    stores = []
    with ExitStack() as caller:
        originals = OriginalStore._open_existing(original, end=end)
        caller.callback(originals.close)
        before_borrow = fd_count()

        def borrow(until):
            assert until is end and fd_count() == before_borrow
            assert len(reads) == 1 and reads[0] is end
            store = caller.enter_context(Store._open_existing(derived, end=until))
            stores.append(store)
            return store

        group = _prepare(documents, borrow, end=end)
        assert type(group.requests) is tuple
        assert tuple(request.target.chunk_id for request in group.requests) == ids
        assert len(stores) == 1 and len(reads) == 2 and all(until is end for until in reads)
        assert group.policy_observation._approved is group.authority
        assert group.policy_observation._end is end
        validated = ingestion_store.load(originals, stores[0], bundle)
        assert tuple(chunk.chunk_id for chunk in validated.chunks[:2]) == ids[::-1]

        for index, (request, case, receipt) in enumerate(zip(
            group.requests, documents, receipts, strict=True,
        )):
            _, target, plan, approval = case
            assert type(request) is enriched_plan.OwnerRequest
            assert request.store is stores[0]
            assert request.grants is group.authority.grants is request.builder._grants
            assert request.restrictions is group.authority.restrictions
            assert request.builder._restrictions is request.restrictions
            assert request.policy_observation is group.policy_observation
            assert (request.template_id, request.policy, request.runtime) == (
                group.authority.template_id, group.authority.policy, group.authority.runtime,
            )
            assert request.builder._registry is request.registry
            assert request.builder._model == approval.model
            assert request.approved_blocks == validated.blocks
            assert request.journal_root == Path(approval.journal_root)
            assert request.plan_bytes == plan.plan_bytes
            assert enriched_plan._bind_request(request, index, ids, validated) == target
            rendered, evidence = enriched_retrieval._owned_enriched_text_complete(**vars(request))
            assert rendered.chunk_id == ids[index] and rendered.text.endswith(target.text)
            assert rendered.scope == validated.scope
            assert (evidence.job_id, evidence.plan_sha256, evidence.accepted_member_sha256) == (
                receipt.job_id, receipt.plan_sha256, receipt.member_sha256,
            )

        assert not stores[0]._closed and stores[0].load(bundle).members
    assert stores[0]._closed and not stores[0]._pending and fd_count() == fds
    assert _journal_bytes(documents) == journal_bytes and _inventory(documents[0]) == inventory
    assert all(peer.paths == [RESPONSES_PATH] for peer in peers)


def test_single_target_group_preserves_caller_store_custody(documents):
    fds = fd_count()
    with Store(documents[0][0][1]) as store:
        group = _prepare(documents[:1], lambda _: store)
        assert len(group.requests) == 1 and group.requests[0].store is store
        assert group.requests[0].plan_bytes == documents[0][2].plan_bytes
        assert not store._closed
    assert store._closed and fd_count() == fds


@pytest.mark.parametrize(
    "selection", ["empty", "too-many", "list", "duplicate", "foreign", "swapped"],
)
def test_invalid_target_selection_returns_no_requests(documents, selection, monkeypatch):
    first, second = (case[1].chunk_id for case in documents)
    selected = {
        "empty": (),
        "too-many": tuple(f"sha256:{index:064x}" for index in range(129)),
        "list": [first, second],
        "duplicate": (first, first),
        "foreign": (first, "sha256:" + "0" * 64),
        "swapped": (second, first),
    }[selection]
    approvals = tuple(case[3] for case in documents)
    if selection in {"empty", "too-many"}:
        approvals = (approvals[0],) * len(selected)
    monkeypatch.setattr(batch_owner, "OwnerRequest", _unexpected_request)
    fds = fd_count()
    _refused(documents, target_chunk_ids=selected, approvals=approvals)
    assert fd_count() == fds


@pytest.mark.parametrize("change", ["path", "pin", "model", "sampling", "reserve", "count"])
def test_mixed_approval_refuses_before_borrow(documents, change, tmp_path, monkeypatch):
    first, later = (case[3] for case in documents)
    if change == "path":
        raw = Path(first.authority_path).read_bytes()
        copy_path = _write_private(tmp_path / "copy", "approval.json", raw)
        later = replace(later, authority_path=copy_path)
    elif change == "pin":
        later = replace(later, authority_sha256="0" * 64)
    elif change == "model":
        later = replace(later, model=MODEL_ROUTE.model_copy(update={"revision": "other"}))
    elif change == "sampling":
        later = replace(later, sampling=replace(SAMPLING, temperature=0.25))
    elif change == "reserve":
        later = replace(later, output_reserve=later.output_reserve + 1)

    def unexpected_prepare(*_, **__):
        pytest.fail("the mixed approval reached plan preparation")

    monkeypatch.setattr(batch_owner, "prepare_serving_document_job", unexpected_prepare)
    _refused(documents, approvals=(first,) if change == "count" else (first, later))


@pytest.mark.parametrize("failed_check", ["plan", "journal"])
def test_later_approval_failure_returns_no_requests(documents, failed_check, monkeypatch):
    first, later = (case[3] for case in documents)
    changes = {"plan": {"plan_sha256": "0" * 64}, "journal": {"journal_inode": -1}}
    monkeypatch.setattr(batch_owner, "OwnerRequest", _unexpected_request)
    fds = fd_count()
    _refused(documents, approvals=(first, replace(later, **changes[failed_check])))
    assert fd_count() == fds


@pytest.mark.parametrize("changed", ["authority", "later-journal", "deadline"])
def test_handoff_failure_keeps_store_and_returns_no_requests(documents, changed, monkeypatch):
    first, later = (case[3] for case in documents)
    monkeypatch.setattr(batch_owner, "OwnerRequest", _unexpected_request)
    fds = fd_count()
    end = time.monotonic() + 20.0
    calls = []
    with Store(documents[0][0][1]) as store:
        before_borrow = fd_count()

        def changed_at_borrow(until):
            assert until is end and fd_count() == before_borrow
            calls.append(until)
            if changed == "authority":
                _change_authority(first)
            elif changed == "later-journal":
                Path(later.journal_root).chmod(0o750)
            else:
                monkeypatch.setattr(document_job, "_now", lambda: end)
            return store

        _refused(documents, changed_at_borrow, end=end)
        assert calls == [end]
        assert not store._closed and store.load(documents[0][0][2]).members
        assert fd_count() == before_borrow
    assert fd_count() == fds


def test_interrupted_borrow_preserves_identity_after_all_readers_close(documents, monkeypatch):
    monkeypatch.setattr(batch_owner, "OwnerRequest", _unexpected_request)
    interruption = KeyboardInterrupt()
    end = time.monotonic() + 20.0
    fds = fd_count()
    calls = []

    def interrupted(until):
        assert until is end and fd_count() == fds
        calls.append(until)
        raise interruption

    with pytest.raises(KeyboardInterrupt) as caught:
        _prepare(documents, interrupted, end=end)
    assert caught.value is interruption and calls == [end] and fd_count() == fds
