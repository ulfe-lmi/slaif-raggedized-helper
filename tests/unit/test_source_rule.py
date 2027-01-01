from contextlib import closing
import json
import os
import time
from types import SimpleNamespace

import pytest
from test_source_cli import entry, manifest

from slaif_raggedized_helper import cli, schema, source_cli
from slaif_raggedized_helper.source_admission import OriginalStore, parse_manifest


@pytest.fixture
def originals(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    (source / "file").write_bytes(b"hello")
    root = tmp_path / "originals"
    sources = parse_manifest(manifest(
        entry(logical_id="quick", access_labels=["staff"], version="v1"),
        entry(logical_id="maintenance", access_labels=["maintenance", "staff"], version="v1"),
    )).sources
    with closing(OriginalStore(root)) as store:
        revisions = tuple(store.admit(source, item) for item in sources)
    return root, revisions


def arguments(root, revision_id):
    return ["rule", "--store", str(root), "--revision", revision_id]


def assert_refused(capsys):
    output = capsys.readouterr()
    assert output.out == ""
    assert json.loads(output.err) == {
        "status": "failed", "stage": "rule", "completed_revisions": [], "current_document": None,
    }


def test_rule_delegation_reports_exact_distinct_scopes_after_close(originals, capsys, monkeypatch):
    root, revisions = originals
    assert revisions[0].blob == revisions[1].blob
    close = OriginalStore.close
    closed = []

    def observe_close(store):
        assert store._existing and store.root == root
        assert capsys.readouterr() == ("", "")
        close(store)
        closed.append(store)

    monkeypatch.setattr(OriginalStore, "close", observe_close)
    digests = []
    for revision in revisions:
        assert cli.main(["source", *arguments(root, revision.revision_id)]) == 0
        output = capsys.readouterr()
        scope = {
            "schema_version": 1,
            "document_id": revision.source.logical_id,
            "revision_id": revision.revision_id,
            "corpus": "c",
            "version": "v1",
            "labels": list(revision.source.access_labels),
            "processing_approved": True,
            "redistribution_rights": "unknown",
        }
        digest = schema.fingerprint({"kind": "embedding-source-scope-v1", "scope": scope})[7:]
        assert json.loads(output.out) == {
            "status": "complete", "document_id": revision.source.logical_id,
            "revision_id": revision.revision_id, "scope_digest": digest,
        }
        assert output.err == ""
        assert digest != revision.blob
        digests.append(digest)
    assert len(set(digests)) == len(closed) == 2


def test_rule_missing_root_is_untouched(tmp_path, capsys):
    root = tmp_path / "missing"
    assert source_cli.main(arguments(root, "sha256:" + "0" * 64)) == 1
    assert_refused(capsys)
    assert not root.exists()


@pytest.mark.parametrize(
    "bad_revision", ["synthetic-non-authoritative-marker", "sha256:" + "0" * 64],
)
def test_rule_invalid_or_absent_revision_is_input_free(originals, bad_revision, capsys):
    root, _ = originals
    assert source_cli.main(arguments(root, bad_revision)) == 1
    assert_refused(capsys)


def test_rule_changed_original_yields_no_stale_result(originals, capsys):
    root, (revision, _) = originals
    argv = arguments(root, revision.revision_id)
    assert source_cli.main(argv) == 0
    assert json.loads(capsys.readouterr().out)["status"] == "complete"
    (root / "blobs" / revision.blob).write_bytes(b"HELLO")
    assert source_cli.main(argv) == 1
    assert_refused(capsys)


def test_rule_cutoff_includes_close(originals, capsys, monkeypatch):
    root, (revision, _) = originals
    start = time.monotonic()
    now = [start]
    close = OriginalStore.close

    def close_at_cutoff(store):
        assert store._end == start + 30.0
        close(store)
        now[0] = store._end

    monkeypatch.setattr(source_cli, "time", SimpleNamespace(monotonic=lambda: now[0]))
    monkeypatch.setattr(OriginalStore, "close", close_at_cutoff)
    assert source_cli.main(arguments(root, revision.revision_id)) == 1
    assert_refused(capsys)


@pytest.mark.parametrize("interrupt", [False, True])
def test_rule_close_fault_withholds_result(originals, capsys, monkeypatch, interrupt):
    root, (revision, _) = originals
    real_close = os.close
    close = OriginalStore.close
    failure = KeyboardInterrupt() if interrupt else OSError("synthetic close uncertainty")
    calls = []

    def observe_close(store):
        target = store._root_fd

        def fault(fd):
            real_close(fd)
            if fd == target:
                calls.append(fd)
                raise failure

        with monkeypatch.context() as patch:
            patch.setattr(os, "close", fault)
            close(store)

    monkeypatch.setattr(OriginalStore, "close", observe_close)
    argv = arguments(root, revision.revision_id)
    if interrupt:
        with pytest.raises(KeyboardInterrupt) as caught:
            source_cli.main(argv)
        assert caught.value is failure
        assert capsys.readouterr() == ("", "")
    else:
        assert source_cli.main(argv) == 1
        assert_refused(capsys)
    assert len(calls) == 1


def test_rule_inspection_interruption_survives_ordinary_close_error(
    originals, capsys, monkeypatch,
):
    root, (revision, _) = originals
    interruption = KeyboardInterrupt()
    close = OriginalStore.close

    def inspect(_store, _revision_id):
        raise interruption

    def fault_close(store):
        close(store)
        raise OSError("synthetic close error")

    monkeypatch.setattr(OriginalStore, "inspect", inspect)
    monkeypatch.setattr(OriginalStore, "close", fault_close)
    with pytest.raises(KeyboardInterrupt) as caught:
        source_cli.main(arguments(root, revision.revision_id))
    assert caught.value is interruption
    assert capsys.readouterr() == ("", "")


def test_rule_close_failure_inside_unrelated_interrupt_handler(originals, capsys, monkeypatch):
    root, (revision, _) = originals
    close = OriginalStore.close

    def fault_close(store):
        close(store)
        raise OSError("synthetic close error")

    monkeypatch.setattr(OriginalStore, "close", fault_close)
    try:
        raise KeyboardInterrupt
    except KeyboardInterrupt:
        assert source_cli.main(arguments(root, revision.revision_id)) == 1
        assert_refused(capsys)
