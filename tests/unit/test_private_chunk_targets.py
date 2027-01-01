"""Private metadata paging at the installed chunk command boundary."""

import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from slaif_raggedized_helper import chunk_cli, private_chunk_targets as targets
from slaif_raggedized_helper.source_admission import OriginalStore

_BUNDLE = "a" * 64
_REVISION = "sha256:" + "b" * 64


def _args(original="/original", derived="/derived", bundle=_BUNDLE):
    return ["targets", "--original-store", original, "--derived-store", derived, "--bundle", bundle]


@pytest.fixture
def stores(monkeypatch):
    calls = []
    ids = tuple(f"sha256:{index:064x}" for index in reversed(range(130)))
    verified = SimpleNamespace(
        revision=SimpleNamespace(revision_id=_REVISION, source="synthetic-source-private"),
        chunks=tuple(
            SimpleNamespace(chunk_id=ident, text="synthetic-text-private") for ident in ids
        ),
        adapter="pdf_extraction", status="partial_visual_needed",
    )
    original = SimpleNamespace(close=Mock(side_effect=lambda: calls.append("close original")))
    derived = SimpleNamespace(close=Mock(side_effect=lambda: calls.append("close derived")))

    def opener(name, store):
        def open_existing(root, *, end):
            calls.append((name, root, end))
            return store
        return open_existing

    monkeypatch.setattr(targets.OriginalStore, "_open_existing", opener("original", original))
    monkeypatch.setattr(targets.derived_store.Store, "_open_existing", opener("derived", derived))
    load = Mock(return_value=verified)
    monkeypatch.setattr(targets.ingestion_store, "load", load)
    return SimpleNamespace(
        calls=calls, ids=ids, verified=verified, original=original, derived=derived, load=load,
    )


def test_ordered_pages_and_exact_metadata_projection(stores, capsys, monkeypatch):
    monkeypatch.setattr(chunk_cli.time, "monotonic", lambda: 100.0)
    assert chunk_cli.main(_args()) == 0
    first = capsys.readouterr()
    assert first.err == ""
    assert json.loads(first.out) == {
        "bundle_id": _BUNDLE, "revision_id": _REVISION, "adapter": "pdf_extraction",
        "status": "partial_visual_needed", "total": 130, "offset": 0,
        "chunk_ids": list(stores.ids[:128]), "next_offset": 128,
    }
    assert chunk_cli.main(_args() + ["--offset", "128", "--limit", "1"]) == 0
    second = json.loads(capsys.readouterr().out)
    assert second["offset"] == 128 and second["next_offset"] == 129
    assert second["chunk_ids"] == [stores.ids[128]]
    assert chunk_cli.main(_args() + ["--offset", "129"]) == 0
    last = json.loads(capsys.readouterr().out)
    assert last["offset"] == 129 and last["next_offset"] is None
    assert last["chunk_ids"] == [stores.ids[129]]
    assert stores.calls == [
        ("original", "/original", 130.0), ("derived", "/derived", 130.0),
        "close derived", "close original",
    ] * 3
    stores.load.assert_called_with(stores.original, stores.derived, _BUNDLE)


def test_empty_verified_result_and_range_refusal(stores, capsys):
    stores.verified.chunks = ()
    assert chunk_cli.main(_args()) == 0
    page = json.loads(capsys.readouterr().out)
    assert page["total"] == page["offset"] == 0
    assert page["chunk_ids"] == [] and page["next_offset"] is None
    assert chunk_cli.main(_args() + ["--offset", "1"]) == 2
    assert json.loads(capsys.readouterr().out) == {"error": "invalid_input"}
    stores.verified.chunks = (SimpleNamespace(chunk_id=stores.ids[0]),)
    assert chunk_cli.main(_args() + ["--offset", "1"]) == 2
    assert json.loads(capsys.readouterr().out) == {"error": "invalid_input"}


@pytest.mark.parametrize("extra", [
    ["--offset", "00"], ["--offset", "-1"], ["--offset", "١"], ["--offset", "99999"],
    ["--limit", "+1"], ["--limit", "0"], ["--limit", "129"], ["--limit", "1.0"],
    ["--bundle", "A" * 64], ["--bundle", "sha256:" + _BUNDLE],
    ["--original-store", "private-relative"], ["--derived-store", "/private/../other"],
])
def test_bad_arguments_refuse_before_storage(stores, capsys, extra):
    assert chunk_cli.main(_args() + extra) == 2
    assert json.loads(capsys.readouterr().out) == {"error": "invalid_input"}
    assert stores.calls == []
    stores.load.assert_not_called()


def test_missing_existing_stores_create_nothing(tmp_path, capsys):
    missing_original = tmp_path / "private-original"
    missing_derived = tmp_path / "private-derived"
    assert chunk_cli.main(_args(str(missing_original), str(missing_derived))) == 1
    assert json.loads(capsys.readouterr().out) == {"error": "ingestion_failed"}
    assert list(tmp_path.iterdir()) == []
    original = tmp_path / "original"
    store = OriginalStore(original)
    store.close()
    assert chunk_cli.main(_args(str(original), str(missing_derived))) == 1
    assert json.loads(capsys.readouterr().out) == {"error": "ingestion_failed"}
    assert not missing_derived.exists()


def test_duplicate_ids_cannot_be_listed(stores, capsys):
    stores.verified.chunks = (stores.verified.chunks[0],) * 2
    assert chunk_cli.main(_args()) == 1
    assert json.loads(capsys.readouterr().out) == {"error": "ingestion_failed"}


def test_verification_failure_and_cleanup_are_private(stores, capsys):
    stores.load.side_effect = ValueError("synthetic private detail")
    stores.derived.close.side_effect = OSError("synthetic private cleanup detail")
    assert chunk_cli.main(_args()) == 1
    assert json.loads(capsys.readouterr().out) == {"error": "ingestion_failed"}
    stores.derived.close.assert_called_once_with()
    stores.original.close.assert_called_once_with()


def test_read_interruption_is_preserved_through_cleanup(stores):
    fault = KeyboardInterrupt("synthetic interruption")
    stores.load.side_effect = fault
    stores.derived.close.side_effect = OSError("synthetic private cleanup detail")
    with pytest.raises(KeyboardInterrupt) as caught:
        chunk_cli.main(_args())
    assert caught.value is fault
    stores.derived.close.assert_called_once_with()
    stores.original.close.assert_called_once_with()


def test_deadline_includes_cleanup(stores, capsys, monkeypatch):
    now = [100.0]
    monkeypatch.setattr(chunk_cli.time, "monotonic", lambda: now[0])

    def close_original():
        now[0] = 130.0

    stores.original.close.side_effect = close_original
    assert chunk_cli.main(_args()) == 1
    assert json.loads(capsys.readouterr().out) == {"error": "ingestion_failed"}
    stores.derived.close.assert_called_once_with()
    stores.original.close.assert_called_once_with()


def test_help_mentions_private_targets_without_loading(stores, capsys):
    with pytest.raises(SystemExit) as caught:
        chunk_cli.main(["targets", "--help"])
    assert caught.value.code == 0
    assert "private chunk IDs" in capsys.readouterr().out
    assert stores.calls == []
