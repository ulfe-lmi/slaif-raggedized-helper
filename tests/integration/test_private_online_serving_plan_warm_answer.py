"""Checked plan answer and pre-listener refusal with a prepared CPU encoder."""

from contextlib import contextmanager
from dataclasses import replace
import json
from pathlib import Path
import signal
import socket
import time
from unittest.mock import Mock

from slaif_raggedized_helper import private_evaluate_encoder_input as encoder_input
from slaif_raggedized_helper import private_online_serving_operator_input as operator_input
from slaif_raggedized_helper import private_online_serving_plan_run as plan_run
from slaif_raggedized_helper.evidence_pack_budget import EvidenceSequenceCounterWithEnd
from slaif_raggedized_helper.model_clients.gateway import RESPONSES_PATH
from slaif_raggedized_helper.private_online_serving_encoder import ServingResidentEncoder
from slaif_raggedized_helper.private_online_serving_encoder_warmup import ServingEncoderWarmup
from slaif_raggedized_helper.private_online_serving_gateway_budget import GatewayTextCounterWithEnd
from slaif_raggedized_helper.private_online_serving_plan_counts import (
    EvidenceCountRole,
    GatewayCountRole,
    ServingPlanCountApproval,
    run_serving_plan_with_approved_counts,
)

import test_private_online_serving_launch as checked
from test_private_online_serving_launch import (  # noqa: F401
    declaration,
    retained_proof_world,
    support_world,
)
from test_private_online_serving_plan_answer import answer_plan  # noqa: F401
from test_private_online_serving_plan_run import _holders


def _approved_counts(fixture):
    identity = dict(
        tokenizer_artifact_sha256="b" * 64,
        preprocessing_identity="synthetic-count-preprocessing",
    )
    grouped_policy = "synthetic-grouped-excerpt-count"
    counter = fixture.gateway_count
    return dict(
        approval=ServingPlanCountApproval(
            **identity, plan_sha256=fixture.pin, route_identity=counter.route_identity,
            runtime_scope=counter.runtime_scope, grouped_excerpt_policy=grouped_policy,
            gateway_tokenizer_policy=counter.tokenizer_policy,
            template_build_id=counter.template_build_id,
            context_capacity=counter.context_capacity, payload_cap_bytes=counter.payload_cap_bytes,
        ),
        evidence=EvidenceCountRole(
            **identity, grouped_excerpt_policy=grouped_policy,
            counter=EvidenceSequenceCounterWithEnd(
                lambda sequence, end: fixture.count_evidence(sequence),
            ),
        ),
        gateway=GatewayCountRole(
            **identity,
            declaration=replace(
                counter, count_bytes=GatewayTextCounterWithEnd(
                    lambda payload, end: counter.count_bytes(payload),
                ),
            ),
        ),
    )


@contextmanager
def _prepared_encoder(encoder_declaration):
    warmup = ServingEncoderWarmup()
    try:
        warmup.warm(encoder_declaration, read_end=time.monotonic() + 26.0)
        encoder = warmup._encoder
        session = encoder.cleanup_owner
        worker, tokenizer = session._worker._child, session._tokenizer._child
        assert worker.poll() is None and tokenizer.poll() is None
        yield warmup, encoder, worker, tokenizer
    finally:
        warmup.close()


def test_checked_warm_plan_answers_with_the_prepared_children(
    answer_plan, declaration, monkeypatch,  # noqa: F811
):
    fixture = answer_plan
    support = checked.checked_fixture
    support._prefer_fixture_document(
        fixture.retained["collaborator"], fixture.retained["transport"], "Data Titre",
    )
    counts = _approved_counts(fixture)
    real_acquire = ServingResidentEncoder.acquire
    real_serve = plan_run.lifetime.run_serving_operator_supply
    plan_reader = plan_run.plan_supply.plan_file
    read_plan = Mock(wraps=plan_reader.read_approved_serving_plan)
    admission = plan_run.rerank_pair_admission
    admit_pairs = Mock(wraps=admission.admit_pairs)
    release = Mock(wraps=plan_run.lifetime.release_serving_operator_supply)
    acquisitions = []

    def observe_acquire(resident):
        assert resident.end is startup_end
        assert admit_pairs.call_count == 1
        assert admit_pairs.call_args.args[-1] == plan_run._STARTUP_PAIRS
        assert admit_pairs.call_args.kwargs["operation_end"] is startup_end
        assert real_acquire(resident) is resident
        assert resident.encoder is encoder and warmup._encoder is None
        session = encoder.cleanup_owner
        assert session._worker._child is worker and worker.poll() is None
        assert session._tokenizer._child is tokenizer and tokenizer.poll() is None
        acquisitions.append(resident)
        return resident

    def observe_serving(supply):
        assert owner.pending_supply is supply
        assert fixture.evidence_counts == fixture.rendered == fixture.gateway_server.requests == []
        fixture.prepared = supply.prepared
        fixture.bundle = supply.prepared.resources
        fixture.slots = fixture.bundle.slots
        fixture.holders = _holders(supply)
        fixture.deps = {"span_store_custody": supply.span_store_custody}
        fixture.guarded = support._guarded_observations(monkeypatch, fixture)
        fixture.state = checked._observe_checked_answer_launch(
            fixture, monkeypatch, single_request=support._question(),
        )
        return real_serve(supply)

    monkeypatch.setattr(ServingResidentEncoder, "acquire", observe_acquire)
    monkeypatch.setattr(plan_reader, "read_approved_serving_plan", read_plan)
    monkeypatch.setattr(admission, "admit_pairs", admit_pairs)
    monkeypatch.setattr(plan_run.lifetime, "run_serving_operator_supply", observe_serving)
    monkeypatch.setattr(plan_run.lifetime, "release_serving_operator_supply", release)

    with _prepared_encoder(declaration["encoder_declaration"]) as prepared:
        warmup, encoder, worker, tokenizer = prepared
        owner = plan_run.ServingPlanRunOwner(warmup=warmup)
        startup_end = time.monotonic() + 28.0
        result = run_serving_plan_with_approved_counts(
            owner, fixture.path, fixture.pin, startup_end=startup_end, **counts,
        )
        assert result is plan_run.ServingSupplyLifetimeOutcome.CLEAN_STOP
        assert acquisitions == [fixture.bundle.startup_resources.resources.resident]
        read_plan.assert_called_once_with(fixture.path, fixture.pin, startup_end)
        assert read_plan.call_args.args[2] is startup_end
        release.assert_called_once()
        assert owner.pending_supply is None and owner.reconcile() is True
        assert encoder._state == "closed"
        assert worker.poll() is not None and tokenizer.poll() is not None

    state = fixture.state
    (stream, request_id, operation_end), = state.connections
    delivered_end, = state.deliveries
    assert delivered_end is operation_end and operation_end is not startup_end
    listener, = state.listeners
    assert listener.fileno() == stream.fileno() == -1
    for pair in state.pairs:
        checked._assert_pair_closed(pair)

    block = fixture.world["data_block"]
    request, = fixture.gateway_server.requests
    (payload, _), = fixture.rendered
    assert (request.path, request.body) == (RESPONSES_PATH, payload)
    assert support._rendered_evidence(fixture.gateway_server) == (
        f'Evidence:\n[E1] version "1" {block.text}'
    )
    answer, = state.responses
    citation, = answer["citations"]
    (_, registration, registered_id), = fixture.guarded.registrations
    address, = registration.bindings
    assert answer["status"] == "answered" and answer["request_id"] == registered_id == request_id
    assert citation["id"] == "E1"
    assert citation["source_path"] == support.citation_registry.source_path(address.selector)
    assert citation["source_spans"] == [
        {"block_id": block.block_id, "start": 0, "end": len(block.text)},
    ]


def test_checked_warm_plan_refuses_changed_encoder_input_and_caller_closes(
    answer_plan, declaration, monkeypatch,  # noqa: F811
):
    fixture = answer_plan
    counts = _approved_counts(fixture)
    encoder_declaration = declaration["encoder_declaration"]
    operator_file = Path(fixture.row["declaration_path"])
    admit = Mock(wraps=operator_input.admit)
    bootstrap = Mock(side_effect=AssertionError("listener reached during warmup refusal"))
    monkeypatch.setattr(operator_input, "admit", admit)
    monkeypatch.setattr(checked.entry_fixture.pol, "bootstrap_private_listener", bootstrap)

    with _prepared_encoder(encoder_declaration) as prepared:
        warmup, encoder, worker, tokenizer = prepared
        operator_record = json.loads(operator_file.read_bytes())
        assert operator_record["encoder_declaration"] == encoder_declaration
        # The test changes the approved absolute reference to an inadmissible relative one.
        operator_record["encoder_declaration"] = Path(encoder_declaration).name
        changed = json.dumps(operator_record).encode("utf-8")
        operator_file.write_bytes(changed)
        owner = plan_run.ServingPlanRunOwner(warmup=warmup)
        startup_end = time.monotonic() + 28.0
        result = run_serving_plan_with_approved_counts(
            owner, fixture.path, fixture.pin, startup_end=startup_end, **counts,
        )
        assert result is plan_run.ServingSupplyLifetimeOutcome.REFUSED
        admit.assert_called_once_with(changed)
        bootstrap.assert_not_called()
        assert fixture.evidence_counts == fixture.rendered == fixture.gateway_server.requests == []
        assert owner.pending_supply is None and owner.reconcile() is True
        assert warmup._encoder is encoder and encoder._state == "open"
        assert worker.poll() is None and tokenizer.poll() is None

    assert warmup._encoder is None and encoder._state == "closed"
    assert worker.poll() is not None and tokenizer.poll() is not None


def test_checked_warm_plan_reports_unavailable_with_changed_manifest(
    answer_plan, declaration, monkeypatch,  # noqa: F811
):
    fixture = answer_plan
    counts = _approved_counts(fixture)
    encoder_declaration = declaration["encoder_declaration"]
    manifest = Path(json.loads(Path(encoder_declaration).read_bytes())["manifest"])
    real_bootstrap = checked.entry_fixture.pol.bootstrap_private_listener
    real_turn = checked.entry_fixture.turn.serve_private_serving_turn
    real_read = encoder_input.load_approved
    exchanges, turns, reads = [], [], []

    def bootstrap(*args):
        listener = real_bootstrap(*args)
        fixture.cleanup.callback(listener.close)
        peer = fixture.cleanup.enter_context(socket.create_connection(listener.getsockname(), 2))
        peer.sendall(checked.checked_fixture._question())
        exchanges.append((listener, peer))
        return listener

    def stop_after_answer_attempt(listener, **kwargs):
        result = real_turn(listener, **kwargs)
        turns.append(result)
        signal.raise_signal(signal.SIGTERM)
        return result

    def observe_read(reference, end):
        record = real_read(reference, end)
        reads.append((reference, end, record))
        return record

    monkeypatch.setattr(checked.entry_fixture.pol, "bootstrap_private_listener", bootstrap)
    monkeypatch.setattr(
        checked.entry_fixture.turn, "serve_private_serving_turn", stop_after_answer_attempt,
    )
    with _prepared_encoder(encoder_declaration) as prepared:
        warmup, encoder, worker, tokenizer = prepared
        original = manifest.read_bytes()
        assert warmup._record.manifest == original
        # The test changes the held byte record while preserving the manifest's JSON value.
        changed = original + b"\n"
        assert json.loads(changed) == json.loads(original)
        manifest.write_bytes(changed)
        monkeypatch.setattr(encoder_input, "load_approved", observe_read)
        owner = plan_run.ServingPlanRunOwner(warmup=warmup)
        startup_end = time.monotonic() + 28.0
        result = run_serving_plan_with_approved_counts(
            owner, fixture.path, fixture.pin, startup_end=startup_end, **counts,
        )
        assert result is plan_run.ServingSupplyLifetimeOutcome.CLEAN_STOP
        (reference, end, record), = reads
        assert reference == encoder_declaration and end is startup_end
        assert record.manifest == changed and record.declaration == warmup._record.declaration

        (listener, peer), = exchanges
        turn, = turns
        assert turn.connection.kind == checked.connection.KIND_COMPLETE
        assert listener.fileno() == -1
        response = checked.source_fixture._response(peer, 503)
        assert response["code"] == "profile-unavailable"
        assert response["message"] == "serving profile unavailable"
        assert fixture.evidence_counts == fixture.rendered == fixture.gateway_server.requests == []
        assert owner.pending_supply is None and owner.reconcile() is True
        assert warmup._encoder is encoder and encoder._state == "open"
        assert worker.poll() is None and tokenizer.poll() is None

    assert warmup._encoder is None and encoder._state == "closed"
    assert worker.poll() is not None and tokenizer.poll() is not None
