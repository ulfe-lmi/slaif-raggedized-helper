"""Private layout review association at synthetic visual startup boundaries."""

from dataclasses import replace
from time import monotonic

import pytest

from slaif_raggedized_helper import private_visual_gateway as gateway
from slaif_raggedized_helper import private_visual_launch as launch
from slaif_raggedized_helper.private_layout_choices import LayoutChoice
from slaif_raggedized_helper.private_scan_serving import LayoutReview
from test_private_visual_launch import (
    _assert_startup_refusal,
    _run,
    owned_scan,  # noqa: F401 - shared fixture
    prepared_inputs,  # noqa: F401 - shared fixture
    scan,  # noqa: F401 - shared fixture
    selected,  # noqa: F401 - shared fixture
    serving,  # noqa: F401 - shared fixture
    visual_startup,  # noqa: F401 - shared fixture
)

_QUESTION = 'What is the ORION target "flow"?'
_CHOICE = LayoutChoice(
    "cell", (1, 2, 4, 3, 5), ("Flow (L/min)", "Station", "ORION", "Rate", "42"),
)


def _unexpected(*args, **kwargs):
    pytest.fail("the startup check called a review callback or launched a listener")


def _stopped():
    return launch.process.PrivateServingProcessOutcome(launch.process.KIND_STOPPED, None)


@pytest.fixture
def layout_contract():
    # The joint cases require the actual sibling profile and its identity predicate.
    from slaif_raggedized_helper.private_scan_profile import _pin_layout_review

    return _pin_layout_review


def test_literal_startup_keeps_review_absent(visual_startup, monkeypatch):  # noqa: F811
    def serve(_host, _port, _backlog, *, scan_profile, **_kwargs):
        assert getattr(scan_profile.profile, "layout_review", None) is None
        assert scan_profile.authorize_layout is scan_profile.authorize_search is None
        assert scan_profile.current(monotonic() + 10.0) is True
        return _stopped()

    monkeypatch.setattr(launch.process, "serve_private_serving_process", serve)
    assert _run(visual_startup) == _stopped()


@pytest.mark.parametrize("review", [object(), LayoutReview(_unexpected, None)])
def test_bad_plan_review_refuses_before_gateway_preparation(prepared_inputs, layout_contract,  # noqa: F811
                                                            monkeypatch, review):  # noqa: F811
    options = dict(prepared_inputs.options)
    options["approval"] = replace(options["approval"], layout_review=review)
    monkeypatch.setattr(gateway, "_capture_startup_policy_selection", _unexpected)
    with pytest.raises(ValueError, match="^private visual Gateway refused$"):
        gateway.prepare_visual_gateway(**options)


@pytest.mark.parametrize("stage", ["prepare", "bind", "crossed-profile", "current"])
def test_gateway_pins_plan_review_across_binding(prepared_inputs, layout_contract,  # noqa: F811
                                                monkeypatch, stage):  # noqa: F811
    review = LayoutReview(_unexpected, _unexpected)
    options = dict(prepared_inputs.options)
    options["approval"] = replace(options["approval"], layout_review=review)
    prepare, bind = gateway.prepare_serving_gateway, gateway.bind_scan_profile

    def change(*args):
        return False

    def prepare_with_change(*args, **kwargs):
        found = prepare(*args, **kwargs)
        if stage == "prepare":
            object.__setattr__(review, "approve_choices", change)
        return found

    def bind_with_change(*args, **kwargs):
        assert stage != "prepare"
        found = bind(*args, **kwargs)
        if stage == "bind":
            object.__setattr__(review, "approve_answer", change)
        if stage == "crossed-profile":
            return replace(found, layout_review=LayoutReview(_unexpected, _unexpected))
        return found

    monkeypatch.setattr(gateway, "prepare_serving_gateway", prepare_with_change)
    monkeypatch.setattr(gateway, "bind_scan_profile", bind_with_change)
    if stage == "current":
        result = gateway.prepare_visual_gateway(**options)
        assert result.profile.layout_review is review
        assert result.current(monotonic() + 10.0) is True
        object.__setattr__(review, "approve_choices", change)
        assert result.current(monotonic() + 10.0) is False
    else:
        with pytest.raises(ValueError, match="^private visual Gateway refused$"):
            gateway.prepare_visual_gateway(**options)


def test_launch_detects_review_drift_in_roster_preparation(visual_startup, layout_contract,  # noqa: F811
                                                          monkeypatch):
    fx = visual_startup
    review = LayoutReview(_unexpected, _unexpected)
    fx.approval = replace(fx.approval, layout_review=review)

    def drift(page, cutoff):
        assert page in fx.approval.pages and cutoff is fx.options["startup_end"]
        object.__setattr__(review, "approve_answer", lambda *_: True)
        return True

    fx.selection = replace(fx.selection, authorize_review=drift)
    monkeypatch.setattr(launch.process, "serve_private_serving_process", _unexpected)
    _assert_startup_refusal(_run(fx))


@pytest.mark.parametrize("method", ["approve_choices", "approve_answer"])
@pytest.mark.parametrize("change", ["none", "negative", "before", "after", "nested", "guarded"])
def test_layout_approvals_use_exact_args_and_current_roster(visual_startup, layout_contract,  # noqa: F811
                                                            monkeypatch, method, change):  # noqa: F811
    fx = visual_startup
    approvals, rosters = [], []
    authorized = True

    def check_roster(page, cutoff):
        rosters.append((page, cutoff))
        return authorized

    def decide(page, question, value, cutoff):
        nonlocal authorized
        approvals.append((page, question, value, cutoff))
        if change == "after":
            authorized = False
        if change == "nested":
            object.__setattr__(review, method, _unexpected)
        return 1 if change in {"negative", "after", "nested"} else True

    choices = (decide if method == "approve_choices" else _unexpected)
    answer = (decide if method == "approve_answer" else _unexpected)
    review = LayoutReview(choices, answer)
    fx.approval = replace(fx.approval, layout_review=review)
    fx.selection = replace(fx.selection, authorize_review=check_roster)

    def serve(_host, _port, _backlog, *, scan_profile, **_kwargs):
        nonlocal authorized
        assert not approvals
        assert scan_profile.authorize_layout is scan_profile.authorize_search is None
        guarded = scan_profile.profile.layout_review
        assert guarded is not review and type(guarded) is LayoutReview
        cutoff = monotonic() + 12.0
        page = fx.approval.pages[0]
        candidate = (_CHOICE,) if method == "approve_choices" else _CHOICE
        callback = getattr(guarded, method)
        if change == "before":
            authorized = False
        if change == "guarded":
            object.__setattr__(guarded, method, _unexpected)
            assert scan_profile.current(cutoff) is False
        if change in {"before", "after", "nested", "guarded"}:
            with pytest.raises(ValueError, match="^private selected scan profile refused$"):
                callback(page, _QUESTION, candidate, cutoff)
        else:
            assert callback(page, _QUESTION, candidate, cutoff) is (change == "none")
        if change in {"before", "guarded"}:
            assert approvals == []
        else:
            assert len(approvals) == 1
            assert all(actual is expected for actual, expected in zip(
                approvals[0], (page, _QUESTION, candidate, cutoff), strict=True,
            ))
        if change not in {"before", "nested", "guarded"}:
            assert sum(seen is cutoff for _, seen in rosters) >= len(fx.approval.pages) + 1
        return _stopped()

    monkeypatch.setattr(launch.process, "serve_private_serving_process", serve)
    assert _run(fx) == _stopped()
