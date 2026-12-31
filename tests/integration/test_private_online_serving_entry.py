"""Bounded private configured serving entry witnesses (objective
014, PAR-014-PRIVATE-SERVING-CONFIGURED-ENTRY-A and
PAR-014-SERVING-CONFIGURED-STARTUP-ASSEMBLY-A).

Offline and fully synthetic: one local JSON application file
supplies the explicit private listener and both timing values as
the single approved configuration, every listener is a test-owned
IPv4 loopback socket, every peer is a real queued local
connection, and the test-side wire emitter is an independent
re-derivation of the reviewed component grammar, so the composed
entry is never its own oracle.  Witnesses the normal entry
observing two bounded turns through the actual process - liveness
and unavailable readiness returning the existing exact response
bytes, the process receiving its exact valid fields, the two
distinct durations and the same trusted route resource owners,
with the trusted stop causing one terminal listener close - and
the bounded configuration witnesses: a missing file, a malformed
configuration, malformed application file bytes, an absent
serving process block, an absent serving listener block, a
foreign top-level configuration object and foreign serving block
models each returning the fixed redacted configuration refusal
before process bootstrap, with zero process calls, zero waits
and no captured raw bytes, the load interruption preserving its
original identity, and the canonical process refusal preserving
the process's existing bounded account.  The optional trusted
startup selection input is witnessed over the real policy-bound
selected enriched startup observation, the real reviewed capture
reader, the real configured selection owner and the real
resident CPU session over the controlled synthetic worker
fixture: the entry loads once, runs the existing startup
observation under the original end, derives the selection using
the same configuration, and the existing process receives the
exact derived selection and snapshot objects with the
independently supplied gateway and worker observations, the
same policy reader and the two independent configured timing
values, the original owner retaining the borrowed resources,
zero encoding or model calls and no publication mutation, with
the missing observation evidence keeping the existing bounded
unavailable readiness outcome; the malformed or partial nominal
startup input, the foreign input and the conflicting separately
supplied selection, snapshot or fallback observation keep the
fixed configuration refusal before any startup observation or
process bootstrap, the ordinary bounded startup observation
refusal, the bounded configured selection refusal and the spent
original startup end leave the process with the absent selection
and snapshot so health remains available and readiness stays
unavailable, and the observation interruption preserves its
original identity.  The retained loader, listener, turn and
process witnesses pass in the isolated local profile on both
supported Python versions.  Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import dataclasses
import hashlib
import inspect
import json
import math
import socket
import time
import types
from pathlib import Path

import pytest

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import private_online_http_response as hpr
from slaif_raggedized_helper import private_online_http_response_delivery as hrd
from slaif_raggedized_helper import private_online_listener as pol
from slaif_raggedized_helper import private_online_serving_answer as psoa
from slaif_raggedized_helper import private_online_serving_connection as conn
from slaif_raggedized_helper import private_online_serving_entry as entry
from slaif_raggedized_helper import private_online_serving_input as psin
from slaif_raggedized_helper import private_online_serving_process as proc
from slaif_raggedized_helper import private_online_serving_revision as sso
from slaif_raggedized_helper import private_online_serving_response as psrv
from slaif_raggedized_helper import private_online_serving_search as pssr
from slaif_raggedized_helper import private_online_serving_slots as sots
from slaif_raggedized_helper import private_online_serving_source_span as pssp
from slaif_raggedized_helper import private_online_serving_status as pss
from slaif_raggedized_helper import private_online_serving_status_route as ssr
from slaif_raggedized_helper import private_online_serving_turn as turn
from slaif_raggedized_helper import (
    private_online_serving_policy_observation as psop
)
from slaif_raggedized_helper import private_policy_capture as ppc
from slaif_raggedized_helper import query_embedding as q
from slaif_raggedized_helper import rerank_profile_readiness as rpr
from slaif_raggedized_helper.model_clients.gateway import (
    gateway_backend_fingerprint,
)

from test_contextualization_owned_reuse import (  # noqa: E402
    POLICY,
)
from test_enriched_snapshot_query_composition import (  # noqa: E402
    TEXT,
)
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    tree,
)
from test_enriched_verified_partition_composition import (  # noqa: E402
    _owners,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: F401
    dual,
)
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_private_online_serving_configured_selection import (  # noqa: E402, F401
    _count_encode,
    _count_loads,
    _make_root,
    _PAYLOAD,
    configured_online_world,
    GENERATION,
)

CEILING = 4096
CAP = 1024
CHUNK = 65536
HEAD_BOUND = 8192
READ_BOUND = 1024
_MAX_RESULT_COUNT = 2
_MODES = frozenset({"hybrid"})
_LANGUAGES = frozenset({"en"})

# The bounded policy fixture: the exact test-side wire emitter of
# the reviewed operation admission evidence.
SUPPLIED = b"synthetic-supp-bytes-" + b"a" * 22  # exactly 43
AUTH = b"Bearer " + SUPPLIED

SNAPSHOT_ID = "sha256:" + hashlib.sha256(b"synthetic-snapshot-a").hexdigest()
ROUTE_ID = "sha256:" + hashlib.sha256(b"synthetic-route-a").hexdigest()
CODE_SCOPE = "code-synthetic-a"
MODEL_SCOPE = "model-synthetic-a"
RUNTIME_SCOPE = "runtime-synthetic-a"
EPOCH = 3

# The two explicit configured profile names and the explicit
# synthetic gateway route of the startup selection fixture.
RERANK_NAME = "entry-configured-rerank-a"
QUERY_NAME = "entry-configured-query-a"
ROUTE_BASE_URL = "http://127.0.0.1:8140/v1"
ROUTE_MODEL = "synthetic-entry-model-a"
ROUTE_TIMEOUT = 30.5

EXAMPLE_CONFIG = (Path(__file__).resolve().parents[2] / "config"
                  / "examples" / "example-config.json")

# The standard HTTP/1.1 reason phrases the exact head bytes must
# carry, witnessed independently of the module's own table.
_PHRASES = {
    200: "OK",
    400: "Bad Request",
    404: "Not Found",
    500: "Internal Server Error",
    503: "Service Unavailable",
    504: "Gateway Timeout",
}

# The two distinct configured durations of the approved fixture:
# the accept wait and the separate operation duration.
ACCEPT_WAIT = 0.25
OPERATION_DURATION = 0.5

_SELECTED_PROFILES = None
_EPSILON = 0.01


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


def _head_bytes(status, kind, length):
    # The independent head oracle: the exact finite head bytes the
    # reviewed stage must produce.
    return (f"HTTP/1.1 {status} {_PHRASES[status]}\r\n"
            f"Content-Type: {kind}\r\n"
            f"Content-Length: {length}\r\n"
            f"Connection: close\r\n"
            f"\r\n").encode("ascii")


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


class _StopState:
    """A bounded trusted stop state with an observation count."""

    def __init__(self, requested=False):
        self.requested = requested
        self.observations = 0

    def __call__(self):
        self.observations += 1
        return self.requested


def _entry(config_path, stop, **deps):
    return entry.serve_private_serving_entry(
        config_path, stop_requested=stop, **_deps(deps))


def _loopback_listener(backlog=64):
    # The exact typed private loopback setup: the literal host
    # primitive, explicit port zero and the bounded backlog.
    return pol.bootstrap_private_listener(
        pol.EXACT_LOOPBACK_HOST, 0, backlog)


def _load_spy(monkeypatch, record):
    # The normal loader at the module boundary: the approved path
    # recorded and the real reviewed loader delegated to.
    real = cfg.load_config

    def spy(path):
        record.append(path)
        return real(path)

    monkeypatch.setattr(cfg, "load_config", spy)


def _process_spy(monkeypatch, record):
    # The reviewed process owner: every ask recorded with its
    # exact arguments and its existing bounded account before
    # returning.
    real = proc.serve_private_serving_process

    def spy(*args, **kwargs):
        result = real(*args, **kwargs)
        record.append((args, kwargs, result))
        return result

    monkeypatch.setattr(proc, "serve_private_serving_process", spy)


def _bootstrap_record(monkeypatch, record, listener):
    # The reviewed bootstrap owner at the module boundary: the
    # exact typed configuration recorded and the test-owned real
    # loopback listener handed off as the process listener.
    def spy(host, port, backlog):
        record.append((host, port, backlog))
        return listener

    monkeypatch.setattr(pol, "bootstrap_private_listener", spy)


def _accept_spy(monkeypatch, record):
    # The reviewed accept owner: every call recorded with its
    # exact arguments before delegating to the real reviewed
    # owner.
    real = pol.accept_private_peer

    def spy(listener, end):
        record.append((listener, end))
        return real(listener, end)

    monkeypatch.setattr(pol, "accept_private_peer", spy)


def _turn_spy(monkeypatch, record):
    # The reviewed turn owner: every ask recorded with its exact
    # arguments, the clock sample at the ask and its existing
    # redacted account before returning.
    real = turn.serve_private_serving_turn

    def spy(listener, **kwargs):
        now = time.monotonic()
        result = real(listener, **kwargs)
        record.append((listener, kwargs, now, result))
        return result

    monkeypatch.setattr(turn, "serve_private_serving_turn", spy)


def _input_spy(monkeypatch, record):
    # The reviewed input owner: every call recorded with its
    # exact arguments before delegating to the real reviewed
    # owner.
    real = psin.read_online_serving_input

    def spy(stream, **kwargs):
        record.append((stream, kwargs))
        return real(stream, **kwargs)

    monkeypatch.setattr(psin, "read_online_serving_input", spy)


def _http_stage_spy(monkeypatch, record):
    # The existing exact HTTP stage: every call recorded with its
    # exact arguments before delegating to the real reviewed
    # stage.
    real = hpr.stage_http_response

    def spy(status, content_kind, body, **kwargs):
        record.append((status, content_kind, body, kwargs))
        return real(status, content_kind, body, **kwargs)

    monkeypatch.setattr(hpr, "stage_http_response", spy)


def _delivery_spy(monkeypatch, record):
    # The existing delivery owner: every call recorded before
    # delegating to the real reviewed owner.
    real = hrd.deliver_staged_http_response

    def spy(staged, stream, **kwargs):
        record.append((staged, stream, kwargs))
        return real(staged, stream, **kwargs)

    monkeypatch.setattr(hrd, "deliver_staged_http_response", spy)


def _owner_spy(monkeypatch, module, name, record):
    # One route owner: every call recorded before delegating to
    # the real reviewed owner.
    real = getattr(module, name)

    def spy(*args, **kwargs):
        record.append((args, kwargs))
        return real(*args, **kwargs)

    monkeypatch.setattr(module, name, spy)
    return real


def _work_counters(monkeypatch):
    # The live-process and readiness projections: the one work
    # item counts of the status arm.
    counts = {"liveness": 0, "readiness": 0}
    real_liveness = pss.project_liveness
    real_readiness = pss.project_readiness

    def counting_liveness():
        counts["liveness"] += 1
        return real_liveness()

    def counting_readiness(selection, **kwargs):
        counts["readiness"] += 1
        return real_readiness(selection, **kwargs)

    monkeypatch.setattr(pss, "project_liveness", counting_liveness)
    monkeypatch.setattr(pss, "project_readiness", counting_readiness)
    return counts


def _zero_owner_work(monkeypatch):
    # Every route owner: the zero-operation-work witnesses of the
    # body-free arms.
    calls = {
        "search": [],
        "answer": [],
        "span": [],
        "revision": [],
        "status": [],
    }
    _owner_spy(monkeypatch, pssr, "execute_serving_search_operation",
               calls["search"])
    _owner_spy(monkeypatch, psoa, "execute_online_serving_answer",
               calls["answer"])
    _owner_spy(monkeypatch, pssp, "read_online_serving_source_span",
               calls["span"])
    _owner_spy(monkeypatch, sso, "route_online_serving_revision",
               calls["revision"])
    _owner_spy(monkeypatch, ssr, "serve_status_route", calls["status"])
    return calls


def _selection(**overrides):
    # The current admitted serving configuration carries the
    # currently selected rerank and query profile identities.
    selected = _selected_profiles()
    base = dict(serving_mode=pss.SERVING_MODE_ONLINE,
                snapshot_id=SNAPSHOT_ID, policy_epoch=EPOCH,
                route_identity=ROUTE_ID, code_scope=CODE_SCOPE,
                model_scope=MODEL_SCOPE, runtime_scope=RUNTIME_SCOPE,
                rerank_profile=selected.rerank,
                query_profile=selected.query)
    base.update(overrides)
    return pss.ServingStatusSelection(**base)


def _snapshot_observation(**overrides):
    base = dict(snapshot_id=SNAPSHOT_ID, policy_epoch=EPOCH, ready=True)
    base.update(overrides)
    return pss.SnapshotObservation(**base)


def _policy_observation(**overrides):
    base = dict(policy_epoch=EPOCH, ready=True)
    base.update(overrides)
    return pss.PolicyObservation(**base)


def _evidence(**overrides):
    base = dict(route_identity=ROUTE_ID,
                api=pss.GATEWAY_RESPONSES_API, qualification=None)
    base.update(overrides)
    return pss.RouteEvidence(**base)


def _gateway_observation(**overrides):
    base = dict(route_identity=ROUTE_ID, policy_epoch=EPOCH, ready=True,
                route_evidence=_evidence())
    base.update(overrides)
    return pss.GatewayObservation(**base)


def _nominal_profile_report():
    # The plain nominal report: not the serving owner's current
    # epoch-bound observation, so the answer-serving claim is not
    # established over the plain facts.
    selected = _selected_profiles()
    selection = rpr.SelectionReport(
        rpr.SELECTION_SELECTED, selected.rerank, selected.query, None)
    readiness = rpr.ReadinessAssessment(
        rpr.READINESS_READY, (), True, True, "qualified", ())
    return rpr.ProfileReadinessReport(selection, readiness)


def _plain_facts():
    # The plain serving-owner facts over the selected
    # configuration: the nominal report and no scope-bound
    # qualification, so the readiness projection keeps the fixed
    # unavailable status.
    selection = _selection()
    facts = dict(snapshot=_snapshot_observation(),
                 policy=_policy_observation(),
                 gateway=_gateway_observation(),
                 profile=_nominal_profile_report())
    if selection.fallback_name is not None:
        facts["fallback"] = pss.FallbackObservation(
            name="fallback-synthetic-a",
            current_scope="scope-synthetic-a", qualified=True)
    return selection, facts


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
    scratch.mkdir(mode=0o700)
    scratch.chmod(0o700)
    return scratch


def _write_fixture(tmp_path, name, payload):
    if isinstance(payload, (str, bytes)):
        data = payload
    else:
        data = json.dumps(payload)
    if isinstance(data, str):
        data = data.encode("utf-8")
    path = _scratch(tmp_path) / name
    path.write_bytes(data)
    return path


def _fixed_refusal(outcome, *probes):
    # The entry's one fixed content-free configuration refusal:
    # the exact fixed account, the redacted rendering and no
    # captured raw byte, path or value in the account.
    assert type(outcome) is entry.PrivateServingEntryOutcome
    assert (outcome.kind, outcome.reason) == (
        entry.KIND_REFUSED, entry.REASON_CONFIG)
    rendered = repr(outcome)
    assert rendered == "PrivateServingEntryOutcome(<redacted>)"
    for probe in probes:
        assert probe not in rendered


# ------------------------------------------------------------------ origin


def test_module_origin_is_assigned_worktree():
    # Derived from this test file's resolved physical location
    # (tests/integration/... -> worktree root / src), so a
    # canonical transfer or CI keeps the same fail-closed origin
    # check.
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (entry, cfg, proc, pol, turn, psin, conn, psrv,
                   hrd, hpr, psop, ppc, q, pss):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), \
            "module origin outside assigned worktree"


def test_public_api_surface():
    assert list(entry.__all__) == [
        "ENTRY_OUTCOME_KINDS",
        "ENTRY_REFUSAL_REASONS",
        "KIND_REFUSED",
        "REASON_CONFIG",
        "PrivateServingEntryOutcome",
        "PrivateServingStartupSelection",
        "serve_private_serving_entry",
    ]
    assert entry.ENTRY_OUTCOME_KINDS == (entry.KIND_REFUSED,)
    assert entry.ENTRY_REFUSAL_REASONS == (entry.REASON_CONFIG,)
    signature = inspect.signature(entry.serve_private_serving_entry)
    params = list(signature.parameters)
    assert len(params) == 45
    assert params[0] == "config_path"
    assert (signature.parameters["config_path"].kind
            is inspect.Parameter.POSITIONAL_OR_KEYWORD)
    assert params[1] == "stop_requested"
    for name in params[1:]:
        assert (signature.parameters[name].kind
                is inspect.Parameter.KEYWORD_ONLY)
    assert params[-1] == "startup_selection"
    refused = entry.PrivateServingEntryOutcome(
        entry.KIND_REFUSED, entry.REASON_CONFIG)
    assert dataclasses.is_dataclass(refused)
    with pytest.raises(dataclasses.FrozenInstanceError):
        refused.kind = "other"
    assert not hasattr(refused, "__dict__")
    assert repr(refused) == "PrivateServingEntryOutcome(<redacted>)"
    with pytest.raises(ValueError):
        entry.PrivateServingEntryOutcome("other", entry.REASON_CONFIG)
    with pytest.raises(ValueError):
        entry.PrivateServingEntryOutcome(
            entry.KIND_REFUSED, "canary-foreign")
    with pytest.raises(ValueError):
        entry.PrivateServingEntryOutcome(entry.KIND_REFUSED, None)
    startup = entry.PrivateServingStartupSelection(
        "rerank-a", "query-a", "code-a", "model-a", "runtime-a",
        1.0)
    assert dataclasses.is_dataclass(startup)
    assert [field.name for field in dataclasses.fields(startup)] == [
        "rerank_profile", "query_profile", "code_scope",
        "model_scope", "runtime_scope", "startup_end"]
    with pytest.raises(dataclasses.FrozenInstanceError):
        startup.startup_end = 2.0
    assert not hasattr(startup, "__dict__")
    assert repr(startup) == "PrivateServingStartupSelection(<redacted>)"


def test_outcome_keeps_the_exact_string_primitives():
    # The bounded account validates the exact string primitives
    # and branches on the canonical kind values: a content-equal
    # kind with different object identity keeps the fixed rules,
    # and no non-string kind or reason is ever admitted.
    refused_kind = bytes("refused", "ascii").decode("ascii")
    assert refused_kind == entry.KIND_REFUSED
    assert refused_kind is not entry.KIND_REFUSED
    refused_reason = bytes(entry.REASON_CONFIG, "ascii").decode("ascii")
    assert refused_reason == entry.REASON_CONFIG
    assert refused_reason is not entry.REASON_CONFIG
    refused = entry.PrivateServingEntryOutcome(
        refused_kind, refused_reason)
    assert refused.kind == entry.KIND_REFUSED
    assert refused.reason == entry.REASON_CONFIG
    with pytest.raises(ValueError):
        entry.PrivateServingEntryOutcome(5, entry.REASON_CONFIG)
    with pytest.raises(ValueError):
        entry.PrivateServingEntryOutcome(None, entry.REASON_CONFIG)
    with pytest.raises(ValueError):
        entry.PrivateServingEntryOutcome(b"x", entry.REASON_CONFIG)
    with pytest.raises(ValueError):
        entry.PrivateServingEntryOutcome(entry.KIND_REFUSED, 5)
    with pytest.raises(ValueError):
        entry.PrivateServingEntryOutcome(entry.KIND_REFUSED, b"x")


def test_entry_performs_no_foreign_machinery():
    # The entry is bounded: no transport, model, second loader
    # or second parser machinery enters the module; the one
    # forwarded call keeps the exact reviewed owners.
    source = inspect.getsource(entry)
    for token in ("threading", "subprocess", "urllib", "http.client",
                  "requests", "signal", "socket.socket(", "listen(",
                  "bind(", "accept(", "Popen(", "fork("):
        assert token not in source, \
            "entry gained " + token + " machinery"


# ---------------------------------------------------------------- lifecycle


def test_two_serial_turns_then_trusted_stop_closes_the_listener_once(
        monkeypatch, tmp_path):
    # One approved local JSON application file with the explicit
    # private listener and both distinct timing values: the normal
    # entry observes two bounded turns through the actual process
    # - liveness and unavailable readiness returning the existing
    # exact response bytes - with the process receiving its exact
    # valid fields, the two distinct durations and the same
    # trusted route resource owners, and the trusted stop after
    # the second turn leaving the process stopped, the listener
    # closed exactly once and no third accept observed.
    fixture = _write_fixture(
        tmp_path, "entry-config.json", _fixture_payload())
    loaded = cfg.load_config(str(fixture))
    assert loaded.serving_listener.host == pol.EXACT_LOOPBACK_HOST
    assert loaded.serving_listener.port == 0
    assert loaded.serving_listener.backlog == 64
    assert type(loaded.serving_process.accept_wait_seconds) is float
    assert loaded.serving_process.accept_wait_seconds == ACCEPT_WAIT
    assert type(loaded.serving_process.operation_duration_seconds) is float
    assert (loaded.serving_process.operation_duration_seconds
            == OPERATION_DURATION)
    assert (loaded.serving_process.accept_wait_seconds
            != loaded.serving_process.operation_duration_seconds)
    counts = _work_counters(monkeypatch)
    selection, facts = _plain_facts()
    base = _loopback_listener()
    load_calls = []
    _load_spy(monkeypatch, load_calls)
    boot_calls = []
    _bootstrap_record(monkeypatch, boot_calls, base)
    stop = _StopState()
    real_turn = turn.serve_private_serving_turn
    turn_calls = []

    def stopping_turn(listener, **kwargs):
        now = time.monotonic()
        result = real_turn(listener, **kwargs)
        turn_calls.append((listener, kwargs, now, result))
        if len(turn_calls) == 2:
            stop.requested = True
        return result

    monkeypatch.setattr(turn, "serve_private_serving_turn", stopping_turn)
    accept_calls = []
    _accept_spy(monkeypatch, accept_calls)
    input_calls = []
    _input_spy(monkeypatch, input_calls)
    stage_calls = []
    _http_stage_spy(monkeypatch, stage_calls)
    delivery_calls = []
    _delivery_spy(monkeypatch, delivery_calls)
    calls = _zero_owner_work(monkeypatch)
    slots = sots.ServingOperationSlots(2, 1)
    bindings = {}

    class _ReaderMark:
        pass

    reader_mark = _ReaderMark()
    client_one = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, base.getsockname()[1]), timeout=5)
    client_two = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, base.getsockname()[1]), timeout=5)
    client_one.sendall(_health_head())
    client_two.sendall(_ready_head())
    closes = _counting_close(monkeypatch)
    outcome = _entry(
        str(fixture), stop, slots=slots, revision_bindings=bindings,
        reader=reader_mark, selection=selection,
        snapshot=facts["snapshot"], status_policy=facts["policy"],
        gateway=facts["gateway"], profile=facts["profile"])
    assert type(outcome) is proc.PrivateServingProcessOutcome
    assert outcome.kind == proc.KIND_STOPPED
    assert outcome.reason is None
    assert load_calls == [str(fixture)]
    assert boot_calls == [(pol.EXACT_LOOPBACK_HOST, 0, 64)]
    assert len(turn_calls) == 2
    assert len(accept_calls) == 2
    assert stop.observations == 3
    for listener, kwargs, now, result in turn_calls:
        assert listener is base
        assert type(kwargs["operation_duration_seconds"]) is float
        assert kwargs["operation_duration_seconds"] == OPERATION_DURATION
        sampled = kwargs["accept_end"] - now
        assert abs(sampled - ACCEPT_WAIT) <= _EPSILON
        assert kwargs["slots"] is slots
        assert kwargs["revision_bindings"] is bindings
        assert kwargs["reader"] is reader_mark
        assert type(result) is turn.PrivateServingTurnOutcome
    assert turn_calls[0][3].kind == turn.KIND_SERVED
    assert turn_calls[1][3].kind == turn.KIND_SERVED
    assert (turn_calls[0][1]["accept_end"]
            != turn_calls[1][1]["accept_end"])
    assert len(input_calls) == 2
    identity_one = input_calls[0][1]["request_id"]
    identity_two = input_calls[1][1]["request_id"]
    assert identity_one != identity_two
    for identity in (identity_one, identity_two):
        assert len(identity) == 32
        assert identity == identity.lower()
        assert all(ch in "0123456789abcdef" for ch in identity)
    wire = _head_bytes(200, hpr.CONTENT_STATUS, 5) + b"alive"
    assert _read_all(client_one) == wire
    wire = _head_bytes(503, hpr.CONTENT_STATUS, 11) + b"unavailable"
    assert _read_all(client_two) == wire
    assert counts == {"liveness": 1, "readiness": 1}
    assert len(stage_calls) == 2
    assert len(delivery_calls) == 2
    assert len(calls["status"]) == 2
    for name in ("search", "answer", "span", "revision"):
        assert calls[name] == []
    assert closes["close"] == 3  # two peers by the existing owner, one listener by the process
    assert base.fileno() == -1
    client_one.close()
    client_two.close()


# -------------------------------------------------------------------- refusal


@pytest.mark.parametrize("case", [
    "missing_file",
    "absent_process",
    "absent_listener",
])
def test_configuration_refusal_before_process_bootstrap(
        monkeypatch, tmp_path, case):
    # The bounded configuration fixtures: a missing file, an
    # absent serving process block and an absent serving listener
    # block each return the fixed redacted configuration refusal
    # before process bootstrap, with zero waits, zero closes and
    # no captured raw bytes, path or value in the account.
    if case == "missing_file":
        fixture = _scratch(tmp_path) / "absent-entry-config.json"
    elif case == "absent_process":
        payload = _fixture_payload()
        del payload["serving_process"]
        fixture = _write_fixture(
            tmp_path, "entry-absent-process.json", payload)
    else:
        payload = _fixture_payload()
        del payload["serving_listener"]
        fixture = _write_fixture(
            tmp_path, "entry-absent-listener.json", payload)
    load_calls = []
    _load_spy(monkeypatch, load_calls)
    process_calls = []
    _process_spy(monkeypatch, process_calls)
    turn_calls = []
    _turn_spy(monkeypatch, turn_calls)
    accept_calls = []
    _accept_spy(monkeypatch, accept_calls)
    closes = _counting_close(monkeypatch)
    outcome = _entry(str(fixture), _StopState())
    _fixed_refusal(outcome, str(fixture))
    assert load_calls == [str(fixture)]
    assert process_calls == []
    assert turn_calls == []
    assert accept_calls == []
    assert closes["close"] == 0


def test_malformed_configuration_refuses_without_captured_raw_bytes(
        monkeypatch, tmp_path):
    # The malformed configuration: the truncated JSON with its
    # canary raw bytes refused by the normal loader keeps the
    # fixed redacted configuration refusal before process
    # bootstrap, with zero waits and the canary raw bytes and the
    # path never retained in the account.
    canary = "MALFORMED-RAW-BYTES-014"
    raw = ('{"schema_version": 1, "canary": "' + canary
           + '", "serving_listener": {')
    fixture = _write_fixture(tmp_path, "entry-malformed.json", raw)
    load_calls = []
    _load_spy(monkeypatch, load_calls)
    process_calls = []
    _process_spy(monkeypatch, process_calls)
    turn_calls = []
    _turn_spy(monkeypatch, turn_calls)
    accept_calls = []
    _accept_spy(monkeypatch, accept_calls)
    closes = _counting_close(monkeypatch)
    outcome = _entry(str(fixture), _StopState())
    _fixed_refusal(outcome, str(fixture), canary)
    assert load_calls == [str(fixture)]
    assert process_calls == []
    assert turn_calls == []
    assert accept_calls == []
    assert closes["close"] == 0


def test_malformed_utf8_file_refuses_without_captured_raw_bytes(
        monkeypatch, tmp_path):
    # The malformed application file bytes: the loader's raw
    # byte decoding fault is admitted at the entry boundary
    # only, keeping the fixed redacted configuration refusal
    # before process bootstrap, with zero waits and the raw
    # bytes and the path never retained in the account.
    canary = "MALFORMED-UTF8-BYTES-014"
    raw = (b'{"schema_version": 1, "canary": "' + canary.encode()
           + b'", "serving_listener": \xff\xfe')
    fixture = _write_fixture(tmp_path, "entry-malformed-utf8.json", raw)
    load_calls = []
    _load_spy(monkeypatch, load_calls)
    process_calls = []
    _process_spy(monkeypatch, process_calls)
    turn_calls = []
    _turn_spy(monkeypatch, turn_calls)
    accept_calls = []
    _accept_spy(monkeypatch, accept_calls)
    closes = _counting_close(monkeypatch)
    outcome = _entry(str(fixture), _StopState())
    _fixed_refusal(outcome, str(fixture), canary)
    assert load_calls == [str(fixture)]
    assert process_calls == []
    assert turn_calls == []
    assert accept_calls == []
    assert closes["close"] == 0


@pytest.mark.parametrize("case", [
    "foreign_top_level",
    "foreign_listener_block",
    "foreign_process_block",
])
def test_foreign_configuration_refuses_before_process_bootstrap(
        monkeypatch, tmp_path, case):
    # The exact top-level model and the two exact typed nominal
    # private serving block models are re-admitted before any
    # value is read: the foreign top-level object with the
    # correct-looking exact blocks, or the exact top-level model
    # carrying a foreign private listener block or a foreign
    # serving process block, keeps the fixed redacted
    # configuration refusal before process bootstrap, with zero
    # process calls, zero waits and zero closes.
    fixture = _write_fixture(
        tmp_path, "entry-config.json", _fixture_payload())
    real = cfg.load_config(str(fixture))

    def foreign_listener():
        return types.SimpleNamespace(
            host=pol.EXACT_LOOPBACK_HOST, port=0, backlog=64)

    def foreign_process():
        return types.SimpleNamespace(
            accept_wait_seconds=ACCEPT_WAIT,
            operation_duration_seconds=OPERATION_DURATION)

    if case == "foreign_top_level":
        config = types.SimpleNamespace(
            serving_listener=real.serving_listener,
            serving_process=real.serving_process)
    elif case == "foreign_listener_block":
        config = cfg.RaggedizedConfig.model_construct(
            schema_version=1, generator=real.generator,
            serving_listener=foreign_listener(),
            serving_process=real.serving_process)
    else:
        config = cfg.RaggedizedConfig.model_construct(
            schema_version=1, generator=real.generator,
            serving_listener=real.serving_listener,
            serving_process=foreign_process())

    def foreign_load(path):
        return config

    monkeypatch.setattr(cfg, "load_config", foreign_load)
    process_calls = []
    _process_spy(monkeypatch, process_calls)
    turn_calls = []
    _turn_spy(monkeypatch, turn_calls)
    closes = _counting_close(monkeypatch)
    outcome = _entry(str(fixture), _StopState())
    _fixed_refusal(outcome, str(fixture))
    assert process_calls == []
    assert turn_calls == []
    assert closes["close"] == 0


def test_load_interruption_preserves_its_identity(monkeypatch, tmp_path):
    # The non-Exception interruption of the load: the entry
    # admits only the loader's fixed typed error, so the original
    # identity propagates across the entry boundary before
    # process bootstrap, with zero waits and zero closes.
    interrupt = KeyboardInterrupt("entry-load-interruption")
    fixture = _write_fixture(
        tmp_path, "entry-config.json", _fixture_payload())

    def interrupted_load(path):
        raise interrupt

    monkeypatch.setattr(cfg, "load_config", interrupted_load)
    process_calls = []
    _process_spy(monkeypatch, process_calls)
    turn_calls = []
    _turn_spy(monkeypatch, turn_calls)
    closes = _counting_close(monkeypatch)
    with pytest.raises(KeyboardInterrupt) as excinfo:
        _entry(str(fixture), _StopState())
    assert excinfo.value is interrupt
    assert process_calls == []
    assert turn_calls == []
    assert closes["close"] == 0


def test_canonical_process_refusal_is_returned_unchanged(
        monkeypatch, tmp_path):
    # The reviewed process's own bounded account over the
    # reviewed bootstrap fault: the entry forwards the exact
    # valid configuration fields, the trusted stop state and the
    # two distinct independent durations into the actual process
    # and returns the process account by identity, preserving the
    # process's existing bounded account.
    fixture = _write_fixture(
        tmp_path, "entry-config.json", _fixture_payload())

    def faulty_bootstrap(host, port, backlog):
        raise pol.ListenerBootstrapError("private listener bind failed")

    monkeypatch.setattr(pol, "bootstrap_private_listener",
                        faulty_bootstrap)
    process_calls = []
    _process_spy(monkeypatch, process_calls)
    turn_calls = []
    _turn_spy(monkeypatch, turn_calls)
    closes = _counting_close(monkeypatch)
    stop = _StopState()
    outcome = _entry(str(fixture), stop)
    assert len(process_calls) == 1
    args, kwargs, forwarded = process_calls[0]
    assert args == (pol.EXACT_LOOPBACK_HOST, 0, 64)
    assert kwargs["stop_requested"] is stop
    assert type(kwargs["accept_wait_seconds"]) is float
    assert kwargs["accept_wait_seconds"] == ACCEPT_WAIT
    assert type(kwargs["operation_duration_seconds"]) is float
    assert kwargs["operation_duration_seconds"] == OPERATION_DURATION
    assert (kwargs["accept_wait_seconds"]
            != kwargs["operation_duration_seconds"])
    assert outcome is forwarded
    assert type(outcome) is proc.PrivateServingProcessOutcome
    assert outcome.kind == proc.KIND_REFUSED
    assert outcome.reason == proc.REASON_STARTUP
    assert turn_calls == []
    assert closes["close"] == 0


# ------------------------------------------------------------------ startup


def _startup_fixture_payload():
    # The startup selection fixture: the standard entry fixture
    # with the explicit configured gateway route and the two
    # configured profiles of the trusted operator composition.
    payload = _fixture_payload()
    payload["generator"] = dict(
        route={"base_url": ROUTE_BASE_URL, "model": ROUTE_MODEL,
               "api": "v1-responses", "timeout_seconds": ROUTE_TIMEOUT},
        context_expected_tokens=32768,
        output_reserve_tokens=1536,
        deadline_seconds=120,
        max_inflight=1)
    payload["profiles"] = [
        {"name": RERANK_NAME, "purpose": "online_rerank",
         "device": "gpu", "dtype": "fp16"},
        {"name": QUERY_NAME, "purpose": "online_query_embedding",
         "device": "cpu", "dtype": "fp32"},
    ]
    return payload


def _startup(**overrides):
    base = dict(rerank_profile=RERANK_NAME, query_profile=QUERY_NAME,
                code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
                runtime_scope=RUNTIME_SCOPE,
                startup_end=time.monotonic() + 30.0)
    base.update(overrides)
    return entry.PrivateServingStartupSelection(**base)


def _malformed_startup(case):
    # The bounded malformed, partial or foreign nominal startup
    # input fixtures of the admission witnesses.
    valid = _startup()
    if case == "foreign_namespace":
        return types.SimpleNamespace(**dataclasses.asdict(valid))
    if case == "foreign_class":

        class _Foreign:
            pass

        foreign = _Foreign()
        for name, value in dataclasses.asdict(valid).items():
            setattr(foreign, name, value)
        return foreign
    if case == "foreign_sequence":
        return list(dataclasses.asdict(valid).values())
    if case == "foreign_text":
        return "startup"
    if case == "partial":
        partial = object.__new__(entry.PrivateServingStartupSelection)
        object.__setattr__(partial, "rerank_profile",
                           valid.rerank_profile)
        object.__setattr__(partial, "query_profile",
                           valid.query_profile)
        return partial
    if case == "empty_rerank":
        return _startup(rerank_profile="")
    if case == "long_rerank":
        return _startup(rerank_profile="r" * 129)
    if case == "foreign_query":
        return _startup(query_profile=5)
    if case == "empty_code":
        return _startup(code_scope="")
    if case == "long_code":
        return _startup(code_scope="c" * 129)
    if case == "long_model":
        return _startup(model_scope="m" * 257)
    if case == "long_runtime":
        return _startup(runtime_scope="t" * 257)
    if case == "bytes_runtime":
        return _startup(runtime_scope=b"runtime-synthetic-a")
    if case == "int_end":
        return _startup(startup_end=7)
    if case == "bool_end":
        return _startup(startup_end=True)
    if case == "text_end":
        return _startup(startup_end="7.0")
    if case == "bytes_end":
        return _startup(startup_end=b"7.0")
    if case == "none_end":
        return _startup(startup_end=None)
    if case == "inf_end":
        return _startup(startup_end=math.inf)
    if case == "nan_end":
        return _startup(startup_end=math.nan)
    raise AssertionError("unbounded malformed case: " + case)


def _observation_spy(monkeypatch, record):
    # The reviewed startup observation owner: every ask recorded
    # with its exact arguments and its existing bounded result
    # before returning.
    real = psop.observe_startup_snapshot_policy

    def spy(*args, **kwargs):
        result = real(*args, **kwargs)
        record.append((args, kwargs, result))
        return result

    monkeypatch.setattr(psop, "observe_startup_snapshot_policy", spy)


def _selection_spy(monkeypatch, record):
    # The reviewed configured selection owner: every ask recorded
    # with its exact arguments, the released pair appended after a
    # success while a fixed refusal keeps the two-field ask.
    real = pss.configured_online_selection

    def spy(*args, **kwargs):
        record.append((args, kwargs))
        result = real(*args, **kwargs)
        record[-1] = record[-1] + (result,)
        return result

    monkeypatch.setattr(pss, "configured_online_selection", spy)


def _full_turn_witness(monkeypatch, base, stop):
    # The shared two-turn witness: the test-owned real loopback
    # listener handed to the process, the trusted stop after the
    # second turn, the two real queued peers sending the health
    # and ready heads before the entry, and the one terminal
    # listener close.
    boot_calls = []
    _bootstrap_record(monkeypatch, boot_calls, base)
    turn_calls = []
    real_turn = turn.serve_private_serving_turn

    def stopping_turn(listener, **kwargs):
        result = real_turn(listener, **kwargs)
        turn_calls.append((listener, kwargs, result))
        if len(turn_calls) == 2:
            stop.requested = True
        return result

    monkeypatch.setattr(turn, "serve_private_serving_turn",
                        stopping_turn)
    accept_calls = []
    _accept_spy(monkeypatch, accept_calls)
    closes = _counting_close(monkeypatch)
    peer_one = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, base.getsockname()[1]), timeout=5)
    peer_two = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, base.getsockname()[1]), timeout=5)
    peer_one.sendall(_health_head())
    peer_two.sendall(_ready_head())
    return dict(boot=boot_calls, turns=turn_calls,
                accepts=accept_calls, closes=closes,
                peer_one=peer_one, peer_two=peer_two)


def test_startup_selection_derives_the_exact_pair_for_the_process(
        configured_online_world, tmp_path, monkeypatch):  # noqa: F811
    # The startup selection over the real policy-bound selected
    # enriched startup observation, the real reviewed capture
    # reader, the real configured selection owner and the real
    # resident CPU session: the entry loads once, runs the
    # existing startup observation under the original end, derives
    # the selection using the same configuration, and the existing
    # process receives the exact derived selection and snapshot
    # objects with the independently supplied gateway and worker
    # observations, the same policy reader and the two independent
    # configured timing values, the original owner retaining the
    # borrowed resources, zero encoding or model calls and no
    # publication mutation, with the missing observation evidence
    # keeping the existing bounded unavailable readiness outcome.
    w = configured_online_world
    policy_root = _make_root(tmp_path / "policy-root", GENERATION,
                             _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(policy_root))
    fixture = _write_fixture(
        tmp_path, "entry-startup-config.json",
        _startup_fixture_payload())
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)
    end = time.monotonic() + 30.0
    startup = _startup(startup_end=end)
    load_records = []
    real_load = cfg.load_config

    def recording_load(path):
        result = real_load(path)
        load_records.append((path, result))
        return result

    monkeypatch.setattr(cfg, "load_config", recording_load)
    route = real_load(str(fixture)).generator.route
    route_identity = gateway_backend_fingerprint(route)
    gateway = _gateway_observation(
        route_identity=route_identity, policy_epoch=GENERATION,
        route_evidence=_evidence(route_identity=route_identity))
    profile = _nominal_profile_report()
    observation_calls = []
    _observation_spy(monkeypatch, observation_calls)
    selection_calls = []
    _selection_spy(monkeypatch, selection_calls)
    process_calls = []
    _process_spy(monkeypatch, process_calls)
    current_calls = []
    real_current = psop.observe_current_serving_policy

    def current_spy(r, *, end):
        result = real_current(r, end=end)
        current_calls.append((r, end, result))
        return result

    monkeypatch.setattr(psop, "observe_current_serving_policy",
                        current_spy)
    before = tree(w["root"])
    base = _loopback_listener()
    stop = _StopState()
    witness = _full_turn_witness(monkeypatch, base, stop)
    slots = sots.ServingOperationSlots(2, 1)
    bindings = {}
    owners = _owners(w["d"])

    def policy_observation():
        return POLICY

    outcome = _entry(
        str(fixture), stop, slots=slots, revision_bindings=bindings,
        reader=reader, originals=w["d"]["store"],
        derived=w["d"]["derived"], store_root=str(w["root"]),
        encoder=w["encoder"], expected_snapshot_id=w["final_id"],
        expected_generation=1, owners=owners, grants=GRANTS_OK,
        template_id=TEMPLATE_ID, policy=POLICY,
        policy_observation=policy_observation,
        gateway=gateway, profile=profile,
        startup_selection=startup)
    assert type(outcome) is proc.PrivateServingProcessOutcome
    assert outcome.kind == proc.KIND_STOPPED
    assert outcome.reason is None
    assert len(load_records) == 1
    assert load_records[0][0] == str(fixture)
    assert witness["boot"] == [(pol.EXACT_LOOPBACK_HOST, 0, 64)]
    # The reviewed startup observation once under the exact
    # original end, over the already present trusted policy
    # reader, the borrowed selected snapshot, the source stores
    # and the opened CPU encoder.
    assert len(observation_calls) == 1
    oargs, okwargs, oresult = observation_calls[0]
    assert oargs == (reader, w["final_id"], 1, w["d"]["store"],
                     w["d"]["derived"], str(w["root"]), w["encoder"])
    assert okwargs == dict(owners=owners, grants=GRANTS_OK,
                           restrictions=None, template_id=TEMPLATE_ID,
                           policy=POLICY, runtime=None,
                           policy_observation=policy_observation,
                           end=end)
    assert okwargs["policy_observation"]() is POLICY
    assert type(oresult) is pss.SnapshotObservation
    assert oresult == pss.SnapshotObservation(
        w["final_id"], GENERATION, True)
    # The reviewed configured selection once over the same already
    # loaded configuration and the exact observation.
    assert len(selection_calls) == 1
    sargs, skwargs, sresult = selection_calls[0]
    assert len(sargs) == 4
    assert sargs[0] is load_records[0][1]
    assert sargs[1] is oresult
    assert sargs[2] == RERANK_NAME
    assert sargs[3] == QUERY_NAME
    assert skwargs == dict(code_scope=CODE_SCOPE,
                           model_scope=MODEL_SCOPE,
                           runtime_scope=RUNTIME_SCOPE)
    derived_selection, evidence = sresult
    assert type(derived_selection) is pss.ServingStatusSelection
    assert derived_selection.serving_mode == pss.SERVING_MODE_ONLINE
    assert derived_selection.snapshot_id == w["final_id"]
    assert derived_selection.policy_epoch == GENERATION
    assert derived_selection.route_identity == route_identity
    assert derived_selection.code_scope == CODE_SCOPE
    assert derived_selection.model_scope == MODEL_SCOPE
    assert derived_selection.runtime_scope == RUNTIME_SCOPE
    assert derived_selection.fallback_name is None
    assert derived_selection.fallback_scope is None
    assert derived_selection.fallback_allowed_modes == ()
    assert derived_selection.rerank_profile == rpr.ProfileIdentity(
        RERANK_NAME, pss.RERANK_ROLE_PURPOSE, "gpu", "fp16")
    assert derived_selection.query_profile == rpr.ProfileIdentity(
        QUERY_NAME, pss.QUERY_ROLE_PURPOSE, "cpu", "fp32")
    assert type(evidence) is pss.RouteEvidence
    assert evidence.route_identity == route_identity
    assert evidence.api == pss.GATEWAY_RESPONSES_API
    assert evidence.qualification is None
    # The process receives the exact derived pair, the same
    # trusted policy reader and the two independent configured
    # timing values.
    assert len(process_calls) == 1
    pargs, pkwargs, forwarded = process_calls[0]
    assert outcome is forwarded
    assert pkwargs["selection"] is derived_selection
    assert pkwargs["snapshot"] is oresult
    assert pkwargs["status_policy"] is None
    assert pkwargs["fallback"] is None
    assert pkwargs["runtime"] is None
    assert pkwargs["reader"] is reader
    assert pkwargs["gateway"] is gateway
    assert pkwargs["profile"] is profile
    assert type(pkwargs["accept_wait_seconds"]) is float
    assert pkwargs["accept_wait_seconds"] == ACCEPT_WAIT
    assert type(pkwargs["operation_duration_seconds"]) is float
    assert pkwargs["operation_duration_seconds"] == OPERATION_DURATION
    assert (pkwargs["accept_wait_seconds"]
            != pkwargs["operation_duration_seconds"])
    # The same pair reaches every turn, with the trusted stop
    # after the second one.
    turns = witness["turns"]
    assert len(turns) == 2
    assert len(witness["accepts"]) == 2
    assert stop.observations == 3
    for listener, kwargs, result in turns:
        assert listener is base
        assert kwargs["selection"] is derived_selection
        assert kwargs["snapshot"] is oresult
        assert kwargs["reader"] is reader
        assert kwargs["slots"] is slots
        assert kwargs["revision_bindings"] is bindings
        assert type(result) is turn.PrivateServingTurnOutcome
        assert result.kind == turn.KIND_SERVED
    # The per-request policy observation over the same reader,
    # once for the readiness ask under the admitted original end.
    assert len(current_calls) == 1
    creader, cend, cresult = current_calls[0]
    assert creader is reader
    assert type(cend) is float
    assert cresult == pss.PolicyObservation(GENERATION, True)
    # The exact existing response bytes on the two wires: the
    # missing observation evidence keeps the existing bounded
    # unavailable readiness outcome.
    assert _read_all(witness["peer_one"]) == (
        _head_bytes(200, hpr.CONTENT_STATUS, 5) + b"alive")
    assert _read_all(witness["peer_two"]) == (
        _head_bytes(503, hpr.CONTENT_STATUS, 11) + b"unavailable")
    # The observation-time work is the one bounded enriched load
    # and no encoder work of any kind.
    assert loads == [1]
    assert encoded == []
    # No publication mutation, the pointer intact, the one
    # terminal listener close, and the borrowed encoder stays
    # available for normal use.
    assert tree(w["root"]) == before
    assert (w["root"] / "current.json").read_bytes() == w["pointer"]
    assert witness["closes"]["close"] == 3
    assert base.fileno() == -1
    query = w["encoder"].encode_query(TEXT)
    assert type(query) is q.QueryEmbedding
    witness["peer_one"].close()
    witness["peer_two"].close()


@pytest.mark.parametrize("case", [
    "foreign_namespace",
    "foreign_class",
    "foreign_sequence",
    "foreign_text",
    "partial",
    "empty_rerank",
    "long_rerank",
    "foreign_query",
    "empty_code",
    "long_code",
    "long_model",
    "long_runtime",
    "bytes_runtime",
    "int_end",
    "bool_end",
    "text_end",
    "bytes_end",
    "none_end",
    "inf_end",
    "nan_end",
])
def test_malformed_or_partial_startup_input_refuses_before_observation(
        monkeypatch, tmp_path, case):
    # The bounded malformed or partial nominal startup input, and
    # the foreign input: the exact immutable nominal form is
    # re-admitted before any value is read, keeping the fixed
    # redacted configuration refusal before startup observation
    # and process bootstrap, with zero observation calls, zero
    # selection calls, zero process calls, zero waits and zero
    # closes.
    fixture = _write_fixture(
        tmp_path, "entry-startup-config.json",
        _startup_fixture_payload())
    load_calls = []
    _load_spy(monkeypatch, load_calls)
    observation_calls = []
    _observation_spy(monkeypatch, observation_calls)
    selection_calls = []
    _selection_spy(monkeypatch, selection_calls)
    process_calls = []
    _process_spy(monkeypatch, process_calls)
    turn_calls = []
    _turn_spy(monkeypatch, turn_calls)
    accept_calls = []
    _accept_spy(monkeypatch, accept_calls)
    closes = _counting_close(monkeypatch)
    outcome = _entry(str(fixture), _StopState(),
                     startup_selection=_malformed_startup(case))
    _fixed_refusal(outcome, str(fixture))
    assert load_calls == [str(fixture)]
    assert observation_calls == []
    assert selection_calls == []
    assert process_calls == []
    assert turn_calls == []
    assert accept_calls == []
    assert closes["close"] == 0


@pytest.mark.parametrize("case", [
    "selection",
    "snapshot",
    "fallback",
])
def test_conflicting_separately_supplied_observation_refuses(
        monkeypatch, tmp_path, case):
    # A startup input deriving the pair itself conflicts with a
    # separately supplied selection, snapshot or fallback
    # observation: the fixed redacted configuration refusal before
    # any startup observation or process bootstrap, with zero
    # observation calls, zero selection calls, zero process calls
    # and zero closes.
    fixture = _write_fixture(
        tmp_path, "entry-startup-config.json",
        _startup_fixture_payload())
    overrides = {}
    if case == "selection":
        overrides["selection"] = _selection()
    elif case == "snapshot":
        overrides["snapshot"] = _snapshot_observation()
    else:
        overrides["fallback"] = pss.FallbackObservation(
            name="fallback-synthetic-a",
            current_scope="scope-synthetic-a", qualified=True)
    load_calls = []
    _load_spy(monkeypatch, load_calls)
    observation_calls = []
    _observation_spy(monkeypatch, observation_calls)
    selection_calls = []
    _selection_spy(monkeypatch, selection_calls)
    process_calls = []
    _process_spy(monkeypatch, process_calls)
    turn_calls = []
    _turn_spy(monkeypatch, turn_calls)
    accept_calls = []
    _accept_spy(monkeypatch, accept_calls)
    closes = _counting_close(monkeypatch)
    outcome = _entry(str(fixture), _StopState(),
                     startup_selection=_startup(), **overrides)
    _fixed_refusal(outcome, str(fixture))
    assert load_calls == [str(fixture)]
    assert observation_calls == []
    assert selection_calls == []
    assert process_calls == []
    assert turn_calls == []
    assert accept_calls == []
    assert closes["close"] == 0


def test_spent_startup_end_keeps_the_pair_absent(
        configured_online_world, tmp_path, monkeypatch):  # noqa: F811
    # The spent original startup end: the reviewed startup
    # observation keeps its bounded observation refusal with zero
    # reader work, the selection owner is never asked, and the
    # process runs with the absent selection and snapshot so
    # health remains available and readiness keeps the existing
    # bounded unavailable outcome.
    w = configured_online_world
    policy_root = _make_root(tmp_path / "policy-root", GENERATION,
                             _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(policy_root))
    fixture = _write_fixture(
        tmp_path, "entry-startup-config.json",
        _startup_fixture_payload())
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)
    spent_end = time.monotonic() - 0.001
    observation_calls = []
    _observation_spy(monkeypatch, observation_calls)
    selection_calls = []
    _selection_spy(monkeypatch, selection_calls)
    process_calls = []
    _process_spy(monkeypatch, process_calls)
    base = _loopback_listener()
    stop = _StopState()
    witness = _full_turn_witness(monkeypatch, base, stop)
    owners = _owners(w["d"])

    def policy_observation():
        return POLICY

    outcome = _entry(
        str(fixture), stop, slots=sots.ServingOperationSlots(2, 1),
        revision_bindings={}, reader=reader,
        originals=w["d"]["store"], derived=w["d"]["derived"],
        store_root=str(w["root"]), encoder=w["encoder"],
        expected_snapshot_id=w["final_id"], expected_generation=1,
        owners=owners, grants=GRANTS_OK, template_id=TEMPLATE_ID,
        policy=POLICY, policy_observation=policy_observation,
        gateway=_gateway_observation(),
        profile=_nominal_profile_report(),
        startup_selection=_startup(startup_end=spent_end))
    assert type(outcome) is proc.PrivateServingProcessOutcome
    assert outcome.kind == proc.KIND_STOPPED
    assert outcome.reason is None
    assert len(observation_calls) == 1
    oargs, okwargs, oresult = observation_calls[0]
    assert oargs[0] is reader
    assert okwargs["end"] == spent_end
    assert type(oresult) is psop.PrivatePolicyObservationRefusal
    assert (oresult.kind, oresult.reason) == (
        psop.KIND_REFUSED, psop.REASON_OBSERVATION)
    assert selection_calls == []
    assert len(process_calls) == 1
    pargs, pkwargs, forwarded = process_calls[0]
    assert outcome is forwarded
    assert pkwargs["selection"] is None
    assert pkwargs["snapshot"] is None
    assert pkwargs["reader"] is reader
    assert len(witness["turns"]) == 2
    assert len(witness["accepts"]) == 2
    assert stop.observations == 3
    for listener, kwargs, result in witness["turns"]:
        assert listener is base
        assert kwargs["selection"] is None
        assert kwargs["snapshot"] is None
        assert kwargs["reader"] is reader
        assert result.kind == turn.KIND_SERVED
    assert _read_all(witness["peer_one"]) == (
        _head_bytes(200, hpr.CONTENT_STATUS, 5) + b"alive")
    assert _read_all(witness["peer_two"]) == b""
    assert loads == []
    assert encoded == []
    assert witness["closes"]["close"] == 3
    assert base.fileno() == -1
    witness["peer_one"].close()
    witness["peer_two"].close()


def test_foreign_reader_keeps_the_pair_absent(monkeypatch, tmp_path):
    # The absent trusted policy reader: the reviewed startup
    # observation keeps its bounded observation refusal, the
    # selection owner is never asked, and the process runs with
    # the absent selection and snapshot over the default borrowed
    # resources: the trusted stop observed before the first accept
    # wait keeps the process stopped, with the process's own
    # listener closed once.
    fixture = _write_fixture(
        tmp_path, "entry-startup-config.json",
        _startup_fixture_payload())
    observation_calls = []
    _observation_spy(monkeypatch, observation_calls)
    selection_calls = []
    _selection_spy(monkeypatch, selection_calls)
    process_calls = []
    _process_spy(monkeypatch, process_calls)
    turn_calls = []
    _turn_spy(monkeypatch, turn_calls)
    closes = _counting_close(monkeypatch)
    stop = _StopState(requested=True)
    outcome = _entry(str(fixture), stop, startup_selection=_startup())
    assert type(outcome) is proc.PrivateServingProcessOutcome
    assert outcome.kind == proc.KIND_STOPPED
    assert outcome.reason is None
    assert len(observation_calls) == 1
    oargs, okwargs, oresult = observation_calls[0]
    assert oargs == (None, None, None, None, None, None, None)
    assert type(oresult) is psop.PrivatePolicyObservationRefusal
    assert (oresult.kind, oresult.reason) == (
        psop.KIND_REFUSED, psop.REASON_OBSERVATION)
    assert selection_calls == []
    assert len(process_calls) == 1
    pargs, pkwargs, forwarded = process_calls[0]
    assert outcome is forwarded
    assert pkwargs["selection"] is None
    assert pkwargs["snapshot"] is None
    assert pkwargs["reader"] is None
    assert turn_calls == []
    assert stop.observations == 1
    assert closes["close"] == 1


def test_bounded_selection_refusal_keeps_the_pair_absent(
        configured_online_world, tmp_path, monkeypatch):  # noqa: F811
    # The bounded configured selection refusal: the startup
    # observation releases the ready observation over the real
    # reader and the borrowed resources, the configured selection
    # over the absent configured profile name keeps its fixed
    # refusal, and the process runs with the absent selection and
    # snapshot: the trusted stop before the first accept wait
    # keeps the process stopped, with the process's own listener
    # closed once.
    w = configured_online_world
    policy_root = _make_root(tmp_path / "policy-root", GENERATION,
                             _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(policy_root))
    fixture = _write_fixture(
        tmp_path, "entry-startup-config.json",
        _startup_fixture_payload())
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)
    observation_calls = []
    _observation_spy(monkeypatch, observation_calls)
    selection_calls = []
    _selection_spy(monkeypatch, selection_calls)
    process_calls = []
    _process_spy(monkeypatch, process_calls)
    turn_calls = []
    _turn_spy(monkeypatch, turn_calls)
    closes = _counting_close(monkeypatch)
    stop = _StopState(requested=True)
    outcome = _entry(
        str(fixture), stop, reader=reader,
        originals=w["d"]["store"], derived=w["d"]["derived"],
        store_root=str(w["root"]), encoder=w["encoder"],
        expected_snapshot_id=w["final_id"], expected_generation=1,
        owners=_owners(w["d"]), grants=GRANTS_OK,
        template_id=TEMPLATE_ID, policy=POLICY,
        policy_observation=lambda: POLICY,
        startup_selection=_startup(
            rerank_profile="absent-rerank-profile-a"))
    assert type(outcome) is proc.PrivateServingProcessOutcome
    assert outcome.kind == proc.KIND_STOPPED
    assert outcome.reason is None
    assert len(observation_calls) == 1
    oargs, okwargs, oresult = observation_calls[0]
    assert oargs[0] is reader
    assert type(oresult) is pss.SnapshotObservation
    assert oresult == pss.SnapshotObservation(
        w["final_id"], GENERATION, True)
    assert len(selection_calls) == 1
    assert len(selection_calls[0]) == 2
    sargs, skwargs = selection_calls[0]
    assert sargs[2] == "absent-rerank-profile-a"
    assert skwargs == dict(code_scope=CODE_SCOPE,
                           model_scope=MODEL_SCOPE,
                           runtime_scope=RUNTIME_SCOPE)
    assert len(process_calls) == 1
    pargs, pkwargs, forwarded = process_calls[0]
    assert outcome is forwarded
    assert pkwargs["selection"] is None
    assert pkwargs["snapshot"] is None
    assert pkwargs["reader"] is reader
    assert turn_calls == []
    assert stop.observations == 1
    assert loads == [1]
    assert encoded == []
    assert closes["close"] == 1


def test_startup_end_crossing_after_selection_keeps_the_pair_absent(
        configured_online_world, tmp_path, monkeypatch):  # noqa: F811
    # The deterministic crossing of the original startup end after
    # the configured selection and before the derived pair is
    # forwarded: the entry keeps the derived selection and
    # snapshot observation absent, and the process retains the
    # existing account over the absent pair, with health available
    # and readiness keeping the existing bounded unavailable
    # outcome.
    w = configured_online_world
    policy_root = _make_root(tmp_path / "policy-root", GENERATION,
                             _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(policy_root))
    fixture = _write_fixture(
        tmp_path, "entry-startup-config.json",
        _startup_fixture_payload())
    end = time.monotonic() + 30.0
    startup = _startup(startup_end=end)
    observation_calls = []
    _observation_spy(monkeypatch, observation_calls)
    selection_calls = []
    crossed = {"value": False}
    real_selection = pss.configured_online_selection

    def crossing_selection(*args, **kwargs):
        result = real_selection(*args, **kwargs)
        crossed["value"] = True
        selection_calls.append((args, kwargs, result))
        return result

    monkeypatch.setattr(pss, "configured_online_selection",
                        crossing_selection)
    real_clock = time.monotonic

    def crossed_clock():
        if crossed["value"]:
            return end + 1.0
        return real_clock()

    monkeypatch.setattr(entry, "time",
                        types.SimpleNamespace(monotonic=crossed_clock))
    process_calls = []
    _process_spy(monkeypatch, process_calls)
    base = _loopback_listener()
    stop = _StopState()
    witness = _full_turn_witness(monkeypatch, base, stop)
    owners = _owners(w["d"])

    def policy_observation():
        return POLICY

    outcome = _entry(
        str(fixture), stop, slots=sots.ServingOperationSlots(2, 1),
        revision_bindings={}, reader=reader,
        originals=w["d"]["store"], derived=w["d"]["derived"],
        store_root=str(w["root"]), encoder=w["encoder"],
        expected_snapshot_id=w["final_id"], expected_generation=1,
        owners=owners, grants=GRANTS_OK, template_id=TEMPLATE_ID,
        policy=POLICY, policy_observation=policy_observation,
        gateway=_gateway_observation(),
        profile=_nominal_profile_report(),
        startup_selection=startup)
    assert type(outcome) is proc.PrivateServingProcessOutcome
    assert outcome.kind == proc.KIND_STOPPED
    assert outcome.reason is None
    assert len(observation_calls) == 1
    oargs, okwargs, oresult = observation_calls[0]
    assert oargs[0] is reader
    assert type(oresult) is pss.SnapshotObservation
    assert oresult == pss.SnapshotObservation(
        w["final_id"], GENERATION, True)
    assert len(selection_calls) == 1
    sargs, skwargs, sresult = selection_calls[0]
    assert sargs[1] is oresult
    assert len(process_calls) == 1
    pargs, pkwargs, forwarded = process_calls[0]
    assert outcome is forwarded
    assert pkwargs["selection"] is None
    assert pkwargs["snapshot"] is None
    assert pkwargs["reader"] is reader
    assert len(witness["turns"]) == 2
    assert len(witness["accepts"]) == 2
    assert stop.observations == 3
    for listener, kwargs, result in witness["turns"]:
        assert listener is base
        assert kwargs["selection"] is None
        assert kwargs["snapshot"] is None
        assert result.kind == turn.KIND_SERVED
    assert _read_all(witness["peer_one"]) == (
        _head_bytes(200, hpr.CONTENT_STATUS, 5) + b"alive")
    assert _read_all(witness["peer_two"]) == b""
    assert witness["closes"]["close"] == 3
    assert base.fileno() == -1
    witness["peer_one"].close()
    witness["peer_two"].close()


def test_observation_interruption_preserves_its_identity(
        configured_online_world, tmp_path, monkeypatch):  # noqa: F811
    # The non-Exception interruption of the startup observation
    # reader: the original identity propagates across the entry
    # boundary before process bootstrap, with zero process calls,
    # zero waits and zero closes.
    w = configured_online_world
    policy_root = _make_root(tmp_path / "policy-root", GENERATION,
                             _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(policy_root))
    fixture = _write_fixture(
        tmp_path, "entry-startup-config.json",
        _startup_fixture_payload())
    interrupt = KeyboardInterrupt("entry-startup-interruption")

    def interrupted_capture(*args, **kwargs):
        raise interrupt

    reader.capture = interrupted_capture
    process_calls = []
    _process_spy(monkeypatch, process_calls)
    turn_calls = []
    _turn_spy(monkeypatch, turn_calls)
    closes = _counting_close(monkeypatch)
    with pytest.raises(KeyboardInterrupt) as excinfo:
        _entry(
            str(fixture), _StopState(), reader=reader,
            originals=w["d"]["store"], derived=w["d"]["derived"],
            store_root=str(w["root"]), encoder=w["encoder"],
            expected_snapshot_id=w["final_id"], expected_generation=1,
            owners=_owners(w["d"]), grants=GRANTS_OK,
            template_id=TEMPLATE_ID, policy=POLICY,
            policy_observation=lambda: POLICY,
            startup_selection=_startup())
    assert excinfo.value is interrupt
    assert process_calls == []
    assert turn_calls == []
    assert closes["close"] == 0
