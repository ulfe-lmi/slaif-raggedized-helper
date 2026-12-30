"""Approved synthetic plans through checked serving supply preparation."""

from dataclasses import replace
import json
from pathlib import Path
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import native_tokenizers
from slaif_raggedized_helper import private_online_serving_connection as connection
from slaif_raggedized_helper import private_online_serving_current_recheck as current
from slaif_raggedized_helper import private_online_serving_gateway as serving_gateway
from slaif_raggedized_helper import private_online_serving_plan_supply as plan_supply
from slaif_raggedized_helper import rerank_local_transport as transport
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator

import test_gateway_rendered_budget_witness as wire
import test_private_online_serving_annotation_authority as authority_fixture
import test_private_online_serving_connection as connected
from test_private_online_serving_operator_supply import (  # noqa: F401
    _configured_reference,
    app_data,
    checked_supply,
    declaration,
    dual,
    lease_world,
)
from test_private_online_serving_plan import _wire, _write
from test_private_online_serving_rerank_declaration import _wire_declaration
from test_private_online_serving_supply_journey import _approved_files

supply = plan_supply.supply
launch = plan_supply.launch
authority = plan_supply.annotation_authority
_READ_WORKER_FIXED_END = transport.RerankLocalClient._readiness_fixed_end
_STAGES = (
    ("plan", plan_supply.plan_file, "read_approved_serving_plan"),
    ("annotation", authority, "read_approved_serving_annotation_authority"),
    ("rerank", plan_supply.rerank_declaration, "read_approved_serving_rerank_declaration"),
    ("supply", supply, "prepare_serving_operator_supply"),
)
_SUPPLY_STAGES = (
    ("batch", launch.batch_file, "read_approved_serving_job_batch"),
    ("gateway_current", supply.gateway_current_file, "read_approved_serving_gateway_current"),
    ("rerank_current", supply.rerank_current_file, "read_approved_serving_rerank_current"),
    ("configured", supply, "resolve_secret_reference"),
    ("attachment", supply.attachment, "prepare_serving_rerank_attachment"),
)


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded preparation reached a dormant or later stage")


def _fixed():
    return launch._configuration_refused()


@pytest.fixture
def approved_supply(checked_supply, tmp_path, monkeypatch):  # noqa: F811
    fixture = checked_supply
    folder = tmp_path / "approved-plan"
    folder.mkdir(mode=0o700)
    selected = folder / "configured-input"
    _write(selected, b"synthetic-configured-input\n")
    config = _configured_reference(fixture, selected)
    inputs = fixture.inputs
    rerank = inputs["rerank"]
    annotation_path, annotation_pin = authority_fixture._approved_file(
        tmp_path, authority_fixture._wire(authority_fixture._document()),
    )
    rerank_path = folder / "rerank.json"
    rerank_pin = _write(rerank_path, _wire(_wire_declaration({
        name: getattr(rerank, name) for name in (
            "definition", "runtime", "manifest", "serving_scope",
            "private_root", "client_exchange_cap", "limit",
        )
    })))
    current = _approved_files(folder, inputs["gateway_current"], rerank)
    row = {
        "schema": 1,
        "declaration_path": fixture.paths[0],
        "config_path": fixture.paths[1],
        "batch": {"path": fixture.paths[2], "sha256": fixture.digest},
        "annotation": {"path": annotation_path, "sha256": annotation_pin},
        "rerank": {"path": str(rerank_path), "sha256": rerank_pin},
        "count": 2, "budget": 496, "output_reserve": 16, "deadline_ms": 23_125,
    }
    for kind in ("gateway_current", "rerank_current"):
        row[kind] = {
            "path": current[f"{kind}_path"], "sha256": current[f"expected_{kind}_sha256"],
        }
    path = folder / "launch.json"
    pin = _write(path, _wire(row))
    counted = []

    def count_bytes(payload):
        counted.append(payload)
        return 9

    # The fixture has already published its disposable snapshot. The measured
    # phase allows checked reads and construction of unopened holders.
    monkeypatch.setattr(launch, "run_private_serving_launch", _unexpected)
    monkeypatch.setattr(native_tokenizers, "_argv", _unexpected)
    monkeypatch.setattr(GatewayGenerator, "generate_guarded", _unexpected)
    monkeypatch.setattr(supply.stores.ExistingStorePair, "acquire", _unexpected)
    return SimpleNamespace(
        path=path, pin=pin, row=row, config=config, fixture=fixture, counted=counted,
        arguments=dict(
            startup_end=time.monotonic() + 20.0,
            gateway_count=replace(inputs["gateway_count"], count_bytes=count_bytes),
            count_sequence=inputs["count_sequence"],
        ),
    )


def _prepare(approved):
    return plan_supply.prepare_approved_serving_supply(
        str(approved.path), approved.pin, **approved.arguments,
    )


def _track(monkeypatch, stages, calls, *, before=None, after=None):
    def observe(label, real):
        def call(*args, **kwargs):
            calls.append(label)
            if before is not None:
                before(label, args, kwargs)
            result = real(*args, **kwargs)
            if after is not None:
                after(label, result)
            return result
        return call

    for label, module, name in stages:
        monkeypatch.setattr(module, name, observe(label, getattr(module, name)))


def test_checked_plan_forwards_exact_supply_and_operation_binding(
    approved_supply, tmp_path, monkeypatch,
):
    approved = approved_supply
    row, arguments = approved.row, approved.arguments
    startup_end = arguments["startup_end"]
    calls, returned = [], {}

    def before(label, args, kwargs):
        if label == "supply":
            checked = returned["annotation"]
            assert args == (
                row["declaration_path"], row["config_path"],
                row["batch"]["path"], row["batch"]["sha256"],
            )
            observe = kwargs["policy_observation"]
            assert observe._approved is checked and observe._end is startup_end
            assert kwargs == {
                "startup_end": startup_end,
                **{field: getattr(checked, field) for field in (
                    "grants", "restrictions", "template_id", "policy", "runtime",
                )},
                "policy_observation": observe,
                "gateway_count": arguments["gateway_count"],
                "count_sequence": arguments["count_sequence"],
                "rerank": returned["rerank"],
                "count": 2, "budget": 496, "output_reserve": 16, "deadline_seconds": 23.125,
                "gateway_current_path": row["gateway_current"]["path"],
                "expected_gateway_current_sha256": row["gateway_current"]["sha256"],
                "rerank_current_path": row["rerank_current"]["path"],
                "expected_rerank_current_sha256": row["rerank_current"]["sha256"],
                "use_configured_gateway_input": True,
            }
            assert kwargs["startup_end"] is startup_end
            assert kwargs["gateway_count"] is arguments["gateway_count"]
            assert kwargs["count_sequence"] is arguments["count_sequence"]
            assert kwargs["rerank"] is returned["rerank"]
            for field in ("grants", "restrictions", "template_id", "policy", "runtime"):
                assert kwargs[field] is getattr(checked, field)
        elif label in ("plan", "annotation", "rerank", "batch", "gateway_current",
                       "rerank_current"):
            reference = ({"path": str(approved.path), "sha256": approved.pin}
                         if label == "plan" else row[label])
            assert args == (reference["path"], reference["sha256"], startup_end)
            assert args[-1] is startup_end
        elif label == "attachment":
            current = returned["rerank_current"]
            assert kwargs["worker"] is current.worker
            assert kwargs["gate_evidence"] is current.gate_evidence
            assert kwargs["end"] is startup_end
        elif label == "configured":
            assert args[0].name == approved.config["secrets"]["selected"]["name"]

    def after(label, value):
        assert label not in returned
        returned[label] = value

    with monkeypatch.context() as tracking:
        _track(tracking, (*_STAGES, *_SUPPLY_STAGES), calls, before=before, after=after)
        result = _prepare(approved)
    assert calls == [
        "plan", "annotation", "rerank", "supply", "batch", "gateway_current",
        "rerank_current", "configured", "attachment",
    ]
    assert approved.counted == []
    assert type(result) is supply.PreparedServingOperatorSupply and result is returned["supply"]
    assert result.startup_gateway.current is returned["gateway_current"]
    assert result.startup_gateway.api_key is returned["configured"].value
    assert result.startup_rerank is returned["attachment"]
    assert result.count_sequence is arguments["count_sequence"]
    assert (result.count, result.budget, result.output_reserve, result.deadline_seconds) == (
        2, 496, 16, 23.125,
    )
    prepared = result.prepared
    assert prepared.inventory.end is prepared.resources.prepared.startup_end is startup_end
    assert prepared.inventory.snapshot_id == approved.fixture.snapshot_id
    assert tuple(owner.chunk_id for owner in prepared.inventory.owners) == tuple(
        reference.chunk_id for reference in approved.fixture.references
    )
    resources = prepared.resources.startup_resources.resources
    assert resources.resident.encoder is resources.pair.original is resources.pair.derived is None
    assert not resources.resident._claimed and not resources.pair._claimed
    for holder in (result.search_store_custody, result.answer_store_custody,
                   result.span_store_custody):
        assert holder.pair is None and not holder._reservation.locked()

    selection = approved.fixture.selected
    snapshot = supply.status.SnapshotObservation(
        approved.fixture.snapshot_id, selection.policy_epoch, True,
    )
    config = prepared.resources.prepared.config
    startup_gateway = result.startup_gateway
    gateway = serving_gateway.prepare_serving_gateway(
        config.generator, selection, approved.fixture.route, end=startup_end,
        budget=startup_gateway.budget, current=startup_gateway.current,
        api_key=startup_gateway.api_key,
    ).observation
    attachment = result.startup_rerank
    warmed = _wire({
        "status": "warmed",
        "model_fingerprint": "sha256:" + attachment.worker.model_artifact_sha256,
        "tokenizer_fingerprint": attachment.worker.observed_tokenizer_definition_fingerprint,
        "listener_lifetime": "0123456789abcdef0123456789abcdef",
    })
    worker_ends, exchange_ends = [], []

    def observe_worker_end(end):
        worker_ends.append(end)
        return _READ_WORKER_FIXED_END(attachment.client, end)

    def observe_worker(method, path, body, limit, end):
        assert (method, path, body) == ("GET", "/internal/v1/checked-readiness", b"")
        assert len(warmed) <= limit
        exchange_ends.append(end)
        return 200, warmed

    monkeypatch.setattr(attachment.client, "_socket_exchange", observe_worker)
    monkeypatch.setattr(attachment.client, "_readiness_fixed_end", observe_worker_end)
    composition = current.query._prepare_retained_rerank_runtime(
        attachment.client, config, attachment.manifest, attachment.worker,
        end=startup_end, expected_epoch=selection.policy_epoch,
        gate_evidence=attachment.gate_evidence, serving_scope=attachment.serving_scope,
        definition=attachment.definition, runtime=attachment.runtime, limit=attachment.limit,
        rerank_profile=selection.rerank_profile.name, query_profile=selection.query_profile.name,
    )
    profile = supply.status.ProfileObservation(composition.profile, selection.policy_epoch)
    assert len(worker_ends) == 1 and worker_ends[0] is startup_end
    assert len(exchange_ends) == 1 and exchange_ends[0] <= startup_end

    operation_end = time.monotonic() + 10.0
    handoff = connected._admitted_answer_handoff(tmp_path, operation_end, selection.policy_epoch)
    dispatched = []
    observer_reads = []
    current_reads = []
    deps = launch._entry_arguments(prepared)

    def observe_current(label, args, kwargs):
        if label == "snapshot":
            assert args == (operation_end, approved.fixture.snapshot_id,
                            deps["expected_generation"], deps["store_root"])
            assert args[0] is operation_end
        else:
            path, pin, end = args
            assert (path, pin) == (row[label]["path"], row[label]["sha256"])
            if label == "annotation":
                observer_reads.append(end)
            else:
                assert end is operation_end

    response_body = b'{"answers":[]}'

    def answer(admitted, **kwargs):
        dispatched.append(kwargs)
        assert admitted is handoff and admitted.end is operation_end
        bound = kwargs["policy_observation"]
        assert bound is not prepared.policy_observation
        assert bound() == prepared.policy
        return connected.par.OnlineAnswerRouteResult(
            connected.REQUEST_ID, connected.par.STATUS_SUCCESS, response_body,
        )

    _track(monkeypatch, (
        ("annotation", authority, "read_approved_serving_annotation_authority"),
        ("gateway_current", current.gateway, "read_approved_serving_gateway_current"),
        ("rerank_current", current.rerank, "read_approved_serving_rerank_current"),
        ("snapshot", current.selection, "_confirm_selected_enriched_startup_pointer"),
    ), current_reads, before=observe_current)
    monkeypatch.setattr(connection.psoa, "execute_online_serving_answer", answer)

    def dispatch(runtime):
        return connection._dispatch(
            handoff, connected.REQUEST_ID, operation_end,
            max_result_count=60, body_cap_bytes=1024, byte_ceiling=4096,
            slots=deps["slots"], originals=None, derived=None, store_root=deps["store_root"],
            encoder=None, composition=runtime, expected_snapshot_id=deps["expected_snapshot_id"],
            expected_generation=deps["expected_generation"], owners=deps["owners"],
            grants=deps["grants"], restrictions=deps["restrictions"],
            template_id=deps["template_id"], policy=deps["policy"],
            policy_observation=deps["policy_observation"],
            default_result_count=2, count=result.count, budget=result.budget,
            count_sequence=result.count_sequence, generator=None,
            output_reserve=result.output_reserve, deadline_seconds=result.deadline_seconds,
            support_plan=deps["support_plan"], annotation_owner=None, address_owner=None,
            reader=deps["reader"], revision_bindings=None, runtime=deps["runtime"],
            selection=selection, snapshot=snapshot, status_policy=None, gateway=gateway,
            profile=profile, fallback=None, store_custody=None, store_roots=None,
            answer_store_custody=None, span_store_custody=None,
        )

    refused = dispatch(None)
    refusal_body = connected._refusal_document(
        503, "profile-unavailable", "serving profile unavailable",
    )
    assert refused.body == refusal_body
    assert refused.head == connected._head_bytes(503, connected.hpr.CONTENT_JSON, len(refusal_body))
    assert dispatched == current_reads == observer_reads == []
    assert len(worker_ends) == 1

    staged = dispatch(composition)
    assert staged.body == response_body
    assert staged.head == connected._head_bytes(
        200, connected.hpr.CONTENT_JSON, len(response_body),
    )
    assert len(dispatched) == 1
    sent = dispatched[0]
    assert sent["composition"] is composition
    assert sent["expected_snapshot_id"] == prepared.inventory.snapshot_id
    assert sent["expected_generation"] == prepared.inventory.generation
    assert sent["owners"] is prepared.inventory.owners
    assert sent["support_plan"] is prepared.inventory
    assert sent["grants"] is prepared.grants and sent["restrictions"] is prepared.restrictions
    assert (sent["count"], sent["budget"], sent["output_reserve"], sent["deadline_seconds"]) == (
        2, 496, 16, 23.125,
    )
    assert sent["count_sequence"] is arguments["count_sequence"]
    assert sent["byte_ceiling"] == 1024
    assert current_reads == [
        "annotation", "gateway_current", "rerank_current", "snapshot", "annotation",
    ]
    assert len(worker_ends) == 2 and worker_ends[1] is operation_end
    assert len(exchange_ends) == 2 and exchange_ends[1] <= operation_end
    assert len(observer_reads) == 2 and all(end is operation_end for end in observer_reads)
    assert prepared.policy_observation() == prepared.policy
    assert len(observer_reads) == 3 and observer_reads[2] is startup_end
    assert approved.counted == []

    route = result.startup_gateway.budget.route
    request = wire.make_request()
    payload = b'{"synthetic":"rendered bytes"}'
    observation = route.observe(request, payload, "synthetic-attempt")
    assert approved.counted == [payload] and approved.counted[0] is payload
    assert observation.prompt_bytes is payload and observation.prompt_tokens == 9
    assert observation.context_capacity == 512


@pytest.mark.parametrize("changed", ["plan", "annotation", "rerank", "batch",
                                     "gateway_current", "rerank_current", "artifact"])
def test_changed_pinned_bytes_keep_the_fixed_refusal(approved_supply, changed, monkeypatch):
    approved = approved_supply
    if changed == "plan":
        path = approved.path
    elif changed == "artifact":
        path = approved.fixture.inputs["rerank"].definition.artifact
    else:
        path = Path(approved.row[changed]["path"])
    path.write_bytes(path.read_bytes() + b"\n")
    monkeypatch.setattr(supply, "resolve_secret_reference", _unexpected)
    monkeypatch.setattr(supply.attachment, "prepare_serving_rerank_attachment", _unexpected)
    assert _prepare(approved) == _fixed()
    assert approved.counted == []


@pytest.mark.parametrize("stage", [
    "initial", "plan", "annotation", "rerank", "batch", "gateway_current",
    "rerank_current", "configured", "attachment", "supply",
])
def test_expiry_withholds_the_result_at_each_boundary(approved_supply, stage, monkeypatch):
    approved = approved_supply
    end = approved.arguments["startup_end"]
    clock = time.monotonic
    now = end if stage == "initial" else None
    calls = []

    def monotonic():
        return clock() if now is None else now

    def after(label, value):
        nonlocal now
        if label == stage:
            assert value is not None and value != _fixed()
            now = end

    monkeypatch.setattr(time, "monotonic", monotonic)
    _track(monkeypatch, (*_STAGES, *_SUPPLY_STAGES), calls, after=after)
    assert _prepare(approved) == _fixed()
    order = ["plan", "annotation", "rerank", "supply", "batch",
             "gateway_current", "rerank_current", "configured", "attachment"]
    if stage == "initial":
        assert calls == []
    elif stage == "supply":
        assert calls == order and now is end
    else:
        assert calls == order[:order.index(stage) + 1] and now is end
    assert approved.counted == []


@pytest.mark.parametrize("limit", ["declared-context", "configured-reserve"])
def test_insufficient_setup_limits_refuse(approved_supply, limit, monkeypatch):
    approved = approved_supply
    if limit == "declared-context":
        approved.arguments["gateway_count"] = replace(
            approved.arguments["gateway_count"], context_capacity=511,
        )
        monkeypatch.setattr(authority, "read_approved_serving_annotation_authority", _unexpected)
    else:
        config = Path(approved.row["config_path"])
        approved.config["generator"]["output_reserve_tokens"] = 15
        config.write_bytes(_wire(approved.config))
    assert _prepare(approved) == _fixed()
    assert approved.counted == []


@pytest.mark.parametrize("kind", ["foreign-declaration", "declaration-subclass",
                                  "noncallable-wire-count", "noncallable-sequence-count"])
def test_counter_admission_precedes_file_work(monkeypatch, kind):
    class ForeignCount(plan_supply.GatewayTextCountDeclaration):
        pass

    args = ("route", "runtime", "tokenizer", "template", 512, 4096)
    count_type = (ForeignCount if kind == "declaration-subclass"
                  else plan_supply.GatewayTextCountDeclaration)
    gateway_count = count_type(
        *args, None if kind == "noncallable-wire-count" else _unexpected,
    )
    if kind == "foreign-declaration":
        gateway_count = SimpleNamespace(count_bytes=_unexpected, context_capacity=512)
    count_sequence = None if kind == "noncallable-sequence-count" else _unexpected
    monkeypatch.setattr(plan_supply.plan_file, "read_approved_serving_plan", _unexpected)
    result = plan_supply.prepare_approved_serving_supply(
        "/synthetic/plan", "0" * 64, startup_end=time.monotonic() + 10.0,
        gateway_count=gateway_count, count_sequence=count_sequence,
    )
    assert result == _fixed()


@pytest.mark.parametrize("stage", ["plan", "annotation", "rerank", "supply"])
@pytest.mark.parametrize("failure", ["ordinary", "interruption"])
def test_stage_failure_retains_the_fixed_outcome_or_interruption(
    approved_supply, stage, failure, monkeypatch, capsys, caplog,
):
    sentinel = "synthetic non-authoritative stage marker"
    fault = OSError(sentinel) if failure == "ordinary" else KeyboardInterrupt(sentinel)
    calls = []

    def before(label, args, kwargs):
        if label == stage:
            raise fault

    _track(monkeypatch, _STAGES, calls, before=before)
    if failure == "ordinary":
        result = _prepare(approved_supply)
        assert result == _fixed() and sentinel not in repr(result)
    else:
        with pytest.raises(KeyboardInterrupt) as caught:
            _prepare(approved_supply)
        assert caught.value is fault
    stages = [label for label, _, _ in _STAGES]
    assert calls == stages[:stages.index(stage) + 1]
    assert approved_supply.counted == []
    captured = capsys.readouterr()
    assert (captured.out, captured.err, caplog.text) == ("", "", "")


def test_existing_refusal_returns_by_identity(approved_supply, monkeypatch):
    approved = approved_supply
    path = Path(approved.row["annotation"]["path"])
    document = json.loads(path.read_bytes())
    # This independently approved runtime differs from the checked job inputs.
    document["runtime"] = "sha256:" + "f" * 64
    approved.row["annotation"]["sha256"] = _write(path, _wire(document))
    approved.pin = _write(approved.path, _wire(approved.row))
    calls = []
    prepare = supply.prepare_serving_operator_supply

    def observe(*args, **kwargs):
        assert kwargs["runtime"] == document["runtime"]
        refusal = prepare(*args, **kwargs)
        calls.append(refusal)
        return refusal

    monkeypatch.setattr(supply, "prepare_serving_operator_supply", observe)
    monkeypatch.setattr(supply, "resolve_secret_reference", _unexpected)
    result = _prepare(approved)
    assert len(calls) == 1 and result is calls[0] and result == _fixed()
    assert approved.counted == []
