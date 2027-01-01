"""Filesystem witnesses for durable, append-only supervised page attempts."""

from dataclasses import FrozenInstanceError
import json
import os
from pathlib import Path
import socket
from stat import S_ISDIR, S_IMODE
import subprocess
import sys
from time import monotonic

import pytest

from slaif_raggedized_helper import private_page_attempt as attempt
from slaif_raggedized_helper.schema import CompletionOutcome, UsageMetrics

_KEY = "sha256:" + "a" * 64
_REQUEST = "b" * 32
_OTHER = "c" * 32
_MANIFEST = "d" * 64

_READER = """
import json
import sys
from time import monotonic
from slaif_raggedized_helper.private_page_attempt import claim_page

try:
    result = claim_page(*sys.argv[1:], end=monotonic() + 10.0)
except ValueError:
    print("null")
else:
    print(json.dumps([
        result.created, result.request_id, result.outcome,
        result.usage.model_dump() if result.usage is not None else None,
        result.manifest_id,
    ]))
"""


@pytest.fixture
def ledger(tmp_path):
    root = tmp_path / "attempts"
    root.mkdir(mode=0o700)
    return str(root)


def _end():
    return monotonic() + 10.0


def _path(root, fact):
    return Path(root) / f"{_KEY[7:]}.{fact}.json"


def _claim(root, request_id=_REQUEST):
    return attempt.claim_page(root, _KEY, request_id, end=_end())


def _result(root, outcome=CompletionOutcome.TERMINAL, usage=None, request_id=_REQUEST):
    return attempt.record_result(root, _KEY, request_id, outcome, usage, end=_end())


def _manifest(root, request_id=_REQUEST):
    return attempt.record_manifest(root, _KEY, request_id, _MANIFEST, end=_end())


def _refused(callback, *args, **kwargs):
    with pytest.raises(ValueError, match=r"^private page attempt refused$") as caught:
        callback(*args, **kwargs)
    assert caught.value.__cause__ is caught.value.__context__ is None


def _reader_args(root, request_id):
    return [sys.executable, "-B", "-c", _READER, root, _KEY, request_id]


def _write(path, raw):
    path.write_bytes(raw)
    path.chmod(0o400)


def test_claimed_result_and_manifest_survive_restart(ledger, monkeypatch):
    fsync = os.fsync
    flushes = []

    def flush(fd):
        flushes.append(S_ISDIR(os.fstat(fd).st_mode))
        fsync(fd)

    monkeypatch.setattr(attempt.os, "fsync", flush)
    first = _claim(ledger)
    assert (first.created, first.request_id, first.outcome, first.usage, first.manifest_id) == (
        True, _REQUEST, None, None, None,
    )
    assert flushes == [False, True]
    with pytest.raises(FrozenInstanceError):
        first.created = False
    assert _REQUEST not in repr(first)

    usage = UsageMetrics(input_tokens=0, output_tokens=None, prefill_tokens=17)
    assert _result(ledger, usage=usage) is None
    completed = _claim(ledger, _OTHER)
    assert completed.usage == usage and completed.usage is not usage
    assert completed.outcome is CompletionOutcome.TERMINAL and completed.manifest_id is None
    assert _manifest(ledger) is None
    assert flushes == [False, True] * 3

    process = subprocess.run(
        _reader_args(ledger, _OTHER), check=True, capture_output=True, timeout=15,
    )
    assert json.loads(process.stdout) == [
        False, _REQUEST, "terminal", usage.model_dump(), _MANIFEST,
    ]
    files = set(Path(ledger).iterdir())
    assert files == {_path(ledger, fact) for fact in ("claim", "result", "manifest")}
    assert all(S_IMODE(path.stat().st_mode) == 0o400 for path in files)


def test_competing_process_claims_yield_one_winner(ledger, tmp_path):
    paths = [tmp_path / f"worker-{index}.json" for index in range(4)]
    requests = [f"{index:032x}" for index in range(4)]
    processes = []
    for path, request_id in zip(paths, requests, strict=True):
        with path.open("wb") as stream:
            processes.append(subprocess.Popen(_reader_args(ledger, request_id), stdout=stream))
    for process in processes:
        assert process.wait(timeout=15) == 0
    outcomes = [json.loads(path.read_bytes()) for path in paths]
    winner, = [result for result in outcomes if result is not None and result[0]]
    assert winner[1] in requests and winner[2:] == [None, None, None]
    assert all(
        result is None or result is winner or result == [False, winner[1], None, None, None]
        for result in outcomes
    )
    assert _claim(ledger, _OTHER).request_id == winner[1]
    assert len(tuple(Path(ledger).iterdir())) == 1


@pytest.mark.parametrize("outcome", [
    CompletionOutcome.REFUSAL, CompletionOutcome.FAILED, CompletionOutcome.INCOMPLETE,
    CompletionOutcome.UNKNOWN_COMPLETION,
])
def test_unsuccessful_outcome_is_retained_and_never_promoted(ledger, outcome):
    _claim(ledger)
    _result(ledger, outcome)
    _refused(_manifest, ledger)
    recorded = _claim(ledger, _OTHER)
    assert not recorded.created and recorded.request_id == _REQUEST
    assert recorded.outcome is outcome and recorded.usage is recorded.manifest_id is None


def test_facts_require_an_existing_matching_request_and_cannot_be_overwritten(ledger):
    _refused(_result, ledger)
    _refused(_manifest, ledger)
    _claim(ledger)
    _refused(_manifest, ledger)
    _refused(_result, ledger, request_id=_OTHER)
    _result(ledger)
    _refused(_result, ledger, CompletionOutcome.FAILED)
    _refused(_manifest, ledger, request_id=_OTHER)
    _manifest(ledger)
    _refused(_manifest, ledger)
    assert _claim(ledger).manifest_id == _MANIFEST


@pytest.mark.parametrize("case", [
    "orphan-result", "orphan-manifest", "empty-claim", "noncanonical", "oversize", "wrong-key",
    "wrong-request", "manifest-without-result", "linked", "symlink", "socket", "public-root",
    "ancestor-link",
])
def test_untrusted_or_incomplete_state_stays_closed(ledger, tmp_path, monkeypatch, case):
    claim = _path(ledger, "claim")
    bare = {"version": 1, "key": _KEY, "request_id": _REQUEST}
    raw = json.dumps(bare, sort_keys=True, separators=(",", ":")).encode()
    if case.startswith("orphan-"):
        _write(_path(ledger, case.removeprefix("orphan-")), b"{}")
    elif case == "empty-claim":
        _write(claim, b"")
    elif case == "noncanonical":
        _write(claim, raw + b"\n")
    elif case == "oversize":
        _write(claim, b"x" * 2049)
    elif case == "wrong-key":
        _write(claim, raw.replace(b"a" * 64, b"f" * 64))
    elif case == "wrong-request":
        _claim(ledger)
        _result(ledger)
        result = _path(ledger, "result")
        updated = result.read_bytes().replace(_REQUEST.encode(), _OTHER.encode())
        result.chmod(0o600)
        _write(result, updated)
    elif case == "manifest-without-result":
        _claim(ledger)
        _write(_path(ledger, "manifest"), b"{}")
    elif case == "linked":
        _write(claim, raw)
        os.link(claim, tmp_path / "alias")
    elif case == "symlink":
        target = tmp_path / "target"
        _write(target, raw)
        claim.symlink_to(target)
    elif case == "socket":
        cls_open = attempt._Owner.open

        def open_checked(owner, path, flags, *, parent=None):
            assert path != claim.name
            return cls_open(owner, path, flags, parent=parent)

        monkeypatch.setattr(attempt._Owner, "open", open_checked)
        with socket.socket(socket.AF_UNIX) as endpoint:
            # Use a short relative socket name under the exact private directory.
            monkeypatch.chdir(ledger)
            endpoint.bind(claim.name)
            _refused(_claim, ledger)
        return
    elif case == "public-root":
        Path(ledger).chmod(0o750)
    else:
        alias = tmp_path / "directory-link"
        alias.symlink_to(ledger)
        _refused(_claim, str(alias))
        assert not claim.exists()
        return
    before = sorted(path.name for path in Path(ledger).iterdir())
    _refused(_claim, ledger)
    assert sorted(path.name for path in Path(ledger).iterdir()) == before


@pytest.mark.parametrize(("field", "value"), [
    ("key", "a" * 64), ("key", "sha256:" + "A" * 64), ("key", 1),
    ("request_id", "x" * 32), ("request_id", "a" * 33), ("request_id", True),
    ("end", 1), ("end", float("inf")), ("end", float("nan")), ("end", 0.0),
    ("end", "future"), ("root", "relative/path"), ("root", None),
])
def test_invalid_claim_scalars_do_not_create_state(ledger, field, value):
    values = dict(root=ledger, key=_KEY, request_id=_REQUEST, end=_end())
    values[field] = value
    _refused(attempt.claim_page, **values)
    assert list(Path(ledger).iterdir()) == []


@pytest.mark.parametrize("value", [True, -1, 1 << 430])
def test_untrusted_counter_values_cannot_be_recorded(ledger, value):
    _claim(ledger)
    invalid = UsageMetrics.model_construct(input_tokens=value)
    _refused(_result, ledger, usage=invalid)
    _refused(_result, ledger, "terminal")
    assert _claim(ledger).outcome is None
    _result(ledger, usage=UsageMetrics(input_tokens=0))
    _refused(attempt.record_manifest, ledger, _KEY, _REQUEST, "A" * 64, end=_end())
    assert _claim(ledger).manifest_id is None


@pytest.mark.parametrize("fault", ["write", "file-flush", "directory-flush", "interrupt", "late"])
def test_failed_claim_never_releases_new_work_on_reopen(ledger, monkeypatch, fault):
    interruption = KeyboardInterrupt("synthetic interrupted attempt claim")
    real_write, real_fsync = os.write, os.fsync
    end = _end()
    descriptors = []

    def write(fd, data):
        descriptors.append(fd)
        if fault == "write":
            return real_write(fd, data[:5])
        if fault == "interrupt":
            raise interruption
        return real_write(fd, data)

    def crossed(passed):
        assert passed is end
        raise ValueError

    def sync(fd):
        directory = S_ISDIR(os.fstat(fd).st_mode)
        descriptors.append(fd)
        if fault == ("directory-flush" if directory else "file-flush"):
            raise OSError("synthetic ledger flush failure")
        real_fsync(fd)
        if fault == "late" and directory:
            patch.setattr(attempt, "_tick", crossed)

    with monkeypatch.context() as patch:
        patch.setattr(attempt.os, "write", write)
        patch.setattr(attempt.os, "fsync", sync)
        if fault == "interrupt":
            with pytest.raises(KeyboardInterrupt) as caught:
                attempt.claim_page(ledger, _KEY, _REQUEST, end=end)
            assert caught.value is interruption
        else:
            _refused(attempt.claim_page, ledger, _KEY, _REQUEST, end=end)
    for fd in set(descriptors):
        with pytest.raises(OSError):
            os.fstat(fd)
    if fault in ("write", "interrupt"):
        _refused(_claim, ledger, _OTHER)
    else:
        observed = _claim(ledger, _OTHER)
        assert not observed.created and observed.request_id == _REQUEST
        assert observed.outcome is observed.manifest_id is None
