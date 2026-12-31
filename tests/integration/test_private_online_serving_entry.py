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
from contextlib import ExitStack
from pathlib import Path

import pytest

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import derived_store
from slaif_raggedized_helper import native_tokenizers as native
from slaif_raggedized_helper import private_evaluate_encoder_input as encoder_input
from slaif_raggedized_helper import private_online_http_envelope as hpe
from slaif_raggedized_helper import private_online_http_response as hpr
from slaif_raggedized_helper import private_online_http_response_delivery as hrd
from slaif_raggedized_helper import private_online_listener as pol
from slaif_raggedized_helper import private_online_serving_answer as psoa
from slaif_raggedized_helper import private_online_serving_connection as conn
from slaif_raggedized_helper import private_online_serving_encoder as pse
from slaif_raggedized_helper import private_online_serving_entry as entry
from slaif_raggedized_helper import private_online_serving_gateway as psg
from slaif_raggedized_helper import private_online_serving_input as psin
from slaif_raggedized_helper import private_online_serving_process as proc
from slaif_raggedized_helper import private_online_serving_revision as sso
from slaif_raggedized_helper import private_online_serving_response as psrv
from slaif_raggedized_helper import private_online_serving_search as pssr
from slaif_raggedized_helper import private_online_serving_slots as sots
from slaif_raggedized_helper import private_online_serving_source_span as pssp
from slaif_raggedized_helper import private_online_serving_startup_store_lease as startup_lease
from slaif_raggedized_helper import private_online_serving_status as pss
from slaif_raggedized_helper import private_online_serving_status_route as ssr
from slaif_raggedized_helper import private_online_serving_stores as stores
from slaif_raggedized_helper import private_online_serving_turn as turn
from slaif_raggedized_helper import (
    private_online_serving_policy_observation as psop
)
from slaif_raggedized_helper import private_policy_capture as ppc
from slaif_raggedized_helper import query_embedding as q
from slaif_raggedized_helper import raw_snapshot_query as rsq
from slaif_raggedized_helper import rerank_local_transport as rlt
from slaif_raggedized_helper import rerank_profile_readiness as rpr
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayGenerator,
    gateway_backend_fingerprint,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport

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
from test_private_online_serving_gateway import _budget, _synthetic_current  # noqa: E402
import test_private_online_serving_startup_store_lease as lease_test  # noqa: E402
from test_private_online_serving_startup_store_lease import lease_world  # noqa: E402, F401
import test_rerank_local_transport as transport_test  # noqa: E402
import test_rerank_pair_request as pair_test  # noqa: E402
import test_rerank_profile_readiness as profile_test  # noqa: E402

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
    _owner_spy(monkeypatch, ssr, "serve_connected_status_route",
               calls["status"])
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
                   hrd, hpr, psg, psop, ppc, q, pss, native, rsq, rlt, rpr,
                   pse, startup_lease, stores):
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
        "PrivateServingStartupGateway",
        "PrivateServingStartupRerank",
        "PrivateServingStartupResources",
        "serve_private_serving_entry",
    ]
    assert entry.ENTRY_OUTCOME_KINDS == (entry.KIND_REFUSED,)
    assert entry.ENTRY_REFUSAL_REASONS == (entry.REASON_CONFIG,)
    signature = inspect.signature(entry.serve_private_serving_entry)
    params = list(signature.parameters)
    assert len(params) == 52
    assert params[0] == "config_path"
    assert (signature.parameters["config_path"].kind
            is inspect.Parameter.POSITIONAL_OR_KEYWORD)
    assert params[1] == "stop_requested"
    for name in params[1:]:
        assert (signature.parameters[name].kind
                is inspect.Parameter.KEYWORD_ONLY)
    assert params[-8:] == [
        "startup_selection", "startup_gateway", "startup_rerank",
        "startup_resources", "store_custody", "answer_store_custody", "span_store_custody",
        "page_records"]
    assert signature.parameters["store_custody"].default is None
    assert params[-3:] == ["answer_store_custody", "span_store_custody", "page_records"]
    assert signature.parameters["answer_store_custody"].default is None
    assert signature.parameters["span_store_custody"].default is None
    assert signature.parameters["page_records"].default is None
    assert signature.parameters["startup_gateway"].default is None
    assert signature.parameters["startup_rerank"].default is None
    assert signature.parameters["startup_resources"].default is None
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
    gateway_startup = entry.PrivateServingStartupGateway(api_key="synthetic-redacted-value")
    assert [field.name for field in dataclasses.fields(gateway_startup)] == [
        "current", "budget", "api_key",
    ]
    with pytest.raises(dataclasses.FrozenInstanceError):
        gateway_startup.api_key = None
    assert not hasattr(gateway_startup, "__dict__")
    assert repr(gateway_startup) == "PrivateServingStartupGateway(<redacted>)"


def test_rerank_startup_form_is_frozen_and_redacted(rerank_startup_form):
    startup, _ = rerank_startup_form
    assert [field.name for field in dataclasses.fields(startup)] == [
        "client", "manifest", "worker", "gate_evidence", "serving_scope",
        "definition", "runtime", "limit",
    ]
    with pytest.raises(dataclasses.FrozenInstanceError):
        startup.limit = 200
    assert not hasattr(startup, "__dict__")
    assert repr(startup) == "PrivateServingStartupRerank(<redacted>)"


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
    # health remains available and the next readiness operation
    # returns the complete existing unavailable status body and
    # 503 framing, with the per-request current policy reader
    # observed once under the request's own original end.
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
    current_calls = []
    real_current = psop.observe_current_serving_policy

    def current_spy(r, *, end):
        result = real_current(r, end=end)
        current_calls.append((r, end, result))
        return result

    monkeypatch.setattr(psop, "observe_current_serving_policy",
                        current_spy)
    status_calls = []
    real_direct = ssr.serve_status_route
    real_connected = ssr.serve_connected_status_route

    def direct_status_spy(*args, **kwargs):
        result = real_direct(*args, **kwargs)
        status_calls.append(("serve_status_route", args, kwargs,
                             result))
        return result

    def connected_status_spy(*args, **kwargs):
        result = real_connected(*args, **kwargs)
        status_calls.append(("serve_connected_status_route", args,
                             kwargs, result))
        return result

    monkeypatch.setattr(ssr, "serve_status_route", direct_status_spy)
    monkeypatch.setattr(ssr, "serve_connected_status_route",
                        connected_status_spy)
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
    assert len(current_calls) == 1
    creader, cend, cresult = current_calls[0]
    assert creader is reader
    assert cresult == pss.PolicyObservation(GENERATION, True)
    # The observed policy read is bound to the exact accepted
    # readiness operation end: the startup end and the operation
    # end are independent, and the spent startup end never governs
    # the per-request observation.
    ready_calls = [call for call in status_calls
                   if call[1][0].envelope.route
                   is hpe.HTTPRouteKind.READINESS]
    assert len(status_calls) == 2
    assert len(ready_calls) == 1
    # The dispatch split: the health request keeps the direct
    # status entry, and the exactly absent readiness pair takes
    # the distinct private connected status entry.
    assert sorted(call[0] for call in status_calls) == [
        "serve_connected_status_route", "serve_status_route"]
    ready_entry, ready_args, ready_kwargs, ready_result = ready_calls[0]
    assert ready_entry == "serve_connected_status_route"
    ready_handoff = ready_args[0]
    assert type(ready_kwargs["end"]) is float
    assert ready_handoff.end == ready_kwargs["end"]
    assert ready_kwargs["end"] != spent_end
    assert cend is ready_kwargs["end"]
    assert _read_all(witness["peer_one"]) == (
        _head_bytes(200, hpr.CONTENT_STATUS, 5) + b"alive")
    assert _read_all(witness["peer_two"]) == (
        _head_bytes(503, hpr.CONTENT_STATUS, 11) + b"unavailable")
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
    # and the next readiness operation returning the complete
    # existing unavailable status body and 503 framing, the
    # per-request current policy reader observed once under the
    # request's own original end.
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
    current_calls = []
    real_current = psop.observe_current_serving_policy

    def current_spy(r, *, end):
        result = real_current(r, end=end)
        current_calls.append((r, end, result))
        return result

    monkeypatch.setattr(psop, "observe_current_serving_policy",
                        current_spy)
    status_calls = []
    real_direct = ssr.serve_status_route
    real_connected = ssr.serve_connected_status_route

    def direct_status_spy(*args, **kwargs):
        result = real_direct(*args, **kwargs)
        status_calls.append(("serve_status_route", args, kwargs,
                             result))
        return result

    def connected_status_spy(*args, **kwargs):
        result = real_connected(*args, **kwargs)
        status_calls.append(("serve_connected_status_route", args,
                             kwargs, result))
        return result

    monkeypatch.setattr(ssr, "serve_status_route", direct_status_spy)
    monkeypatch.setattr(ssr, "serve_connected_status_route",
                        connected_status_spy)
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
    assert len(current_calls) == 1
    creader, cend, cresult = current_calls[0]
    assert creader is reader
    assert cresult == pss.PolicyObservation(GENERATION, True)
    # The observed policy read is bound to the exact accepted
    # readiness operation end: the startup end and the operation
    # end are independent, and the crossed startup end never governs
    # the per-request observation.
    ready_calls = [call for call in status_calls
                   if call[1][0].envelope.route
                   is hpe.HTTPRouteKind.READINESS]
    assert len(status_calls) == 2
    assert len(ready_calls) == 1
    # The dispatch split: the health request keeps the direct
    # status entry, and the exactly absent readiness pair takes
    # the distinct private connected status entry.
    assert sorted(call[0] for call in status_calls) == [
        "serve_connected_status_route", "serve_status_route"]
    ready_entry, ready_args, ready_kwargs, ready_result = ready_calls[0]
    assert ready_entry == "serve_connected_status_route"
    ready_handoff = ready_args[0]
    assert type(ready_kwargs["end"]) is float
    assert ready_handoff.end == ready_kwargs["end"]
    assert ready_kwargs["end"] != end
    assert cend is ready_kwargs["end"]
    assert _read_all(witness["peer_one"]) == (
        _head_bytes(200, hpr.CONTENT_STATUS, 5) + b"alive")
    assert _read_all(witness["peer_two"]) == (
        _head_bytes(503, hpr.CONTENT_STATUS, 11) + b"unavailable")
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


def _configured_gateway_payload():
    payload = _startup_fixture_payload()
    payload["generator"]["api_key_ref"] = "synthetic-entry-gateway"
    payload["secrets"] = {
        "synthetic-entry-gateway": {"kind": "env", "name": "SYNTHETIC_ENTRY_GATEWAY"}}
    return payload


def _gateway_inputs(monkeypatch, payload, snapshot_id):
    # The current evidence and guarded render provider are separate
    # synthetic non-authoritative inputs to the reviewed owner.
    config = cfg.RaggedizedConfig.model_validate(payload)
    declared = pss.nominal_route_evidence(config.generator.route)
    rerank = rpr.ProfileIdentity(RERANK_NAME, pss.RERANK_ROLE_PURPOSE, "gpu", "fp16")
    query = rpr.ProfileIdentity(QUERY_NAME, pss.QUERY_ROLE_PURPOSE, "cpu", "fp32")
    selected = pss.ServingStatusSelection(
        serving_mode=pss.SERVING_MODE_ONLINE, snapshot_id=snapshot_id,
        policy_epoch=GENERATION, route_identity=declared.route_identity,
        code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE, runtime_scope=RUNTIME_SCOPE,
        rerank_profile=rerank, query_profile=query)
    profile = pss.ProfileObservation(
        rpr.ProfileReadinessReport(
            rpr.SelectionReport(rpr.SELECTION_SELECTED, rerank, query, None),
            rpr.ReadinessAssessment(rpr.READINESS_READY, (), True, True, "qualified", ())),
        GENERATION)
    effects = []

    def unused_render(*args, **kwargs):
        effects.append("render")
        pytest.fail("the configured status test reached rendered counting")

    def unused_transport(*args, **kwargs):
        effects.append("transport")
        pytest.fail("the configured status test reached outbound transport")

    monkeypatch.setattr(GatewayTransport, "__init__", unused_transport)
    return (
        entry.PrivateServingStartupGateway(
            current=_synthetic_current(selected, declared),
            budget=_budget(selected, unused_render),
            api_key="synthetic-entry-resolved-value"),
        profile, effects,
    )


def _gateway_entry_resources(w, reader):
    return dict(
        reader=reader, originals=w["d"]["store"], derived=w["d"]["derived"],
        store_root=str(w["root"]), encoder=w["encoder"],
        expected_snapshot_id=w["final_id"], expected_generation=1,
        owners=_owners(w["d"]), grants=GRANTS_OK, template_id=TEMPLATE_ID,
        policy=POLICY, policy_observation=lambda: POLICY,
    )


@pytest.mark.parametrize("case", [
    "foreign-wrapper", "partial-wrapper", "foreign-current", "foreign-budget",
    "foreign-transport-value", "absent-selection", "foreign-selection",
    "borrowed-generator", "borrowed-observation",
])
def test_configured_gateway_input_refusals_precede_startup(case, tmp_path, monkeypatch):
    fixture = _write_fixture(tmp_path, "gateway-entry-refusal.json", _configured_gateway_payload())
    kwargs = dict(startup_selection=_startup(),
                  startup_gateway=entry.PrivateServingStartupGateway())
    if case == "foreign-wrapper":
        kwargs["startup_gateway"] = types.SimpleNamespace(current=None, budget=None, api_key=None)
    elif case == "partial-wrapper":
        partial = object.__new__(entry.PrivateServingStartupGateway)
        object.__setattr__(partial, "current", None)
        object.__setattr__(partial, "budget", None)
        kwargs["startup_gateway"] = partial
    elif case == "foreign-current":
        kwargs["startup_gateway"] = entry.PrivateServingStartupGateway(current=object())
    elif case == "foreign-budget":
        kwargs["startup_gateway"] = entry.PrivateServingStartupGateway(budget=object())
    elif case == "foreign-transport-value":
        kwargs["startup_gateway"] = entry.PrivateServingStartupGateway(api_key=b"synthetic-value")
    elif case == "absent-selection":
        kwargs["startup_selection"] = None
    elif case == "foreign-selection":
        kwargs["startup_selection"] = object()
    elif case == "borrowed-generator":
        kwargs["generator"] = object()
    else:
        kwargs["gateway"] = _gateway_observation()

    def unexpected(*args, **kwargs):
        pytest.fail("the malformed startup input reached a later owner")

    loads = []
    _load_spy(monkeypatch, loads)
    monkeypatch.setattr(psop, "observe_startup_snapshot_policy", unexpected)
    monkeypatch.setattr(psg, "prepare_serving_gateway", unexpected)
    monkeypatch.setattr(pol, "bootstrap_private_listener", unexpected)
    outcome = _entry(str(fixture), _StopState(), **kwargs)
    _fixed_refusal(outcome, str(fixture), "synthetic-value")
    assert loads == [str(fixture)]


@pytest.mark.parametrize("case", [
    "ready", "missing-current", "stale-current", "missing-budget", "mismatched-budget",
    "late-preparation", "late-selection", "spent-startup", "hard-refusal",
])
def test_configured_gateway_owner_reaches_actual_loopback_status(
        configured_online_world, tmp_path, monkeypatch, case):  # noqa: F811
    w = configured_online_world
    policy_root = _make_root(tmp_path / "gateway-policy", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(policy_root))
    payload = _configured_gateway_payload()
    fixture = _write_fixture(tmp_path, "configured-gateway-entry.json", payload)
    startup_gateway, profile, effects = _gateway_inputs(monkeypatch, payload, w["final_id"])
    if case == "missing-current":
        startup_gateway = dataclasses.replace(startup_gateway, current=None)
    elif case == "stale-current":
        current = startup_gateway.current
        stale = dataclasses.replace(current.observation, policy_epoch=GENERATION + 1)
        startup_gateway = dataclasses.replace(
            startup_gateway, current=dataclasses.replace(current, observation=stale))
    elif case == "missing-budget":
        startup_gateway = dataclasses.replace(startup_gateway, budget=None)
    elif case == "mismatched-budget":
        provider = dataclasses.replace(startup_gateway.budget, runtime_scope="synthetic-other")
        startup_gateway = dataclasses.replace(startup_gateway, budget=provider)
    elif case == "hard-refusal":
        startup_gateway = dataclasses.replace(startup_gateway, api_key=None)

    loads, observations, selections, preparations = [], [], [], []
    processes, turns, bootstraps, listeners, peers = [], [], [], [], []
    direct_status, connected_status, current_policy = [], [], []
    encoded = _count_encode(monkeypatch)
    full_loads = _count_loads(monkeypatch)
    real_load = cfg.load_config
    real_prepare = psg.prepare_serving_gateway
    real_bootstrap = pol.bootstrap_private_listener
    real_turn = turn.serve_private_serving_turn
    real_policy = psop.observe_current_serving_policy
    crossed = False
    stop = _StopState()

    def load(path):
        result = real_load(path)
        loads.append((path, result))
        return result

    _selection_spy(monkeypatch, selections)
    recorded_selection = pss.configured_online_selection

    def select(*args, **kwargs):
        nonlocal crossed
        result = recorded_selection(*args, **kwargs)
        if case == "late-selection":
            crossed = True
        return result

    def prepare(*args, **kwargs):
        nonlocal crossed
        preparations.append((args, kwargs))
        result = real_prepare(*args, **kwargs)
        preparations[-1] += (result,)
        if case == "late-preparation":
            crossed = True
        return result

    def monotonic():
        return startup_end if crossed else time.monotonic()

    def bootstrap(host, port, backlog):
        bootstraps.append((host, port, backlog))
        listener = real_bootstrap(host, port, backlog)
        listeners.append(listener)
        address = (pol.EXACT_LOOPBACK_HOST, listener.getsockname()[1])
        for request in (_health_head(), _ready_head()):
            peer = socket.create_connection(address, timeout=5)
            peers.append(peer)
            peer.sendall(request)
        return listener

    def serve_turn(listener, **kwargs):
        outcome = real_turn(listener, **kwargs)
        turns.append((listener, kwargs, outcome))
        if len(turns) == 2:
            stop.requested = True
        return outcome

    def observe_policy(reader, *, end):
        result = real_policy(reader, end=end)
        current_policy.append((reader, end, result))
        return result

    monkeypatch.setattr(cfg, "load_config", load)
    monkeypatch.setattr(pss, "configured_online_selection", select)
    monkeypatch.setattr(psg, "prepare_serving_gateway", prepare)
    monkeypatch.setattr(entry, "time", types.SimpleNamespace(monotonic=monotonic))
    monkeypatch.setattr(pol, "bootstrap_private_listener", bootstrap)
    monkeypatch.setattr(turn, "serve_private_serving_turn", serve_turn)
    monkeypatch.setattr(psop, "observe_current_serving_policy", observe_policy)
    _observation_spy(monkeypatch, observations)
    _process_spy(monkeypatch, processes)
    _owner_spy(monkeypatch, ssr, "serve_status_route", direct_status)
    _owner_spy(monkeypatch, ssr, "serve_connected_status_route", connected_status)
    pointer_before = tree(w["root"])
    startup_end = time.monotonic() + (-1.0 if case == "spent-startup" else 30.0)
    try:
        outcome = _entry(
            str(fixture), stop, **_gateway_entry_resources(w, reader),
            startup_selection=_startup(startup_end=startup_end),
            startup_gateway=startup_gateway, profile=profile)
        assert len(loads) == 1 and loads[0][0] == str(fixture)
        loaded = loads[0][1]
        assert len(observations) == 1
        obs_args, obs_kwargs, snapshot = observations[0]
        assert obs_args == (
            reader, w["final_id"], 1, w["d"]["store"], w["d"]["derived"],
            str(w["root"]), w["encoder"],
        )
        assert obs_kwargs["end"] is startup_end

        if case == "spent-startup":
            assert type(snapshot) is psop.PrivatePolicyObservationRefusal
            assert snapshot.reason == psop.REASON_OBSERVATION
            assert selections == [] and preparations == []
        else:
            assert snapshot == pss.SnapshotObservation(w["final_id"], GENERATION, True)
            assert len(selections) == 1
            select_args, _, selected = selections[0]
            assert select_args[0] is loaded and select_args[1] is snapshot
            selection, declared_route = selected
            assert type(declared_route) is pss.RouteEvidence
            assert declared_route.qualification is None
            if case == "late-selection":
                assert preparations == []
            else:
                assert len(preparations) == 1
                prepare_args, prepare_kwargs = preparations[0][:2]
                assert prepare_args[0] is loaded.generator
                assert prepare_args[1] is selection and prepare_args[2] is declared_route
                assert prepare_kwargs["end"] is startup_end
                assert prepare_kwargs["current"] is startup_gateway.current
                assert prepare_kwargs["budget"] is startup_gateway.budget
                assert prepare_kwargs["api_key"] is startup_gateway.api_key

        assert full_loads == ([] if case == "spent-startup" else [1])
        assert effects == [] and encoded == []
        assert tree(w["root"]) == pointer_before
        if case == "hard-refusal":
            _fixed_refusal(outcome, str(fixture))
            assert len(preparations[0]) == 2
            assert processes == bootstraps == listeners == peers == current_policy == []
            return

        assert type(outcome) is proc.PrivateServingProcessOutcome
        assert outcome.kind == proc.KIND_STOPPED and outcome.reason is None
        assert bootstraps == [(pol.EXACT_LOOPBACK_HOST, 0, 64)]
        assert len(processes) == 1 and len(turns) == len(peers) == 2
        process_args, process_kwargs, process_result = processes[0]
        assert outcome is process_result
        assert process_args == (pol.EXACT_LOOPBACK_HOST, 0, 64)
        assert process_kwargs["accept_wait_seconds"] == ACCEPT_WAIT
        assert process_kwargs["operation_duration_seconds"] == OPERATION_DURATION
        assert process_kwargs["reader"] is reader and process_kwargs["profile"] is profile
        assert process_kwargs["originals"] is w["d"]["store"]
        assert process_kwargs["derived"] is w["d"]["derived"]
        assert process_kwargs["encoder"] is w["encoder"]
        for listener, kwargs, turn_outcome in turns:
            assert listener is listeners[0]
            assert turn_outcome.kind == turn.KIND_SERVED
            for key in ("reader", "selection", "snapshot", "gateway", "generator", "profile"):
                assert kwargs[key] is process_kwargs[key]
        assert len(listeners) == 1 and listeners[0].fileno() == -1

        expired = case in ("late-preparation", "late-selection", "spent-startup")
        if expired:
            if case == "late-preparation":
                prepared = preparations[0][2]
                assert type(prepared) is psg.PreparedServingGateway
                assert prepared.end is startup_end
                assert prepared.observation is startup_gateway.current.observation
                assert prepared.generator._rendered_budget is startup_gateway.budget.route
            for field in ("selection", "snapshot", "gateway", "generator"):
                assert process_kwargs[field] is None
            assert len(direct_status) == len(connected_status) == 1
            ready_args, ready_kwargs = connected_status[0]
        else:
            assert process_kwargs["snapshot"] is snapshot
            assert process_kwargs["selection"] is selection
            prepared = preparations[0][2]
            assert type(prepared) is psg.PreparedServingGateway
            assert prepared.end is startup_end
            assert process_kwargs["gateway"] is prepared.observation
            assert process_kwargs["generator"] is prepared.generator
            assert type(prepared.generator) is GatewayGenerator
            assert prepared.generator._config is loaded.generator
            assert prepared.generator._transport is None
            if case == "ready":
                assert prepared.observation is startup_gateway.current.observation
                assert prepared.generator._rendered_budget is startup_gateway.budget.route
            else:
                assert prepared.observation == pss.GatewayObservation(
                    declared_route.route_identity, GENERATION, False, declared_route)
                assert prepared.generator._rendered_budget is None
            assert len(direct_status) == 2 and connected_status == []
            ready_args, ready_kwargs = direct_status[1]
        health_args, _ = direct_status[0]
        assert health_args[0].envelope.route is hpe.HTTPRouteKind.HEALTH
        assert ready_args[0].envelope.route is hpe.HTTPRouteKind.READINESS
        assert ready_args[0].end is ready_kwargs["end"]
        assert ready_kwargs["end"] != startup_end
        assert len(current_policy) == 1
        policy_reader, operation_end, observed = current_policy[0]
        assert policy_reader is reader and operation_end is ready_kwargs["end"]
        assert observed == pss.PolicyObservation(GENERATION, True)
        assert ready_kwargs["gateway"] is process_kwargs["gateway"]

        assert _read_all(peers[0]) == _head_bytes(200, hpr.CONTENT_STATUS, 5) + b"alive"
        status, body = (200, b"ready") if case == "ready" else (503, b"unavailable")
        assert _read_all(peers[1]) == _head_bytes(status, hpr.CONTENT_STATUS, len(body)) + body
    finally:
        for peer in peers:
            peer.close()
        for listener in listeners:
            if listener.fileno() != -1:
                listener.close()


@pytest.mark.parametrize("phase", ["preparation", "process"])
def test_configured_gateway_interruption_clears_entry_references(tmp_path, monkeypatch, phase):
    payload = _configured_gateway_payload()
    fixture = _write_fixture(tmp_path, "gateway-entry-interruption.json", payload)
    snapshot_id = SNAPSHOT_ID
    startup_gateway, profile, effects = _gateway_inputs(monkeypatch, payload, snapshot_id)
    snapshot = pss.SnapshotObservation(snapshot_id, GENERATION, True)
    interruption = KeyboardInterrupt("synthetic configured Gateway interruption")
    real_prepare = psg.prepare_serving_gateway
    prepared = []

    def observe(*args, **kwargs):
        return snapshot

    def prepare(*args, **kwargs):
        if phase == "preparation":
            raise interruption
        result = real_prepare(*args, **kwargs)
        prepared.append(result)
        return result

    def process(*args, **kwargs):
        assert phase == "process" and len(prepared) == 1
        assert kwargs["generator"] is prepared[0].generator
        assert kwargs["gateway"] is prepared[0].observation
        raise interruption

    monkeypatch.setattr(psop, "observe_startup_snapshot_policy", observe)
    monkeypatch.setattr(psg, "prepare_serving_gateway", prepare)
    monkeypatch.setattr(proc, "serve_private_serving_process", process)
    with pytest.raises(KeyboardInterrupt) as caught:
        _entry(str(fixture), _StopState(), startup_selection=_startup(),
               startup_gateway=startup_gateway, profile=profile)
    assert caught.value is interruption
    assert effects == []
    traceback = caught.value.__traceback__
    frames = []
    while traceback is not None:
        frame = traceback.tb_frame
        if frame.f_globals.get("__name__") == entry.__name__:
            frames.append(frame)
        traceback = traceback.tb_next
    assert len(frames) == 1
    for name in ("startup_gateway", "declared_route", "prepared_gateway", "generator", "gateway"):
        assert frames[0].f_locals[name] is None
    assert all(value is not startup_gateway for value in frames[0].f_locals.values())


@pytest.fixture
def rerank_startup_form(tmp_path):
    runtime, definition = pair_test.native_fixture(tmp_path)
    fingerprint = "sha256:" + pair_test.expected_fingerprint(definition)
    root = transport_test._root(tmp_path, "rr")
    client = rlt.RerankLocalClient(
        root, expected_model_fingerprint="sha256:" + profile_test.SYNTHETIC_ARTIFACT,
        expected_tokenizer_fingerprint=fingerprint, deadline_seconds=60.0)
    scope = profile_test.serving_scope(profile=RERANK_NAME, definition=fingerprint)
    gate_scope = profile_test.scope_identity(profile=RERANK_NAME, definition=fingerprint)
    named = {gate: profile_test.gate_fact(gate, runtime_scope=gate_scope)
             for gate in rpr.REQUIRED_GATE_IDS}
    form = entry.PrivateServingStartupRerank(
        client=client, manifest=profile_test.qualified_manifest(),
        worker=profile_test.worker(profile=RERANK_NAME, epoch=GENERATION,
                                   observed_definition=fingerprint),
        gate_evidence=named, serving_scope=scope, definition=definition,
        runtime=runtime, limit=500)
    try:
        yield form, root
    finally:
        client.close()


@pytest.fixture
def configured_rerank_inputs(rerank_startup_form):
    startup, root = rerank_startup_form
    holder = {}
    collaborator = transport_test.ControlledCollaborator(holder)
    transport = rlt.RerankLocalTransport(
        root, transport_test.UID, collaborator,
        model_fingerprint="sha256:" + startup.manifest.lock.artifact_sha256,
        tokenizer_fingerprint=startup.serving_scope.tokenizer_definition_fingerprint,
        clock=time.monotonic)
    transport.open()
    holder["transport"] = transport
    try:
        yield startup, transport, collaborator
    finally:
        transport.close()
        assert not (root / rlt.RERANK_SOCKET_NAME).exists()


@pytest.mark.parametrize("field,value", [
    ("client", object()), ("manifest", object()), ("worker", object()),
    ("gate_evidence", ()), ("serving_scope", object()), ("definition", object()),
    ("runtime", object()), ("limit", False), ("limit", 0), ("limit", -1),
])
def test_malformed_rerank_fields_refuse_before_startup(
        rerank_startup_form, tmp_path, monkeypatch, field, value):
    startup, _ = rerank_startup_form
    _rerank_fixed_refusal(tmp_path, monkeypatch,
                          startup_rerank=dataclasses.replace(startup, **{field: value}))


@pytest.mark.parametrize("case", [
    "foreign-wrapper", "partial-wrapper", "absent-selection", "foreign-selection",
    "borrowed-composition", "borrowed-profile",
])
def test_rerank_startup_conflicts_refuse_before_startup(
        rerank_startup_form, tmp_path, monkeypatch, case):
    startup, _ = rerank_startup_form
    overrides = {"startup_rerank": startup}
    if case == "foreign-wrapper":
        overrides["startup_rerank"] = types.SimpleNamespace(client=startup.client)
    elif case == "partial-wrapper":
        partial = object.__new__(entry.PrivateServingStartupRerank)
        for field in dataclasses.fields(startup):
            if field.name != "limit":
                object.__setattr__(partial, field.name, getattr(startup, field.name))
        overrides["startup_rerank"] = partial
    elif case == "absent-selection":
        overrides["startup_selection"] = None
    elif case == "foreign-selection":
        overrides["startup_selection"] = object()
    elif case == "borrowed-composition":
        overrides["composition"] = object()
    else:
        overrides["profile"] = _nominal_profile_report()
    _rerank_fixed_refusal(tmp_path, monkeypatch, **overrides)


def _rerank_fixed_refusal(tmp_path, monkeypatch, **overrides):
    fixture = _write_fixture(tmp_path, "rerank-entry-refusal.json", _startup_fixture_payload())
    recorded = []
    _load_spy(monkeypatch, recorded)

    def unexpected(*args, **kwargs):
        pytest.fail("the bounded rerank input refusal reached a later owner")

    monkeypatch.setattr(psop, "observe_startup_snapshot_policy", unexpected)
    monkeypatch.setattr(psg, "prepare_serving_gateway", unexpected)
    monkeypatch.setattr(rsq, "_prepare_retained_rerank_runtime", unexpected)
    monkeypatch.setattr(pol, "bootstrap_private_listener", unexpected)
    kwargs = dict(startup_selection=_startup(),
                  startup_gateway=entry.PrivateServingStartupGateway())
    kwargs.update(overrides)
    _fixed_refusal(_entry(str(fixture), _StopState(), **kwargs), str(fixture))
    assert recorded == [str(fixture)]


def _observe_rerank_exchange(monkeypatch, client, fixed_readiness_calls, exchanges):
    fixed_readiness = rlt.RerankLocalClient._readiness_fixed_end
    socket_exchange = rlt.RerankLocalClient._socket_exchange

    def readiness(self, end):
        assert self is client
        fixed_readiness_calls.append((end,))
        result = fixed_readiness(self, end)
        fixed_readiness_calls[-1] += (result,)
        return result

    def exchange(self, method, path, body, limit, end):
        assert self is client
        exchanges.append((method, path, body, end))
        return socket_exchange(self, method, path, body, limit, end)

    def unused(*args, **kwargs):
        pytest.fail("the configured status witness reached reranking or tokenizer execution")

    monkeypatch.setattr(rlt.RerankLocalClient, "_readiness_fixed_end", readiness)
    monkeypatch.setattr(rlt.RerankLocalClient, "_socket_exchange", exchange)
    monkeypatch.setattr(rlt.RerankLocalClient, "rerank", unused)
    monkeypatch.setattr(native, "count", unused)


@pytest.mark.parametrize("case", [
    "ready", "missing-worker", "missing-scope", "missing-gate",
    "in-time-refusal", "late-rerank", "late-gateway",
])
def test_configured_rerank_owner_reaches_actual_loopback_status(
        configured_online_world, configured_rerank_inputs, tmp_path, monkeypatch, case):  # noqa: F811
    w = configured_online_world
    startup, transport, collaborator = configured_rerank_inputs
    if case != "in-time-refusal":
        assert transport.warm() is True
    if case == "missing-worker":
        startup = dataclasses.replace(startup, worker=None)
    elif case == "missing-scope":
        startup = dataclasses.replace(startup, serving_scope=None)
    elif case == "missing-gate":
        startup = dataclasses.replace(startup, gate_evidence={})

    policy_root = _make_root(tmp_path / "rerank-policy", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(policy_root))
    payload = _configured_gateway_payload()
    fixture = _write_fixture(tmp_path, "configured-rerank-entry.json", payload)
    startup_gateway, _, gateway_effects = _gateway_inputs(monkeypatch, payload, w["final_id"])
    crossed = case in ("late-rerank", "late-gateway")
    loads, observations, selections, runs, gateway_runs = [], [], [], [], []
    processes, turns, bootstraps, peers, listeners = [], [], [], [], []
    direct, connected, policy_calls, fixed_readiness_calls, exchanges = [], [], [], [], []
    full_loads = _count_loads(monkeypatch)
    encodes = _count_encode(monkeypatch)
    stop = _StopState()
    real_load = cfg.load_config
    real_gateway = psg.prepare_serving_gateway
    real_prepare = rsq._prepare_retained_rerank_runtime
    real_policy = psop.observe_current_serving_policy
    real_bootstrap = pol.bootstrap_private_listener
    real_turn = turn.serve_private_serving_turn

    def load(path):
        config = real_load(path)
        loads.append((path, config))
        return config

    def prepare_gateway(*args, **kwargs):
        result = real_gateway(*args, **kwargs)
        gateway_runs.append((args, kwargs, result))
        return result

    def prepare_rerank(*args, **kwargs):
        runs.append((args, kwargs))
        result = real_prepare(*args, **kwargs)
        runs[-1] += (result,)
        return result

    def entry_monotonic():
        if case == "late-gateway" and gateway_runs:
            return startup_end
        if case == "late-rerank" and runs and len(runs[0]) == 3:
            return startup_end
        return time.monotonic()

    def observe_policy(reader, *, end):
        result = real_policy(reader, end=end)
        policy_calls.append((reader, end, result))
        return result

    def serve_turn(listener, **kwargs):
        outcome = real_turn(listener, **kwargs)
        turns.append((kwargs, outcome))
        if len(turns) == 2:
            stop.requested = True
        return outcome

    _observe_rerank_exchange(monkeypatch, startup.client, fixed_readiness_calls, exchanges)
    monkeypatch.setattr(cfg, "load_config", load)
    monkeypatch.setattr(psg, "prepare_serving_gateway", prepare_gateway)
    monkeypatch.setattr(rsq, "_prepare_retained_rerank_runtime", prepare_rerank)
    monkeypatch.setattr(entry, "time", types.SimpleNamespace(monotonic=entry_monotonic))
    monkeypatch.setattr(psop, "observe_current_serving_policy", observe_policy)
    monkeypatch.setattr(turn, "serve_private_serving_turn", serve_turn)
    _observation_spy(monkeypatch, observations)
    _selection_spy(monkeypatch, selections)
    _process_spy(monkeypatch, processes)
    _owner_spy(monkeypatch, ssr, "serve_status_route", direct)
    _owner_spy(monkeypatch, ssr, "serve_connected_status_route", connected)
    snapshot_tree = tree(w["root"])
    with ExitStack() as cleanup:
        def bootstrap(host, port, backlog):
            bootstraps.append((host, port, backlog))
            listener = real_bootstrap(host, port, backlog)
            cleanup.callback(listener.close)
            listeners.append(listener)
            address = (pol.EXACT_LOOPBACK_HOST, listener.getsockname()[1])
            for head in ((_health_head() if crossed else _ready_head()), _ready_head()):
                peer = cleanup.enter_context(socket.create_connection(address, timeout=5))
                peers.append(peer)
                peer.sendall(head)
            return listener

        monkeypatch.setattr(pol, "bootstrap_private_listener", bootstrap)
        startup_end = time.monotonic() + 30.0
        outcome = _entry(str(fixture), stop, **_gateway_entry_resources(w, reader),
                         startup_selection=_startup(startup_end=startup_end),
                         startup_gateway=startup_gateway, startup_rerank=startup)
        assert type(outcome) is proc.PrivateServingProcessOutcome
        assert (outcome.kind, outcome.reason) == (proc.KIND_STOPPED, None)
        assert bootstraps == [(pol.EXACT_LOOPBACK_HOST, 0, 64)]
        assert len(listeners) == 1 and listeners[0].fileno() == -1
        assert len(loads) == 1 and loads[0][0] == str(fixture)
        assert len(observations) == len(selections) == len(gateway_runs) == len(processes) == 1
        loaded = loads[0][1]
        observation_args, observation_kwargs, snapshot = observations[0]
        assert observation_args[0] is reader
        assert observation_kwargs["end"] is startup_end
        assert observation_kwargs["policy"] is POLICY
        assert observation_kwargs["runtime"] is None
        assert snapshot == pss.SnapshotObservation(w["final_id"], GENERATION, True)
        selection_args, _, selected = selections[0]
        assert selection_args[0] is loaded and selection_args[1] is snapshot
        selection, declared_route = selected
        gateway_args, gateway_kwargs, prepared_gateway = gateway_runs[0]
        assert gateway_args[0] is loaded.generator
        assert gateway_args[1] is selection and gateway_args[2] is declared_route
        assert gateway_kwargs["end"] is startup_end and prepared_gateway.end is startup_end
        assert prepared_gateway.observation is startup_gateway.current.observation
        assert prepared_gateway.generator._rendered_budget is startup_gateway.budget.route

        if case == "late-gateway":
            assert runs == []
        else:
            assert len(runs) == 1
            args, kwargs = runs[0][:2]
            assert args[0] is startup.client and args[1] is loaded
            assert args[2] is startup.manifest and args[3] is startup.worker
            assert kwargs["end"] is startup_end
            assert kwargs["expected_epoch"] == selection.policy_epoch
            assert kwargs["gate_evidence"] is startup.gate_evidence
            assert kwargs["serving_scope"] is startup.serving_scope
            assert kwargs["definition"] is startup.definition
            assert kwargs["runtime"] is startup.runtime
            assert kwargs["limit"] == startup.limit
            assert kwargs["rerank_profile"] == RERANK_NAME and kwargs["query_profile"] == QUERY_NAME

        one_exchange = case in ("ready", "in-time-refusal", "late-rerank")
        assert len(fixed_readiness_calls) == len(exchanges) == int(one_exchange)
        if one_exchange:
            fixed_end, worker_reply = fixed_readiness_calls[0]
            assert fixed_end is startup_end
            assert type(worker_reply) is rlt.RerankReadiness
            assert worker_reply.status == ("running" if case == "in-time-refusal" else "warmed")
            assert exchanges[0] == ("GET", rlt.READINESS_PATH, b"", startup_end)
        assert collaborator.warm_calls == int(case != "in-time-refusal")
        assert not collaborator.starts and not collaborator.cancelled
        assert collaborator.stop_calls == 0 and transport.live_operations() == ()
        assert gateway_effects == encodes == [] and full_loads == [1]
        assert tree(w["root"]) == snapshot_tree

        _, process_kwargs, process_outcome = processes[0]
        assert process_outcome is outcome and len(turns) == len(peers) == 2
        assert process_kwargs["policy"] is POLICY and process_kwargs["runtime"] is None
        prepared_fields = (
            "composition", "profile", "gateway", "generator", "selection", "snapshot")
        for kwargs, turn_outcome in turns:
            assert turn_outcome.kind == turn.KIND_SERVED
            for field in prepared_fields:
                assert kwargs[field] is process_kwargs[field]
        if crossed:
            assert len(direct) == len(connected) == 1
            assert direct[0][0][0].envelope.route is hpe.HTTPRouteKind.HEALTH
            for field in prepared_fields:
                assert process_kwargs[field] is None
            if case == "late-rerank":
                assert type(runs[0][2]) is rsq.RetainedRerankRuntime
            ready_turns = connected
        else:
            assert process_kwargs["selection"] is selection
            assert process_kwargs["snapshot"] is snapshot
            assert process_kwargs["gateway"] is prepared_gateway.observation
            assert process_kwargs["generator"] is prepared_gateway.generator
            assert len(direct) == 2 and connected == []
            ready_turns = direct
            if case == "ready":
                prepared = runs[0][2]
                assert type(prepared) is rsq.RetainedRerankRuntime
                assert not hasattr(prepared, "request_id")
                assert prepared.client is startup.client and prepared.worker is worker_reply
                assert process_kwargs["composition"] is prepared
                profile = process_kwargs["profile"]
                assert type(profile) is pss.ProfileObservation
                assert profile.report is prepared.profile
                assert profile.epoch == selection.policy_epoch
            else:
                assert len(runs[0]) == 2
                assert process_kwargs["composition"] is None and process_kwargs["profile"] is None
        assert len(policy_calls) == len(ready_turns)
        for (args, kwargs), (observed_reader, operation_end, observed) in zip(
                ready_turns, policy_calls, strict=True):
            assert args[0].envelope.route is hpe.HTTPRouteKind.READINESS
            assert args[0].end is kwargs["end"] is operation_end
            assert operation_end != startup_end and observed_reader is reader
            assert observed == pss.PolicyObservation(GENERATION, True)
        if not crossed:
            assert policy_calls[0][1] < policy_calls[1][1]
        code, body = (200, b"ready") if case == "ready" else (503, b"unavailable")
        first_code, first_body = (200, b"alive") if crossed else (code, body)
        first_head = _head_bytes(first_code, hpr.CONTENT_STATUS, len(first_body))
        assert _read_all(peers[0]) == first_head + first_body
        assert _read_all(peers[1]) == _head_bytes(code, hpr.CONTENT_STATUS, len(body)) + body


def test_configured_rerank_interruption_closes_actual_exchange_before_bind(
        configured_online_world, configured_rerank_inputs, tmp_path, monkeypatch):  # noqa: F811
    w = configured_online_world
    startup, transport, collaborator = configured_rerank_inputs
    assert transport.warm() is True
    worker_listener = transport._listener
    policy_root = _make_root(tmp_path / "rerank-policy", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(policy_root))
    payload = _configured_gateway_payload()
    fixture = _write_fixture(tmp_path, "configured-rerank-interruption.json", payload)
    startup_gateway, _, gateway_effects = _gateway_inputs(monkeypatch, payload, w["final_id"])
    interruption = KeyboardInterrupt("bounded startup exchange interruption")
    fixed_readiness_calls, exchanges, interrupted_sockets, binds = [], [], [], []
    startup_end = time.monotonic() + 30.0
    _observe_rerank_exchange(monkeypatch, startup.client, fixed_readiness_calls, exchanges)

    def interrupted_send(self, conn, payload, end):
        assert self is startup.client and end == startup_end
        assert conn.family == socket.AF_UNIX and conn.fileno() >= 0
        assert conn.getpeername() == worker_listener.getsockname()
        interrupted_sockets.append(conn)
        raise interruption

    def unexpected_bind(*args):
        binds.append(args)
        pytest.fail("the interrupted startup reached the application bind")

    monkeypatch.setattr(rlt.RerankLocalClient, "_send_all", interrupted_send)
    monkeypatch.setattr(pol, "bootstrap_private_listener", unexpected_bind)
    with pytest.raises(KeyboardInterrupt) as caught:
        _entry(str(fixture), _StopState(), **_gateway_entry_resources(w, reader),
               startup_selection=_startup(startup_end=startup_end), startup_gateway=startup_gateway,
               startup_rerank=startup)
    assert caught.value is interruption
    assert len(fixed_readiness_calls) == len(fixed_readiness_calls[0]) == 1
    assert fixed_readiness_calls[0][0] is startup_end
    assert exchanges == [("GET", rlt.READINESS_PATH, b"", startup_end)]
    assert len(interrupted_sockets) == 1 and interrupted_sockets[0].fileno() == -1
    assert transport._listener is worker_listener and worker_listener.fileno() >= 0
    assert collaborator.warm_calls == 1 and collaborator.stop_calls == 0
    assert collaborator.starts == binds == gateway_effects == []
    frames = [trace.frame.f_locals for trace in caught.traceback
              if trace.name == "serve_private_serving_entry"]
    assert len(frames) == 1
    assert all(frames[0][name] is None for name in (
        "startup_rerank", "prepared_rerank", "composition", "profile", "startup_gateway",
        "declared_route", "prepared_gateway", "gateway", "generator"))
    assert all(value is not startup and value is not startup_gateway
               for value in frames[0].values())


def _startup_resource_form(declaration, end):
    return entry.PrivateServingStartupResources(
        pse.ServingResidentEncoder(str(declaration), end), stores.ExistingStorePair(end))


def test_startup_resource_form_is_frozen_and_redacted(tmp_path):
    startup = _startup_resource_form(tmp_path / "synthetic-encoder.json", time.monotonic() + 15.0)
    assert [field.name for field in dataclasses.fields(startup)] == ["resident", "pair"]
    with pytest.raises(dataclasses.FrozenInstanceError):
        startup.pair = None
    assert not hasattr(startup, "__dict__")
    assert repr(startup) == "PrivateServingStartupResources(<redacted>)"


@pytest.mark.parametrize("case", [
    "foreign-wrapper", "partial-wrapper", "foreign-resident", "foreign-pair",
    "partial-resident", "claimed-resident", "claimed-pair", "occupied-resident",
    "occupied-pair", "resident-end", "pair-end", "declaration", "absent-roots",
    "foreign-roots", "partial-roots", "malformed-roots", "different-publication",
    "foreign-publication", "absent-selection", "borrowed-encoder",
])
def test_startup_resource_input_refuses_before_owned_work(tmp_path, monkeypatch, case):
    payload = _startup_fixture_payload()
    roots = {role: str(tmp_path / role) for role in ("originals", "derived", "snapshots")}
    payload["serving_store_roots"] = roots
    if case == "absent-roots":
        del payload["serving_store_roots"]
    fixture = _write_fixture(tmp_path, "startup-resource-refusal.json", payload)
    end = time.monotonic() + 15.0
    startup = _startup_resource_form(tmp_path / "synthetic-encoder.json", end)
    overrides = dict(startup_resources=startup, startup_selection=_startup(startup_end=end),
                     store_root=roots["snapshots"])
    if case == "foreign-wrapper":
        overrides["startup_resources"] = types.SimpleNamespace(resident=startup.resident)
    elif case == "partial-wrapper":
        partial = object.__new__(entry.PrivateServingStartupResources)
        object.__setattr__(partial, "resident", startup.resident)
        overrides["startup_resources"] = partial
    elif case == "foreign-resident":
        overrides["startup_resources"] = dataclasses.replace(startup, resident=object())
    elif case == "foreign-pair":
        overrides["startup_resources"] = dataclasses.replace(startup, pair=object())
    elif case == "partial-resident":
        del startup.resident.encoder
    elif case == "claimed-resident":
        startup.resident._claimed = True
    elif case == "claimed-pair":
        startup.pair._claimed = True
    elif case == "occupied-resident":
        startup.resident.encoder = object()
    elif case == "occupied-pair":
        startup.pair.derived = object()
    elif case == "resident-end":
        startup.resident.end = float.fromhex(end.hex())
        assert startup.resident.end == end and startup.resident.end is not end
    elif case == "pair-end":
        startup.pair.end = end + 1.0
    elif case == "declaration":
        startup.resident.encoder_declaration = "relative-synthetic-declaration"
    elif case == "different-publication":
        overrides["store_root"] = str(tmp_path / "elsewhere")
    elif case == "foreign-publication":
        overrides["store_root"] = tmp_path / "snapshots"
    elif case == "absent-selection":
        overrides["startup_selection"] = None
    elif case == "borrowed-encoder":
        overrides["encoder"] = object()

    calls = []
    real_load = cfg.load_config

    def load(path):
        calls.append(path)
        config = real_load(path)
        if case == "foreign-roots":
            return config.model_copy(update={"serving_store_roots": object()})
        if case == "partial-roots":
            model = cfg.ServingStoreRootsConfig.model_construct(originals=roots["originals"])
            return config.model_copy(update={"serving_store_roots": model})
        if case == "malformed-roots":
            model = cfg.ServingStoreRootsConfig.model_construct(**(roots | {"derived": "/a/.."}))
            return config.model_copy(update={"serving_store_roots": model})
        return config

    def unexpected(*args, **kwargs):
        pytest.fail("the bounded startup resource input refusal reached a later owner")

    monkeypatch.setattr(cfg, "load_config", load)
    monkeypatch.setattr(pse.ServingResidentEncoder, "acquire", unexpected)
    monkeypatch.setattr(stores.ExistingStorePair, "acquire", unexpected)
    monkeypatch.setattr(encoder_input, "load_approved", unexpected)
    monkeypatch.setattr(psop, "observe_startup_snapshot_policy", unexpected)
    monkeypatch.setattr(pol, "bootstrap_private_listener", unexpected)
    _fixed_refusal(_entry(str(fixture), _StopState(), **overrides), str(fixture))
    assert calls == [str(fixture)]


def _owned_startup_fixture(world, tmp_path):
    payload = _configured_gateway_payload()
    payload["serving_store_roots"] = {
        "originals": world["original_root"], "derived": world["derived_root"],
        "snapshots": str(world["root"]),
    }
    fixture = _write_fixture(tmp_path, "configured-startup-resources.json", payload)
    policy_root = _make_root(tmp_path / "startup-policy", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(policy_root))
    d = world["d"]
    kwargs = dict(
        reader=reader, originals=d["store"], derived=d["derived"],
        store_root=str(world["root"]), expected_snapshot_id=world["final_id"],
        expected_generation=1, owners=_owners(d), grants=GRANTS_OK,
        template_id=TEMPLATE_ID, policy=POLICY, policy_observation=lambda: POLICY,
    )
    return payload, fixture, kwargs


@pytest.mark.parametrize("case", [
    "ready", "spent", "refused-observation", "late-lease", "pending-store-close",
    "late-gateway", "late-rerank",
])
def test_owned_startup_resources_reach_configured_loopback(
        lease_world, configured_rerank_inputs, tmp_path, monkeypatch, case):  # noqa: F811
    w = lease_world
    payload, fixture, context = _owned_startup_fixture(w, tmp_path)
    if case == "refused-observation":
        context["expected_generation"] = 2
    startup_gateway, _, effects = _gateway_inputs(monkeypatch, payload, w["final_id"])
    startup_rerank, worker, worker_effects = configured_rerank_inputs
    assert worker.warm() is True
    loads, declaration_reads, observations, leases, selections = [], [], [], [], []
    gateway_runs, rerank_runs, policy_runs, processes, turns = [], [], [], [], []
    direct, connected, exchanges, fixed_readiness_calls = [], [], [], []
    bootstraps, listeners, peers, events = [], [], [], []
    captures = {}
    original_opens, derived_opens = lease_test._spy_existing_opens(monkeypatch, captures)
    lease_test._record_closes(monkeypatch, captures, events)
    encoded = _count_encode(monkeypatch)
    stop = _StopState()
    real_load = cfg.load_config
    real_declaration = encoder_input.load_approved
    real_acquire = pse.ServingResidentEncoder.acquire
    real_release = pse.ServingResidentEncoder.release
    real_lease = startup_lease.lease_startup_observation
    real_close_derived = derived_store.Store.close
    real_select = pss.configured_online_selection
    real_gateway = psg.prepare_serving_gateway
    real_rerank = rsq._prepare_retained_rerank_runtime
    real_policy = psop.observe_current_serving_policy
    real_bootstrap = pol.bootstrap_private_listener
    real_turn = turn.serve_private_serving_turn
    real_listener_close = proc._close_listener_once

    def load(path):
        config = real_load(path)
        loads.append((path, config))
        return config

    def declaration(path, end):
        declaration_reads.append((path, end))
        return real_declaration(path, end)

    def acquire(owner):
        assert owner is resources.resident
        result = real_acquire(owner)
        assert result is owner and owner.encoder._state == "open"
        events.append("resident-acquired")
        return result

    def release(owner):
        assert owner is resources.resident and owner.encoder._state == "open"
        assert listeners and listeners[0].fileno() == -1
        events.append("resident-release")
        return real_release(owner)

    def lease(*args, **kwargs):
        assert resources.resident.encoder._state == "open"
        leases.append((args, kwargs))
        result = real_lease(*args, **kwargs)
        leases[-1] += (result,)
        return result

    def release_derived(store):
        if (case == "pending-store-close" and store is captures.get("derived")
                and "derived-pending" not in events):
            events.append("derived-pending")
            raise OSError("bounded synthetic temporary close fault")
        return real_close_derived(store)

    def lease_monotonic():
        return end if case == "late-lease" and "original" in events else time.monotonic()

    def select(*args, **kwargs):
        assert events[-2:] == ["derived", "original"]
        assert not resources.pair.original._owner.fds and not resources.pair.derived._owner.fds
        result = real_select(*args, **kwargs)
        selections.append((args, result))
        return result

    def prepare_gateway(*args, **kwargs):
        result = real_gateway(*args, **kwargs)
        gateway_runs.append((args, kwargs, result))
        return result

    def prepare_rerank(*args, **kwargs):
        result = real_rerank(*args, **kwargs)
        rerank_runs.append((args, kwargs, result))
        return result

    def entry_monotonic():
        if (case == "late-gateway" and gateway_runs) or (case == "late-rerank" and rerank_runs):
            return end
        return time.monotonic()

    def observe_policy(reader, *, end):
        result = real_policy(reader, end=end)
        policy_runs.append((reader, end, result))
        return result

    def serve_turn(listener, **kwargs):
        assert resources.pair.original is not kwargs["originals"]
        assert resources.pair.derived is not kwargs["derived"]
        assert kwargs["originals"] is w["d"]["store"] and kwargs["derived"] is w["d"]["derived"]
        assert kwargs["encoder"] is resources.resident.encoder
        if kwargs["encoder"] is not None:
            assert kwargs["encoder"]._state == "open"
        turns.append((listener, kwargs))
        result = real_turn(listener, **kwargs)
        assert result.kind == turn.KIND_SERVED
        if len(turns) == len(peers):
            stop.requested = True
        return result

    def close_listener(listener, failure):
        assert listener is listeners[0]
        if resources.resident.encoder is not None:
            assert resources.resident.encoder._state == "open"
        result = real_listener_close(listener, failure)
        events.append("listener-closed")
        return result

    _observe_rerank_exchange(monkeypatch, startup_rerank.client, fixed_readiness_calls, exchanges)
    monkeypatch.setattr(cfg, "load_config", load)
    monkeypatch.setattr(encoder_input, "load_approved", declaration)
    monkeypatch.setattr(pse.ServingResidentEncoder, "acquire", acquire)
    monkeypatch.setattr(pse.ServingResidentEncoder, "release", release)
    monkeypatch.setattr(startup_lease, "lease_startup_observation", lease)
    monkeypatch.setattr(startup_lease, "time", types.SimpleNamespace(monotonic=lease_monotonic))
    monkeypatch.setattr(derived_store.Store, "close", release_derived)
    monkeypatch.setattr(pss, "configured_online_selection", select)
    monkeypatch.setattr(psg, "prepare_serving_gateway", prepare_gateway)
    monkeypatch.setattr(rsq, "_prepare_retained_rerank_runtime", prepare_rerank)
    monkeypatch.setattr(entry, "time", types.SimpleNamespace(monotonic=entry_monotonic))
    monkeypatch.setattr(psop, "observe_current_serving_policy", observe_policy)
    monkeypatch.setattr(turn, "serve_private_serving_turn", serve_turn)
    monkeypatch.setattr(proc, "_close_listener_once", close_listener)
    _observation_spy(monkeypatch, observations)
    _process_spy(monkeypatch, processes)
    _owner_spy(monkeypatch, ssr, "serve_status_route", direct)
    _owner_spy(monkeypatch, ssr, "serve_connected_status_route", connected)
    before_publication = tree(w["root"])
    with ExitStack() as cleanup:
        def bootstrap(host, port, backlog):
            bootstraps.append((host, port, backlog))
            if case != "spent":
                assert resources.resident.encoder._state == "open"
                assert resources.pair.original._owner.fds == set()
                assert bool(resources.pair.derived._owner.fds) == (case == "pending-store-close")
            listener = real_bootstrap(host, port, backlog)
            cleanup.callback(listener.close)
            listeners.append(listener)
            address = (pol.EXACT_LOOPBACK_HOST, listener.getsockname()[1])
            requests = (_health_head(), _ready_head())
            if case == "ready":
                requests += (_ready_head(),)
            for head in requests:
                peer = cleanup.enter_context(socket.create_connection(address, timeout=5))
                peers.append(peer)
                peer.sendall(head)
            return listener

        monkeypatch.setattr(pol, "bootstrap_private_listener", bootstrap)
        end = time.monotonic() + (-1.0 if case == "spent" else 25.0)
        resources = _startup_resource_form(w["enc_path"], end)
        try:
            outcome = _entry(
                str(fixture), stop, **context, startup_selection=_startup(startup_end=end),
                startup_resources=resources, startup_gateway=startup_gateway,
                startup_rerank=startup_rerank)
            assert type(outcome) is proc.PrivateServingProcessOutcome
            assert (outcome.kind, outcome.reason) == (proc.KIND_STOPPED, None)
            assert bootstraps == [(pol.EXACT_LOOPBACK_HOST, 0, 64)]
            assert len(listeners) == 1 and listeners[0].fileno() == -1
            assert len(loads) == len(processes) == 1 and loads[0][0] == str(fixture)
            loaded = loads[0][1]
            config_roots = loaded.serving_store_roots
            _, process_kwargs, process_result = processes[0]
            assert process_result is outcome and len(turns) == len(peers)
            assert process_kwargs["store_root"] is config_roots.snapshots
            for field in ("originals", "derived", "reader"):
                assert process_kwargs[field] is context[field]
            assert process_kwargs["encoder"] is resources.resident.encoder
            if case == "spent":
                assert events == ["listener-closed"]
                assert not resources.resident._claimed and not resources.pair._claimed
                assert declaration_reads == original_opens == derived_opens == leases == []
                assert observations == []
            else:
                assert events[0] == "resident-acquired"
                assert events[1:3] == (
                    ["derived-pending", "original"] if case == "pending-store-close"
                    else ["derived", "original"])
                assert events[3:] == ["listener-closed", "resident-release"]
                assert declaration_reads == [(str(w["enc_path"]), end)]
                assert declaration_reads[0][1] is end
                assert original_opens == [(config_roots.originals, end)]
                assert derived_opens == [(config_roots.derived, end)]
                assert original_opens[0][1] is derived_opens[0][1] is end
                assert len(leases) == len(observations) == 1
                lease_args = leases[0][0]
                assert lease_args[0] is resources.pair
                assert lease_args[1] is config_roots.originals
                assert lease_args[2] is config_roots.derived
                assert lease_args[3] is context["reader"]
                assert lease_args[4:6] == (
                    context["expected_snapshot_id"], context["expected_generation"])
                assert lease_args[6] is config_roots.snapshots
                observed_args, observed_kwargs, observation = observations[0]
                assert observed_kwargs["end"] is resources.pair.end is resources.resident.end is end
                assert observed_args[0] is context["reader"]
                assert observed_args[3] is resources.pair.original
                assert observed_args[4] is resources.pair.derived
                resident = resources.resident.encoder
                assert lease_args[7] is observed_args[6] is resident
                assert resident._fixed_end is end and resident._state == "closed"
                assert not resources.pair.original._owner.fds
                if case == "pending-store-close":
                    assert len(leases[0]) == 2 and resources.pair.derived._owner.fds
                    resources.pair.release()
                assert not resources.pair.derived._owner.fds
                if case == "refused-observation":
                    assert type(observation) is psop.PrivatePolicyObservationRefusal
                else:
                    assert observation == pss.SnapshotObservation(w["final_id"], GENERATION, True)
                if case == "late-lease":
                    assert type(leases[0][2]) is psop.PrivatePolicyObservationRefusal

            if case in ("ready", "late-gateway", "late-rerank"):
                assert len(selections) == len(gateway_runs) == 1
                select_args, (selection, route) = selections[0]
                assert select_args[0] is loaded and select_args[1] is observations[0][2]
                gateway_args, gateway_kwargs, gateway_result = gateway_runs[0]
                assert gateway_args[0] is loaded.generator
                assert gateway_args[1] is selection and gateway_args[2] is route
                assert gateway_kwargs["end"] is end
                if case == "late-gateway":
                    assert rerank_runs == fixed_readiness_calls == exchanges == []
                else:
                    assert len(rerank_runs) == len(fixed_readiness_calls) == len(exchanges) == 1
                    rerank_args, rerank_kwargs, rerank_result = rerank_runs[0]
                    assert rerank_args[1] is loaded and rerank_kwargs["end"] is end
                    assert rerank_kwargs["expected_epoch"] == selection.policy_epoch
                    assert fixed_readiness_calls[0][0] is end
                    assert rerank_result.worker is fixed_readiness_calls[0][1]
            else:
                assert selections == gateway_runs == rerank_runs == []
                assert fixed_readiness_calls == exchanges == []

            assert effects == encoded == worker_effects.starts == []
            assert tree(w["root"]) == before_publication
            assert direct[0][0][0].envelope.route is hpe.HTTPRouteKind.HEALTH
            if case == "ready":
                assert len(direct) == 3 and connected == []
                assert process_kwargs["selection"] is selection
                assert process_kwargs["snapshot"] is observations[0][2]
                assert process_kwargs["composition"] is rerank_result
                assert process_kwargs["profile"].report is rerank_result.profile
                assert process_kwargs["gateway"] is gateway_result.observation
                assert process_kwargs["generator"] is gateway_result.generator
                ready_routes = direct[1:]
            else:
                assert len(direct) == len(connected) == 1
                for field in (
                    "selection", "snapshot", "gateway", "generator", "composition", "profile"
                ):
                    assert process_kwargs[field] is None
                ready_routes = connected
            assert len(policy_runs) == len(ready_routes)
            for (args, kwargs), (reader, operation_end, result) in zip(
                    ready_routes, policy_runs, strict=True):
                assert args[0].end is kwargs["end"] is operation_end
                assert operation_end != end and reader is context["reader"]
                assert result == pss.PolicyObservation(GENERATION, True)
            if case == "ready":
                assert policy_runs[0][1] < policy_runs[1][1]
            assert _read_all(peers[0]) == _head_bytes(200, hpr.CONTENT_STATUS, 5) + b"alive"
            code, body = (200, b"ready") if case == "ready" else (503, b"unavailable")
            for peer in peers[1:]:
                assert _read_all(peer) == _head_bytes(code, hpr.CONTENT_STATUS, len(body)) + body
        finally:
            for store in (resources.pair.derived, resources.pair.original):
                if store is not None and store._owner.fds:
                    store.close()
            resident = resources.resident.encoder
            if resident is not None and resident._state == "open":
                real_release(resources.resident)


@pytest.mark.parametrize("case", [
    "acquisition-pending", "cleanup-refusal", "process-refusal", "cleanup-interruption",
    "first-interruption", "lease-interruption", "gateway-refusal",
])
def test_owned_startup_resident_preserves_cleanup_phase_and_identity(
        lease_world, tmp_path, monkeypatch, case):  # noqa: F811
    _, fixture, context = _owned_startup_fixture(lease_world, tmp_path)
    acquisition_fault = OSError("bounded synthetic resident acquisition fault")
    cleanup_fault = OSError("bounded synthetic resident cleanup fault")
    first_interruption = KeyboardInterrupt("bounded synthetic process interruption")
    cleanup_interruption = SystemExit("bounded synthetic cleanup interruption")
    events, listeners, closes, releases, processes, leases = [], [], [], [], [], []
    real_bootstrap = pol.bootstrap_private_listener
    real_listener_close = proc._close_listener_once
    real_enter = q.ResidentQueryEncoder.__enter__
    real_close = q.ResidentQueryEncoder.close
    real_release = pse.ServingResidentEncoder.release
    real_observe = psop.observe_startup_snapshot_policy

    def enter(encoder):
        assert encoder is resources.resident.encoder
        result = real_enter(encoder)
        if case == "acquisition-pending":
            raise acquisition_fault
        return result

    def close(encoder):
        if encoder is resources.resident.encoder:
            closes.append(encoder)
            events.append("resident-close")
            if len(closes) == 1:
                if case in ("cleanup-interruption", "first-interruption", "lease-interruption"):
                    raise cleanup_interruption
                raise cleanup_fault
        return real_close(encoder)

    def release(owner):
        assert owner is resources.resident
        releases.append(owner)
        return real_release(owner)

    def bootstrap(host, port, backlog):
        if case in ("gateway-refusal", "lease-interruption"):
            pytest.fail("the bounded startup fault reached application bind")
        listener = real_bootstrap(host, port, backlog)
        listeners.append(listener)
        events.append("listener-open")
        return listener

    def close_listener(listener, failure):
        result = real_listener_close(listener, failure)
        assert listener.fileno() == -1
        events.append("listener-close")
        return result

    def stop():
        if case == "process-refusal":
            raise OSError("bounded synthetic process stop fault")
        if case == "first-interruption":
            raise first_interruption
        return True

    def observe(*args, **kwargs):
        result = real_observe(*args, **kwargs)
        if case == "lease-interruption":
            assert type(result) is pss.SnapshotObservation
            raise first_interruption
        return result

    monkeypatch.setattr(q.ResidentQueryEncoder, "__enter__", enter)
    monkeypatch.setattr(q.ResidentQueryEncoder, "close", close)
    monkeypatch.setattr(pse.ServingResidentEncoder, "release", release)
    monkeypatch.setattr(psop, "observe_startup_snapshot_policy", observe)
    monkeypatch.setattr(pol, "bootstrap_private_listener", bootstrap)
    monkeypatch.setattr(proc, "_close_listener_once", close_listener)
    _process_spy(monkeypatch, processes)
    _owner_spy(monkeypatch, startup_lease, "lease_startup_observation", leases)
    end = time.monotonic() + 25.0
    resources = _startup_resource_form(lease_world["enc_path"], end)
    kwargs = dict(
        **context, startup_selection=_startup(startup_end=end), startup_resources=resources)
    if case == "gateway-refusal":
        kwargs["startup_gateway"] = entry.PrivateServingStartupGateway()

    try:
        if case in ("cleanup-interruption", "first-interruption", "lease-interruption"):
            expected = (cleanup_interruption if case == "cleanup-interruption"
                        else first_interruption)
            with pytest.raises(type(expected)) as caught:
                _entry(str(fixture), stop, **kwargs)
            assert caught.value is expected
            frames = [trace.frame.f_locals for trace in caught.traceback
                      if trace.name == "serve_private_serving_entry"]
            assert len(frames) == 1
            locals_after = frames[0]
            assert all(locals_after[field] is None for field in (
                "startup_resources", "acquired_resident", "startup_encoder", "startup_roots"))
            assert locals_after["originals"] is context["originals"]
            assert locals_after["derived"] is context["derived"]
            assert locals_after["encoder"] is None
        else:
            outcome = _entry(str(fixture), stop, **kwargs)
            if case == "gateway-refusal":
                _fixed_refusal(outcome, str(fixture))
            elif case == "acquisition-pending":
                assert (outcome.kind, outcome.reason) == (proc.KIND_STOPPED, None)
            else:
                assert type(outcome) is proc.PrivateServingProcessOutcome
                assert (outcome.kind, outcome.reason) == (proc.KIND_REFUSED, proc.REASON_RUNTIME)
                assert str(cleanup_fault) not in repr(outcome)
                if case == "process-refusal":
                    assert outcome is processes[0][2]
                else:
                    assert processes[0][2].kind == proc.KIND_STOPPED
        if case == "acquisition-pending":
            assert releases == leases == []
            assert events == ["resident-close", "listener-open", "listener-close"]
            process_kwargs = processes[0][1]
            assert process_kwargs["selection"] is process_kwargs["snapshot"] is None
            assert process_kwargs["encoder"] is None
            assert not resources.pair._claimed
        elif case in ("gateway-refusal", "lease-interruption"):
            assert listeners == processes == []
            assert len(leases) == 1 and releases == [resources.resident]
            assert events == ["resident-close"]
        else:
            assert events == ["listener-open", "listener-close", "resident-close"]
            assert len(leases) == 1 and releases == [resources.resident]
        if case != "acquisition-pending":
            assert resources.pair.original._owner.fds == resources.pair.derived._owner.fds == set()
        resident = resources.resident.encoder
        assert closes == [resident] and resident._state == "open"
        resources.resident.release()
        assert closes == [resident, resident] and resident._state == "closed"
    finally:
        for listener in listeners:
            listener.close()
        resident = resources.resident.encoder
        if resident is not None and resident._state == "open":
            real_close(resident)


# ------------------------------------------------------------------ custody


@pytest.mark.parametrize("case", [
    "foreign-custody",
    "absent-roots",
    "conflicting-snapshot",
    "partial-custody",
])
def test_search_custody_setup_refusals_precede_process_bootstrap(
        monkeypatch, tmp_path, case):
    # The optional caller-held search store custody form: the
    # exact custodian and the exact configured serving-store roots
    # of the one already loaded configuration are re-admitted
    # before any value is read, so a foreign custodian, an absent
    # configured roots block, an uninitialized exact-type
    # custodian and a configured snapshot identity conflicting
    # with the trusted snapshot root each keep the fixed
    # content-free configuration refusal before process
    # bootstrap, with one load, zero process calls and zero
    # closes.
    payload = _fixture_payload()
    if case == "conflicting-snapshot":
        payload["serving_store_roots"] = {
            "originals": "/custody-refusal-o",
            "derived": "/custody-refusal-d",
            "snapshots": "/custody-refusal-snap/nested",
        }
    if case == "partial-custody":
        payload["serving_store_roots"] = {
            "originals": "/custody-refusal-o",
            "derived": "/custody-refusal-d",
            "snapshots": "/custody-refusal-snap",
        }
    fixture = _write_fixture(tmp_path, "entry-custody-refusal.json",
                             payload)
    custody = stores.SearchStoreCustody()
    if case == "foreign-custody":
        custody = object()
    elif case == "partial-custody":
        custody = object.__new__(stores.SearchStoreCustody)
    load_calls = []
    _load_spy(monkeypatch, load_calls)
    process_calls = []
    _process_spy(monkeypatch, process_calls)
    turn_calls = []
    _turn_spy(monkeypatch, turn_calls)
    closes = _counting_close(monkeypatch)
    outcome = _entry(str(fixture), _StopState(),
                     store_root="/custody-refusal-snap",
                     store_custody=custody)
    _fixed_refusal(outcome, str(fixture))
    assert load_calls == [str(fixture)]
    assert process_calls == []
    assert turn_calls == []
    assert closes["close"] == 0


def test_absent_custody_keeps_the_borrowed_form_on_the_retained_path(
        monkeypatch, tmp_path):
    # With the optional custodian absent, the configured
    # serving-store roots stay with the configuration: the
    # retained borrowed path reaches the process with both new
    # forwarding forms absent, and the trusted stop before the
    # first wait keeps the existing stopped account with one
    # owned listener close.
    payload = _fixture_payload()
    payload["serving_store_roots"] = {
        "originals": "/custody-absent-o",
        "derived": "/custody-absent-d",
        "snapshots": "/custody-absent-snap",
    }
    fixture = _write_fixture(tmp_path, "entry-custody-absent.json",
                             payload)
    process_calls = []
    _process_spy(monkeypatch, process_calls)
    closes = _counting_close(monkeypatch)
    stop = _StopState(requested=True)
    outcome = _entry(str(fixture), stop,
                     store_root="/custody-absent-snap")
    assert len(process_calls) == 1
    args, kwargs, forwarded = process_calls[0]
    assert kwargs["store_custody"] is None
    assert kwargs["store_roots"] is None
    assert kwargs["store_root"] == "/custody-absent-snap"
    assert outcome is forwarded
    assert type(outcome) is proc.PrivateServingProcessOutcome
    assert (outcome.kind, outcome.reason) == (proc.KIND_STOPPED, None)
    assert stop.observations == 1
    assert closes["close"] == 1


def test_search_custody_interruption_clears_the_entry_references(
        monkeypatch, tmp_path):
    # The non-Exception interruption of the process under the
    # paired custody form: the entry re-admitted the exact
    # custodian and the exact configured roots of the one loaded
    # configuration into the process, and the interruption
    # preserves its identity across the entry boundary with the
    # new custody references cleared from the entry frame.
    payload = _fixture_payload()
    payload["serving_store_roots"] = {
        "originals": "/custody-interrupt-o",
        "derived": "/custody-interrupt-d",
        "snapshots": "/custody-interrupt-snap",
    }
    fixture = _write_fixture(tmp_path, "entry-custody-interrupt.json",
                             payload)
    loaded = []
    real_load = cfg.load_config

    def load(path):
        value = real_load(path)
        loaded.append(value)
        return value

    monkeypatch.setattr(cfg, "load_config", load)
    custody = stores.SearchStoreCustody()
    answer_custody = stores.AnswerStoreCustody()
    span_custody = stores.RetainedSpanStoreCustody()
    interrupt = KeyboardInterrupt("entry-custody-interruption")

    def process(*args, **kwargs):
        assert kwargs["store_custody"] is custody
        assert kwargs["answer_store_custody"] is answer_custody
        assert kwargs["span_store_custody"] is span_custody
        assert kwargs["store_roots"] is loaded[0].serving_store_roots
        raise interrupt

    monkeypatch.setattr(proc, "serve_private_serving_process", process)
    closes = _counting_close(monkeypatch)
    with pytest.raises(KeyboardInterrupt) as caught:
        _entry(str(fixture), _StopState(),
               store_root="/custody-interrupt-snap",
               store_custody=custody, answer_store_custody=answer_custody,
               span_store_custody=span_custody)
    assert caught.value is interrupt
    assert closes["close"] == 0
    frames = []
    traceback = caught.value.__traceback__
    while traceback is not None:
        frame = traceback.tb_frame
        if frame.f_globals.get("__name__") == entry.__name__:
            frames.append(frame)
        traceback = traceback.tb_next
    assert len(frames) == 1
    assert frames[0].f_locals["store_custody"] is None
    assert frames[0].f_locals["store_roots"] is None
    assert frames[0].f_locals["answer_store_custody"] is None
    assert frames[0].f_locals["span_store_custody"] is None
    assert all(value is not custody and value is not answer_custody and value is not span_custody
               for value in frames[0].f_locals.values())


@pytest.mark.parametrize("case", [
    "foreign", "partial", "foreign-roots", "partial-roots",
    "foreign-reservation", "eligible",
])
def test_search_custody_admission_precedes_owned_startup_work(
        monkeypatch, tmp_path, case):
    # The optional caller-held search store custody form: setup
    # admission nominally precedes any field read and any startup
    # observation, resident or lease acquisition and listener
    # work, so a foreign custodian, an uninitialized exact-type
    # custodian, a foreign or partial configured roots block and a
    # custodian with a foreign reservation each keep the fixed
    # content-free configuration refusal under the eligible
    # resource-armed owned startup form, with one load, zero
    # resident, lease or listener work and zero process or turn
    # calls, while the eligible custodian reaches the resident
    # acquisition witness of that same owned startup.
    payload = _fixture_payload()
    roots = {
        "originals": str(tmp_path / "custody-owned-o"),
        "derived": str(tmp_path / "custody-owned-d"),
        "snapshots": str(tmp_path / "custody-owned-snap"),
    }
    payload["serving_store_roots"] = roots
    fixture = _write_fixture(tmp_path, "entry-custody-owned.json",
                             payload)
    end = time.monotonic() + 15.0
    resources = _startup_resource_form(tmp_path / "synthetic-encoder.json",
                                       end)
    custody = stores.SearchStoreCustody()
    if case == "foreign":
        custody = object()
    elif case == "partial":
        custody = object.__new__(stores.SearchStoreCustody)
    elif case == "foreign-reservation":
        custody._reservation = object()
    resident_calls = []
    startup_calls = []
    bootstrap_calls = []
    load_calls = []
    process_calls = []
    turn_calls = []
    if case in ("foreign-roots", "partial-roots"):
        real_load = cfg.load_config

        def load(config_path):
            config = real_load(config_path)
            load_calls.append(config_path)
            if case == "foreign-roots":
                return config.model_copy(
                    update={"serving_store_roots": object()})
            partial = cfg.ServingStoreRootsConfig.model_construct(
                originals=roots["originals"])
            return config.model_copy(
                update={"serving_store_roots": partial})

        monkeypatch.setattr(cfg, "load_config", load)
    else:
        _load_spy(monkeypatch, load_calls)
    _process_spy(monkeypatch, process_calls)
    _turn_spy(monkeypatch, turn_calls)
    closes = _counting_close(monkeypatch)
    reached = AssertionError("synthetic startup acquisition witness")

    def acquire(owner):
        resident_calls.append(owner)
        raise reached

    def pair_acquire(owner):
        startup_calls.append(owner)
        pytest.fail("custody admission reached the pair acquisition")

    def lease(*args, **kwargs):
        startup_calls.append((args, kwargs))
        pytest.fail("custody admission reached the startup lease")

    def bootstrap(host, port, backlog):
        bootstrap_calls.append((host, port, backlog))
        pytest.fail("custody admission reached the listener work")

    monkeypatch.setattr(pse.ServingResidentEncoder, "acquire", acquire)
    monkeypatch.setattr(stores.ExistingStorePair, "acquire", pair_acquire)
    monkeypatch.setattr(startup_lease, "lease_startup_observation", lease)
    monkeypatch.setattr(pol, "bootstrap_private_listener", bootstrap)
    if case == "eligible":
        with pytest.raises(AssertionError) as caught:
            _entry(str(fixture), _StopState(),
                   startup_selection=_startup(startup_end=end),
                   startup_resources=resources,
                   store_root=roots["snapshots"],
                   store_custody=custody)
        assert caught.value is reached
        assert resident_calls == [resources.resident]
        assert resources.resident.encoder is None
        assert resources.pair.original is None
        assert resources.pair.derived is None
        return
    outcome = _entry(str(fixture), _StopState(),
                     startup_selection=_startup(startup_end=end),
                     startup_resources=resources,
                     store_root=roots["snapshots"],
                     store_custody=custody)
    _fixed_refusal(outcome, str(fixture))
    assert load_calls == [str(fixture)]
    assert resident_calls == []
    assert startup_calls == []
    assert bootstrap_calls == []
    assert process_calls == []
    assert turn_calls == []
    assert closes["close"] == 0
    assert resources.resident.encoder is None
    assert resources.pair.original is None
    assert resources.pair.derived is None
