"""Bounded current-readiness proof witnesses over the normal private
serving connection and status route (objective 014,
PAR-014-SERVING-CURRENT-READINESS-A).

Offline and fully synthetic: every stream is a test-owned connected
UNIX socketpair or a real queued private loopback connection, every
policy publication is a real trusted-writer fixture over a
disposable private root, and the test-side wire emitter is an
independent re-derivation of the reviewed component grammar, so the
composed route and the composed connection are never their own
oracle.  Witnesses the accepted readiness request observing the
actual selected policy through the reviewed current policy
observation owner once per operation under the admitted original
end, the exact observed policy reaching the existing readiness
projection as its sole policy input, the serial configured entry
advancing the actual selection between two readiness operations -
the first yielding the exact ready bytes and the second the exact
unavailable bytes while the other trusted observations stay the
earlier values, so a supplied fixed status policy cannot replace
the stale current observation - and the bounded controls: the typed
in-time observation refusal keeping the existing unavailable shape
under the otherwise nominal selection, the missing or foreign
observation result keeping the fixed combination refusal, the
absent current reader keeping the fixed unavailable readiness with
the policy input absent, the crossing of the original end
withholding the staged bytes, the observer interruption preserving
its identity, and the liveness, rejected body-free handoff and
non-status route witnesses keeping zero policy observation work.
The retained status-route, connection and configured-entry
witnesses pass unchanged.
Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import hashlib
import json
import os
import socket
import time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import private_policy_capture as ppc
from slaif_raggedized_helper import private_policy_payload as payload_install
from slaif_raggedized_helper import private_online_http_envelope as hpe
from slaif_raggedized_helper import private_online_http_response as hpr
from slaif_raggedized_helper import private_online_listener as pol
from slaif_raggedized_helper import private_online_operation_admission as pooa
from slaif_raggedized_helper import private_online_serving_connection as conn
from slaif_raggedized_helper import private_online_serving_entry as entry
from slaif_raggedized_helper import (
    private_online_serving_policy_observation as psop,
)
from slaif_raggedized_helper import private_online_serving_process as proc
from slaif_raggedized_helper import (
    private_online_serving_request_handoff as hsrf,
)
from slaif_raggedized_helper import private_online_serving_slots as sots
from slaif_raggedized_helper import private_online_serving_status as pss
from slaif_raggedized_helper import (
    private_online_serving_status_route as ssr,
)
from slaif_raggedized_helper import private_online_serving_turn as turn
from slaif_raggedized_helper import rerank_profile_readiness as rpr
from slaif_raggedized_helper.schema import QualificationRecord

REQUEST_ID = "synthetic-request-014"
CEILING = 4096
CAP = 1024
CHUNK = 65536
HEAD_BOUND = 8192
READ_BOUND = 1024
_MAX_RESULT_COUNT = 2
_MODES = frozenset({"hybrid"})
_LANGUAGES = frozenset({"en"})

# The bounded policy fixture: the exact test-side wire emitter of
# the reviewed operation admission evidence, retained from the
# reviewed connection suite.
_KIND = "slaif-current-policy-selection-v1"
_SELECTION = "current-policy.json"
_MAGIC = b"slaif-supplied-policy-view-v1\n"
SUPPLIED = b"synthetic-supp-bytes-" + b"a" * 22  # exactly 43
AUTH = b"Bearer " + SUPPLIED
PRINCIPAL_ID = "alpha-1"
VERIFIER = hashlib.sha256(SUPPLIED).digest()
OPERATIONS_SRC = ("sources:read",)
CORPORA = ("corpus-a",)
VERSIONS = ("v1",)
LABELS = ("label-a", "label-b")

SNAPSHOT_ID = "sha256:" + hashlib.sha256(b"synthetic-snapshot-a").hexdigest()
ROUTE_ID = "sha256:" + hashlib.sha256(b"synthetic-route-a").hexdigest()
CODE_SCOPE = "code-synthetic-a"
MODEL_SCOPE = "model-synthetic-a"
RUNTIME_SCOPE = "runtime-synthetic-a"
EPOCH = 3

EXAMPLE_CONFIG = (Path(__file__).resolve().parents[2] / "config"
                  / "examples" / "example-config.json")

# The standard HTTP/1.1 reason phrases the exact head bytes must
# carry, witnessed independently of the module's own table.
_PHRASES = {
    200: "OK",
    400: "Bad Request",
    404: "Not Found",
    503: "Service Unavailable",
}

# The two distinct configured durations of the approved fixture:
# the accept wait and the separate operation duration.
ACCEPT_WAIT = 0.25
OPERATION_DURATION = 0.5

# The one approved fixture: the shipped synthetic generator block
# plus the explicit private listener and the two distinct timing
# values as a single JSON application file.
_GENERATOR_BLOCK = {
    "route": {
        "base_url": "http://gateway.invalid/v1",
        "model": "Qwen3.8-27B-Q6",
        "api": "v1-responses",
        "timeout_seconds": 60,
    },
    "context_expected_tokens": 32768,
    "output_reserve_tokens": 1536,
    "deadline_seconds": 120,
    "max_inflight": 1,
}

_SELECTED_PROFILES = None


class _Interrupt(BaseException):
    """A non-Exception interruption of the owned reader operation."""


def _selected_profiles():
    # The existing selector's result over the shipped synthetic
    # example configuration.
    global _SELECTED_PROFILES
    if _SELECTED_PROFILES is None:
        selection = rpr.select_profiles(cfg.load_config(str(EXAMPLE_CONFIG)))
        assert selection.status == rpr.SELECTION_SELECTED
        assert selection.rerank is not None and selection.query is not None
        _SELECTED_PROFILES = selection
    return _SELECTED_PROFILES


# ------------------------------------------------------------- builders


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _pair():
    owner, peer = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    return owner, peer


def _end(later=5.0):
    return time.monotonic() + later


def _raw_head(method, target, fields=()):
    # The exact test-side wire of one bounded HTTP/1.1 head.
    raw = (method + " " + target + " HTTP/1.1\r\n").encode("ascii")
    for name, value in fields:
        raw += name + b": " + value + b"\r\n"
    return raw + b"\r\n"


def _health_head(auth=AUTH):
    fields = [(b"Host", b"synthetic-014")]
    if auth is not None:
        fields.append((b"Authorization", auth))
    return _raw_head("GET", "/healthz", fields)


def _ready_head(auth=AUTH):
    fields = [(b"Host", b"synthetic-014")]
    if auth is not None:
        fields.append((b"Authorization", auth))
    return _raw_head("GET", "/readyz", fields)


def _ready_head_wrong_method(auth=AUTH):
    # The body-free readiness route without its one allowed method:
    # the envelope's fixed method-not-allowed refusal.
    fields = [(b"Host", b"synthetic-014")]
    if auth is not None:
        fields.append((b"Authorization", auth))
    return _raw_head("POST", "/readyz", fields)


def _image_head():
    # The body-free image route carries no authorization: the
    # absent form stays with the input owner.
    return _raw_head("GET", "/v1/images/img-1",
                     [(b"Host", b"synthetic-014")])


def _head_bytes(status, kind, length):
    # The independent head oracle: the exact finite head bytes the
    # reviewed stage must produce.
    return (f"HTTP/1.1 {status} {_PHRASES[status]}\r\n"
            f"Content-Type: {kind}\r\n"
            f"Content-Length: {length}\r\n"
            f"Connection: close\r\n"
            f"\r\n").encode("ascii")


def _refusal_document(status, code, message, request_id=REQUEST_ID):
    # The independent document oracle: the exact complete bounded
    # JSON refusal document bytes the reviewed renderer produces.
    return json.dumps(
        {"code": code, "message": message, "request_id": request_id},
        ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def _read_all(peer, timeout=1.25):
    # Every byte the peer accepts until the closed connection or
    # the bounded timeout: the one response on the wire, or none.
    peer.settimeout(timeout)
    data = b""
    while True:
        try:
            chunk = peer.recv(65536)
        except (TimeoutError, BlockingIOError, OSError):
            break
        if not chunk:
            break
        data += chunk
    return data


def _counting_close(monkeypatch):
    # The owned close counter at the exact accepted socket class
    # boundary: the real bound close is always the one actually
    # called, counted over the test's owned sockets only.
    calls = {"close": 0}
    original_close = socket.socket.close

    def counting(self):
        calls["close"] += 1
        return original_close(self)

    monkeypatch.setattr(socket.socket, "close", counting)
    return calls


def _deps(overrides=None):
    # The complete trusted dependency set: bounded synthetic
    # values for the unused arms, the real operator-configured
    # slot pool and the real status observations where supplied.
    deps = dict(
        head_bound_bytes=HEAD_BOUND, read_bound_bytes=READ_BOUND,
        body_ceiling_bytes=CEILING, body_cap_bytes=CAP,
        send_chunk_bytes=CHUNK, max_result_count=_MAX_RESULT_COUNT,
        supported_retrieval_modes=_MODES,
        supported_response_languages=_LANGUAGES,
        slots=sots.ServingOperationSlots(2, 1), originals=None,
        derived=None, store_root=None, encoder=None, composition=None,
        expected_snapshot_id=None, expected_generation=None,
        owners=None, grants=None, restrictions=None,
        template_id=None, policy=None, policy_observation=None,
        default_result_count=2, count=2, budget=1,
        count_sequence=(), generator=None, output_reserve=1,
        deadline_seconds=1.0, support_plan=None,
        annotation_owner=None, address_owner=None,
        byte_ceiling=CEILING, revision_bindings={}, reader=None,
    )
    if overrides is not None:
        deps.update(overrides)
    return deps


def _call(stream, end, request_id=REQUEST_ID, **deps):
    return conn.serve_online_serving_connection(
        stream, end=end, request_id=request_id, **_deps(deps))


def _entry_call(config_path, stop, **deps):
    return entry.serve_private_serving_entry(
        config_path, stop_requested=stop, **_deps(deps))


def _loopback_listener(backlog=64):
    # The exact typed private loopback setup: the literal host
    # primitive, explicit port zero and the bounded backlog.
    return pol.bootstrap_private_listener(
        pol.EXACT_LOOPBACK_HOST, 0, backlog)


# ------------------------------------------------------- status fixture


def _profile_report():
    # The nominal report's default configured identity pair is the
    # canonical selected pair with its canonical roles.
    selected = _selected_profiles()
    selection = rpr.SelectionReport(
        rpr.SELECTION_SELECTED, selected.rerank, selected.query, None)
    readiness = rpr.ReadinessAssessment(
        rpr.READINESS_READY, (), True, True, "qualified", ())
    return rpr.ProfileReadinessReport(selection, readiness)


def _ready_facts():
    # The reviewed passing observation fixture at the selected
    # epoch: the trusted GATEWAY-01 qualification evidence bound to
    # the selected route and declared scopes and the serving owner's
    # current epoch-bound profile observation.  The policy slots
    # stay with the caller: the real policy capture reader in these
    # witnesses.
    selected = _selected_profiles()
    selection = pss.ServingStatusSelection(
        serving_mode=pss.SERVING_MODE_ONLINE, snapshot_id=SNAPSHOT_ID,
        policy_epoch=EPOCH, route_identity=ROUTE_ID, code_scope=CODE_SCOPE,
        model_scope=MODEL_SCOPE, runtime_scope=RUNTIME_SCOPE,
        rerank_profile=selected.rerank, query_profile=selected.query)
    facts = dict(
        snapshot=pss.SnapshotObservation(snapshot_id=SNAPSHOT_ID,
                                         policy_epoch=EPOCH, ready=True),
        gateway=pss.GatewayObservation(
            route_identity=ROUTE_ID, policy_epoch=EPOCH, ready=True,
            route_evidence=pss.RouteEvidence(
                route_identity=ROUTE_ID, api=pss.GATEWAY_RESPONSES_API,
                qualification=QualificationRecord(
                    test_name=pss.GATEWAY_QUALIFICATION_TEST_NAME,
                    recorded_at=datetime(2026, 12, 24, tzinfo=timezone.utc),
                    code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
                    runtime_scope=RUNTIME_SCOPE, mode="live",
                    status="pass"))),
        profile=pss.ProfileObservation(_profile_report(), EPOCH))
    return selection, facts


def _status_handoff(kind, end):
    # The exact original serving handoff of the one bounded
    # body-free status route shape.
    envelope = hpe.AdmittedHTTPEnvelope(
        route=kind, method=hpe.ROUTE_METHODS[kind], revision_id=None,
        span_id=None, image_id=None, body_length=None)
    return hsrf.ServingRequestHandoff(envelope, end, None, 0)


# ------------------------------------------------------- route spies


def _observation_spy(monkeypatch, record):
    # The reviewed current policy observation owner: every call
    # recorded with its exact argument form and result before
    # delegating to the real reviewed owner.
    real = psop.observe_current_serving_policy

    def spy(reader, **kwargs):
        result = real(reader, **kwargs)
        record.append((reader, kwargs, result))
        return result

    monkeypatch.setattr(psop, "observe_current_serving_policy", spy)
    return spy


def _projection_spy(monkeypatch, record):
    # The readiness projection: every call recorded with its exact
    # argument form and result before delegating to the real
    # reviewed projection.
    real = pss.project_readiness

    def spy(*args, **kwargs):
        result = real(*args, **kwargs)
        record.append((args, kwargs, result))
        return result

    monkeypatch.setattr(pss, "project_readiness", spy)


def _projection_counters(monkeypatch, counts):
    # The live-process and readiness projections: the one work-item
    # counts of the status arm.
    real_liveness = pss.project_liveness
    real_readiness = pss.project_readiness

    def counting_liveness():
        counts["liveness"] += 1
        return real_liveness()

    def counting_readiness(*args, **kwargs):
        counts["readiness"] += 1
        return real_readiness(*args, **kwargs)

    monkeypatch.setattr(pss, "project_liveness", counting_liveness)
    monkeypatch.setattr(pss, "project_readiness", counting_readiness)
    return counts


def _stage_spy(monkeypatch, record):
    # The existing exact HTTP stage: every call recorded with its
    # exact arguments before delegating to the real reviewed stage.
    real = hpr.stage_http_response

    def spy(*args, **kwargs):
        record.append((args, kwargs))
        return real(*args, **kwargs)

    monkeypatch.setattr(hpr, "stage_http_response", spy)


def _route_spy(monkeypatch, record):
    # The reviewed status route: every call recorded with its exact
    # arguments before delegating to the real reviewed route.
    real = ssr.serve_status_route

    def spy(*args, **kwargs):
        record.append((args, kwargs))
        return real(*args, **kwargs)

    monkeypatch.setattr(ssr, "serve_status_route", spy)


def _assert_refused(result, reason):
    assert type(result) is hpr.HTTPResponseStagingRefused
    assert result.kind == hpr.KIND_REFUSED
    assert result.reason == reason
    assert result.reason in hpr.RESPONSE_STAGING_REASONS
    assert not hasattr(result, "head")
    assert not hasattr(result, "body")


# ------------------------------------------------------ policy fixture


def _u32(value):
    return value.to_bytes(4, "big")


def _s(text):
    return _u32(len(text.encode("utf-8"))) + text.encode("utf-8")


def encode_principal(principal_id, verifier, operations, corpora=(),
                     versions=(), labels=()):
    # Independent test-side wire framing per the typed component
    # grammar, retained from the reviewed connection suite.
    parts = [_s(principal_id), _u32(32) + verifier,
             _u32(len(operations))]
    for operation in operations:
        parts.append(_s(operation))
    parts.append(_u32(1))
    for values in (corpora, versions, labels):
        parts.append(_u32(len(values)))
        for value in values:
            parts.append(_s(value))
    return b"".join(parts)


def encode_policy(principals, documents):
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


def _install_policy(base, name, principals, documents):
    # The real current-policy writer installs the exact admitted
    # wire bytes at their immutable digest name; selection remains
    # a separate trusted-writer publication.
    root = base / name
    root.mkdir(mode=0o700)
    os.chmod(str(root), 0o700)
    payload = encode_policy(principals, documents)
    receipt = payload_install.install_policy_payload(
        payload, directory=str(root), deadline_ms=30000)
    assert receipt.outcome is payload_install.PayloadInstallOutcome.INSTALLED
    return root, payload


def _publish_selection(root, generation, payload):
    # Trusted-writer fixture role: publish one new selected record.
    repl = Path(root).parent / ("swap-" + str(generation) + ".json")
    _write_private(repl, _render_selection(generation, len(payload),
                                           _digest(payload)))
    os.replace(str(repl), str(Path(root) / _SELECTION))


def _principal():
    return (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS,
            LABELS)


def _policy_root(base, name, generation=EPOCH):
    # The real current-policy publication: one bounded reader root
    # over the admitted principal at the exact selected generation.
    root, payload = _install_policy(base, name, [_principal()], ())
    _publish_selection(root, generation, payload)
    return root


# ---------------------------------------------------------- entry fixture


def _fixture_payload():
    return {
        "schema_version": 1,
        "generator": dict(_GENERATOR_BLOCK),
        "direct_generation": {"enabled": False},
        "serving_listener": {
            "host": pol.EXACT_LOOPBACK_HOST, "port": 0, "backlog": 64,
        },
        "serving_process": {
            "accept_wait_seconds": ACCEPT_WAIT,
            "operation_duration_seconds": OPERATION_DURATION,
        },
    }


def _scratch(tmp_path):
    # The private disposable scratch of one targeted run: mode
    # 0700 over the owned test path.
    scratch = tmp_path / "entry"
    scratch.mkdir(mode=0o700, exist_ok=True)
    scratch.chmod(0o700)
    return scratch


def _write_fixture(tmp_path, name, payload):
    data = json.dumps(payload)
    path = _scratch(tmp_path) / name
    path.write_bytes(data.encode("utf-8"))
    return path


def _bootstrap_record(monkeypatch, record, listener):
    # The reviewed bootstrap owner at the module boundary: the
    # exact typed configuration recorded and the test-owned real
    # loopback listener handed off as the process listener.
    def spy(host, port, backlog):
        record.append((host, port, backlog))
        return listener

    monkeypatch.setattr(pol, "bootstrap_private_listener", spy)


class _StopState:
    """A bounded trusted stop state with an observation count."""

    def __init__(self, requested=False):
        self.requested = requested
        self.observations = 0

    def __call__(self):
        self.observations += 1
        return self.requested


# ------------------------------------------------------------------ origin


def test_module_origin_is_assigned_worktree():
    # Derived from this test file's resolved physical location
    # (tests/integration/... -> worktree root / src), so a canonical
    # transfer or CI keeps the same fail-closed origin check.
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (ssr, conn, psop, entry, turn, proc):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), \
            "module origin outside assigned worktree"


# --------------------------------------------------------- route witnesses


def test_ready_observer_reaches_the_projection_with_the_exact_observation(
        tmp_path, monkeypatch):
    # The trusted policy capture reader on the status policy slot
    # reaches the readiness projection through the reviewed current
    # policy observation owner: exactly one owner observation with
    # the exact reader and the original end, and the exact observed
    # policy as the sole policy input of the projection, staging the
    # exact ready token under the existing 200 mapping.
    root = _policy_root(tmp_path, "policy")
    reader = ppc.PolicyCaptureReader(str(root))
    selection, facts = _ready_facts()
    obs_calls = []
    _observation_spy(monkeypatch, obs_calls)
    proj_calls = []
    _projection_spy(monkeypatch, proj_calls)
    stage_calls = []
    _stage_spy(monkeypatch, stage_calls)
    end = _end()
    handoff = _status_handoff(hpe.HTTPRouteKind.READINESS, end)
    result = ssr.serve_status_route(
        handoff, end=end, body_cap_bytes=CAP, selection=selection,
        snapshot=facts["snapshot"], policy=reader, gateway=facts["gateway"],
        profile=facts["profile"])
    assert type(result) is hpr.HTTPResponseStaged
    assert result.status == 200
    assert result.body == b"ready"
    assert len(obs_calls) == 1
    observed_reader, obs_kwargs, observed = obs_calls[0]
    assert observed_reader is reader
    assert obs_kwargs["end"] is end
    assert type(observed) is pss.PolicyObservation
    assert observed.policy_epoch == EPOCH
    assert observed.ready is True
    assert len(proj_calls) == 1
    _proj_args, proj_kwargs, outcome = proj_calls[0]
    assert proj_kwargs["policy"] is observed
    assert outcome.status == pss.READINESS_READY
    assert not outcome.reasons
    assert len(stage_calls) == 1


def test_in_time_observer_refusal_keeps_the_unavailable_shape(
        tmp_path, monkeypatch):
    # The malformed root: the selection pointer names a wire file
    # the trusted root does not carry, so the in-time typed
    # observation refusal keeps the existing unavailable readiness
    # shape under the otherwise nominal selection with the exact
    # absent-policy operator reason.
    root, payload = _install_policy(tmp_path, "policy", [_principal()], ())
    _write_private(root / _SELECTION,
                   _render_selection(EPOCH, len(payload), "0" * 64))
    reader = ppc.PolicyCaptureReader(str(root))
    selection, facts = _ready_facts()
    obs_calls = []
    _observation_spy(monkeypatch, obs_calls)
    proj_calls = []
    _projection_spy(monkeypatch, proj_calls)
    end = _end()
    handoff = _status_handoff(hpe.HTTPRouteKind.READINESS, end)
    result = ssr.serve_status_route(
        handoff, end=end, body_cap_bytes=CAP, selection=selection,
        snapshot=facts["snapshot"], policy=reader, gateway=facts["gateway"],
        profile=facts["profile"])
    assert type(result) is hpr.HTTPResponseStaged
    assert result.status == 503
    assert result.body == b"unavailable"
    assert len(obs_calls) == 1
    _obs_reader, _obs_kwargs, refused = obs_calls[0]
    assert _obs_reader is reader
    assert type(refused) is psop.PrivatePolicyObservationRefusal
    assert refused.kind == psop.KIND_REFUSED
    assert refused.reason == psop.REASON_OBSERVATION
    assert len(proj_calls) == 1
    _proj_args, proj_kwargs, outcome = proj_calls[0]
    assert proj_kwargs["policy"] is None
    assert outcome.status == pss.READINESS_UNAVAILABLE
    assert outcome.reasons == (pss.REASON_POLICY_ABSENT,)


def test_observer_missing_or_foreign_result_keeps_the_combination_refusal(
        tmp_path, monkeypatch):
    # A missing or foreign observation result - not the exact
    # observed policy and not the exact fixed refusal - keeps the
    # fixed combination refusal before any projection and before any
    # stage work.
    root = _policy_root(tmp_path, "policy")
    reader = ppc.PolicyCaptureReader(str(root))
    selection, facts = _ready_facts()
    obs_calls = []
    proj_calls = []
    _projection_spy(monkeypatch, proj_calls)
    stage_calls = []
    _stage_spy(monkeypatch, stage_calls)
    end = _end()
    handoff = _status_handoff(hpe.HTTPRouteKind.READINESS, end)

    def foreign_observer(observed_reader, **kwargs):
        obs_calls.append((observed_reader, kwargs))
        return SimpleNamespace(policy_epoch=EPOCH, ready=True)

    monkeypatch.setattr(psop, "observe_current_serving_policy",
                        foreign_observer)
    result = ssr.serve_status_route(
        handoff, end=end, body_cap_bytes=CAP, selection=selection,
        snapshot=facts["snapshot"], policy=reader, gateway=facts["gateway"],
        profile=facts["profile"])
    _assert_refused(result, hpr.REASON_COMBINATION)
    assert len(obs_calls) == 1
    assert obs_calls[0][0] is reader
    assert obs_calls[0][1]["end"] is end

    def missing_observer(observed_reader, **kwargs):
        obs_calls.append((observed_reader, kwargs))
        return None

    monkeypatch.setattr(psop, "observe_current_serving_policy",
                        missing_observer)
    result_b = ssr.serve_status_route(
        handoff, end=end, body_cap_bytes=CAP, selection=selection,
        snapshot=facts["snapshot"], policy=reader, gateway=facts["gateway"],
        profile=facts["profile"])
    _assert_refused(result_b, hpr.REASON_COMBINATION)
    assert len(obs_calls) == 2
    assert obs_calls[1][0] is reader
    assert obs_calls[1][1]["end"] is end
    assert proj_calls == []
    assert stage_calls == []


def test_observer_interruption_preserves_its_identity(tmp_path, monkeypatch):
    # A non-Exception interruption raised by the owned reader
    # operation preserves its original identity across the route,
    # with no projection and no stage work.
    root = _policy_root(tmp_path, "policy")
    reader = ppc.PolicyCaptureReader(str(root))
    selection, facts = _ready_facts()
    interrupt = _Interrupt()

    def interrupting_read(*args, **kwargs):
        raise interrupt

    monkeypatch.setattr(reader, "read_selection", interrupting_read)
    proj_calls = []
    _projection_spy(monkeypatch, proj_calls)
    stage_calls = []
    _stage_spy(monkeypatch, stage_calls)
    end = _end()
    handoff = _status_handoff(hpe.HTTPRouteKind.READINESS, end)
    with pytest.raises(_Interrupt) as raised:
        ssr.serve_status_route(
            handoff, end=end, body_cap_bytes=CAP, selection=selection,
            snapshot=facts["snapshot"], policy=reader,
            gateway=facts["gateway"], profile=facts["profile"])
    assert raised.value is interrupt
    assert proj_calls == []
    assert stage_calls == []


# ------------------------------------------------ connection witnesses


def test_serial_loopback_readiness_observes_once_per_request_and_advances(
        tmp_path, monkeypatch):
    # One approved local JSON application file with the explicit
    # private listener and both distinct timing values: the normal
    # configured entry handles serial loopback readiness operations
    # under the existing timing configuration, the real current
    # policy reader riding the entry's trusted reader slot and a
    # matching fixed legacy status observation on the
    # status-policy slot.  A valid selected policy matching the
    # other trusted synthetic observations yields the exact ready
    # response; the actual selection advances before the next
    # readiness operation, and the next operation receives the
    # exact unavailable response while the other observations stay
    # the earlier trusted values, so the supplied fixed status
    # policy cannot replace the stale current observation.  Each
    # accepted readiness operation traces exactly one owner
    # observation with the exact connection reader and its original
    # end.
    fixture = _write_fixture(
        tmp_path, "entry-config.json", _fixture_payload())
    scratch = _scratch(tmp_path)
    root, payload = _install_policy(scratch, "policy", [_principal()], ())
    _publish_selection(root, EPOCH, payload)
    reader = ppc.PolicyCaptureReader(str(root))
    selection, facts = _ready_facts()
    # The matching fixed legacy status observation supplied on the
    # status-policy slot: it must not replace the stale current
    # observation of the advanced readiness operation.
    fixed = pss.PolicyObservation(EPOCH, True)
    base = _loopback_listener()
    boot_calls = []
    _bootstrap_record(monkeypatch, boot_calls, base)
    stop = _StopState()
    turn_calls = []
    real_turn = turn.serve_private_serving_turn

    def advancing_turn(listener, **kwargs):
        result = real_turn(listener, **kwargs)
        turn_calls.append((listener, kwargs, result))
        if len(turn_calls) == 1:
            # The actual selection advances before the next
            # readiness operation: the trusted-writer pointer swap.
            _publish_selection(root, EPOCH + 1, payload)
        if len(turn_calls) == 2:
            stop.requested = True
        return result

    monkeypatch.setattr(turn, "serve_private_serving_turn", advancing_turn)
    obs_calls = []
    _observation_spy(monkeypatch, obs_calls)
    route_calls = []
    _route_spy(monkeypatch, route_calls)
    proj_calls = []
    _projection_spy(monkeypatch, proj_calls)
    client_one = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, base.getsockname()[1]), timeout=5)
    client_two = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, base.getsockname()[1]), timeout=5)
    client_one.sendall(_ready_head())
    client_two.sendall(_ready_head())
    closes = _counting_close(monkeypatch)
    outcome = _entry_call(
        str(fixture), stop, reader=reader, status_policy=fixed,
        selection=selection, snapshot=facts["snapshot"],
        gateway=facts["gateway"], profile=facts["profile"])
    assert type(outcome) is proc.PrivateServingProcessOutcome
    assert outcome.kind == proc.KIND_STOPPED
    assert outcome.reason is None
    assert boot_calls == [(pol.EXACT_LOOPBACK_HOST, 0, 64)]
    assert len(turn_calls) == 2
    for listener, kwargs, result in turn_calls:
        assert listener is base
        assert kwargs["reader"] is reader
        assert type(result) is turn.PrivateServingTurnOutcome
        assert result.kind == turn.KIND_SERVED
    assert stop.observations == 3
    assert len(route_calls) == 2
    assert len(obs_calls) == 2
    (obs_reader_one, obs_kwargs_one, obs_result_one), (
        obs_reader_two, obs_kwargs_two, obs_result_two) = obs_calls
    assert obs_reader_one is reader
    assert obs_reader_two is reader
    assert type(obs_result_one) is pss.PolicyObservation
    assert type(obs_result_two) is pss.PolicyObservation
    assert obs_result_one.policy_epoch == EPOCH
    assert obs_result_two.policy_epoch == EPOCH + 1
    assert obs_result_one.ready is True
    assert obs_result_two.ready is True
    # Each accepted readiness operation traced exactly one owner
    # observation with the exact connection reader and its original
    # end: the same trusted end the status route admitted.
    (route_args_one, route_kwargs_one), (route_args_two,
                                         route_kwargs_two) = route_calls
    assert obs_kwargs_one["end"] is route_kwargs_one["end"]
    assert obs_kwargs_two["end"] is route_kwargs_two["end"]
    assert type(route_kwargs_one["end"]) is float
    assert route_kwargs_one["end"] != route_kwargs_two["end"]
    # The exact observed policy is the sole policy input of the
    # projection; a supplied fixed status policy cannot replace the
    # absent or stale current observation.
    assert len(proj_calls) == 2
    (_pa_one, proj_kwargs_one, proj_outcome_one), (
        _pa_two, proj_kwargs_two, proj_outcome_two) = proj_calls
    assert proj_kwargs_one["policy"] is obs_result_one
    assert proj_outcome_one.status == pss.READINESS_READY
    assert not proj_outcome_one.reasons
    assert proj_kwargs_two["policy"] is obs_result_two
    assert proj_outcome_two.status == pss.READINESS_UNAVAILABLE
    # The other trusted observations stay the earlier values: the
    # observed policy at the advanced generation is the one stale
    # input against the selection's declared epoch.
    assert proj_outcome_two.reasons == (pss.REASON_POLICY_STALE,)
    # The supplied fixed legacy status observation never reached
    # the projection: the sole policy input of each readiness
    # projection is the exact current observation.
    assert proj_kwargs_one["policy"] is not fixed
    assert proj_kwargs_two["policy"] is not fixed
    assert proj_kwargs_two["policy"].policy_epoch == EPOCH + 1
    assert _read_all(client_one, timeout=5) == (
        _head_bytes(200, hpr.CONTENT_STATUS, 5) + b"ready")
    assert _read_all(client_two, timeout=5) == (
        _head_bytes(503, hpr.CONTENT_STATUS, 11) + b"unavailable")
    assert closes["close"] == 3  # two peers by the connected owner, one listener by the process
    client_one.close()
    client_two.close()


def test_liveness_keeps_zero_policy_observation_work(tmp_path, monkeypatch):
    # The liveness route over the real accepted stream keeps the
    # exact alive response with zero policy observation work and
    # zero readiness projection, the trusted reader on the reader
    # slot untouched.
    root = _policy_root(tmp_path, "policy")
    reader = ppc.PolicyCaptureReader(str(root))
    selection, facts = _ready_facts()
    obs_calls = []
    _observation_spy(monkeypatch, obs_calls)
    counts = _projection_counters(monkeypatch, {"liveness": 0,
                                                "readiness": 0})
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    peer.sendall(_health_head())
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, reader=reader,
        selection=selection, snapshot=facts["snapshot"],
        gateway=facts["gateway"], profile=facts["profile"])
    assert outcome.kind == conn.KIND_COMPLETE
    assert outcome.reason is None
    assert _read_all(peer) == _head_bytes(200, hpr.CONTENT_STATUS, 5) + b"alive"
    assert obs_calls == []
    assert counts == {"liveness": 1, "readiness": 0}
    assert closes["close"] == 1


def test_absent_reader_keeps_the_fixed_unavailable_readiness(
        monkeypatch):
    # The readiness route with no current reader: the connection
    # hands the policy input off absent, the route keeps its fixed
    # unavailable handling with zero policy observation work, and
    # the supplied fixed legacy status observation on the
    # status-policy slot never reaches the projection.
    selection, facts = _ready_facts()
    fixed = pss.PolicyObservation(EPOCH, True)
    obs_calls = []
    _observation_spy(monkeypatch, obs_calls)
    proj_calls = []
    _projection_spy(monkeypatch, proj_calls)
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    peer.sendall(_ready_head())
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, status_policy=fixed,
        selection=selection, snapshot=facts["snapshot"],
        gateway=facts["gateway"], profile=facts["profile"])
    assert outcome.kind == conn.KIND_COMPLETE
    assert outcome.reason is None
    assert _read_all(peer) == (
        _head_bytes(503, hpr.CONTENT_STATUS, 11) + b"unavailable")
    assert obs_calls == []
    assert len(proj_calls) == 1
    _proj_args, proj_kwargs, proj_outcome = proj_calls[0]
    assert proj_kwargs["policy"] is None
    assert proj_outcome.status == pss.READINESS_UNAVAILABLE
    assert proj_outcome.reasons == (pss.REASON_POLICY_ABSENT,)
    assert closes["close"] == 1


def test_rejected_body_free_handoff_keeps_zero_policy_observation_work(
        tmp_path, monkeypatch):
    # The body-free readiness route without its one allowed method
    # keeps the envelope's fixed method-not-allowed refusal row,
    # delivered by the existing owners with zero policy observation
    # work and zero readiness projection.
    root = _policy_root(tmp_path, "policy")
    reader = ppc.PolicyCaptureReader(str(root))
    selection, facts = _ready_facts()
    obs_calls = []
    _observation_spy(monkeypatch, obs_calls)
    counts = _projection_counters(monkeypatch, {"liveness": 0,
                                                "readiness": 0})
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    peer.sendall(_ready_head_wrong_method())
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, reader=reader,
        selection=selection, snapshot=facts["snapshot"],
        gateway=facts["gateway"], profile=facts["profile"])
    assert outcome.kind == conn.KIND_COMPLETE
    assert outcome.reason is None
    document = _refusal_document(400, "method-not-allowed",
                                 "request invalid")
    wire = _head_bytes(400, hpr.CONTENT_JSON, len(document)) + document
    assert _read_all(peer) == wire
    assert obs_calls == []
    assert counts == {"liveness": 0, "readiness": 0}
    assert closes["close"] == 1


def test_non_status_route_keeps_zero_policy_observation_work(
        tmp_path, monkeypatch):
    # The ordinary non-status route continues through its existing
    # owner: the known image route keeps the existing finite
    # ready-for-delivery row with zero policy observation work and
    # zero status projection, the trusted reader on the reader
    # slot untouched.
    root = _policy_root(tmp_path, "policy")
    reader = ppc.PolicyCaptureReader(str(root))
    obs_calls = []
    _observation_spy(monkeypatch, obs_calls)
    counts = _projection_counters(monkeypatch, {"liveness": 0,
                                                "readiness": 0})
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    peer.sendall(_image_head())
    closes = _counting_close(monkeypatch)
    outcome = _call(owner, end, reader=reader)
    assert outcome.kind == conn.KIND_COMPLETE
    assert outcome.reason is None
    document = _refusal_document(404, "source-unavailable",
                                 "resource unavailable")
    wire = _head_bytes(404, hpr.CONTENT_JSON, len(document)) + document
    assert _read_all(peer) == wire
    assert obs_calls == []
    assert counts == {"liveness": 0, "readiness": 0}
    assert closes["close"] == 1


def test_crossing_of_the_original_end_withholds_the_staged_bytes(
        tmp_path, monkeypatch):
    # The original end crosses after the observation and the
    # projection completed and before the stage releases: the stage
    # end admission observes the crossing and withholds the staged
    # bytes, the connection keeps the fixed withheld account under
    # the definite deadline cause, nothing is written to the
    # accepted stream and one owned close stays owed.
    root = _policy_root(tmp_path, "policy")
    reader = ppc.PolicyCaptureReader(str(root))
    selection, facts = _ready_facts()
    real = time.monotonic
    frozen = {"now": real()}

    def controlled():
        return frozen["now"]

    monkeypatch.setattr(time, "monotonic", controlled)
    obs_calls = []
    _observation_spy(monkeypatch, obs_calls)
    proj_calls = []
    _projection_spy(monkeypatch, proj_calls)
    real_stage = hpr.stage_http_response

    def crossing_stage(*args, **kwargs):
        # The bounded fixture crossing: observed after the
        # observation and the projection completed and before the
        # stage releases, under the same original end.
        frozen["now"] = kwargs["end"] + 1.0
        return real_stage(*args, **kwargs)

    monkeypatch.setattr(hpr, "stage_http_response", crossing_stage)
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = frozen["now"] + 5.0
    peer.sendall(_ready_head())
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, reader=reader,
        selection=selection, snapshot=facts["snapshot"],
        gateway=facts["gateway"], profile=facts["profile"])
    assert outcome.kind == conn.KIND_WITHHELD
    assert outcome.reason == pooa._DEADLINE_EXPIRED
    assert _read_all(peer) == b""
    assert closes["close"] == 1
    assert len(obs_calls) == 1
    assert obs_calls[0][0] is reader
    assert obs_calls[0][1]["end"] is end
    assert type(obs_calls[0][2]) is pss.PolicyObservation
    assert len(proj_calls) == 1
    _proj_args, proj_kwargs, proj_outcome = proj_calls[0]
    assert proj_kwargs["policy"] is obs_calls[0][2]
    assert proj_outcome.status == pss.READINESS_READY
