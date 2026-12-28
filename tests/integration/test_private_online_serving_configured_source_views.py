"""The configured process owns one selected source view and one address owner."""

from contextlib import ExitStack
from dataclasses import replace
from hashlib import sha256
import json
import socket
import time

import pytest
import test_private_online_answer_route as answer_fixture
import test_private_online_serving_encoder as encoder_fixture
import test_private_online_serving_entry as entry_fixture
import test_private_online_serving_published_source_journey as journey
from test_enriched_snapshot_file_builder_composition import _third_original, bfb, econtext
from test_enriched_snapshot_selection_composition import final_id_of, publish, select
from test_evidence_original_support import support_world  # noqa: F401
from test_parent_request_seam_composition import GRANTS_OK, TEMPLATE_ID
from test_private_evidence_retained_fixture import retained_proof_world  # noqa: F401
from test_private_online_serving_startup_store_lease import dual, lease_world  # noqa: F401
from test_rerank_normal_composition import OWNER, _profile_inputs

from slaif_raggedized_helper import (
    citation_registry,
    private_online_historical_source_owner as historical_owner,
    private_online_revision_metadata as revision_metadata,
    private_online_serving_answer as serving_answer,
    private_online_source_address as source_address,
    private_source_read as source_read,
    raw_snapshot_membership as membership,
    raw_snapshot_pin as pin,
)


entry = entry_fixture.entry


def _select_three_members(fixture, tmp_path):
    world = fixture["world"]
    previous = fixture["held"]
    data = previous.data
    fixture["owner"].close()
    fixture["encoder"].close()
    definition = fixture["composition"].definition
    runtime = fixture["composition"].runtime
    # The rowless bundle shares the ingestion chunk definition of the
    # selected bundles, including their separate pair artifact.
    pair_artifact = definition.artifact.with_name("b.json")
    inputs = {
        **world, "runtime": runtime,
        "defs": (
            replace(definition, role="bge_body"),
            replace(definition, role="bge_representation"),
            replace(definition, artifact=pair_artifact,
                    sha256=sha256(pair_artifact.read_bytes()).hexdigest()),
        ),
    }
    third, third_bundle = _third_original(inputs, tmp_path)
    core = json.loads(data.core_bytes)
    embedding = core["embedding"]
    context = econtext(**{
        key: embedding[key] for key in (
            "space_id", "definition_fingerprint",
            "query_policy_fingerprint", "query_execution_fingerprint",
            "precision_qualification_ref",
        )
    })
    ids = {row.bundle_container_id for row in data.row_map.rows}
    staged = bfb.build_enriched(
        world["store"], world["derived"], data.row_map.map_bytes,
        tuple(sorted(ids | {third_bundle})), (), context,
        owners=world["owners"], grants=GRANTS_OK, restrictions=None,
        template_id=TEMPLATE_ID, policy=answer_fixture.v2.POLICY,
        policy_observation=lambda: answer_fixture.v2.POLICY,
    )
    root = fixture["root"]
    final = final_id_of(staged.core_bytes)
    published = publish(world, root, staged.core_bytes, staged.files, owners=world["owners"])
    assert published.created and published.snapshot_id == final
    selected = select(world, root, final, previous.pointer.pointer_bytes, owners=world["owners"])
    assert selected.pointer.generation == 3
    entries = membership._parse_enriched(dict(staged.files)["members"]).entries
    revisions = {rev.revision_id: rev for rev in (world["rev_a"], world["rev_b"], third)}
    assert len(entries) == 3
    assert {item.revision_id for item in entries} == revisions.keys()
    assert third.revision_id not in {row.revision_id for row in data.row_map.rows}
    return selected, entries, revisions


def _policy(tmp_path, entries):
    operations = journey.SOURCE_OPERATIONS
    root, payload = answer_fixture._install_policy(tmp_path, "configured-source-policy", [
        answer_fixture.ANSWER_PRINCIPAL,
        ("journey-denied", sha256(journey.DENIED_SUPPLIED).digest(),
         operations, ("ctx",), ("2",), ("internal",)),
        (journey.SOURCE_PRINCIPAL, sha256(journey.SOURCE_SUPPLIED).digest(),
         operations, ("ctx",), ("1",), ("internal",)),
    ], answer_fixture._policy_documents(entries))
    answer_fixture._publish_selection(root, 1, payload)
    return root, payload, answer_fixture._reader(root)


def _gateway(server):
    answers = iter(("E1", "E2"))

    def scenario(handler, request):
        if request.path != answer_fixture.RESPONSES_PATH:
            handler._send_json(404, {"error": {"message": "no such path"}})
            return
        answer = json.loads(answer_fixture.ANSWERED_JSON)
        answer["citations"] = [next(answers)]
        handler._send_json(200, answer_fixture.completed_json(
            [answer_fixture.message_item("m0", json.dumps(answer))],
            usage={"input_tokens": 5, "output_tokens": 1},
        ))

    gateway = server(scenario)
    config = answer_fixture.make_config(gateway.url)
    fingerprint = answer_fixture.gateway_backend_fingerprint(config.route)
    capacity = answer_fixture.RENDER_CAPACITY
    observe, _, _ = answer_fixture.make_observe(capacity, fingerprint)
    generator = answer_fixture._guarded_generator(config, observe=observe, capacity=capacity)
    return gateway, generator, config.route


def _answer_request():
    body = json.dumps(answer_fixture._answer_doc()).encode()
    return entry_fixture._raw_head("POST", "/v1/answer", [
        (b"Host", b"synthetic-014"),
        (b"Authorization", b"Bearer " + answer_fixture.SUPPLIED),
        (b"Content-Length", str(len(body)).encode()),
    ]) + body


def _response(peer, status, *, content_type=entry_fixture.hpr.CONTENT_JSON):
    head, body = entry_fixture._read_all(peer).split(b"\r\n\r\n", 1)
    assert head + b"\r\n\r\n" == entry_fixture._head_bytes(status, content_type, len(body)), body
    return json.loads(body) if content_type == entry_fixture.hpr.CONTENT_JSON else body


def _configured_dependencies(fixture, selected, reader, generator, route, tmp_path):
    world = fixture["world"]
    payload = entry_fixture._startup_fixture_payload()
    payload["serving_store_roots"] = {
        "originals": str(world["store_root"]), "derived": str(world["derived_root"]),
        "snapshots": str(fixture["root"]),
    }
    payload["serving_process"].update(accept_wait_seconds=2.0, operation_duration_seconds=28.0)
    payload["generator"]["route"].update(
        base_url=str(route.base_url), model=route.model, timeout_seconds=route.timeout_seconds,
    )
    config_path = entry_fixture._write_fixture(tmp_path, "configured-source-views.json", payload)
    config = entry_fixture.cfg.RaggedizedConfig.model_validate(payload)
    startup = entry_fixture._startup(startup_end=time.monotonic() + 29.0)
    selection, declared = entry_fixture.pss.configured_online_selection(
        config, entry_fixture.pss.SnapshotObservation(selected.pointer.snapshot_id, 1, True),
        startup.rerank_profile, startup.query_profile, code_scope=startup.code_scope,
        model_scope=startup.model_scope, runtime_scope=startup.runtime_scope,
    )
    gateway = entry_fixture.psg._current_observation(
        entry_fixture._synthetic_current(selection, declared), selection, declared,
    )
    report = entry_fixture._nominal_profile_report()
    report = replace(report, selection=replace(
        report.selection, rerank=selection.rerank_profile, query=selection.query_profile,
    ))
    profile = entry_fixture.pss.ProfileObservation(report, 1)
    plan = answer_fixture.eos.SupportPlan(
        support=world["support_b3"], neighbors=(world["chunk_b0"],),
        links=(world["link_b3"],), expansion_reason=answer_fixture.REASON_EXPANSION,
    )
    deps = dict(
        startup_selection=startup, reader=reader, revision_bindings=None,
        originals=world["store"], derived=world["derived"], store_root=str(fixture["root"]),
        expected_snapshot_id=selected.pointer.snapshot_id,
        expected_generation=selected.pointer.generation,
        owners=world["owners"], grants=GRANTS_OK, template_id=TEMPLATE_ID,
        policy=answer_fixture.v2.POLICY, policy_observation=lambda: answer_fixture.v2.POLICY,
        count=1, budget=10000, count_sequence=answer_fixture._character_count,
        generator=generator, output_reserve=16, deadline_seconds=answer_fixture.DEADLINE,
        support_plan=plan, annotation_owner=world["owners_by_name"]["b3"],
        byte_ceiling=answer_fixture.BYTE_CEILING, body_cap_bytes=answer_fixture.BYTE_CEILING,
        max_result_count=answer_fixture.MAX_RESULT_COUNT,
        supported_retrieval_modes=answer_fixture.MODES,
        supported_response_languages=answer_fixture.LANGUAGES, gateway=gateway, profile=profile,
    )
    return str(config_path), deps


def test_configured_delivered_citation_reaches_both_source_views(
    retained_proof_world, tmp_path, monkeypatch, server,  # noqa: F811
):
    fixture = retained_proof_world
    selected, entries, revisions = _select_three_members(fixture, tmp_path)
    policy_root, policy_payload, reader = _policy(tmp_path, entries)
    resident_root = tmp_path / "configured-resident"
    resident_root.mkdir(mode=0o700)
    definition, runtime = fixture["composition"].definition, fixture["composition"].runtime
    resident = encoder_fixture._serving_world(
        resident_root, monkeypatch, tokenizer_path=definition.artifact, native_runtime=runtime,
    )
    gateway, generator, route = _gateway(server)
    transport, client, composition = answer_fixture._fresh_rerank(
        tmp_path, "configured-source", definition, runtime,
    )
    with ExitStack() as cleanup:
        cleanup.callback(transport.close)
        cleanup.callback(client.close)
        config_path, deps = _configured_dependencies(
            fixture, selected, reader, generator, route, tmp_path,
        )
        end = deps["startup_selection"].startup_end
        resources = entry_fixture._startup_resource_form(resident["enc_path"], end)
        aggregate = sum(revision.source.size for revision in revisions.values())
        options = entry.PrivateServingStartupSourceViews(resources, aggregate, 1)
        rerank_inputs = _profile_inputs(composition.worker.tokenizer_fingerprint)
        config, manifest, worker, scope, facts = rerank_inputs
        prepared = entry.rsq._prepare_retained_rerank_runtime(
            client, config, manifest, worker, end=end, expected_epoch=worker.epoch,
            gate_evidence=facts, serving_scope=scope, definition=definition, runtime=runtime,
            limit=composition.limit,
        )
        deps.update(startup_resources=options, composition=prepared)
        accepted_answers = _configured_journey(
            monkeypatch, cleanup, config_path, deps, fixture, selected, revisions, resources,
            gateway, policy_root, policy_payload,
        )
        assert set(transport.results(OWNER)) == set(accepted_answers)
        assert transport.live_operations() == ()


def _configured_journey(
    monkeypatch, cleanup, config_path, deps, fixture, selected, revisions,
    resources, gateway, policy_root, policy_payload,
):
    world = fixture["world"]
    reader = deps["reader"]
    snapshot_id = selected.pointer.snapshot_id
    loads, leases, processes, inputs, registrations, decisions = [], [], [], [], [], []
    peers, listeners, events = [], [], []
    metadata_releases, span_releases, pin_closes, captures = [], [], [], []
    stop = entry_fixture._StopState()
    entry_fixture._load_spy(monkeypatch, loads)
    entry_fixture._input_spy(monkeypatch, inputs)
    real_lease = entry.startup_lease._lease_startup_source_bindings
    real_process = entry.proc.serve_private_serving_process
    real_bootstrap = entry_fixture.pol.bootstrap_private_listener
    real_turn = entry_fixture.turn.serve_private_serving_turn
    real_answer = serving_answer.execute_online_serving_answer
    real_register = source_address.register_answer_citations_guarded_at_end
    real_authorize = source_read._authorize_source_read_fixed_end
    real_capture = reader.capture
    real_metadata_release = revision_metadata._terminal_revision_metadata_release
    real_span_release = historical_owner._terminal_historical_source_release
    real_close_pin = pin.SourceOnlyPinOwner.close
    real_resident_release = entry.pse.ServingResidentEncoder.release

    def lease(*args, **kwargs):
        pair, originals, derived, capture_reader, expected, generation, root, encoder = args
        assert pair is resources.pair and pair.end is resources.resident.end
        assert (originals, derived, root) == (
            str(world["store_root"]), str(world["derived_root"]), str(fixture["root"]),
        )
        assert (expected, generation) == (snapshot_id, 3)
        assert capture_reader is reader and encoder is resources.resident.encoder
        assert encoder._state == "open"
        assert kwargs["options"].aggregate_read_cap == deps["startup_resources"].aggregate_read_cap
        result = real_lease(*args, **kwargs)
        assert not pair.original._owner.fds and not pair.derived._owner.fds
        assert type(result) is entry.psop._StartupSourceBindingResult
        assert result.revision_bindings.keys() == revisions.keys()
        leases.append(result)
        events.append("lease-released")
        return result

    def process(*args, **kwargs):
        assert events == ["lease-released"]
        assert kwargs["revision_bindings"] is leases[0].revision_bindings
        assert kwargs["encoder"] is resources.resident.encoder
        assert kwargs["reader"] is reader
        registry = kwargs["address_owner"]
        assert type(registry) is source_address.SourceAddressOwner
        assert registry.remaining == 1
        processes.append((registry, kwargs["revision_bindings"]))
        events.append("process")
        return real_process(*args, **kwargs)

    def send(listener, message):
        peer = cleanup.enter_context(socket.create_connection(listener.getsockname(), timeout=2))
        peers.append(peer)
        peer.sendall(message)

    def bootstrap(*args):
        assert events == ["lease-released", "process"]
        listener = real_bootstrap(*args)
        cleanup.callback(listener.close)
        listeners.append(listener)
        send(listener, _answer_request())
        return listener

    def answer(handoff, **kwargs):
        admission = handoff.route_admission
        with monkeypatch.context() as support:
            answer_fixture._bind_support_authority(support, world["owners"], admission)
            kwargs["grants"] = admission.operation.admission.grants
            return real_answer(handoff, **kwargs)

    def register(owner, answer, pack, request_id, route, operation, policy, citation_ids, end):
        assert owner is processes[0][0]
        assert owner.remaining == (1 if not registrations else 0)
        assert route.end is end and deps["slots"]._answer_active == 1
        result = real_register(owner, answer, pack, request_id, route, operation, policy,
                               citation_ids, end)
        if not registrations:
            assert citation_ids == ("E1",)
            assert type(result) is source_address.SourceAddressRegistration
        else:
            assert citation_ids == ("E2",)
            assert type(result) is source_address.SourceAddressRefused
            assert result.reason == source_address.REASON_CAPACITY
            candidate = pack._registry._pack.selectors[1]
            miss = source_address.read_source_address(
                owner, candidate.revision_id, citation_registry.span_id(candidate),
            )
            assert type(miss) is source_address.SourceAddressMiss
        registrations.append((request_id, end, result))
        return result

    def authorize(policy_reader, supplied, **kwargs):
        result = real_authorize(policy_reader, supplied, **kwargs)
        decisions.append((policy_reader, kwargs["end"], result))
        return result

    def capture(*, deadline_ms):
        if peers:
            captures.append(len(peers) - 1)
        return real_capture(deadline_ms=deadline_ms)

    def metadata_release(authorization, end, binding, revision, scope):
        real_metadata_release(authorization, end, binding, revision, scope)
        assert binding is processes[0][1][authorization.revision_id]
        metadata_releases.append((authorization, end))

    def close_pin(owner):
        state = owner.state
        real_close_pin(owner)
        pin_closes.append((state, owner.state))

    def span_release(admission, authorization, end):
        real_span_release(admission, authorization, end)
        assert pin_closes == [("ACTIVE", "CLOSED")]
        assert admission.authorization is authorization
        span_releases.append((authorization, end, admission.selector))

    def release(owner):
        assert owner is resources.resident
        assert listeners[0].fileno() == -1
        events.append("resident-release")
        return real_resident_release(owner)

    def turn(listener, **kwargs):
        try:
            registry, bindings = processes[0]
            assert kwargs["address_owner"] is registry and kwargs["revision_bindings"] is bindings
            assert kwargs["encoder"]._state == "open"
            outcome = real_turn(listener, **kwargs)
            index = len(inputs) - 1
            _inspect_turn(index, peers[-1], outcome)
            if queue:
                send(listener, queue.pop(0))
            else:
                stop.requested = True
            return outcome
        except AssertionError as fault:
            pytest.fail(str(fault))

    queue = []
    delivered = {}

    def _inspect_turn(index, peer, outcome):
        assert outcome.kind == entry_fixture.turn.KIND_SERVED
        assert outcome.connection.kind == entry_fixture.conn.KIND_COMPLETE
        request = inputs[-1][1]
        rid = request["request_id"]
        end = request["end"]
        assert end > resources.resident.end - 29.0
        if index == 0:
            answer_body = _response(peer, 200)
            assert answer_body["status"] == "answered", answer_body
            assert answer_body["request_id"] == rid and answer_body["snapshot_id"] == snapshot_id
            citation, = answer_body["citations"]
            delivered.update(citation)
            registration, = registrations
            assert registration[0] == rid and registration[1] is end
            address, = registration[2].bindings
            assert address.span_id == citation["source_path"].rsplit("/", 1)[1]
            assert processes[0][0].remaining == 0
            queue.append(_answer_request())
        elif index == 1:
            assert _response(peer, 500) == {
                "request_id": rid, "code": "route-internal", "message": "internal route failure",
            }
            assert len(registrations) == 2
            assert registrations[1][0] == rid and registrations[1][1] is end
            moved = select(world, fixture["root"], fixture["final"], selected.pointer.pointer_bytes,
                           owners=world["owners"])
            assert moved.pointer.generation == 4
            answer_fixture._publish_selection(policy_root, 2, policy_payload)
            rev = delivered["document_revision"]
            target = delivered["source_path"]
            miss = target[:-1] + ("1" if target.endswith("0") else "0")
            queue.extend([
                entry_fixture._ready_head(b"Bearer " + answer_fixture.SUPPLIED),
                journey._get(f"/v1/sources/{rev}", journey.SOURCE_SUPPLIED),
                journey._get(target, journey.SOURCE_SUPPLIED),
                journey._get(miss, journey.SOURCE_SUPPLIED),
                journey._get(target, journey.DENIED_SUPPLIED),
            ])
        elif index == 2:
            result = _response(peer, 503, content_type=entry_fixture.hpr.CONTENT_STATUS)
            assert result == b"unavailable"
        elif index == 3:
            assert _response(peer, 200) == {
                "request_id": rid, "document_id": delivered["document_id"],
                "revision_id": delivered["document_revision"],
                "media_type": world["rev_b"].source.media_type,
            }
        elif index == 4:
            span, = delivered["source_spans"]
            blocks = {world[name].block_id: world[name] for name in ("ml_block", "alpha_block")}
            block = blocks[span["block_id"]]
            excerpt = block.text[span["start"]:span["end"]]
            assert excerpt and excerpt.encode("utf-8") in world["raw_b"]
            assert _response(peer, 200) == {
                "request_id": rid, "snapshot_id": snapshot_id,
                "document_id": delivered["document_id"],
                "revision_id": delivered["document_revision"], "excerpt": excerpt,
                "source_span": {**span, "anchor": block.anchor},
            }
        else:
            assert _response(peer, 404) == {
                "request_id": rid, "code": "source-unavailable", "message": "resource unavailable",
            }

    monkeypatch.setattr(entry.startup_lease, "_lease_startup_source_bindings", lease)
    monkeypatch.setattr(entry.proc, "serve_private_serving_process", process)
    monkeypatch.setattr(entry_fixture.pol, "bootstrap_private_listener", bootstrap)
    monkeypatch.setattr(entry_fixture.turn, "serve_private_serving_turn", turn)
    monkeypatch.setattr(serving_answer, "execute_online_serving_answer", answer)
    monkeypatch.setattr(source_address, "register_answer_citations_guarded_at_end", register)
    monkeypatch.setattr(source_read, "_authorize_source_read_fixed_end", authorize)
    monkeypatch.setattr(reader, "capture", capture)
    monkeypatch.setattr(revision_metadata, "_terminal_revision_metadata_release", metadata_release)
    monkeypatch.setattr(historical_owner, "_terminal_historical_source_release", span_release)
    monkeypatch.setattr(pin.SourceOnlyPinOwner, "close", close_pin)
    monkeypatch.setattr(entry.pse.ServingResidentEncoder, "release", release)
    deps["slots"] = entry_fixture.sots.ServingOperationSlots(2, 1)
    outcome = entry_fixture._entry(config_path, stop, **deps)
    assert type(outcome) is entry.proc.PrivateServingProcessOutcome
    assert (outcome.kind, outcome.reason) == (entry.proc.KIND_STOPPED, None)
    assert len(leases) == len(processes) == len(listeners) == 1
    assert loads == [config_path]
    assert events == ["lease-released", "process", "resident-release"]
    assert resources.resident.encoder._state == "closed"
    assert gateway.count(answer_fixture.RESPONSES_PATH) == 2
    assert len(inputs) == len(peers) == 7 and len(decisions) == 2
    assert [index for index in captures if index >= 3] == [3, 4, 6]
    ends = [kwargs["end"] for _, kwargs in inputs]
    assert all(earlier < later for earlier, later in zip(ends, ends[1:]))
    assert len({kwargs["request_id"] for _, kwargs in inputs}) == len(inputs)
    for index, (actual_reader, end, decision) in enumerate(decisions, 3):
        assert actual_reader is reader and end is ends[index] and decision._end is end
        assert decision.principal_id == journey.SOURCE_PRINCIPAL
        assert decision.selection.generation == 2
        assert decision.revision_id == delivered["document_revision"]
    assert decisions[0][2] is not decisions[1][2]
    registry = processes[0][0]
    address, = registrations[0][2].bindings
    assert metadata_releases == [(decisions[0][2], ends[3])]
    assert span_releases == [(decisions[1][2], ends[4], address.selector)]
    actual = source_address.read_source_address(registry, address.revision_id, address.span_id)
    assert actual is address
    assert registry.remaining == 0
    assert deps["slots"]._active == deps["slots"]._answer_active == 0
    return tuple(kwargs["request_id"] for _, kwargs in inputs[:2])


@pytest.mark.parametrize("case", (
    "incomplete", "foreign-resources", "absent-selection", "mixed-map", "mixed-owner",
    "bool-capacity", "zero-capacity", "large-capacity", "bool-batch", "large-batch",
))
def test_invalid_source_options_keep_the_fixed_setup_refusal(tmp_path, monkeypatch, case):
    payload = entry_fixture._startup_fixture_payload()
    roots = {role: str(tmp_path / role) for role in ("originals", "derived", "snapshots")}
    payload["serving_store_roots"] = roots
    fixture = str(entry_fixture._write_fixture(tmp_path, "invalid-source-options.json", payload))
    end = time.monotonic() + 10.0
    resources = entry_fixture._startup_resource_form(tmp_path / "synthetic-encoder.json", end)
    options = entry.PrivateServingStartupSourceViews(resources, 10, 1)
    deps = dict(
        startup_selection=entry_fixture._startup(startup_end=end),
        startup_resources=options, store_root=roots["snapshots"], revision_bindings=None,
    )
    if case == "incomplete":
        deps["startup_resources"] = object.__new__(type(options))
    elif case == "foreign-resources":
        deps["startup_resources"] = replace(options, resources=object())
    elif case == "absent-selection":
        deps["startup_selection"] = None
    elif case == "mixed-map":
        deps["revision_bindings"] = {}
    elif case == "mixed-owner":
        deps["address_owner"] = source_address.SourceAddressOwner(1)
    elif case == "bool-capacity":
        deps["startup_resources"] = replace(options, address_capacity=True)
    elif case == "zero-capacity":
        deps["startup_resources"] = replace(options, address_capacity=0)
    elif case == "large-capacity":
        deps["startup_resources"] = replace(options, address_capacity=4097)
    elif case == "bool-batch":
        deps["startup_resources"] = replace(options, aggregate_read_cap=True)
    else:
        deps["startup_resources"] = replace(options, aggregate_read_cap=128 * 1024**3)

    def unexpected(*args, **kwargs):
        pytest.fail("the bounded options refusal reached a resource or listener owner")

    loads = []
    entry_fixture._load_spy(monkeypatch, loads)
    monkeypatch.setattr(entry.pse.ServingResidentEncoder, "acquire", unexpected)
    monkeypatch.setattr(entry.stores.ExistingStorePair, "acquire", unexpected)
    monkeypatch.setattr(entry.startup_lease, "_lease_startup_source_bindings", unexpected)
    monkeypatch.setattr(source_address, "SourceAddressOwner", unexpected)
    monkeypatch.setattr(entry_fixture.pol, "bootstrap_private_listener", unexpected)
    entry_fixture._fixed_refusal(entry_fixture._entry(fixture, entry_fixture._StopState(), **deps))
    assert loads == [fixture]


@pytest.mark.parametrize("case", ("short-budget", "pending-close", "interruption"))
def test_incomplete_held_lease_withholds_both_source_views(
    lease_world, tmp_path, monkeypatch, case,  # noqa: F811
):
    world = lease_world
    _, config_path, deps = entry_fixture._owned_startup_fixture(world, tmp_path)
    end = time.monotonic() + 28.0
    resources = entry_fixture._startup_resource_form(world["enc_path"], end)
    budget = 0 if case == "short-budget" else 10_000_000
    options = entry.PrivateServingStartupSourceViews(resources, budget, 4096)
    deps.update(startup_selection=entry_fixture._startup(startup_end=end),
                startup_resources=options, revision_bindings=None)
    interrupted = KeyboardInterrupt("bounded synthetic terminal source observation interruption")
    real_stage = entry.psop._stage_startup_source_bindings
    real_finish = entry.psop._finish_startup_source_bindings
    real_bootstrap = entry_fixture.pol.bootstrap_private_listener
    real_process = entry.proc.serve_private_serving_process
    real_turn = entry_fixture.turn.serve_private_serving_turn
    stop = entry_fixture._StopState()
    listeners, peers, calls = [], [], []

    def stage(*args, **kwargs):
        assert kwargs["end"] is end
        result = real_stage(*args, **kwargs)
        calls.append(("stage", type(result)))
        if case == "pending-close":
            assert type(result) is entry.psop._StartupSourceBindingStage
            assert resources.pair.derived._read_guard.acquire(blocking=False)
        return result

    def finish(*args, **kwargs):
        assert args[-1] is end and case == "interruption"
        assert not resources.pair.original._owner.fds and not resources.pair.derived._owner.fds
        result = real_finish(*args, **kwargs)
        assert type(result) is entry.psop._StartupSourceBindingResult
        calls.append(("finish", type(result)))
        raise interrupted

    def process(*args, **kwargs):
        assert case != "interruption"
        assert kwargs["revision_bindings"] is kwargs["address_owner"] is None
        assert kwargs["selection"] is kwargs["snapshot"] is None
        assert kwargs["encoder"] is resources.resident.encoder
        return real_process(*args, **kwargs)

    def address_owner(*args, **kwargs):
        pytest.fail("an incomplete held lease reached address owner construction")

    def bootstrap(*args):
        assert case != "interruption"
        listener = real_bootstrap(*args)
        cleanup.callback(listener.close)
        listeners.append(listener)
        for head in (entry_fixture._health_head(), entry_fixture._ready_head()):
            peer = cleanup.enter_context(
                socket.create_connection(listener.getsockname(), timeout=2))
            peer.sendall(head)
            peers.append(peer)
        return listener

    def turn(*args, **kwargs):
        result = real_turn(*args, **kwargs)
        assert result.kind == entry_fixture.turn.KIND_SERVED
        calls.append(("turn", type(result)))
        stop.requested = sum(kind == "turn" for kind, _ in calls) == len(peers)
        return result

    monkeypatch.setattr(entry.psop, "_stage_startup_source_bindings", stage)
    monkeypatch.setattr(entry.psop, "_finish_startup_source_bindings", finish)
    monkeypatch.setattr(entry.proc, "serve_private_serving_process", process)
    monkeypatch.setattr(source_address, "SourceAddressOwner", address_owner)
    monkeypatch.setattr(entry_fixture.pol, "bootstrap_private_listener", bootstrap)
    monkeypatch.setattr(entry_fixture.turn, "serve_private_serving_turn", turn)
    with ExitStack() as cleanup:
        try:
            if case == "interruption":
                with pytest.raises(KeyboardInterrupt) as caught:
                    entry_fixture._entry(str(config_path), stop, **deps)
                assert caught.value is interrupted
                frames = {}
                traceback = caught.value.__traceback__
                while traceback is not None:
                    frame = traceback.tb_frame
                    frames[frame.f_code.co_name] = frame.f_locals
                    traceback = traceback.tb_next
                scoped = (
                    "startup_resources", "startup_source_views", "source_binding_result",
                    "startup_address_owner", "address_owner", "revision_bindings",
                    "acquired_resident", "startup_encoder", "startup_roots",
                )
                assert all(frames["serve_private_serving_entry"][name] is None for name in scoped)
                assert [kind for kind, _ in calls] == ["stage", "finish"]
            else:
                result = entry_fixture._entry(str(config_path), stop, **deps)
                assert type(result) is entry.proc.PrivateServingProcessOutcome
                assert (result.kind, result.reason) == (entry.proc.KIND_STOPPED, None)
                assert [kind for kind, _ in calls] == ["stage", "turn", "turn"]
                health, ready = peers
                content = entry_fixture.hpr.CONTENT_STATUS
                assert _response(health, 200, content_type=content) == b"alive"
                assert _response(ready, 503, content_type=content) == b"unavailable"
                assert len(listeners) == 1 and listeners[0].fileno() == -1
            assert resources.resident.encoder._state == "closed"
            assert resources.pair.original._closed and not resources.pair.original._owner.fds
            if case == "pending-close":
                derived = resources.pair.derived
                assert derived._read_guard.locked() and not derived._closed and derived._owner.fds
            else:
                assert resources.pair.derived._closed and not resources.pair.derived._owner.fds
        finally:
            derived = resources.pair.derived
            if derived is not None and derived._read_guard.locked():
                derived._read_guard.release()
                resources.pair.release()
                assert derived._closed and not derived._owner.fds and not derived._owner.unknown
