"""Two checked-plan withdrawal cuts using disposable inputs and owned loopback.

The tests cover the first before-exposure selection read and the locked
registration recheck. They exercise the real checked serving lifetime with a
synthetic encoder, private rerank fixture and Gateway peer. The late case
includes one completed synthetic post. The observations are discrete and
provide no evidence about continuous monitoring, recall of prior exposure,
internal retries, live models, or deployment.
"""

from hashlib import sha256
import json
import re
import signal
import socket
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import (
    private_evidence_generation as evidence,
    private_evidence_release as release,
    private_online_operation_admission as operation,
    private_online_source_address as addresses,
    private_policy_payload as policy_payload,
)
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.query_embedding import ResidentQueryEncoder
from slaif_raggedized_helper.rerank_local_transport import RerankLocalClient
from slaif_raggedized_helper.rerank_wire import RerankWireExecuted
from slaif_raggedized_helper.schema import CompletionOutcome

import test_private_online_serving_plan_answer as plan
from test_private_online_serving_plan_answer import (  # noqa: F401
    answer_plan,
    declaration,
    retained_proof_world,
    short_titled_product,
    support_world,
)
import test_private_online_serving_turn as turn_fixture
from test_rerank_normal_composition import OWNER

checked = plan.checked
answer = plan.answer_fixture
support = plan.support
lifetime = plan.lifetime


def _installed_withdrawal(fixture, *, reader_only=False):
    source = checked.source_fixture.journey
    principals = [
        answer.ANSWER_PRINCIPAL,
        ("journey-denied", sha256(source.DENIED_SUPPLIED).digest(),
         source.SOURCE_OPERATIONS, ("ctx",), ("2",), ("internal",)),
        (source.SOURCE_PRINCIPAL, sha256(source.SOURCE_SUPPLIED).digest(),
         source.SOURCE_OPERATIONS, ("ctx",), ("1",), ("internal",)),
    ]
    entries = fixture.selected.data.membership.entries
    revision = fixture.world["rev_a"]
    member, = [entry for entry in entries if entry.revision_id == revision.revision_id]
    target = (revision.revision_id, member.source_scope_sha256)
    original_docs = answer._policy_documents(entries)
    assert answer.encode_policy(principals, original_docs) == fixture.policy_payload
    if reader_only:
        identity, verifier, operations, corpora, versions, labels = answer.ANSWER_PRINCIPAL
        assert versions == ("1",)
        assert target in dict(original_docs)["a"]
        reader = (identity, verifier, operations, corpora, ("2",), labels)
        payload = answer.encode_policy([reader, *principals[1:]], original_docs)
        assert [(a, b) for a, b in zip(fixture.policy_payload, payload, strict=True)
                if a != b] == [(ord("1"), ord("2"))]
    else:
        withdrawn_docs = answer._policy_documents(entries, withdraw=("a", target))
        assert {("a", target)} == {
            (doc, pair) for doc, pairs in original_docs for pair in pairs
        } - {(doc, pair) for doc, pairs in withdrawn_docs for pair in pairs}
        payload = answer.encode_policy(principals, withdrawn_docs)
    receipt = policy_payload.install_policy_payload(
        payload, directory=str(fixture.policy_root), deadline_ms=30_000,
    )
    assert receipt.outcome is policy_payload.PayloadInstallOutcome.INSTALLED
    return payload


def _observe_models(fixture, supply, state, monkeypatch):
    models = SimpleNamespace(
        events=[], encodes=[], reranks=[], calls=[], observations=[], checks=[], posts=[],
    )
    real_encode = ResidentQueryEncoder._encode_expected_identity_admitted
    real_rerank = RerankLocalClient.rerank
    real_generate = GatewayGenerator.generate_guarded
    real_generate_ordinary = GatewayGenerator.generate
    real_observe = GatewayGenerator._admit_rendered_budget
    real_build_guard = release.build_release_guard
    real_post = GatewayTransport.post_json

    def encode(encoder, text, expected, admission):
        resident = fixture.bundle.startup_resources.resources.resident
        assert encoder is resident.encoder
        models.events.append("encode")
        models.encodes.append(text)
        return real_encode(encoder, text, expected, admission)

    def rerank(client, request, operation_end=None):
        _, request_id, end = state.connections[-1]
        assert client is supply.startup_rerank.client
        assert request.request_id == request_id and operation_end is end
        models.events.append("rerank")
        result = real_rerank(client, request, operation_end)
        assert type(result) is RerankWireExecuted and result.request_id == request_id
        assert result.scores.keys() == set(request.pair_ids)
        models.reranks.append(result)
        return result

    def generate(generator, request, *, operation_end, dispatch_check):
        assert callable(dispatch_check)
        models.events.append("guarded-generate")
        _, request_id, end = state.connections[-1]
        assert request.request_id == request_id and operation_end is end
        assert request.deadline_seconds == supply.deadline_seconds
        assert request.max_output_tokens == supply.output_reserve
        clock = generator._clock
        samples = []

        def observe_clock():
            value = clock()
            samples.append(value)
            return value

        with monkeypatch.context() as observe:
            observe.setattr(generator, "_clock", observe_clock)
            result = real_generate(
                generator, request, operation_end=operation_end, dispatch_check=dispatch_check,
            )
        dispatch_end = min(end, samples[0] + min(
            request.deadline_seconds, generator._config.deadline_seconds,
        ))
        models.calls.append((generator, request, dispatch_end, result))
        return result

    def build_guard(**kwargs):
        guard = real_build_guard(**kwargs)

        def observe_guard(stage, pack, **dispatch_options):
            admitted = guard(stage, pack, **dispatch_options)
            if stage == "before_dispatch":
                models.checks.append((dispatch_options["dispatch_end"], admitted))
                models.events.append("dispatch-check")
            return admitted

        return observe_guard

    def generate_ordinary(generator, *args, **kwargs):
        models.events.append("ordinary-generate")
        return real_generate_ordinary(generator, *args, **kwargs)

    def observe(generator, request, payload, deadline):
        models.events.append("render-observation")
        models.observations.append((request, payload, deadline))
        return real_observe(generator, request, payload, deadline)

    def post(transport, path, body, *, deadline):
        models.events.append("post")
        result = real_post(transport, path, body, deadline=deadline)
        models.posts.append((path, body, deadline, result[0]))
        return result

    def unexpected_plain_encode(_encoder, _text):
        pytest.fail("admitted query reached the plain encoder")

    monkeypatch.setattr(ResidentQueryEncoder, "encode_query", unexpected_plain_encode)
    monkeypatch.setattr(ResidentQueryEncoder, "_encode_expected_identity_admitted", encode)
    monkeypatch.setattr(RerankLocalClient, "rerank", rerank)
    monkeypatch.setattr(GatewayGenerator, "generate_guarded", generate)
    monkeypatch.setattr(GatewayGenerator, "generate", generate_ordinary)
    monkeypatch.setattr(GatewayGenerator, "_admit_rendered_budget", observe)
    monkeypatch.setattr(release, "build_release_guard", build_guard)
    monkeypatch.setattr(GatewayTransport, "post_json", post)
    return models


def _observe_teardown(fixture, supply, state, monkeypatch):
    startup = fixture.bundle.startup_resources.resources
    stores = checked.stores
    teardown = SimpleNamespace(run=[], peers=[], stores=[])
    real_run = lifetime.run_serving_operator_supply
    real_release = lifetime.release_serving_operator_supply
    real_close = socket.socket.close
    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)

    def run(original):
        assert original is supply
        teardown.run.append("run")
        result = real_run(original)
        assert (result.kind, result.reason) == (checked.launch.process.KIND_STOPPED, None)
        teardown.run.append("stopped")
        return result

    def release(original):
        assert original is supply and teardown.run == ["run", "stopped"]
        listener, = state.listeners
        assert state.listener_closes == [(listener, None)] and listener.fileno() == -1
        assert tuple(signal.getsignal(n) for n in checked._SIGNALS) == dispositions
        assert all(stream.fileno() == -1 for stream, _, _ in state.connections)
        assert fixture.slots._active == fixture.slots._answer_active == 0
        teardown.run.append("release")
        return real_release(original)

    def close_peer(stream):
        if any(stream is accepted for accepted, _, _ in state.connections):
            teardown.peers.append(stream)
        return real_close(stream)

    def observe_close(name, real_close_store):
        def close(store):
            for pair in state.pairs:
                if store is getattr(pair, name):
                    assert pair.end is (startup.pair.end if pair is startup.pair
                                        else state.connections[-1][2])
                    teardown.stores.append((pair, name, fixture.slots._answer_active))
                    break
            return real_close_store(store)
        return close

    monkeypatch.setattr(lifetime, "run_serving_operator_supply", run)
    monkeypatch.setattr(lifetime, "release_serving_operator_supply", release)
    monkeypatch.setattr(socket.socket, "close", close_peer)
    monkeypatch.setattr(stores._DerivedStore, "close",
                        observe_close("derived", stores._DerivedStore.close))
    monkeypatch.setattr(stores._OriginalStore, "close",
                        observe_close("original", stores._OriginalStore.close))
    return teardown


@pytest.mark.parametrize("cut", ("before-exposure", "registry-recheck"))
def test_checked_plan_withholds_answer_after_policy_withdrawal(
    answer_plan, monkeypatch, cut,  # noqa: F811
):
    fixture = answer_plan
    early = cut == "before-exposure"
    withdrawal = _installed_withdrawal(fixture)
    startup_end = time.monotonic() + 28.0
    supply = plan._prepare(fixture, monkeypatch, startup_end)
    fixture.prepared = supply.prepared
    fixture.bundle = supply.prepared.resources
    fixture.slots = fixture.bundle.slots
    fixture.holders = {name: getattr(supply, name) for name in (
        "search_store_custody", "answer_store_custody", "span_store_custody",
    )}
    fixture.deps = {"span_store_custody": supply.span_store_custody}
    startup = fixture.bundle.startup_resources.resources
    inventory = fixture.prepared.inventory
    prototypes = support._annotation_inventory({"owners": inventory.owners})
    journal_before = support._durable_annotation_files(prototypes)
    assert len(journal_before) == 3 and inventory.end is startup_end

    transport = fixture.retained["transport"]
    prior_results = set(transport.results(OWNER))
    support._prefer_fixture_document(fixture.retained["collaborator"], transport, "Data Titre")
    guarded = support._guarded_observations(monkeypatch, fixture)
    client_id = b"a" * 32
    request = support._question().replace(
        b"\r\n\r\n", b"\r\nX-Request-Id: " + client_id + b"\r\n\r\n", 1,
    )
    state = checked._observe_checked_answer_launch(fixture, monkeypatch, single_request=request)
    models = _observe_models(fixture, supply, state, monkeypatch)
    teardown = _observe_teardown(fixture, supply, state, monkeypatch)

    reader = fixture.bundle.reader
    real_read = reader.read_selection
    real_build = operation._build_admission
    real_recheck = answer.ppr.PolicyRequestAdmission.recheck
    real_guard = evidence._guard_call
    wire_codec = checked.connection.psoa.par.paw
    real_stage = wire_codec.stage_answer_response_wire
    real_execute = checked.connection.psoa._execute_online_serving_answer_store_pair
    records, reads, changes, refused = [], [], [], []
    stages, staged, registries, wire = [], [], [], []
    guard_stage = None
    gateway = fixture.gateway_server
    block = fixture.world["data_block"]
    question = answer._answer_doc()["question"]

    def execute(handoff, **kwargs):
        binding = kwargs["policy_observation"]
        assert binding._approved is supply.prepared.policy_observation._approved
        assert binding._end is handoff.end and kwargs["count_sequence"] is fixture.count_evidence
        owner = kwargs["address_owner"]
        registries.append((owner, dict(owner._entries), owner.remaining))
        return real_execute(handoff, **kwargs)

    def build(admission_reader, captured, policy, match, end):
        record = real_build(admission_reader, captured, policy, match, end)
        assert admission_reader is reader and record._reader is reader
        assert end is state.connections[-1][2] and record._end is end
        assert captured.wire_bytes == fixture.policy_payload and record.selection.generation == 1
        assert record.selection is captured.selection and not record._invalid
        records.append(record)
        return record

    def guard(release_guard, stage, pack):
        nonlocal guard_stage
        stages.append(stage)
        previous, guard_stage = guard_stage, stage
        try:
            if stage == "before_exposure":
                excerpt, = pack.excerpts
                assert excerpt.excerpt_bytes == block.text.encode()
                assert fixture.evidence_counts == [(((block.text,),), len(block.text))]
            return real_guard(release_guard, stage, pack)
        finally:
            guard_stage = previous

    def read(*, deadline_ms):
        registry = state.registry
        at_cut = (guard_stage == "before_exposure" if early
                  else registry is not None and registry._lock.locked())
        if at_cut and not changes:
            record, = records
            admission, pin, _ = guarded.queries[0]
            assert record is admission.operation.admission and not record._invalid
            assert record._latch_guard.locked() and time.monotonic() < record._end
            assert 0 < deadline_ms <= 30_000
            assert models.encodes == [question] and len(models.reranks) == 1
            assert len(guarded.complete) == len(state.reads) == 1
            assert fixture.slots._answer_active == 1
            if early:
                assert pin.state == "ACTIVE"
                assert not (models.calls or models.observations or models.posts
                            or fixture.rendered or gateway.requests or staged)
            else:
                assert pin.state == "CLOSED" and registry._entries == registries[0][1]
                assert len(staged) == len(models.calls) == len(gateway.requests) == 1
                checked._assert_pair_closed(state.pairs[-1])
            answer._publish_selection(fixture.policy_root, 2, withdrawal)
            models.events.append("withdrawal")
            selected = real_read(deadline_ms=deadline_ms)
            changes.append(selected)
        else:
            selected = real_read(deadline_ms=deadline_ms)
        reads.append(selected)
        return selected

    def recheck(record, *, deadline_ms):
        assert record is records[0] and record._end is state.connections[-1][2]
        before = len(changes)
        result = real_recheck(record, deadline_ms=deadline_ms)
        if len(changes) != before:
            assert not result and record._invalid and time.monotonic() < record._end
            refused.append(record)
        return result

    def stage(candidate, ceiling):
        value = real_stage(candidate, ceiling)
        assert type(value) is wire_codec.AnswerWireStaged
        staged.append(json.loads(value.payload))
        return value

    def response(peer, _expected_status):
        data = turn_fixture._read_all(peer)
        wire.append(data)
        return json.loads(data.split(b"\r\n\r\n", 1)[1])

    monkeypatch.setattr(checked.connection.psoa, "_execute_online_serving_answer_store_pair",
                        execute)
    monkeypatch.setattr(operation, "_build_admission", build)
    monkeypatch.setattr(reader, "read_selection", read)
    monkeypatch.setattr(answer.ppr.PolicyRequestAdmission, "recheck", recheck)
    monkeypatch.setattr(evidence, "_guard_call", guard)
    monkeypatch.setattr(wire_codec, "stage_answer_response_wire", stage)
    monkeypatch.setattr(checked.source_fixture, "_response", response)
    monkeypatch.setattr(plan.plan_supply, "prepare_approved_serving_supply", checked._unexpected)

    assert lifetime.run_and_release_serving_supply(supply) is (
        lifetime.ServingSupplyLifetimeOutcome.CLEAN_STOP
    )
    (accepted, request_id, end), = state.connections
    assert re.fullmatch(r"[0-9a-f]{32}", request_id) and request_id.encode() != client_id
    handoff, = state.answers
    record, = records
    admission, pin, query = guarded.queries[0]
    assert len(guarded.queries) == 1 and pin.state == "CLOSED"
    assert admission is handoff.route_admission and record is admission.operation.admission
    assert admission.end is handoff.end is record._end is end and end is not startup_end
    changed, = changes
    assert refused == [record] and record._invalid
    assert reads[-1] is changed and all(read == record.selection for read in reads[:-1])
    assert changed.generation == 2 and changed.wire_sha256 == sha256(withdrawal).hexdigest()
    assert changed.selection_bytes == turn_fixture._render_selection(
        2, len(withdrawal), sha256(withdrawal).hexdigest(),
    )
    assert changed.selection_bytes != record._expected_selection_bytes
    assert record._expected_selection_bytes == record.selection.selection_bytes

    refusal = turn_fixture._refusal_document(
        500, "route-internal", "internal route failure", request_id,
    )
    assert wire == [turn_fixture._head_bytes(500, "application/json", len(refusal)) + refusal]
    assert block.text.encode() not in wire[0] and fixture.world["raw_a"] not in wire[0]
    assert len(state.deliveries) == 1 and state.deliveries[0] is end
    listener, = state.listeners
    assert state.listener_closes == [(listener, None)] and listener.fileno() == -1
    assert len(state.stops) == len(state.peers) == 1
    assert teardown.peers == [accepted] and accepted.fileno() == -1
    assert teardown.run == ["run", "stopped", "release"]

    startup_pair, pair = state.pairs
    assert startup_pair is startup.pair and startup_pair.end is startup.resident.end is startup_end
    assert pair.end is end
    assert teardown.stores == [
        (startup_pair, "derived", 0), (startup_pair, "original", 0),
        (pair, "derived", 1), (pair, "original", 1),
    ]
    for owned in state.pairs:
        checked._assert_pair_closed(owned)
    assert startup.resident.encoder._state == "closed"
    assert fixture.slots._active == fixture.slots._answer_active == 0 and not fixture.slots._live
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in fixture.holders.values())

    nomination, = state.nominations
    reference = fixture.references[1]
    hit = query.stage.hits[0].hit
    assert hit.chunk_id == fixture.world["chunk_a"].chunk_id == reference.chunk_id
    assert hit.revision_id == fixture.world["rev_a"].revision_id
    (journal, annotation_plan, job, chunk, member), = guarded.complete
    assert journal is nomination.annotation_owner.journal_root
    assert annotation_plan is nomination.annotation_owner.plan_bytes
    member_ref = fixture.selected.data.membership.references[nomination.ordinal]
    assert (job, chunk, sha256(annotation_plan).hexdigest(), member) == (
        reference.job_id, reference.chunk_id, reference.plan_sha256, member_ref.member_sha256,
    )
    assert len(state.reads) == 1 and state.reads[0][0] == hit.revision_id
    assert state.reads[0][1] is end
    assert support._annotation_inventory({"owners": inventory.owners}) == prototypes
    assert support._durable_annotation_files(prototypes) == journal_before
    assert all(path.read_bytes() == data for path, data in fixture.checked_files.items())
    assert models.encodes == [question] and len(models.reranks) == 1
    assert set(transport.results(OWNER)) - prior_results == {request_id}
    assert transport.live_operations() == ()

    (registry, entries, remaining), = registries
    assert registry is state.registry and registry._entries == entries == {}
    assert registry.remaining == remaining == registry.capacity
    if early:
        assert models.events == ["encode", "rerank", "withdrawal"]
        assert stages == ["before_exposure"]
        assert guarded.events == ["verified", "pin-closed", "slot-released"]
        assert not (models.calls or models.observations or models.checks or models.posts
                    or fixture.rendered or gateway.requests or staged or guarded.registrations)
    else:
        assert models.events == [
            "encode", "rerank", "guarded-generate", "render-observation", "dispatch-check",
            "post", "withdrawal",
        ]
        assert stages == ["before_exposure", "after_completion"]
        assert guarded.events == ["verified", "pin-closed", "registered", "slot-released"]
        candidate, = staged
        assert candidate["request_id"] == request_id and candidate["status"] == "answered"
        assert candidate["answer"] == "synthetic answer"
        assert [citation["id"] for citation in candidate["citations"]] == ["E1"]
        (pack, registration, registered_id), = guarded.registrations
        assert registered_id == request_id and type(registration) is addresses.SourceAddressRefused
        assert registration.reason == addresses.REASON_JOIN
        selector, = pack._registry._pack.selectors
        span_id = support.citation_registry.span_id(selector)
        miss = addresses.read_source_address(registry, selector.revision_id, span_id)
        assert type(miss) is addresses.SourceAddressMiss

        (generator, model_request, dispatch_end, result), = models.calls
        assert (result.request_id, result.outcome, result.attempts) == (
            request_id, CompletionOutcome.TERMINAL, 1,
        )
        expected_payload = checked.gateway_fixture.expected_payload(
            model_request, generator._config,
        )
        posted, = gateway.requests
        (rendered, units), = fixture.rendered
        assert posted.body == rendered == expected_payload
        assert models.observations == [(model_request, posted.body, dispatch_end)]
        assert models.posts == [(answer.RESPONSES_PATH, posted.body, dispatch_end, 200)]
        (checked_end, admitted), = models.checks
        assert admitted is True and checked_end is models.observations[0][2] is models.posts[0][2]
        assert posted.path == answer.RESPONSES_PATH
        assert units + supply.output_reserve <= fixture.gateway_count.context_capacity
        assert support._rendered_evidence(gateway) == f'Evidence:\n[E1] version "1" {block.text}'
