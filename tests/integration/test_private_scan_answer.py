"""Reviewed scan lookup and original image selection with a synthetic quote seam."""

from dataclasses import dataclass, replace
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_page_transcription as transcription
from slaif_raggedized_helper import private_scan_answer as answer
from slaif_raggedized_helper.config import GeneratorConfig, RouteCapabilities, RouteConfig
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
    gateway_backend_fingerprint,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_page_inventory import (
    PageInventory,
    prepare_stored_page_inventory,
)
from slaif_raggedized_helper.private_visual_lookup import ReviewedPage
from slaif_raggedized_helper.provenance_records import Grants
from slaif_raggedized_helper.schema import UsageMetrics, fingerprint
from test_private_scan_lookup_journey import _LINES, _PNG, retained  # noqa: F401

_FAILURE = "private scan line answer refused"


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded fixture reached an unexpected operation")


@dataclass(frozen=True, slots=True, repr=False)
class _SyntheticQuote:
    binding: object
    request_id: str
    quote: str | None
    backend_fingerprint: str
    model: object
    projector_fingerprint: str
    prompt_fingerprint: str
    usage: UsageMetrics | None


@pytest.fixture
def world(retained, monkeypatch):  # noqa: F811
    root, _, records = retained
    pages = tuple(ReviewedPage(*row) for row in records)
    first, second, _ = pages
    end = monotonic() + 15.0
    inventory = prepare_stored_page_inventory(
        root, tuple((page.work.binding, _PNG) for page in pages),
        max_pages=3, max_bytes=3 * len(_PNG), end=end,
    )
    route = RouteConfig(
        base_url="http://127.0.0.1:1/v1", model=first.work.model.name, timeout_seconds=4.0,
        capabilities=RouteCapabilities(vision=True, json_mode=True),
    )
    config = GeneratorConfig(
        route=route, context_expected_tokens=1024, output_reserve_tokens=32,
        deadline_seconds=5.0, max_retries=0,
    )
    transport = GatewayTransport(route.base_url, timeout_seconds=4.0)
    budget = GatewayRenderedBudgetRoute(
        512, "synthetic-tokenizer", "synthetic-template",
        GatewayRenderedBudgetObserverWithEnd(_unexpected),
    )
    grants = Grants(schema_version=1, corpora=("scans",), versions=("1",), labels=("staff",))
    events = []
    calls = SimpleNamespace(
        root=root, pages=pages, end=end, inventory=inventory, grants=grants,
        model=first.work.model, projector=first.work.projector_fingerprint,
        config=config, transport=transport, budget=budget, events=events,
        quote_text=_LINES[0][0], selected=first, expected_eligible=(first, second),
        usage=UsageMetrics(input_tokens=42, output_tokens=7),
    )

    def authorize(eligible, cutoff):
        events.append(("authorize", cutoff))
        assert eligible == calls.expected_eligible and cutoff <= end
        return True

    def allow_image(selected, cutoff):
        events.append(("allow_image", cutoff))
        assert selected == calls.selected and cutoff <= end
        return True

    def quote_page(binding, png, **options):
        events.append(("quote", options["end"]))
        assert binding == calls.selected.work.binding and png is _PNG
        assert options["question"] == calls.question
        assert options["request_id"] == "synthetic-answer"
        assert options["model"] is calls.model
        assert options["projector_fingerprint"] == calls.projector
        assert options["config"] is config
        assert options["transport"] is transport and options["budget"] is budget
        assert options["end"] is end
        for cutoff in (end - 1.0, end - 1.0, end - 1.0, end):
            if options["authorize"](binding, cutoff) is not True:
                raise ValueError("synthetic guarded quote refused")
        return quote_type(
            binding=binding, request_id=options["request_id"], quote=calls.quote_text,
            backend_fingerprint=gateway_backend_fingerprint(route), model=options["model"],
            projector_fingerprint=options["projector_fingerprint"],
            prompt_fingerprint=fingerprint("synthetic quote prompt"), usage=calls.usage,
        )

    real_lookup = PageInventory.lookup

    def lookup(owner, image_id):
        events.append(("image", image_id))
        assert owner is calls.inventory
        assert image_id == calls.selected.work.binding.image_ref.image_id
        return real_lookup(owner, image_id)

    quote_type = getattr(transcription, "PageQuote", _SyntheticQuote)
    monkeypatch.setattr(transcription, "PageQuote", quote_type, raising=False)
    monkeypatch.setattr(transcription, "quote_page", quote_page, raising=False)
    monkeypatch.setattr(PageInventory, "lookup", lookup)
    calls.authorize = authorize
    calls.allow_image = allow_image
    return calls


def _answer(world, *, question="RAVEN", **overrides):
    world.question = question
    options = dict(
        root=world.root, pages=world.pages, question=question, grants=world.grants,
        authorize=world.authorize, inventory=world.inventory, allow_image=world.allow_image,
        request_id="synthetic-answer", model=world.model, projector_fingerprint=world.projector,
        config=world.config, transport=world.transport, budget=world.budget, end=world.end,
    )
    return answer.answer_scan_line(**(options | overrides))


def _refused(world, **overrides):
    with pytest.raises(ValueError) as caught:
        _answer(world, **overrides)
    assert caught.value.args == (_FAILURE,)
    assert caught.value.__cause__ is caught.value.__context__ is None


def _actions(world):
    return [event[0] for event in world.events]


def test_exact_line_uses_only_selected_original_png_and_current_scope(world, monkeypatch):
    real = answer.search_reviewed_pages
    calls = []

    def search(root, pages, question, **options):
        calls.append(options)
        assert root == world.root and pages is world.pages and question == world.question
        assert options == dict(grants=world.grants, restrictions=None, authorize=world.authorize,
                               end=world.end, k=2)
        return real(root, pages, question, **options)

    monkeypatch.setattr(answer, "search_reviewed_pages", search)
    result = _answer(world)
    assert len(calls) == 1
    assert type(result) is answer.ScanLineAnswer
    assert result.block in result.hit.blocks and result.block.text == _LINES[0][0]
    assert result.block.origin == "visual_transcription" and result.block.anchor == "page:1:line:1"
    assert result.block.uncertainty == "reviewed visual transcription"
    assert result.hit.manifest_id == world.pages[0].manifest_id
    assert result.hit.image_id == world.pages[0].work.binding.image_ref.image_id
    assert result.observation.quote == result.block.text and result.observation.usage == world.usage
    actions = _actions(world)
    first_image = actions.index("image")
    assert actions[:first_image] == ["authorize"] * (first_image - 1) + ["allow_image"]
    assert actions[first_image:] == ["image", "quote"] + ["authorize", "allow_image"] * 5
    assert all(value <= world.end for kind, value in world.events if kind != "image")


@pytest.mark.parametrize("query", ["entirely absent", "Common plate"])
def test_no_hit_or_tie_stays_off_the_image_and_model_paths(world, query, monkeypatch):
    # The fixture pages have different lengths and tied scores are observed
    # directly at the trusted score boundary for the second case.
    if query == "Common plate":
        from slaif_raggedized_helper import private_visual_ranking as rank

        monkeypatch.setattr(rank, "rank_page_texts", lambda *args, **kw: ((0, 1.0), (1, 1.0)))
    assert _answer(world, question=query, allow_image=_unexpected) is None
    assert set(_actions(world)) == {"authorize"}


def test_excluded_pages_are_absent_from_callbacks_and_reads(world, monkeypatch):
    from slaif_raggedized_helper.derived_store import Store

    loads = []
    real_load = Store.load

    def load(store, locator):
        loads.append(locator)
        return real_load(store, locator)

    monkeypatch.setattr(Store, "load", load)
    assert _answer(world) is not None
    assert loads == [page.manifest_id for page in world.expected_eligible]
    assert world.pages[2].manifest_id not in loads


@pytest.mark.parametrize("case", ["missing", "other", "changed_png"])
def test_wrong_image_refuses_before_quote(world, monkeypatch, case):
    real = PageInventory.lookup

    def incorrect(owner, image_id):
        if case == "missing":
            return None
        if case == "other":
            return real(owner, world.pages[1].work.binding.image_ref.image_id)
        return replace(real(owner, image_id), png=_PNG + b"x")

    monkeypatch.setattr(PageInventory, "lookup", incorrect)
    monkeypatch.setattr(transcription, "quote_page", _unexpected)
    _refused(world)


@pytest.mark.parametrize("quoted", [None, "unsupported text", _LINES[0][0].strip(), "RAVEN"])
def test_null_or_nonverbatim_line_yields_no_answer(world, quoted):
    world.quote_text = quoted
    assert _answer(world) is None
    assert "quote" in _actions(world)


def test_duplicate_quoted_line_yields_no_answer(world, monkeypatch):
    search = answer.search_reviewed_pages

    def duplicate(*args, **kwargs):
        hit, *rest = search(*args, **kwargs)
        return (replace(hit, blocks=(hit.blocks[0], hit.blocks[0], *hit.blocks[1:])), *rest)

    monkeypatch.setattr(answer, "search_reviewed_pages", duplicate)
    assert _answer(world) is None
    assert "quote" in _actions(world)


@pytest.mark.parametrize("kind", ["reader", "image"])
def test_late_authority_withdrawal_withholds_answer(world, kind):
    real_authorize, real_allow = world.authorize, world.allow_image
    late_calls = 0

    def authorize(pages, cutoff):
        return real_authorize(pages, cutoff) and (kind != "reader" or late_calls < 4)

    def allow(page, cutoff):
        nonlocal late_calls
        real_allow(page, cutoff)
        if "quote" in _actions(world):
            late_calls += 1
        return not (kind == "image" and late_calls == 5)

    _refused(world, authorize=authorize, allow_image=allow)
    assert "quote" in _actions(world)


@pytest.mark.parametrize("target", ["caller_work", "callback_revision", "transport", "budget"])
def test_mutation_during_answer_approval_refuses_before_lookup(world, monkeypatch, target):
    original = world.allow_image

    def allow(page, cutoff):
        original(page, cutoff)
        if target == "caller_work":
            object.__setattr__(world.pages[0].work, "producer_fingerprint", fingerprint("changed"))
        elif target == "callback_revision":
            object.__setattr__(page.revision.source, "title", "changed")
        elif target == "transport":
            world.transport.base_url = "http://127.0.0.1:2"
        else:
            object.__setattr__(world.budget.observe, "callback", lambda *_: None)
        return True

    monkeypatch.setattr(PageInventory, "lookup", _unexpected)
    _refused(world, allow_image=allow)


def test_mutation_during_lookup_authorization_refuses_before_image(world, monkeypatch):
    original = world.authorize

    def authorize(pages, cutoff):
        approved = original(pages, cutoff)
        world.transport.timeout_seconds = 3.0
        return approved

    monkeypatch.setattr(PageInventory, "lookup", _unexpected)
    monkeypatch.setattr(transcription, "quote_page", _unexpected)
    _refused(world, authorize=authorize, allow_image=_unexpected)
    assert set(_actions(world)) == {"authorize"}


def test_expiry_during_model_operation_withholds_answer(world, monkeypatch):
    quote = transcription.quote_page

    def late(*args, **kwargs):
        result = quote(*args, **kwargs)
        monkeypatch.setattr(answer, "monotonic", lambda: world.end)
        return result

    monkeypatch.setattr(transcription, "quote_page", late)
    _refused(world)


def test_interruption_preserves_identity(world):
    fault = KeyboardInterrupt("synthetic non-authoritative marker")

    def allow_image(*args):
        raise fault

    with pytest.raises(KeyboardInterrupt) as caught:
        _answer(world, allow_image=allow_image)
    assert caught.value is fault and "quote" not in _actions(world)


def test_selected_image_record_mutation_during_quote_withholds_answer(world, monkeypatch):
    quote = transcription.quote_page

    def change(*args, **kwargs):
        result = quote(*args, **kwargs)
        image_id = world.selected.work.binding.image_ref.image_id
        object.__setattr__(world.inventory._pages[image_id], "png", _PNG + b"x")
        return result

    monkeypatch.setattr(transcription, "quote_page", change)
    _refused(world)
    assert _actions(world).count("image") == 1
