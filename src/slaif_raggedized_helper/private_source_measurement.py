"""Measure explicitly approved local originals for a private import manifest.

The operator supplies the root and every source's metadata and approval.
Preparation reads only the named files and returns measured metadata. Keep
the result private. Source admission still verifies the original bytes at
import, and owns any store writes and subsequent use.
"""

import hashlib
import json
import os
from pathlib import Path
import stat

from .source_admission import (
    AdmissionError,
    MAX_ENTRIES,
    MAX_MANIFEST,
    MAX_ORIGINAL,
    MAX_RECORD,
    Revision,
    _changed,
    _check_links,
    _identity,
    _invalid_constant,
    _open_source,
    _unique,
    parse_manifest,
)

_FAILURE = "source preparation failed"


def _encode(value, *, ensure_ascii=False) -> bytes:
    return json.dumps(
        value, ensure_ascii=ensure_ascii, sort_keys=True, separators=(",", ":"), allow_nan=False,
    ).encode("utf-8")


def _draft(data):
    if type(data) is not bytes or len(data) > MAX_MANIFEST:
        raise ValueError
    document = json.loads(
        data.decode("utf-8"), object_pairs_hook=_unique, parse_constant=_invalid_constant,
    )
    if type(document) is not dict or document.keys() != {"schema_version", "sources"}:
        raise ValueError
    sources = document["sources"]
    if (
        type(sources) is not list or not 1 <= len(sources) <= MAX_ENTRIES
        or any(type(entry) is not dict or "size" in entry or "sha256" in entry for entry in sources)
    ):
        raise ValueError
    for entry in sources:
        entry.update(size=0, sha256="0" * 64)
    manifest = parse_manifest(_encode(document))
    if any(source.processing_approved is not True for source in manifest.sources):
        raise ValueError
    return manifest


def _close(fds, primary):
    for fd in fds:
        try:
            os.close(fd)
        except BaseException as error:
            if primary is None or (
                isinstance(primary, Exception) and not isinstance(error, Exception)
            ):
                primary = error
    return primary


def _measure(root_fd, path):
    fd, dirs, links = _open_source(root_fd, path, lambda _: None)
    failure = None
    try:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode) or not 0 <= before.st_size <= MAX_ORIGINAL:
            raise ValueError
        remaining = before.st_size
        digest = hashlib.sha256()
        while True:
            part = os.read(fd, min(65_536, remaining + 1))
            if not part:
                break
            if len(part) > remaining:
                raise ValueError
            remaining -= len(part)
            digest.update(part)
        _check_links(links)
        named = os.stat(path.rsplit("/", 1)[-1], dir_fd=dirs[-1], follow_symlinks=False)
        if remaining or _changed(before, os.fstat(fd)) or _changed(before, named):
            raise ValueError
        return before.st_size, digest.hexdigest()
    except BaseException as error:
        failure = error
        raise
    finally:
        close_failure = _close((fd, *reversed(dirs)), failure)
        if close_failure is not failure:
            raise close_failure


def prepare_manifest(root: str, data: bytes) -> bytes:
    """Return one compact import manifest, with no trailing newline or store access."""
    try:
        manifest = _draft(data)
        if type(root) is not str or not root:
            raise ValueError
        # A trailing slash must not make a symlink the root's parent component.
        root_path = Path(root)
        root_fd = os.open(root_path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        failure = None
        try:
            held = os.fstat(root_fd)
            entries = []
            for source in manifest.sources:
                size, digest = _measure(root_fd, source.relative_path)
                fields = source.model_dump(mode="json", exclude_unset=True)
                entries.append(fields | {"size": size, "sha256": digest})
            named = os.stat(root_path, follow_symlinks=False)
            if not stat.S_ISDIR(named.st_mode) or (held.st_dev, held.st_ino) != (
                named.st_dev, named.st_ino,
            ):
                raise ValueError
        except BaseException as error:
            failure = error
            raise
        finally:
            close_failure = _close((root_fd,), failure)
            if close_failure is not failure:
                raise close_failure
        output = {"schema_version": 1, "sources": entries}
        encoded = _encode(output)
        if len(encoded) + 1 > MAX_MANIFEST:
            raise ValueError
        checked = parse_manifest(encoded)
        if checked.model_dump(mode="json", exclude_unset=True) != output:
            raise ValueError
        for source in checked.sources:
            revision = Revision(
                schema_version=1, revision_id=_identity(source), source=source, blob=source.sha256,
            )
            if len(_encode(revision.model_dump(), ensure_ascii=True)) > MAX_RECORD:
                raise ValueError
        return encoded
    except Exception:
        pass
    raise AdmissionError(_FAILURE) from None
