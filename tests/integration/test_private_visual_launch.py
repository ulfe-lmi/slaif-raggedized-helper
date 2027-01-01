"""Visual launcher composition with real pinned inputs and synthetic process faults."""

from dataclasses import replace
import json
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_online_serving_status as status
from slaif_raggedized_helper import private_visual_launch as launch
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_request import _admit_configured
from slaif_raggedized_helper.private_online_serving_plan import ServingPlanReference
from slaif_raggedized_helper.private_online_serving_stores import ExistingStorePair
from slaif_raggedized_helper.private_visual_gateway import VisualGateway
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_online_serving_gateway import _synthetic_current
from test_private_online_serving_gateway_current_file import _row, _wire, _write
from test_private_page_observation_journey import _provider_response
from test_private_scan_answer_journey import _LINE
from test_private_scan_connection import _exchange
from test_private_scan_owned_journey import (
    _REQUEST,
    _assert_settled,
    owned_scan,  # noqa: F401 - shared fixture
    scan,  # noqa: F401 - shared fixture
    serving,  # noqa: F401 - shared fixture
)
from test_private_scan_selection import selected  # noqa: F401 - shared fixture
from test_private_visual_dispatch import _request
from test_private_visual_gateway import prepared_inputs  # noqa: F401 - shared fixture


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded visual launch test reached an unrelated operation")


@pytest.fixture
def visual_startup(selected, prepared_inputs):  # noqa: F811
    owned, pages, selection, source_options, reviews = selected
    gateway_inputs = prepared_inputs.options.copy()
    gateway_inputs.pop("roster_sha256")
    approval = gateway_inputs.pop("approval")
    end = gateway_inputs.pop("end")
    observed = replace(
        prepared_inputs.selection, snapshot_id="sha256:" + selection.expected_sha256,
    )
    route = status.nominal_route_evidence(gateway_inputs["config"].route)
    path = prepared_inputs.path.with_name("launch-current.json")
    reference = ServingPlanReference(
        str(path), _write(path, _wire(_row(_synthetic_current(observed, route))), mode=0o600),
    )
    page_records = replace(owned.pages, inventory=source_options["inventory"])
    selection = replace(selection, authorize_review=lambda page, cutoff: page in pages)
    approval = replace(
        approval, pages=pages, plan_sha256=selection.expected_sha256,
        inventory=page_records.inventory,
    )
    gateway_inputs.update(
        reference=reference, page_records=page_records,
        aggregate_read_cap=source_options["aggregate_read_cap"],
        byte_ceiling=source_options["byte_ceiling"],
        body_cap_bytes=source_options["body_cap_bytes"],
        port=0, backlog=5, accept_wait_seconds=0.25, operation_duration_seconds=6.0,
        stop_requested=_unexpected, startup_end=end, restrictions=owned.serving.scan.restrictions,
    )
    return SimpleNamespace(
        owned=owned, selection=selection, approval=approval, options=gateway_inputs,
        path=path, custody=page_records.custody, transports=prepared_inputs.transports,
    )


def _run(fx):
    return launch.run_visual_serving(fx.selection, fx.approval, **fx.options)


def _assert_startup_refusal(result):
    assert result == launch.process.PrivateServingProcessOutcome(
        launch.process.KIND_REFUSED, launch.process.REASON_STARTUP,
    )


def _pending(fx):
    custody = fx.custody
    pair = ExistingStorePair(monotonic() + 10.0)
    custody.reserve()
    custody.attach(pair)
    pair.acquire_original(fx.owned.roots.originals)
    assert custody.settle() is False and custody.pair is pair
    return pair


@pytest.mark.parametrize("case", [
    "none", "wrong-approval", "inventory", "preexisting", "busy", "late", "duration",
    "changed-holder", "changed-selection", "changed-reference", "changed-gateway",
    "changed-epoch", "review-interruption",
])
def test_launch_setup_bindings_and_refusals(visual_startup, monkeypatch, case):
    fx = visual_startup
    startup_end = fx.options["startup_end"]
    reviews, launches = [], []
    interruption = KeyboardInterrupt("synthetic startup review interruption")
    preexisting = None
    stopped = launch.process.PrivateServingProcessOutcome(launch.process.KIND_STOPPED, None)

    def review(page, cutoff):
        reviews.append((page, cutoff))
        if case == "changed-holder":
            object.__setattr__(fx.options["page_records"], "custody", type(fx.custody)())
        if case == "changed-selection":
            object.__setattr__(fx.selection, "generation", 2)
        if case == "changed-reference":
            object.__setattr__(fx.options["reference"], "sha256", "0" * 64)
        if case == "changed-gateway":
            fx.path.write_bytes(b"{}")
        if case == "changed-epoch" and len(reviews) == 1:
            session = fx.owned.serving
            session.select(2, (session.scope,))
        if case == "review-interruption":
            raise interruption
        return True

    def serve(host, port, backlog, **kwargs):
        assert (host, port, backlog) == ("127.0.0.1", 0, 5)
        launches.append(kwargs)
        assert reviews and all(cutoff is startup_end for _, cutoff in reviews)
        # The mode checks the new operation end independently of the startup end.
        later = monotonic() + 22.0
        assert later > startup_end and kwargs["scan_profile"].current(later) is True
        assert reviews[-1][1] is later
        return stopped

    fx.selection = replace(fx.selection, authorize_review=review)
    monkeypatch.setattr(launch.process, "serve_private_serving_process", serve)
    monkeypatch.setattr(launch, "_release_owner", _unexpected)
    if case == "wrong-approval":
        fx.approval = replace(fx.approval, plan_sha256="0" * 64)
    if case == "inventory":
        fx.approval = replace(fx.approval, inventory=fx.owned.pages.inventory)
    if case == "preexisting":
        preexisting = _pending(fx)
    if case == "busy":
        assert fx.custody._reservation.acquire(blocking=False)
    if case == "late":
        fx.options["startup_end"] = monotonic() - 0.1
    if case == "duration":
        fx.options["operation_duration_seconds"] = 31.0
    try:
        if case == "review-interruption":
            with pytest.raises(KeyboardInterrupt) as caught:
                _run(fx)
            assert caught.value is interruption
        elif case == "none":
            assert _run(fx) is stopped
            kwargs, = launches
            mode = kwargs["scan_profile"]
            assert type(mode) is launch.VisualDispatch
            assert mode.reader is kwargs["reader"] is fx.options["reader"]
            assert mode.page_records is kwargs["page_records"] is fx.options["page_records"]
            assert mode.store_roots is kwargs["store_roots"] is fx.owned.roots
            assert mode.revision_bindings is kwargs["revision_bindings"]
            revision = fx.owned.serving.chosen.revision.revision_id
            assert mode.revision_bindings == {revision: fx.owned.revisions[revision]}
            assert kwarg_limits(kwargs) == (8192, 1024, 4096, 65536, 1)
            assert (kwargs["slots"]._total, kwargs["slots"]._per_principal) == (1, 1)
            modes = kwargs["supported_retrieval_modes"]
            languages = kwargs["supported_response_languages"]
            assert type(modes) is frozenset and modes == {"hybrid"}
            assert type(languages) is frozenset and languages == {"en"}
            _admit_configured(kwargs["max_result_count"], modes, languages)
            assert all(kwargs[key] is None for key in ("originals", "derived", "encoder",
                                                       "generator", "composition"))
            assert fx.transports == [mode.profile.transport]
        else:
            _assert_startup_refusal(_run(fx))

        if case != "none":
            assert launches == []
        if case in ("wrong-approval", "inventory", "preexisting", "busy", "late", "duration"):
            assert reviews == fx.transports == []
        if preexisting is not None:
            assert fx.custody.pair is preexisting and not preexisting.original._closed
    finally:
        if case == "busy":
            fx.custody._reservation.release()
        if preexisting is not None:
            fx.custody.retry_release()
    _assert_settled(fx.owned.pages)


@pytest.mark.parametrize("configured", [None, "callable", "invalid"])
def test_launch_configures_only_opted_in_search(visual_startup, monkeypatch, configured):
    fx = visual_startup
    approval = _unexpected if configured == "callable" else configured
    fx.options["authorize_search"] = approval
    launches = []
    stopped = launch.process.PrivateServingProcessOutcome(launch.process.KIND_STOPPED, None)

    def serve(*args, **kwargs):
        launches.append(kwargs)
        return stopped

    monkeypatch.setattr(launch.process, "serve_private_serving_process", serve)
    result = _run(fx)
    if configured == "invalid":
        _assert_startup_refusal(result)
        assert not launches and not fx.transports
    else:
        assert result == stopped
        kwargs, = launches
        assert kwargs["scan_profile"].authorize_search is approval
        if configured == "callable":
            assert kwargs["supported_retrieval_modes"] == frozenset({"reviewed_scan_lexical"})
            assert (kwargs["max_result_count"], kwargs["default_result_count"]) == (32, 5)
        else:
            assert kwargs["supported_retrieval_modes"] == frozenset({"hybrid"})
            assert (kwargs["max_result_count"], kwargs["default_result_count"]) == (1, 1)
    _assert_settled(fx.owned.pages)


def kwarg_limits(kwargs):
    return tuple(kwargs[name] for name in (
        "head_bound_bytes", "read_bound_bytes", "body_ceiling_bytes",
        "send_chunk_bytes", "max_result_count",
    ))


@pytest.mark.parametrize("case", ["clean", "ordinary", "primary", "cleanup", "busy"])
def test_launch_settles_only_its_quiescent_pending_holder(visual_startup, monkeypatch, case):
    fx = visual_startup
    stopped = launch.process.PrivateServingProcessOutcome(launch.process.KIND_STOPPED, None)
    interruption = KeyboardInterrupt("synthetic process interruption")
    cleanup = SystemExit("synthetic close interruption")
    pending, releases = [], []
    release = launch._release_owner
    real_close = OriginalStore.close

    def close(store):
        if pending and store is pending[0].original:
            if case == "ordinary":
                raise OSError("synthetic pending original close")
            if case in ("primary", "cleanup"):
                raise cleanup
        return real_close(store)

    def settle(owner):
        assert owner is fx.custody and not owner._reservation.locked()
        releases.append(owner)
        return release(owner)

    def serve(*args, **kwargs):
        pending.append(_pending(fx))
        if case == "busy":
            assert fx.custody._reservation.acquire(blocking=False)
        if case == "primary":
            raise interruption
        return stopped

    monkeypatch.setattr(launch.process, "serve_private_serving_process", serve)
    monkeypatch.setattr(launch, "_release_owner", settle)
    with monkeypatch.context() as fault:
        fault.setattr(OriginalStore, "close", close)
        if case in ("primary", "cleanup"):
            expected = interruption if case == "primary" else cleanup
            with pytest.raises(type(expected)) as caught:
                _run(fx)
            assert caught.value is expected
        else:
            result = _run(fx)
            if case == "clean":
                assert result is stopped and pending[0].original._closed
            else:
                assert result == launch.process.PrivateServingProcessOutcome(
                    launch.process.KIND_REFUSED, launch.process.REASON_RUNTIME,
                )
        assert releases == ([] if case == "busy" else [fx.custody])
        if case != "clean":
            assert fx.custody.pair is pending[0] and not pending[0].original._closed
    if case == "busy":
        fx.custody._reservation.release()
    if case != "clean":
        fx.custody.retry_release()
    _assert_settled(fx.owned.pages)


@pytest.mark.parametrize("change", ["gateway-file", "reader-epoch", "usage-withdrawal"])
def test_visual_operation_rechecks_gateway_association(visual_startup, monkeypatch, change):
    fx = visual_startup
    session = fx.owned.serving
    counted, observed, posted, accounted = [], [], [], []
    gateway_current = VisualGateway.current

    def current(gateway, end):
        observed.append(end)
        return gateway_current(gateway, end)

    def count(request, payload, render_attempt, cutoff):
        counted.append(cutoff)
        if change == "gateway-file":
            fx.path.write_bytes(b"{}")
        elif change == "reader-epoch":
            session.select(2, (session.scope,))
        budget = fx.approval.image_budget.route
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=session.scan.backend, template_build_id=budget.template_build_id,
            tokenizer_policy=budget.tokenizer_policy, context_capacity=budget.context_capacity,
            render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        assert change == "usage-withdrawal"
        posted.append(deadline)
        return 200, _provider_response(
            json.dumps({"quote": _LINE}), {"input_tokens": 31, "output_tokens": 4},
        )

    def account(request_id, result, usage, cutoff):
        assert change == "usage-withdrawal" and len(posted) == 1
        accounted.append((request_id, result, usage.input_tokens, cutoff))
        fx.path.write_bytes(b"{}")
        return True

    fx.approval = replace(
        fx.approval,
        authorize=lambda eligible, question, cutoff: eligible == fx.approval.pages,
        allow_image=lambda page, question, cutoff: page == session.chosen,
        approve_citation=lambda page, question, cutoff: page == session.chosen,
        record_usage=account,
        image_budget=replace(fx.approval.image_budget, route=replace(
            fx.approval.image_budget.route, observe=GatewayRenderedBudgetObserverWithEnd(count),
        )),
    )
    stopped = launch.process.PrivateServingProcessOutcome(launch.process.KIND_STOPPED, None)

    def serve(*args, **kwargs):
        assert counted == [] and observed
        end = monotonic() + 20.0
        mode = kwargs["scan_profile"]
        status, response = _exchange(
            _request("answer", fx.owned), end, _REQUEST,
            **{name: kwargs[name] for name in (
                "slots", "restrictions", "store_roots", "store_root", "page_records",
                "revision_bindings", "reader", "body_cap_bytes", "byte_ceiling", "scan_profile",
                "max_result_count", "supported_retrieval_modes", "supported_response_languages",
            )},
        )
        assert status == 503 and json.loads(response)["code"] == "profile-unavailable"
        (cutoff,) = counted
        assert cutoff < end and cutoff is not fx.options["startup_end"]
        if change != "reader-epoch":
            assert cutoff in observed
        assert observed[-1] is end
        if change == "usage-withdrawal":
            assert accounted == [(_REQUEST, "answered", 31, end)]
        else:
            assert posted == accounted == []
        assert mode.profile.transport is fx.transports[0]
        return stopped

    monkeypatch.setattr(VisualGateway, "current", current)
    monkeypatch.setattr(launch.process, "serve_private_serving_process", serve)
    monkeypatch.setattr(GatewayTransport, "post_json", post)
    assert _run(fx) is stopped
    _assert_settled(fx.owned.pages)
