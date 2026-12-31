"""One locally guarded selection over a genuinely reread synthetic layout."""

from dataclasses import replace
import json
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_layout_selection as protocol
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_layout_choices import layout_choices
from slaif_raggedized_helper.private_online_page_inventory import PageInventory
from slaif_raggedized_helper.private_page_transcription import PageChoice
from slaif_raggedized_helper.private_scan_answer import observe_scan_line
from slaif_raggedized_helper.private_scan_citation import ScanLayoutAnswer
from slaif_raggedized_helper.private_scan_policy import observe_current_scan_line
from slaif_raggedized_helper.schema import Capability, CompletionOutcome, UsageMetrics, fingerprint
import test_private_layout_citations as citations
import test_private_scan_policy as policy_fixture
from test_private_page_observation_journey import _provider_response

scan = citations.scan
prepare_layout = citations.prepare_layout
publish = policy_fixture.publish
_QUESTION = 'What is the ORION target "flow"?'
_REQUEST = "synthetic-layout-answer"
_USAGE = UsageMetrics(input_tokens=31, output_tokens=2)
_REFUSED = "^private scan line answer refused$"


@pytest.fixture
def world(scan, prepare_layout, monkeypatch):  # noqa: F811
    prepared, hit, _ = prepare_layout()
    page, layout = prepared["page"], prepared["layout"]
    pages = (page, scan.pages[1], scan.pages[2])
    expected = layout_choices(layout)
    end = monotonic() + 15.0
    trace, receipts = [], []
    state = SimpleNamespace(
        selected=1, allowed=True, render_denied=False, change_on_post=False,
    )
    transport = GatewayTransport(scan.config.route.base_url, timeout_seconds=5.0)

    def authorize(candidates, cutoff):
        assert candidates == pages[:2] and monotonic() < cutoff <= end
        trace.append("authority")
        return state.allowed

    def allow_image(candidate, cutoff):
        assert candidate == page and monotonic() < cutoff <= end
        trace.append("image")
        return True

    def approve(candidate, question, choices, cutoff):
        assert candidate == page and question == _QUESTION and choices == expected
        assert monotonic() < cutoff <= end
        trace.append("approve")
        return True

    lookup = PageInventory.lookup

    def lookup_image(inventory, selected):
        assert selected == hit.image_id and "approve" in trace
        trace.append("lookup")
        return lookup(inventory, selected)

    def observe(request, payload, attempt, cutoff):
        assert request.images == [page.work.binding.image_ref]
        assert request.model == scan.model and request.request_id == _REQUEST
        assert monotonic() < cutoff <= end
        prompt = request.items[0].text
        data = json.loads(prompt.rsplit("\n", 1)[1])
        assert data["question"] == _QUESTION
        assert data["choices"][0] == {"cell": ["Pretok (L/min)", "Postaja", "ORION", "Cilj", "42"]}
        assert all("positions" not in candidate for candidate in data["choices"])
        trace.append("render")
        state.wire = payload, cutoff, prompt
        if state.render_denied:
            return None
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=_REQUEST,
            backend_fingerprint=scan.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=attempt,
        )

    def post(owner, path, body, *, deadline):
        assert owner is transport and path == "/v1/responses"
        assert (body, deadline) == state.wire[:2]
        trace.append("post")
        if state.change_on_post:
            state.allowed = False
        return 200, _provider_response(
            json.dumps({"choice": state.selected}), {"input_tokens": 31, "output_tokens": 2},
        )

    parse_selection = protocol.parse_layout_selection

    def parse(text, *, count):
        assert trace.count("account") == 1 and count == len(expected)
        trace.append("parse")
        return parse_selection(text, count=count)

    def account(request_id, outcome, usage, cutoff):
        assert request_id == _REQUEST and outcome is CompletionOutcome.TERMINAL
        assert usage == _USAGE and cutoff == state.wire[1]
        trace.append("account")
        receipts.append((request_id, outcome, usage, cutoff))
        return True

    monkeypatch.setattr(PageInventory, "lookup", lookup_image)
    monkeypatch.setattr(GatewayTransport, "post_json", post)
    monkeypatch.setattr(protocol, "parse_layout_selection", parse)
    options = dict(
        restrictions=scan.restrictions, authorize=authorize, allow_image=allow_image,
        inventory=scan.inventory, request_id=_REQUEST, model=scan.model,
        projector_fingerprint=scan.projector, config=scan.config, transport=transport,
        budget=GatewayRenderedBudgetRoute(
            256, "synthetic-count-policy", "synthetic-template",
            GatewayRenderedBudgetObserverWithEnd(observe),
        ),
        end=end, record_result=account, approve_choices=approve,
    )
    return SimpleNamespace(
        scan=scan, state=state, page=page, pages=pages, hit=hit, expected=expected,
        trace=trace, receipts=receipts, options=options,
    )


def _run(world, **overrides):
    options = world.options | overrides
    return observe_scan_line(
        world.scan.root, world.pages, _QUESTION, grants=world.scan.grants, **options,
    )


@pytest.mark.parametrize("selected", [1, 3, 4, None])
def test_one_exact_selection_and_accounting(world, selected):
    world.state.selected = selected
    outcome = _run(world)
    assert outcome.usage == _USAGE
    for event in ("lookup", "render", "post", "account", "parse"):
        assert world.trace.count(event) == 1
    assert world.trace.index("approve") < world.trace.index("lookup")
    assert world.trace.index("account") < world.trace.index("parse")
    if selected is None:
        assert outcome.status == "unsupported" and outcome.answer is None
    else:
        assert outcome.status == "answered" and type(outcome.answer) is ScanLayoutAnswer
        assert replace(outcome.answer.hit, score=world.hit.score) == world.hit
        assert outcome.answer.choice == world.expected[selected - 1]
        observed = outcome.answer.observation
        assert type(observed) is PageChoice and observed.choice == selected
        assert observed.binding == world.page.work.binding and observed.request_id == _REQUEST
        assert observed.model == world.scan.model
        assert observed.backend_fingerprint == world.scan.backend
        assert observed.projector_fingerprint == world.scan.projector
        assert observed.prompt_fingerprint == fingerprint(world.state.wire[2])


@pytest.mark.parametrize("case", ["absent", "nonaffirmative", "capability"])
def test_initial_withholding_stops_before_image_and_has_no_quote_fallback(world, case):
    model = world.scan.model.model_copy(
        update={"declared_capabilities": frozenset({Capability.TEXT})},
    )
    changes = {
        "absent": {"approve_choices": None},
        "nonaffirmative": {"approve_choices": lambda *_: 1},
        "capability": {"model": model},
    }
    outcome = _run(world, **changes[case])
    assert (outcome.status, outcome.answer, outcome.usage) == ("unsupported", None, None)
    assert not set(world.trace) & {"lookup", "render", "post", "account", "parse"}


@pytest.mark.parametrize("target", ["choices", "page", "authority"])
def test_negative_approval_checks_drift_before_withholding(world, target):
    def approve(page, _question, choices, _cutoff):
        world.trace.append("negative")
        if target == "choices":
            object.__setattr__(choices[0], "positions", (True, *choices[0].positions[1:]))
        elif target == "page":
            object.__setattr__(page, "manifest_id", "0" * 64)
        else:
            world.state.allowed = False
        return False

    with pytest.raises(ValueError, match=_REFUSED) as caught:
        _run(world, approve_choices=approve)
    assert caught.value.__cause__ is caught.value.__context__ is None
    assert not set(world.trace) & {"lookup", "render", "post", "account", "parse"}
    if target == "authority":
        assert world.trace[-2:] == ["negative", "authority"]


def test_late_withdrawal_withholds_selection(world):
    world.state.change_on_post = True
    with pytest.raises(ValueError, match=_REFUSED):
        _run(world)
    assert world.trace.count("post") == world.trace.count("account") == 1
    assert world.receipts == [(_REQUEST, CompletionOutcome.TERMINAL, _USAGE, world.state.wire[1])]
    assert world.trace.index("post") < world.trace.index("account")
    assert "parse" not in world.trace


def test_observer_negative_still_rechecks_before_dispatch(world):
    world.state.render_denied = True
    with pytest.raises(ValueError, match=_REFUSED):
        _run(world)
    assert "authority" in world.trace[world.trace.index("render") + 1:]
    assert "post" not in world.trace


@pytest.mark.parametrize("drift", [False, True])
def test_current_policy_binds_layout_approval(world, publish, drift):  # noqa: F811
    reader, withdraw = publish()
    original = world.options["approve_choices"]

    def approve(page, question, choices, cutoff):
        assert original(page, question, choices, cutoff)
        if drift:
            withdraw()
            return False
        return True

    options = world.options | {
        "reader": reader, "supplied_bytes": policy_fixture._TOKEN, "approve_choices": approve,
    }
    if drift:
        with pytest.raises(ValueError, match="^private current scan answer refused$"):
            observe_current_scan_line(world.scan.root, world.pages, _QUESTION, **options)
        assert not set(world.trace) & {"lookup", "render", "post", "account", "parse"}
    else:
        result = observe_current_scan_line(world.scan.root, world.pages, _QUESTION, **options)
        assert result.status == "answered" and result.answer.choice == world.expected[0]


def test_valid_unreadable_layout_has_no_selection(world, prepare_layout):
    prepared, _, _ = prepare_layout(unreadable=True)
    page = prepared["page"]
    pages = (page, *world.pages[1:])

    def authorize(candidates, cutoff):
        return candidates == pages[:2] and cutoff == world.options["end"]

    def allow_image(candidate, cutoff):
        return candidate == page and cutoff == world.options["end"]

    options = world.options | {"authorize": authorize, "allow_image": allow_image}
    result = observe_scan_line(
        world.scan.root, pages, _QUESTION, grants=world.scan.grants, **options,
    )
    assert (result.status, result.answer, result.usage) == ("unsupported", None, None)
    assert not set(world.trace) & {"approve", "lookup", "render", "post", "account", "parse"}
