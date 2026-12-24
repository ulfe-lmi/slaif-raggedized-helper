"""Fixed-end private request composition witnesses (objective 009, PAR-009).

Hosted-only synthetic nodes: only configured hosted runners execute
this module; the local proof is collection only.  Every byte is
generated here in a private temporary directory and installed through
the real current-policy writer, and the trusted-writer selection
publication and the test-side wire emitter are the exact re-derived
fixture grammar of the existing 009-z current-view lane (``tests/
unit/test_private_policy_request.py``); the typed token is the
existing exact synthetic supplied_bytes.  The real ``PolicyCaptureReader``,
the real pure decoder and the real matcher compose under the fixed
private end entry, and a deterministic test-only clock cut after a
real reader result proves the parent original cutoff with clean owned
teardown.  No canonical, live, supplied_bytes or service resource is
touched; no production hook is added.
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
from slaif_raggedized_helper import provenance_records as provenance
from slaif_raggedized_helper import supplied_policy as sp
from slaif_raggedized_helper import supplied_policy_wire as spw
from slaif_raggedized_helper.provenance_records import admit_record
from test_raw_snapshot_directory_composition import restore_owned_directories  # noqa: F401

_KIND = "slaif-current-policy-selection-v1"
_SELECTION = "current-policy.json"
_MAGIC = b"slaif-supplied-policy-view-v1\n"
SUPPLIED = b"synthetic-supp-bytes-" + b"a" * 22  # exactly 43
SUPPLIED_OTHER = b"synthetic-supp-bytes-" + b"b" * 22  # exactly 43
PRINCIPAL_ID = "alpha-1"
VERIFIER = hashlib.sha256(SUPPLIED).digest()
OPERATIONS = ("search", "sources:read")
CORPORA = ("corpus-a",)
VERSIONS = ()
LABELS = ("label-a",)
DOC_ID = "doc-1"
REVISION_ID = "sha256:" + "0" * 64
SCOPE_DIGEST = "f" * 64
PRINCIPAL = (PRINCIPAL_ID, VERIFIER, OPERATIONS, CORPORA, VERSIONS, LABELS)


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


def _payload(documents=None):
    if documents is None:
        documents = [(DOC_ID, [(REVISION_ID, SCOPE_DIGEST)])]
    return encode_policy([PRINCIPAL], documents)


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


def _install_policy(base, name, documents=None):
    # The real current-policy writer installs the exact admitted wire
    # bytes at their immutable digest name; selection remains a
    # separate trusted-writer publication.
    root = base / name
    root.mkdir(mode=0o700)
    os.chmod(str(root), 0o700)
    payload = _payload(documents)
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


def _grants():
    return admit_record(
        "Grants",
        {"schema_version": 1, "corpora": CORPORA, "versions": VERSIONS, "labels": LABELS},
    )


def _expected_policy():
    principal = sp.PrincipalSpec(PRINCIPAL_ID, VERIFIER, OPERATIONS, _grants())
    document = sp.DocumentRule(DOC_ID, ((REVISION_ID, SCOPE_DIGEST),))
    return sp.admit_policy((principal,), (document,))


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


def test_fixed_end_admission_stable_original_end_permanent_refusal(tmp_path, monkeypatch):
    root, payload = _install_policy(tmp_path, "root")
    _publish_selection(root, 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    end = time.monotonic() + 20.0
    admission = ppr._request_current_view_fixed_end(reader, SUPPLIED, end=end)
    expected_policy = _expected_policy()
    assert counts["capture"] == 1
    assert counts["read_selection"] == 1
    assert counts["admit"] == 1
    assert counts["match"] == 1
    assert counts["match_operations"] == [OPERATIONS]
    assert admission.principal_id == PRINCIPAL_ID
    assert admission.operations == OPERATIONS
    assert type(admission.grants) is provenance.Grants
    assert admission.grants.corpora == CORPORA
    assert admission.grants.labels == LABELS
    assert admission.policy_id == expected_policy.policy_id
    assert admission.authorization_status == "SUPPLIED_POLICY_MATCH_ONLY"
    # The same exact pre-established end is stored, with no relative reset.
    assert admission._end == end
    assert admission._owner_pid == os.getpid()
    assert admission.selection.selection_bytes == _render_selection(
        1, len(payload), _digest(payload)
    )
    # A real stable reread under the original budget still passes.
    assert admission.recheck(deadline_ms=30000) is True
    assert counts["read_selection"] == 2
    assert admission._end == end
    # An actual selection mutation latches a truthful permanent refusal...
    _publish_selection(root, 2, payload)
    assert admission.recheck(deadline_ms=30000) is False
    assert admission._invalid is True
    assert counts["read_selection"] == 3
    # ...even after the actual record is restored, with no further read.
    _publish_selection(root, 1, payload)
    assert admission.recheck(deadline_ms=30000) is False
    assert admission._invalid is True
    assert counts["read_selection"] == 3
    # A deterministic test-only cut after a real capture return proves the
    # parent original cutoff with clean owned teardown.
    late_reader = _reader(root)
    late_counts = _counts()
    clock = _CutClock()

    def cut_after_capture(_captured):
        clock._past = True

    _install_counting(monkeypatch, late_reader, late_counts, after_capture=cut_after_capture)
    late_end = time.monotonic() + 2.0
    with monkeypatch.context() as ctx:
        ctx.setattr(ppr, "time", clock)
        with pytest.raises(ppr.PolicyRequestError) as excinfo:
            ppr._request_current_view_fixed_end(late_reader, SUPPLIED, end=late_end)
    error = excinfo.value
    assert error.args == ("private policy request refused",)
    assert error.__cause__ is None and error.__context__ is None
    assert late_counts["capture"] == 1
    assert late_counts["read_selection"] == 0
    assert late_counts["admit"] == 0
    assert late_counts["match"] == 0
    assert late_reader._latched is False
    assert late_reader._retained_slot is None


def test_fixed_end_refusal_invalid_ends_and_credential_shapes(tmp_path, monkeypatch):
    root, payload = _install_policy(tmp_path, "root")
    _publish_selection(root, 1, payload)
    now = time.monotonic()

    def _end_refuses(value):
        reader = _reader(root)
        counts = _counts()
        _install_counting(monkeypatch, reader, counts)
        with pytest.raises(ppr.PolicyRequestError) as excinfo:
            ppr._request_current_view_fixed_end(reader, SUPPLIED, end=value)
        error = excinfo.value
        assert error.args == ("private policy request refused",)
        assert error.__cause__ is None and error.__context__ is None
        assert counts == _counts()
        assert reader._latched is False
        assert reader._retained_slot is None

    _end_refuses(20)
    _end_refuses("20.0")
    _end_refuses(None)
    _end_refuses(True)
    _end_refuses(float("nan"))
    _end_refuses(float("inf"))
    _end_refuses(float("-inf"))
    _end_refuses(now - 1.0)
    _end_refuses(20.0)
    _end_refuses(time.monotonic() + 0.0005)
    _end_refuses(time.monotonic() + 30.5)

    def _shape_refuses(supplied_bytes):
        reader = _reader(root)
        counts = _counts()
        _install_counting(monkeypatch, reader, counts)
        with pytest.raises(ppr.PolicyRequestError) as excinfo:
            ppr._request_current_view_fixed_end(reader, supplied_bytes, end=now + 20.0)
        error = excinfo.value
        assert error.args == ("private policy request refused",)
        assert error.__cause__ is None and error.__context__ is None
        assert counts["capture"] == 1
        assert counts["read_selection"] == 0
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [OPERATIONS]
        assert reader._latched is False
        assert reader._retained_slot is None

    _shape_refuses(None)
    _shape_refuses(SUPPLIED.decode("ascii"))
    _shape_refuses(b"synthetic-supp-bytes-" + b"a" * 21)
    _shape_refuses(b"synthetic-supp-bytes-" + b"a" * 236)
    _shape_refuses(b"synthetic-supp-bytes-" + b"a" * 21 + b"!")
    _shape_refuses(SUPPLIED_OTHER)
