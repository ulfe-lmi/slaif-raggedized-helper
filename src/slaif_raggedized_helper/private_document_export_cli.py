"""Install one private candidate job batch from a pinned, ordered export."""

from hashlib import sha256
import json
import os
import re
from time import monotonic

from . import private_evaluate_input_file as checked_file
from . import private_online_serving_job_batch_file as batch_file
from . import private_online_serving_job_inputs as job_inputs
from . import private_report_publication as publication
from .private_policy_capture import _root_path_ok

_HELP = "usage: raggedized document export --input PATH --input-sha256 HEX"
_REFUSED = '{"schema":1,"status":"export_refused"}'
_DIGEST = re.compile(r"[0-9a-f]{64}")
_JOBS = "jobs.json"
_LEAVES = ("plan", "declaration")
_INPUT_CAP = 1024**2
_MAX_ROWS = 128


class _Refused(ValueError):
    def __init__(self):
        super().__init__("private document export refused")


def _prepare(path, pin, end):
    from .private_document_export import PreparedDocumentExport, prepare_document_export

    result = prepare_document_export(path, pin, end=end)
    if type(result) is not PreparedDocumentExport:
        raise _Refused()
    return result


def _fields(result):
    return (
        result.directory, result.directory_identity, result.files,
        result.jobs_bytes, result.jobs_sha256,
    )


def _admit(result, end):
    directory, identity, files, jobs, digest = _fields(result)
    if (
        not _root_path_ok(directory) or not _root_path_ok(f"{directory}/{_JOBS}")
        or type(identity) is not tuple or len(identity) != 2
        or any(type(value) is not int or value < 0 for value in identity)
        or type(files) is not tuple or not 2 <= len(files) <= 2 * _MAX_ROWS
        or len(files) % 2
        or type(jobs) is not bytes or not 1 <= len(jobs) <= batch_file._MAX_BYTES
        or type(digest) is not str or _DIGEST.fullmatch(digest) is None
        or sha256(jobs).hexdigest() != digest
    ):
        raise _Refused()
    references = batch_file._decode(jobs)
    job_inputs._admit_references(references)
    if len(references) * 2 != len(files):
        raise _Refused()
    for index, reference in enumerate(references, 1):
        for offset, kind in enumerate(_LEAVES):
            publication._tick(end)
            leaf = files[(index - 1) * 2 + offset]
            name = f"{kind}-{index:03d}.json"
            if not _root_path_ok(f"{directory}/{name}"):
                raise _Refused()
            if (
                type(leaf) is not tuple or len(leaf) != 2
                or type(leaf[0]) is not str or leaf[0] != name
                or type(leaf[1]) is not bytes
                or not 1 <= len(leaf[1]) <= checked_file._KIND_CAPS[kind]
            ):
                raise _Refused()
            if kind == "plan" and sha256(leaf[1]).hexdigest() != reference.plan_sha256:
                raise _Refused()
            if kind == "declaration" and reference.declaration_path != f"{directory}/{name}":
                raise _Refused()
    publication._tick(end)
    return references


def _read_input(path, pin, end):
    raw = checked_file._read_checked(path, end, _INPUT_CAP, _Refused)
    if sha256(raw).hexdigest() != pin:
        raise _Refused()
    publication._tick(end)


def _place_files(owner, initial, fresh, end):
    directory, identity, files, jobs, digest = _fields(initial)
    references = _admit(initial, end)
    parts = publication._bounded_parts(directory)
    slot = checked_file._Slot(owner)
    slot.root = publication._walk(slot, parts, end)
    signatures = {}

    def check_directory():
        st = os.fstat(slot.root)
        if (st.st_dev, st.st_ino) != identity or os.getuid() != os.geteuid():
            raise _Refused()
        publication._namespace(slot, parts, end)
        seen = set()
        with os.scandir(slot.root) as entries:
            for entry in entries:
                publication._tick(end)
                if entry.name not in signatures:
                    raise _Refused()
                seen.add(entry.name)
        if seen != signatures.keys():
            raise _Refused()
        publication._tick(end)

    def signature(name, data):
        st = os.stat(name, dir_fd=slot.root, follow_symlinks=False)
        if not publication._file_ok(st, len(data), 1):
            raise _Refused()
        return publication._file_signature(st)

    def check_leaf(name, data):
        before = signatures[name]
        if signature(name, data) != before:
            raise _Refused()
        raw = checked_file._read_checked(f"{directory}/{name}", end, len(data), _Refused)
        if raw != data or signature(name, data) != before:
            raise _Refused()

    def place(name, data):
        check_directory()
        outcome = publication._transact(
            parts, name, data, end, error=lambda *_: _Refused(),
            note="private document export file cleanup pending",
        )
        if outcome is not publication.Outcome.PUBLISHED:
            raise _Refused()
        signatures[name] = signature(name, data)
        check_directory()
        check_leaf(name, data)

    for name, data in files:
        place(name, data)
    snapshot = directory, identity, files, jobs, digest
    verified = fresh()
    if verified != initial or _fields(verified) != snapshot or _fields(initial) != snapshot:
        raise _Refused()
    check_directory()
    for name, data in files:
        check_leaf(name, data)
    place(_JOBS, jobs)
    readback = batch_file.read_approved_serving_job_batch(f"{directory}/{_JOBS}", digest, end)
    if readback != references:
        raise _Refused()
    for name, data in files:
        if signature(name, data) != signatures[name]:
            raise _Refused()
    if signature(_JOBS, jobs) != signatures[_JOBS]:
        raise _Refused()
    check_directory()
    return len(references), digest


def _export(path, pin, end):
    def prepare():
        _read_input(path, pin, end)
        return _prepare(path, pin, end)

    owner = checked_file._Owner()
    error = result = None
    try:
        result = _place_files(owner, prepare(), prepare, end)
    except BaseException as exc:
        error = exc
    try:
        cleanup = owner.cleanup()
    except BaseException as exc:
        cleanup = exc
    if cleanup is not None and (
        error is None or isinstance(error, Exception) and not isinstance(cleanup, Exception)
    ):
        error = cleanup
    if error is not None:
        raise error
    if owner.fds or owner.unknown:
        raise _Refused()
    publication._tick(end)
    return result


def main(args: list[str]) -> int:
    if args in (["--help"], ["-h"]):
        print(_HELP)
        return 0
    try:
        end = monotonic() + 30.0
        if len(args) != 4 or set(args[::2]) != {"--input", "--input-sha256"}:
            raise _Refused()
        options = dict(zip(args[::2], args[1::2], strict=True))
        path, pin = options["--input"], options["--input-sha256"]
        if not _root_path_ok(path) or _DIGEST.fullmatch(pin) is None:
            raise _Refused()
        rows, digest = _export(path, pin, end)
        publication._tick(end)
    except Exception:
        print(_REFUSED)
        return 2
    print(json.dumps(
        {"schema": 1, "status": "PREPARED", "rows": rows, "batch_sha256": digest},
        sort_keys=True, ensure_ascii=True, separators=(",", ":"),
    ))
    return 0
