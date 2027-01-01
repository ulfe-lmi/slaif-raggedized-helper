"""Append-only attempt facts for one supervised page preparation.

The operator supplies a dedicated, existing 0700 local directory and keeps its
path and namespace stable across processes and restarts. An exclusive claim
precedes any possible dispatch. Unresolved or uncertain facts require manual
reconciliation. The Derived Store owns the retained bytes, and any retention
remains provisional pending separate human review.
"""

from dataclasses import dataclass
import json
import os
import re
from typing import cast

from .private_evaluate_input_file import _Slot, _admit, _bounded_read, _leaf_ok
from .private_report_publication import _file_signature, _identity, _tick, _walk
from .raw_snapshot_directory import _FILE, _Owner
from .schema import CompletionOutcome, UsageMetrics

__all__ = ("PageAttempt", "claim_page", "record_result", "record_manifest")

_FAILURE = "private page attempt refused"
_KEY = re.compile(r"sha256:[0-9a-f]{64}")
_REQUEST = re.compile(r"[0-9a-f]{32}")
_MANIFEST = re.compile(r"[0-9a-f]{64}")
_WRITE = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC
_MAX_RECORD = 2048
_MAX_COUNTER_BITS = 430  # Matches the retained observation metadata bound.


@dataclass(frozen=True, slots=True, repr=False)
class PageAttempt:
    created: bool
    request_id: str
    outcome: CompletionOutcome | None
    usage: UsageMetrics | None
    manifest_id: str | None

    def __repr__(self) -> str:
        return "PageAttempt(<redacted>)"


def _encode(value: dict) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def _usage(value: dict | None) -> UsageMetrics | None:
    if value is None:
        return None
    if (
        type(value) is not dict or value.keys() != UsageMetrics.model_fields.keys()
        or any(
            item is not None
            and (type(item) is not int or item < 0 or item.bit_length() > _MAX_COUNTER_BITS)
            for item in value.values()
        )
    ):
        raise ValueError
    return UsageMetrics.model_validate(value, strict=True)


def _probe(parent, name, end):
    _tick(end)
    try:
        return os.stat(name, dir_fd=parent, follow_symlinks=False)
    except FileNotFoundError:
        return None


def _read(owner, parent, name, end):
    observed = _probe(parent, name, end)
    if observed is None:
        return None
    _leaf_ok(observed, _MAX_RECORD)
    expected = _file_signature(observed)
    _tick(end)
    fd = owner.open(name, _FILE, parent=parent)
    if _file_signature(os.fstat(fd)) != expected:
        raise ValueError
    raw = _bounded_read(fd, observed.st_size, end)
    if (
        _file_signature(os.fstat(fd)) != expected
        or _file_signature(os.stat(name, dir_fd=parent, follow_symlinks=False)) != expected
    ):
        raise ValueError
    owner.close(fd)
    value = json.loads(raw)
    if type(value) is not dict or _encode(value) != raw:
        raise ValueError
    return value


def _request_matches(record, key, required, request_id=None):
    if (
        record.keys() != required | {"version", "key", "request_id"}
        or type(record["version"]) is not int or record["version"] != 1
        or type(record["key"]) is not str or record["key"] != key
        or type(record["request_id"]) is not str or not _REQUEST.fullmatch(record["request_id"])
        or (request_id is not None and record["request_id"] != request_id)
    ):
        raise ValueError
    return record["request_id"]


def _state(owner, parent, key, names, end):
    claim_name, result_name, manifest_name = names
    claim = _read(owner, parent, claim_name, end)
    if claim is None:
        if (
            _probe(parent, result_name, end) is not None
            or _probe(parent, manifest_name, end) is not None
        ):
            raise ValueError
        return None
    request_id = _request_matches(claim, key, set())
    result = _read(owner, parent, result_name, end)
    outcome = usage = manifest_id = None
    if result is not None:
        _request_matches(result, key, {"outcome", "usage"}, request_id)
        if type(result["outcome"]) is not str:
            raise ValueError
        outcome = CompletionOutcome(result["outcome"])
        usage = _usage(result["usage"])
    manifest = _read(owner, parent, manifest_name, end)
    if manifest is not None:
        _request_matches(manifest, key, {"manifest_id"}, request_id)
        manifest_id = manifest["manifest_id"]
        if (
            outcome is not CompletionOutcome.TERMINAL
            or type(manifest_id) is not str or not _MANIFEST.fullmatch(manifest_id)
        ):
            raise ValueError
    return PageAttempt(False, request_id, outcome, usage, manifest_id)


def _publish(owner, parent, name, record, end, *, competing_claim=False):
    data = _encode(record)
    if len(data) > _MAX_RECORD:
        raise ValueError
    _tick(end)
    try:
        fd = os.open(name, _WRITE, 0o400, dir_fd=parent)
    except FileExistsError:
        if competing_claim:
            return False
        raise
    owner.fds.add(fd)
    _tick(end)
    if os.write(fd, data) != len(data):
        raise ValueError
    _tick(end)
    os.fsync(fd)
    _tick(end)
    written = os.fstat(fd)
    _leaf_ok(written, _MAX_RECORD)
    if (
        written.st_size != len(data)
        or _file_signature(os.stat(name, dir_fd=parent, follow_symlinks=False))
        != _file_signature(written)
    ):
        raise ValueError
    owner.close(fd)
    _tick(end)
    os.fsync(parent)
    return True


def _operate(root, key, request_id, end, kind, *, outcome=None, usage=None, manifest_id=None):
    owner = _Owner()
    error = result = None
    try:
        _admit(root, end)
        if (
            os.getuid() != os.geteuid()
            or type(key) is not str or not _KEY.fullmatch(key)
            or type(request_id) is not str or not _REQUEST.fullmatch(request_id)
        ):
            raise ValueError
        record = {"version": 1, "key": key, "request_id": request_id}
        if kind == "result":
            if type(outcome) is not CompletionOutcome or (
                usage is not None and type(usage) is not UsageMetrics
            ):
                raise ValueError
            checked = _usage(None if usage is None else vars(usage))
            record.update(outcome=outcome.value, usage=None if checked is None else vars(checked))
        if kind == "manifest":
            if type(manifest_id) is not str or not _MANIFEST.fullmatch(manifest_id):
                raise ValueError
            record["manifest_id"] = manifest_id

        parts = root[1:].split("/")
        slot = _Slot(owner)
        parent = _walk(slot, parts, end)
        identity = _identity(os.fstat(parent))
        names = tuple(f"{key[7:]}.{step}.json" for step in ("claim", "result", "manifest"))
        state = _state(owner, parent, key, names, end)
        if kind == "claim":
            if state is None and _publish(
                owner, parent, names[0], record, end, competing_claim=True,
            ):
                result = PageAttempt(True, request_id, None, None, None)
            else:
                result = state if state is not None else _state(owner, parent, key, names, end)
                if result is None:
                    raise ValueError
        else:
            if state is None or state.request_id != request_id:
                raise ValueError
            if kind == "result" and state.outcome is None:
                _publish(owner, parent, names[1], record, end)
            elif (
                kind == "manifest" and state.outcome is CompletionOutcome.TERMINAL
                and state.manifest_id is None
            ):
                _publish(owner, parent, names[2], record, end)
            else:
                raise ValueError
        rewalked = _walk(slot, parts, end)
        if _identity(os.fstat(rewalked)) != identity or _identity(os.fstat(parent)) != identity:
            raise ValueError
    except BaseException as exc:
        error = exc
    cleanup = owner.cleanup()
    if cleanup is not None and (
        error is None or (isinstance(error, Exception) and not isinstance(cleanup, Exception))
    ):
        error = cleanup
    if error is None and not owner.fds and not owner.unknown:
        try:
            _tick(end)
            return result
        except Exception:
            pass
    if error is not None and not isinstance(error, Exception):
        raise error
    raise ValueError(_FAILURE) from None


def claim_page(root: str, key: str, request_id: str, *, end: float) -> PageAttempt:
    """Claim the page once or observe the original request's recorded facts."""
    return cast(PageAttempt, _operate(root, key, request_id, end, "claim"))


def record_result(
    root: str, key: str, request_id: str, outcome: CompletionOutcome, usage: UsageMetrics | None,
    *, end: float,
) -> None:
    """Append the original request's attributed outcome and measured usage once."""
    _operate(root, key, request_id, end, "result", outcome=outcome, usage=usage)


def record_manifest(root: str, key: str, request_id: str, manifest_id: str, *, end: float) -> None:
    """Append the provisional manifest locator for an attributed terminal result."""
    _operate(root, key, request_id, end, "manifest", manifest_id=manifest_id)
