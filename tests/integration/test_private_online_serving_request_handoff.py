"""Bounded private serving request handoff witnesses (objective 014,
PAR-014-SERVING-ACCEPTED-REQUEST-HANDOFF-A).

Offline and fully synthetic: every root is a private temporary
directory owned by the test, every stream is a test-owned connected
UNIX socketpair, and every body, declaration, ceiling and end is
generated here under one exact caller-owned monotonic end; the test
side wire emitter is an independent re-derivation of the typed
component grammar, so the composed route is never its own oracle.
Witnesses the exact same search and answer admission with one
actual application owner call, the retained-prefix-only and mixed
input, the body-free behavior with zero body work and zero
search/answer admission, the premature EOF, the declared ceiling,
the malformed and invalid body before any policy work, the policy
completion that reaches the unchanged end, the malformed private
result, the wrong route, the wrong identity and the wrong end
keeping the fixed safe failure, the closed private result fields
over a genuine owner admission (the non-primitive identity and end
before any comparison, the unobservable typed request or operation
field and the foreign request or operation object) keeping the
fixed safe failure, the foreign
envelope, the wrong request identity, the wrong end and the
over-ceiling end under a controlled clock, zero model work and zero
policy calls before complete eligible body admission, the unchanged
following bytes, the incomplete or inconsistent nominal envelope
and the nominal route result whose owned fields are not observable
keeping the fixed safe failure, the original end observed at the
usable handoff's creation keeping the definite deadline refusal,
and no supplied prefix or supplied_bytes reference retained in the
entry frames.  Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import dataclasses
import hashlib
import inspect
import json
import os
import socket
import time
import types
from pathlib import Path

import pytest

from slaif_raggedized_helper import private_online_http_body_read as pbr
from slaif_raggedized_helper import private_online_http_envelope as hpe
from slaif_raggedized_helper import private_online_operation_admission as pooa
from slaif_raggedized_helper import private_online_request_body as rob
from slaif_raggedized_helper import private_online_route_admission as pra
from slaif_raggedized_helper import private_policy_capture as capture
from slaif_raggedized_helper import private_policy_request as ppr
from slaif_raggedized_helper import private_online_serving_request_handoff as hsrf
from slaif_raggedized_helper import supplied_policy as sp
from slaif_raggedized_helper import supplied_policy_wire as spw

_SAFE_MESSAGE = "serving request handoff refused"
CEILING = 4096
REQUEST_ID = "synthetic-request-014"
_MAX_RESULT_COUNT = 2
_MODES = frozenset({"hybrid"})
_LANGUAGES = frozenset({"en"})

# The bounded policy fixture: the exact test-side wire emitter of the
# reviewed operation admission evidence.
_KIND = "slaif-current-policy-selection-v1"
_SELECTION = "current-policy.json"
_MAGIC = b"slaif-supplied-policy-view-v1\n"
SUPPLIED = b"synthetic-supp-bytes-" + b"a" * 22  # exactly 43
PRINCIPAL_ID = "alpha-1"
VERIFIER = hashlib.sha256(SUPPLIED).digest()
SEARCH_OPERATIONS = ("search", "sources:read")
ANSWER_OPERATIONS = ("answer", "sources:read")
CORPORA = ("corpus-a",)
LABELS = ("label-a",)
DOC_ID = "doc-1"
REVISION_ID = "sha256:" + "0" * 64
SCOPE_DIGEST = "f" * 64


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _u32(value):
    return value.to_bytes(4, "big")


def _s(text):
    raw = text.encode("utf-8")
    return _u32(len(raw)) + raw


def encode_principal(principal_id, verifier, operations, corpora=(),
                     versions=(), labels=()):
    parts = [_s(principal_id), _u32(32) + verifier, _u32(len(operations))]
    for operation in operations:
        parts.append(_s(operation))
    parts.append(_u32(1))
    for values in (corpora, versions, labels):
        parts.append(_u32(len(values)))
        for value in values:
            parts.append(_s(value))
    return b"".join(parts)


def encode_policy(principals, documents):
    """Independent test-side wire framing per the typed component
    grammar."""
    parts = [_MAGIC, _u32(1), _u32(len(principals))]
    for principal in principals:
        parts.append(encode_principal(*principal))
    parts.append(_u32(len(documents)))
    for document_id, pairs in documents:
        parts.append(_s(document_id))
        parts.append(_u32(len(pairs)))
        for revision_id, scope_digest in pairs:
            parts.append(_s(revision_id))
            parts.append(_s(scope_digest))
    return b"".join(parts)


def _payload(operations=SEARCH_OPERATIONS):
    principals = [(PRINCIPAL_ID, VERIFIER, operations, CORPORA, (), LABELS)]
    documents = [(DOC_ID, [(REVISION_ID, SCOPE_DIGEST)])]
    return encode_policy(principals, documents)


def _render_selection(generation, wire_bytes, wire_sha256):
    return json.dumps(
        {
            "generation": generation,
            "kind": _KIND,
            "schema": 1,
            "wire_bytes": wire_bytes,
            "wire_sha256": wire_sha256,
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("ascii")


def _write_private(path, data, mode=0o400):
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, data)
    finally:
        os.close(fd)
    os.chmod(str(path), mode)


def _make_root(directory, operations=SEARCH_OPERATIONS, generation=1):
    directory = Path(directory)
    directory.mkdir(mode=0o700)
    os.chmod(str(directory), 0o700)
    payload = _payload(operations)
    _write_private(
        directory / _SELECTION,
        _render_selection(generation, len(payload), _digest(payload)),
    )
    _write_private(directory / (_digest(payload) + ".bin"), payload)
    return directory


def _reader(root):
    return capture.PolicyCaptureReader(str(root))


def _pair():
    owner, peer = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    return owner, peer


def _envelope(kind, method=None, body_length=None):
    if method is None:
        method = hpe.ROUTE_METHODS[kind]
    return hpe.AdmittedHTTPEnvelope(
        route=kind,
        method=method,
        revision_id=None,
        span_id=None,
        image_id=None,
        body_length=body_length,
    )


def _search_envelope(body_length):
    return _envelope(hpe.HTTPRouteKind.SEARCH, body_length=body_length)


def _answer_envelope(body_length):
    return _envelope(hpe.HTTPRouteKind.ANSWER, body_length=body_length)


def _search_body():
    return json.dumps(
        {
            "question": "what is the retained source",
            "corpus_ids": ["corpus-a"],
            "limit": 2,
            "retrieval_mode": "hybrid",
        }
    ).encode("utf-8")


def _answer_body():
    return json.dumps(
        {
            "question": "what is the retained source",
            "corpus_ids": ["corpus-a"],
            "limit": 2,
            "retrieval_mode": "hybrid",
            "history": [["user", "hello"]],
            "response_language": "en",
        }
    ).encode("utf-8")


def _call(
    envelope,
    stream,
    reader,
    prefix=b"",
    *,
    end=None,
    ceiling=CEILING,
    request_id=REQUEST_ID,
    supplied_bytes=SUPPLIED,
):
    return hsrf.handoff_accepted_request(
        envelope,
        stream,
        prefix,
        end=time.monotonic() + 5.0 if end is None else end,
        body_ceiling_bytes=ceiling,
        request_id=request_id,
        reader=reader,
        supplied_bytes=supplied_bytes,
        max_result_count=_MAX_RESULT_COUNT,
        supported_retrieval_modes=_MODES,
        supported_response_languages=_LANGUAGES,
    )


def _refuse(cause, exc):
    assert str(exc) == _SAFE_MESSAGE
    assert exc.reason == cause
    assert exc.__cause__ is None
    assert exc.__context__ is None


def _counts():
    return {
        "capture": 0,
        "read_selection": 0,
        "admit": 0,
        "match": 0,
        "entry": 0,
        "entry_ends": [],
    }


def _install_counting(monkeypatch, reader, counts, *, after_match=None):
    # Counting wrappers that delegate the real functions at the
    # intended boundaries; the real bound methods are always taken
    # from the class, so reinstalls never wrap a prior wrapper.  No
    # production hook is added.
    real_capture = capture.PolicyCaptureReader.capture.__get__(
        reader, type(reader)
    )
    real_read_selection = capture.PolicyCaptureReader.read_selection.__get__(
        reader, type(reader)
    )
    real_admit = spw.admit_policy_bytes
    real_match = sp._match_supplied_observed

    def counting_capture(*args, **kwargs):
        counts["capture"] += 1
        return real_capture(*args, **kwargs)

    def counting_read_selection(*args, **kwargs):
        counts["read_selection"] += 1
        return real_read_selection(*args, **kwargs)

    def counting_admit(data):
        counts["admit"] += 1
        return real_admit(data)

    def counting_match(policy, supplied_bytes, operations):
        counts["match"] += 1
        try:
            result = real_match(policy, supplied_bytes, operations)
        except sp._OperationDenied:
            if after_match is not None:
                after_match(None)
            raise
        if after_match is not None:
            after_match(result)
        return result

    real_entry = pra._admit_online_route_request_fixed_end

    def counting_entry(*args, **kwargs):
        counts["entry"] += 1
        counts["entry_ends"].append(kwargs["end"])
        return real_entry(*args, **kwargs)

    monkeypatch.setattr(reader, "capture", counting_capture)
    monkeypatch.setattr(reader, "read_selection", counting_read_selection)
    monkeypatch.setattr(pooa, "admit_policy_bytes", counting_admit)
    monkeypatch.setattr(pooa, "_match_supplied_observed", counting_match)
    monkeypatch.setattr(
        hsrf, "_admit_online_route_request_fixed_end", counting_entry
    )


# -- fixed vocabulary and refusal shape ------------------------------------


def test_public_api_surface():
    assert hsrf.__all__ == [
        "ServingRequestHandoff",
        "ServingRequestHandoffRefused",
        "HANDOFF_REFUSAL_REASONS",
        "handoff_accepted_request",
    ]
    assert hsrf.HANDOFF_REFUSAL_REASONS == (
        "envelope",
        "request-id",
        "refused",
        pooa._DEADLINE_EXPIRED,
        "result",
        "route-mismatch",
        "identity-mismatch",
        "end-mismatch",
    )
    params = list(
        inspect.signature(hsrf.handoff_accepted_request).parameters
    )
    assert params == [
        "envelope",
        "stream",
        "retained_prefix",
        "end",
        "body_ceiling_bytes",
        "request_id",
        "reader",
        "supplied_bytes",
        "max_result_count",
        "supported_retrieval_modes",
        "supported_response_languages",
    ]


def test_refusal_carries_no_chain():
    exc = hsrf.ServingRequestHandoffRefused("envelope")
    assert str(exc) == _SAFE_MESSAGE
    assert exc.reason == "envelope"
    assert exc.__cause__ is None
    assert exc.__context__ is None
    with pytest.raises(ValueError):
        hsrf.ServingRequestHandoffRefused("not-a-cause")


def test_handoff_representation_is_redacted():
    envelope = _search_envelope(0)
    end = time.monotonic() + 5.0
    handoff = hsrf.ServingRequestHandoff(envelope, end, None, 0)
    assert repr(handoff) == "ServingRequestHandoff(<redacted>)"


# -- the exact same search and answer admission ----------------------------


def test_search_body_route_admits_once_and_binds_envelope_and_end(
    tmp_path, monkeypatch
):
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    peer.sendall(body)
    end = time.monotonic() + 5.0
    handoff = _call(
        _search_envelope(len(body)), owner, reader, end=end
    )
    # The narrow typed handoff: the trusted envelope, the same
    # original end, the exact admitted search route outcome.
    assert handoff.envelope is not None
    assert handoff.envelope.route is hpe.HTTPRouteKind.SEARCH
    assert handoff.end == end
    assert handoff.consumed_prefix_bytes == 0
    assert handoff.route_admission is not None
    assert handoff.route_admission.route is rob.OnlineRoute.SEARCH
    assert handoff.route_admission.end == end
    assert handoff.route_admission.request_id == REQUEST_ID
    operation = handoff.route_admission.operation
    assert type(operation) is pooa.OnlineOperationAdmission
    assert operation.required_operations == SEARCH_OPERATIONS
    assert type(operation.admission) is ppr.PolicyRequestAdmission
    # One actual application owner call under the unchanged end.
    assert counts["entry"] == 1
    assert counts["entry_ends"] == [end]
    assert counts["capture"] == 1
    assert counts["read_selection"] == 1
    assert counts["admit"] == 1
    assert counts["match"] == 1
    owner.close()
    peer.close()


def test_answer_body_route_admits_once_with_the_answer_tuple(
    tmp_path, monkeypatch
):
    root = _make_root(tmp_path / "policy", ANSWER_OPERATIONS)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _answer_body()
    peer.sendall(body)
    end = time.monotonic() + 5.0
    handoff = _call(
        _answer_envelope(len(body)), owner, reader, end=end
    )
    assert handoff.end == end
    assert handoff.consumed_prefix_bytes == 0
    assert handoff.route_admission.route is rob.OnlineRoute.ANSWER
    assert handoff.route_admission.end == end
    operation = handoff.route_admission.operation
    assert operation.required_operations == ANSWER_OPERATIONS
    assert counts["entry"] == 1
    assert counts["entry_ends"] == [end]
    assert counts["capture"] == 1
    assert counts["read_selection"] == 1
    assert counts["admit"] == 1
    assert counts["match"] == 1
    owner.close()
    peer.close()


# -- retained prefix and mixed input ----------------------------------------


def test_retained_prefix_only_body_is_handed_off_without_socket_io(
    tmp_path, monkeypatch
):
    counts = _counts()
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, counts)
    received = []
    original = socket.socket.recv

    def _observe(self, size):
        received.append(size)
        return original(self, size)

    monkeypatch.setattr(socket.socket, "recv", _observe)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    end = time.monotonic() + 5.0
    handoff = _call(
        _search_envelope(len(body)), owner, reader, prefix=body, end=end
    )
    # The complete declared body came from the retained prefix: no
    # socket I/O at all, and the bounded consumed prefix count is
    # the whole declaration.
    assert received == []
    assert handoff.consumed_prefix_bytes == len(body)
    assert handoff.route_admission.route is rob.OnlineRoute.SEARCH
    assert handoff.end == end
    assert counts["entry"] == 1
    owner.close()
    peer.close()


def test_mixed_prefix_and_stream_body_is_handed_off(tmp_path, monkeypatch):
    counts = _counts()
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    cut = len(body) // 2
    prefix = body[:cut]
    peer.sendall(body[cut:])
    end = time.monotonic() + 5.0
    handoff = _call(
        _search_envelope(len(body)), owner, reader, prefix=prefix, end=end
    )
    # The declared part of the retained prefix is consumed; the
    # remainder comes from the stream; the assembled body reaches
    # the typed validation.
    assert handoff.consumed_prefix_bytes == cut
    assert handoff.route_admission.route is rob.OnlineRoute.SEARCH
    assert handoff.route_admission.request.question == (
        "what is the retained source"
    )
    assert counts["entry"] == 1
    owner.close()
    peer.close()


def test_following_stream_bytes_stay_with_the_caller(tmp_path, monkeypatch):
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    following = b"after-body"
    peer.sendall(body + following)
    handoff = _call(
        _search_envelope(len(body)), owner, reader, end=time.monotonic() + 5.0
    )
    assert handoff.consumed_prefix_bytes == 0
    # The serving caller still owns the following stream bytes.
    assert owner.recv(len(following)) == following
    owner.close()
    peer.close()


# -- body-free behavior ------------------------------------------------------


def test_body_free_route_returns_envelope_with_zero_work(
    tmp_path, monkeypatch
):
    counts = _counts()
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, counts)
    received = []
    original = socket.socket.recv

    def _observe(self, size):
        received.append(size)
        return original(self, size)

    monkeypatch.setattr(socket.socket, "recv", _observe)
    owner, peer = _pair()
    owner.settimeout(1.25)
    envelope = _envelope(hpe.HTTPRouteKind.READINESS)
    end = time.monotonic() + 5.0
    handoff = _call(envelope, owner, reader, end=end)
    # The admitted envelope under the same end with zero body work
    # and zero search/answer admission.
    assert handoff.envelope is envelope
    assert handoff.end == end
    assert handoff.route_admission is None
    assert handoff.consumed_prefix_bytes == 0
    assert received == []
    assert counts["entry"] == 0
    assert counts["capture"] == 0
    assert counts["read_selection"] == 0
    assert counts["admit"] == 0
    assert counts["match"] == 0
    owner.close()
    peer.close()


# -- the established finite attributable failures ---------------------------


def test_premature_eof_keeps_the_fixed_short_read_with_zero_policy_work(
    tmp_path, monkeypatch
):
    counts = _counts()
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    peer.sendall(body[:10])
    peer.close()
    with pytest.raises(pbr.FixedBodyReadRefused) as exc:
        _call(_search_envelope(len(body)), owner, reader)
    _refuse("short-read", exc.value)
    # No policy work before complete eligible body admission.
    assert counts["entry"] == 0
    assert counts["capture"] == 0
    assert counts["read_selection"] == 0
    assert counts["admit"] == 0
    assert counts["match"] == 0
    owner.close()


def test_declared_above_ceiling_refuses_before_any_work(
    tmp_path, monkeypatch
):
    counts = _counts()
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = b"x" * (CEILING + 1)
    with pytest.raises(pbr.FixedBodyReadRefused) as exc:
        _call(_search_envelope(len(body)), owner, reader)
    _refuse("body-length-exceeds-cap", exc.value)
    assert counts["entry"] == 0
    assert counts["capture"] == 0
    assert counts["match"] == 0
    owner.close()
    peer.close()


def test_malformed_body_refuses_before_any_policy_work(
    tmp_path, monkeypatch
):
    counts = _counts()
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    raw = b"not a json object"
    peer.sendall(raw)
    with pytest.raises(pra.OnlineRouteRefused) as exc:
        _call(_search_envelope(len(raw)), owner, reader)
    assert str(exc.value) == "online route request refused"
    assert exc.value.reason == "malformed"
    # The complete eligible body admission never happened: no
    # policy work.
    assert counts["entry"] == 1
    assert counts["capture"] == 0
    assert counts["read_selection"] == 0
    assert counts["admit"] == 0
    assert counts["match"] == 0
    owner.close()
    peer.close()


def test_invalid_body_shape_refuses_before_any_policy_work(
    tmp_path, monkeypatch
):
    counts = _counts()
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    raw = json.dumps({"question": "q", "unknown-field": 1}).encode()
    peer.sendall(raw)
    with pytest.raises(pra.OnlineRouteRefused) as exc:
        _call(_search_envelope(len(raw)), owner, reader)
    assert exc.value.reason == "unknown-field"
    assert counts["entry"] == 1
    assert counts["capture"] == 0
    assert counts["match"] == 0
    owner.close()
    peer.close()


def test_policy_completion_reaching_the_unchanged_end_refuses_deadline(
    tmp_path, monkeypatch
):
    # The policy phase completes at the one original end: the
    # definite deadline refusal, and the application owner saw the
    # unchanged original end, with no relative reset.
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    real = time.monotonic
    fake = {"now": real()}
    monkeypatch.setattr(time, "monotonic", lambda: fake["now"])
    end = fake["now"] + 0.5
    counts = _counts()
    _install_counting(
        monkeypatch, reader, counts,
        after_match=lambda result: fake.__setitem__("now", fake["now"] + 0.6),
    )
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    peer.sendall(body)
    with pytest.raises(pra.OnlineRouteRefused) as exc:
        _call(_search_envelope(len(body)), owner, reader, end=end)
    assert str(exc.value) == "online route request refused"
    assert exc.value.reason == pooa._DEADLINE_EXPIRED
    assert counts["entry"] == 1
    assert counts["entry_ends"] == [end]
    assert counts["match"] == 1
    assert counts["read_selection"] == 0
    owner.close()
    peer.close()


def test_expired_end_at_entry_refuses_deadline_before_any_work(
    tmp_path, monkeypatch
):
    counts = _counts()
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    envelope = _envelope(hpe.HTTPRouteKind.READINESS)
    with pytest.raises(hsrf.ServingRequestHandoffRefused) as exc:
        _call(envelope, owner, reader, end=time.monotonic() - 1.0)
    _refuse(pooa._DEADLINE_EXPIRED, exc.value)
    assert counts["entry"] == 0
    assert counts["match"] == 0
    owner.close()
    peer.close()


# -- the fixed safe failure for the private result ---------------------------


def test_malformed_private_result_keeps_fixed_safe_failure(
    tmp_path, monkeypatch
):
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    peer.sendall(body)
    envelope = _search_envelope(len(body))
    end = time.monotonic() + 5.0
    monkeypatch.setattr(
        hsrf, "_admit_online_route_request_fixed_end", lambda *a, **k: "no"
    )
    with pytest.raises(hsrf.ServingRequestHandoffRefused) as exc:
        hsrf.handoff_accepted_request(
            envelope,
            owner,
            b"",
            end=end,
            body_ceiling_bytes=CEILING,
            request_id=REQUEST_ID,
            reader=object(),
            supplied_bytes=SUPPLIED,
            max_result_count=_MAX_RESULT_COUNT,
            supported_retrieval_modes=_MODES,
            supported_response_languages=_LANGUAGES,
        )
    _refuse("result", exc.value)
    owner.close()
    peer.close()


def _bound_result(route, request_id, end, operations):
    operation = pooa.OnlineOperationAdmission(None, operations)
    return pra.OnlineRouteAdmission(
        request_id=request_id,
        route=route,
        request=None,
        operation=operation,
        end=end,
    )


def test_wrong_admitted_route_keeps_fixed_safe_failure(tmp_path, monkeypatch):
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    peer.sendall(body)
    envelope = _search_envelope(len(body))
    end = time.monotonic() + 5.0
    monkeypatch.setattr(
        hsrf,
        "_admit_online_route_request_fixed_end",
        lambda *a, **k: _bound_result(
            rob.OnlineRoute.ANSWER, REQUEST_ID, end, ANSWER_OPERATIONS
        ),
    )
    with pytest.raises(hsrf.ServingRequestHandoffRefused) as exc:
        _call(
            envelope, owner, _reader(_make_root(tmp_path / "policy")),
            end=end,
        )
    _refuse("route-mismatch", exc.value)
    owner.close()
    peer.close()


def test_wrong_identity_in_private_result_keeps_fixed_safe_failure(
    tmp_path, monkeypatch
):
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    peer.sendall(body)
    envelope = _search_envelope(len(body))
    end = time.monotonic() + 5.0
    monkeypatch.setattr(
        hsrf,
        "_admit_online_route_request_fixed_end",
        lambda *a, **k: _bound_result(
            rob.OnlineRoute.SEARCH, "another-request", end, SEARCH_OPERATIONS
        ),
    )
    with pytest.raises(hsrf.ServingRequestHandoffRefused) as exc:
        _call(
            envelope, owner, _reader(_make_root(tmp_path / "policy")),
            end=end,
        )
    _refuse("identity-mismatch", exc.value)
    owner.close()
    peer.close()


def test_wrong_end_in_private_result_keeps_fixed_safe_failure(
    tmp_path, monkeypatch
):
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    peer.sendall(body)
    envelope = _search_envelope(len(body))
    end = time.monotonic() + 5.0
    monkeypatch.setattr(
        hsrf,
        "_admit_online_route_request_fixed_end",
        lambda *a, **k: _bound_result(
            rob.OnlineRoute.SEARCH, REQUEST_ID, end + 1.0, SEARCH_OPERATIONS
        ),
    )
    with pytest.raises(hsrf.ServingRequestHandoffRefused) as exc:
        _call(
            envelope, owner, _reader(_make_root(tmp_path / "policy")),
            end=end,
        )
    _refuse("end-mismatch", exc.value)
    owner.close()
    peer.close()


class _NonPrimitiveField:
    def __init__(self):
        self.comparisons = []

    def __eq__(self, value):
        self.comparisons.append("equal")
        return True

    def __ne__(self, value):
        self.comparisons.append("different")
        return False


@pytest.mark.parametrize(
    ("field", "reason"),
    [
        ("request_id", "identity-mismatch"),
        ("end", "end-mismatch"),
        ("request", "result"),
        ("operation", "result"),
        ("foreign-request", "result"),
        ("foreign-operation", "result"),
    ],
)
def test_inconsistent_complete_admission_has_no_usable_handoff(
    field, reason, tmp_path, monkeypatch
):
    # The closed private result fields over a genuine owner
    # admission: the exact trusted identity and end primitives are
    # required before their comparisons, so a non-primitive field
    # keeps the fixed identity or end mismatch with no equality or
    # inequality comparison, and the exact nominal typed request
    # for the admitted route and the exact nominal typed operation
    # admission are required before success, so an unobservable or
    # foreign request or operation field keeps the fixed result
    # cause.  The nested policy verification stays with its existing
    # owner.
    actual = hsrf._admit_online_route_request_fixed_end
    non_primitive = _NonPrimitiveField()

    def perturbed_result(*args, **kwargs):
        result = actual(*args, **kwargs)
        if field in {"request", "operation"}:
            object.__delattr__(result, field)
            return result
        if field.startswith("foreign-"):
            return dataclasses.replace(
                result, **{field.removeprefix("foreign-"): object()}
            )
        return dataclasses.replace(result, **{field: non_primitive})

    monkeypatch.setattr(
        hsrf, "_admit_online_route_request_fixed_end", perturbed_result
    )
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    envelope = _search_envelope(len(body))
    end = time.monotonic() + 5.0
    with pytest.raises(hsrf.ServingRequestHandoffRefused) as exc:
        _call(envelope, owner, reader, prefix=body, end=end)
    _refuse(reason, exc.value)
    assert non_primitive.comparisons == []
    owner.close()
    peer.close()


# -- the handoff's own input admission ---------------------------------------


@pytest.mark.parametrize(
    "envelope", [None, "envelope", b"raw", 42, object(), {"route": "search"}]
)
def test_foreign_envelope_is_refused_fixed(envelope):
    owner, peer = _pair()
    with pytest.raises(hsrf.ServingRequestHandoffRefused) as exc:
        _call(envelope, owner, None)
    _refuse("envelope", exc.value)
    owner.close()
    peer.close()


@pytest.mark.parametrize(
    "request_id",
    ["", "r" * 129, 42, None, "\ud800", b"id"],
)
def test_wrong_request_identity_is_refused_fixed(request_id):
    # The body-free route: the handoff's own identity admission,
    # with zero search/answer admission.
    owner, peer = _pair()
    envelope = _envelope(hpe.HTTPRouteKind.READINESS)
    with pytest.raises(hsrf.ServingRequestHandoffRefused) as exc:
        _call(envelope, owner, None, request_id=request_id)
    _refuse("request-id", exc.value)
    owner.close()
    peer.close()


@pytest.mark.parametrize(
    "end", [0, 42, "5.0", float("inf"), float("nan")]
)
def test_wrong_end_is_refused_fixed(end):
    owner, peer = _pair()
    envelope = _envelope(hpe.HTTPRouteKind.READINESS)
    with pytest.raises(hsrf.ServingRequestHandoffRefused) as exc:
        _call(envelope, owner, None, end=end)
    _refuse("refused", exc.value)
    owner.close()
    peer.close()


def test_over_ceiling_end_is_refused_fixed(monkeypatch):
    # The over-ceiling end under a controlled clock: a definite
    # margin above the remaining whole-request ceiling, with clear
    # separation from the limit.
    monkeypatch.setattr(time, "monotonic", lambda: 100.0)
    owner, peer = _pair()
    envelope = _envelope(hpe.HTTPRouteKind.READINESS)
    with pytest.raises(hsrf.ServingRequestHandoffRefused) as exc:
        _call(envelope, owner, None, end=100.0 + 31.0)
    _refuse("refused", exc.value)
    owner.close()
    peer.close()


# -- entry frame discipline --------------------------------------------------


def _module_frames(exc_value):
    frames = []
    traceback = exc_value.__traceback__
    while traceback is not None:
        frame = traceback.tb_frame
        if frame.f_globals.get("__name__") == (
            "slaif_raggedized_helper.private_online_serving_request_handoff"
        ):
            frames.append(frame)
        traceback = traceback.tb_next
    return frames


def test_entry_keeps_no_supplied_prefix_reference_in_the_frames(
    tmp_path
):
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    owner, peer = _pair()
    owner.settimeout(1.25)
    prefix = b"p" * 32
    with pytest.raises(pbr.FixedBodyReadRefused) as exc:
        _call(
            _search_envelope(CEILING + 1), owner, reader, prefix=prefix
        )
    _refuse("body-length-exceeds-cap", exc.value)
    for frame in _module_frames(exc.value):
        assert "retained_prefix" not in frame.f_locals
    owner.close()
    peer.close()


# -- nominal field discipline at the entry ----------------------------------


def _body_free_envelope():
    return _envelope(hpe.HTTPRouteKind.READINESS)


@pytest.mark.parametrize(
    "envelope",
    [
        object.__new__(hpe.AdmittedHTTPEnvelope),
        dataclasses.replace(_body_free_envelope(), route="unassigned"),
        dataclasses.replace(_body_free_envelope(), method="POST"),
        dataclasses.replace(_body_free_envelope(), body_length=2),
    ],
)
def test_incomplete_or_inconsistent_nominal_envelope_has_fixed_outcome(
    envelope
):
    # The nominal envelope's owned fields are inspected field for
    # field before any lookup: an incomplete or inconsistent body-
    # free shape releases no usable result, with one fixed content-
    # free cause and no ordinary exception.
    owner, peer = _pair()
    with pytest.raises(hsrf.ServingRequestHandoffRefused) as exc:
        _call(envelope, owner, None)
    _refuse("envelope", exc.value)
    owner.close()
    peer.close()


def test_incomplete_nominal_route_result_has_fixed_outcome(monkeypatch):
    # A nominal route result whose owned fields are not observable
    # keeps the fixed safe failure: no ordinary exception escapes
    # the binding.
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    peer.sendall(body)
    envelope = _search_envelope(len(body))
    end = time.monotonic() + 5.0
    monkeypatch.setattr(
        hsrf,
        "_admit_online_route_request_fixed_end",
        lambda *a, **k: object.__new__(pra.OnlineRouteAdmission),
    )
    with pytest.raises(hsrf.ServingRequestHandoffRefused) as exc:
        _call(envelope, owner, object(), end=end)
    _refuse("result", exc.value)
    owner.close()
    peer.close()


def test_end_observed_at_handoff_creation_keeps_fixed_deadline(monkeypatch):
    # The final original-end observation belongs immediately before
    # release: a completion observed at the usable handoff value's
    # creation releases nothing, with the definite deadline refusal
    # raised outside the caught context.
    end = 108.0
    state = {"now": 100.0}
    actual = hsrf.ServingRequestHandoff

    def observed_creation(*args, **kwargs):
        result = actual(*args, **kwargs)
        state["now"] = end
        return result

    monkeypatch.setattr(
        hsrf, "time", types.SimpleNamespace(monotonic=lambda: state["now"])
    )
    monkeypatch.setattr(hsrf, "ServingRequestHandoff", observed_creation)
    owner, peer = _pair()
    envelope = _body_free_envelope()
    with pytest.raises(hsrf.ServingRequestHandoffRefused) as exc:
        _call(envelope, owner, None, end=end)
    _refuse(pooa._DEADLINE_EXPIRED, exc.value)
    owner.close()
    peer.close()
