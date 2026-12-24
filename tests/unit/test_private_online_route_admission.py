"""Private search and answer route request admission evidence (014).

Offline and fully synthetic: every root is a private temporary directory
owned by the test and every byte is generated here; no real protected
path, supplied_bytes, network route, model or service is touched.  The
joined entry is exercised with the real body parser, the real typed
owner and the existing trusted current policy reader: the test-side
wire emitter is an independent re-derivation of the typed component
grammar, so the composed route is never its own oracle.  One absolute
caller-owned end is witnessed with a controlled monotone clock where
exact phase boundaries are needed; pointer swaps are trusted-writer
fixture operations between genuine reader boundaries; no real wall
behavior is described as a hard guarantee.  Counting wrappers delegate
to the real parser, typed owner, reader, decoder and observed matcher
at the intended boundaries.
"""

import dataclasses
import hashlib
import inspect
import json
import os
from pathlib import Path
import time

import pytest

from slaif_raggedized_helper import policy_selection as selection
from slaif_raggedized_helper import private_online_operation_admission as pooa
from slaif_raggedized_helper import private_online_request as por
from slaif_raggedized_helper import private_online_request_body as rob
from slaif_raggedized_helper import private_online_route_admission as pra
from slaif_raggedized_helper import private_policy_capture as capture
from slaif_raggedized_helper import private_policy_request as ppr
from slaif_raggedized_helper import provenance_records as provenance
from slaif_raggedized_helper import supplied_policy as sp
from slaif_raggedized_helper import supplied_policy_wire as spw
from slaif_raggedized_helper.provenance_records import admit_record

_KIND = "slaif-current-policy-selection-v1"
_SELECTION = "current-policy.json"
_MAGIC = b"slaif-supplied-policy-view-v1\n"
SUPPLIED = b"synthetic-supp-bytes-" + b"a" * 22  # exactly 43
SUPPLIED_OTHER = b"synthetic-supp-bytes-" + b"b" * 22  # exactly 43
PRINCIPAL_ID = "alpha-1"
VERIFIER = hashlib.sha256(SUPPLIED).digest()
SEARCH_OPERATIONS = ("search", "sources:read")
ANSWER_OPERATIONS = ("answer", "sources:read")
SOURCE_ONLY_OPERATIONS = ("sources:read",)
FULL_OPERATIONS = ("answer", "search", "sources:read")
CORPORA = ("corpus-a",)
LABELS = ("label-a",)
DOC_ID = "doc-1"
REVISION_ID = "sha256:" + "0" * 64
SCOPE_DIGEST = "f" * 64
_REFUSED_MESSAGE = "online route request refused"
SAFE_SEARCH_MESSAGE = "online request body refused"
SAFE_SHAPE_MESSAGE = "online request shape refused"
MODES = frozenset({"contextual_hybrid_reranked", "lexical"})
LANGUAGES = frozenset({"sl", "en"})
MAX_RESULT_COUNT = 10
CEILING = 16384
REQUEST_ID = "req-route-1"
QUESTION = "Kako podaljšam rezervacijo za različico 2?"

SEARCH = rob.OnlineRoute.SEARCH
ANSWER = rob.OnlineRoute.ANSWER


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


def _replace_selection(root, generation, payload):
    # Trusted-writer fixture role: publish a new selected record.
    repl = Path(root).parent / ("swap-" + str(generation) + ".json")
    _write_private(repl, _render_selection(generation, len(payload), _digest(payload)))
    os.replace(str(repl), str(Path(root) / _SELECTION))


def _restore_selection(root, data):
    repl = Path(root).parent / "restore.json"
    _write_private(repl, data)
    os.replace(str(repl), str(Path(root) / _SELECTION))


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


def _grants(corpora=CORPORA, versions=(), labels=LABELS):
    return admit_record(
        "Grants",
        {"schema_version": 1, "corpora": corpora, "versions": versions, "labels": labels},
    )


def _expected_policy(operations=SEARCH_OPERATIONS):
    principal = sp.PrincipalSpec(PRINCIPAL_ID, VERIFIER, operations, _grants())
    document = sp.DocumentRule(DOC_ID, ((REVISION_ID, SCOPE_DIGEST),))
    return sp.admit_policy((principal,), (document,))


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


def _counts():
    return {
        "parse": 0,
        "shape": 0,
        "capture": 0,
        "read_selection": 0,
        "admit": 0,
        "match": 0,
        "match_operations": [],
        "order": [],
    }


def _install_counting(
    monkeypatch,
    reader,
    counts,
    *,
    after_capture=None,
    after_admit=None,
    after_match=None,
    after_read=None,
):
    # Counting wrappers that delegate the real functions at the intended
    # boundaries; the real bound methods are always taken from the class,
    # so reinstalls never wrap a prior wrapper.  No production hook is
    # added.
    real_parse = rob.admit_online_request_body
    real_shape = por.admit_online_request
    real_capture = capture.PolicyCaptureReader.capture.__get__(reader, type(reader))
    real_read_selection = capture.PolicyCaptureReader.read_selection.__get__(reader, type(reader))
    real_admit = spw.admit_policy_bytes
    real_match = sp._match_supplied_observed

    def counting_parse(*args, **kwargs):
        counts["parse"] += 1
        counts["order"].append("parse")
        return real_parse(*args, **kwargs)

    def counting_shape(*args, **kwargs):
        counts["shape"] += 1
        counts["order"].append("shape")
        return real_shape(*args, **kwargs)

    def counting_capture(*args, **kwargs):
        counts["capture"] += 1
        counts["order"].append("capture")
        result = real_capture(*args, **kwargs)
        if after_capture is not None:
            after_capture(result)
        return result

    def counting_read_selection(*args, **kwargs):
        counts["read_selection"] += 1
        counts["order"].append("read_selection")
        result = real_read_selection(*args, **kwargs)
        if after_read is not None:
            after_read(result)
        return result

    def counting_admit(data):
        counts["admit"] += 1
        counts["order"].append("admit")
        result = real_admit(data)
        if after_admit is not None:
            after_admit(result)
        return result

    def counting_match(policy, supplied_bytes, operations):
        counts["match"] += 1
        counts["order"].append("match")
        counts["match_operations"].append(tuple(operations))
        try:
            result = real_match(policy, supplied_bytes, operations)
        except sp._OperationDenied:
            if after_match is not None:
                after_match(None)
            raise
        if after_match is not None:
            after_match(result)
        return result

    monkeypatch.setattr(pra, "admit_online_request_body", counting_parse)
    monkeypatch.setattr(pra, "admit_online_request", counting_shape)
    monkeypatch.setattr(reader, "capture", counting_capture)
    monkeypatch.setattr(reader, "read_selection", counting_read_selection)
    monkeypatch.setattr(pooa, "admit_policy_bytes", counting_admit)
    monkeypatch.setattr(pooa, "_match_supplied_observed", counting_match)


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


def _refuse(raw, request_id=REQUEST_ID, **kwargs):
    with pytest.raises(pra.OnlineRouteRefused) as exc:
        _entry(raw, request_id, **kwargs)
    value = exc.value
    assert type(value) is pra.OnlineRouteRefused
    assert isinstance(value, ValueError)
    assert value.args == (_REFUSED_MESSAGE,)
    assert str(value) == _REFUSED_MESSAGE  # content-free outward value
    assert value.reason in pra.ROUTE_REFUSAL_REASONS
    assert value.field is None or value.field in por.FIELD_NAMES
    assert value.__cause__ is None and value.__context__ is None
    return value


def _no_policy_work(counts):
    assert counts["capture"] == 0 and counts["read_selection"] == 0
    assert counts["admit"] == 0 and counts["match"] == 0
    assert counts["match_operations"] == []


# ---------------------------------------------------------------- origins/API


def test_module_origin_is_assigned_worktree():
    # Derived from this test file's resolved physical location
    # (tests/unit/... -> worktree root / src), so a canonical transfer or
    # CI keeps the same fail-closed origin check.
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (pra, rob, por, pooa, capture, selection, sp, spw, provenance, ppr):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), "module origin outside assigned worktree"


def test_public_api_surface():
    assert pra.__all__ == [
        "OnlineRouteAdmission",
        "OnlineRouteRefused",
        "ROUTE_OPERATIONS",
        "ROUTE_REFUSAL_REASONS",
    ]
    parameters = inspect.signature(
        pra._admit_online_route_request_fixed_end
    ).parameters
    assert list(parameters) == [
        "raw",
        "request_id",
        "route",
        "end",
        "reader",
        "supplied_bytes",
        "body_ceiling_bytes",
        "max_result_count",
        "supported_retrieval_modes",
        "supported_response_languages",
    ]
    assert parameters["raw"].kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
    assert parameters["request_id"].kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
    for name in list(parameters)[2:]:
        assert parameters[name].kind is inspect.Parameter.KEYWORD_ONLY
    assert [
        field.name for field in dataclasses.fields(pra.OnlineRouteAdmission)
    ] == ["request_id", "route", "request", "operation", "end"]
    # The owner-chosen fixed operation tuple per trusted route: the
    # already witnessed search and answer bindings.
    assert pra.ROUTE_OPERATIONS == {
        SEARCH: ("search", "sources:read"),
        ANSWER: ("answer", "sources:read"),
    }
    # The fixed content-free cause vocabulary: the parser's causes (its
    # definite body ceiling included), the typed validator's causes, the
    # entry's own request-ID cause and the policy owner's specific
    # denial, one fixed private authentication result, definite expiry
    # and generic refused causes.
    assert pra.ROUTE_REFUSAL_REASONS == (
        rob.REQUEST_BODY_REASONS
        + por.REQUEST_SHAPE_REASONS
        + ("request-id", pooa._UNAUTHENTICATED, pooa._OPERATION_DENIED,
           pooa._DEADLINE_EXPIRED, "refused")
    )
    with pytest.raises(ValueError):
        pra.OnlineRouteRefused("bogus")
    with pytest.raises(ValueError):
        pra.OnlineRouteRefused("question", "not-a-field")
    # The trusted operation map is readable with immutable tuple
    # values, and no caller can replace the fixed route binding.
    assert type(pra.ROUTE_OPERATIONS[SEARCH]) is tuple
    assert type(pra.ROUTE_OPERATIONS[ANSWER]) is tuple
    with pytest.raises(TypeError):
        pra.ROUTE_OPERATIONS[SEARCH] = ("bogus",)
    with pytest.raises(TypeError):
        del pra.ROUTE_OPERATIONS[ANSWER]


# ------------------------------------------------------------ route successes


def test_search_route_success_preserves_admission_route_end_and_request_id(tmp_path, monkeypatch):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    raw = _raw(_search_doc())
    end = time.monotonic() + 20.0
    result = _entry(raw, reader=reader, end=end, ceiling=len(raw))
    # The bounded redacted success envelope.
    assert type(result) is pra.OnlineRouteAdmission
    assert repr(result) == "OnlineRouteAdmission(<redacted>)"
    assert PRINCIPAL_ID not in repr(result) and QUESTION not in repr(result)
    # The trusted server request identity and the chosen route.
    assert result.request_id == REQUEST_ID
    assert result.route is SEARCH
    # The admitted immutable fields, preserved unchanged by the typed
    # owner.
    assert type(result.request) is por.OnlineSearchRequest
    assert result.request.question == QUESTION
    assert result.request.corpus_ids == ("operator-manuals",)
    assert result.request.product == "reservation-service"
    assert result.request.product_version == "2"
    assert result.request.limit == 5
    assert result.request.retrieval_mode == "contextual_hybrid_reranked"
    # The owner-chosen exact route-specific operation binding and the
    # exact legacy record at the same end.
    assert type(result.operation) is pooa.OnlineOperationAdmission
    assert result.operation.required_operations == SEARCH_OPERATIONS
    record = result.operation.admission
    assert type(record) is ppr.PolicyRequestAdmission
    assert record.operations == SEARCH_OPERATIONS
    assert record.principal_id == PRINCIPAL_ID
    assert type(record.grants) is provenance.Grants
    assert record.grants.corpora == CORPORA
    assert record.grants.labels == LABELS
    assert record.policy_id == _expected_policy().policy_id
    assert record.authorization_status == "SUPPLIED_POLICY_MATCH_ONLY"
    # The original end is preserved through every phase, with no
    # relative reset, on the envelope and the exact record.
    assert type(result.end) is float and result.end == end
    assert record._end == end
    assert os.getpid() == record._owner_pid
    assert record._invalid is False
    # The real parser, the real typed owner and the real reader ran in
    # the fixed phase order: parsing and typed validation precede the
    # current policy read, with exactly one observation per policy phase.
    assert counts["order"] == [
        "parse", "shape", "capture", "admit", "match", "read_selection"
    ]
    assert counts["parse"] == 1 and counts["shape"] == 1
    assert counts["capture"] == 1 and counts["read_selection"] == 1
    assert counts["admit"] == 1 and counts["match"] == 1
    assert counts["match_operations"] == [SEARCH_OPERATIONS]
    # The exact body ceiling is admitted: the parse saw the exact bytes.
    assert reader._latched is False
    # The accepted late-result behavior of the exact record is
    # preserved: a stable reread under the original budget still
    # passes...
    assert record.recheck(deadline_ms=30000) is True
    assert counts["read_selection"] == 2
    assert record._end == end
    # ...and a frozen envelope never confers authority.
    with pytest.raises(dataclasses.FrozenInstanceError):
        result.request_id = "other"
    with pytest.raises(dataclasses.FrozenInstanceError):
        result.route = ANSWER
    with pytest.raises(dataclasses.FrozenInstanceError):
        result.end = end + 1.0


def test_answer_route_success_preserves_history_and_binding(tmp_path, monkeypatch):
    payload = _payload(operations=FULL_OPERATIONS)
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    raw = _raw(_answer_doc())
    end = time.monotonic() + 20.0
    result = _entry(raw, route=ANSWER, reader=reader, end=end)
    assert type(result) is pra.OnlineRouteAdmission
    assert result.route is ANSWER
    assert type(result.request) is por.OnlineAnswerRequest
    assert result.request.question == QUESTION
    assert result.request.history == (
        ("user", "Kako podaljšam rezervacijo?"),
        ("assistant", "V meniju Nastavitve."),
    )
    assert result.request.response_language == "sl"
    assert result.operation.required_operations == ANSWER_OPERATIONS
    record = result.operation.admission
    assert type(record) is ppr.PolicyRequestAdmission
    assert record.operations == FULL_OPERATIONS  # the full granted tuple
    assert record.policy_id == _expected_policy(FULL_OPERATIONS).policy_id
    assert result.end == end and record._end == end
    assert counts["order"] == [
        "parse", "shape", "capture", "admit", "match", "read_selection"
    ]
    assert counts["match_operations"] == [ANSWER_OPERATIONS]
    assert record.recheck(deadline_ms=30000) is True
    assert reader._latched is False


def test_distinct_route_tuples_same_end(tmp_path, monkeypatch):
    # One principal whose full allowed operations include answer, search
    # and sources:read: both trusted routes under the same end are
    # returned intact with their distinct owner-chosen bindings, while
    # the full-grant legacy admission is unchanged.
    payload = _payload(operations=FULL_OPERATIONS)
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    end = time.monotonic() + 20.0
    search = _entry(_raw(_search_doc()), reader=reader, end=end)
    answer = _entry(_raw(_answer_doc()), route=ANSWER, reader=reader, end=end)
    assert type(search) is pra.OnlineRouteAdmission
    assert type(answer) is pra.OnlineRouteAdmission
    assert search.route is SEARCH and answer.route is ANSWER
    assert search.operation.required_operations == SEARCH_OPERATIONS
    assert answer.operation.required_operations == ANSWER_OPERATIONS
    assert (
        search.operation.admission.operations
        == answer.operation.admission.operations
        == FULL_OPERATIONS
    )
    assert search.end == end and answer.end == end
    assert search.operation.admission._end == end
    assert answer.operation.admission._end == end
    assert search.operation.admission is not answer.operation.admission
    assert counts["match_operations"] == [SEARCH_OPERATIONS, ANSWER_OPERATIONS]
    assert search.operation.admission.recheck(deadline_ms=30000) is True
    assert answer.operation.admission.recheck(deadline_ms=30000) is True
    assert reader._latched is False


# ------------------------------------------- zero policy reads: parser causes


def test_oversized_body_zero_policy_reads(tmp_path, monkeypatch):
    # The parser's definite body ceiling: the exact accepted ceiling is
    # applied before any decode, and one byte over refuses before any
    # policy read.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    raw = _raw(_search_doc())
    value = _refuse(raw, reader=reader, ceiling=len(raw) - 1)
    assert value.reason == "body-too-large"
    assert value.field is None
    assert counts["parse"] == 1 and counts["shape"] == 0
    _no_policy_work(counts)
    assert reader._latched is False


@pytest.mark.parametrize(
    ("raw", "kwargs", "reason"),
    [
        pytest.param("{}", {}, "raw", id="raw-not-bytes"),
        pytest.param(_raw(_search_doc()), {"ceiling": 0}, "ceiling", id="ceiling-zero"),
        pytest.param(_raw(_search_doc()), {"ceiling": 16.0}, "ceiling", id="ceiling-float"),
        pytest.param(_raw(_search_doc()), {"ceiling": True}, "ceiling", id="ceiling-bool"),
        pytest.param(_raw(_search_doc()), {"route": "search"}, "route", id="route-str"),
        pytest.param(b"\xff\xfe\x00", {}, "utf-8", id="utf-8"),
        pytest.param(b'{"question": "unclosed"', {}, "malformed", id="malformed"),
        pytest.param(b"[1, 2]", {}, "not-object", id="not-object"),
        pytest.param(
            b'{"question": "a", "question": "b"}', {}, "duplicate-key", id="duplicate-key"
        ),
        pytest.param(
            b'{"system_prompt": "x"}', {}, "authority-field", id="authority-field"
        ),
        pytest.param(
            b'{"question": "a", "bogus": 1}', {}, "unknown-field", id="unknown-field"
        ),
        pytest.param(
            b'{"question": "a", "history": []}', {}, "unknown-field", id="answer-field-on-search"
        ),
    ],
)
def test_invalid_body_zero_policy_reads(tmp_path, monkeypatch, raw, kwargs, reason):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    value = _refuse(raw, reader=reader, **kwargs)
    assert value.reason == reason
    assert value.field is None
    assert counts["parse"] == 1 and counts["shape"] == 0
    _no_policy_work(counts)
    assert reader._latched is False


@pytest.mark.parametrize(
    "request_id",
    [
        "",  # below the 1 bound
        "r" * 129,  # above the 128 bound
        b"req",  # not str
        5,  # not str
        None,  # not str
        "\ud800",  # a lone surrogate: not strictly UTF-8 encodable
    ],
    ids=["empty", "over-128", "bytes", "int", "none", "unencodable"],
)
def test_bad_request_id_zero_policy_reads(tmp_path, monkeypatch, request_id):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    value = _refuse(_raw(_search_doc()), request_id=request_id, reader=reader)
    assert value.reason == "request-id"
    assert value.field is None
    # The trusted request identity is admitted before any parse or
    # policy read.
    assert counts["parse"] == 0 and counts["shape"] == 0
    _no_policy_work(counts)
    assert reader._latched is False


# ----------------------------------------- zero policy reads: typed causes


def _typed_cases():
    base = _search_doc()
    cases = []
    for question in ("", "   ", "a" * 8193, "\ud800"):
        cases.append((dict(base, question=question), {}, SEARCH, "question", "question"))
    for corpus_ids in ([], "operator-manuals", ["a"] * 65, [1]):
        cases.append((dict(base, corpus_ids=corpus_ids), {}, SEARCH, "corpus_ids", "corpus_ids"))
    for product in (5, "", "p" * 200001):
        configured = {"ceiling": 262144} if type(product) is str and len(product) > 1000 else {}
        cases.append((dict(base, product=product), configured, SEARCH, "product", "product"))
    for product_version in (5, ""):
        cases.append(
            (dict(base, product_version=product_version), {},
             SEARCH, "product_version", "product_version"))
    for limit in (0, 11, True, 1.5):
        cases.append((dict(base, limit=limit), {}, SEARCH, "limit", "limit"))
    for retrieval_mode in ("bogus", 5):
        cases.append(
            (dict(base, retrieval_mode=retrieval_mode), {},
             SEARCH, "retrieval_mode", "retrieval_mode"))
    abase = _answer_doc()
    for history in ([["user", "a"]] * 33, [["bot", "a"]], [["user", 5]]):
        cases.append((dict(abase, history=history), {}, ANSWER, "history", "history"))
    for response_language in ("fr", 5):
        cases.append(
            (dict(abase, response_language=response_language), {},
             ANSWER, "response_language", "response_language"))
    cases.append((base, {"max_result_count": 0}, SEARCH, "config", None))
    cases.append(
        (base, {"supported_retrieval_modes": frozenset()}, SEARCH, "config", None))
    return cases


@pytest.mark.parametrize(
    ("doc", "configured", "route", "reason", "field"),
    _typed_cases(),
    ids=[
        "question-empty", "question-whitespace", "question-over-8192",
        "question-unencodable", "corpus-ids-empty", "corpus-ids-str",
        "corpus-ids-over-64", "corpus-ids-entry-int", "product-int",
        "product-empty", "product-over-bound", "product-version-int",
        "product-version-empty", "limit-zero", "limit-over-max",
        "limit-bool", "limit-float", "retrieval-mode-unsupported",
        "retrieval-mode-int", "history-over-32", "history-bad-role",
        "history-text-int", "response-language-unsupported",
        "response-language-int", "config-max-result-zero",
        "config-modes-empty",
    ],
)
def test_typed_validation_zero_policy_reads(
    tmp_path, monkeypatch, doc, configured, route, reason, field
):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    value = _refuse(_raw(doc), reader=reader, route=route, **configured)
    assert value.reason == reason
    assert value.field == field  # only the allowlisted validation field
    assert counts["parse"] == 1 and counts["shape"] == 1
    _no_policy_work(counts)
    assert reader._latched is False


# ------------------------------ policy owner outcomes through the route entry


def test_fixed_typed_denial_search_route(tmp_path, monkeypatch):
    # A source-only principal: the one specific bounded denial,
    # witnessed through the route entry without any usable success.
    payload = _payload(operations=SOURCE_ONLY_OPERATIONS)
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    value = _refuse(_raw(_search_doc()), reader=reader)
    assert value.reason == pooa._OPERATION_DENIED
    assert value.field is None
    assert counts["parse"] == 1 and counts["shape"] == 1
    assert counts["capture"] == 1 and counts["admit"] == 1 and counts["match"] == 1
    assert counts["read_selection"] == 1
    assert counts["match_operations"] == [SEARCH_OPERATIONS]
    assert reader._latched is False


def test_fixed_typed_denial_answer_route(tmp_path, monkeypatch):
    payload = _payload(operations=SEARCH_OPERATIONS)
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    value = _refuse(_raw(_answer_doc()), route=ANSWER, reader=reader)
    assert value.reason == pooa._OPERATION_DENIED
    assert counts["match_operations"] == [ANSWER_OPERATIONS]
    assert reader._latched is False


def test_unmatched_credential_authentication_refusal(tmp_path, monkeypatch):
    # The unambiguous absence of a verified match: the one fixed
    # private authentication cause at the route, attributed only after
    # the exact reread equality.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    value = _refuse(_raw(_search_doc()), reader=reader, supplied_bytes=SUPPLIED_OTHER)
    assert value.reason == pooa._UNAUTHENTICATED
    assert value.field is None
    assert counts["capture"] == 1 and counts["admit"] == 1 and counts["match"] == 1
    assert counts["read_selection"] == 1  # the reread equality precedes attribution
    assert reader._latched is False
    # A separate new request on the clean owner admits the same view.
    fresh = _entry(
        _raw(_search_doc()), reader=_reader(root), supplied_bytes=SUPPLIED
    )
    assert type(fresh) is pra.OnlineRouteAdmission


def test_absent_credential_authentication_refusal(tmp_path, monkeypatch):
    # Missing supplied bytes: the same one fixed private
    # authentication cause at the route.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    value = _refuse(_raw(_search_doc()), reader=reader, supplied_bytes=None)
    assert value.reason == pooa._UNAUTHENTICATED
    assert value.field is None
    assert counts["capture"] == 1 and counts["admit"] == 1 and counts["match"] == 1
    assert counts["read_selection"] == 1
    assert reader._latched is False


def test_ambiguous_changed_selection_stays_generic(tmp_path, monkeypatch):
    # A verified match with insufficient required operations whose
    # selection changes between the match and the final reread: the
    # attribution is ambiguous, so the observation cannot become the
    # specific denial and stays the one fixed generic refused cause.
    full_payload = _payload()
    root = _make_root(tmp_path / "root", 1, _payload(operations=SOURCE_ONLY_OPERATIONS))
    reader = _reader(root)
    counts = _counts()

    def swap_after_match(_match):
        _replace_selection(root, 2, full_payload)

    _install_counting(monkeypatch, reader, counts, after_match=swap_after_match)
    value = _refuse(_raw(_search_doc()), reader=reader)
    assert value.reason == "refused"
    assert counts["capture"] == 1 and counts["match"] == 1 and counts["read_selection"] == 1
    assert reader._latched is False


def test_generic_refused_malformed_selection(tmp_path, monkeypatch):
    payload = _payload()
    root = _make_root(
        tmp_path / "root", 1, payload, selection_bytes=b'{"generation":'
    )
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    value = _refuse(_raw(_search_doc()), reader=reader)
    assert value.reason == "refused"
    assert counts["capture"] == 1
    assert counts["admit"] == 0 and counts["match"] == 0 and counts["read_selection"] == 0
    assert reader._latched is False


def test_generic_refused_wrong_reader_type(tmp_path, monkeypatch):
    # The exact nominal reader is admitted by the policy owner before
    # any reader call; nothing policy-side is read.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    value = _refuse(_raw(_search_doc()), reader=object())
    assert value.reason == "refused"
    assert counts["parse"] == 1 and counts["shape"] == 1
    _no_policy_work(counts)
    assert reader._latched is False


@pytest.mark.parametrize(
    "end",
    [
        pytest.param(30, id="int-end"),
        pytest.param(float("inf"), id="inf-end"),
        pytest.param(float("nan"), id="nan-end"),
        pytest.param(None, id="over-whole-request-ceiling"),
    ],
)
def test_generic_refused_end_admission(tmp_path, monkeypatch, end):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    # The None sentinel marks the finite float above the whole-request
    # ceiling; every other parameter is the exact end admitted as-is.
    if end is None:
        end = time.monotonic() + 60.0
    value = _refuse(_raw(_search_doc()), reader=reader, end=end)
    assert value.reason == "refused"
    # The exact finite end and the remaining whole-request ceiling are
    # admitted before any decode.
    assert counts["parse"] == 0 and counts["shape"] == 0
    _no_policy_work(counts)
    assert reader._latched is False


# --------------------------- definite expiry against the original end


def test_definite_expiry_before_work(tmp_path, monkeypatch):
    # A caller-owned end already at or past the current monotonic time
    # is a definite expiry before any parse or policy work.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    value = _refuse(_raw(_search_doc()), reader=reader, end=time.monotonic() - 0.01)
    assert value.reason == pooa._DEADLINE_EXPIRED
    assert value.field is None
    assert counts["parse"] == 0 and counts["shape"] == 0
    _no_policy_work(counts)
    assert reader._latched is False


def test_definite_expiry_at_success_boundary(tmp_path, monkeypatch):
    # A completion observed past the original end releases no usable
    # success: the late usable success is refused with the definite
    # expiry against the same fixed end.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    clock = {"now": time.monotonic()}
    monkeypatch.setattr(time, "monotonic", lambda: clock["now"])
    end = clock["now"] + 5.0

    def cut_after_read(_selection):
        clock["now"] = end + 1.0

    _install_counting(monkeypatch, reader, counts, after_read=cut_after_read)
    value = _refuse(_raw(_search_doc()), reader=reader, end=end)
    assert value.reason == pooa._DEADLINE_EXPIRED
    assert counts["parse"] == 1 and counts["shape"] == 1
    assert counts["capture"] == 1 and counts["read_selection"] == 1
    assert reader._latched is False


def test_late_specific_denial_never_delivered(tmp_path, monkeypatch):
    # The late specific denial is refused the same way: the definite
    # expiry against the same fixed end, never the denial cause.
    payload = _payload(operations=SOURCE_ONLY_OPERATIONS)
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    clock = {"now": time.monotonic()}
    monkeypatch.setattr(time, "monotonic", lambda: clock["now"])
    end = clock["now"] + 5.0

    def cut_after_read(_selection):
        clock["now"] = end + 1.0

    _install_counting(monkeypatch, reader, counts, after_read=cut_after_read)
    value = _refuse(_raw(_search_doc()), reader=reader, end=end)
    assert value.reason == pooa._DEADLINE_EXPIRED
    assert value.reason != pooa._OPERATION_DENIED
    assert counts["match"] == 1 and counts["read_selection"] == 1
    assert reader._latched is False


def test_accepted_late_result_behavior_preserved_on_record(tmp_path, monkeypatch):
    # The exposed record is the exact legacy factory-only type, so the
    # accepted late-result behavior of the guarded route is preserved
    # through the route envelope: a stable reread under the original
    # budget passes, an observed selection change latches the record
    # permanently, and a check after the original end refuses without a
    # further reader call, with the original end never reset.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    end = time.monotonic() + 20.0
    result = _entry(_raw(_search_doc()), reader=reader, end=end)
    record = result.operation.admission
    assert record.recheck(deadline_ms=30000) is True
    assert counts["read_selection"] == 2
    _replace_selection(root, 2, payload)
    assert record.recheck(deadline_ms=30000) is False
    assert record._invalid is True
    assert counts["read_selection"] == 3
    # ...even after the actual record is restored, with no further read.
    _restore_selection(root, _render_selection(1, len(payload), _digest(payload)))
    assert record.recheck(deadline_ms=30000) is False
    assert record._invalid is True
    assert counts["read_selection"] == 3
    # A later check past the original end refuses without a reader call.
    monkeypatch.setattr(time, "monotonic", lambda: end + 1.0)
    assert record.recheck(deadline_ms=30000) is False
    assert counts["read_selection"] == 3
    assert record._end == end


def _policy_then_cut(monkeypatch, clock, end):
    # The genuine owner (its real function, its real checks) completes
    # timely; the clock crosses the original end after the owner
    # returned but before the composed owner continues, so only the
    # composed entry's own end observation can catch it.
    real_policy = pooa._admit_online_operation_fixed_end

    def policy_then_cut(*args, **kwargs):
        result = real_policy(*args, **kwargs)
        clock["now"] = end + 1.0
        return result

    monkeypatch.setattr(pra, "_admit_online_operation_fixed_end", policy_then_cut)


def test_owner_timely_end_crossed_before_route_success(tmp_path, monkeypatch):
    # The genuine owner result is timely and the clock crosses before
    # the composed owner releases the final route outcome: a
    # completion observed past the original end releases no usable
    # success.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    clock = {"now": time.monotonic()}
    monkeypatch.setattr(time, "monotonic", lambda: clock["now"])
    end = clock["now"] + 5.0
    _install_counting(monkeypatch, reader, counts)
    _policy_then_cut(monkeypatch, clock, end)
    value = _refuse(_raw(_search_doc()), reader=reader, end=end)
    assert value.reason == pooa._DEADLINE_EXPIRED
    assert value.field is None
    assert counts["parse"] == 1 and counts["shape"] == 1
    assert counts["capture"] == 1 and counts["read_selection"] == 1
    assert counts["match"] == 1
    assert reader._latched is False


def test_late_authorization_denial_never_released(tmp_path, monkeypatch):
    # The genuine owner's specific denial is timely, then the clock
    # crosses before the composed owner returns the route outcome: a
    # completion outside the end releases neither a usable success
    # nor a late authorization denial.
    payload = _payload(operations=SOURCE_ONLY_OPERATIONS)
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    clock = {"now": time.monotonic()}
    monkeypatch.setattr(time, "monotonic", lambda: clock["now"])
    end = clock["now"] + 5.0
    _install_counting(monkeypatch, reader, counts)
    _policy_then_cut(monkeypatch, clock, end)
    value = _refuse(_raw(_search_doc()), reader=reader, end=end)
    assert value.reason == pooa._DEADLINE_EXPIRED
    assert value.reason != pooa._OPERATION_DENIED
    assert counts["match"] == 1 and counts["read_selection"] == 1
    assert reader._latched is False


def _cut_during_success_construction(monkeypatch, clock, end):
    # The genuine policy owner result is timely; the clock crosses the
    # original end during the construction of the route success
    # envelope, so only the composed entry's final check after the
    # construction can catch it.
    real_admission = pra.OnlineRouteAdmission

    def cut_during_success(*args, **kwargs):
        clock["now"] = end + 1.0
        return real_admission(*args, **kwargs)

    monkeypatch.setattr(pra, "OnlineRouteAdmission", cut_during_success)


def _cut_during_denial_construction(monkeypatch, clock, end):
    # The genuine policy owner's specific denial is timely; the clock
    # crosses the original end during the construction of the route
    # denial, so only the composed entry's final check after the
    # construction can catch it.
    real_refused = pra.OnlineRouteRefused

    def cut_during_denial(reason, field=None):
        clock["now"] = end + 1.0
        return real_refused(reason, field)

    monkeypatch.setattr(pra, "OnlineRouteRefused", cut_during_denial)


def test_late_success_construction_never_released(tmp_path, monkeypatch):
    # The clock crosses the original end during the construction of
    # the route outcome: a completion observed past the original end
    # releases no usable success -- the fixed definite expiry.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    clock = {"now": time.monotonic()}
    monkeypatch.setattr(time, "monotonic", lambda: clock["now"])
    end = clock["now"] + 5.0
    _install_counting(monkeypatch, reader, counts)
    _cut_during_success_construction(monkeypatch, clock, end)
    value = _refuse(_raw(_search_doc()), reader=reader, end=end)
    assert value.reason == pooa._DEADLINE_EXPIRED
    assert value.field is None
    assert counts["parse"] == 1 and counts["shape"] == 1
    assert counts["capture"] == 1 and counts["read_selection"] == 1
    assert counts["match"] == 1
    assert reader._latched is False


def test_late_denial_construction_never_released(tmp_path, monkeypatch):
    # The clock crosses the original end during the construction of
    # the route denial: a completion outside the end releases no late
    # authorization denial either -- the fixed definite expiry, never
    # the denial cause.
    payload = _payload(operations=SOURCE_ONLY_OPERATIONS)
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    # The real refusal type is captured before the construction
    # control installs: the wrapped module name is not an exception
    # type while it is in place.
    real_refused = pra.OnlineRouteRefused
    clock = {"now": time.monotonic()}
    monkeypatch.setattr(time, "monotonic", lambda: clock["now"])
    end = clock["now"] + 5.0
    _install_counting(monkeypatch, reader, counts)
    _cut_during_denial_construction(monkeypatch, clock, end)
    with pytest.raises(real_refused) as excinfo:
        _entry(_raw(_search_doc()), reader=reader, end=end)
    value = excinfo.value
    assert type(value) is real_refused
    assert isinstance(value, ValueError)
    assert value.args == (_REFUSED_MESSAGE,)
    assert str(value) == _REFUSED_MESSAGE
    assert value.field is None
    assert value.__cause__ is None and value.__context__ is None
    assert value.reason == pooa._DEADLINE_EXPIRED
    assert value.reason != pooa._OPERATION_DENIED
    assert counts["match"] == 1 and counts["read_selection"] == 1
    assert reader._latched is False

# ------------------------------------------------- no content on any refusal


def test_no_content_in_any_refusal(tmp_path, monkeypatch):
    markers = (PRINCIPAL_ID, DOC_ID, REVISION_ID, SCOPE_DIGEST, QUESTION, REQUEST_ID)

    def check(value):
        assert value.args == (_REFUSED_MESSAGE,)
        for marker in markers:
            assert marker not in str(value)
            assert marker not in repr(value)
        assert value.__cause__ is None and value.__context__ is None

    root = _make_root(tmp_path / "root", 1, _payload())
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    raw = _raw(_search_doc())
    # The parser's definite body ceiling and a parse failure.
    check(_refuse(raw, reader=reader, ceiling=len(raw) - 1))
    check(_refuse(b'{"question": "unclosed"', reader=reader))
    # A typed validation failure.
    check(_refuse(_raw(dict(_search_doc(), question="")), reader=reader))
    # The fixed typed denial.
    root2 = _make_root(tmp_path / "root-2", 1, _payload(operations=SOURCE_ONLY_OPERATIONS))
    reader2 = _reader(root2)
    _install_counting(monkeypatch, reader2, _counts())
    check(_refuse(raw, reader=reader2))
    # The definite expiry before work.
    check(_refuse(raw, reader=reader, end=time.monotonic() - 0.01))
    # The one fixed private authentication cause.
    reader3 = _reader(root)
    _install_counting(monkeypatch, reader3, _counts())
    value = _refuse(raw, reader=reader3, supplied_bytes=SUPPLIED_OTHER)
    check(value)
    assert value.reason == pooa._UNAUTHENTICATED
    # The generic refused outcome.
    full_payload = _payload()
    root4 = _make_root(
        tmp_path / "root-4", 1, _payload(operations=SOURCE_ONLY_OPERATIONS)
    )
    reader4 = _reader(root4)

    def swap_after_match(_match):
        _replace_selection(root4, 2, full_payload)

    _install_counting(monkeypatch, reader4, _counts(), after_match=swap_after_match)
    check(_refuse(raw, reader=reader4))


def test_underlying_owner_refusals_keep_their_own_identity():
    # The route refusal is a new content-free value: the underlying
    # owner refusal types are not subclasses or superclasses of it, and
    # the fixed safe messages stay distinct per owner.
    assert not issubclass(pra.OnlineRouteRefused, rob.OnlineRequestRefused)
    assert not issubclass(rob.OnlineRequestRefused, pra.OnlineRouteRefused)
    assert not issubclass(pra.OnlineRouteRefused, por.OnlineRequestShapeRefused)
    assert not issubclass(pra.OnlineRouteRefused, ppr.PolicyRequestError)
    assert SAFE_SEARCH_MESSAGE != SAFE_SHAPE_MESSAGE != _REFUSED_MESSAGE


# ------------------------------------------------------------- interruptions


def test_non_exception_interruption_preserved_identity(tmp_path, monkeypatch):
    # A non-Exception interruption preserves its identity through the
    # joined entry: the real parser and typed owner ran, the policy
    # phase was entered, and the sentinel KeyboardInterrupt propagates
    # by identity, converted to no refusal.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    sentinel = KeyboardInterrupt()

    def interrupt(_captured):
        raise sentinel

    _install_counting(monkeypatch, reader, counts, after_capture=interrupt)
    with pytest.raises(KeyboardInterrupt) as excinfo:
        _entry(_raw(_search_doc()), reader=reader)
    assert excinfo.value is sentinel
    assert counts["parse"] == 1 and counts["shape"] == 1
    assert counts["capture"] == 1
    assert counts["read_selection"] == 0
    assert reader._latched is False
