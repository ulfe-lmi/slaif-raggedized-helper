"""Supervised argv through checked serving and caller-owned settlement."""

from dataclasses import replace
import signal
from time import monotonic
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from slaif_raggedized_helper import cli
from slaif_raggedized_helper import private_online_serving_plan_run as plan_run
from slaif_raggedized_helper.evidence_pack_budget import EvidenceSequenceCounterWithEnd
from slaif_raggedized_helper.model_clients.gateway import RESPONSES_PATH
from slaif_raggedized_helper.private_online_serve_cli import ServingLaunchContext
from slaif_raggedized_helper.private_online_serving_gateway_budget import GatewayTextCounterWithEnd
from slaif_raggedized_helper.private_online_serving_plan_counts import (
    EvidenceCountRole,
    GatewayCountRole,
    ServingPlanCountApproval,
)
import test_private_online_serving_launch as checked
from test_private_online_serving_launch import (  # noqa: F401
    declaration,
    retained_proof_world,
    search_owner_world,
    short_titled_product,
    support_world,
)
from test_private_online_serving_plan_answer import answer_plan  # noqa: F401
from test_private_online_serving_plan_journey import journey  # noqa: F401
from test_private_online_serving_plan_run import _dormant, _holders
from test_private_online_serving_supply_journey import _scoped_search


def _context(fixture, evidence_counter, gateway_counter):
    wire_declaration = fixture.gateway_count
    artifact = "b" * 64
    preprocessing = "synthetic-count-preprocessing"
    grouping = "synthetic-grouped-excerpt-count"
    approval = ServingPlanCountApproval(
        plan_sha256=fixture.pin,
        route_identity=wire_declaration.route_identity,
        runtime_scope=wire_declaration.runtime_scope,
        tokenizer_artifact_sha256=artifact,
        preprocessing_identity=preprocessing,
        grouped_excerpt_policy=grouping,
        gateway_tokenizer_policy=wire_declaration.tokenizer_policy,
        template_build_id=wire_declaration.template_build_id,
        context_capacity=wire_declaration.context_capacity,
        payload_cap_bytes=wire_declaration.payload_cap_bytes,
    )
    return ServingLaunchContext(
        owner=plan_run.ServingPlanRunOwner(),
        path=fixture.path,
        expected_sha256=fixture.pin,
        startup_end=monotonic() + 28.0,
        approval=approval,
        evidence=EvidenceCountRole(
            tokenizer_artifact_sha256=artifact,
            preprocessing_identity=preprocessing,
            grouped_excerpt_policy=grouping,
            counter=EvidenceSequenceCounterWithEnd(evidence_counter),
        ),
        gateway=GatewayCountRole(
            tokenizer_artifact_sha256=artifact,
            preprocessing_identity=preprocessing,
            declaration=replace(
                wire_declaration, count_bytes=GatewayTextCounterWithEnd(gateway_counter),
            ),
        ),
    )


def _run(context):
    return cli.main(
        ["serve", "--run-plan", "--plan", context.path, "--plan-sha256", context.expected_sha256],
        serve_context=context,
    )


def _fixed_output(capsys, status):
    assert capsys.readouterr() == (
        '{"schema":1,"status":"' + status + '","scope":"plan_run"}\n', "",
    )


def test_supervised_plan_answers_and_reopens_citation(
    answer_plan, monkeypatch, capsys,  # noqa: F811
):
    fixture = answer_plan
    support = checked.checked_fixture
    support._prefer_fixture_document(
        fixture.retained["collaborator"], fixture.retained["transport"], "Data Titre",
    )
    evidence_calls, gateway_calls = [], []

    def count_evidence(sequence, end):
        evidence_calls.append((sequence, end))
        return fixture.count_evidence(sequence)

    def count_gateway(payload, end):
        gateway_calls.append((payload, end, monotonic()))
        return fixture.gateway_count.count_bytes(payload)

    context = _context(fixture, count_evidence, count_gateway)
    owner = context.owner
    read_plan = Mock(wraps=plan_run.plan_supply.plan_file.read_approved_serving_plan)
    release = Mock(wraps=plan_run.lifetime.release_serving_operator_supply)
    serve = plan_run.lifetime.run_serving_operator_supply
    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)

    def observe_serving(supply):
        assert supply is owner.pending_supply
        assert supply.count_sequence is context.evidence.counter
        assert evidence_calls == gateway_calls == fixture.gateway_server.requests == []
        fixture.cleanup.callback(supply.startup_rerank.client.close)
        fixture.prepared = supply.prepared
        fixture.bundle = supply.prepared.resources
        fixture.slots = fixture.bundle.slots
        fixture.holders = _holders(supply)
        fixture.deps = {"span_store_custody": supply.span_store_custody}
        assert fixture.bundle.prepared.startup_end is supply.prepared.inventory.end is (
            context.startup_end
        )
        fixture.guarded = support._guarded_observations(monkeypatch, fixture)
        fixture.state = checked._observe_checked_answer_launch(fixture, monkeypatch)
        return serve(supply)

    monkeypatch.setattr(plan_run.plan_supply.plan_file, "read_approved_serving_plan", read_plan)
    monkeypatch.setattr(plan_run.lifetime, "run_serving_operator_supply", observe_serving)
    monkeypatch.setattr(plan_run.lifetime, "release_serving_operator_supply", release)

    mismatch = replace(context, approval=replace(
        context.approval, grouped_excerpt_policy="other-synthetic-grouping",
    ))
    assert _run(mismatch) == 2
    _fixed_output(capsys, "refused")
    read_plan.assert_not_called()
    release.assert_not_called()
    assert owner.pending_supply is None and owner.reconcile() is False
    assert evidence_calls == gateway_calls == fixture.gateway_server.requests == []

    assert _run(context) == 0
    _fixed_output(capsys, "clean_stop")
    read_plan.assert_called_once_with(fixture.path, fixture.pin, context.startup_end)
    assert all(value is expected for value, expected in zip(
        read_plan.call_args.args, (context.path, context.expected_sha256, context.startup_end),
        strict=True,
    ))
    release.assert_called_once()
    assert owner.pending_supply is None and owner.reconcile() is True
    state = fixture.state
    listener, = state.listeners
    assert state.listener_closes == [(listener, None)] and listener.fileno() == -1
    assert len(state.stops) == 1
    assert tuple(signal.getsignal(number) for number in checked._SIGNALS) == dispositions
    assert all(stream.fileno() == -1 for stream, _, _ in state.connections)
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in fixture.holders.values())
    startup, _, _ = state.pairs
    assert startup.end is context.startup_end
    for pair in state.pairs:
        checked._assert_pair_closed(pair)
    assert fixture.bundle.startup_resources.resources.resident.encoder._state == "closed"

    answer, excerpt, denied, unknown = state.responses
    citation, = answer["citations"]
    block = fixture.world["data_block"]
    assert answer["status"] == "answered"
    assert excerpt["document_id"] == citation["document_id"]
    revision = fixture.world["rev_a"].revision_id
    assert excerpt["revision_id"] == citation["document_revision"] == revision
    assert excerpt["excerpt"] == block.text
    span, = citation["source_spans"]
    assert excerpt["source_span"] == {**span, "anchor": block.anchor}
    assert denied["code"] == unknown["code"] == "source-unavailable"
    (_, answer_id, answer_end), (_, excerpt_id, _), *_ = state.connections
    assert (answer["request_id"], excerpt["request_id"]) == (answer_id, excerpt_id)
    (sequence, evidence_end), = evidence_calls
    assert sequence == ((block.text,),) and evidence_end is answer_end
    (payload, dispatch_end, observed_at), = gateway_calls
    request, = fixture.gateway_server.requests
    assert (request.path, request.body) == (RESPONSES_PATH, payload)
    assert observed_at < dispatch_end <= answer_end
    rendered = support._rendered_evidence(fixture.gateway_server)
    assert rendered == f'Evidence:\n[E1] version "1" {block.text}'

    assert _run(context) == 2
    _fixed_output(capsys, "refused")
    read_plan.assert_called_once()
    release.assert_called_once()


@pytest.mark.parametrize("case", ["pending", "interrupted"])
def test_supervised_plan_leaves_same_owner_for_quiescent_release(
    journey, monkeypatch, capsys, case,  # noqa: F811
):
    context = _context(journey, _dormant, _dormant)
    owner = context.owner
    serve = plan_run.lifetime.run_serving_operator_supply
    release = plan_run.supply_release.release_serving_operator_supply
    attempts = []

    def observe_serving(supply):
        assert supply is owner.pending_supply
        journey.cleanup.callback(supply.startup_rerank.client.close)
        journey.launch = SimpleNamespace(
            prepared=supply.prepared, gateway=supply.startup_gateway, rerank=supply.startup_rerank,
            holders=_holders(supply), world=journey.world, fx=journey.fx, cleanup=journey.cleanup,
        )
        journey.state = checked._observe_launch(
            journey.launch, monkeypatch, [_scoped_search()], case,
        )
        journey.state.hold_pending = True
        return serve(supply)

    def observe_release(supply):
        assert supply is owner.pending_supply
        state = journey.state
        primary = state.fault if case == "interrupted" else None
        checked._assert_cleanup(state, journey.launch, primary)
        pair = state.pairs[1]
        assert supply.search_store_custody.pair is pair
        attempts.append((supply, pair))
        return release(supply)

    monkeypatch.setattr(plan_run.lifetime, "run_serving_operator_supply", observe_serving)
    monkeypatch.setattr(plan_run.lifetime, "release_serving_operator_supply", observe_release)
    monkeypatch.setattr(plan_run.supply_release, "release_serving_operator_supply", observe_release)

    if case == "interrupted":
        with pytest.raises(KeyboardInterrupt) as caught:
            _run(context)
        assert caught.value is journey.state.fault
        assert capsys.readouterr() == ("", "")
    else:
        assert _run(context) == 3
        _fixed_output(capsys, "cleanup_unconfirmed")
        assert journey.state.entry_result.kind == checked.launch.process.KIND_STOPPED
    supply = owner.pending_supply
    startup, pair = journey.state.pairs
    assert startup.end is context.startup_end
    assert attempts == [(supply, pair)]
    assert pair.original._closed and not pair.derived._closed

    monkeypatch.setattr(plan_run.plan_supply, "prepare_approved_serving_supply", _dormant)
    assert _run(context) == 2
    _fixed_output(capsys, "refused")
    assert owner.reconcile() is False and owner.pending_supply is supply
    assert attempts == [(supply, pair)] * 2
    journey.state.hold_pending = False
    assert owner.reconcile() is True and owner.pending_supply is None
    assert owner.reconcile() is True and attempts == [(supply, pair)] * 3
    for store_pair in (startup, pair):
        checked._assert_pair_closed(store_pair)
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in journey.launch.holders.values())
