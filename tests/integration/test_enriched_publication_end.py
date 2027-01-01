"""Cooperative end observations in synthetic enriched publication."""

import errno
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import raw_snapshot_construction as construction
from slaif_raggedized_helper import raw_snapshot_publication as publication
from test_enriched_snapshot_construction_composition import (
    _build,
    _ids,
    _third_original,
    compose,
    dual,  # noqa: F401
    restore_owned_directories,  # noqa: F401
)


@pytest.fixture
def candidate(dual, tmp_path):  # noqa: F811
    _, third_id = _third_original(dual, tmp_path)
    ids = _ids(dual, third_id)
    staged = _build(dual, ids)
    core, snapshot_id = publication._finalize_enriched(staged.core_bytes)
    root = tmp_path / "private"
    root.mkdir(mode=0o700)
    return dual, root, ids, core, snapshot_id


@pytest.fixture
def clock(monkeypatch):
    clock = SimpleNamespace(now=100.0, end=102.0)
    monkeypatch.setattr(construction, "time", SimpleNamespace(monotonic=lambda: clock.now))
    monkeypatch.setattr(publication, "time", SimpleNamespace(monotonic=lambda: clock.now))
    return clock


@pytest.mark.parametrize("phase", ["validation", "lock", "partial_stage", "pre_rename"])
def test_exact_end_before_rename(candidate, clock, monkeypatch, phase):
    inputs, root, ids, _, snapshot_id = candidate
    reached = []

    def expire():
        reached.append(phase)
        clock.now = clock.end

    if phase == "validation":
        validate = publication.raw_snapshot_files.validate_enriched_files

        def validate_then_expire(*args, **kwargs):
            result = validate(*args, **kwargs)
            expire()
            return result

        monkeypatch.setattr(
            publication.raw_snapshot_files, "validate_enriched_files", validate_then_expire
        )
    elif phase == "lock":
        sleeps = []
        attempts = []

        def busy(*args):
            attempts.append(True)
            clock.now = clock.end - 0.003
            raise BlockingIOError(errno.EAGAIN, "synthetic lock contention")

        def sleep(seconds):
            sleeps.append(seconds)
            expire()

        monkeypatch.setattr(
            publication,
            "fcntl",
            SimpleNamespace(
                flock=busy,
                LOCK_EX=publication.fcntl.LOCK_EX,
                LOCK_NB=publication.fcntl.LOCK_NB,
            ),
        )
        monkeypatch.setattr(publication.time, "sleep", sleep, raising=False)
    elif phase == "partial_stage":
        stage = publication._stage
        write = publication.os.write

        def partial_write(fd, view):
            staged_core = next((root / "snapshots").glob(".tmp-*/.core.json"))
            assert publication.os.fstat(fd).st_ino == staged_core.stat().st_ino
            written = write(fd, view[:1])
            expire()
            return written

        def stage_with_partial_write(*args):
            with monkeypatch.context() as scoped:
                scoped.setattr(publication.os, "write", partial_write)
                stage(*args)

        monkeypatch.setattr(publication, "_stage", stage_with_partial_write)
    else:
        open_root = publication.reader._root
        root_opens = []

        def open_then_expire(owner, path):
            fd = open_root(owner, path)
            if path == str(root):
                root_opens.append(fd)
                if len(root_opens) == 2:
                    assert any((root / "snapshots").glob(".tmp-*"))
                    expire()
            return fd

        monkeypatch.setattr(publication.reader, "_root", open_then_expire)

    def unexpected_rename(*args):
        pytest.fail("the expired publication reached rename")

    monkeypatch.setattr(publication, "_rename_noreplace", unexpected_rename)
    with pytest.raises(construction.EnrichedConstructionError) as refusal:
        compose(inputs, root, ids, deadline_ms=2000)
    assert reached == [phase]
    assert refusal.value.stage == "publication"
    assert refusal.value.publication_attempted
    assert not refusal.value.publication_may_exist
    assert not refusal.value.selection_attempted
    assert refusal.value.candidate_snapshot_id == snapshot_id
    assert list((root / "snapshots").glob("*")) == []
    if phase == "lock":
        assert attempts == [True]
        assert sleeps == [pytest.approx(0.003)]


class ComparisonProbe:
    def __gt__(self, other):
        pytest.fail("the invalid end participated in a comparison")

    __lt__ = __gt__


@pytest.mark.parametrize(
    "end", [float("inf"), float("nan"), ComparisonProbe()], ids=["infinite", "nan", "non-float"]
)
def test_invalid_end_refuses_before_validation(tmp_path, monkeypatch, end):
    def unexpected_validation(*args):
        pytest.fail("the invalid end reached staged validation")

    monkeypatch.setattr(publication, "_check_staged_enriched", unexpected_validation)
    with pytest.raises(publication.PublicationError) as refusal:
        publication.publish_enriched_directory(
            None,
            None,
            str(tmp_path),
            b"{}",
            (),
            owners=(),
            grants=None,
            restrictions=None,
            template_id=None,
            policy=None,
            end=end,
        )
    assert not refusal.value.publication_may_exist
    assert list(tmp_path.iterdir()) == []


def test_late_rename_preserves_sync_and_uncertainty(candidate, clock, monkeypatch):
    inputs, root, ids, core, snapshot_id = candidate
    rename = publication._rename_noreplace
    fsync = publication.os.fsync
    synced = []
    renamed = []

    def rename_then_expire(parent, old, new):
        rename(parent, old, new)
        renamed.append(parent)
        clock.now = clock.end

    def observe_sync(fd):
        fsync(fd)
        if renamed and fd == renamed[0]:
            synced.append(fd)

    monkeypatch.setattr(publication, "_rename_noreplace", rename_then_expire)
    monkeypatch.setattr(publication.os, "fsync", observe_sync)
    with pytest.raises(construction.EnrichedConstructionError) as refusal:
        compose(inputs, root, ids, deadline_ms=2000)
    assert len(renamed) == 1
    assert synced == renamed
    assert refusal.value.stage == "publication"
    assert refusal.value.publication_attempted
    assert refusal.value.publication_may_exist
    assert not refusal.value.selection_attempted
    assert refusal.value.candidate_snapshot_id == snapshot_id
    final = root / "snapshots" / snapshot_id[7:]
    assert list(final.parent.iterdir()) == [final]
    assert (final / ".core.json").read_bytes() == core


def test_constructor_forwards_original_end_on_success(candidate, clock, monkeypatch):
    inputs, root, ids, core, snapshot_id = candidate
    build = construction.builder.build_enriched
    publish = publication.publish_enriched_directory
    ends = []

    def build_then_advance(*args, **kwargs):
        result = build(*args, **kwargs)
        clock.now += 0.75
        return result

    def record_end(*args, **kwargs):
        ends.append(kwargs["end"])
        assert clock.now == 100.75
        return publish(*args, **kwargs)

    monkeypatch.setattr(construction.builder, "build_enriched", build_then_advance)
    monkeypatch.setattr(publication, "publish_enriched_directory", record_end)
    result = compose(inputs, root, ids, deadline_ms=2000)
    assert ends == [clock.end]
    assert result.snapshot_id == snapshot_id
    assert (root / "snapshots" / snapshot_id[7:] / ".core.json").read_bytes() == core
