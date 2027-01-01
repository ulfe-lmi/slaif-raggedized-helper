"""Fresh session boundaries with the owned parent and native CPU fixtures."""

import dataclasses
import sys

import pytest

from slaif_raggedized_helper import embedding_tokenizer, embedding_vectors
from slaif_raggedized_helper import gpu_embedding_worker as parent
from slaif_raggedized_helper import gpu_worker_identity as identity
from slaif_raggedized_helper import gpu_worker_launch as launch
from slaif_raggedized_helper import isolated_gpu_embedding as bridge
from test_isolated_gpu_embedding_composition import owned_parent as owned_parent


def test_fresh_observations_and_equal_plan(owned_parent):
    worker, runtime, reservation = owned_parent
    kind = embedding_tokenizer.TokenIDSession
    plan = bridge.predict(worker._prepared, runtime)
    watched = {
        bridge.predict.__code__: "detached",
        bridge._prepared_token.__code__: "prepared token",
        identity.observe.__code__: "observe",
        identity.predict.__code__: "worker prediction",
        launch.PreparedLaunch.revalidate.__code__: "preparation",
        kind.__init__.__code__: "startup",
        kind.encode.__code__: "native",
        bridge.GPUTextEmbeddingSession._exchange_group.__code__: "group",
        bridge.GPUTextEmbeddingSession._receipt.__code__: "receipt",
        parent.GPUEmbeddingWorker.forward_cls.__code__: "forward",
        embedding_vectors.normalize_rows.__code__: "normalize",
    }
    events = []

    def trace(frame, event, arg):
        if event != "call":
            return
        label = watched.get(frame.f_code)
        if label in ("preparation", "worker prediction"):
            caller = frame.f_back
            while caller is not None:
                boundary = watched.get(caller.f_code)
                if boundary in ("observe", "prepared token", "forward"):
                    return
                caller = caller.f_back
        if label == "group":
            events.append((label, tuple(frame.f_locals["texts"])))
        elif label == "native":
            events.append((label, frame.f_locals["text"]))
        elif label == "receipt":
            events.append((label, frame.f_locals["text"], frame.f_locals["receipt"].ids))
        elif label is not None:
            events.append(label)

    prior = sys.getprofile()
    sys.setprofile(trace)
    try:
        with bridge.GPUTextEmbeddingSession(worker, runtime) as session:
            assert session._plan == plan
            assert events == ["observe", "prepared token", "observe", "startup", "observe"]
            events.clear()
            first = session.encode(["hello café 世界", "hello"])
            assert events == [
                "observe",
                ("group", ("hello café 世界", "hello")),
                ("receipt", "hello café 世界", (1, 3, 4, 5, 2)),
                ("receipt", "hello", (1, 3, 2)),
                "observe",
                "forward",
                "observe",
                "normalize",
                "observe",
            ]
            assert [r.ids for r in first.receipts] == [(1, 3, 4, 5, 2), (1, 3, 2)]
            old = session._native._child
            session._native._calls = session._native._policy.max_calls
            events.clear()
            second = session.encode(["hello"])
            assert events == [
                "observe",
                "startup",
                "observe",
                ("native", "hello"),
                ("receipt", "hello", (1, 3, 2)),
                "observe",
                "forward",
                "observe",
                "normalize",
                "observe",
            ]
            assert second.receipts[0].ids == (1, 3, 2)
            assert first.execution_record == second.execution_record == plan.execution_record
            assert old.poll() is not None
            child = session._native._child
    finally:
        sys.setprofile(prior)
    assert child.poll() is not None
    assert worker._state == "live"
    reservation.assert_owned()


@pytest.mark.parametrize("interrupt", [False, True])
def test_prestartup_observation_refuses_change_or_interruption(
    owned_parent, monkeypatch, interrupt
):
    worker, runtime, reservation = owned_parent
    observe = identity.observe
    startup = worker._prepared.startup
    calls = []

    def checked_observation(owner):
        actual = observe(owner)
        calls.append(actual)
        if len(calls) == 2:
            if interrupt:
                raise KeyboardInterrupt("synthetic observation interruption")
            owner._prepared.startup = startup + b" "
        return actual

    monkeypatch.setattr(identity, "observe", checked_observation)
    session = bridge.GPUTextEmbeddingSession.__new__(bridge.GPUTextEmbeddingSession)
    try:
        with pytest.raises(KeyboardInterrupt if interrupt else bridge.SessionRefused):
            session.__init__(worker, runtime)
    finally:
        worker._prepared.startup = startup
    assert len(calls) == 2
    assert not hasattr(session, "_native")
    assert worker._state == "live"
    reservation.assert_owned()


def test_assembled_worker_plan_disagrees_before_startup(owned_parent, monkeypatch):
    worker, runtime, reservation = owned_parent
    compose = bridge._compose_plan

    def differing_plan(observed, definition, token, native, source_map):
        record = bridge.wire.parse(observed.record_bytes)
        marker = "0" * 64
        assert record["parent_sha256"] != marker
        record["parent_sha256"] = marker
        raw = bridge.wire.encode(record)
        different = dataclasses.replace(
            observed, record_bytes=raw, fingerprint=identity.validate_record(raw)
        )
        return compose(different, definition, token, native, source_map)

    monkeypatch.setattr(bridge, "_compose_plan", differing_plan)
    session = bridge.GPUTextEmbeddingSession.__new__(bridge.GPUTextEmbeddingSession)
    with pytest.raises(bridge.SessionRefused, match="embedding session refused"):
        session.__init__(worker, runtime)
    assert not hasattr(session, "_native")
    assert worker._state == "live"
    reservation.assert_owned()
