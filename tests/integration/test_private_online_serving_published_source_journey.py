"""A delivered answer citation followed through the connected source routes."""

from dataclasses import replace
from hashlib import sha256
import json
import time

import test_private_online_answer_route as answer_fixture
import test_private_online_serving_connection as connection_fixture
from test_evidence_original_support import support_world  # noqa: F401
from test_parent_request_seam_composition import GRANTS_OK, TEMPLATE_ID
from test_private_evidence_retained_fixture import retained_proof_world  # noqa: F401
from test_rerank_normal_composition import OWNER

from slaif_raggedized_helper import (
    private_online_historical_source_owner as historical_owner,
    private_online_http_response as http_response,
    private_online_revision_binding as revision_binding,
    private_online_revision_metadata as revision_metadata,
    private_online_serving_answer as serving_answer,
    private_online_serving_slots as serving_slots,
    private_online_source_address as source_address,
    private_source_read as source_read,
    raw_snapshot_catalog as catalog,
    raw_snapshot_pin as pin,
)


SOURCE_SUPPLIED = b"synthetic-supp-bytes-" + b"b" * 22
DENIED_SUPPLIED = b"synthetic-supp-bytes-" + b"c" * 22
SOURCE_PRINCIPAL = "journey-source"
SOURCE_OPERATIONS = ("sources:read",)


def _get(target, supplied):
    return connection_fixture._raw_head("GET", target, [
        (b"Host", b"synthetic-014"),
        (b"Authorization", b"Bearer " + supplied),
    ])


def _exchange(raw, request_id, dependencies):
    end = time.monotonic() + 28.0
    owner, peer = connection_fixture._pair()
    with owner, peer:
        owner.settimeout(1.25)
        peer.sendall(raw)
        outcome = connection_fixture._call(owner, end, request_id, **dependencies)
        assert outcome.kind == connection_fixture.conn.KIND_COMPLETE
        assert outcome.reason is None
        assert owner.fileno() == -1
        wire = connection_fixture._read_all(peer)
    head, body = wire.split(b"\r\n\r\n", 1)
    status = int(head.split(b" ", 2)[1])
    expected_head = connection_fixture._head_bytes(status, http_response.CONTENT_JSON, len(body))
    assert wire == expected_head + body
    return status, json.loads(body), end


def test_delivered_citation_reaches_revision_and_literal_retained_span(
    retained_proof_world, tmp_path, monkeypatch, server,  # noqa: F811
):
    fixture = retained_proof_world
    world = fixture["world"]
    entries = fixture["owner"].value.data.membership.entries
    fixture["owner"].close()
    documents = answer_fixture._policy_documents(entries)
    policy_root, payload = answer_fixture._install_policy(tmp_path, "journey-policy", [
        answer_fixture.ANSWER_PRINCIPAL,
        ("journey-denied", sha256(DENIED_SUPPLIED).digest(), SOURCE_OPERATIONS,
         ("ctx",), ("2",), ("internal",)),
        (SOURCE_PRINCIPAL, sha256(SOURCE_SUPPLIED).digest(), SOURCE_OPERATIONS,
         ("ctx",), ("1",), ("internal",)),
    ], documents)
    answer_fixture._publish_selection(policy_root, 1, payload)
    reader = answer_fixture._reader(policy_root)

    revisions = {world[name].revision_id: world[name] for name in ("rev_a", "rev_b")}
    inventory = {entry.revision_id for entry in entries}
    assert inventory == revisions.keys()
    preparation_end = time.monotonic() + 20.0
    revision_bindings = {
        revision_id: revision_binding._prepare_revision_binding_fixed_end(
            str(world["store_root"]), revision_id,
            read_cap=revisions[revision_id].source.size, end=preparation_end,
        )
        for revision_id in sorted(inventory)
    }
    registry = source_address.SourceAddressOwner(2)
    slots = serving_slots.ServingOperationSlots(2, 1)
    assert registry.remaining == 2
    gateway, generator, _, _ = answer_fixture._generator(
        server, answer_fixture.ANSWERED_JSON, answer_fixture.RENDER_CAPACITY,
    )
    transport, client, composition = answer_fixture._fresh_rerank(
        tmp_path, "journey", fixture["composition"].definition, fixture["composition"].runtime,
    )
    try:
        plan = answer_fixture.eos.SupportPlan(
            support=world["support_b3"], neighbors=(world["chunk_b0"],),
            links=(world["link_b3"],), expansion_reason=answer_fixture.REASON_EXPANSION,
        )
        dependencies = dict(
            reader=reader, slots=slots, revision_bindings=revision_bindings, address_owner=registry,
            originals=world["store"], derived=world["derived"], store_root=str(fixture["root"]),
            encoder=fixture["encoder"], composition=composition,
            expected_snapshot_id=fixture["final"], expected_generation=2,
            owners=world["owners"], grants=GRANTS_OK, template_id=TEMPLATE_ID,
            policy=answer_fixture.v2.POLICY, policy_observation=lambda: answer_fixture.v2.POLICY,
            count=1, budget=10000, count_sequence=answer_fixture._character_count,
            generator=generator, output_reserve=16, deadline_seconds=answer_fixture.DEADLINE,
            support_plan=plan, annotation_owner=world["owners_by_name"]["b3"],
            byte_ceiling=answer_fixture.BYTE_CEILING, body_cap_bytes=answer_fixture.BYTE_CEILING,
            max_result_count=answer_fixture.MAX_RESULT_COUNT,
            supported_retrieval_modes=answer_fixture.MODES,
            supported_response_languages=answer_fixture.LANGUAGES,
            selection=connection_fixture._selection(snapshot_id=fixture["final"], policy_epoch=1),
            snapshot=connection_fixture._snapshot_observation(
                snapshot_id=fixture["final"], policy_epoch=1,
            ),
            gateway=replace(connection_fixture._ready_gateway(), policy_epoch=1),
            profile=replace(connection_fixture._ready_profile(), epoch=1),
        )
        registered = []
        real_answer = serving_answer.execute_online_serving_answer
        real_register = source_address.register_answer_citations_guarded_at_end

        def observe_answer(handoff, **kwargs):
            admission = handoff.route_admission
            # The retained fixture's trusted builders use the actual checked grants.
            with monkeypatch.context() as support:
                answer_fixture._bind_support_authority(support, world["owners"], admission)
                kwargs["grants"] = admission.operation.admission.grants
                return real_answer(handoff, **kwargs)

        def observe_registration(owner, answer, pack, request_id, route, operation, policy,
                                 citation_ids, end):
            before = owner.remaining
            result = real_register(owner, answer, pack, request_id, route, operation, policy,
                                   citation_ids, end)
            registered.append(
                (owner, request_id, route.end, end, before, slots._answer_active, result),
            )
            return result

        monkeypatch.setattr(serving_answer, "execute_online_serving_answer", observe_answer)
        monkeypatch.setattr(
            source_address, "register_answer_citations_guarded_at_end", observe_registration,
        )
        question = json.dumps(answer_fixture._answer_doc()).encode()
        head = connection_fixture._raw_head("POST", "/v1/answer", [
            (b"Host", b"synthetic-014"),
            (b"Authorization", b"Bearer " + answer_fixture.SUPPLIED),
            (b"Content-Length", str(len(question)).encode()),
        ])
        answer_id = answer_fixture.REQUEST_ID
        status, answer, answer_end = _exchange(head + question, answer_id, dependencies)
        assert status == 200 and answer["status"] == "answered", answer
        assert answer["request_id"] == answer_id and answer["snapshot_id"] == fixture["final"]
        assert answer["answer"] == "synthetic answer"
        citation, = answer["citations"]
        assert citation["id"] == "E1"
        revision_id = citation["document_revision"]
        target = citation["source_path"]
        assert target.rsplit("/", 2)[:2] == [f"/v1/sources/{revision_id}", "spans"]
        span_id = target.rsplit("/", 1)[1]
        registration, = registered
        (actual_owner, request_id, admitted_end, registered_end,
         remaining, active, result) = registration
        assert actual_owner is registry and request_id == answer_id
        assert admitted_end is registered_end is answer_end
        assert (remaining, active) == (2, 1)
        assert type(result) is source_address.SourceAddressRegistration
        address, = result.bindings
        assert source_address.read_source_address(registry, revision_id, span_id) is address
        assert registry.remaining == 1
        assert gateway.count(answer_fixture.RESPONSES_PATH) == 1
        assert set(transport.results(OWNER)) == {composition.request_id}
        assert transport.live_operations() == ()
        assert slots._active == slots._answer_active == 0

        _assert_source_reads(monkeypatch, dependencies, world, fixture["final"],
                             citation, address, answer_end)
        assert gateway.count(answer_fixture.RESPONSES_PATH) == 1
        assert registry.remaining == 1
        assert slots._active == slots._answer_active == 0
    finally:
        client.close()
        transport.close()


def _assert_source_reads(
    monkeypatch, dependencies, world, snapshot_id, citation, address, answer_end,
):
    reader = dependencies["reader"]
    registry = dependencies["address_owner"]
    revision_id = citation["document_revision"]
    target = citation["source_path"]
    expected_binding = dependencies["revision_bindings"][revision_id]
    authorized, metadata_releases, span_releases, catalog_reads, pin_closes = [], [], [], [], []
    captures = []
    real_capture = reader.capture
    real_authorize = source_read._authorize_source_read_fixed_end
    real_metadata_release = revision_metadata._terminal_revision_metadata_release
    real_span_release = historical_owner._terminal_historical_source_release
    real_catalog = catalog.load_historical_source_catalog
    real_close = pin.SourceOnlyPinOwner.close

    def capture(*, deadline_ms):
        captures.append(deadline_ms)
        return real_capture(deadline_ms=deadline_ms)

    def authorize(policy_reader, supplied, **kwargs):
        record = real_authorize(policy_reader, supplied, **kwargs)
        authorized.append((policy_reader, kwargs["end"], record))
        return record

    def release_metadata(authorization, end, binding, revision, scope):
        real_metadata_release(authorization, end, binding, revision, scope)
        metadata_releases.append((authorization, end, binding))

    def release_span(admission, authorization, end):
        real_span_release(admission, authorization, end)
        span_releases.append((admission, authorization, end, len(pin_closes)))

    def load_catalog(owner, originals, derived, root, *, deadline_ms):
        result = real_catalog(owner, originals, derived, root, deadline_ms=deadline_ms)
        catalog_reads.append((owner, owner.state, result.snapshot_id, result.catalog_id))
        return result

    def close_pin(owner):
        before = owner.state
        real_close(owner)
        pin_closes.append((owner, before, owner.state))

    monkeypatch.setattr(reader, "capture", capture)
    monkeypatch.setattr(source_read, "_authorize_source_read_fixed_end", authorize)
    monkeypatch.setattr(revision_metadata, "_terminal_revision_metadata_release", release_metadata)
    monkeypatch.setattr(historical_owner, "_terminal_historical_source_release", release_span)
    monkeypatch.setattr(catalog, "load_historical_source_catalog", load_catalog)
    monkeypatch.setattr(pin.SourceOnlyPinOwner, "close", close_pin)

    metadata_id, span_request_id = "journey-revision", "journey-span"
    status, metadata, metadata_end = _exchange(
        _get(f"/v1/sources/{revision_id}", SOURCE_SUPPLIED), metadata_id, dependencies,
    )
    assert status == 200, metadata
    assert metadata == {
        "request_id": metadata_id, "document_id": citation["document_id"],
        "revision_id": revision_id, "media_type": world["rev_b"].source.media_type,
    }
    assert not catalog_reads and not pin_closes

    status, span, span_end = _exchange(_get(target, SOURCE_SUPPLIED), span_request_id, dependencies)
    assert status == 200, span
    assert answer_end < metadata_end < span_end
    assert len(captures) == len(authorized) == 2
    metadata_observation, span_observation = authorized
    meta_reader, meta_end, meta_authority = metadata_observation
    span_reader, original_span_end, span_authority = span_observation
    assert meta_reader is span_reader is reader
    assert meta_end is meta_authority._end is metadata_end
    assert original_span_end is span_authority._end is span_end
    assert meta_authority is not span_authority
    for authority in (meta_authority, span_authority):
        assert authority.principal_id == SOURCE_PRINCIPAL
        assert authority.operations == SOURCE_OPERATIONS
        assert authority.revision_id == revision_id and authority._invalid is False
    assert metadata_releases == [(meta_authority, metadata_end, expected_binding)]
    (admission, released_authority, released_end, closed_pins), = span_releases
    assert released_authority is admission.authorization is span_authority
    assert released_end is span_end and closed_pins == 1
    assert admission.selector is address.selector
    (historical_pin, state, observed_snapshot, observed_catalog), = catalog_reads
    assert state == "ACTIVE"
    assert (observed_snapshot, observed_catalog) == (snapshot_id, address.catalog_id)
    assert pin_closes == [(historical_pin, "ACTIVE", "CLOSED")]
    assert historical_pin.state == "CLOSED"

    source_span, = citation["source_spans"]
    blocks = {world[name].block_id: world[name] for name in ("ml_block", "alpha_block")}
    block = blocks[source_span["block_id"]]
    excerpt = block.text[source_span["start"]:source_span["end"]]
    assert excerpt and excerpt.encode() in world["raw_b"]
    assert span == {
        "request_id": span_request_id, "snapshot_id": snapshot_id,
        "document_id": citation["document_id"], "revision_id": revision_id,
        "excerpt": excerpt, "source_span": {**source_span, "anchor": block.anchor},
    }

    unknown = target[:-1] + ("1" if target.endswith("0") else "0")
    status, miss, _ = _exchange(_get(unknown, SOURCE_SUPPLIED), "journey-miss", dependencies)
    assert status == 404
    assert len(captures) == 2
    status, denied, _ = _exchange(_get(target, DENIED_SUPPLIED), "journey-denied", dependencies)
    assert status == 404
    expected_refusal = {"code": "source-unavailable", "message": "resource unavailable"}
    assert miss == {**expected_refusal, "request_id": "journey-miss"}
    assert denied == {**expected_refusal, "request_id": "journey-denied"}
    assert len(captures) == 3 and len(authorized) == 2
    assert len(catalog_reads) == len(pin_closes) == len(span_releases) == 1
    assert source_address.read_source_address(registry, revision_id, address.span_id) is address
