"""Private literal approval identity through plan binding and the selected roster."""

from dataclasses import fields, replace
from time import monotonic

import pytest

from slaif_raggedized_helper import private_scan_plan as plan
from slaif_raggedized_helper import private_visual_gateway as gateway
from slaif_raggedized_helper import private_visual_launch as launch
from slaif_raggedized_helper.private_layout_choices import layout_choices
from slaif_raggedized_helper.private_page_visual_blocks import read_reviewed_page_blocks
from slaif_raggedized_helper.private_scan_citation import _citation_record
from slaif_raggedized_helper.private_scan_profile import ScanProfile
from slaif_raggedized_helper.private_scan_roster import scan_roster_bytes
from slaif_raggedized_helper.private_scan_serving import LayoutReview
from slaif_raggedized_helper.provenance_records import catalog
from test_private_layout_citations import prepare_layout  # noqa: F401
from test_private_online_serving_gateway_current_file import _write
from test_private_visual_launch import (
    _assert_startup_refusal,
    _run,
    owned_scan,  # noqa: F401
    prepared_inputs,  # noqa: F401
    scan,  # noqa: F401
    selected,  # noqa: F401
    serving,  # noqa: F401
    visual_startup,  # noqa: F401
)

_QUESTION = "Which outlets are shown?"
_GATEWAY_REFUSED = "^private visual Gateway refused$"
_GUARD_REFUSED = "^private selected scan profile refused$"


def _unexpected(*args, **kwargs):
    pytest.fail("the binding fixture reached an unexpected owner")


def _stopped():
    return launch.process.PrivateServingProcessOutcome(launch.process.KIND_STOPPED, None)


@pytest.fixture
def literal_profile():
    # The positive binding cases require the actual sibling profile slot.
    assert "approve_literal" in {field.name for field in fields(ScanProfile)}, (
        "ordered base lacks the sibling ScanProfile.approve_literal field"
    )


def test_literal_approval_absence_is_preserved(visual_startup, monkeypatch):  # noqa: F811
    assert visual_startup.approval.approve_literal is None

    def serve(_host, _port, _backlog, *, scan_profile, **_kwargs):
        assert getattr(scan_profile.profile, "approve_literal", None) is None
        assert scan_profile.current(monotonic() + 10.0) is True
        return _stopped()

    monkeypatch.setattr(launch.process, "serve_private_serving_process", serve)
    assert _run(visual_startup) == _stopped()


def test_malformed_literal_approval_refuses_before_gateway(
    prepared_inputs, monkeypatch,  # noqa: F811
):
    options = dict(prepared_inputs.options)
    options["approval"] = replace(options["approval"], approve_literal=True)
    monkeypatch.setattr(gateway, "_capture_startup_policy_selection", _unexpected)
    with pytest.raises(ValueError, match=_GATEWAY_REFUSED) as caught:
        gateway.prepare_visual_gateway(**options)
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize("stage", ["gateway", "binder"])
def test_preparation_refuses_replaced_literal_approval(
    prepared_inputs, monkeypatch, stage,  # noqa: F811
):
    options = dict(prepared_inputs.options)
    approval = replace(options["approval"], approve_literal=_unexpected)
    options["approval"] = approval

    def mutate_after(real):
        def run(*args, **kwargs):
            result = real(*args, **kwargs)
            object.__setattr__(approval, "approve_literal", None)
            return result
        return run

    if stage == "gateway":
        monkeypatch.setattr(gateway, "prepare_serving_gateway", mutate_after(
            gateway.prepare_serving_gateway,
        ))
        monkeypatch.setattr(gateway, "bind_scan_profile", _unexpected)
    else:
        monkeypatch.setattr(plan, "_check_roster", mutate_after(plan._check_roster))
    with pytest.raises(ValueError, match=_GATEWAY_REFUSED):
        gateway.prepare_visual_gateway(**options)
    assert prepared_inputs.transports == []


def test_gateway_keeps_exact_callable_and_rechecks_it(
    literal_profile, prepared_inputs,  # noqa: F811
):
    options = dict(prepared_inputs.options)
    approval = replace(options["approval"], approve_literal=_unexpected)
    options["approval"] = approval
    result = gateway.prepare_visual_gateway(**options)
    assert result.profile.approve_literal is _unexpected
    assert result.current(monotonic() + 10.0) is True
    object.__setattr__(result.profile, "approve_literal", None)
    assert result.current(monotonic() + 10.0) is False


@pytest.fixture
def mixed_startup(literal_profile, prepare_layout, request):  # noqa: F811
    retained, _, _ = prepare_layout()
    fx = request.getfixturevalue("visual_startup")
    layout_page = retained["page"]
    original = fx.approval.pages[0]
    assert layout_page.work.binding == original.work.binding
    pages = (layout_page, fx.approval.pages[1])
    end = fx.options["startup_end"]
    path = fx.path.with_name("mixed-roster.json")
    pin = _write(path, scan_roster_bytes(pages, generation=fx.selection.generation, end=end))
    fx.selection = replace(
        fx.selection, path=str(path), expected_sha256=pin,
        authorize_review=lambda page, cutoff: page in pages and monotonic() < cutoff,
    )
    fx.approval = replace(fx.approval, plan_sha256=pin, pages=pages)
    return fx, layout_choices(retained["layout"])


def test_review_replacement_during_launch_preparation_refuses(mixed_startup, monkeypatch):
    fx, _ = mixed_startup
    fx.approval = replace(fx.approval, approve_literal=_unexpected)

    def roster_review(page, cutoff):
        assert cutoff is fx.options["startup_end"] and page in fx.approval.pages
        object.__setattr__(fx.approval, "approve_literal", None)
        return True

    fx.selection = replace(fx.selection, authorize_review=roster_review)
    monkeypatch.setattr(launch.process, "serve_private_serving_process", _unexpected)
    _assert_startup_refusal(_run(fx))


@pytest.mark.parametrize("mode", ["positive", "negative", "roster", "identity", "guard"])
def test_mixed_roster_literal_review_is_exact_and_separate(mixed_startup, monkeypatch, mode):
    fx, choices = mixed_startup
    layout_page, literal_page = fx.approval.pages
    calls, sweeps = [], []
    allowed = True

    def roster_review(page, cutoff):
        sweeps.append((page, cutoff))
        return allowed

    def approve_literal(*args):
        nonlocal allowed
        calls.append(("literal", args))
        if mode == "roster":
            allowed = False
        if mode == "identity":
            object.__setattr__(fx.approval, "approve_literal", None)
        return True if mode == "positive" else 1

    def approve_choices(*args):
        calls.append(("choices", args))
        return True

    def approve_answer(*args):
        calls.append(("layout answer", args))
        return True

    fx.approval = replace(
        fx.approval, approve_literal=approve_literal,
        layout_review=LayoutReview(approve_choices, approve_answer),
    )
    fx.selection = replace(fx.selection, authorize_review=roster_review)

    def serve(_host, _port, _backlog, *, scan_profile, **_kwargs):
        assert calls == []
        profile = scan_profile.profile
        cutoff = monotonic() + 10.0
        _, blocks = read_reviewed_page_blocks(
            profile.root, literal_page.manifest_id, literal_page.work,
            revision=literal_page.revision, authorize=lambda *_: True, end=cutoff,
        )
        scope, = catalog((literal_page.revision,))
        citation = _citation_record(scope, literal_page.work.binding, "request", blocks[0])
        assert profile.layout_review.approve_choices(layout_page, _QUESTION, choices, cutoff)
        assert profile.layout_review.approve_answer(layout_page, _QUESTION, choices[0], cutoff)
        assert [kind for kind, _ in calls] == ["choices", "layout answer"]
        literal = profile.approve_literal
        assert literal is not approve_literal
        with pytest.raises(ValueError, match=_GUARD_REFUSED):
            literal(layout_page, _QUESTION, citation, cutoff)
        assert [kind for kind, _ in calls] == ["choices", "layout answer"]
        if mode == "guard":
            object.__setattr__(profile, "approve_literal", profile.layout_review.approve_answer)
            assert scan_profile.current(cutoff) is False
        if mode in {"roster", "identity", "guard"}:
            with pytest.raises(ValueError, match=_GUARD_REFUSED):
                literal(literal_page, _QUESTION, citation, cutoff)
        else:
            assert literal(literal_page, _QUESTION, citation, cutoff) is (mode == "positive")
        if mode != "guard":
            kind, actual = calls[-1]
            assert kind == "literal" and len(calls) == 3
            expected = (literal_page, _QUESTION, citation, cutoff)
            assert all(a is b for a, b in zip(actual, expected, strict=True))
        else:
            assert [kind for kind, _ in calls] == ["choices", "layout answer"]
        if mode == "roster":
            assert sweeps[-1][1] is cutoff and allowed is False
        return _stopped()

    monkeypatch.setattr(launch.process, "serve_private_serving_process", serve)
    assert _run(fx) == _stopped()
