"""Private typed online operation admission evidence (objective 014).

Offline and fully synthetic: every root is a private temporary directory
owned by the test and every byte is generated here; no real protected
path, credential, network route, model or service is touched.  The
test-side wire emitter is an independent re-derivation of the typed
component grammar, so the composed route is never its own oracle.  One
absolute caller-owned end is witnessed with a controlled monotone clock
where exact phase boundaries are needed; pointer swaps are
trusted-writer fixture operations between genuine reader boundaries;
no real wall behavior is described as a hard guarantee.  Counting
wrappers delegate to the real reader, decoder and observed matcher at
the intended boundaries.
"""

import dataclasses
import hashlib
import inspect
import json
import math
import os
from pathlib import Path
import time

import pytest

from slaif_raggedized_helper import policy_selection as selection
from slaif_raggedized_helper import private_online_operation_admission as pooa
from slaif_raggedized_helper import private_policy_capture as capture
from slaif_raggedized_helper import private_policy_request as ppr
from slaif_raggedized_helper import provenance_records as provenance
from slaif_raggedized_helper import supplied_policy as sp
from slaif_raggedized_helper import supplied_policy_wire as spw
from slaif_raggedized_helper.provenance_records import admit_record

_KIND = "slaif-current-policy-selection-v1"
_SELECTION = "current-policy.json"
_MAGIC = b"slaif-supplied-policy-view-v1\n"
CREDENTIAL = b"synthetic-credential-" + b"a" * 22  # exactly 43
CREDENTIAL_OTHER = b"synthetic-credential-" + b"b" * 22  # exactly 43
PRINCIPAL_ID = "alpha-1"
VERIFIER = hashlib.sha256(CREDENTIAL).digest()
OPERATIONS = ("search", "sources:read")
ANSWER_OPERATIONS = ("answer", "sources:read")
SEARCH_OPERATIONS = ("search", "sources:read")
SOURCE_ONLY_OPERATIONS = ("sources:read",)
CORPORA = ("corpus-a",)
LABELS = ("label-a",)
DOC_ID = "doc-1"
REVISION_ID = "sha256:" + "0" * 64
SCOPE_DIGEST = "f" * 64
_ERROR_MESSAGE = "private policy request refused"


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
    return admit_record(
        "Grants",
        {"schema_version": 1, "corpora": corpora, "versions": versions, "labels": labels},
    )


def _expected_policy(operations=OPERATIONS):
    principal = sp.PrincipalSpec(PRINCIPAL_ID, VERIFIER, operations, _grants())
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
    # added.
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

    def counting_match(policy, credential, operations):
        counts["match"] += 1
        counts["match_operations"].append(tuple(operations))
        try:
            result = real_match(policy, credential, operations)
        except sp._OperationDenied:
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

    def counting_match(policy, credential, operations):
        counts["match"] += 1
        counts["match_operations"].append(tuple(operations))
        return real_match(policy, credential, operations)

    monkeypatch.setattr(reader, "capture", counting_capture)
    monkeypatch.setattr(reader, "read_selection", counting_read_selection)
    monkeypatch.setattr(ppr, "admit_policy_bytes", counting_admit)
    monkeypatch.setattr(ppr, "match_supplied", counting_match)


def _entry(reader, credential, end, operations=SEARCH_OPERATIONS):
    return pooa._admit_online_operation_fixed_end(
        reader, credential, end=end, operations=operations
    )


def _fixed_error(error):
    assert error.args == (_ERROR_MESSAGE,)
    assert error.__cause__ is None and error.__context__ is None


# ---------------------------------------------------------------- origins/API


def test_module_origin_is_assigned_worktree():
    # Derived from this test file's resolved physical location
    # (tests/unit/... -> worktree root / src), so a canonical transfer or
    # CI keeps the same fail-closed origin check.
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (pooa, capture, selection, sp, spw, provenance, ppr):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), "module origin outside assigned worktree"


def test_public_api_surface():
    assert pooa.__all__ == ["OnlineOperationAdmission", "OnlineOperationOutcome"]
    parameters = inspect.signature(pooa._admit_online_operation_fixed_end).parameters
    assert list(parameters) == ["reader", "credential", "end", "operations"]
    assert parameters["end"].kind is inspect.Parameter.KEYWORD_ONLY
    assert parameters["operations"].kind is inspect.Parameter.KEYWORD_ONLY
    assert [field.name for field in dataclasses.fields(pooa.OnlineOperationAdmission)] == [
        "admission",
        "required_operations",
    ]
    assert [field.name for field in dataclasses.fields(pooa.OnlineOperationOutcome)] == ["kind"]


def test_outcome_is_content_free_and_immutable():
    outcome = pooa.OnlineOperationOutcome(kind="probe-kind")
    assert dataclasses.asdict(outcome) == {"kind": "probe-kind"}
    assert PRINCIPAL_ID not in str(outcome) and DOC_ID not in str(outcome)
    with pytest.raises(dataclasses.FrozenInstanceError):
        outcome.kind = "other"
    # The specific denial and the definite expiry are bounded outcomes,
    # not admission of any kind.
    assert not isinstance(outcome, ppr.PolicyRequestAdmission)
    assert not isinstance(outcome, pooa.OnlineOperationAdmission)


def test_admission_constructor_refused_and_frozen(tmp_path, monkeypatch):
    with pytest.raises(ppr.PolicyRequestError):
        ppr.PolicyRequestAdmission()
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    _install_counting(monkeypatch, reader, _counts())
    admission = _entry(reader, CREDENTIAL, time.monotonic() + 20.0)
    record = admission.admission
    assert repr(admission) == "OnlineOperationAdmission(<redacted>)"
    assert repr(record) == "PolicyRequestAdmission(<redacted>)"
    for value in (repr(admission), repr(record)):
        assert PRINCIPAL_ID not in value and REVISION_ID not in value
    with pytest.raises(dataclasses.FrozenInstanceError):
        admission.required_operations = ("answer",)
    with pytest.raises(dataclasses.FrozenInstanceError):
        record.principal_id = "other"
    with pytest.raises(dataclasses.FrozenInstanceError):
        del record.policy_id


# ------------------------------------------------------------ supported outcomes


def test_successful_admission_bound_to_exact_policy_and_required_operations(tmp_path, monkeypatch):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    end = time.monotonic() + 20.0
    admission = _entry(reader, CREDENTIAL, end)
    # The bounded success envelope, with the immutable owner-binding to
    # the trusted route's exact required operations at the same end.
    assert type(admission) is pooa.OnlineOperationAdmission
    assert admission.required_operations == SEARCH_OPERATIONS
    # The nominal consumer handoff at the original end: the exposed exact
    # legacy factory-only record type, so raw_hybrid_search._search_pinned
    # and the raw_snapshot_pin guarded expected route consume it by exact
    # type.
    record = admission.admission
    assert type(record) is ppr.PolicyRequestAdmission
    assert counts["capture"] == 1 and counts["read_selection"] == 1
    assert counts["admit"] == 1 and counts["match"] == 1
    assert counts["match_operations"] == [SEARCH_OPERATIONS]
    expected_policy = _expected_policy()
    assert record.principal_id == PRINCIPAL_ID
    assert type(record.grants) is provenance.Grants
    assert record.grants.corpora == CORPORA
    assert record.grants.labels == LABELS
    assert record.operations == OPERATIONS  # the full granted tuple
    # The exact guarded-route consumer predicates on that record: the
    # trusted route's required operations are the operations the
    # genuine match was required to cover, and the record is created in
    # this process, not latched invalid, bound to the exact end.
    assert record.operations == ppr._REQUIRED_OPERATIONS
    assert os.getpid() == record._owner_pid
    assert record._invalid is False
    assert type(record._end) is float and record._end == end
    # Tied to the exact selected policy.
    assert record.policy_id == expected_policy.policy_id
    assert record.policy.policy_id == expected_policy.policy_id
    assert record.authorization_status == "SUPPLIED_POLICY_MATCH_ONLY"
    assert record.selection.selection_bytes == _render_selection(
        1, len(payload), _digest(payload)
    )
    assert reader._latched is False
    # The established policy boundary's recheck: a real stable reread
    # under the original budget still passes, with the same exact end.
    assert record.recheck(deadline_ms=30000) is True
    assert counts["read_selection"] == 2
    assert record._end == end
    # An actual selection mutation latches a truthful permanent refusal...
    _replace_selection(root, 2, payload)
    assert record.recheck(deadline_ms=30000) is False
    assert record._invalid is True
    assert counts["read_selection"] == 3
    # ...even after the actual record is restored, with no further read.
    _restore_selection(root, _render_selection(1, len(payload), _digest(payload)))
    assert record.recheck(deadline_ms=30000) is False
    assert record._invalid is True
    assert counts["read_selection"] == 3


def test_success_envelope_binds_distinct_route_tuples_under_same_end(tmp_path, monkeypatch):
    # One principal whose full allowed operations include answer, search
    # and sources:read: two genuinely different trusted requested tuples
    # under the same end are each returned intact by the owner-binding,
    # while the full-grant legacy admission and its reread behavior are
    # unchanged, so the returned value itself distinguishes the route
    # requirement from the record's granted operations.
    full_operations = ("answer", "search", "sources:read")
    payload = _payload(operations=full_operations)
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    end = time.monotonic() + 20.0
    first = _entry(reader, CREDENTIAL, end, SEARCH_OPERATIONS)
    assert type(first) is pooa.OnlineOperationAdmission
    assert first.required_operations == SEARCH_OPERATIONS
    assert type(first.admission) is ppr.PolicyRequestAdmission
    assert first.admission.operations == full_operations
    assert first.admission.policy_id == _expected_policy(full_operations).policy_id
    assert first.admission._end == end
    assert first.admission._invalid is False
    second = _entry(reader, CREDENTIAL, end, ANSWER_OPERATIONS)
    assert type(second) is pooa.OnlineOperationAdmission
    assert second.required_operations == ANSWER_OPERATIONS
    assert type(second.admission) is ppr.PolicyRequestAdmission
    assert second.admission.operations == full_operations
    assert second.admission.policy_id == _expected_policy(full_operations).policy_id
    assert second.admission._end == end
    assert second.admission._invalid is False
    assert first.admission is not second.admission
    assert counts["capture"] == 2 and counts["admit"] == 2
    assert counts["match"] == 2
    assert counts["match_operations"] == [SEARCH_OPERATIONS, ANSWER_OPERATIONS]
    # The full-grant legacy admission and its reread behavior are
    # unchanged under the same end.
    assert first.admission.recheck(deadline_ms=30000) is True
    assert second.admission.recheck(deadline_ms=30000) is True
    assert counts["read_selection"] == 4
    assert reader._latched is False


def test_successful_admission_answer_route(tmp_path, monkeypatch):
    payload = _payload(operations=ANSWER_OPERATIONS)
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    admission = _entry(reader, CREDENTIAL, time.monotonic() + 20.0, ANSWER_OPERATIONS)
    assert type(admission) is pooa.OnlineOperationAdmission
    assert admission.required_operations == ANSWER_OPERATIONS
    record = admission.admission
    assert type(record) is ppr.PolicyRequestAdmission
    assert counts["match_operations"] == [ANSWER_OPERATIONS]
    assert record.operations == ANSWER_OPERATIONS
    assert record.policy_id == _expected_policy(ANSWER_OPERATIONS).policy_id
    assert record.recheck(deadline_ms=30000) is True


def test_source_only_principal_specific_denied_for_search_route(tmp_path, monkeypatch):
    # A source-only principal stays a separate admission: for the search
    # route its verified match followed by the missing required operation
    # is the one specific bounded denial, witnessed without any record.
    payload = _payload(operations=SOURCE_ONLY_OPERATIONS)
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    outcome = _entry(reader, CREDENTIAL, time.monotonic() + 20.0)
    assert type(outcome) is pooa.OnlineOperationOutcome
    assert outcome.kind == "online-operation-denied"
    assert dataclasses.asdict(outcome) == {"kind": "online-operation-denied"}
    # The current selected-policy equality was established by the reread.
    assert counts["capture"] == 1 and counts["admit"] == 1 and counts["match"] == 1
    assert counts["read_selection"] == 1
    assert reader._latched is False
    assert not isinstance(outcome, ppr.PolicyRequestAdmission)
    assert not isinstance(outcome, pooa.OnlineOperationAdmission)


def test_missing_required_operation_specific_denied(tmp_path, monkeypatch):
    payload = _payload(operations=("search",))
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    outcome = _entry(reader, CREDENTIAL, time.monotonic() + 20.0)
    assert type(outcome) is pooa.OnlineOperationOutcome
    assert outcome.kind == "online-operation-denied"
    assert counts["match_operations"] == [SEARCH_OPERATIONS]
    assert counts["capture"] == 1 and counts["match"] == 1 and counts["read_selection"] == 1
    assert reader._latched is False
    assert not isinstance(outcome, ppr.PolicyRequestAdmission)
    assert not isinstance(outcome, pooa.OnlineOperationAdmission)


# ------------------------------------------------- generic and ambiguous outcomes


def test_absent_supplied_bytes_authentication_outcome(tmp_path, monkeypatch):
    # Missing supplied bytes: the one private authentication outcome,
    # attributed only after the exact reread equality, content-free.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    outcome = _entry(reader, None, time.monotonic() + 20.0)
    assert type(outcome) is pooa.OnlineOperationOutcome
    assert outcome.kind == pooa._UNAUTHENTICATED
    assert counts["capture"] == 1 and counts["admit"] == 1 and counts["match"] == 1
    assert counts["read_selection"] == 1  # the reread equality precedes attribution
    assert reader._latched is False
    assert not isinstance(outcome, ppr.PolicyRequestAdmission)
    assert not isinstance(outcome, pooa.OnlineOperationAdmission)
    # A separate new request on the clean owner admits the same view.
    fresh = _entry(_reader(root), CREDENTIAL, time.monotonic() + 20.0)
    assert type(fresh) is pooa.OnlineOperationAdmission
    assert type(fresh.admission) is ppr.PolicyRequestAdmission


@pytest.mark.parametrize(
    "credential",
    [
        b"synthetic-credential-" + b"a" * 21,  # 42 bytes, below the minimum
        CREDENTIAL + b"a" * 3,  # 257 bytes, above the maximum
        b"!" + CREDENTIAL[1:],  # a byte outside the admitted alphabet
        CREDENTIAL_OTHER,  # well-formed bytes with no verified match
    ],
)
def test_invalid_or_unmatched_supplied_bytes_authentication_outcome(
    tmp_path, monkeypatch, credential
):
    # The definite invalid supplied shape and the unambiguous absence
    # of a verified match: the same one private authentication
    # outcome, attributed only after the exact reread equality.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    outcome = _entry(reader, credential, time.monotonic() + 20.0)
    assert type(outcome) is pooa.OnlineOperationOutcome
    assert outcome.kind == pooa._UNAUTHENTICATED
    assert counts["capture"] == 1 and counts["admit"] == 1 and counts["match"] == 1
    assert counts["read_selection"] == 1
    assert reader._latched is False
    assert not isinstance(outcome, ppr.PolicyRequestAdmission)
    assert not isinstance(outcome, pooa.OnlineOperationAdmission)


def test_changed_selection_generic_not_specific(tmp_path, monkeypatch):
    # A verified match with insufficient required operations whose
    # selection changes between the match and the final reread: the
    # attribution is ambiguous, so the observation cannot become the
    # specific denial and stays a generic refusal.
    full_payload = _payload()
    root = _make_root(tmp_path / "root", 1, _payload(operations=("search",)))
    reader = _reader(root)
    counts = _counts()

    def swap_after_match(_match):
        _replace_selection(root, 2, full_payload)

    _install_counting(monkeypatch, reader, counts, after_match=swap_after_match)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        _entry(reader, CREDENTIAL, time.monotonic() + 20.0)
    _fixed_error(excinfo.value)
    assert counts["capture"] == 1 and counts["match"] == 1 and counts["read_selection"] == 1
    assert reader._latched is False


def test_changed_selection_generic_full_operations(tmp_path, monkeypatch):
    full_payload = _payload()
    other_payload = _payload(
        principal_id="alpha-2", verifier=hashlib.sha256(CREDENTIAL_OTHER).digest()
    )
    root = _make_root(tmp_path / "root", 1, full_payload)
    reader = _reader(root)
    counts = _counts()

    def swap_after_match(_match):
        _replace_selection(root, 2, other_payload)

    _install_counting(monkeypatch, reader, counts, after_match=swap_after_match)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        _entry(reader, CREDENTIAL, time.monotonic() + 20.0)
    _fixed_error(excinfo.value)
    assert counts["capture"] == 1 and counts["match"] == 1 and counts["read_selection"] == 1
    assert reader._latched is False


@pytest.mark.parametrize(
    "selection_bytes",
    [
        b'{"generation":',
        b"not-json",
        b'{"generation":1,"kind":"slaif-current-policy-selection-v1","schema":1,'
        b'"wire_bytes":42,"wire_sha256":"zz"}',
    ],
)
def test_malformed_selection_generic_refusal(tmp_path, monkeypatch, selection_bytes):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload, selection_bytes=selection_bytes)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        _entry(reader, CREDENTIAL, time.monotonic() + 20.0)
    _fixed_error(excinfo.value)
    assert counts["capture"] == 1 and counts["admit"] == 0
    assert counts["match"] == 0 and counts["read_selection"] == 0
    assert reader._latched is False


def test_missing_selection_generic_refusal(tmp_path, monkeypatch):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload, write_selection=False)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        _entry(reader, CREDENTIAL, time.monotonic() + 20.0)
    _fixed_error(excinfo.value)
    assert counts["capture"] == 1 and counts["admit"] == 0
    assert counts["match"] == 0 and counts["read_selection"] == 0
    assert reader._latched is False


# --------------------------------------------------- expiry against the fixed end


def test_expired_end_at_entry_deadline_outcome(tmp_path, monkeypatch):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    outcome = _entry(reader, CREDENTIAL, time.monotonic() - 0.01)
    assert type(outcome) is pooa.OnlineOperationOutcome
    assert outcome.kind == "online-operation-deadline-expired"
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
    outcome = _entry(reader, CREDENTIAL, end)
    assert type(outcome) is pooa.OnlineOperationOutcome
    assert outcome.kind == "online-operation-deadline-expired"
    assert counts["capture"] == 1 and counts["read_selection"] == 0
    assert counts["admit"] == 0 and counts["match"] == 0
    assert reader._latched is False


def test_expired_end_after_match_deadline_outcome(tmp_path, monkeypatch):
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
    outcome = _entry(reader, CREDENTIAL, end)
    assert type(outcome) is pooa.OnlineOperationOutcome
    assert outcome.kind == "online-operation-deadline-expired"
    assert counts["capture"] == 1 and counts["admit"] == 1 and counts["match"] == 1
    assert counts["read_selection"] == 0
    assert reader._latched is False


def test_expired_end_late_usable_success_never_delivered(tmp_path, monkeypatch):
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
    outcome = _entry(reader, CREDENTIAL, end)
    # The late usable success is refused: the bounded typed deadline
    # outcome, no admission record.
    assert type(outcome) is pooa.OnlineOperationOutcome
    assert outcome.kind == "online-operation-deadline-expired"
    assert counts["capture"] == 1 and counts["read_selection"] == 1
    assert reader._latched is False


def test_expired_end_late_specific_denial_never_delivered(tmp_path, monkeypatch):
    payload = _payload(operations=("search",))
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    clock = {"now": time.monotonic()}
    monkeypatch.setattr(time, "monotonic", lambda: clock["now"])
    end = clock["now"] + 5.0

    def cut_after_read(_selection):
        clock["now"] = end + 1.0

    _install_counting(monkeypatch, reader, counts, after_read=cut_after_read)
    outcome = _entry(reader, CREDENTIAL, end)
    # The late specific denial is refused the same way: the definite
    # expiry against the same fixed end, never the denial outcome.
    assert type(outcome) is pooa.OnlineOperationOutcome
    assert outcome.kind == "online-operation-deadline-expired"
    assert counts["capture"] == 1 and counts["match"] == 1 and counts["read_selection"] == 1
    assert reader._latched is False


# -------------------------------------------------- legacy entries unchanged


def test_legacy_fixed_end_entry_same_outcomes(tmp_path, monkeypatch):
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_legacy_counting(monkeypatch, reader, counts)
    end = time.monotonic() + 20.0
    admission = ppr._request_current_view_fixed_end(reader, CREDENTIAL, end=end)
    assert type(admission) is ppr.PolicyRequestAdmission
    assert admission.policy_id == _expected_policy().policy_id
    assert admission.operations == OPERATIONS
    assert admission.recheck(deadline_ms=30000) is True
    # The missing-operation case of the generic entry stays generic: no
    # typed outcome, and the legacy phase order refuses before the
    # final reread.
    root2 = _make_root(tmp_path / "root-2", 1, _payload(operations=("search",)))
    reader2 = _reader(root2)
    counts2 = _counts()
    _install_legacy_counting(monkeypatch, reader2, counts2)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        ppr._request_current_view_fixed_end(reader2, CREDENTIAL, end=time.monotonic() + 20.0)
    _fixed_error(excinfo.value)
    assert counts2["capture"] == 1 and counts2["match"] == 1
    assert counts2["match_operations"] == [SEARCH_OPERATIONS]
    assert counts2["read_selection"] == 0
    # An unknown credential stays the same fixed generic refusal.
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        ppr._request_current_view_fixed_end(reader, CREDENTIAL_OTHER, end=time.monotonic() + 20.0)
    _fixed_error(excinfo.value)
    # A definite expiry in the generic entry stays a generic refusal,
    # not a typed outcome.
    root3 = _make_root(tmp_path / "root-3", 1, payload)
    reader3 = _reader(root3)
    counts3 = _counts()
    clock = {"now": time.monotonic()}
    monkeypatch.setattr(time, "monotonic", lambda: clock["now"])
    late_end = clock["now"] + 2.0

    def cut_after_capture(_captured):
        clock["now"] = late_end + 1.0

    _install_legacy_counting(monkeypatch, reader3, counts3, after_capture=cut_after_capture)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        ppr._request_current_view_fixed_end(reader3, CREDENTIAL, end=late_end)
    _fixed_error(excinfo.value)
    assert counts3["capture"] == 1 and counts3["read_selection"] == 0
    assert reader3._latched is False


def test_legacy_relative_entry_same_outcomes(tmp_path, monkeypatch):
    root = _make_root(tmp_path / "root", 1, _payload(operations=("search",)))
    reader = _reader(root)
    counts = _counts()
    _install_legacy_counting(monkeypatch, reader, counts)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        ppr.request_current_view(reader, CREDENTIAL, deadline_ms=30000)
    _fixed_error(excinfo.value)
    assert counts["read_selection"] == 0
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        ppr.request_current_view(_reader(root), CREDENTIAL_OTHER, deadline_ms=30000)
    _fixed_error(excinfo.value)


# ------------------------------------------- no permission or existence signals


def test_no_content_in_any_refusal(tmp_path, monkeypatch):
    markers = (PRINCIPAL_ID, DOC_ID, REVISION_ID, SCOPE_DIGEST)

    def check(excinfo):
        error = excinfo.value
        _fixed_error(error)
        for marker in markers:
            assert marker not in str(error)
            assert marker not in repr(error)

    def check_outcome(outcome):
        assert dataclasses.asdict(outcome) == {"kind": pooa._UNAUTHENTICATED}
        for marker in markers:
            assert marker not in str(outcome)

    # Absent bytes: the one private authentication outcome.
    root = _make_root(tmp_path / "root", 1, _payload())
    reader = _reader(root)
    _install_counting(monkeypatch, reader, _counts())
    check_outcome(_entry(reader, None, time.monotonic() + 20.0))
    # Unmatched well-formed bytes: the same fixed outcome.
    reader2 = _reader(root)
    _install_counting(monkeypatch, reader2, _counts())
    check_outcome(_entry(reader2, CREDENTIAL_OTHER, time.monotonic() + 20.0))
    # The ambiguous changed-selection case.
    full_payload = _payload()
    root3 = _make_root(tmp_path / "root-3", 1, _payload(operations=("search",)))
    reader3 = _reader(root3)

    def swap_after_match(_match):
        _replace_selection(root3, 2, full_payload)

    _install_counting(monkeypatch, reader3, _counts(), after_match=swap_after_match)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        _entry(reader3, CREDENTIAL, time.monotonic() + 20.0)
    check(excinfo)
    # The specific denial outcome itself carries no matched material.
    root4 = _make_root(tmp_path / "root-4", 1, _payload(operations=SOURCE_ONLY_OPERATIONS))
    reader4 = _reader(root4)
    _install_counting(monkeypatch, reader4, _counts())
    outcome = _entry(reader4, CREDENTIAL, time.monotonic() + 20.0)
    assert dataclasses.asdict(outcome) == {"kind": "online-operation-denied"}
    for marker in markers:
        assert marker not in str(outcome)


# ---------------------------------------------------------------- entry admission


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
        ("reader", valid_end, ("search", "sources:read", "answer")),  # above the bound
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
        pooa._admit_online_operation_fixed_end(target, CREDENTIAL, end=end, operations=operations)
    _fixed_error(excinfo.value)
    assert counts == _counts()  # every argument refusal precedes any reader call
    assert real_reader._latched is False


def test_standalone_source_only_tuple_refused_before_reader_call(tmp_path, monkeypatch):
    # The standalone source-read tuple belongs to the existing separate
    # source gate; the typed online entry refuses it before any reader
    # call even though a source-only principal is present in the view.
    root = _make_root(tmp_path / "root", 1, _payload(operations=SOURCE_ONLY_OPERATIONS))
    real_reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, real_reader, counts)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        _entry(real_reader, CREDENTIAL, time.monotonic() + 20.0, SOURCE_ONLY_OPERATIONS)
    _fixed_error(excinfo.value)
    assert counts == _counts()  # no reader call of any kind
    assert real_reader._latched is False


def test_recheck_deadline_refused(tmp_path, monkeypatch):
    root = _make_root(tmp_path / "root", 1, _payload())
    reader = _reader(root)
    _install_counting(monkeypatch, reader, _counts())
    admission = _entry(reader, CREDENTIAL, time.monotonic() + 20.0)
    record = admission.admission
    for bad_deadline in (0, 30001, -1, 1.5, True, "30000"):
        with pytest.raises(ppr.PolicyRequestError) as excinfo:
            record.recheck(deadline_ms=bad_deadline)
        _fixed_error(excinfo.value)
    # A nominal deadline still rechecks under the original end.
    assert record.recheck(deadline_ms=30000) is True
