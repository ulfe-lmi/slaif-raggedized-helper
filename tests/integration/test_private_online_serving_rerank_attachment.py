"""Approved synthetic reranker attachment through the configured loopback entry."""

from contextlib import ExitStack
from dataclasses import replace
import socket
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_online_serving_rerank_attachment as attachment
from slaif_raggedized_helper import rerank_local_transport as transport

from test_owned_enriched_dual_partition_composition import dual  # noqa: F401
import test_private_online_serving_entry as entry_test
from test_private_online_serving_configured_selection import configured_online_world  # noqa: F401
import test_rerank_local_transport as transport_test
import test_rerank_pair_request as pair_test
import test_rerank_profile_readiness as profile_test


@pytest.fixture
def approved_attachment(tmp_path):
    runtime, definition = pair_test.native_fixture(tmp_path)
    definition_fingerprint = "sha256:" + pair_test.expected_fingerprint(definition)
    profile = entry_test.RERANK_NAME
    scope = profile_test.serving_scope(profile=profile, definition=definition_fingerprint)
    gate_scope = profile_test.scope_identity(profile=profile, definition=definition_fingerprint)
    return dict(
        private_root=str(transport_test._root(tmp_path, "rr")),
        end=time.monotonic() + 30.0,
        client_exchange_cap=60.0,
        manifest=profile_test.qualified_manifest(),
        worker=profile_test.worker(profile=profile, epoch=entry_test.GENERATION,
                                   observed_definition=definition_fingerprint),
        serving_scope=scope,
        gate_evidence={gate: profile_test.gate_fact(gate, runtime_scope=gate_scope)
                       for gate in entry_test.rpr.REQUIRED_GATE_IDS},
        definition=definition,
        runtime=runtime,
        limit=500,
    )


def _fixed_refusal(inputs):
    with pytest.raises(attachment.ServingRerankAttachmentError) as caught:
        attachment.prepare_serving_rerank_attachment(**inputs)
    error = caught.value
    assert error.args == ("private serving rerank attachment refused",)
    assert error.__cause__ is error.__context__ is None


@pytest.mark.parametrize("case", [
    "relative", "parent-segment", "infinite-cap", "nan-cap", "boolean-cap", "large-cap",
    "spent-end", "infinite-end", "long-end", "foreign-manifest", "model-identity",
    "definition-identity", "pair-role", "foreign-scope", "scope-identity",
    "boolean-limit", "large-limit", "foreign-worker", "foreign-gates", "foreign-runtime",
])
def test_invalid_attachment_refuses_before_root_or_socket(approved_attachment, monkeypatch, case):
    inputs = approved_attachment
    overrides = {
        "relative": {"private_root": "synthetic-relative"},
        "parent-segment": {"private_root": inputs["private_root"] + "/.."},
        "infinite-cap": {"client_exchange_cap": float("inf")},
        "nan-cap": {"client_exchange_cap": float("nan")},
        "boolean-cap": {"client_exchange_cap": True},
        "large-cap": {"client_exchange_cap": 120.01},
        "spent-end": {"end": time.monotonic()},
        "infinite-end": {"end": float("inf")},
        "long-end": {"end": time.monotonic() + 121.0},
        "foreign-manifest": {"manifest": object()},
        "model-identity": {"manifest": inputs["manifest"].model_copy(update={
            "lock": inputs["manifest"].lock.model_copy(update={"artifact_sha256": "b" * 64}),
        })},
        "definition-identity": {"definition": replace(inputs["definition"], sha256="b" * 64)},
        "pair-role": {"definition": replace(inputs["definition"], role="bge_body")},
        "foreign-scope": {"serving_scope": object()},
        "scope-identity": {"serving_scope": replace(inputs["serving_scope"],
                                                   artifact_sha256="b" * 64)},
        "boolean-limit": {"limit": True},
        "large-limit": {"limit": 200_001},
        "foreign-worker": {"worker": object()},
        "foreign-gates": {"gate_evidence": ()},
        "foreign-runtime": {"runtime": object()},
    }

    def unexpected(*args):
        pytest.fail("invalid attachment metadata reached root or socket work")

    monkeypatch.setattr(transport, "_validate_private_root", unexpected)
    monkeypatch.setattr(transport.RerankLocalClient, "_socket_exchange", unexpected)
    _fixed_refusal(inputs | overrides[case])


@pytest.mark.parametrize("case", ["missing", "wrong-mode", "leaf-symlink"])
def test_checked_root_refuses_before_an_exchange(approved_attachment, monkeypatch, tmp_path, case):
    if case == "missing":
        path = tmp_path / "absent"
    elif case == "wrong-mode":
        path = tmp_path / "wrong-mode"
        path.mkdir(mode=0o755)
        path.chmod(0o755)
    else:
        path = tmp_path / "leaf-link"
        path.symlink_to(approved_attachment["private_root"], target_is_directory=True)

    def unexpected(*args):
        pytest.fail("the refused root reached a socket exchange")

    monkeypatch.setattr(transport.RerankLocalClient, "_socket_exchange", unexpected)
    _fixed_refusal(approved_attachment | {"private_root": str(path)})


def test_crossed_end_after_checked_root_withholds_attachment(approved_attachment, monkeypatch):
    root_checks = []
    real_check_root = transport._validate_private_root
    end = approved_attachment["end"]

    def check_root(root):
        result = real_check_root(root)
        root_checks.append(root)
        return result

    def monotonic():
        return end if root_checks else end - 1.0

    monkeypatch.setattr(transport, "_validate_private_root", check_root)
    monkeypatch.setattr(attachment.query, "time", SimpleNamespace(monotonic=monotonic))
    _fixed_refusal(approved_attachment)
    assert root_checks == [approved_attachment["private_root"]]


def test_root_interruption_preserves_identity(approved_attachment, monkeypatch):
    interruption = KeyboardInterrupt("bounded attachment inspection interruption")

    def interrupted(root):
        assert root == approved_attachment["private_root"]
        raise interruption

    monkeypatch.setattr(transport, "_validate_private_root", interrupted)
    with pytest.raises(KeyboardInterrupt) as caught:
        attachment.prepare_serving_rerank_attachment(**approved_attachment)
    assert caught.value is interruption


@pytest.mark.parametrize("case", ["ready", "missing-worker", "stale-worker", "missing-gate",
                                   "wrong-model-reply", "wrong-tokenizer-reply"])
def test_prepared_attachment_reaches_actual_configured_readiness(
    configured_online_world, approved_attachment, tmp_path, monkeypatch, case,  # noqa: F811
):
    world = configured_online_world
    fixtures = entry_test
    inputs = approved_attachment
    if case == "missing-worker":
        inputs["worker"] = None
    elif case == "stale-worker":
        inputs["worker"] = replace(inputs["worker"], epoch=fixtures.GENERATION - 1)
    elif case == "missing-gate":
        inputs["gate_evidence"] = {"RERANK-01": inputs["gate_evidence"]["RERANK-01"]}

    model_fingerprint = "sha256:" + inputs["manifest"].lock.artifact_sha256
    tokenizer_fingerprint = inputs["serving_scope"].tokenizer_definition_fingerprint
    holder = {}
    collaborator = transport_test.ControlledCollaborator(holder)
    worker = transport.RerankLocalTransport(
        inputs["private_root"], transport_test.UID, collaborator,
        model_fingerprint="sha256:" + "b" * 64 if case == "wrong-model-reply"
        else model_fingerprint,
        tokenizer_fingerprint="sha256:" + "b" * 64 if case == "wrong-tokenizer-reply"
        else tokenizer_fingerprint,
        clock=time.monotonic,
    )
    holder["transport"] = worker
    policy_root = fixtures._make_root(tmp_path / "attachment-policy", fixtures.GENERATION,
                                      fixtures._PAYLOAD)
    reader = fixtures.ppc.PolicyCaptureReader(str(policy_root))
    payload = fixtures._configured_gateway_payload()
    config_path = str(fixtures._write_fixture(tmp_path, "attachment.json", payload))
    gateway, _, gateway_effects = fixtures._gateway_inputs(monkeypatch, payload, world["final_id"])
    calls, exchanges, exchange_sockets = [], [], []
    loaded, selected, runs, processes, policies = [], [], [], [], []
    real_load = fixtures.cfg.load_config
    real_prepare = fixtures.rsq._prepare_retained_rerank_runtime
    real_observe_policy = fixtures.psop.observe_current_serving_policy
    real_bootstrap = fixtures.pol.bootstrap_private_listener
    real_turn = fixtures.turn.serve_private_serving_turn
    real_connect = transport.RerankLocalClient._connect
    stop = fixtures._StopState()

    def load(path):
        config = real_load(path)
        loaded.append((path, config))
        return config

    def prepare(*args, **kwargs):
        runs.append((args, kwargs))
        prepared = real_prepare(*args, **kwargs)
        runs[-1] += (prepared,)
        return prepared

    def observe_policy(supplied_reader, *, end):
        result = real_observe_policy(supplied_reader, end=end)
        policies.append((supplied_reader, end, result))
        return result

    def connect(client, conn, end):
        assert client is startup.client
        exchange_sockets.append(conn)
        return real_connect(client, conn, end)

    peers = []
    served = []
    listeners = []
    with ExitStack() as cleanup:
        worker.open()
        cleanup.callback(worker.close)
        assert worker.warm() is True
        worker_listener = worker._listener
        inputs["end"] = startup_end = time.monotonic() + 30.0
        def unexpected_exchange(*args):
            pytest.fail("attachment construction reached a worker exchange")

        with monkeypatch.context() as construction:
            construction.setattr(
                transport.RerankLocalClient, "_socket_exchange", unexpected_exchange)
            startup = attachment.prepare_serving_rerank_attachment(**inputs)
        assert type(startup) is fixtures.entry.PrivateServingStartupRerank
        for name in ("manifest", "worker", "serving_scope", "gate_evidence", "definition",
                     "runtime", "limit"):
            assert getattr(startup, name) is inputs[name]
        assert type(startup.client) is transport.RerankLocalClient
        assert startup.client._expected_model == model_fingerprint
        assert startup.client._expected_tokenizer == tokenizer_fingerprint
        assert collaborator.warm_calls == 1 and collaborator.stop_calls == 0

        def bootstrap(host, port, backlog):
            assert (host, port, backlog) == (fixtures.pol.EXACT_LOOPBACK_HOST, 0, 64)
            listener = real_bootstrap(host, port, backlog)
            cleanup.callback(listener.close)
            listeners.append(listener)
            for _ in range(2):
                peer = cleanup.enter_context(socket.create_connection(listener.getsockname(), 5))
                peers.append(peer)
                peer.sendall(fixtures._ready_head())
            return listener

        def serve_turn(listener, **kwargs):
            result = real_turn(listener, **kwargs)
            served.append((kwargs, result))
            stop.requested = len(served) == 2
            return result

        fixtures._observe_rerank_exchange(monkeypatch, startup.client, calls, exchanges)
        fixtures._selection_spy(monkeypatch, selected)
        fixtures._process_spy(monkeypatch, processes)
        monkeypatch.setattr(fixtures.cfg, "load_config", load)
        monkeypatch.setattr(fixtures.rsq, "_prepare_retained_rerank_runtime", prepare)
        monkeypatch.setattr(fixtures.psop, "observe_current_serving_policy", observe_policy)
        monkeypatch.setattr(transport.RerankLocalClient, "_connect", connect)
        monkeypatch.setattr(fixtures.pol, "bootstrap_private_listener", bootstrap)
        monkeypatch.setattr(fixtures.turn, "serve_private_serving_turn", serve_turn)
        outcome = fixtures._entry(
            config_path, stop, **fixtures._gateway_entry_resources(world, reader),
            startup_selection=fixtures._startup(startup_end=startup_end), startup_gateway=gateway,
            startup_rerank=startup,
        )
        assert type(outcome) is fixtures.proc.PrivateServingProcessOutcome
        assert (outcome.kind, outcome.reason) == (fixtures.proc.KIND_STOPPED, None)
        assert len(listeners) == 1 and listeners[0].fileno() == -1
        assert len(loaded) == len(selected) == len(runs) == len(processes) == 1
        assert loaded[0][0] == config_path
        selection_args, _, (selection, _) = selected[0]
        assert selection_args[0] is runs[0][0][1] is loaded[0][1]
        assert runs[0][0][0] is startup.client
        assert runs[0][1]["end"] is startup_end
        assert runs[0][1]["expected_epoch"] == selection.policy_epoch == fixtures.GENERATION
        assert processes[0][2] is outcome
        assert len(policies) == len(served) == 2
        for (used_reader, end, policy), (turn_args, result) in zip(policies, served, strict=True):
            assert used_reader is reader and end != startup_end
            assert policy == fixtures.pss.PolicyObservation(fixtures.GENERATION, True)
            assert turn_args["profile"] is processes[0][1]["profile"]
            assert turn_args["composition"] is processes[0][1]["composition"]
            assert result.kind == fixtures.turn.KIND_SERVED

        one_exchange = case in ("ready", "wrong-model-reply", "wrong-tokenizer-reply")
        assert len(calls) == len(exchanges) == len(exchange_sockets) == int(one_exchange)
        if one_exchange:
            assert calls[0][0] is startup_end
            assert exchanges[0] == ("GET", transport.READINESS_PATH, b"", startup_end)
            assert exchange_sockets[0].fileno() == -1
        if case == "ready":
            runtime = runs[0][2]
            assert type(runtime) is fixtures.rsq.RetainedRerankRuntime
            assert runtime.client is startup.client and runtime.worker is calls[0][1]
            assert runtime.worker.model_fingerprint == model_fingerprint
            assert runtime.worker.tokenizer_fingerprint == tokenizer_fingerprint
            assert processes[0][1]["composition"] is runtime
            profile = processes[0][1]["profile"]
            assert type(profile) is fixtures.pss.ProfileObservation
            assert profile.report is runtime.profile and profile.epoch == selection.policy_epoch
            code, body = 200, b"ready"
        else:
            assert len(runs[0]) == 2
            assert processes[0][1]["composition"] is processes[0][1]["profile"] is None
            code, body = 503, b"unavailable"
        head = fixtures._head_bytes(code, fixtures.hpr.CONTENT_STATUS, len(body))
        assert [fixtures._read_all(peer) for peer in peers] == [head + body] * 2
        assert worker._listener is worker_listener and worker_listener.fileno() >= 0
        assert collaborator.warm_calls == 1 and collaborator.stop_calls == 0
        assert collaborator.starts == collaborator.cancelled == gateway_effects == []
    assert not worker.socket_path.exists()
