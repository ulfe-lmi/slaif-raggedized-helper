"""Configured scan startup through the real selection, Gateway and approval owners."""

from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_online_serving_entry as entry
from slaif_raggedized_helper import private_scan_plan as plan
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_serving_gateway_budget import (
    GatewayTextCountDeclaration,
    prepare_serving_gateway_budget,
)
from slaif_raggedized_helper.private_online_serving_pages import ServingPages
from slaif_raggedized_helper.private_scan_profile import ScanProfile
from test_private_online_serving_entry import (
    _entry,
    _startup,
    _startup_fixture_payload,
    _write_fixture,
    rerank_startup_form,  # noqa: F401 - shared fixture
)
from test_private_online_serving_gateway import _synthetic_current
from test_private_scan_owned_journey import (
    _CAP,
    owned_scan,  # noqa: F401 - shared fixture
    scan,  # noqa: F401 - shared fixture
    serving,  # noqa: F401 - shared fixture
)

_PIN = "a" * 64


def _unexpected(*args, **kwargs):
    pytest.fail("the configured startup test reached an operation-owned collaborator")


@pytest.mark.parametrize("case", [
    "scan", "ordinary", "missing-holder", "mixed", "pin", "roster", "image-limit", "binding",
    "late", "interrupt",
])
def test_configured_scan_startup(
    owned_scan, rerank_startup_form, tmp_path, monkeypatch, case,  # noqa: F811
):
    fixture = owned_scan.serving.scan
    end = owned_scan.serving.end
    roots = owned_scan.roots
    startup = _startup(startup_end=end)
    payload = _startup_fixture_payload()
    payload["generator"] = fixture.config.model_dump(mode="json")
    payload["serving_store_roots"] = roots.model_dump(mode="json")
    config_path = _write_fixture(tmp_path, "scan-entry.json", payload)
    config = entry.cfg.load_config(config_path)
    snapshot = entry.pss.SnapshotObservation("sha256:" + "b" * 64, 1, True)
    selected, declared = entry.pss.configured_online_selection(
        config, snapshot, startup.rerank_profile, startup.query_profile,
        code_scope=startup.code_scope, model_scope=startup.model_scope,
        runtime_scope=startup.runtime_scope,
    )
    text_budget = prepare_serving_gateway_budget(
        config.generator, selected.runtime_scope,
        GatewayTextCountDeclaration(
            selected.route_identity, selected.runtime_scope, "synthetic-text-count",
            "synthetic-text-template", 192, _CAP, _unexpected,
        ),
        end=end,
    )
    gateway = entry.PrivateServingStartupGateway(
        budget=text_budget, current=_synthetic_current(selected, declared),
    )
    image = entry.psg.ServingGatewayBudget(
        selected.route_identity, selected.runtime_scope,
        GatewayRenderedBudgetRoute(
            128, "synthetic-image-count", "synthetic-image-template",
            GatewayRenderedBudgetObserverWithEnd(_unexpected),
        ),
    )
    approval = plan.ScanPlanApproval(
        plan_sha256=_PIN, pages=fixture.pages, inventory=fixture.inventory,
        authorize=_unexpected, allow_image=_unexpected, approve_citation=_unexpected,
        model=fixture.model, projector_fingerprint=fixture.projector,
        image_budget=image, record_usage=_unexpected,
    )
    pages = ServingPages(
        fixture.inventory, owned_scan.pages.custody,
        None if case == "ordinary" else (_PIN, approval),
    )
    resident = entry.pse.ServingResidentEncoder(str(tmp_path / "synthetic-encoder.json"), end)
    pair = entry.stores.ExistingStorePair(end)
    views = entry.PrivateServingStartupSourceViews(
        entry.PrivateServingStartupResources(resident, pair), _CAP, 64,
    )
    rerank, _ = rerank_startup_form
    readiness = entry.rpr.ProfileReadinessReport(
        entry.rpr.SelectionReport(
            entry.rpr.SELECTION_SELECTED, selected.rerank_profile, selected.query_profile, None,
        ),
        entry.rpr.ReadinessAssessment(entry.rpr.READINESS_READY, (), True, True, "qualified", ()),
    )
    retained = entry.rsq.RetainedRerankRuntime(
        definition=rerank.definition, runtime=rerank.runtime, limit=rerank.limit,
        model_fingerprint=rerank.client._expected_model,
        artifact_sha256=rerank.manifest.lock.artifact_sha256,
        client=rerank.client, profile=readiness, worker=rerank.worker,
    )
    revisions = {} if case == "roster" else owned_scan.revisions
    events, forwarded, binds = [], [], []
    stopped = entry.proc.PrivateServingProcessOutcome(entry.proc.KIND_STOPPED, None)
    interruption = KeyboardInterrupt("synthetic scan binding interruption")

    def acquire(owner):
        assert owner is resident
        events.append("acquire")
        owner._claimed = True
        owner.encoder = SimpleNamespace(close=lambda: events.append("close"))
        return owner

    def lease(*args, **kwargs):
        assert args[0] is pair and args[7] is resident.encoder
        events.append("lease")
        if case == "pin":
            object.__setattr__(pages, "scan_input", ("b" * 64, approval))
        return entry.psop._StartupSourceBindingResult(snapshot, revisions)

    def prepare_rerank(*args, **kwargs):
        assert kwargs["end"] is end
        return retained

    real_bind = plan.bind_scan_profile

    def bind(received, **kwargs):
        assert received is approval and kwargs["end"] is end
        assert kwargs["selection"] == selected and kwargs["page_records"] is pages
        binds.append(kwargs)
        if case == "interrupt":
            raise interruption
        result = real_bind(received, **kwargs)
        if case == "late":
            monkeypatch.setattr(entry, "time", SimpleNamespace(monotonic=lambda: end))
        return result

    def process(*args, **kwargs):
        assert events == ["acquire", "lease"]
        forwarded.append(kwargs)
        return stopped

    monkeypatch.setattr(entry.pse.ServingResidentEncoder, "acquire", acquire)
    monkeypatch.setattr(entry.startup_lease, "_lease_startup_source_bindings", lease)
    monkeypatch.setattr(entry.rsq, "_prepare_retained_rerank_runtime", prepare_rerank)
    monkeypatch.setattr(plan, "bind_scan_profile", bind)
    monkeypatch.setattr(entry.proc, "serve_private_serving_process", process)
    monkeypatch.setattr(GatewayTransport, "post_json", _unexpected)
    assert monotonic() < end
    options = dict(
        startup_selection=startup, startup_resources=views, startup_gateway=gateway,
        startup_rerank=rerank, store_root=roots.snapshots, revision_bindings=None,
        store_custody=entry.stores.SearchStoreCustody(),
        answer_store_custody=entry.stores.AnswerStoreCustody(),
        span_store_custody=(
            None if case == "missing-holder" else entry.stores.RetainedSpanStoreCustody()
        ),
        derived=object() if case == "mixed" else None, page_records=pages,
        reader=owned_scan.serving.reader, expected_snapshot_id=snapshot.snapshot_id,
        expected_generation=snapshot.policy_epoch, byte_ceiling=_CAP,
        body_cap_bytes=32 if case == "image-limit" else _CAP,
        output_reserve=0 if case == "binding" else 24, deadline_seconds=2.0,
    )
    if case == "interrupt":
        with pytest.raises(KeyboardInterrupt) as caught:
            _entry(config_path, _unexpected, **options)
        assert caught.value is interruption
    else:
        outcome = _entry(config_path, _unexpected, **options)
        if case in ("scan", "ordinary"):
            assert outcome is stopped
            call, = forwarded
            assert call["snapshot"] is snapshot and call["selection"] == selected
            assert call["revision_bindings"] is revisions and call["page_records"] is pages
            assert type(call["address_owner"]) is entry.osa.SourceAddressOwner
            assert call["composition"] is retained
            if case == "scan":
                profile = call["scan_profile"]
                assert type(profile) is ScanProfile and profile.pages is approval.pages
                assert profile.inventory is pages.inventory and profile.root == roots.derived
                assert profile.budget is image.route
                assert profile.config.output_reserve_tokens == 24
            else:
                assert "scan_profile" not in call
        else:
            assert outcome == entry.PrivateServingEntryOutcome(
                entry.KIND_REFUSED, entry.REASON_CONFIG,
            )
    assert len(forwarded) == (1 if case in ("scan", "ordinary") else 0)
    binding_cases = ("scan", "roster", "image-limit", "binding", "late", "interrupt")
    assert len(binds) == (1 if case in binding_cases else 0)
    assert events == ([] if case in ("missing-holder", "mixed") else ["acquire", "lease", "close"])
