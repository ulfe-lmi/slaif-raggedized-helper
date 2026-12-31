"""Bounded observation of an actual model-free worker owner."""

import select
from pathlib import Path

import pytest

from slaif_raggedized_helper import gpu_embedding_worker as parent
from slaif_raggedized_helper import gpu_worker_identity as identity
from slaif_raggedized_helper import gpu_worker_launch as launch
from test_isolated_gpu_embedding_composition import owned_parent  # noqa: F401


class ObservationInterrupted(BaseException):
    pass


def test_observation_checks_both_sides_of_record_assembly(request, monkeypatch, tmp_path):
    events = []
    real_revalidate = launch.PreparedLaunch.revalidate
    real_compose = identity._compose_record
    real_boundary = identity._live_boundary

    # Construction captures the instrumented method in the real dependency guard.
    # The observer's trace starts after the constructor has completed.
    worker = None

    def trace_check(prepared):
        if worker is not None:
            assert prepared is worker._prepared
            events.append("check")
        return real_revalidate(prepared)

    monkeypatch.setattr(launch.PreparedLaunch, "revalidate", trace_check)
    worker, _, reservation = request.getfixturevalue("owned_parent")
    prepared = worker._prepared
    lock = worker._owned_lock()

    def compose(value):
        assert value is prepared
        events.append("compose")
        return real_compose(value)

    def boundary(owner, module):
        assert owner is worker and module is parent and lock.locked()
        events.append("boundary")
        result = real_boundary(owner, module)
        events.append("ready")
        return result

    monkeypatch.setattr(identity, "_compose_record", compose)
    monkeypatch.setattr(identity, "_live_boundary", boundary)
    predicted = identity.predict(prepared)
    assert events == ["check", "compose", "check"]
    expected = identity.ObservedWorkerIdentity(
        predicted.record_bytes, predicted.fingerprint, parent._records[id(worker)][9][1]
    )
    live_checks = ["boundary", "check", "check", "ready"]
    for _ in range(2):
        events.clear()
        assert identity.observe(worker) == expected
        assert events == [*live_checks, "compose", *live_checks]
        assert not lock.locked()

    config = tmp_path / "artifacts" / "config.json"
    original_config = config.read_bytes()

    def changed(value):
        result = compose(value)
        config.write_bytes(original_config + b" ")
        return result

    events.clear()
    with monkeypatch.context() as context:
        context.setattr(identity, "_compose_record", changed)
        try:
            with pytest.raises(identity.IdentityRefused, match="^identity refused$"):
                identity.observe(worker)
            assert events == [*live_checks, "compose", "boundary", "check"]
        finally:
            config.write_bytes(original_config)
    assert not lock.locked()

    interruption = ObservationInterrupted()

    def interrupted(value):
        compose(value)
        raise interruption

    events.clear()
    with monkeypatch.context() as context:
        context.setattr(identity, "_compose_record", interrupted)
        with pytest.raises(ObservationInterrupted) as caught:
            identity.observe(worker)
        assert caught.value is interruption
    assert events == [*live_checks, "compose"]
    assert not lock.locked()
    assert identity.observe(worker) == expected

    worker.close()
    assert id(worker) not in parent._records
    reservation.assert_owned()
    with pytest.raises(identity.IdentityRefused, match="^identity refused$"):
        identity.observe(worker)


def test_bound_worker_expiry_refuses_observation(request, monkeypatch):
    real_read_text = Path.read_text
    marker = 'if __name__ == "__main__":\n    sys.exit(main())'
    expiry = """
import signal

def expire(signum, frame):
    raise SystemExit(0)

signal.signal(signal.SIGALRM, expire)
signal.alarm(10)
"""

    def bounded_harness(path, *args, **kwargs):
        script = real_read_text(path, *args, **kwargs)
        if path.name == "worker.py":
            assert script.count(marker) == 1
            return script.replace(marker, expiry + "\n" + marker)
        return script

    # Only the existing model-free fixture's child harness has a short lifetime.
    # The real namespace and wrapper report the resulting process exit.
    with monkeypatch.context() as context:
        context.setattr(Path, "read_text", bounded_harness)
        worker, _, reservation = request.getfixturevalue("owned_parent")
    assert identity.observe(worker).record_bytes
    wrapper_fd = worker._wrapper_fd
    assert select.select([wrapper_fd], [], [], 17)[0] == [wrapper_fd]
    assert worker._state == "live"
    with pytest.raises(identity.IdentityRefused, match="^identity refused$"):
        identity.observe(worker)
    assert not worker._lock.locked()
    worker.close()
    assert id(worker) not in parent._records
    reservation.assert_owned()
