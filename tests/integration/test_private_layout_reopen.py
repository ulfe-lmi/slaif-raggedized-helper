"""Reopen ordered layout support through the synthetic original and policy stores."""

from contextlib import closing
from dataclasses import replace
import json
from time import monotonic

import pytest

from slaif_raggedized_helper import private_scan_reopen as reopen
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_online_page_inventory import PageInventory
from slaif_raggedized_helper.private_scan_citation import stage_layout_citations
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_layout_citations import prepare_layout, prepared
from test_private_scan_reopen import _REFUSAL, _TOKEN, _unexpected, held, publish, scan

__all__ = ["held", "prepare_layout", "prepared", "publish", "scan"]


@pytest.fixture
def follow(scan, prepared, publish):  # noqa: F811
    reader, withdraw = publish()
    end = monotonic() + 10.0
    page = prepared["page"]
    with closing(OriginalStore._open_existing(scan.root, end=end)) as originals:
        options = dict(
            root=scan.root, answer=prepared["answer"], page=page, reader=reader,
            supplied_bytes=_TOKEN, restrictions=scan.restrictions, inventory=scan.inventory,
            originals=originals, request_id=prepared["request_id"], byte_ceiling=65536,
            image_ceiling=len(scan.inventory.lookup(page.work.binding.image_ref.image_id).png),
            authorize=lambda candidate, cutoff: candidate == page and cutoff == end,
            end=end,
        )
        yield options, withdraw
        assert not originals._closed
    assert originals._closed


def _refused(options, **changes):
    with pytest.raises(ValueError, match=_REFUSAL) as caught:
        reopen.reopen_layout_citations(**(options | changes))
    assert caught.value.__cause__ is caught.value.__context__ is None


def test_fresh_projection_stages_exact_order(prepared, follow, monkeypatch):  # noqa: F811
    options, _ = follow
    expected = stage_layout_citations(**prepared)
    read = OriginalStore.read_verified
    projection = reopen.read_reviewed_page_projection
    trace = []

    def read_original(owner, revision, *, max_bytes):
        assert owner is options["originals"]
        trace.append("original")
        return read(owner, revision, max_bytes=max_bytes)

    def fresh_projection(*args, **kwargs):
        trace.append("projection")
        return projection(*args, **kwargs)

    def approve(candidate, cutoff):
        assert candidate == options["page"] and candidate is not options["page"]
        assert cutoff == options["end"]
        trace.append("review")
        return True

    monkeypatch.setattr(OriginalStore, "read_verified", read_original)
    monkeypatch.setattr(reopen, "read_reviewed_page_projection", fresh_projection)
    result = reopen.reopen_layout_citations(**(options | dict(authorize=approve)))
    assert result == expected
    assert trace == ["review", "original", "projection", "review", "review", "review", "review"]
    assert [json.loads(raw)["source_span"]["anchor"] for raw in result] == [
        "page:1:line:1", "page:1:line:2", "page:1:line:4", "page:1:line:3", "page:1:line:5",
    ]
    total = sum(map(len, result))
    assert reopen.reopen_layout_citations(**(options | dict(byte_ceiling=total))) == result
    _refused(options, byte_ceiling=total - 1)


@pytest.mark.parametrize("change", ["review", "policy", "position", "selection", "deadline"])
def test_callback_drift_withholds_support(follow, monkeypatch, change):
    options, withdraw = follow
    answer = options["answer"]
    checks = []
    real_recheck = reopen.SourceReadAuthorization.recheck

    def recheck(owner, **kwargs):
        checks.append(True)
        return real_recheck(owner, **kwargs)

    def review(candidate, cutoff):
        assert candidate == options["page"] and cutoff == options["end"]
        if change == "policy":
            withdraw()
        elif change == "position":
            object.__setattr__(answer.choice, "positions", (True, *answer.choice.positions[1:]))
        elif change == "selection":
            object.__setattr__(answer.observation, "choice", True)
        elif change == "deadline":
            monkeypatch.setattr(reopen, "monotonic", lambda: cutoff)
        return 1 if change == "review" else True

    monkeypatch.setattr(reopen.SourceReadAuthorization, "recheck", recheck)
    monkeypatch.setattr(PageInventory, "lookup", _unexpected)
    _refused(options, authorize=review)
    if change == "review":
        assert len(checks) == 2


def test_manifest_withdrawal_prevents_staging(follow, monkeypatch):
    options, withdraw = follow
    load = Store.load

    def load_then_withdraw(owner, locator):
        snapshot = load(owner, locator)
        withdraw()
        return snapshot

    monkeypatch.setattr(Store, "load", load_then_withdraw)
    _refused(options)


@pytest.mark.parametrize("change", ["original", "inventory", "work", "choice", "selection"])
def test_reopen_refuses_different_inputs(follow, scan, monkeypatch, tmp_path, change):  # noqa: F811
    options, _ = follow
    page, answer = options["page"], options["answer"]
    if change == "original":
        empty = str(tmp_path / "empty-originals")
        with closing(OriginalStore(empty)):
            pass
        with closing(OriginalStore._open_existing(empty, end=options["end"])) as originals:
            _refused(options, originals=originals)
            assert not originals._closed
    elif change == "inventory":
        record = scan.inventory.lookup(scan.pages[1].work.binding.image_ref.image_id)
        monkeypatch.setattr(PageInventory, "lookup", lambda *args: record)
        _refused(options)
    elif change == "work":
        _refused(options, page=replace(page, work=scan.pages[0].work))
    elif change == "choice":
        different = replace(answer.choice, positions=(1, 2, 4, 3, 7))
        _refused(options, answer=replace(answer, choice=different))
    else:
        _refused(options, answer=replace(answer, observation=replace(answer.observation, choice=2)))


def test_nonordinary_review_interruption_propagates(follow):
    options, _ = follow
    interrupted = KeyboardInterrupt()

    def interrupt(*args):
        raise interrupted

    with pytest.raises(KeyboardInterrupt) as caught:
        reopen.reopen_layout_citations(**(options | dict(authorize=interrupt)))
    assert caught.value is interrupted
    frame, = [entry.frame for entry in caught.traceback if entry.name == "reopen_layout_citations"]
    assert frame.f_locals["supplied_bytes"] is None
