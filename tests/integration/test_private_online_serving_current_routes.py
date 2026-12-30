"""Checked loopback query routes refuse when their startup observations go stale."""

import signal
import socket
import time

from slaif_raggedized_helper import private_online_serving_current_recheck as current
from slaif_raggedized_helper import private_online_serving_supply_release as supply_release
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator

import test_private_online_serving_plan_answer as answer
import test_private_online_serving_plan_journey as search
from test_enriched_snapshot_selection_composition import select
from test_private_online_serving_plan_answer import (  # noqa: F401
    answer_plan,
    retained_proof_world,
    support_world,
)
from test_private_online_serving_plan_journey import (  # noqa: F401
    declaration,
    journey,
    search_owner_world,
    short_titled_product,
)
from test_private_online_serving_response import _document_bytes, _exact_head

checked = search.checked
connection = checked.connection
lifetime = search.lifetime


def _request(route, supplied, body):
    return checked.entry_fixture._raw_head(
        "POST", route,
        [(b"Host", b"synthetic-014"), (b"Authorization", b"Bearer " + supplied),
         (b"Content-Length", str(len(body)).encode("ascii"))],
    ) + body


def _assert_current_refusal(
    monkeypatch, fixture, supply, startup_end, route, supplied, valid, change,
):
    resources = supply.prepared.resources
    startup = resources.startup_resources.resources
    inventory = supply.prepared.inventory
    holders = (
        supply.search_store_custody, supply.answer_store_custody, supply.span_store_custody,
    )
    body = valid.split(b"\r\n\r\n", 1)[1]
    exchanges = [
        (_request(route, supplied, b"{"), 400, "body-malformed", "request body invalid"),
        (_request(route, b"synthetic-unregistered-input", body),
         401, "unauthenticated", "request unauthenticated"),
        (valid, 503, "profile-unavailable", "serving profile unavailable"),
    ]
    listeners, peers, stops, accepted, admitted, rechecks = [], [], [], [], [], []
    leases, pairs, released = [], [], []
    bootstrap = checked.launch.process.pol.bootstrap_private_listener
    turn = checked.entry_fixture.turn.serve_private_serving_turn
    connect = connection.serve_online_serving_connection
    read_input = connection.psin.read_online_serving_input
    lease = checked.entry.startup_lease._lease_startup_source_bindings
    acquire = checked.stores.ExistingStorePair.acquire
    recheck = current.recheck_serving_current
    release_owner = supply_release._release_owner

    def observe_lease(*args, **kwargs):
        result = lease(*args, **kwargs)
        leases.append(result)
        return result

    def observe_acquire(pair, originals, derived):
        pairs.append(pair)
        return acquire(pair, originals, derived)

    def send(listener, index):
        peer = fixture.cleanup.enter_context(socket.create_connection(listener.getsockname(), 2))
        peers.append(peer)
        peer.sendall(exchanges[index][0])

    def observe_listener(*args):
        listener = bootstrap(*args)

        @fixture.cleanup.callback
        def close_if_open():
            if listener.fileno() >= 0:
                listener.close()

        listeners.append(listener)
        host, port = listener.getsockname()
        assert host == "127.0.0.1" and port > 0
        observed, = leases
        assert observed.snapshot.ready is True
        assert observed.snapshot.snapshot_id == inventory.snapshot_id
        assert pairs == [startup.pair] and startup.pair.end is startup_end
        assert startup.resident.encoder._state != "closed"
        change()
        send(listener, 0)
        return listener

    def observe_turn(listener, **kwargs):
        result = turn(listener, **kwargs)
        assert result.connection.kind == connection.KIND_COMPLETE
        if len(peers) == len(exchanges):
            signal.raise_signal(signal.SIGTERM)
            stops.append(result)
        else:
            send(listener, len(peers))
        return result

    def observe_connection(stream, **kwargs):
        assert kwargs["snapshot"] is leases[0].snapshot
        assert kwargs["selection"].policy_epoch == kwargs["snapshot"].policy_epoch
        assert kwargs["composition"].client is supply.startup_rerank.client
        assert kwargs["address_owner"]._entries == {}
        accepted.append((stream, kwargs))
        return connect(stream, **kwargs)

    def observe_input(stream, **kwargs):
        result = read_input(stream, **kwargs)
        admitted.append((stream, kwargs, result))
        return result

    def observe_recheck(pins, **kwargs):
        result = recheck(pins, **kwargs)
        rechecks.append((pins, kwargs, result))
        return result

    def observe_release(owner):
        assert len(stops) == 1 and listeners[0].fileno() == -1
        assert all(stream.fileno() == -1 for stream, _ in accepted)
        released.append(owner)
        return release_owner(owner)

    monkeypatch.setattr(
        checked.entry.startup_lease, "_lease_startup_source_bindings", observe_lease,
    )
    monkeypatch.setattr(checked.stores.ExistingStorePair, "acquire", observe_acquire)
    monkeypatch.setattr(checked.launch.process.pol, "bootstrap_private_listener", observe_listener)
    monkeypatch.setattr(checked.entry_fixture.turn, "serve_private_serving_turn", observe_turn)
    monkeypatch.setattr(connection, "serve_online_serving_connection", observe_connection)
    monkeypatch.setattr(connection.psin, "read_online_serving_input", observe_input)
    monkeypatch.setattr(current, "recheck_serving_current", observe_recheck)
    monkeypatch.setattr(supply_release, "_release_owner", observe_release)
    monkeypatch.setattr(type(resources.slots), "_enter", checked._unexpected)
    monkeypatch.setattr(current.query, "_bind_retained_rerank_composition", checked._unexpected)
    monkeypatch.setattr(GatewayGenerator, "generate_guarded", checked._unexpected)

    dispositions = tuple(signal.getsignal(number) for number in checked._SIGNALS)
    assert lifetime.run_and_release_serving_supply(supply) is search.Outcome.CLEAN_STOP

    assert len(accepted) == len(peers) == len(exchanges)
    for (stream, call), peer, (_, status, code, message) in zip(
        accepted, peers, exchanges, strict=True,
    ):
        assert stream.fileno() == -1 and call["end"] is not startup_end
        assert call["address_owner"]._entries == {}
        document = _document_bytes(code, message, call["request_id"])
        head = _exact_head(status, checked.search_fixture.hpr.CONTENT_JSON, len(document))
        assert checked.search_fixture._read_wire(peer) == (head, document)

    assert len({call["request_id"] for _, call in accepted}) == len(exchanges)
    assert len({call["end"] for _, call in accepted}) == len(exchanges)
    stream, call = accepted[-1]
    (input_stream, inputs, handoff), = admitted
    assert input_stream is stream and inputs["request_id"] == call["request_id"]
    assert handoff.route_admission is not None and handoff.supplied_form == supplied
    assert handoff.envelope.route is connection.hpe.HTTPRouteKind(route.removeprefix("/v1/"))
    assert handoff.end is inputs["end"] is call["end"]
    (pins, observed, result), = rechecks
    assert result is False
    assert observed["end"] is handoff.end
    assert observed["policy_observation"] is supply.prepared.policy_observation
    assert observed["policy"] is supply.prepared.policy
    for field in ("store_root", "expected_snapshot_id", "expected_generation", "composition"):
        assert observed[field] is call[field]
    assert (pins.gateway_path, pins.gateway_sha256) == (
        fixture.row["gateway_current"]["path"], fixture.row["gateway_current"]["sha256"],
    )
    assert (pins.rerank_path, pins.rerank_sha256) == (
        fixture.row["rerank_current"]["path"], fixture.row["rerank_current"]["sha256"],
    )

    listener, = listeners
    assert len(stops) == 1 and listener.fileno() == -1
    assert tuple(signal.getsignal(number) for number in checked._SIGNALS) == dispositions
    assert released == [*holders, startup.pair, startup.resident]
    assert all(holder.pair is None and not holder._reservation.locked() for holder in holders)
    assert pairs == [startup.pair]
    checked._assert_pair_closed(startup.pair)
    assert startup.resident.encoder._state == "closed"
    assert resources.slots._active == resources.slots._answer_active == 0
    return handoff.end


def test_checked_search_refuses_after_worker_loses_warmth(journey, monkeypatch):  # noqa: F811
    startup_end = time.monotonic() + 28.0
    supply = search._prepare(journey, monkeypatch, startup_end, [], {})
    assert type(supply) is search.operator.PreparedServingOperatorSupply
    client = supply.startup_rerank.client
    journey.cleanup.callback(client.close)
    transport = journey.world["transport"]
    readiness, real_readiness = [], client._readiness_fixed_end

    def observe_readiness(end):
        result = real_readiness(end)
        readiness.append((end, result))
        return result

    def withdraw_warmth():
        (end, observation), = readiness
        assert end is startup_end and observation.status == "warmed"
        transport.begin_drain()
        assert transport.status == "running"

    monkeypatch.setattr(client, "_readiness_fixed_end", observe_readiness)
    operation_end = _assert_current_refusal(
        monkeypatch, journey, supply, startup_end, "/v1/search",
        checked.search_fixture.serving.SUPPLIED, search._scoped_search(), withdraw_warmth,
    )
    (setup_end, warmed), (request_end, running) = readiness
    assert setup_end is startup_end and request_end is operation_end
    assert (warmed.status, running.status) == ("warmed", "running")
    assert running.model_fingerprint == warmed.model_fingerprint
    assert running.tokenizer_fingerprint == warmed.tokenizer_fingerprint
    assert journey.world["collaborator"].starts == []
    assert transport.live_operations() == ()


def test_checked_answer_refuses_after_snapshot_generation_changes(
    answer_plan, monkeypatch,  # noqa: F811
):
    startup_end = time.monotonic() + 28.0
    supply = answer._prepare(answer_plan, monkeypatch, startup_end)
    world = answer_plan.world
    before = answer_plan.selected.pointer
    transport = answer_plan.retained["transport"]
    collaborator = answer_plan.retained["collaborator"]
    prior_starts = tuple(collaborator.starts)
    pointer_checks = []
    confirm = current.selection._confirm_selected_enriched_startup_pointer

    def observe_pointer(end, snapshot_id, generation, root):
        try:
            return confirm(end, snapshot_id, generation, root)
        except current.selection.SelectionError:
            pointer_checks.append((end, snapshot_id, generation, root))
            raise

    def publish_new_generation():
        assert transport.status == "warmed"
        published = select(
            world, world["root"], before.snapshot_id, before.pointer_bytes, owners=world["owners"],
        )
        assert published.pointer.snapshot_id == before.snapshot_id
        assert published.pointer.generation == before.generation + 1

    monkeypatch.setattr(current.selection, "_confirm_selected_enriched_startup_pointer",
                        observe_pointer)
    operation_end = _assert_current_refusal(
        monkeypatch, answer_plan, supply, startup_end, "/v1/answer",
        checked.answer_fixture.SUPPLIED, checked.checked_fixture._question(),
        publish_new_generation,
    )
    (end, snapshot_id, generation, root), = pointer_checks
    assert end is operation_end
    assert (snapshot_id, generation, root) == (
        before.snapshot_id, before.generation, str(world["root"]),
    )
    assert transport.status == "warmed" and transport.live_operations() == ()
    assert tuple(collaborator.starts) == prior_starts
    assert not (answer_plan.rendered or answer_plan.evidence_counts or
                answer_plan.gateway_server.requests)
