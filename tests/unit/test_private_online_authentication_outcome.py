"""Private fixed authentication outcome evidence (objective 014).

Offline and fully synthetic: every root is a private temporary directory
owned by the test and every byte is generated here; no real protected
path, supplied_bytes, network route, model or service is touched.  The
test-side wire emitter is an independent re-derivation of the typed
component grammar, so the composed route is never its own oracle.  One
absolute caller-owned end is witnessed with a controlled monotone clock
where exact phase boundaries are needed; pointer swaps are
trusted-writer fixture operations between genuine reader boundaries;
no real wall behavior is described as a hard guarantee.  Counting
wrappers delegate to the real reader, decoder and observed matcher at
the intended boundaries.

This lane witnesses the one fixed private authentication outcome: the
private observed matcher's definite invalid supplied shape (missing
bytes, wrong type, outside the admitted length bound or alphabet) and
unambiguous absence of a verified match over the complete scan,
attributed by the nominal operation owner only after the current
selected-policy reread equals the exact captured one under the
original absolute end, and projected through the existing closed
refusal mapping to the one fixed content-free 401 with the verified
server request identity.  The trusted route admission already passes
the nominal operation outcome through as a fixed route cause; its
cause-vocabulary inclusion of the new bounded kind belongs to the root
integration outside this lane's allowed paths, so the projection
witnesses substitute that exact one-entry vocabulary extension within
the test process and run the genuine route refusal construction and
the genuine projection unmodified.  No serving listener is used.
"""

import dataclasses
import hashlib
import hmac
import json
import math
import os
import time
from pathlib import Path

import pytest

from slaif_raggedized_helper import private_online_operation_admission as pooa
from slaif_raggedized_helper import private_online_refusal_wire as wire
from slaif_raggedized_helper import private_online_request_body as rob
from slaif_raggedized_helper import private_online_route_admission as pra
from slaif_raggedized_helper import private_policy_capture as capture
from slaif_raggedized_helper import private_policy_request as ppr
from slaif_raggedized_helper import supplied_policy as sp
from slaif_raggedized_helper import supplied_policy_wire as spw

_KIND = "slaif-current-policy-selection-v1"
_SELECTION = "current-policy.json"
_MAGIC = b"slaif-supplied-policy-view-v1\n"
SUPPLIED = b"synthetic-supp-bytes-" + b"a" * 22  # exactly 43
SUPPLIED_OTHER = b"synthetic-supp-bytes-" + b"b" * 22  # 43, well-formed, no match
CREDENTIAL_SHORT = b"synthetic-supp-bytes-" + b"a" * 21  # 42 bytes, below the minimum
CREDENTIAL_LONG = SUPPLIED + b"a" * 3  # 257 bytes, above the maximum
CREDENTIAL_BAD_ALPHABET = b"!" + SUPPLIED[1:]  # a byte outside the admitted alphabet
AUTHENTICATION_INPUTS = (
    None,
    CREDENTIAL_SHORT,
    CREDENTIAL_LONG,
    CREDENTIAL_BAD_ALPHABET,
    SUPPLIED_OTHER,
)
PRINCIPAL_ID = "alpha-1"
PRINCIPAL_ID_OTHER = "alpha-2"
VERIFIER = hashlib.sha256(SUPPLIED).digest()
VERIFIER_OTHER = hashlib.sha256(SUPPLIED_OTHER).digest()
OPERATIONS = ("search", "sources:read")
SEARCH_OPERATIONS = ("search", "sources:read")
SOURCE_ONLY_OPERATIONS = ("sources:read",)
CORPORA = ("corpus-a",)
LABELS = ("label-a",)
DOC_ID = "doc-1"
REVISION_ID = "sha256:" + "0" * 64
SCOPE_DIGEST = "f" * 64
REQUEST_ID = "req-1"
QUESTION = "Kako podalj\u0161am rezervacijo za razli\u010dico 2?"
SEARCH = rob.OnlineRoute.SEARCH
MODES = frozenset({"contextual_hybrid_reranked", "lexical"})
LANGUAGES = frozenset({"sl", "en"})
MAX_RESULT_COUNT = 10
CEILING = 16384
_ERROR_MESSAGE = "private policy request refused"
_POLICY_ERROR_MESSAGE = "invalid supplied policy"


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
    operations=OPERATIONS,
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
    from slaif_raggedized_helper.provenance_records import admit_record

    return admit_record(
        "Grants",
        {"schema_version": 1, "corpora": corpora, "versions": versions, "labels": labels},
    )


def _expected_policy(operations=OPERATIONS, principal_id=PRINCIPAL_ID, verifier=VERIFIER):
    principal = sp.PrincipalSpec(principal_id, verifier, operations, _grants())
    document = sp.DocumentRule(DOC_ID, ((REVISION_ID, SCOPE_DIGEST),))
    return sp.admit_policy((principal,), (document,))


def _reader(root):
    return capture.PolicyCaptureReader(str(root))


def _counts():
    return {"capture": 0, "read_selection": 0, "admit": 0, "match": 0, "match_operations": []}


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
    # added.  Both owned positive internal observations are counted the
    # same way, at the observed matcher boundary.
    real_capture = capture.PolicyCaptureReader.capture.__get__(reader, type(reader))
    real_read_selection = capture.PolicyCaptureReader.read_selection.__get__(reader, type(reader))
    real_admit = spw.admit_policy_bytes
    real_match = sp._match_supplied_observed

    def counting_capture(*args, **kwargs):
        counts["capture"] += 1
        result = real_capture(*args, **kwargs)
        if after_capture is not None:
            after_capture(result)
        return result

    def counting_read_selection(*args, **kwargs):
        counts["read_selection"] += 1
        result = real_read_selection(*args, **kwargs)
        if after_read is not None:
            after_read(result)
        return result

    def counting_admit(data):
        counts["admit"] += 1
        result = real_admit(data)
        if after_admit is not None:
            after_admit(result)
        return result

    def counting_match(policy, supplied_bytes, operations):
        counts["match"] += 1
        counts["match_operations"].append(tuple(operations))
        try:
            result = real_match(policy, supplied_bytes, operations)
        except (sp._OperationDenied, sp._NoSuppliedMatch):
            if after_match is not None:
                after_match(None)
            raise
        if after_match is not None:
            after_match(result)
        return result

    monkeypatch.setattr(reader, "capture", counting_capture)
    monkeypatch.setattr(reader, "read_selection", counting_read_selection)
    monkeypatch.setattr(pooa, "admit_policy_bytes", counting_admit)
    monkeypatch.setattr(pooa, "_match_supplied_observed", counting_match)


def _install_legacy_counting(monkeypatch, reader, counts, *, after_capture=None):
    # The legacy entry consumes the public matcher from its own module
    # namespace; the same counting boundaries, the same real functions.
    real_capture = capture.PolicyCaptureReader.capture.__get__(reader, type(reader))
    real_read_selection = capture.PolicyCaptureReader.read_selection.__get__(reader, type(reader))
    real_admit = spw.admit_policy_bytes
    real_match = sp.match_supplied

    def counting_capture(*args, **kwargs):
        counts["capture"] += 1
        result = real_capture(*args, **kwargs)
        if after_capture is not None:
            after_capture(result)
        return result

    def counting_read_selection(*args, **kwargs):
        counts["read_selection"] += 1
        return real_read_selection(*args, **kwargs)

    def counting_admit(data):
        counts["admit"] += 1
        return real_admit(data)

    def counting_match(policy, supplied_bytes, operations):
        counts["match"] += 1
        return real_match(policy, supplied_bytes, operations)

    monkeypatch.setattr(reader, "capture", counting_capture)
    monkeypatch.setattr(reader, "read_selection", counting_read_selection)
    monkeypatch.setattr(ppr, "admit_policy_bytes", counting_admit)
    monkeypatch.setattr(ppr, "match_supplied", counting_match)


def _entry(reader, supplied_bytes, end, operations=SEARCH_OPERATIONS):
    return pooa._admit_online_operation_fixed_end(
        reader, supplied_bytes, end=end, operations=operations
    )


def _search_doc():
    return {
        "question": QUESTION,
        "corpus_ids": ["operator-manuals"],
        "product": "reservation-service",
        "product_version": "2",
        "limit": 5,
        "retrieval_mode": "contextual_hybrid_reranked",
    }


def _raw(doc):
    return json.dumps(doc).encode("utf-8")


def _route_entry(raw, request_id=REQUEST_ID, *, reader, supplied_bytes,
                 end=None):
    # The genuine fixed-end admitted route: the ordinary entry
    # point over the trusted configured inputs.
    return pra._admit_online_route_request_fixed_end(
        raw,
        request_id,
        route=SEARCH,
        end=time.monotonic() + 20.0 if end is None else end,
        reader=reader,
        supplied_bytes=supplied_bytes,
        body_ceiling_bytes=CEILING,
        max_result_count=MAX_RESULT_COUNT,
        supported_retrieval_modes=MODES,
        supported_response_languages=LANGUAGES,
    )


def _route_refuse(raw, *, reader, supplied_bytes, end=None):
    try:
        _route_entry(raw, reader=reader, supplied_bytes=supplied_bytes, end=end)
    except pra.OnlineRouteRefused as refused:
        return refused
    raise AssertionError("the genuine route did not refuse")


def _fixed_error(error):
    assert error.args == (_ERROR_MESSAGE,)
    assert error.__cause__ is None and error.__context__ is None


def _policy_error(error):
    assert error.args == (_POLICY_ERROR_MESSAGE,)
    assert error.__cause__ is None and error.__context__ is None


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


def _forged_two_match_policy(verifier):
    # A forged admitted view with two principals sharing one verifier:
    # genuine admission forbids duplicate verifiers, so the ambiguous
    # multiple-match branch is witnessed at the matcher level only.
    policy = object.__new__(sp.SuppliedPolicy)
    object.__setattr__(
        policy,
        "principals",
        (
            sp._AdmittedPrincipal(PRINCIPAL_ID, verifier, OPERATIONS, _grants()),
            sp._AdmittedPrincipal(PRINCIPAL_ID_OTHER, verifier, OPERATIONS, _grants()),
        ),
    )
    object.__setattr__(policy, "documents", ())
    object.__setattr__(policy, "policy_id", "sha256:" + "0" * 64)
    object.__setattr__(policy, "_admitted", sp._ADMITTED_MARKER)
    return policy


# ---------------------------------------------------------------- origins/API


def test_module_origin_is_assigned_worktree():
    # Derived from this test file's resolved physical location
    # (tests/unit/... -> worktree root / src), so a canonical transfer or
    # CI keeps the same fail-closed origin check.
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (pooa, capture, ppr, sp, spw, pra, wire):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), "module origin outside assigned worktree"


def test_public_api_surface():
    assert pooa.__all__ == ["OnlineOperationAdmission", "OnlineOperationOutcome"]
    assert pooa._OPERATION_DENIED == "online-operation-denied"
    assert pooa._UNAUTHENTICATED == "online-operation-unauthenticated"
    assert pooa._DEADLINE_EXPIRED == "online-operation-deadline-expired"
    assert pooa._UNAUTHENTICATED_OUTCOME.kind == pooa._UNAUTHENTICATED
    assert issubclass(sp._NoSuppliedMatch, Exception)
    assert sp._NoSuppliedMatch().args == ()
    # The one closed 401 refusal mapping: one finite status, one stable
    # code and one fixed safe message, keyed on the new bounded kind.
    row = wire._ROUTE_WIRES[pooa._UNAUTHENTICATED]
    assert row == (401, "unauthenticated", "request unauthenticated")
    assert type(row[0]) is int and row[0] in wire.WIRE_STATUSES
    assert type(row[1]) is str and row[1] and " " not in row[1]
    assert type(row[2]) is str and row[2]
    assert wire.WIRE_STATUSES == frozenset(
        {400, 401, 403, 404, 413, 422, 429, 500, 502, 503, 504})
    # 401 is reserved for the private authentication outcome, exactly
    # as 403 stays reserved for the established operation denial.
    assert wire._ROUTE_WIRES[pooa._OPERATION_DENIED][0] == 403
    for cause, entry in wire._ROUTE_WIRES.items():
        if cause != pooa._UNAUTHENTICATED:
            assert entry[0] != 401
        if cause != pooa._OPERATION_DENIED:
            assert entry[0] != 403
    # The closed mapping covers exactly the route owner's cause
    # vocabulary, including the one new bounded cause.
    assert set(wire._ROUTE_WIRES) == set(pra.ROUTE_REFUSAL_REASONS)


def test_authentication_outcome_content_free_and_immutable():
    outcome = pooa._UNAUTHENTICATED_OUTCOME
    assert type(outcome) is pooa.OnlineOperationOutcome
    assert dataclasses.asdict(outcome) == {"kind": pooa._UNAUTHENTICATED}
    assert PRINCIPAL_ID not in str(outcome) and DOC_ID not in str(outcome)
    with pytest.raises(dataclasses.FrozenInstanceError):
        outcome.kind = "other"
    # The authentication outcome is a bounded outcome, not admission of
    # any kind, and stays distinct from the established outcomes.
    assert not isinstance(outcome, ppr.PolicyRequestAdmission)
    assert not isinstance(outcome, pooa.OnlineOperationAdmission)
    assert outcome != pooa._OPERATION_DENIED_OUTCOME
    assert outcome != pooa._DEADLINE_EXPIRED_OUTCOME


# ------------------------------------------------------- matcher observations


@pytest.mark.parametrize(
    "supplied_bytes",
    [None, CREDENTIAL_SHORT, CREDENTIAL_LONG, CREDENTIAL_BAD_ALPHABET],
)
def test_definite_invalid_shape_authentication_observation(supplied_bytes):
    # The definite invalid supplied shape is the private authentication
    # observation, not the internal rejection, at the observed matcher.
    policy = _expected_policy()
    with pytest.raises(sp._NoSuppliedMatch):
        sp._match_supplied_observed(policy, supplied_bytes, SEARCH_OPERATIONS)
    # The legacy public fixed error contract stays exact on the same
    # inputs.
    with pytest.raises(sp.PolicyError) as excinfo:
        sp.match_supplied(policy, supplied_bytes, SEARCH_OPERATIONS)
    _policy_error(excinfo.value)


def test_unambiguous_absence_authentication_observation():
    # Well-formed supplied bytes with no verified match over the
    # complete scan: the other half of the one authentication
    # observation.
    policy = _expected_policy()
    with pytest.raises(sp._NoSuppliedMatch):
        sp._match_supplied_observed(policy, SUPPLIED_OTHER, SEARCH_OPERATIONS)
    with pytest.raises(sp.PolicyError) as excinfo:
        sp.match_supplied(policy, SUPPLIED_OTHER, SEARCH_OPERATIONS)
    _policy_error(excinfo.value)


def test_ambiguous_and_faulty_stay_the_invalid_rejection():
    # Ambiguous matching (two verified matches) stays the internal
    # rejection, never an authentication or permission signal.
    forged = _forged_two_match_policy(VERIFIER)
    with pytest.raises(sp._Invalid):
        sp._match_supplied_observed(forged, SUPPLIED, SEARCH_OPERATIONS)
    with pytest.raises(sp.PolicyError) as excinfo:
        sp.match_supplied(forged, SUPPLIED, SEARCH_OPERATIONS)
    _policy_error(excinfo.value)
    # The invalid policy keeps the internal rejection.
    for bad_policy in (object(), object.__new__(sp.SuppliedPolicy)):
        with pytest.raises(sp._Invalid):
            sp._match_supplied_observed(bad_policy, SUPPLIED, SEARCH_OPERATIONS)
    # The ordinary matcher fault keeps the internal rejection.
    policy = _expected_policy()
    for bad_operations in ((), ("bogus",)):
        with pytest.raises(sp._Invalid):
            sp._match_supplied_observed(policy, SUPPLIED, bad_operations)
    # The established specific-denial observation is unchanged.
    source_policy = _expected_policy(operations=SOURCE_ONLY_OPERATIONS)
    with pytest.raises(sp._OperationDenied):
        sp._match_supplied_observed(source_policy, SUPPLIED, SEARCH_OPERATIONS)
    # A verified match with sufficient operations still admits.
    match = sp._match_supplied_observed(policy, SUPPLIED, SEARCH_OPERATIONS)
    assert type(match) is sp.SuppliedMatch
    assert match.principal_id == PRINCIPAL_ID
    assert match.operations == OPERATIONS
    assert match.authorization_status == "SUPPLIED_POLICY_MATCH_ONLY"


def test_fullscan_over_admitted_supplied_bytes_no_short_circuit(monkeypatch):
    # Eight distinct admitted principals: the genuine scan compares the
    # supplied supplied_bytes digest against every principal's verifier
    # through the single verification primitive, whatever the match
    # position and whatever the match count.
    def verifier_for(index):
        return hashlib.sha256(("principal-" + str(index)).encode("ascii")).digest()

    real_compare = hmac.compare_digest
    compare_counts = {"calls": 0}

    def counting_compare(a, b):
        compare_counts["calls"] += 1
        return real_compare(a, b)

    monkeypatch.setattr(hmac, "compare_digest", counting_compare)
    assert len(VERIFIER) == 32

    def principal_specs(match_at=None):
        specs = []
        for index in range(8):
            verifier = VERIFIER if index == match_at else verifier_for(index)
            specs.append(
                ("alpha-" + str(index), verifier, OPERATIONS, CORPORA, (), LABELS))
        return specs

    cases = {
        "first": principal_specs(match_at=0),
        "last": principal_specs(match_at=7),
        "none": principal_specs(),
    }
    for position, specs in cases.items():
        payload = encode_policy(specs, [(DOC_ID, [(REVISION_ID, SCOPE_DIGEST)])])
        policy = spw.admit_policy_bytes(payload)
        compare_counts["calls"] = 0
        if position == "none":
            with pytest.raises(sp._NoSuppliedMatch):
                sp._match_supplied_observed(policy, SUPPLIED, SEARCH_OPERATIONS)
        else:
            match = sp._match_supplied_observed(policy, SUPPLIED, SEARCH_OPERATIONS)
            assert type(match) is sp.SuppliedMatch
        # One comparison per admitted principal: the scan ran to
        # completion with no short-circuit.
        assert compare_counts["calls"] == 8


# --------------------------------------------------- owner attribution (401)


@pytest.mark.parametrize(
    "supplied_bytes",
    [None, CREDENTIAL_SHORT, CREDENTIAL_LONG, CREDENTIAL_BAD_ALPHABET],
)
def test_missing_or_invalid_shape_unauthenticated_after_reread_equality(
    tmp_path, monkeypatch, supplied_bytes
):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    outcome = _entry(reader, supplied_bytes, time.monotonic() + 20.0)
    assert type(outcome) is pooa.OnlineOperationOutcome
    assert outcome.kind == pooa._UNAUTHENTICATED
    assert dataclasses.asdict(outcome) == {"kind": pooa._UNAUTHENTICATED}
    # One fixed-end policy observation: the actual fresh reread
    # established the current selected-policy equality before the
    # attribution.
    assert counts["capture"] == 1 and counts["admit"] == 1
    assert counts["match"] == 1 and counts["read_selection"] == 1
    assert counts["match_operations"] == [SEARCH_OPERATIONS]
    assert reader._latched is False
    assert not isinstance(outcome, ppr.PolicyRequestAdmission)
    assert not isinstance(outcome, pooa.OnlineOperationAdmission)


def test_valid_shaped_unmatched_unauthenticated_after_reread_equality(tmp_path, monkeypatch):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    outcome = _entry(reader, SUPPLIED_OTHER, time.monotonic() + 20.0)
    assert type(outcome) is pooa.OnlineOperationOutcome
    assert outcome.kind == pooa._UNAUTHENTICATED
    assert counts["capture"] == 1 and counts["admit"] == 1
    assert counts["match"] == 1 and counts["read_selection"] == 1
    assert reader._latched is False
    assert not isinstance(outcome, ppr.PolicyRequestAdmission)


def test_all_authentication_inputs_same_fixed_outcome(tmp_path, monkeypatch):
    # Missing/invalid shape and the valid-shaped unmatched input are
    # the one bounded outcome: content-free, and identical across
    # inputs.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    for supplied_bytes in AUTHENTICATION_INPUTS:
        reader = _reader(root)
        _install_counting(monkeypatch, reader, _counts())
        outcome = _entry(reader, supplied_bytes, time.monotonic() + 20.0)
        assert type(outcome) is pooa.OnlineOperationOutcome
        assert outcome == pooa._UNAUTHENTICATED_OUTCOME


@pytest.mark.parametrize("supplied_bytes", [SUPPLIED_OTHER, None])
def test_changed_selection_authentication_stays_generic(
    tmp_path, monkeypatch, supplied_bytes
):
    # An observed changed selection leaves the authentication
    # attribution ambiguous: generic refusal, no outcome and no record.
    other_payload = _payload(
        principal_id=PRINCIPAL_ID_OTHER, verifier=VERIFIER_OTHER)
    root = _make_root(tmp_path / "root", 1, _payload())
    reader = _reader(root)
    counts = _counts()

    def swap_after_match(_match):
        _replace_selection(root, 2, other_payload)

    _install_counting(monkeypatch, reader, counts, after_match=swap_after_match)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        _entry(reader, supplied_bytes, time.monotonic() + 20.0)
    _fixed_error(excinfo.value)
    assert counts["capture"] == 1 and counts["match"] == 1
    assert counts["read_selection"] == 1
    assert reader._latched is False


@pytest.mark.parametrize(
    "kwargs",
    [
        pytest.param({"selection_bytes": b'{"generation":'}, id="malformed-selection"),
        pytest.param({"selection_bytes": b"not-json"}, id="not-json-selection"),
        pytest.param({"write_selection": False}, id="missing-selection"),
        pytest.param({"write_payload": False}, id="missing-payload"),
    ],
)
def test_genuine_failed_policy_read_generic(tmp_path, monkeypatch, kwargs):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload, **kwargs)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        _entry(reader, SUPPLIED, time.monotonic() + 20.0)
    _fixed_error(excinfo.value)
    assert counts["capture"] == 1 and counts["admit"] == 0
    assert counts["match"] == 0 and counts["read_selection"] == 0
    assert reader._latched is False


# ------------------------------- original end dominates the authentication


def test_expired_end_at_entry_deadline_outcome(tmp_path, monkeypatch):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    outcome = _entry(reader, SUPPLIED_OTHER, time.monotonic() - 0.01)
    assert type(outcome) is pooa.OnlineOperationOutcome
    assert outcome.kind == pooa._DEADLINE_EXPIRED
    assert counts == _counts()  # a definite expiry at the entry makes no reader call
    assert reader._latched is False


def test_expired_end_after_capture_deadline_outcome(tmp_path, monkeypatch):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    clock = {"now": time.monotonic()}
    monkeypatch.setattr(time, "monotonic", lambda: clock["now"])
    end = clock["now"] + 5.0

    def cut_after_capture(_captured):
        clock["now"] = end + 1.0

    _install_counting(monkeypatch, reader, counts, after_capture=cut_after_capture)
    outcome = _entry(reader, SUPPLIED_OTHER, end)
    assert type(outcome) is pooa.OnlineOperationOutcome
    assert outcome.kind == pooa._DEADLINE_EXPIRED
    assert counts["capture"] == 1 and counts["read_selection"] == 0
    assert counts["admit"] == 0 and counts["match"] == 0
    assert reader._latched is False


def test_expired_end_at_terminal_read_deadline_outcome(tmp_path, monkeypatch):
    # The original end dominates the late authentication outcome at the
    # terminal read: the definite expiry, never the authentication
    # outcome.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    clock = {"now": time.monotonic()}
    monkeypatch.setattr(time, "monotonic", lambda: clock["now"])
    end = clock["now"] + 5.0

    def cut_after_match(_match):
        clock["now"] = end + 1.0

    _install_counting(monkeypatch, reader, counts, after_match=cut_after_match)
    outcome = _entry(reader, SUPPLIED_OTHER, end)
    assert type(outcome) is pooa.OnlineOperationOutcome
    assert outcome.kind == pooa._DEADLINE_EXPIRED
    assert counts["capture"] == 1 and counts["admit"] == 1 and counts["match"] == 1
    assert counts["read_selection"] == 0
    assert reader._latched is False


def test_expired_end_at_final_decision_deadline_outcome(tmp_path, monkeypatch):
    # The original end dominates the late authentication outcome at the
    # final decision: the definite expiry, never the authentication
    # outcome.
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
    outcome = _entry(reader, SUPPLIED_OTHER, end)
    assert type(outcome) is pooa.OnlineOperationOutcome
    assert outcome.kind == pooa._DEADLINE_EXPIRED
    assert counts["capture"] == 1 and counts["match"] == 1
    assert counts["read_selection"] == 1
    assert reader._latched is False


# -------------------------------------------------- established behavior


def test_verified_insufficient_grant_stays_specific_denied(tmp_path, monkeypatch):
    # The established 403: a single verified match with insufficient
    # route operations keeps its specific bounded denial.
    payload = _payload(operations=SOURCE_ONLY_OPERATIONS)
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    outcome = _entry(reader, SUPPLIED, time.monotonic() + 20.0)
    assert type(outcome) is pooa.OnlineOperationOutcome
    assert outcome.kind == pooa._OPERATION_DENIED
    assert counts["capture"] == 1 and counts["admit"] == 1 and counts["match"] == 1
    assert counts["read_selection"] == 1
    assert reader._latched is False
    assert not isinstance(outcome, ppr.PolicyRequestAdmission)


def test_successful_admission_record_handoff_preserved(tmp_path, monkeypatch):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    end = time.monotonic() + 20.0
    admission = _entry(reader, SUPPLIED, end)
    assert type(admission) is pooa.OnlineOperationAdmission
    assert admission.required_operations == SEARCH_OPERATIONS
    # The nominal consumer handoff at the original end: the exact
    # legacy factory-only record type, unchanged.
    record = admission.admission
    assert type(record) is ppr.PolicyRequestAdmission
    expected_policy = _expected_policy()
    assert record.principal_id == PRINCIPAL_ID
    assert record.operations == OPERATIONS
    assert record.policy_id == expected_policy.policy_id
    assert record.authorization_status == "SUPPLIED_POLICY_MATCH_ONLY"
    assert record._invalid is False
    assert type(record._end) is float and record._end == end
    assert counts["capture"] == 1 and counts["read_selection"] == 1
    assert record.recheck(deadline_ms=30000) is True
    assert counts["read_selection"] == 2


def test_standalone_source_only_tuple_refused_before_reader_call(tmp_path, monkeypatch):
    # The standalone source-read tuple belongs to the existing separate
    # source gate: refused before any reader call.
    root = _make_root(tmp_path / "root", 1, _payload(operations=SOURCE_ONLY_OPERATIONS))
    real_reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, real_reader, counts)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        _entry(real_reader, SUPPLIED, time.monotonic() + 20.0, SOURCE_ONLY_OPERATIONS)
    _fixed_error(excinfo.value)
    assert counts == _counts()  # no reader call of any kind
    assert real_reader._latched is False


def _entry_cases():
    # Finite values are remaining budgets until the test starts.
    valid_end = 20.0
    return [
        # The exact nominal reader is refused before any reader call.
        (None, valid_end, SEARCH_OPERATIONS),
        (object(), valid_end, SEARCH_OPERATIONS),
        # The exact finite float end is refused before any reader call.
        ("reader", 30, SEARCH_OPERATIONS),  # int, not float
        ("reader", float("inf"), SEARCH_OPERATIONS),
        ("reader", float("nan"), SEARCH_OPERATIONS),
        # A remaining budget above the whole-request ceiling refuses.
        ("reader", 60.0, SEARCH_OPERATIONS),
        # The trusted route's exact required operations are refused.
        ("reader", valid_end, []),  # empty
        ("reader", valid_end, "search"),  # not a tuple
        ("reader", valid_end, ["search", "sources:read"]),  # a list
        ("reader", valid_end, ("sources:read", "search")),  # not ascending
        ("reader", valid_end, ("bogus",)),  # outside the vocabulary
        ("reader", valid_end, ("search", "sources:read", "answer")),  # not ascending
        # A standalone source-read tuple belongs to the separate
        # source gate: refused before any reader call.
        ("reader", valid_end, ("sources:read",)),
    ]


@pytest.mark.parametrize("reader, end, operations", _entry_cases())
def test_entry_argument_admission_refused(tmp_path, monkeypatch, reader, end, operations):
    if type(end) is float and math.isfinite(end):
        end += time.monotonic()
    root = _make_root(tmp_path / "root", 1, _payload())
    real_reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, real_reader, counts)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        target = real_reader if reader == "reader" else reader
        pooa._admit_online_operation_fixed_end(target, SUPPLIED, end=end, operations=operations)
    _fixed_error(excinfo.value)
    assert counts == _counts()  # every argument refusal precedes any reader call
    assert real_reader._latched is False


def test_legacy_entries_keep_fixed_generic_refusal(tmp_path, monkeypatch):
    # The legacy private entries consume the public matcher: the
    # unmatched supplied_bytes stays the same fixed generic refusal, with
    # the legacy phase order refusing before the final reread.
    root = _make_root(tmp_path / "root", 1, _payload())
    reader = _reader(root)
    counts = _counts()
    _install_legacy_counting(monkeypatch, reader, counts)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        ppr._request_current_view_fixed_end(reader, SUPPLIED_OTHER, end=time.monotonic() + 20.0)
    _fixed_error(excinfo.value)
    assert counts["capture"] == 1 and counts["match"] == 1
    assert counts["read_selection"] == 0
    with pytest.raises(sp.PolicyError) as excinfo:
        sp.match_supplied(_expected_policy(), SUPPLIED_OTHER, SEARCH_OPERATIONS)
    _policy_error(excinfo.value)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        ppr.request_current_view(_reader(root), SUPPLIED_OTHER, deadline_ms=30000)
    _fixed_error(excinfo.value)


# ------------------------------------------------------------------ projection


def test_projection_authentication_fixed_401_content(tmp_path, monkeypatch):
    # The genuine trusted route over the genuine selected synthetic
    # policy: the ordinary entry point refuses each definite
    # authentication input with the one fixed cause, and the genuine
    # projection emits the same fixed content-free 401.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    expected = (401, "unauthenticated", "request unauthenticated", REQUEST_ID, None)
    values = []
    for supplied_bytes in AUTHENTICATION_INPUTS:
        reader = _reader(root)
        counts = _counts()
        _install_counting(monkeypatch, reader, counts)
        refused = _route_refuse(_raw(_search_doc()), reader=reader,
                                supplied_bytes=supplied_bytes)
        assert type(refused) is pra.OnlineRouteRefused
        assert refused.reason == pooa._UNAUTHENTICATED
        assert refused.field is None
        # Capture, admission, the full-scan match and the reread
        # equality before attribution: the same phase order as the
        # specific denial, with no record and no latch.
        assert counts["capture"] == 1 and counts["admit"] == 1
        assert counts["match"] == 1 and counts["read_selection"] == 1
        assert reader._latched is False
        values.append(_wire(refused))
    for value in values:
        assert (
            value.status, value.code, value.message, value.request_id, value.field
        ) == expected
    # Missing/invalid shape and the valid-shaped unmatched input
    # project the same fixed 401 content.
    assert len(set(values)) == 1


def test_projection_denied_403_preserved(tmp_path, monkeypatch):
    payload = _payload(operations=SOURCE_ONLY_OPERATIONS)
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, _counts())
    outcome = _entry(reader, SUPPLIED, time.monotonic() + 20.0)
    assert outcome.kind == pooa._OPERATION_DENIED
    value = _wire(pra.OnlineRouteRefused(outcome.kind))
    assert (
        value.status, value.code, value.message, value.request_id, value.field
    ) == (403, "operation-denied", "request refused", REQUEST_ID, None)


def test_projection_generic_500_preserved(tmp_path, monkeypatch):
    # A genuine failed policy read stays the bounded generic
    # server-side response through the route owner's own generic
    # mapping.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload, selection_bytes=b"not-json")
    reader = _reader(root)
    _install_counting(monkeypatch, reader, _counts())
    with pytest.raises(ppr.PolicyRequestError):
        _entry(reader, SUPPLIED, time.monotonic() + 20.0)
    value = _wire(pra.OnlineRouteRefused("refused"))
    assert (
        value.status, value.code, value.message, value.request_id, value.field
    ) == (500, "route-internal", "internal route failure", REQUEST_ID, None)


def test_projection_deadline_504_preserved(tmp_path, monkeypatch):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, _counts())
    outcome = _entry(reader, SUPPLIED_OTHER, time.monotonic() - 0.01)
    assert outcome.kind == pooa._DEADLINE_EXPIRED
    value = _wire(pra.OnlineRouteRefused(outcome.kind))
    assert (
        value.status, value.code, value.message, value.request_id, value.field
    ) == (504, "deadline-exceeded", "deadline exceeded", REQUEST_ID, None)


def test_projection_closed_world_vocabulary():
    # The fixed table covers exactly the route owner's cause
    # vocabulary, with one finite status, one stable code and one
    # fixed safe message per cause.
    assert set(wire._ROUTE_WIRES) == set(pra.ROUTE_REFUSAL_REASONS)
    for cause, entry in wire._ROUTE_WIRES.items():
        status, code, message = entry
        assert type(status) is int and status in wire.WIRE_STATUSES
        assert type(code) is str and code and " " not in code
        assert type(message) is str and message


def test_projection_refuses_foreign_and_bad_identity():
    # The projection's own bounded refusals stay intact around the new
    # mapping.
    value = wire.project_route_refusal(pra.OnlineRouteRefused("request-id"), "")
    assert (value.kind, value.reason) == (wire.KIND_REFUSED, wire.REASON_REQUEST_ID)
    value = wire.project_route_refusal(pra.OnlineRouteRefused("request-id"), "x" * 129)
    assert (value.kind, value.reason) == (wire.KIND_REFUSED, wire.REASON_REQUEST_ID)
    value = wire.project_route_refusal(object(), REQUEST_ID)
    assert (value.kind, value.reason) == (wire.KIND_REFUSED, wire.REASON_UNKNOWN)


# ------------------------------------------- no record or sensitive content


def test_no_usable_record_or_sensitive_content_on_failure(tmp_path, monkeypatch):
    markers = (PRINCIPAL_ID, PRINCIPAL_ID_OTHER, DOC_ID, REVISION_ID, SCOPE_DIGEST)

    def check_content_free(text):
        for marker in markers:
            assert marker not in text
        assert SUPPLIED not in text.encode("utf-8", "ignore")
        assert SUPPLIED_OTHER not in text.encode("utf-8", "ignore")

    def check_wire(value):
        for field in (str(value.status), value.code, value.message, value.request_id):
            check_content_free(field)

    # The authentication outcome: no record, no matched material.
    root = _make_root(tmp_path / "root", 1, _payload())
    reader = _reader(root)
    _install_counting(monkeypatch, reader, _counts())
    outcome = _entry(reader, SUPPLIED_OTHER, time.monotonic() + 20.0)
    assert dataclasses.asdict(outcome) == {"kind": pooa._UNAUTHENTICATED}
    check_content_free(str(outcome))
    assert not isinstance(outcome, ppr.PolicyRequestAdmission)
    assert not isinstance(outcome, pooa.OnlineOperationAdmission)
    check_wire(_wire(pra.OnlineRouteRefused(outcome.kind)))
    assert reader._latched is False
    # The specific denial: the same content-free discipline.
    root2 = _make_root(tmp_path / "root-2", 1, _payload(operations=SOURCE_ONLY_OPERATIONS))
    reader2 = _reader(root2)
    _install_counting(monkeypatch, reader2, _counts())
    outcome2 = _entry(reader2, SUPPLIED, time.monotonic() + 20.0)
    assert dataclasses.asdict(outcome2) == {"kind": pooa._OPERATION_DENIED}
    check_content_free(str(outcome2))
    check_wire(_wire(pra.OnlineRouteRefused(outcome2.kind)))
    assert reader2._latched is False
    # The genuine read failure: the fixed input-free error, no record.
    root3 = _make_root(tmp_path / "root-3", 1, _payload(), selection_bytes=b"not-json")
    reader3 = _reader(root3)
    _install_counting(monkeypatch, reader3, _counts())
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        _entry(reader3, SUPPLIED, time.monotonic() + 20.0)
    _fixed_error(excinfo.value)
    check_content_free(str(excinfo.value))
    check_content_free(repr(excinfo.value))
    assert reader3._latched is False
    # The deadline outcome: no late authentication or operation outcome.
    root4 = _make_root(tmp_path / "root-4", 1, _payload())
    reader4 = _reader(root4)
    _install_counting(monkeypatch, reader4, _counts())
    outcome4 = _entry(reader4, SUPPLIED_OTHER, time.monotonic() - 0.01)
    assert dataclasses.asdict(outcome4) == {"kind": pooa._DEADLINE_EXPIRED}
    check_content_free(str(outcome4))
    check_wire(_wire(pra.OnlineRouteRefused(outcome4.kind)))
    assert reader4._latched is False


def test_non_exception_interruption_preserved_identity(tmp_path, monkeypatch):
    # A non-Exception interruption preserves its identity through the
    # entry: no conversion to any outcome or refusal.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    sentinel = KeyboardInterrupt()

    def interrupt(_captured):
        raise sentinel

    _install_counting(monkeypatch, reader, counts, after_capture=interrupt)
    with pytest.raises(KeyboardInterrupt) as excinfo:
        _entry(reader, SUPPLIED_OTHER, time.monotonic() + 20.0)
    assert excinfo.value is sentinel
    assert counts["capture"] == 1
    assert counts["read_selection"] == 0
    assert reader._latched is False
