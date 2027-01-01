"""Bounded private per-connection serving entry witnesses
(objective 014, PAR-014-SERVING-CONNECTION-A).

Offline and fully synthetic: every stream is a test-owned
connected UNIX socketpair, every head, body, declaration,
ceiling, end and observation is generated here under one exact
caller-owned monotonic end, and the test-side wire emitter is an
independent re-derivation of the reviewed component grammar, so
the composed connection is never its own oracle.  Witnesses the
ordinary synthetic accepted sockets reaching liveness, unavailable
readiness, the protected retained revision metadata document and a
finite refusal through the connected entry - the status or stable
refusal, the exact content length and body identity, one close and
the original request identity and absolute end wherever each
existing contract requires them - the known image route keeping
the existing finite ready-for-delivery row with zero image work
and zero source disclosure, and the search arm forwarding
the connected server's existing trusted serving observations to
the owned search owner, whose pre-slot readiness decision over the
admitted input's own retained policy publication epoch, the
trusted expected search snapshot identity and the separately
trusted serving observations keeps the exact fixed
profile-unavailable application response with zero slot or query
work for the missing readiness, the mismatched expected search
snapshot, the stale admitted policy epoch, the mode outside the
ordinary online mode and the malformed trusted readiness, the
incomplete nominal readiness result and the foreign
readiness-shaped result with its property unobserved each keeping
the fixed 503 row, the deterministic crossing of the original end
after the readiness projection keeping the definite deadline
account, and the malformed accepted body or changed bound handoff
keeping the current input refusal before any readiness work -
the real accepted owner regressions
retained by the reviewed suite.  The bounded witnesses cover the
typed input refusal without operation work, the stage that
releases no bytes with nothing written to the accepted stream, the
finite delivery interruption keeping the accepted prefix without
restarting a response, the exactly one close on terminal success,
refusal, ordinary failure and interruption, the suffix beyond the
admitted request observing one work item and one response, the
synthetic exact dispatch and identity witnesses of the search
and retained-span arms over the real stage and real delivery,
the answer arm deciding the combined readiness before any slot,
query or model work - the real synthetic connected input passing
the reviewed application admission under the original operation
end and the exact matching trusted status facts dispatching the
same admitted handoff by identity with the exact response bytes,
one owned close and zero repeated policy capture, the missing
readiness, the advanced admitted policy epoch, the mismatched
readiness snapshot, the mode outside the ordinary online answer
mode, the malformed trusted readiness, the altered retained
policy record end, the altered admitted request shape and the
changed accepted prefix count each keeping their exact bounded
response with zero answer and slot work - the altered retained
end, the altered admitted request shape and the changed accepted
prefix count keeping the existing application input refusal
before any readiness evaluation, the partial trusted
observations, the incomplete nominal readiness result and the
foreign readiness-shaped result with its property unobserved
keeping the fixed 503 profile-unavailable row, the nominal
ready value constructed independently by value dispatching the
same admitted handoff by identity, and the deterministic
crossing of the original end after the readiness projection
keeping the definite deadline account - the owner typed refusal
delivered as its fixed row, and the entry's fixed content-free
setup accounts.  The connection
acquires no operation slot, replaces no admission and restarts no
delivery.  Baseline NOT_RUN. DHA NONE.
"""

from __future__ import annotations

import dataclasses
import datetime
import hashlib
import inspect
import json
import os
import socket
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import private_policy_capture as capture
from slaif_raggedized_helper import private_policy_payload as payload_install
from slaif_raggedized_helper import private_online_answer_route as par
from slaif_raggedized_helper import private_online_http_envelope as hpe
from slaif_raggedized_helper import private_online_http_response as hpr
from slaif_raggedized_helper import private_online_http_response_delivery as hrd
from slaif_raggedized_helper import private_online_operation_admission as pooa
from slaif_raggedized_helper import private_online_request as por
from slaif_raggedized_helper import private_online_request_body as prb
from slaif_raggedized_helper import private_online_route_admission as pra
from slaif_raggedized_helper import private_online_search_route as psr
from slaif_raggedized_helper import private_online_serving_answer as psoa
from slaif_raggedized_helper import private_online_serving_connection as conn
from slaif_raggedized_helper import private_online_serving_input as sio
from slaif_raggedized_helper import private_online_serving_revision as sso
from slaif_raggedized_helper import private_online_revision_binding as prv
from slaif_raggedized_helper import private_online_serving_response as psrv
from slaif_raggedized_helper import private_online_serving_search as pssr
from slaif_raggedized_helper import private_online_serving_slots as sots
from slaif_raggedized_helper import private_online_serving_source_span as pssp
from slaif_raggedized_helper import private_online_serving_status as pss
from slaif_raggedized_helper import private_online_serving_status_route as ssr
from slaif_raggedized_helper import private_online_serving_stores as stores
from slaif_raggedized_helper import private_online_source_route as psrc
from slaif_raggedized_helper import rerank_profile_readiness as rpr
from slaif_raggedized_helper import source_admission as sa
from slaif_raggedized_helper.schema import QualificationRecord, fingerprint

MODULE = "slaif_raggedized_helper.private_online_serving_connection"
REQUEST_ID = "synthetic-request-014"
CEILING = 4096
CAP = 1024
CHUNK = 65536
HEAD_BOUND = 8192
READ_BOUND = 1024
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
OPERATIONS_SRC = ("sources:read",)
_ANSWER_OPERATIONS = ("answer", "sources:read")
_SEARCH_OPERATIONS = ("search", "sources:read")
CORPORA = ("corpus-a",)
VERSIONS = ("v1",)
LABELS = ("label-a", "label-b")
DOC_ID = "doc-1"
DATA = "Synthetic revised original body v1".encode("utf-8")
FOLLOWING = b"synthetic-following-bytes"
REVISION_ID = "sha256:" + "0" * 64
OTHER_REVISION_ID = "sha256:" + "1" * 64

SNAPSHOT_ID = "sha256:" + hashlib.sha256(b"synthetic-snapshot-a").hexdigest()
OTHER_SNAPSHOT_ID = "sha256:" + hashlib.sha256(
    b"synthetic-snapshot-b").hexdigest()
ROUTE_ID = "sha256:" + hashlib.sha256(b"synthetic-route-a").hexdigest()
CODE_SCOPE = "code-synthetic-a"
MODEL_SCOPE = "model-synthetic-a"
RUNTIME_SCOPE = "runtime-synthetic-a"
EPOCH = 3
RECORDED_AT = datetime.datetime(
    2026, 1, 2, tzinfo=datetime.timezone.utc)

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


def _revision_head(revision_id, auth=AUTH, following=b""):
    fields = [(b"Host", b"synthetic-014")]
    if auth is not None:
        fields.append((b"Authorization", auth))
    return _raw_head("GET", "/v1/sources/" + revision_id, fields) + following


def _image_head():
    # The body-free image route carries no authorization: the
    # absent form stays with the input owner.
    return _raw_head("GET", "/v1/images/img-1",
                     [(b"Host", b"synthetic-014")])


def _search_head_without_body_framing(auth=AUTH):
    # The body route without its one explicit bounded declaration:
    # the envelope's fixed body-framing-missing refusal.
    fields = [(b"Host", b"synthetic-014")]
    if auth is not None:
        fields.append((b"Authorization", auth))
    return _raw_head("POST", "/v1/search", fields)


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
    # input-refusal and image arms.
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


# ------------------------------------------------------ synthetic handoffs


def _envelope(route, method, body_length=None, revision_id=None,
              span_id=None, image_id=None):
    # The exact admitted envelope the reviewed input owner would
    # release for the one bounded route shape.
    return hpe.AdmittedHTTPEnvelope(
        route, method, revision_id, span_id, image_id, body_length)


def _handoff(route, method, end, body_length=None, revision_id=None,
             span_id=None, image_id=None, consumed=0, suffix=b""):
    # The exact accepted input handoff of the reviewed serving input
    # owner for the one bounded route shape: no route admission on
    # the body-free shapes, the one declared body length on the body
    # shapes, no supplied form on the synthetic shapes.
    return sio.ServingInputHandoff(
        _envelope(route, method, body_length, revision_id, span_id,
                  image_id),
        end, None, consumed, None, suffix)


def _health_handoff(end):
    return _handoff(hpe.HTTPRouteKind.HEALTH, "GET", end)


def _search_handoff(end):
    return _handoff(hpe.HTTPRouteKind.SEARCH, "POST", end,
                    body_length=2, consumed=2)


def _answer_handoff(end):
    return _handoff(hpe.HTTPRouteKind.ANSWER, "POST", end,
                    body_length=2, consumed=2)


def _span_handoff(end):
    return _handoff(hpe.HTTPRouteKind.RETAINED_SPAN, "GET", end,
                    revision_id=REVISION_ID, span_id="f" * 64)


# ------------------------------------------------------ revision fixture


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


# ------------------------------------------------------- status fixture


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


def _search_principal():
    # The search route's principal: the same trusted supplied
    # evidence with the search route's exact granted operations.
    return (PRINCIPAL_ID, VERIFIER, _SEARCH_OPERATIONS, CORPORA,
            VERSIONS, LABELS)


def _search_request_body(retrieval_mode=None):
    # The exact synthetic connected search request body of the
    # reviewed application admission fixture; the retrieval-mode
    # value conveys no server readiness authority.
    doc = {
        "question": "what is the retained source",
        "corpus_ids": ["corpus-a"],
        "limit": 2,
    }
    if retrieval_mode is not None:
        doc["retrieval_mode"] = retrieval_mode
    return json.dumps(doc).encode("utf-8")


def _answer_principal():
    # The answer route's principal: the same trusted supplied
    # evidence with the answer route's exact granted operations.
    return (PRINCIPAL_ID, VERIFIER, _ANSWER_OPERATIONS, CORPORA,
            VERSIONS, LABELS)


def _answer_request_body():
    # The exact synthetic connected answer request body of the
    # reviewed application admission fixture.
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


def _admitted_answer_handoff(tmp_path, end, generation=EPOCH):
    # The real reviewed application admission under the original
    # operation end over the disposable synthetic answer policy,
    # bound into the exact accepted input handoff of the answer
    # body route at the same original end.
    root, payload = _install_policy(tmp_path, "answer-policy-a",
                                    [_answer_principal()], [])
    _publish_selection(root, generation, payload)
    reader = capture.PolicyCaptureReader(str(root))
    admission = pra._admit_online_route_request_fixed_end(
        _answer_request_body(), REQUEST_ID,
        route=prb.OnlineRoute.ANSWER, end=end, reader=reader,
        supplied_bytes=SUPPLIED, body_ceiling_bytes=CEILING,
        max_result_count=_MAX_RESULT_COUNT,
        supported_retrieval_modes=_MODES,
        supported_response_languages=_LANGUAGES)
    assert type(admission) is pra.OnlineRouteAdmission
    return sio.ServingInputHandoff(
        _envelope(hpe.HTTPRouteKind.ANSWER, "POST", body_length=2),
        end, admission, 2, None, b"")


def _admitted_search_handoff(tmp_path, end, generation=EPOCH,
                             retrieval_mode=None):
    # The real reviewed application admission under the original
    # operation end over the disposable synthetic search policy,
    # bound into the exact accepted input handoff of the search
    # body route at the same original end.
    root, payload = _install_policy(tmp_path, "search-policy-a",
                                    [_search_principal()], [])
    _publish_selection(root, generation, payload)
    reader = capture.PolicyCaptureReader(str(root))
    admission = pra._admit_online_route_request_fixed_end(
        _search_request_body(retrieval_mode), REQUEST_ID,
        route=prb.OnlineRoute.SEARCH, end=end, reader=reader,
        supplied_bytes=SUPPLIED, body_ceiling_bytes=CEILING,
        max_result_count=_MAX_RESULT_COUNT,
        supported_retrieval_modes=_MODES,
        supported_response_languages=_LANGUAGES)
    assert type(admission) is pra.OnlineRouteAdmission
    return sio.ServingInputHandoff(
        _envelope(hpe.HTTPRouteKind.SEARCH, "POST", body_length=2),
        end, admission, 2, None, b"")


def _counting_reader(reader):
    # The trusted reader with its own operations counted, so the
    # connected entry's zero repeated policy capture is witnessed
    # against the reviewed application admission's own one capture
    # and one selected reread.
    counts = {"read_selection": 0, "capture": 0}
    real_read = reader.read_selection
    real_capture = reader.capture

    def counting_read(**kwargs):
        counts["read_selection"] += 1
        return real_read(**kwargs)

    def counting_capture(**kwargs):
        counts["capture"] += 1
        return real_capture(**kwargs)

    reader.read_selection = counting_read
    reader.capture = counting_capture
    return reader, counts


def _qualification_record(**overrides):
    # The canonical typed GATEWAY-01 qualification evidence of the
    # live passing record bound to the selected scopes.
    base = dict(
        test_name=pss.GATEWAY_QUALIFICATION_TEST_NAME,
        recorded_at=RECORDED_AT, code_scope=CODE_SCOPE,
        model_scope=MODEL_SCOPE, runtime_scope=RUNTIME_SCOPE,
        mode=pss.RECORD_MODE_LIVE, status=pss.RECORD_STATUS_PASS)
    base.update(overrides)
    return QualificationRecord(**base)


def _ready_gateway():
    # The trusted gateway observation with the live-qualified route
    # evidence: the ready serving facts of the answer arm.
    return _gateway_observation(
        route_evidence=_evidence(
            qualification=_qualification_record()))


def _ready_profile():
    # The serving owner's current epoch-bound profile observation
    # over the fully ready nominal report.
    return pss.ProfileObservation(_nominal_profile_report(), EPOCH)


# ------------------------------------------------------------------ origin


def test_module_origin_is_assigned_worktree():
    # Derived from this test file's resolved physical location
    # (tests/integration/... -> worktree root / src), so a canonical
    # transfer or CI keeps the same fail-closed origin check.
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (conn, sio, ssr, psrv, hrd, hpr):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), \
            "module origin outside assigned worktree"


def test_public_api_surface():
    assert list(conn.__all__) == [
        "CONNECTION_OUTCOME_KINDS",
        "CONNECTION_REASONS",
        "CONNECTION_SETUP_REASONS",
        "KIND_COMPLETE",
        "KIND_INCOMPLETE",
        "KIND_WITHHELD",
        "OnlineServingConnectionOutcome",
        "serve_online_serving_connection",
    ]
    assert conn.CONNECTION_OUTCOME_KINDS == (
        conn.KIND_COMPLETE, conn.KIND_INCOMPLETE, conn.KIND_WITHHELD)
    assert conn.CONNECTION_SETUP_REASONS == (
        conn.REASON_STREAM, conn.REASON_END, conn.REASON_REQUEST_ID)
    assert conn.REASON_OUTCOME == "connection outcome refused"
    assert conn.CONNECTION_REASONS[0] == conn.REASON_OUTCOME
    signature = inspect.signature(conn.serve_online_serving_connection)
    params = list(signature.parameters)
    assert len(params) == 51
    assert params[0] == "stream"
    assert (signature.parameters["stream"].kind
            is inspect.Parameter.POSITIONAL_OR_KEYWORD)
    for name in params[1:]:
        assert (signature.parameters[name].kind
                is inspect.Parameter.KEYWORD_ONLY)
    assert signature.parameters["store_custody"].default is None
    assert params[-4:] == [
        "answer_store_custody", "span_store_custody", "page_records", "scan_profile",
    ]
    assert signature.parameters["scan_profile"].default is None
    assert signature.parameters["page_records"].default is None
    assert signature.parameters["answer_store_custody"].default is None
    assert signature.parameters["span_store_custody"].default is None
    assert signature.parameters["store_roots"].default is None
    complete = conn.OnlineServingConnectionOutcome(conn.KIND_COMPLETE,
                                                   None)
    withheld = conn.OnlineServingConnectionOutcome(
        conn.KIND_WITHHELD, conn.REASON_STREAM)
    for value in (complete, withheld):
        assert dataclasses.is_dataclass(value)
        with pytest.raises(dataclasses.FrozenInstanceError):
            value.kind = "other"
        assert not hasattr(value, "__dict__")
        assert repr(value) == "OnlineServingConnectionOutcome(<redacted>)"
    with pytest.raises(ValueError):
        conn.OnlineServingConnectionOutcome(conn.KIND_COMPLETE, "x")
    with pytest.raises(ValueError):
        conn.OnlineServingConnectionOutcome("other", conn.REASON_STREAM)
    with pytest.raises(ValueError):
        conn.OnlineServingConnectionOutcome(conn.KIND_WITHHELD, None)
    with pytest.raises(ValueError):
        conn.OnlineServingConnectionOutcome(
            conn.KIND_WITHHELD, "canary-foreign")


def test_outcome_keeps_the_exact_string_primitives():
    # The bounded account validates the exact string primitives
    # and branches on the canonical kind value: a content-equal
    # kind with different object identity keeps the complete
    # class's fixed no-reason rule, and no non-string kind or
    # reason is ever admitted.
    kind = bytes("complete", "ascii").decode("ascii")
    assert kind == conn.KIND_COMPLETE
    assert kind is not conn.KIND_COMPLETE
    with pytest.raises(ValueError):
        conn.OnlineServingConnectionOutcome(kind, conn.REASON_STREAM)
    outcome = conn.OnlineServingConnectionOutcome(kind, None)
    assert outcome.kind == conn.KIND_COMPLETE
    assert outcome.reason is None
    with pytest.raises(ValueError):
        conn.OnlineServingConnectionOutcome(5, None)
    with pytest.raises(ValueError):
        conn.OnlineServingConnectionOutcome(conn.KIND_WITHHELD, 5)
    with pytest.raises(ValueError):
        conn.OnlineServingConnectionOutcome(conn.KIND_INCOMPLETE, b"x")


def test_connection_performs_no_foreign_machinery():
    # The connection is bounded: no transport, model, listener or
    # second parser machinery enters the module.
    source = inspect.getsource(conn)
    for token in ("threading", "subprocess", "urllib", "http.client",
                  "requests", "signal", "listen(", "accept(", "open("):
        assert token not in source, \
            "connection gained " + token + " machinery"


# ------------------------------------------------------------------- liveness


def test_health_reaches_liveness_through_the_connected_entry(monkeypatch):
    # The real accepted stream reaches the live-process projection
    # and delivers the exact bounded OK liveness response through
    # the connected entry, with the same trusted end at the stage
    # and the delivery and one owned close.
    counts = _work_counters(monkeypatch)
    stage_calls = []
    _http_stage_spy(monkeypatch, stage_calls)
    delivery_calls = []
    _delivery_spy(monkeypatch, delivery_calls)
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    peer.sendall(_health_head())
    closes = _counting_close(monkeypatch)
    outcome = _call(owner, end)
    assert outcome.kind == conn.KIND_COMPLETE
    assert outcome.reason is None
    wire = _head_bytes(200, hpr.CONTENT_STATUS, 5) + b"alive"
    assert _read_all(peer) == wire
    assert counts == {"liveness": 1, "readiness": 0}
    assert len(stage_calls) == 1
    status, kind, body, kwargs = stage_calls[0]
    assert status == 200
    assert kind == hpr.CONTENT_STATUS
    assert body == "alive"
    assert kwargs["end"] is end
    assert kwargs["body_cap_bytes"] == CAP
    assert len(delivery_calls) == 1
    staged, stream, kwargs = delivery_calls[0]
    assert type(staged) is hpr.HTTPResponseStaged
    assert staged.body == b"alive"
    assert stream is owner
    assert kwargs["end"] is end
    assert kwargs["send_chunk_bytes"] == CHUNK
    assert closes["close"] == 1


def test_plain_facts_keep_readiness_unavailable_through_the_entry(
        monkeypatch):
    # The real accepted stream over the plain serving-owner facts
    # keeps the fixed unavailable readiness status: one readiness
    # work item, no liveness work item, the exact bounded 503
    # response and one owned close.
    counts = _work_counters(monkeypatch)
    selection, facts = _plain_facts()
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    peer.sendall(_ready_head())
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end,
        selection=selection, snapshot=facts["snapshot"],
        status_policy=facts["policy"], gateway=facts["gateway"],
        profile=facts["profile"])
    assert outcome.kind == conn.KIND_COMPLETE
    wire = _head_bytes(503, hpr.CONTENT_STATUS, 11) + b"unavailable"
    assert _read_all(peer) == wire
    assert counts == {"liveness": 0, "readiness": 1}
    assert closes["close"] == 1


# ------------------------------------------------------------------- revision


def test_retained_revision_metadata_is_delivered(tmp_path, monkeypatch):
    # The real store binding, the real current-policy publication
    # and the genuine body-free document-revision input reach the
    # protected metadata document through the connected entry: the
    # exact four-field JSON document, no supplied or original data
    # bytes, and one owned close.
    revision, binding = _make_binding(tmp_path)
    root = _policy_root(
        tmp_path, "policy",
        _documents(binding,
                   [(revision.revision_id, _scope_digest(binding))]))
    reader = capture.PolicyCaptureReader(str(root))
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    peer.sendall(_revision_head(revision.revision_id))
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, reader=reader,
        revision_bindings={revision.revision_id: binding})
    assert outcome.kind == conn.KIND_COMPLETE
    assert outcome.reason is None
    document = _expected_document(binding, REQUEST_ID)
    wire = _head_bytes(200, hpr.CONTENT_JSON, len(document)) + document
    assert _read_all(peer) == wire
    assert SUPPLIED not in document
    assert DATA not in document
    assert closes["close"] == 1


def test_unknown_revision_keeps_the_fixed_unavailable_row(tmp_path,
                                                          monkeypatch):
    # The admitted revision absent from the finite trusted lookup
    # keeps the existing non-disclosing source-unavailable result:
    # the established field-free 404 row delivered through the
    # connected entry with one owned close.
    root = _policy_root(tmp_path, "policy")
    reader = capture.PolicyCaptureReader(str(root))
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    peer.sendall(_revision_head(OTHER_REVISION_ID))
    closes = _counting_close(monkeypatch)
    outcome = _call(owner, end, reader=reader, revision_bindings={})
    assert outcome.kind == conn.KIND_COMPLETE
    document = _refusal_document(404, "source-unavailable",
                                 "resource unavailable")
    wire = _head_bytes(404, hpr.CONTENT_JSON, len(document)) + document
    assert _read_all(peer) == wire
    assert closes["close"] == 1


# --------------------------------------------------------------------- image


def test_image_keeps_the_ready_for_delivery_row(monkeypatch):
    # The known image route with no available serving owner in this
    # text slice keeps the existing finite ready-for-delivery row:
    # zero work in every route owner, the established field-free
    # 404 row and one owned close.
    calls = _zero_owner_work(monkeypatch)
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    peer.sendall(_image_head())
    closes = _counting_close(monkeypatch)
    outcome = _call(owner, end)
    assert outcome.kind == conn.KIND_COMPLETE
    document = _refusal_document(404, "source-unavailable",
                                 "resource unavailable")
    wire = _head_bytes(404, hpr.CONTENT_JSON, len(document)) + document
    assert _read_all(peer) == wire
    for record in calls.values():
        assert record == []
    assert closes["close"] == 1


# --------------------------------------------------------- input refusal


def test_typed_input_refusal_keeps_the_fixed_row(monkeypatch):
    # The body route without its one explicit bounded declaration
    # keeps the envelope's fixed body-framing-missing refusal: the
    # typed input refusal projected by the shared projection and
    # delivered as its finite row, with zero work in every route
    # owner and one owned close.
    calls = _zero_owner_work(monkeypatch)
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    peer.sendall(_search_head_without_body_framing())
    closes = _counting_close(monkeypatch)
    outcome = _call(owner, end)
    assert outcome.kind == conn.KIND_COMPLETE
    document = _refusal_document(400, "body-framing-missing",
                                 "request body invalid")
    wire = _head_bytes(400, hpr.CONTENT_JSON, len(document)) + document
    assert _read_all(peer) == wire
    for record in calls.values():
        assert record == []
    assert closes["close"] == 1


# ---------------------------------------------------------------------- stage


def test_stage_cap_withholds_without_writing_bytes(monkeypatch):
    # The response body above the one byte cap releases no usable
    # stage bytes: the withheld account under the stage's fixed cap
    # cause, nothing written to the accepted stream and one owned
    # close.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    peer.sendall(_health_head())
    closes = _counting_close(monkeypatch)
    outcome = _call(owner, end, body_cap_bytes=1)
    assert outcome.kind == conn.KIND_WITHHELD
    assert outcome.reason == hpr.REASON_CAP
    assert _read_all(peer) == b""
    assert closes["close"] == 1


# ------------------------------------------------------------------ delivery


def test_delivery_interruption_keeps_the_prefix_without_restart(
        monkeypatch):
    # One send fault after the first accepted prefix keeps the
    # finite incomplete account: the accepted prefix exactly once,
    # no second transfer after the fault, the bounded send-refused
    # cause and one owned close.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    peer.sendall(_health_head())
    closes = _counting_close(monkeypatch)
    sends = {"count": 0}
    original_send = socket.socket.send

    def interrupted_send(self, data, *args, **kwargs):
        if self is not owner:
            return original_send(self, data, *args, **kwargs)
        sends["count"] += 1
        if sends["count"] == 1:
            return original_send(self, data[:4], *args, **kwargs)
        raise BlockingIOError

    monkeypatch.setattr(socket.socket, "send", interrupted_send)
    outcome = _call(owner, end)
    assert outcome.kind == conn.KIND_INCOMPLETE
    assert outcome.reason == hrd.REASON_SEND_REFUSED
    assert _read_all(peer) == b"HTTP"
    assert sends["count"] == 2
    assert closes["close"] == 1


def test_interruption_frames_release_the_accepted_handoff(monkeypatch):
    # The non-Exception interruption propagates by identity after
    # the one owned close, and every module frame of the retained
    # traceback - the dispatch frame and the entry frame at its
    # call site and at its own re-raise boundary - no longer
    # references the accepted input handoff.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _health_handoff(end)
    primary = KeyboardInterrupt("synthetic interruption")

    def interrupted(*args, **kwargs):
        raise primary

    monkeypatch.setattr(sio, "read_online_serving_input",
                        lambda *args, **kwargs: handoff)
    monkeypatch.setattr(ssr, "serve_status_route", interrupted)
    closes = _counting_close(monkeypatch)
    with pytest.raises(KeyboardInterrupt) as retained:
        _call(owner, end)
    assert retained.value is primary
    assert owner.fileno() == -1
    current = retained.value.__traceback__
    checked = 0
    while current is not None:
        frame = current.tb_frame
        if frame.f_globals.get("__name__") == MODULE:
            checked += 1
            assert not any(value is handoff
                           for value in frame.f_locals.values())
        current = current.tb_next
    assert checked == 3
    assert closes["close"] == 1


def test_suffix_beyond_the_admitted_request_observes_one_response(
        monkeypatch):
    # The bytes beyond the admitted body-free request stay the
    # exact unconsumed suffix of the accepted handoff: one liveness
    # work item, exactly one response on the wire with no suffix
    # echo, and one owned close.
    captured = []
    real_status = ssr.serve_status_route

    def recording_status(handoff, **kwargs):
        captured.append(handoff)
        return real_status(handoff, **kwargs)

    monkeypatch.setattr(ssr, "serve_status_route", recording_status)
    counts = _work_counters(monkeypatch)
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    peer.sendall(_health_head() + FOLLOWING)
    closes = _counting_close(monkeypatch)
    outcome = _call(owner, end)
    assert outcome.kind == conn.KIND_COMPLETE
    assert len(captured) == 1
    assert type(captured[0]) is sio.ServingInputHandoff
    assert captured[0].unconsumed_suffix == FOLLOWING
    assert FOLLOWING not in _read_all(peer)
    assert counts["liveness"] == 1
    assert counts["readiness"] == 0
    assert closes["close"] == 1


# -------------------------------------------------------------------- setup


def test_foreign_stream_keeps_the_setup_account():
    # The stream the connection does not own is refused before any
    # work with the fixed setup account and no close attempted.
    outcome = _call(SimpleNamespace(), _end())
    assert outcome.kind == conn.KIND_WITHHELD
    assert outcome.reason == conn.REASON_STREAM


@pytest.mark.parametrize(
    "overrides",
    [dict(end=5), dict(end=float("nan")), dict(request_id=""),
     dict(request_id="x" * 129)],
    ids=["int-end", "nan-end", "empty-identity", "long-identity"],
)
def test_foreign_end_and_identity_keep_the_setup_accounts(
        monkeypatch, overrides):
    # The trusted end primitive and the bounded request identity
    # keep their fixed setup accounts before any work, with nothing
    # written to the accepted stream and one owned close.
    expected = conn.REASON_END if "end" in overrides \
        else conn.REASON_REQUEST_ID
    owner, peer = _pair()
    owner.settimeout(1.25)
    peer.sendall(_health_head())
    closes = _counting_close(monkeypatch)
    outcome = _call(owner, overrides.get("end", _end()),
                    request_id=overrides.get("request_id", REQUEST_ID))
    assert outcome.kind == conn.KIND_WITHHELD
    assert outcome.reason == expected
    assert _read_all(peer) == b""
    assert closes["close"] == 1


# ------------------------------------------------------------------ dispatch


def _stub_input(monkeypatch, handoff):
    # The reviewed input owner replaced by the one exact accepted
    # input handoff, so the dispatch arm is the one work under
    # witness over the real stage and real delivery.
    monkeypatch.setattr(sio, "read_online_serving_input",
                        lambda *args, **kwargs: handoff)


def _assert_witness_wire(peer, payload):
    assert _read_all(peer) == (_head_bytes(200, hpr.CONTENT_JSON,
                                           len(payload)) + payload)


def test_search_dispatch_witness(monkeypatch):
    # The synthetic exact search dispatch over the private
    # connected entry: the owner receives the exact handoff by
    # identity with the original request identity, the same
    # caller-owned end and operator slots and this entry's
    # existing trusted serving observations by identity, the
    # direct trusted export is never used on the connected path,
    # the owner result reaches the common stage and the delivery
    # by identity, and the exact JSON document is delivered with
    # one owned close.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _search_handoff(end)
    slots = sots.ServingOperationSlots(2, 1)
    payload = b'{"results":[]}'
    result = psr.OnlineSearchRouteResult(REQUEST_ID, psr.STATUS_SUCCESS,
                                         payload)
    selection = _selection()
    snapshot = _snapshot_observation()
    gateway = _ready_gateway()
    profile = _ready_profile()
    calls = []
    monkeypatch.setattr(
        pssr, "_execute_connected_serving_search_operation",
        lambda *args, **kwargs: calls.append((args, kwargs)) or result)
    direct = []
    monkeypatch.setattr(
        pssr, "execute_serving_search_operation",
        lambda *args, **kwargs: direct.append((args, kwargs)) or result)
    _stub_input(monkeypatch, handoff)
    stage_calls = []
    _stage_spy(monkeypatch, stage_calls)
    delivery_calls = []
    _delivery_spy(monkeypatch, delivery_calls)
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, slots=slots, expected_snapshot_id=SNAPSHOT_ID,
        selection=selection, snapshot=snapshot, gateway=gateway,
        profile=profile)
    assert outcome.kind == conn.KIND_COMPLETE
    assert len(calls) == 1
    args, kwargs = calls[0]
    assert len(args) == 2
    assert args[0] is handoff
    assert args[1] == REQUEST_ID
    assert kwargs["end"] is end
    assert kwargs["slots"] is slots
    assert kwargs["selection"] is selection
    assert kwargs["snapshot"] is snapshot
    assert kwargs["gateway"] is gateway
    assert kwargs["profile"] is profile
    # The connected path never uses the direct trusted export.
    assert direct == []
    assert len(stage_calls) == 1
    stage_id, stage_outcome, stage_kwargs = stage_calls[0]
    assert stage_id == REQUEST_ID
    assert stage_outcome is result
    assert stage_kwargs["end"] is end
    assert stage_kwargs["body_ceiling_bytes"] == CAP
    assert len(delivery_calls) == 1
    staged, stream, kwargs = delivery_calls[0]
    assert type(staged) is hpr.HTTPResponseStaged
    assert staged.body == payload
    assert stream is owner
    assert kwargs["end"] is end
    assert kwargs["send_chunk_bytes"] == CHUNK
    _assert_witness_wire(peer, payload)
    assert closes["close"] == 1


@pytest.mark.parametrize(
    "retrieval_mode",
    [None, "hybrid"],
    ids=["retrieval-mode-omitted", "retrieval-mode-configured-label"],
)
def test_search_readiness_ready_dispatches_the_admitted_handoff(
        tmp_path, monkeypatch, retrieval_mode):
    # The real synthetic connected search input over the reviewed
    # application admission under the original operation end: the
    # exact matching trusted status facts pass the pre-slot
    # readiness decision before any slot or query work, the
    # admitted search entry receives the very same nominal route
    # admission and identity under the same original end, the
    # owner result reaches the common stage and the delivery by
    # identity, the exact JSON document is delivered with one
    # owned close, and the gate keeps zero repeated policy
    # capture.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    root, payload = _install_policy(tmp_path, "search-policy-a",
                                    [_search_principal()], [])
    _publish_selection(root, EPOCH, payload)
    reader, captures = _counting_reader(
        capture.PolicyCaptureReader(str(root)))
    body = _search_request_body(retrieval_mode)
    peer.sendall(_raw_head("POST", "/v1/search", [
        (b"Host", b"synthetic-014"),
        (b"Authorization", AUTH),
        (b"Content-Length", str(len(body)).encode("ascii")),
    ]) + body)
    handoffs = []
    real_input = sio.read_online_serving_input

    def recording_input(*args, **kwargs):
        handoff = real_input(*args, **kwargs)
        handoffs.append(handoff)
        return handoff

    monkeypatch.setattr(sio, "read_online_serving_input",
                        recording_input)
    slots = sots.ServingOperationSlots(2, 1)
    result = psr.OnlineSearchRouteResult(REQUEST_ID, psr.STATUS_SUCCESS,
                                         b'{"results":[]}')
    admitted_calls = []

    def stubbed_admitted(admission, request_id, **kwargs):
        admitted_calls.append((admission, request_id, kwargs))
        return result

    monkeypatch.setattr(
        psr, "_execute_admitted_online_search_route_admitted",
        stubbed_admitted)
    readiness_active = []
    real_readiness = pss.project_readiness

    def counting_readiness(selection, **kwargs):
        readiness_active.append(slots._active)
        return real_readiness(selection, **kwargs)

    monkeypatch.setattr(pss, "project_readiness", counting_readiness)
    stage_calls = []
    _stage_spy(monkeypatch, stage_calls)
    delivery_calls = []
    _delivery_spy(monkeypatch, delivery_calls)
    closes = _counting_close(monkeypatch)
    span_custody = stores.RetainedSpanStoreCustody() if retrieval_mode == "hybrid" else None
    roots = cfg.ServingStoreRootsConfig(
        originals="/source-original", derived="/source-derived", snapshots="/source-snapshot",
    ) if span_custody is not None else None
    original, derived = object(), object()
    outcome = _call(
        owner, end, slots=slots, reader=reader, originals=original, derived=derived,
        store_roots=roots, store_root="/source-snapshot", span_store_custody=span_custody,
        expected_snapshot_id=SNAPSHOT_ID, selection=_selection(),
        snapshot=_snapshot_observation(), gateway=_ready_gateway(),
        profile=_ready_profile())
    assert outcome.kind == conn.KIND_COMPLETE
    assert len(handoffs) == 1
    admitted = handoffs[0]
    assert type(admitted) is sio.ServingInputHandoff
    assert type(admitted.route_admission) is pra.OnlineRouteAdmission
    assert admitted.route_admission.request_id == REQUEST_ID
    assert admitted.route_admission.end is end
    assert admitted.route_admission.route is prb.OnlineRoute.SEARCH
    assert (admitted.route_admission.operation.required_operations
            == ("search", "sources:read"))
    # The pre-slot readiness decision: one projection over the
    # retained admitted publication epoch, observed before the
    # slot cut.
    assert readiness_active == [0]
    # The admitted search entry receives the very same nominal
    # route admission and identity under the same original end.
    assert len(admitted_calls) == 1
    admitted_adm, admitted_id, admitted_kwargs = admitted_calls[0]
    assert admitted_adm is admitted.route_admission
    assert admitted_id == REQUEST_ID
    assert admitted_kwargs["end"] is end
    assert admitted_kwargs["originals"] is original and admitted_kwargs["derived"] is derived
    if span_custody is not None:
        assert span_custody.pair is None and not span_custody._reservation.locked()
    # The owned slot was released exactly once after the work,
    # with the capacity recovered.
    assert slots._active == 0
    assert slots._principals == {}
    assert len(stage_calls) == 1
    stage_id, stage_outcome, stage_kwargs = stage_calls[0]
    assert stage_id == REQUEST_ID
    assert stage_outcome is result
    assert stage_kwargs["end"] is end
    assert stage_kwargs["body_ceiling_bytes"] == CAP
    assert len(delivery_calls) == 1
    staged, stream, kwargs = delivery_calls[0]
    assert type(staged) is hpr.HTTPResponseStaged
    assert staged.body == b'{"results":[]}'
    assert stream is owner
    assert kwargs["end"] is end
    _assert_witness_wire(peer, b'{"results":[]}')
    assert closes["close"] == 1
    # Zero repeated policy capture at the readiness boundary: the
    # only trusted reader operations observed through the
    # connected entry are the reviewed application admission's
    # own one capture and one selected reread plus the slot
    # cut's one recheck.
    assert captures == {"read_selection": 2, "capture": 1}


@pytest.mark.parametrize(
    "control",
    [
        dict(snapshot=None, id="missing-readiness"),
        dict(expected_snapshot_id=OTHER_SNAPSHOT_ID,
             id="mismatched-expected-snapshot"),
        dict(generation=EPOCH + 1, id="stale-admitted-policy-epoch"),
        dict(selection_overrides=dict(
            serving_mode=pss.SERVING_MODE_LEXICAL_ONLY),
            id="mode-outside-ordinary-online"),
        dict(snapshot=_snapshot_observation(
            snapshot_id="not-a-fingerprint"),
            id="malformed-trusted-readiness"),
    ],
)
def test_search_readiness_refusals_keep_the_fixed_profile_unavailable_row(
        tmp_path, monkeypatch, control):
    # The pre-slot readiness decision keeps the exact fixed 503
    # profile-unavailable application response under the original
    # operation end for each bounded control - the missing
    # readiness, the mismatched expected search snapshot, the
    # stale admitted policy epoch, the mode outside the ordinary
    # online mode and the malformed trusted readiness - with the
    # admitted search entry never called and the slot counters
    # remaining zero.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _admitted_search_handoff(
        tmp_path, end, generation=control.get("generation", EPOCH))
    _stub_input(monkeypatch, handoff)
    selection = _selection(**control.get("selection_overrides", {}))
    slots = sots.ServingOperationSlots(2, 1)
    calls = _zero_owner_work(monkeypatch)
    admitted_calls = []
    monkeypatch.setattr(
        psr, "_execute_admitted_online_search_route_admitted",
        lambda *args, **kwargs: admitted_calls.append((args, kwargs)))
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, slots=slots,
        expected_snapshot_id=control.get(
            "expected_snapshot_id", SNAPSHOT_ID),
        selection=selection,
        snapshot=control.get("snapshot", _snapshot_observation()),
        gateway=_ready_gateway(), profile=_ready_profile())
    assert outcome.kind == conn.KIND_COMPLETE
    assert calls == {"search": [], "answer": [], "span": [],
                     "revision": [], "status": []}
    assert admitted_calls == []
    assert slots._active == 0
    document = _refusal_document(503, "profile-unavailable",
                                 "serving profile unavailable")
    wire = _head_bytes(503, hpr.CONTENT_JSON, len(document)) + document
    assert _read_all(peer) == wire
    assert closes["close"] == 1


@pytest.mark.parametrize(
    "control",
    [dict(value="incomplete", id="incomplete-result"),
     dict(value="foreign", id="foreign-result")],
)
def test_search_incomplete_or_foreign_readiness_result_keeps_the_fixed_row(
        tmp_path, monkeypatch, control):
    # The incomplete nominal readiness result - the exact type
    # with its status member unobserved - and the foreign
    # readiness-shaped result - whose status property would
    # record any observation - keep the exact fixed 503
    # profile-unavailable application response under the original
    # operation end, with the admitted search entry never called,
    # the slot counters remaining zero, no ordinary exception
    # escaping the gate and the foreign result's property never
    # observed.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _admitted_search_handoff(tmp_path, end)
    _stub_input(monkeypatch, handoff)
    observed = {"status": 0}
    if control["value"] == "incomplete":
        result = object.__new__(pss.ReadinessOutcome)
    else:
        class _ForeignReadiness:
            @property
            def status(self):
                observed["status"] += 1
                return "ready"
        result = _ForeignReadiness()
    monkeypatch.setattr(pss, "project_readiness",
                        lambda *args, **kwargs: result)
    slots = sots.ServingOperationSlots(2, 1)
    calls = _zero_owner_work(monkeypatch)
    admitted_calls = []
    monkeypatch.setattr(
        psr, "_execute_admitted_online_search_route_admitted",
        lambda *args, **kwargs: admitted_calls.append((args, kwargs)))
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, slots=slots,
        expected_snapshot_id=SNAPSHOT_ID, selection=_selection(),
        snapshot=_snapshot_observation(), gateway=_ready_gateway(),
        profile=_ready_profile())
    assert outcome.kind == conn.KIND_COMPLETE
    assert calls == {"search": [], "answer": [], "span": [],
                     "revision": [], "status": []}
    assert admitted_calls == []
    assert slots._active == 0
    document = _refusal_document(503, "profile-unavailable",
                                 "serving profile unavailable")
    wire = _head_bytes(503, hpr.CONTENT_JSON, len(document)) + document
    assert _read_all(peer) == wire
    assert closes["close"] == 1
    # The foreign readiness-shaped result's property was never
    # observed: the exact nominal readiness result type is
    # checked before any status observation.
    assert observed["status"] == 0


@pytest.mark.parametrize(
    "status",
    [pss.READINESS_READY, pss.READINESS_UNAVAILABLE],
    ids=["ready-crossing", "unavailable-crossing"],
)
def test_search_deterministic_crossing_after_projection_keeps_the_deadline_account(
        tmp_path, monkeypatch, status):
    # A definite crossing of the same original end after the
    # readiness evaluation is fully complete - the projection
    # released its exact bounded value - keeps the existing
    # definite deadline account for every outcome: no admitted
    # search dispatch, zero slot or query work, nothing written
    # to the accepted stream and one owned close.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _admitted_search_handoff(tmp_path, end)
    real_monotonic = time.monotonic
    offset = {"shift": 0.0}

    def fake_monotonic():
        return real_monotonic() + offset["shift"]

    def crossing_projection(*args, **kwargs):
        # The deterministic crossing: the readiness evaluation
        # completes and releases its exact bounded value after
        # the original end has definitely passed.
        offset["shift"] = end - real_monotonic() + 0.25
        return pss.ReadinessOutcome(status)

    monkeypatch.setattr(time, "monotonic", fake_monotonic)
    monkeypatch.setattr(pss, "project_readiness", crossing_projection)
    _stub_input(monkeypatch, handoff)
    slots = sots.ServingOperationSlots(2, 1)
    calls = _zero_owner_work(monkeypatch)
    admitted_calls = []
    monkeypatch.setattr(
        psr, "_execute_admitted_online_search_route_admitted",
        lambda *args, **kwargs: admitted_calls.append((args, kwargs)))
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, slots=slots,
        expected_snapshot_id=SNAPSHOT_ID, selection=_selection(),
        snapshot=_snapshot_observation(), gateway=_ready_gateway(),
        profile=_ready_profile())
    assert outcome.kind == conn.KIND_WITHHELD
    assert outcome.reason == pooa._DEADLINE_EXPIRED
    assert calls == {"search": [], "answer": [], "span": [],
                     "revision": [], "status": []}
    assert admitted_calls == []
    assert slots._active == 0
    assert _read_all(peer) == b""
    assert closes["close"] == 1


@pytest.mark.parametrize(
    "case",
    ["altered-record-end", "changed-prefix-count",
     "short-prefix-with-suffix"],
)
def test_search_input_refusals_precede_the_readiness_decision(
        tmp_path, monkeypatch, case):
    # The malformed accepted body or changed bound handoff - the
    # altered retained policy record end, the changed accepted
    # prefix count and the shorter consumed prefix carrying a
    # retained nonempty suffix - keeps the current input refusal
    # before any readiness decision, admitted search dispatch or
    # slot work, with the slot counters remaining zero.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _admitted_search_handoff(tmp_path, end)
    if case == "altered-record-end":
        record = handoff.route_admission.operation.admission
        object.__setattr__(record, "_end", end + 1.0)
    elif case == "changed-prefix-count":
        object.__setattr__(handoff, "consumed_prefix_bytes", 3)
    else:
        handoff = dataclasses.replace(
            handoff, consumed_prefix_bytes=1,
            unconsumed_suffix=b"after")
    _stub_input(monkeypatch, handoff)
    readiness_calls = []
    real_readiness = pss.project_readiness

    def counting_readiness(selection, **kwargs):
        readiness_calls.append(1)
        return real_readiness(selection, **kwargs)

    monkeypatch.setattr(pss, "project_readiness", counting_readiness)
    slots = sots.ServingOperationSlots(2, 1)
    calls = _zero_owner_work(monkeypatch)
    admitted_calls = []
    monkeypatch.setattr(
        psr, "_execute_admitted_online_search_route_admitted",
        lambda *args, **kwargs: admitted_calls.append((args, kwargs)))
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, slots=slots,
        expected_snapshot_id=SNAPSHOT_ID, selection=_selection(),
        snapshot=_snapshot_observation(), gateway=_ready_gateway(),
        profile=_ready_profile())
    assert outcome.kind == conn.KIND_COMPLETE
    assert calls == {"search": [], "answer": [], "span": [],
                     "revision": [], "status": []}
    assert admitted_calls == []
    # No readiness decision: the input refusal precedes it.
    assert readiness_calls == []
    assert slots._active == 0
    document = _refusal_document(500, "route-internal",
                                 "internal route failure")
    wire = _head_bytes(500, hpr.CONTENT_JSON, len(document)) + document
    assert _read_all(peer) == wire
    assert closes["close"] == 1


def test_answer_dispatch_witness(tmp_path, monkeypatch):
    # The real synthetic connected answer input over the reviewed
    # application admission under the original operation end: the
    # exact matching trusted status facts pass the combined
    # readiness gate before any slot, query or model work, the
    # owner receives the same admitted handoff by identity with
    # the same operator pool, the owner result reaches the common
    # stage and the delivery by identity, the exact JSON document
    # is delivered with one owned close, and the gate keeps zero
    # repeated policy capture.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    root, payload = _install_policy(tmp_path, "answer-policy-a",
                                    [_answer_principal()], [])
    _publish_selection(root, EPOCH, payload)
    reader, captures = _counting_reader(
        capture.PolicyCaptureReader(str(root)))
    body = _answer_request_body()
    peer.sendall(_raw_head("POST", "/v1/answer", [
        (b"Host", b"synthetic-014"),
        (b"Authorization", AUTH),
        (b"Content-Length", str(len(body)).encode("ascii")),
    ]) + body)
    handoffs = []
    real_input = sio.read_online_serving_input

    def recording_input(*args, **kwargs):
        handoff = real_input(*args, **kwargs)
        handoffs.append(handoff)
        return handoff

    monkeypatch.setattr(sio, "read_online_serving_input",
                        recording_input)
    slots = sots.ServingOperationSlots(2, 1)
    payload = b'{"answers":[]}'
    result = par.OnlineAnswerRouteResult(REQUEST_ID, par.STATUS_SUCCESS,
                                         payload)
    calls = []
    monkeypatch.setattr(
        psoa, "execute_online_serving_answer",
        lambda *args, **kwargs: calls.append((args, kwargs)) or result)
    selection = _selection()
    stage_calls = []
    _stage_spy(monkeypatch, stage_calls)
    delivery_calls = []
    _delivery_spy(monkeypatch, delivery_calls)
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, slots=slots, reader=reader,
        expected_snapshot_id=SNAPSHOT_ID, selection=selection,
        snapshot=_snapshot_observation(), gateway=_ready_gateway(),
        profile=_ready_profile())
    assert outcome.kind == conn.KIND_COMPLETE
    assert len(handoffs) == 1
    admitted = handoffs[0]
    assert type(admitted) is sio.ServingInputHandoff
    assert type(admitted.route_admission) is pra.OnlineRouteAdmission
    assert admitted.route_admission.request_id == REQUEST_ID
    assert admitted.route_admission.end is end
    assert admitted.route_admission.route is prb.OnlineRoute.ANSWER
    assert (admitted.route_admission.operation.required_operations
            == ("answer", "sources:read"))
    assert len(calls) == 1
    args, kwargs = calls[0]
    assert len(args) == 1
    assert args[0] is admitted
    # The answer owner keeps the existing handoff-end contract: no
    # end parameter at its boundary.
    assert "end" not in kwargs
    assert kwargs["pool"] is slots
    assert len(stage_calls) == 1
    stage_id, stage_outcome, stage_kwargs = stage_calls[0]
    assert stage_id == REQUEST_ID
    assert stage_outcome is result
    assert stage_kwargs["end"] is end
    assert stage_kwargs["body_ceiling_bytes"] == CAP
    assert len(delivery_calls) == 1
    staged, stream, kwargs = delivery_calls[0]
    assert type(staged) is hpr.HTTPResponseStaged
    assert staged.body == payload
    assert stream is owner
    assert kwargs["end"] is end
    _assert_witness_wire(peer, payload)
    assert closes["close"] == 1
    # Zero repeated policy capture: the only trusted reader
    # operations observed through the connected entry are the
    # reviewed application admission's own one capture and one
    # selected reread.
    assert captures == {"read_selection": 1, "capture": 1}


@pytest.mark.parametrize(
    "control",
    [
        dict(snapshot=None, id="missing-readiness"),
        dict(generation=EPOCH + 1, id="advanced-admitted-epoch"),
        dict(snapshot=_snapshot_observation(snapshot_id=OTHER_SNAPSHOT_ID),
             id="mismatched-readiness-snapshot"),
        dict(selection_overrides=dict(
            serving_mode=pss.SERVING_MODE_LEXICAL_ONLY),
            id="mode-outside-ordinary-online-answer"),
        dict(snapshot=_snapshot_observation(
            snapshot_id="not-a-fingerprint"),
            id="malformed-trusted-readiness"),
    ],
)
def test_answer_readiness_refusals_keep_the_fixed_profile_unavailable_row(
        tmp_path, monkeypatch, control):
    # The combined readiness gate keeps the exact fixed 503
    # profile-unavailable application response under the original
    # operation end for each bounded control - the missing
    # readiness, the advanced admitted policy epoch, the mismatched
    # readiness snapshot, the mode outside the ordinary online
    # answer mode and the malformed trusted readiness - with the
    # answer owner and slot counters remaining zero.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _admitted_answer_handoff(
        tmp_path, end, generation=control.get("generation", EPOCH))
    _stub_input(monkeypatch, handoff)
    selection = _selection(**control.get("selection_overrides", {}))
    slots = sots.ServingOperationSlots(2, 1)
    calls = _zero_owner_work(monkeypatch)
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, slots=slots,
        expected_snapshot_id=SNAPSHOT_ID, selection=selection,
        snapshot=control.get("snapshot"), gateway=_ready_gateway(),
        profile=_ready_profile())
    assert outcome.kind == conn.KIND_COMPLETE
    assert calls == {"search": [], "answer": [], "span": [],
                     "revision": [], "status": []}
    assert slots._active == 0
    assert slots._answer_active == 0
    document = _refusal_document(503, "profile-unavailable",
                                 "serving profile unavailable")
    wire = _head_bytes(503, hpr.CONTENT_JSON, len(document)) + document
    assert _read_all(peer) == wire
    assert closes["close"] == 1


def test_altered_retained_record_end_keeps_the_application_input_refusal(
        tmp_path, monkeypatch):
    # The accepted answer handoff whose retained policy record's
    # fixed end no longer agrees with the original operation end
    # - the outer admitted end still matching - keeps the existing
    # application input refusal before any readiness evaluation
    # and answer dispatch, with the answer owner and slot
    # counters remaining zero.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _admitted_answer_handoff(tmp_path, end)
    record = handoff.route_admission.operation.admission
    object.__setattr__(record, "_end", end + 1.0)
    _stub_input(monkeypatch, handoff)
    slots = sots.ServingOperationSlots(2, 1)
    calls = _zero_owner_work(monkeypatch)
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, slots=slots,
        expected_snapshot_id=SNAPSHOT_ID, selection=_selection(),
        snapshot=_snapshot_observation(), gateway=_ready_gateway(),
        profile=_ready_profile())
    assert outcome.kind == conn.KIND_COMPLETE
    assert calls == {"search": [], "answer": [], "span": [],
                     "revision": [], "status": []}
    assert slots._active == 0
    assert slots._answer_active == 0
    document = _refusal_document(500, "route-internal",
                                 "internal route failure")
    wire = _head_bytes(500, hpr.CONTENT_JSON, len(document)) + document
    assert _read_all(peer) == wire
    assert closes["close"] == 1


@pytest.mark.parametrize(
    "shape",
    ["foreign", "absent"],
)
def test_altered_admitted_request_shape_keeps_the_application_input_refusal(
        tmp_path, monkeypatch, shape):
    # The accepted answer handoff whose admitted request is
    # altered to a shape the existing bound answer handoff
    # admission no longer admits - a foreign nominal shape or the
    # request absent - the outer admitted end and identity still
    # matching, keeps the existing application input refusal
    # before any readiness evaluation and answer dispatch, with
    # the answer owner and slot counters remaining zero.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _admitted_answer_handoff(tmp_path, end)
    assert type(handoff.route_admission.request) is por.OnlineAnswerRequest
    object.__setattr__(handoff.route_admission, "request",
                       SimpleNamespace() if shape == "foreign"
                       else None)
    _stub_input(monkeypatch, handoff)
    slots = sots.ServingOperationSlots(2, 1)
    calls = _zero_owner_work(monkeypatch)
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, slots=slots,
        expected_snapshot_id=SNAPSHOT_ID, selection=_selection(),
        snapshot=_snapshot_observation(), gateway=_ready_gateway(),
        profile=_ready_profile())
    assert outcome.kind == conn.KIND_COMPLETE
    assert calls == {"search": [], "answer": [], "span": [],
                     "revision": [], "status": []}
    assert slots._active == 0
    assert slots._answer_active == 0
    document = _refusal_document(500, "route-internal",
                                 "internal route failure")
    wire = _head_bytes(500, hpr.CONTENT_JSON, len(document)) + document
    assert _read_all(peer) == wire
    assert closes["close"] == 1


def test_altered_accepted_prefix_count_keeps_the_application_input_refusal(
        tmp_path, monkeypatch):
    # The accepted answer handoff whose admitted consumed prefix
    # count no longer agrees with the declared body length and
    # the exact retained bytes beyond it - the outer admitted end
    # and identity still matching - keeps the existing
    # application input refusal before any readiness evaluation
    # and answer dispatch, with the answer owner and slot
    # counters remaining zero.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _admitted_answer_handoff(tmp_path, end)
    assert handoff.consumed_prefix_bytes == 2
    object.__setattr__(handoff, "consumed_prefix_bytes", 3)
    _stub_input(monkeypatch, handoff)
    slots = sots.ServingOperationSlots(2, 1)
    calls = _zero_owner_work(monkeypatch)
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, slots=slots,
        expected_snapshot_id=SNAPSHOT_ID, selection=_selection(),
        snapshot=_snapshot_observation(), gateway=_ready_gateway(),
        profile=_ready_profile())
    assert outcome.kind == conn.KIND_COMPLETE
    assert calls == {"search": [], "answer": [], "span": [],
                     "revision": [], "status": []}
    assert slots._active == 0
    assert slots._answer_active == 0
    document = _refusal_document(500, "route-internal",
                                 "internal route failure")
    wire = _head_bytes(500, hpr.CONTENT_JSON, len(document)) + document
    assert _read_all(peer) == wire
    assert closes["close"] == 1


@pytest.mark.parametrize(
    "kind",
    ["selection", "snapshot", "projection"],
)
def test_partially_initialized_trusted_observations_keep_the_fixed_row(
        tmp_path, monkeypatch, kind):
    # A partially initialized nominal selection, snapshot or
    # trusted readiness observation - the exact type with
    # unobserved members - keeps the exact fixed 503
    # profile-unavailable application response under the original
    # operation end, with the answer owner and slot counters
    # remaining zero and no ordinary exception escaping the gate.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _admitted_answer_handoff(tmp_path, end)
    _stub_input(monkeypatch, handoff)
    if kind == "selection":
        selection = object.__new__(pss.ServingStatusSelection)
        object.__setattr__(selection, "serving_mode",
                           pss.SERVING_MODE_ONLINE)
        snapshot = _snapshot_observation()
        profile = _ready_profile()
    elif kind == "snapshot":
        selection = _selection()
        snapshot = object.__new__(pss.SnapshotObservation)
        profile = _ready_profile()
    else:
        selection = _selection()
        snapshot = _snapshot_observation()
        profile = object.__new__(pss.ProfileObservation)
    slots = sots.ServingOperationSlots(2, 1)
    calls = _zero_owner_work(monkeypatch)
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, slots=slots,
        expected_snapshot_id=SNAPSHOT_ID, selection=selection,
        snapshot=snapshot, gateway=_ready_gateway(), profile=profile)
    assert outcome.kind == conn.KIND_COMPLETE
    assert calls == {"search": [], "answer": [], "span": [],
                     "revision": [], "status": []}
    assert slots._active == 0
    assert slots._answer_active == 0
    document = _refusal_document(503, "profile-unavailable",
                                 "serving profile unavailable")
    wire = _head_bytes(503, hpr.CONTENT_JSON, len(document)) + document
    assert _read_all(peer) == wire
    assert closes["close"] == 1


@pytest.mark.parametrize(
    "control",
    [dict(value="incomplete", id="incomplete-result"),
     dict(value="foreign", id="foreign-result")],
)
def test_incomplete_or_foreign_readiness_result_keeps_the_fixed_row(
        tmp_path, monkeypatch, control):
    # The incomplete nominal readiness result - the exact type
    # with its status member unobserved - and the foreign
    # readiness-shaped result - whose status property would
    # record any observation - keep the exact fixed 503
    # profile-unavailable application response under the original
    # operation end, with the answer owner and slot counters
    # remaining zero, no ordinary exception escaping the gate and
    # the foreign result's property never observed.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _admitted_answer_handoff(tmp_path, end)
    _stub_input(monkeypatch, handoff)
    observed = {"status": 0}
    if control["value"] == "incomplete":
        result = object.__new__(pss.ReadinessOutcome)
    else:
        class _ForeignReadiness:
            @property
            def status(self):
                observed["status"] += 1
                return "ready"
        result = _ForeignReadiness()
    monkeypatch.setattr(pss, "project_readiness",
                        lambda *args, **kwargs: result)
    slots = sots.ServingOperationSlots(2, 1)
    calls = _zero_owner_work(monkeypatch)
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, slots=slots,
        expected_snapshot_id=SNAPSHOT_ID, selection=_selection(),
        snapshot=_snapshot_observation(), gateway=_ready_gateway(),
        profile=_ready_profile())
    assert outcome.kind == conn.KIND_COMPLETE
    assert calls == {"search": [], "answer": [], "span": [],
                     "revision": [], "status": []}
    assert slots._active == 0
    assert slots._answer_active == 0
    document = _refusal_document(503, "profile-unavailable",
                                 "serving profile unavailable")
    wire = _head_bytes(503, hpr.CONTENT_JSON, len(document)) + document
    assert _read_all(peer) == wire
    assert closes["close"] == 1
    # The foreign readiness-shaped result's property was never
    # observed: the exact nominal readiness result type is
    # checked before any status observation.
    assert observed["status"] == 0


def test_independent_value_ready_result_dispatches_the_admitted_handoff(
        tmp_path, monkeypatch):
    # The nominal ready value constructed independently by value
    # - a built-in string equal in value, not identity, to the
    # reviewed ready constant - passes the gate's exact readiness
    # status check: the owner receives the same admitted handoff
    # by identity with the same operator pool, the owner result
    # reaches the common stage and the delivery by identity, the
    # exact JSON document is delivered with one owned close.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _admitted_answer_handoff(tmp_path, end)
    value_ready = "".join(chr(c) for c in (114, 101, 97, 100, 121))
    assert value_ready == pss.READINESS_READY
    assert value_ready is not pss.READINESS_READY
    monkeypatch.setattr(
        pss, "project_readiness",
        lambda *args, **kwargs: pss.ReadinessOutcome(value_ready))
    _stub_input(monkeypatch, handoff)
    slots = sots.ServingOperationSlots(2, 1)
    payload = b'{"answers":[]}'
    result = par.OnlineAnswerRouteResult(REQUEST_ID, par.STATUS_SUCCESS,
                                         payload)
    calls = []
    monkeypatch.setattr(
        psoa, "execute_online_serving_answer",
        lambda *args, **kwargs: calls.append((args, kwargs)) or result)
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, slots=slots,
        expected_snapshot_id=SNAPSHOT_ID, selection=_selection(),
        snapshot=_snapshot_observation(), gateway=_ready_gateway(),
        profile=_ready_profile())
    assert outcome.kind == conn.KIND_COMPLETE
    assert len(calls) == 1
    args, kwargs = calls[0]
    assert args[0] is handoff
    assert kwargs["pool"] is slots
    _assert_witness_wire(peer, payload)
    assert closes["close"] == 1


def test_deterministic_crossing_after_projection_keeps_the_deadline_account(
        tmp_path, monkeypatch):
    # A definite crossing of the same original end after the
    # readiness evaluation is fully complete - the projection
    # released its exact ready value - keeps the existing
    # definite deadline account: no answer dispatch, zero slot,
    # query or model work, nothing written to the accepted stream
    # and one owned close.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _admitted_answer_handoff(tmp_path, end)
    real_monotonic = time.monotonic
    offset = {"shift": 0.0}

    def fake_monotonic():
        return real_monotonic() + offset["shift"]

    def crossing_projection(*args, **kwargs):
        # The deterministic crossing: the readiness evaluation
        # completes and releases the exact ready value after the
        # original end has definitely passed.
        offset["shift"] = end - real_monotonic() + 0.25
        return pss.ReadinessOutcome(pss.READINESS_READY)

    monkeypatch.setattr(time, "monotonic", fake_monotonic)
    monkeypatch.setattr(pss, "project_readiness", crossing_projection)
    _stub_input(monkeypatch, handoff)
    slots = sots.ServingOperationSlots(2, 1)
    calls = _zero_owner_work(monkeypatch)
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, slots=slots,
        expected_snapshot_id=SNAPSHOT_ID, selection=_selection(),
        snapshot=_snapshot_observation(), gateway=_ready_gateway(),
        profile=_ready_profile())
    assert outcome.kind == conn.KIND_WITHHELD
    assert outcome.reason == pooa._DEADLINE_EXPIRED
    assert calls == {"search": [], "answer": [], "span": [],
                     "revision": [], "status": []}
    assert slots._active == 0
    assert slots._answer_active == 0
    assert _read_all(peer) == b""
    assert closes["close"] == 1


def test_span_dispatch_witness(monkeypatch):
    # The synthetic exact retained-span dispatch: the owner receives
    # the exact handoff by identity with the original request
    # identity and end, the owner result reaches the common stage
    # and the delivery by identity, and the exact JSON document is
    # delivered with one owned close.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _span_handoff(end)
    payload = b'{"span":"synthetic"}'
    result = psrc.OnlineSourceRouteResult(REQUEST_ID, psrc.STATUS_SUCCESS,
                                          payload)
    calls = []
    monkeypatch.setattr(
        pssp, "read_online_serving_source_span",
        lambda *args, **kwargs: calls.append((args, kwargs)) or result)
    _stub_input(monkeypatch, handoff)
    stage_calls = []
    _stage_spy(monkeypatch, stage_calls)
    delivery_calls = []
    _delivery_spy(monkeypatch, delivery_calls)
    closes = _counting_close(monkeypatch)
    outcome = _call(owner, end)
    assert outcome.kind == conn.KIND_COMPLETE
    assert len(calls) == 1
    args, kwargs = calls[0]
    assert len(args) == 6
    assert args[0] is handoff
    assert kwargs["request_id"] == REQUEST_ID
    assert kwargs["end"] is end
    assert kwargs["byte_ceiling"] == CEILING
    assert len(stage_calls) == 1
    stage_id, stage_outcome, stage_kwargs = stage_calls[0]
    assert stage_id == REQUEST_ID
    assert stage_outcome is result
    assert stage_kwargs["end"] is end
    assert stage_kwargs["body_ceiling_bytes"] == CAP
    assert len(delivery_calls) == 1
    staged, stream, kwargs = delivery_calls[0]
    assert type(staged) is hpr.HTTPResponseStaged
    assert staged.body == payload
    assert stream is owner
    assert kwargs["end"] is end
    _assert_witness_wire(peer, payload)
    assert closes["close"] == 1


def test_owner_typed_refusal_is_delivered_as_its_fixed_row(monkeypatch):
    # The route owner's propagated typed refusal keeps its existing
    # finite row: the definite deadline expiry delivered as the
    # established 504 row through the connected entry with one
    # owned close.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _span_handoff(end)

    def refused(*args, **kwargs):
        raise pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED)

    monkeypatch.setattr(pssp, "read_online_serving_source_span",
                        refused)
    _stub_input(monkeypatch, handoff)
    closes = _counting_close(monkeypatch)
    outcome = _call(owner, end)
    assert outcome.kind == conn.KIND_COMPLETE
    document = _refusal_document(504, "deadline-exceeded",
                                 "deadline exceeded")
    wire = _head_bytes(504, hpr.CONTENT_JSON, len(document)) + document
    assert _read_all(peer) == wire
    assert closes["close"] == 1


# ------------------------------------------------------- bounded corrections


class _FaultingReason:
    # A foreign stage result whose reason property faults: the
    # entry must never observe the foreign attribute.

    @property
    def reason(self):
        raise RuntimeError("faulting reason property")


def test_stage_shaped_owner_result_never_reaches_delivery(monkeypatch):
    # The synthetic stage-shaped return of the search owner is not
    # the status arm's owned stage shape: it passes through the
    # common response stage, is refused there by its exact type
    # admission, and the withheld account keeps the stage's fixed
    # outcome cause with nothing written to the accepted stream.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _search_handoff(end)
    marker = b"synthetic non-authoritative marker"
    marker_body = b'{"fixture":"' + marker + b'"}'
    marker_stage = hpr.stage_http_response(
        200, hpr.CONTENT_JSON, marker_body,
        end=end, body_cap_bytes=2048)
    assert type(marker_stage) is hpr.HTTPResponseStaged
    monkeypatch.setattr(
        pssr, "_execute_connected_serving_search_operation",
        lambda *args, **kwargs: marker_stage)
    _stub_input(monkeypatch, handoff)
    closes = _counting_close(monkeypatch)
    outcome = _call(owner, end)
    assert outcome.kind == conn.KIND_WITHHELD
    assert outcome.reason == psrv.REASON_OUTCOME
    wire = _read_all(peer)
    assert wire == b""
    assert marker not in wire
    assert closes["close"] == 1


@pytest.mark.parametrize(
    "foreign",
    [object(),
     hpr.HTTPResponseStagingRefused(hpr.KIND_REFUSED, "canary-foreign"),
     _FaultingReason()],
    ids=["bare-object", "foreign-refusal", "faulting-reason"],
)
def test_foreign_stage_result_keeps_a_bounded_outcome(monkeypatch, foreign):
    # The foreign common-stage result keeps the account finite: the
    # unrecognized result or unrecognized foreign cause is never
    # rendered or retained, the fixed bounded outcome cause is
    # carried instead, and nothing is written to the accepted
    # stream.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _search_handoff(end)
    result = psr.OnlineSearchRouteResult(REQUEST_ID, psr.STATUS_SUCCESS,
                                         b"{}")
    monkeypatch.setattr(
        pssr, "_execute_connected_serving_search_operation",
        lambda *args, **kwargs: result)
    monkeypatch.setattr(psrv, "stage_serving_route_response",
                        lambda *args, **kwargs: foreign)
    _stub_input(monkeypatch, handoff)
    closes = _counting_close(monkeypatch)
    outcome = _call(owner, end)
    assert outcome.kind == conn.KIND_WITHHELD
    assert outcome.reason == conn.REASON_OUTCOME
    assert _read_all(peer) == b""
    assert closes["close"] == 1


# ------------------------------------------------------------ cleanup span


def test_setup_admission_interruption_keeps_the_owned_close(monkeypatch):
    # The synthetic interruption during the trusted setup admission,
    # after the exact socket has entered the owner, propagates by
    # identity after the one owned close: the setup admission is
    # inside the owned cleanup span, so the accepted stream is
    # closed although no work began and nothing is written.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    primary = KeyboardInterrupt("synthetic setup interruption")

    def interrupted(*args, **kwargs):
        raise primary

    monkeypatch.setattr(conn, "_admit_setup", interrupted)
    closes = _counting_close(monkeypatch)
    with pytest.raises(KeyboardInterrupt) as retained:
        _call(owner, end)
    assert retained.value is primary
    assert _read_all(peer) == b""
    assert owner.fileno() == -1
    assert closes["close"] == 1


def test_close_interruption_never_replaces_the_primary(monkeypatch):
    # The distinct synthetic interruption reported by the owned
    # close never replaces the recorded primary input
    # interruption: the one socket close still occurs, and the
    # original non-Exception interruption propagates by identity.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    primary = KeyboardInterrupt("synthetic primary interruption")
    close_fault = KeyboardInterrupt("synthetic close interruption")
    closes = {"close": 0}
    original_close = socket.socket.close

    def interrupted_close(self):
        if self is owner:
            closes["close"] += 1
            raise close_fault
        return original_close(self)

    monkeypatch.setattr(socket.socket, "close", interrupted_close)

    def interrupted_input(*args, **kwargs):
        raise primary

    monkeypatch.setattr(sio, "read_online_serving_input", interrupted_input)
    with pytest.raises(KeyboardInterrupt) as retained:
        _call(owner, end)
    assert retained.value is primary
    assert closes["close"] == 1


# ------------------------------------------------------------------ custody


@pytest.mark.parametrize(
    "form", ["paired", "answer-only", "span-only", "paired-with-span", "roots-only", "absent"],
)
def test_search_custody_form_reaches_the_leaf_on_the_search_branch(
        monkeypatch, form):
    # The configured search branch hands the paired caller-held
    # custody form to the reviewed search leaf with the borrowed
    # search handles replaced by the absent form, and the absent
    # form keeps the existing borrowed call shape with the
    # borrowed handles forwarded by identity: the synthetic exact
    # search dispatch over the private connected entry with the
    # same caller-owned end and operator slots.
    owner, peer = _pair()
    owner.settimeout(1.25)
    end = _end()
    handoff = _search_handoff(end)
    slots = sots.ServingOperationSlots(2, 1)
    payload = b'{"results":[]}'
    result = psr.OnlineSearchRouteResult(REQUEST_ID, psr.STATUS_SUCCESS,
                                         payload)
    selection = _selection()
    snapshot = _snapshot_observation()
    gateway = _ready_gateway()
    profile = _ready_profile()
    paired = form in ("paired", "paired-with-span")
    custody = stores.SearchStoreCustody() if paired else None
    span_custody = (stores.RetainedSpanStoreCustody()
                    if form in ("span-only", "paired-with-span") else None)
    answer_custody = stores.AnswerStoreCustody() if form == "answer-only" else None
    roots = None
    if form != "absent":
        roots = cfg.ServingStoreRootsConfig(
            originals="/conn-custody-o", derived="/conn-custody-d",
            snapshots="/conn-custody-snap")
    borrowed_originals = object()
    borrowed_derived = object()
    calls = []
    monkeypatch.setattr(
        pssr, "_execute_connected_serving_search_operation",
        lambda *args, **kwargs: calls.append((args, kwargs)) or result)
    _stub_input(monkeypatch, handoff)
    stage_calls = []
    _stage_spy(monkeypatch, stage_calls)
    closes = _counting_close(monkeypatch)
    outcome = _call(
        owner, end, slots=slots, expected_snapshot_id=SNAPSHOT_ID,
        originals=borrowed_originals, derived=borrowed_derived,
        store_root="/conn-custody-snap",
        selection=selection, snapshot=snapshot, gateway=gateway,
        profile=profile, store_custody=custody, store_roots=roots,
        answer_store_custody=answer_custody, span_store_custody=span_custody)
    assert outcome.kind == conn.KIND_COMPLETE
    assert len(calls) == 1
    args, kwargs = calls[0]
    assert args[0] is handoff
    assert args[1] == REQUEST_ID
    assert kwargs["end"] is end
    assert kwargs["slots"] is slots
    assert kwargs["store_custody"] is custody
    assert kwargs["store_roots"] is (None if form in ("answer-only", "span-only") else roots)
    assert kwargs["store_root"] == "/conn-custody-snap"
    if paired:
        assert kwargs["originals"] is None
        assert kwargs["derived"] is None
    else:
        assert kwargs["originals"] is borrowed_originals
        assert kwargs["derived"] is borrowed_derived
    assert len(stage_calls) == 1
    _assert_witness_wire(peer, payload)
    assert closes["close"] == 1



def test_direct_roots_only_search_keeps_the_fixed_refusal(tmp_path, monkeypatch):
    end = _end()
    handoff = _admitted_search_handoff(tmp_path, end)
    _stub_input(monkeypatch, handoff)
    roots = cfg.ServingStoreRootsConfig(
        originals="/role-originals", derived="/role-derived", snapshots="/role-snapshots",
    )
    slots = sots.ServingOperationSlots(2, 1)
    readiness = []
    real_project = pss.project_readiness

    def project(*args, **kwargs):
        result = real_project(*args, **kwargs)
        readiness.append(result.status)
        return result

    def unexpected(*args, **kwargs):
        pytest.fail("the roots-only search reached store or query work")

    monkeypatch.setattr(pss, "project_readiness", project)
    monkeypatch.setattr(stores.ExistingStorePair, "acquire", unexpected)
    monkeypatch.setattr(psr, "_execute_admitted_online_search_route_admitted", unexpected)
    owner, peer = _pair()
    with owner, peer:
        outcome = _call(
            owner, end, slots=slots, store_roots=roots, store_root=roots.snapshots,
            originals=object(), derived=object(), expected_snapshot_id=SNAPSHOT_ID,
            selection=_selection(), snapshot=_snapshot_observation(),
            gateway=_ready_gateway(), profile=_ready_profile(),
        )
        expected = _refusal_document(500, "route-internal", "internal route failure")
        assert _read_all(peer) == _head_bytes(500, hpr.CONTENT_JSON, len(expected)) + expected
        assert outcome.kind == conn.KIND_COMPLETE and owner.fileno() == -1
    assert readiness == [pss.READINESS_READY] and slots._active == 0
