"""Synthetic offline launch and real owned worker first-idle policy binding."""

import hashlib
import os
from contextlib import ExitStack
from pathlib import Path
import subprocess

import pytest

from slaif_raggedized_helper import gpu_embedding_worker as parent
from slaif_raggedized_helper import gpu_worker_identity as identity
from slaif_raggedized_helper import gpu_worker_launch as launch
from slaif_raggedized_helper import gpu_worker_protocol as wire
from test_gpu_worker_launch import _prepared_fixture


def test_explicit_idle_binds_launch_and_observed_child(tmp_path, monkeypatch):
    args, reservation = _prepared_fixture(tmp_path, monkeypatch)
    with ExitStack() as cleanup:
        cleanup.callback(reservation.close)
        plan_maps = []
        digest = wire.identity

        def capture_plan(value):
            if "wire_policy" in value:
                plan_maps.append(value["wire_policy"])
            return digest(value)

        policy = wire.Policy(calls=2, batch_first_idle_seconds_v1=60)
        with monkeypatch.context() as context:
            context.setattr(wire, "identity", capture_plan)
            legacy = launch.prepare(**args)
            cleanup.callback(legacy.close)
            prepared = launch.prepare(**dict(args, wire_policy=policy))
            cleanup.callback(prepared.close)
        assert plan_maps == [wire.policy_map(args["wire_policy"]), wire.policy_map(policy)]
        legacy_prediction = identity.predict(legacy)
        predicted = identity.predict(prepared)
        assert predicted.fingerprint != legacy_prediction.fingerprint
        legacy_record_id = identity.validate_record(legacy_prediction.record_bytes)
        assert legacy_record_id == legacy_prediction.fingerprint

        startup = wire.parse(prepared.startup)
        record = wire.parse(predicted.record_bytes)
        assert startup["policy"] == record["wire_policy"] == wire.policy_map(policy)
        assert startup["policy_id"] == record["wire_policy_id"] == wire.policy_id(policy)
        assert startup["code_id"] == record["code_id"] == wire.code_id()
        assert prepared.plan_id != legacy.plan_id
        for bad in (wire.policy_map(args["wire_policy"]),
                    dict(startup["policy"], batch_first_idle_seconds_v1=0),
                    dict(startup["policy"], batch_first_idle_seconds_v1=61),
                    dict(startup["policy"], extra=1)):
            with pytest.raises(identity.IdentityRefused):
                identity.validate_record(wire.encode(dict(record, wire_policy=bad)))

        script = (Path(prepared._owner.directory) / "worker.py").read_text()
        marker = 'if __name__ == "__main__":\n    sys.exit(main())'
        facade = """
class SyntheticBackend:
    def __init__(self, manifest, root, definition, tokenizer, inventory, lease, uuid):
        self.space = embedding_space.admit(manifest, root, definition, tokenizer, inventory)
        self._vocab = 20
    def forward_cls(self, rows):
        return [[float(row[0])] * 1024 for row in rows]
    def close(self):
        pass
gpu_embedding_backend.GPUEmbeddingBackend = SyntheticBackend
"""
        assert script.count(marker) == 1
        harness = script.replace(marker, facade + "\n" + marker).encode()
        path = tmp_path / "synthetic-worker.py"
        path.write_bytes(harness)
        path.chmod(0o400)
        print("harness_sha256=" + hashlib.sha256(harness).hexdigest())
        descriptor = os.open(path, os.O_RDONLY | os.O_CLOEXEC)
        cleanup.callback(os.close, descriptor)
        worker_fd = prepared._descriptors["worker"]
        original = subprocess.Popen.__init__

        def synthetic_child(process, argv, **kwargs):
            argv = list(argv)
            index = argv.index("/worker.py")
            assert argv[index - 1] == f"/proc/self/fd/{worker_fd}"
            argv[index - 1] = f"/proc/self/fd/{descriptor}"
            kwargs["pass_fds"] = tuple(
                descriptor if fd == worker_fd else fd for fd in kwargs["pass_fds"]
            )
            return original(process, argv, **kwargs)

        with monkeypatch.context() as context:
            context.setattr(subprocess.Popen, "__init__", synthetic_child)
            worker = parent.GPUEmbeddingWorker(prepared)
        cleanup.callback(worker.close)
        observed = identity.observe(worker)
        assert observed.record_bytes == predicted.record_bytes
        assert observed.fingerprint == predicted.fingerprint
        assert wire.parse(observed.ready_binding_bytes)["policy_id"] == wire.policy_id(policy)
        assert worker.forward_cls([[2, 3]]).rows[0][0] == 2.0
        worker.close()
        assert worker._process.poll() is not None
        with pytest.raises(identity.IdentityRefused):
            identity.observe(worker)
        reservation.assert_owned()
