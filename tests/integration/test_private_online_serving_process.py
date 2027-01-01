"""Bounded private serving process witnesses (objective 014,
PAR-014-PRIVATE-SERVING-PROCESS-A).

Offline and fully synthetic: every listener is a test-owned IPv4
loopback socket from the exact typed setup handed through the
reviewed bootstrap owner at the module boundary, every peer is a
real queued local connection, every head, observation and end is
generated here, and the test-side wire emitter is an independent
re-derivation of the reviewed component grammar, so the composed
process is never its own oracle.  Witnesses one listener bootstrap
under the explicit typed configuration and two serial turns through
the normal owner - liveness and unavailable readiness returning the
existing exact response bytes, the two operations carrying distinct
server request identities, distinct fresh absolute accept ends,
each the configured wait duration over a fresh exact monotonic
sample, and the same separate operation duration - with the
trusted stop after the second turn
leaving the process stopped, the listener closed exactly once and no
third accept observed.  The bounded witnesses cover the idle stop
stopping before another turn after one bounded accept wait, the
no-peer timeout continuing after the next trusted stop
observation, the stop observed before the first wait, the malformed
configuration producing zero listener bootstrap, the bootstrap fault
and the ordinary runtime fault, including the bootstrap owner's
typed fault raised after startup and the turn's ordinary failed
accept refusal or the turn's foreign account, yielding only the
bounded content-free process
result, the ordinary and primary interruption cases each
observing one owned listener close while the peer cleanup stays with
its existing owner, and the caller-supplied route resources reaching
the turn unchanged.  The retained listener, connection and
serving-turn witnesses pass in the isolated local profile on both
supported Python versions.  Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import dataclasses
import hashlib
import inspect
import socket
import time
from pathlib import Path

import pytest

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import private_online_http_response as hpr
from slaif_raggedized_helper import private_online_http_response_delivery as hrd
from slaif_raggedized_helper import private_online_listener as pol
from slaif_raggedized_helper import private_online_serving_answer as psoa
from slaif_raggedized_helper import private_online_serving_connection as conn
from slaif_raggedized_helper import private_online_serving_input as psin
from slaif_raggedized_helper import private_online_serving_process as proc
from slaif_raggedized_helper import private_online_serving_revision as sso
from slaif_raggedized_helper import private_online_serving_response as psrv
from slaif_raggedized_helper import private_online_serving_search as pssr
from slaif_raggedized_helper import private_online_serving_slots as sots
from slaif_raggedized_helper import private_online_serving_source_span as pssp
from slaif_raggedized_helper import private_online_serving_status as pss
from slaif_raggedized_helper import private_online_serving_status_route as ssr
from slaif_raggedized_helper import private_online_serving_stores as stores
from slaif_raggedized_helper import private_online_serving_turn as turn
from slaif_raggedized_helper import rerank_profile_readiness as rpr

MODULE = "slaif_raggedized_helper.private_online_serving_process"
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


def _process(host, port, backlog, accept_wait, duration, stop,
             **deps):
    return proc.serve_private_serving_process(
        host, port, backlog, accept_wait_seconds=accept_wait,
        operation_duration_seconds=duration, stop_requested=stop,
        **_deps(deps))


def _loopback_listener(backlog=64):
    # The exact typed private loopback setup: the literal host
    # primitive, explicit port zero and the bounded backlog.
    return pol.bootstrap_private_listener(
        pol.EXACT_LOOPBACK_HOST, 0, backlog)


def _wrap_listener(listener, factory):
    # The fixture factory takes ownership of the real loopback
    # descriptor: the detached original keeps no close alias.
    fd = listener.detach()
    return factory(fd)


def _fault_close_factory(fault):
    # One real loopback listener whose one close attempt reports
    # the supplied fixed fault without closing the descriptor.
    class FaultCloseListener(socket.socket):
        def __init__(self, fileno):
            super().__init__(socket.AF_INET, socket.SOCK_STREAM, 0,
                             fileno)

        def close(self):
            raise fault

    return FaultCloseListener


def _bootstrap_spy(monkeypatch, record, listener):
    # The reviewed bootstrap owner at the module boundary: the
    # exact typed configuration recorded and the test-owned real
    # loopback listener handed off as the process listener.
    def spy(host, port, backlog):
        record.append((host, port, backlog))
        return listener

    monkeypatch.setattr(pol, "bootstrap_private_listener", spy)


def _accept_spy(monkeypatch, record):
    # The reviewed accept owner: every call recorded with its exact
    # arguments before delegating to the real reviewed owner.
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


def _connection_spy(monkeypatch, record):
    # The reviewed connected entry: every call recorded before
    # delegating to the real reviewed entry.
    real = conn.serve_online_serving_connection

    def spy(stream, **kwargs):
        record.append((stream, kwargs))
        return real(stream, **kwargs)

    monkeypatch.setattr(conn, "serve_online_serving_connection", spy)


def _input_spy(monkeypatch, record):
    # The reviewed input owner: every call recorded with its exact
    # arguments before delegating to the real reviewed owner.
    real = psin.read_online_serving_input

    def spy(stream, **kwargs):
        record.append((stream, kwargs))
        return real(stream, **kwargs)

    monkeypatch.setattr(psin, "read_online_serving_input", spy)


def _http_stage_spy(monkeypatch, record):
    # The existing exact HTTP stage: every call recorded with its
    # exact arguments before delegating to the real reviewed stage.
    real = hpr.stage_http_response

    def spy(status, content_kind, body, **kwargs):
        record.append((status, content_kind, body, kwargs))
        return real(status, content_kind, body, **kwargs)

    monkeypatch.setattr(hpr, "stage_http_response", spy)


def _delivery_spy(monkeypatch, record):
    # The existing delivery owner: every call recorded with its
    # exact arguments before delegating to the real reviewed owner.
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
    # The live-process and readiness projections: the one work-item
    # counts of the status arm.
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
    # The plain serving-owner facts over the selected configuration:
    # the nominal report and no scope-bound qualification, so the
    # readiness projection keeps the fixed unavailable status.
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


# ------------------------------------------------------------------ origin


def test_module_origin_is_assigned_worktree():
    # Derived from this test file's resolved physical location
    # (tests/integration/... -> worktree root / src), so a canonical
    # transfer or CI keeps the same fail-closed origin check.
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (proc, pol, turn, psin, psrv, hrd, hpr):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), \
            "module origin outside assigned worktree"


def test_public_api_surface():
    assert list(proc.__all__) == [
        "PROCESS_OUTCOME_KINDS",
        "PROCESS_REFUSAL_REASONS",
        "KIND_STOPPED",
        "KIND_REFUSED",
        "REASON_STARTUP",
        "REASON_RUNTIME",
        "PrivateServingProcessOutcome",
        "serve_private_serving_process",
    ]
    assert proc.PROCESS_OUTCOME_KINDS == (
        proc.KIND_STOPPED, proc.KIND_REFUSED)
    assert proc.PROCESS_REFUSAL_REASONS == (
        proc.REASON_STARTUP, proc.REASON_RUNTIME)
    signature = inspect.signature(proc.serve_private_serving_process)
    params = list(signature.parameters)
    assert len(params) == 54
    assert params[0] == "host"
    assert params[1] == "port"
    assert params[2] == "backlog"
    for name in params[:3]:
        assert (signature.parameters[name].kind
                is inspect.Parameter.POSITIONAL_OR_KEYWORD)
    assert params[3] == "accept_wait_seconds"
    assert params[4] == "operation_duration_seconds"
    assert params[5] == "stop_requested"
    for name in params[3:]:
        assert (signature.parameters[name].kind
                is inspect.Parameter.KEYWORD_ONLY)
    assert signature.parameters["store_custody"].default is None
    assert params[-4:] == [
        "answer_store_custody", "span_store_custody", "page_records", "scan_profile",
    ]
    assert signature.parameters["answer_store_custody"].default is None
    assert signature.parameters["span_store_custody"].default is None
    assert signature.parameters["page_records"].default is None
    assert signature.parameters["scan_profile"].default is None
    assert signature.parameters["store_roots"].default is None
    stopped = proc.PrivateServingProcessOutcome(proc.KIND_STOPPED, None)
    refused = proc.PrivateServingProcessOutcome(
        proc.KIND_REFUSED, proc.REASON_STARTUP)
    for value in (stopped, refused):
        assert dataclasses.is_dataclass(value)
        with pytest.raises(dataclasses.FrozenInstanceError):
            value.kind = "other"
        assert not hasattr(value, "__dict__")
        assert repr(value) == "PrivateServingProcessOutcome(<redacted>)"
    with pytest.raises(ValueError):
        proc.PrivateServingProcessOutcome(proc.KIND_STOPPED, "x")
    with pytest.raises(ValueError):
        proc.PrivateServingProcessOutcome("other", None)
    with pytest.raises(ValueError):
        proc.PrivateServingProcessOutcome(proc.KIND_REFUSED, None)
    with pytest.raises(ValueError):
        proc.PrivateServingProcessOutcome(
            proc.KIND_REFUSED, "canary-foreign")


def test_outcome_keeps_the_exact_string_primitives():
    # The bounded account validates the exact string primitives
    # and branches on the canonical kind values: a content-equal
    # kind with different object identity keeps the fixed rules,
    # and no non-string kind or reason is ever admitted.
    stopped_kind = bytes("stopped", "ascii").decode("ascii")
    refused_kind = bytes("refused", "ascii").decode("ascii")
    assert stopped_kind == proc.KIND_STOPPED
    assert stopped_kind is not proc.KIND_STOPPED
    assert refused_kind == proc.KIND_REFUSED
    assert refused_kind is not proc.KIND_REFUSED
    stopped = proc.PrivateServingProcessOutcome(stopped_kind, None)
    assert stopped.kind == proc.KIND_STOPPED
    assert stopped.reason is None
    refused = proc.PrivateServingProcessOutcome(
        refused_kind, proc.REASON_STARTUP)
    assert refused.kind == proc.KIND_REFUSED
    assert refused.reason == proc.REASON_STARTUP
    with pytest.raises(ValueError):
        proc.PrivateServingProcessOutcome(5, None)
    with pytest.raises(ValueError):
        proc.PrivateServingProcessOutcome(None, None)
    with pytest.raises(ValueError):
        proc.PrivateServingProcessOutcome(b"x", None)
    with pytest.raises(ValueError):
        proc.PrivateServingProcessOutcome(proc.KIND_REFUSED, 5)
    with pytest.raises(ValueError):
        proc.PrivateServingProcessOutcome(proc.KIND_REFUSED, b"x")


def test_process_performs_no_foreign_machinery():
    # The process is bounded: no transport, model, second listener
    # or second parser machinery enters the module; the one owned
    # close and the sampled wait keep the exact reviewed owners.
    source = inspect.getsource(proc)
    for token in ("threading", "subprocess", "urllib", "http.client",
                  "requests", "signal", "socket.socket(", "listen(",
                  "bind(", "accept(", "Popen(", "fork("):
        assert token not in source, \
            "process gained " + token + " machinery"


# ---------------------------------------------------------------- lifecycle


def test_two_serial_turns_then_trusted_stop_closes_the_listener_once(
        monkeypatch):
    # One listener bootstrap under the explicit typed
    # configuration, two serial turns through the normal owner -
    # liveness and unavailable readiness returning the existing
    # exact response bytes - and the trusted stop after the second
    # turn: the process stopped, the listener closed exactly once,
    # no third accept observed, distinct server request identities
    # and distinct fresh bounded accept ends sampled from the
    # trusted interval at each wait.
    counts = _work_counters(monkeypatch)
    selection, facts = _plain_facts()
    base = _loopback_listener()
    boot_calls = []
    _bootstrap_spy(monkeypatch, boot_calls, base)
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
    client_one = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, base.getsockname()[1]), timeout=5)
    client_two = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, base.getsockname()[1]), timeout=5)
    client_one.sendall(_health_head())
    client_two.sendall(_ready_head())
    closes = _counting_close(monkeypatch)
    duration = 0.5 + 0.25
    outcome = _process(
        pol.EXACT_LOOPBACK_HOST, 0, 64, 0.5, duration, stop,
        selection=selection, snapshot=facts["snapshot"],
        status_policy=facts["policy"], gateway=facts["gateway"],
        profile=facts["profile"])
    assert outcome.kind == proc.KIND_STOPPED
    assert outcome.reason is None
    assert boot_calls == [(pol.EXACT_LOOPBACK_HOST, 0, 64)]
    assert len(turn_calls) == 2
    assert len(accept_calls) == 2
    assert stop.observations == 3
    for listener, kwargs, now, result in turn_calls:
        assert listener is base
        assert kwargs["operation_duration_seconds"] is duration
        sampled = kwargs["accept_end"] - now
        assert abs(sampled - 0.5) <= _EPSILON
        assert type(result) is turn.PrivateServingTurnOutcome
    assert turn_calls[0][3].kind == turn.KIND_SERVED
    assert turn_calls[1][3].kind == turn.KIND_SERVED
    assert (turn_calls[0][1]["accept_end"] != turn_calls[1][1]["accept_end"])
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


def test_idle_stop_stops_before_the_next_turn(monkeypatch):
    # The idle stop: one bounded accept wait sampled from the
    # trusted interval, the existing turn's refused no-peer account
    # left behind, and the trusted stop observed before another
    # turn, with the separate operation duration and the
    # caller-supplied route resources reaching the turn unchanged.
    base = _loopback_listener()
    boot_calls = []
    _bootstrap_spy(monkeypatch, boot_calls, base)
    stop = _StopState()
    real_turn = turn.serve_private_serving_turn
    turn_calls = []

    def stopping_turn(listener, **kwargs):
        now = time.monotonic()
        result = real_turn(listener, **kwargs)
        turn_calls.append((listener, kwargs, now, result))
        stop.requested = True
        return result

    monkeypatch.setattr(turn, "serve_private_serving_turn", stopping_turn)
    accept_calls = []
    _accept_spy(monkeypatch, accept_calls)
    connection_calls = []
    _connection_spy(monkeypatch, connection_calls)
    input_calls = []
    _input_spy(monkeypatch, input_calls)
    slots = sots.ServingOperationSlots(2, 1)
    bindings = {}

    class _ReaderMark:
        pass

    reader_mark = _ReaderMark()
    closes = _counting_close(monkeypatch)
    duration = 0.5 + 0.125
    outcome = _process(
        pol.EXACT_LOOPBACK_HOST, 0, 64, 0.5, duration, stop,
        slots=slots, revision_bindings=bindings, reader=reader_mark)
    assert outcome.kind == proc.KIND_STOPPED
    assert outcome.reason is None
    assert boot_calls == [(pol.EXACT_LOOPBACK_HOST, 0, 64)]
    assert len(turn_calls) == 1
    assert len(accept_calls) == 1
    assert stop.observations == 2
    listener, kwargs, now, result = turn_calls[0]
    assert listener is base
    assert kwargs["operation_duration_seconds"] is duration
    sampled = kwargs["accept_end"] - now
    assert abs(sampled - 0.5) <= _EPSILON
    assert kwargs["slots"] is slots
    assert kwargs["revision_bindings"] is bindings
    assert kwargs["reader"] is reader_mark
    assert type(result) is turn.PrivateServingTurnOutcome
    assert result.kind == turn.KIND_REFUSED
    assert result.reason == turn.REASON_NO_PEER
    assert connection_calls == []
    assert input_calls == []
    assert closes["close"] == 1  # the one owned listener close, no peer
    assert base.fileno() == -1


def test_no_peer_timeout_continues_after_the_next_stop_observation(
        monkeypatch):
    # The turn's timed-out no-peer wait: the process continues
    # after the next trusted stop observation, opening a second
    # bounded wait, and the trusted stop after the second no-peer
    # turn ends the process stopped with the one owned close and no
    # peer.
    base = _loopback_listener()
    boot_calls = []
    _bootstrap_spy(monkeypatch, boot_calls, base)
    stop = _StopState()
    real_turn = turn.serve_private_serving_turn
    turn_calls = []

    def continuing_turn(listener, **kwargs):
        now = time.monotonic()
        result = real_turn(listener, **kwargs)
        turn_calls.append((listener, kwargs, now, result))
        if len(turn_calls) == 2:
            stop.requested = True
        return result

    monkeypatch.setattr(turn, "serve_private_serving_turn",
                        continuing_turn)
    accept_calls = []
    _accept_spy(monkeypatch, accept_calls)
    closes = _counting_close(monkeypatch)
    outcome = _process(pol.EXACT_LOOPBACK_HOST, 0, 64, 0.5,
                       1.0, stop)
    assert outcome.kind == proc.KIND_STOPPED
    assert outcome.reason is None
    assert boot_calls == [(pol.EXACT_LOOPBACK_HOST, 0, 64)]
    assert len(turn_calls) == 2
    for listener, kwargs, now, result in turn_calls:
        assert listener is base
        assert type(result) is turn.PrivateServingTurnOutcome
        assert result.kind == turn.KIND_REFUSED
        assert result.reason == turn.REASON_NO_PEER
        sampled = kwargs["accept_end"] - now
        assert abs(sampled - 0.5) <= _EPSILON
    assert (turn_calls[0][1]["accept_end"] != turn_calls[1][1]["accept_end"])
    assert len(accept_calls) == 2
    assert stop.observations == 3
    assert closes["close"] == 1  # the one owned listener close, no peer
    assert base.fileno() == -1


def test_stop_observed_before_the_first_wait(monkeypatch):
    # The trusted stop state already observed at entry: the
    # process still starts its one listener under the reviewed
    # owner, opens no wait, and terminates stopped with the one
    # owned close and no turn.
    base = _loopback_listener()
    boot_calls = []
    _bootstrap_spy(monkeypatch, boot_calls, base)
    stop = _StopState(True)
    turn_calls = []
    _turn_spy(monkeypatch, turn_calls)
    accept_calls = []
    _accept_spy(monkeypatch, accept_calls)
    closes = _counting_close(monkeypatch)
    outcome = _process(
        pol.EXACT_LOOPBACK_HOST, 0, 64, 0.5, 1.0, stop)
    assert outcome.kind == proc.KIND_STOPPED
    assert outcome.reason is None
    assert boot_calls == [(pol.EXACT_LOOPBACK_HOST, 0, 64)]
    assert turn_calls == []
    assert accept_calls == []
    assert stop.observations == 1
    assert closes["close"] == 1
    assert base.fileno() == -1


# -------------------------------------------------------------------- refusal


@pytest.mark.parametrize("field, value", [
    ("host", "0.0.0.0"),
    ("host", "localhost"),
    ("host", b"127.0.0.1"),
    ("port", "8080"),
    ("port", -1),
    ("port", 65536),
    ("port", True),
    ("backlog", 0),
    ("backlog", 129),
    ("backlog", "64"),
    ("accept_wait", 0.0),
    ("accept_wait", -1.0),
    ("accept_wait", "0.5"),
    ("accept_wait", 5),
    ("accept_wait", float("inf")),
    ("accept_wait", float("nan")),
    ("accept_wait", None),
    ("accept_wait", (0.5, 1.0)),
    ("duration", 0.0),
    ("duration", -1.0),
    ("duration", "5.0"),
    ("duration", 5),
    ("duration", float("inf")),
    ("duration", None),
    ("stop", "stop"),
    ("stop", None),
    ("stop", 1),
])
def test_malformed_setup_refuses_before_any_bootstrap(monkeypatch,
                                                      field, value):
    # Every caller-supplied setup field is re-admitted field for
    # field before any socket work: any malformed configuration
    # produces zero listener bootstrap, zero wait and the one fixed
    # content-free startup refusal.
    setup = dict(host=pol.EXACT_LOOPBACK_HOST, port=0, backlog=64,
                 accept_wait=0.5, duration=1.0,
                 stop=_StopState())
    setup[field] = value
    base = _loopback_listener()
    boot_calls = []
    _bootstrap_spy(monkeypatch, boot_calls, base)
    turn_calls = []
    _turn_spy(monkeypatch, turn_calls)
    closes = _counting_close(monkeypatch)
    outcome = _process(setup["host"], setup["port"], setup["backlog"],
                       setup["accept_wait"], setup["duration"],
                       setup["stop"])
    assert outcome.kind == proc.KIND_REFUSED
    assert outcome.reason == proc.REASON_STARTUP
    assert boot_calls == []
    assert turn_calls == []
    assert closes["close"] == 0
    base.close()


def test_bootstrap_fault_keeps_the_fixed_startup_refusal(monkeypatch):
    # The reviewed bootstrap owner's fixed typed fault: the
    # process keeps one fixed content-free startup refusal with no
    # live listener to close, no wait opened and no turn.
    def faulty_bootstrap(host, port, backlog):
        raise pol.ListenerBootstrapError("private listener bind failed")

    monkeypatch.setattr(pol, "bootstrap_private_listener",
                        faulty_bootstrap)
    turn_calls = []
    _turn_spy(monkeypatch, turn_calls)
    closes = _counting_close(monkeypatch)
    outcome = _process(pol.EXACT_LOOPBACK_HOST, 0, 64, 0.5,
                       1.0, _StopState())
    assert outcome.kind == proc.KIND_REFUSED
    assert outcome.reason == proc.REASON_STARTUP
    assert turn_calls == []
    assert closes["close"] == 0


def test_runtime_typed_fault_keeps_the_fixed_result_with_one_listener_close(
        monkeypatch):
    # The bootstrap owner's typed fault raised after startup, here
    # by the trusted stop state itself: the startup boundary admits
    # the typed fault around the bootstrap only, so the ordinary
    # runtime path keeps the one fixed content-free refusal after
    # the one owned listener close, with no wait opened and no
    # turn asked.
    base = _loopback_listener()
    boot_calls = []
    _bootstrap_spy(monkeypatch, boot_calls, base)

    def typed_stop():
        raise pol.ListenerBootstrapError(
            "synthetic non-authoritative runtime marker")

    turn_calls = []
    _turn_spy(monkeypatch, turn_calls)
    accept_calls = []
    _accept_spy(monkeypatch, accept_calls)
    closes = _counting_close(monkeypatch)
    outcome = _process(pol.EXACT_LOOPBACK_HOST, 0, 64, 0.5,
                       1.0, typed_stop)
    assert outcome.kind == proc.KIND_REFUSED
    assert outcome.reason == proc.REASON_RUNTIME
    assert boot_calls == [(pol.EXACT_LOOPBACK_HOST, 0, 64)]
    assert turn_calls == []
    assert accept_calls == []
    assert closes["close"] == 1  # the one owned listener close
    assert base.fileno() == -1


def test_failed_accept_turn_ends_the_process_without_another_attempt(
        monkeypatch):
    # The turn's ordinary failed accept refusal: the process ends
    # without another attempt, keeping the one fixed content-free
    # runtime refusal after the one owned listener close, with the
    # existing redacted turn account left behind and no wait
    # reopened.
    base = _loopback_listener()
    boot_calls = []
    _bootstrap_spy(monkeypatch, boot_calls, base)
    stop = _StopState()

    def refused_turn(listener, **kwargs):
        return turn.PrivateServingTurnOutcome(
            turn.KIND_REFUSED, turn.REASON_ACCEPT_REFUSED, None)

    monkeypatch.setattr(turn, "serve_private_serving_turn",
                        refused_turn)
    accept_calls = []
    _accept_spy(monkeypatch, accept_calls)
    closes = _counting_close(monkeypatch)
    outcome = _process(pol.EXACT_LOOPBACK_HOST, 0, 64, 0.5,
                       1.0, stop)
    assert outcome.kind == proc.KIND_REFUSED
    assert outcome.reason == proc.REASON_RUNTIME
    assert boot_calls == [(pol.EXACT_LOOPBACK_HOST, 0, 64)]
    assert stop.observations == 1  # the failed turn ends before the next observation
    assert accept_calls == []
    assert closes["close"] == 1  # the one owned listener close, no peer
    assert base.fileno() == -1


def test_foreign_turn_account_keeps_the_fixed_result_with_one_listener_close(
        monkeypatch):
    # The foreign turn account at the turn boundary: the process
    # admits the exact finite turn account before inspecting any
    # field, so the foreign result ends the process without another
    # attempt, keeping the one fixed content-free runtime refusal
    # after the one owned listener close.
    base = _loopback_listener()
    boot_calls = []
    _bootstrap_spy(monkeypatch, boot_calls, base)
    stop = _StopState()

    class _ForeignAccount:
        kind = "canary-foreign-kind"
        reason = None

    def foreign_turn(listener, **kwargs):
        return _ForeignAccount()

    monkeypatch.setattr(turn, "serve_private_serving_turn",
                        foreign_turn)
    accept_calls = []
    _accept_spy(monkeypatch, accept_calls)
    closes = _counting_close(monkeypatch)
    outcome = _process(pol.EXACT_LOOPBACK_HOST, 0, 64, 0.5, 1.0, stop)
    assert outcome.kind == proc.KIND_REFUSED
    assert outcome.reason == proc.REASON_RUNTIME
    assert boot_calls == [(pol.EXACT_LOOPBACK_HOST, 0, 64)]
    assert stop.observations == 1  # the foreign account ends before the next observation
    assert accept_calls == []
    assert closes["close"] == 1  # the one owned listener close, no peer
    assert base.fileno() == -1


def test_ordinary_runtime_fault_keeps_the_fixed_result_with_one_listener_close(
        monkeypatch):
    # The ordinary fault inside the connected owner: the peer
    # cleanup stays with its existing owner, the process keeps the
    # one fixed content-free refusal after the one owned listener
    # close, and no further wait opens.
    base = _loopback_listener()
    boot_calls = []
    _bootstrap_spy(monkeypatch, boot_calls, base)
    stop = _StopState()
    real_turn = turn.serve_private_serving_turn
    turn_calls = []

    def recording_turn(listener, **kwargs):
        now = time.monotonic()
        try:
            result = real_turn(listener, **kwargs)
        except BaseException as failure:
            turn_calls.append((listener, kwargs, now, failure))
            raise
        turn_calls.append((listener, kwargs, now, result))
        return result

    monkeypatch.setattr(turn, "serve_private_serving_turn",
                        recording_turn)
    delivery_calls = []

    def faulty_delivery(staged, stream, **kwargs):
        delivery_calls.append((staged, stream, kwargs))
        raise OSError("synthetic runtime fault")

    monkeypatch.setattr(hrd, "deliver_staged_http_response",
                        faulty_delivery)
    client = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, base.getsockname()[1]), timeout=5)
    client.sendall(_health_head())
    closes = _counting_close(monkeypatch)
    outcome = _process(pol.EXACT_LOOPBACK_HOST, 0, 64, 0.5,
                       1.0, stop)
    assert outcome.kind == proc.KIND_REFUSED
    assert outcome.reason == proc.REASON_RUNTIME
    assert len(turn_calls) == 1
    assert type(turn_calls[0][3]) is OSError
    assert len(delivery_calls) == 1
    assert stop.observations == 1
    assert closes["close"] == 2  # one peer by the existing owner, one listener by the process
    assert base.fileno() == -1
    client.close()


def test_primary_interruption_preserves_its_identity_with_one_listener_close(
        monkeypatch):
    # The non-Exception interruption of the turn loop: the original
    # identity propagates across the one owned listener close, the
    # completed turn leaves its existing redacted account, and the
    # peer cleanup stays with its existing owner.
    interrupt = KeyboardInterrupt("process-interruption")
    base = _loopback_listener()
    boot_calls = []
    _bootstrap_spy(monkeypatch, boot_calls, base)
    stop = _StopState()
    real_turn = turn.serve_private_serving_turn
    turn_calls = []

    def interrupting_turn(listener, **kwargs):
        if turn_calls:
            raise interrupt
        now = time.monotonic()
        result = real_turn(listener, **kwargs)
        turn_calls.append((listener, kwargs, now, result))
        return result

    monkeypatch.setattr(turn, "serve_private_serving_turn",
                        interrupting_turn)
    client = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, base.getsockname()[1]), timeout=5)
    client.sendall(_health_head())
    closes = _counting_close(monkeypatch)
    with pytest.raises(KeyboardInterrupt) as excinfo:
        _process(pol.EXACT_LOOPBACK_HOST, 0, 64, 0.5, 1.0, stop)
    assert excinfo.value is interrupt
    assert len(turn_calls) == 1
    assert turn_calls[0][3].kind == turn.KIND_SERVED
    assert stop.observations == 2
    assert closes["close"] == 2  # one peer by the existing owner, one listener by the process
    assert base.fileno() == -1
    client.close()


def test_ordinary_cleanup_fault_keeps_the_fixed_stop_result(monkeypatch):
    # The ordinary fault of the one owned listener close on the
    # normal stop path: the in-flight fixed stop result is kept,
    # the listener is not re-closed, and the peer cleanup stays
    # with its existing owner.
    base = _loopback_listener()
    wrapper = _wrap_listener(
        base, _fault_close_factory(
            OSError("synthetic listener close fault")))
    boot_calls = []
    _bootstrap_spy(monkeypatch, boot_calls, wrapper)
    stop = _StopState()
    real_turn = turn.serve_private_serving_turn
    turn_calls = []

    def stopping_turn(listener, **kwargs):
        now = time.monotonic()
        result = real_turn(listener, **kwargs)
        turn_calls.append((listener, kwargs, now, result))
        stop.requested = True
        return result

    monkeypatch.setattr(turn, "serve_private_serving_turn", stopping_turn)
    client = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, wrapper.getsockname()[1]), timeout=5)
    client.sendall(_health_head())
    closes = _counting_close(monkeypatch)

    outcome = _process(pol.EXACT_LOOPBACK_HOST, 0, 64, 0.5,
                       1.0, stop)
    assert outcome.kind == proc.KIND_STOPPED
    assert outcome.reason is None
    assert len(turn_calls) == 1
    assert closes["close"] == 1  # the peer by the existing owner only
    assert wrapper.fileno() >= 0  # the faulted close left the listener open
    socket.socket.close(wrapper)
    client.close()


def test_cleanup_interruption_over_ordinary_fault_keeps_the_cleanup_identity(
        monkeypatch):
    # The non-Exception fault of the one owned listener close over
    # an in-flight ordinary turn fault: the cleanup interruption
    # keeps its own identity, and the in-flight ordinary fault
    # never reaches the account.
    interrupt = KeyboardInterrupt("process-close-interruption")
    base = _loopback_listener()
    wrapper = _wrap_listener(base, _fault_close_factory(interrupt))
    boot_calls = []
    _bootstrap_spy(monkeypatch, boot_calls, wrapper)
    stop = _StopState()

    def faulty_turn(listener, **kwargs):
        raise ValueError("synthetic ordinary turn fault")

    monkeypatch.setattr(turn, "serve_private_serving_turn", faulty_turn)
    closes = _counting_close(monkeypatch)

    with pytest.raises(KeyboardInterrupt) as excinfo:
        _process(pol.EXACT_LOOPBACK_HOST, 0, 64, 0.5, 1.0, stop)
    assert excinfo.value is interrupt
    assert stop.observations == 1
    assert closes["close"] == 0
    assert wrapper.fileno() >= 0
    socket.socket.close(wrapper)


# ------------------------------------------------------------------ custody


@pytest.mark.parametrize("form", ["paired", "absent"])
def test_custody_pair_forwards_to_the_turn_unchanged(monkeypatch, form):
    # The optional paired caller-held custody and its exact typed
    # serving-store roots reach the turn unchanged, and the absent
    # form keeps the existing borrowed call shape with both new
    # forwarding forms absent: one real loopback listener, one
    # served health turn and the trusted stop after it, with the
    # existing listener close.
    custody = stores.SearchStoreCustody() if form == "paired" else None
    answer_custody = stores.AnswerStoreCustody() if form == "paired" else None
    span_custody = stores.RetainedSpanStoreCustody() if form == "paired" else None
    roots = None
    if form == "paired":
        roots = cfg.ServingStoreRootsConfig(
            originals="/process-custody-o", derived="/process-custody-d",
            snapshots="/process-custody-snap")
    selection, facts = _plain_facts()
    base = _loopback_listener()
    boot_calls = []
    _bootstrap_spy(monkeypatch, boot_calls, base)
    stop = _StopState()
    real_turn = turn.serve_private_serving_turn
    turn_calls = []

    def stopping_turn(listener, **kwargs):
        result = real_turn(listener, **kwargs)
        turn_calls.append((listener, kwargs, result))
        stop.requested = True
        return result

    monkeypatch.setattr(turn, "serve_private_serving_turn", stopping_turn)
    client = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, base.getsockname()[1]), timeout=5)
    client.sendall(_health_head())
    closes = _counting_close(monkeypatch)
    outcome = _process(
        pol.EXACT_LOOPBACK_HOST, 0, 64, 0.25, 0.75, stop,
        selection=selection, snapshot=facts["snapshot"],
        status_policy=facts["policy"], gateway=facts["gateway"],
        profile=facts["profile"],
        store_custody=custody, store_roots=roots,
        answer_store_custody=answer_custody, span_store_custody=span_custody)
    assert outcome.kind == proc.KIND_STOPPED
    assert len(turn_calls) == 1
    assert turn_calls[0][1]["store_custody"] is custody
    assert turn_calls[0][1]["answer_store_custody"] is answer_custody
    assert turn_calls[0][1]["span_store_custody"] is span_custody
    assert turn_calls[0][1]["store_roots"] is roots
    wire = _head_bytes(200, hpr.CONTENT_STATUS, 5) + b"alive"
    assert _read_all(client) == wire
    assert closes["close"] == 2  # one peer by the existing owner, one listener
    assert base.fileno() == -1
    client.close()


def test_custody_interruption_clears_the_process_references(monkeypatch):
    # The non-Exception interruption of the second turn under the
    # paired custody form: the first turn serves a real health
    # peer, the second keeps the paired forwarding forms until the
    # interruption, and the original identity propagates across
    # the process's owned listener close with the new custody
    # references cleared from the process frame.
    custody = stores.SearchStoreCustody()
    answer_custody = stores.AnswerStoreCustody()
    span_custody = stores.RetainedSpanStoreCustody()
    roots = cfg.ServingStoreRootsConfig(
        originals="/process-custody-i-o",
        derived="/process-custody-i-d",
        snapshots="/process-custody-i-snap")
    selection, facts = _plain_facts()
    base = _loopback_listener()
    boot_calls = []
    _bootstrap_spy(monkeypatch, boot_calls, base)
    stop = _StopState()
    interrupt = KeyboardInterrupt("process-custody-interruption")
    turn_calls = 0
    real_turn = turn.serve_private_serving_turn

    def interrupting_turn(listener, **kwargs):
        nonlocal turn_calls
        turn_calls += 1
        assert kwargs["store_custody"] is custody
        assert kwargs["answer_store_custody"] is answer_custody
        assert kwargs["span_store_custody"] is span_custody
        assert kwargs["store_roots"] is roots
        if turn_calls == 1:
            return real_turn(listener, **kwargs)
        raise interrupt

    monkeypatch.setattr(turn, "serve_private_serving_turn",
                        interrupting_turn)
    client_one = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, base.getsockname()[1]), timeout=5)
    client_two = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, base.getsockname()[1]), timeout=5)
    client_one.sendall(_health_head())
    client_two.sendall(_health_head())
    closes = _counting_close(monkeypatch)
    with pytest.raises(KeyboardInterrupt) as caught:
        _process(
            pol.EXACT_LOOPBACK_HOST, 0, 64, 0.25, 0.75, stop,
            selection=selection, snapshot=facts["snapshot"],
            status_policy=facts["policy"], gateway=facts["gateway"],
            profile=facts["profile"],
            store_custody=custody, store_roots=roots,
            answer_store_custody=answer_custody, span_store_custody=span_custody)
    assert caught.value is interrupt
    assert turn_calls == 2
    assert closes["close"] == 2  # peer one by the existing owner, the listener
    assert base.fileno() == -1
    frames = []
    traceback = caught.value.__traceback__
    while traceback is not None:
        frame = traceback.tb_frame
        if frame.f_globals.get("__name__") == proc.__name__:
            frames.append(frame)
        traceback = traceback.tb_next
    assert len(frames) == 1
    assert frames[0].f_locals["store_custody"] is None
    assert frames[0].f_locals["answer_store_custody"] is None
    assert frames[0].f_locals["span_store_custody"] is None
    assert frames[0].f_locals["store_roots"] is None
    assert all(value is not custody and value is not answer_custody and value is not span_custody
               for value in frames[0].f_locals.values())
    client_one.close()
    client_two.close()
