"""Bounded private status-route connection witnesses (objective 014,
PAR-014-SERVING-STATUS-ROUTE-A).

Offline and fully synthetic: every handoff, envelope, observation,
profile report, qualification record, end and cap is generated here
in memory; no real corpus, model, service, protected path or
supplied_bytes value is touched, and the connection performs no
model work, no header parsing, no source read and no listener
operation.  The witnesses cover the real body-free handoff reaching
the live-process observation and staging the exact bounded OK
liveness response, with zero readiness projection, model work,
source access and application admission; the readiness route staging
the exact ready token from the reviewed passing observation fixture
and the exact unavailable token under a bounded stale or absent
observation control; the accepted envelope, the body-free shape, the
absence of an application admission and the matching original
deadline bound before any projection; the partial handoff fields,
the foreign stored end, the nonzero or foreign consumed prefix count
and the foreign projection outcome kind, the liveness projector's typed
setup error and the partially initialized nominal outcome fixtures
keeping the fixed refusal before any projection; the genuine
reviewed handoff owner result
staging the exact nominal response end-for-end; the foreign route,
the wrong end and the crossing-at-projection keeping the fixed
refusal with no partial staged result; the ordinary stage cap and
the exact final cutoff remaining covered through the entry; the
genuine reviewed input owner result - composed over a test-owned
connected socketpair and the bounded private policy root - reaching
the exact minimal owned staged state for the ordinary health and
readiness routes under the same end, with the buffered following
bytes and the supplied form staying with the enclosing input owner
and outside the staged result; the incomplete nominal input, the
nonzero body-free prefix, the populated application admission, the
foreign route, the foreign retained byte field, the mismatched or
expired end and the foreign readiness observation on the exact
accepted input handoff keeping the existing fixed staging refusal
before the status projection; and the setup faults staying
content-free.  Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import dataclasses
import hashlib
import inspect
import json
import os
import socket
import time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import private_policy_capture as capture
from slaif_raggedized_helper import private_online_http_envelope as hpe
from slaif_raggedized_helper import private_online_http_response as hpr
from slaif_raggedized_helper import private_online_operation_admission as pooa
from slaif_raggedized_helper import private_online_route_admission as pra
from slaif_raggedized_helper import private_online_serving_input as sio
from slaif_raggedized_helper import private_online_serving_request_handoff as hsrf
from slaif_raggedized_helper import (
    private_online_serving_policy_observation as psop
)
from slaif_raggedized_helper import private_online_serving_status as pss
from slaif_raggedized_helper import private_online_serving_status_route as ssr
from slaif_raggedized_helper import rerank_profile_readiness as rpr
from slaif_raggedized_helper.schema import QualificationRecord

CANARY = "canary-7f3a"
CANARY_HEX = "7f3a" + "00" * 31  # 66 hex chars, wrong sha256 length, must never echo
CAP = 1024
SNAPSHOT_ID = "sha256:" + hashlib.sha256(b"synthetic-snapshot-a").hexdigest()
ROUTE_ID = "sha256:" + hashlib.sha256(b"synthetic-route-a").hexdigest()
CODE_SCOPE = "code-synthetic-a"
MODEL_SCOPE = "model-synthetic-a"
RUNTIME_SCOPE = "runtime-synthetic-a"
EPOCH = 3
EPOCH_B = 4

EXAMPLE_CONFIG = (Path(__file__).resolve().parents[2] / "config"
                  / "examples" / "example-config.json")

_SELECTED_PROFILES = None


def _selected_profiles():
    # The existing selector's result over the shipped synthetic
    # example configuration: the reviewed passing fixture's exact
    # nominal selected rerank and query identities with their
    # canonical roles.
    global _SELECTED_PROFILES
    if _SELECTED_PROFILES is None:
        selection = rpr.select_profiles(cfg.load_config(str(EXAMPLE_CONFIG)))
        assert selection.status == rpr.SELECTION_SELECTED
        assert selection.rerank is not None and selection.query is not None
        _SELECTED_PROFILES = selection
    return _SELECTED_PROFILES


def _selection(**overrides):
    # The current admitted serving configuration carries the
    # currently selected rerank and query profile identities.
    selected = _selected_profiles()
    base = dict(serving_mode=pss.SERVING_MODE_ONLINE, snapshot_id=SNAPSHOT_ID,
                policy_epoch=EPOCH, route_identity=ROUTE_ID,
                code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
                runtime_scope=RUNTIME_SCOPE,
                rerank_profile=selected.rerank, query_profile=selected.query)
    base.update(overrides)
    return pss.ServingStatusSelection(**base)


def _bare_selection(**overrides):
    # A light nominal selection without the selected profile pair:
    # enough to bind the projection, without the profile selector.
    base = dict(serving_mode=pss.SERVING_MODE_ONLINE, snapshot_id=SNAPSHOT_ID,
                policy_epoch=EPOCH, route_identity=ROUTE_ID,
                code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
                runtime_scope=RUNTIME_SCOPE)
    base.update(overrides)
    return pss.ServingStatusSelection(**base)


def _snapshot(**overrides):
    base = dict(snapshot_id=SNAPSHOT_ID, policy_epoch=EPOCH, ready=True)
    base.update(overrides)
    return pss.SnapshotObservation(**base)


def _policy(**overrides):
    base = dict(policy_epoch=EPOCH, ready=True)
    base.update(overrides)
    return pss.PolicyObservation(**base)


def _record(**overrides):
    base = dict(test_name=pss.GATEWAY_QUALIFICATION_TEST_NAME,
                recorded_at=datetime(2026, 12, 24, tzinfo=timezone.utc),
                code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
                runtime_scope=RUNTIME_SCOPE, mode="live", status="pass")
    base.update(overrides)
    return QualificationRecord(**base)


def _evidence(**overrides):
    base = dict(route_identity=ROUTE_ID, api=pss.GATEWAY_RESPONSES_API,
                qualification=None)
    base.update(overrides)
    return pss.RouteEvidence(**base)


def _gateway(**overrides):
    base = dict(route_identity=ROUTE_ID, policy_epoch=EPOCH, ready=True,
                route_evidence=_evidence())
    base.update(overrides)
    return pss.GatewayObservation(**base)


_UNSET = object()


def _bound_profile(epoch=EPOCH, **overrides):
    # The serving owner's current epoch-bound observation over the
    # nominal report: the only profile observation shape that can
    # establish online readiness.
    return pss.ProfileObservation(_profile(**overrides), epoch)


def _profile(selection_status=rpr.SELECTION_SELECTED,
             readiness_status=rpr.READINESS_READY, readiness=_UNSET,
             rerank=_UNSET, query=_UNSET):
    # The nominal report's default configured identity pair is the
    # canonical selected pair with its canonical roles.
    selected = _selected_profiles()
    rerank_identity = selected.rerank if rerank is _UNSET else rerank
    query_identity = selected.query if query is _UNSET else query
    selection = rpr.SelectionReport(selection_status, rerank_identity,
                                    query_identity, None)
    if readiness is _UNSET and selection_status == rpr.SELECTION_SELECTED:
        readiness = rpr.ReadinessAssessment(readiness_status, (), True, True,
                                            "qualified", ())
    return rpr.ProfileReadinessReport(selection, readiness)


def _fallback(**overrides):
    base = dict(name="fallback-synthetic-a",
                current_scope="scope-synthetic-a", qualified=True)
    base.update(overrides)
    return pss.FallbackObservation(**base)


def _facts(**selection_overrides):
    selection = _selection(**selection_overrides)
    facts = dict(snapshot=_snapshot(), policy=_policy(), gateway=_gateway(),
                 profile=_profile())
    if selection.fallback_name is not None:
        facts["fallback"] = _fallback()
    return selection, facts


def _ready_online(**selection_overrides):
    # The plain serving-owner facts: the profile rides on a bare
    # nominal report (not a current observation) and no scope-bound
    # GATEWAY-01 qualification record rides on the route evidence, so
    # the answer-serving claim is not established.
    return _facts(**selection_overrides)


def _ready_online_qualified(**selection_overrides):
    # The reviewed passing observation fixture: the serving owner's
    # current trusted GATEWAY-01 qualification evidence bound to the
    # same selected route and declared scopes, and the serving
    # owner's current epoch-bound profile observation bound to the
    # declared selected identities.
    selection, facts = _facts(**selection_overrides)
    facts["gateway"] = _gateway(route_evidence=_evidence(qualification=_record()))
    facts["profile"] = _bound_profile(selection.policy_epoch)
    return selection, facts


# --------------------------------------------------------------- builders


def _envelope(kind, method=None, body_length=None, route=None):
    if method is None:
        method = hpe.ROUTE_METHODS[kind]
    return hpe.AdmittedHTTPEnvelope(
        route=route if route is not None else kind,
        method=method,
        revision_id=None,
        span_id=None,
        image_id=None,
        body_length=body_length,
    )


def _handoff(kind, *, end=None, route_admission=None, envelope=None):
    if envelope is None:
        envelope = _envelope(kind)
    if end is None:
        end = time.monotonic() + 5.0
    return hsrf.ServingRequestHandoff(envelope, end, route_admission, 0)


def _input_handoff(kind, *, end=None, route_admission=None, envelope=None,
                   supplied_form=None, suffix=b"", consumed=0):
    # The exact accepted input handoff of the reviewed serving input
    # owner, in its nominal or controlled form.
    if envelope is None:
        envelope = _envelope(kind)
    if end is None:
        end = time.monotonic() + 5.0
    return sio.ServingInputHandoff(envelope, end, route_admission,
                                   consumed, supplied_form, suffix)


def _call(handoff, *, end=None, cap=CAP, **observations):
    if end is None:
        end = handoff.end
    kwargs = {name: observations[name]
              for name in ("selection", "snapshot", "policy", "gateway",
                           "profile", "fallback")
              if name in observations}
    return ssr.serve_status_route(handoff, end=end, body_cap_bytes=cap,
                                  **kwargs)


def _call_connected(handoff, *, end=None, cap=CAP, **observations):
    # The same call over the distinct private connected entry.
    if end is None:
        end = handoff.end
    kwargs = {name: observations[name]
              for name in ("selection", "snapshot", "policy", "gateway",
                           "profile", "fallback")
              if name in observations}
    return ssr.serve_connected_status_route(
        handoff, end=end, body_cap_bytes=cap, **kwargs)


def _counts():
    return {"liveness": 0, "readiness": 0, "stage": 0, "stage_calls": [],
            "route_admission": 0}


def _install_spies(monkeypatch, counts):
    # Counting wrappers that delegate the real functions at the
    # intended boundaries; the real bound functions are always taken
    # from the module, so reinstalls never wrap a prior wrapper.  No
    # production hook is added.
    real_liveness = pss.project_liveness
    real_readiness = pss.project_readiness
    real_stage = hpr.stage_http_response
    real_entry = pra._admit_online_route_request_fixed_end

    def counting_liveness():
        counts["liveness"] += 1
        return real_liveness()

    def counting_readiness(*args, **kwargs):
        counts["readiness"] += 1
        return real_readiness(*args, **kwargs)

    def counting_stage(*args, **kwargs):
        counts["stage"] += 1
        counts["stage_calls"].append((args, kwargs))
        return real_stage(*args, **kwargs)

    def counting_entry(*args, **kwargs):
        counts["route_admission"] += 1
        return real_entry(*args, **kwargs)

    monkeypatch.setattr(pss, "project_liveness", counting_liveness)
    monkeypatch.setattr(pss, "project_readiness", counting_readiness)
    monkeypatch.setattr(hpr, "stage_http_response", counting_stage)
    monkeypatch.setattr(pra, "_admit_online_route_request_fixed_end",
                        counting_entry)


def _head_bytes(status, token):
    # The independent test-side re-derivation of the exact head
    # bytes; the staged owner is never its own oracle.
    phrase = {200: "OK", 503: "Service Unavailable"}[status]
    return (f"HTTP/1.1 {status} {phrase}\r\n"
            f"Content-Type: text/plain\r\n"
            f"Content-Length: {len(token)}\r\n"
            f"Connection: close\r\n"
            f"\r\n").encode("utf-8")


def _assert_refused(result, reason):
    assert type(result) is hpr.HTTPResponseStagingRefused
    assert result.kind == hpr.KIND_REFUSED
    assert result.reason == reason
    assert result.reason in hpr.RESPONSE_STAGING_REASONS
    assert not hasattr(result, "head")
    assert not hasattr(result, "body")
    assert CANARY not in repr(result)
    assert CANARY_HEX not in repr(result)


# ------------------------------------------- genuine handoff machinery

# The bounded policy fixture: the exact test-side wire emitter of the
# reviewed operation admission evidence, shared in shape with the
# reviewed handoff witnesses so the composed route is never its own
# oracle.
_KIND = "slaif-current-policy-selection-v1"
_SELECTION = "current-policy.json"
_MAGIC = b"slaif-supplied-policy-view-v1\n"
SUPPLIED = b"synthetic-supp-bytes-" + b"a" * 22  # exactly 43
PRINCIPAL_ID = "alpha-1"
VERIFIER = hashlib.sha256(SUPPLIED).digest()
SEARCH_OPERATIONS = ("search", "sources:read")
CORPORA = ("corpus-a",)
LABELS = ("label-a",)
DOC_ID = "doc-1"
REVISION_ID = "sha256:" + "0" * 64
SCOPE_DIGEST = "f" * 64
REQUEST_ID = "synthetic-request-014"
CEILING = 4096
HEAD_BOUND = 8192
READ_BOUND = 1024
AUTH = b"Bearer " + SUPPLIED
_MAX_RESULT_COUNT = 2
_MODES = frozenset({"hybrid"})
_LANGUAGES = frozenset({"en"})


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


def _raw_head(method, target, fields=()):
    # The exact test-side wire of one body-free HTTP/1.1 head.
    raw = (method + " " + target + " HTTP/1.1\r\n").encode("ascii")
    for name, value in fields:
        raw += name + b": " + value + b"\r\n"
    return raw + b"\r\n"


def _pending(stream):
    import select as _select

    ready, _, _ = _select.select([stream], [], [], 0)
    return bool(ready)


# ------------------------------------------------------------- origins/API


def test_module_origin_is_assigned_worktree():
    # Derived from this test file's resolved physical location
    # (tests/integration/... -> worktree root / src), so a canonical
    # transfer or CI keeps the same fail-closed origin check.
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (ssr, pss, hpr, hsrf):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), \
            "module origin outside assigned worktree"


def test_public_api_surface():
    assert ssr.__all__ == ["STATUS_ROUTE_KINDS", "serve_status_route"]
    assert ssr.STATUS_ROUTE_KINDS == frozenset(
        {hpe.HTTPRouteKind.HEALTH, hpe.HTTPRouteKind.READINESS})
    signature = inspect.signature(ssr.serve_status_route)
    assert list(signature.parameters) == ["handoff", "end", "body_cap_bytes",
                                          "selection", "snapshot", "policy",
                                          "gateway", "profile", "fallback"]
    assert (signature.parameters["handoff"].kind
            is inspect.Parameter.POSITIONAL_OR_KEYWORD)
    for name in ("end", "body_cap_bytes", "selection", "snapshot",
                 "policy", "gateway", "profile", "fallback"):
        assert (signature.parameters[name].kind
                is inspect.Parameter.KEYWORD_ONLY)
    # The handoff value is the only request input: the accepted
    # stream stays with the serving caller.
    assert "stream" not in signature.parameters
    assert "retained_prefix" not in signature.parameters
    # The stage's closed fixed vocabulary is the outward cause
    # vocabulary of the connection.
    assert pooa._DEADLINE_EXPIRED in hpr.RESPONSE_STAGING_REASONS
    for value in (hpr.HTTPResponseStaged("STAGED", 200, b"", b""),
                  hpr.HTTPResponseStagingRefused("REFUSED",
                                                 hpr.REASON_COMBINATION)):
        with pytest.raises(dataclasses.FrozenInstanceError):
            value.kind = "other"
        assert not hasattr(value, "__dict__")


def test_connection_performs_no_foreign_machinery():
    # The connection is bounded: no transport, model, header, source
    # or policy machinery enters the module.
    source = inspect.getsource(ssr)
    for token in ("socket", "subprocess", "urllib", "http.client",
                  "requests", "threading", "signal", "open("):
        assert token not in source, \
            "status route gained " + token + " machinery"


# ------------------------------------------------------------------ health


def test_health_stages_the_exact_bounded_alive_response(monkeypatch):
    # The real body-free handoff reaches the live-process
    # observation and stages the exact bounded OK liveness response,
    # and the stage receives the same trusted end unchanged.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _handoff(hpe.HTTPRouteKind.HEALTH)
    result = _call(handoff)
    assert type(result) is hpr.HTTPResponseStaged
    assert result.kind == hpr.KIND_STAGED
    assert result.status == 200
    assert result.body == b"alive"
    assert result.head == _head_bytes(200, "alive")
    assert counts["liveness"] == 1
    assert counts["readiness"] == 0
    assert counts["stage"] == 1
    assert counts["route_admission"] == 0
    args, kwargs = counts["stage_calls"][0]
    assert args[0] == 200
    assert args[1] == hpr.CONTENT_STATUS
    assert args[2] == "alive"
    assert kwargs["end"] == handoff.end
    assert kwargs["end"] is handoff.end
    assert kwargs["body_cap_bytes"] == CAP


def test_health_stays_independent_of_unready_readiness_observations(
        monkeypatch):
    # The live-process observation takes no serving input: unready or
    # absent readiness observations keep the exact alive result with
    # zero readiness projection.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _handoff(hpe.HTTPRouteKind.HEALTH)
    selection = _selection()
    result = _call(handoff, selection=selection,
                   snapshot=_snapshot(ready=False), policy=_policy(),
                   gateway=_gateway())
    assert result.status == 200
    assert result.body == b"alive"
    assert result.head == _head_bytes(200, "alive")
    assert counts["liveness"] == 1
    assert counts["readiness"] == 0


# ---------------------------------------------------------------- readiness


def test_readiness_stages_the_exact_ready_token_with_the_reviewed_fixture(
        monkeypatch):
    # The reviewed passing observation fixture stages the exact ready
    # token under the existing 200 mapping, with only the bounded
    # status and wire fields outward.
    selection, facts = _ready_online_qualified()
    outcome = pss.project_readiness(selection, **facts)
    assert outcome.status == pss.READINESS_READY
    assert not outcome.reasons
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _handoff(hpe.HTTPRouteKind.READINESS)
    result = _call(handoff, selection=selection, **facts)
    assert type(result) is hpr.HTTPResponseStaged
    assert result.kind == hpr.KIND_STAGED
    assert result.status == 200
    assert result.body == b"ready"
    assert result.head == _head_bytes(200, "ready")
    assert counts["liveness"] == 0
    assert counts["readiness"] == 1
    assert counts["stage"] == 1
    args, kwargs = counts["stage_calls"][0]
    assert args[0] == 200
    assert args[2] == "ready"
    assert kwargs["end"] == handoff.end
    assert kwargs["end"] is handoff.end


def test_readiness_stages_the_exact_unavailable_token_for_a_stale_control(
        monkeypatch):
    # A bounded stale observation control stages the exact
    # unavailable token under the existing 503 mapping, and the
    # operator-side reasons never enter the outward body or head.
    selection, facts = _ready_online_qualified()
    facts["snapshot"] = _snapshot(policy_epoch=EPOCH_B)
    outcome = pss.project_readiness(selection, **facts)
    assert outcome.status == pss.READINESS_UNAVAILABLE
    assert outcome.reasons
    assert all(reason in pss.FIXED_REASONS for reason in outcome.reasons)
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _handoff(hpe.HTTPRouteKind.READINESS)
    result = _call(handoff, selection=selection, **facts)
    assert type(result) is hpr.HTTPResponseStaged
    assert result.status == 503
    assert result.body == b"unavailable"
    assert result.head == _head_bytes(503, "unavailable")
    assert counts["readiness"] == 1
    args, _ = counts["stage_calls"][0]
    assert args[0] == 503


def test_readiness_stages_the_exact_unavailable_token_for_absent_controls(
        monkeypatch):
    # The absent snapshot observation and the plain reviewed fixture
    # (no qualification evidence and a bare nominal report) each keep
    # the explicit stable unavailable result.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    selection, facts = _ready_online_qualified()
    facts["snapshot"] = None
    result = _call(_handoff(hpe.HTTPRouteKind.READINESS),
                   selection=selection, **facts)
    assert result.status == 503
    assert result.body == b"unavailable"
    assert result.head == _head_bytes(503, "unavailable")
    selection_b, plain = _ready_online()
    result_b = _call(_handoff(hpe.HTTPRouteKind.READINESS),
                     selection=selection_b, **plain)
    assert result_b.status == 503
    assert result_b.body == b"unavailable"
    assert result_b.head == _head_bytes(503, "unavailable")
    assert counts["readiness"] == 2
    assert counts["liveness"] == 0


def test_absent_startup_pair_stages_the_exact_unavailable_status(
        monkeypatch):
    # The exactly absent startup pair - the trusted startup
    # selection and the snapshot both absent - stages the existing
    # plain status 503 with the existing unavailable status body on
    # the distinct private connected entry, with zero readiness
    # projection and the one stage call carrying the same trusted
    # end unchanged.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _handoff(hpe.HTTPRouteKind.READINESS)
    result = _call_connected(handoff)
    assert type(result) is hpr.HTTPResponseStaged
    assert result.kind == hpr.KIND_STAGED
    assert result.status == 503
    assert result.body == b"unavailable"
    assert result.head == _head_bytes(503, "unavailable")
    assert counts["readiness"] == 0
    assert counts["liveness"] == 0
    assert counts["stage"] == 1
    args, kwargs = counts["stage_calls"][0]
    assert args[0] == 503
    assert args[1] == hpr.CONTENT_STATUS
    assert args[2] == "unavailable"
    assert kwargs["end"] is handoff.end
    assert kwargs["body_cap_bytes"] == CAP
    # The explicit absent selection keeps the same exact pair
    # shape.
    handoff_b = _handoff(hpe.HTTPRouteKind.READINESS)
    result_b = _call_connected(handoff_b, selection=None)
    assert result_b.status == 503
    assert result_b.body == b"unavailable"
    assert result_b.head == _head_bytes(503, "unavailable")
    assert counts["readiness"] == 0
    assert counts["stage"] == 2


def test_absent_startup_pair_observes_the_reader_once_before_the_stage(
        tmp_path, monkeypatch):
    # The trusted reader on the status-policy slot is observed once
    # under the admitted original end before the exactly absent
    # startup pair stages the existing unavailable status on the
    # distinct private connected entry: the exact observed policy
    # never enters the fixed 503 body, and the readiness projection
    # stays zero.
    root = _make_root(tmp_path / "policy")
    reader = _reader(root)
    obs_calls = []
    real = psop.observe_current_serving_policy

    def observation_spy(*args, **kwargs):
        result = real(*args, **kwargs)
        obs_calls.append((args, kwargs, result))
        return result

    monkeypatch.setattr(psop, "observe_current_serving_policy",
                        observation_spy)
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _handoff(hpe.HTTPRouteKind.READINESS)
    result = _call_connected(handoff, policy=reader)
    assert type(result) is hpr.HTTPResponseStaged
    assert result.status == 503
    assert result.body == b"unavailable"
    assert result.head == _head_bytes(503, "unavailable")
    assert len(obs_calls) == 1
    oargs, okwargs, oresult = obs_calls[0]
    assert oargs[0] is reader
    assert okwargs["end"] is handoff.end
    assert type(oresult) is pss.PolicyObservation
    assert counts["readiness"] == 0
    assert counts["liveness"] == 0
    assert counts["stage"] == 1


def _malformed_root(directory):
    # The selection pointer names a wire file the trusted root does
    # not carry: the in-time typed observation refusal.
    root = _make_root(directory)
    selection = root / _SELECTION
    selection.unlink()
    payload = _payload()
    _write_private(selection,
                   _render_selection(1, len(payload), "0" * 64))
    return root


def test_absent_startup_pair_after_the_typed_refusal_keeps_the_stage(
        tmp_path, monkeypatch):
    # The in-time typed observation refusal keeps the policy input
    # absent, and the exactly absent startup pair still stages the
    # existing unavailable status after that observation step, with
    # zero readiness projection.
    root = _malformed_root(tmp_path / "policy")
    reader = _reader(root)
    obs_calls = []
    real = psop.observe_current_serving_policy

    def observation_spy(*args, **kwargs):
        result = real(*args, **kwargs)
        obs_calls.append((args, kwargs, result))
        return result

    monkeypatch.setattr(psop, "observe_current_serving_policy",
                        observation_spy)
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _handoff(hpe.HTTPRouteKind.READINESS)
    result = _call_connected(handoff, policy=reader)
    assert type(result) is hpr.HTTPResponseStaged
    assert result.status == 503
    assert result.body == b"unavailable"
    assert result.head == _head_bytes(503, "unavailable")
    assert len(obs_calls) == 1
    oargs, okwargs, oresult = obs_calls[0]
    assert oargs[0] is reader
    assert okwargs["end"] is handoff.end
    assert type(oresult) is psop.PrivatePolicyObservationRefusal
    assert (oresult.kind, oresult.reason) == (
        psop.KIND_REFUSED, psop.REASON_OBSERVATION)
    assert counts["readiness"] == 0
    assert counts["stage"] == 1


def test_absent_startup_pair_with_a_foreign_observer_result_keeps_the_refusal(
        tmp_path, monkeypatch):
    # A missing or foreign observation result keeps the existing
    # fixed combination setup refusal before any stage work, with
    # the exactly absent startup pair reaching no projection.
    root = _make_root(tmp_path / "policy")
    reader = _reader(root)
    obs_calls = []
    monkeypatch.setattr(
        psop, "observe_current_serving_policy",
        lambda observed_reader, **kwargs:
        obs_calls.append((observed_reader, kwargs))
        or SimpleNamespace(policy_epoch=EPOCH, ready=True))
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _handoff(hpe.HTTPRouteKind.READINESS)
    result = _call(handoff, policy=reader)
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert len(obs_calls) == 1
    assert obs_calls[0][0] is reader
    assert obs_calls[0][1]["end"] is handoff.end
    monkeypatch.setattr(
        psop, "observe_current_serving_policy",
        lambda observed_reader, **kwargs:
        obs_calls.append((observed_reader, kwargs)) or None)
    result_b = _call(handoff, policy=reader)
    _assert_refused(result_b, hpr.REASON_COMBINATION)
    assert len(obs_calls) == 2
    assert counts["readiness"] == 0
    assert counts["liveness"] == 0
    assert counts["stage"] == 0


def test_partial_startup_pairs_keep_the_established_paths(monkeypatch):
    # A supplied selection with the absent snapshot keeps the
    # existing projection over the observed facts, and an absent
    # selection with a supplied snapshot keeps the fixed setup
    # refusal of the reviewed projection on both entries.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _handoff(hpe.HTTPRouteKind.READINESS)
    result = _call(handoff, selection=_bare_selection())
    assert type(result) is hpr.HTTPResponseStaged
    assert result.status == 503
    assert result.body == b"unavailable"
    assert result.head == _head_bytes(503, "unavailable")
    assert counts["readiness"] == 1
    handoff_b = _handoff(hpe.HTTPRouteKind.READINESS)
    result_b = _call(handoff_b, snapshot=_snapshot())
    _assert_refused(result_b, hpr.REASON_COMBINATION)
    assert counts["readiness"] == 2
    assert counts["stage"] == 1


def test_absent_startup_pair_body_keeps_the_stage_cap_bound(monkeypatch):
    # The stage owns the cap over the exactly absent startup pair
    # on the distinct private connected entry: a cap below the exact
    # eleven-byte token length keeps the fixed cap refusal, and a
    # cap at its length stages the complete nominal result.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _handoff(hpe.HTTPRouteKind.READINESS)
    result = _call_connected(handoff, cap=10)
    _assert_refused(result, hpr.REASON_CAP)
    assert counts["readiness"] == 0
    assert counts["stage"] == 1
    handoff_b = _handoff(hpe.HTTPRouteKind.READINESS)
    result_b = _call_connected(handoff_b, cap=11)
    assert type(result_b) is hpr.HTTPResponseStaged
    assert result_b.status == 503
    assert result_b.body == b"unavailable"
    assert counts["stage"] == 2


# ------------------------------------------------------------ setup faults


@pytest.mark.parametrize(
    "kwargs",
    [
        dict(),  # selection absent: a setup fault before any result
        dict(selection=None),
        dict(selection=_bare_selection(serving_mode=CANARY)),
        dict(selection=_bare_selection(route_identity=CANARY_HEX)),
        dict(selection=_bare_selection(),
             snapshot=_snapshot(snapshot_id=CANARY)),
        dict(selection=_bare_selection(), profile=object()),
    ],
)
def test_setup_faults_keep_the_fixed_content_free_refusal(kwargs, monkeypatch):
    # Every malformed readiness observation or absent selection keeps
    # one fixed content-free setup refusal before any stage work,
    # with no partial staged result and no supplied value echoed.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _handoff(hpe.HTTPRouteKind.READINESS)
    if not kwargs:
        result = _call(handoff)
    else:
        result = _call(handoff, **kwargs)
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["readiness"] == 1
    assert counts["liveness"] == 0
    assert counts["stage"] == 0


@pytest.mark.parametrize("handoff_factory", (_handoff, _input_handoff))
@pytest.mark.parametrize("explicit_absence", (False, True))
def test_direct_status_keeps_absent_selection_refusal(
        handoff_factory, explicit_absence, monkeypatch):
    # The direct status entry keeps the exact base behavior across
    # both nominal handoff shapes: the omitted or explicitly absent
    # startup pair is the direct setup fault with the fixed
    # combination refusal, the readiness projection asked once and
    # zero stage work - the exactly absent startup pair 503 belongs
    # to the distinct private connected entry only.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    accepted = handoff_factory(hpe.HTTPRouteKind.READINESS)
    observations = {"selection": None, "snapshot": None} if explicit_absence else {}
    result = ssr.serve_status_route(accepted, end=accepted.end,
                                    body_cap_bytes=CAP, **observations)
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["readiness"] == 1
    assert counts["liveness"] == 0
    assert counts["stage"] == 0


# ------------------------------------------- bindings before projection


def test_foreign_handoff_keeps_the_fixed_refusal_before_any_projection(
        monkeypatch):
    counts = _counts()
    _install_spies(monkeypatch, counts)
    end = time.monotonic() + 5.0
    for handoff in (object(), "healthz", 7, None):
        result = ssr.serve_status_route(handoff, end=end,
                                        body_cap_bytes=CAP)
        _assert_refused(result, hpr.REASON_COMBINATION)
    # A nominal handoff whose owned fields are not observable yet.
    handoff = object.__new__(hsrf.ServingRequestHandoff)
    result = ssr.serve_status_route(handoff, end=end,
                                    body_cap_bytes=CAP)
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0
    assert counts["route_admission"] == 0


@pytest.mark.parametrize(
    "envelope",
    [
        _envelope(hpe.HTTPRouteKind.HEALTH, method="POST"),
        _envelope(hpe.HTTPRouteKind.HEALTH, method="PUT"),
        _envelope(hpe.HTTPRouteKind.HEALTH, body_length=3),
        _envelope(hpe.HTTPRouteKind.HEALTH, body_length=0),
        _envelope(hpe.HTTPRouteKind.READINESS, route="healthz"),
        _envelope(hpe.HTTPRouteKind.READINESS, method=CANARY),
    ],
)
def test_foreign_envelope_is_bound_before_projection(envelope, monkeypatch):
    # The accepted envelope and the body-free shape are re-admitted
    # field for field before any projection.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _handoff(hpe.HTTPRouteKind.READINESS, envelope=envelope)
    result = _call(handoff)
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0


@pytest.mark.parametrize("kind", [hpe.HTTPRouteKind.SEARCH,
                                  hpe.HTTPRouteKind.ANSWER])
def test_foreign_route_keeps_the_fixed_refusal_before_projection(kind,
                                                                 monkeypatch):
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _handoff(kind, envelope=_envelope(kind, body_length=16))
    result = _call(handoff)
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0


def test_present_application_admission_keeps_the_fixed_refusal(
        monkeypatch):
    # The body-free handoff carries no route outcome: a present
    # application admission is a fixed refusal before any projection.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _handoff(hpe.HTTPRouteKind.READINESS,
                       route_admission=object())
    result = _call(handoff)
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0


def test_wrong_end_keeps_the_fixed_end_refusal_before_projection(
        monkeypatch):
    counts = _counts()
    _install_spies(monkeypatch, counts)
    now = time.monotonic()
    handoff = _handoff(hpe.HTTPRouteKind.HEALTH, end=now + 5.0)
    for end in (handoff.end + 0.1, handoff.end - 0.1, 5, True, None,
                float("nan"), float("inf"), "5.0", now + 61.0):
        if end is None:
            # The absent end reaches the entry directly; the test
            # call helper's default sentinel is the matching end.
            result = ssr.serve_status_route(handoff, end=None,
                                            body_cap_bytes=CAP)
        else:
            result = _call(handoff, end=end)
        _assert_refused(result, hpr.REASON_END)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0


def test_expired_end_keeps_the_definite_deadline_refusal(monkeypatch):
    # The original end already at or past the current monotonic time
    # keeps the fixed definite deadline refusal before any work.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    real = time.monotonic
    fake = {"now": real()}
    monkeypatch.setattr(time, "monotonic", lambda: fake["now"])
    handoff = _handoff(hpe.HTTPRouteKind.READINESS, end=fake["now"])
    result = _call(handoff)
    _assert_refused(result, pooa._DEADLINE_EXPIRED)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0


# ------------------------------------------ the reviewed handoff witness


def test_genuine_reviewed_handoff_stages_the_status_route(tmp_path,
                                                         monkeypatch):
    # The real body-free handoff produced by the reviewed handoff
    # owner - independently composed over a test-owned connected
    # socketpair and the bounded private policy root - reaches the
    # exact nominal staged response end-for-end.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    root = _make_root(tmp_path / "policy")
    reader = _reader(root)
    owner, peer = _pair()
    owner.settimeout(1.25)
    envelope = _envelope(hpe.HTTPRouteKind.READINESS)
    end = time.monotonic() + 5.0
    handoff = hsrf.handoff_accepted_request(
        envelope, owner, b"", end=end, body_ceiling_bytes=CEILING,
        request_id=REQUEST_ID, reader=reader, supplied_bytes=SUPPLIED,
        max_result_count=_MAX_RESULT_COUNT,
        supported_retrieval_modes=_MODES,
        supported_response_languages=_LANGUAGES)
    assert handoff.route_admission is None
    assert handoff.consumed_prefix_bytes == 0
    assert handoff.end == end
    selection, facts = _ready_online_qualified()
    result = _call(handoff, selection=selection, **facts)
    assert type(result) is hpr.HTTPResponseStaged
    assert result.status == 200
    assert result.body == b"ready"
    assert result.head == _head_bytes(200, "ready")
    assert counts["liveness"] == 0
    assert counts["readiness"] == 1
    assert counts["stage"] == 1
    owner.close()
    peer.close()


# --------------------------- the four controlled binding conditions


@pytest.mark.parametrize(
    "missing", ["envelope", "end", "route_admission",
                "consumed_prefix_bytes"])
def test_partial_handoff_fields_keep_the_fixed_refusal(missing, monkeypatch):
    # Every owned handoff field is bound before any projection: a
    # partial handoff keeps the fixed combination refusal.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    end = time.monotonic() + 5.0
    handoff = object.__new__(hsrf.ServingRequestHandoff)
    values = {
        "envelope": _envelope(hpe.HTTPRouteKind.HEALTH),
        "end": end,
        "route_admission": None,
        "consumed_prefix_bytes": 0,
    }
    for field, value in values.items():
        if field is not missing:
            object.__setattr__(handoff, field, value)
    result = ssr.serve_status_route(handoff, end=end,
                                    body_cap_bytes=CAP)
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0


@pytest.mark.parametrize("stored_end", [5, "5.0", float("nan"),
                                        float("inf"), None, True])
def test_foreign_stored_end_keeps_the_fixed_end_refusal(stored_end,
                                                        monkeypatch):
    # The stored original end is admitted as an exact finite float
    # before any equality comparison: a foreign stored end keeps the
    # fixed end refusal, with no projection.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = hsrf.ServingRequestHandoff(
        _envelope(hpe.HTTPRouteKind.HEALTH), stored_end, None, 0)
    result = _call(handoff, end=time.monotonic() + 5.0)
    _assert_refused(result, hpr.REASON_END)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0


@pytest.mark.parametrize("consumed", [1, -1, True, "0", 0.0])
def test_nonzero_or_foreign_consumed_prefix_keeps_the_fixed_refusal(
        consumed, monkeypatch):
    # The body-free handoff carries the exactly zero consumed prefix
    # count with the exact integer type.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = hsrf.ServingRequestHandoff(
        _envelope(hpe.HTTPRouteKind.HEALTH), time.monotonic() + 5.0,
        None, consumed)
    result = _call(handoff)
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0


def test_foreign_projection_outcome_kind_keeps_the_fixed_refusal(
        monkeypatch):
    # Each owned status route requires its own exact projection
    # outcome kind before staging: a foreign outcome kind keeps the
    # fixed setup refusal with no staged result.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    foreign_health = pss.ReadinessOutcome(pss.READINESS_READY)
    monkeypatch.setattr(pss, "project_liveness",
                        lambda: foreign_health)
    result = _call(_handoff(hpe.HTTPRouteKind.HEALTH))
    _assert_refused(result, hpr.REASON_COMBINATION)
    foreign_readiness = pss.LivenessOutcome(pss.LIVENESS_ALIVE)
    monkeypatch.setattr(
        pss, "project_readiness",
        lambda *args, **kwargs: foreign_readiness)
    result = _call(_handoff(hpe.HTTPRouteKind.READINESS),
                   selection=_bare_selection())
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["stage"] == 0
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0


def test_liveness_projector_setup_error_keeps_the_fixed_refusal(
        monkeypatch):
    # The liveness projector's typed setup error keeps the existing
    # fixed setup refusal, unchanged.
    counts = _counts()
    _install_spies(monkeypatch, counts)

    def raising_liveness():
        raise pss.ServingStatusError(pss.ERROR_OUTCOME)

    monkeypatch.setattr(pss, "project_liveness", raising_liveness)
    result = _call(_handoff(hpe.HTTPRouteKind.HEALTH))
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["stage"] == 0


def test_partially_initialized_nominal_outcomes_keep_the_fixed_refusal(
        monkeypatch):
    # A nominal outcome whose bounded status field is not observable
    # yet keeps the same fixed combination refusal on both owned
    # status routes, before any staging.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    partial_liveness = object.__new__(pss.LivenessOutcome)
    monkeypatch.setattr(pss, "project_liveness",
                        lambda: partial_liveness)
    result = _call(_handoff(hpe.HTTPRouteKind.HEALTH))
    _assert_refused(result, hpr.REASON_COMBINATION)
    partial_readiness = object.__new__(pss.ReadinessOutcome)
    monkeypatch.setattr(
        pss, "project_readiness",
        lambda *args, **kwargs: partial_readiness)
    result = _call(_handoff(hpe.HTTPRouteKind.READINESS),
                   selection=_bare_selection())
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["stage"] == 0
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0


# --------------------------------------------- crossings at the boundary


def test_crossing_at_projection_keeps_the_fixed_refusal_without_a_partial_stage(
        monkeypatch):
    # A completion crossing the one original end at the projection
    # withholds the staged value: the fixed definite deadline refusal
    # and no partial staged result, on both owned status routes.
    real = time.monotonic
    fake = {"now": real()}
    monkeypatch.setattr(time, "monotonic", lambda: fake["now"])
    end = fake["now"] + 0.5
    selection, facts = _ready_online_qualified()

    real_readiness = pss.project_readiness

    def crossing_readiness(*args, **kwargs):
        fake["now"] = end + 0.1
        return real_readiness(*args, **kwargs)

    real_liveness = pss.project_liveness

    def crossing_liveness():
        fake["now"] = end + 0.1
        return real_liveness()

    monkeypatch.setattr(pss, "project_readiness", crossing_readiness)
    monkeypatch.setattr(pss, "project_liveness", crossing_liveness)
    for kind in (hpe.HTTPRouteKind.READINESS, hpe.HTTPRouteKind.HEALTH):
        # A fresh pre-crossing start for each owned status route.
        fake["now"] = end - 0.5
        handoff = _handoff(kind, end=end)
        if kind is hpe.HTTPRouteKind.READINESS:
            result = _call(handoff, selection=selection, **facts)
        else:
            result = _call(handoff)
        _assert_refused(result, pooa._DEADLINE_EXPIRED)


def test_final_cutoff_crossing_the_original_end_withholds_the_stage(
        monkeypatch):
    # The exact final cutoff of the existing stage, reached through
    # the entry: the complete staged value is constructed first and
    # the one final clock observation after construction and
    # immediately before release withholds it when it crosses the
    # same original end.
    end = 110.0
    state = {"now": 100.0}
    monkeypatch.setattr(time, "monotonic", lambda: state["now"])
    selection, facts = _ready_online_qualified()
    handoff = _handoff(hpe.HTTPRouteKind.READINESS, end=end)
    actual = hpr.HTTPResponseStaged

    def observed_creation(*args, **kwargs):
        result = actual(*args, **kwargs)
        state["now"] = end
        return result

    monkeypatch.setattr(hpr, "time",
                        SimpleNamespace(monotonic=lambda: state["now"]))
    monkeypatch.setattr(hpr, "HTTPResponseStaged", observed_creation)
    result = _call(handoff, selection=selection, **facts)
    _assert_refused(result, pooa._DEADLINE_EXPIRED)


# ------------------------------------------------------- stage cap coverage


def test_ordinary_stage_cap_bounds_the_status_route(monkeypatch):
    # The ordinary stage cap remains covered through the entry: a cap
    # below the exact token length keeps the fixed cap refusal, and a
    # cap at or above it stages the complete nominal result.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    selection, facts = _ready_online_qualified()
    handoff = _handoff(hpe.HTTPRouteKind.READINESS)
    result = _call(handoff, selection=selection, cap=4, **facts)
    _assert_refused(result, hpr.REASON_CAP)
    result = _call(handoff, selection=selection, cap=5, **facts)
    assert type(result) is hpr.HTTPResponseStaged
    assert result.status == 200
    assert result.body == b"ready"
    # The unavailable token is eleven bytes long.
    facts["snapshot"] = _snapshot(policy_epoch=EPOCH_B)
    result = _call(handoff, selection=selection, cap=10, **facts)
    _assert_refused(result, hpr.REASON_CAP)
    result = _call(handoff, selection=selection, cap=11, **facts)
    assert result.status == 503
    assert result.body == b"unavailable"
    assert counts["stage"] == 4


@pytest.mark.parametrize("cap", [0, -1, True, "1024", None, 10.5])
def test_foreign_cap_keeps_the_fixed_cap_refusal(cap, monkeypatch):
    # The stage owns the cap: a foreign configured cap keeps the
    # fixed cap refusal after the nominal projection.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _handoff(hpe.HTTPRouteKind.HEALTH)
    result = _call(handoff, cap=cap)
    _assert_refused(result, hpr.REASON_CAP)
    assert counts["liveness"] == 1
    assert counts["readiness"] == 0
    assert counts["stage"] == 1


# ----------------------------- the reviewed input owner witnesses


def _input_call(stream, reader, *, end):
    # The reviewed input owner entry over the one already accepted
    # test-owned stream, under the same exact original end.
    return sio.read_online_serving_input(
        stream,
        end=end,
        head_bound_bytes=HEAD_BOUND,
        read_bound_bytes=READ_BOUND,
        body_ceiling_bytes=CEILING,
        request_id=REQUEST_ID,
        reader=reader,
        max_result_count=_MAX_RESULT_COUNT,
        supported_retrieval_modes=_MODES,
        supported_response_languages=_LANGUAGES,
    )


def test_genuine_input_owner_health_stages_the_exact_alive_response(
        tmp_path, monkeypatch):
    # The real body-free health handoff produced by the reviewed
    # input owner - independently composed over a test-owned
    # connected socketpair and the bounded private policy root -
    # passes the actual returned input object to the status entry
    # under the same end and reaches the live-process observation
    # and the exact minimal owned staged state end-for-end.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    root = _make_root(tmp_path / "policy")
    reader = _reader(root)
    owner, peer = _pair()
    owner.settimeout(1.25)
    peer.sendall(_raw_head("GET", "/healthz",
                           [(b"Authorization", AUTH)]))
    end = time.monotonic() + 5.0
    handoff = _input_call(owner, reader, end=end)
    assert handoff.envelope.route is hpe.HTTPRouteKind.HEALTH
    assert handoff.end == end
    assert handoff.route_admission is None
    assert handoff.consumed_prefix_bytes == 0
    assert handoff.supplied_form == SUPPLIED
    assert handoff.unconsumed_suffix == b""
    result = _call(handoff)
    assert type(result) is hpr.HTTPResponseStaged
    assert result.kind == hpr.KIND_STAGED
    assert result.status == 200
    assert result.body == b"alive"
    assert result.head == _head_bytes(200, "alive")
    assert counts["liveness"] == 1
    assert counts["readiness"] == 0
    assert counts["stage"] == 1
    assert counts["route_admission"] == 0
    args, kwargs = counts["stage_calls"][0]
    assert args[0] == 200
    assert args[1] == hpr.CONTENT_STATUS
    assert args[2] == "alive"
    assert kwargs["end"] == handoff.end
    assert kwargs["end"] is handoff.end
    assert kwargs["body_cap_bytes"] == CAP
    owner.close()
    peer.close()


def test_genuine_input_owner_readiness_stages_the_exact_ready_token(
        tmp_path, monkeypatch):
    # The real body-free readiness handoff produced by the reviewed
    # input owner under the same end reaches the reviewed passing
    # observation fixture and stages the exact minimal owned ready
    # state, with only the bounded status and wire fields outward.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    root = _make_root(tmp_path / "policy")
    reader = _reader(root)
    owner, peer = _pair()
    owner.settimeout(1.25)
    peer.sendall(_raw_head("GET", "/readyz",
                           [(b"Authorization", AUTH)]))
    end = time.monotonic() + 5.0
    handoff = _input_call(owner, reader, end=end)
    assert handoff.envelope.route is hpe.HTTPRouteKind.READINESS
    assert handoff.end == end
    assert handoff.route_admission is None
    assert handoff.consumed_prefix_bytes == 0
    assert handoff.supplied_form == SUPPLIED
    assert handoff.unconsumed_suffix == b""
    selection, facts = _ready_online_qualified()
    result = _call(handoff, selection=selection, **facts)
    assert type(result) is hpr.HTTPResponseStaged
    assert result.kind == hpr.KIND_STAGED
    assert result.status == 200
    assert result.body == b"ready"
    assert result.head == _head_bytes(200, "ready")
    assert counts["liveness"] == 0
    assert counts["readiness"] == 1
    assert counts["stage"] == 1
    assert counts["route_admission"] == 0
    args, kwargs = counts["stage_calls"][0]
    assert args[0] == 200
    assert args[2] == "ready"
    assert kwargs["end"] is handoff.end
    owner.close()
    peer.close()


@pytest.mark.parametrize(
    "target,route",
    [
        ("/healthz", hpe.HTTPRouteKind.HEALTH),
        ("/readyz", hpe.HTTPRouteKind.READINESS),
    ],
)
def test_input_owner_following_bytes_stay_owned_outside_the_stage(
        target, route, tmp_path, monkeypatch):
    # The head and the following bytes arrive in the one read: the
    # fixture with buffered following bytes observes unchanged
    # ownership throughout - the retained bytes stay with the
    # enclosing input owner, the status entry stages the exact
    # minimal owned state, and the retained bytes and the supplied
    # form never enter the staged result.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    root = _make_root(tmp_path / "policy")
    reader = _reader(root)
    owner, peer = _pair()
    owner.settimeout(1.25)
    trailing = b"same-read-following-bytes"
    wire = (_raw_head("GET", target, [(b"Authorization", AUTH)])
            + trailing)
    assert len(wire) < READ_BOUND
    peer.sendall(wire)
    end = time.monotonic() + 5.0
    handoff = _input_call(owner, reader, end=end)
    assert handoff.envelope.route is route
    assert handoff.end == end
    assert handoff.route_admission is None
    assert handoff.consumed_prefix_bytes == 0
    assert handoff.supplied_form == SUPPLIED
    assert handoff.unconsumed_suffix == trailing
    if route is hpe.HTTPRouteKind.READINESS:
        selection, facts = _ready_online_qualified()
        result = _call(handoff, selection=selection, **facts)
        assert result.body == b"ready"
        assert result.head == _head_bytes(200, "ready")
        assert counts["readiness"] == 1
        assert counts["liveness"] == 0
    else:
        result = _call(handoff)
        assert result.body == b"alive"
        assert result.head == _head_bytes(200, "alive")
        assert counts["liveness"] == 1
        assert counts["readiness"] == 0
    assert type(result) is hpr.HTTPResponseStaged
    assert result.status == 200
    assert counts["stage"] == 1
    assert counts["route_admission"] == 0
    # Unchanged ownership throughout: the retained buffered bytes
    # and the supplied form stay with the enclosing input owner,
    # nothing of the head or the following bytes stays pending, and
    # no retained or supplied material enters the staged result.
    assert handoff.unconsumed_suffix == trailing
    assert handoff.supplied_form == SUPPLIED
    assert not _pending(owner)
    assert trailing not in result.body
    assert SUPPLIED not in result.body
    assert owner.gettimeout() == 1.25
    owner.close()
    peer.close()


# --------------------- input handoff controls before projection


def test_foreign_input_handoff_keeps_the_fixed_refusal_before_any_projection(
        monkeypatch):
    # Every foreign value, and a nominal input handoff whose owned
    # fields are not observable yet, keeps the fixed combination
    # refusal before any projection.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    end = time.monotonic() + 5.0
    for handoff in (object(), "healthz", 7, None):
        result = ssr.serve_status_route(handoff, end=end,
                                        body_cap_bytes=CAP)
        _assert_refused(result, hpr.REASON_COMBINATION)
    handoff = object.__new__(sio.ServingInputHandoff)
    result = ssr.serve_status_route(handoff, end=end,
                                    body_cap_bytes=CAP)
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0
    assert counts["route_admission"] == 0


@pytest.mark.parametrize(
    "missing", ["envelope", "end", "route_admission",
                "consumed_prefix_bytes", "supplied_form",
                "unconsumed_suffix"])
def test_incomplete_nominal_input_handoff_keeps_the_fixed_refusal(
        missing, monkeypatch):
    # Every owned field of the exact accepted input handoff is bound
    # before any projection: a partial nominal input keeps the fixed
    # combination refusal.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    end = time.monotonic() + 5.0
    handoff = object.__new__(sio.ServingInputHandoff)
    values = {
        "envelope": _envelope(hpe.HTTPRouteKind.HEALTH),
        "end": end,
        "route_admission": None,
        "consumed_prefix_bytes": 0,
        "supplied_form": SUPPLIED,
        "unconsumed_suffix": b"",
    }
    for field, value in values.items():
        if field is not missing:
            object.__setattr__(handoff, field, value)
    result = ssr.serve_status_route(handoff, end=end,
                                    body_cap_bytes=CAP)
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0
    assert counts["route_admission"] == 0


@pytest.mark.parametrize(
    "fields",
    [
        dict(supplied_form="supplied"),
        dict(supplied_form=object()),
        dict(supplied_form=SUPPLIED, suffix=None),
    ],
)
def test_foreign_retained_input_handoff_fields_keep_the_fixed_refusal(
        fields, monkeypatch):
    # The retained byte fields of the exact accepted input handoff
    # are the exact primitive form (the converted supplied form or
    # its absence, the exact remaining buffered bytes): a foreign
    # retained field keeps the fixed combination refusal before any
    # projection.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _input_handoff(hpe.HTTPRouteKind.HEALTH, **fields)
    result = _call(handoff)
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0


@pytest.mark.parametrize("consumed", [1, -1, True, "0", 0.0])
def test_nonzero_or_foreign_consumed_prefix_on_input_handoff_keeps_the_fixed_refusal(
        consumed, monkeypatch):
    # The body-free input handoff carries the exactly zero consumed
    # prefix count with the exact integer type.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _input_handoff(hpe.HTTPRouteKind.HEALTH, consumed=consumed)
    result = _call(handoff)
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0
    assert counts["route_admission"] == 0


def test_present_application_admission_on_input_handoff_keeps_the_fixed_refusal(
        monkeypatch):
    # The body-free input handoff carries no route outcome: a
    # populated application admission is a fixed refusal before any
    # projection.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _input_handoff(hpe.HTTPRouteKind.READINESS,
                             route_admission=object())
    result = _call(handoff)
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0


@pytest.mark.parametrize("kind", [hpe.HTTPRouteKind.SEARCH,
                                  hpe.HTTPRouteKind.ANSWER])
def test_foreign_route_on_input_handoff_keeps_the_fixed_refusal_before_projection(
        kind, monkeypatch):
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _input_handoff(kind,
                             envelope=_envelope(kind, body_length=16))
    result = _call(handoff)
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0


def test_foreign_envelope_on_input_handoff_is_bound_before_projection(
        monkeypatch):
    # The accepted envelope of the exact accepted input handoff is
    # re-admitted field for field before any projection.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _input_handoff(
        hpe.HTTPRouteKind.READINESS,
        envelope=_envelope(hpe.HTTPRouteKind.READINESS, method="POST"))
    result = _call(handoff)
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0


def test_mismatched_or_foreign_end_on_input_handoff_keeps_the_fixed_end_refusal(
        monkeypatch):
    # A mismatched or foreign supplied end, and a foreign stored end
    # on the exact accepted input handoff, keep the fixed end refusal
    # before any projection.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    now = time.monotonic()
    handoff = _input_handoff(hpe.HTTPRouteKind.HEALTH, end=now + 5.0)
    for end in (handoff.end + 0.1, handoff.end - 0.1, 5, True, None,
                float("nan"), float("inf"), "5.0", now + 61.0):
        if end is None:
            result = ssr.serve_status_route(handoff, end=None,
                                            body_cap_bytes=CAP)
        else:
            result = _call(handoff, end=end)
        _assert_refused(result, hpr.REASON_END)
    handoff_b = _input_handoff(hpe.HTTPRouteKind.HEALTH, end=5)
    result = _call(handoff_b)
    _assert_refused(result, hpr.REASON_END)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0


def test_expired_end_on_input_handoff_keeps_the_definite_deadline_refusal(
        monkeypatch):
    # The original end already at or past the current monotonic time
    # on the exact accepted input handoff keeps the fixed definite
    # deadline refusal before any work.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    real = time.monotonic
    fake = {"now": real()}
    monkeypatch.setattr(time, "monotonic", lambda: fake["now"])
    handoff = _input_handoff(hpe.HTTPRouteKind.READINESS,
                             end=fake["now"])
    result = _call(handoff)
    _assert_refused(result, pooa._DEADLINE_EXPIRED)
    assert counts["liveness"] == 0
    assert counts["readiness"] == 0
    assert counts["stage"] == 0


def test_foreign_readiness_observation_on_input_handoff_keeps_the_established_refusal(
        monkeypatch):
    # A foreign readiness observation on the exact accepted input
    # handoff retains the established fixed content-free setup
    # refusal with no staged result.
    counts = _counts()
    _install_spies(monkeypatch, counts)
    handoff = _input_handoff(hpe.HTTPRouteKind.READINESS)
    result = _call(handoff, selection=_bare_selection(),
                   profile=object())
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert counts["readiness"] == 1
    assert counts["liveness"] == 0
    assert counts["stage"] == 0
