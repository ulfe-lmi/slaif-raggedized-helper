"""Checked loopback answer authority after rendered counting on each attempt."""

from dataclasses import replace
from hashlib import sha256
import json
import logging
import re
import time

import httpx
import pytest

from slaif_raggedized_helper import (
    private_evidence_release as release,
    private_online_serving_turn as turn,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport, TransportConnectError
from slaif_raggedized_helper.private_online_serving_gateway_budget import GatewayTextCounterWithEnd
from slaif_raggedized_helper.schema import CompletionOutcome

import test_private_online_serving_plan_answer as plan
from test_private_online_serving_plan_answer import (  # noqa: F401
    answer_plan,
    declaration,
    retained_proof_world,
    short_titled_product,
    support_world,
)
import test_private_online_serving_plan_withdrawal as withdrawal
import test_private_online_serving_turn as turn_fixture
from test_rerank_normal_composition import OWNER


@pytest.fixture
def retry_plan(request, monkeypatch):
    write_files = plan.checked.operator_fixture._write_files

    def configure(root, declaration_data, application):
        # The shorter selected Gateway allowance clips the synthetic operation end.
        application["generator"].update(max_retries=1, deadline_seconds=8.0)
        return write_files(root, declaration_data, application)

    with monkeypatch.context() as configuration:
        configuration.setattr(plan.checked.operator_fixture, "_write_files", configure)
        return request.getfixturevalue("answer_plan")


@pytest.mark.parametrize(("cut", "by_reader"), [
    pytest.param("first-count", False, id="first-count"),
    pytest.param("retry-count", False, id="retry-count"),
    pytest.param("stable-retry", False, id="stable-retry"),
    pytest.param("first-count", True, id="reader-first-count"),
    pytest.param("retry-count", True, id="reader-retry-count"),
])
def test_checked_plan_rechecks_dispatch_authority(retry_plan, monkeypatch, caplog, cut, by_reader):
    fixture = retry_plan
    checked, support = plan.checked, plan.support
    stable = cut == "stable-retry"
    publish_on_count = {"first-count": 1, "retry-count": 2}.get(cut)
    withdrawn = (
        withdrawal._installed_withdrawal(fixture, reader_only=by_reader)
        if publish_on_count else None
    )
    gateway = fixture.gateway_server
    responses_path = plan.answer_fixture.RESPONSES_PATH
    original_count = fixture.gateway_count.count_bytes
    count_ends, transport_attempts, pre_send_failures = [], [], []
    guard_checks, current_reads, wire = [], [], []
    active_reads = None

    def count_bytes(body, end):
        assert time.monotonic() < end and not gateway.requests
        units = original_count(body)
        count_ends.append(end)
        models.events.append("counted")
        if len(count_ends) == publish_on_count:
            plan.answer_fixture._publish_selection(fixture.policy_root, 2, withdrawn)
            models.events.append("withdrawal")
        return units

    fixture.gateway_count = replace(
        fixture.gateway_count, count_bytes=GatewayTextCounterWithEnd(count_bytes),
    )
    startup_end = time.monotonic() + 28.0
    supply = plan._prepare(fixture, monkeypatch, startup_end)
    fixture.prepared = supply.prepared
    fixture.bundle = supply.prepared.resources
    fixture.slots = fixture.bundle.slots
    fixture.holders = {name: getattr(supply, name) for name in (
        "search_store_custody", "answer_store_custody", "span_store_custody",
    )}
    fixture.deps = {"span_store_custody": supply.span_store_custody}

    inventory = fixture.prepared.inventory
    prototypes = support._annotation_inventory({"owners": inventory.owners})
    journal_before = support._durable_annotation_files(prototypes)
    assert len(journal_before) == 3
    rerank_transport = fixture.retained["transport"]
    prior_results = set(rerank_transport.results(OWNER))
    support._prefer_fixture_document(fixture.retained["collaborator"], rerank_transport,
                                     "Data Titre")
    guarded = support._guarded_observations(monkeypatch, fixture)
    client_id = b"a" * 32
    question = support._question().replace(
        b"\r\n\r\n", b"\r\nX-Request-Id: " + client_id + b"\r\n\r\n", 1,
    )
    state = checked._observe_checked_answer_launch(fixture, monkeypatch, single_request=question)
    teardown = withdrawal._observe_teardown(fixture, supply, state, monkeypatch)
    reader = fixture.bundle.reader
    real_read = reader.read_selection
    real_build_guard = release.build_release_guard
    real_post = GatewayTransport.post_json
    real_send = httpx.AsyncClient.send

    def read_selection(*, deadline_ms):
        selected = real_read(deadline_ms=deadline_ms)
        current_reads.append(selected)
        if active_reads is not None:
            active_reads.append(selected)
        return selected

    def build_guard(**kwargs):
        real_guard = real_build_guard(**kwargs)

        def guard(stage, pack, **dispatch_options):
            nonlocal active_reads
            admission, pin, _ = guarded.queries[0]
            assert pin.state == "ACTIVE" and fixture.slots._answer_active == 1
            assert kwargs["operation_end"] is admission.end is state.connections[0][2]
            assert pack is kwargs["pack"]
            active_reads = []
            try:
                allowed = real_guard(stage, pack, **dispatch_options)
                guard_checks.append((stage, pack, dispatch_options, allowed, active_reads))
            finally:
                active_reads = None
            if stage != "before_dispatch":
                models.events.append(stage)
            return allowed

        return guard

    async def send(client, request, **kwargs):
        assert request.method == "POST" and str(request.url) == gateway.url + responses_path
        assert request.content == transport_attempts[-1][1]
        if len(transport_attempts) == 1:
            # The fault-injection test raises before the real send.
            raise httpx.ConnectError("synthetic pre-send failure")
        return await real_send(client, request, **kwargs)

    def post(transport, path, body, *, deadline):
        transport_attempts.append((path, body, deadline))
        try:
            return real_post(transport, path, body, deadline=deadline)
        except TransportConnectError as failure:
            assert failure.retryable and not failure.dispatched and not gateway.requests
            pre_send_failures.append(len(transport_attempts))
            models.events.append("pre-send-failure")
            raise

    def response(peer, _expected_status):
        data = turn_fixture._read_all(peer)
        wire.append(data)
        return json.loads(data.split(b"\r\n\r\n", 1)[1])

    monkeypatch.setattr(reader, "read_selection", read_selection)
    monkeypatch.setattr(release, "build_release_guard", build_guard)
    monkeypatch.setattr(GatewayTransport, "post_json", post)
    monkeypatch.setattr(httpx.AsyncClient, "send", send)
    monkeypatch.setattr(checked.source_fixture, "_response", response)
    monkeypatch.setattr(plan.plan_supply, "prepare_approved_serving_supply", checked._unexpected)
    models = withdrawal._observe_models(fixture, supply, state, monkeypatch)
    caplog.set_level(logging.WARNING, logger=turn.__name__)

    assert plan.lifetime.run_and_release_serving_supply(supply) is (
        plan.lifetime.ServingSupplyLifetimeOutcome.CLEAN_STOP
    )
    (accepted, request_id, end), = state.connections
    assert re.fullmatch(r"[0-9a-f]{32}", request_id) and request_id.encode() != client_id
    handoff, = state.answers
    (admission, pin, query), = guarded.queries
    record = admission.operation.admission
    assert admission is handoff.route_admission and admission.request_id == request_id
    assert record._reader is reader and record._end is admission.end is handoff.end is end
    assert record.selection.generation == 1 and record._invalid is (not stable)
    assert state.deliveries == [end] and state.deliveries[0] is end

    (generator, model_request, dispatch_end, result), = models.calls
    assert generator._config.max_retries == 1 and generator._config.route.base_url == gateway.url
    assert generator._config.deadline_seconds == 8.0 < model_request.deadline_seconds
    assert dispatch_end < end
    expected_counts = 1 if cut == "first-count" else 2
    expected_transports = {"first-count": 0, "retry-count": 1, "stable-retry": 2}[cut]
    assert result.request_id == model_request.request_id == request_id
    assert result.attempts == expected_counts
    assert len(transport_attempts) == expected_transports
    assert pre_send_failures == ([] if cut == "first-count" else [1])
    payload = checked.gateway_fixture.expected_payload(model_request, generator._config)
    units = checked.gateway_fixture.count_units(payload)
    assert units + supply.output_reserve <= fixture.gateway_count.context_capacity
    assert fixture.rendered == [(payload, units)] * expected_counts
    assert len(count_ends) == len(models.observations) == expected_counts
    for remembered_end, (counted_request, body, counted_end) in zip(
        count_ends, models.observations, strict=True,
    ):
        assert counted_request is model_request and body == payload
        assert remembered_end is counted_end is count_ends[0]
        assert counted_end == dispatch_end
    for path, body, attempt_end in transport_attempts:
        assert (path, body) == (responses_path, payload) and attempt_end is count_ends[0]

    pack = guard_checks[0][1]
    excerpt, = pack.excerpts
    revision, block = fixture.world["rev_a"], fixture.world["data_block"]
    assert excerpt.excerpt_bytes == block.text.encode()
    assert fixture.evidence_counts == [(((block.text,),), len(block.text))]
    assert [stage for stage, *_ in guard_checks] == (
        ["before_exposure"] + ["before_dispatch"] * expected_counts
        + (["after_completion"] if stable else [])
    )
    for stage, guarded_pack, options, allowed, reads in guard_checks:
        assert guarded_pack is pack
        if stage == "before_dispatch":
            assert options["dispatch_end"] is count_ends[0]
        else:
            assert options == {}
        if allowed:
            assert reads == [record.selection, record.selection]
        else:
            changed, = reads
            assert stage == "before_dispatch" and not stable and changed is current_reads[-1]
            assert changed.generation == 2 and changed.wire_sha256 == sha256(withdrawn).hexdigest()
            assert changed.selection_bytes == turn_fixture._render_selection(
                2, len(withdrawn), sha256(withdrawn).hexdigest(),
            )
            assert changed.selection_bytes != record.selection.selection_bytes
    assert [allowed for _, _, _, allowed, _ in guard_checks] == {
        "first-count": [True, False],
        "retry-count": [True, True, False],
        "stable-retry": [True, True, True, True],
    }[cut]
    assert models.events == [
        "encode", "rerank", "before_exposure", "guarded-generate", "render-observation", "counted",
        *{
            "first-count": ["withdrawal", "dispatch-check"],
            "retry-count": [
                "dispatch-check", "post", "pre-send-failure", "render-observation", "counted",
                "withdrawal", "dispatch-check",
            ],
            "stable-retry": [
                "dispatch-check", "post", "pre-send-failure", "render-observation", "counted",
                "dispatch-check", "post", "after_completion",
            ],
        }[cut],
    ]

    registry = state.registry
    selector, = pack._registry._pack.selectors
    span_id = support.citation_registry.span_id(selector)
    address = support.addresses.read_source_address(registry, revision.revision_id, span_id)
    if stable:
        assert result.outcome is CompletionOutcome.TERMINAL
        posted, = gateway.requests
        assert (posted.path, posted.body) == (responses_path, payload)
        assert posted.received_at < dispatch_end
        assert all(selected == record.selection for selected in current_reads)
        assert models.posts == [(responses_path, payload, dispatch_end, 200)]
        assert support._rendered_evidence(gateway) == f'Evidence:\n[E1] version "1" {block.text}'
        response_doc, = state.responses
        citation, = response_doc["citations"]
        assert (response_doc["status"], response_doc["answer"], response_doc["request_id"]) == (
            "answered", "synthetic answer", request_id,
        )
        assert (citation["id"], citation["document_id"], citation["document_revision"]) == (
            "E1", "a", revision.revision_id,
        )
        assert citation["source_spans"] == [
            {"block_id": block.block_id, "start": 0, "end": len(block.text)},
        ]
        (registered_pack, registration, registered_id), = guarded.registrations
        assert registered_pack is pack and registered_id == request_id
        binding, = registration.bindings
        assert address is binding
        assert citation["source_path"] == support.citation_registry.source_path(selector)
        assert registry.remaining == 0
        assert guarded.events == ["verified", "pin-closed", "registered", "slot-released"]
        assert wire[0].startswith(b"HTTP/1.1 200 OK\r\n")
    else:
        assert result.outcome is CompletionOutcome.FAILED
        assert result.error == "dispatch check refused"
        assert all(selected == record.selection for selected in current_reads[:-1])
        assert not (models.posts or gateway.requests or guarded.registrations or registry._entries)
        assert type(address) is support.addresses.SourceAddressMiss
        assert registry.remaining == registry.capacity
        refusal = turn_fixture._refusal_document(
            500, "route-internal", "internal route failure", request_id,
        )
        assert wire == [turn_fixture._head_bytes(500, "application/json", len(refusal)) + refusal]
        assert guarded.events == ["verified", "pin-closed", "slot-released"]
    assert not [entry for entry in caplog.records
                if entry.name == turn.__name__
                and entry.getMessage().startswith("guarded generation completion unknown")]

    assert pin.state == "CLOSED" and not record._latch_guard.locked()
    assert query.stage.hits[0].hit.chunk_id == fixture.world["chunk_a"].chunk_id
    assert state.reads == [(revision.revision_id, end)] and state.reads[0][1] is end
    assert set(rerank_transport.results(OWNER)) - prior_results == {request_id}
    assert rerank_transport.live_operations() == ()
    assert support._durable_annotation_files(prototypes) == journal_before
    assert all(path.read_bytes() == data for path, data in fixture.checked_files.items())
    assert len(state.stops) == len(state.peers) == 1
    assert teardown.peers == [accepted] and accepted.fileno() == -1
    assert teardown.run == ["run", "stopped", "release"]
    startup = fixture.bundle.startup_resources.resources
    startup_pair, answer_pair = state.pairs
    assert startup_pair is startup.pair and startup_pair.end is startup.resident.end is startup_end
    assert answer_pair.end is end
    assert teardown.stores == [
        (startup_pair, "derived", 0), (startup_pair, "original", 0),
        (answer_pair, "derived", 1), (answer_pair, "original", 1),
    ]
    for pair in state.pairs:
        checked._assert_pair_closed(pair)
    assert startup.resident.encoder._state == "closed"
    assert fixture.slots._active == fixture.slots._answer_active == 0 and not fixture.slots._live
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in fixture.holders.values())
