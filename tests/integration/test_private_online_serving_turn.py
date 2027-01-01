"""Bounded private one-turn serving composition witnesses
(objective 014, PAR-014-PRIVATE-SERVING-TURN-A).

Offline and fully synthetic: every listener is a test-owned IPv4
loopback socket from the exact typed setup, every peer is a real
queued local connection, every head, body, declaration, ceiling,
end and observation is generated here under one exact caller-owned
monotonic end, and the test-side wire emitter is an independent
re-derivation of the reviewed component grammar, so the composed
turn is never its own oracle.  Witnesses the ordinary synthetic
loopback listener observing one successful turn through the normal
connected entry - liveness, unready readiness and one protected
result delivering the existing complete wire bytes, a second
queued peer still available for the next turn, and the listener
remaining usable with its exact original timeout state retained by
the accept owner - the synthetic time observations separating the
listener wait end carried into accept from the accepted operation
end made from the trusted duration and the exact clock sample for
that operation, the same operation end and server-generated request
identity reaching the input, the route, the stage and the delivery,
and a client-supplied identity field carrying no authority at this
boundary.  The bounded witnesses cover the accept timeout and the
refused accept step keeping the fixed content-free refusal with
zero connected operations, the trusted setup fault closing the
provisional peer exactly once before the transfer, the connection
interruption preserving its original identity and recording one
terminal cleanup, and the served turn starting no second accept,
no second delivery and no slot acquisition under the same request.
The retained route and listener witnesses pass in the isolated
local profile on both supported Python versions.  Baseline NOT_RUN.
DHA NONE.
"""

from __future__ import annotations

import dataclasses
import hashlib
import inspect
import json
import os
import socket
import time
from pathlib import Path

import pytest

from slaif_raggedized_helper.private_online_serving_stop import serving_stop_scope
from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import private_policy_capture as capture
from slaif_raggedized_helper import private_policy_payload as payload_install
from slaif_raggedized_helper import private_online_http_response as hpr
from slaif_raggedized_helper import private_online_http_response_delivery as hrd
from slaif_raggedized_helper import private_online_listener as pol
from slaif_raggedized_helper import private_online_revision_binding as prv
from slaif_raggedized_helper import private_online_serving_answer as psoa
from slaif_raggedized_helper import private_online_serving_connection as conn
from slaif_raggedized_helper import private_online_serving_input as psin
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
from slaif_raggedized_helper import source_admission as sa
from slaif_raggedized_helper.schema import fingerprint

MODULE = "slaif_raggedized_helper.private_online_serving_turn"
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
DOC_ID = "doc-1"
DATA = "Synthetic revised original body v1".encode("utf-8")
REVISION_ID = "sha256:" + "0" * 64
OTHER_REVISION_ID = "sha256:" + "1" * 64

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


def _digest(data):
    return hashlib.sha256(data).hexdigest()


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


def _revision_head(revision_id, auth=AUTH, identity=None, following=b""):
    # The client-supplied identity field, where supplied, is the
    # canary that must carry no authority at this boundary.
    fields = [(b"Host", b"synthetic-014")]
    if auth is not None:
        fields.append((b"Authorization", auth))
    if identity is not None:
        fields.append((b"X-Request-Id", identity))
    return _raw_head("GET", "/v1/sources/" + revision_id, fields) + following


def _head_bytes(status, kind, length):
    # The independent head oracle: the exact finite head bytes the
    # reviewed stage must produce.
    return (f"HTTP/1.1 {status} {_PHRASES[status]}\r\n"
            f"Content-Type: {kind}\r\n"
            f"Content-Length: {length}\r\n"
            f"Connection: close\r\n"
            f"\r\n").encode("ascii")


def _refusal_document(status, code, message, request_id):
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


def _turn(listener, accept_end, duration, **deps):
    return turn.serve_private_serving_turn(
        listener, accept_end=accept_end,
        operation_duration_seconds=duration, **_deps(deps))


class _CountingAcceptListener(socket.socket):
    """A real loopback listener taking ownership of an existing
    listener's descriptor so a fixture can count every accept call
    and every settimeout call."""

    def __init__(self, fileno):
        super().__init__(socket.AF_INET, socket.SOCK_STREAM, 0, fileno)
        self.accept_calls = 0
        self.settimeout_calls = 0

    def settimeout(self, value):
        self.settimeout_calls += 1
        return super().settimeout(value)

    def accept(self):
        self.accept_calls += 1
        return super().accept()


class _RestoreFaultListener(_CountingAcceptListener):
    """A loopback listener whose one restoration of the exact
    original timeout state reports an ordinary fault."""

    def __init__(self, fileno):
        super().__init__(fileno)
        self.restore_armed = False

    def settimeout(self, value):
        self.settimeout_calls += 1
        if self.restore_armed and value == 0.75:
            raise OSError("synthetic restore fault")
        return socket.socket.settimeout(self, value)


def _wrap_listener(listener, factory):
    fd = listener.detach()
    return factory(fd)


def _loopback_listener(backlog=64):
    # The exact typed private loopback setup: the literal host
    # primitive, explicit port zero and the bounded backlog.
    return pol.bootstrap_private_listener(
        pol.EXACT_LOOPBACK_HOST, 0, backlog)


def _accept_spy(monkeypatch, record):
    # The reviewed accept owner: every call recorded with its exact
    # arguments before delegating to the real reviewed owner.
    real = pol.accept_private_peer

    def spy(listener, end):
        record.append((listener, end))
        return real(listener, end)

    monkeypatch.setattr(pol, "accept_private_peer", spy)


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


def _stage_spy(monkeypatch, record):
    # The common response stage: every call recorded with its exact
    # arguments before delegating to the real reviewed stage.
    real = psrv.stage_serving_route_response

    def spy(request_id, outcome, **kwargs):
        record.append((request_id, outcome, kwargs))
        return real(request_id, outcome, **kwargs)

    monkeypatch.setattr(psrv, "stage_serving_route_response", spy)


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
    # One route owner: every call recorded before delegating to the
    # real reviewed owner.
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


def _u32(value):
    return value.to_bytes(4, "big")


def _s(text):
    return _u32(len(text.encode("utf-8"))) + text.encode("utf-8")


def encode_principal(principal_id, verifier, operations, corpora=(),
                     versions=(), labels=()):
    # Independent test-side wire framing per the typed component
    # grammar, retained from the reviewed revision suite.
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
        payload, directory=str(root), deadline_ms=30000
    )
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


def _policy_root(tmp_path, name, documents=()):
    # The real current-policy publication: one bounded reader root
    # over the admitted principal and the declared document pairs.
    root, payload = _install_policy(
        tmp_path, name, [_principal()], documents)
    _publish_selection(root, 1, payload)
    return root


def _source(data):
    return sa.parse_manifest(
        json.dumps(
            dict(
                schema_version=1,
                sources=[
                    dict(
                        logical_id=DOC_ID,
                        relative_path="a",
                        display_uri="urn:fixture",
                        corpus=CORPORA[0],
                        access_labels=list(reversed(LABELS)),
                        processing_approved=True,
                        redistribution_rights="prohibited",
                        media_type="text/plain",
                        size=len(data),
                        sha256=hashlib.sha256(data).hexdigest(),
                        title="Synthetic title",
                        language="sl",
                        product="fixture",
                        version=VERSIONS[0],
                        date="2026-01-02",
                        authority="fixture authority",
                    )
                ],
            )
        ).encode()
    ).sources[0]


def _make_binding(tmp_path, data=DATA):
    # The existing private store with one actual approved original
    # over the real creation path; the creation store is closed
    # before the private preparation opens it through the fixed
    # existing-only path, yielding the verified original revision
    # binding.
    root = tmp_path / "input"
    root.mkdir()
    (root / "a").write_bytes(data)
    store = sa.OriginalStore(tmp_path / "store")
    revision = store.admit(root, _source(data))
    store.close()
    binding = prv._prepare_revision_binding_fixed_end(
        str(tmp_path / "store"),
        revision.revision_id,
        read_cap=len(data),
        end=time.monotonic() + 20.0,
    )
    return revision, binding


def _scope_digest(binding):
    # The existing policy digest convention over the exact
    # validated scope mapping of the binding's original provenance
    # Scope.
    scope_value = binding.scope.model_dump(mode="json")
    return fingerprint(
        {"kind": "embedding-source-scope-v1", "scope": scope_value}
    )[7:]


def _documents(binding, pairs):
    return [(binding.scope.document_id, pairs)]


def _expected_document(binding, request_id):
    # The independent four-field metadata document oracle, retained
    # from the reviewed revision suite.
    return json.dumps(
        {
            "request_id": request_id,
            "document_id": binding.scope.document_id,
            "revision_id": binding.revision.revision_id,
            "media_type": binding.revision.source.media_type,
        },
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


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
    for module in (turn, pol, conn, psin, psrv, hrd, hpr):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), \
            "module origin outside assigned worktree"


def test_public_api_surface():
    assert list(turn.__all__) == [
        "TURN_OUTCOME_KINDS",
        "TURN_REFUSAL_REASONS",
        "KIND_SERVED",
        "KIND_REFUSED",
        "REASON_DURATION",
        "REASON_NO_PEER",
        "REASON_ACCEPT_REFUSED",
        "REASON_STOP_AT_HANDOFF",
        "PrivateServingTurnOutcome",
        "serve_private_serving_turn",
    ]
    assert turn.TURN_OUTCOME_KINDS == (turn.KIND_SERVED, turn.KIND_REFUSED)
    assert turn.TURN_REFUSAL_REASONS == (
        turn.REASON_DURATION, turn.REASON_NO_PEER,
        turn.REASON_ACCEPT_REFUSED, turn.REASON_STOP_AT_HANDOFF)
    signature = inspect.signature(turn.serve_private_serving_turn)
    params = list(signature.parameters)
    assert len(params) == 52
    assert params[0] == "listener"
    assert (signature.parameters["listener"].kind
            is inspect.Parameter.POSITIONAL_OR_KEYWORD)
    assert params[1] == "accept_end"
    assert params[2] == "operation_duration_seconds"
    for name in params[1:]:
        assert (signature.parameters[name].kind
                is inspect.Parameter.KEYWORD_ONLY)
    assert signature.parameters["store_custody"].default is None
    assert params[-5:] == [
        "answer_store_custody", "span_store_custody", "page_records", "scan_profile",
        "stop_at_handoff",
    ]
    assert signature.parameters["stop_at_handoff"].default is None
    assert signature.parameters["answer_store_custody"].default is None
    assert signature.parameters["span_store_custody"].default is None
    assert signature.parameters["page_records"].default is None
    assert signature.parameters["scan_profile"].default is None
    assert signature.parameters["store_roots"].default is None
    connection = conn.OnlineServingConnectionOutcome(
        conn.KIND_COMPLETE, None)
    served = turn.PrivateServingTurnOutcome(turn.KIND_SERVED, None,
                                            connection)
    refused = turn.PrivateServingTurnOutcome(
        turn.KIND_REFUSED, turn.REASON_NO_PEER, None)
    for value in (served, refused):
        assert dataclasses.is_dataclass(value)
        with pytest.raises(dataclasses.FrozenInstanceError):
            value.kind = "other"
        assert not hasattr(value, "__dict__")
        assert repr(value) == "PrivateServingTurnOutcome(<redacted>)"
    with pytest.raises(ValueError):
        turn.PrivateServingTurnOutcome(
            turn.KIND_SERVED, "canary-foreign", connection)
    with pytest.raises(ValueError):
        turn.PrivateServingTurnOutcome(turn.KIND_SERVED, None, None)
    with pytest.raises(ValueError):
        turn.PrivateServingTurnOutcome(turn.KIND_SERVED, None, "x")
    with pytest.raises(ValueError):
        turn.PrivateServingTurnOutcome("other", None, None)
    with pytest.raises(ValueError):
        turn.PrivateServingTurnOutcome(
            turn.KIND_REFUSED, "canary-foreign", None)
    with pytest.raises(ValueError):
        turn.PrivateServingTurnOutcome(turn.KIND_REFUSED, None, None)
    with pytest.raises(ValueError):
        turn.PrivateServingTurnOutcome(
            turn.KIND_REFUSED, turn.REASON_NO_PEER, connection)


def test_outcome_keeps_the_exact_string_primitives():
    # The bounded account validates the exact string primitives
    # and branches on the canonical kind values: a content-equal
    # kind with different object identity keeps the served class's
    # fixed no-reason rule and the refused class's fixed reason
    # rule, and no non-string kind or reason is ever admitted.
    served_kind = bytes("served", "ascii").decode("ascii")
    refused_kind = bytes("refused", "ascii").decode("ascii")
    assert served_kind == turn.KIND_SERVED
    assert served_kind is not turn.KIND_SERVED
    assert refused_kind == turn.KIND_REFUSED
    assert refused_kind is not turn.KIND_REFUSED
    connection = conn.OnlineServingConnectionOutcome(
        conn.KIND_COMPLETE, None)
    outcome = turn.PrivateServingTurnOutcome(
        served_kind, None, connection)
    assert outcome.kind == turn.KIND_SERVED
    assert outcome.reason is None
    refused = turn.PrivateServingTurnOutcome(
        refused_kind, turn.REASON_NO_PEER, None)
    assert refused.kind == turn.KIND_REFUSED
    assert refused.reason == turn.REASON_NO_PEER
    with pytest.raises(ValueError):
        turn.PrivateServingTurnOutcome(5, None, None)
    with pytest.raises(ValueError):
        turn.PrivateServingTurnOutcome(None, None, None)
    with pytest.raises(ValueError):
        turn.PrivateServingTurnOutcome(b"x", None, None)
    with pytest.raises(ValueError):
        turn.PrivateServingTurnOutcome(turn.KIND_REFUSED, 5, None)
    with pytest.raises(ValueError):
        turn.PrivateServingTurnOutcome(turn.KIND_REFUSED, b"x", None)


def test_turn_performs_no_foreign_machinery():
    # The turn is bounded: no transport, model, listener or second
    # parser machinery enters the module; the one owned peer
    # cleanup keeps the exact reviewed close.
    source = inspect.getsource(turn)
    for token in ("threading", "subprocess", "urllib", "http.client",
                  "requests", "signal", "listen(", "socket.socket(",
                  "bind(", "accept("):
        assert token not in source, \
            "turn gained " + token + " machinery"


class _RecordingAcceptListener(_CountingAcceptListener):
    """A loopback listener that also records every accepted peer
    for the handoff witnesses."""

    def __init__(self, fileno, peers):
        super().__init__(fileno)
        self.peers = peers

    def accept(self):
        peer, address = super().accept()
        self.peers.append(peer)
        return peer, address


@pytest.mark.parametrize("case", ["missing", "clear", "stopped", "close-error", "interrupted"])
def test_checked_stop_observes_provisional_peer_before_operation(monkeypatch, case):
    connections, peers, closes, ids = [], [], [], []
    _connection_spy(monkeypatch, connections)
    actual_accept = pol.accept_private_peer
    actual_close = socket.socket.close
    actual_uuid = turn.uuid.uuid4
    interrupt = KeyboardInterrupt("synthetic handoff close interruption")

    def accept(listener, end):
        result = actual_accept(listener, end)
        if result.peer is not None:
            peers.append(result.peer)
            if case not in ("clear", "missing"):
                latch.latch(None, None)
        return result

    def close(socket_owner):
        if peers and socket_owner is peers[0]:
            closes.append(socket_owner)
            actual_close(socket_owner)
            if case == "close-error":
                raise OSError("synthetic handoff close fault")
            if case == "interrupted":
                raise interrupt
        else:
            actual_close(socket_owner)

    def allocate():
        if case == "clear":
            latch.latch(None, None)
        result = actual_uuid()
        ids.append(result)
        return result

    with serving_stop_scope() as latch, _loopback_listener() as listener:
        with socket.create_connection(
            (pol.EXACT_LOOPBACK_HOST, listener.getsockname()[1]), timeout=5,
        ) as client:
            if case in ("missing", "clear"):
                client.sendall(_health_head())
            monkeypatch.setattr(pol, "accept_private_peer", accept)
            monkeypatch.setattr(socket.socket, "close", close)
            monkeypatch.setattr(turn.uuid, "uuid4", allocate)
            kwargs = {} if case == "missing" else {"stop_at_handoff": latch}
            if case == "interrupted":
                with pytest.raises(KeyboardInterrupt) as caught:
                    _turn(listener, _end(), 1.0, **kwargs)
                assert caught.value is interrupt
            else:
                result = _turn(listener, _end(), 1.0, **kwargs)
                if case in ("missing", "clear"):
                    assert result.kind == turn.KIND_SERVED
                    assert result.connection.kind == conn.KIND_COMPLETE
                    assert len(ids) == len(connections) == 1
                else:
                    assert (result.kind, result.reason, result.connection) == (
                        turn.KIND_REFUSED, turn.REASON_STOP_AT_HANDOFF, None,
                    )
            if case not in ("missing", "clear"):
                assert ids == connections == []
                assert _read_all(client) == b""
            (peer,) = peers
            assert closes == [peer] and peer.fileno() == -1
            assert listener.fileno() >= 0


def test_foreign_handoff_callback_is_refused_before_accept(monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail("the turn reached accept or called a foreign handoff callback")

    monkeypatch.setattr(pol, "accept_private_peer", unexpected)
    result = _turn(None, _end(), 1.0, stop_at_handoff=unexpected)
    assert (result.kind, result.reason, result.connection) == (
        turn.KIND_REFUSED, turn.REASON_ACCEPT_REFUSED, None,
    )


def test_process_stops_after_checked_peer_withdrawal(monkeypatch):
    from test_private_online_serving_process import _process

    waits, peers = [], []
    actual_accept = pol.accept_private_peer

    def accept(listener, end):
        waits.append(end)
        accepted = actual_accept(listener, end)
        peers.append(accepted.peer)
        latch.latch(None, None)
        return accepted

    def unexpected(*args, **kwargs):
        pytest.fail("the stopped process handed off the provisional peer")

    with serving_stop_scope() as latch, _loopback_listener() as listener:
        with socket.create_connection(
            (pol.EXACT_LOOPBACK_HOST, listener.getsockname()[1]), timeout=5,
        ) as client:
            monkeypatch.setattr(pol, "bootstrap_private_listener", lambda *args: listener)
            monkeypatch.setattr(pol, "accept_private_peer", accept)
            monkeypatch.setattr(conn, "serve_online_serving_connection", unexpected)
            result = _process(pol.EXACT_LOOPBACK_HOST, 0, 64, 0.5, 1.0, latch)
            assert result.kind == "stopped" and result.reason is None
            assert len(waits) == 1
            (peer,) = peers
            assert peer.fileno() == listener.fileno() == -1
            assert _read_all(client) == b""


@pytest.mark.parametrize("checked", [False, True], ids=["custom-callback", "clear-latch"])
def test_process_refuses_unmatched_handoff_stop_account(monkeypatch, checked):
    from test_private_online_serving_process import _process, proc

    polls, turns = [], []

    def check_stop():
        polls.append(None)
        return False

    def reported_stop(listener, **options):
        turns.append(options)
        return turn.PrivateServingTurnOutcome(turn.KIND_REFUSED, turn.REASON_STOP_AT_HANDOFF, None)

    with serving_stop_scope() as latch, _loopback_listener() as listener:
        monkeypatch.setattr(pol, "bootstrap_private_listener", lambda *args: listener)
        monkeypatch.setattr(turn, "serve_private_serving_turn", reported_stop)
        result = _process(
            pol.EXACT_LOOPBACK_HOST, 0, 64, 0.5, 1.0, latch if checked else check_stop,
        )
        assert (result.kind, result.reason) == (proc.KIND_REFUSED, proc.REASON_RUNTIME)
        (options,) = turns
        if checked:
            assert options["stop_at_handoff"] is latch and not latch()
            assert polls == []
        else:
            assert "stop_at_handoff" not in options and polls == [None]
        assert listener.fileno() == -1


# ------------------------------------------------------------------- loopback


def test_real_loopback_turn_delivers_liveness_and_keeps_the_second_peer_available(
        monkeypatch):
    # The exact typed loopback setup observes one successful
    # listener turn through the normal connected entry: the exact
    # bounded OK liveness wire bytes, the one accepted peer
    # reaching the connected owner, one status work item, and the
    # second queued peer still available for the next turn while
    # the listener remains usable with its exact original timeout
    # state.
    counts = _work_counters(monkeypatch)
    stage_calls = []
    _http_stage_spy(monkeypatch, stage_calls)
    delivery_calls = []
    _delivery_spy(monkeypatch, delivery_calls)
    calls = _zero_owner_work(monkeypatch)
    peers = []
    owner = _loopback_listener()
    wrapper = _wrap_listener(
        owner, lambda fileno: _RecordingAcceptListener(fileno, peers))
    wrapper.settimeout(1.25)
    owner.close()
    client_one = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, wrapper.getsockname()[1]), timeout=5)
    client_two = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, wrapper.getsockname()[1]), timeout=5)
    client_one.sendall(_health_head())
    closes = _counting_close(monkeypatch)
    outcome = _turn(wrapper, _end(), 1.0)
    assert outcome.kind == turn.KIND_SERVED
    assert outcome.reason is None
    assert outcome.connection.kind == conn.KIND_COMPLETE
    wire = _head_bytes(200, hpr.CONTENT_STATUS, 5) + b"alive"
    assert _read_all(client_one) == wire
    assert wrapper.accept_calls == 1
    assert len(peers) == 1
    assert counts == {"liveness": 1, "readiness": 0}
    assert len(calls["status"]) == 1
    status_kwargs = calls["status"][0][1]
    assert status_kwargs["body_cap_bytes"] == CAP
    for name in ("search", "answer", "span", "revision"):
        assert calls[name] == []
    assert len(stage_calls) == 1
    status, kind, body, kwargs = stage_calls[0]
    assert status == 200
    assert kind == hpr.CONTENT_STATUS
    assert body == "alive"
    assert kwargs["end"] is status_kwargs["end"]
    assert kwargs["body_cap_bytes"] == CAP
    assert len(delivery_calls) == 1
    staged, stream, kwargs = delivery_calls[0]
    assert type(staged) is hpr.HTTPResponseStaged
    assert staged.body == b"alive"
    assert stream is peers[0]
    assert kwargs["end"] is status_kwargs["end"]
    assert kwargs["send_chunk_bytes"] == CHUNK
    assert closes["close"] == 1
    client_two.sendall(_health_head())
    outcome = _turn(wrapper, _end(), 1.0)
    assert outcome.kind == turn.KIND_SERVED
    assert _read_all(client_two) == wire
    assert wrapper.accept_calls == 2
    assert len(delivery_calls) == 2
    assert delivery_calls[1][1] is peers[1]
    assert closes["close"] == 2
    assert wrapper.gettimeout() == 1.25
    assert wrapper.fileno() >= 0
    assert wrapper.getsockopt(socket.SOL_SOCKET, socket.SO_ACCEPTCONN)
    client_one.close()
    client_two.close()
    wrapper.close()


def test_real_loopback_turn_delivers_unready_readiness_over_plain_facts(
        monkeypatch):
    # The real loopback turn over the plain serving-owner facts
    # keeps the fixed unavailable readiness status: one readiness
    # work item, no liveness work item, the exact bounded 503
    # response and one owned close.
    counts = _work_counters(monkeypatch)
    selection, facts = _plain_facts()
    peers = []
    owner = _loopback_listener()
    wrapper = _wrap_listener(
        owner, lambda fileno: _RecordingAcceptListener(fileno, peers))
    wrapper.settimeout(1.25)
    owner.close()
    client = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, wrapper.getsockname()[1]), timeout=5)
    client.sendall(_ready_head())
    closes = _counting_close(monkeypatch)
    outcome = _turn(
        wrapper, _end(), 1.0, selection=selection,
        snapshot=facts["snapshot"], status_policy=facts["policy"],
        gateway=facts["gateway"], profile=facts["profile"])
    assert outcome.kind == turn.KIND_SERVED
    assert outcome.reason is None
    wire = _head_bytes(503, hpr.CONTENT_STATUS, 11) + b"unavailable"
    assert _read_all(client) == wire
    assert counts == {"liveness": 0, "readiness": 1}
    assert wrapper.accept_calls == 1
    assert closes["close"] == 1
    assert wrapper.fileno() >= 0
    client.close()
    wrapper.close()


def test_real_loopback_turn_delivers_the_protected_result_document(
        tmp_path, monkeypatch):
    # The real store binding, the real current-policy publication
    # and the genuine body-free document-revision input reach the
    # protected metadata document through one listener turn: the
    # exact four-field JSON document carrying the server-generated
    # request identity, no supplied or original data bytes, and one
    # owned close.
    revision, binding = _make_binding(tmp_path)
    root = _policy_root(
        tmp_path, "policy",
        _documents(binding,
                   [(revision.revision_id, _scope_digest(binding))]))
    reader = capture.PolicyCaptureReader(str(root))
    peers = []
    owner = _loopback_listener()
    wrapper = _wrap_listener(
        owner, lambda fileno: _RecordingAcceptListener(fileno, peers))
    wrapper.settimeout(1.25)
    owner.close()
    client = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, wrapper.getsockname()[1]), timeout=5)
    client.sendall(_revision_head(revision.revision_id))
    closes = _counting_close(monkeypatch)
    outcome = _turn(
        wrapper, _end(), 1.0, reader=reader,
        revision_bindings={revision.revision_id: binding})
    assert outcome.kind == turn.KIND_SERVED
    assert outcome.reason is None
    assert outcome.connection.kind == conn.KIND_COMPLETE
    wire = _read_all(client)
    head, body = wire.split(b"\r\n\r\n", 1)
    lines = head.decode("ascii").split("\r\n")
    assert lines[0] == "HTTP/1.1 200 OK"
    assert "Content-Type: " + hpr.CONTENT_JSON in lines
    length = int(next(line.split(": ", 1)[1] for line in lines
                      if line.startswith("Content-Length: ")))
    assert length == len(body)
    identity = json.loads(body)["request_id"]
    assert body == _expected_document(binding, identity)
    assert SUPPLIED not in body
    assert DATA not in body
    assert wrapper.accept_calls == 1
    assert closes["close"] == 1
    client.close()
    wrapper.close()


def test_synthetic_clock_separates_the_listener_wait_from_the_operation_time(
        monkeypatch, tmp_path):
    # The synthetic clock observations keep the listener wait end
    # carried into the accept separate from the accepted operation
    # end made from the trusted duration and the exact clock sample
    # for that operation: the same operation end and the
    # server-generated request identity reach the input, the route,
    # the stage and the delivery, and the client-supplied identity
    # field carries no authority at this boundary.
    root = _policy_root(tmp_path, "policy")
    reader = capture.PolicyCaptureReader(str(root))
    clock = {"t": 100.0}
    monkeypatch.setattr(turn.time, "monotonic", lambda: clock["t"])
    accept_calls = []
    _accept_spy(monkeypatch, accept_calls)
    input_calls = []
    _input_spy(monkeypatch, input_calls)
    route_calls = []
    _owner_spy(monkeypatch, sso, "route_online_serving_revision",
               route_calls)
    stage_calls = []
    _stage_spy(monkeypatch, stage_calls)
    delivery_calls = []
    _delivery_spy(monkeypatch, delivery_calls)
    peers = []
    owner = _loopback_listener()
    wrapper = _wrap_listener(
        owner, lambda fileno: _RecordingAcceptListener(fileno, peers))
    wrapper.settimeout(1.25)
    owner.close()
    client = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, wrapper.getsockname()[1]), timeout=5)
    client.sendall(_revision_head(
        OTHER_REVISION_ID, identity=b"client-identity-canary"))
    closes = _counting_close(monkeypatch)
    wait_end = 103.0
    outcome = _turn(wrapper, wait_end, 0.5, reader=reader,
                    revision_bindings={})
    assert outcome.kind == turn.KIND_SERVED
    assert outcome.reason is None
    assert outcome.connection.kind == conn.KIND_COMPLETE
    assert len(accept_calls) == 1
    assert accept_calls[0][0] is wrapper
    assert accept_calls[0][1] is wait_end
    assert len(input_calls) == 1
    input_kwargs = input_calls[0][1]
    operation_end = input_kwargs["end"]
    assert operation_end == 100.5
    assert operation_end is not wait_end
    request_id = input_kwargs["request_id"]
    assert len(request_id) == 32
    assert request_id == request_id.lower()
    assert all(ch in "0123456789abcdef" for ch in request_id)
    assert len(route_calls) == 1
    route_kwargs = route_calls[0][1]
    assert route_kwargs["request_id"] == request_id
    assert route_kwargs["end"] is operation_end
    assert len(stage_calls) == 1
    assert stage_calls[0][0] == request_id
    assert stage_calls[0][2]["end"] is operation_end
    assert len(delivery_calls) == 1
    assert delivery_calls[0][2]["end"] is operation_end
    document = _refusal_document(
        404, "source-unavailable", "resource unavailable", request_id)
    wire = _read_all(client)
    head, body = wire.split(b"\r\n\r\n", 1)
    assert head.startswith(b"HTTP/1.1 404 Not Found\r\n")
    assert body == document
    assert b"client-identity-canary" not in wire
    assert closes["close"] == 1
    client.close()
    wrapper.close()


# -------------------------------------------------------------------- refusal


def test_accept_timeout_refuses_with_zero_connected_operations(monkeypatch):
    # The fixed timeout result with no queued peer: the turn keeps
    # the one fixed content-free refusal with zero connected
    # operations, no accept call after the readiness wait, and the
    # listener usable under its exact original timeout state.
    connection_calls = []
    _connection_spy(monkeypatch, connection_calls)
    input_calls = []
    _input_spy(monkeypatch, input_calls)
    owner = _loopback_listener()
    wrapper = _wrap_listener(owner, _CountingAcceptListener)
    wrapper.settimeout(0.75)
    owner.close()
    closes = _counting_close(monkeypatch)
    outcome = _turn(wrapper, time.monotonic() + 0.2, 1.0)
    assert outcome.kind == turn.KIND_REFUSED
    assert outcome.reason == turn.REASON_NO_PEER
    assert outcome.connection is None
    assert connection_calls == []
    assert input_calls == []
    assert wrapper.accept_calls == 0
    assert wrapper.gettimeout() == 0.75
    assert wrapper.fileno() >= 0
    assert wrapper.getsockopt(socket.SOL_SOCKET, socket.SO_ACCEPTCONN)
    assert closes["close"] == 0
    wrapper.close()


def test_nominal_timeout_account_keeps_zero_connected_operations(monkeypatch):
    # The fixed timeout result, admitted by value: a content-equal
    # distinct token keeps the turn refused with no peer and zero
    # connected operations.
    timeout = pol.PEER_ACCEPT_TIMEOUT.encode().decode()
    assert timeout == pol.PEER_ACCEPT_TIMEOUT
    assert timeout is not pol.PEER_ACCEPT_TIMEOUT
    monkeypatch.setattr(
        pol, "accept_private_peer",
        lambda *args: pol.PrivatePeerAcceptResult(timeout, None))
    connection_calls = []
    _connection_spy(monkeypatch, connection_calls)
    input_calls = []
    _input_spy(monkeypatch, input_calls)
    owner = _loopback_listener()
    wrapper = _wrap_listener(owner, _CountingAcceptListener)
    owner.close()
    closes = _counting_close(monkeypatch)
    outcome = _turn(wrapper, _end(), 1.0)
    assert outcome.kind == turn.KIND_REFUSED
    assert outcome.reason == turn.REASON_NO_PEER
    assert outcome.connection is None
    assert connection_calls == []
    assert input_calls == []
    assert closes["close"] == 0
    wrapper.close()


@pytest.mark.parametrize("accept_end", ["soon", True, 5,
                                        float("inf"), float("nan"),
                                        None])
def test_malformed_accept_end_refuses_before_any_wait(monkeypatch,
                                                      accept_end):
    # The accept owner re-admits the separate trusted accept end
    # field for field: any foreign end keeps the fixed content-free
    # refusal before any wait and with no timeout mutation.
    accept_calls = []
    _accept_spy(monkeypatch, accept_calls)
    connection_calls = []
    _connection_spy(monkeypatch, connection_calls)
    owner = _loopback_listener()
    wrapper = _wrap_listener(owner, _CountingAcceptListener)
    owner.close()
    outcome = _turn(wrapper, accept_end, 1.0)
    assert outcome.kind == turn.KIND_REFUSED
    assert outcome.reason == turn.REASON_ACCEPT_REFUSED
    assert outcome.connection is None
    assert len(accept_calls) == 1
    assert accept_calls[0][1] is accept_end
    assert connection_calls == []
    assert wrapper.settimeout_calls == 0
    assert wrapper.gettimeout() is None
    assert wrapper.fileno() >= 0
    wrapper.close()


def test_spent_accept_end_refuses_before_any_wait(monkeypatch):
    # An absolute end that has already been spent keeps the fixed
    # content-free refusal before any wait and with no timeout
    # mutation.
    accept_calls = []
    _accept_spy(monkeypatch, accept_calls)
    connection_calls = []
    _connection_spy(monkeypatch, connection_calls)
    owner = _loopback_listener()
    wrapper = _wrap_listener(owner, _CountingAcceptListener)
    owner.close()
    outcome = _turn(wrapper, time.monotonic() - 1.0, 1.0)
    assert outcome.kind == turn.KIND_REFUSED
    assert outcome.reason == turn.REASON_ACCEPT_REFUSED
    assert outcome.connection is None
    assert len(accept_calls) == 1
    assert connection_calls == []
    assert wrapper.settimeout_calls == 0
    assert wrapper.gettimeout() is None
    assert wrapper.fileno() >= 0
    wrapper.close()


@pytest.mark.parametrize("duration", [0.0, -1.0, "5.0", 5,
                                      float("inf"), float("nan"),
                                      None])
def test_malformed_duration_refuses_before_any_wait(monkeypatch,
                                                    duration):
    # The trusted operation duration is admitted as the exact
    # positive finite float before any work: no accept, no wait and
    # no timeout mutation.
    accept_calls = []
    _accept_spy(monkeypatch, accept_calls)
    connection_calls = []
    _connection_spy(monkeypatch, connection_calls)
    owner = _loopback_listener()
    wrapper = _wrap_listener(owner, _CountingAcceptListener)
    owner.close()
    outcome = _turn(wrapper, _end(), duration)
    assert outcome.kind == turn.KIND_REFUSED
    assert outcome.reason == turn.REASON_DURATION
    assert outcome.connection is None
    assert accept_calls == []
    assert connection_calls == []
    assert wrapper.settimeout_calls == 0
    assert wrapper.gettimeout() is None
    wrapper.close()


def test_ordinary_setup_fault_keeps_the_fixed_account_after_one_owned_close(
        monkeypatch):
    # The ordinary trusted setup fault under the provisional peer:
    # the accepted socket is closed exactly once by the turn, the
    # fault carries no authority over the turn account, which holds
    # the one fixed content-free refusal.
    def setup_fault():
        raise OSError("synthetic non-authoritative setup marker")

    monkeypatch.setattr(turn.uuid, "uuid4", setup_fault)
    connection_calls = []
    _connection_spy(monkeypatch, connection_calls)
    input_calls = []
    _input_spy(monkeypatch, input_calls)
    peers = []
    owner = _loopback_listener()
    wrapper = _wrap_listener(
        owner, lambda fileno: _RecordingAcceptListener(fileno, peers))
    owner.close()
    client = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, wrapper.getsockname()[1]), timeout=5)
    client.sendall(_health_head())
    closes = _counting_close(monkeypatch)
    outcome = _turn(wrapper, _end(), 1.0)
    assert outcome.kind == turn.KIND_REFUSED
    assert outcome.reason == turn.REASON_ACCEPT_REFUSED
    assert outcome.connection is None
    assert connection_calls == []
    assert input_calls == []
    assert len(peers) == 1
    assert peers[0].fileno() == -1
    assert closes["close"] == 1
    assert wrapper.accept_calls == 1
    assert wrapper.fileno() >= 0
    client.close()
    wrapper.close()


def test_setup_interruption_preserves_its_identity_after_one_owned_close(
        monkeypatch):
    # The non-Exception interruption of the trusted setup under the
    # provisional peer: the accepted socket is closed exactly once
    # and the original interruption identity propagates across the
    # owned cleanup.
    interrupt = KeyboardInterrupt("turn-setup-interruption")

    def setup_interrupt():
        raise interrupt

    monkeypatch.setattr(turn.uuid, "uuid4", setup_interrupt)
    connection_calls = []
    _connection_spy(monkeypatch, connection_calls)
    input_calls = []
    _input_spy(monkeypatch, input_calls)
    peers = []
    owner = _loopback_listener()
    wrapper = _wrap_listener(
        owner, lambda fileno: _RecordingAcceptListener(fileno, peers))
    owner.close()
    client = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, wrapper.getsockname()[1]), timeout=5)
    client.sendall(_health_head())
    closes = _counting_close(monkeypatch)
    with pytest.raises(KeyboardInterrupt) as excinfo:
        _turn(wrapper, _end(), 1.0)
    assert excinfo.value is interrupt
    assert connection_calls == []
    assert input_calls == []
    assert len(peers) == 1
    assert peers[0].fileno() == -1
    assert closes["close"] == 1
    assert wrapper.accept_calls == 1
    assert wrapper.fileno() >= 0
    client.close()
    wrapper.close()


def test_trusted_setup_fault_closes_the_provisional_peer_once_before_transfer(
        monkeypatch):
    # The accept owner's ordinary restore fault after the accept:
    # the provisional peer is withheld and closed exactly once by
    # the accept owner, the turn keeps its one fixed content-free
    # refusal with zero connected operations, and the listener stays
    # caller-owned.
    connection_calls = []
    _connection_spy(monkeypatch, connection_calls)
    input_calls = []
    _input_spy(monkeypatch, input_calls)
    owner = _loopback_listener()
    wrapper = _wrap_listener(owner, _RestoreFaultListener)
    wrapper.settimeout(0.75)
    wrapper.restore_armed = True
    owner.close()
    client = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, wrapper.getsockname()[1]), timeout=5)
    client.sendall(_health_head())
    closes = _counting_close(monkeypatch)
    outcome = _turn(wrapper, _end(), 1.0)
    assert outcome.kind == turn.KIND_REFUSED
    assert outcome.reason == turn.REASON_ACCEPT_REFUSED
    assert outcome.connection is None
    assert connection_calls == []
    assert input_calls == []
    assert wrapper.accept_calls == 1
    assert closes["close"] == 1
    assert wrapper.fileno() >= 0
    client.close()
    wrapper.close()


def test_connection_interruption_preserves_the_original_identity_and_one_terminal_cleanup(
        monkeypatch):
    # The non-Exception interruption inside the connected owner:
    # the original identity propagates across the one terminal
    # cleanup, no stage or delivery runs, and the listener stays
    # caller-owned.
    interrupt = KeyboardInterrupt("turn-connection-interruption")

    def interrupting():
        raise interrupt

    monkeypatch.setattr(pss, "project_liveness", interrupting)
    stage_calls = []
    _http_stage_spy(monkeypatch, stage_calls)
    delivery_calls = []
    _delivery_spy(monkeypatch, delivery_calls)
    owner = _loopback_listener()
    wrapper = _wrap_listener(owner, _CountingAcceptListener)
    wrapper.settimeout(1.25)
    owner.close()
    client = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, wrapper.getsockname()[1]), timeout=5)
    client.sendall(_health_head())
    closes = _counting_close(monkeypatch)
    with pytest.raises(KeyboardInterrupt) as excinfo:
        _turn(wrapper, _end(), 1.0)
    assert excinfo.value is interrupt
    assert stage_calls == []
    assert delivery_calls == []
    assert closes["close"] == 1
    assert wrapper.accept_calls == 1
    assert wrapper.fileno() >= 0
    client.close()
    wrapper.close()


def test_served_turn_starts_no_second_accept_delivery_or_slot_acquisition(
        monkeypatch):
    # The served turn keeps the one-accept, one-delivery shape: no
    # second accept, no second delivery, no operation slot
    # acquisition under the same request, and no work in the route
    # owners other than the one status projection.
    counts = _work_counters(monkeypatch)
    slot_calls = []
    _owner_spy(monkeypatch, sots, "admit_serving_operation", slot_calls)
    stage_calls = []
    _http_stage_spy(monkeypatch, stage_calls)
    delivery_calls = []
    _delivery_spy(monkeypatch, delivery_calls)
    calls = _zero_owner_work(monkeypatch)
    owner = _loopback_listener()
    wrapper = _wrap_listener(owner, _CountingAcceptListener)
    wrapper.settimeout(1.25)
    owner.close()
    client = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, wrapper.getsockname()[1]), timeout=5)
    client.sendall(_health_head())
    outcome = _turn(wrapper, _end(), 1.0)
    assert outcome.kind == turn.KIND_SERVED
    assert outcome.connection.kind == conn.KIND_COMPLETE
    wire = _head_bytes(200, hpr.CONTENT_STATUS, 5) + b"alive"
    assert _read_all(client) == wire
    assert wrapper.accept_calls == 1
    assert len(stage_calls) == 1
    assert len(delivery_calls) == 1
    assert slot_calls == []
    assert counts == {"liveness": 1, "readiness": 0}
    assert len(calls["status"]) == 1
    for name in ("search", "answer", "span", "revision"):
        assert calls[name] == []
    client.close()
    wrapper.close()


# ------------------------------------------------------------------ custody


@pytest.mark.parametrize("form", ["paired", "absent"])
def test_custody_pair_forwards_to_the_connected_entry(monkeypatch, form):
    # The optional paired caller-held custody and its exact typed
    # serving-store roots reach the connected entry unchanged, and
    # the absent form keeps the existing borrowed call shape with
    # both new forwarding forms absent: one served health turn
    # over the real loopback listener and the existing response
    # bytes.
    custody = stores.SearchStoreCustody() if form == "paired" else None
    answer_custody = stores.AnswerStoreCustody() if form == "paired" else None
    span_custody = stores.RetainedSpanStoreCustody() if form == "paired" else None
    roots = None
    if form == "paired":
        roots = cfg.ServingStoreRootsConfig(
            originals="/turn-custody-o", derived="/turn-custody-d",
            snapshots="/turn-custody-snap")
    owner = _loopback_listener()
    wrapper = _wrap_listener(owner, _CountingAcceptListener)
    wrapper.settimeout(1.25)
    owner.close()
    client = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, wrapper.getsockname()[1]), timeout=5)
    client.sendall(_health_head())
    calls = []
    _connection_spy(monkeypatch, calls)
    outcome = _turn(wrapper, _end(), 1.0,
                    store_custody=custody, store_roots=roots,
                    answer_store_custody=answer_custody, span_store_custody=span_custody)
    assert outcome.kind == turn.KIND_SERVED
    assert outcome.connection.kind == conn.KIND_COMPLETE
    assert len(calls) == 1
    assert calls[0][1]["store_custody"] is custody
    assert calls[0][1]["answer_store_custody"] is answer_custody
    assert calls[0][1]["span_store_custody"] is span_custody
    assert calls[0][1]["store_roots"] is roots
    wire = _head_bytes(200, hpr.CONTENT_STATUS, 5) + b"alive"
    assert _read_all(client) == wire
    client.close()
    wrapper.close()


def test_custody_interruption_clears_the_turn_references(monkeypatch):
    # The non-Exception interruption inside the connected owner
    # under the paired custody form: the original identity
    # propagates across the one terminal cleanup with the new
    # custody references cleared from the turn frame and the
    # listener kept caller-owned.
    custody = stores.SearchStoreCustody()
    answer_custody = stores.AnswerStoreCustody()
    span_custody = stores.RetainedSpanStoreCustody()
    roots = cfg.ServingStoreRootsConfig(
        originals="/turn-custody-i-o",
        derived="/turn-custody-i-d",
        snapshots="/turn-custody-i-snap")
    interrupt = KeyboardInterrupt("turn-custody-interruption")

    def interrupting():
        raise interrupt

    monkeypatch.setattr(pss, "project_liveness", interrupting)
    calls = []
    _connection_spy(monkeypatch, calls)
    owner = _loopback_listener()
    wrapper = _wrap_listener(owner, _CountingAcceptListener)
    wrapper.settimeout(1.25)
    owner.close()
    client = socket.create_connection(
        (pol.EXACT_LOOPBACK_HOST, wrapper.getsockname()[1]), timeout=5)
    client.sendall(_health_head())
    closes = _counting_close(monkeypatch)
    with pytest.raises(KeyboardInterrupt) as caught:
        _turn(wrapper, _end(), 1.0,
              store_custody=custody, store_roots=roots,
              answer_store_custody=answer_custody, span_store_custody=span_custody)
    assert caught.value is interrupt
    assert len(calls) == 1
    assert calls[0][1]["store_custody"] is custody
    assert calls[0][1]["answer_store_custody"] is answer_custody
    assert calls[0][1]["span_store_custody"] is span_custody
    assert calls[0][1]["store_roots"] is roots
    assert closes["close"] == 1
    frames = []
    traceback = caught.value.__traceback__
    while traceback is not None:
        frame = traceback.tb_frame
        if frame.f_globals.get("__name__") == turn.__name__:
            frames.append(frame)
        traceback = traceback.tb_next
    assert len(frames) == 1
    assert frames[0].f_locals["store_custody"] is None
    assert frames[0].f_locals["answer_store_custody"] is None
    assert frames[0].f_locals["span_store_custody"] is None
    assert frames[0].f_locals["store_roots"] is None
    assert all(value is not custody and value is not answer_custody and value is not span_custody
               for value in frames[0].f_locals.values())
    assert wrapper.fileno() >= 0
    client.close()
    wrapper.close()
