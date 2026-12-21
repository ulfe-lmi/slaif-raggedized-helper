"""Trusted-file evaluate-credential lifecycle witnesses (objective 009, PAR-009).

Hosted-only synthetic nodes: only configured hosted runners execute
this module; the local proof is collection only.  Every byte is
generated here in a private temporary directory: the policy side uses
the real current-policy writer, the real PolicyCaptureReader and the
existing exact synthetic policy grammar of the 009-z current-view lane,
and the file side is one mode-0400 leaf in the trusted pre-existing
0700 containing directory.  The fixed private adapter under test calls
the genuine nominal fixed-end policy request internally, and the
bounded negative witnesses prove the refusal surface: malformed file
input, mode/type/link and observed path changes, a final actual
association refusal including a real final observation mode change, a
deterministic test-only post-real-read expiry, cleanup failures after
a true close with truthful pending state (including a close fault
during caller recovery that retains a pending owner and still refuses
usable output before any policy work, with the exact unrelated caller
retained as the suppressed context of the fixed content-free refusal,
and a close interruption during caller recovery that propagates by
identity over the inherited caller's active exception), identity-
snapshot pending-owner identification across descriptor-number reuse,
the first interruption identity, the cleared helper-owned reference in
the retained grammar-check frame after a grammar interruption and the
valid wrong value that reaches the real matcher and stops before the
fresh selected observation.
No canonical, live, credential or service resource is touched; no
production hook is added.
"""

import hashlib
import json
import os
import time
from pathlib import Path

import pytest

from slaif_raggedized_helper import private_evaluate_credential as pev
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
CREDENTIAL = b"synthetic-credential-" + b"a" * 22  # exactly 43
CREDENTIAL_OTHER = b"synthetic-credential-" + b"b" * 22  # exactly 43
PRINCIPAL_ID = "alpha-1"
VERIFIER = hashlib.sha256(CREDENTIAL).digest()
OPERATIONS = ("search", "sources:read")
CORPORA = ("corpus-a",)
VERSIONS = ()
LABELS = ("label-a",)
DOC_ID = "doc-1"
REVISION_ID = "sha256:" + "0" * 64
SCOPE_DIGEST = "f" * 64
PRINCIPAL = (PRINCIPAL_ID, VERIFIER, OPERATIONS, CORPORA, VERSIONS, LABELS)
_LEAF = "operand"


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


def _open_fds():
    # The scan's own directory descriptor occupies the lowest free
    # descriptor number and would alias a just-closed lifetime as
    # open; its self-entry resolves to the scan directory itself and
    # is excluded, so the observation cannot alias the descriptor
    # under test.
    self_path = "/proc/%d/fd" % os.getpid()
    with os.scandir("/proc/self/fd") as entries:
        observed = []
        for entry in entries:
            target = os.readlink("/proc/self/fd/" + entry.name)
            if target.startswith("dir:"):
                target = target[4:]
            if target == self_path:
                continue
            observed.append(int(entry.name))
    return sorted(observed)


def _fixed_originals():
    # The fixed original functions: every counting wrapper in this
    # module installs from these, never from a currently patched
    # adapter attribute.
    return {
        "admit": spw.admit_policy_bytes,
        "match": sp.match_supplied,
        "fixed_end": ppr._request_current_view_fixed_end,
        "walk": pev._walk_parent,
        "open": pev._open,
        "close": pev._close,
    }


def _assert_lifetimes(events):
    # Ordered successful open/close events: each close ends exactly one
    # still-active lifetime opened earlier, and a reused numeric
    # descriptor after its close is a distinct lifetime, never the same
    # acquisition.  Returns the still-active lifetimes, one per numeric
    # descriptor.
    active = []
    for kind, _, fd in events:
        if kind == "open":
            assert fd not in active
            active.append(fd)
        else:
            assert fd in active
            active.remove(fd)
    return active


class _OSReadProxy:
    # One scoped os replacement for a subcase: read is the supplied
    # function and every other attribute delegates to the real os.
    def __init__(self, read):
        self._read = read

    def __getattr__(self, name):
        if name == "read":
            return self._read
        return getattr(os, name)


def _install_module_counting(context, counts, opens, closed, fd_calls, events,
                             fixed):
    # Module-boundary wrappers installed from the fixed original
    # functions: the file side records every adapter open and close as
    # an ordered lifetime event, and the policy side records every
    # delegate start and the actual fd inventory at the policy boundary.
    def counting_admit(data):
        counts["admit"] += 1
        return fixed["admit"](data)

    def counting_match(policy, credential, operations):
        counts["match"] += 1
        counts["match_operations"].append(tuple(operations))
        return fixed["match"](policy, credential, operations)

    def counting_fixed_end(reader_, operand, *, end):
        if fd_calls is not None:
            fd_calls.append(_open_fds())
        return fixed["fixed_end"](reader_, operand, end=end)

    def counting_open(path, flags, *, parent=None):
        fd = fixed["open"](path, flags, parent=parent)
        opens.append(path)
        events.append(("open", path, fd))
        return fd

    def counting_close(fd):
        closed.append(fd)
        events.append(("close", None, fd))
        return fixed["close"](fd)

    context.setattr(ppr, "admit_policy_bytes", counting_admit)
    context.setattr(ppr, "match_supplied", counting_match)
    context.setattr(pev, "_request_current_view_fixed_end", counting_fixed_end)
    context.setattr(pev, "_open", counting_open)
    context.setattr(pev, "_close", counting_close)
    return counting_open, counting_close


def _install_reader_counting(context, reader, counts):
    # The exact nominal reader only; the real bound methods are taken
    # from the class and bound to this instance.  A non-nominal reader
    # is never patched.
    real_capture = capture.PolicyCaptureReader.capture.__get__(reader, type(reader))
    real_read_selection = (
        capture.PolicyCaptureReader.read_selection.__get__(reader, type(reader))
    )

    def counting_capture(*args, **kwargs):
        counts["capture"] += 1
        return real_capture(*args, **kwargs)

    def counting_read_selection(*args, **kwargs):
        counts["read_selection"] += 1
        return real_read_selection(*args, **kwargs)

    context.setattr(reader, "capture", counting_capture)
    context.setattr(reader, "read_selection", counting_read_selection)


def _install_counting(context, reader, counts, opens, closed, fd_calls, events,
                      fixed):
    # One subcase context: module-boundary wrappers from the fixed
    # originals, and reader wrappers for the exact nominal reader.
    pair = _install_module_counting(context, counts, opens, closed, fd_calls,
                                    events, fixed)
    _install_reader_counting(context, reader, counts)
    return pair


def _assert_refusal(error, reference, *, expected_type, message, operand=None):
    assert type(error) is expected_type
    assert error.args == (message,)
    assert error.__cause__ is None and error.__context__ is None
    # Fixed errors carry no raw supplied bytes or path output.
    text = str(error).encode("utf-8")
    if type(reference) is str:
        assert reference.encode("utf-8") not in text
    elif type(reference) is bytes:
        assert reference not in text
    if operand is not None:
        assert operand not in text


def _refit(tmp_path, data, *, mode=0o400, name=_LEAF, store_mode=0o700):
    # Trusted-writer fixture role: one exact leaf in the trusted
    # pre-existing 0700 containing directory, replaced verbatim per case.
    store = tmp_path / "store"
    if store.exists():
        for entry in os.scandir(str(store)):
            if not entry.is_dir(follow_symlinks=False):
                os.unlink(entry.path)
    else:
        store.mkdir(mode=0o700)
    os.chmod(str(store), store_mode)
    leaf = store / name
    _write_private(leaf, data, mode)
    return str(leaf)


class _CutClock:
    """Deterministic test-only monotonic: real until the cut is set,
    then a fixed offset far past any original request end."""

    def __init__(self):
        self._past = False

    def monotonic(self):
        if self._past:
            return time.monotonic() + 3600.0
        return time.monotonic()

    def __getattr__(self, name):
        return getattr(time, name)


def test_evaluate_credential_file_stable_closed_descriptors(tmp_path, monkeypatch):
    root, payload = _install_policy(tmp_path, "policy")
    _publish_selection(root, 1, payload)
    reference = _refit(tmp_path, CREDENTIAL)
    reader = _reader(root)
    counts = _counts()
    opens, closed, fd_calls, events = [], [], [], []
    _install_counting(monkeypatch, reader, counts, opens, closed, fd_calls,
                      events, _fixed_originals())
    baseline = _open_fds()
    end = time.monotonic() + 20.0
    admission = pev._evaluate_credential_file_fixed_end(reader, reference, end=end)
    # Only the nominal PolicyRequestAdmission is returned.
    assert type(admission) is ppr.PolicyRequestAdmission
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
    # The identical pre-established end object is stored by explicit
    # object identity, with no relative reset.
    assert admission._end is end
    assert admission._owner_pid == os.getpid()
    assert admission.selection.selection_bytes == _render_selection(
        1, len(payload), _digest(payload)
    )
    # Every adapter descriptor is closed before the first policy call,
    # and nothing remains open after the return.
    assert fd_calls == [baseline]
    assert _open_fds() == baseline
    # The leaf was read and every opened adapter descriptor ended
    # exactly one lifetime: a reused numeric descriptor after its close
    # is a distinct lifetime, never the same acquisition, so the
    # uniqueness is asserted on the ordered open/close events and the
    # actual fd inventory is asserted at the policy boundary.
    assert _LEAF in opens
    assert len(closed) == len(opens)
    assert _assert_lifetimes(events) == []
    assert reader._latched is False
    assert reader._retained_slot is None


def test_evaluate_credential_file_refusal_zero_policy_work(tmp_path, monkeypatch):
    root, payload = _install_policy(tmp_path, "policy")
    _publish_selection(root, 1, payload)
    reference0 = _refit(tmp_path, CREDENTIAL)
    end0 = time.monotonic() + 20.0
    fixed = _fixed_originals()

    def _new_reader():
        return _reader(root)

    def _expect_refusal(reader, reference, end_value, *, operand=None,
                        expected_type=pev.EvaluateCredentialError,
                        message=pev._ERROR_MESSAGE):
        counts = _counts()
        opens, closed, fd_calls, events = [], [], [], []
        with monkeypatch.context() as context:
            if type(reader) is capture.PolicyCaptureReader:
                _install_counting(context, reader, counts, opens, closed,
                                  fd_calls, events, fixed)
            else:
                # A non-nominal reader is never patched: the fixed
                # pre-filesystem admission refuses before any delegate
                # or file work.
                _install_module_counting(context, counts, opens, closed,
                                         fd_calls, events, fixed)
            with pytest.raises(expected_type) as excinfo:
                pev._evaluate_credential_file_fixed_end(reader, reference,
                                                        end=end_value)
        _assert_refusal(
            excinfo.value, reference,
            expected_type=expected_type, message=message, operand=operand,
        )
        # Zero policy reads: no reader call, no decoder call, no matcher
        # call and no usable result on any refusal path.
        assert counts == _counts()
        assert fd_calls == []
        if type(reader) is capture.PolicyCaptureReader:
            assert reader._latched is False and reader._retained_slot is None
        return opens, closed

    # Pre-filesystem admission: wrong reader shapes, malformed
    # references and invalid or out-of-window ends each refuse with zero
    # reader work and zero filesystem work.
    for bad_reader in (None, object()):
        opens, closed = _expect_refusal(bad_reader, reference0, end0)
        assert opens == [] and closed == []
    for bad_reference in (
        "relative/file",
        "/a//b/file",
        "/",
        42,
        b"/a/b/file",
        "a" * 4097,
        "/a/../b/file",
        "/a/\x00b/file",
    ):
        opens, closed = _expect_refusal(_new_reader(), bad_reference, end0)
        assert opens == [] and closed == []
    for bad_end in (
        20,
        "20.0",
        None,
        True,
        float("nan"),
        float("inf"),
        float("-inf"),
        time.monotonic() - 1.0,
        20.0,
        time.monotonic() + 0.0005,
        time.monotonic() + 30.5,
    ):
        opens, closed = _expect_refusal(_new_reader(), reference0, bad_end)
        assert opens == [] and closed == []

    # Malformed file input: the bounded probe and the existing matcher
    # grammar each refuse with zero policy work.
    for data in (b"a" * 42, b"a" * 257, b""):
        opens, _ = _expect_refusal(_new_reader(), _refit(tmp_path, data), end0)
        # The admitted-size probe refuses before any leaf open attempt.
        assert _LEAF not in opens
    data = b"synthetic-credential-" + b"a" * 21 + b"!"
    opens, _ = _expect_refusal(
        _new_reader(), _refit(tmp_path, data), end0, operand=data
    )
    # The well-formed leaf is read, then the off-alphabet byte refuses
    # at the matcher grammar before any policy call.
    assert _LEAF in opens

    # Mode/type/link and observed path changes: every shape change
    # refuses with zero policy work.
    opens, _ = _expect_refusal(_new_reader(), _refit(tmp_path, CREDENTIAL, mode=0o600), end0)
    assert _LEAF not in opens
    opens, _ = _expect_refusal(_new_reader(), _refit(tmp_path, CREDENTIAL, mode=0o444), end0)
    assert _LEAF not in opens
    outside = tmp_path / "outside"
    _write_private(outside, CREDENTIAL)
    (tmp_path / "store" / _LEAF).unlink()
    os.symlink(str(outside), str(tmp_path / "store" / _LEAF))
    _expect_refusal(_new_reader(), reference0, end0)
    (tmp_path / "store" / _LEAF).unlink()
    _refit(tmp_path, CREDENTIAL)
    os.link(str(tmp_path / "store" / _LEAF), str(tmp_path / "alias"))
    _expect_refusal(_new_reader(), reference0, end0)
    (tmp_path / "store" / _LEAF).unlink()
    (tmp_path / "store" / _LEAF).mkdir()
    _expect_refusal(_new_reader(), reference0, end0)
    (tmp_path / "store" / _LEAF).rmdir()
    opens, _ = _expect_refusal(
        _new_reader(), _refit(tmp_path, CREDENTIAL, store_mode=0o755), end0
    )
    assert "store" in opens
    opens, _ = _expect_refusal(
        _new_reader(), _refit(tmp_path, CREDENTIAL, store_mode=0o777), end0
    )
    assert "store" in opens
    # Observed path change: a symlinked intermediate component refuses
    # at the bounded no-follow walk.
    real = tmp_path / "real"
    real.mkdir(mode=0o700)
    os.chmod(str(real), 0o700)
    _write_private(real / _LEAF, CREDENTIAL)
    os.symlink(str(real), str(tmp_path / "link"))
    _expect_refusal(_new_reader(), str(tmp_path / "link" / _LEAF), end0)

    # Real synthetic read expiry: a deterministic test-only cut set
    # after the real payload read refuses the usable result with zero
    # policy work and every descriptor closed.
    _refit(tmp_path, CREDENTIAL)
    clock = _CutClock()
    reader = _new_reader()
    counts = _counts()
    opens, closed, fd_calls, events = [], [], [], []
    read_state = {"total": 0}

    def cut_read(fd, size):
        result = os.read(fd, size)
        read_state["total"] += len(result)
        if read_state["total"] >= len(CREDENTIAL):
            clock._past = True
        return result

    baseline = _open_fds()
    with monkeypatch.context() as context:
        _install_counting(context, reader, counts, opens, closed, fd_calls,
                          events, fixed)
        context.setattr(pev, "time", clock)
        context.setattr(pev, "os", _OSReadProxy(cut_read))
        with pytest.raises(pev.EvaluateCredentialError) as excinfo:
            pev._evaluate_credential_file_fixed_end(reader, reference0, end=end0)
    _assert_refusal(excinfo.value, reference0,
                    expected_type=pev.EvaluateCredentialError, message=pev._ERROR_MESSAGE)
    assert counts == _counts()
    assert fd_calls == []
    assert _LEAF in opens
    assert read_state["total"] == len(CREDENTIAL)
    assert len(closed) == len(opens)
    assert _assert_lifetimes(events) == []
    assert _open_fds() == baseline
    assert reader._latched is False and reader._retained_slot is None

    # Cleanup failure: the first close faults after a true close, the
    # uncertain lifetime is never retried, no live descriptor leaks and
    # the pending state stays truthful and reachable.
    reader = _new_reader()
    counts = _counts()
    opens, closed, fd_calls, events = [], [], [], []
    flaky = {"failed": None}
    faults = []
    pending_before = {id(owner_) for owner_ in pev._pending}
    with monkeypatch.context() as context:
        _, counting_close = _install_counting(context, reader, counts, opens,
                                              closed, fd_calls, events, fixed)

        def flaky_close(fd):
            if flaky["failed"] is None:
                flaky["failed"] = fd
                faults.append(fd)
                fixed["close"](fd)
                raise OSError(5, "injected close uncertainty")
            return counting_close(fd)

        context.setattr(pev, "_close", flaky_close)
        with pytest.raises(pev.EvaluateCredentialError) as excinfo:
            pev._evaluate_credential_file_fixed_end(reader, reference0, end=end0)
    _assert_refusal(excinfo.value, reference0,
                    expected_type=pev.EvaluateCredentialError, message=pev._ERROR_MESSAGE)
    assert counts == _counts()
    assert fd_calls == []
    assert len(faults) == 1
    assert flaky["failed"] not in _open_fds()
    assert _assert_lifetimes(events) == [flaky["failed"]]
    pending_new = [
        owner_ for owner_ in pev._pending if id(owner_) not in pending_before
    ]
    assert len(pending_new) == 1
    owner = pending_new[0]
    assert type(owner) is pev._Owner and owner.pid == os.getpid()
    assert flaky["failed"] in owner.pending and flaky["failed"] not in owner.fds
    assert reader._latched is False and reader._retained_slot is None

    # First interruption: the first non-Exception interruption
    # propagates by identity over the later ordinary close fault, which
    # follows a true close; the uncertain lifetime is never retried, no
    # live descriptor leaks and the pending state stays truthful and
    # reachable.
    reader = _new_reader()
    counts = _counts()
    opens, closed, fd_calls, events = [], [], [], []
    injection = KeyboardInterrupt("injected interruption")
    state = {"leaf": False, "failed": None}
    faults = []
    pending_before = {id(owner_) for owner_ in pev._pending}
    with monkeypatch.context() as context:
        counting_open, counting_close = _install_counting(
            context, reader, counts, opens, closed, fd_calls, events, fixed
        )

        def interrupt_open(path, flags, *, parent=None):
            if path == _LEAF:
                state["leaf"] = True
                raise injection
            return counting_open(path, flags, parent=parent)

        def flaky_close(fd):
            if state["leaf"] and state["failed"] is None:
                state["failed"] = fd
                faults.append(fd)
                fixed["close"](fd)
                raise OSError(5, "injected close uncertainty")
            return counting_close(fd)

        context.setattr(pev, "_open", interrupt_open)
        context.setattr(pev, "_close", flaky_close)
        with pytest.raises(KeyboardInterrupt) as excinfo:
            pev._evaluate_credential_file_fixed_end(reader, reference0, end=end0)
    assert excinfo.value is injection
    assert counts == _counts()
    assert fd_calls == []
    assert len(faults) == 1
    assert state["failed"] not in _open_fds()
    assert _assert_lifetimes(events) == [state["failed"]]
    pending_new = [
        owner_ for owner_ in pev._pending if id(owner_) not in pending_before
    ]
    assert len(pending_new) == 1
    owner = pending_new[0]
    assert type(owner) is pev._Owner and owner.pid == os.getpid()
    assert state["failed"] in owner.pending and state["failed"] not in owner.fds
    assert reader._latched is False and reader._retained_slot is None

    # Cleanup fault during caller recovery: the adapter is called from
    # the caller's own handler for an unrelated exception; one real
    # close, then the ordinary fault on the leaf close, is never
    # retried, the descriptor stays physically closed, the newly
    # retained pending owner is identified against the pre-call
    # identity snapshot, and the retained pending reservation refuses
    # usable output before any policy work.  The refusal keeps the
    # fixed message and no cause, suppresses the retained context
    # display, and Python retains the exact unrelated caller exception
    # as the new raise's context even with from None, its text absent
    # from the formatted refusal.
    _refit(tmp_path, CREDENTIAL)
    reader = _new_reader()
    counts = _counts()
    opens, closed, fd_calls, events = [], [], [], []
    leaf_fd = {"value": None}
    faults = []
    pending_before = {id(owner_) for owner_ in pev._pending}
    caller_fault = RuntimeError("injected caller context")
    with monkeypatch.context() as context:
        counting_open, counting_close = _install_counting(
            context, reader, counts, opens, closed, fd_calls, events, fixed
        )

        def recovery_open(path, flags, *, parent=None):
            fd = counting_open(path, flags, parent=parent)
            if path == _LEAF:
                leaf_fd["value"] = fd
            return fd

        def recovery_close(fd):
            if leaf_fd["value"] == fd:
                leaf_fd["value"] = None
                faults.append(fd)
                fixed["close"](fd)
                raise OSError(5, "injected close uncertainty")
            return counting_close(fd)

        context.setattr(pev, "_open", recovery_open)
        context.setattr(pev, "_close", recovery_close)
        try:
            raise caller_fault
        except RuntimeError:
            with pytest.raises(pev.EvaluateCredentialError) as excinfo:
                pev._evaluate_credential_file_fixed_end(reader, reference0,
                                                        end=end0)
    error = excinfo.value
    assert type(error) is pev.EvaluateCredentialError
    assert error.args == (pev._ERROR_MESSAGE,)
    assert error.__cause__ is None
    assert error.__suppress_context__ is True
    assert error.__context__ is caller_fault
    # The fixed refusal is content-free: no path and no caller text.
    text = str(error).encode("utf-8")
    assert reference0.encode("utf-8") not in text
    assert b"injected caller context" not in text
    assert counts == _counts()
    assert fd_calls == []
    assert _LEAF in opens
    assert len(faults) == 1
    assert faults[0] not in _open_fds()
    assert _assert_lifetimes(events) == [faults[0]]
    pending_new = [
        owner_ for owner_ in pev._pending if id(owner_) not in pending_before
    ]
    assert len(pending_new) == 1
    owner = pending_new[0]
    assert type(owner) is pev._Owner and owner.pid == os.getpid()
    assert faults[0] in owner.pending and faults[0] not in owner.fds
    assert reader._latched is False and reader._retained_slot is None

    # Close interruption during caller recovery: the adapter is called
    # from the caller's own handler for an unrelated non-Exception
    # interruption; the leaf close is physically performed once and
    # then the actual interruption is observed from that close, every
    # independently owned close happens once without retry, the first
    # actual non-Exception interruption propagates by identity over the
    # inherited caller's active exception, the retained pending owner
    # stays truthful and no policy work starts.
    _refit(tmp_path, CREDENTIAL)
    reader = _new_reader()
    counts = _counts()
    opens, closed, fd_calls, events = [], [], [], []
    caller_interrupt = SystemExit("injected caller recovery")
    close_injection = KeyboardInterrupt("injected close interruption")
    leaf_fd = {"value": None}
    faults = []
    pending_before = {id(owner_) for owner_ in pev._pending}
    with monkeypatch.context() as context:
        counting_open, counting_close = _install_counting(
            context, reader, counts, opens, closed, fd_calls, events, fixed
        )

        def recovery_open(path, flags, *, parent=None):
            fd = counting_open(path, flags, parent=parent)
            if path == _LEAF:
                leaf_fd["value"] = fd
            return fd

        def recovery_close(fd):
            if leaf_fd["value"] == fd:
                leaf_fd["value"] = None
                faults.append(fd)
                fixed["close"](fd)
                raise close_injection
            return counting_close(fd)

        context.setattr(pev, "_open", recovery_open)
        context.setattr(pev, "_close", recovery_close)
        try:
            raise caller_interrupt
        except SystemExit:
            with pytest.raises(KeyboardInterrupt) as excinfo:
                pev._evaluate_credential_file_fixed_end(reader, reference0,
                                                        end=end0)
    assert excinfo.value is close_injection
    assert counts == _counts()
    assert fd_calls == []
    assert _LEAF in opens
    assert len(faults) == 1
    assert faults[0] not in _open_fds()
    assert _assert_lifetimes(events) == [faults[0]]
    pending_new = [
        owner_ for owner_ in pev._pending if id(owner_) not in pending_before
    ]
    assert len(pending_new) == 1
    owner = pending_new[0]
    assert type(owner) is pev._Owner and owner.pid == os.getpid()
    assert faults[0] in owner.pending and faults[0] not in owner.fds
    assert reader._latched is False and reader._retained_slot is None

    # Final actual association: a real parent association change at the
    # final observation refuses with zero policy starts and exact
    # cleanup, every lifetime closed once.
    _refit(tmp_path, CREDENTIAL)
    reader = _new_reader()
    counts = _counts()
    opens, closed, fd_calls, events = [], [], [], []
    walk_state = {"calls": 0}
    with monkeypatch.context() as context:
        _install_counting(context, reader, counts, opens, closed, fd_calls,
                          events, fixed)

        def parent_swap_walk(owner_, parent_, end_):
            walk_state["calls"] += 1
            if walk_state["calls"] == 2:
                # Real parent association change at the final
                # observation: the authorized pathname now names a
                # different 0700 directory holding an identical
                # synthetic leaf.
                store = tmp_path / "store"
                held_store = tmp_path / "store-held"
                os.rename(str(store), str(held_store))
                store.mkdir(mode=0o700)
                os.chmod(str(store), 0o700)
                _write_private(store / _LEAF, CREDENTIAL)
            return fixed["walk"](owner_, parent_, end_)

        context.setattr(pev, "_walk_parent", parent_swap_walk)
        with pytest.raises(pev.EvaluateCredentialError) as excinfo:
            pev._evaluate_credential_file_fixed_end(reader, reference0, end=end0)
    _assert_refusal(excinfo.value, reference0,
                    expected_type=pev.EvaluateCredentialError, message=pev._ERROR_MESSAGE)
    assert walk_state["calls"] == 2
    assert counts == _counts()
    assert fd_calls == []
    assert len(closed) == len(opens)
    assert _assert_lifetimes(events) == []
    assert reader._latched is False and reader._retained_slot is None

    # Final actual association: a real linked-leaf change at the final
    # observation refuses with zero policy starts and exact cleanup,
    # every lifetime closed once.
    _refit(tmp_path, CREDENTIAL)
    reader = _new_reader()
    counts = _counts()
    opens, closed, fd_calls, events = [], [], [], []
    walk_state = {"calls": 0}
    with monkeypatch.context() as context:
        _install_counting(context, reader, counts, opens, closed, fd_calls,
                          events, fixed)

        def leaf_swap_walk(owner_, parent_, end_):
            walk_state["calls"] += 1
            if walk_state["calls"] == 2:
                # Real linked-leaf change at the final observation: the
                # held parent's linked leaf is replaced by a different
                # well-formed synthetic value of the same admitted size.
                leaf = tmp_path / "store" / _LEAF
                os.unlink(str(leaf))
                _write_private(leaf, CREDENTIAL_OTHER)
            return fixed["walk"](owner_, parent_, end_)

        context.setattr(pev, "_walk_parent", leaf_swap_walk)
        with pytest.raises(pev.EvaluateCredentialError) as excinfo:
            pev._evaluate_credential_file_fixed_end(reader, reference0, end=end0)
    _assert_refusal(excinfo.value, reference0,
                    expected_type=pev.EvaluateCredentialError, message=pev._ERROR_MESSAGE)
    assert walk_state["calls"] == 2
    assert counts == _counts()
    assert fd_calls == []
    assert len(closed) == len(opens)
    assert _assert_lifetimes(events) == []
    assert reader._latched is False and reader._retained_slot is None

    # Final actual association: a real containing-directory mode change
    # at the final observation refuses with zero policy starts and
    # exact cleanup, every lifetime closed once: the admitted walk
    # returns, the terminal directory is re-modeled 0750 with the
    # inode unchanged, and the actual final fstat observation is
    # admitted by the nominal directory admission and the held and
    # re-walked identity including owner and mode.
    _refit(tmp_path, CREDENTIAL)
    reader = _new_reader()
    counts = _counts()
    opens, closed, fd_calls, events = [], [], [], []
    walk_state = {"calls": 0}
    with monkeypatch.context() as context:
        _install_counting(context, reader, counts, opens, closed, fd_calls,
                          events, fixed)

        def mode_change_walk(owner_, parent_, end_):
            walk_state["calls"] += 1
            terminal_fd_ = fixed["walk"](owner_, parent_, end_)
            if walk_state["calls"] == 2:
                # Real final observation mode change after the walk's
                # own terminal admission and before the final fstat.
                os.chmod(str(tmp_path / "store"), 0o750)
            return terminal_fd_

        context.setattr(pev, "_walk_parent", mode_change_walk)
        with pytest.raises(pev.EvaluateCredentialError) as excinfo:
            pev._evaluate_credential_file_fixed_end(reader, reference0, end=end0)
    _assert_refusal(excinfo.value, reference0,
                    expected_type=pev.EvaluateCredentialError, message=pev._ERROR_MESSAGE)
    assert walk_state["calls"] == 2
    assert counts == _counts()
    assert fd_calls == []
    assert len(closed) == len(opens)
    assert _assert_lifetimes(events) == []
    assert reader._latched is False and reader._retained_slot is None

    # Bounded interruption at the read boundary: the first non-Exception
    # interruption propagates by identity, and each adapter-owned raw
    # supplied bytes reference in the retained leaf-helper frame is
    # cleared, observed without exposing its value.
    _refit(tmp_path, CREDENTIAL)
    reader = _new_reader()
    counts = _counts()
    opens, closed, fd_calls, events = [], [], [], []
    injection = KeyboardInterrupt("injected read interruption")
    read_state = {"calls": 0}
    with monkeypatch.context() as context:
        _install_counting(context, reader, counts, opens, closed, fd_calls,
                          events, fixed)

        def interrupting_read(fd, size):
            read_state["calls"] += 1
            if read_state["calls"] == 2:
                raise injection
            return os.read(fd, size)

        context.setattr(pev, "os", _OSReadProxy(interrupting_read))
        with pytest.raises(KeyboardInterrupt) as excinfo:
            pev._evaluate_credential_file_fixed_end(reader, reference0, end=end0)
    assert excinfo.value is injection
    assert read_state["calls"] == 2
    # Observe the retained leaf-helper frame without exposing the value.
    frames = []
    tb = excinfo.value.__traceback__
    while tb is not None:
        if tb.tb_frame.f_code.co_name == "_read_leaf":
            frames.append(tb.tb_frame)
        tb = tb.tb_next
    assert len(frames) == 1
    assert frames[0].f_locals.get("chunk") is None
    assert frames[0].f_locals.get("chunks") is None
    assert counts == _counts()
    assert fd_calls == []
    assert len(closed) == len(opens)
    assert _assert_lifetimes(events) == []
    assert reader._latched is False and reader._retained_slot is None

    # Bounded interruption at the grammar check: the first non-Exception
    # interruption propagates by identity, and the helper-owned raw
    # supplied bytes reference in the retained grammar-check frame is
    # cleared, observed without exposing its value.
    _refit(tmp_path, CREDENTIAL)
    reader = _new_reader()
    counts = _counts()
    opens, closed, fd_calls, events = [], [], [], []
    injection = KeyboardInterrupt("injected grammar interruption")
    grammar_state = {"calls": 0}
    with monkeypatch.context() as context:
        _install_counting(context, reader, counts, opens, closed, fd_calls,
                          events, fixed)

        def interrupting_all(iterable):
            grammar_state["calls"] += 1
            if grammar_state["calls"] == 1:
                raise injection
            return all(iterable)

        context.setattr(pev, "all", interrupting_all, raising=False)
        with pytest.raises(KeyboardInterrupt) as excinfo:
            pev._evaluate_credential_file_fixed_end(reader, reference0, end=end0)
    assert excinfo.value is injection
    assert grammar_state["calls"] == 1
    # Observe the retained grammar-check frame without exposing the value.
    frames = []
    tb = excinfo.value.__traceback__
    while tb is not None:
        if tb.tb_frame.f_code.co_name == "_admit_bytes":
            frames.append(tb.tb_frame)
        tb = tb.tb_next
    assert len(frames) == 1
    assert frames[0].f_locals.get("data") is None
    assert counts == _counts()
    assert fd_calls == []
    assert len(closed) == len(opens)
    assert _assert_lifetimes(events) == []
    assert reader._latched is False and reader._retained_slot is None

    # A valid wrong synthetic value reaches the real matcher and stops
    # before the fresh selected observation.
    reference = _refit(tmp_path, CREDENTIAL_OTHER)
    reader = _new_reader()
    counts = _counts()
    opens, closed, fd_calls, events = [], [], [], []
    _install_counting(monkeypatch, reader, counts, opens, closed, fd_calls,
                      events, fixed)
    baseline = _open_fds()
    with pytest.raises(ppr.PolicyRequestError) as excinfo:
        pev._evaluate_credential_file_fixed_end(reader, reference, end=end0)
    error = excinfo.value
    assert error.args == ("private policy request refused",)
    assert error.__cause__ is None and error.__context__ is None
    # No raw supplied bytes or path output in the fixed error.
    text = str(error).encode("utf-8")
    assert reference.encode("utf-8") not in text
    assert CREDENTIAL_OTHER not in text
    assert counts["capture"] == 1
    assert counts["admit"] == 1
    assert counts["match"] == 1
    assert counts["match_operations"] == [OPERATIONS]
    assert counts["read_selection"] == 0
    # The descriptors are closed before the one real policy call, each
    # lifetime exactly once.
    assert fd_calls == [baseline]
    assert _assert_lifetimes(events) == []
    assert reader._latched is False
    assert reader._retained_slot is None
