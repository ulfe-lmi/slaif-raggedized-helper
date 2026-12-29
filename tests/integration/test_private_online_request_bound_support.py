"""One private request-bound support inventory through the guarded answer route."""

from contextlib import contextmanager, ExitStack
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import time
from types import SimpleNamespace

import pytest
import test_private_online_answer_route as answer_fixture
import test_private_online_serving_answer as serving_answer_fixture
import test_private_online_serving_connection as connection_fixture
import test_private_online_serving_job_batch_file as batch_fixture
import test_private_online_serving_published_source_journey as journey
from test_contextualization_command_input import (
    _declaration_bytes, _declaration_doc, _write_private,
)
from test_evidence_original_support import support_world  # noqa: F401
from test_parent_request_seam_composition import (
    GRANTS_OK, TEMPLATE_ID, build_store, make_builder,
)
from test_private_evidence_retained_fixture import retained_proof_world  # noqa: F401
from test_private_online_serving_operator_input import app_data  # noqa: F401
from test_private_online_serving_operator_input import (  # noqa: F401
    declaration as operator_declaration,
)
from test_private_online_serving_operator_resources import _write_files
from test_rerank_normal_composition import OWNER, _profile_inputs, _transport_setup

from slaif_raggedized_helper import (
    citation_registry,
    context_worker,
    evidence_original_support as support,
    ingestion_store,
    private_evidence_pack as packs,
    private_online_answer_owner as answer_owner,
    private_online_answer_wire as answer_wire,
    private_online_evidence_authority as authority,
    private_online_serving_job_batch_file as batch_file,
    private_online_serving_job_inputs as job_inputs,
    private_online_serving_operator_resources as operator_resources,
    private_online_serving_slots as serving_slots,
    private_online_source_address as addresses,
    raw_snapshot_pin as pin,
    raw_snapshot_query as query,
)


def _pinned_rows(fixture):
    world = fixture["world"]
    declarations = []
    for name in ("a", "b0", "b3"):
        row = {key: value for key, value in fixture["rows"][name].items()
               if key != "document_id"}
        contributors = {"b0": ("b3",), "b3": ("b0",)}.get(name, ())
        declarations.append(support.PinnedSupportDeclaration(
            **row, chunk_id=world["owners_by_name"][name].chunk_id,
            annotation_owner=world["owners_by_name"][name],
            contributor_ordinals=tuple(fixture["rows"][name_]["ordinal"]
                                      for name_ in contributors),
        ))
    return packs.RequestBoundSupport(
        fixture["final"], 2, fixture["catalog_id"], tuple(declarations),
    )


def _question():
    body = json.dumps(answer_fixture._answer_doc(product_version="1")).encode()
    return connection_fixture._raw_head("POST", "/v1/answer", [
        (b"Host", b"synthetic-014"),
        (b"Authorization", b"Bearer " + answer_fixture.SUPPLIED),
        (b"Content-Length", str(len(body)).encode()),
    ]) + body


def _prepared_runtime(cleanup, tmp_path, fixture):
    definition, runtime = fixture["composition"].definition, fixture["composition"].runtime
    worker_root = tmp_path / "r"
    worker_root.mkdir(mode=0o700)
    _, collaborator, transport, client, borrowed = _transport_setup(
        worker_root, definition, runtime,
    )
    cleanup.callback(transport.close)
    cleanup.callback(client.close)
    config, manifest, worker, scope, facts = _profile_inputs(borrowed.worker.tokenizer_fingerprint)
    prepared = query._prepare_retained_rerank_runtime(
        client, config, manifest, worker, end=time.monotonic() + 28.0,
        expected_epoch=worker.epoch, gate_evidence=facts,
        serving_scope=scope, definition=definition, runtime=runtime, limit=borrowed.limit,
    )
    return prepared, collaborator, transport


def _prefer_fixture_document(collaborator, transport, title):
    def score(work):
        pairs = work.wire.pairs
        assert any(title in pair.passage for pair in pairs)
        scores = {
            pair.pair_id: (1.0 if title in pair.passage else 0.1)
            for pair in pairs
        }
        outcome = transport.submit_result(work.request.operation, scores, 0.001, 0.002)
        with collaborator.lock:
            collaborator.finish_outcomes.append(outcome)

    collaborator._run_admitted_work = score


def _ready_dependencies(fixture, reader, prepared, generator, options, registry, slots):
    world = fixture["world"]
    snapshot_id = fixture["final"]
    return dict(
        reader=reader, slots=slots, revision_bindings=None, address_owner=registry,
        originals=world["store"], derived=world["derived"], store_root=str(fixture["root"]),
        encoder=fixture["encoder"], composition=prepared,
        expected_snapshot_id=snapshot_id, expected_generation=2,
        owners=world["owners"], grants=GRANTS_OK, template_id=TEMPLATE_ID,
        policy=answer_fixture.v2.POLICY, policy_observation=lambda: answer_fixture.v2.POLICY,
        count=1, budget=10000, count_sequence=answer_fixture._character_count,
        generator=generator, output_reserve=16, deadline_seconds=answer_fixture.DEADLINE,
        support_plan=options, annotation_owner=None,
        byte_ceiling=answer_fixture.BYTE_CEILING, body_cap_bytes=answer_fixture.BYTE_CEILING,
        max_result_count=answer_fixture.MAX_RESULT_COUNT,
        supported_retrieval_modes=answer_fixture.MODES,
        supported_response_languages=answer_fixture.LANGUAGES,
        selection=connection_fixture._selection(snapshot_id=snapshot_id, policy_epoch=1),
        snapshot=connection_fixture._snapshot_observation(snapshot_id=snapshot_id, policy_epoch=1),
        gateway=replace(connection_fixture._ready_gateway(), policy_epoch=1),
        profile=replace(connection_fixture._ready_profile(), epoch=1),
    )


@pytest.fixture
def guarded_support(retained_proof_world, tmp_path, server):  # noqa: F811
    fixture = retained_proof_world
    entries = fixture["held"].data.membership.entries
    fixture["owner"].close()
    root, payload = answer_fixture._install_policy(
        tmp_path, "policy", [answer_fixture.ANSWER_PRINCIPAL],
        answer_fixture._policy_documents(entries),
    )
    answer_fixture._publish_selection(root, 1, payload)
    reader = answer_fixture._reader(root)
    gateway, generator, _, _ = answer_fixture._generator(
        server, answer_fixture.ANSWERED_JSON, answer_fixture.RENDER_CAPACITY,
    )
    options = _pinned_rows(fixture)
    registry = addresses.SourceAddressOwner(3)
    slots = serving_slots.ServingOperationSlots(2, 1)
    with ExitStack() as cleanup:
        prepared, collaborator, transport = _prepared_runtime(cleanup, tmp_path, fixture)
        deps = _ready_dependencies(fixture, reader, prepared, generator, options, registry, slots)
        yield SimpleNamespace(
            fixture=fixture, world=fixture["world"], entries=entries, root=root, payload=payload,
            dependencies=deps, options=options, registry=registry, slots=slots,
            prepared=prepared, gateway=gateway, collaborator=collaborator, transport=transport,
        )


def _guarded_observations(monkeypatch, fixture):
    real_query = answer_owner.query_request._execute_admitted_online_query_route
    real_scope = authority._prepare_answer_support_scope
    real_builder = support._request_owned_builder
    real_complete = context_worker._owned_source_handoff_complete
    real_close = pin.PinOwner.close
    real_register = addresses.register_answer_citations_guarded_at_end
    real_release = serving_slots.ServingOperationSlot.release
    observed = SimpleNamespace(
        queries=[], scopes=[], builders=[], complete=[], registrations=[], events=[],
    )

    def retained_query(admission, owner, *args, **kwargs):
        assert fixture.slots._answer_active == 1
        assert kwargs["composition"].request_id == admission.request_id
        result = real_query(admission, owner, *args, **kwargs)
        observed.queries.append((admission, owner, result))
        return result

    def prepare_scope(operation, owner, **kwargs):
        record, held_owner, _ = observed.queries[-1]
        assert operation is record.operation and held_owner is owner and owner.state == "ACTIVE"
        result = real_scope(operation, owner, **kwargs)
        assert result.end is record.end and result.grants is operation.admission.grants
        assert result.restrictions is not None and result.restrictions.versions == ("1",)
        observed.scopes.append(result)
        return result

    def build(prototype, grants, restrictions):
        scope = observed.scopes[-1]
        assert scope.owner.state == "ACTIVE"
        assert grants is scope.grants and restrictions is scope.restrictions
        result = real_builder(prototype, grants, restrictions)
        assert result is not prototype
        assert result._grants is grants and result._restrictions is restrictions
        assert result._registry is prototype._registry
        observed.builders.append((prototype, result))
        return result

    @contextmanager
    def complete(journal, plan, builder, **kwargs):
        with real_complete(journal, plan, builder, **kwargs) as result:
            if observed.builders and builder is observed.builders[-1][1]:
                scope = observed.scopes[-1]
                assert scope.owner.state == "ACTIVE"
                assert kwargs["grants"] is scope.grants
                assert kwargs["restrictions"] is scope.restrictions
                member = context_worker.ca.encode_accepted(result.accepted)
                digest = sha256(member).hexdigest()
                observed.complete.append((journal, plan, result.job_id, result.target.chunk_id,
                                          digest))
                observed.events.append("verified")
            yield result

    def close(owner):
        actual = bool(observed.queries and owner is observed.queries[-1][1])
        if actual:
            assert owner.state == "ACTIVE"
        result = real_close(owner)
        if actual:
            assert owner.state == "CLOSED"
            observed.events.append("pin-closed")
        return result

    def register(owner, answer, pack, request_id, admission, operation, record, ids, end):
        registered_admission, held, _ = observed.queries[-1]
        assert owner is fixture.registry and held.state == "CLOSED"
        assert admission is registered_admission and operation is admission.operation
        assert end is admission.end and request_id == admission.request_id
        assert fixture.slots._answer_active == 1
        result = real_register(
            owner, answer, pack, request_id, admission, operation, record, ids, end,
        )
        observed.registrations.append((pack, result, request_id))
        observed.events.append("registered")
        return result

    def release(slot):
        assert fixture.slots._answer_active == 1
        result = real_release(slot)
        assert fixture.slots._answer_active == 0
        observed.events.append("slot-released")
        return result

    def unexpected_dispatch(*args, **kwargs):
        pytest.fail("the existing-COMPLETE answer test reached annotation dispatch")

    monkeypatch.setattr(answer_owner.query_request, "_execute_admitted_online_query_route",
                        retained_query)
    monkeypatch.setattr(authority, "_prepare_answer_support_scope", prepare_scope)
    monkeypatch.setattr(support, "_request_owned_builder", build)
    monkeypatch.setattr(context_worker, "_owned_source_handoff_complete", complete)
    monkeypatch.setattr(context_worker, "owned_annotation_attempt", unexpected_dispatch)
    monkeypatch.setattr(pin.PinOwner, "close", close)
    monkeypatch.setattr(addresses, "register_answer_citations_guarded_at_end", register)
    monkeypatch.setattr(serving_slots.ServingOperationSlot, "release", release)
    return observed


def _exchange(fixture, name, **overrides):
    dependencies = fixture.dependencies | overrides
    status, result, end = journey._exchange(_question(), name, dependencies)
    assert result["request_id"] == name
    assert fixture.slots._active == fixture.slots._answer_active == 0
    assert fixture.transport.live_operations() == ()
    return status, result, end


def _annotation_inventory(world):
    return tuple(
        (owner, vars(owner.builder).copy(), Path(owner.journal_root),
         sha256(owner.plan_bytes).digest())
        for owner in world["owners"]
    )


def _durable_annotation_files(inventory):
    return {
        str(path): sha256(path.read_bytes()).digest()
        for _, _, root, _ in inventory
        for path in (root / context_worker.jobs.JOURNAL_DIR).glob("*")
        if path.is_file()
    }


def _rendered_evidence(gateway):
    request = json.loads(gateway.requests[-1].body)
    return next(
        item["text"] for message in request["input"] for item in message["content"]
        if item.get("text", "").startswith("Evidence:\n")
    )


def test_guarded_answer_selects_request_owned_support_from_its_own_first_hit(
    guarded_support, monkeypatch,
):
    fixture = guarded_support
    observed = _guarded_observations(monkeypatch, fixture)
    inventory = _annotation_inventory(fixture.world)
    before = _durable_annotation_files(inventory)
    assert len(before) == 3
    _prefer_fixture_document(fixture.collaborator, fixture.transport, "Data Titre")
    status, body, end = _exchange(fixture, "support-covered-a")
    assert status == 200 and body["status"] == "answered", body
    admission, owner, result = observed.queries[0]
    assert admission.end is end and owner.state == "CLOSED"
    selected = result.stage.hits[0].hit
    assert selected.chunk_id == fixture.world["chunk_a"].chunk_id
    [(prototype, builder)] = observed.builders
    assert prototype is fixture.world["owners_by_name"]["a"].builder
    assert builder._grants is observed.scopes[0].grants
    assert len(observed.complete) == len(observed.registrations) == 1
    [(journal, plan, job, chunk, member)] = observed.complete
    declaration = fixture.world["owners_by_name"]["a"]
    reference = fixture.fixture["held"].data.membership.references[selected.ordinal]
    assert journal is declaration.journal_root and plan is declaration.plan_bytes
    assert chunk == selected.chunk_id
    assert (job, sha256(plan).hexdigest(), member) == (
        reference.job_id, reference.plan_sha256, reference.member_sha256,
    )
    assert observed.events == ["verified", "pin-closed", "registered", "slot-released"]
    assert fixture.gateway.count(answer_fixture.RESPONSES_PATH) == 1
    block = fixture.world["data_block"]
    pack, registration, request_id = observed.registrations[0]
    excerpt, = pack.excerpts
    original = block.text.encode("utf-8")
    assert excerpt.excerpt_bytes == original and original in fixture.world["raw_a"]
    assert excerpt.anchor == block.anchor and excerpt.block_id == block.block_id
    assert excerpt.revision_id == fixture.world["rev_a"].revision_id
    assert _rendered_evidence(fixture.gateway) == f'Evidence:\n[E1] version "1" {block.text}'
    assert fixture.world["ctx_a"] != block.text
    citation, = body["citations"]
    assert citation["document_revision"] == excerpt.revision_id
    assert type(registration) is addresses.SourceAddressRegistration
    address, = registration.bindings
    assert citation["source_path"] == citation_registry.source_path(address.selector)
    assert address.selector.start == 0 and address.selector.end == len(block.text)
    assert request_id == "support-covered-a"
    assert fixture.registry.remaining == 2

    _prefer_fixture_document(fixture.collaborator, fixture.transport, "Café Titre")
    status, body, second_end = _exchange(fixture, "support-incomplete-b")
    assert status == 200 and body["status"] == "insufficient_evidence", body
    assert body["limitations"] == [packs.INSUFF_SPAN] and body["citations"] == []
    second_admission, second_owner, second_result = observed.queries[-1]
    assert second_admission.end is second_end and end < second_end
    assert second_owner is not owner and second_owner.state == "CLOSED"
    assert second_result.stage.hits[0].hit.chunk_id != selected.chunk_id
    assert len(observed.builders) == len(observed.complete) == 2
    assert observed.builders[1][1] is not builder
    assert len(observed.registrations) == 1
    assert fixture.gateway.count(answer_fixture.RESPONSES_PATH) == 1
    assert fixture.registry.remaining == 2
    assert addresses.read_source_address(fixture.registry, address.revision_id, address.span_id)
    assert _annotation_inventory(fixture.world) == inventory
    for declaration, original, _, _ in inventory:
        assert all(vars(declaration.builder)[key] is value for key, value in original.items())
    assert _durable_annotation_files(inventory) == before
    assert set(fixture.transport.results(OWNER)) == {"support-covered-a", "support-incomplete-b"}


@pytest.mark.parametrize("case", ("missing-declaration", "wrong-row", "wrong-revision"))
def test_guarded_nomination_refusal_keeps_the_fixed_wire_and_empty_registry(
    guarded_support, monkeypatch, case,
):
    fixture = guarded_support
    observed = _guarded_observations(monkeypatch, fixture)
    _prefer_fixture_document(fixture.collaborator, fixture.transport, "Data Titre")
    target, other, tail = fixture.options.declarations
    if case == "missing-declaration":
        declarations = (other, tail)
    elif case == "wrong-row":
        declarations = (replace(target, representation_id=other.representation_id), other, tail)
    else:
        declarations = (replace(target, contributor_ordinals=(other.ordinal,)), other, tail)
    options = replace(fixture.options, declarations=declarations)
    status, body, _ = _exchange(fixture, f"support-{case}", support_plan=options)
    assert status == 500
    assert (body["code"], body["message"]) == ("route-internal", "internal route failure")
    if case == "wrong-revision":
        assert len(observed.complete) == len(observed.builders) == 1
        assert observed.events == ["verified", "pin-closed", "slot-released"]
    else:
        assert not observed.complete and not observed.builders
        assert observed.events == ["pin-closed", "slot-released"]
    assert fixture.gateway.count(answer_fixture.RESPONSES_PATH) == 0
    assert not observed.registrations and fixture.registry.remaining == 3


@pytest.mark.parametrize("field", ("job_id", "plan_sha256", "member_sha256"))
def test_guarded_live_complete_member_must_match_the_retained_reference(
    guarded_support, monkeypatch, field,
):
    fixture = guarded_support
    observed = _guarded_observations(monkeypatch, fixture)
    _prefer_fixture_document(fixture.collaborator, fixture.transport, "Data Titre")
    target = fixture.options.declarations[0]
    real_parse = support.membership._parse_enriched

    def observe_mismatched_reference(data):
        result = real_parse(data)
        reference = result.references[target.ordinal]
        wrong = "0" * 64
        if field == "job_id":
            wrong = "sha256:" + wrong
        assert getattr(reference, field) != wrong
        references = tuple(
            replace(ref, **{field: wrong}) if ref is reference else ref
            for ref in result.references
        )
        return replace(result, references=references)

    # The bounded typed observation differs only at the consuming support seam.
    monkeypatch.setattr(support, "membership",
                        SimpleNamespace(_parse_enriched=observe_mismatched_reference))
    status, body, _ = _exchange(fixture, f"support-mismatched-{field}")
    assert status == 500
    assert (body["code"], body["message"]) == ("route-internal", "internal route failure")
    assert len(observed.complete) == len(observed.builders) == 1
    assert observed.events == ["verified", "pin-closed", "slot-released"]
    assert fixture.gateway.count(answer_fixture.RESPONSES_PATH) == 0
    assert not observed.registrations and fixture.registry.remaining == 3


def test_guarded_required_group_budget_refusal_uses_existing_insufficient_result(
    guarded_support, monkeypatch,
):
    fixture = guarded_support
    observed = _guarded_observations(monkeypatch, fixture)
    _prefer_fixture_document(fixture.collaborator, fixture.transport, "Data Titre")
    status, body, _ = _exchange(fixture, "support-budget", budget=1)
    assert status == 200 and body["status"] == "insufficient_evidence"
    assert body["limitations"] == [packs.INSUFF_EVIDENCE] and body["citations"] == []
    assert len(observed.complete) == len(observed.builders) == 1
    assert observed.events == ["verified", "pin-closed", "slot-released"]
    assert fixture.gateway.count(answer_fixture.RESPONSES_PATH) == 0
    assert not observed.registrations and fixture.registry.remaining == 3


@pytest.mark.parametrize("case", ("withdrawn", "expired"))
def test_guarded_terminal_control_withholds_the_complete_staged_address(
    guarded_support, monkeypatch, case,
):
    fixture = guarded_support
    observed = _guarded_observations(monkeypatch, fixture)
    _prefer_fixture_document(fixture.collaborator, fixture.transport, "Data Titre")
    staged, terminal = [], []
    real_stage = answer_wire.stage_answer_response_wire
    real_recheck = answer_fixture.ppr.PolicyRequestAdmission.recheck
    real_clock = addresses._monotonic
    target = fixture.options.declarations[0]
    membership = next(item for item in fixture.entries if item.revision_id == target.revision_id)
    changed_docs = answer_fixture._policy_documents(
        fixture.entries, withdraw=("a", (membership.revision_id, membership.source_scope_sha256)),
    )
    withdrawal = answer_fixture.encode_policy([answer_fixture.ANSWER_PRINCIPAL], changed_docs)
    assert withdrawal != fixture.payload

    def stage(candidate, ceiling):
        value = real_stage(candidate, ceiling)
        assert observed.queries[-1][1].state == "CLOSED"
        assert fixture.slots._answer_active == 1 and fixture.registry.remaining == 3
        assert type(value) is answer_wire.AnswerWireStaged
        staged.append(json.loads(value.payload))
        return value

    def recheck(record, *, deadline_ms):
        if staged:
            # The transaction already holds this owned registry lock.
            assert fixture.registry._lock.locked() and fixture.registry._entries == {}
            admission = observed.queries[-1][0]
            assert record is admission.operation.admission and record._end is admission.end
            if case == "withdrawn":
                answer_fixture._publish_selection(fixture.root, 2, withdrawal)
            result = real_recheck(record, deadline_ms=deadline_ms)
            terminal.append(result)
            return result
        return real_recheck(record, deadline_ms=deadline_ms)

    def clock():
        if terminal and case == "expired":
            return observed.queries[-1][0].end
        return real_clock()

    monkeypatch.setattr(answer_wire, "stage_answer_response_wire", stage)
    monkeypatch.setattr(answer_fixture.ppr.PolicyRequestAdmission, "recheck", recheck)
    monkeypatch.setattr(addresses, "_monotonic", clock)
    request_id = f"support-{case}"
    status, body, end = _exchange(fixture, request_id)
    assert end is observed.queries[-1][0].end
    if case == "withdrawn":
        assert status == 500 and body["code"] == "route-internal"
        assert terminal == [False]
        assert observed.queries[-1][0].operation.admission._invalid is True
    else:
        assert status == 504 and body["code"] == "deadline-exceeded"
        assert terminal == [True]
    stage_body, = staged
    assert stage_body["request_id"] == request_id and stage_body["status"] == "answered"
    assert len(stage_body["citations"]) == 1
    assert fixture.gateway.count(answer_fixture.RESPONSES_PATH) == 1
    assert observed.events == ["verified", "pin-closed", "registered", "slot-released"]
    pack, result, _ = observed.registrations[0]
    assert type(result) is addresses.SourceAddressRefused
    selector, = pack._registry._pack.selectors
    assert type(addresses.read_source_address(
        fixture.registry, selector.revision_id, citation_registry.span_id(selector)
    )) is addresses.SourceAddressMiss
    assert fixture.registry.remaining == 3


@pytest.mark.parametrize("case", ("foreign-declaration", "duplicate-ordinal", "mixed-owner",
                                  "oversized-inventory", "malformed-ordinal"))
def test_private_support_option_is_bounded_before_ranked_projection(tmp_path, case):
    marker = "sha256:" + "a" * 64
    store, originals = build_store(tmp_path)
    try:
        builder = make_builder(support.records.Registry(tuple(originals), (), ()))
    finally:
        store.close()
    owner = support.esp.OwnerDeclaration(marker, Path("/synthetic"), b"x", builder)
    row = support.PinnedSupportDeclaration(0, marker, marker, "a" * 64, "b" * 64, owner)
    kwargs = dict(
        annotation_owner=None, template_id=TEMPLATE_ID, policy=marker,
        policy_observation=lambda: marker, warning=None, runtime=None,
    )
    if case == "mixed-owner":
        kwargs["annotation_owner"] = owner
        inventory = (row,)
    elif case == "oversized-inventory":
        inventory = (row,) * 4097
    elif case == "malformed-ordinal":
        inventory = (replace(row, ordinal=True),)
    elif case == "duplicate-ordinal":
        inventory = (row, row)
    else:
        inventory = (object(),)
    options = packs.RequestBoundSupport(marker, 1, marker, inventory)
    if case == "mixed-owner":
        assert not packs._admit_support(options, **kwargs)
        return
    end = time.monotonic() + 2.0
    assert packs._admit_request_bound_support(options, end) is None



def _approved_job_inputs(root, world, approved_bundles):
    root.mkdir(mode=0o700)
    references = []
    for name in ("b3", "a", "b0"):
        owner = world["owners_by_name"][name]
        target = world[f"chunk_{name}"]
        bundle = approved_bundles[target.revision_id]
        plan = json.loads(owner.plan_bytes)
        folder = root / name
        plan_path = _write_private(folder, "plan.json", owner.plan_bytes)
        legacy = root / f"legacy-{name}"
        doc = _declaration_doc(
            config=str(legacy / "config.json"),
            paths=dict(original=str(legacy / "original"), bundle=str(legacy / "bundle"),
                       output=str(legacy / "output"), journal=str(owner.journal_root),
                       plan=plan_path),
            bundle=bundle, parent_view=plan["parent_view_fingerprint"],
            target=target.chunk_id, policy=answer_fixture.v2.POLICY,
            grants=GRANTS_OK.model_dump(mode="json"),
        )
        path = _write_private(folder, "declaration.json", _declaration_bytes(doc))
        stat = owner.journal_root.stat()
        references.append(job_inputs.ApprovedServingJobInput(
            path, context_worker.jobs.make_spec(owner.plan_bytes).job_id, target.chunk_id,
            bundle, sha256(owner.plan_bytes).hexdigest(), owner.builder._model,
            owner.builder._sampling.max_output_tokens, str(owner.journal_root),
            (stat.st_dev, stat.st_ino),
        ))
    return tuple(references)


@pytest.fixture
def checked_support(request, monkeypatch, tmp_path, operator_declaration, app_data):  # noqa: F811
    approved_bundles = {}
    real_publish = ingestion_store.publish

    def approve_fixture_bundle(originals, derived, metadata, members):
        bundle = real_publish(originals, derived, metadata, members)
        approved_bundles[json.loads(metadata)["revision_id"]] = bundle
        return bundle

    # The fixture producer supplies the bundle identities before retained startup.
    with monkeypatch.context() as producer:
        producer.setattr(ingestion_store, "publish", approve_fixture_bundle)
        fixture = request.getfixturevalue("guarded_support")
    world = fixture.world
    assert set(approved_bundles) == {world["rev_a"].revision_id, world["rev_b"].revision_id}
    references = _approved_job_inputs(tmp_path / "approved-jobs", world, approved_bundles)
    batch_bytes = batch_fixture._wire(batch_fixture._document(references))
    batch_path = batch_fixture._leaf(tmp_path, batch_bytes)
    approved_digest = sha256(batch_bytes).hexdigest()
    snapshot_id = fixture.fixture["final"]
    generation = fixture.fixture["held"].pointer.generation
    operator_declaration.update(
        policy_root=str(fixture.root), expected_snapshot_id=snapshot_id,
        expected_generation=generation,
    )
    app_data["serving_store_roots"] = dict(
        originals=str(world["store_root"]), derived=str(world["derived_root"]),
        snapshots=str(fixture.fixture["root"]),
    )
    paths = _write_files(tmp_path / "approved-serving", operator_declaration, app_data)
    preparation_end = time.monotonic() + 10.0
    resources = operator_resources.prepare_serving_operator_resources(
        *paths, startup_end=preparation_end,
    )
    approved = batch_file.read_approved_serving_job_batch(
        batch_path, approved_digest, preparation_end,
    )
    assert approved == references and resources.prepared.startup_end is preparation_end
    inventory = job_inputs.prepare_serving_job_inventory(
        resources.prepared, approved, grants=GRANTS_OK, restrictions=None,
        template_id=TEMPLATE_ID, policy=answer_fixture.v2.POLICY, runtime=None,
    )
    assert inventory.end is preparation_end
    assert (inventory.snapshot_id, inventory.generation) == (snapshot_id, generation)
    assert tuple(owner.chunk_id for owner in inventory.owners) == tuple(
        row.chunk_id for row in references
    )
    fixture.slots = resources.slots
    fixture.dependencies.update(reader=resources.reader, slots=resources.slots,
                                owners=inventory.owners, support_plan=inventory)
    fixture.inventory = inventory
    job_files = tuple(
        leaf for row in approved for leaf in (
            Path(row.declaration_path), Path(row.declaration_path).with_name("plan.json"),
        )
    )
    fixture.sources = (Path(batch_path), *(Path(path) for path in paths), *job_files)
    fixture.batch_digest = approved_digest
    return fixture


def test_connected_checked_inventory_uses_current_first_hit_and_request_end(
    checked_support, monkeypatch,
):
    fixture = checked_support
    inventory = fixture.inventory
    prototypes = _annotation_inventory({"owners": inventory.owners})
    durable_before = _durable_annotation_files(prototypes)
    assert len(durable_before) == 3
    checked_before = {path: path.read_bytes() for path in fixture.sources}
    assert sha256(checked_before[fixture.sources[0]]).hexdigest() == fixture.batch_digest
    observed = _guarded_observations(monkeypatch, fixture)
    real_bind = packs._bind_serving_support
    binds = []

    def bind(owners, pointer, source, hit, scope_sha256, end):
        admission, pin_owner, _ = observed.queries[-1]
        assert pointer is pin_owner.value.pointer and end is admission.end
        assert (pointer.snapshot_id, pointer.generation) == (
            inventory.snapshot_id, inventory.generation,
        )
        assert source.catalog_id == fixture.fixture["catalog_id"]
        result = real_bind(owners, pointer, source, hit, scope_sha256, end)
        row, = result.values()
        assert owners[hit.chunk_id] is row.annotation_owner
        assert row.annotation_owner is next(
            approval for approval in inventory.owners if approval.chunk_id == hit.chunk_id
        )
        assert (row.ordinal, row.revision_id, row.chunk_id, row.representation_id,
                row.scope_sha256) == (hit.ordinal, hit.revision_id, hit.chunk_id,
                                      hit.representation_id, scope_sha256)
        binds.append((row, end))
        return result

    monkeypatch.setattr(packs, "_bind_serving_support", bind)
    remaining = inventory.end - time.monotonic()
    if remaining > 0:
        time.sleep(remaining)
    assert inventory.end <= time.monotonic()

    _prefer_fixture_document(fixture.collaborator, fixture.transport, "Data Titre")
    status, body, first_end = _exchange(fixture, "checked-support-a")
    assert status == 200 and body["status"] == "answered"
    first, cutoff = binds[0]
    assert cutoff is first_end and first_end > inventory.end
    assert first.chunk_id == fixture.world["chunk_a"].chunk_id
    assert first.contributor_ordinals == ()
    assert len(observed.complete) == len(observed.builders) == len(observed.registrations) == 1
    assert len(observed.scopes) == 1 and observed.scopes[0].end is first_end
    assert observed.builders[0][0] is first.annotation_owner.builder
    pack, registration, name = observed.registrations[0]
    assert name == "checked-support-a"
    excerpt, = pack.excerpts
    block = fixture.world["data_block"]
    original = block.text.encode()
    assert excerpt.excerpt_bytes == original and original in fixture.world["raw_a"]
    assert (excerpt.block_id, excerpt.anchor) == (block.block_id, block.anchor)
    assert _rendered_evidence(fixture.gateway) == f'Evidence:\n[E1] version "1" {block.text}'
    citation, = body["citations"]
    address, = registration.bindings
    assert citation["document_revision"] == fixture.world["rev_a"].revision_id
    assert citation["source_path"] == citation_registry.source_path(address.selector)
    assert observed.events == ["verified", "pin-closed", "registered", "slot-released"]

    _prefer_fixture_document(fixture.collaborator, fixture.transport, "Café Titre")
    status, body, second_end = _exchange(fixture, "checked-support-b")
    assert status == 200 and body["status"] == "insufficient_evidence"
    assert body["limitations"] == [packs.INSUFF_SPAN] and body["citations"] == []
    second, cutoff = binds[1]
    assert cutoff is second_end and first_end < second_end
    assert second.chunk_id != first.chunk_id and len(second.contributor_ordinals) == 1
    assert second.contributor_ordinals[0] != second.ordinal
    assert len(observed.complete) == len(observed.builders) == len(observed.scopes) == 2
    assert observed.scopes[1].end is second_end
    pairs = zip((first, second), observed.complete, strict=True)
    for row, (journal, plan, job, chunk, member) in pairs:
        reference = fixture.fixture["held"].data.membership.references[row.ordinal]
        assert journal is row.annotation_owner.journal_root
        assert plan is row.annotation_owner.plan_bytes
        assert chunk == row.chunk_id and (job, sha256(plan).hexdigest(), member) == (
            reference.job_id, reference.plan_sha256, reference.member_sha256,
        )
    assert observed.events[-3:] == ["verified", "pin-closed", "slot-released"]
    assert len(observed.registrations) == fixture.gateway.count(answer_fixture.RESPONSES_PATH) == 1
    assert fixture.registry.remaining == 2 and inventory.end < time.monotonic()
    assert _durable_annotation_files(prototypes) == durable_before
    assert all(all(vars(owner.builder)[key] is value for key, value in before.items())
               for owner, before, _, _ in prototypes)
    assert {path: path.read_bytes() for path in fixture.sources} == checked_before


@pytest.mark.parametrize("case", (
    "wrong-snapshot", "foreign-tuple", "partial-inventory", "uninitialized-end",
    "mixed-owner", "duplicate-owner", "different-job", "foreign-policy", "wrong-member",
    "over-limit-nomination",
))
def test_connected_checked_inventory_refusals_precede_release(checked_support, monkeypatch, case):
    fixture = checked_support
    inventory = fixture.inventory
    observed = _guarded_observations(monkeypatch, fixture)
    overrides = {}
    target_title = "Data Titre"
    if case == "wrong-snapshot":
        overrides["support_plan"] = replace(inventory, snapshot_id="sha256:" + "a" * 64)
    elif case == "foreign-tuple":
        equal_owners = tuple(owner for owner in inventory.owners)
        assert equal_owners == inventory.owners and equal_owners is not inventory.owners
        overrides["owners"] = equal_owners
    elif case == "partial-inventory":
        incomplete = replace(inventory, owners=inventory.owners[:-1])
        overrides.update(support_plan=incomplete, owners=incomplete.owners)
    elif case == "uninitialized-end":
        incomplete = replace(inventory)
        object.__delattr__(incomplete, "end")
        overrides["support_plan"] = incomplete
    elif case == "mixed-owner":
        overrides["annotation_owner"] = inventory.owners[0]
    elif case in ("duplicate-owner", "different-job"):
        first, second, third = inventory.owners
        other = (first if case == "duplicate-owner"
                 else replace(second, journal_root=first.journal_root, plan_bytes=first.plan_bytes))
        mismatched = replace(inventory, owners=(first, other, third))
        overrides.update(support_plan=mismatched, owners=mismatched.owners)
    elif case == "foreign-policy":
        overrides["policy"] = "sha256:" + "a" * 64
    elif case == "wrong-member":
        real_parse = support.membership._parse_enriched
        ordinal = fixture.fixture["rows"]["a"]["ordinal"]

        def observe_other_member(data):
            value = real_parse(data)
            reference = value.references[ordinal]
            changed = replace(reference, member_sha256="a" * 64)
            assert changed.member_sha256 != reference.member_sha256
            return replace(value, references=tuple(
                changed if ref is reference else ref for ref in value.references
            ))

        monkeypatch.setattr(support, "membership",
                            SimpleNamespace(_parse_enriched=observe_other_member))
    else:
        # The bounded limit control has one genuinely eligible contributor.
        target_title = "Café Titre"
        monkeypatch.setattr(packs, "_MAX_SUPPORT_CONTRIBUTORS", 0)

    def no_stage(*args, **kwargs):
        pytest.fail("the bounded inventory refusal reached strict answer staging")

    monkeypatch.setattr(answer_wire, "stage_answer_response_wire", no_stage)
    _prefer_fixture_document(fixture.collaborator, fixture.transport, target_title)
    status, body, _ = _exchange(fixture, f"checked-{case}", **overrides)
    assert status == 500
    assert (body["code"], body["message"]) == ("route-internal", "internal route failure")
    assert observed.events[-1] == "slot-released"
    if case == "wrong-member":
        assert len(observed.complete) == len(observed.builders) == 1
    else:
        assert observed.complete == observed.builders == []
    if case == "over-limit-nomination":
        assert len(observed.queries) == 1
        _, _, result = observed.queries[0]
        assert result.stage.hits[0].hit.chunk_id in (
            fixture.world["chunk_b0"].chunk_id, fixture.world["chunk_b3"].chunk_id,
        )
    elif case != "wrong-member":
        assert observed.queries == []
    assert observed.registrations == [] and fixture.registry.remaining == 3
    assert fixture.gateway.count(answer_fixture.RESPONSES_PATH) == 0


@pytest.mark.parametrize("case", ("unready", "full-slot"))
def test_connected_checked_inventory_preserves_earlier_route_refusals(
    checked_support, monkeypatch, case,
):
    fixture = checked_support
    dependencies = fixture.dependencies | {
        "support_plan": replace(fixture.inventory, snapshot_id="sha256:" + "a" * 64),
    }

    def no_owner(*args, **kwargs):
        pytest.fail("the earlier route refusal reached the admitted answer owner")

    monkeypatch.setattr(answer_owner, "_execute_admitted_online_answer_owner", no_owner)
    with ExitStack() as cleanup:
        if case == "unready":
            dependencies["snapshot"] = None
            expected = (503, "profile-unavailable")
        else:
            owner, peer, handoff, _ = serving_answer_fixture._owned_answer_input(
                dependencies["reader"], time.monotonic() + 28.0,
            )
            cleanup.enter_context(owner)
            cleanup.enter_context(peer)
            slot = serving_slots.admit_serving_operation(handoff.route_admission, fixture.slots)
            assert type(slot) is serving_slots.ServingOperationSlot
            cleanup.callback(slot.release)
            monkeypatch.setitem(connection_fixture._PHRASES, 429, "Too Many Requests")
            expected = (429, "capacity-exhausted")
        status, body, _ = journey._exchange(_question(), f"checked-{case}", dependencies)
        assert (status, body["code"]) == expected

    assert fixture.slots._active == fixture.slots._answer_active == 0
    assert fixture.registry.remaining == 3 and fixture.transport.live_operations() == ()
    assert fixture.gateway.count(answer_fixture.RESPONSES_PATH) == 0
