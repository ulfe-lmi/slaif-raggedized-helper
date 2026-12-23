"""Private query restriction composition witnesses
(PAR-014-QUERY-SCOPE-RESTRICTIONS-A).

The pure composition step is witnessed over the existing locked
synthetic setup, whose fixture grammar (the trusted-writer selection
publication, the test-side wire emitter and the typed synthetic
credential) is re-derived independently here: one genuine
``PolicyRequestAdmission`` is established through the real
``PolicyCaptureReader``, the real pure decoder and the real matcher,
and the admitted principal grants and the existing trusted
restrictions are the upper boundary that each present narrowing can
only intersect:

- an omitted filter preserves the existing permission semantics: with
  no existing restriction no restriction is introduced, and each
  omitted field passes the existing trusted restriction through
  unchanged;
- a proper intersection keeps exactly the admitted values present in
  the admitted grants, the existing trusted restriction and the
  narrowing;
- the already narrower trusted restriction wins over a broader
  admitted narrowing;
- an explicit empty restriction is preserved across the handoff and a
  disjoint filter intersects to a fixed, safe empty restriction
  without refusal;
- an attempted broadening with denied corpus or version values is
  excluded from the result, never refused and never admitted;
- the existing reader allowance consumes the exact resulting
  restrictions, and the retained query owner's own authority bounder
  and hash accept the snapshot;
- an invalid nominal admission, restriction, narrowing, filter or
  lifetime shape refuses content-free with the fixed message and no
  surviving cause or context, including an empty or non strict UTF-8
  filter entry under the typed owner's nonempty strict UTF-8 grammar
  while the valid explicit empty tuple stays admitted;
- a foreign creator PID refuses, and the observed invalid latch of an
  admission genuinely latched by a changed current selection refuses
  before any authority composition with no reread and the unchanged
  original end;
- a marker principal or narrowing value never appears in a refusal;
- the selected original operation lifetime is preserved unchanged on
  the owner record: a spent end refuses before any record custody and
  the same absolute end rechecks at every phase boundary and
  immediately before the record is released, a synthetic clock
  crossing during composition refusing without a partial result.

All synthetic and offline: the genuine admission roundtrip and the
in-memory composition are the only work; no read beyond the admission
fixture, no new policy admission, no pin work, no catalog operation,
no model call, no HTTP status mapping and no modification of legacy
entry behavior.  Bounded pytest in owned scratch: wall 120 s, CPU 60 s,
address space 1 GiB, one thread.  Baseline NOT_RUN. DHA NONE.
"""

import dataclasses
import hashlib
import inspect
import json
import os
import time
from pathlib import Path

import pytest

from slaif_raggedized_helper import private_online_query_restrictions as qsr
from slaif_raggedized_helper import private_policy_capture as capture
from slaif_raggedized_helper import private_policy_request as ppr
from slaif_raggedized_helper import provenance_records as p
from slaif_raggedized_helper import raw_lexical_search as lexical
from slaif_raggedized_helper import supplied_policy as sp
from slaif_raggedized_helper.provenance_records import admit_record

_KIND = "slaif-current-policy-selection-v1"
_SELECTION = "current-policy.json"
_MAGIC = b"slaif-supplied-policy-view-v1\n"
CREDENTIAL = b"synthetic-credential-" + b"a" * 22  # exactly 43
PRINCIPAL_ID = "alpha-1"
VERIFIER = hashlib.sha256(CREDENTIAL).digest()
OPERATIONS = ("search", "sources:read")
CORPORA = ("corpus-a", "corpus-b")
VERSIONS = ("v1", "v2")
LABELS = ("label-a",)
DOC_ID = "doc-1"
REVISION_ID = "sha256:" + "0" * 64
SCOPE_DIGEST = "f" * 64
REFUSED = ("private query restriction refused",)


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


def _make_root(directory, generation, payload):
    directory = Path(directory)
    directory.mkdir(mode=0o700)
    os.chmod(str(directory), 0o700)
    digest = _digest(payload)
    _write_private(directory / _SELECTION, _render_selection(generation, len(payload), digest))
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


def _payload(principal_id=PRINCIPAL_ID, corpora=CORPORA, versions=VERSIONS, labels=LABELS):
    principals = [(principal_id, VERIFIER, OPERATIONS, corpora, versions, labels)]
    documents = [(DOC_ID, [(REVISION_ID, SCOPE_DIGEST)])]
    return encode_policy(principals, documents)


def _grants(corpora=CORPORA, versions=VERSIONS, labels=LABELS):
    return admit_record(
        "Grants",
        {"schema_version": 1, "corpora": corpora, "versions": versions, "labels": labels},
    )


def _expected_policy():
    principal = sp.PrincipalSpec(PRINCIPAL_ID, VERIFIER, OPERATIONS, _grants())
    document = sp.DocumentRule(DOC_ID, ((REVISION_ID, SCOPE_DIGEST),))
    return sp.admit_policy((principal,), (document,))


def _reader(root):
    return capture.PolicyCaptureReader(str(root))


def _admission(root):
    return ppr.request_current_view(_reader(root), CREDENTIAL, deadline_ms=30000)


def _restrictions(corpora=None, versions=None):
    return p.Restrictions(schema_version=1, corpora=corpora, versions=versions)


def _scope(corpus, version):
    return p.Scope(
        schema_version=1,
        document_id="doc-" + corpus,
        revision_id=REVISION_ID,
        corpus=corpus,
        version=version,
        labels=LABELS,
        processing_approved=True,
        redistribution_rights="allowed",
    )


def _refused(call):
    with pytest.raises(qsr.QueryRestrictionError) as excinfo:
        call()
    error = excinfo.value
    assert error.args == REFUSED
    assert error.__cause__ is None and error.__context__ is None
    return error


@pytest.fixture
def admission(tmp_path):
    root = _make_root(tmp_path / "root", 1, _payload())
    return _admission(root)


# ---------------------------------------------------------------- origins/API


def test_module_origin_is_assigned_worktree():
    # Derived from this test file's resolved physical location
    # (tests/unit/test_private_online_query_restrictions.py -> worktree
    # root / src), so a canonical transfer or CI keeps the same
    # fail-closed origin check.
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (qsr, ppr, capture, p, lexical):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), "module origin outside assigned worktree"


def test_public_api_surface():
    assert qsr.__all__ == [
        "QueryRestrictionError",
        "QueryRestrictionNarrowing",
        "QueryRestrictionSnapshot",
        "compose_query_restrictions",
    ]
    parameters = list(inspect.signature(qsr.compose_query_restrictions).parameters.items())
    assert [name for name, _ in parameters] == ["admission", "restrictions", "narrowing"]
    assert all(p.kind is inspect.Parameter.POSITIONAL_OR_KEYWORD for _, p in parameters)


def test_error_is_fixed_input_free_value_error(admission):
    error = _refused(lambda: qsr.compose_query_restrictions(admission, None, object()))
    assert isinstance(error, ValueError)
    assert error.args == REFUSED


def test_snapshot_record_is_frozen_and_detached(admission):
    snap = qsr.compose_query_restrictions(admission, None, qsr.QueryRestrictionNarrowing())
    assert type(snap) is qsr.QueryRestrictionSnapshot
    assert type(snap.restrictions) is p.Restrictions
    assert snap.policy_id == _expected_policy().policy_id
    # The selected original operation lifetime is preserved unchanged.
    assert snap.end == admission._end
    with pytest.raises(dataclasses.FrozenInstanceError):
        snap.end = snap.end + 1.0
    # Detached: the owner record conveys only the owned restriction
    # snapshot, the selected policy identity and the preserved
    # lifetime - no admission custody.
    assert tuple(f.name for f in dataclasses.fields(snap)) == (
        "restrictions",
        "policy_id",
        "end",
    )
    assert "admission" not in repr(snap)


# ------------------------------------------------- omitted and intersecting


def test_omitted_filter_preserves_existing_permission_semantics(admission):
    # No existing restriction and no narrowing introduces no
    # restriction.
    snap = qsr.compose_query_restrictions(admission, None, qsr.QueryRestrictionNarrowing())
    assert (snap.restrictions.corpora, snap.restrictions.versions) == (None, None)
    # The existing trusted restriction passes through unchanged when
    # the corresponding narrowing is omitted, as an owned copy.
    current = _restrictions(corpora=("corpus-a",), versions=("v1",))
    snap = qsr.compose_query_restrictions(admission, current, qsr.QueryRestrictionNarrowing())
    assert (snap.restrictions.corpora, snap.restrictions.versions) == (("corpus-a",), ("v1",))
    assert snap.restrictions is not current
    assert snap.restrictions == current
    # One present field intersects the upper boundary while the omitted
    # field passes through unchanged.
    other = _restrictions(corpora=("corpus-a",), versions=None)
    snap = qsr.compose_query_restrictions(
        admission, other, qsr.QueryRestrictionNarrowing(versions=("v1", "v2"))
    )
    assert (snap.restrictions.corpora, snap.restrictions.versions) == (("corpus-a",), ("v1", "v2"))


def test_proper_intersection(admission):
    current = _restrictions(corpora=("corpus-a", "corpus-b"), versions=None)
    narrowing = qsr.QueryRestrictionNarrowing(corpora=("corpus-b",), versions=("v2",))
    snap = qsr.compose_query_restrictions(admission, current, narrowing)
    # The narrowing value present in the admitted grants and the
    # existing trusted restriction is kept, and the omitted current
    # version field bounds nothing.
    assert (snap.restrictions.corpora, snap.restrictions.versions) == (("corpus-b",), ("v2",))


def test_already_narrower_trusted_restriction_keeps_the_narrower_side(admission):
    current = _restrictions(corpora=("corpus-a",), versions=("v1",))
    # A broader admitted narrowing cannot re-widen the trusted side.
    narrowing = qsr.QueryRestrictionNarrowing(
        corpora=("corpus-a", "corpus-b"), versions=("v1", "v2")
    )
    snap = qsr.compose_query_restrictions(admission, current, narrowing)
    assert (snap.restrictions.corpora, snap.restrictions.versions) == (("corpus-a",), ("v1",))
    # The narrower trusted side also wins over an omitted narrowing.
    other = _restrictions(corpora=("corpus-b",), versions=("v2",))
    snap = qsr.compose_query_restrictions(admission, other, qsr.QueryRestrictionNarrowing())
    assert (snap.restrictions.corpora, snap.restrictions.versions) == (("corpus-b",), ("v2",))


# -------------------------------------------------- empty and disjoint sets


def test_explicit_empty_restriction_preserved_and_disjoint_filter_yields_empty(admission):
    # An explicit empty filter preserves the empty restriction.
    snap = qsr.compose_query_restrictions(
        admission, None, qsr.QueryRestrictionNarrowing(corpora=())
    )
    assert snap.restrictions.corpora == () and snap.restrictions.versions is None
    # An existing explicit empty restriction stays empty under an
    # omitted and a broader narrowing.
    empty = _restrictions(corpora=(), versions=None)
    snap = qsr.compose_query_restrictions(admission, empty, qsr.QueryRestrictionNarrowing())
    assert snap.restrictions.corpora == ()
    snap = qsr.compose_query_restrictions(
        admission, empty, qsr.QueryRestrictionNarrowing(corpora=("corpus-a",))
    )
    assert snap.restrictions.corpora == ()
    # A disjoint filter intersects to a fixed, safe empty restriction
    # without refusal, and the empty restriction denies everything to
    # the existing reader allowance.
    snap = qsr.compose_query_restrictions(
        admission, None, qsr.QueryRestrictionNarrowing(corpora=("corpus-c",), versions=("v9",))
    )
    assert (snap.restrictions.corpora, snap.restrictions.versions) == ((), ())
    assert p.reader_allows(_scope("corpus-a", "v1"), admission.grants, snap.restrictions) is (
        False
    )
    assert p.reader_allows(_scope("corpus-a", "v1"), admission.grants, None) is True


def test_attempted_broadening_excludes_denied_values(admission):
    # Denied corpus and version values stay out of the result: the
    # narrowing only intersects, it never extends the upper boundary.
    narrowing = qsr.QueryRestrictionNarrowing(
        corpora=("corpus-a", "corpus-c"), versions=("v1", "v9")
    )
    snap = qsr.compose_query_restrictions(admission, None, narrowing)
    assert snap.restrictions.corpora == ("corpus-a",)
    assert snap.restrictions.versions == ("v1",)
    # The denied corpus still reaches the reader allowance never, with
    # or without the composed restriction.
    assert p.reader_allows(_scope("corpus-c", "v1"), admission.grants, snap.restrictions) is False
    assert p.reader_allows(_scope("corpus-a", "v1"), admission.grants, snap.restrictions) is True


# ------------------------------------------------------ reader allowance


def test_reader_allowance_consumes_the_exact_resulting_restrictions(admission):
    current = _restrictions(corpora=("corpus-a",), versions=("v1",))
    narrowing = qsr.QueryRestrictionNarrowing(
        corpora=("corpus-a", "corpus-b"), versions=("v1", "v2")
    )
    snap = qsr.compose_query_restrictions(admission, current, narrowing)
    grants = admission.grants
    # The existing reader allowance consumes the exact resulting
    # restrictions: allowed inside them, denied outside them.
    assert p.reader_allows(_scope("corpus-a", "v1"), grants, snap.restrictions) is True
    assert p.reader_allows(_scope("corpus-a", "v2"), grants, snap.restrictions) is False
    assert p.reader_allows(_scope("corpus-b", "v1"), grants, snap.restrictions) is False
    assert p.reader_allows(_scope("corpus-b", "v1"), grants, None) is True
    # The retained query owner's own authority bounder and hash accept
    # the exact resulting restriction snapshot.
    _, bound = lexical._authority(None, snap.restrictions)
    assert bound == snap.restrictions
    assert lexical._authority_hash(grants, snap.restrictions) == lexical._authority_hash(
        grants, bound
    )


# ------------------------------------------------------- invalid shapes


def test_invalid_nominal_shapes_refuse(admission):
    n = qsr.QueryRestrictionNarrowing()
    _refused(lambda: qsr.compose_query_restrictions(None, None, n))
    _refused(lambda: qsr.compose_query_restrictions(object(), None, n))
    _refused(lambda: qsr.compose_query_restrictions(admission, ("corpus-a",), n))
    _refused(lambda: qsr.compose_query_restrictions(admission, 1, n))
    _refused(lambda: qsr.compose_query_restrictions(admission, {"schema_version": 1}, n))
    _refused(lambda: qsr.compose_query_restrictions(admission, admission.grants, n))
    _refused(lambda: qsr.compose_query_restrictions(admission, None, None))
    _refused(lambda: qsr.compose_query_restrictions(admission, None, object()))
    _refused(lambda: qsr.compose_query_restrictions(admission, None, {"corpora": None}))
    _refused(lambda: qsr.compose_query_restrictions(admission, None, ("corpus-a",)))
    # A subclass of the nominal admission type is still not the exact
    # established type.
    class _Sub(ppr.PolicyRequestAdmission):
        pass

    _refused(lambda: qsr.compose_query_restrictions(_Sub.__new__(_Sub), None, n))


def test_invalid_filter_shapes_refuse(admission):
    def _refuses(narrowing):
        _refused(lambda: qsr.compose_query_restrictions(admission, None, narrowing))

    _refuses(qsr.QueryRestrictionNarrowing(corpora=["corpus-a"]))
    _refuses(qsr.QueryRestrictionNarrowing(corpora=("corpus-a", 1)))
    _refuses(qsr.QueryRestrictionNarrowing(corpora=("corpus-a", None)))
    _refuses(qsr.QueryRestrictionNarrowing(corpora=("corpus-b", "corpus-a")))  # unsorted
    _refuses(qsr.QueryRestrictionNarrowing(corpora=("corpus-a", "corpus-a")))  # duplicate
    _refuses(qsr.QueryRestrictionNarrowing(corpora=tuple("c%03d" % i for i in range(129))))
    _refuses(qsr.QueryRestrictionNarrowing(corpora=("corpus-a", "")))  # empty entry
    _refuses(qsr.QueryRestrictionNarrowing(versions=("\ud800",)))  # lone surrogate
    long_versions = tuple("k%06d" % i + "x" * 593 for i in range(128))
    _refuses(qsr.QueryRestrictionNarrowing(versions=long_versions))


def test_spent_or_tampered_operation_end_refuses_before_custody(admission):
    n = qsr.QueryRestrictionNarrowing()
    for bad_end in (
        time.monotonic() - 0.01,
        30,
        "30.0",
        True,
        None,
        float("nan"),
        float("inf"),
        float("-inf"),
    ):
        object.__setattr__(admission, "_end", bad_end)
        _refused(lambda: qsr.compose_query_restrictions(admission, None, n))


def test_foreign_creator_pid_refuses(admission):
    n = qsr.QueryRestrictionNarrowing()
    object.__setattr__(admission, "_owner_pid", os.getpid() + 1)
    _refused(lambda: qsr.compose_query_restrictions(admission, None, n))


def test_tampered_policy_identity_refuses(admission):
    n = qsr.QueryRestrictionNarrowing()
    object.__setattr__(admission, "policy_id", "sha256:" + "0" * 63)
    _refused(lambda: qsr.compose_query_restrictions(admission, None, n))


# ------------------------------------------------------- end rechecks


def test_genuinely_latched_invalid_admission_refuses(tmp_path, monkeypatch):
    # A genuine changed current selection latches the admission
    # invalid through its owner's own recheck, and the observed
    # invalid latch refuses before any authority composition, with
    # no reread and the unchanged original end.
    payload = _payload()
    root = _make_root(tmp_path / "root", 1, payload)
    reader = _reader(root)
    admission = ppr.request_current_view(reader, CREDENTIAL, deadline_ms=30000)
    assert admission._invalid is False
    end_before = admission._end
    # Trusted-writer fixture role: publish a changed selected record.
    _replace_selection(root, 2, _payload(corpora=("corpus-c",)))
    assert admission.recheck(deadline_ms=30000) is False
    assert admission._invalid is True
    real_read_selection = capture.PolicyCaptureReader.read_selection.__get__(
        reader, type(reader)
    )
    reads = {"n": 0}

    def counting(*args, **kwargs):
        reads["n"] += 1
        return real_read_selection(*args, **kwargs)

    monkeypatch.setattr(reader, "read_selection", counting)
    n = qsr.QueryRestrictionNarrowing()
    _refused(lambda: qsr.compose_query_restrictions(admission, None, n))
    assert reads["n"] == 0
    assert admission._end == end_before


def test_clock_crossing_during_composition_refuses(monkeypatch, admission):
    # The same absolute end rechecks at every phase boundary: a
    # synthetic clock crossing during composition yields the fixed
    # refusal without a partial result.
    base = time.monotonic()
    object.__setattr__(admission, "_end", base + 5.0)
    scripted = iter([base, base + 0.001, base + 0.002, base + 99.0])

    def fake():
        try:
            return next(scripted)
        except StopIteration:
            return base + 99.0

    class _Clock:
        @staticmethod
        def monotonic():
            return fake()

        def __getattr__(self, name):
            return getattr(time, name)

    monkeypatch.setattr(qsr, "time", _Clock())
    n = qsr.QueryRestrictionNarrowing()
    _refused(lambda: qsr.compose_query_restrictions(admission, None, n))


def test_non_exception_baseexception_propagates_by_identity(monkeypatch, admission):
    def _boom():
        raise KeyboardInterrupt

    class _Clock:
        @staticmethod
        def monotonic():
            return _boom()

        def __getattr__(self, name):
            return getattr(time, name)

    monkeypatch.setattr(qsr, "time", _Clock())
    with pytest.raises(KeyboardInterrupt):
        qsr.compose_query_restrictions(admission, None, qsr.QueryRestrictionNarrowing())


# -------------------------------------------------- content-free refusals


def test_refusal_carries_no_caller_or_principal_values(tmp_path):
    # A marker principal and marker narrowing values never appear in
    # the fixed content-free refusal or in a successful composition.
    payload = _payload(principal_id="marker-principal-xyz")
    root = _make_root(tmp_path / "root", 1, payload)
    admission = _admission(root)
    admitted = qsr.QueryRestrictionNarrowing(
        corpora=("marker-denied-corpus-1", "marker-denied-corpus-2")
    )
    snap = qsr.compose_query_restrictions(admission, None, admitted)
    assert "marker" not in repr(snap.restrictions)
    unsorted = qsr.QueryRestrictionNarrowing(
        corpora=("marker-denied-corpus-2", "marker-denied-corpus-1")
    )
    error = _refused(lambda: qsr.compose_query_restrictions(admission, None, unsorted))
    text = str(error) + repr(error)
    assert "marker" not in text
    assert error.args == REFUSED


def test_repeated_composition_is_stable(admission):
    current = _restrictions(corpora=("corpus-a",), versions=None)
    narrowing = qsr.QueryRestrictionNarrowing(corpora=("corpus-a",))
    first = qsr.compose_query_restrictions(admission, current, narrowing)
    second = qsr.compose_query_restrictions(admission, current, narrowing)
    assert first == second
    assert first.restrictions is not second.restrictions
    assert first.end == second.end == admission._end
