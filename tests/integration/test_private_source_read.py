"""Fresh source-read authorization witnesses (objective 013, PAR-013-SOURCE-READ-POLICY-A).

Hosted-only synthetic nodes: only configured hosted runners execute
this module; the local proof is collection only.  Every byte is
generated here in a private temporary directory and installed through
the real current-policy writer, and the trusted-writer selection
publication, the test-side wire emitter and the typed token are the
exact re-derived fixture grammar of the existing fixed-end current-view
lane (``tests/integration/test_private_policy_fixed_end_composition.
py``).  The real ``PolicyCaptureReader``, the real pure decoder and the
real matcher compose under the fresh private source-read end entry,
and a deterministic test-only clock cut proves the parent original
cutoff with clean owned teardown.  No canonical, live, supplied_bytes or
service resource is touched; no production hook is added.
"""

import hashlib
import json
import os
import time
from pathlib import Path

import pytest

from slaif_raggedized_helper import private_policy_capture as capture
from slaif_raggedized_helper import private_policy_payload as payload_install
from slaif_raggedized_helper import private_policy_request as ppr
from slaif_raggedized_helper import private_source_read as psr
from slaif_raggedized_helper import provenance_records as provenance
from slaif_raggedized_helper import supplied_policy as sp
from slaif_raggedized_helper import supplied_policy_wire as spw
from slaif_raggedized_helper.provenance_records import admit_record
from slaif_raggedized_helper.schema import fingerprint
from test_raw_snapshot_directory_composition import restore_owned_directories  # noqa: F401

_KIND = "slaif-current-policy-selection-v1"
_SELECTION = "current-policy.json"
_MAGIC = b"slaif-supplied-policy-view-v1\n"
SUPPLIED = b"synthetic-supp-bytes-" + b"a" * 22  # exactly 43
PRINCIPAL_ID = "src-1"
VERIFIER = hashlib.sha256(SUPPLIED).digest()
OPERATIONS_SRC = ("sources:read",)
OPERATIONS_HELD = ("search", "sources:read")
OPERATIONS_BROAD = ("answer", "search", "sources:read")
CORPORA = ("corpus-a",)
VERSIONS = ("v1",)
LABELS = ("label-a",)
DOC_ID = "doc-1"
REVISION_ID = "sha256:" + "0" * 64
NEW_REVISION_ID = "sha256:" + "1" * 64
SCOPE_VALUE = {
    "schema_version": 1,
    "document_id": DOC_ID,
    "revision_id": REVISION_ID,
    "corpus": CORPORA[0],
    "version": VERSIONS[0],
    "labels": list(LABELS),
    "processing_approved": True,
    "redistribution_rights": "allowed",
}
SCOPE_BYTES = json.dumps(
    SCOPE_VALUE, sort_keys=True, separators=(",", ":"), ensure_ascii=True
).encode("ascii")
SCOPE_DIGEST = fingerprint({"kind": "embedding-source-scope-v1", "scope": SCOPE_VALUE})[7:]
NEW_SCOPE_VALUE = dict(SCOPE_VALUE, revision_id=NEW_REVISION_ID)
NEW_SCOPE_BYTES = json.dumps(
    NEW_SCOPE_VALUE, sort_keys=True, separators=(",", ":"), ensure_ascii=True
).encode("ascii")
NEW_SCOPE_DIGEST = fingerprint({"kind": "embedding-source-scope-v1", "scope": NEW_SCOPE_VALUE})[
    7:
]


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _u32(value):
    return value.to_bytes(4, "big")


def _s(text):
    return _u32(len(text.encode("utf-8"))) + text.encode("utf-8")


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
    # The real current-policy writer installs the exact admitted wire
    # bytes at their immutable digest name; selection remains a
    # separate trusted-writer publication.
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
    _write_private(repl, _render_selection(generation, len(payload), _digest(payload)))
    os.replace(str(repl), str(Path(root) / _SELECTION))


def _grants(corpora, versions, labels):
    return admit_record(
        "Grants",
        {"schema_version": 1, "corpora": corpora, "versions": versions, "labels": labels},
    )


def _expected_policy_id(principal, documents):
    principal_id, verifier, operations, corpora, versions, labels = principal
    spec = sp.PrincipalSpec(principal_id, verifier, operations, _grants(corpora, versions, labels))
    rules = tuple(
        sp.DocumentRule(document_id, tuple(pairs)) for document_id, pairs in documents
    )
    return sp.admit_policy((spec,), rules).policy_id


def _reader(root):
    return capture.PolicyCaptureReader(str(root))


def _counts():
    return {"capture": 0, "read_selection": 0, "admit": 0, "match": 0, "match_operations": []}


def _install_counting(monkeypatch, reader, counts, *, after_capture=None):
    # Counting wrappers that delegate the real functions at the intended
    # boundaries; the real bound methods are always taken from the class,
    # so reinstalls never wrap a prior wrapper.  No production hook is
    # added.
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
        counts["match_operations"].append(tuple(operations))
        return real_match(policy, supplied_bytes, operations)

    monkeypatch.setattr(reader, "capture", counting_capture)
    monkeypatch.setattr(reader, "read_selection", counting_read_selection)
    monkeypatch.setattr(ppr, "admit_policy_bytes", counting_admit)
    monkeypatch.setattr(ppr, "match_supplied", counting_match)


class _CutClock:
    """Deterministic test-only monotonic: real until the cut is set,
    then a fixed offset far past any original request end."""

    def __init__(self, offset=3600.0):
        self._offset = offset
        self._past = False

    def monotonic(self):
        if self._past:
            return time.monotonic() + self._offset
        return time.monotonic()

    def __getattr__(self, name):
        return getattr(time, name)


def _fixed_refusal(excinfo):
    error = excinfo.value
    assert error.args == ("private policy request refused",)
    assert error.__cause__ is None and error.__context__ is None
    return error


def _admit_source_read(
    tmp_path, monkeypatch, name, principal, documents, *, revision, scope_bytes, restrictions=None
):
    root, payload = _install_policy(tmp_path, name, [principal], documents)
    _publish_selection(root, 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    end = time.monotonic() + 20.0
    authorization = psr._authorize_source_read_fixed_end(
        reader,
        SUPPLIED,
        end=end,
        document=DOC_ID,
        revision=revision,
        scope_bytes=scope_bytes,
        restrictions=restrictions,
    )
    return root, payload, reader, counts, end, authorization


def test_source_read_admission_source_only_permission_and_bindings(tmp_path, monkeypatch):
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = [(DOC_ID, [(REVISION_ID, SCOPE_DIGEST)])]
    root, payload, reader, counts, end, authorization = _admit_source_read(
        tmp_path,
        monkeypatch,
        "root",
        principal,
        documents,
        revision=REVISION_ID,
        scope_bytes=SCOPE_BYTES,
    )
    # The fresh match required the source-only operation set...
    assert counts["capture"] == 1
    assert counts["read_selection"] == 1
    assert counts["admit"] == 1
    assert counts["match"] == 1
    assert counts["match_operations"] == [OPERATIONS_SRC]
    # ...and the authorization binds the fresh matching principal and the
    # current selected publication under the same exact pre-established
    # end, with the bound document/revision/scope-digest triple.
    assert authorization.principal_id == PRINCIPAL_ID
    assert authorization.operations == OPERATIONS_SRC
    assert authorization.matched_operations == OPERATIONS_SRC
    assert type(authorization.grants) is provenance.Grants
    assert authorization.grants.corpora == CORPORA
    assert authorization.grants.versions == VERSIONS
    assert authorization.grants.labels == LABELS
    assert authorization.policy_id == _expected_policy_id(principal, documents)
    assert authorization.authorization_status == "SUPPLIED_POLICY_MATCH_ONLY"
    assert authorization.document_id == DOC_ID
    assert authorization.revision_id == REVISION_ID
    # The exact matching scope and rule admission: the digest is the
    # existing convention over the exact validated scope bytes, computed
    # independently here from the fixture scope mapping.
    assert authorization.scope_digest == SCOPE_DIGEST
    assert authorization.scope_bytes == SCOPE_BYTES
    assert authorization.restrictions is None
    assert authorization.selection.selection_bytes == _render_selection(
        1, len(payload), _digest(payload)
    )
    assert authorization._end == end
    assert authorization._owner_pid == os.getpid()
    assert authorization._invalid is False
    # The same actor is refused by the existing held-search entry: the
    # principal lacks the required "search" operation, with the fixed
    # typed refusal and no reader latch.
    held_counts = _counts()
    _install_counting(monkeypatch, reader, held_counts)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        ppr._request_current_view_fixed_end(reader, SUPPLIED, end=end)
    _fixed_refusal(excinfo)
    assert held_counts["capture"] == 1
    assert held_counts["read_selection"] == 0
    assert held_counts["admit"] == 1
    assert held_counts["match"] == 1
    assert held_counts["match_operations"] == [OPERATIONS_HELD]
    assert reader._latched is False
    assert reader._retained_slot is None


def _refuse_source_read(
    tmp_path,
    monkeypatch,
    name,
    principal,
    documents,
    *,
    revision,
    scope_bytes,
    restrictions=None,
):
    root, payload = _install_policy(tmp_path, name, [principal], documents)
    _publish_selection(root, 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    end = time.monotonic() + 20.0
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        psr._authorize_source_read_fixed_end(
            reader,
            SUPPLIED,
            end=end,
            document=DOC_ID,
            revision=revision,
            scope_bytes=scope_bytes,
            restrictions=restrictions,
        )
    _fixed_refusal(excinfo)
    # The genuine phases ran; the refusal is at the bound or the rule.
    assert counts["capture"] == 1
    assert counts["read_selection"] == 1
    assert counts["admit"] == 1
    assert counts["match"] == 1
    assert reader._latched is False
    assert reader._retained_slot is None


def test_source_read_refusal_scope_allowed_pair_absent(tmp_path, monkeypatch):
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    # The reader allowance holds, but the document rule admits a
    # different revision/scope pair: the exact expected pair is absent.
    _refuse_source_read(
        tmp_path,
        monkeypatch,
        "other-pair",
        principal,
        [(DOC_ID, [(NEW_REVISION_ID, NEW_SCOPE_DIGEST)])],
        revision=REVISION_ID,
        scope_bytes=SCOPE_BYTES,
    )
    # The document rule admits the exact revision with a different
    # scope digest: the exact pair is still absent.
    _refuse_source_read(
        tmp_path,
        monkeypatch,
        "other-digest",
        principal,
        [(DOC_ID, [(REVISION_ID, "e" * 64)])],
        revision=REVISION_ID,
        scope_bytes=SCOPE_BYTES,
    )
    # The document rule is entirely absent.
    _refuse_source_read(
        tmp_path,
        monkeypatch,
        "no-rule",
        principal,
        [],
        revision=REVISION_ID,
        scope_bytes=SCOPE_BYTES,
    )


def test_source_read_refusal_reader_denied_and_rule_denied(tmp_path, monkeypatch):
    # Reader-denied: the fresh match's grants do not cover the exact
    # scope (a different corpus) while the document rule admits the
    # exact pair.
    _refuse_source_read(
        tmp_path,
        monkeypatch,
        "reader-denied-corpus",
        (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, ("corpus-b",), VERSIONS, LABELS),
        [(DOC_ID, [(REVISION_ID, SCOPE_DIGEST)])],
        revision=REVISION_ID,
        scope_bytes=SCOPE_BYTES,
    )
    # Reader-denied: the grants carry no version, so the scope's version
    # is outside the allowance, while the rule admits the exact pair.
    _refuse_source_read(
        tmp_path,
        monkeypatch,
        "reader-denied-version",
        (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, (), LABELS),
        [(DOC_ID, [(REVISION_ID, SCOPE_DIGEST)])],
        revision=REVISION_ID,
        scope_bytes=SCOPE_BYTES,
    )
    # Rule-denied: the grants cover the exact scope, but the document
    # rule admits no pairs at all.
    _refuse_source_read(
        tmp_path,
        monkeypatch,
        "rule-denied",
        (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS),
        [(DOC_ID, [])],
        revision=REVISION_ID,
        scope_bytes=SCOPE_BYTES,
    )


def test_source_read_refusal_broad_grant_wrong_corpus(tmp_path, monkeypatch):
    _refuse_source_read(
        tmp_path,
        monkeypatch,
        "broad-grant-wrong-corpus",
        (PRINCIPAL_ID, VERIFIER, OPERATIONS_BROAD, ("corpus-b",), VERSIONS, LABELS),
        [(DOC_ID, [(REVISION_ID, SCOPE_DIGEST)])],
        revision=REVISION_ID,
        scope_bytes=SCOPE_BYTES,
    )


def test_source_read_admitted_newer_pair_old_pair_absent(tmp_path, monkeypatch):
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = [(DOC_ID, [(NEW_REVISION_ID, NEW_SCOPE_DIGEST)])]
    # The admitted newer pair leaves the expected old pair absent.
    _refuse_source_read(
        tmp_path,
        monkeypatch,
        "old-pair",
        principal,
        documents,
        revision=REVISION_ID,
        scope_bytes=SCOPE_BYTES,
    )
    # ...while the currently admitted newer pair is admitted with its
    # own bound revision and digest.
    (
        root,
        payload,
        reader,
        counts,
        end,
        authorization,
    ) = _admit_source_read(
        tmp_path,
        monkeypatch,
        "new-pair",
        principal,
        documents,
        revision=NEW_REVISION_ID,
        scope_bytes=NEW_SCOPE_BYTES,
    )
    assert counts["match_operations"] == [OPERATIONS_SRC]
    assert authorization.document_id == DOC_ID
    assert authorization.revision_id == NEW_REVISION_ID
    assert authorization.scope_digest == NEW_SCOPE_DIGEST
    assert authorization.scope_bytes == NEW_SCOPE_BYTES
    assert authorization.selection.selection_bytes == _render_selection(
        1, len(payload), _digest(payload)
    )
    assert authorization._end == end
    assert authorization._invalid is False


def test_source_read_refusal_when_match_lacks_source_grant(tmp_path, monkeypatch):
    principal = (PRINCIPAL_ID, VERIFIER, ("search",), CORPORA, VERSIONS, LABELS)
    root, payload = _install_policy(
        tmp_path, "no-source-grant", [principal], [(DOC_ID, [(REVISION_ID, SCOPE_DIGEST)])]
    )
    _publish_selection(root, 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        psr._authorize_source_read_fixed_end(
            reader,
            SUPPLIED,
            end=time.monotonic() + 20.0,
            document=DOC_ID,
            revision=REVISION_ID,
            scope_bytes=SCOPE_BYTES,
        )
    _fixed_refusal(excinfo)
    assert counts == {
        "capture": 1,
        "read_selection": 0,
        "admit": 1,
        "match": 1,
        "match_operations": [OPERATIONS_SRC],
    }


def test_source_read_recheck_changed_selection_and_elapsed_end(tmp_path, monkeypatch):
    _check_changed_selection_and_elapsed_end(tmp_path, monkeypatch, OPERATIONS_SRC)


def test_source_read_recheck_broad_grant_changed_selection_and_elapsed_end(tmp_path, monkeypatch):
    _check_changed_selection_and_elapsed_end(tmp_path, monkeypatch, OPERATIONS_BROAD)


def _check_changed_selection_and_elapsed_end(tmp_path, monkeypatch, operations):
    principal = (PRINCIPAL_ID, VERIFIER, operations, CORPORA, VERSIONS, LABELS)
    documents = [(DOC_ID, [(REVISION_ID, SCOPE_DIGEST)])]
    root, payload, reader, counts, end, authorization = _admit_source_read(
        tmp_path,
        monkeypatch,
        "root",
        principal,
        documents,
        revision=REVISION_ID,
        scope_bytes=SCOPE_BYTES,
    )
    assert counts["match_operations"] == [OPERATIONS_SRC]
    assert authorization.operations == OPERATIONS_SRC
    assert authorization.matched_operations == operations
    # A real stable reread under the original budget still passes.
    assert authorization.recheck(deadline_ms=30000) is True
    assert counts["read_selection"] == 2
    assert authorization._end == end
    # An actual selection mutation latches a truthful permanent refusal...
    _publish_selection(root, 2, payload)
    assert authorization.recheck(deadline_ms=30000) is False
    assert authorization._invalid is True
    assert counts["read_selection"] == 3
    # ...even after the actual record is restored, with no further read.
    _publish_selection(root, 1, payload)
    assert authorization.recheck(deadline_ms=30000) is False
    assert authorization._invalid is True
    assert counts["read_selection"] == 3
    # A separate fresh authorization proves the exhausted original end:
    # the deterministic cut makes the remaining budget negative, so the
    # recheck refuses before the read, without latching and without any
    # reader call.
    late = psr._authorize_source_read_fixed_end(
        reader,
        SUPPLIED,
        end=time.monotonic() + 20.0,
        document=DOC_ID,
        revision=REVISION_ID,
        scope_bytes=SCOPE_BYTES,
    )
    late_counts = _counts()
    _install_counting(monkeypatch, reader, late_counts)
    clock = _CutClock()
    with monkeypatch.context() as ctx:
        ctx.setattr(ppr, "time", clock)
        clock._past = True
        assert late.recheck(deadline_ms=30000) is False
    assert late._invalid is False
    assert late_counts["read_selection"] == 0
    # The exhausted end does not latch: a stable reread after the cut is
    # restored still passes under the same exact end.
    assert late.recheck(deadline_ms=30000) is True
    assert late._invalid is False
    assert late_counts["read_selection"] == 1
    # A malformed per-check deadline keeps the fixed typed boundary.
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        late.recheck(deadline_ms=0)
    _fixed_refusal(excinfo)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        late.recheck(deadline_ms=True)
    _fixed_refusal(excinfo)


def test_source_read_refusal_invalid_end_and_input_shapes(tmp_path, monkeypatch):
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = [(DOC_ID, [(REVISION_ID, SCOPE_DIGEST)])]
    root, payload = _install_policy(tmp_path, "root", [principal], documents)
    _publish_selection(root, 1, payload)
    now = time.monotonic()

    def _refuse(**overrides):
        reader = _reader(root)
        counts = _counts()
        _install_counting(monkeypatch, reader, counts)
        args = dict(
            end=now + 20.0,
            document=DOC_ID,
            revision=REVISION_ID,
            scope_bytes=SCOPE_BYTES,
            restrictions=None,
        )
        args.update(overrides)
        with pytest.raises(ppr.PolicyRequestError) as excinfo:
            psr._authorize_source_read_fixed_end(reader, SUPPLIED, **args)
        _fixed_refusal(excinfo)
        assert counts == _counts()
        assert reader._latched is False
        assert reader._retained_slot is None

    # Bad ends: exact type, finiteness, the remaining budget within the
    # existing whole-request ceiling, and the 1 ms floor at the first
    # reader call bound.
    _refuse(end=20)
    _refuse(end="20.0")
    _refuse(end=None)
    _refuse(end=True)
    _refuse(end=float("nan"))
    _refuse(end=float("inf"))
    _refuse(end=float("-inf"))
    _refuse(end=now - 1.0)
    _refuse(end=20.0)
    _refuse(end=now + 0.0005)
    _refuse(end=now + 30.5)
    # Bad document/revision/scope byte shapes refuse before any phase.
    _refuse(document=12)
    _refuse(document="")
    _refuse(document="d" * 257)
    _refuse(document=None)
    _refuse(revision="")
    _refuse(revision="x" * 72)
    _refuse(revision=None)
    _refuse(revision=1)
    # Bounded but noncanonical revision shapes refuse before any
    # capture.
    _refuse(revision="sha256:" + "0" * 63)
    _refuse(revision="sha256:" + "0" * 64 + "0")
    _refuse(revision="sha256:" + "g" * 64)
    _refuse(revision="SHA256:" + "0" * 64)
    # A caller-owned restrictions value of the wrong type refuses
    # before any phase.
    _refuse(restrictions=("corpus-a",))
    _refuse(restrictions=1)
    _refuse(scope_bytes=b"")
    _refuse(scope_bytes="{}")
    _refuse(scope_bytes=None)
    _refuse(scope_bytes=b"x" * (provenance.MAX_ADMISSION_BYTES + 1))
    # A non-exact reader type refuses before any phase.
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        psr._authorize_source_read_fixed_end(
            object(),
            SUPPLIED,
            end=now + 20.0,
            document=DOC_ID,
            revision=REVISION_ID,
            scope_bytes=SCOPE_BYTES,
        )
    _fixed_refusal(excinfo)

    def _builder_refuses(document, revision, scope_bytes):
        # The genuine phases run; the refusal is inside the bound: the
        # scope's own identities or content differ from the admitted
        # expectation.
        reader = _reader(root)
        counts = _counts()
        _install_counting(monkeypatch, reader, counts)
        with pytest.raises(ppr.PolicyRequestError) as excinfo:
            psr._authorize_source_read_fixed_end(
                reader,
                SUPPLIED,
                end=now + 20.0,
                document=document,
                revision=revision,
                scope_bytes=scope_bytes,
            )
        _fixed_refusal(excinfo)
        assert counts["capture"] == 1
        assert counts["read_selection"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert reader._latched is False
        assert reader._retained_slot is None

    # The caller's expected identities differ from the scope's own.
    _builder_refuses(DOC_ID, NEW_REVISION_ID, SCOPE_BYTES)
    _builder_refuses("doc-2", REVISION_ID, SCOPE_BYTES)
    # The scope bytes fail the existing provenance validation or the
    # strict decode.
    _builder_refuses(DOC_ID, REVISION_ID, b"{}")
    _builder_refuses(
        DOC_ID, REVISION_ID, b'{"schema_version": 1, "schema_version": 1}'
    )
    # An unquoted JSON constant in the strict decode.
    _builder_refuses(DOC_ID, REVISION_ID, SCOPE_BYTES.replace(b'"v1"', b"NaN"))

    def _shape_refuses(supplied_bytes):
        reader = _reader(root)
        counts = _counts()
        _install_counting(monkeypatch, reader, counts)
        with pytest.raises(ppr.PolicyRequestError) as excinfo:
            psr._authorize_source_read_fixed_end(
                reader,
                supplied_bytes,
                end=now + 20.0,
                document=DOC_ID,
                revision=REVISION_ID,
                scope_bytes=SCOPE_BYTES,
            )
        _fixed_refusal(excinfo)
        assert counts["capture"] == 1
        assert counts["read_selection"] == 0
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [OPERATIONS_SRC]
        assert reader._latched is False
        assert reader._retained_slot is None

    _shape_refuses(None)
    _shape_refuses(SUPPLIED.decode("ascii"))
    _shape_refuses(b"synthetic-supp-bytes-" + b"a" * 21)
    _shape_refuses(b"synthetic-supp-bytes-" + b"a" * 236)
    _shape_refuses(b"synthetic-supp-bytes-" + b"a" * 21 + b"!")


def test_source_read_restrictions_admitted_identity_and_narrow_refusal(tmp_path, monkeypatch):
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = [(DOC_ID, [(REVISION_ID, SCOPE_DIGEST)])]
    # A non-narrowing caller-owned restriction: the pair is still
    # admitted, and the admitted restrictions identity is retained on
    # the record for the dependent release owner.
    permissive = admit_record(
        "Restrictions",
        {"schema_version": 1, "corpora": CORPORA, "versions": VERSIONS},
    )
    (
        root,
        payload,
        reader,
        counts,
        end,
        authorization,
    ) = _admit_source_read(
        tmp_path,
        monkeypatch,
        "restrictions-permissive",
        principal,
        documents,
        revision=REVISION_ID,
        scope_bytes=SCOPE_BYTES,
        restrictions=permissive,
    )
    assert counts["match_operations"] == [OPERATIONS_SRC]
    assert authorization.document_id == DOC_ID
    assert authorization.revision_id == REVISION_ID
    assert authorization.scope_digest == SCOPE_DIGEST
    assert authorization.scope_bytes == SCOPE_BYTES
    assert type(authorization.restrictions) is provenance.Restrictions
    assert authorization.restrictions.corpora == CORPORA
    assert authorization.restrictions.versions == VERSIONS
    assert authorization._end == end
    assert authorization._invalid is False
    # The same grants and document rule permit the pair: a genuine
    # narrower restriction alone causes the typed refusal.
    narrow = admit_record(
        "Restrictions",
        {"schema_version": 1, "corpora": ("corpus-b",), "versions": None},
    )
    _refuse_source_read(
        tmp_path,
        monkeypatch,
        "restrictions-narrow",
        principal,
        documents,
        revision=REVISION_ID,
        scope_bytes=SCOPE_BYTES,
        restrictions=narrow,
    )
    # A caller-owned restrictions value of the wrong type refuses
    # before any phase.
    root_shape, payload_shape = _install_policy(
        tmp_path, "restrictions-shape", [principal], documents
    )
    _publish_selection(root_shape, 1, payload_shape)
    reader_shape = _reader(root_shape)
    shape_counts = _counts()
    _install_counting(monkeypatch, reader_shape, shape_counts)
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        psr._authorize_source_read_fixed_end(
            reader_shape,
            SUPPLIED,
            end=time.monotonic() + 20.0,
            document=DOC_ID,
            revision=REVISION_ID,
            scope_bytes=SCOPE_BYTES,
            restrictions=("corpus-a",),
        )
    _fixed_refusal(excinfo)
    assert shape_counts == _counts()
    assert reader_shape._latched is False
    assert reader_shape._retained_slot is None
