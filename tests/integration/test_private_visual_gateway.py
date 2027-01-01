"""Checked visual Gateway association with disposable current policy and files."""

from dataclasses import FrozenInstanceError, replace
from hashlib import sha256
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import context_command_input
from slaif_raggedized_helper import private_visual_gateway as visual
from slaif_raggedized_helper.model_clients.gateway import (
    GatewayGenerator,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_serving_gateway import ServingGatewayBudget
from slaif_raggedized_helper.private_online_serving_gateway_budget import (
    GatewayTextCountDeclaration,
    prepare_serving_gateway_budget,
)
from slaif_raggedized_helper.private_online_serving_plan import ServingPlanReference
from slaif_raggedized_helper.private_scan_plan import ScanPlanApproval
from slaif_raggedized_helper.private_scan_profile import ScanProfile
from slaif_raggedized_helper.private_scan_roster import scan_roster_bytes
from test_private_online_serving_gateway import _association, _synthetic_current
from test_private_online_serving_gateway_current_file import _row, _wire, _write
from test_private_scan_owned_journey import owned_scan  # noqa: F401
from test_private_scan_serving_journey import scan, serving  # noqa: F401

_REFUSAL = "^private visual Gateway refused$"


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded preparation fixture reached a count, review or Gateway exchange")


@pytest.fixture
def prepared_inputs(owned_scan, tmp_path, monkeypatch):  # noqa: F811
    session = owned_scan.serving
    fixture = session.scan
    end = monotonic() + 10.0
    pages = (session.chosen, session.other)
    roster_pin = sha256(scan_roster_bytes(pages, generation=11, end=end)).hexdigest()
    epoch = session.reader.read_selection().generation
    selection, declared = _association(fixture.config)
    selection = replace(selection, policy_epoch=epoch, snapshot_id="sha256:" + roster_pin)
    text = prepare_serving_gateway_budget(
        fixture.config, selection.runtime_scope,
        GatewayTextCountDeclaration(
            selection.route_identity, selection.runtime_scope,
            "synthetic-text-count", "synthetic-text-template", 192, 4096, _unexpected,
        ),
        end=end,
    )
    image = ServingGatewayBudget(
        selection.route_identity, selection.runtime_scope,
        GatewayRenderedBudgetRoute(
            128, "synthetic-image-count", "synthetic-image-template",
            GatewayRenderedBudgetObserverWithEnd(_unexpected),
        ),
    )
    approval = ScanPlanApproval(
        plan_sha256=roster_pin, pages=pages, inventory=fixture.inventory,
        authorize=_unexpected, allow_image=_unexpected, approve_citation=_unexpected,
        model=fixture.model, projector_fingerprint=fixture.projector, image_budget=image,
        record_usage=_unexpected,
    )
    directory = tmp_path / "gateway-evidence"
    directory.mkdir(mode=0o700)
    path = directory / "current.json"
    row = _row(_synthetic_current(selection, declared))
    reference = ServingPlanReference(str(path), _write(path, _wire(row), mode=0o600))
    transports = []
    actual_transport = GatewayGenerator._transport_instance

    def transport(generator):
        result = actual_transport(generator)
        transports.append(result)
        return result

    monkeypatch.setattr(GatewayGenerator, "_transport_instance", transport)
    monkeypatch.setattr(GatewayTransport, "post_json", _unexpected)
    return SimpleNamespace(
        path=path, row=row, transports=transports, session=session, selection=selection,
        options=dict(
            approval=approval, config=fixture.config, roster_sha256=roster_pin,
            reference=reference, reader=session.reader, code_scope=selection.code_scope,
            model_scope=selection.model_scope, runtime_scope=selection.runtime_scope,
            text_budget=text, page_records=owned_scan.pages, store_roots=owned_scan.roots,
            output_reserve=24, deadline_seconds=2.0, end=end,
        ),
    )


def test_visual_gateway_uses_one_real_binder_and_fresh_current_end(prepared_inputs, monkeypatch):
    fx = prepared_inputs
    calls = []
    reads = []
    actual_bind = visual.bind_scan_profile
    actual_read = visual.read_approved_serving_gateway_current

    def bind(*args, **kwargs):
        assert kwargs["selection"] == fx.selection
        assert kwargs["selection"].query_profile is kwargs["selection"].rerank_profile is None
        assert kwargs["selection"].fallback_name is None
        assert kwargs["end"] is fx.options["end"]
        result = actual_bind(*args, **kwargs)
        calls.append(result)
        return result

    def read(path, pin, end):
        assert path == fx.options["reference"].path and pin == fx.options["reference"].sha256
        reads.append(end)
        return actual_read(path, pin, end)

    monkeypatch.setattr(visual, "bind_scan_profile", bind)
    monkeypatch.setattr(visual, "read_approved_serving_gateway_current", read)
    bound = visual.prepare_visual_gateway(**fx.options)
    assert type(bound) is visual.VisualGateway and type(bound.profile) is ScanProfile
    assert calls == [bound.profile] and fx.transports == [bound.profile.transport]
    assert bound.policy_epoch == fx.selection.policy_epoch
    assert bound.profile.pages is fx.options["approval"].pages
    assert bound.profile.budget is fx.options["approval"].image_budget.route
    assert bound.profile.config.output_reserve_tokens == 24
    assert bound.profile.config.deadline_seconds == 2.0
    assert repr(bound) == "VisualGateway(<redacted>)" and not hasattr(bound, "__dict__")
    with pytest.raises(FrozenInstanceError):
        bound.policy_epoch = 2

    startup_end = fx.options["end"]
    operation_end = startup_end + 2.0
    monkeypatch.setattr(
        context_command_input, "time", SimpleNamespace(monotonic=lambda: startup_end + 1.0),
    )
    assert bound.current(startup_end) is False
    assert bound.current(operation_end) is True
    first_startup_read, final_startup_read, current_read = reads
    assert first_startup_read is final_startup_read is startup_end
    assert current_read is operation_end
    assert fx.transports == [bound.profile.transport]


@pytest.mark.parametrize("case", ["pin", "missing-budget", "epoch", "route", "scope", "runtime"])
def test_visual_gateway_refuses_crossed_or_missing_approval(prepared_inputs, case):
    fx = prepared_inputs
    options = dict(fx.options)
    row = fx.row
    if case == "pin":
        options["roster_sha256"] = "a" * 64
    elif case == "missing-budget":
        options["approval"] = replace(options["approval"], image_budget=None)
    elif case == "epoch":
        row["policy_epoch"] += 1
    elif case == "route":
        row["route_identity"] = "sha256:" + "b" * 64
    elif case == "scope":
        row["qualification"]["model_scope"] = "different-model-scope"
    else:
        row["runtime_scope"] = "different-runtime-scope"
    options["reference"] = ServingPlanReference(str(fx.path), _write(fx.path, _wire(row)))
    with pytest.raises(ValueError, match=_REFUSAL) as caught:
        visual.prepare_visual_gateway(**options)
    assert caught.value.__cause__ is caught.value.__context__ is None
    assert fx.transports == []


@pytest.mark.parametrize("change", ["policy", "same-epoch", "file", "reference"])
def test_fresh_check_refuses_changed_references_or_policy(prepared_inputs, change):
    fx = prepared_inputs
    bound = visual.prepare_visual_gateway(**fx.options)
    if change in {"policy", "same-epoch"}:
        epoch = bound.policy_epoch + (change == "policy")
        fx.session.select(epoch, (fx.session.narrow_scope,))
    else:
        replacement = fx.path.with_name("replacement.json")
        raw = _wire(fx.row | {"ready": False})
        pin = _write(replacement, raw)
        if change == "file":
            replacement.replace(fx.path)
        else:
            object.__setattr__(fx.options["reference"], "path", str(replacement))
            object.__setattr__(fx.options["reference"], "sha256", pin)
    assert bound.current(monotonic() + 10.0) is False
    assert len(fx.transports) == 1


@pytest.mark.parametrize("change", ["policy", "file"])
def test_startup_change_after_binding_is_refused(prepared_inputs, monkeypatch, change):
    fx = prepared_inputs
    bind = visual.bind_scan_profile

    def observe(*args, **kwargs):
        profile = bind(*args, **kwargs)
        if change == "policy":
            fx.session.select(fx.selection.policy_epoch + 1, (fx.session.narrow_scope,))
        else:
            replacement = fx.path.with_name("during-binding.json")
            _write(replacement, _wire(fx.row | {"ready": False}))
            replacement.replace(fx.path)
        return profile

    monkeypatch.setattr(visual, "bind_scan_profile", observe)
    with pytest.raises(ValueError, match=_REFUSAL):
        visual.prepare_visual_gateway(**fx.options)


def test_late_startup_and_current_results_are_refused(prepared_inputs, monkeypatch):
    fx = prepared_inputs
    bound = visual.prepare_visual_gateway(**fx.options)
    end = fx.options["end"]
    monkeypatch.setattr(
        context_command_input, "time", SimpleNamespace(monotonic=lambda: end),
    )
    monkeypatch.setattr(visual, "read_approved_serving_gateway_current", _unexpected)
    with pytest.raises(ValueError, match=_REFUSAL):
        visual.prepare_visual_gateway(**fx.options)
    assert bound.current(end) is False

    operation_end = end + 1.0

    def late_read(*args):
        monkeypatch.setattr(
            context_command_input, "time", SimpleNamespace(monotonic=lambda: operation_end),
        )
        return visual_evidence

    visual_evidence = actual_evidence(fx)
    monkeypatch.setattr(visual, "read_approved_serving_gateway_current", late_read)
    assert bound.current(operation_end) is False


def actual_evidence(fx):
    from slaif_raggedized_helper.private_online_serving_gateway_current_file import (
        read_approved_serving_gateway_current,
    )

    reference = fx.options["reference"]
    return read_approved_serving_gateway_current(reference.path, reference.sha256, monotonic() + 10)


def test_interruption_preserves_identity_at_startup_and_current(prepared_inputs, monkeypatch):
    fx = prepared_inputs
    bound = visual.prepare_visual_gateway(**fx.options)
    interruption = KeyboardInterrupt("synthetic Gateway evidence interruption")

    def interrupt(*args):
        raise interruption

    monkeypatch.setattr(visual, "read_approved_serving_gateway_current", interrupt)
    with pytest.raises(KeyboardInterrupt) as startup:
        visual.prepare_visual_gateway(**fx.options)
    with pytest.raises(KeyboardInterrupt) as current:
        bound.current(monotonic() + 10.0)
    assert startup.value is current.value is interruption
