"""Supervise the two whole-file CI integration groups and verify their receipts."""

import hashlib
import json
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import tempfile
import time

_ROLES = ("collect", "0", "1")
_PYTEST_OVERRIDES = ("PYTEST_ADDOPTS", "PYTEST_PLUGINS", "PYTEST_DISABLE_PLUGIN_AUTOLOAD")
_MAX_SECONDS = 5400
_MAX_RECEIPT_BYTES = 128 * 1024 * 1024
_LOG_TAIL_BYTES = 4096
_NODE = re.compile(r"tests/integration/[^/\r\n\x00]+\.py")


class IntegrationFailure(RuntimeError):
    """The supervised integration invocation did not complete successfully."""


class _Terminated(KeyboardInterrupt):
    pass


def _unique_pairs(pairs):
    value = {}
    for key, part in pairs:
        if key in value:
            raise ValueError
        value[key] = part
    return value


def _read_receipt(path, role):
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        with os.fdopen(fd, "rb") as handle:
            found = os.fstat(handle.fileno())
            if not stat.S_ISREG(found.st_mode) or not 1 <= found.st_size <= _MAX_RECEIPT_BYTES:
                raise ValueError
            raw = handle.read(found.st_size + 1)
        if len(raw) != found.st_size:
            raise ValueError
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_pairs)
        if type(data) is not dict or set(data) != {"role", "all", "passed"}:
            raise ValueError
        if data["role"] != role or type(data["all"]) is not list:
            raise ValueError
        if type(data["passed"]) is not list:
            raise ValueError
        return data["all"], data["passed"]
    except (OSError, ValueError, RecursionError):
        raise IntegrationFailure(f"invalid receipt for {role}") from None


def _partition(nodes):
    files = []
    for node in nodes:
        if type(node) is not str:
            raise IntegrationFailure("invalid canonical node ID")
        path, marker, suffix = node.partition("::")
        if not marker or not suffix or not _NODE.fullmatch(path) or any(
            forbidden in suffix for forbidden in ("\r", "\n", "\0")
        ):
            raise IntegrationFailure("invalid canonical node ID")
        try:
            node.encode("utf-8")
        except UnicodeError:
            raise IntegrationFailure("invalid canonical node ID") from None
        files.append(path)
    if len(set(nodes)) != len(nodes):
        raise IntegrationFailure("duplicate canonical node ID")

    roles = {path: i % 2 for i, path in enumerate(sorted(set(files)))}
    groups = ([], [])
    for node, path in zip(nodes, files, strict=True):
        groups[roles[path]].append(node)
    if not all(groups):
        raise IntegrationFailure("empty execution group")
    return groups


def _remaining(end):
    left = end - time.monotonic()
    if left <= 0:
        raise IntegrationFailure("integration deadline expired")
    return left


def _start(worker, root, scratch, role, children, end):
    _remaining(end)
    directory = scratch / role
    directory.mkdir(mode=0o700)
    home = directory / "home"
    home.mkdir(mode=0o700)
    env = os.environ.copy()
    for key in _PYTEST_OVERRIDES:
        env.pop(key, None)
    env.update(
        HOME=str(home), TMPDIR=str(directory), XDG_CACHE_HOME=str(home / ".cache"),
        PYTHONDONTWRITEBYTECODE="1",
    )
    receipt = directory / "receipt.json"
    pending = []
    handlers = {}
    # Install ownership before honoring a signal received during Popen.
    try:
        for sig in (signal.SIGINT, signal.SIGTERM):
            handlers[sig] = signal.signal(sig, lambda number, frame: pending.append(number))
        with (directory / "worker.log").open("xb") as log:
            children[role] = subprocess.Popen(
                [sys.executable, "-B", str(worker), role, str(receipt)],
                cwd=root, env=env, stdin=subprocess.DEVNULL, stdout=log,
                stderr=subprocess.STDOUT, start_new_session=True,
            )
    finally:
        for sig, previous in handlers.items():
            signal.signal(sig, previous)
        if pending:
            if pending[0] == signal.SIGTERM:
                raise _Terminated
            raise KeyboardInterrupt
    return receipt


def _group_signal(child, sig):
    try:
        os.killpg(child.pid, sig)
    except ProcessLookupError:
        return False
    return True


def _wait(children, end):
    while children:
        left = _remaining(end)
        for role, child in tuple(children.items()):
            status = child.poll()
            if status is None:
                continue
            if _group_signal(child, 0):
                raise IntegrationFailure(f"worker {role} left a running process group")
            del children[role]
            if status != 0:
                raise IntegrationFailure(f"worker {role} exited with status {status}")
        if children:
            time.sleep(min(left, 0.05))


def _settle(children):
    # Defer further interrupts until the owned processes have been settled.
    signals = {signal.SIGINT, signal.SIGTERM}
    previous = signal.pthread_sigmask(signal.SIG_BLOCK, signals)
    try:
        groups = [child for child in children.values() if _group_signal(child, signal.SIGTERM)]
        end = time.monotonic() + 1
        while groups and time.monotonic() < end:
            for child in groups:
                child.poll()
            groups = [child for child in groups if _group_signal(child, 0)]
            if groups:
                time.sleep(0.01)
        for child in groups:
            _group_signal(child, signal.SIGKILL)
        end = time.monotonic() + 2
        for child in children.values():
            child.wait(timeout=max(0, end - time.monotonic()))
        while groups and time.monotonic() < end:
            groups = [child for child in groups if _group_signal(child, 0)]
            if groups:
                time.sleep(0.01)
        if groups:
            raise IntegrationFailure("worker process group did not settle")
    finally:
        signal.pthread_sigmask(signal.SIG_SETMASK, previous)


def _diagnostics(scratch):
    for role in _ROLES:
        try:
            fd = os.open(scratch / role / "worker.log",
                         os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
            with os.fdopen(fd, "rb") as handle:
                found = os.fstat(handle.fileno())
                if not stat.S_ISREG(found.st_mode):
                    continue
                handle.seek(max(0, found.st_size - _LOG_TAIL_BYTES))
                tail = handle.read(_LOG_TAIL_BYTES)
        except OSError:
            continue
        if tail:
            print(f"worker {role} log tail: {ascii(tail.decode('utf-8', 'replace'))}",
                  file=sys.stderr)


def _frame(role, nodes):
    digest = hashlib.sha256()
    for node in nodes:
        digest.update(node.encode("utf-8"))
        digest.update(b"\n")
    return f"ci-integration-v1 role={role} count={len(nodes)} sha256={digest.hexdigest()}"


def _run(worker, root, end):
    if any(os.environ.get(key) for key in _PYTEST_OVERRIDES):
        raise IntegrationFailure("inherited pytest overrides are refused")
    children = {}
    # Fixed short scratch paths keep Unix-domain socket fixtures within OS limits.
    with tempfile.TemporaryDirectory(prefix="ci-i-", dir="/tmp") as name:
        scratch = Path(name)
        try:
            receipt = _start(worker, root, scratch, "collect", children, end)
            _wait(children, end)
            nodes, passed = _read_receipt(receipt, "collect")
            if passed:
                raise IntegrationFailure("collector reported executed tests")
            groups = _partition(nodes)
            receipts = [
                _start(worker, root, scratch, role, children, end) for role in _ROLES[1:]
            ]
            _wait(children, end)
            for role, receipt, selected in zip(_ROLES[1:], receipts, groups, strict=True):
                collected, passed = _read_receipt(receipt, role)
                if collected != nodes or passed != selected:
                    raise IntegrationFailure(f"receipt inventory mismatch for {role}")
            frames = [_frame(role, ids) for role, ids in zip(_ROLES, (nodes, *groups), strict=True)]
        except BaseException as error:
            try:
                _settle(children)
            except (IntegrationFailure, OSError, subprocess.SubprocessError) as cleanup:
                error.add_note(f"worker cleanup failed: {ascii(str(cleanup))}")
                print(error.__notes__[-1], file=sys.stderr)
            finally:
                _diagnostics(scratch)
            raise
    _remaining(end)
    return frames


def _terminate(signum, frame):
    raise _Terminated


def main():
    end = time.monotonic() + _MAX_SECONDS
    if len(sys.argv) != 1:
        print("integration supervisor takes no arguments", file=sys.stderr)
        return 2
    previous = signal.signal(signal.SIGTERM, _terminate)
    try:
        worker = Path(__file__).resolve().with_name("ci_integration_worker.py")
        for frame in _run(worker, Path.cwd(), end):
            print(frame)
        print("ci-integration-v1 status=OK")
        return 0
    except _Terminated:
        return 128 + signal.SIGTERM
    except (IntegrationFailure, OSError, subprocess.SubprocessError) as error:
        print(f"integration supervisor failed: {ascii(str(error))}", file=sys.stderr)
        return 1
    finally:
        signal.signal(signal.SIGTERM, previous)


if __name__ == "__main__":
    sys.exit(main())
