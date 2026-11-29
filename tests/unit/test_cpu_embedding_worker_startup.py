"""Private fixed startup end boundary tests for the owned CPU embedding worker."""

import os
import selectors
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pytest

from slaif_raggedized_helper import cpu_embedding_worker as worker
from test_cpu_embedding_backend import make_tree


class Clock:
    """Controlled monotonic seam; production observes only the frozen values."""

    def __init__(self):
        self._now = time.monotonic()

    def __call__(self):
        return self._now

    def advance(self, seconds):
        self._now += seconds


def make_owned(tmp_path):
    """Owned synthetic artifact tree, profile packages and runtime; no native worker."""
    root = tmp_path / "artifact"
    _, raw, inv, definition, tokenizer = make_tree(root)
    packages = tmp_path / "packages"
    (packages / "tokenizers").mkdir(parents=True)
    (packages / "tokenizers" / "__init__.py").write_bytes(b"")
    for name, version in worker._lock(worker._profile_path()).items():
        directory = packages / (name + ".dist-info")
        directory.mkdir()
        (directory / "METADATA").write_text(
            f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n"
        )
    native_root = tmp_path / "native-root"
    (native_root / "bin").mkdir(parents=True)
    (native_root / "bin" / "python3.12").write_bytes(b"owned synthetic")
    runtime = worker.native_tokenizers.Runtime(native_root, packages, "python3.12")
    return root, raw, inv, definition, tokenizer, runtime, packages


def new_worker():
    return worker.CPUEmbeddingWorker.__new__(worker.CPUEmbeddingWorker)


PROBE = (
    "import json, os, sys, time\n"
    "request = json.loads(sys.stdin.readline())\n"
    "time.sleep(float(os.environ['CPU_PROBE_SLEEP']))\n"
    "reply = {\n"
    "    'ready': True,\n"
    "    'space': os.environ['CPU_PROBE_SPACE'],\n"
    "    'definition': os.environ['CPU_PROBE_DEFINITION'],\n"
    "    'profile': os.environ['CPU_PROBE_PROFILE'],\n"
    "    'vocab': 20,\n"
    "    'contract': 'cpu-fp32-cls',\n"
    "    'policy_id': os.environ['CPU_PROBE_POLICY_ID'],\n"
    "    'code_id': os.environ['CPU_PROBE_CODE_ID'],\n"
    "}\n"
    "sys.stdout.write(json.dumps(reply) + '\\n')\n"
    "sys.stdout.flush()\n"
    "time.sleep(30)\n"
)


@contextmanager
def child_seam(tmp_path, children, binds, index, sleep_seconds, values, on_bind=None):
    """Explicitly controlled child seam with a test-owned handle.

    The probe is launched while no seam is armed; the production body then
    adopts the exact handle state, so its native worker argv is built but
    never launched locally.  The seam is disarmed on exit, before the next
    probe.
    """
    probe = tmp_path / f"readiness-probe-{index}.py"
    probe.write_text(PROBE)
    env = dict(os.environ)
    env["CPU_PROBE_SLEEP"] = repr(sleep_seconds)
    env.update(values)
    owned = subprocess.Popen(
        [sys.executable, str(probe)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        close_fds=True,
        env=env,
    )
    children.append(owned)
    real_init = subprocess.Popen.__init__
    try:
        def bind(child, argv, **kwargs):
            binds.append(argv)
            # Adopt the test-owned handle state; no second launch.
            child.__dict__.update(owned.__dict__)
            if on_bind is not None:
                on_bind()

        subprocess.Popen.__init__ = bind
        yield owned
    finally:
        subprocess.Popen.__init__ = real_init


def test_invalid_and_late_setup_or_preparation_refusal(tmp_path, monkeypatch):
    root, raw, inv, definition, tokenizer, runtime, packages = make_owned(tmp_path)
    calls = {"lock": 0, "profile": 0, "admit": 0, "verify": 0, "closed": 0, "popen": 0}
    admit_timeouts = []
    verify_timeouts = []
    identity_calls = []
    config_reads = []
    hook = {"lock": None, "profile": None, "admit": None, "closed": None}
    real_profile = worker._profile
    real_profile_path = worker._profile_path
    real_admit = worker.embedding_space.admit
    real_verify = worker.embedding_artifacts.verify_artifacts
    real_closed = worker.cpu_embedding_backend._closed_tree
    real_identity = worker._code_identity
    real_read_artifact = worker.native_tokenizers._read_artifact
    config_path = root / "config.json"

    def counted_profile(*args):
        calls["profile"] += 1
        result = real_profile(*args)
        if hook["profile"] is not None:
            hook["profile"]()
        return result

    def counted_admit(*args, **kwargs):
        calls["admit"] += 1
        admit_timeouts.append(kwargs.get("timeout"))
        result = real_admit(*args, **kwargs)
        if hook["admit"] is not None:
            hook["admit"]()
        return result

    def counted_verify(*args, **kwargs):
        calls["verify"] += 1
        verify_timeouts.append(kwargs.get("timeout"))
        return real_verify(*args, **kwargs)

    def counted_closed(*args):
        calls["closed"] += 1
        result = real_closed(*args)
        if hook["closed"] is not None:
            hook["closed"]()
        return result

    def counted_identity():
        identity_calls.append(1)
        return real_identity()

    def counted_read_artifact(path, *args, **kwargs):
        if path == config_path:
            config_reads.append(1)
        return real_read_artifact(path, *args, **kwargs)

    def counted_lock_path():
        calls["lock"] += 1
        result = real_profile_path()
        if hook["lock"] is not None:
            hook["lock"]()
        return result

    def forbidden_popen(*args, **kwargs):
        calls["popen"] += 1
        pytest.fail("child work after refused start")

    monkeypatch.setattr(worker, "_profile", counted_profile)
    monkeypatch.setattr(worker.embedding_space, "admit", counted_admit)
    monkeypatch.setattr(worker.embedding_artifacts, "verify_artifacts", counted_verify)
    monkeypatch.setattr(worker.cpu_embedding_backend, "_closed_tree", counted_closed)
    monkeypatch.setattr(worker, "_code_identity", counted_identity)
    monkeypatch.setattr(worker.native_tokenizers, "_read_artifact", counted_read_artifact)
    monkeypatch.setattr(worker.subprocess, "Popen", forbidden_popen)

    # Invalid ends refuse before any runtime, artifact or child work, and
    # the known-empty ownership stays empty.
    for end in (
        None,
        "30.0",
        30,
        True,
        float("nan"),
        float("inf"),
        time.monotonic() - 0.001,
        time.monotonic() + 30.5,
    ):
        obj = new_worker()
        with pytest.raises(worker.WorkerRefused, match="^worker refused$"):
            obj._start_fixed_end(raw, root, definition, tokenizer, inv.inventory_id, runtime, end)
        assert calls == {
            "lock": 0,
            "profile": 0,
            "admit": 0,
            "verify": 0,
            "closed": 0,
            "popen": 0,
        }
        assert identity_calls == [] and config_reads == []
        assert obj._child is None and obj._timer is None

    # Legacy clock order: a malformed nominal policy still refuses before
    # the first clock sample, as on the exact base.
    samples = []

    def sampling_clock():
        samples.append(1)
        return 1000.0

    monkeypatch.setattr(worker.time, "monotonic", sampling_clock)
    with pytest.raises(worker.WorkerRefused, match="^worker refused$"):
        worker.CPUEmbeddingWorker(
            raw, root, definition, tokenizer, inv.inventory_id, runtime, policy=object()
        )
    assert samples == []

    # The initial sample admits the original end: more than 30 seconds of
    # remaining time at the first exact sample refuses before any runtime
    # observation, and no second sample is taken.
    seen_clock = []

    def two_sample_clock():
        seen_clock.append(1)
        return 100.0 if len(seen_clock) == 1 else 100.25

    runtime_calls = []

    def no_runtime_path():
        runtime_calls.append(1)
        raise ValueError("synthetic runtime observation sentinel")

    monkeypatch.setattr(worker.time, "monotonic", two_sample_clock)
    monkeypatch.setattr(worker, "_profile_path", no_runtime_path)
    obj = new_worker()
    with pytest.raises(worker.WorkerRefused, match="^worker refused$"):
        obj._start_fixed_end(raw, root, definition, tokenizer, inv.inventory_id, runtime, 130.125)
    assert seen_clock == [1] and runtime_calls == []
    assert obj._child is None and obj._timer is None
    monkeypatch.setattr(worker, "_profile_path", real_profile_path)
    # The counted lock path keeps the genuine selection for the late cases.
    monkeypatch.setattr(worker, "_profile_path", counted_lock_path)

    clock = Clock()
    clock._now = 100.0
    monkeypatch.setattr(worker.time, "monotonic", clock)

    # Late actual space: the controlled clock expires the end after the
    # genuine bounded space admission returns; the verifier received the
    # current capped slice, and no subsequent artifact verifier, closed-tree
    # scan or launch follows.
    hook["admit"] = lambda: clock.advance(5.0)
    obj = new_worker()
    with pytest.raises(worker.WorkerRefused, match="^worker refused$"):
        obj._start_fixed_end(
            raw, root, definition, tokenizer, inv.inventory_id, runtime, clock() + 2.0
        )
    assert calls["profile"] == 1 and calls["admit"] == 1
    assert admit_timeouts == [2.0]
    assert calls["verify"] == 1 and verify_timeouts == [2.0]
    assert calls["closed"] == 0 and calls["popen"] == 0
    # The identity reads ran before this expiry; no config read or launch.
    assert identity_calls == [1] and config_reads == []
    assert obj._child is None and obj._timer is None

    # Late owned preparation: the end expires after the genuine profile
    # lock scan; no source identity reads, artifact verifier or launch
    # follow.
    hook["admit"] = None
    hook["profile"] = lambda: clock.advance(5.0)
    obj = new_worker()
    with pytest.raises(worker.WorkerRefused, match="^worker refused$"):
        obj._start_fixed_end(
            raw, root, definition, tokenizer, inv.inventory_id, runtime, clock() + 2.0
        )
    assert calls["profile"] == 2 and calls["admit"] == 1
    assert calls["verify"] == 1 and calls["closed"] == 0 and calls["popen"] == 0
    # No source identity reads after the genuine late profile.
    assert identity_calls == [1] and config_reads == []
    assert obj._child is None and obj._timer is None

    # Late closed-tree scan: the end expires after the genuine closed-tree
    # scan; no config read or launch follows.
    hook["profile"] = None
    hook["closed"] = lambda: clock.advance(3.0)
    obj = new_worker()
    with pytest.raises(worker.WorkerRefused, match="^worker refused$"):
        obj._start_fixed_end(
            raw, root, definition, tokenizer, inv.inventory_id, runtime, clock() + 2.0
        )
    assert calls["profile"] == 3 and calls["admit"] == 2 and calls["closed"] == 1
    # The genuine space admission verifies the artifacts itself, so the
    # bounded verifier ran inside both admissions and, here only, the
    # subsequent artifact verifier, each with the exact current slice.
    assert admit_timeouts == [2.0, 2.0] and verify_timeouts == [2.0, 2.0, 2.0]
    assert calls["popen"] == 0
    assert config_reads == []
    assert obj._child is None and obj._timer is None

    # Late profile-lock selection: the end expires after the genuine
    # source-layout observation returns; no package profile scan,
    # admission or launch follows.
    hook["closed"] = None
    hook["lock"] = lambda: clock.advance(3.0)
    obj = new_worker()
    with pytest.raises(worker.WorkerRefused, match="^worker refused$"):
        obj._start_fixed_end(
            raw, root, definition, tokenizer, inv.inventory_id, runtime, clock() + 2.0
        )
    # Each earlier late case also reached the genuine lock selection.
    assert calls["lock"] == 4 and calls["profile"] == 3
    assert calls["admit"] == 2 and calls["verify"] == 3 and calls["closed"] == 1
    assert calls["popen"] == 0
    # No further identity read, config read or launch follows; the two
    # recorded reads belong to the late space and late closed-tree cases.
    assert identity_calls == [1, 1] and config_reads == []
    assert obj._child is None and obj._timer is None

    def faulting_clock(fault):
        seen = []

        def clock_fault():
            seen.append(1)
            if len(seen) == 1:
                raise fault
            return 1000.0

        return clock_fault, seen

    # The first genuine monotonic observation is inside the owned guard: a
    # synthetic ordinary first clock failure surfaces the fixed ordinary
    # refusal and releases the known-empty owner.
    clock_fault, seen = faulting_clock(RuntimeError("clock"))
    monkeypatch.setattr(worker.time, "monotonic", clock_fault)
    obj = new_worker()
    with pytest.raises(worker.WorkerRefused, match="^worker refused$"):
        obj._start_fixed_end(raw, root, definition, tokenizer, inv.inventory_id, runtime, 1002.0)
    assert seen == [1]
    assert obj._child is None and obj._timer is None

    # The same first observation preserves a synthetic first interruption
    # identity and likewise releases the known-empty owner.
    interrupted = KeyboardInterrupt("clock interrupt")
    clock_fault, seen = faulting_clock(interrupted)
    monkeypatch.setattr(worker.time, "monotonic", clock_fault)
    obj = new_worker()
    with pytest.raises(KeyboardInterrupt, match="clock interrupt") as caught:
        obj._start_fixed_end(raw, root, definition, tokenizer, inv.inventory_id, runtime, 1002.0)
    assert caught.value is interrupted
    assert seen == [1]
    assert obj._child is None and obj._timer is None


def test_fixed_end_priority_and_handshake(tmp_path, monkeypatch):
    root, raw, inv, definition, tokenizer, runtime, packages = make_owned(tmp_path)
    space = worker.embedding_space.admit(raw, root, definition, tokenizer, inv.inventory_id)
    profile = worker._profile(worker._profile_path(), packages)
    code_id = worker._code_identity()

    def values_for(policy):
        return {
            "CPU_PROBE_SPACE": space.space_id,
            "CPU_PROBE_DEFINITION": space.definition_fingerprint,
            "CPU_PROBE_PROFILE": profile,
            "CPU_PROBE_POLICY_ID": worker._policy_identity(policy),
            "CPU_PROBE_CODE_ID": code_id,
        }

    children = []
    binds = []
    try:
        clock = Clock()
        clock._now = 100.0
        monkeypatch.setattr(worker.time, "monotonic", clock)
        admit_timeouts = []
        real_admit = worker.embedding_space.admit
        real_verify = worker.embedding_artifacts.verify_artifacts

        def timed_admit(*args, **kwargs):
            admit_timeouts.append(kwargs.get("timeout"))
            return real_admit(*args, **kwargs)

        def timed_verify(*args, **kwargs):
            return real_verify(*args, **kwargs)

        monkeypatch.setattr(worker.embedding_space, "admit", timed_admit)
        monkeypatch.setattr(worker.embedding_artifacts, "verify_artifacts", timed_verify)

        def ready_state(obj, policy):
            assert obj.vocab_size == 20
            assert obj._child is not None and obj._child.pid is not None
            assert obj.policy == policy
            assert obj.space.space_id == space.space_id
            assert obj.space.definition_fingerprint == space.definition_fingerprint
            assert obj.profile == profile
            assert obj.policy_fingerprint == worker._policy_identity(policy)
            assert obj.code_fingerprint == code_id

        def closed_state(obj, child):
            obj.close()
            assert child.poll() is not None
            assert obj._child is None and obj._timer is None

        # First original-end priority, bounded positive: the original caller
        # end is earlier than the legacy startup phase end, the genuine
        # verifiers receive the current capped slice, and a genuine bounded
        # handshake inside it yields a usable worker with unchanged policy
        # and code identity.
        with child_seam(tmp_path, children, binds, 1, 0.3, values_for(worker.Policy())) as child:
            obj = new_worker()
            obj._start_fixed_end(
                raw, root, definition, tokenizer, inv.inventory_id, runtime, clock() + 2.0
            )
            ready_state(obj, worker.Policy())
            assert obj._child.pid == child.pid
            assert len(binds) == 1 and binds[0][0] == "/usr/bin/timeout"
            assert "--signal=KILL" in binds[0] and "/usr/bin/bwrap" in binds[0]
            assert admit_timeouts == [2.0]
            closed_state(obj, child)

        # First original-end priority, late: the same original end is the
        # effective boundary, so readiness after it leaves no usable worker
        # and the owned child is cleaned.
        with child_seam(tmp_path, children, binds, 2, 2.0, values_for(worker.Policy())) as child:
            obj = new_worker()
            with pytest.raises(worker.WorkerRefused, match="^worker refused$"):
                obj._start_fixed_end(
                    raw, root, definition, tokenizer, inv.inventory_id, runtime, clock() + 1.0
                )
            assert child.poll() is not None
            assert obj._child is None and obj._timer is None

        # Late after child setup: the end expires between the actual
        # test-owned child setup and the handshake; the startup exchange is
        # not invoked and the owned child is cleaned.
        exchanges = []
        real_exchange = worker.CPUEmbeddingWorker._exchange

        def exchange_recorded(*args, **kwargs):
            exchanges.append(1)
            raise AssertionError("startup exchange invoked after late child setup")

        def late_after_setup():
            clock.advance(5.0)

        with child_seam(
            tmp_path,
            children,
            binds,
            3,
            3.0,
            values_for(worker.Policy()),
            on_bind=late_after_setup,
        ) as child:
            obj = new_worker()
            monkeypatch.setattr(worker.CPUEmbeddingWorker, "_exchange", exchange_recorded)
            with pytest.raises(worker.WorkerRefused, match="^worker refused$"):
                obj._start_fixed_end(
                    raw, root, definition, tokenizer, inv.inventory_id, runtime, clock() + 2.0
                )
            assert exchanges == []
            assert child.poll() is not None
            assert obj._child is None and obj._timer is None
            monkeypatch.setattr(worker.CPUEmbeddingWorker, "_exchange", real_exchange)

        # Creation sample: the end expires between the last real setup
        # phase and the actual creation sample immediately before Popen;
        # the child is never launched and nothing later runs.
        real_argv = worker._argv
        argv_calls = []

        def late_argv(*args):
            result = real_argv(*args)
            argv_calls.append(1)
            clock.advance(5.0)
            return result

        binds_before = len(binds)
        monkeypatch.setattr(worker, "_argv", late_argv)
        with child_seam(tmp_path, children, binds, 4, 3.0, values_for(worker.Policy())) as child:
            obj = new_worker()
            with pytest.raises(worker.WorkerRefused, match="^worker refused$"):
                obj._start_fixed_end(
                    raw, root, definition, tokenizer, inv.inventory_id, runtime, clock() + 2.0
                )
            assert argv_calls == [1] and len(binds) == binds_before
            assert obj._child is None and obj._timer is None
            monkeypatch.setattr(worker, "_argv", real_argv)

        # Compatible legacy phase, bounded positive: a generous caller end
        # leaves the original startup phase end as the effective boundary.
        phase_policy = worker.Policy(startup_seconds=1)
        with child_seam(tmp_path, children, binds, 5, 0.3, values_for(phase_policy)) as child:
            obj = new_worker()
            obj._start_fixed_end(
                raw,
                root,
                definition,
                tokenizer,
                inv.inventory_id,
                runtime,
                clock() + 29.9,
                phase_policy,
            )
            ready_state(obj, phase_policy)
            closed_state(obj, child)

        # Compatible legacy phase, late: the generous caller end does not
        # extend the startup, so late readiness refuses and cleans the
        # owned state.
        with child_seam(tmp_path, children, binds, 6, 1.6, values_for(phase_policy)) as child:
            obj = new_worker()
            with pytest.raises(worker.WorkerRefused, match="^worker refused$"):
                obj._start_fixed_end(
                    raw,
                    root,
                    definition,
                    tokenizer,
                    inv.inventory_id,
                    runtime,
                    clock() + 29.9,
                    phase_policy,
                )
            assert child.poll() is not None
            assert obj._child is None and obj._timer is None

        # Interrupted handshake: the first actual non-Exception identity is
        # preserved ahead of later cleanup, which then runs to completion.
        with child_seam(tmp_path, children, binds, 7, 3.0, values_for(worker.Policy())) as child:
            obj = new_worker()
            interrupted = KeyboardInterrupt("startup interrupt")
            monkeypatch.setattr(
                obj,
                "_exchange",
                lambda *args, **kwargs: (_ for _ in ()).throw(interrupted),
            )
            with pytest.raises(KeyboardInterrupt, match="startup interrupt") as caught:
                obj._start_fixed_end(
                    raw, root, definition, tokenizer, inv.inventory_id, runtime, clock() + 2.0
                )
            assert caught.value is interrupted
            assert child.poll() is not None
            assert obj._child is None and obj._timer is None

        # Readiness crossing the end: genuine stdout readiness arrives
        # after the startup end; the bounded startup read is not dispatched
        # and the attached child is cleaned with zero startup output.
        real_select = selectors.DefaultSelector.select

        def crossing_select(selector, wait):
            events = real_select(selector, wait)
            if any(key.fileobj is child.stdout for key, _ in events):
                clock.advance(3.0)
            return events

        with child_seam(tmp_path, children, binds, 8, 0.1, values_for(worker.Policy())) as child:
            obj = new_worker()
            monkeypatch.setattr(selectors.DefaultSelector, "select", crossing_select)
            with pytest.raises(worker.WorkerRefused, match="^worker refused$"):
                obj._start_fixed_end(
                    raw, root, definition, tokenizer, inv.inventory_id, runtime, clock() + 2.0
                )
            assert obj._output == 0
            assert child.poll() is not None
            assert obj._child is None and obj._timer is None
            monkeypatch.setattr(selectors.DefaultSelector, "select", real_select)

        # Late actual child adoption: the end expires while the genuine
        # Popen adoption completes; zero startup pipe configuration
        # follows, the attached child is cleaned and nothing is usable.
        prepared = []
        real_set_blocking = os.set_blocking

        with child_seam(
            tmp_path,
            children,
            binds,
            9,
            0.1,
            values_for(worker.Policy()),
            on_bind=lambda: clock.advance(3.0),
        ) as child:
            descriptors = {child.stdin.fileno(), child.stdout.fileno()}

            def prepare(fd, blocking):
                if fd in descriptors:
                    prepared.append(fd)
                return real_set_blocking(fd, blocking)

            obj = new_worker()
            monkeypatch.setattr(os, "set_blocking", prepare)
            with pytest.raises(worker.WorkerRefused, match="^worker refused$"):
                obj._start_fixed_end(
                    raw, root, definition, tokenizer, inv.inventory_id, runtime, clock() + 2.0
                )
            assert prepared == []
            assert child.poll() is not None
            assert obj._child is None and obj._timer is None
            monkeypatch.setattr(os, "set_blocking", real_set_blocking)

        assert len(binds) == 8
    finally:
        for child in children:
            if child.poll() is None:
                child.kill()
                child.wait()
