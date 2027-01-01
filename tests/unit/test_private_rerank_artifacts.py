"""Synthetic file and deadline evidence for private reranker artifact admission."""

import errno
import hashlib
import json
import os
import time
from concurrent.futures import CancelledError
from dataclasses import FrozenInstanceError, dataclass
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_rerank_artifacts as artifacts
from slaif_raggedized_helper.schema import ModelLock

_CONFIG = {
    "architectures": ["XLMRobertaForSequenceClassification"],
    "model_type": "xlm-roberta",
    "vocab_size": 250002,
    "pad_token_id": 1,
    "max_position_embeddings": 8194,
    "id2label": {"0": "LABEL_0"},
    "label2id": {"LABEL_0": 0},
}
_WEIGHTS = b"synthetic classifier bytes"
_REFUSAL = "reranker artifact verification refused"


def _digest(data):
    return hashlib.sha256(data).hexdigest()


@dataclass(frozen=True)
class ArtifactFixture:
    directory: Path
    lock: ModelLock
    config_pin: str

    def verify(self, **overrides):
        inputs = {
            "directory": self.directory,
            "lock": self.lock,
            "config_sha256": self.config_pin,
            "end": time.monotonic() + 10,
        }
        inputs.update(overrides)
        return artifacts.verify_rerank_artifacts(**inputs)


@pytest.fixture
def classifier(tmp_path):
    directory = tmp_path / "synthetic-classifier"
    directory.mkdir(mode=0o700)
    config = json.dumps(_CONFIG).encode()
    (directory / "config.json").write_bytes(config)
    (directory / "model.safetensors").write_bytes(_WEIGHTS)
    for path in directory.iterdir():
        path.chmod(0o600)
    lock = ModelLock(
        role="reranker",
        model_name="BAAI/bge-reranker-v2-m3",
        revision="a" * 40,
        artifact_sha256=_digest(_WEIGHTS),
    )
    return ArtifactFixture(directory, lock, _digest(config))


def _assert_refused(classifier, **overrides):
    with pytest.raises(artifacts.RerankArtifactRefused) as refused:
        classifier.verify(**overrides)
    assert refused.value.args == (_REFUSAL,)
    assert refused.value.__context__ is None


@pytest.mark.parametrize("num_labels", [False, True])
def test_matching_tiny_files_return_redacted_immutable_identity(classifier, num_labels):
    config = (classifier.directory / "config.json").read_bytes()
    if num_labels:
        config = json.dumps(_CONFIG | {"num_labels": 1}).encode()
        (classifier.directory / "config.json").write_bytes(config)
    verified = classifier.verify(config_sha256=_digest(config))
    assert verified.directory == str(classifier.directory)
    assert verified.revision == classifier.lock.revision
    assert verified.config_sha256 == _digest(config)
    assert verified.config_size == len(config)
    assert verified.artifact_sha256 == _digest(_WEIGHTS)
    assert verified.weights_size == len(_WEIGHTS)
    assert verified.model_fingerprint == "sha256:" + _digest(_WEIGHTS)
    assert repr(verified) == "VerifiedRerankArtifacts()"
    with pytest.raises(FrozenInstanceError):
        verified.directory = "another-directory"


@pytest.mark.parametrize(
    "change",
    [
        {"role": "embedding"},
        {"model_name": "BAAI/bge-m3"},
        {"revision": "main"},
        {"revision": "A" * 40},
        {"revision": "a" * 39 + "\n"},
        {"artifact_sha256": None},
        {"artifact_sha256": "a" * 63},
        {"artifact_sha256": "A" * 64},
        {"artifact_sha256": "sha256:" + "a" * 64},
    ],
)
def test_inexact_lock_is_refused_before_filesystem(classifier, monkeypatch, change):
    def unexpected_open(*args, **kwargs):
        pytest.fail("invalid lock reached the filesystem")

    lock = classifier.lock.model_copy(update=change)
    with monkeypatch.context() as patch:
        patch.setattr(artifacts.os, "open", unexpected_open)
        _assert_refused(classifier, lock=lock)
        _assert_refused(classifier, lock=lock.model_dump())


@pytest.mark.parametrize("config_pin", [None, "A" * 64, "sha256:" + "a" * 64, "0" * 64])
def test_invalid_or_mismatched_independent_config_pin_is_refused(classifier, config_pin):
    _assert_refused(classifier, config_sha256=config_pin)


def test_wrong_weights_pin_is_refused_with_matching_config(classifier):
    _assert_refused(
        classifier, lock=classifier.lock.model_copy(update={"artifact_sha256": "0" * 64})
    )


@pytest.mark.parametrize(
    "change",
    [
        {"architectures": "XLMRobertaForSequenceClassification"},
        {"architectures": ["XLMRobertaModel"]},
        {"architectures": ["XLMRobertaForSequenceClassification"] * 2},
        {"model_type": "bert"},
        {"vocab_size": "250002"},
        {"vocab_size": 250001},
        {"pad_token_id": True},
        {"pad_token_id": 0},
        {"max_position_embeddings": 8194.0},
        {"max_position_embeddings": 8192},
        {"id2label": {"1": "LABEL_0"}},
        {"id2label": {"0": "LABEL_0", "1": "LABEL_1"}},
        {"label2id": {"LABEL_0": False}},
        {"label2id": {"LABEL_0": 0.0}},
        {"label2id": {"LABEL_1": 0}},
        {"num_labels": 2},
        {"num_labels": True},
        {"num_labels": None},
        {"auto_map": {}},
        {"metadata": [{"auto_map": None}]},
        {"custom_pipelines": {}},
    ],
)
def test_config_shape_is_checked_even_with_matching_pins(classifier, change):
    data = json.dumps(_CONFIG | change).encode()
    (classifier.directory / "config.json").write_bytes(data)
    _assert_refused(classifier, config_sha256=_digest(data))


@pytest.mark.parametrize(
    "data",
    [
        b"[]",
        b"null",
        b"{",
        b'{"value":"\xff"}',
        b"\xef\xbb\xbf{}",
        json.dumps(_CONFIG).encode("utf-16"),
        b'{"vocab_size":250002,' + json.dumps(_CONFIG).encode()[1:],
        b'{"metadata":{"same":1,"same":2},' + json.dumps(_CONFIG).encode()[1:],
        b'{"metadata":NaN,' + json.dumps(_CONFIG).encode()[1:],
        b'{"metadata":Infinity,' + json.dumps(_CONFIG).encode()[1:],
        b'{"metadata":1e999,' + json.dumps(_CONFIG).encode()[1:],
        b'{"metadata":"\\ud800",' + json.dumps(_CONFIG).encode()[1:],
        b'{"metadata":' + b"[" * 2000 + b"0" + b"]" * 2000 + b"}",
    ],
)
def test_malformed_or_non_strict_json_is_refused_even_with_matching_pin(classifier, data):
    (classifier.directory / "config.json").write_bytes(data)
    _assert_refused(classifier, config_sha256=_digest(data))


@pytest.mark.parametrize(
    "path",
    [
        "",
        "relative",
        "file://{root}",
        "/{root}",
        "{root}/",
        "{root}/.",
        "{root}/../synthetic-classifier",
        "{root}/\x00",
        "{root}/\\",
        "{root}/a:b",
        "{root}/" + "é" * 128,
        "{root}/" + "a/" * 2048 + "a",
    ],
)
def test_noncanonical_path_is_refused_before_traversal(classifier, monkeypatch, path):
    def unexpected_open(*args, **kwargs):
        pytest.fail("invalid path reached traversal")

    with monkeypatch.context() as patch:
        patch.setattr(artifacts.os, "open", unexpected_open)
        _assert_refused(classifier, directory=path.format(root=classifier.directory))


def test_directory_and_ancestor_symlinks_are_refused(classifier, tmp_path):
    leaf_link = tmp_path / "leaf-link"
    leaf_link.symlink_to(classifier.directory, target_is_directory=True)
    ancestor_link = tmp_path / "ancestor-link"
    ancestor_link.symlink_to(classifier.directory.parent, target_is_directory=True)
    _assert_refused(classifier, directory=leaf_link)
    _assert_refused(classifier, directory=ancestor_link / classifier.directory.name)


@pytest.mark.parametrize("extra", [".extra", "tokenizer.json", "weights.index.json", "extra-dir"])
def test_unexpected_entries_are_refused(classifier, extra):
    entry = classifier.directory / extra
    if extra == "extra-dir":
        entry.mkdir()
    else:
        entry.touch()
    _assert_refused(classifier)


@pytest.mark.parametrize("name", ["config.json", "model.safetensors"])
@pytest.mark.parametrize("entry", ["missing", "symlink", "hardlink", "directory", "writable"])
def test_invalid_file_entry_is_refused(classifier, tmp_path, name, entry):
    path = classifier.directory / name
    if entry == "writable":
        path.chmod(0o660)
    else:
        original = tmp_path / "original"
        path.rename(original)
        if entry == "symlink":
            path.symlink_to(original)
        elif entry == "hardlink":
            os.link(original, path)
        elif entry == "directory":
            path.mkdir()
    _assert_refused(classifier)


def test_group_writable_leaf_is_refused(classifier):
    classifier.directory.chmod(0o770)
    _assert_refused(classifier)


@pytest.mark.parametrize(
    "case", ["changed-config", "rebound-weights", "rebound-directory", "linked"]
)
def test_final_identity_checks_refuse_fixture_changes(classifier, monkeypatch, case):
    read_file = artifacts._read_file
    config = classifier.directory / "config.json"
    weights = classifier.directory / "model.safetensors"
    observed = []

    def read_then_change(fd, size, expected, check_end, *, keep):
        result = read_file(fd, size, expected, check_end, keep=keep)
        if not keep:
            if case == "changed-config":
                info = config.stat()
                os.utime(config, ns=(info.st_atime_ns, info.st_mtime_ns - 1_000_000_000))
            elif case == "rebound-weights":
                weights.rename(classifier.directory.parent / "earlier-weights")
                weights.write_bytes(_WEIGHTS)
                weights.chmod(0o600)
            elif case == "rebound-directory":
                classifier.directory.rename(classifier.directory.with_name("earlier-directory"))
                classifier.directory.mkdir(mode=0o700)
                config.write_bytes(json.dumps(_CONFIG).encode())
                weights.write_bytes(_WEIGHTS)
                config.chmod(0o600)
                weights.chmod(0o600)
            else:
                os.link(weights, classifier.directory.parent / "linked-weights")
            observed.append(case)
        return result

    monkeypatch.setattr(artifacts, "_read_file", read_then_change)
    _assert_refused(classifier)
    assert observed == [case]


def test_config_exact_byte_ceiling_is_accepted(classifier):
    path = classifier.directory / "config.json"
    data = path.read_bytes().ljust(65536, b" ")
    path.write_bytes(data)
    assert classifier.verify(config_sha256=_digest(data)).config_size == 65536


@pytest.mark.parametrize(
    ("name", "size"),
    [
        ("config.json", 0),
        ("config.json", 65537),
        ("model.safetensors", 0),
        ("model.safetensors", 4 * 1024**3 + 1),
    ],
)
def test_empty_and_oversize_files_are_refused_before_read(classifier, monkeypatch, name, size):
    with (classifier.directory / name).open("r+b") as output:
        output.truncate(size)

    def unexpected_read(*args):
        pytest.fail("out-of-bounds file reached the stream")

    with monkeypatch.context() as patch:
        patch.setattr(artifacts.os, "read", unexpected_read)
        _assert_refused(classifier)


def test_multichunk_weights_are_streamed_with_bounded_read_size(classifier, monkeypatch):
    weights = b"synthetic" * 20000
    path = classifier.directory / "model.safetensors"
    path.write_bytes(weights)
    info = path.stat()
    original_read = os.read
    reads = []

    def track_read(fd, size):
        if os.fstat(fd).st_ino == info.st_ino:
            reads.append(size)
        return original_read(fd, size)

    lock = classifier.lock.model_copy(update={"artifact_sha256": _digest(weights)})
    with monkeypatch.context() as patch:
        patch.setattr(artifacts.os, "read", track_read)
        assert classifier.verify(lock=lock).weights_size == len(weights)
    assert len(reads) >= 4
    assert max(reads) <= 65536


@pytest.mark.parametrize("change", ["grow", "shrink"])
def test_stream_length_changes_are_refused(classifier, monkeypatch, change):
    weight_path = classifier.directory / "model.safetensors"
    weight_inode = weight_path.stat().st_ino
    original_read = os.read
    reads = []

    def read_changed_size(fd, size):
        if os.fstat(fd).st_ino == weight_inode:
            reads.append(size)
            with weight_path.open("r+b") as output:
                output.truncate(len(_WEIGHTS) + (1 if change == "grow" else -1))
        return original_read(fd, size)

    with monkeypatch.context() as patch:
        patch.setattr(artifacts.os, "read", read_changed_size)
        _assert_refused(classifier)
    assert reads == ([len(_WEIGHTS) + 1] if change == "grow" else [len(_WEIGHTS) + 1, 2])


@pytest.mark.parametrize("end", [None, True, float("nan"), float("inf"), -float("inf"), 99, 100])
def test_invalid_or_elapsed_end_is_refused_before_traversal(classifier, monkeypatch, end):
    monkeypatch.setattr(artifacts, "time", SimpleNamespace(monotonic=lambda: 100))

    def unexpected_open(*args, **kwargs):
        pytest.fail("elapsed deadline reached the filesystem")

    with monkeypatch.context() as patch:
        patch.setattr(artifacts.os, "open", unexpected_open)
        _assert_refused(classifier, end=end)


@pytest.mark.parametrize(
    "transition", ["first-component", "config-read", "weights-read", "reopen", "cleanup"]
)
def test_original_end_is_enforced_through_cleanup(classifier, monkeypatch, transition):
    now = 100
    opens = set()
    root_opens = 0
    reads = []
    real_open, real_read, real_close = os.open, os.read, os.close
    config_inode = (classifier.directory / "config.json").stat().st_ino
    weights = classifier.directory / "model.safetensors"
    if transition == "weights-read":
        # A sparse file exercises admission at the exact weight ceiling. The
        # fixture clock ends verification after the first bounded weight read.
        with weights.open("r+b") as output:
            output.truncate(4 * 1024**3)
    weights_inode = weights.stat().st_ino

    def track_open(path, flags, *args, **kwargs):
        nonlocal now, root_opens
        fd = real_open(path, flags, *args, **kwargs)
        opens.add(fd)
        if path == "/":
            root_opens += 1
            if (transition == "first-component" and root_opens == 1) or (
                transition == "reopen" and root_opens == 2
            ):
                now = 101
        return fd

    def track_read(fd, size):
        nonlocal now
        inode = os.fstat(fd).st_ino
        reads.append((inode, size))
        chunk = real_read(fd, size)
        if (transition == "config-read" and inode == config_inode) or (
            transition == "weights-read" and inode == weights_inode
        ):
            now = 101
        return chunk

    def track_close(fd):
        nonlocal now
        real_close(fd)
        opens.remove(fd)
        if transition == "cleanup" and root_opens == 2 and not opens:
            now = 101

    with monkeypatch.context() as patch:
        patch.setattr(artifacts, "time", SimpleNamespace(monotonic=lambda: now))
        patch.setattr(artifacts.os, "open", track_open)
        patch.setattr(artifacts.os, "read", track_read)
        patch.setattr(artifacts.os, "close", track_close)
        _assert_refused(classifier, end=101)

    assert now == 101
    assert not opens
    if transition == "first-component":
        assert not reads
    if transition == "config-read":
        assert [inode for inode, _ in reads] == [config_inode]
    if transition == "weights-read":
        assert [size for inode, size in reads if inode == weights_inode] == [65536]


@pytest.mark.parametrize(
    "failure",
    [
        OSError("synthetic filesystem detail"),
        KeyboardInterrupt(),
        SystemExit(4),
        CancelledError(),
        InterruptedError(errno.EINTR, "synthetic interruption"),
        BaseException("synthetic interruption"),
    ],
)
def test_stream_failure_and_interruption_close_all_descriptors(classifier, monkeypatch, failure):
    opened = set()
    real_open, real_close = os.open, os.close

    def track_open(*args, **kwargs):
        fd = real_open(*args, **kwargs)
        opened.add(fd)
        return fd

    def track_close(fd):
        real_close(fd)
        opened.remove(fd)

    def failed_read(fd, size):
        assert fd in opened
        raise failure

    with monkeypatch.context() as patch:
        patch.setattr(artifacts.os, "open", track_open)
        patch.setattr(artifacts.os, "close", track_close)
        patch.setattr(artifacts.os, "read", failed_read)
        if type(failure) is OSError:
            _assert_refused(classifier)
        else:
            with pytest.raises(type(failure)) as caught:
                classifier.verify()
            assert caught.value is failure
    assert not opened


def test_cleanup_failure_is_redacted_and_preserves_a_stream_interruption(classifier, monkeypatch):
    real_close, real_read = os.close, os.read
    config_inode = (classifier.directory / "config.json").stat().st_ino
    closed = []
    interruption = KeyboardInterrupt()

    def fail_after_close(fd):
        is_config = os.fstat(fd).st_ino == config_inode
        real_close(fd)
        closed.append(fd)
        if is_config:
            raise OSError(errno.EIO, "synthetic close detail")

    with monkeypatch.context() as patch:
        patch.setattr(artifacts.os, "close", fail_after_close)
        _assert_refused(classifier)
        closed.clear()

        def interrupted_read(fd, size):
            if os.fstat(fd).st_ino == config_inode:
                raise interruption
            return real_read(fd, size)

        patch.setattr(artifacts.os, "read", interrupted_read)
        with pytest.raises(KeyboardInterrupt) as caught:
            classifier.verify()
        assert caught.value is interruption
    assert len(closed) >= 3
    for fd in set(closed):
        with pytest.raises(OSError, match="Bad file descriptor"):
            os.fstat(fd)
