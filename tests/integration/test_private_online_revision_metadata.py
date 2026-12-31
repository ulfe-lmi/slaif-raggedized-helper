"""Private document-revision metadata composition witnesses (objective
014, PAR-014-SOURCE-REVISION-METADATA-A).

One owned synthetic journey: an actual approved original admitted
into the existing private ``OriginalStore`` over the real creation
path, the one private fixed-end preparation yielding the verified
original revision binding, and the one private bounded composition of
that binding and the reviewed fixed-end source-only authorization
under the trusted request owner's one original absolute end, the
bounded document complete before the single terminal observation and
released only after that observation and the final cutoff.  The
bounded controls - the unknown revision, the current denial, the
descriptor or Scope not bound to the expected revision before the
fresh authorization, the substituted descriptor after the genuine
admission, the non-authoritative media value outside the existing
admitted shape, the different admitted descriptor under the unchanged
nominal revision ID, the substituted descriptor after the genuine
terminal observation, the narrowed request scope, the withdrawal
during the prospective result, the setup and byte ceilings, the
definite observed end crossing and the primary interruption - keep
the existing fixed content-free results, and the current policy and
the store stay reusable after every refusal.  All synthetic and
offline: no live store, deployment, service or model work.
Baseline NOT_RUN. DHA NONE.
"""

import hashlib
import json
import os
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import citation_registry as cr
from slaif_raggedized_helper import private_citation_source as pcs
from slaif_raggedized_helper import private_online_revision_binding as prv
from slaif_raggedized_helper import private_online_revision_metadata as prvm
from slaif_raggedized_helper import private_online_source_route as ors
from slaif_raggedized_helper import private_policy_capture as capture
from slaif_raggedized_helper import private_policy_payload as payload_install
from slaif_raggedized_helper import private_policy_request as ppr
from slaif_raggedized_helper import private_source_read as psr
from slaif_raggedized_helper import provenance_records as provenance
from slaif_raggedized_helper import source_admission as sa
from slaif_raggedized_helper import supplied_policy as sp
from slaif_raggedized_helper import supplied_policy_wire as spw
from slaif_raggedized_helper.schema import fingerprint
from test_raw_snapshot_directory_composition import restore_owned_directories  # noqa: F401

_KIND = "slaif-current-policy-selection-v1"
_SELECTION = "current-policy.json"
_MAGIC = b"slaif-supplied-policy-view-v1\n"
SUPPLIED = b"synthetic-supp-bytes-" + b"a" * 22  # exactly 43
PRINCIPAL_ID = "src-1"
VERIFIER = hashlib.sha256(SUPPLIED).digest()
OPERATIONS_SRC = ("sources:read",)
CORPORA = ("corpus-a",)
VERSIONS = ("v1",)
LABELS = ("label-a", "label-b")
DOC_ID = "doc-1"
REQ_ID = "req-1"
NEW_REVISION_ID = "sha256:" + "1" * 64
DATA = "M\u00e9dved \u010d\u00edrka\nvrstica \u2013 revised original body v3".encode("utf-8")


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
    return provenance.admit_record(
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


def _make_binding(tmp_path):
    # The existing private store with one actual approved original
    # over the real creation path; the creation store is closed before
    # the private preparation opens it through the fixed existing-only
    # path, yielding the verified original revision binding.
    root = tmp_path / "input"
    root.mkdir()
    (root / "a").write_bytes(DATA)
    store = sa.OriginalStore(tmp_path / "store")
    revision = store.admit(root, _source(DATA))
    store.close()
    binding = prv._prepare_revision_binding_fixed_end(
        str(tmp_path / "store"),
        revision.revision_id,
        read_cap=len(DATA),
        end=time.monotonic() + 20.0,
    )
    return revision, binding


def _scope_digest(binding):
    # The existing policy digest convention over the exact validated
    # scope mapping of the binding's original provenance Scope.
    scope_value = binding.scope.model_dump(mode="json")
    return fingerprint({"kind": "embedding-source-scope-v1", "scope": scope_value})[7:]


def _documents(binding, pairs):
    return [(binding.scope.document_id, pairs)]


def _counts():
    return {"capture": 0, "read_selection": 0, "admit": 0, "match": 0, "match_operations": []}


def _seen():
    return {"scope_bytes": [], "rechecks": 0, "recheck_ends": [], "recheck_invalid": []}


def _install_counting(monkeypatch, reader, counts, seen):
    # Counting wrappers that delegate the real functions at the
    # intended boundaries; the real bound methods are always taken
    # from the class, so reinstalls never wrap a prior wrapper.  No
    # production hook is added.
    real_capture = capture.PolicyCaptureReader.capture.__get__(reader, type(reader))
    real_read_selection = capture.PolicyCaptureReader.read_selection.__get__(reader, type(reader))
    real_admit = spw.admit_policy_bytes
    real_match = sp.match_supplied
    real_admit_record = psr.admit_record
    real_recheck = psr.SourceReadAuthorization.recheck

    def counting_capture(*args, **kwargs):
        counts["capture"] += 1
        return real_capture(*args, **kwargs)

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

    def counting_admit_record(kind, value):
        if kind == "Scope":
            seen["scope_bytes"].append(value)
        return real_admit_record(kind, value)

    def counting_recheck(self, *, deadline_ms):
        seen["rechecks"] += 1
        seen["recheck_ends"].append(self._end)
        outcome = real_recheck(self, deadline_ms=deadline_ms)
        seen["recheck_invalid"].append(self._invalid)
        return outcome

    monkeypatch.setattr(reader, "capture", counting_capture)
    monkeypatch.setattr(reader, "read_selection", counting_read_selection)
    monkeypatch.setattr(ppr, "admit_policy_bytes", counting_admit)
    monkeypatch.setattr(ppr, "match_supplied", counting_match)
    monkeypatch.setattr(psr, "admit_record", counting_admit_record)
    monkeypatch.setattr(psr.SourceReadAuthorization, "recheck", counting_recheck)


def _fixture(tmp_path, monkeypatch, name, principal, documents):
    root, payload = _install_policy(tmp_path, name, [principal], documents)
    _publish_selection(root, 1, payload)
    reader = capture.PolicyCaptureReader(str(root))
    counts = _counts()
    seen = _seen()
    _install_counting(monkeypatch, reader, counts, seen)
    end = time.monotonic() + 20.0
    return root, payload, reader, counts, seen, end


def _compose(binding, reader, supplied_bytes, end, *, request_id=REQ_ID,
             byte_ceiling=4096, expected_revision=None, restrictions=None):
    if expected_revision is None:
        expected_revision = binding.revision.revision_id
    return prvm._compose_revision_metadata_fixed_end(
        binding,
        reader,
        supplied_bytes,
        request_id=request_id,
        byte_ceiling=byte_ceiling,
        end=end,
        expected_revision=expected_revision,
        restrictions=restrictions,
    )


def _is_source_unavailable(result, request_id=REQ_ID):
    # The existing non-disclosing source-unavailable result: the
    # exact admitted request identity, the fixed status and no
    # payload, with the redacted fixed outward surface.
    assert type(result) is ors.OnlineSourceRouteResult
    assert result.request_id == request_id
    assert result.status == ors.STATUS_SOURCE_UNAVAILABLE
    assert result.payload == b""
    assert SUPPLIED not in result.payload
    assert DATA not in result.payload
    assert repr(result) == "OnlineSourceRouteResult(<redacted>)"
    return result


class _CutClock:
    """Deterministic test-only monotonic: real until the cut flips,
    then a fixed offset far past the original request end."""

    def __init__(self, offset=3600.0):
        self._offset = offset
        self._past = False

    def flip(self):
        self._past = True

    def monotonic(self):
        if self._past:
            return time.monotonic() + self._offset
        return time.monotonic()

    def __getattr__(self, name):
        return getattr(time, name)


def test_revision_metadata_ordinary_synthetic_result(tmp_path, monkeypatch):
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "root", principal, documents
    )
    result = _compose(binding, reader, SUPPLIED, end)
    # The one genuine fresh source-read admission cycle and the
    # single terminal observation of that original authorization.
    assert counts == {
        "capture": 1,
        "read_selection": 2,
        "admit": 1,
        "match": 1,
        "match_operations": [OPERATIONS_SRC],
    }
    assert reader._latched is False
    assert reader._retained_slot is None
    # The binding's original provenance Scope through the existing
    # canonical scope serialization, through the actual admission.
    assert seen["scope_bytes"] == [pcs._scope_bytes(binding.scope)]
    # The single terminal observation under the same exact original
    # end, without latching.
    assert seen["rechecks"] == 1
    assert seen["recheck_ends"] == [end]
    assert seen["recheck_invalid"] == [False]
    # The result: the exact admitted identity, the fixed safe status
    # and the staged bounded document of the actual approved original
    # and the actual policy publication.
    assert type(result) is ors.OnlineSourceRouteResult
    assert result.request_id == REQ_ID
    assert result.status == ors.STATUS_SUCCESS
    expected_document = {
        "request_id": REQ_ID,
        "document_id": binding.scope.document_id,
        "revision_id": revision.revision_id,
        "media_type": binding.revision.source.media_type,
    }
    assert result.payload == json.dumps(
        expected_document, sort_keys=True, ensure_ascii=False,
        separators=(",", ":"), allow_nan=False,
    ).encode("utf-8")
    # The current policy stays reusable: a fresh composition under a
    # fresh trusted end admits again, with the single terminal
    # observation under the new original end.
    again_end = time.monotonic() + 20.0
    again = _compose(binding, reader, SUPPLIED, again_end)
    assert again.status == ors.STATUS_SUCCESS
    assert again.request_id == REQ_ID
    assert counts["capture"] == 2
    assert counts["read_selection"] == 4
    assert seen["rechecks"] == 2
    assert seen["recheck_ends"] == [end, again_end]
    assert seen["recheck_invalid"] == [False, False]


def test_revision_metadata_bounded_payload_allowlist(tmp_path, monkeypatch):
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "allowlist", principal, documents
    )
    result = _compose(binding, reader, SUPPLIED, end)
    assert result.status == ors.STATUS_SUCCESS
    # The staged result is a complete strict UTF-8 JSON document with
    # the exact field allowlist.
    data = json.loads(result.payload.decode("utf-8"))
    assert set(data) == {"request_id", "document_id", "revision_id", "media_type"}
    assert data["request_id"] == REQ_ID
    assert data["document_id"] == binding.scope.document_id
    assert data["revision_id"] == revision.revision_id
    assert data["media_type"] == binding.revision.source.media_type
    # No original body, no raw store metadata and no policy values in
    # the outward result.
    policy_id = _expected_policy_id(principal, documents)
    for marker in (
        DATA,
        revision.source.sha256.encode("ascii"),
        PRINCIPAL_ID.encode("ascii"),
        policy_id.encode("utf-8"),
        _scope_digest(binding).encode("ascii"),
        hashlib.sha256(SUPPLIED).hexdigest().encode("ascii"),
        CORPORA[0].encode("ascii"),
        LABELS[0].encode("ascii"),
        b"processing_approved",
        b"redistribution_rights",
        b"logical_id",
        b"relative_path",
    ):
        assert marker not in result.payload


def test_revision_metadata_unknown_revision_source_unavailable(tmp_path, monkeypatch):
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "unknown", principal, documents
    )
    # A canonical expected immutable revision other than the
    # binding's verified revision: the exact original descriptor and
    # Scope are bound to the expected revision before the fresh
    # authorization, so the mismatch is one fixed ordinary refusal
    # before any reader work, and the single terminal observation is
    # never reached.
    _is_source_unavailable(
        _compose(binding, reader, SUPPLIED, end, expected_revision=NEW_REVISION_ID)
    )
    assert counts == {
        "capture": 0,
        "read_selection": 0,
        "admit": 0,
        "match": 0,
        "match_operations": [],
    }
    assert seen["scope_bytes"] == []
    assert seen["rechecks"] == 0
    assert reader._latched is False
    assert reader._retained_slot is None


def test_revision_metadata_scope_not_bound_to_expected_revision(
    tmp_path, monkeypatch
):
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "unbound-scope", principal, documents
    )
    # The exact original Scope carrying a revision other than the
    # expected one: the Scope is bound to the expected revision
    # before the fresh authorization, so the mismatch is one fixed
    # ordinary refusal before any reader work, and the single
    # terminal observation is never reached.
    foreign_scope = binding.scope.model_copy(update={"revision_id": NEW_REVISION_ID})
    object.__setattr__(binding, "scope", foreign_scope)
    _is_source_unavailable(_compose(binding, reader, SUPPLIED, end))
    assert counts == {
        "capture": 0,
        "read_selection": 0,
        "admit": 0,
        "match": 0,
        "match_operations": [],
    }
    assert seen["scope_bytes"] == []
    assert seen["rechecks"] == 0
    assert reader._latched is False
    assert reader._retained_slot is None


def test_revision_metadata_substituted_descriptor_after_admission(tmp_path, monkeypatch):
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "substituted", principal, documents
    )
    # A substituted original descriptor after the genuine source
    # admission: the same confirmed binding is kept through the stage
    # and the terminal release, so the substitution riding the
    # genuine admission is one fixed ordinary refusal, and the
    # single terminal observation is never reached.
    exactly_bound_authorization = psr._authorize_source_read_fixed_end
    observations = []

    def substitute_after_admission(*args, **kwargs):
        authorization = exactly_bound_authorization(*args, **kwargs)
        observations.append(authorization)
        foreign = binding.revision.model_copy(update={
            "revision_id": NEW_REVISION_ID,
            "source": binding.revision.source.model_copy(
                update={"media_type": "application/pdf"}
            ),
        })
        object.__setattr__(binding, "revision", foreign)
        return authorization

    monkeypatch.setattr(
        psr, "_authorize_source_read_fixed_end", substitute_after_admission
    )
    _is_source_unavailable(_compose(binding, reader, SUPPLIED, end))
    assert len(observations) == 1
    assert counts == {
        "capture": 1,
        "read_selection": 1,
        "admit": 1,
        "match": 1,
        "match_operations": [OPERATIONS_SRC],
    }
    assert seen["scope_bytes"] == [pcs._scope_bytes(binding.scope)]
    assert seen["rechecks"] == 0
    assert reader._latched is False
    assert reader._retained_slot is None


def test_revision_metadata_only_admitted_media_type(tmp_path, monkeypatch):
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "admitted-media", principal, documents
    )
    # A non-authoritative media value outside the existing admitted
    # shape: the descriptor is revalidated field by field through the
    # existing admitted shape before the fresh authorization, so the
    # value never reaches the stage, with no reader work and the
    # single terminal observation never reached.
    foreign_source = binding.revision.source.model_copy(
        update={"media_type": "synthetic-unadmitted"}
    )
    object.__setattr__(
        binding,
        "revision",
        binding.revision.model_copy(update={"source": foreign_source}),
    )
    _is_source_unavailable(_compose(binding, reader, SUPPLIED, end))
    assert counts == {
        "capture": 0,
        "read_selection": 0,
        "admit": 0,
        "match": 0,
        "match_operations": [],
    }
    assert seen["scope_bytes"] == []
    assert seen["rechecks"] == 0
    assert reader._latched is False
    assert reader._retained_slot is None


def test_revision_metadata_no_reused_revision_id_with_different_descriptor(
    tmp_path, monkeypatch
):
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "reused-id", principal, documents
    )
    # A different but admitted media value under the unchanged
    # nominal revision ID: the existing provenance catalog verifies
    # the canonical descriptor, whose revision ID is the fingerprint
    # of the exact descriptor, so the mismatch is one fixed ordinary
    # refusal before the fresh authorization, with no reader work and
    # the single terminal observation never reached.
    alternate = binding.revision.source.model_copy(
        update={"media_type": "application/pdf"}
    )
    object.__setattr__(
        binding,
        "revision",
        binding.revision.model_copy(update={"source": alternate}),
    )
    _is_source_unavailable(_compose(binding, reader, SUPPLIED, end))
    assert counts == {
        "capture": 0,
        "read_selection": 0,
        "admit": 0,
        "match": 0,
        "match_operations": [],
    }
    assert seen["scope_bytes"] == []
    assert seen["rechecks"] == 0
    assert reader._latched is False
    assert reader._retained_slot is None


def test_revision_metadata_binding_rechecked_before_final_release(tmp_path, monkeypatch):
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "terminal-substitution", principal, documents
    )
    # A substituted descriptor installed after the genuine terminal
    # observation: the captured binding is kept across the
    # observation and rechecked by identity before the final clock
    # and release, so the already staged result is never released,
    # with the single terminal observation already spent.
    real_recheck = psr.SourceReadAuthorization.recheck
    observed = []

    def observe_and_substitute(self, *, deadline_ms):
        current = real_recheck(self, deadline_ms=deadline_ms)
        assert current is True
        observed.append(current)
        replacement = binding.revision.model_copy()
        assert replacement is not binding.revision
        object.__setattr__(binding, "revision", replacement)
        return current

    monkeypatch.setattr(psr.SourceReadAuthorization, "recheck", observe_and_substitute)
    _is_source_unavailable(_compose(binding, reader, SUPPLIED, end))
    assert observed == [True]
    assert counts == {
        "capture": 1,
        "read_selection": 2,
        "admit": 1,
        "match": 1,
        "match_operations": [OPERATIONS_SRC],
    }
    assert seen["scope_bytes"] == [pcs._scope_bytes(binding.scope)]
    assert seen["rechecks"] == 1
    assert seen["recheck_ends"] == [end]
    assert seen["recheck_invalid"] == [False]
    assert reader._latched is False
    assert reader._retained_slot is None


def test_revision_metadata_current_denial_source_unavailable(tmp_path, monkeypatch):
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    scope_digest = _scope_digest(binding)

    def _denial(name, p, documents):
        root, payload, reader, counts, seen, end = _fixture(
            tmp_path, monkeypatch, name, p, documents
        )
        _is_source_unavailable(_compose(binding, reader, SUPPLIED, end))
        # The genuine phases ran; the denial is at the bound or the
        # rule, and the single terminal observation is never reached.
        assert counts["capture"] == 1
        assert counts["read_selection"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert seen["rechecks"] == 0
        assert reader._latched is False
        assert reader._retained_slot is None

    # The reader allowance holds, but the document rule admits a
    # different revision/scope pair: the exact expected pair is
    # absent.
    _denial(
        "other-pair",
        principal,
        _documents(binding, [(NEW_REVISION_ID, "e" * 64)]),
    )
    # The document rule admits the exact revision with a different
    # scope digest: the exact pair is still absent.
    _denial(
        "other-digest",
        principal,
        _documents(binding, [(revision.revision_id, "e" * 64)]),
    )
    # The document rule is entirely absent.
    _denial("no-rule", principal, _documents(binding, []))
    # Reader-denied: the fresh match's grants do not cover the exact
    # scope (a different corpus) while the document rule admits the
    # exact pair.
    _denial(
        "reader-denied",
        (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, ("corpus-b",), VERSIONS, LABELS),
        _documents(binding, [(revision.revision_id, scope_digest)]),
    )


def test_revision_metadata_narrowed_scope_and_admitted_restrictions(tmp_path, monkeypatch):
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    # The same grants and document rule permit the pair: a genuine
    # narrower restriction alone shows the existing non-disclosing
    # source-unavailable result.
    narrow = provenance.admit_record(
        "Restrictions",
        {"schema_version": 1, "corpora": ("corpus-b",), "versions": None},
    )
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "narrow", principal, documents
    )
    _is_source_unavailable(_compose(binding, reader, SUPPLIED, end, restrictions=narrow))
    assert counts["capture"] == 1
    assert counts["read_selection"] == 1
    assert seen["rechecks"] == 0
    assert reader._latched is False
    # A non-narrowing caller-owned restriction: the pair is still
    # admitted through the actual admission and the single terminal
    # observation.
    permissive = provenance.admit_record(
        "Restrictions",
        {"schema_version": 1, "corpora": CORPORA, "versions": VERSIONS},
    )
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "permissive", principal, documents
    )
    result = _compose(binding, reader, SUPPLIED, end, restrictions=permissive)
    assert result.status == ors.STATUS_SUCCESS
    assert result.request_id == REQ_ID
    assert counts["capture"] == 1
    assert counts["read_selection"] == 2
    assert seen["rechecks"] == 1
    assert seen["recheck_ends"] == [end]
    assert reader._latched is False


def test_revision_metadata_withdrawal_during_prospective_result(tmp_path, monkeypatch):
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "withdrawn", principal, documents
    )
    # The current publication is withdrawn after the genuine fresh
    # reread completed, during the prospective result, before the
    # single terminal observation.
    real_read_selection = capture.PolicyCaptureReader.read_selection.__get__(
        reader, type(reader)
    )

    def withdraw_read_selection(*args, **kwargs):
        counts["read_selection"] += 1
        outcome = real_read_selection(*args, **kwargs)
        if counts["read_selection"] == 1:
            _publish_selection(root, 2, payload)
        return outcome

    monkeypatch.setattr(reader, "read_selection", withdraw_read_selection)
    _is_source_unavailable(_compose(binding, reader, SUPPLIED, end))
    # The genuine phases and the single terminal observation ran; the
    # observed withdrawal refused it and latched the authorization.
    assert counts["capture"] == 1
    assert counts["read_selection"] == 2
    assert seen["rechecks"] == 1
    assert seen["recheck_ends"] == [end]
    assert seen["recheck_invalid"] == [True]
    # The shared reader itself is never latched by the authorization.
    assert reader._latched is False
    assert reader._retained_slot is None


def test_revision_metadata_setup_and_no_input_forms(tmp_path, monkeypatch):
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "setup", principal, documents
    )
    now = time.monotonic()

    def _setup(**overrides):
        args = dict(
            binding=binding,
            reader=reader,
            supplied_bytes=SUPPLIED,
            request_id=REQ_ID,
            byte_ceiling=4096,
            end=now + 20.0,
            expected_revision=revision.revision_id,
            restrictions=None,
        )
        args.update(overrides)
        before = dict(counts)
        result = prvm._compose_revision_metadata_fixed_end(**args)
        # The fixed setup result: the content-free failure, no
        # partial payload, and no reader work at all.
        assert result.status == ors.STATUS_ROUTE_FAILED
        assert result.payload == b""
        assert counts == before
        assert seen["scope_bytes"] == []
        assert seen["rechecks"] == 0
        assert reader._latched is False
        assert reader._retained_slot is None
        return result

    # The bounded strict UTF-8 server request identity: a malformed
    # identity is the content-free failure carrying the fixed empty
    # value.
    for bad in ("", "r" * (cr.MAX_REQUEST_ID + 1), 12, None, b"req-1"):
        assert _setup(request_id=bad).request_id == ""
    # Every later refusal keeps the exact admitted request identity,
    # bound before any later refusal.
    # The verified original revision binding: the exact type.
    for bad in (object(), None, binding.revision, binding.scope):
        assert _setup(binding=bad).request_id == REQ_ID
    # The trusted reader: the exact admitted type.
    for bad in (object(), None):
        assert _setup(reader=bad).request_id == REQ_ID
    # The trusted positive byte ceiling: the exact positive int.
    for bad in (0, -1, 2.0, True, "4096", None):
        assert _setup(byte_ceiling=bad).request_id == REQ_ID
    # The expected immutable revision: the canonical sha256 shape.
    for bad in (
        "",
        "sha256:" + "0" * 63,
        "sha256:" + "0" * 65,
        "sha256:" + "g" * 64,
        "SHA256:" + "0" * 64,
        "sha256:" + "0" * 64 + "0",
        None,
        1,
    ):
        assert _setup(expected_revision=bad).request_id == REQ_ID
    # The end: the exact finite float, and a positive remainder within
    # the existing whole-request ceiling.
    for bad in (
        20,
        "20.0",
        None,
        True,
        float("nan"),
        float("inf"),
        float("-inf"),
        now + 30.5,
    ):
        assert _setup(end=bad).request_id == REQ_ID
    # The caller-owned restrictions: the exact type.
    for bad in (("corpus-a",), 1, "v1"):
        assert _setup(restrictions=bad).request_id == REQ_ID

    # The supplied bytes are no setup input: the absent or
    # out-of-bounds forms reach the genuine matcher, which keeps the
    # existing non-disclosing source-unavailable result with no
    # payload, and the single terminal observation is never reached.

    def _no_input(supplied_bytes):
        before = dict(counts)
        result = prvm._compose_revision_metadata_fixed_end(
            binding=binding,
            reader=reader,
            supplied_bytes=supplied_bytes,
            request_id=REQ_ID,
            byte_ceiling=4096,
            end=now + 20.0,
            expected_revision=revision.revision_id,
            restrictions=None,
        )
        assert result.status == ors.STATUS_SOURCE_UNAVAILABLE
        assert result.request_id == REQ_ID
        assert result.payload == b""
        assert counts["capture"] == before["capture"] + 1
        assert counts["read_selection"] == before["read_selection"]
        assert counts["admit"] == before["admit"] + 1
        assert counts["match"] == before["match"] + 1
        assert seen["rechecks"] == 0
        assert reader._latched is False
        assert reader._retained_slot is None

    for bad in (
        None,
        SUPPLIED.decode("ascii"),
        b"",
        b"synthetic-supp-bytes-" + b"a" * 21,
        b"synthetic-supp-bytes-" + b"a" * 236,
        b"synthetic-supp-bytes-" + b"a" * 21 + b"!",
    ):
        _no_input(bad)


def test_revision_metadata_staged_document_byte_ceiling(tmp_path, monkeypatch):
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "ceiling", principal, documents
    )
    # The complete staged document over the configured byte ceiling:
    # the fixed setup result, no partial payload, the genuine phases
    # ran, and the single terminal observation is never reached.
    result = _compose(binding, reader, SUPPLIED, end, byte_ceiling=1)
    assert result.request_id == REQ_ID
    assert result.status == ors.STATUS_ROUTE_FAILED
    assert result.payload == b""
    assert counts["capture"] == 1
    assert counts["read_selection"] == 1
    assert counts["admit"] == 1
    assert counts["match"] == 1
    assert seen["rechecks"] == 0
    assert reader._latched is False
    assert reader._retained_slot is None
    # A ceiling exactly at the complete staged document length admits:
    # the bounded document is the exact strict UTF-8 JSON result.
    staged = _compose(binding, reader, SUPPLIED, end, byte_ceiling=1024).payload
    result = _compose(binding, reader, SUPPLIED, end, byte_ceiling=len(staged))
    assert result.status == ors.STATUS_SUCCESS
    assert result.payload == staged
    assert seen["rechecks"] == 2
    assert reader._latched is False


def test_revision_metadata_terminal_exact_end_shape(tmp_path, monkeypatch):
    real_recheck = psr.SourceReadAuthorization.recheck
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    root, payload, reader, counts, seen, _ = _fixture(
        tmp_path, monkeypatch, "end-shape", principal, documents
    )
    # The integer-valued original end: a numerically equal but
    # differently shaped stored end after the one genuine terminal
    # observation is refused, and the already staged result is never
    # released.
    end = float(int(time.monotonic())) + 20.0
    assert int(end) == end

    def observed(authorization, *, deadline_ms):
        valid = real_recheck(authorization, deadline_ms=deadline_ms)
        assert valid is True
        object.__setattr__(authorization, "_end", int(authorization._end))
        return valid

    monkeypatch.setattr(psr.SourceReadAuthorization, "recheck", observed)
    _is_source_unavailable(_compose(binding, reader, SUPPLIED, end))
    # The single terminal observation ran; the drifted stored end
    # shape refused the release.
    assert counts["capture"] == 1
    assert counts["read_selection"] == 2
    assert counts["admit"] == 1
    assert counts["match"] == 1
    assert seen["scope_bytes"] == [pcs._scope_bytes(binding.scope)]
    assert reader._latched is False
    assert reader._retained_slot is None


def test_revision_metadata_release_cut_after_complete_result(tmp_path, monkeypatch):
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "release-cut", principal, documents
    )
    # The complete prospective result is staged before the terminal
    # release: once the success result is constructed, the release
    # clock observes the crossed end and withholds the already staged
    # result.
    original_result = ors.OnlineSourceRouteResult
    constructed = []

    def result(*args, **kwargs):
        value = original_result(*args, **kwargs)
        if value.status == ors.STATUS_SUCCESS:
            constructed.append(True)
        return value

    def clock():
        return end if constructed else time.monotonic()

    monkeypatch.setattr(ors, "OnlineSourceRouteResult", result)
    monkeypatch.setattr(prvm, "time", SimpleNamespace(monotonic=clock))
    value = _compose(binding, reader, SUPPLIED, end)
    assert constructed == [True]
    assert (value.request_id, value.status, value.payload) == (
        REQ_ID,
        ors.STATUS_DEADLINE_EXPIRED,
        b"",
    )
    assert reader._latched is False


def test_revision_metadata_definite_end_crossing_deadline(tmp_path, monkeypatch):
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "deadline", principal, documents
    )
    before = dict(counts)
    # A definite observed crossing of the one original end before any
    # work: the established fixed result, the exact admitted request
    # identity and no payload.
    result = _compose(binding, reader, SUPPLIED, time.monotonic() - 1.0)
    assert type(result) is ors.OnlineSourceRouteResult
    assert result.request_id == REQ_ID
    assert result.status == ors.STATUS_DEADLINE_EXPIRED
    assert result.payload == b""
    # The definite observed crossing is the controller's own evidence
    # before any work: no reader work at all.
    assert counts == before
    assert seen["scope_bytes"] == []
    assert seen["rechecks"] == 0
    assert reader._latched is False
    assert reader._retained_slot is None


def test_revision_metadata_terminal_cutoff_deadline(tmp_path, monkeypatch):
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "terminal", principal, documents
    )
    real_read_selection = capture.PolicyCaptureReader.read_selection.__get__(
        reader, type(reader)
    )
    # A definite observed crossing at the terminal cut, after the
    # genuine admission and the complete bounded document, before the
    # single terminal observation.
    cut = _CutClock()
    monkeypatch.setattr(prvm, "time", cut)

    def cut_at_terminal(*args, **kwargs):
        counts["read_selection"] += 1
        outcome = real_read_selection(*args, **kwargs)
        if counts["read_selection"] == 1:
            cut.flip()
        return outcome

    monkeypatch.setattr(reader, "read_selection", cut_at_terminal)
    result = _compose(binding, reader, SUPPLIED, end)
    assert result.status == ors.STATUS_DEADLINE_EXPIRED
    assert result.request_id == REQ_ID
    assert result.payload == b""
    assert counts["capture"] == 1
    assert counts["read_selection"] == 1
    assert seen["rechecks"] == 0
    assert reader._latched is False
    # A definite observed crossing at the final monotonic cut
    # immediately before release, after the single terminal
    # observation passed: the already staged result is never released.
    cut = _CutClock()
    monkeypatch.setattr(prvm, "time", cut)
    real_recheck = psr.SourceReadAuthorization.recheck
    release_rechecks = {"n": 0}

    def cut_before_release(self, *, deadline_ms):
        release_rechecks["n"] += 1
        outcome = real_recheck(self, deadline_ms=deadline_ms)
        if outcome:
            cut.flip()
        return outcome

    monkeypatch.setattr(psr.SourceReadAuthorization, "recheck", cut_before_release)
    result = _compose(binding, reader, SUPPLIED, end)
    assert result.status == ors.STATUS_DEADLINE_EXPIRED
    assert result.request_id == REQ_ID
    assert result.payload == b""
    assert release_rechecks["n"] == 1
    assert counts["capture"] == 2
    assert counts["read_selection"] == 3
    assert reader._latched is False


def test_revision_metadata_interruption_identity(tmp_path, monkeypatch):
    revision, binding = _make_binding(tmp_path)
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, VERSIONS, LABELS)
    documents = _documents(binding, [(revision.revision_id, _scope_digest(binding))])
    root, payload, reader, counts, seen, end = _fixture(
        tmp_path, monkeypatch, "interrupt", principal, documents
    )
    # The primary interruption at the genuine capture propagates by
    # identity through the entry's own frames; no fixed outward result
    # is released over it.
    interrupt = KeyboardInterrupt()

    def interrupt_capture(*args, **kwargs):
        counts["capture"] += 1
        raise interrupt

    monkeypatch.setattr(reader, "capture", interrupt_capture)
    with pytest.raises(KeyboardInterrupt) as excinfo:
        _compose(binding, reader, SUPPLIED, end)
    assert excinfo.value is interrupt
    assert counts["capture"] == 1
    assert counts["read_selection"] == 0
    assert reader._latched is False
    # The primary interruption inside the single terminal observation
    # keeps its identity through the ordinary boundary.
    interrupt = KeyboardInterrupt()
    _install_counting(monkeypatch, reader, counts, seen)
    real_read_selection = capture.PolicyCaptureReader.read_selection.__get__(
        reader, type(reader)
    )

    def interrupt_at_terminal(*args, **kwargs):
        counts["read_selection"] += 1
        if counts["read_selection"] == 2:
            raise interrupt
        return real_read_selection(*args, **kwargs)

    monkeypatch.setattr(reader, "read_selection", interrupt_at_terminal)
    with pytest.raises(KeyboardInterrupt) as excinfo:
        _compose(binding, reader, SUPPLIED, end)
    assert excinfo.value is interrupt
    assert counts["read_selection"] == 2
    assert reader._latched is False
    # The current policy stays reusable after the interruptions: a
    # fresh composition under the same end admits again.
    seen2 = _seen()
    _install_counting(monkeypatch, reader, counts, seen2)
    result = _compose(binding, reader, SUPPLIED, end)
    assert result.status == ors.STATUS_SUCCESS
    assert result.request_id == REQ_ID
    assert counts["capture"] == 3
    assert counts["read_selection"] == 4
    assert seen2["rechecks"] == 1
    assert seen2["recheck_ends"] == [end]
