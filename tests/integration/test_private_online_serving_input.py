"""Bounded private serving input owner witnesses (objective 014,
PAR-014-SERVING-INPUT-OWNER-A).

Offline and fully synthetic: every root is a private temporary
directory owned by the test, every stream is a test-owned connected
UNIX socketpair, and every head, body, declaration, ceiling and end
is generated here under one exact caller-owned monotonic end; the
test side wire emitter is an independent re-derivation of the typed
component grammar, so the composed route is never its own oracle.
Witnesses the positive owned socket-pair case reaching both real
phases with the same admitted envelope and original end, the exact
reviewed request reconstructed from prefix and remaining body, and
the application admitted once with one actual application owner
call, the ASCII case-insensitive scheme admission, the body-free
source span handoff keeping the admitted envelope and zero body
work with the exact usable supplied form left for the later source
owner, the absent authorization carried as the absent form, the
missing and unusable schemes and the incorrect supplied values and
body framing with fixed safe outcomes and zero policy work, the
established application admission order with the typed refusal
propagating unchanged and no separate policy capture, both phases
and the prospective return bound to the same original time
boundary, the phase handoff verification before creating outward
state with the retained module frames free of the collected bytes
and the retained handoff objects on the fixed exits, the same-read
buffered suffix retaining the following bytes beyond the admitted
consumed prefix for the enclosing owner, the consumed prefix count
required to equal the exact admitted count with the shifted
body-route counts and the positive body-free count refusing
fixed, the fixed refusal mapping re-issued under the entry's own
fixed safe message, the pre-io metadata refusals, the interruption
identity propagation with the original stream state, and the fault
and refusal fixtures keeping the retained module frames free of
the supplied value and the collected wire bytes.  Baseline NOT_RUN.
DHA NONE.
"""

from __future__ import annotations

import dataclasses
import hashlib
import inspect
import json
import logging
import os
import socket
import sys
import threading
import time
import types
from concurrent.futures import Future
from contextlib import ExitStack
from pathlib import Path

import pytest

from slaif_raggedized_helper import private_online_http_envelope as hpe
from slaif_raggedized_helper import private_online_http_request_head as hrh
from slaif_raggedized_helper import private_online_operation_admission as pooa
from slaif_raggedized_helper import private_online_refusal_wire as refusal_wire
from slaif_raggedized_helper import private_online_request_body as rob
from slaif_raggedized_helper import private_online_route_admission as pra
from slaif_raggedized_helper import private_policy_capture as capture
from slaif_raggedized_helper import private_policy_request as ppr
from slaif_raggedized_helper import private_online_serving_request_handoff as hsrf
from slaif_raggedized_helper import private_online_serving_input as sio
from slaif_raggedized_helper import supplied_policy as sp
from slaif_raggedized_helper import supplied_policy_wire as spw

MODULE = "slaif_raggedized_helper.private_online_serving_input"
_SAFE_MESSAGE = "serving input refused"
CEILING = 4096
HEAD_BOUND = 8192
READ_BOUND = 1024
REQUEST_ID = "synthetic-request-014"
_MAX_RESULT_COUNT = 2
_MODES = frozenset({"hybrid"})
_LANGUAGES = frozenset({"en"})
_UNSET = object()

# The bounded policy fixture: the exact test-side wire emitter of
# the reviewed operation admission evidence.
_KIND = "slaif-current-policy-selection-v1"
_SELECTION = "current-policy.json"
_MAGIC = b"slaif-supplied-policy-view-v1\n"
SUPPLIED = b"synthetic-supp-bytes-" + b"a" * 22  # exactly 43
AUTH = b"Bearer " + SUPPLIED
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


def _make_root(directory, operations=SEARCH_OPERATIONS, generation=1, *, payload=None):
    directory = Path(directory)
    directory.mkdir(mode=0o700)
    os.chmod(str(directory), 0o700)
    if payload is None:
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


def _head(method, target, fields):
    raw = (method + " " + target + " HTTP/1.1\r\n").encode("ascii")
    for name, value in fields:
        raw += name + b": " + value + b"\r\n"
    return raw + b"\r\n"


def _search_head(body, auth=AUTH, content_length=_UNSET):
    fields = [(b"Host", b"synthetic-014")]
    if auth is not None:
        fields.append((b"Authorization", auth))
    if content_length is _UNSET:
        content_length = len(body)
    if content_length is not None:
        fields.append((b"Content-Length", str(content_length).encode()))
    return _head("POST", "/v1/search", fields)


def _answer_head(body, auth=AUTH):
    fields = [
        (b"Host", b"synthetic-014"),
        (b"Authorization", auth),
        (b"Content-Length", str(len(body)).encode("ascii")),
    ]
    return _head("POST", "/v1/answer", fields)


def _call(
    stream,
    reader,
    *,
    end=None,
    head_bound=HEAD_BOUND,
    read_bound=READ_BOUND,
    ceiling=CEILING,
    request_id=REQUEST_ID,
):
    return sio.read_online_serving_input(
        stream,
        end=time.monotonic() + 5.0 if end is None else end,
        head_bound_bytes=head_bound,
        read_bound_bytes=read_bound,
        body_ceiling_bytes=ceiling,
        request_id=request_id,
        reader=reader,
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


def _peer_run(fn):
    def _run():
        try:
            fn()
        except OSError:
            pass

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()
    return thread


def _pending(stream):
    import select as _select

    ready, _, _ = _select.select([stream], [], [], 0)
    return bool(ready)


def _module_frames(exc):
    seen = []
    tb = exc.__traceback__
    while tb is not None:
        if tb.tb_frame.f_globals.get("__name__") == MODULE:
            seen.extend(tb.tb_frame.f_locals.values())
        tb = tb.tb_next
    return seen


# -- fixed vocabulary, refusal shape and API surface -------------------------


def test_public_api_surface():
    assert sio.__all__ == [
        "ServingInputHandoff",
        "ServingInputRefused",
        "SERVING_INPUT_REASONS",
        "read_online_serving_input",
    ]
    assert sio.SERVING_INPUT_REASONS == (
        "stream",
        "bound",
        "refused",
        "online-operation-deadline-expired",
        "head-incomplete",
        "head-oversized",
        "request-line",
        "field-syntax",
        "transfer-framing",
        "continuation",
        "authorization",
        "read-refused",
        "body-ceiling",
        "unknown-method",
        "malformed-target",
        "unknown-route",
        "method-not-allowed",
        "body-framing-missing",
        "body-framing-ambiguous",
        "body-length-exceeds-cap",
        "unexpected-body",
        "envelope",
        "ceiling",
        "short-read",
        "request-id",
        "result",
        "route-mismatch",
        "identity-mismatch",
        "end-mismatch",
        "scheme",
        "supplied-value",
    )
    params = list(
        inspect.signature(sio.read_online_serving_input).parameters
    )
    assert params == [
        "stream",
        "end",
        "head_bound_bytes",
        "read_bound_bytes",
        "body_ceiling_bytes",
        "request_id",
        "reader",
        "max_result_count",
        "supported_retrieval_modes",
        "supported_response_languages",
    ]


def test_refusal_carries_no_chain():
    exc = sio.ServingInputRefused("scheme")
    assert str(exc) == _SAFE_MESSAGE
    assert exc.reason == "scheme"
    assert exc.__cause__ is None
    assert exc.__context__ is None
    with pytest.raises(ValueError):
        sio.ServingInputRefused("not-a-cause")


def test_result_repr_is_redacted():
    envelope = hpe.AdmittedHTTPEnvelope(
        route=hpe.HTTPRouteKind.SEARCH,
        method="POST",
        revision_id=None,
        span_id=None,
        image_id=None,
        body_length=5,
    )
    handoff = sio.ServingInputHandoff(
        envelope=envelope,
        end=1.0,
        route_admission=None,
        consumed_prefix_bytes=0,
        supplied_form=b"SECRET-FORM-MARKER",
        unconsumed_suffix=b"",
    )
    assert repr(handoff) == "ServingInputHandoff(<redacted>)"
    assert "SECRET-FORM-MARKER" not in repr(handoff)
    with pytest.raises(Exception):
        handoff.end = 2.0


# -- the positive owned socket-pair case --------------------------------------


def test_positive_search_reaches_both_phases_and_admits_once(
    tmp_path, monkeypatch
):
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    trailing = b"after-body"
    head = _search_head(body)
    # The request line, the fields and the head terminator are each
    # split across reads, the exact body prefix arrives in the same
    # read as the terminator, and the remaining body and the bytes
    # beyond the current request arrive afterwards.
    cut = len(body) // 2
    fragments = [
        b"POST /v1/se",
        b"arch HTTP/1.1\r\nHost: synthetic-014\r\nAuthoriz",
        b"ation: Bearer " + SUPPLIED + b"\r\nContent-L",
        b"ength: " + str(len(body)).encode("ascii") + b"\r\n\r\n"
        + body[:cut],
        body[cut:],
        trailing,
    ]
    assert b"".join(fragments) == head + body + trailing

    def _split():
        for fragment in fragments:
            peer.sendall(fragment)
            time.sleep(0.06)

    thread = _peer_run(_split)
    end = time.monotonic() + 5.0
    result = _call(owner, reader, end=end)
    thread.join(timeout=5.0)
    # The same admitted envelope and the same original end.
    assert result.envelope.route is hpe.HTTPRouteKind.SEARCH
    assert result.envelope.method == "POST"
    assert result.envelope.body_length == len(body)
    assert result.end == end
    # The exact reviewed request reconstructed from the prefix and
    # the remaining body.
    assert result.route_admission is not None
    assert result.route_admission.route is rob.OnlineRoute.SEARCH
    assert result.route_admission.request_id == REQUEST_ID
    assert result.route_admission.end == end
    request = result.route_admission.request
    assert request.question == "what is the retained source"
    assert request.corpus_ids == ("corpus-a",)
    assert request.limit == 2
    assert request.retrieval_mode == "hybrid"
    operation = result.route_admission.operation
    assert type(operation) is pooa.OnlineOperationAdmission
    assert operation.required_operations == SEARCH_OPERATIONS
    assert type(operation.admission) is ppr.PolicyRequestAdmission
    # The exact converted supplied form carried on the result.
    assert result.supplied_form == SUPPLIED
    # The bounded consumed prefix count: the declared part of the
    # same-read prefix, with nothing beyond it retained in the
    # same read.
    assert result.consumed_prefix_bytes == cut
    assert result.unconsumed_suffix == b""
    # One actual application owner call under the unchanged end.
    assert counts["entry"] == 1
    assert counts["entry_ends"] == [end]
    assert counts["capture"] == 1
    assert counts["read_selection"] == 1
    assert counts["admit"] == 1
    assert counts["match"] == 1
    # The owner's exact prior socket state is restored once, and
    # the owner retains the bytes beyond the current request and
    # owns the close.
    assert owner.gettimeout() == 1.25
    assert owner.recv(len(trailing)) == trailing
    owner.close()
    peer.close()


def test_positive_answer_route_admits_once_with_the_answer_tuple(
    tmp_path, monkeypatch
):
    root = _make_root(tmp_path / "policy", ANSWER_OPERATIONS)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _answer_body()
    peer.sendall(_answer_head(body) + body)
    end = time.monotonic() + 5.0
    result = _call(owner, reader, end=end)
    assert result.envelope.route is hpe.HTTPRouteKind.ANSWER
    assert result.end == end
    assert result.unconsumed_suffix == b""
    assert result.route_admission.route is rob.OnlineRoute.ANSWER
    assert result.route_admission.end == end
    assert result.supplied_form == SUPPLIED
    request = result.route_admission.request
    assert request.question == "what is the retained source"
    assert request.response_language == "en"
    operation = result.route_admission.operation
    assert operation.required_operations == ANSWER_OPERATIONS
    assert counts["entry"] == 1
    assert counts["entry_ends"] == [end]
    assert counts["capture"] == 1
    assert counts["read_selection"] == 1
    assert counts["admit"] == 1
    assert counts["match"] == 1
    owner.close()
    peer.close()


def test_overlapping_private_inputs_keep_request_bindings_and_diagnostics_separate(
    tmp_path, monkeypatch, caplog, capfd
):
    supplied = (b"synthetic-overlap-alpha-" + b"a" * 19, b"synthetic-overlap-beta-" + b"b" * 20)
    principal_ids = ("overlap-principal-alpha", "overlap-principal-beta")
    grants = (("answer", *SEARCH_OPERATIONS), SEARCH_OPERATIONS)
    corpora = ("overlap-corpus-alpha", "overlap-corpus-beta")
    labels = ("overlap-label-alpha", "overlap-label-beta")
    request_ids = ("overlap-server-alpha", "overlap-server-beta")
    questions = ("synthetic overlap question alpha", "synthetic overlap question beta")
    payload = encode_policy(
        [
            (principal_id, hashlib.sha256(raw).digest(), ops, (corpus,), (), (label,))
            for principal_id, raw, ops, corpus, label in zip(
                principal_ids, supplied, grants, corpora, labels, strict=True
            )
        ],
        [(DOC_ID, [(REVISION_ID, SCOPE_DIGEST)])],
    )
    reader = _reader(_make_root(tmp_path / "policy", payload=payload))
    bodies = [
        json.dumps({"question": question, "corpus_ids": [corpus], "limit": limit}).encode()
        for limit, (question, corpus) in enumerate(zip(questions, corpora, strict=True), 1)
    ]
    auth = [b"Bearer " + raw for raw in supplied]
    refused_id = "overlap-server-refused"
    refused_question = "synthetic overlap refused question"
    refused_body = json.dumps({"question": refused_question, "corpus_ids": [corpora[1]]}).encode()

    alpha_observed = threading.Event()
    release_alpha = threading.Event()
    calling_thread = threading.current_thread()
    read_selection = reader.read_selection

    def observe_selection(*, deadline_ms):
        selection = read_selection(deadline_ms=deadline_ms)
        if threading.current_thread() is not calling_thread:
            # Alpha has reached its genuine post-match reread. The reader
            # has released its own guard while the admission is still open.
            alpha_observed.set()
            if not release_alpha.wait(timeout=8):
                raise TimeoutError("overlap fixture gate expired")
        return selection

    monkeypatch.setattr(reader, "read_selection", observe_selection)
    caplog.set_level(logging.DEBUG)
    with ExitStack() as sockets:
        owners = []
        for wire in (
            _search_head(bodies[0], auth[0]) + bodies[0],
            _search_head(bodies[1], auth[1]) + bodies[1],
            _answer_head(refused_body, auth[1]) + refused_body,
        ):
            owner, peer = _pair()
            owners.append(sockets.enter_context(owner))
            sockets.enter_context(peer)
            peer.settimeout(1.25)
            peer.sendall(wire)

        start = time.monotonic()
        ends = (start + 12.0, start + 13.0)
        alpha_result = Future()

        def read_alpha():
            try:
                alpha_result.set_result(
                    _call(owners[0], reader, end=ends[0], request_id=request_ids[0])
                )
            except BaseException as error:
                alpha_result.set_exception(error)

        alpha = threading.Thread(target=read_alpha, daemon=True)
        alpha.start()
        try:
            assert alpha_observed.wait(timeout=5), "alpha did not reach the policy reread"
            beta = _call(owners[1], reader, end=ends[1], request_id=request_ids[1])
            with pytest.raises(pra.OnlineRouteRefused) as exc:
                _call(owners[2], reader, end=start + 14.0, request_id=refused_id)
            assert beta.route_admission.operation.admission.recheck(deadline_ms=1000)
            assert not alpha_result.done()
        finally:
            release_alpha.set()
            alpha.join(timeout=5)
            assert not alpha.is_alive(), "alpha did not leave the serving-input call"
        results = (alpha_result.result(timeout=0), beta)

    refusal = exc.value
    assert str(refusal) == "online route request refused"
    assert (refusal.reason, refusal.field) == ("online-operation-denied", None)
    assert refusal.__cause__ is refusal.__context__ is None
    projected = refusal_wire.project_route_refusal(refusal, refused_id)
    document = refusal_wire.render_refusal_document(projected, refused_id, CEILING)
    assert type(document) is refusal_wire.RefusalDocument
    assert document.status == 403
    assert json.loads(document.body) == {
        "code": "operation-denied", "message": "request refused", "request_id": refused_id,
    }

    diagnostics = [str(refusal), repr(refusal), repr(projected), document.body.decode()]
    routes = [result.route_admission for result in results]
    bindings = [route.operation.admission for route in routes]
    assert results[0] is not results[1]
    assert routes[0] is not routes[1]
    assert routes[0].request is not routes[1].request
    assert routes[0].operation is not routes[1].operation
    assert bindings[0] is not bindings[1]
    assert bindings[0].policy_id == bindings[1].policy_id
    assert bindings[0].selection.selection_bytes == bindings[1].selection.selection_bytes
    for index, (result, route, binding) in enumerate(zip(results, routes, bindings, strict=True)):
        assert result.envelope.route is hpe.HTTPRouteKind.SEARCH
        assert result.envelope.body_length == len(bodies[index])
        assert result.end == route.end == binding._end == ends[index]
        assert result.supplied_form == supplied[index]
        assert result.unconsumed_suffix == b""
        assert route.route is rob.OnlineRoute.SEARCH
        assert route.request_id == request_ids[index]
        assert route.request.question == questions[index]
        assert route.request.corpus_ids == (corpora[index],)
        assert route.request.limit == index + 1
        assert route.operation.required_operations == SEARCH_OPERATIONS
        assert type(binding) is ppr.PolicyRequestAdmission
        assert binding.principal_id == principal_ids[index]
        assert binding.operations == grants[index]
        assert binding.grants.corpora == (corpora[index],)
        assert binding.grants.labels == (labels[index],)
        assert binding._reader is reader
        assert binding.recheck(deadline_ms=1000)
        diagnostics.extend((repr(result), repr(route), repr(route.operation), repr(binding)))

    streams = capfd.readouterr()
    diagnostics.extend((streams.out, streams.err, caplog.text))
    diagnostics.extend(repr(vars(record)) for record in caplog.records)
    markers = (*questions, refused_question, *principal_ids, *corpora, *labels,
               *(raw.decode("ascii") for raw in supplied))
    assert all(marker not in surface for marker in markers for surface in diagnostics)


def test_body_free_source_span_handoff_leaves_the_usable_supplied_form(
    tmp_path, monkeypatch
):
    counts = _counts()
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, counts)
    revision = "sha256:" + "ab" * 32
    span = "cd" * 32
    target = "/v1/sources/%s/spans/%s" % (revision, span)
    owner, peer = _pair()
    owner.settimeout(1.25)
    peer.sendall(_head("GET", target, [(b"Authorization", AUTH)]))
    end = time.monotonic() + 5.0
    result = _call(owner, reader, end=end)
    # The admitted envelope under the same end with zero body work
    # and zero search/answer admission.
    assert result.envelope.route is hpe.HTTPRouteKind.RETAINED_SPAN
    assert result.envelope.revision_id == revision
    assert result.envelope.span_id == span
    assert result.envelope.body_length is None
    assert result.end == end
    assert result.route_admission is None
    assert result.consumed_prefix_bytes == 0
    assert result.unconsumed_suffix == b""
    # The exact usable supplied form is left for the later source
    # owner, whose current source-policy cut remains separately
    # owned.
    assert result.supplied_form == SUPPLIED
    assert counts["entry"] == 0
    assert counts["capture"] == 0
    assert counts["read_selection"] == 0
    assert counts["admit"] == 0
    assert counts["match"] == 0
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


def test_body_free_readiness_without_authorization_carries_the_absent_form(
    tmp_path, monkeypatch
):
    counts = _counts()
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    peer.sendall(_head("GET", "/readyz", []))
    end = time.monotonic() + 5.0
    result = _call(owner, reader, end=end)
    assert result.envelope.route is hpe.HTTPRouteKind.READINESS
    assert result.end == end
    assert result.route_admission is None
    assert result.consumed_prefix_bytes == 0
    assert result.unconsumed_suffix == b""
    # The absent authorization is carried as the absent form.
    assert result.supplied_form is None
    assert counts["entry"] == 0
    assert counts["match"] == 0
    owner.close()
    peer.close()


def test_scheme_admitted_by_its_ascii_case_insensitive_value(
    tmp_path, monkeypatch
):
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    peer.sendall(_search_head(body, auth=b"bEaReR " + SUPPLIED) + body)
    end = time.monotonic() + 5.0
    result = _call(owner, reader, end=end)
    # The scheme is admitted by its ASCII case-insensitive value,
    # and the exact supplied bytes after the single separator are
    # preserved.
    assert result.supplied_form == SUPPLIED
    assert result.route_admission.route is rob.OnlineRoute.SEARCH
    assert counts["entry"] == 1
    assert counts["match"] == 1
    owner.close()
    peer.close()


# -- the narrow conversion: schemes and supplied values -----------------------


@pytest.mark.parametrize(
    "auth",
    [
        b"Token " + SUPPLIED,
        b"BEARER" + SUPPLIED,
        SUPPLIED,
        b"b earer " + SUPPLIED,
    ],
)
def test_unusable_scheme_is_refused_fixed(auth, tmp_path, monkeypatch):
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    peer.sendall(_search_head(body, auth=auth) + body)
    with pytest.raises(sio.ServingInputRefused) as exc:
        _call(owner, reader)
    _refuse("scheme", exc.value)
    # No policy work: the conversion precedes the handoff phase.
    assert counts["entry"] == 0
    assert counts["capture"] == 0
    assert counts["read_selection"] == 0
    assert counts["admit"] == 0
    assert counts["match"] == 0
    owner.close()
    peer.close()


def test_missing_authorization_on_the_search_route_keeps_the_established_admission(
    tmp_path, monkeypatch
):
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    peer.sendall(_search_head(body, auth=None) + body)
    end = time.monotonic() + 5.0
    with pytest.raises(pra.OnlineRouteRefused) as exc:
        _call(owner, reader, end=end)
    # The application admission's typed refusal propagates
    # unchanged, preserving the existing application admission
    # order with no separate policy capture.
    assert type(exc.value) is pra.OnlineRouteRefused
    assert str(exc.value) == "online route request refused"
    assert exc.value.reason == pooa._UNAUTHENTICATED
    assert counts["entry"] == 1
    assert counts["entry_ends"] == [end]
    assert counts["capture"] == 1
    assert counts["match"] == 1
    owner.close()
    peer.close()


@pytest.mark.parametrize(
    "auth",
    [
        b"Bearer " + b"a" * 42,
        b"Bearer " + b"b" * 257,
        b"Bearer " + b"synthetic-supp-bytes-" + b"a" * 21 + b"+",
    ],
)
def test_incorrect_supplied_value_is_refused_fixed(auth, tmp_path, monkeypatch):
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    peer.sendall(_search_head(body, auth=auth) + body)
    with pytest.raises(sio.ServingInputRefused) as exc:
        _call(owner, reader)
    _refuse("supplied-value", exc.value)
    # No policy work: the conversion precedes the handoff phase.
    assert counts["entry"] == 0
    assert counts["capture"] == 0
    assert counts["match"] == 0
    owner.close()
    peer.close()


# -- the existing fixed refusal mapping ---------------------------------------


def test_missing_body_framing_is_refused_fixed(tmp_path, monkeypatch):
    counts = _counts()
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    peer.sendall(
        _head(
            "POST",
            "/v1/search",
            [
                (b"Host", b"synthetic-014"),
                (b"Authorization", AUTH),
            ],
        )
    )
    with pytest.raises(sio.ServingInputRefused) as exc:
        _call(owner, reader)
    _refuse("body-framing-missing", exc.value)
    assert counts["entry"] == 0
    assert counts["match"] == 0
    owner.close()
    peer.close()


def test_ambiguous_body_framing_is_refused_fixed(tmp_path, monkeypatch):
    counts = _counts()
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    body = _search_body()
    peer.sendall(
        _head(
            "POST",
            "/v1/search",
            [
                (b"Host", b"synthetic-014"),
                (b"Authorization", AUTH),
                (b"Content-Length", str(len(body)).encode("ascii")),
                (b"Content-Length", str(len(body)).encode("ascii")),
            ],
        )
    )
    with pytest.raises(sio.ServingInputRefused) as exc:
        _call(owner, reader)
    _refuse("body-framing-ambiguous", exc.value)
    assert counts["entry"] == 0
    assert counts["match"] == 0
    owner.close()
    peer.close()


def test_declared_above_ceiling_is_refused_fixed(tmp_path, monkeypatch):
    counts = _counts()
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    declared = CEILING + 1
    peer.sendall(
        _head(
            "POST",
            "/v1/search",
            [
                (b"Host", b"synthetic-014"),
                (b"Authorization", AUTH),
                (b"Content-Length", str(declared).encode("ascii")),
            ],
        )
    )
    with pytest.raises(sio.ServingInputRefused) as exc:
        _call(owner, reader)
    _refuse("body-length-exceeds-cap", exc.value)
    assert counts["entry"] == 0
    assert counts["match"] == 0
    owner.close()
    peer.close()


def test_premature_eof_keeps_the_fixed_short_read(tmp_path, monkeypatch):
    counts = _counts()
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    peer.sendall(_search_head(body) + body[:10])
    peer.close()
    with pytest.raises(sio.ServingInputRefused) as exc:
        _call(owner, reader)
    _refuse("short-read", exc.value)
    # No policy work before complete eligible body admission.
    assert counts["entry"] == 0
    assert counts["capture"] == 0
    assert counts["read_selection"] == 0
    assert counts["admit"] == 0
    assert counts["match"] == 0
    owner.close()


def test_application_refusal_propagates_unchanged(tmp_path, monkeypatch):
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    raw = b"not a json object"
    peer.sendall(_search_head(raw) + raw)
    with pytest.raises(pra.OnlineRouteRefused) as exc:
        _call(owner, reader)
    # The application admission's typed refusal propagates
    # unchanged: not re-issued under this entry's fixed safe
    # message.
    assert type(exc.value) is pra.OnlineRouteRefused
    assert str(exc.value) == "online route request refused"
    assert exc.value.reason == "malformed"
    assert counts["entry"] == 1
    assert counts["match"] == 0
    # The fault fixture: the retained module frames stay free of
    # the supplied value and the collected wire bytes.
    for value in _module_frames(exc.value):
        if type(value) is bytes:
            assert SUPPLIED not in value
            assert AUTH not in value
            assert raw not in value
        if type(value) is str:
            assert SUPPLIED.decode("ascii") not in value
    owner.close()
    peer.close()


# -- the same original time boundary ------------------------------------------


def test_expired_end_at_entry_refuses_deadline_before_any_io(
    tmp_path, monkeypatch
):
    counts = _counts()
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    body = _search_body()
    peer.sendall(_search_head(body) + body)
    with pytest.raises(sio.ServingInputRefused) as exc:
        _call(owner, reader, end=time.monotonic() - 1.0)
    _refuse(pooa._DEADLINE_EXPIRED, exc.value)
    assert counts["entry"] == 0
    assert counts["match"] == 0
    owner.close()
    peer.close()


def test_end_crossed_between_the_two_phases_refuses_deadline(
    tmp_path, monkeypatch
):
    # The original end crossed after the head phase completed and
    # before the handoff's end re-admission: the definite deadline
    # refusal, re-issued under this entry's fixed safe message,
    # with no application admission work.
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    real = time.monotonic
    fake = {"now": real()}
    monkeypatch.setattr(time, "monotonic", lambda: fake["now"])
    end = fake["now"] + 0.5
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    real_convert = sio._convert_supplied_form

    def crossing_convert(authorization):
        form = real_convert(authorization)
        # The end crossed after the head phase completed.
        fake["now"] = fake["now"] + 0.6
        return form

    monkeypatch.setattr(sio, "_convert_supplied_form", crossing_convert)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    peer.sendall(_search_head(body) + body)
    with pytest.raises(sio.ServingInputRefused) as exc:
        _call(owner, reader, end=end)
    _refuse(pooa._DEADLINE_EXPIRED, exc.value)
    assert counts["entry"] == 0
    assert counts["capture"] == 0
    assert counts["match"] == 0
    owner.close()
    peer.close()


def test_end_observed_at_input_creation_keeps_fixed_deadline(
    tmp_path, monkeypatch
):
    # The final original-end observation belongs immediately before
    # release: a completion observed at the prospective return's
    # creation releases nothing, with the definite deadline refusal
    # raised outside the caught context.
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    peer.sendall(_search_head(body) + body)
    end = time.monotonic() + 5.0
    state = {"now": time.monotonic()}
    actual = sio.ServingInputHandoff

    def observed_creation(*args, **kwargs):
        result = actual(*args, **kwargs)
        state["now"] = end
        return result

    monkeypatch.setattr(
        sio, "time", types.SimpleNamespace(monotonic=lambda: state["now"])
    )
    monkeypatch.setattr(sio, "ServingInputHandoff", observed_creation)
    with pytest.raises(sio.ServingInputRefused) as exc:
        _call(owner, reader, end=end)
    _refuse(pooa._DEADLINE_EXPIRED, exc.value)
    # The application admission ran once under the unchanged end,
    # but no usable return was released.
    assert counts["entry"] == 1
    assert counts["entry_ends"] == [end]
    assert counts["match"] == 1
    owner.close()
    peer.close()


# -- the phase handoff verification before outward state ----------------------


def _search_envelope(body_length):
    return hpe.AdmittedHTTPEnvelope(
        route=hpe.HTTPRouteKind.SEARCH,
        method="POST",
        revision_id=None,
        span_id=None,
        image_id=None,
        body_length=body_length,
    )


@pytest.mark.parametrize(
    "head",
    [
        object(),
        hrh.HTTPRequestHeadHandoff(
            envelope=_search_envelope(5),
            request_input=hrh.HTTPRequestInput("POST", "/v1/search", ("5",)),
            authorization=b"SECRET-PHASE-END-AUTH",
            buffered_suffix=b"SECRET-PHASE-END-SUFFIX",
            end=123.0,
        ),
    ],
)
def test_foreign_head_handoff_has_no_usable_input(monkeypatch, head):
    def fake_head(stream, **kwargs):
        return head

    monkeypatch.setattr(sio, "read_online_http_request_head", fake_head)
    owner, peer = _pair()
    end = time.monotonic() + 5.0
    with pytest.raises(sio.ServingInputRefused) as exc:
        _call(owner, object(), end=end)
    _refuse("refused", exc.value)
    # The fixed refusal's retained module frames keep no
    # collected bytes and no retained head handoff object.
    for value in _module_frames(exc.value):
        assert type(value) is not hrh.HTTPRequestHeadHandoff
        if type(value) is bytes:
            assert b"SECRET-PHASE-END-AUTH" not in value
            assert b"SECRET-PHASE-END-SUFFIX" not in value
        if type(value) is str:
            assert "SECRET-PHASE-END-AUTH" not in value
            assert "SECRET-PHASE-END-SUFFIX" not in value
    owner.close()
    peer.close()


@pytest.mark.parametrize(
    "perturb",
    ["foreign-type", "different-end", "different-envelope", "uninitialized"],
)
def test_perturbed_handoff_result_has_no_usable_input(
    tmp_path, monkeypatch, perturb
):
    def perturbed_handoff(envelope, stream, retained_prefix=b"", **kwargs):
        if perturb == "foreign-type":
            return object()
        if perturb == "different-end":
            return hsrf.ServingRequestHandoff(
                envelope, kwargs["end"] + 1.0, None, 0
            )
        if perturb == "different-envelope":
            other = dataclasses.replace(envelope, body_length=0)
            return hsrf.ServingRequestHandoff(other, kwargs["end"], None, 0)
        return object.__new__(hsrf.ServingRequestHandoff)

    monkeypatch.setattr(sio, "handoff_accepted_request", perturbed_handoff)
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    peer.sendall(_search_head(body) + body)
    end = time.monotonic() + 5.0
    with pytest.raises(sio.ServingInputRefused) as exc:
        _call(owner, reader, end=end)
    _refuse("refused", exc.value)
    assert counts["entry"] == 0
    # The fixed refusal's retained module frames keep no
    # collected bytes and no retained phase handoff object.
    for value in _module_frames(exc.value):
        assert type(value) is not hrh.HTTPRequestHeadHandoff
        assert type(value) is not hsrf.ServingRequestHandoff
        if type(value) is bytes:
            assert SUPPLIED not in value
            assert AUTH not in value
            assert body not in value
        if type(value) is str:
            assert SUPPLIED.decode("ascii") not in value
    owner.close()
    peer.close()


@pytest.mark.parametrize("shift", [-1, 1])
def test_shifted_consumed_count_on_the_body_route_is_refused(
    shift, tmp_path, monkeypatch
):
    # A consumed prefix count that stays inside the buffered
    # suffix but is not the exact lesser of the admitted declared
    # body size and the buffered suffix size releases no usable
    # result.
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)

    def shifted_handoff(envelope, stream, retained_prefix=b"", **kwargs):
        expected = min(envelope.body_length, len(retained_prefix))
        return hsrf.ServingRequestHandoff(
            envelope, kwargs["end"], None, expected + shift
        )

    monkeypatch.setattr(sio, "handoff_accepted_request", shifted_handoff)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    trailing = b"shift-count-following-bytes"
    wire = _search_head(body) + body + trailing
    assert len(wire) < READ_BOUND
    peer.sendall(wire)
    end = time.monotonic() + 5.0
    with pytest.raises(sio.ServingInputRefused) as exc:
        _call(owner, reader, end=end)
    _refuse("refused", exc.value)
    assert counts["entry"] == 0
    # The fixed refusal's retained module frames keep no
    # collected bytes and no retained phase handoff object.
    for value in _module_frames(exc.value):
        assert type(value) is not hrh.HTTPRequestHeadHandoff
        assert type(value) is not hsrf.ServingRequestHandoff
        if type(value) is bytes:
            assert SUPPLIED not in value
            assert AUTH not in value
            assert body not in value
        if type(value) is str:
            assert SUPPLIED.decode("ascii") not in value
    owner.close()
    peer.close()


def test_positive_consumed_count_on_a_body_free_route_is_refused(
    tmp_path, monkeypatch
):
    # A body-free handoff keeps zero consumed bytes: a positive
    # count that stays inside the buffered suffix releases no
    # usable result.
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)

    def positive_handoff(envelope, stream, retained_prefix=b"", **kwargs):
        assert envelope.body_length is None
        return hsrf.ServingRequestHandoff(
            envelope, kwargs["end"], None, 1
        )

    monkeypatch.setattr(sio, "handoff_accepted_request", positive_handoff)
    owner, peer = _pair()
    owner.settimeout(1.25)
    following = b"body-free-following-bytes"
    peer.sendall(_head("GET", "/readyz", []) + following)
    end = time.monotonic() + 5.0
    with pytest.raises(sio.ServingInputRefused) as exc:
        _call(owner, reader, end=end)
    _refuse("refused", exc.value)
    assert counts["entry"] == 0
    # The fixed refusal's retained module frames keep no
    # collected bytes and no retained phase handoff object.
    for value in _module_frames(exc.value):
        assert type(value) is not hrh.HTTPRequestHeadHandoff
        assert type(value) is not hsrf.ServingRequestHandoff
        if type(value) is bytes:
            assert following not in value
    owner.close()
    peer.close()


# -- the pre-io metadata refusals ----------------------------------------------


@pytest.mark.parametrize("stream", [None, "stream", b"raw", 42, object()])
def test_foreign_stream_is_refused_fixed(stream):
    owner, peer = _pair()
    with pytest.raises(sio.ServingInputRefused) as exc:
        _call(stream, object())
    _refuse("stream", exc.value)
    owner.close()
    peer.close()


@pytest.mark.parametrize(
    "head_bound,read_bound,ceiling,reason",
    [
        (0, READ_BOUND, CEILING, "bound"),
        (HEAD_BOUND, 0, CEILING, "bound"),
        (sys.maxsize + 1, READ_BOUND, CEILING, "bound"),
        ("8192", READ_BOUND, CEILING, "bound"),
        (HEAD_BOUND, READ_BOUND, 0, "body-ceiling"),
        (HEAD_BOUND, READ_BOUND, sys.maxsize + 1, "body-ceiling"),
    ],
)
def test_foreign_bound_and_ceiling_metadata_are_refused_fixed(
    head_bound, read_bound, ceiling, reason
):
    owner, peer = _pair()
    with pytest.raises(sio.ServingInputRefused) as exc:
        _call(
            owner, object(),
            head_bound=head_bound, read_bound=read_bound, ceiling=ceiling,
        )
    _refuse(reason, exc.value)
    owner.close()
    peer.close()


@pytest.mark.parametrize(
    "end",
    ["end", 42, float("inf"), float("-inf"), "over-ceiling"],
)
def test_foreign_end_metadata_is_refused_fixed(end):
    owner, peer = _pair()
    if end == "over-ceiling":
        # One finite end far beyond the remaining whole-request
        # ceiling: the fixed generic refused cause.
        end = time.monotonic() + 3600.0
    with pytest.raises(sio.ServingInputRefused) as exc:
        _call(owner, object(), end=end)
    _refuse("refused", exc.value)
    owner.close()
    peer.close()


# -- the fault and interruption fixtures ---------------------------------------


def test_interruption_propagates_by_identity_and_cleans_the_frames(
    tmp_path, monkeypatch
):
    # The non-Exception interruption during the conversion
    # propagates by identity, the original stream state is
    # preserved, and the retained module frames stay free of the
    # supplied value and the collected wire bytes.
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    peer.sendall(_search_head(body) + body)
    marker = GeneratorExit()

    def interrupted(authorization):
        raise marker

    monkeypatch.setattr(sio, "_convert_supplied_form", interrupted)
    with pytest.raises(GeneratorExit) as exc:
        _call(owner, reader)
    # The identity propagation of the non-Exception interruption.
    assert exc.value is marker
    # The original stream state: the owner's timeout is preserved.
    assert owner.gettimeout() == 1.25
    # The retained module frames stay free of the supplied value
    # and the collected wire bytes.
    for value in _module_frames(exc.value):
        if type(value) is bytes:
            assert SUPPLIED not in value
            assert AUTH not in value
            assert body not in value
        if type(value) is str:
            assert SUPPLIED.decode("ascii") not in value
    owner.close()
    peer.close()


@pytest.mark.parametrize("case", ["scheme", "supplied-value", "short-read"])
def test_refusal_keeps_no_supplied_material_in_the_module_frames(
    case, tmp_path, monkeypatch
):
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    if case == "scheme":
        peer.sendall(_search_head(body, auth=b"Token " + SUPPLIED) + body)
        reason = "scheme"
    elif case == "supplied-value":
        peer.sendall(_search_head(body, auth=b"Bearer " + b"a" * 42) + body)
        reason = "supplied-value"
    else:
        peer.sendall(_search_head(body) + body[:10])
        peer.close()
        reason = "short-read"
    with pytest.raises(sio.ServingInputRefused) as exc:
        _call(owner, reader)
    _refuse(reason, exc.value)
    # The module's own retained frames only: the test's own helper
    # frames (this file) legitimately hold the supplied bytes while
    # walking the refusal.
    for value in _module_frames(exc.value):
        if type(value) is bytes:
            assert SUPPLIED not in value
            assert AUTH not in value
            assert body not in value
        if type(value) is str:
            assert SUPPLIED.decode("ascii") not in value
    assert SUPPLIED not in str(exc.value).encode("utf-8")
    assert SUPPLIED not in repr(exc.value).encode("utf-8")
    owner.close()
    peer.close()


# -- the same-read buffered suffix ---------------------------------------------


def test_same_read_body_and_following_bytes_are_retained_unconsumed(
    tmp_path, monkeypatch
):
    # The declared body and the following bytes all arrive in the
    # one read with the head terminator: the same-read buffered
    # suffix carries both, the outward handoff retains the bytes
    # beyond the admitted consumed prefix for the enclosing owner,
    # and nothing of the request stays pending for that owner.
    root = _make_root(tmp_path / "policy", SEARCH_OPERATIONS)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    owner, peer = _pair()
    owner.settimeout(1.25)
    body = _search_body()
    trailing = b"same-read-following-bytes"
    wire = _search_head(body) + body + trailing
    assert len(wire) < READ_BOUND
    peer.sendall(wire)
    end = time.monotonic() + 5.0
    result = _call(owner, reader, end=end)
    assert result.envelope.route is hpe.HTTPRouteKind.SEARCH
    assert result.envelope.body_length == len(body)
    assert result.end == end
    assert result.supplied_form == SUPPLIED
    assert result.route_admission.route is rob.OnlineRoute.SEARCH
    assert result.route_admission.end == end
    # The consumed prefix is the exact admitted body boundary and
    # the remaining buffered bytes are preserved in the return's
    # exact redacted bytes field for the enclosing owner.
    assert result.consumed_prefix_bytes == len(body)
    assert result.unconsumed_suffix == trailing
    # One actual application owner call under the unchanged end.
    assert counts["entry"] == 1
    assert counts["entry_ends"] == [end]
    assert counts["capture"] == 1
    assert counts["read_selection"] == 1
    assert counts["admit"] == 1
    assert counts["match"] == 1
    # Nothing of the request stays pending for the enclosing owner:
    # the same-read suffix was fully accounted for.
    assert owner.gettimeout() == 1.25
    assert not _pending(owner)
    owner.close()
    peer.close()
