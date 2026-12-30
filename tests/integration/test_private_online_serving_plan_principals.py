"""The checked serial answer listener keeps identical questions principal-scoped."""

from functools import wraps
from hashlib import sha256
import json
import signal
import socket
import time

import pytest

from slaif_raggedized_helper import private_online_query_authority as authority
from slaif_raggedized_helper import private_online_serving_slots as serving_slots
from slaif_raggedized_helper import private_online_serving_supply_release as supply_release

import test_private_online_serving_plan_answer as answer
from test_private_online_serving_plan_answer import (  # noqa: F401
    answer_plan,
    declaration,
    retained_proof_world,
    short_titled_product,
    support_world,
)
from test_rerank_normal_composition import OWNER

checked = answer.checked
route_fixture = checked.answer_fixture
connection = checked.connection
_NARROW_INPUT = b"synthetic-supp-bytes-" + b"b" * 22
_NARROW_ID = "plan-narrow"
_PRINCIPAL_IDS = (route_fixture.ANSWER_PRINCIPAL[0], _NARROW_ID)


@pytest.fixture
def scoped_plan(request, monkeypatch):
    def install_policy(tmp_path, entries):
        root, payload = route_fixture._install_policy(
            tmp_path, "principals-policy",
            [
                route_fixture.ANSWER_PRINCIPAL,
                (_NARROW_ID, sha256(_NARROW_INPUT).digest(), route_fixture.FULL_OPERATIONS,
                 ("ctx",), ("2",), ("internal",)),
            ],
            route_fixture._policy_documents(entries),
        )
        route_fixture._publish_selection(root, 1, payload)
        return root, payload, route_fixture._reader(root)

    with monkeypatch.context() as setup:
        setup.setattr(checked.source_fixture, "_policy", install_policy)
        return request.getfixturevalue("answer_plan")


def _request(supplied, body):
    return checked.entry_fixture._raw_head(
        "POST", "/v1/answer",
        [(b"Host", b"synthetic-014"), (b"Authorization", b"Bearer " + supplied),
         (b"Content-Length", str(len(body)).encode("ascii"))],
    ) + body


def _observe(function):
    # The serving lifetime projects ordinary exceptions into fixed outcomes.
    # An observer assertion remains a test failure with its own location.
    @wraps(function)
    def checked_observation(*args, **kwargs):
        try:
            return function(*args, **kwargs)
        except AssertionError as error:
            pytest.fail(f"{function.__name__}: {error}")

    return checked_observation


def test_checked_serial_answer_keeps_identical_questions_principal_scoped(scoped_plan, monkeypatch):
    fixture = scoped_plan
    startup_end = time.monotonic() + 28.0
    supply = answer._prepare(fixture, monkeypatch, startup_end)
    resources = supply.prepared.resources
    inventory = supply.prepared.inventory
    startup = resources.startup_resources.resources
    slots = resources.slots
    holders = (supply.search_store_custody, supply.answer_store_custody, supply.span_store_custody)
    transport = fixture.retained["transport"]
    collaborator = fixture.retained["collaborator"]
    answer.support._prefer_fixture_document(collaborator, transport, "Data Titre")
    prior_results = set(transport.results(OWNER))
    prior_starts = len(collaborator.starts)

    document = route_fixture._answer_doc()
    body = json.dumps(document, ensure_ascii=False).encode("utf-8")
    requests = [_request(supplied, body) for supplied in (route_fixture.SUPPLIED, _NARROW_INPUT)]
    assert requests[0] != requests[1]
    assert all(raw.split(b"\r\n\r\n", 1)[1] == body for raw in requests)
    question_sha256 = sha256(document["question"].encode("utf-8")).hexdigest()
    dispositions = [signal.getsignal(number) for number in checked._SIGNALS]
    listeners, peers, responses, accepted, stops = [], [], [], [], []
    queries, observations, pairs, reads, slot_releases, released = [], [], [], [], [], []

    bootstrap = checked.launch.process.pol.bootstrap_private_listener
    turn = checked.entry_fixture.turn.serve_private_serving_turn
    connect = connection.serve_online_serving_connection
    acquire = checked.stores.ExistingStorePair.acquire
    query_request = answer.support.answer_owner.query_request
    query = query_request._execute_admitted_online_query_route
    verify_original = answer.support.support.verify_original_read
    observe_authority = authority._authority_observation
    release_slot = serving_slots.ServingOperationSlot.release
    release_owner = supply_release._release_owner

    def send(listener, index):
        peer = fixture.cleanup.enter_context(socket.create_connection(listener.getsockname(), 2))
        peers.append(peer)
        peer.sendall(requests[index])

    @_observe
    def observe_listener(*args):
        listener = bootstrap(*args)
        fixture.cleanup.callback(listener.close)
        listeners.append(listener)
        host, port = listener.getsockname()
        assert host == "127.0.0.1" and port > 0
        send(listener, 0)
        return listener

    @_observe
    def observe_connection(stream, **kwargs):
        assert kwargs["owners"] is inventory.owners
        assert kwargs["composition"].client is supply.startup_rerank.client
        assert kwargs["selection"].policy_epoch == kwargs["snapshot"].policy_epoch == 1
        accepted.append((stream, kwargs["request_id"], kwargs["end"], kwargs["address_owner"]))
        return connect(stream, **kwargs)

    @_observe
    def observe_turn(listener, **kwargs):
        assert listeners == [listener]
        outcome = turn(listener, **kwargs)
        assert outcome.connection.kind == connection.KIND_COMPLETE
        assert slots._active == slots._answer_active == 0
        assert slots._principals == {} and slots._live == set()
        assert all(holder.pair is None and not holder._reservation.locked() for holder in holders)
        responses.append(checked.source_fixture._response(peers[-1], 200))
        assert len(fixture.gateway_server.requests) == len(collaborator.starts) - prior_starts == 1
        if len(responses) == 1:
            assert responses[0]["status"] == "answered"
            send(listener, 1)
        else:
            assert len(responses) == 2
            signal.raise_signal(signal.SIGTERM)
            stops.append(outcome)
        return outcome

    @_observe
    def observe_acquire(pair, originals, derived):
        expected_end = startup_end if not pairs else accepted[-1][2]
        assert pair.end is expected_end
        pairs.append(pair)
        return acquire(pair, originals, derived)

    @_observe
    def observe_query(admission, owner, *args, **kwargs):
        _, request_id, end, _ = accepted[-1]
        record = admission.operation.admission
        principal = _PRINCIPAL_IDS[len(queries)]
        assert record.principal_id == principal
        assert set(route_fixture.ANSWER_OPERATIONS) <= set(record.operations)
        assert record.selection.generation == 1
        assert admission.end is record._end is pairs[-1].end is end
        assert admission.request_id == kwargs["composition"].request_id == request_id
        assert admission.request.question.encode("utf-8") == document["question"].encode("utf-8")
        assert slots._active == slots._answer_active == 1
        assert slots._principals == {principal: 1} and len(slots._live) == 1
        assert owner.state == "ACTIVE"
        result = query(admission, owner, *args, **kwargs)
        queries.append((record, owner, result))
        return result

    @_observe
    def observe_current(admission, owner, query_admission, boundary, restrictions, digest):
        result = observe_authority(
            admission, owner, query_admission, boundary, restrictions, digest,
        )
        assert query_admission.question_sha256 == digest == question_sha256
        assert admission._end is accepted[-1][2]
        observations.append((admission, result))
        return result

    @_observe
    def observe_original(originals, revision, *, end):
        _, request_id, operation_end, _ = accepted[-1]
        assert end is operation_end and originals is pairs[-1].original
        original = verify_original(originals, revision, end=end)
        reads.append((request_id, revision, original))
        return original

    @_observe
    def observe_slot_release(slot):
        try:
            _, request_id, end, _ = accepted[-1]
            assert pairs[-1].end is end
            checked._assert_pair_closed(pairs[-1])
            assert slot in slots._live and slots._answer_active == 1
            slot_releases.append((request_id, slot))
        finally:
            release_slot(slot)

    def observe_release(owner):
        stopped = len(stops) == 1
        closed = len(listeners) == 1 and listeners[0].fileno() == -1 and all(
            stream.fileno() == -1 for stream, _, _, _ in accepted
        )
        released.append((owner, stopped, closed))
        return release_owner(owner)

    monkeypatch.setattr(checked.launch.process.pol, "bootstrap_private_listener", observe_listener)
    monkeypatch.setattr(checked.entry_fixture.turn, "serve_private_serving_turn", observe_turn)
    monkeypatch.setattr(connection, "serve_online_serving_connection", observe_connection)
    monkeypatch.setattr(checked.stores.ExistingStorePair, "acquire", observe_acquire)
    monkeypatch.setattr(query_request, "_execute_admitted_online_query_route", observe_query)
    monkeypatch.setattr(authority, "_authority_observation", observe_current)
    monkeypatch.setattr(answer.support.support, "verify_original_read", observe_original)
    monkeypatch.setattr(serving_slots.ServingOperationSlot, "release", observe_slot_release)
    monkeypatch.setattr(supply_release, "_release_owner", observe_release)

    assert answer.lifetime.run_and_release_serving_supply(supply) is (
        answer.lifetime.ServingSupplyLifetimeOutcome.CLEAN_STOP
    )
    (_, first_id, first_end, registry), (_, second_id, second_end, second_registry) = accepted
    assert first_id != second_id and startup_end is not first_end and first_end < second_end
    assert registry is second_registry
    assert slots._total == 2 and slots._per_principal == serving_slots.ANSWER_LIMIT == 1
    (first_release, first_slot), (second_release, second_slot) = slot_releases
    assert (first_release, second_release) == (first_id, second_id)
    assert first_slot is not second_slot
    assert len(set(pairs)) == 3 and pairs[0] is startup.pair
    assert pairs[1].end is first_end and pairs[2].end is second_end
    for pair in pairs:
        checked._assert_pair_closed(pair)
    assert released == [
        (owner, True, True) for owner in (*holders, startup.pair, startup.resident)
    ]
    assert startup.resident.encoder._state == "closed"
    assert [signal.getsignal(number) for number in checked._SIGNALS] == dispositions
    assert all(path.read_bytes() == data for path, data in fixture.checked_files.items())

    (first_record, first_pin, first_query), (second_record, second_pin, second_query) = queries
    assert first_record.policy_id == second_record.policy_id
    assert first_pin is not second_pin and first_pin.state == second_pin.state == "CLOSED"
    for record, version in ((first_record, "1"), (second_record, "2")):
        current = [result for admitted, result in observations if admitted is record]
        assert current and all(result.grants.versions == (version,) for result in current)
    original, block = fixture.world["rev_a"], fixture.world["data_block"]
    assert first_query.stage.hits[0].hit.revision_id == original.revision_id
    assert second_query.stage is None and second_query.query.hybrid.fusion.hits == ()
    assert set(transport.results(OWNER)) - prior_results == {first_id}
    assert transport.live_operations() == ()
    start, = collaborator.starts[prior_starts:]
    assert start.wire.pairs and all(pair.query == document["question"] for pair in start.wire.pairs)
    provider_request, = fixture.gateway_server.requests
    (rendered, _), = fixture.rendered
    assert provider_request.path == route_fixture.RESPONSES_PATH
    assert rendered == provider_request.body
    assert answer.support._rendered_evidence(fixture.gateway_server) == (
        f'Evidence:\n[E1] version "1" {block.text}'
    )
    assert fixture.evidence_counts == [(((block.text,),), len(block.text))]
    assert reads == [(first_id, original, fixture.world["raw_a"])]
    assert block.text.encode("utf-8") in fixture.world["raw_a"]

    first, second = responses
    citation, = first["citations"]
    assert first["request_id"] == first_id and first["snapshot_id"] == inventory.snapshot_id
    assert first["answer"] == json.loads(route_fixture.ANSWERED_JSON)["answer"]
    assert citation["id"] == "E1" and citation["document_revision"] == original.revision_id
    assert citation["source_spans"] == [{"block_id": block.block_id, "start": 0,
                                         "end": len(block.text)}]
    address, = registry._entries.values()
    assert citation["source_path"] == answer.support.citation_registry.source_path(address.selector)
    assert second == {
        "request_id": second_id,
        "snapshot_id": inventory.snapshot_id,
        "status": "insufficient_evidence",
        "answer": None,
        "citations": [],
        "retrieval_mode": None,
        "degraded": None,
        "limitations": [],
        "usage": {"source": None, "input_tokens": None, "output_tokens": None},
        "timings_ms": {"retrieval": None, "reranking": None, "generation": None},
    }
