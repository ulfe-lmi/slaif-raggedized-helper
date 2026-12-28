"""Bounded named input file reader evidence; no source, native, model or network.

Fully default-collected and offline.  The positive node drives ordinary
owned synthetic reads through all five admitted kinds, both admitted leaf
modes and the inclusive one-byte and per-kind cap boundaries, and proves
byte identity, current known closure of every opened descriptor and the
one shared original cutoff.  The refusal node proves malformed and expired
inputs have zero file work, actual symlink and special-file refusal,
oversize, undersize, hard-link and non-admitted-mode metadata refusal,
actual final parent and leaf late change after an actual read, expiry
after an actual read, actual true-close uncertainty with retained pending
inventory, the actual late work at the final leaf release under the
identical original end with cleanup still attempted, the bounded
after-release terminal observation, where a synthetic ordinary fault or
interruption at the final clock observation after the actual leaf and
every remaining known close is applied only after the completed payload
is cleared, with the fixed ordinary refusal or the actual interruption
identity respectively, and preserved first interruption through a later
separate close interruption under unrelated caller recovery.  Every
ordinary refusal is the one fixed content-free
diagnostic, and no retained helper frame keeps an owned bytes reference,
so no confidential input value reaches any test report or operator error.
"""

import json
import os
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_evaluate_input_file as mod
from slaif_raggedized_helper import private_online_serving_operator_input as serving
from slaif_raggedized_helper import raw_snapshot_directory as directory
from test_private_online_serving_operator_input import (
    declaration as serving_declaration,  # noqa: F401
)

_MESSAGE = "private named evaluate input file refused"
_SERVING_MESSAGE = "private serving declaration file refused"
_CAPS = (("declaration", 65536), ("plan", 8388608), ("dataset", 16777216),
         ("encoder_declaration", 65536), ("embedding_manifest", 262144))


def _payload(kind, size):
    unit = (kind.encode("ascii") + b"-synthetic-") * 16
    return (unit * (size // len(unit) + 1))[:size]


def _is_file_open(flags):
    # Directory opens of the walk carry O_DIRECTORY and never O_NONBLOCK;
    # the owned leaf open is the only O_NONBLOCK open of the operation.
    return bool(flags & os.O_NONBLOCK)


def _is_fd_of(fd, dev_ino):
    try:
        st = os.fstat(fd)
    except OSError:
        return False
    return (st.st_dev, st.st_ino) == dev_ino


def _retained_payload_refs(error):
    # Independent input-retention assertion: no retained helper frame of
    # the reader module may still hold an owned bytes reference after a
    # refusal.  Type observation only; no value is compared or recorded.
    found = []
    tb = error.__traceback__
    while tb is not None:
        frame = tb.tb_frame
        if frame.f_globals.get("__name__") == mod.__name__:
            for name, value in frame.f_locals.items():
                if type(value) is bytes:
                    found.append((frame.f_code.co_name, name))
        tb = tb.tb_next
    return found


def test_bounded_synthetic_read_proves_identity_closure_modes_and_cutoff(tmp_path, monkeypatch):
    open_events = []
    close_events = []
    real_open = os.open
    real_close = os.close

    def spying_open(name, flags, *args, **kwargs):
        fd = real_open(name, flags, *args, **kwargs)
        open_events.append((fd, name, flags))
        return fd

    def spying_close(fd, *args, **kwargs):
        close_events.append(fd)
        return real_close(fd, *args, **kwargs)

    monkeypatch.setattr(os, "open", spying_open)
    monkeypatch.setattr(os, "close", spying_close)

    root = tmp_path / "root"
    root.mkdir()
    root.chmod(0o700)

    # One shared original cutoff: the identical finite float end is the
    # deadline under the whole positive matrix.
    end = time.monotonic() + 10.0

    for kind, cap in _CAPS:
        for mode, size in ((0o400, cap), (0o600, 1)):
            payload = _payload(kind, size)
            leaf = root / (kind + "-" + str(mode))
            leaf.write_bytes(payload)
            leaf.chmod(mode)
            got = mod.read(kind, str(leaf), end)
            assert type(got) is bytes
            assert got == payload

    # The matrix completed strictly under the one shared original cutoff.
    assert time.monotonic() < end
    # Current known closure: every opened descriptor was closed and no
    # opened descriptor number is still open at the end of the matrix.
    assert len(close_events) == len(open_events)
    for fd in {fd for fd, _, _ in open_events}:
        with pytest.raises(OSError):
            os.fstat(fd)


def test_bounded_refusal_proves_zero_work_and_late_gates(tmp_path, monkeypatch):
    root = tmp_path / "root"
    root.mkdir()
    root.chmod(0o700)

    parent_ino = (root.stat().st_dev, root.stat().st_ino)
    open_events = []
    close_events = []
    subcase_faults = []
    close_fault_armed = False
    close_target = None
    close_fault = None
    release_armed = False
    release_target = None
    release_advanced = []
    real_open = os.open
    real_close = os.close

    class _Clock:
        # The module's monotonic clock: the real clock plus an advance
        # applied by the true final leaf release when the late-release
        # subcase is armed, or the one bounded after-release terminal
        # fault after the true final leaf close when that subcase is
        # armed.
        advance = 0.0
        terminal_target = None
        terminal_fault = None
        terminal_armed = False
        terminal_fired = 0

        def monotonic(self):
            if self.terminal_armed:
                self.terminal_armed = False
                self.terminal_fired += 1
                raise self.terminal_fault
            return time.monotonic() + self.advance

    clock = _Clock()
    monkeypatch.setattr(mod, "time", clock)

    def spying_open(name, flags, *args, **kwargs):
        fd = real_open(name, flags, *args, **kwargs)
        open_events.append((fd, name, flags))
        return fd

    def spying_close(fd, *args, **kwargs):
        try:
            st = os.fstat(fd)
            close_events.append((fd, st.st_dev, st.st_ino))
        except OSError:
            st = None
            close_events.append((fd, None, None))
        if (st is not None and release_armed and release_target is not None
                and not release_advanced
                and (st.st_dev, st.st_ino) == release_target):
            # The true final leaf release moves monotonic time past the
            # original end; the close itself still succeeds.
            release_advanced.append(1)
            clock.advance = 11.0
        if (st is not None and clock.terminal_target is not None
                and not clock.terminal_armed
                and (st.st_dev, st.st_ino) == clock.terminal_target):
            # The true final leaf release arms the bounded after-release
            # terminal observation; the close itself still succeeds.
            clock.terminal_armed = True
        if (st is not None and close_fault_armed and close_target is not None
                and not subcase_faults
                and (st.st_dev, st.st_ino) == close_target):
            # The actual close succeeds first (no test descriptor leak),
            # then the injected interruption is reported.
            subcase_faults.append(fd)
            real_close(fd, *args, **kwargs)
            raise close_fault
        return real_close(fd, *args, **kwargs)

    monkeypatch.setattr(os, "open", spying_open)
    monkeypatch.setattr(os, "close", spying_close)

    def fixed_refusal(call):
        with pytest.raises(mod.InputFileError) as caught:
            call()
        # The one fixed input-free diagnostic: no path or value escapes.
        assert str(caught.value) == _MESSAGE
        return caught.value

    def no_leaf_open():
        assert not any(_is_file_open(flags) for _, _, flags in open_events)

    # --- malformed and expired inputs: zero file work
    for kind in ("declarations", "PLAN", " dataset", b"declaration", 5, None, ("declaration",)):
        fixed_refusal(lambda kind=kind: mod.read(kind, str(root / "x"), time.monotonic() + 10.0))
        assert len(open_events) == 0
    for path in ("relative", "", "/", "/x/../y", "/x//y", "/x/./y", "/x/\x00y",
                 "/" + "a" * 4097):
        fixed_refusal(lambda path=path: mod.read("declaration", path, time.monotonic() + 10.0))
        assert len(open_events) == 0
    for end in (30, 30.0, "30", float("nan"), float("inf"), float("-inf"),
                time.monotonic() - 1.0, time.monotonic() + 30.5):
        fixed_refusal(lambda end=end: mod.read("declaration", str(root / "x"), end))
        assert len(open_events) == 0

    # --- actual symlink and special-file refusal, no leaf open
    target = root / "plan-target"
    target.write_bytes(_payload("plan", 16))
    target.chmod(0o400)
    link = root / "plan-link"
    os.symlink(str(target), str(link))
    open_events.clear()
    fixed_refusal(lambda: mod.read("plan", str(link), time.monotonic() + 10.0))
    no_leaf_open()

    fifo = root / "dataset-fifo"
    os.mkfifo(str(fifo))
    open_events.clear()
    fixed_refusal(lambda: mod.read("dataset", str(fifo), time.monotonic() + 10.0))
    no_leaf_open()

    # --- oversize, undersize, hard-link and non-admitted-mode metadata
    # refusal, each from the probe before any leaf open
    big_declaration = root / "declaration-big"
    big_declaration.write_bytes(_payload("declaration", 65537))
    big_declaration.chmod(0o400)
    open_events.clear()
    fixed_refusal(lambda: mod.read("declaration", str(big_declaration),
                                   time.monotonic() + 10.0))
    no_leaf_open()

    empty_plan = root / "plan-empty"
    empty_plan.write_bytes(b"")
    empty_plan.chmod(0o400)
    open_events.clear()
    fixed_refusal(lambda: mod.read("plan", str(empty_plan), time.monotonic() + 10.0))
    no_leaf_open()

    big_plan = root / "plan-big"
    big_plan.write_bytes(_payload("plan", 8388609))
    big_plan.chmod(0o400)
    open_events.clear()
    fixed_refusal(lambda: mod.read("plan", str(big_plan), time.monotonic() + 10.0))
    no_leaf_open()

    big_encoder_declaration = root / "encoder_declaration-big"
    big_encoder_declaration.write_bytes(_payload("encoder_declaration", 65537))
    big_encoder_declaration.chmod(0o400)
    open_events.clear()
    close_events.clear()
    fixed_refusal(lambda: mod.read("encoder_declaration",
                                   str(big_encoder_declaration),
                                   time.monotonic() + 10.0))
    no_leaf_open()
    # The refusal is the probe metadata gate, and the walk's known
    # descriptors are released.
    assert len(close_events) == len(open_events)

    big_embedding_manifest = root / "embedding_manifest-big"
    big_embedding_manifest.write_bytes(_payload("embedding_manifest", 262145))
    big_embedding_manifest.chmod(0o400)
    open_events.clear()
    close_events.clear()
    fixed_refusal(lambda: mod.read("embedding_manifest",
                                   str(big_embedding_manifest),
                                   time.monotonic() + 10.0))
    no_leaf_open()
    # The refusal is the probe metadata gate, and the walk's known
    # descriptors are released.
    assert len(close_events) == len(open_events)

    hard_dataset = root / "dataset-hard"
    hard_dataset.write_bytes(_payload("dataset", 8))
    hard_dataset.chmod(0o400)
    os.link(str(hard_dataset), str(root / "dataset-hard-2"))
    open_events.clear()
    fixed_refusal(lambda: mod.read("dataset", str(hard_dataset),
                                   time.monotonic() + 10.0))
    no_leaf_open()

    other_mode = root / "declaration-other"
    other_mode.write_bytes(_payload("declaration", 8))
    other_mode.chmod(0o644)
    open_events.clear()
    fixed_refusal(lambda: mod.read("declaration", str(other_mode),
                                   time.monotonic() + 10.0))
    no_leaf_open()

    # --- actual final parent or leaf late change after an actual read
    real_bounded = mod._bounded_read

    late_parent_leaf = root / "declaration-late-parent"
    late_parent_leaf.write_bytes(_payload("declaration", 1024))
    late_parent_leaf.chmod(0o400)

    def late_parent(fd, size, end):
        data = real_bounded(fd, size, end)
        os.chmod(str(root), 0o755)
        return data

    monkeypatch.setattr(mod, "_bounded_read", late_parent)
    open_events.clear()
    close_events.clear()
    fixed_refusal(lambda: mod.read("declaration", str(late_parent_leaf),
                                   time.monotonic() + 10.0))
    assert len(close_events) == len(open_events)
    root.chmod(0o700)

    late_leaf_leaf = root / "plan-late-leaf"
    late_leaf_leaf.write_bytes(_payload("plan", 1024))
    late_leaf_leaf.chmod(0o400)

    def late_leaf(fd, size, end):
        data = real_bounded(fd, size, end)
        os.utime(str(late_leaf_leaf))
        return data

    monkeypatch.setattr(mod, "_bounded_read", late_leaf)
    open_events.clear()
    close_events.clear()
    fixed_refusal(lambda: mod.read("plan", str(late_leaf_leaf),
                                   time.monotonic() + 10.0))
    assert len(close_events) == len(open_events)

    # --- expiry after an actual read under the identical original end
    expired_leaf = root / "declaration-expired"
    expired_leaf.write_bytes(_payload("declaration", 1024))
    expired_leaf.chmod(0o400)

    def expired_after_read(fd, size, end):
        data = real_bounded(fd, size, end)
        time.sleep(0.15)
        return data

    monkeypatch.setattr(mod, "_bounded_read", expired_after_read)
    open_events.clear()
    close_events.clear()
    end = time.monotonic() + 0.05
    fixed_refusal(lambda: mod.read("declaration", str(expired_leaf), end))
    # The actual read happened before the refusal.
    assert any(_is_file_open(flags) for _, _, flags in open_events)
    assert len(close_events) == len(open_events)
    monkeypatch.setattr(mod, "_bounded_read", real_bounded)

    # --- actual true-close uncertainty: retained pending inventory
    close_fault_armed = True
    close_target = parent_ino
    close_fault = OSError(5, "injected uncertain close")
    uncertain_leaf = root / "declaration-uncertain"
    uncertain_leaf.write_bytes(_payload("declaration", 512))
    uncertain_leaf.chmod(0o400)
    open_events.clear()
    close_events.clear()
    subcase_faults.clear()
    before = list(directory._pending)
    uncertain_exc = fixed_refusal(lambda: mod.read("declaration", str(uncertain_leaf),
                                                   time.monotonic() + 10.0))
    retained = [owner for owner in directory._pending if owner not in before]
    assert len(retained) == 1
    owner = retained[0]
    assert len(subcase_faults) == 1
    assert subcase_faults[0] in owner.unknown
    assert owner.fds == set()
    # The faulted descriptor instance was closed exactly once, no retry.
    assert close_events.count((subcase_faults[0], *parent_ino)) == 1
    # The retained descriptor is physically closed.
    with pytest.raises(OSError):
        os.fstat(subcase_faults[0])
    assert len(close_events) == len(open_events)
    # The refused completed payload is retained in no helper frame.
    assert _retained_payload_refs(uncertain_exc) == []

    # --- preserved first interruption through a later close fault,
    # even under unrelated caller recovery
    class _Interrupt(BaseException):
        pass

    sentinel = _Interrupt()

    def interrupted_after_read(fd, size, end):
        real_bounded(fd, size, end)
        raise sentinel

    monkeypatch.setattr(mod, "_bounded_read", interrupted_after_read)
    close_fault = OSError(5, "injected uncertain close")
    interrupted_leaf = root / "declaration-interrupted"
    interrupted_leaf.write_bytes(_payload("declaration", 512))
    interrupted_leaf.chmod(0o400)
    open_events.clear()
    close_events.clear()
    subcase_faults.clear()
    before2 = list(directory._pending)
    unrelated = ValueError("unrelated caller fault")
    caught = []
    try:
        raise unrelated
    except ValueError:
        try:
            mod.read("declaration", str(interrupted_leaf), time.monotonic() + 10.0)
        except _Interrupt as exc:
            caught.append(exc)
    # The current operation's actual first non-Exception keeps its
    # identity through the later actual close fault.
    assert len(caught) == 1
    assert caught[0] is sentinel
    retained2 = [owner for owner in directory._pending if owner not in before2]
    assert len(retained2) == 1
    owner2 = retained2[0]
    assert len(subcase_faults) == 1
    assert subcase_faults[0] in owner2.unknown
    assert owner2.fds == set()
    assert close_events.count((subcase_faults[0], *parent_ino)) == 1
    with pytest.raises(OSError):
        os.fstat(subcase_faults[0])
    assert len(close_events) == len(open_events)
    # The interrupted read's completed payload is retained in no frame.
    assert _retained_payload_refs(caught[0]) == []
    monkeypatch.setattr(mod, "_bounded_read", real_bounded)
    close_fault_armed = False
    close_target = None

    # --- actual late work at the final leaf release: the true final leaf
    # close moves monotonic time past the original end; cleanup is still
    # attempted and the usable release refuses at the identical end
    release_leaf = root / "declaration-late-release"
    release_leaf.write_bytes(_payload("declaration", 512))
    release_leaf.chmod(0o400)
    release_target = (release_leaf.stat().st_dev, release_leaf.stat().st_ino)
    release_armed = True
    open_events.clear()
    close_events.clear()
    release_advanced.clear()
    before3 = list(directory._pending)
    end = time.monotonic() + 10.0
    release_exc = fixed_refusal(lambda: mod.read("declaration", str(release_leaf), end))
    # The advance happened at the true final leaf close, so cleanup was
    # still attempted before the identical end was observed.
    assert release_advanced == [1]
    assert len(close_events) == len(open_events)
    # A clean owner: no pending reservation was retained.
    assert list(directory._pending) == before3
    # The refused completed payload is retained in no helper frame.
    assert _retained_payload_refs(release_exc) == []
    release_armed = False
    release_target = None
    clock.advance = 0.0

    # --- actual post-read rewalk interruption with a later separate true
    # leaf close interruption: the first interruption keeps its identity
    real_walk = mod._walk
    walk_calls = []
    first_kb = KeyboardInterrupt("first actual input interruption")
    later_exit = SystemExit(3)

    def interrupted_rewalk(slot, parts, end):
        walk_calls.append(1)
        if len(walk_calls) == 2:
            raise first_kb
        return real_walk(slot, parts, end)

    monkeypatch.setattr(mod, "_walk", interrupted_rewalk)
    close_fault_armed = True
    rewalk_leaf = root / "declaration-rewalk-interrupted"
    rewalk_leaf.write_bytes(_payload("declaration", 512))
    rewalk_leaf.chmod(0o400)
    close_target = (rewalk_leaf.stat().st_dev, rewalk_leaf.stat().st_ino)
    close_fault = later_exit
    open_events.clear()
    close_events.clear()
    subcase_faults.clear()
    before4 = list(directory._pending)
    caught2 = []
    try:
        mod.read("declaration", str(rewalk_leaf), time.monotonic() + 10.0)
    except KeyboardInterrupt as exc:
        caught2.append(exc)
    # The first actual after-read interruption survives the later true
    # leaf close interruption by identity.
    assert len(caught2) == 1
    assert caught2[0] is first_kb
    retained3 = [owner for owner in directory._pending if owner not in before4]
    assert len(retained3) == 1
    owner3 = retained3[0]
    assert len(subcase_faults) == 1
    assert subcase_faults[0] in owner3.unknown
    assert owner3.fds == set()
    # The faulted leaf instance was closed exactly once, no retry.
    assert close_events.count((subcase_faults[0], *close_target)) == 1
    with pytest.raises(OSError):
        os.fstat(subcase_faults[0])
    assert len(close_events) == len(open_events)
    # The after-read completed payload is retained in no helper frame.
    assert _retained_payload_refs(caught2[0]) == []

    # --- bounded after-release terminal observation: the actual leaf
    # close and every remaining known close complete first, then a
    # synthetic fault at the final clock observation is applied only
    # after the completed payload is cleared
    monkeypatch.setattr(mod, "_walk", real_walk)
    close_fault_armed = False
    close_target = None
    subcase_faults.clear()
    terminal_faults = (
        OSError("synthetic terminal clock fault"),
        KeyboardInterrupt("synthetic terminal clock interruption"),
    )
    for index, terminal_fault in enumerate(terminal_faults):
        terminal_leaf = root / ("declaration-terminal-" + str(index))
        terminal_leaf.write_bytes(_payload("declaration", 512))
        terminal_leaf.chmod(0o400)
        clock.terminal_target = (terminal_leaf.stat().st_dev,
                                 terminal_leaf.stat().st_ino)
        clock.terminal_fault = terminal_fault
        clock.terminal_armed = False
        clock.terminal_fired = 0
        open_events.clear()
        close_events.clear()
        before5 = list(directory._pending)
        caught3 = []
        try:
            mod.read("declaration", str(terminal_leaf), time.monotonic() + 10.0)
        except BaseException as exc:
            caught3.append(exc)
        # The fault fired once, at the final observation after the true
        # final leaf close and every remaining known close.
        assert clock.terminal_fired == 1
        assert len(caught3) == 1
        if type(terminal_fault) is KeyboardInterrupt:
            # The actual interruption keeps its identity unchanged.
            assert caught3[0] is terminal_fault
        else:
            # The ordinary fault takes the one fixed input-free
            # diagnostic.
            assert type(caught3[0]) is mod.InputFileError
            assert str(caught3[0]) == _MESSAGE
        # Cleanup was still attempted and completed: every opened
        # descriptor closed exactly once and no pending reservation was
        # retained.
        assert len(close_events) == len(open_events)
        assert list(directory._pending) == before5
        # The faulted terminal observation's completed payload is
        # retained in no helper frame.
        assert _retained_payload_refs(caught3[0]) == []
    clock.terminal_target = None
    clock.terminal_fault = None


@pytest.fixture
def serving_file(tmp_path, serving_declaration):  # noqa: F811
    parent = tmp_path / "approved-serving"
    parent.mkdir(mode=0o700)
    return parent / "operator.json", json.dumps(serving_declaration).encode("utf-8")


def _observe_serving_read(monkeypatch):
    observed = SimpleNamespace(owners=[], opens=[], closes=[], reads=[], ends=[])
    real_owner = mod._Owner
    real_open = os.open
    real_read = os.read
    real_close = os.close
    real_tick = mod._tick
    leaves = []

    def owner():
        value = real_owner()
        observed.owners.append(value)
        return value

    def opened(name, flags, *args, **kwargs):
        fd = real_open(name, flags, *args, **kwargs)
        observed.opens.append(fd)
        if _is_file_open(flags):
            leaves.append(fd)
        return fd

    def read(fd, size):
        payload = real_read(fd, size)
        if fd in leaves:
            observed.reads.append((size, len(payload)))
        return payload

    def close(fd):
        real_close(fd)
        observed.closes.append(fd)

    def tick(end):
        observed.ends.append(end)
        real_tick(end)

    monkeypatch.setattr(mod, "_Owner", owner)
    monkeypatch.setattr(os, "open", opened)
    monkeypatch.setattr(os, "read", read)
    monkeypatch.setattr(os, "close", close)
    monkeypatch.setattr(mod, "_tick", tick)
    observed.leaves = leaves
    return observed


def _assert_serving_release(observed, end, *, leaf_opens):
    assert len(observed.owners) == 1
    assert len(observed.leaves) == leaf_opens
    assert sorted(observed.opens) == sorted(observed.closes)
    assert not observed.owners[0].fds and not observed.owners[0].unknown
    assert all(seen is end for seen in observed.ends)


def _assert_serving_refusal(error):
    assert type(error) is mod.ServingDeclarationFileError
    assert str(error) == _SERVING_MESSAGE
    assert error.__cause__ is error.__context__ is None
    assert _retained_payload_refs(error) == []


@pytest.mark.parametrize("mode, exact_cap", [(0o600, False), (0o400, True)])
def test_serving_declaration_read_returns_exact_admissible_bytes(
    serving_file, monkeypatch, mode, exact_cap
):
    leaf, raw = serving_file
    if exact_cap:
        raw = raw.ljust(16_384)
    leaf.write_bytes(raw)
    leaf.chmod(mode)
    observed = _observe_serving_read(monkeypatch)
    end = time.monotonic() + 10.0

    returned = mod.read_serving_declaration(str(leaf), end)

    assert type(returned) is bytes and returned == raw
    assert type(serving.admit(returned)) is serving.OperatorInput
    assert observed.reads == [(len(raw), len(raw)), (1, 0)]
    assert observed.ends
    _assert_serving_release(observed, end, leaf_opens=1)


@pytest.mark.parametrize("control", ["empty", "over-cap", "other-mode", "unseen-kind"])
def test_serving_file_admission_refuses_before_a_leaf_open(
    serving_file, monkeypatch, control
):
    leaf, raw = serving_file
    payload = {"empty": b"", "over-cap": raw.ljust(16_385)}.get(control, raw)
    leaf.write_bytes(payload)
    leaf.chmod(0o644 if control == "other-mode" else 0o600)
    observed = _observe_serving_read(monkeypatch)
    end = time.monotonic() + 10.0

    if control == "unseen-kind":
        with pytest.raises(mod.InputFileError, match=f"^{_MESSAGE}$"):
            mod.read("serving_declaration", str(leaf), end)
        assert observed.opens == observed.reads == []
        return
    with pytest.raises(mod.ServingDeclarationFileError) as caught:
        mod.read_serving_declaration(str(leaf), end)
    _assert_serving_refusal(caught.value)
    assert observed.reads == []
    _assert_serving_release(observed, end, leaf_opens=0)


def test_serving_declaration_linked_identity_change_refuses_after_the_read(
    serving_file, monkeypatch
):
    leaf, raw = serving_file
    replacement = leaf.with_name("second-operator.json")
    for path in (leaf, replacement):
        path.write_bytes(raw)
        path.chmod(0o600)
    observed = _observe_serving_read(monkeypatch)
    end = time.monotonic() + 10.0
    real_stat = os.stat
    linked_inodes = []

    def linked(name, *args, **kwargs):
        is_leaf_probe = name == leaf.name and kwargs.get("follow_symlinks") is False
        if is_leaf_probe and linked_inodes:
            os.replace(replacement, leaf)
        found = real_stat(name, *args, **kwargs)
        if is_leaf_probe:
            linked_inodes.append((found.st_dev, found.st_ino))
        return found

    monkeypatch.setattr(os, "stat", linked)
    with pytest.raises(mod.ServingDeclarationFileError) as caught:
        mod.read_serving_declaration(str(leaf), end)
    _assert_serving_refusal(caught.value)
    assert len(linked_inodes) == 2 and linked_inodes[0] != linked_inodes[1]
    assert observed.reads == [(len(raw), len(raw)), (1, 0)]
    _assert_serving_release(observed, end, leaf_opens=1)


@pytest.mark.parametrize("case", ["cutoff", "ordinary-fault", "interruption"])
def test_serving_declaration_terminal_observation_preserves_cleanup(
    serving_file, monkeypatch, case
):
    leaf, raw = serving_file
    leaf.write_bytes(raw)
    leaf.chmod(0o600)
    observed = _observe_serving_read(monkeypatch)
    end = time.monotonic() + 10.0
    terminal = []
    fault = {
        "cutoff": None,
        "ordinary-fault": OSError("synthetic private clock detail"),
        "interruption": KeyboardInterrupt("synthetic terminal interruption"),
    }[case]

    def monotonic():
        if observed.leaves and len(observed.closes) == len(observed.opens):
            terminal.append(end)
            assert not observed.owners[0].fds and not observed.owners[0].unknown
            if fault is not None:
                raise fault
            return end
        return time.monotonic()

    monkeypatch.setattr(mod, "time", SimpleNamespace(monotonic=monotonic))
    expected_error = (
        KeyboardInterrupt if case == "interruption" else mod.ServingDeclarationFileError
    )
    with pytest.raises(expected_error) as caught:
        mod.read_serving_declaration(str(leaf), end)
    if case == "interruption":
        assert caught.value is fault
        assert _retained_payload_refs(caught.value) == []
    else:
        _assert_serving_refusal(caught.value)
    assert len(terminal) == 1 and terminal[0] is end
    assert observed.reads == [(len(raw), len(raw)), (1, 0)]
    _assert_serving_release(observed, end, leaf_opens=1)
