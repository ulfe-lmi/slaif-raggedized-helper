"""Private disposition and usage through the real scan journey with a synthetic post."""

from contextlib import closing
from dataclasses import fields, replace
import json
from time import monotonic

import pytest

from slaif_raggedized_helper import private_page_transcription as transcription
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_page_inventory import PageInventory
from slaif_raggedized_helper.private_page_observation_store import (
    publish_observation,
    read_observation,
)
from slaif_raggedized_helper.private_scan_answer import (
    ScanLineOutcome,
    answer_scan_line,
    observe_scan_line,
)
from slaif_raggedized_helper.provenance_records import catalog, reader_allows
from slaif_raggedized_helper.schema import GeneratorPurpose, UsageMetrics
from slaif_raggedized_helper.source_admission import OriginalStore
import test_private_scan_answer_journey as journey
from test_private_page_observation_journey import _provider_response

scan = journey.scan
_USAGE = {"input_tokens": 31, "output_tokens": 0}
_REFUSED = "^private scan line answer refused$"


@pytest.fixture
def run_scan(scan, monkeypatch):  # noqa: F811 - shared pytest fixture
    def run(status, reported_usage, call=observe_scan_line):
        pages = scan.pages
        grants = scan.grants
        question = "synthetic absent vocabulary"
        chosen = pages[0]
        if status != "no_hit":
            question = journey._QUESTION
        if status == "tied":
            grants = grants.model_copy(update={"labels": ("review", "staff")})
        if status == "duplicate":
            observation = read_observation(
                scan.root, chosen.manifest_id, chosen.work,
                authorize=lambda work, cutoff: work == chosen.work, end=monotonic() + 10.0,
            )
            lines = (journey._LINE, *observation.transcription.lines)
            observation = replace(
                observation, transcription=replace(observation.transcription, lines=lines),
            )
            with closing(Store(scan.root)) as store:
                manifest = publish_observation(store, chosen.work, observation)
            chosen = replace(chosen, manifest_id=manifest)
            pages = (chosen, *pages[1:])
        eligible = tuple(page for page in pages
                         if reader_allows(catalog((page.revision,))[0], grants, scan.restrictions))
        end = monotonic() + 15.0
        events = []
        quote_finished = False
        transport = GatewayTransport(scan.config.route.base_url, timeout_seconds=5.0)

        def authorize(current, cutoff):
            events.append("review")
            assert current == eligible and monotonic() < cutoff <= end
            with closing(OriginalStore._open_existing(scan.root, end=cutoff)) as store:
                for page in current:
                    revision, data = store.read_verified(page.revision.revision_id, max_bytes=4096)
                    assert revision == page.revision and data == scan.original
            return not (status == "withdrawal" and quote_finished)

        def allow_image(page, cutoff):
            events.append("image")
            assert page == chosen and monotonic() < cutoff <= end
            if status == "drift" and quote_finished:
                transport.timeout_seconds = 3.0
            return True

        def observe(request, payload, render_attempt, cutoff):
            events.append("budget")
            assert request.purpose is GeneratorPurpose.ANSWER
            assert request.images == [chosen.work.binding.image_ref]
            assert monotonic() < cutoff <= end
            return GatewayRenderedBudgetObservation(
                prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
                backend_fingerprint=scan.backend, template_build_id="synthetic-template",
                tokenizer_policy="synthetic-count-policy", context_capacity=256,
                render_attempt=render_attempt,
            )

        def post(owner, path, body, *, deadline):
            events.append("post")
            assert owner is transport and path == RESPONSES_PATH and monotonic() < deadline <= end
            quote = journey._LINE
            if status == "unsupported":
                quote = None
            if status == "unmatched":
                quote = quote.strip()
            payload = _provider_response(json.dumps({"quote": quote}), reported_usage)
            return 200, payload

        original_quote = transcription.quote_page
        original_lookup = PageInventory.lookup

        def track_quote(*args, **kwargs):
            nonlocal quote_finished
            result = original_quote(*args, **kwargs)
            events.append("completed")
            quote_finished = True
            return result

        def track_lookup(owner, image_id):
            events.append("lookup")
            assert owner is scan.inventory and image_id == chosen.work.binding.image_ref.image_id
            return original_lookup(owner, image_id)

        budget = GatewayRenderedBudgetRoute(
            256, "synthetic-count-policy", "synthetic-template",
            GatewayRenderedBudgetObserverWithEnd(observe),
        )
        with monkeypatch.context() as patch:
            patch.setattr(GatewayTransport, "post_json", post)
            patch.setattr(transcription, "quote_page", track_quote)
            patch.setattr(PageInventory, "lookup", track_lookup)
            options = dict(
                grants=grants, restrictions=scan.restrictions, authorize=authorize,
                inventory=scan.inventory, allow_image=allow_image, request_id=journey._REQUEST_ID,
                model=scan.model, projector_fingerprint=scan.projector, config=scan.config,
                transport=transport, budget=budget, end=end,
            )
            if status in {"withdrawal", "drift"}:
                with pytest.raises(ValueError, match=_REFUSED) as caught:
                    call(scan.root, pages, question, **options)
                assert caught.value.__cause__ is caught.value.__context__ is None
                return None, events
            return call(scan.root, pages, question, **options), events

    return run


@pytest.mark.parametrize("status", ["no_hit", "tied"])
def test_predispatch_outcomes_have_no_usage(run_scan, status):
    outcome, events = run_scan(status, None)
    assert type(outcome) is ScanLineOutcome
    assert (outcome.status, outcome.answer, outcome.usage) == (status, None, None)
    assert events and set(events) == {"review"}


@pytest.mark.parametrize("status", ["unsupported", "unmatched", "duplicate", "answered"])
@pytest.mark.parametrize("reported_usage", [_USAGE, None], ids=["known", "unavailable"])
def test_completed_outcomes_preserve_only_available_usage(run_scan, status, reported_usage):
    outcome, events = run_scan(status, reported_usage)
    assert type(outcome) is ScanLineOutcome and outcome.status == status
    expected = None if reported_usage is None else UsageMetrics(input_tokens=31, output_tokens=0)
    assert outcome.usage == expected
    assert events.count("post") == events.count("completed") == events.count("lookup") == 1
    assert "review" in events[events.index("completed") + 1:]
    if status == "answered":
        assert outcome.answer.block.text == outcome.answer.observation.quote == journey._LINE
        assert outcome.answer.block.anchor == "page:1:line:1"
        assert outcome.answer.block.origin == "visual_transcription"
        assert outcome.answer.observation.usage == expected
    else:
        assert outcome.answer is None
        assert tuple(field.name for field in fields(outcome)) == ("status", "answer", "usage")
        assert status not in repr(outcome) and journey._LINE not in repr(outcome)


@pytest.mark.parametrize("status", ["withdrawal", "drift"])
def test_final_withdrawal_or_drift_refuses_even_completed_quote(run_scan, status):
    outcome, events = run_scan(status, _USAGE)
    assert outcome is None
    assert events.count("post") == events.count("completed") == 1
    assert events[-1] == ("review" if status == "withdrawal" else "image")


@pytest.mark.parametrize("status", ["no_hit", "unsupported", "answered"])
def test_legacy_projection_has_the_same_callback_and_dispatch_sequence(run_scan, status):
    outcome, observed_events = run_scan(status, _USAGE)
    answer, answer_events = run_scan(status, _USAGE, call=answer_scan_line)
    assert answer == outcome.answer
    assert answer_events == observed_events
