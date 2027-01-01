"""Bounded synthetic tests of the trusted policy export boundary."""

import hashlib
from pathlib import Path
import struct

import pytest

from slaif_raggedized_helper import private_operator_policy as operator
from slaif_raggedized_helper import supplied_policy as policy
from slaif_raggedized_helper import supplied_policy_wire as wire
from slaif_raggedized_helper.provenance_records import Grants

MAGIC = b"slaif-supplied-policy-view-v1\n"


def declarations():
    large_label = "č" * 1025
    grants = Grants(schema_version=1, corpora=("manuals",), versions=(), labels=(large_label,))
    principal = policy.PrincipalSpec("reader", b"x" * 32, ("search",), grants)
    revision = "sha256:" + "1" * 64
    document = policy.DocumentRule("document", ((revision, "2" * 64), (revision, "3" * 64)))
    return (principal,), (document,)


def frame(raw):
    return struct.pack(">I", len(raw)) + raw


def golden():
    revision = b"sha256:" + b"1" * 64
    return (
        MAGIC + struct.pack(">II", 1, 1)
        + frame(b"reader") + frame(b"x" * 32)
        + struct.pack(">I", 1) + frame(b"search")
        + struct.pack(">II", 1, 1) + frame(b"manuals")
        + struct.pack(">II", 0, 1) + frame(("č" * 1025).encode())
        + struct.pack(">I", 1) + frame(b"document") + struct.pack(">I", 2)
        + frame(revision) + frame(b"2" * 64) + frame(revision) + frame(b"3" * 64)
    )


class Sink:
    def __init__(self):
        self.chunks = []

    def write(self, chunk):
        assert type(chunk) is bytes
        self.chunks.append(chunk)
        return len(chunk)


def assert_error(error):
    assert str(error.value) == "policy stream failed"
    assert error.value.__cause__ is None
    assert error.value.__context__ is None


def test_stream_matches_golden_and_real_decoder():
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (operator, policy, wire):
        assert Path(module.__file__).resolve().is_relative_to(src)
    sink = Sink()
    identity = operator.stream_policy(*declarations(), sink.write)
    assert ("č" * 1024).encode() in sink.chunks
    assert "č".encode() in sink.chunks
    assert b"".join(sink.chunks) == golden()
    decoded = wire.admit_policy_bytes(b"".join(sink.chunks))
    assert decoded.policy_id == identity == "sha256:" + hashlib.sha256(golden()).hexdigest()
    assert len(decoded.documents[0].admitted) == 2


def test_empty_stream():
    sink = Sink()
    identity = operator.stream_policy((), (), sink.write)
    assert sink.chunks == [MAGIC, b"\0\0\0\1", b"\0" * 4, b"\0" * 4]
    assert wire.admit_policy_bytes(b"".join(sink.chunks)).policy_id == identity


@pytest.mark.parametrize("pre_admitted", [False, True])
def test_invalid_declarations_leave_sink_untouched(pre_admitted):
    principals, documents = declarations()
    invalid = policy.admit_policy(principals, documents) if pre_admitted else list(principals)
    sink = Sink()
    with pytest.raises(policy.PolicyError) as error:
        operator.stream_policy(invalid, documents, sink.write)
    assert_error(error)
    assert sink.chunks == []


class IntSubclass(int):
    pass


@pytest.mark.parametrize("result", [0, -1, 5, True, 4.0, None, IntSubclass(4)])
def test_bad_acknowledgment_stops_at_second_write(result):
    sink = Sink()

    def write(chunk):
        accepted = sink.write(chunk)
        return accepted if len(sink.chunks) == 1 else result

    with pytest.raises(policy.PolicyError) as error:
        operator.stream_policy((), (), write)
    assert_error(error)
    assert sink.chunks == [MAGIC, b"\0\0\0\1"]


def test_callback_error_discards_exception_details_and_stops():
    sink = Sink()

    def write(chunk):
        sink.write(chunk)
        raise RuntimeError("synthetic-non-authoritative-marker")

    with pytest.raises(policy.PolicyError) as error:
        operator.stream_policy((), (), write)
    assert_error(error)
    assert sink.chunks == [MAGIC]


def test_interruption_propagates_by_identity():
    stop = KeyboardInterrupt()
    sink = Sink()

    def write(chunk):
        sink.write(chunk)
        raise stop

    with pytest.raises(KeyboardInterrupt) as error:
        operator.stream_policy((), (), write)
    assert error.value is stop
    assert sink.chunks == [MAGIC]


@pytest.mark.parametrize("oversize", [False, True])
def test_stream_fault_is_refused(monkeypatch, oversize):
    original = policy._framed_payload
    calls = 0
    sink = Sink()

    def framing(principals, documents):
        nonlocal calls
        calls += 1
        if calls == 1:
            yield from original(principals, documents)
        else:
            yield b"unexpected"
            if oversize:
                yield b"x" * 42

    monkeypatch.setattr(policy, "_framed_payload", framing)
    monkeypatch.setattr(policy, "_MAX_MATERIAL_BYTES", 42)
    with pytest.raises(policy.PolicyError) as error:
        operator.stream_policy((), (), sink.write)
    assert_error(error)
    assert calls == 2
    assert sink.chunks == [b"unexpected"]


def test_sink_sees_detached_snapshot():
    principals, documents = declarations()
    sink = Sink()

    def write(chunk):
        if not sink.chunks:
            object.__setattr__(principals[0].grants, "labels", ("changed",))
            object.__setattr__(principals[0], "verifier", b"y" * 32)
            object.__setattr__(documents[0], "admitted", ())
        return sink.write(chunk)

    identity = operator.stream_policy(principals, documents, write)
    assert b"".join(sink.chunks) == golden()
    assert identity == "sha256:" + hashlib.sha256(golden()).hexdigest()
