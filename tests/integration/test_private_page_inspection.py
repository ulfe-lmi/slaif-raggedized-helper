"""Private inspection through the actual retained page path and synthetic I/O."""

from dataclasses import replace
import json
from pathlib import Path
from time import monotonic

import pytest

from slaif_raggedized_helper import private_page_inspection as inspection
from slaif_raggedized_helper import private_page_render_process as renderer
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_page_layout import PageLayout
from slaif_raggedized_helper.private_scan_restart import ApprovedScanProducer
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_page_layout_journey import _LAYOUT
from test_private_page_observation_journey import _LINES, _PNG, _provider_response, page  # noqa: F401
from test_private_page_preparation import _FIRST, _LATER, _USAGE, setup  # noqa: F401

_TOOL, _RUNTIME = "1" * 64, "2" * 64
_REFUSED = "^private page inspection refused$"


@pytest.fixture
def inspected(page, setup, tmp_path, monkeypatch):  # noqa: F811
    state, prepared = setup
    work = prepared["work"]
    derived = tmp_path / "derived"
    derived.mkdir(mode=0o700)
    end = prepared["end"]
    events, opened = [], []

    def source(revision, number, cutoff):
        events.append("source")
        assert revision == page.record.revision.revision_id and number == 1
        assert type(cutoff) is float and monotonic() < cutoff <= end
        return True

    def phase(candidate, kind, cutoff):
        events.append(kind)
        assert candidate.binding.source_revision == page.record.revision.revision_id
        assert monotonic() < cutoff <= end
        return True

    def inspect(candidate, manifest, cutoff):
        events.append("inspection")
        assert candidate.binding.source_revision == page.record.revision.revision_id
        assert len(manifest) == 64 and cutoff is end
        return True

    def render(pdf, number, *, tool_sha256, end):
        events.append("render")
        assert pdf == page.original and number == 1 and tool_sha256 == _TOOL
        assert end is prepared["end"]
        return _PNG

    def observe(request, payload, render_attempt, cutoff):
        assert request.images[0].source_revision == page.record.revision.revision_id
        assert monotonic() < cutoff <= end
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=work.backend_fingerprint, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-page-count", context_capacity=256,
            render_attempt=render_attempt,
        )

    open_existing = OriginalStore._open_existing

    def open_store(root, *, end):
        assert events and "source" in events
        store = open_existing(root, end=end)
        opened.append(store)
        return store

    monkeypatch.setattr(OriginalStore, "_open_existing", staticmethod(open_store))
    monkeypatch.setattr(renderer, "render_page_bytes", render)
    options = dict(
        originals_root=page.root, revision_id=page.record.revision.revision_id, page=1,
        derived_root=str(derived), attempt_root=prepared["attempt_root"],
        tool_sha256=_TOOL, runtime_sha256=_RUNTIME,
        producer=ApprovedScanProducer(
            work.model, work.backend_fingerprint, work.projector_fingerprint,
            work.producer_fingerprint, observation_format="literal-v1",
        ),
        request_id=_FIRST, config=prepared["config"], transport=prepared["transport"],
        budget=replace(prepared["budget"], observe=GatewayRenderedBudgetObserverWithEnd(observe)),
        authorize_source=source, authorize=phase,
        authorize_inspection=inspect, end=end,
    )
    yield options, events, state, opened
    assert all(store._closed for store in opened)


def test_inspection_is_provisional_and_reuse_keeps_original_receipt(inspected):
    options, events, state, _ = inspected
    result = inspection.prepare_page_inspection(**options)
    assert type(result) is inspection.PageInspection
    assert result.receipt.status == "retained" and result.receipt.request_id == _FIRST
    assert result.receipt.usage == result.observation.usage == _USAGE
    assert result.observation.transcription.lines == _LINES
    assert result.work.binding.source_revision == result.revision.revision_id
    assert result.work.observation_format == "literal-v1" and result.png == _PNG
    assert events.index("source") < events.index("render") < events.index("infer")
    assert events.index("reopen") < events.index("inspection") and events.count("inspection") == 2
    reused = inspection.prepare_page_inspection(**(options | {"request_id": _LATER}))
    assert reused.receipt == replace(result.receipt, status="reused")
    assert reused.observation == result.observation and len(state.posts) == 1


def test_inspection_supports_explicit_layout_with_optional_usage(inspected, monkeypatch):
    options, _, _, _ = inspected
    posts = []

    def post(owner, path, body, *, deadline):
        posts.append((owner, path, deadline))
        return 200, _provider_response(json.dumps(_LAYOUT), None)

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    producer = replace(options["producer"], observation_format="layout-v1")
    layout_options = options | {"producer": producer}
    result = inspection.prepare_page_inspection(**layout_options)
    assert result.work.observation_format == "layout-v1"
    assert type(result.observation.transcription) is PageLayout
    assert result.observation.transcription.lines == _LAYOUT["lines"]
    assert result.receipt.usage is result.observation.usage is None
    reused = inspection.prepare_page_inspection(**(layout_options | {"request_id": _LATER}))
    assert reused.receipt == replace(result.receipt, status="reused")
    assert len(posts) == 1


@pytest.mark.parametrize("case", ["initial", "root-alias", "page", "format", "pin", "expired"])
def test_inspection_refuses_before_read(inspected, case):
    options, events, state, opened = inspected
    changes = {
        "initial": {"authorize_source": lambda *args: 1},
        "root-alias": {"derived_root": options["attempt_root"]},
        "page": {"page": True},
        "format": {"producer": replace(options["producer"], observation_format="auto")},
        "pin": {"runtime_sha256": "incorrect"},
        "expired": {"end": monotonic() - 1},
    }
    _refused(options | changes[case])
    assert opened == events == state.posts == []


def _refused(options):
    with pytest.raises(ValueError, match=_REFUSED) as caught:
        inspection.prepare_page_inspection(**options)
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize("case", ["binding", "producer", "root", "original", "infer", "cutoff"])
def test_inspection_refuses_drift_before_dispatch(inspected, monkeypatch, case):
    options, events, state, _ = inspected
    real_render = inspection.render_stored_citation_page
    real_phase = options["authorize"]

    def render(*args, **kwargs):
        binding, png = real_render(*args, **kwargs)
        if case == "binding":
            binding = replace(binding, page_number=2)
        return binding, png

    def phase(candidate, kind, cutoff):
        real_phase(candidate, kind, cutoff)
        if kind != "infer":
            return True
        if case == "producer":
            object.__setattr__(options["producer"], "observation_format", "layout-v1")
        elif case == "root":
            root = Path(options["derived_root"])
            root.rename(root.with_name("previous"))
            root.mkdir(mode=0o700)
        elif case == "original":
            blob, = (Path(options["originals_root"]) / "blobs").iterdir()
            blob.unlink()
        elif case == "cutoff":
            monkeypatch.setattr(inspection, "_check_end", lambda cutoff: _expired())
        return case != "infer"

    monkeypatch.setattr(inspection, "render_stored_citation_page", render)
    _refused(options | {"authorize": phase})
    assert "render" in events and "inspection" not in events and state.posts == []
    assert ("infer" in events) == (case != "binding")


def _expired():
    raise ValueError("synthetic deadline reached")


def test_inspection_rechecks_original_after_budget_observer(inspected):
    options, events, state, _ = inspected
    budget = options["budget"]

    def observe(*args):
        observed = budget.observe.callback(*args)
        events.append("budget")
        blob, = (Path(options["originals_root"]) / "blobs").iterdir()
        blob.unlink()
        return observed

    guarded_budget = replace(budget, observe=GatewayRenderedBudgetObserverWithEnd(observe))
    _refused(options | {"budget": guarded_budget})
    assert events.index("infer") < events.index("budget")
    assert "inspection" not in events and state.posts == []


@pytest.mark.parametrize("case", ["inspection", "late-source", "request", "usage", "unresolved"])
def test_inspection_late_refusal_preserves_single_attempt(inspected, monkeypatch, case):
    options, events, state, _ = inspected
    reader = inspection.read_observation
    inspect = options["authorize_inspection"]
    source = options["authorize_source"]
    deny_source = False

    def read(*args, **kwargs):
        result = reader(*args, **kwargs)
        if case == "request":
            return replace(result, request_id=_LATER)
        if case == "usage":
            return replace(result, usage=None)
        return result

    def approve(*args):
        nonlocal deny_source
        inspect(*args)
        deny_source = case == "late-source"
        return case != "inspection"

    if case == "unresolved":
        state.reply = "unknown"
    monkeypatch.setattr(inspection, "read_observation", read)
    _refused(options | {
        "authorize_inspection": approve,
        "authorize_source": lambda *args: not deny_source and source(*args),
    })
    assert len(state.posts) == 1
    assert ("inspection" in events) == (case != "unresolved")
    monkeypatch.setattr(inspection, "read_observation", reader)
    if case == "unresolved":
        _refused(options | {"request_id": _LATER})
    else:
        reused = inspection.prepare_page_inspection(**(options | {"request_id": _LATER}))
        assert reused.receipt.status == "reused" and reused.receipt.request_id == _FIRST
    assert len(state.posts) == 1


def test_inspection_preserves_first_interruption_through_cleanup(inspected, monkeypatch):
    options, _, state, opened = inspected
    fault = KeyboardInterrupt("synthetic render interruption")
    real_close = OriginalStore.close

    def render(*args, **kwargs):
        raise fault

    def close(store):
        real_close(store)
        raise SystemExit("synthetic close interruption")

    monkeypatch.setattr(inspection, "render_stored_citation_page", render)
    monkeypatch.setattr(OriginalStore, "close", close)
    with pytest.raises(KeyboardInterrupt) as caught:
        inspection.prepare_page_inspection(**options)
    assert caught.value is fault and len(opened) == 1 and state.posts == []
