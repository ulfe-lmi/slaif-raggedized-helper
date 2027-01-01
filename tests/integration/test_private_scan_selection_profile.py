"""Independent visual selection checks around the prepared profile callbacks."""

from dataclasses import replace
from hashlib import sha256
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_scan_selection as selection_owner
from slaif_raggedized_helper import private_scan_selection_profile as owner
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_scan_profile import ScanProfile
from slaif_raggedized_helper.private_scan_roster import scan_roster_bytes
from slaif_raggedized_helper.private_scan_selection import ScanSelection
from slaif_raggedized_helper.schema import UsageMetrics
from test_private_citation_source import _write_private
from test_private_scan_answer_journey import _QUESTION
from test_private_scan_owned_journey import (
    owned_scan,  # noqa: F401 - shared fixture
    scan,  # noqa: F401 - shared fixture
    serving,  # noqa: F401 - shared fixture
)

_APPROVALS = ("authorize", "allow_image", "approve_citation")


def _unexpected(*args, **kwargs):
    pytest.fail("the selected profile guard reached a counting or transport operation")


@pytest.fixture
def selected(owned_scan, tmp_path, monkeypatch):  # noqa: F811
    session = owned_scan.serving
    scan_fixture = session.scan
    end = monotonic() + 10.0
    pages = (session.chosen, session.other)
    directory = tmp_path / "selection-profile"
    directory.mkdir(mode=0o700)
    path = directory / "roster.json"
    initial = scan_roster_bytes(pages, generation=1, end=end)
    _write_private(path, initial)
    changes = SimpleNamespace(handled=lambda: True, review=lambda: True)
    events = []
    calls = []
    preparations = []
    sweep = []

    def authorize_review(page, cutoff):
        assert any(page is expected for expected in pages)
        assert any(check[2] is cutoff for check in calls)
        sweep.append(("review", page, cutoff))
        return changes.review()

    selection = ScanSelection(
        path=str(path), expected_sha256=sha256(initial).hexdigest(),
        generation=1, authorize_review=authorize_review,
    )
    real_hold = owner._hold_scan_selection
    real_check_file = selection_owner._check_roster_file

    def hold(candidate, roster, *, end):
        assert roster is pages
        preparations.append((candidate, roster, end))
        held = real_hold(candidate, roster, end=end)

        def current(cutoff):
            events.append(("current", cutoff))
            calls.append((candidate, roster, cutoff))
            return held(cutoff)

        return current

    def check_file(roster_path, digest, canonical, cutoff):
        sweep.append(("file", roster_path, cutoff))
        return real_check_file(roster_path, digest, canonical, cutoff)

    def callback(name):
        def run(*args):
            events.append((name, args))
            return changes.handled()

        return run

    def publish(raw):
        replacement = path.with_suffix(".next")
        _write_private(replacement, raw)
        replacement.replace(path)

    monkeypatch.setattr(owner, "_hold_scan_selection", hold)
    monkeypatch.setattr(selection_owner, "_check_roster_file", check_file)
    monkeypatch.setattr(GatewayTransport, "post_json", _unexpected)
    profile = ScanProfile(
        root=owned_scan.roots.derived, pages=pages, inventory=owned_scan.pages.inventory,
        authorize=callback("authorize"), allow_image=callback("allow_image"),
        approve_citation=callback("approve_citation"), model=scan_fixture.model,
        projector_fingerprint=scan_fixture.projector, config=scan_fixture.config,
        transport=GatewayTransport(scan_fixture.config.route.base_url, timeout_seconds=5.0),
        budget=GatewayRenderedBudgetRoute(
            128, "synthetic-image-count", "synthetic-image-template",
            GatewayRenderedBudgetObserverWithEnd(_unexpected),
        ),
        record_usage=callback("record_usage"),
    )
    return SimpleNamespace(
        profile=profile, selection=selection, end=end, pages=pages, events=events,
        calls=calls, publish=publish, changes=changes, initial=initial,
        preparations=preparations, sweep=sweep,
    )


def _args(selected, name, cutoff):
    value = (selected.pages[0],) if name == "authorize" else selected.pages[0]
    return value, _QUESTION, cutoff


@pytest.mark.parametrize("name", _APPROVALS)
@pytest.mark.parametrize("change", [
    "none", "stale-before", "stale-during", "stale-next-call", "review-during",
    "truthy", "callback-error", "expired-before", "expired-during", "interrupted",
])
def test_selected_approval_callbacks(selected, monkeypatch, name, change):
    guarded = owner.guard_selected_profile(selected.profile, selected.selection, end=selected.end)
    assert selected.events == [("current", selected.end)]
    for field in ("root", "pages", "inventory", "model", "projector_fingerprint",
                  "config", "transport", "budget"):
        assert getattr(guarded, field) is getattr(selected.profile, field)

    events = selected.events
    events.clear()
    cutoff = monotonic() + 20.0
    assert cutoff > selected.end
    args = _args(selected, name, cutoff)
    callback = getattr(guarded, name)
    interrupted = KeyboardInterrupt("synthetic original profile interruption")

    def decide():
        if change == "stale-during":
            selected.publish(b"{}")
        if change == "review-during":
            selected.changes.review = lambda: False
        if change == "expired-during":
            monkeypatch.setattr(owner, "monotonic", lambda: cutoff)
        if change == "interrupted":
            raise interrupted
        if change == "callback-error":
            raise OSError("synthetic original profile refusal")
        return 1 if change == "truthy" else True

    selected.changes.handled = decide
    if change == "stale-before":
        selected.publish(b"{}")
    if change == "expired-before":
        monkeypatch.setattr(owner, "monotonic", lambda: cutoff)
    if change == "interrupted":
        with pytest.raises(KeyboardInterrupt) as caught:
            callback(*args)
        assert caught.value is interrupted
    else:
        assert callback(*args) is (change in ("none", "stale-next-call"))

    if change == "stale-before":
        assert events == [("current", cutoff)]
    elif change == "expired-before":
        assert events == []
    else:
        assert [event[0] for event in events] == (
            ["current", name] if change in ("expired-during", "interrupted", "callback-error")
            else ["current", name, "current"]
        )
        seen = events[1][1]
        assert all(actual is given for actual, given in zip(seen, args, strict=True))
        assert all(event[1] is cutoff for event in events if event[0] == "current")

    if change == "stale-next-call":
        events.clear()
        selected.publish(b"{}")
        assert callback(*args) is False
        assert events == [("current", cutoff)]


@pytest.mark.parametrize(
    "case", ["changed-file", "changed-review", "invalid-end", "ordinary-error"],
)
def test_selected_profile_setup_refuses(selected, case):
    end = selected.end
    if case == "changed-file":
        selected.publish(b"{}")
    if case == "changed-review":
        selected.changes.review = lambda: False
    if case == "invalid-end":
        end = float("nan")
    if case == "ordinary-error":
        def error():
            raise OSError("synthetic review failure")
        selected.changes.review = error
    with pytest.raises(ValueError, match=r"^private selected scan profile refused$") as caught:
        owner.guard_selected_profile(selected.profile, selected.selection, end=end)
    assert caught.value.__cause__ is caught.value.__context__ is None


def test_reassigning_caller_selection_cannot_repin_profile(selected):
    guarded = owner.guard_selected_profile(selected.profile, selected.selection, end=selected.end)
    cutoff = monotonic() + 20.0
    newer = scan_roster_bytes(selected.pages, generation=2, end=cutoff)
    object.__setattr__(selected.selection, "expected_sha256", sha256(newer).hexdigest())
    object.__setattr__(selected.selection, "generation", 2)
    object.__setattr__(selected.selection, "authorize_review", _unexpected)
    selected.publish(newer)
    assert guarded.authorize(*_args(selected, "authorize", cutoff)) is False
    pinned, _, seen_end = selected.calls[-1]
    assert pinned is not selected.selection and pinned.generation == 1
    assert pinned.expected_sha256 == sha256(selected.initial).hexdigest()
    assert seen_end is cutoff


@pytest.mark.parametrize("change", ["none", "stale-before", "stale-during", "truthy", "expired"])
def test_usage_is_accounted_once_before_release_check(selected, monkeypatch, change):
    guarded = owner.guard_selected_profile(selected.profile, selected.selection, end=selected.end)
    selected.events.clear()
    cutoff = monotonic() + 20.0
    args = ("synthetic-completed-answer", "answered", UsageMetrics(input_tokens=6), cutoff)

    def account():
        if change == "stale-during":
            selected.publish(b"{}")
        return 1 if change == "truthy" else True

    selected.changes.handled = account
    if change == "stale-before":
        selected.publish(b"{}")
    if change == "expired":
        monkeypatch.setattr(owner, "monotonic", lambda: cutoff)
    assert guarded.record_usage(*args) is (change == "none")
    event, seen = selected.events[0]
    assert event == "record_usage"
    assert all(actual is given for actual, given in zip(seen, args, strict=True))
    assert selected.events[1:] == ([] if change == "expired" else [("current", cutoff)])


def test_accounting_interruption_preserves_identity(selected):
    guarded = owner.guard_selected_profile(selected.profile, selected.selection, end=selected.end)
    selected.events.clear()
    cut = monotonic() + 20.0
    interruption = SystemExit("synthetic usage interruption")

    def account():
        raise interruption

    selected.changes.handled = account
    args = ("synthetic-completed-answer", "insufficient_evidence", None, cut)
    with pytest.raises(SystemExit) as caught:
        guarded.record_usage(*args)
    assert caught.value is interruption
    assert selected.events == [("record_usage", args)]


def test_repeated_decisions_reuse_preparation_but_recheck_current_inputs(selected):
    guarded = owner.guard_selected_profile(selected.profile, selected.selection, end=selected.end)
    (pinned, pages, setup_end), = selected.preparations
    assert pinned is not selected.selection
    assert pages is selected.pages and setup_end is selected.end

    def expected_sweep(cutoff):
        return [
            ("file", pinned.path, cutoff),
            *(("review", page, cutoff) for page in pages),
            ("file", pinned.path, cutoff),
        ]

    assert selected.sweep == expected_sweep(setup_end)
    for name in _APPROVALS:
        selected.sweep.clear()
        cutoff = monotonic() + 20.0
        assert getattr(guarded, name)(*_args(selected, name, cutoff)) is True
        assert selected.sweep == expected_sweep(cutoff) * 2
        assert all(event[2] is cutoff for event in selected.sweep)

    selected.events.clear()
    selected.sweep.clear()
    page = selected.pages[0]
    original = page.work
    object.__setattr__(page, "work", replace(original))
    try:
        assert guarded.authorize(*_args(selected, "authorize", cutoff)) is False
    finally:
        object.__setattr__(page, "work", original)
    assert selected.events == [("current", cutoff)]
    assert selected.sweep == []
    assert len(selected.preparations) == 1
