"""Cooperative counters through one checked serving plan and answer operation."""

from dataclasses import replace
import json
import signal
import time

import pytest

from slaif_raggedized_helper import private_online_serving_plan_run as plan_run
from slaif_raggedized_helper.evidence_pack_budget import EvidenceSequenceCounterWithEnd
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayGenerator,
    GatewayTransport,
)
from slaif_raggedized_helper.private_evidence_generation import EVIDENCE_INSTRUCTIONS_FOLLOWUP
from slaif_raggedized_helper.private_online_serving_gateway_budget import GatewayTextCounterWithEnd

import test_private_online_serving_launch as checked
from test_private_online_serving_launch import (  # noqa: F401
    declaration,
    retained_proof_world,
    support_world,
)
from test_private_online_serving_plan_answer import OWNER, answer_plan  # noqa: F401
from test_private_online_serving_plan_run import _holders
from test_private_online_serving_response import _exact_head


@pytest.mark.parametrize(
    ("case", "http_status"),
    [("admitted", 200), ("evidence-fault", 500), ("render-fault", 502)],
    ids=["admitted", "evidence-fault", "render-fault"],
)
def test_checked_plan_with_cooperative_counters(
    answer_plan, monkeypatch, case, http_status,  # noqa: F811
):
    fixture = answer_plan
    owner = plan_run.ServingPlanRunOwner()
    startup_end = time.monotonic() + 28.0
    support = checked.checked_fixture
    rerank_transport = fixture.retained["transport"]
    prior_results = set(rerank_transport.results(OWNER))
    support._prefer_fixture_document(
        fixture.retained["collaborator"], rerank_transport, "Data Titre",
    )
    signals = (signal.SIGINT, signal.SIGTERM)
    dispositions = tuple(signal.getsignal(number) for number in signals)
    original_text = fixture.world["data_block"].text
    marker = "synthetic non-authoritative counter marker"
    stages, evidence_calls, render_calls, posts = [], [], [], []
    generation_starts, generation_results, releases, response_heads = [], [], [], []

    def count_evidence(sequence, end):
        stages.append("evidence")
        evidence_calls.append((sequence, end))
        if case == "evidence-fault":
            raise OSError(marker)
        return checked.answer_fixture._character_count(sequence)

    def count_rendered(payload, end):
        stages.append("render")
        render_calls.append((payload, end))
        if case == "render-fault":
            raise OSError(marker)
        return checked.gateway_fixture.count_units(payload)

    evidence_counter = EvidenceSequenceCounterWithEnd(count_evidence)
    gateway_count = replace(
        fixture.gateway_count, count_bytes=GatewayTextCounterWithEnd(count_rendered),
    )
    real_generate = GatewayGenerator.generate_guarded
    real_post = GatewayTransport.post_json
    real_run = plan_run.lifetime.run_serving_operator_supply
    real_release = plan_run.lifetime.release_serving_operator_supply

    def observe_generation(generator, request, *, operation_end, **options):
        clock = generator._clock
        samples = []

        def observed_clock():
            now = clock()
            samples.append(now)
            return now

        with monkeypatch.context() as observation:
            observation.setattr(generator, "_clock", observed_clock)
            result = real_generate(generator, request, operation_end=operation_end, **options)
        generation_starts.append(
            (operation_end, samples[0], request.deadline_seconds, generator._config),
        )
        generation_results.append(result)
        return result

    def observe_post(transport, path, body, *, deadline):
        stages.append("post")
        posts.append((path, body, deadline))
        return real_post(transport, path, body, deadline=deadline)

    def observe_run(supply):
        assert supply is owner.pending_supply and supply.count_sequence is evidence_counter
        assert stages == [] and fixture.gateway_server.requests == []
        fixture.prepared = supply.prepared
        fixture.bundle = supply.prepared.resources
        fixture.slots = fixture.bundle.slots
        fixture.holders = _holders(supply)
        fixture.deps = {"span_store_custody": supply.span_store_custody}
        fixture.guarded = support._guarded_observations(monkeypatch, fixture)
        fixture.state = checked._observe_checked_answer_launch(
            fixture, monkeypatch, single_request=support._question(),
        )
        bootstrap = checked.launch.process.pol.bootstrap_private_listener

        def observe_listener(*args):
            assert stages == [] and fixture.gateway_server.requests == []
            stages.append("startup-complete")
            return bootstrap(*args)

        def read_single_reply(peer, _fixture_status):
            # The shared harness expects a 200. Check the actual HTTP head
            # outside the owner so a test assertion keeps its full context.
            head, body = checked.entry_fixture._read_all(peer).split(b"\r\n\r\n", 1)
            response_heads.append((head + b"\r\n\r\n", len(body)))
            return json.loads(body)

        monkeypatch.setattr(
            checked.launch.process.pol, "bootstrap_private_listener", observe_listener,
        )
        monkeypatch.setattr(checked.source_fixture, "_response", read_single_reply)
        return real_run(supply)

    def observe_release(supply):
        assert supply is owner.pending_supply
        released = real_release(supply)
        releases.append((supply, released))
        return released

    monkeypatch.setattr(GatewayGenerator, "generate_guarded", observe_generation)
    monkeypatch.setattr(GatewayTransport, "post_json", observe_post)
    monkeypatch.setattr(plan_run.lifetime, "run_serving_operator_supply", observe_run)
    monkeypatch.setattr(plan_run.lifetime, "release_serving_operator_supply", observe_release)

    result = owner.run(
        fixture.path, fixture.pin, startup_end=startup_end, gateway_count=gateway_count,
        count_sequence=evidence_counter,
    )
    assert result is plan_run.ServingSupplyLifetimeOutcome.CLEAN_STOP
    (supply, released), = releases
    assert released is True and owner.pending_supply is None and owner.reconcile() is True
    assert tuple(signal.getsignal(number) for number in signals) == dispositions

    state = fixture.state
    (stream, request_id, operation_end), = state.connections
    assert operation_end is not startup_end and state.deliveries[0] is operation_end
    assert state.pairs[1].end is operation_end
    assert stream.fileno() == -1
    listener, = state.listeners
    assert listener.fileno() == -1 and state.listener_closes == [(listener, None)]
    assert len(state.stops) == 1
    for pair in state.pairs:
        checked._assert_pair_closed(pair)
    (_, pin, _), = fixture.guarded.queries
    assert pin.state == "CLOSED"
    assert fixture.bundle.startup_resources.resources.resident.encoder._state == "closed"
    assert fixture.slots._active == fixture.slots._answer_active == 0
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in _holders(supply).values())
    assert set(rerank_transport.results(OWNER)) - prior_results == {request_id}
    assert rerank_transport.live_operations() == ()
    assert all(path.read_bytes() == initial for path, initial in fixture.checked_files.items())
    assert fixture.evidence_counts == fixture.rendered == []

    (evidence_sequence, evidence_end), = evidence_calls
    assert evidence_sequence == ((original_text,),)
    assert evidence_end is operation_end
    (head, length), = response_heads
    assert head == _exact_head(http_status, "application/json", length)
    reply, = state.responses
    assert reply["request_id"] == request_id

    if case == "evidence-fault":
        assert stages == ["startup-complete", "evidence"]
        assert generation_starts == generation_results == render_calls == []
        assert reply == {
            "request_id": request_id, "code": "route-internal", "message": "internal route failure",
        }
    else:
        (generation_end, started_at, request_duration, config), = generation_starts
        assert generation_end is operation_end
        plan_duration = fixture.row["deadline_ms"] / 1000
        assert plan_duration < config.deadline_seconds
        (payload, dispatch_end), = render_calls
        assert request_duration == plan_duration
        expected_end = min(
            operation_end, started_at + min(request_duration, config.deadline_seconds),
        )
        assert started_at < dispatch_end == expected_end
        question = checked.answer_fixture._answer_doc()
        history = [f"[history:{role}] {line}" for role, line in question["history"]]
        texts = [
            question["question"], *history, '[response_language] "sl"',
            f'Evidence:\n[E1] version "1" {original_text}',
        ]
        expected = {
            "model": config.route.model,
            "input": [{"type": "message", "role": "user", "content": [
                {"type": "input_text", "text": line} for line in texts
            ]}],
            "max_output_tokens": fixture.row["output_reserve"],
            "store": False,
            "instructions": EVIDENCE_INSTRUCTIONS_FOLLOWUP,
        }
        assert payload == json.dumps(expected, sort_keys=True, separators=(",", ":")).encode()
        generation, = generation_results
        assert generation.attempts == 1
        if case == "render-fault":
            assert stages == ["startup-complete", "evidence", "render"]
            assert generation.error == "rendered budget refused: observer failure"
            assert reply == {
                "request_id": request_id,
                "code": "provider-failure",
                "message": "downstream service unavailable",
            }
        else:
            assert stages == ["startup-complete", "evidence", "render", "post"]
            (path, body, post_end), = posts
            assert path == RESPONSES_PATH and body is payload and post_end is dispatch_end
            request, = fixture.gateway_server.requests
            assert request.path == RESPONSES_PATH and request.body == payload
            assert reply["status"] == "answered"
            citation, = reply["citations"]
            (pack, registration, registered_id), = fixture.guarded.registrations
            excerpt, = pack.excerpts
            address, = registration.bindings
            assert excerpt.excerpt_bytes == original_text.encode()
            assert citation["id"] == "E1" and registered_id == request_id
            source_path = support.citation_registry.source_path(address.selector)
            assert citation["source_path"] == source_path
            assert state.registry.remaining == state.registry.capacity - 1
            return

    assert posts == fixture.gateway_server.requests == fixture.guarded.registrations == []
    assert state.registry.remaining == state.registry.capacity
