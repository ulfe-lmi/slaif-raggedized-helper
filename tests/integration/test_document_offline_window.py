"""Fixed cold offline observation windows with synthetic pinned authorities."""

from contextlib import ExitStack
from pathlib import Path
import time

import pytest

from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_document_batch_owner import bind_document_batch_operation
from test_private_document_operation_observation import (
    _record_reads,
    _refused,
    _set_clock,
    authority_reader,
    documents,  # noqa: F401
    prepare_group,
    prepare_single,
)


@pytest.fixture(params=["single", "group"])
def cold_owner(request, documents, monkeypatch):  # noqa: F811
    preparation_end = float(int(time.monotonic()) + 20)
    with ExitStack() as caller:
        def borrow(until):
            return caller.enter_context(Store._open_existing(documents[0][0][1], end=until))

        if request.param == "single":
            prepared = prepare_single(documents[0], borrow, end=preparation_end)
            requests = (prepared.request,)
        else:
            prepared = prepare_group(documents, borrow, end=preparation_end)
            requests = prepared.requests
        clock = _set_clock(monkeypatch, preparation_end)
        yield prepared, requests, clock


def test_cold_window_checks_fixed_end_and_original_observers(cold_owner, monkeypatch):
    prepared, original_requests, clock = cold_owner
    start = clock.now
    end = start + 900.0
    reads = _record_reads(monkeypatch)
    _refused(bind_document_batch_operation, prepared, operation_end=end)
    _refused(bind_document_batch_operation, prepared, operation_end=end, cold_gpu_batch=False)
    assert not reads

    standard = bind_document_batch_operation(prepared, operation_end=start + 120.0)
    cold = bind_document_batch_operation(prepared, operation_end=end, cold_gpu_batch=True)
    requests = (cold.request,) if len(original_requests) == 1 else cold.requests
    pin = (prepared.authority._path, prepared.authority._expected_sha256)
    assert reads == [(*pin, start + 30.0)] * 2
    assert cold.authority is prepared.authority

    for old, new in zip(original_requests, requests, strict=True):
        assert old.policy_observation is prepared.policy_observation
        assert new.policy_observation is cold.policy_observation
        assert vars(new).keys() == vars(old).keys()
        assert all(
            vars(new)[field] is value for field, value in vars(old).items()
            if field != "policy_observation"
        )
    for offset in (121.0, 450.0, 899.0):
        clock.now = start + offset
        _refused(standard.policy_observation)
        for new in requests:
            assert new.policy_observation() == prepared.authority.policy
    assert reads == [(*pin, start + 30.0)] * 2 + [
        (*pin, until)
        for until in (start + 151.0, start + 480.0, end)
        for _ in requests
    ]
    assert reads[-1][2] is end
    check_count = len(reads)
    for now in (end, end + 1.0):
        clock.now = now
        for request in requests:
            _refused(request.policy_observation)
    assert len(reads) == check_count
    for old in original_requests:
        with pytest.raises(authority_reader.ServingAnnotationAuthorityRefused):
            old.policy_observation()
    assert reads[check_count:] == [(*pin, start)] * len(original_requests)


@pytest.mark.parametrize("flag", [None, 1, 0, "true", object()], ids=[
    "none", "one", "zero", "string", "object",
])
def test_cold_flag_requires_exact_bool(cold_owner, monkeypatch, flag):
    prepared, _, clock = cold_owner
    reads = _record_reads(monkeypatch)
    _refused(
        bind_document_batch_operation, prepared, operation_end=clock.now + 1.0,
        cold_gpu_batch=flag,
    )
    assert not reads


class FloatSubclass(float):
    pass


@pytest.mark.parametrize("make_end", [
    lambda now: int(now + 1.0),
    lambda now: True,
    lambda now: FloatSubclass(now + 1.0),
    lambda now: float("nan"),
    lambda now: float("inf"),
    lambda now: now,
    lambda now: now + 900.5,
], ids=["integer", "bool", "float-subclass", "nan", "infinity", "elapsed", "over-limit"])
def test_cold_end_requires_finite_exact_float_within_limit(cold_owner, monkeypatch, make_end):
    prepared, _, clock = cold_owner
    reads = _record_reads(monkeypatch)
    _refused(
        bind_document_batch_operation, prepared, operation_end=make_end(clock.now),
        cold_gpu_batch=True,
    )
    assert not reads


def test_cold_window_refuses_changed_authority(cold_owner, monkeypatch):
    prepared, _, clock = cold_owner
    cold = bind_document_batch_operation(
        prepared, operation_end=clock.now + 900.0, cold_gpu_batch=True,
    )
    clock.now += 121.0
    reads = _record_reads(monkeypatch)
    authority = cold.authority
    path = Path(authority._path)
    path.write_bytes(path.read_bytes() + b"\n")
    _refused(cold.policy_observation)
    assert reads == [(str(path), authority._expected_sha256, clock.now + 30.0)]


def test_cold_window_refuses_read_completing_at_operation_end(cold_owner, monkeypatch):
    prepared, _, clock = cold_owner
    end = clock.now + 900.0
    cold = bind_document_batch_operation(prepared, operation_end=end, cold_gpu_batch=True)
    clock.now = end - 1.0
    reads = _record_reads(monkeypatch)
    real_bind = authority_reader.ApprovedServingAnnotationAuthority.bind

    def completing_at_end(authority, until):
        def observe():
            policy = real_bind(authority, until)()
            clock.now = until
            return policy

        return observe

    monkeypatch.setattr(
        authority_reader.ApprovedServingAnnotationAuthority, "bind", completing_at_end,
    )
    _refused(cold.policy_observation)
    assert len(reads) == 1 and reads[0][2] is end
    assert clock.now is end
    _refused(cold.policy_observation)
    assert len(reads) == 1
