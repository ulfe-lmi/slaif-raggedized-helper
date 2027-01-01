"""Verify caller-approved local classifier files before a separate framework load.

The caller supplies the independent config pin and keeps the approved directory and
its path immutable through later loading. Descriptor and path checks observe a snapshot.
This operation verifies the two pinned byte streams and the classifier config contract.
Tensor headers, learned head, tokenizer, runtime, license and readiness require
separate evidence. The operation performs no loading, device work or model calls.
"""

import hashlib
import math
import os
import time
from collections.abc import Callable, Iterator
from concurrent.futures import CancelledError
from contextlib import contextmanager, suppress
from dataclasses import dataclass, field
from typing import NoReturn

from . import embedding_artifacts as filesystem
from .schema import ModelLock

_MODEL = "BAAI/bge-reranker-v2-m3"
_CONFIG = "config.json"
_WEIGHTS = "model.safetensors"
_CHUNK_SIZE = 65536
_MAX_CONFIG_SIZE = 65536
_MAX_WEIGHTS_SIZE = 4 * 1024**3
_DIRECTORY_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


class RerankArtifactRefused(ValueError):
    """The verifier could not establish the requested artifact identity."""


@dataclass(frozen=True, slots=True)
class VerifiedRerankArtifacts:
    """Private identity with a representation that omits all supplied values."""

    directory: str = field(repr=False)
    revision: str = field(repr=False)
    artifact_sha256: str = field(repr=False)
    config_sha256: str = field(repr=False)
    config_size: int = field(repr=False)
    weights_size: int = field(repr=False)

    @property
    def model_fingerprint(self) -> str:
        """Return the existing model wire identity, derived from the weights pin."""
        return "sha256:" + self.artifact_sha256


def _fail() -> NoReturn:
    raise RerankArtifactRefused("reranker artifact verification refused") from None


@contextmanager
def _close_after(fd: int) -> Iterator[int]:
    try:
        yield fd
    except BaseException:
        # Keep the original failure or interruption if cleanup also fails.
        with suppress(Exception):
            os.close(fd)
        raise
    else:
        os.close(fd)


def _open_directory(parts: list[str], check_end: Callable[[], None]) -> int:
    check_end()
    fd = os.open("/", _DIRECTORY_FLAGS)
    try:
        for part in parts:
            check_end()
            parent = fd
            fd = os.open(part, _DIRECTORY_FLAGS, dir_fd=parent)
            os.close(parent)
        check_end()
        filesystem._secure(os.fstat(fd), True)
        return fd
    except BaseException:
        with suppress(Exception):
            os.close(fd)
        raise


def _check_entries(directory: int, check_end: Callable[[], None]) -> None:
    check_end()
    remaining = {_CONFIG, _WEIGHTS}
    with os.scandir(directory) as entries:
        for entry in entries:
            check_end()
            if entry.name not in remaining:
                _fail()
            remaining.remove(entry.name)
    if remaining:
        _fail()
    check_end()


def _check_file(info: os.stat_result, size_limit: int) -> None:
    filesystem._secure(info, False)
    if info.st_nlink != 1 or not 1 <= info.st_size <= size_limit:
        _fail()


@contextmanager
def _open_file(
    directory: int, name: str, size_limit: int, check_end: Callable[[], None]
) -> Iterator[tuple[int, os.stat_result]]:
    check_end()
    named = os.stat(name, dir_fd=directory, follow_symlinks=False)
    _check_file(named, size_limit)
    check_end()
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with _close_after(os.open(name, flags, dir_fd=directory)) as fd:
        opened = os.fstat(fd)
        _check_file(opened, size_limit)
        if filesystem._signature(opened) != filesystem._signature(named):
            _fail()
        yield fd, opened


def _read_file(
    fd: int, size: int, expected: str, check_end: Callable[[], None], *, keep: bool
) -> bytearray:
    digest = hashlib.sha256()
    data = bytearray()
    count = 0
    while True:
        check_end()
        chunk = os.read(fd, min(_CHUNK_SIZE, size - count + 1))
        if not chunk:
            break
        count += len(chunk)
        if count > size:
            _fail()
        digest.update(chunk)
        if keep:
            data.extend(chunk)
    check_end()
    if count != size or digest.hexdigest() != expected:
        _fail()
    return data


def _check_config(data: bytearray) -> None:
    config = filesystem._json(data)
    filesystem._safe_json(config)
    if (
        type(config) is not dict
        or "custom_pipelines" in config
        or config.get("architectures") != ["XLMRobertaForSequenceClassification"]
        or config.get("model_type") != "xlm-roberta"
        or config.get("id2label") != {"0": "LABEL_0"}
        or config.get("label2id") != {"LABEL_0": 0}
        or type(config["label2id"]["LABEL_0"]) is not int
    ):
        _fail()
    integers = {"vocab_size": 250002, "pad_token_id": 1, "max_position_embeddings": 8194}
    if "num_labels" in config:
        integers["num_labels"] = 1
    for name, expected in integers.items():
        value = config.get(name)
        if type(value) is not int or value != expected:
            _fail()


def _check_file_identity(
    directory: int, name: str, file: tuple[int, os.stat_result], check_end: Callable[[], None]
) -> None:
    check_end()
    fd, original = file
    signature = filesystem._signature(original)
    named = os.stat(name, dir_fd=directory, follow_symlinks=False)
    held = os.fstat(fd)
    if any(
        info.st_nlink != 1 or filesystem._signature(info) != signature for info in (named, held)
    ):
        _fail()


def _verify_files(
    parts: list[str], artifact_sha256: str, config_sha256: str, check_end: Callable[[], None]
) -> tuple[int, int]:
    with _close_after(_open_directory(parts, check_end)) as directory:
        original = filesystem._signature(os.fstat(directory))
        _check_entries(directory, check_end)
        with (
            _open_file(directory, _CONFIG, _MAX_CONFIG_SIZE, check_end) as config,
            _open_file(directory, _WEIGHTS, _MAX_WEIGHTS_SIZE, check_end) as weights,
        ):
            config_size, weights_size = config[1].st_size, weights[1].st_size
            _check_config(_read_file(config[0], config_size, config_sha256, check_end, keep=True))
            _read_file(weights[0], weights_size, artifact_sha256, check_end, keep=False)
            with _close_after(_open_directory(parts, check_end)) as reopened:
                if filesystem._signature(os.fstat(reopened)) != original:
                    _fail()
                _check_entries(reopened, check_end)
                _check_file_identity(reopened, _CONFIG, config, check_end)
                _check_file_identity(reopened, _WEIGHTS, weights, check_end)
                if any(
                    filesystem._signature(os.fstat(fd)) != original for fd in (directory, reopened)
                ):
                    _fail()
    return config_size, weights_size


def verify_rerank_artifacts(
    directory: str | os.PathLike[str], lock: ModelLock, *, config_sha256: str, end: float
) -> VerifiedRerankArtifacts:
    """Check a canonical absolute path under the original finite monotonic end.

    The path is strict UTF-8, at most 4096 bytes with 255-byte components, and
    traversed without following links. Repeated separators, dot components,
    trailing separators, NUL, backslash and colon are refused. The leaf
    directory and its two regular, single-link files must be owned by root or
    the effective user and have no group or other write bits.
    Only config.json (1 to 65536 bytes) and
    model.safetensors (1 byte to 4 GiB) may be present.

    The exact reranker ModelLock supplies the 40-character lowercase revision
    and bare lowercase SHA-256 weights pin. The caller separately approves the
    bare lowercase SHA-256 config pin. JSON is strict UTF-8 with unique members,
    finite values and no dynamic class mapping. It must describe the single
    XLM-RoBERTa classifier architecture with vocabulary 250002, pad ID 1,
    position limit 8194 and the exact single LABEL_0 maps. Optional num_labels
    must be integer 1.

    The deadline is cooperative around filesystem operations. Snapshot checks
    require caller-enforced immutability through any later load.
    """
    try:
        if type(end) not in (int, float) or not math.isfinite(end):
            _fail()

        def check_end() -> None:
            if not time.monotonic() < end:
                _fail()

        check_end()
        if (
            type(lock) is not ModelLock
            or type(lock.role) is not str
            or lock.role != "reranker"
            or type(lock.model_name) is not str
            or lock.model_name != _MODEL
            or type(lock.revision) is not str
            or not filesystem._digest(lock.revision, 40)
            or type(lock.artifact_sha256) is not str
            or not filesystem._digest(lock.artifact_sha256, 64)
            or type(config_sha256) is not str
            or not filesystem._digest(config_sha256, 64)
        ):
            _fail()
        revision, artifact_sha256 = lock.revision, lock.artifact_sha256
        path = os.fspath(directory)
        if type(path) is not str or not path.startswith("/") or len(path) > 4096:
            _fail()
        if len(path.encode("utf-8")) > 4096:
            _fail()
        parts = [] if path == "/" else filesystem._path(path[1:])
        config_size, weights_size = _verify_files(parts, artifact_sha256, config_sha256, check_end)
        identity = VerifiedRerankArtifacts(
            path, revision, artifact_sha256, config_sha256, config_size, weights_size
        )
        check_end()
        return identity
    except (CancelledError, InterruptedError):
        raise
    except Exception:
        pass
    _fail()
