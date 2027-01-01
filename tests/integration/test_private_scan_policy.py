"""Private scan answers under a real, replaceable synthetic policy publication."""

from hashlib import sha256
import json
from time import monotonic

import pytest

from slaif_raggedized_helper import private_scan_policy as policy
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_policy_payload import (
    PayloadInstallOutcome,
    install_policy_payload,
)
from slaif_raggedized_helper.private_policy_request import PolicyRequestAdmission
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.schema import UsageMetrics
import test_private_policy_fixed_end_composition as publications
import test_private_scan_answer_journey as journey
from test_private_page_observation_journey import _provider_response

scan = journey.scan
_TOKEN = publications.SUPPLIED
_OPERATIONS = ("answer", "sources:read")
_REFUSED = "^private current scan answer refused$"


@pytest.fixture
def publish(tmp_path, scan):
    root = tmp_path / "policy"
    root.mkdir(mode=0o700)
    scopes = {page.revision.revision_id: catalog((page.revision,))[0] for page in scan.pages}
    documents = [(scan.pages[0].revision.source.logical_id, sorted(
        (revision, journey._scope_fingerprint(scope)[7:]) for revision, scope in scopes.items()
    ))]

    def install(
        *, operations=_OPERATIONS, corpora=("scans",), versions=("1",), labels=("staff",),
        rules=documents,
    ):
        raw = publications.encode_policy([
            ("scan-reader", sha256(_TOKEN).digest(), operations, corpora, versions, labels),
        ], rules)
        receipt = install_policy_payload(raw, directory=str(root), deadline_ms=10000)
        assert receipt.outcome is PayloadInstallOutcome.INSTALLED
        publications._publish_selection(root, 1, raw)
        return PolicyCaptureReader(str(root)), lambda: publications._publish_selection(root, 2, raw)

    return install


def _unexpected(*args, **kwargs):
    pytest.fail("operation reached a stage that should have been withheld")


def _run(scan, reader, *, observe=False, **overrides):
    options = dict(
        reader=reader, supplied_bytes=_TOKEN, restrictions=scan.restrictions,
        authorize=_unexpected, inventory=scan.inventory, allow_image=_unexpected,
        request_id=journey._REQUEST_ID, model=scan.model, projector_fingerprint=scan.projector,
        config=scan.config, transport=None, budget=None, end=monotonic() + 15.0,
    )
    question = overrides.pop("question", journey._QUESTION)
    entry = policy.observe_current_scan_line if observe else policy.answer_current_scan_line
    return entry(scan.root, scan.pages, question, **(options | overrides))


@pytest.mark.parametrize("changes", [
    {"operations": ("search", "sources:read")}, {"operations": ("sources:read",)},
    {"corpora": ()}, {"versions": ()},
])
def test_missing_operation_or_source_grants_refuses_before_lookup(
    scan, publish, monkeypatch, changes,
):
    reader, _ = publish(**changes)
    monkeypatch.setattr(policy, "observe_scan_line", _unexpected)
    with pytest.raises(ValueError, match=_REFUSED) as caught:
        _run(scan, reader)
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize("phase", [
    "success", "before-image", "dispatch", "terminal-hit", "terminal-miss",
])
def test_current_policy_brackets_real_scan_answer(scan, publish, monkeypatch, phase):
    reader, change_selection = publish()
    end = monotonic() + 15.0
    transport = GatewayTransport(scan.config.route.base_url, timeout_seconds=5.0)
    eligible = scan.pages[:2]
    selected = eligible[0]
    snapshots, posts, transitions = [], [], []
    actual_admit = policy._admit_online_operation_fixed_end
    actual_observe = policy.observe_scan_line
    actual_recheck = PolicyRequestAdmission.recheck
    decision_sample = None

    def sample_clock():
        nonlocal decision_sample
        decision_sample = monotonic()
        return decision_sample

    def admit(candidate, supplied_bytes, *, end, operations):
        assert candidate is reader and operations == _OPERATIONS
        admission = actual_admit(candidate, supplied_bytes, end=end, operations=operations)
        assert admission.admission._end is end
        snapshots.append(admission.admission)
        return admission

    def recheck(record, *, deadline_ms):
        assert snapshots == [record] and record._reader is reader
        # A clipped cutoff can only shorten the budget from this same clock sample.
        assert record._end is end and decision_sample is not None
        assert type(deadline_ms) is int
        assert 1 <= deadline_ms <= min(30_000, int((end - decision_sample) * 1000))
        transitions.append(("recheck", deadline_ms))
        return actual_recheck(record, deadline_ms=deadline_ms)

    def observe_outcome(root, pages, question, **kwargs):
        assert root == scan.root and pages == scan.pages
        assert kwargs["end"] is end and kwargs["restrictions"] is scan.restrictions
        assert kwargs["grants"] is snapshots[0].grants and kwargs["grants"] == scan.grants
        result = actual_observe(root, pages, question, **kwargs)
        if phase in ("terminal-hit", "terminal-miss"):
            assert (result.answer is None) is (phase == "terminal-miss")
            change_selection()
            transitions.append(("terminal-change", None))
        return result

    def authorize(pages, cutoff):
        assert pages == eligible and cutoff <= end
        transitions.append(("review", cutoff))
        return True

    def allow_image(page, cutoff):
        assert page == selected and cutoff <= end
        transitions.append(("image", cutoff))
        if phase == "before-image":
            change_selection()
        return True

    def observe(request, payload, render_attempt, cutoff):
        transitions.append(("budget", cutoff))
        if phase == "dispatch":
            change_selection()
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=21, request_id=request.request_id,
            backend_fingerprint=scan.backend, template_build_id="policy-template",
            tokenizer_policy="policy-count", context_capacity=256, render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        assert owner is transport and path == "/v1/responses" and deadline < end
        posts.append(body)
        return 200, _provider_response(json.dumps({"quote": journey._LINE}), None)

    monkeypatch.setattr(policy, "monotonic", sample_clock)
    monkeypatch.setattr(policy, "_admit_online_operation_fixed_end", admit)
    monkeypatch.setattr(policy, "observe_scan_line", observe_outcome)
    monkeypatch.setattr(PolicyRequestAdmission, "recheck", recheck)
    monkeypatch.setattr(GatewayTransport, "post_json", post)
    budget = GatewayRenderedBudgetRoute(
        256, "policy-count", "policy-template", GatewayRenderedBudgetObserverWithEnd(observe),
    )
    options = dict(
        authorize=authorize, allow_image=allow_image, transport=transport,
        budget=budget, end=end,
    )
    if phase == "success":
        result = _run(scan, reader, **options)
        assert result.block.text == journey._LINE
        assert result.hit.revision_id == selected.revision.revision_id
        assert result.hit.scope.labels == ("staff",)
    else:
        if phase == "terminal-miss":
            options["question"] = "unmatchedsyntheticterm"
        with pytest.raises(ValueError, match=_REFUSED) as caught:
            _run(scan, reader, **options)
        assert caught.value.__cause__ is caught.value.__context__ is None

    assert len(posts) == int(phase in ("success", "terminal-hit"))
    for index, (event, _) in enumerate(transitions):
        if event in ("review", "image"):
            assert transitions[index - 1][0] == transitions[index + 1][0] == "recheck"
    if phase == "dispatch":
        index = next(i for i, (event, _) in enumerate(transitions) if event == "budget")
        assert [event for event, _ in transitions[index + 1:]] == ["recheck"]
    if phase.startswith("terminal"):
        assert [event for event, _ in transitions[-2:]] == ["terminal-change", "recheck"]


def test_interruption_preserves_identity_and_clears_supplied_bytes(scan, publish, monkeypatch):
    reader, _ = publish()
    interruption = KeyboardInterrupt()

    def interrupt(*args, **kwargs):
        raise interruption

    monkeypatch.setattr(PolicyCaptureReader, "capture", interrupt)
    with pytest.raises(KeyboardInterrupt) as caught:
        _run(scan, reader)
    assert caught.value is interruption
    frames = [entry.frame.f_locals for entry in caught.traceback
              if entry.name == "answer_current_scan_line"]
    assert len(frames) == 1 and frames[0]["supplied_bytes"] is None
    frames = [entry.frame.f_locals for entry in caught.traceback
              if entry.name == "observe_current_scan_line"]
    assert len(frames) == 1 and frames[0]["supplied_bytes"] is None


def test_document_rules_exclude_same_byte_revision_despite_broad_grants(scan, publish, monkeypatch):
    chosen, other, excluded = scan.pages
    scope, = catalog((chosen.revision,))
    rules = [(scope.document_id, [(scope.revision_id, journey._scope_fingerprint(scope)[7:])])]
    reader, _ = publish(labels=("review", "staff"), rules=rules)
    assert excluded.revision.blob == chosen.revision.blob
    loaded = []
    observed = []
    load = Store.load

    def track_load(store, locator):
        loaded.append(locator)
        return load(store, locator)

    def authorize(pages, cutoff):
        observed.append(pages)
        assert pages == (chosen, other)
        return True

    monkeypatch.setattr(Store, "load", track_load)
    assert _run(
        scan, reader, authorize=authorize, question="unmatchedsyntheticterm",
        transport=GatewayTransport(scan.config.route.base_url, timeout_seconds=5.0),
        budget=GatewayRenderedBudgetRoute(
            256, "policy-count", "policy-template",
            GatewayRenderedBudgetObserverWithEnd(_unexpected),
        ),
    ) is None
    assert loaded == [chosen.manifest_id, other.manifest_id] and observed


@pytest.mark.parametrize("wrong_digest", [False, True])
def test_unbound_document_scope_never_reaches_lookup(scan, publish, monkeypatch, wrong_digest):
    scope, = catalog((scan.pages[0].revision,))
    rules = [(scope.document_id, [(scope.revision_id, "0" * 64)])] if wrong_digest else []
    reader, _ = publish(rules=rules)
    monkeypatch.setattr(policy, "observe_scan_line", _unexpected)
    assert _run(scan, reader) is None

    assert _run(scan, reader, observe=True) == policy.ScanLineOutcome("no_hit", None, None)


@pytest.mark.parametrize(("line", "status"), [
    (None, "unsupported"), (journey._LINE.strip(), "unmatched"),
])
@pytest.mark.parametrize("terminal_drift", [False, True])
def test_completed_empty_answer_preserves_usage_only_while_current(
    scan, publish, monkeypatch, line, status, terminal_drift,
):
    reader, change_selection = publish()
    end = monotonic() + 15.0
    transport = GatewayTransport(scan.config.route.base_url, timeout_seconds=5.0)
    usage = UsageMetrics(input_tokens=21, output_tokens=0)
    expected = policy.ScanLineOutcome(status, None, usage)
    real_observe = policy.observe_scan_line
    observed, posts = [], []

    def authorize(pages, cutoff):
        assert pages == scan.pages[:2] and cutoff <= end
        return True

    def allow_image(page, cutoff):
        assert page == scan.pages[0] and cutoff <= end
        return True

    def measure(request, payload, render_attempt, cutoff):
        assert cutoff < end
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=21, request_id=request.request_id,
            backend_fingerprint=scan.backend, template_build_id="policy-template",
            tokenizer_policy="policy-count", context_capacity=256, render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        assert owner is transport and path == "/v1/responses" and deadline < end
        posts.append(body)
        return 200, _provider_response(
            json.dumps({"quote": line}), {"input_tokens": 21, "output_tokens": 0},
        )

    def observe_outcome(*args, **kwargs):
        outcome = real_observe(*args, **kwargs)
        assert outcome == expected
        observed.append(outcome)
        if terminal_drift:
            change_selection()
        return outcome

    monkeypatch.setattr(policy, "observe_scan_line", observe_outcome)
    monkeypatch.setattr(GatewayTransport, "post_json", post)
    budget = GatewayRenderedBudgetRoute(
        256, "policy-count", "policy-template", GatewayRenderedBudgetObserverWithEnd(measure),
    )
    options = dict(
        observe=True, authorize=authorize, allow_image=allow_image, transport=transport,
        budget=budget, end=end,
    )
    if terminal_drift:
        with pytest.raises(ValueError, match=_REFUSED) as caught:
            _run(scan, reader, **options)
        assert caught.value.__cause__ is caught.value.__context__ is None
    else:
        assert _run(scan, reader, **options) == expected
    assert len(posts) == 1 and observed == [expected]
