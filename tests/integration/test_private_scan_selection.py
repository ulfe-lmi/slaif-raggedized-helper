"""Checked visual selection over a synthetic reviewed PDF and owned stores."""

from contextlib import closing
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import context_command_input
from slaif_raggedized_helper import private_scan_selection as selection
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_online_page_inventory import prepare_stored_page_inventory
from slaif_raggedized_helper.private_scan_roster import scan_roster_bytes
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_citation_source import _write_private
from test_private_scan_answer_journey import _PNG
from test_private_scan_owned_journey import (
    owned_scan,  # noqa: F401
    scan,  # noqa: F401
    serving,  # noqa: F401
)


@pytest.fixture
def selected(owned_scan, tmp_path):  # noqa: F811
    session = owned_scan.serving
    pages = (session.chosen, session.other)
    end = session.end
    inventory = prepare_stored_page_inventory(
        owned_scan.roots.originals, tuple((page.work.binding, _PNG) for page in pages),
        max_pages=2, max_bytes=2 * len(_PNG), end=end,
    )
    directory = tmp_path / "selected"
    directory.mkdir(mode=0o700)
    path = directory / "roster.json"
    raw = scan_roster_bytes(pages, generation=1, end=end)
    _write_private(path, raw)
    reviews = []

    def authorize(page, cutoff):
        reviews.append((page, cutoff))
        return page in pages and cutoff is end

    approved = selection.ScanSelection(
        path=str(path), expected_sha256=sha256(raw).hexdigest(),
        generation=1, authorize_review=authorize,
    )
    options = dict(
        inventory=inventory, store_roots=owned_scan.roots,
        aggregate_read_cap=pages[0].revision.source.size, byte_ceiling=4096,
        body_cap_bytes=4096, end=end,
    )
    return owned_scan, pages, approved, options, reviews


@pytest.fixture
def stores(monkeypatch):
    opened, closed_originals, closed_derived = [], [], []
    real_open = OriginalStore._open_existing
    original_close, derived_close = OriginalStore.close, Store.close

    def open_original(root, *, end):
        result = real_open(root, end=end)
        opened.append((result, end))
        return result

    def close_original(store):
        original_close(store)
        closed_originals.append(store)

    def close_derived(store):
        derived_close(store)
        closed_derived.append(store)

    monkeypatch.setattr(OriginalStore, "_open_existing", staticmethod(open_original))
    monkeypatch.setattr(OriginalStore, "close", close_original)
    monkeypatch.setattr(Store, "close", close_derived)
    return opened, closed_originals, closed_derived


def test_current_selection_and_prepared_bindings(selected, stores):
    owned, pages, approved, options, reviews = selected
    end = options["end"]
    assert selection.scan_selection_current(approved, pages, end=end) is True
    assert reviews == [(page, end) for page in pages]
    assert stores == ([], [], [])
    assert selection.prepare_scan_selection(approved, pages, **options) == {
        pages[0].revision.revision_id: owned.revisions[pages[0].revision.revision_id],
    }
    opened, originals, derived = stores
    (original, observed_end), = opened
    assert observed_end is end
    assert originals == [original] and original._closed
    assert len(derived) == 2 and all(store._closed for store in derived)


def _assert_refused(approved, pages, options):
    with pytest.raises(ValueError, match="^private scan selection refused$") as caught:
        selection.prepare_scan_selection(approved, pages, **options)
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize(
    "case", ["stale-pin", "overbroad", "aggregate-cap", "image-cap", "source-cap"],
)
def test_prepare_refuses_without_partial_bindings(selected, stores, case):
    owned, pages, approved, options, reviews = selected
    opened, originals, derived = stores
    if case == "stale-pin":
        approved = replace(approved, expected_sha256="0" * 64)
        assert selection.scan_selection_current(approved, pages, end=options["end"]) is False
    elif case == "overbroad":
        options["inventory"] = owned.pages.inventory
    elif case == "aggregate-cap":
        options["aggregate_read_cap"] -= 1
    elif case == "image-cap":
        options["body_cap_bytes"] = len(_PNG) - 1
    else:
        options["byte_ceiling"] = pages[0].revision.source.size - 1
    _assert_refused(approved, pages, options)
    if case in {"stale-pin", "overbroad", "aggregate-cap"}:
        assert opened == originals == derived == reviews == []
    else:
        assert len(opened) == len(originals) == 1 and originals[0]._closed
        assert len(derived) == 2 and all(store._closed for store in derived)


@pytest.mark.parametrize("operation", ["current", "prepare"])
@pytest.mark.parametrize(
    "change", ["file", "callback", "generation", "pin", "path", "review", "truthy"],
)
def test_review_changes_refuse(selected, tmp_path, change, operation):
    _, pages, initial, options, reviews = selected
    end = options["end"]
    path = Path(initial.path)
    next_path = path.with_name("next.json")
    _write_private(next_path, scan_roster_bytes(pages, generation=2, end=end))
    same_path = tmp_path / "same.json"
    _write_private(same_path, path.read_bytes())

    def review(page, cutoff):
        assert initial.authorize_review(page, cutoff)
        if change == "file":
            if len(reviews) == 1:
                next_path.replace(path)
        elif change == "callback":
            object.__setattr__(approved, "authorize_review", initial.authorize_review)
        elif change == "generation":
            object.__setattr__(approved, "generation", 2)
        elif change == "pin":
            object.__setattr__(approved, "expected_sha256", "0" * 64)
        elif change == "path":
            object.__setattr__(approved, "path", str(same_path))
        elif change == "review":
            return False
        elif change == "truthy":
            return 1
        return True

    approved = replace(initial, authorize_review=review)
    if operation == "current":
        assert selection.scan_selection_current(approved, pages, end=end) is False
    else:
        _assert_refused(approved, pages, options)
    assert reviews and all(cutoff is end for _, cutoff in reviews)


def test_late_release_withholds_bindings_and_allows_clean_reopen(selected, stores, monkeypatch):
    owned, pages, approved, options, _ = selected
    end = options["end"]
    real_rows = selection._roster_rows

    def rows(*args):
        result = real_rows(*args)
        late.setattr(context_command_input, "time", SimpleNamespace(monotonic=lambda: end))
        return result

    with monkeypatch.context() as late:
        late.setattr(selection, "_roster_rows", rows)
        _assert_refused(approved, pages, options)
    opened, originals, derived = stores
    assert len(opened) == len(originals) == 1 and originals[0]._closed
    assert len(derived) == 2 and all(store._closed for store in derived)
    assert selection.prepare_scan_selection(approved, pages, **options) == {
        pages[0].revision.revision_id: owned.revisions[pages[0].revision.revision_id],
    }


def test_review_interruption_propagates_and_allows_clean_reopen(selected, stores):
    owned, pages, approved, options, _ = selected
    interruption = KeyboardInterrupt("synthetic review interruption")

    def interrupt(page, cutoff):
        if page is pages[1]:
            raise interruption
        return True

    interrupted = replace(approved, authorize_review=interrupt)
    with pytest.raises(KeyboardInterrupt) as caught:
        selection.scan_selection_current(interrupted, pages, end=options["end"])
    assert caught.value is interruption and stores == ([], [], [])
    with pytest.raises(KeyboardInterrupt) as caught:
        selection.prepare_scan_selection(interrupted, pages, **options)
    assert caught.value is interruption
    opened, originals, derived = stores
    assert len(opened) == len(originals) == 1 and originals[0]._closed
    assert derived and all(store._closed for store in derived)
    end = options["end"]
    with closing(OriginalStore._open_existing(owned.roots.originals, end=end)) as original:
        revision, _ = original.read_verified(pages[0].revision.revision_id, max_bytes=4096)
        assert revision == pages[0].revision
    assert selection.prepare_scan_selection(approved, pages, **options) == {
        pages[0].revision.revision_id: owned.revisions[pages[0].revision.revision_id],
    }
