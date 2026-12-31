"""Checked synthetic current Gateway evidence and its existing serving consumer."""

from contextlib import ExitStack
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import socket
import time

import pytest

from slaif_raggedized_helper import private_evaluate_input_file as checked_file
from slaif_raggedized_helper import private_online_serving_gateway as gateway
from slaif_raggedized_helper import private_online_serving_gateway_budget as budget_builder
from slaif_raggedized_helper import private_online_serving_gateway_current_file as current_file
from slaif_raggedized_helper.model_clients.gateway import GatewayTransport
from slaif_raggedized_helper.schema import QualificationRecord

from test_gateway_rendered_budget_witness import make_config
from test_owned_enriched_dual_partition_composition import dual  # noqa: F401
from test_private_evaluate_input_file import _assert_serving_release, _observe_serving_read
import test_private_online_serving_connection as connected
from test_private_online_serving_configured_selection import configured_online_world  # noqa: F401
import test_private_online_serving_entry as configured
import test_private_online_serving_gateway as fixture_gateway


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded evidence fixture reached a later owner")


def _row(current):
    observation = current.observation
    route = observation.route_evidence
    return dict(
        schema=1, route_identity=observation.route_identity, api=route.api,
        policy_epoch=observation.policy_epoch, runtime_scope=current.runtime_scope,
        ready=observation.ready, qualification=route.qualification.model_dump(mode="json"),
    )


def _wire(row):
    return json.dumps(row, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


@pytest.fixture
def approved_path(tmp_path):
    parent = tmp_path / "approved-current"
    parent.mkdir(mode=0o700)
    return parent / "gateway.json"


@pytest.fixture
def gateway_inputs():
    config = make_config(fixture_gateway.SYNTHETIC_ROUTE)
    selection, declared = fixture_gateway._association(config)
    current = fixture_gateway._synthetic_current(selection, declared)
    return config, selection, declared, current


def _write(path, raw, mode=0o400):
    path.write_bytes(raw)
    path.chmod(mode)
    return sha256(raw).hexdigest()


def _budget(config, selected, end):
    return budget_builder.prepare_serving_gateway_budget(
        config, selected.runtime_scope,
        budget_builder.GatewayTextCountDeclaration(
            selected.route_identity, selected.runtime_scope, "synthetic-tokenizer",
            "synthetic-render", 512, 16_384, _unexpected,
        ),
        end=end,
    )


@pytest.mark.parametrize("exact_cap", (False, True))
def test_checked_file_reaches_the_actual_gateway_owner(
    approved_path, gateway_inputs, monkeypatch, exact_cap,
):
    config, selection, declared, current = gateway_inputs
    row = _row(current)
    row["qualification"].update(
        recorded_at="2026-11-15T12:09:10+03:30", metrics={"synthetic-measurement": 7.25},
    )
    raw = _wire(row)
    if exact_cap:
        raw = raw.ljust(16 * 1024, b" ")
    digest = _write(approved_path, raw, mode=0o600 if exact_cap else 0o400)
    end = time.monotonic() + 10.0
    decode = current_file._decode
    admitted = []
    with monkeypatch.context() as track:
        observed = _observe_serving_read(track)

        def after_release(data):
            _assert_serving_release(observed, end, leaf_opens=1)
            same_bytes = data == raw
            assert same_bytes
            admitted.append(decode(data))
            return admitted[-1]

        track.setattr(current_file, "_decode", after_release)
        result = current_file.read_approved_serving_gateway_current(str(approved_path), digest, end)
    assert type(result) is gateway.ServingGatewayEvidence
    assert result is admitted[0] and len(admitted) == 1
    assert _row(result) == row
    record = result.observation.route_evidence.qualification
    assert type(record) is QualificationRecord
    assert record.recorded_at == datetime(
        2026, 11, 15, 12, 9, 10, tzinfo=timezone(timedelta(hours=3, minutes=30)),
    )
    assert record.recorded_at.utcoffset() == timedelta(hours=3, minutes=30)
    assert result.observation.ready is True
    assert observed.reads == [(len(raw), len(raw)), (1, 0)]

    independent_budget = _budget(config, selection, end)
    monkeypatch.setattr(GatewayTransport, "__init__", _unexpected)
    owner = gateway.prepare_serving_gateway(
        config, selection, declared, end=end, budget=independent_budget, current=result,
    )
    assert owner.observation is result.observation and owner.end is end
    assert owner.generator._rendered_budget is independent_budget.route
    assert owner.generator._transport is None


@pytest.mark.parametrize("case", (
    "missing-qualification", "nonpassing", "mock", "unready", "stale-epoch", "other-route",
    "other-runtime", "other-record-runtime", "other-code", "other-model", "other-purpose",
    "missing-budget",
))
def test_checked_evidence_keeps_the_existing_unavailable_gateway_result(
    approved_path, gateway_inputs, monkeypatch, case,
):
    config, selection, declared, current = gateway_inputs
    row = _row(current)
    record = row["qualification"]
    if case == "missing-qualification":
        row["qualification"] = None
    elif case == "nonpassing":
        record["status"] = "fail"
    elif case == "mock":
        record["mode"] = "mock"
    elif case == "unready":
        row["ready"] = False
    elif case == "stale-epoch":
        row["policy_epoch"] += 1
    elif case == "other-route":
        row["route_identity"] = "sha256:" + "1" * 64
    elif case == "other-runtime":
        row["runtime_scope"] = "other-runtime-scope"
    elif case == "other-record-runtime":
        record["runtime_scope"] = "other-record-runtime"
    elif case == "other-code":
        record["code_scope"] = "other-code-scope"
    elif case == "other-model":
        record["model_scope"] = "other-model-scope"
    elif case == "other-purpose":
        record["test_name"] = "other-purpose"
    digest = _write(approved_path, _wire(row))
    end = time.monotonic() + 10.0

    result = current_file.read_approved_serving_gateway_current(str(approved_path), digest, end)
    assert type(result) is gateway.ServingGatewayEvidence
    assert result.runtime_scope == row["runtime_scope"]
    observed = result.observation
    route = observed.route_evidence
    assert (observed.route_identity, observed.policy_epoch, observed.ready) == (
        row["route_identity"], row["policy_epoch"], row["ready"],
    )
    if row["qualification"] is None:
        assert route.qualification is None
    else:
        assert route.qualification.model_dump(mode="json") == row["qualification"]
    provider = None if case == "missing-budget" else _budget(config, selection, end)
    monkeypatch.setattr(GatewayTransport, "__init__", _unexpected)
    owner = gateway.prepare_serving_gateway(
        config, selection, declared, end=end, budget=provider, current=result,
    )
    fixture_gateway._assert_unavailable(owner, selection, declared)
    assert owner.generator._rendered_budget is None and owner.end is end


@pytest.mark.parametrize("case", (
    "invalid-json", "invalid-utf8", "duplicate-outer", "duplicate-inner", "deep",
    "unknown-field", "missing-field", "schema-bool", "schema-version", "route-format",
    "foreign-api", "epoch-bool", "epoch-float", "epoch-negative", "scope-type", "scope-surrogate",
    "ready-number", "record-type", "record-schema-bool", "record-extra", "timestamp-number",
    "timestamp-naive", "metric-text", "nonfinite-metric",
))
def test_checked_file_withholds_malformed_observation(approved_path, gateway_inputs, case):
    row = _row(gateway_inputs[3])
    raw = _wire(row)
    if case == "invalid-json":
        raw = raw[:-1]
    elif case == "invalid-utf8":
        raw = b"\xff"
    elif case == "duplicate-outer":
        raw = b'{"ready":true,' + raw[1:]
    elif case == "duplicate-inner":
        raw = raw.replace(b'"qualification":{', b'"qualification":{"mode":"live",', 1)
    elif case == "deep":
        raw = b"[" * 512 + raw + b"]" * 512
    elif case == "unknown-field":
        raw = _wire(row | {"unknown": "synthetic non-authoritative marker"})
    elif case == "missing-field":
        del row["ready"]
        raw = _wire(row)
    elif case == "nonfinite-metric":
        row["qualification"]["metrics"] = {"synthetic": float("nan")}
        raw = _wire(row)
    else:
        outer_changes = {
            "schema-bool": ("schema", True), "schema-version": ("schema", 2),
            "route-format": ("route_identity", "sha256:" + "A" * 64),
            "foreign-api": ("api", "native"), "epoch-bool": ("policy_epoch", True),
            "epoch-float": ("policy_epoch", 1.0), "epoch-negative": ("policy_epoch", -1),
            "scope-type": ("runtime_scope", []), "scope-surrogate": ("runtime_scope", "\ud800"),
            "ready-number": ("ready", 1), "record-type": ("qualification", "non-authoritative"),
        }
        record_changes = {
            "record-schema-bool": ("schema_version", True),
            "record-extra": ("synthetic", "non-authoritative"),
            "timestamp-number": ("recorded_at", 1),
            "timestamp-naive": ("recorded_at", "2026-01-02T03:04:05"),
            "metric-text": ("metrics", {"synthetic": "1.25"}),
        }
        if case in outer_changes:
            key, value = outer_changes[case]
            row[key] = value
        else:
            key, value = record_changes[case]
            row["qualification"][key] = value
        raw = _wire(row)
    digest = _write(approved_path, raw)
    result = current_file.read_approved_serving_gateway_current(
        str(approved_path), digest, time.monotonic() + 10.0,
    )
    assert result is None


@pytest.mark.parametrize("case", (
    "absent-path", "absent-digest", "missing-leaf", "foreign-path", "invalid-digest",
    "uppercase-digest", "changed-bytes", "physical-mode", "over-cap", "spent", "foreign-end",
))
def test_unusable_file_pair_refuses_before_decoding(
    approved_path, gateway_inputs, monkeypatch, case,
):
    path = str(approved_path)
    raw = _wire(_row(gateway_inputs[3]))
    digest = sha256(raw).hexdigest()
    end = time.monotonic() + 10.0
    if case != "missing-leaf":
        if case == "over-cap":
            raw = raw.ljust(16 * 1024 + 1, b" ")
            digest = sha256(raw).hexdigest()
        if case == "changed-bytes":
            raw += b" "
        _write(approved_path, raw, mode=0o644 if case == "physical-mode" else 0o400)
    if case == "absent-path":
        path = None
    elif case == "absent-digest":
        digest = None
    elif case == "foreign-path":
        path = approved_path
    elif case == "invalid-digest":
        digest = "x" * 64
    elif case == "uppercase-digest":
        digest = digest.upper()
    elif case == "spent":
        end = time.monotonic()
    elif case == "foreign-end":
        end = True
    monkeypatch.setattr(current_file, "_decode", _unexpected)
    if case in (
        "absent-path", "absent-digest", "foreign-path", "invalid-digest", "uppercase-digest",
    ):
        monkeypatch.setattr(checked_file, "_read_checked", _unexpected)
    assert current_file.read_approved_serving_gateway_current(path, digest, end) is None


@pytest.mark.parametrize("case", ("elapsed", "interrupted"))
def test_final_cutoff_and_interruption_follow_checked_release(
    approved_path, gateway_inputs, monkeypatch, case,
):
    digest = _write(approved_path, _wire(_row(gateway_inputs[3])))
    end = time.monotonic() + 10.0
    interruption = KeyboardInterrupt("bounded evidence completion interruption")
    completed = []
    decode = current_file._decode
    observed = _observe_serving_read(monkeypatch)

    def decode_after_release(raw):
        _assert_serving_release(observed, end, leaf_opens=1)
        completed.append(decode(raw))
        return completed[-1]

    def final_clock():
        assert len(completed) == 1
        if case == "interrupted":
            raise interruption
        return end

    monkeypatch.setattr(current_file, "_decode", decode_after_release)
    monkeypatch.setattr(current_file, "monotonic", final_clock)
    if case == "elapsed":
        assert current_file.read_approved_serving_gateway_current(
            str(approved_path), digest, end,
        ) is None
    else:
        with pytest.raises(KeyboardInterrupt) as caught:
            current_file.read_approved_serving_gateway_current(str(approved_path), digest, end)
        assert caught.value is interruption
        trace = interruption.__traceback__
        while trace.tb_frame.f_code.co_name != "read_approved_serving_gateway_current":
            trace = trace.tb_next
        assert all(trace.tb_frame.f_locals[name] is None
                   for name in ("path", "expected_sha256", "raw", "result"))
    _assert_serving_release(observed, end, leaf_opens=1)


def test_absent_checked_file_keeps_configured_health_and_gates_answer(
    configured_online_world, approved_path, tmp_path, monkeypatch,  # noqa: F811
):
    world = configured_online_world
    policy_root, policy = connected._install_policy(
        tmp_path, "checked-gateway-policy", [connected._answer_principal()], [],
    )
    connected._publish_selection(policy_root, configured.GENERATION, policy)
    reader = configured.ppc.PolicyCaptureReader(str(policy_root))
    payload = configured._configured_gateway_payload()
    config_path = configured._write_fixture(tmp_path, "checked-gateway-app.json", payload)
    startup_gateway, profile, effects = configured._gateway_inputs(
        monkeypatch, payload, world["final_id"],
    )
    digest = sha256(_wire(_row(startup_gateway.current))).hexdigest()
    startup_end = time.monotonic() + 25.0
    current = current_file.read_approved_serving_gateway_current(
        str(approved_path), digest, startup_end,
    )
    assert current is None
    startup_gateway = replace(startup_gateway, current=current)
    body = connected._answer_request_body()
    auth = b"Bearer " + connected.SUPPLIED
    answer = configured._raw_head("POST", "/v1/answer", (
        (b"Host", b"loopback"),
        (b"Authorization", auth),
        (b"Content-Length", str(len(body)).encode("ascii")),
    )) + body
    requests = (configured._health_head(), configured._ready_head(auth), answer)
    stop = configured._StopState()
    listeners, peers, turns, preparations = [], [], [], []
    slots = configured.sots.ServingOperationSlots(2, 1)
    bootstrap = configured.pol.bootstrap_private_listener
    turn = configured.turn.serve_private_serving_turn
    prepare = gateway.prepare_serving_gateway

    with ExitStack() as cleanup:
        def bootstrap_loopback(*args):
            listener = cleanup.enter_context(bootstrap(*args))
            listeners.append(listener)
            for request in requests:
                peer = cleanup.enter_context(socket.create_connection(listener.getsockname(), 3))
                peers.append(peer)
                peer.sendall(request)
            return listener

        def serve_turn(listener, **kwargs):
            outcome = turn(listener, **kwargs)
            turns.append(outcome)
            if len(turns) == len(requests):
                stop.requested = True
            return outcome

        def prepare_gateway(*args, **kwargs):
            assert kwargs["end"] is startup_end and kwargs["current"] is None
            assert kwargs["budget"] is startup_gateway.budget
            prepared = prepare(*args, **kwargs)
            preparations.append(prepared)
            return prepared

        monkeypatch.setattr(configured.pol, "bootstrap_private_listener", bootstrap_loopback)
        monkeypatch.setattr(configured.turn, "serve_private_serving_turn", serve_turn)
        monkeypatch.setattr(gateway, "prepare_serving_gateway", prepare_gateway)
        monkeypatch.setattr(connected.psoa, "execute_online_serving_answer", _unexpected)
        monkeypatch.setattr(
            connected.psoa, "_execute_online_serving_answer_store_pair", _unexpected,
        )
        monkeypatch.setattr(configured.sots, "admit_serving_operation", _unexpected)
        outcome = configured._entry(
            str(config_path), stop, **configured._gateway_entry_resources(world, reader),
            slots=slots, startup_selection=configured._startup(startup_end=startup_end),
            startup_gateway=startup_gateway, profile=profile,
        )
        assert (outcome.kind, outcome.reason) == (configured.proc.KIND_STOPPED, None)
        assert len(turns) == len(peers) == 3 and listeners[0].fileno() == -1
        observed, = preparations
        assert observed.end is startup_end and not observed.observation.ready
        assert observed.generator._rendered_budget is None
        health, ready, result = [configured._read_all(peer) for peer in peers]
        assert health == configured._head_bytes(200, configured.hpr.CONTENT_STATUS, 5) + b"alive"
        ready_head = configured._head_bytes(503, configured.hpr.CONTENT_STATUS, 11)
        assert ready == ready_head + b"unavailable"
        head, payload = result.split(b"\r\n\r\n", 1)
        assert head + b"\r\n\r\n" == configured._head_bytes(
            503, configured.hpr.CONTENT_JSON, len(payload),
        )
        refusal = json.loads(payload)
        assert refusal == {
            "code": "profile-unavailable", "message": "serving profile unavailable",
            "request_id": refusal["request_id"],
        }
        assert not effects and slots._active == slots._answer_active == 0
