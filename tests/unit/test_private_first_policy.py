"""Synthetic verification of first selection on a fresh offline root."""

from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
from threading import Barrier

import pytest

from slaif_raggedized_helper import private_policy_payload as payload
from slaif_raggedized_helper import private_policy_selection as selector
from slaif_raggedized_helper import private_report_publication as publisher
from slaif_raggedized_helper.private_operator_policy import stream_policy
from slaif_raggedized_helper.supplied_policy import DocumentRule


def _wire(documents=()):
    chunks = []

    def write(chunk):
        chunks.append(chunk)
        return len(chunk)

    stream_policy((), documents, write)
    return b"".join(chunks)


EMPTY = _wire()
NONEMPTY = _wire((DocumentRule("synthetic-document", ()),))
CURRENT = "current-policy.json"
STAGE = ".current-policy.stage"


@pytest.fixture
def root(tmp_path):
    directory = tmp_path / "offline"
    directory.mkdir(mode=0o700)
    return directory


def _install(root, wire=EMPTY):
    payload.install_policy_payload(wire, directory=str(root))


def _initialize(root, **kwargs):
    return selector._initialize_empty_policy(EMPTY, directory=str(root), **kwargs)


def test_real_install_first_selection_and_update(root):
    _install(root)
    with pytest.raises(selector.PolicySelectError):
        selector.select_installed_policy(EMPTY, directory=str(root))
    assert not (root / CURRENT).exists()
    first = _initialize(root)
    assert first.generation == 1
    assert first.selection is publisher.Publication.DURABLE
    assert first.wire_digest == hashlib.sha256(EMPTY).hexdigest()
    assert (root / CURRENT).read_bytes() == first.selection_bytes
    assert selector.parse_policy_selection(first.selection_bytes).generation == 1
    with pytest.raises(selector.PolicySelectError):
        _initialize(root)
    assert (root / CURRENT).read_bytes() == first.selection_bytes
    _install(root, NONEMPTY)
    second = selector.select_installed_policy(NONEMPTY, directory=str(root))
    assert second.generation == 2
    assert (root / CURRENT).read_bytes() == second.selection_bytes


@pytest.mark.parametrize("wire", [NONEMPTY, b"invalid"])
def test_invalid_or_nonempty_refuses_before_storage(root, monkeypatch, wire):
    reservations = []
    monkeypatch.setattr(selector, "_reserve", lambda: reservations.append(True))
    with pytest.raises(selector.PolicySelectError):
        selector._initialize_empty_policy(wire, directory=str(root))
    assert reservations == []
    assert list(root.iterdir()) == []


@pytest.mark.parametrize("changed", [False, True])
def test_installed_payload_must_be_present_and_exact(root, changed):
    if changed:
        installed = root / (hashlib.sha256(EMPTY).hexdigest() + ".bin")
        installed.write_bytes(b"x" * len(EMPTY))
        installed.chmod(0o400)
    with pytest.raises(selector.PolicySelectError):
        _initialize(root)
    assert not (root / CURRENT).exists()


@pytest.mark.parametrize("name", [CURRENT, STAGE])
def test_foreign_entry_is_untouched(root, name):
    _install(root)
    foreign = root / name
    foreign.write_bytes(b"synthetic foreign entry")
    foreign.chmod(0o400)
    before = foreign.stat()
    with pytest.raises(selector.PolicySelectError) as error:
        _initialize(root)
    assert error.value.selection is publisher.Publication.CONFLICT
    assert foreign.read_bytes() == b"synthetic foreign entry"
    assert foreign.stat().st_ino == before.st_ino
    if name == STAGE:
        assert not (root / CURRENT).exists()


def test_concurrent_first_attempts_publish_once(root):
    _install(root)
    ready = Barrier(2, timeout=5)

    def attempt():
        ready.wait()
        try:
            return _initialize(root)
        except selector.PolicySelectError:
            return None

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = [pool.submit(attempt) for _ in range(2)]
        receipts = [result.result(timeout=10) for result in results]
    assert sum(receipt is not None for receipt in receipts) == 1
    assert selector.parse_policy_selection((root / CURRENT).read_bytes()).generation == 1
    assert not (root / STAGE).exists()


def test_expiry_before_storage(root, monkeypatch):
    _install(root)
    original = selector.admit_policy_bytes
    end = selector.time.monotonic() + 60

    def admit(wire):
        admitted = original(wire)
        monkeypatch.setattr(selector.time, "monotonic", lambda: end)
        return admitted

    monkeypatch.setattr(selector, "admit_policy_bytes", admit)
    with pytest.raises(selector.PolicySelectError) as error:
        _initialize(root, deadline_ms=1)
    assert error.value.selection is publisher.Publication.NOT_PUBLISHED
    assert not (root / CURRENT).exists()


@pytest.mark.parametrize("after_link", [False, True])
@pytest.mark.parametrize("interrupt", [False, True])
def test_link_boundary_preserves_state_and_foreign_stage(
    root, monkeypatch, after_link, interrupt
):
    _install(root)
    real_link = os.link
    stage = root / STAGE
    failure = KeyboardInterrupt() if interrupt else OSError("synthetic link boundary")
    calls = []

    def fault(*args, **kwargs):
        calls.append(True)
        if after_link:
            real_link(*args, **kwargs)
        stage.write_bytes(b"foreign")
        raise failure

    monkeypatch.setattr(os, "link", fault)
    if interrupt:
        with pytest.raises(KeyboardInterrupt) as error:
            _initialize(root)
        assert error.value is failure
    else:
        with pytest.raises(selector.PolicySelectError) as error:
            _initialize(root)
        assert error.value.selection is publisher.Publication.POSSIBLY_PUBLISHED
        assert error.value.cleanup is publisher.Cleanup.CLEAN
    assert calls == [True]
    assert (root / CURRENT).exists() is after_link
    assert stage.read_bytes() == b"foreign"


def test_unnamed_prelink_failure_cleans_only_owned_descriptors(root, monkeypatch):
    _install(root)
    stage = root / STAGE
    original = publisher._stage_ok

    def fault(slot, length):
        assert original(slot, length)
        stage.write_bytes(b"foreign")
        raise OSError("synthetic prelink failure")

    monkeypatch.setattr(publisher, "_stage_ok", fault)
    with pytest.raises(selector.PolicySelectError) as error:
        _initialize(root)
    assert error.value.selection is publisher.Publication.NOT_PUBLISHED
    assert error.value.cleanup is publisher.Cleanup.CLEAN
    assert not (root / CURRENT).exists()
    assert stage.read_bytes() == b"foreign"


@pytest.mark.parametrize("linked", [False, True])
def test_identical_link_collision_is_not_success(root, monkeypatch, linked):
    _install(root)
    observed = []
    real_link = os.link

    def collision(source, name, **kwargs):
        assert name == CURRENT
        current = root / CURRENT
        if linked:
            real_link(source, name, **kwargs)
        else:
            with open(source, "rb") as staged:
                current.write_bytes(staged.read())
            current.chmod(0o400)
        observed.append(current.stat().st_ino)
        raise FileExistsError()

    monkeypatch.setattr(os, "link", collision)
    with pytest.raises(selector.PolicySelectError) as error:
        _initialize(root)
    assert error.value.selection is publisher.Publication.POSSIBLY_PUBLISHED
    assert observed == [(root / CURRENT).stat().st_ino]
    assert selector.parse_policy_selection((root / CURRENT).read_bytes()).generation == 1


def test_stage_observed_after_link_refuses_success_without_removal(root, monkeypatch):
    _install(root)
    real_link = os.link
    stage = root / STAGE

    def link_with_foreign_stage(*args, **kwargs):
        real_link(*args, **kwargs)
        stage.write_bytes(b"foreign")

    monkeypatch.setattr(os, "link", link_with_foreign_stage)
    with pytest.raises(selector.PolicySelectError) as error:
        _initialize(root)
    assert error.value.selection is publisher.Publication.POSSIBLY_PUBLISHED
    assert error.value.stage is selector.Stage.PRESENT
    assert selector.parse_policy_selection((root / CURRENT).read_bytes()).generation == 1
    assert stage.read_bytes() == b"foreign"
