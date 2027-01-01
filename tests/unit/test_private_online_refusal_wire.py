"""Private content-free route refusal wire projection and complete
JSON document evidence (objective 014,
PAR-014-ROUTE-REFUSAL-WIRE-A, PAR-014-SERVING-REFUSAL-DOCUMENT-A
and PAR-014-SERVING-INPUT-REFUSAL-MAP-A).

Offline and fully synthetic: every root is a private temporary
directory owned by the test and every byte is generated here; no
real protected path, supplied_bytes, network route, model or service is
touched.  Every attributable wire branch is exercised through the
genuine fixed-end admitted route over a disposable synthetic policy
(the test-side wire emitter is an independent re-derivation of the
typed component grammar, so the route is never its own oracle), and
the existing explicit source span refusal, the trusted provider
failure outcome, the bounded server request identity, the normal
allowlisted field, the ambiguous or foreign typed values and the
reviewed HTTP envelope refusal, serving slot outcome and fixed
body read refusal and serving input owners are witnessed
directly, the actual input owner on a test socket producing the
finite refusal for the malformed authorization framing and the
over-cap body declaration, with the nominal incomplete, changed,
inconsistent and malformed field controls, the foreign objects
with observable methods and the ordinary exceptions carrying a
marker refusing without payload and without an ordinary
exception.  Each projected wire value is asserted
field-for-field against its fixed content-free form, and the raw
exception text, private source identity, caller field names and
backend details stay outside it.  Baseline NOT_RUN. DHA NONE.
"""

import dataclasses
import hashlib
import inspect
import json
import os
import socket
from pathlib import Path
import time

import pytest

from slaif_raggedized_helper import citation_registry as cr
from slaif_raggedized_helper import private_evidence_generation as pegen
from slaif_raggedized_helper import private_online_http_body_read as pbod
from slaif_raggedized_helper import private_online_http_envelope as phe
from slaif_raggedized_helper import private_online_http_response as resp
from slaif_raggedized_helper import private_online_operation_admission as pooa
from slaif_raggedized_helper import private_online_request as por
from slaif_raggedized_helper import private_online_request_body as rob
from slaif_raggedized_helper import private_online_refusal_wire as wire
from slaif_raggedized_helper import private_online_route_admission as pra
from slaif_raggedized_helper import private_online_serving_input as psin
from slaif_raggedized_helper import (
    private_online_serving_request_handoff as hsrf)
from slaif_raggedized_helper import private_online_serving_slots as psl
from slaif_raggedized_helper import private_online_source_read as psr
from slaif_raggedized_helper import private_policy_capture as capture

_KIND = "slaif-current-policy-selection-v1"
_SELECTION = "current-policy.json"
_MAGIC = b"slaif-supplied-policy-view-v1\n"
SUPPLIED = b"synthetic-supp-bytes-" + b"a" * 22  # exactly 43
SUPPLIED_OTHER = b"synthetic-supp-bytes-" + b"b" * 22  # exactly 43
PRINCIPAL_ID = "alpha-1"
VERIFIER = hashlib.sha256(SUPPLIED).digest()
SEARCH_OPERATIONS = ("search", "sources:read")
SOURCE_ONLY_OPERATIONS = ("sources:read",)
CORPORA = ("corpus-a",)
LABELS = ("label-a",)
DOC_ID = "doc-1"
REVISION_ID = "sha256:" + "0" * 64
SCOPE_DIGEST = "f" * 64
REQUEST_ID = "req-route-1"
QUESTION = "Kako podaljšam rezervacijo za različico 2?"
SEARCH = rob.OnlineRoute.SEARCH
ANSWER = rob.OnlineRoute.ANSWER
MODES = frozenset({"contextual_hybrid_reranked", "lexical"})
LANGUAGES = frozenset({"sl", "en"})
MAX_RESULT_COUNT = 10
CEILING = 16384


def _digest(data):
    return hashlib.sha256(data).hexdigest()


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


def _make_root(
    directory,
    generation,
    payload,
    *,
    selection_bytes=None,
    write_payload=True,
    write_selection=True,
):
    directory = Path(directory)
    directory.mkdir(mode=0o700)
    os.chmod(str(directory), 0o700)
    digest = _digest(payload)
    if write_selection:
        if selection_bytes is None:
            selection_bytes = _render_selection(generation, len(payload), digest)
        _write_private(directory / _SELECTION, selection_bytes)
    if write_payload:
        _write_private(directory / (digest + ".bin"), payload)
    return directory


def _u32(value):
    return value.to_bytes(4, "big")


def _s(text):
    raw = text.encode("utf-8")
    return _u32(len(raw)) + raw


def encode_principal(principal_id, verifier, operations, corpora=(), versions=(), labels=()):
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
    """Independent test-side wire framing per the typed component grammar."""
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


def _payload(
    operations=SEARCH_OPERATIONS,
    principal_id=PRINCIPAL_ID,
    verifier=VERIFIER,
    corpora=CORPORA,
    versions=(),
    labels=LABELS,
    doc_id=DOC_ID,
    revision_id=REVISION_ID,
    scope_digest=SCOPE_DIGEST,
):
    principals = [(principal_id, verifier, operations, corpora, versions, labels)]
    documents = [(doc_id, [(revision_id, scope_digest)])]
    return encode_policy(principals, documents)


def _reader(root):
    return capture.PolicyCaptureReader(str(root))


def _search_doc():
    return {
        "question": QUESTION,
        "corpus_ids": ["operator-manuals"],
        "product": "reservation-service",
        "product_version": "2",
        "limit": 5,
        "retrieval_mode": "contextual_hybrid_reranked",
    }


def _answer_doc():
    return {
        "question": QUESTION,
        "corpus_ids": ["operator-manuals"],
        "product": "reservation-service",
        "product_version": "2",
        "limit": 5,
        "retrieval_mode": "contextual_hybrid_reranked",
        "history": [
            ["user", "Kako podaljšam rezervacijo?"],
            ["assistant", "V meniju Nastavitve."],
        ],
        "response_language": "sl",
    }


def _raw(doc):
    return json.dumps(doc).encode("utf-8")


def _entry(
    raw,
    request_id=REQUEST_ID,
    *,
    route=SEARCH,
    end=None,
    reader,
    supplied_bytes=SUPPLIED,
    ceiling=CEILING,
    max_result_count=MAX_RESULT_COUNT,
    supported_retrieval_modes=MODES,
    supported_response_languages=LANGUAGES,
):
    return pra._admit_online_route_request_fixed_end(
        raw,
        request_id,
        route=route,
        end=time.monotonic() + 20.0 if end is None else end,
        reader=reader,
        supplied_bytes=supplied_bytes,
        body_ceiling_bytes=ceiling,
        max_result_count=max_result_count,
        supported_retrieval_modes=supported_retrieval_modes,
        supported_response_languages=supported_response_languages,
    )


def _route_call(raw, request_id=REQUEST_ID, **kwargs):
    """Run the genuine fixed-end admitted route and return its
    outcome: the refusal, or the success envelope."""
    try:
        return _entry(raw, request_id, **kwargs)
    except pra.OnlineRouteRefused as outcome:
        return outcome


def _wire(outcome, request_id=REQUEST_ID):
    value = wire.project_route_refusal(outcome, request_id)
    assert type(value) is wire.RouteRefusalWire
    return value


def _refused(outcome, request_id=REQUEST_ID, reason=None):
    value = wire.project_route_refusal(outcome, request_id)
    assert type(value) is wire.RefusalToProject
    assert value.kind == wire.KIND_REFUSED
    if reason is not None:
        assert value.reason == reason
    return value


def _full_wire(status, code, message, request_id=REQUEST_ID, field=None):
    return {
        "status": status,
        "code": code,
        "message": message,
        "request_id": request_id,
        "field": field,
    }


# ------------------------------------------------------------- origins/API


def test_module_origin_is_assigned_worktree():
    # Derived from this test file's resolved physical location
    # (tests/unit/... -> worktree root / src), so a canonical transfer or
    # CI keeps the same fail-closed origin check.
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (cr, pegen, pbod, phe, pooa, por, rob, wire, pra,
                   psin, hsrf, psl, psr, capture, resp):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), "module origin outside assigned worktree"


def test_public_api_surface():
    assert [
        field.name for field in dataclasses.fields(wire.RouteRefusalWire)
    ] == ["status", "code", "message", "request_id", "field"]
    assert [
        field.name for field in dataclasses.fields(wire.RefusalToProject)
    ] == ["kind", "reason"]
    assert wire.WIRE_STATUSES == frozenset(
        {400, 401, 403, 404, 413, 422, 429, 500, 502, 503, 504})
    assert wire.KIND_REFUSED == "REFUSED"
    assert wire.REASON_REQUEST_ID == "request identity refused"
    assert wire.REASON_SUCCESS == "success outcome refused"
    assert wire.REASON_UNKNOWN == "unknown outcome refused"
    parameters = inspect.signature(wire.project_route_refusal).parameters
    assert list(parameters) == ["outcome", "request_id"]
    for parameter in parameters.values():
        assert parameter.kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
    # The fixed table covers exactly the route owner's cause
    # vocabulary, with one finite status, one stable code and one
    # fixed safe message per cause.
    assert set(wire._ROUTE_WIRES) == set(pra.ROUTE_REFUSAL_REASONS)
    for cause, entry in wire._ROUTE_WIRES.items():
        status, code, message = entry
        assert cause in pra.ROUTE_REFUSAL_REASONS
        assert type(status) is int and status in wire.WIRE_STATUSES
        assert type(code) is str and code and " " not in code
        assert type(message) is str and message
    # Stable code per cause: distinct, with the one intended
    # exception of the bounded generic server-side result shared by
    # the ordinary route, ceiling and generic policy refusal causes.
    generic = ("route", "ceiling", "refused")
    others = [
        entry[1] for cause, entry in wire._ROUTE_WIRES.items()
        if cause not in generic
    ]
    others.append(wire._ROUTE_WIRES["route"][1])
    assert len(set(others)) == len(others)
    for cause in generic:
        assert wire._ROUTE_WIRES[cause][1] == wire._ROUTE_WIRES["route"][1]
    assert wire._ROUTE_WIRES["body-too-large"][0] == 413
    for cause in rob.REQUEST_BODY_REASONS:
        if cause == "body-too-large":
            continue
        expected = 500 if cause in ("route", "ceiling") else 400
        assert wire._ROUTE_WIRES[cause][0] == expected
    for cause in por.REQUEST_SHAPE_REASONS:
        expected = 500 if cause == "config" else 422
        assert wire._ROUTE_WIRES[cause][0] == expected
    # 401 is reserved for the private authentication outcome and 403
    # for the established operation denial: no other cause emits
    # either.
    assert wire._ROUTE_WIRES[pooa._UNAUTHENTICATED][0] == 401
    for cause, entry in wire._ROUTE_WIRES.items():
        if cause != pooa._UNAUTHENTICATED:
            assert entry[0] != 401
    assert wire._ROUTE_WIRES[pooa._OPERATION_DENIED][0] == 403
    for cause, entry in wire._ROUTE_WIRES.items():
        if cause != pooa._OPERATION_DENIED:
            assert entry[0] != 403
    assert wire._ROUTE_WIRES[pooa._DEADLINE_EXPIRED][0] == 504
    assert wire._ROUTE_WIRES["request-id"][0] == 500
    assert wire._ROUTE_WIRES["refused"][0] == 500
    assert wire._ROUTE_WIRES["config"][0] == 500
    assert wire._SHAPE_FIELDS == {
        "body": None,
        "question": "question",
        "corpus_ids": "corpus_ids",
        "product": "product",
        "product_version": "product_version",
        "limit": "limit",
        "retrieval_mode": "retrieval_mode",
        "history": "history",
        "response_language": "response_language",
    }
    # The fixed envelope and slot tables cover exactly the reviewed
    # owners' cause vocabularies, with one finite status, one
    # stable code and one fixed safe message per cause.
    assert set(wire._ENVELOPE_WIRES) == set(phe.ENVELOPE_REFUSAL_REASONS)
    for cause, entry in wire._ENVELOPE_WIRES.items():
        status, code, message = entry
        assert cause in phe.ENVELOPE_REFUSAL_REASONS
        assert type(status) is int and status in wire.WIRE_STATUSES
        assert type(code) is str and code and " " not in code
        assert type(message) is str and message
    # The exact architecture rows: the definite configured body limit
    # reuses the route 413 value, the trusted configuration failure
    # reuses the fixed server-side result, the unknown target reuses
    # the one non-disclosing 404 source value, and the body framing
    # and transport method or target shape causes keep the fixed 400
    # values.
    assert wire._ENVELOPE_WIRES["body-length-exceeds-cap"] == (
        413, "body-too-large", "request body too large")
    assert wire._ENVELOPE_WIRES["body-length-exceeds-cap"] == (
        wire._ROUTE_WIRES["body-too-large"])
    assert wire._ENVELOPE_WIRES["body-ceiling"] == (
        500, "config-invalid", "internal route failure")
    assert wire._ENVELOPE_WIRES["body-ceiling"] == (
        wire._ROUTE_WIRES["config"])
    assert wire._ENVELOPE_WIRES["unknown-route"] == (
        404, "source-unavailable", "resource unavailable")
    for cause in ("body-framing-missing", "body-framing-ambiguous",
                  "unexpected-body", "unknown-method",
                  "method-not-allowed", "malformed-target"):
        assert wire._ENVELOPE_WIRES[cause][0] == 400
    assert set(wire._SLOT_WIRES) == set(psl.SLOT_OUTCOME_REASONS)
    for kind, entry in wire._SLOT_WIRES.items():
        status, code, message = entry
        assert kind in psl.SLOT_OUTCOME_REASONS
        assert type(status) is int and status in wire.WIRE_STATUSES
        assert type(code) is str and code and " " not in code
        assert type(message) is str and message
    # The slot rows: the full pool limit is the one fixed 429, the
    # definite original deadline reuses the route 504 value, and the
    # one generic refused cause reuses the bounded generic result.
    assert wire._SLOT_WIRES[psl._SLOT_LIMIT] == (
        429, "capacity-exhausted", "capacity unavailable")
    assert wire._SLOT_WIRES[psl._SLOT_DEADLINE_EXPIRED] == (
        504, "deadline-exceeded", "deadline exceeded")
    assert wire._SLOT_WIRES[psl._SLOT_DEADLINE_EXPIRED] == (
        wire._ROUTE_WIRES[pooa._DEADLINE_EXPIRED])
    assert wire._SLOT_WIRES[psl._SLOT_REFUSED] == (
        500, "route-internal", "internal route failure")
    assert wire._SLOT_WIRES[psl._SLOT_REFUSED] == (
        wire._ROUTE_WIRES["route"])
    # The fixed body read table covers exactly the reviewed
    # owner's cause vocabulary, with one finite status, one stable
    # code and one fixed safe message per cause.
    assert set(wire._BODY_READ_WIRES) == set(
        pbod.FIXED_BODY_READ_REASONS)
    for reason, entry in wire._BODY_READ_WIRES.items():
        status, code, message = entry
        assert reason in pbod.FIXED_BODY_READ_REASONS
        assert type(status) is int and status in wire.WIRE_STATUSES
        assert type(code) is str and code and " " not in code
        assert type(message) is str and message
    # The body read rows reuse the established wire values: the
    # declared body excess over the configured ceiling keeps the
    # route 413 value, the definite short read of the admitted
    # declaration keeps the distinct finite 400 body-incomplete
    # value with the fixed body-invalid message, the definite
    # original deadline keeps the route 504 value, the trusted
    # configured-input failure keeps the fixed server-side result,
    # and the stream, envelope and generic refused causes keep the
    # bounded generic result.
    assert wire._BODY_READ_WIRES["body-length-exceeds-cap"] == (
        wire._ROUTE_WIRES["body-too-large"])
    assert wire._BODY_READ_WIRES["body-length-exceeds-cap"] == (
        413, "body-too-large", "request body too large")
    assert wire._BODY_READ_WIRES["short-read"] == (
        400, "body-incomplete", "request body invalid")
    # The admitted-declaration short read stays distinct from the
    # missing-declaration framing cause.
    assert wire._BODY_READ_WIRES["short-read"] != (
        wire._ENVELOPE_WIRES["body-framing-missing"])
    assert wire._BODY_READ_WIRES["ceiling"] == (
        wire._ROUTE_WIRES["config"])
    assert wire._BODY_READ_WIRES[pooa._DEADLINE_EXPIRED] == (
        wire._ROUTE_WIRES[pooa._DEADLINE_EXPIRED])
    for reason in ("read-refused", "envelope", "stream", "refused"):
        assert wire._BODY_READ_WIRES[reason] == (
            wire._ROUTE_WIRES["route"])
    # No authentication, denial or not-found status is introduced
    # by the body read table.
    for entry in wire._BODY_READ_WIRES.values():
        assert entry[0] not in (401, 403, 404)
    # The fixed serving input table covers exactly the reviewed
    # owner's cause vocabulary, with one finite status, one
    # stable code and one fixed safe message per cause.
    assert set(wire._INPUT_WIRES) == set(psin.SERVING_INPUT_REASONS)
    for cause, entry in wire._INPUT_WIRES.items():
        status, code, message = entry
        assert cause in psin.SERVING_INPUT_REASONS
        assert type(status) is int and status in wire.WIRE_STATUSES
        assert type(code) is str and code and " " not in code
        assert type(message) is str and message
    # The input rows reuse the established wire values: the
    # declared body excess keeps the route 413 value, the definite
    # short read keeps the body read 400 value, the transport
    # unknown target keeps the one non-disclosing 404 value, the
    # definite original deadline keeps the route 504 value, the
    # trusted configured-input and ceiling failures keep the fixed
    # server-side result, the trusted request identity fault keeps
    # the existing request-identity row, and the stream, read and
    # inconsistent phase ownership faults, including the
    # mismatched trusted body-handoff result, keep the bounded
    # generic result.
    assert wire._INPUT_WIRES["body-length-exceeds-cap"] == (
        wire._ROUTE_WIRES["body-too-large"])
    assert wire._INPUT_WIRES["short-read"] == (
        wire._BODY_READ_WIRES["short-read"])
    assert wire._INPUT_WIRES["unknown-route"] == (
        wire._ENVELOPE_WIRES["unknown-route"])
    assert wire._INPUT_WIRES["unknown-route"] == (
        404, "source-unavailable", "resource unavailable")
    for cause in ("body-ceiling", "ceiling", "bound"):
        assert wire._INPUT_WIRES[cause] == (
            wire._ROUTE_WIRES["config"])
    assert wire._INPUT_WIRES[pooa._DEADLINE_EXPIRED] == (
        wire._ROUTE_WIRES[pooa._DEADLINE_EXPIRED])
    for cause in ("scheme", "supplied-value"):
        assert wire._INPUT_WIRES[cause] == (
            wire._ROUTE_WIRES[pooa._UNAUTHENTICATED])
    assert wire._INPUT_WIRES["request-id"] == (
        wire._ROUTE_WIRES["request-id"])
    for cause in ("stream", "read-refused", "envelope", "refused",
                  "result", "identity-mismatch", "end-mismatch",
                  "route-mismatch"):
        assert wire._INPUT_WIRES[cause] == (
            wire._ROUTE_WIRES["route"])
    # The mismatched trusted body-handoff result stays with the
    # generic phase ownership faults, distinct from the transport
    # unknown target.
    assert wire._INPUT_WIRES["route-mismatch"] != (
        wire._ENVELOPE_WIRES["unknown-route"])
    for cause in ("head-incomplete", "head-oversized",
                  "request-line", "field-syntax",
                  "transfer-framing", "continuation",
                  "authorization"):
        assert wire._INPUT_WIRES[cause] == wire._HEAD_INVALID_WIRE
    # 401 stays reserved for the bounded authentication-field and
    # supplied-byte conversion refusals, 404 for the transport
    # unknown target, and no input row emits a denial, a shape or
    # a capacity status.
    for cause, entry in wire._INPUT_WIRES.items():
        if cause not in ("scheme", "supplied-value"):
            assert entry[0] != 401
        if cause != "unknown-route":
            assert entry[0] != 404
        assert entry[0] not in (403, 422, 429)
    # 429 is reserved for the full pool limit: no other wire value
    # emits it.
    for kind, entry in wire._SLOT_WIRES.items():
        if entry[0] == 429:
            assert kind == psl._SLOT_LIMIT
    for table in (wire._ROUTE_WIRES, wire._ENVELOPE_WIRES,
                  wire._BODY_READ_WIRES, wire._INPUT_WIRES):
        for entry in table.values():
            assert entry[0] != 429
    # The new stable codes stay distinct from the established
    # codes and from each other; the reused rows keep their
    # established codes.
    route_codes = {entry[1] for entry in wire._ROUTE_WIRES.values()}
    new_codes = [
        wire._ENVELOPE_WIRES[cause][1]
        for cause in ("body-framing-missing", "body-framing-ambiguous",
                      "unexpected-body", "unknown-method",
                      "method-not-allowed", "malformed-target")
    ]
    new_codes.append(wire._SLOT_WIRES[psl._SLOT_LIMIT][1])
    new_codes.append(wire._BODY_READ_WIRES["short-read"][1])
    new_codes.append(wire._HEAD_INVALID_WIRE[1])
    for code in new_codes:
        assert code not in route_codes
    assert len(set(new_codes)) == len(new_codes)
    # The wire values are frozen and slotted: no later mutation and
    # no instance dictionary.  The exception class for an unknown
    # attribute varies by Python version, so the slotted absence is
    # witnessed positively.
    value = wire.RouteRefusalWire(
        404, "source-unavailable", "resource unavailable", REQUEST_ID, None)
    with pytest.raises(dataclasses.FrozenInstanceError):
        value.status = 200
    assert not hasattr(value, "__dict__")


# ------------------------------------- genuine fixed-end route branches


def test_wire_body_too_large_via_genuine_route(tmp_path):
    # The parser's definite body ceiling before any decode.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    big = dict(_search_doc())
    big["question"] = "a" * 20000
    outcome = _route_call(_raw(big), reader=reader)
    assert type(outcome) is pra.OnlineRouteRefused
    assert outcome.reason == "body-too-large" and outcome.field is None
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        413, "body-too-large", "request body too large")


@pytest.mark.parametrize(
    ("raw", "cause"),
    [
        pytest.param(
            b"\xff\xfe" + b'{"question": "a"}', "utf-8", id="utf-8"),
        pytest.param(b'{"question": ', "malformed", id="malformed"),
        pytest.param(b'["a"]', "not-object", id="not-object"),
        pytest.param(
            b'{"question": "a", "question": "b"}',
            "duplicate-key", id="duplicate-key"),
        pytest.param(
            _raw({"question": QUESTION, "system_prompt": "x"}),
            "authority-field", id="authority-field"),
        pytest.param(
            _raw({"question": QUESTION, "bogus": 1}),
            "unknown-field", id="unknown-field"),
    ],
)
def test_wire_malformed_body_causes_via_genuine_route(
    tmp_path, raw, cause
):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    outcome = _route_call(raw, reader=reader)
    assert type(outcome) is pra.OnlineRouteRefused
    assert outcome.reason == cause and outcome.field is None
    value = _wire(outcome)
    code = "body-utf8" if cause == "utf-8" else "body-" + cause
    assert dataclasses.asdict(value) == _full_wire(
        400, code, "request body invalid")


@pytest.mark.parametrize(
    ("doc", "configured", "route", "reason", "field", "code"),
    [
        pytest.param(
            dict(_search_doc(), limit=0), {}, SEARCH, "limit", "limit",
            "request-limit", id="limit-zero"),
        pytest.param(
            dict(_search_doc(), question=""), {}, SEARCH,
            "question", "question", "request-question",
            id="question-empty"),
        pytest.param(
            dict(_search_doc(), retrieval_mode="bogus"), {}, SEARCH,
            "retrieval_mode", "retrieval_mode",
            "request-retrieval-mode", id="retrieval-mode-unsupported"),
        pytest.param(
            dict(_search_doc(), corpus_ids=[]), {}, SEARCH,
            "corpus_ids", "corpus_ids", "request-corpus-ids",
            id="corpus-ids-empty"),
        pytest.param(
            dict(_answer_doc(), history=[["bot", "a"]]), {}, ANSWER,
            "history", "history", "request-history",
            id="history-bad-role"),
    ],
)
def test_wire_typed_shape_causes_via_genuine_route(
    tmp_path, doc, configured, route, reason, field, code
):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    outcome = _route_call(_raw(doc), reader=reader, route=route, **configured)
    assert type(outcome) is pra.OnlineRouteRefused
    assert outcome.reason == reason and outcome.field == field
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        422, code, "request field invalid", field=field)


def test_wire_concrete_operation_denial_via_genuine_route(tmp_path):
    # A source-only principal: the one specific bounded denial.
    payload = _payload(operations=SOURCE_ONLY_OPERATIONS)
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    outcome = _route_call(_raw(_search_doc()), reader=reader)
    assert type(outcome) is pra.OnlineRouteRefused
    assert outcome.reason == pooa._OPERATION_DENIED
    assert outcome.field is None
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        403, "operation-denied", "request refused")


def test_wire_policy_refusals_via_genuine_route(tmp_path):
    # The definite authentication observation: the one fixed
    # content-free 401, with 403 still reserved for the established
    # operation denial.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    outcome = _route_call(
        _raw(_search_doc()), reader=reader, supplied_bytes=SUPPLIED_OTHER)
    assert type(outcome) is pra.OnlineRouteRefused
    assert outcome.reason == pooa._UNAUTHENTICATED and outcome.field is None
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        401, "unauthenticated", "request unauthenticated")
    assert value.status != 403
    # A malformed selection is likewise ambiguous and generic.
    malformed = _make_root(
        tmp_path / "malformed", 1, payload, selection_bytes=b'{"generation":')
    outcome = _route_call(_raw(_search_doc()), reader=_reader(malformed))
    assert type(outcome) is pra.OnlineRouteRefused
    assert outcome.reason == "refused"
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        500, "route-internal", "internal route failure")
    assert value.status not in (401, 403)


def test_wire_trusted_config_failure_via_genuine_route(tmp_path):
    # The trusted configured-input failure: the fixed server-side
    # response, which the request cannot correct.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    outcome = _route_call(
        _raw(_search_doc()), reader=reader, max_result_count=0)
    assert type(outcome) is pra.OnlineRouteRefused
    assert outcome.reason == "config" and outcome.field is None
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        500, "config-invalid", "internal route failure")


def test_wire_deadline_expiry_via_genuine_route(tmp_path):
    # A definite expiry against the one original end.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    outcome = _route_call(
        _raw(_search_doc()), reader=reader, end=time.monotonic() - 0.01)
    assert type(outcome) is pra.OnlineRouteRefused
    assert outcome.reason == pooa._DEADLINE_EXPIRED
    assert outcome.field is None
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        504, "deadline-exceeded", "deadline exceeded")


@pytest.mark.parametrize(
    ("kwargs", "request_id", "cause", "code"),
    [
        pytest.param(
            {"route": "bogus"}, REQUEST_ID, "route", "route-internal",
            id="route"),
        pytest.param(
            {"ceiling": 0}, REQUEST_ID, "ceiling", "route-internal",
            id="ceiling"),
    ],
)
def test_wire_bounded_generic_via_genuine_route(
    tmp_path, kwargs, request_id, cause, code
):
    # The other ordinary route failures: the bounded generic result.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    outcome = _route_call(
        _raw(_search_doc()), request_id, reader=reader, **kwargs)
    assert type(outcome) is pra.OnlineRouteRefused
    assert outcome.reason == cause and outcome.field is None
    value = _wire(outcome, request_id)
    assert dataclasses.asdict(value) == _full_wire(
        500, code, "internal route failure", request_id=request_id)


def test_wire_request_identity_cause_via_owner_outcome():
    # The request-identity cause: the owner's exact fixed refusal,
    # witnessed under the bounded valid identity.  A genuine route
    # refusal under an invalid identity cannot be re-bound to a
    # valid one, so the cause is witnessed from the owner outcome.
    outcome = pra.OnlineRouteRefused("request-id")
    assert outcome.reason == "request-id" and outcome.field is None
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        500, "request-identity", "internal route failure")


def test_wire_success_envelope_refuses_to_project(tmp_path):
    # The route success envelope releases no wire value.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    outcome = _route_call(_raw(_search_doc()), reader=reader)
    assert type(outcome) is pra.OnlineRouteAdmission
    value = wire.project_route_refusal(outcome, REQUEST_ID)
    assert type(value) is wire.RefusalToProject
    assert (value.kind, value.reason) == (
        wire.KIND_REFUSED, wire.REASON_SUCCESS)


# -------------------------------------- owned outcomes, trusted and exact


def test_wire_source_span_refusal():
    # The existing explicit source span refusal: the one
    # private-resource unavailable 404 outcome.
    outcome = psr._refused()
    assert type(outcome) is psr.SourceSpanRefused
    assert (outcome.kind, outcome.reason) == (
        psr.KIND_REFUSED, psr.REASON_REFUSED)
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        404, "source-unavailable", "resource unavailable")
    # A value outside the owner's exact fixed pair is not the
    # explicit source outcome.
    for tampered in (
        psr.SourceSpanRefused("OTHER", psr.REASON_REFUSED),
        psr.SourceSpanRefused(psr.KIND_REFUSED, "other"),
        psr.SourceSpanRefused("OTHER", "other"),
    ):
        value = _refused(tampered, reason=wire.REASON_UNKNOWN)
        assert not isinstance(value, wire.RouteRefusalWire)


@pytest.mark.parametrize("reason", pegen.PROVIDER_REASONS)
def test_wire_provider_failure(reason):
    # The established typed provider failure maps only from its
    # existing bounded outcome.
    outcome = pegen.EvidenceProviderFailure(reason)
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        502, "provider-failure", "downstream service unavailable")
    # A reason outside the bounded outcome vocabulary is not the
    # trusted provider outcome.
    for foreign in ("synthetic arbitrary reason", ["synthetic"], 1, None):
        value = _refused(
            pegen.EvidenceProviderFailure(foreign),
            reason=wire.REASON_UNKNOWN)
        assert not isinstance(value, wire.RouteRefusalWire)


def test_wire_insufficient_stays_success():
    # The explicit insufficient-evidence outcome stays a distinct
    # success for its existing owner; it is never projected as a
    # failure.
    outcome = pegen.EvidenceInsufficient()
    value = _refused(outcome, reason=wire.REASON_SUCCESS)
    assert not isinstance(value, wire.RouteRefusalWire)
    # A reason outside the owner's fixed default is not its value.
    for foreign in ("synthetic arbitrary reason", ["synthetic"]):
        value = _refused(
            pegen.EvidenceInsufficient(foreign), reason=wire.REASON_UNKNOWN)
        assert not isinstance(value, wire.RouteRefusalWire)


@pytest.mark.parametrize(
    ("request_id", "valid"),
    [
        pytest.param(REQUEST_ID, True, id="normal"),
        pytest.param("r" * 128, True, id="bound-128"),
        pytest.param("", False, id="empty"),
        pytest.param("r" * 129, False, id="over-128"),
        pytest.param(b"req", False, id="bytes"),
        pytest.param(5, False, id="int"),
        pytest.param(None, False, id="none"),
        pytest.param("\ud800", False, id="unencodable"),
    ],
)
def test_wire_bounded_request_identity(request_id, valid):
    outcome = psr._refused()
    value = wire.project_route_refusal(outcome, request_id)
    if valid:
        assert type(value) is wire.RouteRefusalWire
        assert value.request_id == request_id
    else:
        assert type(value) is wire.RefusalToProject
        assert (value.kind, value.reason) == (
            wire.KIND_REFUSED, wire.REASON_REQUEST_ID)
    # Even an attributable owned failure cannot be projected under
    # an invalid bound identity.
    failure = pra.OnlineRouteRefused("malformed")
    value = wire.project_route_refusal(failure, request_id)
    if valid:
        assert type(value) is wire.RouteRefusalWire
        assert value.request_id == request_id
    else:
        assert (value.kind, value.reason) == (
            wire.KIND_REFUSED, wire.REASON_REQUEST_ID)


def test_wire_foreign_and_ambiguous_outcomes():
    # A foreign, ambiguous or unbounded typed value releases
    # nothing.
    for foreign in (
        object(),
        {},
        ["malformed"],
        "malformed",
        b"malformed",
        rob.OnlineRequestRefused("malformed"),
        por.OnlineRequestShapeRefused("question", "question"),
        pooa.OnlineOperationOutcome(pooa._OPERATION_DENIED),
    ):
        value = _refused(foreign, reason=wire.REASON_UNKNOWN)
        assert not isinstance(value, wire.RouteRefusalWire)


def test_wire_nominal_outcome_fields_refuse_to_project():
    # A nominal owned outcome is re-admitted field for field before
    # any comparison or lookup: a changed, inconsistent or malformed
    # typed value releases no private value and no ordinary
    # exception.
    # The 422 wire carries a field only when the exact allowlisted
    # field matches its established reason.
    for outcome in (
        pra.OnlineRouteRefused("limit", "question"),
        pra.OnlineRouteRefused("limit"),
        pra.OnlineRouteRefused("body", "question"),
        pra.OnlineRouteRefused("question", "corpus_ids"),
        pra.OnlineRouteRefused("malformed", "limit"),
    ):
        value = _refused(outcome, reason=wire.REASON_UNKNOWN)
        assert not isinstance(value, wire.RouteRefusalWire)
    # The consistent nominal outcomes keep their fixed wires.
    value = _wire(pra.OnlineRouteRefused("body"))
    assert (value.status, value.field) == (422, None)
    value = _wire(pra.OnlineRouteRefused("limit", "limit"))
    assert (value.status, value.field) == (422, "limit")
    # A changed or malformed primitive field releases nothing, and
    # no ordinary exception escapes the mapper.
    mutated = pra.OnlineRouteRefused("malformed")
    mutated.reason = ["bogus"]
    _refused(mutated, reason=wire.REASON_UNKNOWN)
    mutated.reason = 5
    _refused(mutated, reason=wire.REASON_UNKNOWN)
    mutated.reason = "malformed"
    mutated.field = 5
    _refused(mutated, reason=wire.REASON_UNKNOWN)
    mutated.field = ["bogus"]
    _refused(mutated, reason=wire.REASON_UNKNOWN)
    mutated.field = None
    assert type(_wire(mutated)) is wire.RouteRefusalWire
    # The same nominal validation on the source and provider
    # outcome fields.
    for tampered in (
        psr.SourceSpanRefused(5, psr.REASON_REFUSED),
        psr.SourceSpanRefused(psr.KIND_REFUSED, 5),
        psr.SourceSpanRefused(["REFUSED"], ["source span refused"]),
    ):
        value = _refused(tampered, reason=wire.REASON_UNKNOWN)
        assert not isinstance(value, wire.RouteRefusalWire)
    for foreign in (5, ["synthetic"], None):
        value = _refused(
            pegen.EvidenceProviderFailure(foreign),
            reason=wire.REASON_UNKNOWN)
        assert not isinstance(value, wire.RouteRefusalWire)
    value = _refused(
        pegen.EvidenceInsufficient(5), reason=wire.REASON_UNKNOWN)
    assert not isinstance(value, wire.RouteRefusalWire)


def test_wire_content_free(tmp_path):
    # The raw exception text, private source identity, caller field
    # names and backend details stay outside the wire value.
    payload = _payload(operations=SOURCE_ONLY_OPERATIONS)
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    big = dict(_search_doc())
    big["question"] = "a" * 20000
    outcome = _route_call(_raw(big), reader=reader)
    assert type(outcome) is pra.OnlineRouteRefused
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        413, "body-too-large", "request body too large")
    # The supplied body content never enters the wire value.
    assert "a" * 20000 not in repr(value)
    assert QUESTION not in repr(value)
    # The concrete denial discloses no principal, grant or
    # operation material.
    denial = _route_call(_raw(_search_doc()), reader=_reader(root))
    assert type(denial) is pra.OnlineRouteRefused
    value = _wire(denial)
    assert dataclasses.asdict(value) == _full_wire(
        403, "operation-denied", "request refused")
    assert PRINCIPAL_ID not in repr(value)
    assert "sources:read" not in repr(value)
    assert VERIFIER.hex() not in repr(value)
    # The refusal to project carries only its fixed kind and reason.
    refused = _refused(object(), reason=wire.REASON_UNKNOWN)
    assert (refused.kind, refused.reason) == (
        wire.KIND_REFUSED, wire.REASON_UNKNOWN)
    assert repr(refused) == (
        "RefusalToProject(kind='REFUSED', "
        "reason='unknown outcome refused')")


def test_wire_field_only_for_typed_shape():
    # The normal allowlisted field enters the 422 wire value only
    # when the typed validation established it, and never any other
    # wire value.
    for reason, field in (
        ("limit", "limit"),
        ("question", "question"),
        ("response_language", "response_language"),
        ("body", None),
    ):
        outcome = pra.OnlineRouteRefused(reason, field)
        value = _wire(outcome)
        assert value.status == 422
        assert value.field == field
        if field is not None:
            assert field in por.FIELD_NAMES
    # The server-side shape cause keeps its fixed response without
    # a field.
    value = _wire(pra.OnlineRouteRefused("config"))
    assert (value.status, value.field) == (500, None)
    for outcome in (
        pra.OnlineRouteRefused("malformed"),
        pra.OnlineRouteRefused(pooa._OPERATION_DENIED),
        pra.OnlineRouteRefused(pooa._DEADLINE_EXPIRED),
        pra.OnlineRouteRefused("refused"),
        pra.OnlineRouteRefused("request-id"),
        psr._refused(),
        pegen.EvidenceProviderFailure(pegen.PROVIDER_REASONS[0]),
    ):
        value = _wire(outcome)
        assert value.field is None


# --------------------------- reviewed HTTP envelope and slot owners

# The test-side fixed wire expectations, independently re-derived
# from the architecture error contract and the established route
# wire values (the module table is never its own oracle).
_EXPECTED_ENVELOPE_WIRES = {
    "body-ceiling": (500, "config-invalid", "internal route failure"),
    "unknown-method": (400, "method-unknown", "request invalid"),
    "malformed-target": (400, "target-malformed", "request invalid"),
    "unknown-route": (404, "source-unavailable", "resource unavailable"),
    "method-not-allowed": (400, "method-not-allowed", "request invalid"),
    "body-framing-missing": (400, "body-framing-missing",
                             "request body invalid"),
    "body-framing-ambiguous": (400, "body-framing-ambiguous",
                               "request body invalid"),
    "body-length-exceeds-cap": (413, "body-too-large",
                                "request body too large"),
    "unexpected-body": (400, "body-unexpected", "request body invalid"),
}
_EXPECTED_SLOT_WIRES = {
    psl._SLOT_LIMIT: (429, "capacity-exhausted", "capacity unavailable"),
    psl._SLOT_DEADLINE_EXPIRED: (504, "deadline-exceeded",
                                 "deadline exceeded"),
    psl._SLOT_REFUSED: (500, "route-internal", "internal route failure"),
}

_EXPECTED_BODY_READ_WIRES = {
    "body-length-exceeds-cap": (413, "body-too-large",
                                "request body too large"),
    "short-read": (400, "body-incomplete",
                   "request body invalid"),
    "read-refused": (500, "route-internal", "internal route failure"),
    "envelope": (500, "route-internal", "internal route failure"),
    "stream": (500, "route-internal", "internal route failure"),
    "ceiling": (500, "config-invalid", "internal route failure"),
    pooa._DEADLINE_EXPIRED: (504, "deadline-exceeded",
                             "deadline exceeded"),
    "refused": (500, "route-internal", "internal route failure"),
}

# The test-side fixed serving input wire expectations,
# independently re-derived from the architecture error contract
# and the established wire values the reviewed owner re-issues
# (the module table is never its own oracle).
_EXPECTED_INPUT_WIRES = {
    "authorization": (400, "request-invalid", "request invalid"),
    "body-ceiling": (500, "config-invalid", "internal route failure"),
    "body-framing-ambiguous": (400, "body-framing-ambiguous",
                               "request body invalid"),
    "body-framing-missing": (400, "body-framing-missing",
                             "request body invalid"),
    "body-length-exceeds-cap": (413, "body-too-large",
                                "request body too large"),
    "bound": (500, "config-invalid", "internal route failure"),
    "ceiling": (500, "config-invalid", "internal route failure"),
    "continuation": (400, "request-invalid", "request invalid"),
    pooa._DEADLINE_EXPIRED: (504, "deadline-exceeded",
                             "deadline exceeded"),
    "end-mismatch": (500, "route-internal", "internal route failure"),
    "envelope": (500, "route-internal", "internal route failure"),
    "field-syntax": (400, "request-invalid", "request invalid"),
    "head-incomplete": (400, "request-invalid", "request invalid"),
    "head-oversized": (400, "request-invalid", "request invalid"),
    "identity-mismatch": (500, "route-internal",
                          "internal route failure"),
    "malformed-target": (400, "target-malformed", "request invalid"),
    "method-not-allowed": (400, "method-not-allowed",
                           "request invalid"),
    "read-refused": (500, "route-internal", "internal route failure"),
    "refused": (500, "route-internal", "internal route failure"),
    "request-id": (500, "request-identity",
                   "internal route failure"),
    "request-line": (400, "request-invalid", "request invalid"),
    "result": (500, "route-internal", "internal route failure"),
    "route-mismatch": (500, "route-internal", "internal route failure"),
    "scheme": (401, "unauthenticated", "request unauthenticated"),
    "short-read": (400, "body-incomplete", "request body invalid"),
    "stream": (500, "route-internal", "internal route failure"),
    "supplied-value": (401, "unauthenticated",
                       "request unauthenticated"),
    "transfer-framing": (400, "request-invalid", "request invalid"),
    "unknown-method": (400, "method-unknown", "request invalid"),
    "unknown-route": (404, "source-unavailable",
                      "resource unavailable"),
    "unexpected-body": (400, "body-unexpected", "request body invalid"),
}


def test_wire_envelope_body_limit_via_reviewed_owner():
    # The definite configured body limit from the reviewed envelope
    # admission: the genuine owner refusal, one bounded declaration
    # over the trusted ceiling, before any body read.
    with pytest.raises(phe.HTTPEnvelopeRefused) as caught:
        phe.admit_http_envelope(
            "POST", "/v1/search",
            body_length_declarations=("999999",),
            body_ceiling_bytes=1024,
        )
    outcome = caught.value
    assert type(outcome) is phe.HTTPEnvelopeRefused
    assert outcome.reason == "body-length-exceeds-cap"
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        413, "body-too-large", "request body too large")
    # The declared length and the target stay outside the wire
    # value.
    assert "999999" not in repr(value)
    assert "/v1/search" not in repr(value)


@pytest.mark.parametrize("cause", sorted(_EXPECTED_ENVELOPE_WIRES))
def test_wire_envelope_finite_table(cause):
    # Every reviewed envelope cause keeps its fixed content-free
    # wire value, with no field on any envelope wire value.
    outcome = phe.HTTPEnvelopeRefused(cause)
    assert type(outcome) is phe.HTTPEnvelopeRefused
    value = _wire(outcome)
    status, code, message = _EXPECTED_ENVELOPE_WIRES[cause]
    assert dataclasses.asdict(value) == _full_wire(
        status, code, message)
    assert value.field is None


def test_wire_unknown_route_indistinguishable_from_source_refusal():
    # The unknown target keeps the exact non-disclosing 404 wire
    # value the existing explicit source span refusal carries, so an
    # unavailable source target stays indistinguishable from an
    # unauthorized one.
    span = _wire(psr._refused())
    unknown = _wire(phe.HTTPEnvelopeRefused("unknown-route"))
    for field in ("status", "code", "message", "field"):
        assert getattr(unknown, field) == getattr(span, field)
    # The malformed target shape is a request syntax violation, not
    # a resource observation: it keeps the fixed 400 request value
    # and never the 404 resource value.
    malformed = _wire(phe.HTTPEnvelopeRefused("malformed-target"))
    assert malformed.status == 400
    assert (malformed.code, malformed.message) != (
        span.code, span.message)


def test_wire_slot_capacity_via_reviewed_owner():
    # The full pool limit from the reviewed serving slot owner: the
    # genuine bounded queue limit outcome, with no principal, count
    # or token on the wire.
    queue = psl.ServingOperationQueue(1)
    item = queue.enqueue("req-slot-1", time.monotonic() + 5.0)
    assert type(item) is psl.ServingPendingItem
    outcome = queue.enqueue("req-slot-1", time.monotonic() + 5.0)
    assert type(outcome) is psl.ServingSlotOutcome
    assert outcome.kind == psl._SLOT_LIMIT
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        429, "capacity-exhausted", "capacity unavailable")
    assert "req-slot-1" not in repr(value)


def test_wire_slot_deadline_via_reviewed_owner():
    # The definite expiry against the one original end from the
    # reviewed serving slot owner: a spent end returns the bounded
    # private outcome before any queue work.
    queue = psl.ServingOperationQueue(1)
    outcome = queue.enqueue("req-slot-2", time.monotonic() - 1.0)
    assert type(outcome) is psl.ServingSlotOutcome
    assert outcome.kind == psl._SLOT_DEADLINE_EXPIRED
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        504, "deadline-exceeded", "deadline exceeded")
    assert len(queue) == 0


def test_wire_slot_generic_refused():
    # The one generic slot refused cause: the bounded generic
    # server-side result.
    outcome = psl._REFUSED_OUTCOME
    assert type(outcome) is psl.ServingSlotOutcome
    assert outcome.kind == psl._SLOT_REFUSED
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        500, "route-internal", "internal route failure")


@pytest.mark.parametrize(
    ("request_id", "valid"),
    [
        pytest.param(REQUEST_ID, True, id="normal"),
        pytest.param("r" * 128, True, id="bound-128"),
        pytest.param("", False, id="empty"),
        pytest.param("r" * 129, False, id="over-128"),
        pytest.param(b"req", False, id="bytes"),
        pytest.param(5, False, id="int"),
        pytest.param(None, False, id="none"),
        pytest.param("\ud800", False, id="unencodable"),
    ],
)
def test_wire_transport_bounded_request_identity(request_id, valid):
    # The reviewed transport owners reuse the exact trusted
    # request-ID admission: the representative envelope and slot
    # outcomes project only under a bounded valid identity.
    for outcome in (phe.HTTPEnvelopeRefused("unknown-route"),
                    psl._LIMIT_OUTCOME):
        value = wire.project_route_refusal(outcome, request_id)
        if valid:
            assert type(value) is wire.RouteRefusalWire
            assert value.request_id == request_id
        else:
            assert type(value) is wire.RefusalToProject
            assert (value.kind, value.reason) == (
                wire.KIND_REFUSED, wire.REASON_REQUEST_ID)


class _ObservableStr(str):
    # A str subclass whose comparison methods are observable: the
    # exact-type re-admission must refuse it before any comparison
    # or hashing.
    observed = []

    def __eq__(self, other):
        self.observed.append("eq")
        return super().__eq__(other)

    def __hash__(self):
        self.observed.append("hash")
        return super().__hash__()


class _ObservableForeign:
    # A foreign object with observable comparison methods: it must
    # never enter a comparison, hashing or formatting.
    observed = []

    def __eq__(self, other):
        self.observed.append("eq")
        return False

    def __hash__(self):
        self.observed.append("hash")
        return 0

    def __str__(self):
        self.observed.append("str")
        return "synthetic foreign object"


class _CarriedMarker(ValueError):
    # An ordinary exception carrying a marker in its text: the
    # projection never reads exception text or args.
    def __init__(self):
        super().__init__(
            "http envelope refused: body-length-exceeds-cap")


class _EnvelopeSubclass(phe.HTTPEnvelopeRefused):
    # A subclass of the reviewed owner carrying a marker in its
    # type chain: the exact-type dispatch refuses it.
    def __init__(self):
        super().__init__("body-length-exceeds-cap")


class _EnvelopeLookalike(Exception):
    # A foreign exception with the owner's admitted cause: the
    # exact-type dispatch refuses it.
    def __init__(self):
        super().__init__("http envelope refused")
        self.reason = "body-length-exceeds-cap"


class _SlotLookalike:
    # A foreign value with the owner's admitted kind: the
    # exact-type dispatch refuses it.
    kind = psl._SLOT_LIMIT


def test_wire_transport_foreign_objects_refuse_to_project():
    # A foreign, ambiguous or unbounded typed value releases
    # nothing, even when it carries the reviewed owners' admitted
    # causes or markers, and its observable methods are never
    # entered.
    _ObservableStr.observed.clear()
    _ObservableForeign.observed.clear()
    for foreign in (
        _CarriedMarker(),
        _EnvelopeSubclass(),
        _EnvelopeLookalike(),
        _SlotLookalike(),
        ValueError("http envelope refused: body-ceiling"),
        psl.ServingSlotOutcome(_ObservableStr("serving-slot-limit")),
        psl.ServingSlotOutcome(_ObservableForeign()),
    ):
        value = _refused(foreign, reason=wire.REASON_UNKNOWN)
        assert not isinstance(value, wire.RouteRefusalWire)
    assert _ObservableStr.observed == []
    assert _ObservableForeign.observed == []
    # The subclass and the lookalike keep their fixed owner values
    # untouched, witnessed on the exact owner types.
    assert _EnvelopeSubclass().reason == "body-length-exceeds-cap"
    assert _EnvelopeLookalike().reason == "body-length-exceeds-cap"


def test_wire_transport_nominal_fields_refuse_to_project():
    # The reviewed transport outcomes are re-admitted field for
    # field before any comparison or lookup: a changed, inconsistent
    # or malformed typed value releases no private value and no
    # ordinary exception.
    # The envelope cause re-admits the exact str cause.
    # The owner itself admits no foreign cause at construction.
    for foreign in (5, ["synthetic"], "synthetic arbitrary reason"):
        with pytest.raises(ValueError):
            phe.HTTPEnvelopeRefused(foreign)
    mutated = phe.HTTPEnvelopeRefused("body-ceiling")
    for foreign in (5, ["synthetic"], None, _ObservableForeign(),
                    "synthetic arbitrary reason"):
        mutated.reason = foreign
        value = _refused(mutated, reason=wire.REASON_UNKNOWN)
        assert not isinstance(value, wire.RouteRefusalWire)
    _ObservableStr.observed.clear()
    mutated.reason = _ObservableStr("body-ceiling")
    _refused(mutated, reason=wire.REASON_UNKNOWN)
    assert _ObservableStr.observed == []
    # The consistent nominal outcome keeps its fixed wire, and an
    # exception-carried marker in the args never replaces the
    # admitted cause.
    mutated.reason = "body-ceiling"
    mutated.args = ("synthetic marker: body-length-exceeds-cap",)
    value = _wire(mutated)
    assert dataclasses.asdict(value) == _full_wire(
        *wire._ENVELOPE_WIRES["body-ceiling"])
    # The slot kind re-admits the exact str kind.
    for foreign in (5, ["synthetic"], None, _ObservableForeign(),
                    "synthetic arbitrary reason",
                    _ObservableStr("serving-slot-limit")):
        value = _refused(
            psl.ServingSlotOutcome(foreign), reason=wire.REASON_UNKNOWN)
        assert not isinstance(value, wire.RouteRefusalWire)
    # The fixed slot outcomes keep their wires.
    for kind in psl.SLOT_OUTCOME_REASONS:
        status, code, message = _EXPECTED_SLOT_WIRES[kind]
        value = _wire(psl.ServingSlotOutcome(kind))
        assert dataclasses.asdict(value) == _full_wire(
            status, code, message)
        assert value.field is None


def test_wire_transport_missing_nominal_fields_refuse_to_project():
    # An incomplete nominal owner value -- the exact type with its
    # nominal field never initialized -- releases the established
    # fixed refusal to project with no public payload, and no
    # ordinary exception escapes the mapper.
    envelope = phe.HTTPEnvelopeRefused.__new__(phe.HTTPEnvelopeRefused)
    assert not hasattr(envelope, "reason")
    value = _refused(envelope, reason=wire.REASON_UNKNOWN)
    assert not isinstance(value, wire.RouteRefusalWire)
    slot = psl.ServingSlotOutcome.__new__(psl.ServingSlotOutcome)
    assert not hasattr(slot, "kind")
    value = _refused(slot, reason=wire.REASON_UNKNOWN)
    assert not isinstance(value, wire.RouteRefusalWire)


def test_wire_transport_content_free():
    # The supplied declaration, target and identity material and the
    # owner's exception text stay outside the wire value.
    with pytest.raises(phe.HTTPEnvelopeRefused) as caught:
        phe.admit_http_envelope(
            "POST", "/v1/search",
            body_length_declarations=("999999",),
            body_ceiling_bytes=1024,
        )
    value = _wire(caught.value)
    assert dataclasses.asdict(value) == _full_wire(
        413, "body-too-large", "request body too large")
    for private in ("999999", "/v1/search", "POST",
                    "http envelope refused"):
        assert private not in repr(value)
    # The slot outcomes disclose no principal, route, request
    # content, count or token.
    queue = psl.ServingOperationQueue(1)
    queue.enqueue("req-slot-3", time.monotonic() + 5.0)
    outcome = queue.enqueue("req-slot-3", time.monotonic() + 5.0)
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        429, "capacity-exhausted", "capacity unavailable")
    assert "req-slot-3" not in repr(value)
    assert type(value.field) is type(None)
# ------------------------ reviewed fixed body read refusal owner
# The reviewed fixed body read owner is witnessed through the
# genuine bounded read over a disposable connected socket pair
# (the module table is never its own oracle), with the finite
# table, the foreign and nominal field controls and the
# content-free witness.


def _body_envelope(declared):
    # The exact route-consistent search envelope the reviewed
    # fixed body read owner re-admits: one bounded declaration and
    # no identity fields.
    return phe.AdmittedHTTPEnvelope(
        phe.HTTPRouteKind.SEARCH, "POST", None, None, None, declared)


def test_wire_body_read_short_read_via_reviewed_owner():
    # The definite end of stream before the declared length from
    # the reviewed fixed body read owner: the genuine bounded read
    # over a disposable connected socket pair, one bounded
    # declaration past the bytes actually carried.
    client, server = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    body = b"canary-short-read-" + b"z" * 16
    envelope = _body_envelope(len(body) + 4)
    server.sendall(body)
    server.close()
    with pytest.raises(pbod.FixedBodyReadRefused) as caught:
        pbod.read_fixed_online_body(
            client, envelope,
            end=time.monotonic() + 5.0, body_ceiling_bytes=65536)
    outcome = caught.value
    assert type(outcome) is pbod.FixedBodyReadRefused
    assert outcome.reason == "short-read"
    assert outcome.args == ("fixed body read refused",)
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        400, "body-incomplete", "request body invalid")
    # The collected byte and the declaration stay outside the
    # wire value.
    assert "canary-short-read-" not in repr(value)
    client.close()


def test_wire_body_read_body_length_exceeds_cap_via_reviewed_owner():
    # The declared body excess over the configured ceiling from
    # the reviewed fixed body read owner: the genuine bounded
    # refusal before any read, with the declaration and the
    # ceiling kept outside the wire value.
    client, server = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    envelope = _body_envelope(1024)
    with pytest.raises(pbod.FixedBodyReadRefused) as caught:
        pbod.read_fixed_online_body(
            client, envelope,
            end=time.monotonic() + 5.0, body_ceiling_bytes=512)
    outcome = caught.value
    assert type(outcome) is pbod.FixedBodyReadRefused
    assert outcome.reason == "body-length-exceeds-cap"
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        413, "body-too-large", "request body too large")
    assert "1024" not in repr(value)
    assert "512" not in repr(value)
    client.close()
    server.close()


def test_wire_body_read_deadline_via_reviewed_owner():
    # The definite expiry against the one original end from the
    # reviewed fixed body read owner: a spent end refuses before
    # any I/O, and a budget exhausted in the poll-backed read
    # releases the same fixed definite refusal.
    client, server = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    envelope = _body_envelope(16)
    with pytest.raises(pbod.FixedBodyReadRefused) as caught:
        pbod.read_fixed_online_body(
            client, envelope,
            end=time.monotonic() - 0.05, body_ceiling_bytes=65536)
    outcome = caught.value
    assert outcome.reason == pooa._DEADLINE_EXPIRED
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        504, "deadline-exceeded", "deadline exceeded")
    # The budget exhausted in the read: the connected server
    # carries no byte and the bounded transfer waits until the
    # one original end.
    with pytest.raises(pbod.FixedBodyReadRefused) as caught:
        pbod.read_fixed_online_body(
            client, envelope,
            end=time.monotonic() + 0.2, body_ceiling_bytes=65536)
    outcome = caught.value
    assert outcome.reason == pooa._DEADLINE_EXPIRED
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        504, "deadline-exceeded", "deadline exceeded")
    client.close()
    server.close()


def test_wire_body_read_completion_returns_exact_bytes():
    # The bounded read completion: the exact declared bytes
    # escape, the owned original socket state is restored once,
    # the trailing byte the input owner already retains stays
    # with the stream, and the success bytes are foreign to the
    # projection boundary.
    client, server = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    body = b"canary-completion-" + b"q" * 8
    envelope = _body_envelope(len(body))
    server.sendall(body + b"+")
    server.close()
    complete = pbod.read_fixed_online_body(
        client, envelope,
        end=time.monotonic() + 5.0, body_ceiling_bytes=65536)
    assert complete == body
    assert client.gettimeout() is None
    # The trailing byte stays with the stream for its owner.
    client.setblocking(False)
    try:
        assert client.recv(1) == b"+"
    finally:
        client.setblocking(True)
    # The success bytes are foreign to the projection boundary.
    _refused(complete, reason=wire.REASON_UNKNOWN)
    client.close()


@pytest.mark.parametrize("reason", sorted(pbod.FIXED_BODY_READ_REASONS))
def test_wire_body_read_finite_table(reason):
    # Every reviewed fixed body read cause keeps its fixed
    # content-free wire value, with no field on any body read wire
    # value.
    outcome = pbod.FixedBodyReadRefused(reason)
    assert type(outcome) is pbod.FixedBodyReadRefused
    value = _wire(outcome)
    status, code, message = _EXPECTED_BODY_READ_WIRES[reason]
    assert dataclasses.asdict(value) == _full_wire(
        status, code, message)
    assert value.field is None


class _BodyReadSubclass(pbod.FixedBodyReadRefused):
    # A subclass of the reviewed owner: the exact-type dispatch
    # refuses it.
    def __init__(self):
        super().__init__("short-read")


class _BodyReadLookalike(ValueError):
    # A foreign exception with the owner's admitted cause: the
    # exact-type dispatch refuses it.
    def __init__(self):
        super().__init__("fixed body read refused")
        self.reason = "short-read"


def test_wire_body_read_foreign_objects_refuse_to_project():
    # A foreign, ambiguous or unbounded typed value releases
    # nothing, even when it carries the reviewed owner's admitted
    # causes, and the nominal cause re-admits the exact str cause
    # before any comparison or lookup.
    for foreign in (
        _BodyReadSubclass(),
        _BodyReadLookalike(),
        ValueError("fixed body read refused"),
        ValueError("short-read"),
    ):
        value = _refused(foreign, reason=wire.REASON_UNKNOWN)
        assert not isinstance(value, wire.RouteRefusalWire)
    # The nominal cause re-admits the exact str cause: a changed,
    # inconsistent or malformed typed value refuses without payload
    # and without an ordinary exception.
    mutated = pbod.FixedBodyReadRefused("short-read")
    for foreign in (5, ["synthetic"], None, _ObservableForeign(),
                    "synthetic arbitrary reason"):
        mutated.reason = foreign
        value = _refused(mutated, reason=wire.REASON_UNKNOWN)
        assert not isinstance(value, wire.RouteRefusalWire)
    _ObservableStr.observed.clear()
    mutated.reason = _ObservableStr("short-read")
    _refused(mutated, reason=wire.REASON_UNKNOWN)
    assert _ObservableStr.observed == []
    # The consistent nominal outcome keeps its fixed wire, and an
    # exception-carried marker in the args never replaces the
    # admitted cause.
    mutated.reason = "short-read"
    mutated.args = ("synthetic marker: body-length-exceeds-cap",)
    value = _wire(mutated)
    assert dataclasses.asdict(value) == _full_wire(
        400, "body-incomplete", "request body invalid")
    assert "synthetic marker" not in repr(value)


def test_wire_body_read_missing_nominal_fields_refuse_to_project():
    # An incomplete nominal owner value -- the exact type with
    # its nominal field never initialized -- releases the
    # established fixed refusal to project with no public payload,
    # and no ordinary exception escapes the mapper.
    outcome = pbod.FixedBodyReadRefused.__new__(pbod.FixedBodyReadRefused)
    assert not hasattr(outcome, "reason")
    value = _refused(outcome, reason=wire.REASON_UNKNOWN)
    assert not isinstance(value, wire.RouteRefusalWire)


def test_wire_body_read_content_free():
    # The collected byte, the declared and configured values and
    # the owner's exception text stay outside the wire value.
    client, server = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    body = b"canary-content-free-" + b"m" * 8
    envelope = _body_envelope(len(body) + 4)
    server.sendall(body)
    server.close()
    with pytest.raises(pbod.FixedBodyReadRefused) as caught:
        pbod.read_fixed_online_body(
            client, envelope,
            end=time.monotonic() + 5.0, body_ceiling_bytes=65536)
    value = _wire(caught.value)
    assert dataclasses.asdict(value) == _full_wire(
        400, "body-incomplete", "request body invalid")
    for private in (
        "canary-content-free-",
        (b"canary-content-free-" + b"m" * 8).decode(),
        str(len(body) + 4),
        "65536",
        "fixed body read refused",
    ):
        assert private not in repr(value)
    client.close()


# --------------------------- reviewed serving input owner


def _serving_input_head(auth, declared):
    # The exact route-consistent search head the reviewed serving
    # input owner re-admits over the disposable test socket.
    return (
        b"POST /v1/search HTTP/1.1\r\nHost: synthetic-014\r\n"
        b"Authorization: " + auth +
        b"\r\nContent-Length: " + str(declared).encode("ascii") +
        b"\r\n\r\n"
    )


def _serving_input_call(client, root):
    return psin.read_online_serving_input(
        client,
        end=time.monotonic() + 5.0,
        head_bound_bytes=8192,
        read_bound_bytes=1024,
        body_ceiling_bytes=4096,
        request_id=REQUEST_ID,
        reader=_reader(root),
        max_result_count=MAX_RESULT_COUNT,
        supported_retrieval_modes=MODES,
        supported_response_languages=LANGUAGES,
    )


def test_wire_serving_input_auth_framing_via_reviewed_owner(tmp_path):
    # The malformed authorization framing from the reviewed
    # serving input owner: the genuine bounded entry over a
    # disposable connected socket pair, the strict Bearer single-
    # space field form refused before any body read.
    root = _make_root(tmp_path / "input-auth", 1, _payload())
    client, server = socket.socketpair(socket.AF_UNIX,
                                       socket.SOCK_STREAM)
    server.sendall(_serving_input_head(b"Bearer" + SUPPLIED, 64))
    server.close()
    with pytest.raises(psin.ServingInputRefused) as caught:
        _serving_input_call(client, root)
    outcome = caught.value
    assert type(outcome) is psin.ServingInputRefused
    assert outcome.reason == "scheme"
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        401, "unauthenticated", "request unauthenticated")
    document = wire.render_refusal_document(value, REQUEST_ID, 8192)
    assert type(document) is wire.RefusalDocument
    assert document.status == 401
    assert json.loads(document.body)["request_id"] == REQUEST_ID
    assert SUPPLIED not in document.body
    client.close()


def test_wire_serving_input_body_cap_via_reviewed_owner(tmp_path):
    # The over-cap body declaration from the reviewed serving
    # input owner: the genuine bounded entry over a disposable
    # connected socket pair, the bounded declaration refused
    # before any body read.
    root = _make_root(tmp_path / "input-cap", 1, _payload())
    client, server = socket.socketpair(socket.AF_UNIX,
                                       socket.SOCK_STREAM)
    server.sendall(_serving_input_head(b"Bearer " + SUPPLIED, 5000))
    server.close()
    with pytest.raises(psin.ServingInputRefused) as caught:
        _serving_input_call(client, root)
    outcome = caught.value
    assert type(outcome) is psin.ServingInputRefused
    assert outcome.reason == "body-length-exceeds-cap"
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        413, "body-too-large", "request body too large")
    document = wire.render_refusal_document(value, REQUEST_ID, 8192)
    assert type(document) is wire.RefusalDocument
    assert document.status == 413
    assert json.loads(document.body)["request_id"] == REQUEST_ID
    assert SUPPLIED not in document.body
    client.close()


@pytest.mark.parametrize("cause", sorted(_EXPECTED_INPUT_WIRES))
def test_wire_serving_input_finite_table(cause):
    # Every reviewed serving input cause keeps its fixed
    # content-free wire value, with no field on any serving input
    # wire value.
    outcome = psin.ServingInputRefused(cause)
    assert type(outcome) is psin.ServingInputRefused
    value = _wire(outcome)
    status, code, message = _EXPECTED_INPUT_WIRES[cause]
    assert dataclasses.asdict(value) == _full_wire(
        status, code, message)
    assert value.field is None


class _ServingInputSubclass(psin.ServingInputRefused):
    # A subclass of the reviewed owner: the exact-type dispatch
    # refuses it.
    def __init__(self):
        super().__init__("scheme")


class _ServingInputLookalike(ValueError):
    # A foreign exception with the owner's admitted cause: the
    # exact-type dispatch refuses it.
    def __init__(self):
        super().__init__("serving input refused")
        self.reason = "scheme"


def test_wire_serving_input_foreign_and_nominal_refuse_to_project():
    # A foreign, ambiguous or unbounded typed value releases
    # nothing, even when it carries the reviewed owner's admitted
    # cause, and the nominal cause re-admits the exact str cause
    # before any comparison or lookup.
    for foreign in (5, ["synthetic"], None,
                    "synthetic arbitrary reason"):
        with pytest.raises(ValueError):
            psin.ServingInputRefused(foreign)
    for foreign in (
        _ServingInputSubclass(),
        _ServingInputLookalike(),
        ValueError("serving input refused"),
        ValueError("scheme"),
        hsrf.ServingRequestHandoffRefused("route-mismatch"),
    ):
        value = _refused(foreign, reason=wire.REASON_UNKNOWN)
        assert not isinstance(value, wire.RouteRefusalWire)
    # The incomplete nominal value -- the exact type with its
    # nominal field never initialized -- releases the established
    # fixed refusal to project with no public payload.
    missing = psin.ServingInputRefused.__new__(
        psin.ServingInputRefused)
    assert not hasattr(missing, "reason")
    value = _refused(missing, reason=wire.REASON_UNKNOWN)
    assert not isinstance(value, wire.RouteRefusalWire)
    # The nominal cause re-admits the exact str cause: a changed,
    # inconsistent or malformed typed value refuses without
    # payload and without an ordinary exception.
    mutated = psin.ServingInputRefused("scheme")
    for foreign in (5, ["synthetic"], None, _ObservableForeign(),
                    "synthetic arbitrary reason"):
        mutated.reason = foreign
        value = _refused(mutated, reason=wire.REASON_UNKNOWN)
        assert not isinstance(value, wire.RouteRefusalWire)
    _ObservableForeign.observed.clear()
    _ObservableStr.observed.clear()
    mutated.reason = _ObservableStr("scheme")
    _refused(mutated, reason=wire.REASON_UNKNOWN)
    assert _ObservableStr.observed == []
    assert _ObservableForeign.observed == []
    # The consistent nominal outcome keeps its fixed wire, and an
    # exception-carried marker in the args never replaces the
    # admitted cause.
    mutated.reason = "scheme"
    mutated.args = ("synthetic marker: supplied-value",)
    value = _wire(mutated)
    assert dataclasses.asdict(value) == _full_wire(
        401, "unauthenticated", "request unauthenticated")
    assert "synthetic marker" not in repr(value)


def test_wire_serving_input_content_free():
    # The supplied byte and the owner's exception text stay
    # outside the wire value and the complete document bytes.
    outcome = psin.ServingInputRefused("supplied-value")
    value = _wire(outcome)
    assert dataclasses.asdict(value) == _full_wire(
        401, "unauthenticated", "request unauthenticated")
    assert SUPPLIED.decode() not in repr(value)
    assert "serving input refused" not in repr(value)
    document = wire.render_refusal_document(value, REQUEST_ID, 8192)
    assert type(document) is wire.RefusalDocument
    assert document.body == _document_bytes(
        "unauthenticated", "request unauthenticated")
    assert SUPPLIED not in document.body


# ---------------------- complete JSON document for the serving owner
# The complete document step is witnessed through the real typed
# refusal projection for each owned outcome family (the module
# table is never its own oracle): the test-side expected bytes are
# independently re-derived from the architecture error contract
# (16.4: the stable code, the safe message and the request ID, the
# bounded field-level explanation only for the 422 shape rows), and
# the staged synthetic fixture passes the released bytes through the
# existing stage for the exact fixed HTTP framing.

# A multibyte request identifier: its UTF-8 encoded byte count
# exceeds its character count.
MULTIBYTE_REQUEST_ID = "req-\u017e-\u010d-\u0161"  # z, c, s


def _document_bytes(code, message, request_id=REQUEST_ID, field=None):
    # The test-side complete ordered document bytes, independently
    # re-derived from the architecture error contract.
    document = {"code": code, "message": message,
                "request_id": request_id}
    if field is not None:
        document["field"] = field
    return json.dumps(
        document, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8", errors="strict")


def _refused_document(value, request_id, body_cap_bytes,
                      reason=wire.REASON_UNKNOWN):
    document = wire.render_refusal_document(
        value, request_id, body_cap_bytes)
    assert type(document) is wire.RefusalToProject
    assert (document.kind, document.reason) == (
        wire.KIND_REFUSED, reason)
    assert not isinstance(document, wire.RefusalDocument)
    return document


def test_document_public_api_surface():
    assert [
        field.name for field in dataclasses.fields(wire.RefusalDocument)
    ] == ["status", "body"]
    parameters = inspect.signature(
        wire.render_refusal_document).parameters
    assert list(parameters) == ["value", "request_id", "body_cap_bytes"]
    for parameter in parameters.values():
        assert parameter.kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
    parameters = inspect.signature(
        wire.make_profile_unavailable_refusal).parameters
    assert list(parameters) == ["request_id"]
    for parameter in parameters.values():
        assert parameter.kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
    parameters = inspect.signature(
        wire.verify_profile_unavailable_document).parameters
    assert list(parameters) == ["body"]
    for parameter in parameters.values():
        assert parameter.kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
    # The exact document rows are built once from the current
    # projection tables and the special exact rows, with the
    # established field association per row: the 422 shape rows
    # keep the exact allowlisted field their cause establishes, and
    # every other row carries no field.
    expected_rows = {}
    for reason, entry in wire._ROUTE_WIRES.items():
        expected_rows[entry] = wire._SHAPE_FIELDS.get(reason)
    for table in (wire._ENVELOPE_WIRES, wire._SLOT_WIRES,
                      wire._BODY_READ_WIRES, wire._INPUT_WIRES):
        for entry in table.values():
            assert entry[0] != 422
            expected_rows[entry] = None
    expected_rows[(404, "source-unavailable",
                   "resource unavailable")] = None
    expected_rows[(502, "provider-failure",
                   "downstream service unavailable")] = None
    expected_rows[(503, "profile-unavailable",
                   "serving profile unavailable")] = None
    expected_rows[(503, "scope-unavailable", "query scope unavailable")] = None
    assert wire._DOCUMENT_ROWS == expected_rows
    for (status, code, message), field in wire._DOCUMENT_ROWS.items():
        assert status in wire.WIRE_STATUSES
        if status == 422 and field is not None:
            assert field in por.FIELD_NAMES
        else:
            assert field is None
    # The document value is frozen and slotted: no later mutation
    # and no instance dictionary.
    value = wire.RefusalDocument(404, b"{}")
    with pytest.raises(dataclasses.FrozenInstanceError):
        value.status = 200
    assert not hasattr(value, "__dict__")


# The test-side complete document bytes per owned route outcome
# family, independently re-derived from the architecture error
# contract: the complete ordered document carries code, message and
# request_id, with the established field only for the 422 shape
# row.
_EXPECTED_DOCUMENT_ROUTE_FAMILIES = {
    "body-too-large": (
        413,
        b'{"code":"body-too-large",'
        b'"message":"request body too large",'
        b'"request_id":"req-route-1"}'),
    "malformed": (
        400,
        b'{"code":"body-malformed",'
        b'"message":"request body invalid",'
        b'"request_id":"req-route-1"}'),
    "limit": (
        422,
        b'{"code":"request-limit",'
        b'"message":"request field invalid",'
        b'"request_id":"req-route-1",'
        b'"field":"limit"}'),
    "operation-denied": (
        403,
        b'{"code":"operation-denied",'
        b'"message":"request refused",'
        b'"request_id":"req-route-1"}'),
    "unauthenticated": (
        401,
        b'{"code":"unauthenticated",'
        b'"message":"request unauthenticated",'
        b'"request_id":"req-route-1"}'),
    "deadline": (
        504,
        b'{"code":"deadline-exceeded",'
        b'"message":"deadline exceeded",'
        b'"request_id":"req-route-1"}'),
    "route": (
        500,
        b'{"code":"route-internal",'
        b'"message":"internal route failure",'
        b'"request_id":"req-route-1"}'),
    "config": (
        500,
        b'{"code":"config-invalid",'
        b'"message":"internal route failure",'
        b'"request_id":"req-route-1"}'),
}


def _document_route_outcome(tmp_path, case):
    # The genuine fixed-end admitted route outcome for the owned
    # route outcome family.
    payload = _payload(
        operations=(
            SOURCE_ONLY_OPERATIONS
            if case == "operation-denied" else SEARCH_OPERATIONS))
    root = _make_root(tmp_path / case, 1, payload)
    if case == "body-too-large":
        big = dict(_search_doc())
        big["question"] = "a" * 20000
        raw = _raw(big)
    elif case == "malformed":
        raw = b'{"question": '
    elif case == "limit":
        raw = _raw(dict(_search_doc(), limit=0))
    else:
        raw = _raw(_search_doc())
    kwargs = {}
    if case == "unauthenticated":
        kwargs["supplied_bytes"] = SUPPLIED_OTHER
    if case == "deadline":
        kwargs["end"] = time.monotonic() - 0.01
    if case == "route":
        kwargs["route"] = "bogus"
    if case == "config":
        kwargs["max_result_count"] = 0
    return _route_call(raw, reader=_reader(root), **kwargs)


def test_document_route_wire_families_via_genuine_route(tmp_path):
    # The real typed refusal projection for each owned route
    # outcome family: the complete ordered document bytes with the
    # established field only when the exact finite row defines it,
    # and the projected status with no separate body field.
    for case in sorted(_EXPECTED_DOCUMENT_ROUTE_FAMILIES):
        outcome = _document_route_outcome(tmp_path, case)
        assert type(outcome) is pra.OnlineRouteRefused
        status, expected = _EXPECTED_DOCUMENT_ROUTE_FAMILIES[case]
        value = _wire(outcome)
        assert value.status == status
        document = wire.render_refusal_document(
            value, REQUEST_ID, 8192)
        assert type(document) is wire.RefusalDocument
        assert document.status == status
        assert document.body == expected


@pytest.mark.parametrize(
    ("outcome", "expected"),
    [
        pytest.param(
            phe.HTTPEnvelopeRefused(cause),
            _EXPECTED_ENVELOPE_WIRES[cause],
            id="envelope-" + cause)
        for cause in sorted(_EXPECTED_ENVELOPE_WIRES)
    ]
    + [
        pytest.param(
            psl.ServingSlotOutcome(kind),
            _EXPECTED_SLOT_WIRES[kind],
            id="slot-" + kind)
        for kind in sorted(_EXPECTED_SLOT_WIRES)
    ]
    + [
        pytest.param(
            pbod.FixedBodyReadRefused(reason),
            _EXPECTED_BODY_READ_WIRES[reason],
            id="body-read-" + reason)
        for reason in sorted(_EXPECTED_BODY_READ_WIRES)
    ]
    + [
        pytest.param(
            psr._refused(),
            (404, "source-unavailable", "resource unavailable"),
            id="source-span"),
    ]
    + [
        pytest.param(
            pegen.EvidenceProviderFailure(reason),
            (502, "provider-failure", "downstream service unavailable"),
            id="provider-" + reason)
        for reason in pegen.PROVIDER_REASONS
    ]
    + [
        pytest.param(
            psin.ServingInputRefused(cause),
            _EXPECTED_INPUT_WIRES[cause],
            id="serving-input-" + cause)
        for cause in sorted(_EXPECTED_INPUT_WIRES)
    ],
)
def test_document_owner_wire_families(outcome, expected):
    # The real typed refusal projection for each reviewed owner
    # family retains its published value on the complete document
    # bytes, with no field on any non-422 row.
    value = _wire(outcome)
    status, code, message = expected
    assert (value.status, value.code, value.message, value.field) == (
        status, code, message, None)
    document = wire.render_refusal_document(value, REQUEST_ID, 8192)
    assert type(document) is wire.RefusalDocument
    assert document.status == status
    assert document.body == _document_bytes(code, message)


def test_document_multibyte_request_identity_counts_encoded_bytes():
    # The exact byte cap and the one-byte-over control count the
    # encoded bytes, including multibyte request identifiers: the
    # UTF-8 byte count of the identifier, not its character count,
    # is what the trusted cap admits.
    identifier = MULTIBYTE_REQUEST_ID.encode("utf-8")
    assert len(MULTIBYTE_REQUEST_ID) < len(identifier)
    value = _wire(psr._refused(), request_id=MULTIBYTE_REQUEST_ID)
    assert value.request_id == MULTIBYTE_REQUEST_ID
    expected = _document_bytes(
        "source-unavailable", "resource unavailable",
        request_id=MULTIBYTE_REQUEST_ID)
    assert identifier in expected
    document = wire.render_refusal_document(
        value, MULTIBYTE_REQUEST_ID, len(expected))
    assert type(document) is wire.RefusalDocument
    assert document.status == 404
    assert document.body == expected
    characters = len(expected.decode("utf-8"))
    assert len(expected) > characters
    # A cap at the complete document's character count, below the
    # encoded byte count, and the one-byte-over cap each withhold
    # the document.
    _refused_document(value, MULTIBYTE_REQUEST_ID, characters)
    _refused_document(value, MULTIBYTE_REQUEST_ID, len(expected) - 1)


class _DocumentLookalike:
    # A foreign value with the nominal wire fields and observable
    # comparison methods: it must never enter a comparison,
    # hashing or formatting.
    observed = []

    def __init__(self):
        self.status = 404
        self.code = "source-unavailable"
        self.message = "resource unavailable"
        self.request_id = REQUEST_ID
        self.field = None

    def __eq__(self, other):
        self.observed.append("eq")
        return False

    def __hash__(self):
        self.observed.append("hash")
        return 0

    def __str__(self):
        self.observed.append("str")
        return "synthetic document lookalike"


class _WireSubclass(wire.RouteRefusalWire):
    # A subclass of the nominal wire type: the exact-type
    # admission refuses it.
    def __init__(self):
        super().__init__(
            404, "source-unavailable", "resource unavailable",
            REQUEST_ID, None)


def test_document_foreign_and_incomplete_values_refuse():
    # A foreign, ambiguous or unbounded value releases no document
    # bytes, even when it carries the nominal wire fields, and its
    # observable methods are never entered.
    _DocumentLookalike.observed.clear()
    _ObservableStr.observed.clear()
    _ObservableForeign.observed.clear()
    for foreign in (
        object(),
        {},
        ["malformed"],
        "malformed",
        b"malformed",
        _DocumentLookalike(),
        _WireSubclass(),
    ):
        _refused_document(foreign, REQUEST_ID, 8192)
    assert _DocumentLookalike.observed == []
    assert _ObservableStr.observed == []
    assert _ObservableForeign.observed == []
    # The existing fixed inability-to-project result is a synthetic
    # projection failure: it carries no usable bytes.
    for reason in (wire.REASON_REQUEST_ID, wire.REASON_SUCCESS,
                   wire.REASON_UNKNOWN):
        _refused_document(
            wire.RefusalToProject(wire.KIND_REFUSED, reason),
            REQUEST_ID, 8192)
    # An incomplete nominal value -- the exact type with its
    # nominal fields never initialized -- releases the fixed
    # content-free refusal with no ordinary exception.
    incomplete = wire.RouteRefusalWire.__new__(wire.RouteRefusalWire)
    assert not hasattr(incomplete, "status")
    _refused_document(incomplete, REQUEST_ID, 8192)
    # A changed or malformed primitive field releases nothing, and
    # no ordinary exception escapes the renderer; the nominal value
    # is frozen, so each changed field is witnessed on a fresh
    # instance of the exact type.
    for foreign in (5, ["synthetic"], None, _ObservableForeign(),
                    _ObservableStr("resource unavailable")):
        _refused_document(
            wire.RouteRefusalWire(
                404, "source-unavailable", foreign, REQUEST_ID, None),
            REQUEST_ID, 8192)
    for foreign in (5, ["synthetic"], None, True,
                    _ObservableForeign()):
        _refused_document(
            wire.RouteRefusalWire(
                404, foreign, "resource unavailable", REQUEST_ID, None),
            REQUEST_ID, 8192)
    for foreign in (5, ["synthetic"], None,
                    _ObservableStr("source-unavailable")):
        _refused_document(
            wire.RouteRefusalWire(
                404, "source-unavailable", foreign, REQUEST_ID, None),
            REQUEST_ID, 8192)
    for foreign in (5, ["synthetic"], None, b"req"):
        _refused_document(
            wire.RouteRefusalWire(
                404, "source-unavailable", "resource unavailable",
                foreign, None),
            REQUEST_ID, 8192)
    for foreign in (5, ["synthetic"], b"question",
                    _ObservableForeign()):
        _refused_document(
            wire.RouteRefusalWire(
                404, "source-unavailable", "resource unavailable",
                REQUEST_ID, foreign),
            REQUEST_ID, 8192)
    _ObservableStr.observed.clear()
    _ObservableForeign.observed.clear()
    document = wire.render_refusal_document(
        _wire(psr._refused()), REQUEST_ID, 8192)
    assert type(document) is wire.RefusalDocument
    assert document.body == _document_bytes(
        "source-unavailable", "resource unavailable")
    assert _ObservableStr.observed == []
    assert _ObservableForeign.observed == []


def test_document_mismatched_row_and_field_association():
    # The projection's complete finite status, code, message and
    # field associations are the sole admission source: a
    # mismatched row or an inconsistent optional field yields the
    # existing content-free shape.
    for mismatched in (
        # A foreign status outside the finite wire set.
        wire.RouteRefusalWire(200, "ok", "fine", REQUEST_ID, None),
        # A known triple with a changed status.
        wire.RouteRefusalWire(
            503, "provider-failure", "downstream service unavailable",
            REQUEST_ID, None),
        # A known triple with a changed code.
        wire.RouteRefusalWire(
            502, "changed-code", "downstream service unavailable",
            REQUEST_ID, None),
        # A known triple with a changed message.
        wire.RouteRefusalWire(
            404, "source-unavailable", "changed message", REQUEST_ID,
            None),
        # Established rows carrying a field they do not define.
        wire.RouteRefusalWire(
            403, "operation-denied", "request refused", REQUEST_ID,
            "question"),
        wire.RouteRefusalWire(
            429, "capacity-exhausted", "capacity unavailable",
            REQUEST_ID, "limit"),
        wire.RouteRefusalWire(
            504, "deadline-exceeded", "deadline exceeded", REQUEST_ID,
            "history"),
        # The 422 shape rows with the wrong allowlisted field or
        # missing their established field.
        wire.RouteRefusalWire(
            422, "request-question", "request field invalid",
            REQUEST_ID, "limit"),
        wire.RouteRefusalWire(
            422, "request-question", "request field invalid",
            REQUEST_ID, None),
        # The closed body-shape row keeps no field.
        wire.RouteRefusalWire(
            422, "request-body", "request field invalid", REQUEST_ID,
            "body"),
    ):
        _refused_document(mismatched, REQUEST_ID, 8192)
    # The consistent rows keep their documents: the 422 shape row
    # with its established field, the body-shape row without.
    question = wire.RouteRefusalWire(
        422, "request-question", "request field invalid", REQUEST_ID,
        "question")
    document = wire.render_refusal_document(question, REQUEST_ID, 8192)
    assert type(document) is wire.RefusalDocument
    assert document.body == _document_bytes(
        "request-question", "request field invalid", field="question")
    body_row = wire.RouteRefusalWire(
        422, "request-body", "request field invalid", REQUEST_ID, None)
    document = wire.render_refusal_document(body_row, REQUEST_ID, 8192)
    assert document.body == _document_bytes(
        "request-body", "request field invalid")


@pytest.mark.parametrize(
    ("request_id", "valid"),
    [
        pytest.param(REQUEST_ID, True, id="normal"),
        pytest.param(MULTIBYTE_REQUEST_ID, True, id="multibyte"),
        pytest.param("r" * 128, True, id="bound-128"),
        pytest.param("", False, id="empty"),
        pytest.param("r" * 129, False, id="over-128"),
        pytest.param(b"req", False, id="bytes"),
        pytest.param(5, False, id="int"),
        pytest.param(None, False, id="none"),
        pytest.param("\ud800", False, id="unencodable"),
    ],
)
def test_document_request_identity_binding(request_id, valid):
    # The matching bounded server identity is bound before
    # serialization: a mismatched or unbounded identity yields the
    # existing content-free shape.
    bound = request_id if valid else REQUEST_ID
    value = _wire(psr._refused(), request_id=bound)
    document = wire.render_refusal_document(value, request_id, 8192)
    if valid:
        assert type(document) is wire.RefusalDocument
        assert document.body == _document_bytes(
            "source-unavailable", "resource unavailable",
            request_id=request_id)
    else:
        assert (document.kind, document.reason) == (
            wire.KIND_REFUSED, wire.REASON_REQUEST_ID)
    # A mismatched identity on the otherwise consistent value
    # withholds the document as well.
    document = wire.render_refusal_document(value, "req-other", 8192)
    assert (document.kind, document.reason) == (
        wire.KIND_REFUSED, wire.REASON_REQUEST_ID)


@pytest.mark.parametrize(
    "cap",
    [
        pytest.param(0, id="zero"),
        pytest.param(-1, id="negative"),
        pytest.param(True, id="bool"),
        pytest.param(1.0, id="float"),
        pytest.param("8192", id="str"),
        pytest.param(None, id="none"),
    ],
)
def test_document_untrusted_cap_refuses(cap):
    value = _wire(psr._refused())
    _refused_document(value, REQUEST_ID, cap)


def test_document_exact_byte_cap_and_one_byte_over():
    value = _wire(psr._refused())
    expected = _document_bytes(
        "source-unavailable", "resource unavailable")
    exact = len(expected)
    document = wire.render_refusal_document(value, REQUEST_ID, exact)
    assert type(document) is wire.RefusalDocument
    assert document.body == expected
    document = wire.render_refusal_document(value, REQUEST_ID, exact + 1)
    assert type(document) is wire.RefusalDocument
    # The one-byte-over control withholds the document.
    _refused_document(value, REQUEST_ID, exact - 1)


def test_document_staged_through_existing_stage():
    # The staged synthetic fixture: the complete UTF-8 JSON bytes
    # and the exact fixed HTTP framing through the existing stage,
    # with the projected status and no separate body field.
    value = _wire(psl.ServingSlotOutcome(psl._SLOT_LIMIT))
    expected = _document_bytes(
        "capacity-exhausted", "capacity unavailable")
    document = wire.render_refusal_document(
        value, REQUEST_ID, len(expected))
    assert type(document) is wire.RefusalDocument
    assert document.status == 429
    assert document.body == expected
    staged = resp.stage_http_response(
        document.status, resp.CONTENT_JSON, document.body,
        end=time.monotonic() + 20.0, body_cap_bytes=len(expected))
    assert type(staged) is resp.HTTPResponseStaged
    assert staged.status == 429
    assert staged.body is document.body
    assert staged.head == (
        b"HTTP/1.1 429 Too Many Requests\r\n"
        b"Content-Type: application/json\r\n"
        b"Content-Length: " + str(len(expected)).encode("ascii")
        + b"\r\nConnection: close\r\n\r\n")
    # The multibyte request identifier: the declared length is the
    # encoded byte count of the complete body.
    value = _wire(psr._refused(), request_id=MULTIBYTE_REQUEST_ID)
    expected = _document_bytes(
        "source-unavailable", "resource unavailable",
        request_id=MULTIBYTE_REQUEST_ID)
    document = wire.render_refusal_document(
        value, MULTIBYTE_REQUEST_ID, len(expected))
    staged = resp.stage_http_response(
        document.status, resp.CONTENT_JSON, document.body,
        end=time.monotonic() + 20.0, body_cap_bytes=len(expected))
    assert type(staged) is resp.HTTPResponseStaged
    assert staged.status == 404
    assert staged.body is document.body
    assert staged.head == (
        b"HTTP/1.1 404 Not Found\r\n"
        b"Content-Type: application/json\r\n"
        b"Content-Length: " + str(len(expected)).encode("ascii")
        + b"\r\nConnection: close\r\n\r\n")
    # The stage's own cap withholds the over-cap document.
    refused = resp.stage_http_response(
        document.status, resp.CONTENT_JSON, document.body,
        end=time.monotonic() + 20.0,
        body_cap_bytes=len(expected) - 1)
    assert type(refused) is resp.HTTPResponseStagingRefused


# ------------------- owned serving-profile unavailable refusal row
# The one private owned application refusal: the fixed 503 status,
# the stable profile-unavailable code and the fixed safe message,
# produced by the private refusal producer, rendered by the exact
# bounded document operation and staged by the existing stage for
# the exact fixed HTTP framing.  The configured answer gate
# consumes this refusal in its own later scope.


def test_profile_unavailable_producer_and_row():
    # The private refusal producer releases the finite wire value
    # for the exact trusted request identity, with the fixed safe
    # row and no field; the bounded identity admission is its only
    # refusal.
    value = wire.make_profile_unavailable_refusal(REQUEST_ID)
    assert (value.status, value.code, value.message,
            value.request_id, value.field) == (
        503, "profile-unavailable", "serving profile unavailable",
        REQUEST_ID, None)
    assert value.status in wire.WIRE_STATUSES
    assert wire._PROFILE_UNAVAILABLE_WIRE == (
        503, "profile-unavailable", "serving profile unavailable")
    assert wire._DOCUMENT_ROWS[wire._PROFILE_UNAVAILABLE_WIRE] is None
    for invalid in ("", "r" * 129, b"req", 5, None, "\ud800"):
        refused = wire.make_profile_unavailable_refusal(invalid)
        assert type(refused) is wire.RefusalToProject
        assert (refused.kind, refused.reason) == (
            wire.KIND_REFUSED, wire.REASON_REQUEST_ID)
    value = wire.make_profile_unavailable_refusal(MULTIBYTE_REQUEST_ID)
    assert value.request_id == MULTIBYTE_REQUEST_ID
    # The finite pre-decode byte bound of the owned row is
    # re-derived on the test side: the exact serialized row with
    # an empty request identity, plus the request identity limit
    # counted at six serialized bytes per character for JSON
    # escaping.
    bound = (len(_document_bytes(
                 "profile-unavailable", "serving profile unavailable",
                 request_id=""))
             + 6 * cr.MAX_REQUEST_ID)
    assert wire._PROFILE_UNAVAILABLE_DOCUMENT_MAX_BYTES == bound


def test_profile_unavailable_document_exact_bytes_and_cap():
    # The exact bounded JSON renderer keeps the complete ordered
    # document, the projected status with no separate body field,
    # the exact encoded byte count and the trusted cap.
    value = wire.make_profile_unavailable_refusal(REQUEST_ID)
    expected = _document_bytes(
        "profile-unavailable", "serving profile unavailable")
    document = wire.render_refusal_document(
        value, REQUEST_ID, len(expected))
    assert type(document) is wire.RefusalDocument
    assert document.status == 503
    assert document.body == expected
    # The multibyte request identifier: the UTF-8 encoded byte
    # count, not the character count, is what the trusted cap
    # admits.
    value = wire.make_profile_unavailable_refusal(MULTIBYTE_REQUEST_ID)
    expected = _document_bytes(
        "profile-unavailable", "serving profile unavailable",
        request_id=MULTIBYTE_REQUEST_ID)
    document = wire.render_refusal_document(
        value, MULTIBYTE_REQUEST_ID, len(expected))
    assert type(document) is wire.RefusalDocument
    assert document.body == expected
    # The one-byte-over cap and a mismatched server identity
    # withhold the document.
    _refused_document(value, MULTIBYTE_REQUEST_ID, len(expected) - 1)
    document = wire.render_refusal_document(
        value, REQUEST_ID, 8192)
    assert (document.kind, document.reason) == (
        wire.KIND_REFUSED, wire.REASON_REQUEST_ID)


def test_profile_unavailable_mixed_rows_and_field_refuse():
    # The projection's complete finite status, code, message and
    # field associations are the sole admission source: a mixed
    # status, code or message on the owned row, and any validation
    # field on the row, release no document bytes.
    for mismatched in (
        wire.RouteRefusalWire(
            503, "capacity-exhausted", "serving profile unavailable",
            REQUEST_ID, None),
        wire.RouteRefusalWire(
            503, "profile-unavailable", "resource unavailable",
            REQUEST_ID, None),
        wire.RouteRefusalWire(
            502, "profile-unavailable", "serving profile unavailable",
            REQUEST_ID, None),
        wire.RouteRefusalWire(
            429, "profile-unavailable", "serving profile unavailable",
            REQUEST_ID, None),
        wire.RouteRefusalWire(
            503, "profile-unavailable", "serving profile unavailable",
            REQUEST_ID, "question"),
        wire.RouteRefusalWire(
            503, "profile-unavailable", "serving profile unavailable",
            REQUEST_ID, "limit"),
    ):
        _refused_document(mismatched, REQUEST_ID, 8192)


@pytest.mark.parametrize(
    ("body", "owned"),
    [
        pytest.param(
            _document_bytes("profile-unavailable",
                            "serving profile unavailable"),
            True, id="exact"),
        pytest.param(
            _document_bytes("profile-unavailable",
                            "serving profile unavailable",
                            request_id=MULTIBYTE_REQUEST_ID),
            True, id="multibyte"),
        pytest.param(b"", False, id="empty"),
        pytest.param(b"{}", False, id="empty-document"),
        pytest.param(b"malformed", False, id="malformed"),
        pytest.param(
            _document_bytes("profile-unavailable", "changed message"),
            False, id="changed-message"),
        pytest.param(
            _document_bytes("capacity-exhausted",
                            "serving profile unavailable"),
            False, id="mixed-code"),
        pytest.param(
            json.dumps(
                {"message": "serving profile unavailable",
                 "request_id": REQUEST_ID,
                 "code": "profile-unavailable"},
                separators=(",", ":")).encode("utf-8"),
            False, id="reordered-keys"),
        pytest.param(
            _document_bytes("profile-unavailable",
                            "serving profile unavailable",
                            field="question"),
            False, id="established-field"),
        pytest.param(
            _document_bytes("profile-unavailable",
                            "serving profile unavailable") + b" ",
            False, id="trailing-byte"),
        pytest.param(
            _document_bytes("profile-unavailable",
                            "serving profile unavailable",
                            request_id="r" * 129),
            False, id="unbounded-identity"),
        pytest.param("profile-unavailable document", False,
                     id="not-bytes"),
    ],
)
def test_profile_unavailable_document_verification(body, owned):
    # The exact owned document check admits only the complete
    # bounded document of the owned row; a malformed document, a
    # foreign code, message or identity, an established field on
    # the row, or any non-canonical byte difference releases
    # nothing and no ordinary exception.
    assert wire.verify_profile_unavailable_document(body) is owned


def test_profile_unavailable_staged_through_existing_stage():
    # The staged synthetic fixture: the private refusal producer
    # and the existing serving route response stage, proving the
    # literal 503 Service Unavailable, application/json, the exact
    # byte length and the fixed Connection close over the bounded
    # complete UTF-8 JSON with code, message and the exact trusted
    # request ID.
    value = wire.make_profile_unavailable_refusal(REQUEST_ID)
    expected = _document_bytes(
        "profile-unavailable", "serving profile unavailable")
    document = wire.render_refusal_document(
        value, REQUEST_ID, len(expected))
    assert type(document) is wire.RefusalDocument
    assert document.status == 503
    assert document.body == expected
    staged = resp.stage_http_response(
        document.status, resp.CONTENT_JSON, document.body,
        end=time.monotonic() + 20.0, body_cap_bytes=len(expected))
    assert type(staged) is resp.HTTPResponseStaged
    assert staged.status == 503
    assert staged.body is document.body
    assert staged.head == (
        b"HTTP/1.1 503 Service Unavailable\r\n"
        b"Content-Type: application/json\r\n"
        b"Content-Length: " + str(len(expected)).encode("ascii")
        + b"\r\nConnection: close\r\n\r\n")
    # The multibyte request identifier: the declared length is the
    # encoded byte count of the complete body.
    value = wire.make_profile_unavailable_refusal(MULTIBYTE_REQUEST_ID)
    expected = _document_bytes(
        "profile-unavailable", "serving profile unavailable",
        request_id=MULTIBYTE_REQUEST_ID)
    document = wire.render_refusal_document(
        value, MULTIBYTE_REQUEST_ID, len(expected))
    staged = resp.stage_http_response(
        document.status, resp.CONTENT_JSON, document.body,
        end=time.monotonic() + 20.0, body_cap_bytes=len(expected))
    assert type(staged) is resp.HTTPResponseStaged
    assert staged.status == 503
    assert staged.body is document.body
    assert (f"Content-Length: {len(expected)}\r\n").encode("ascii") \
        in staged.head
    # The stage's own cap withholds the over-cap document, and a
    # mixed-row document under the explicit 503 keeps the fixed
    # combination refusal.
    refused = resp.stage_http_response(
        document.status, resp.CONTENT_JSON, document.body,
        end=time.monotonic() + 20.0,
        body_cap_bytes=len(expected) - 1)
    assert type(refused) is resp.HTTPResponseStagingRefused
    assert refused.reason == resp.REASON_CAP
    foreign = _document_bytes(
        "capacity-exhausted", "capacity unavailable")
    refused = resp.stage_http_response(
        503, resp.CONTENT_JSON, foreign,
        end=time.monotonic() + 20.0, body_cap_bytes=len(foreign))
    assert type(refused) is resp.HTTPResponseStagingRefused
    assert refused.reason == resp.REASON_COMBINATION


def test_profile_unavailable_longest_escaped_identity_reaches_bound():
    # The longest admissible identity that JSON escaping stretches
    # to the bound: every ESC character serializes to six bytes,
    # so the complete owned document reaches exactly the finite
    # pre-decode byte bound and is still admitted, while one byte
    # past the bound is withheld before decoding.
    longest = "\x1b" * cr.MAX_REQUEST_ID
    value = wire.make_profile_unavailable_refusal(longest)
    assert type(value) is wire.RouteRefusalWire
    expected = _document_bytes(
        "profile-unavailable", "serving profile unavailable",
        request_id=longest)
    assert len(expected) == wire._PROFILE_UNAVAILABLE_DOCUMENT_MAX_BYTES
    document = wire.render_refusal_document(
        value, longest, len(expected))
    assert type(document) is wire.RefusalDocument
    assert document.body == expected
    assert wire.verify_profile_unavailable_document(document.body) is True
    assert wire.verify_profile_unavailable_document(
        document.body + b" ") is False


def test_profile_unavailable_verifier_pre_decode_bound(monkeypatch):
    # The oversized foreign body is withheld before any Unicode
    # decoding or JSON parsing: the decoder is never called, and
    # the existing stage refuses it without staged bytes.
    bound = wire._PROFILE_UNAVAILABLE_DOCUMENT_MAX_BYTES
    oversized = b"x" * (bound + 1)
    calls = []

    class _RecorderJson:
        def loads(self, *args, **kwargs):
            calls.append("loads")
            return json.loads(*args, **kwargs)

        def __getattr__(self, name):
            return getattr(json, name)

    monkeypatch.setattr(wire, "json", _RecorderJson())
    assert wire.verify_profile_unavailable_document(oversized) is False
    assert calls == []
    refused = resp.stage_http_response(
        503, resp.CONTENT_JSON, oversized,
        end=time.monotonic() + 20.0, body_cap_bytes=len(oversized))
    assert type(refused) is resp.HTTPResponseStagingRefused
    assert refused.reason == resp.REASON_COMBINATION
    assert calls == []
    assert not hasattr(refused, "head")
    assert not hasattr(refused, "body")


def test_document_content_free(tmp_path):
    # The supplied body content, the private principal, grant and
    # operation material and the owner's exception text stay
    # outside the document bytes, and the refusal to project
    # carries no usable bytes.
    payload = _payload(operations=SOURCE_ONLY_OPERATIONS)
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    big = dict(_search_doc())
    big["question"] = "a" * 20000
    outcome = _route_call(_raw(big), reader=reader)
    document = wire.render_refusal_document(
        _wire(outcome), REQUEST_ID, 8192)
    assert type(document) is wire.RefusalDocument
    text = document.body.decode("utf-8")
    assert "a" * 20000 not in text
    assert QUESTION not in text
    denial = _route_call(_raw(_search_doc()), reader=reader)
    document = wire.render_refusal_document(
        _wire(denial), REQUEST_ID, 8192)
    text = document.body.decode("utf-8")
    for private in (PRINCIPAL_ID, "sources:read", VERIFIER.hex(),
                    "http envelope refused"):
        assert private not in text
    refused = wire.render_refusal_document(
        wire.RefusalToProject(wire.KIND_REFUSED, wire.REASON_UNKNOWN),
        REQUEST_ID, 8192)
    assert type(refused) is wire.RefusalToProject
    assert (refused.kind, refused.reason) == (
        wire.KIND_REFUSED, wire.REASON_UNKNOWN)
    assert REQUEST_ID not in repr(refused)
