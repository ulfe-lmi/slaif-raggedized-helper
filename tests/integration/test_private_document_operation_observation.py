"""Offline observation evidence with pinned synthetic authorities and owned stores."""

from contextlib import ExitStack
import json
from pathlib import Path
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import enriched_retrieval
from slaif_raggedized_helper import private_document_batch_owner as batch_owner
from slaif_raggedized_helper import private_evaluate_input_file as checked_file
from slaif_raggedized_helper import private_online_serving_annotation_authority as authority_reader
from slaif_raggedized_helper.derived_store import Store
from test_contextualization_bundle_inputs import fd_count
from test_private_document_batch_group import _journal_bytes, documents  # noqa: F401
from test_private_document_batch_group import _prepare as prepare_group
from test_private_document_batch_owner import _prepare as prepare_single
from test_private_document_batch_owner import _unexpected_publish
from test_private_native_annotation_journey import _guard_transport
from test_private_online_serving_document_annotation import (
    PROMPT_COUNT,
    RESPONSES_PATH,
    _gateway_config,
    _inventory,
    _peer,
    _run,
)


def _set_clock(monkeypatch, now):
    clock = SimpleNamespace(now=now)
    clock.monotonic = lambda: clock.now
    monkeypatch.setattr(batch_owner, "monotonic", clock.monotonic)
    monkeypatch.setattr(checked_file, "time", clock)
    monkeypatch.setattr(authority_reader.commands, "time", clock)
    return clock


@pytest.fixture
def prepared_with_clock(documents, monkeypatch):  # noqa: F811
    end = float(int(time.monotonic()) + 20)
    with ExitStack() as caller:
        def borrow(until):
            return caller.enter_context(Store._open_existing(documents[0][0][1], end=until))

        prepared = prepare_single(documents[0], borrow, end=end)
        yield prepared, _set_clock(monkeypatch, end)
        assert not prepared.request.store._closed


def _record_reads(monkeypatch):
    real_read = authority_reader.read_approved_serving_annotation_authority
    reads = []

    def checked_read(path, pin, until):
        reads.append((path, pin, until))
        return real_read(path, pin, until)

    monkeypatch.setattr(
        authority_reader, "read_approved_serving_annotation_authority", checked_read,
    )
    return reads


def _refused(call, *args, **kwargs):
    with pytest.raises(batch_owner.DocumentBatchOwnerRefused) as refused:
        call(*args, **kwargs)
    assert str(refused.value) == "private document batch owner refused"
    assert refused.value.__cause__ is refused.value.__context__ is None


@pytest.mark.parametrize("kind", ["single", "group"])
def test_operation_observation_preserves_exact_complete_readback(
    documents, server, monkeypatch, kind,  # noqa: F811
):
    cases = documents[:1] if kind == "single" else documents
    peers = [_peer(server, case[1]) for case in cases]
    receipts = [
        _run(case, _gateway_config(peer.port), lambda *_: PROMPT_COUNT)
        for case, peer in zip(cases, peers, strict=True)
    ]
    assert all(receipt.result == receipt.durable_status == "COMPLETE" for receipt in receipts)
    journal_bytes, inventory = _journal_bytes(cases), _inventory(cases[0])
    fds = fd_count()
    stores = []
    _guard_transport(monkeypatch)
    monkeypatch.setattr(Store, "publish", _unexpected_publish)

    with ExitStack() as caller:
        def borrow(until):
            assert until is preparation_end
            store = caller.enter_context(Store._open_existing(cases[0][0][1], end=until))
            stores.append(store)
            return store

        preparation_end = float(int(time.monotonic()) + 20)
        if kind == "single":
            prepared = prepare_single(cases[0], borrow, end=preparation_end)
            original_requests = (prepared.request,)
        else:
            prepared = prepare_group(cases, borrow, end=preparation_end)
            original_requests = prepared.requests
        original_observer = prepared.policy_observation
        clock = _set_clock(monkeypatch, preparation_end)

        operation_end = clock.now + 120.0
        with pytest.raises(authority_reader.ServingAnnotationAuthorityRefused):
            original_observer()
        with pytest.raises(authority_reader.ServingAnnotationAuthorityRefused):
            prepared.authority.bind(operation_end)()

        reads = _record_reads(monkeypatch)
        approval = cases[0][3]
        pin = (approval.authority_path, approval.authority_sha256)
        bound = batch_owner.bind_document_batch_operation(prepared, operation_end=operation_end)
        assert reads == [(*pin, preparation_end + 30.0)]
        assert type(bound) is type(prepared) and bound is not prepared
        assert bound.authority is prepared.authority
        assert bound.policy_observation is not original_observer
        assert prepared.policy_observation is original_observer
        assert original_observer._end is preparation_end
        bound_requests = (bound.request,) if kind == "single" else bound.requests
        for old, new in zip(original_requests, bound_requests, strict=True):
            assert new is not old and vars(new).keys() == vars(old).keys()
            for name, value in vars(old).items():
                if name == "policy_observation":
                    assert value is original_observer
                    assert new.policy_observation is bound.policy_observation
                else:
                    assert vars(new)[name] is value
            assert new.store is stores[0]
            assert new.grants is bound.authority.grants
            assert new.restrictions is bound.authority.restrictions

        clock.now = preparation_end + 31.0
        assert bound.policy_observation() == prepared.authority.policy
        assert reads == [(*pin, preparation_end + 30.0), (*pin, preparation_end + 61.0)]
        for new, receipt in zip(bound_requests, receipts, strict=True):
            clock.now += 31.0
            read_start = len(reads)
            rendered, evidence = enriched_retrieval._owned_enriched_text_complete(**vars(new))
            assert reads[read_start:]
            assert all(
                read == (*pin, min(operation_end, clock.now + 30.0))
                for read in reads[read_start:]
            )
            assert rendered.chunk_id == new.target.chunk_id
            assert rendered.text.endswith(new.target.text)
            assert (evidence.job_id, evidence.plan_sha256, evidence.accepted_member_sha256) == (
                receipt.job_id, receipt.plan_sha256, receipt.member_sha256,
            )

        clock.now = operation_end - 1.0
        assert bound.policy_observation() == prepared.authority.policy
        assert reads[-1][2] is operation_end
        observed = reads[:]
        clock.now = operation_end
        _refused(bound.policy_observation)
        assert reads == observed
        assert len(stores) == 1 and not stores[0]._closed and stores[0].load(cases[0][0][2]).members

    assert stores[0]._closed and not stores[0]._pending and fd_count() == fds
    assert _journal_bytes(cases) == journal_bytes and _inventory(cases[0]) == inventory
    assert all(peer.paths == [RESPONSES_PATH] for peer in peers)


@pytest.mark.parametrize("kind", ["integer", "bool", "nan", "infinity", "elapsed", "oversized"])
def test_invalid_operation_end_refuses_without_reading(prepared_with_clock, monkeypatch, kind):
    prepared_owner, clock = prepared_with_clock
    end = {
        "integer": int(clock.now + 1.0),
        "bool": True,
        "nan": float("nan"),
        "infinity": float("inf"),
        "elapsed": clock.now,
        "oversized": clock.now + 120.5,
    }[kind]
    reads = _record_reads(monkeypatch)
    _refused(batch_owner.bind_document_batch_operation, prepared_owner, operation_end=end)
    assert not reads


@pytest.mark.parametrize("phase", ["binding", "observation"])
def test_same_policy_with_changed_approved_bytes_refuses_once(
    prepared_with_clock, monkeypatch, phase,
):
    prepared_owner, clock = prepared_with_clock
    reads = _record_reads(monkeypatch)
    operation_end = clock.now + 120.0

    def bind():
        return batch_owner.bind_document_batch_operation(
            prepared_owner, operation_end=operation_end,
        )

    call = bind if phase == "binding" else bind().policy_observation
    reads.clear()
    path = Path(prepared_owner.authority._path)
    original = path.read_bytes()
    changed = original + b"\n"
    assert json.loads(changed) == json.loads(original)
    path.write_bytes(changed)
    _refused(call)
    assert reads == [(
        str(path), prepared_owner.authority._expected_sha256, clock.now + 30.0,
    )]


@pytest.mark.parametrize("phase", ["binding", "observation"])
def test_read_completion_at_deadline_refuses_once(prepared_with_clock, monkeypatch, phase):
    prepared_owner, clock = prepared_with_clock
    operation_end = clock.now + 120.0

    def bind():
        return batch_owner.bind_document_batch_operation(
            prepared_owner, operation_end=operation_end,
        )

    call = bind if phase == "binding" else bind().policy_observation
    if phase == "observation":
        clock.now = operation_end - 1.0
    expected_end = min(operation_end, clock.now + 30.0)
    observed = []
    real_bind = authority_reader.ApprovedServingAnnotationAuthority.bind

    def completing_at_end(authority, until):
        def observe():
            result = real_bind(authority, until)()
            observed.append(until)
            clock.now = until
            return result
        return observe

    monkeypatch.setattr(
        authority_reader.ApprovedServingAnnotationAuthority, "bind", completing_at_end,
    )
    _refused(call)
    assert observed == [expected_end]


def test_binding_completion_at_operation_end_returns_no_prepared_owner(
    prepared_with_clock, monkeypatch,
):
    prepared_owner, clock = prepared_with_clock
    reads = _record_reads(monkeypatch)
    operation_end = clock.now + 1.0
    real_replace = batch_owner.replace

    def completing_at_end(value, **fields):
        bound = real_replace(value, **fields)
        if value is prepared_owner:
            clock.now = operation_end
        return bound

    monkeypatch.setattr(batch_owner, "replace", completing_at_end)
    _refused(
        batch_owner.bind_document_batch_operation, prepared_owner, operation_end=operation_end,
    )
    assert len(reads) == 1 and reads[0][2] is operation_end


@pytest.mark.parametrize("phase", ["binding", "observation"])
def test_read_interruption_propagates_unchanged(prepared_with_clock, monkeypatch, phase):
    prepared_owner, clock = prepared_with_clock
    operation_end = clock.now + 120.0

    def bind():
        return batch_owner.bind_document_batch_operation(
            prepared_owner, operation_end=operation_end,
        )

    call = bind if phase == "binding" else bind().policy_observation
    interruption = KeyboardInterrupt()
    reads = []

    def interrupted(path, pin, until):
        reads.append(until)
        raise interruption

    monkeypatch.setattr(authority_reader, "read_approved_serving_annotation_authority", interrupted)
    with pytest.raises(KeyboardInterrupt) as caught:
        call()
    assert caught.value is interruption and reads == [clock.now + 30.0]
