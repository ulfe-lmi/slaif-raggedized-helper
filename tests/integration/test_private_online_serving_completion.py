"""Private completion warnings through a checked synthetic loopback serving plan."""

import json
import logging
import re
import signal
import socket
import time
from contextlib import contextmanager
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_evidence_generation as evidence
from slaif_raggedized_helper import private_online_serving_turn as turn
from slaif_raggedized_helper.model_clients import guarded_completion as completion
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.schema import CompletionOutcome

import test_private_online_serving_plan_answer as checked_plan
from test_private_online_serving_plan_answer import (  # noqa: F401
    answer_plan,
    declaration,
    retained_proof_world,
    short_titled_product,
    support_world,
)
import test_private_online_serving_turn as turn_fixture

checked = checked_plan.checked
connection = turn.conn
_CLIENT_ID = "a" * 32
_WARNING = "guarded generation completion unknown request_id=%s"


@pytest.fixture
def completion_plan(request, monkeypatch, case):
    gateway = checked.gateway_fixture
    success_scenario = gateway.loopback_scenario
    write_files = checked.operator_fixture._write_files

    def loopback(server, *, answer_text):
        if case == "success":
            return success_scenario(server, answer_text=answer_text)

        def scenario(handler, _record):
            if case == "definite":
                handler._send_json(503, {"error": {"message": "synthetic provider detail"}})
            else:
                handler._accept_then_close()

        return server(scenario)

    def configure(root, declaration_data, application_data):
        application_data["generator"]["max_retries"] = 1
        return write_files(root, declaration_data, application_data)

    monkeypatch.setattr(gateway, "loopback_scenario", loopback)
    monkeypatch.setattr(checked.operator_fixture, "_write_files", configure)
    fixture = request.getfixturevalue("answer_plan")
    supply = checked_plan._prepare(fixture, monkeypatch, time.monotonic() + 28.0)
    fixture.prepared = supply.prepared
    fixture.bundle = supply.prepared.resources
    fixture.holders = {name: getattr(supply, name) for name in (
        "search_store_custody", "answer_store_custody", "span_store_custody",
    )}
    fixture.deps = {"span_store_custody": supply.span_store_custody}
    fixture.slots = fixture.bundle.slots
    retained = fixture.retained
    checked_plan.support._prefer_fixture_document(
        retained["collaborator"], retained["transport"], "Data Titre",
    )
    return fixture, supply


def _provider_refusal(request_id):
    body = (
        '{"code":"provider-failure","message":"downstream service unavailable",'
        '"request_id":"' + request_id + '"}'
    ).encode("ascii")
    return (
        b"HTTP/1.1 502 Bad Gateway\r\n"
        b"Content-Type: application/json\r\n"
        + f"Content-Length: {len(body)}\r\n".encode("ascii")
        + b"Connection: close\r\n\r\n"
        + body
    )


@pytest.mark.parametrize("case", [
    "lost", "guard", "cutoff", "logging-fault", "interrupted",
    "interrupted-logging-fault", "definite", "success",
])
def test_checked_turn_completion_warning(completion_plan, monkeypatch, caplog, case):
    fixture, supply = completion_plan
    caplog.set_level(logging.WARNING, logger=turn.__name__)
    uncertain = case not in ("definite", "success")
    interrupted = case in ("interrupted", "interrupted-logging-fault")
    primary = KeyboardInterrupt("synthetic primary interruption")
    real_turn = turn.serve_private_serving_turn
    real_close = socket.socket.close
    real_guard = evidence._guard_call
    real_generate = GatewayGenerator.generate_guarded
    real_warning = turn._LOGGER.warning
    real_deliver = connection.phrd.deliver_staged_http_response
    real_activation = completion._GuardedCompletionScope.activate
    request = checked_plan.support._question().replace(
        b"\r\n\r\n", b"\r\nX-Request-Id: " + _CLIENT_ID.encode() + b"\r\n\r\n", 1,
    )
    state = checked._observe_checked_answer_launch(fixture, monkeypatch, single_request=request)
    answer_delivery = connection.phrd.deliver_staged_http_response
    outcomes, wire, closes = [], [], []
    adapter_results, checked_after_return, warnings = [], [], []

    def deliver(staged, stream, **kwargs):
        if len(state.connections) == 1:
            return answer_delivery(staged, stream, **kwargs)
        return real_deliver(staged, stream, **kwargs)

    def generate(generator, request, **kwargs):
        assert generator._config.max_retries == 1
        result = real_generate(generator, request, **kwargs)
        adapter_results.append(result)
        return result

    def guard(release_guard, stage, pack):
        if stage == "after_completion":
            (result,) = adapter_results
            checked_after_return.append(result)
            if case == "guard":
                return real_guard(lambda *_: False, stage, pack)
            if interrupted:
                raise primary
        return real_guard(release_guard, stage, pack)

    def close(stream):
        if any(stream is peer for peer, _, _ in state.connections):
            closes.append(stream)
            if interrupted:
                real_close(stream)
                raise SystemExit("synthetic secondary close interruption")
        return real_close(stream)

    def observe_warning(*args, **kwargs):
        peer, request_id, _ = state.connections[-1]
        assert closes == [peer] and peer.fileno() == -1
        assert fixture.slots._active == fixture.slots._answer_active == 0
        assert args == (_WARNING, request_id) and not kwargs
        warnings.append(request_id)
        if case == "logging-fault":
            raise OSError("synthetic reporting fault")
        if case == "interrupted-logging-fault":
            raise SystemExit("synthetic secondary logging interruption")
        return real_warning(*args, **kwargs)

    @contextmanager
    def activation_with_exit_fault(scope):
        with real_activation(scope):
            yield
        if scope.observation is not None:
            raise SystemExit("synthetic secondary scope exit interruption")

    def serve(listener, **kwargs):
        peer = state.peers[-1]
        try:
            outcome = real_turn(listener, **kwargs)
            outcomes.append(outcome)
        finally:
            wire.append(turn_fixture._read_all(peer))
        if case == "lost" and len(outcomes) == 1:
            next_peer = fixture.cleanup.enter_context(
                socket.create_connection(listener.getsockname(), timeout=2))
            next_peer.sendall(turn_fixture._health_head())
            state.peers.append(next_peer)
        else:
            signal.raise_signal(signal.SIGTERM)
        return outcome

    monkeypatch.setattr(turn, "serve_private_serving_turn", serve)
    monkeypatch.setattr(socket.socket, "close", close)
    monkeypatch.setattr(evidence, "_guard_call", guard)
    monkeypatch.setattr(GatewayGenerator, "generate_guarded", generate)
    monkeypatch.setattr(connection.phrd, "deliver_staged_http_response", deliver)
    monkeypatch.setattr(turn._LOGGER, "warning", observe_warning)
    if case == "interrupted-logging-fault":
        monkeypatch.setattr(completion._GuardedCompletionScope, "activate",
                            activation_with_exit_fault)
    if case == "cutoff":
        # Only the delivery owner's clock reaches the real operation end.
        monkeypatch.setattr(connection.phrd, "time", SimpleNamespace(
            monotonic=lambda: state.connections[-1][2],
        ))

    outer = completion._GuardedCompletionScope("synthetic-outer-operation")
    with outer.activate():
        if interrupted:
            with pytest.raises(KeyboardInterrupt) as caught:
                checked_plan.lifetime.run_and_release_serving_supply(supply)
            assert caught.value is primary
        else:
            assert checked_plan.lifetime.run_and_release_serving_supply(supply) is (
                checked_plan.lifetime.ServingSupplyLifetimeOutcome.CLEAN_STOP
            )
        assert completion._take_guarded_completion_scope() is outer
        assert outer.observation is None
    assert completion._take_guarded_completion_scope() is None

    accepted, request_id, _ = state.connections[0]
    assert re.fullmatch(r"[0-9a-f]{32}", request_id) and request_id != _CLIENT_ID
    (result,) = adapter_results
    assert checked_after_return == [result]
    assert result.request_id == request_id and result.attempts == 1
    assert result.outcome is {
        "success": CompletionOutcome.TERMINAL,
        "definite": CompletionOutcome.FAILED,
    }.get(case, CompletionOutcome.UNKNOWN_COMPLETION)
    assert fixture.gateway_server.paths == [checked_plan.answer_fixture.RESPONSES_PATH]
    assert fixture.rendered[0][0] == fixture.gateway_server.requests[0].body
    assert len(fixture.rendered) == 1
    assert closes == [peer for peer, _, _ in state.connections] and accepted.fileno() == -1
    assert fixture.slots._active == fixture.slots._answer_active == 0
    assert state.registry.remaining == (0 if case == "success" else state.registry.capacity)
    assert all(holder.pair is None and not holder._reservation.locked()
               for holder in fixture.holders.values())
    assert len(state.listeners) == 1 and state.listeners[0].fileno() == -1

    assert warnings == ([request_id] if uncertain else [])
    records = [record for record in caplog.records if record.name == turn.__name__]
    if uncertain and case not in ("interrupted-logging-fault", "logging-fault"):
        (record,) = records
        assert record.levelno == logging.WARNING
        assert record.getMessage() == (
            "guarded generation completion unknown request_id=" + request_id
        )
        assert record.args == (request_id,) and record.exc_info is record.stack_info is None
    else:
        assert records == []

    if case in ("lost", "logging-fault", "definite"):
        assert wire[0] == _provider_refusal(request_id)
    elif case == "cutoff" or interrupted:
        assert wire == [b""]
    elif case == "guard":
        head, body = wire[0].split(b"\r\n\r\n", 1)
        assert head.startswith(b"HTTP/1.1 500 ")
        assert json.loads(body) == {
            "code": "route-internal", "message": "internal route failure", "request_id": request_id,
        }
    else:
        head, body = wire[0].split(b"\r\n\r\n", 1)
        answer = json.loads(body)
        assert head.startswith(b"HTTP/1.1 200 ")
        assert answer["status"] == "answered" and answer["request_id"] == request_id
        assert len(answer["citations"]) == 1

    if not interrupted:
        assert outcomes[0].kind == turn.KIND_SERVED
        expected = connection.KIND_WITHHELD if case == "cutoff" else connection.KIND_COMPLETE
        assert outcomes[0].connection.kind == expected
        assert request_id not in repr(outcomes[0])
    if case == "lost":
        _, next_id, _ = state.connections[1]
        assert request_id != next_id
        status_wire = turn_fixture._head_bytes(200, connection.phr.CONTENT_STATUS, 5) + b"alive"
        assert len(wire) == 2 and wire[1] == status_wire
        assert outcomes[1].connection.kind == connection.KIND_COMPLETE


@pytest.mark.parametrize("fault", [OSError, KeyboardInterrupt])
def test_scope_entry_fault_closes_the_provisional_peer_once(monkeypatch, caplog, fault):
    failure = fault("synthetic scope setup fault")
    peers, closes = [], []
    real_close = socket.socket.close
    caplog.set_level(logging.WARNING, logger=turn.__name__)

    @contextmanager
    def activation(_scope):
        raise failure
        yield

    def close(stream):
        if any(stream is peer for peer in peers):
            closes.append(stream)
            if fault is KeyboardInterrupt:
                real_close(stream)
                raise SystemExit("synthetic secondary setup close interruption")
        return real_close(stream)

    monkeypatch.setattr(completion._GuardedCompletionScope, "activate", activation)
    monkeypatch.setattr(connection, "serve_online_serving_connection", checked._unexpected)
    monkeypatch.setattr(socket.socket, "close", close)
    with turn_fixture._loopback_listener() as listener:
        with turn_fixture._wrap_listener(
            listener, lambda fd: turn_fixture._RecordingAcceptListener(fd, peers),
        ) as owned:
            with socket.create_connection(owned.getsockname(), timeout=2) as client:
                if fault is KeyboardInterrupt:
                    with pytest.raises(KeyboardInterrupt) as caught:
                        turn_fixture._turn(owned, turn_fixture._end(), 1.0)
                    assert caught.value is failure
                else:
                    outcome = turn_fixture._turn(owned, turn_fixture._end(), 1.0)
                    assert outcome == turn.PrivateServingTurnOutcome(
                        turn.KIND_REFUSED, turn.REASON_ACCEPT_REFUSED, None,
                    )
                assert turn_fixture._read_all(client) == b""
            assert owned.accept_calls == 1 and owned.fileno() >= 0
    (peer,) = peers
    assert closes == [peer] and peer.fileno() == -1
    assert not [record for record in caplog.records if record.name == turn.__name__]
