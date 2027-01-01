"""Checked answer, authorized source excerpt, and page discovery over loopback."""

import signal
import socket
import time
from contextlib import closing

import pytest
import test_private_online_checked_page_journey as page
import test_private_online_page_owned_route as page_http
import test_private_online_serving_connection as serving
import test_private_online_serving_native_page as native
from test_private_online_checked_page_journey import (  # noqa: F401
    checked_page_plan,
    declaration,
    pdf_stores,
)

from slaif_raggedized_helper.private_online_page_inventory import prepare_page_inventory


@pytest.mark.parametrize("withdrawn", [False, True], ids=["delivered", "withdrawn"])
def test_checked_answer_follows_excerpt_page(
    checked_page_plan, tmp_path, monkeypatch, withdrawn,  # noqa: F811
):
    fixture = checked_page_plan
    record = page._make_page(fixture.snapshot["bundle"])
    image_id = record.binding.image_ref.image_id
    unknown = "0" * 64
    assert image_id != unknown
    inventory = prepare_page_inventory(
        (record,), max_pages=1, max_bytes=len(record.png), end=time.monotonic() + 10,
    )
    if withdrawn:
        denied = page._policy_payload(fixture, (*native.SOURCE_PRINCIPAL[:-1], ()))
        receipt = native.policy_payload.install_policy_payload(
            denied, directory=str(fixture.policy_root), deadline_ms=30_000,
        )
        assert receipt.outcome.value == "INSTALLED"

    plan = native.run_serving_plan_with_approved_counts
    lifetime = native.plan_run.lifetime
    run_supply = lifetime.run_serving_operator_supply
    listener_owner = native.launch.process.pol
    bootstrap = listener_owner.bootstrap_private_listener
    turns = native.checked.entry_fixture.turn
    turn = turns.serve_private_serving_turn
    connection = native.checked.connection
    connected = connection.serve_online_serving_connection
    get = native.checked.source_fixture.journey._get
    read_json = native.checked.source_fixture._response
    listeners, peers, requests, supplies, responses, errors = [], [], [], [], [], []
    answer_request = native._request("/v1/answer", native.answer_fixture._answer_doc(
        question=fixture.question, limit=1, history=[], response_language="en",
        corpus_ids=["private"], product_version="v1",
    ))
    dispositions = tuple(signal.getsignal(number) for number in native.checked._SIGNALS)

    def with_page(*args, **kwargs):
        return plan(*args, **kwargs, page_inventory=inventory)

    def observe_supply(supply):
        supplies.append(supply)
        return run_supply(supply)

    def send(listener, data):
        peer = fixture.cleanup.enter_context(
            socket.create_connection(listener.getsockname(), timeout=2),
        )
        peers.append(peer)
        peer.sendall(data)

    def observe_listener(*args):
        listener = bootstrap(*args)
        fixture.cleanup.callback(listener.close)
        listeners.append(listener)
        send(listener, answer_request)
        return listener

    def observe_connection(stream, **kwargs):
        assert time.monotonic() < kwargs["end"]
        requests.append((stream, kwargs["request_id"], kwargs["end"]))
        return connected(stream, **kwargs)

    def observe_turn(listener, **kwargs):
        try:
            index = len(responses)
            result = turn(listener, **kwargs)
            assert result.connection.kind == connection.KIND_COMPLETE
            stream, request_id, _ = requests[index]
            assert stream.fileno() == -1
            supply, = supplies
            for holder in (
                supply.answer_store_custody, supply.span_store_custody, supply.page_store_custody,
            ):
                assert holder.pair is None and not holder._reservation.locked()
            peer = peers[index]
            if index == 0:
                response = read_json(peer, 200)
                assert response["request_id"] == request_id
                assert (response["status"], response["answer"]) == (
                    "answered", native.SECOND_PAGE_ANSWER,
                )
                citation, = response["citations"]
                assert citation["id"] == "E2"
                send(listener, get(citation["source_path"], native.SOURCE_SUPPLIED))
            elif index == 1:
                response = read_json(peer, 200)
                assert response["request_id"] == request_id
                assert response["revision_id"] == record.revision.revision_id
                assert response["excerpt"] == "BBBBB\n"
                assert response["source_span"]["anchor"] == "page:2"
                image_path = response["image_path"]
                assert image_path == f"/v1/images/{image_id}"
                if withdrawn:
                    native.answer_fixture._publish_selection(fixture.policy_root, 2, denied)
                send(listener, get(image_path, native.SOURCE_SUPPLIED))
            else:
                with peer.makefile("rb") as stream:
                    response = stream.read()
                if withdrawn:
                    body = serving._refusal_document(
                        404, "source-unavailable", "resource unavailable", request_id,
                    )
                    assert response == (
                        serving._head_bytes(404, serving.hpr.CONTENT_JSON, len(body)) + body
                    )
                else:
                    assert response == page_http._success(record.png)
                if withdrawn and index == 2:
                    send(listener, get(f"/v1/images/{unknown}", native.SOURCE_SUPPLIED))
                else:
                    signal.raise_signal(signal.SIGTERM)
            responses.append(response)
            return result
        except Exception as error:
            errors.append(error)
            signal.raise_signal(signal.SIGTERM)
            raise

    native._producer_guards(monkeypatch)
    monkeypatch.setattr(native, "run_serving_plan_with_approved_counts", with_page)
    monkeypatch.setattr(lifetime, "run_serving_operator_supply", observe_supply)
    monkeypatch.setattr(listener_owner, "bootstrap_private_listener", observe_listener)
    monkeypatch.setattr(turns, "serve_private_serving_turn", observe_turn)
    monkeypatch.setattr(connection, "serve_online_serving_connection", observe_connection)
    with closing(native.ServingEncoderWarmup()) as warmup:
        warmup.warm(fixture.encoder_path, read_end=time.monotonic() + 28)
        result = native._run_plan(fixture, tmp_path, fixture.snapshot["native_pin"], warmup=warmup)
    if errors:
        raise errors[0]

    assert result is native.outcome.CLEAN_STOP
    assert len(responses) == len(peers) == len(requests) == (4 if withdrawn else 3)
    listener, = listeners
    assert listener.fileno() == -1
    assert all(stream.fileno() == -1 for stream, _, _ in requests)
    ids = [request_id for _, request_id, _ in requests]
    assert len(set(ids)) == len(ids)
    ends = [end for _, _, end in requests]
    assert ends == sorted(set(ends))
    gateway_request, = fixture.gateway.requests
    (payload, count_end), = fixture.gateway_calls
    assert payload == gateway_request.body and count_end <= ends[0]
    (_, evidence_end), = fixture.evidence_calls
    assert evidence_end is ends[0]
    rerank, = fixture.collaborator.starts
    assert rerank.request.request_id == ids[0]
    assert fixture.transport.live_operations() == ()
    assert fixture.run_owner.pending_supply is None and fixture.run_owner.reconcile()
    supply, = supplies
    resources = supply.prepared.resources
    assert resources.slots._active == resources.slots._answer_active == 0
    assert resources.startup_resources.resources.resident.encoder._state == "closed"
    assert tuple(signal.getsignal(number) for number in native.checked._SIGNALS) == dispositions
