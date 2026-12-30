"""One checked current-evidence sample over disposable files and a local worker."""

from dataclasses import FrozenInstanceError, replace
from pathlib import Path
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import context_command_input as commands
from slaif_raggedized_helper import private_online_serving_current_recheck as recheck
from slaif_raggedized_helper import rerank_local_transport as wire

import test_private_online_serving_annotation_authority as authority_fixture
from test_private_online_serving_gateway_current_file import gateway_inputs  # noqa: F401
from test_private_online_serving_supply_journey import _approved_files
import test_rerank_local_transport as transport_fixture
import test_rerank_normal_composition as runtime_fixture
from test_rerank_pair_request import expected_fingerprint, native_fixture

_SNAPSHOT = "sha256:" + "a" * 64
_OTHER = "sha256:" + "b" * 64
_GENERATION = 2
_STAGES = (
    ("annotation", recheck.annotation, "read_approved_serving_annotation_authority"),
    ("gateway", recheck.gateway, "read_approved_serving_gateway_current"),
    ("rerank", recheck.rerank, "read_approved_serving_rerank_current"),
    ("pointer", recheck.selection, "_confirm_selected_enriched_startup_pointer"),
    ("worker", wire.RerankLocalClient, "_readiness_fixed_end"),
)


@pytest.fixture
def observed(tmp_path, gateway_inputs):  # noqa: F811
    """Prepare approved observations and retain a startup-validated client."""
    _, _, _, gateway_current = gateway_inputs
    native_runtime, definition = native_fixture(tmp_path)
    tokenizer = "sha256:" + expected_fingerprint(definition)
    config, manifest, worker, scope, gates = runtime_fixture._profile_inputs(tokenizer)
    root = transport_fixture._root(tmp_path)
    client = transport_fixture._client(
        root, expected_model_fingerprint=runtime_fixture.MODEL_FP,
        expected_tokenizer_fingerprint=tokenizer,
    )
    holder = {}
    collaborator = transport_fixture.ControlledCollaborator(holder)
    transport = wire.RerankLocalTransport(
        root, transport_fixture.UID, collaborator,
        model_fingerprint=runtime_fixture.MODEL_FP, tokenizer_fingerprint=tokenizer,
        clock=time.monotonic,
    )
    holder["transport"] = transport

    current = tmp_path / "approved"
    current.mkdir(mode=0o700)
    files = _approved_files(current, gateway_current, SimpleNamespace(
        worker=worker, gate_evidence=gates,
    ))
    pins = recheck.ServingCurrentPins(
        files["gateway_current_path"], files["expected_gateway_current_sha256"],
        files["rerank_current_path"], files["expected_rerank_current_sha256"],
    )
    annotation_path, annotation_pin = authority_fixture._approved_file(
        tmp_path, authority_fixture._wire(authority_fixture._document()),
    )
    snapshots = tmp_path / "selection"
    snapshots.mkdir(mode=0o700)
    (snapshots / "snapshots").mkdir(mode=0o700)
    pointer = snapshots / "current.json"
    pointer.write_bytes(recheck.selection._encode_enriched(_GENERATION, _SNAPSHOT))
    pointer.chmod(0o400)

    transport.open()
    try:
        assert transport.warm() is True
        startup_end = time.monotonic() + 15.0
        approved = recheck.annotation.read_approved_serving_annotation_authority(
            annotation_path, annotation_pin, startup_end,
        )
        assert approved is not None
        assert recheck.gateway.read_approved_serving_gateway_current(
            pins.gateway_path, pins.gateway_sha256, startup_end,
        ) == gateway_current
        rerank_current = recheck.rerank.read_approved_serving_rerank_current(
            pins.rerank_path, pins.rerank_sha256, startup_end,
        )
        assert rerank_current is not None
        composition = recheck.query._prepare_retained_rerank_runtime(
            client, config, manifest, rerank_current.worker,
            end=startup_end, expected_epoch=worker.epoch,
            gate_evidence=rerank_current.gate_evidence,
            serving_scope=scope, definition=definition, runtime=native_runtime,
            limit=runtime_fixture.LIMIT,
        )
        yield SimpleNamespace(
            arguments=dict(
                pins=pins, policy_observation=approved.bind(startup_end), policy=approved.policy,
                store_root=str(snapshots), expected_snapshot_id=_SNAPSHOT,
                expected_generation=_GENERATION, composition=composition,
                end=time.monotonic() + 10.0,
            ),
            paths={
                "annotation": Path(annotation_path),
                "gateway": Path(pins.gateway_path),
                "rerank": Path(pins.rerank_path),
                "pointer": pointer,
            },
            root=root, client=client, transport=transport, collaborator=collaborator,
        )
        assert transport.pending_count == transport.inflight_count == 0
        assert not transport.results(transport_fixture.OWNER)
        assert collaborator.starts == collaborator.cancelled == []
        assert collaborator.warm_calls == 1
    finally:
        client.close()
        assert transport.close() is True
        assert collaborator.stop_calls == 1
        assert not (root / wire.RERANK_SOCKET_NAME).exists()


def _trace(monkeypatch, *, before=None, after=None):
    calls = []

    def spy(stage, original):
        def observe(*args):
            calls.append((stage, args))
            if before is not None:
                before(stage, args)
            value = original(*args)
            return after(stage, value) if after is not None else value

        return observe

    for stage, module, name in _STAGES:
        monkeypatch.setattr(module, name, spy(stage, getattr(module, name)))
    return calls


def _through(calls, stage):
    labels = [item[0] for item in _STAGES]
    assert [name for name, _ in calls] == labels[:labels.index(stage) + 1]


def _unexpected(*args, **kwargs):
    pytest.fail("the recheck reached work outside the sampled evidence")


def test_same_approved_inputs_are_sampled_once_under_the_fresh_end(observed, monkeypatch):
    args = observed.arguments
    binding = args["policy_observation"]
    approved = binding._approved
    # The observed approval also survives when its old binding is spent.
    spent = approved.bind(time.monotonic() - 1.0)
    args = args | {"policy_observation": spent}
    pins, end = args["pins"], args["end"]
    calls = _trace(monkeypatch)

    exchanges, released = [], []
    original_exchange = wire.RerankLocalClient._exchange
    owner = recheck.selection.reader._Owner
    original_cleanup = owner.cleanup

    def exchange(client, method, path, body, limit, cutoff):
        exchanges.append((client, method, path, body, cutoff))
        return original_exchange(client, method, path, body, limit, cutoff)

    def cleanup(inventory):
        result = original_cleanup(inventory)
        assert result is None and not inventory.fds and not inventory.unknown
        released.append(inventory)
        return result

    inputs = {path: path.read_bytes() for path in observed.paths.values()}
    with monkeypatch.context() as sample:
        sample.setattr(wire.RerankLocalClient, "_exchange", exchange)
        sample.setattr(wire.RerankLocalClient, "close", _unexpected)
        sample.setattr(wire.RerankLocalTransport, "close", _unexpected)
        sample.setattr(owner, "cleanup", cleanup)
        sample.setattr(recheck.query, "_prepare_retained_rerank_runtime", _unexpected)
        sample.setattr(recheck.selection._Operation, "load", _unexpected)
        assert recheck.recheck_serving_current(**args) is True

    assert calls == [
        ("annotation", (approved._path, approved._expected_sha256, end)),
        ("gateway", (pins.gateway_path, pins.gateway_sha256, end)),
        ("rerank", (pins.rerank_path, pins.rerank_sha256, end)),
        ("pointer", (end, _SNAPSHOT, _GENERATION, args["store_root"])),
        ("worker", (observed.client, end)),
    ]
    ends = [call[-1] for _, call in calls[:3]] + [calls[3][1][0], calls[4][1][1]]
    assert all(cutoff is end for cutoff in ends)
    assert exchanges == [(observed.client, "GET", wire.READINESS_PATH, b"", end)]
    assert len(set(released)) == 4
    assert {path: path.read_bytes() for path in inputs} == inputs
    assert spent._end < time.monotonic()
    assert binding._end is not end and binding._approved is approved


@pytest.mark.parametrize(("stage", "change"), (
    ("annotation", "changed"),
    ("gateway", "missing"),
    ("gateway", "changed"),
    ("rerank", "missing"),
    ("rerank", "changed"),
    ("pointer", "identity"),
    ("pointer", "generation"),
))
def test_changed_local_evidence_stops_at_its_stage(observed, monkeypatch, stage, change):
    path = observed.paths[stage]
    if change == "missing":
        path.unlink()
    else:
        raw = path.read_bytes() + b" "
        if stage == "pointer":
            snapshot = _OTHER if change == "identity" else _SNAPSHOT
            generation = _GENERATION + (change == "generation")
            raw = recheck.selection._encode_enriched(generation, snapshot)
        path.chmod(0o600)
        path.write_bytes(raw)
        path.chmod(0o400)

    calls = _trace(monkeypatch)
    assert recheck.recheck_serving_current(**observed.arguments) is False
    _through(calls, stage)


@pytest.mark.parametrize("state", ("drained", "unavailable", "model", "tokenizer"))
def test_worker_observation_withholds_on_loss_or_disagreement(observed, monkeypatch, state):
    replies = []

    def observe(stage, result):
        if stage != "worker":
            return result
        replies.append(result)
        if state == "model":
            return replace(result, model_fingerprint=_OTHER)
        if state == "tokenizer":
            return replace(result, tokenizer_fingerprint=_OTHER)
        return result

    if state == "drained":
        observed.transport.begin_drain()
    if state == "unavailable":
        assert observed.transport.close() is True

    calls = _trace(monkeypatch, after=observe)
    assert recheck.recheck_serving_current(**observed.arguments) is False
    _through(calls, "worker")
    if state == "unavailable":
        assert replies == []
    else:
        expected_status = "running" if state == "drained" else "warmed"
        assert [reply.status for reply in replies] == [expected_status]


@pytest.mark.parametrize("field", (
    "pins", "gateway_path", "rerank_sha256", "policy_observation", "policy",
    "store_root", "expected_snapshot_id", "expected_generation", "composition", "worker",
    "end", "spent",
))
def test_invalid_or_spent_binding_starts_no_observation(observed, monkeypatch, field):
    args = observed.arguments.copy()
    invalid = {
        "pins": object(),
        "policy_observation": _unexpected,
        "policy": _OTHER,
        "store_root": Path(args["store_root"]),
        "expected_snapshot_id": "unqualified",
        "expected_generation": True,
        "composition": SimpleNamespace(client=observed.client),
        "end": float("nan"),
    }
    if field in ("gateway_path", "rerank_sha256"):
        args["pins"] = replace(args["pins"], **{field: "malformed"})
    elif field == "worker":
        args["composition"] = replace(args["composition"], worker=object())
    elif field == "spent":
        args["end"] = time.monotonic() - 1.0
    else:
        args[field] = invalid[field]

    calls = _trace(monkeypatch)
    assert recheck.recheck_serving_current(**args) is False
    assert calls == []


@pytest.mark.parametrize("boundary", [stage for stage, _, _ in _STAGES])
def test_cutoff_during_observation_withholds_all_later_work(observed, monkeypatch, boundary):
    end = observed.arguments["end"]

    def cross(stage, value):
        if stage == boundary:
            monkeypatch.setattr(commands, "time", SimpleNamespace(monotonic=lambda: end))
        return value

    calls = _trace(monkeypatch, after=cross)
    assert recheck.recheck_serving_current(**observed.arguments) is False
    _through(calls, boundary)


@pytest.mark.parametrize(
    "failure", (OSError("synthetic read fault"), KeyboardInterrupt()),
    ids=("ordinary", "interruption"),
)
def test_stage_error_short_circuits_and_preserves_interruption(observed, monkeypatch, failure):
    def fault(stage, args):
        if stage == "rerank":
            raise failure

    calls = _trace(monkeypatch, before=fault)
    if isinstance(failure, Exception):
        assert recheck.recheck_serving_current(**observed.arguments) is False
    else:
        with pytest.raises(KeyboardInterrupt) as caught:
            recheck.recheck_serving_current(**observed.arguments)
        assert caught.value is failure
    _through(calls, "rerank")


def test_pins_are_frozen_slotted_and_redacted():
    pins = recheck.ServingCurrentPins("/gateway", "a" * 64, "/rerank", "b" * 64)
    assert repr(pins) == "ServingCurrentPins()"
    assert not hasattr(pins, "__dict__")
    with pytest.raises(FrozenInstanceError):
        pins.gateway_path = "/other"
