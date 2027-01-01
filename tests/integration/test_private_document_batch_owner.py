"""Private batch owner handoff evidence over synthetic original documents."""

from contextlib import ExitStack
from dataclasses import replace
from pathlib import Path
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import enriched_retrieval
from slaif_raggedized_helper import private_document_batch_owner as batch_owner
from slaif_raggedized_helper import private_evaluate_input_file as checked_file
from slaif_raggedized_helper import private_online_serving_document_job as document_job
from slaif_raggedized_helper.context_bundle_inputs import NativePageBinding
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.enriched_embedding_batch_plan import OwnerRequest
from slaif_raggedized_helper.jobs import JobError
from slaif_raggedized_helper.private_online_serving_annotation_authority import (
    ServingAnnotationAuthorityRefused,
)
from test_contextualization_bundle_inputs import fd_count
from test_contextualization_native_page_inputs import (
    authored_pdf,  # noqa: F401 - native fixture dependency
    pdf_stores,  # noqa: F401 - native fixture dependency
    pinned_pdf,  # noqa: F401 - independent native page comparison
)
from test_private_native_annotation_journey import (
    _guard_transport,
    native_document,  # noqa: F401 - native fixture
    native_peer,  # noqa: F401 - native loopback fixture
)
from test_private_online_serving_document_annotation import (
    PROMPT_COUNT,
    RESPONSES_PATH,
    _attempts,
    _change_authority,
    _gateway_config,
    _inventory,
    _journal,
    _peer,
    _run,
    _unexpected_count,
    document,  # noqa: F401 - structured-text fixture
    text_input,  # noqa: F401 - structured-text fixture dependency
)


def _prepare(case, borrow_store, **overrides):
    args, _, _, approval = case
    options = dict(approval=approval, borrow_store=borrow_store, end=time.monotonic() + 20.0)
    return batch_owner.prepare_document_batch_owner(*args, **(options | overrides))


def _unexpected_borrow(_):
    pytest.fail("the refusal test reached store borrowing")


def _unexpected_publish(*_):
    pytest.fail("the readback test reached publication")


def _refused(case, borrow_store=_unexpected_borrow, **overrides):
    with pytest.raises(batch_owner.DocumentBatchOwnerRefused) as refused:
        _prepare(case, borrow_store, **overrides)
    assert str(refused.value) == "private document batch owner refused"
    assert refused.value.__context__ is None


@pytest.mark.parametrize("medium", ["structured_text", "native_pdf"])
def test_complete_owner_consumes_prepared_request(medium, request, server, monkeypatch):
    if medium == "structured_text":
        document = request.getfixturevalue("document")
        _, revision, extracted, _ = request.getfixturevalue("text_input")
        blocks, pin = extracted.blocks, None
        peer = _peer(server, document[1])
        config = _gateway_config(peer.port)
    else:
        document, verified, pin = request.getfixturevalue("native_document")
        revision, blocks = verified.revision, verified.blocks
        peer, config = request.getfixturevalue("native_peer")

    args, target, plan, approval = document
    receipt = _run(document, config, lambda *_: PROMPT_COUNT, native_page_sha256=pin)
    assert receipt.result == receipt.durable_status == "COMPLETE"
    assert receipt.count_invocations == receipt.adapter_invocations == 1
    assert receipt.store_cleanup == "clean"
    assert peer.paths == [RESPONSES_PATH]
    completed = _journal(document)
    assert len(_attempts(completed)) == len(completed["outputs"]) == 1
    assert completed["events"][-1]["state"]["output"]["ref"] == receipt.container_id
    inventory = _inventory(document)
    _guard_transport(monkeypatch)
    monkeypatch.setattr(Store, "publish", _unexpected_publish)

    fds = fd_count()
    end = time.monotonic() + 20.0
    stores = []
    with ExitStack() as caller:
        def borrow(until):
            assert until is end
            assert fd_count() == fds
            store = caller.enter_context(Store._open_existing(args[1], end=until))
            stores.append(store)
            return store

        prepared = _prepare(document, borrow, end=end, native_page_sha256=pin)
        owner = prepared.request
        assert type(owner) is OwnerRequest
        assert owner.journal_root == Path(approval.journal_root)
        assert owner.plan_bytes == plan.plan_bytes
        assert owner.original == revision
        assert owner.target == target
        assert owner.approved_blocks == blocks
        assert owner.builder._registry is owner.registry
        assert owner.builder._model == approval.model
        assert owner.grants is prepared.authority.grants
        assert owner.restrictions is prepared.authority.restrictions
        assert (owner.template_id, owner.policy, owner.runtime) == (
            prepared.authority.template_id, prepared.authority.policy, prepared.authority.runtime,
        )
        assert owner.policy_observation is prepared.policy_observation
        assert owner.policy_observation._approved is prepared.authority
        assert owner.policy_observation._end is end
        assert owner.store is stores[0] and len(stores) == 1
        if pin is None:
            assert getattr(owner.builder, "_native_page", None) is None
        else:
            binding = owner.builder._native_page
            assert type(binding) is NativePageBinding
            assert binding.bundle_id == args[2]
            assert binding.native_page_sha256 == pin
            assert binding.blocks is owner.approved_blocks and binding.target is owner.target

        rendered, evidence = enriched_retrieval._owned_enriched_text_complete(**vars(owner))
        assert (evidence.job_id, evidence.plan_sha256, evidence.accepted_member_sha256) == (
            receipt.job_id, receipt.plan_sha256, receipt.member_sha256,
        )
        assert rendered.chunk_id == target.chunk_id
        assert rendered.text.endswith(target.text)
        assert rendered.scope == owner.registry.bind_chunk(owner.target)
        assert owner.store.load(args[2]).members
        assert not owner.store._closed
    assert stores[0]._closed and not stores[0]._pending
    assert fd_count() == fds
    assert _journal(document) == completed and _inventory(document) == inventory
    assert peer.paths == [RESPONSES_PATH]


@pytest.mark.parametrize(
    "change",
    [
        {"plan_sha256": "a" * 64},
        {"job_id": "sha256:" + "b" * 64},
        {"journal_device": -1},
        {"journal_inode": -1},
        {"output_reserve": 1},
    ],
    ids=["different-plan", "different-job", "journal-device", "journal-inode", "reserve"],
)
def test_incompatible_approval_refuses_before_borrowing(document, change):  # noqa: F811
    before = _inventory(document)
    fds = fd_count()
    _refused(document, approval=replace(document[3], **change))
    assert _inventory(document) == before and fd_count() == fds


def test_nested_protected_roots_refuse_even_with_exact_journal_pin(document):  # noqa: F811
    args, _, _, approval = document
    nested = Path(args[0]) / "nested-journal"
    nested.mkdir(mode=0o700)
    identity = nested.stat()
    _refused(document, approval=replace(
        approval, journal_root=str(nested), journal_device=identity.st_dev,
        journal_inode=identity.st_ino,
    ))


def test_wrong_or_closed_store_refuses_and_leaves_custody_with_caller(
    document, tmp_path,  # noqa: F811
):
    wrong_root = tmp_path / "other-store"
    wrong_root.mkdir(mode=0o700)
    fds = fd_count()
    with Store(wrong_root) as wrong:
        _refused(document, lambda _: wrong)
        assert not wrong._closed
    with Store(document[0][1]) as closed:
        pass
    _refused(document, lambda _: closed)
    assert fd_count() == fds


def test_native_request_refuses_without_independent_pin(native_document):  # noqa: F811
    case, _, _ = native_document
    fds = fd_count()
    _refused(case)
    assert fd_count() == fds


def test_incomplete_journal_does_not_yield_complete_evidence(
    document, server, monkeypatch,  # noqa: F811
):
    peer = _peer(server, document[1])
    receipt = _run(document, _gateway_config(peer.port), _unexpected_count, call_allowance=0)
    assert receipt.result == "RETAINED" and receipt.durable_status == "PENDING"
    pending, inventory = _journal(document), _inventory(document)
    _guard_transport(monkeypatch)
    monkeypatch.setattr(Store, "publish", _unexpected_publish)

    fds = fd_count()
    with ExitStack() as caller:
        prepared = _prepare(document, lambda end: caller.enter_context(
            Store._open_existing(document[0][1], end=end),
        ))
        with pytest.raises(JobError, match="job refused"):
            enriched_retrieval._owned_enriched_text_complete(**vars(prepared.request))
        assert not prepared.request.store._closed
    assert fd_count() == fds
    assert not _attempts(pending) and not pending["outputs"] and not peer.paths
    assert _journal(document) == pending and _inventory(document) == inventory


def test_original_end_and_rebound_observation_gate_complete_readback(
    document, server, monkeypatch,  # noqa: F811
):
    peer = _peer(server, document[1])
    receipt = _run(document, _gateway_config(peer.port), lambda *_: PROMPT_COUNT)
    assert receipt.result == receipt.durable_status == "COMPLETE"
    completed, inventory = _journal(document), _inventory(document)
    _guard_transport(monkeypatch)
    monkeypatch.setattr(Store, "publish", _unexpected_publish)

    fds = fd_count()
    end = time.monotonic() + 20.0
    with ExitStack() as caller:
        prepared = _prepare(
            document, lambda _: caller.enter_context(Store(document[0][1])), end=end,
        )
        owner = prepared.request
        # The checked-file clock models a consumer at the original end.
        monkeypatch.setattr(checked_file, "time", SimpleNamespace(monotonic=lambda: end))
        with pytest.raises(ServingAnnotationAuthorityRefused):
            enriched_retrieval._owned_enriched_text_complete(**vars(owner))

        later = replace(owner, policy_observation=prepared.authority.bind(end + 1.0))
        _, evidence = enriched_retrieval._owned_enriched_text_complete(**vars(later))
        assert evidence.accepted_member_sha256 == receipt.member_sha256
        assert owner.policy_observation is prepared.policy_observation

        _change_authority(document[3])
        with pytest.raises(ServingAnnotationAuthorityRefused):
            enriched_retrieval._owned_enriched_text_complete(**vars(later))
    assert fd_count() == fds
    assert _journal(document) == completed and _inventory(document) == inventory
    assert peer.paths == [RESPONSES_PATH]


def test_authority_change_during_borrow_refuses_preparation(document):  # noqa: F811
    with Store(document[0][1]) as store:
        def changed(_):
            _change_authority(document[3])
            return store

        _refused(document, changed)
        assert store.load(document[0][2]).members


def test_preparation_checks_original_end_before_and_after_borrow(document, monkeypatch):  # noqa: F811
    _refused(document, end=time.monotonic() + 31.0)
    _refused(document, end=time.monotonic())
    end = time.monotonic() + 20.0
    with Store(document[0][1]) as store:
        def late(until):
            assert until is end
            monkeypatch.setattr(document_job, "_now", lambda: end)
            return store

        _refused(document, late, end=end)
        assert store.load(document[0][2]).members


def test_borrow_interruption_keeps_identity_after_preparation_cleanup(document):  # noqa: F811
    before = fd_count()
    interruption = KeyboardInterrupt()

    def interrupted(_):
        assert fd_count() == before
        raise interruption

    with pytest.raises(KeyboardInterrupt) as caught:
        _prepare(document, interrupted)
    assert caught.value is interruption and fd_count() == before


def test_journal_replacement_during_borrow_refuses_preparation(document):  # noqa: F811
    journal = Path(document[3].journal_root)
    with Store(document[0][1]) as store:
        def replaced(_):
            journal.rename(journal.with_name("prior-journal"))
            journal.mkdir(mode=0o700)
            return store

        _refused(document, replaced)
        assert not store._closed
