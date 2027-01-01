"""Offline recovery of a pinned synthetic scan selection."""

import json
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import pytest

from slaif_raggedized_helper import private_page_render as render
from slaif_raggedized_helper import private_scan_restart as restart
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.source_evidence import _json
from test_private_citation_source import _write_private
from test_private_scan_answer_journey import _PNG
from test_private_scan_owned_journey import (
    owned_scan,  # noqa: F401
    scan,  # noqa: F401
    serving,  # noqa: F401
)
from test_private_scan_selection import selected  # noqa: F401


@pytest.fixture
def recovery(selected, monkeypatch):  # noqa: F811
    _, pages, selection, options, reviews = selected
    options = dict(options)
    options.pop("inventory")
    end = options["end"]
    calls = []

    def resolve(row, cutoff):
        calls.append(("resolve", row.page_number))
        assert cutoff is end
        page = next(p for p in pages if p.work.binding.page_number == row.page_number)
        work = page.work
        return restart.ApprovedScanProducer(
            work.model, work.backend_fingerprint, work.projector_fingerprint,
            work.producer_fingerprint,
        )

    def rerender(pdf, revision, digest, number, *, tool_sha256, runtime_sha256,
                 end, remaining_bytes):
        calls.append(("render", number))
        assert end is options["end"]
        assert tool_sha256 == "1" * 64 and runtime_sha256 == "2" * 64
        assert sha256(pdf).hexdigest() == digest and remaining_bytes >= len(_PNG)
        binding = next(p.work.binding for p in pages if p.work.binding.page_number == number)
        assert binding.source_revision == revision and binding.original_sha256 == digest
        return binding, _PNG

    monkeypatch.setattr(render, "_render_page", rerender)
    options.update(resolve_approved_work=resolve, tool_sha256="1" * 64, runtime_sha256="2" * 64,
                   max_pages=2, max_bytes=2 * len(_PNG))
    return pages, selection, options, calls, reviews


def _refused(selection, options):
    with pytest.raises(ValueError, match="^private scan restart refused$") as caught:
        restart.prepare_restarted_scan_selection(selection, **options)
    assert caught.value.__cause__ is caught.value.__context__ is None


def _replace_roster(selection, raw):
    path = Path(selection.path)
    path.unlink()
    _write_private(path, raw)
    return replace(selection, expected_sha256=sha256(raw).hexdigest())


@pytest.mark.parametrize("reverse", [False, True])
def test_recovery_keeps_pinned_order_and_exact_inventory(recovery, reverse):
    expected, selection, options, calls, reviews = recovery
    if reverse:
        data = json.loads(Path(selection.path).read_bytes())
        data["pages"].reverse()
        selection = _replace_roster(selection, _json(data))
        expected = expected[::-1]
    pages, inventory = restart.prepare_restarted_scan_selection(selection, **options)
    assert pages == expected
    numbers = [page.work.binding.page_number for page in expected]
    assert calls == [(phase, number) for phase in ("resolve", "render") for number in numbers]
    assert reviews and all(page in expected and end is options["end"] for page, end in reviews)
    for page in pages:
        record = inventory.lookup(page.work.binding.image_ref.image_id)
        assert (record.revision, record.binding, record.png) == (
            page.revision, page.work.binding, _PNG,
        )


@pytest.mark.parametrize("case", [
    "pin", "generation", "shape", "noncanonical", "duplicate-coordinate", "duplicate-image",
    "bool-page", "order", "page-cap", "byte-cap", "aggregate-cap", "zero-aggregate-cap", "expired",
])
def test_refuses_before_resolver_or_render(recovery, case):
    _, selection, options, calls, reviews = recovery
    data = json.loads(Path(selection.path).read_bytes())
    if case == "pin":
        selection = replace(selection, expected_sha256="0" * 64)
    elif case == "generation":
        selection = replace(selection, generation=2)
    elif case == "shape":
        data["pages"][0]["extra"] = 1
        selection = _replace_roster(selection, _json(data))
    elif case == "noncanonical":
        selection = _replace_roster(selection, json.dumps(data).encode())
    elif case == "duplicate-coordinate":
        data["pages"][1]["page_number"] = data["pages"][0]["page_number"]
        selection = _replace_roster(selection, _json(data))
    elif case == "duplicate-image":
        data["pages"][1]["image_id"] = data["pages"][0]["image_id"]
        selection = _replace_roster(selection, _json(data))
    elif case == "bool-page":
        data["pages"][0]["page_number"] = True
        selection = _replace_roster(selection, _json(data))
    elif case == "order":
        data["pages"].reverse()
        _replace_roster(selection, _json(data))
    elif case == "page-cap":
        options["max_pages"] = 1
    elif case == "byte-cap":
        options["max_bytes"] = True
    elif case == "aggregate-cap":
        options["aggregate_read_cap"] = -1
    elif case == "zero-aggregate-cap":
        options["aggregate_read_cap"] = 0
    else:
        options["end"] = 0.0
    _refused(selection, options)
    assert calls == reviews == []


@pytest.mark.parametrize("case", [
    "producer", "render", "source", "scope", "work", "manifest", "resolver-pin-drift",
    "resolver-selection-drift", "review-withdrawal", "review-pin-drift", "close",
])
def test_refuses_mismatches_drift_and_faults(recovery, monkeypatch, case):
    _, selection, options, calls, reviews = recovery
    resolve = options["resolve_approved_work"]
    render_page = render._render_page
    data = json.loads(Path(selection.path).read_bytes())
    if case == "producer":
        def different_producer(row, end):
            return replace(resolve(row, end), producer_fingerprint="sha256:" + "a" * 64)

        options["resolve_approved_work"] = different_producer
    elif case == "render":
        def different_render(*args, **kwargs):
            binding, png = render_page(*args, **kwargs)
            return replace(binding, renderer_fingerprint="sha256:" + "a" * 64), png

        monkeypatch.setattr(render, "_render_page", different_render)
    elif case in ("source", "scope", "work", "manifest"):
        field, value = {
            "source": ("revision_id", "sha256:" + "a" * 64),
            "scope": ("scope_fingerprint", "sha256:" + "a" * 64),
            "work": ("work_key", "sha256:" + "a" * 64),
            "manifest": ("manifest_id", data["pages"][1]["manifest_id"]),
        }[case]
        data["pages"][0][field] = value
        selection = _replace_roster(selection, _json(data))
    elif case.startswith("resolver-"):
        def drift(row, end):
            producer = resolve(row, end)
            if case == "resolver-pin-drift":
                _replace_roster(selection, b"{}")
            else:
                object.__setattr__(selection, "generation", 2)
            return producer

        options["resolve_approved_work"] = drift
    elif case.startswith("review-"):
        review = selection.authorize_review

        def changed_review(page, end):
            approved = review(page, end)
            if len(reviews) == 2:
                if case == "review-pin-drift":
                    _replace_roster(selection, b"{}")
                else:
                    return False
            return approved

        selection = replace(selection, authorize_review=changed_review)
    else:
        close = Store.close

        def failed_close(store):
            close(store)
            raise OSError("synthetic close fault")

        monkeypatch.setattr(Store, "close", failed_close)
    _refused(selection, options)
    if case.startswith("resolver-"):
        assert [phase for phase, _ in calls] == ["resolve"]
    if case in ("producer", "render", "source", "scope", "work"):
        assert not reviews


@pytest.mark.parametrize("phase", ["resolver", "render", "review", "close"])
def test_restart_preserves_process_interruption(recovery, monkeypatch, phase):
    _, selection, options, _, _ = recovery
    signal = KeyboardInterrupt()

    def interrupt(*args, **kwargs):
        raise signal

    if phase == "resolver":
        options["resolve_approved_work"] = interrupt
    elif phase == "render":
        monkeypatch.setattr(render, "_render_page", interrupt)
    elif phase == "review":
        selection = replace(selection, authorize_review=interrupt)
    else:
        close = Store.close

        def interrupted_close(store):
            close(store)
            raise signal

        monkeypatch.setattr(Store, "close", interrupted_close)
    with pytest.raises(KeyboardInterrupt) as caught:
        restart.prepare_restarted_scan_selection(selection, **options)
    assert caught.value is signal


class _StringSubclass(str):
    pass


@pytest.mark.parametrize("observation_format", [
    None, True, b"layout-v1", "layout-v2", _StringSubclass("layout-v1"),
])
def test_bad_producer_format_refuses_before_render(recovery, observation_format):
    _, selection, options, calls, reviews = recovery
    resolve = options["resolve_approved_work"]

    def malformed(row, end):
        producer = resolve(row, end)
        return replace(producer, observation_format=observation_format)

    _refused(selection, options | {"resolve_approved_work": malformed})
    assert [phase for phase, _ in calls] == ["resolve"]
    assert not reviews


def test_layout_producer_does_not_recover_a_literal_work_key(recovery):
    _, selection, options, calls, reviews = recovery
    resolve = options["resolve_approved_work"]

    def mismatched(row, end):
        return replace(resolve(row, end), observation_format="layout-v1")

    _refused(selection, options | {"resolve_approved_work": mismatched})
    assert [phase for phase, _ in calls] == ["resolve", "resolve", "render", "render"]
    assert not reviews
