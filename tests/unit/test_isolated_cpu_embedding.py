"""Boundaries and ownership of isolated composition."""

import dataclasses
import hashlib
import json
import os
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

import pytest

from slaif_raggedized_helper import cpu_embedding_worker as cpu, native_tokenizers
from slaif_raggedized_helper.isolated_cpu_embedding import (
    IsolatedCPUEmbeddingSession,
    SessionRefused,
)
from test_cpu_embedding_backend import make_tree


@pytest.fixture
def args(tmp_path):
    _, raw, inv, definition, token = make_tree(tmp_path / "tree")
    runtime = native_tokenizers.Runtime(Path("/runtime"), Path("/packages"), "python3.12")
    return [raw, tmp_path / "tree", definition, token, inv.inventory_id, runtime, runtime]


def test_constructor_is_preflight_and_mutated_policy_refused(args, monkeypatch):
    monkeypatch.setattr(
        "slaif_raggedized_helper.embedding_staging.stage",
        lambda *a, **k: pytest.fail("unexpected I/O"),
    )
    policy = cpu.Policy()
    object.__setattr__(policy, "max_rows", 129)
    with pytest.raises(SessionRefused):
        IsolatedCPUEmbeddingSession(*args, worker_policy=policy)
    args[5] = dataclasses.replace(args[5], python="python3.14")
    with pytest.raises(SessionRefused):
        IsolatedCPUEmbeddingSession(*args)


def test_input_bounds_and_busy_postclose(args):
    obj = IsolatedCPUEmbeddingSession(*args)
    assert obj._preflight(["hello"])
    for bad in ([], ["x"] * 9, ["x" * 100001], [object()], "hello"):
        with pytest.raises(ValueError):
            obj._preflight(bad)
    obj._lock.acquire()
    try:
        with pytest.raises(SessionRefused, match="busy"):
            obj.close()
    finally:
        obj._lock.release()
    obj.close()
    obj.close()
    with pytest.raises(SessionRefused):
        obj.encode(["hello"])
    obj._pid = os.getpid() + 1
    with pytest.raises(SessionRefused):
        obj.close()


def test_stage_cleanup_failure_never_reuses_generator(args):
    obj = IsolatedCPUEmbeddingSession(*args)

    class Stage:
        calls = 0

        def __exit__(self, *args):
            self.calls += 1
            raise ValueError("private path")

    stage = Stage()
    obj._stage = stage
    with pytest.raises(SessionRefused) as caught:
        obj.close()
    assert caught.value.owner is obj and caught.value.pending
    with pytest.raises(SessionRefused):
        obj.close()
    assert stage.calls == 1


@pytest.mark.parametrize("body, cleanup, expected", [
    (RuntimeError("body"), KeyboardInterrupt("cleanup"), "cleanup"),
    (RuntimeError("body"), ValueError("cleanup"), "body"),
    (KeyboardInterrupt("body"), KeyboardInterrupt("cleanup"), "body"),
    (None, KeyboardInterrupt("cleanup"), "cleanup"),
])
def test_context_exit_priority_and_owner(args, body, cleanup, expected):
    obj = IsolatedCPUEmbeddingSession(*args)

    class Stage:
        def __exit__(self, *args):
            raise cleanup

    stage = Stage()
    obj._stage = stage
    winner = cleanup if expected == "cleanup" else body
    if expected == "body":
        assert obj.__exit__(type(body), body, None) is False
    else:
        with pytest.raises(KeyboardInterrupt) as caught:
            obj.__exit__(type(body) if body else None, body, None)
        assert caught.value is winner
    assert winner.cleanup_owner is obj
    assert winner.__notes__ == ["embedding session cleanup pending"]
    assert obj._stage is stage and obj._stage_failed


def test_context_exit_success(args):
    obj = IsolatedCPUEmbeddingSession(*args)
    body = RuntimeError("body")
    assert obj.__exit__(RuntimeError, body, None) is False
    assert not hasattr(body, "cleanup_owner")


def test_late_bad_receipt_prevents_forward_and_closes(args, monkeypatch):
    from slaif_raggedized_helper import embedding_tokenizer as tokenizer

    obj = IsolatedCPUEmbeddingSession(*args)
    obj._state = "open"
    obj._token_definition = args[3]
    calls = []

    class Native:
        _policy = tokenizer.Policy()

        def encode(self, text):
            import hashlib
            import json

            digest = hashlib.sha256(
                json.dumps([text, None], ensure_ascii=True, separators=(",", ":")).encode()
            ).hexdigest()
            if text == "second":
                digest = "0" * 64
            d = obj._token_definition
            return tokenizer.TokenIDReceipt(
                (1, 2),
                2,
                d.sha256,
                d.backend_version,
                d.role,
                d.model_revision,
                d.preprocessing,
                digest,
                "a" * 32,
            )

        def close(self):
            calls.append("native-close")

    class Worker:
        vocab_size = 20
        _child = None

        def forward_cls(self, rows):
            calls.append("forward")

        def close(self):
            calls.append("worker-close")

    obj._tokenizer, obj._worker = Native(), Worker()
    obj._token_definition = args[3]
    obj._tokenizer._definition = obj._token_definition
    obj._native_policy_snapshot = dataclasses.astuple(obj._tokenizer._policy)
    monkeypatch.setattr(obj, "_renew", lambda sizes: None)
    with pytest.raises(SessionRefused) as caught:
        obj.encode(["first", "second"])
    assert "first" not in str(caught.value) and calls == ["native-close", "worker-close"]
    with pytest.raises(SessionRefused):
        obj.encode(["first"])


@pytest.mark.parametrize("failure", ["nonfinite", "shape", "zero", "forward"])
def test_no_partial_output_or_retry_on_forward_or_normalization_refusal(args, monkeypatch, failure):
    import hashlib
    import json
    from types import SimpleNamespace
    from slaif_raggedized_helper import embedding_tokenizer as tokenizer
    from slaif_raggedized_helper import isolated_cpu_embedding as session

    bridge = {
        name: "a" * 64
        for name in (
            "isolated_cpu_embedding.py",
            "cpu_execution_contract.py",
            "embedding_tokenizer.py",
            "embedding_vectors.py",
        )
    }
    monkeypatch.setattr(session.cpu_execution_contract, "_bridge", lambda: bridge)
    monkeypatch.setattr(session.native_tokenizers, "_read_artifact", lambda path, limit: b"code")
    calls = []

    def ready(fault):
        obj = IsolatedCPUEmbeddingSession(*args)
        obj._state = "open"
        obj._token_definition = args[3]

        class Native:
            _policy = tokenizer.Policy()
            _definition = args[3]

            def encode(self, text):
                d = self._definition
                digest = hashlib.sha256(
                    json.dumps([text, None], ensure_ascii=True, separators=(",", ":")).encode()
                ).hexdigest()
                return tokenizer.TokenIDReceipt(
                    (1, 2),
                    2,
                    d.sha256,
                    d.backend_version,
                    d.role,
                    d.model_revision,
                    d.preprocessing,
                    digest,
                    "a" * 32,
                )

            def close(self):
                pass

        class Worker:
            vocab_size = 20
            _child = None
            policy = obj._policy
            profile, code_fingerprint = "a" * 64, "b" * 64
            policy_fingerprint = cpu._policy_identity(policy)
            space = SimpleNamespace(space_id="c" * 64, definition_fingerprint=args[2].fingerprint())

            def forward_cls(self, rows):
                calls.append("forward")
                if fault == "forward":
                    raise ValueError("private")
                if fault == "shape":
                    return ((1.0,),)
                if fault == "nonfinite":
                    return ((float("nan"),) * 1024,)
                if fault == "zero":
                    return ((0.0,) * 1024,)
                return ((1.0,) + (0.0,) * 1023,)

            def close(self):
                calls.append("close")

        obj._tokenizer, obj._worker = Native(), Worker()
        obj.space = obj._worker.space
        obj._identity = obj._worker_identity()
        obj._native_policy_snapshot = session._native_values(obj._tokenizer._policy)
        from slaif_raggedized_helper.embedding_space import AdmittedSpace

        obj.space = AdmittedSpace(
            "d" * 64, args[2].fingerprint(), args[3].sha256, "identity", 1024, "cls", True, "c" * 64
        )
        obj._worker.space = obj.space
        obj.execution_record, _ = session.cpu_execution_contract._record(
            obj.space, args[2], args[3], obj._identity, obj._tokenizer._policy
        )
        record = json.loads(obj.execution_record)
        obj._record_snapshot = obj.execution_record
        obj.execution_fingerprint = session.fingerprint(
            {"kind": "isolated-cpu-embedding-execution-v2", **record}
        )
        obj._fingerprint_snapshot = obj.execution_fingerprint
        monkeypatch.setattr(obj, "_renew", lambda sizes: None)
        return obj

    valid = ready(None)
    result = valid.encode(["secret"])
    assert result.vectors.rows[0][0] == 1.0 and calls == ["forward"]
    valid.close()
    calls.clear()
    invalid = ready(failure)
    with pytest.raises(SessionRefused):
        invalid.encode(["secret"])
    assert calls == ["forward", "close"]


def test_real_stage_substitution_retains_foreign_sentinel(args, tmp_path):
    from slaif_raggedized_helper import embedding_staging

    parent = tmp_path / "private"
    parent.mkdir(mode=0o700)
    stage = embedding_staging.stage(*args[:5], parent=parent)
    staged = stage.__enter__()
    original = staged.path.with_name(staged.path.name + "-owned")
    os.rename(staged.path, original)
    staged.path.mkdir(mode=0o700)
    sentinel = staged.path / "foreign"
    sentinel.write_text("untouched")
    obj = IsolatedCPUEmbeddingSession(*args)
    obj._stage = stage
    try:
        with pytest.raises(SessionRefused) as caught:
            obj.close()
        assert caught.value.owner is obj and sentinel.read_text() == "untouched"
        with pytest.raises(SessionRefused):
            obj.close()
        assert sentinel.read_text() == "untouched"
    finally:
        sentinel.unlink()
        staged.path.rmdir()
        original.rmdir()


def test_mutated_policy_refused_before_tokenizer(args, monkeypatch):
    obj = IsolatedCPUEmbeddingSession(*args)
    obj._state = "open"
    from slaif_raggedized_helper import embedding_tokenizer

    class Native:
        _policy = embedding_tokenizer.Policy()

        def close(self):
            pass

    obj._tokenizer = Native()
    obj._native_policy_snapshot = dataclasses.astuple(obj._tokenizer._policy)
    object.__setattr__(obj._policy, "max_rows", 7)
    monkeypatch.setattr(obj, "_preflight", lambda _: pytest.fail("preflight must not run"))
    with pytest.raises(SessionRefused):
        obj.encode(["secret"])


@pytest.mark.parametrize(
    "field,value",
    [
        ("ids", (1, 20)),
        ("ids", (1, True)),
        ("count", 3),
        ("artifact_sha256", "0" * 64),
        ("backend_version", "wrong"),
        ("role", "wrong"),
        ("model_revision", "0" * 40),
        ("preprocessing", "wrong"),
        ("input_sha256", "0" * 64),
        ("nonce", "bad"),
        ("serialization", "wrong"),
    ],
)
def test_receipt_identity_validation_has_positive_control(args, field, value):
    import hashlib
    import json
    from slaif_raggedized_helper import embedding_tokenizer

    obj = IsolatedCPUEmbeddingSession(*args)
    obj._token_definition = args[3]

    class Worker:
        vocab_size = 20

    obj._worker = Worker()
    token = args[3]
    digest = hashlib.sha256(
        json.dumps(["hello", None], ensure_ascii=True, separators=(",", ":")).encode()
    ).hexdigest()
    receipt = embedding_tokenizer.TokenIDReceipt(
        (1, 2),
        2,
        token.sha256,
        token.backend_version,
        token.role,
        token.model_revision,
        token.preprocessing,
        digest,
        "a" * 32,
    )
    obj._receipt(receipt, "hello")
    with pytest.raises(ValueError):
        obj._receipt(dataclasses.replace(receipt, **{field: value}), "hello")


def test_excess_batch_refused_before_native_or_cpu(args):
    from slaif_raggedized_helper import embedding_tokenizer

    obj = IsolatedCPUEmbeddingSession(*args)
    obj._state = "open"
    calls = []

    class Native:
        _policy = embedding_tokenizer.Policy()

        def encode(self, text):
            calls.append("encode")

        def close(self):
            calls.append("native-close")

    class Worker:
        _child = None

        def forward_cls(self, rows):
            calls.append("forward")

        def close(self):
            calls.append("worker-close")

    obj._tokenizer, obj._worker = Native(), Worker()
    obj._token_definition = args[3]
    obj._tokenizer._definition = obj._token_definition
    obj._native_policy_snapshot = dataclasses.astuple(obj._tokenizer._policy)
    with pytest.raises(SessionRefused):
        obj.encode(["secret"] * 9)
    assert calls == ["native-close", "worker-close"]


def test_invalid_input_admission_does_not_claim_pending_cleanup(args, monkeypatch):
    from slaif_raggedized_helper import embedding_staging

    obj = IsolatedCPUEmbeddingSession(*args)

    class InvalidStage:
        def __enter__(self):
            raise embedding_staging.StagingRefused("invalid")

    monkeypatch.setattr(embedding_staging, "stage", lambda *a, **k: InvalidStage())
    with pytest.raises(SessionRefused) as caught:
        obj.__enter__()
    assert not caught.value.pending


def test_oversized_path_rejected_without_copy_or_filesystem_access(args, monkeypatch):
    import tracemalloc
    from slaif_raggedized_helper import embedding_staging

    positive = IsolatedCPUEmbeddingSession(*args)
    assert positive._state == "new"
    huge_path = Path("/" + "x" * 1_000_000)
    bad = list(args)
    bad[1] = huge_path
    monkeypatch.setattr(embedding_staging, "stage", lambda *a, **k: pytest.fail("unexpected I/O"))
    tracemalloc.start()
    try:
        with pytest.raises(SessionRefused):
            IsolatedCPUEmbeddingSession(*bad)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert peak < 100_000


def test_mutated_policy_rejected_before_copy_hook(args):
    import tracemalloc

    class NoDeepCopy(list):
        def __deepcopy__(self, memo):
            pytest.fail("caller deepcopy hook executed")

    assert IsolatedCPUEmbeddingSession(*args, worker_policy=cpu.Policy())._state == "new"
    payload = NoDeepCopy([0] * 100_000)
    policy = cpu.Policy()
    object.__setattr__(policy, "max_rows", payload)
    tracemalloc.start()
    try:
        with pytest.raises(SessionRefused):
            IsolatedCPUEmbeddingSession(*args, worker_policy=policy)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert peak < 100_000


def test_mutated_definition_refused_before_entry_or_serialization(args, monkeypatch):
    import tracemalloc
    from slaif_raggedized_helper import embedding_staging

    calls = []

    class StopStage:
        def __enter__(self):
            calls.append("stage-entry")
            raise embedding_staging.StagingRefused("test")

    def stage(*a, **k):
        calls.append("stage-created")
        return StopStage()

    monkeypatch.setattr(embedding_staging, "stage", stage)
    positive = IsolatedCPUEmbeddingSession(*args)
    with pytest.raises(SessionRefused):
        positive.__enter__()
    assert calls == ["stage-created", "stage-entry"]
    calls.clear()
    obj = IsolatedCPUEmbeddingSession(*args)
    oversized = "x" * 1_000_000
    object.__setattr__(obj.definition, "dimensions", oversized)
    tracemalloc.start()
    try:
        with pytest.raises(SessionRefused):
            obj.__enter__()
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert peak < 100_000 and calls == []


@pytest.mark.parametrize("runtime_name", ["_native_runtime", "_cpu_runtime"])
def test_mutated_runtime_refused_before_renew_or_dispatch(args, monkeypatch, runtime_name):
    from slaif_raggedized_helper import embedding_tokenizer

    args[6] = dataclasses.replace(args[6])
    events = []

    def make_session():
        obj = IsolatedCPUEmbeddingSession(*args)
        obj._state = "open"
        obj._token_definition = args[3]

        class Native:
            _policy = embedding_tokenizer.Policy()
            _definition = args[3]

            def encode(self, text):
                events.append("native-dispatch")
                raise ValueError("stop before forward")

            def close(self):
                pass

        class Worker:
            _child = None

            def forward_cls(self, rows):
                events.append("forward")

            def close(self):
                pass

        obj._tokenizer, obj._worker = Native(), Worker()
        obj._native_policy_snapshot = dataclasses.astuple(obj._tokenizer._policy)
        monkeypatch.setattr(obj, "_renew", lambda sizes: events.append("native-renew"))
        return obj

    positive = make_session()
    with pytest.raises(SessionRefused):
        positive.encode(["hello"])
    assert events == ["native-renew", "native-dispatch"]
    events.clear()
    obj = make_session()
    object.__setattr__(getattr(obj, runtime_name), "packages", Path("/changed"))
    with pytest.raises(SessionRefused):
        obj.encode(["hello"])
    assert events == []


def test_failed_native_constructor_retains_stage_and_exact_owner(args, tmp_path, monkeypatch):
    import subprocess
    import sys
    import tempfile
    from types import SimpleNamespace

    from slaif_raggedized_helper import embedding_staging, embedding_tokenizer

    obj = IsolatedCPUEmbeddingSession(*args)
    private = tempfile.TemporaryDirectory(dir=tmp_path)
    child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(5)'],
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    real_wait = child.wait
    monkeypatch.setattr(child, 'wait', lambda **kw: (_ for _ in ()).throw(OSError('wait')))
    stage_path = tmp_path / 'stage'
    stage_path.mkdir()
    foreign = tmp_path / 'foreign'
    foreign.write_text('safe')

    class Stage:
        def __enter__(self):
            return SimpleNamespace(path=stage_path)

        def __exit__(self, *args):
            stage_path.rmdir()

    stage = Stage()
    monkeypatch.setattr(embedding_staging, 'stage', lambda *a, **k: stage)
    owners = []

    def fail_init(self, *args):
        self._child = child
        self._tmp = private
        owners.append(self)
        raise ValueError('startup')

    monkeypatch.setattr(embedding_tokenizer.TokenIDSession, '__init__', fail_init)
    monkeypatch.setattr(cpu.CPUEmbeddingWorker, '__init__',
                        lambda *a, **k: pytest.fail('CPU constructor started'))
    try:
        with pytest.raises(SessionRefused) as caught:
            obj.__enter__()
        assert caught.value.owner is obj and obj._tokenizer is owners[0]
        assert obj._stage is stage and stage_path.exists() and Path(private.name).exists()
        monkeypatch.setattr(child, 'wait', real_wait)
        obj.close()
        assert not stage_path.exists() and not Path(private.name).exists()
        assert foreign.read_text() == 'safe'
    finally:
        monkeypatch.setattr(child, 'wait', real_wait)
        if child.poll() is None:
            child.kill()
        child.wait(timeout=1)
        obj.close()


class AnnotationHostile(BaseException):
    def add_note(self, note):
        raise KeyboardInterrupt('secondary diagnostic interruption')

    def __setattr__(self, name, value):
        raise KeyboardInterrupt('secondary attribute interruption')


@pytest.mark.parametrize('operation', ['fail', 'close', 'exit'])
def test_annotation_failures_cannot_replace_selected_interrupt(args, operation):
    obj = IsolatedCPUEmbeddingSession(*args)
    primary = AnnotationHostile('primary')

    class Stage:
        def __exit__(self, *unused):
            if operation == 'close':
                raise primary
            raise ValueError('ordinary cleanup')

    stage = Stage()
    obj._stage = stage
    with pytest.raises(AnnotationHostile) as caught:
        if operation == 'fail':
            obj._fail(primary)
        elif operation == 'close':
            obj.close()
        else:
            assert obj.__exit__(type(primary), primary, None) is False
            raise primary
    assert caught.value is primary
    assert obj._stage is stage and obj._stage_failed


@pytest.mark.parametrize('body,cleanup,expected', [
    (ValueError('body'), AnnotationHostile('cleanup'), 'cleanup'),
    (AnnotationHostile('body'), ValueError('cleanup'), 'body'),
    (AnnotationHostile('body'), KeyboardInterrupt('cleanup'), 'body'),
])
def test_hostile_context_interrupt_priority(args, body, cleanup, expected):
    obj = IsolatedCPUEmbeddingSession(*args)
    class Stage:
        def __exit__(self, *unused):
            raise cleanup
    stage = Stage()
    obj._stage = stage
    if expected == 'cleanup':
        with pytest.raises(AnnotationHostile) as caught:
            obj.__exit__(type(body), body, None)
        assert caught.value is cleanup
    else:
        assert obj.__exit__(type(body), body, None) is False
    assert obj._stage is stage and obj._stage_failed


# ---------------------------------------------------------------------------
# Private fixed session entry: the original end carried through the real
# isolated CPU owner.  The genuine stage, the exact child startup owners,
# the real measured record and the known release are proven with owned
# synthetic artifacts and test-owned child seams; the production argv is
# built but never launched locally.

FIXED_CLOCK_START = 100.0


class FixedClock:
    """Controlled monotonic seam; production observes only the frozen values."""

    def __init__(self):
        self._now = time.monotonic()

    def __call__(self):
        return self._now

    def advance(self, seconds):
        self._now += seconds


TOKENIZER_PROBE = (
    "import os, time\n"
    "time.sleep(float(os.environ['FIXED_PROBE_SLEEP']))\n"
    'print(\'{"ready": "0.21.4"}\', flush=True)\n'
    "time.sleep(30)\n"
)

WORKER_PROBE = (
    "import json, os, sys, time\n"
    "request = json.loads(sys.stdin.readline())\n"
    "time.sleep(float(os.environ['FIXED_PROBE_SLEEP']))\n"
    "reply = {\n"
    "    'ready': True,\n"
    "    'space': os.environ['FIXED_PROBE_SPACE'],\n"
    "    'definition': os.environ['FIXED_PROBE_DEFINITION'],\n"
    "    'profile': os.environ['FIXED_PROBE_PROFILE'],\n"
    "    'vocab': int(os.environ['FIXED_PROBE_VOCAB']),\n"
    "    'contract': 'cpu-fp32-cls',\n"
    "    'policy_id': os.environ['FIXED_PROBE_POLICY_ID'],\n"
    "    'code_id': os.environ['FIXED_PROBE_CODE_ID'],\n"
    "}\n"
    "sys.stdout.write(json.dumps(reply) + '\\n')\n"
    "sys.stdout.flush()\n"
    "time.sleep(30)\n"
)


@contextmanager
def adopted_children(tmp_path, children, probes, sleep_seconds, on_bind=None):
    """Explicitly controlled child seams with test-owned handles.

    Each probe is launched while no seam is armed; the production body then
    adopts the exact handle state in order, so its native argv is built but
    never launched locally.  The seam is disarmed on exit, before any next
    probe.
    """
    owned = []
    for index, (script, values) in enumerate(probes, start=1):
        probe = tmp_path / f"fixed-entry-probe-{index}.py"
        probe.write_text(script)
        env = dict(os.environ)
        env["FIXED_PROBE_SLEEP"] = repr(sleep_seconds)
        env.update(values)
        owned.append(
            subprocess.Popen(
                [sys.executable, str(probe)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                close_fds=True,
                env=env,
            )
        )
    children.extend(owned)
    queue = list(owned)
    real_init = subprocess.Popen.__init__
    try:
        def bind(child, argv, **kwargs):
            adopted = queue.pop(0)
            child.__dict__.update(adopted.__dict__)
            if on_bind is not None:
                on_bind(child, adopted)

        subprocess.Popen.__init__ = bind
        yield owned
    finally:
        subprocess.Popen.__init__ = real_init


def fixed_args(tmp_path, args):
    """Session args over the owned tree with pinned packages and a 0700 parent."""
    packages = tmp_path / "packages"
    (packages / "tokenizers").mkdir(parents=True)
    (packages / "tokenizers" / "__init__.py").write_bytes(b"")
    for name, version in cpu._lock(cpu._profile_path()).items():
        directory = packages / (name + ".dist-info")
        directory.mkdir()
        (directory / "METADATA").write_text(
            f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n"
        )
    native_root = tmp_path / "native-root"
    (native_root / "bin").mkdir(parents=True)
    (native_root / "bin" / "python3.12").write_bytes(b"owned synthetic")
    runtime = native_tokenizers.Runtime(native_root, packages, "python3.12")
    parent = tmp_path / "private"
    parent.mkdir(mode=0o700)
    session_args = list(args)
    session_args[5] = runtime
    session_args[6] = runtime
    return session_args, parent, packages


def worker_probe_values(args, packages):
    from slaif_raggedized_helper import embedding_space

    raw, tree, definition, token, inventory = args[:5]
    space = embedding_space.admit(raw, tree, definition, token, inventory)
    return {
        "FIXED_PROBE_SPACE": space.space_id,
        "FIXED_PROBE_DEFINITION": space.definition_fingerprint,
        "FIXED_PROBE_PROFILE": cpu._profile(cpu._profile_path(), packages),
        "FIXED_PROBE_POLICY_ID": cpu._policy_identity(cpu.Policy()),
        "FIXED_PROBE_CODE_ID": cpu._code_identity(),
        "FIXED_PROBE_VOCAB": "20",
    }


@contextmanager
def returned_startup_handoff_interrupt(interrupted, startup_code, body_code):
    """Bounded fault seam on the returned startup handoff.

    The genuine fixed start runs unmodified; when its frame returns, the
    next line of the shared entry body - the returned startup handoff -
    raises the exact interruption.  The trace yields the retained
    (owner, child-live-at-return) pairs for the post-cleanup checks.
    """
    retained = []

    def trace(frame, event, arg):
        if frame.f_code is startup_code:
            if event == "return":
                target = frame.f_locals["self"]
                retained.append(
                    (target, target._child is not None and target._child.poll() is None)
                )
            return trace
        if frame.f_code is body_code:
            if event == "line" and retained:
                raise interrupted
            return trace
        return None

    sys.settrace(trace)
    try:
        yield retained
    finally:
        sys.settrace(None)


@contextmanager
def prestart_call_interrupt(interrupted, startup_code):
    """Bounded fault seam on the genuine startup call before any instruction.

    The session adopts the bare owner first; the trace then raises the
    exact interruption at the call event of the genuine fixed start,
    before its first instruction runs.  The trace yields the fired call
    frames for the post-cleanup checks.
    """
    fired = []

    def trace(frame, event, arg):
        if frame.f_code is startup_code and event == "call":
            fired.append(frame)
            raise interrupted
        return trace

    sys.settrace(trace)
    try:
        yield fired
    finally:
        sys.settrace(None)


@contextmanager
def partial_init_interrupt(interrupted, startup_code, ready):
    """Bounded fault seam inside the genuine startup initialization sequence.

    The session adopts the bare owner first; the trace then raises the
    exact interruption at the first line of the genuine fixed start where
    the mandatory initialization has begun but the complete cleanup-ready
    state is not present yet.  The trace yields the fired frames.
    """
    fired = []

    def trace(frame, event, arg):
        if frame.f_code is startup_code and event == "line":
            owner = frame.f_locals["self"]
            if hasattr(owner, "_child") and not ready(owner):
                fired.append(frame)
                raise interrupted
        return trace

    sys.settrace(trace)
    try:
        yield fired
    finally:
        sys.settrace(None)


@contextmanager
def adoption_interrupt(interrupted, body_code, phase, expected):
    """Bounded fault seam on the exact fixed owner adoption line.

    The session adopts the bare owner inside its startup guard; the trace
    then raises the exact interruption at the first entry body line after
    the holder assignment, before the actual startup call.  The trace
    yields the adopted targets for the post-cleanup checks.
    """
    fired = []

    def trace(frame, event, arg):
        if frame.f_code is body_code and event == "line":
            owner = frame.f_locals["self"]
            target = frame.f_locals.get(phase)
            if (
                type(target) is expected
                and getattr(owner, "_" + phase) is target
                and not hasattr(target, "_child")
            ):
                fired.append(target)
                raise interrupted
        return trace

    sys.settrace(trace)
    try:
        yield fired
    finally:
        sys.settrace(None)


def test_fixed_entry_end_and_state_admission(args, monkeypatch):
    from slaif_raggedized_helper import embedding_staging

    forbidden = []

    def refuse(*a, **k):
        forbidden.append(1)
        pytest.fail("staging reached after refused admission")

    monkeypatch.setattr(embedding_staging, "stage", refuse)
    monkeypatch.setattr(embedding_staging, "_stage_fixed_end", refuse)

    # Invalid ends refuse before any staging, token or worker work, and the
    # refused session admits no later fixed entry.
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
        obj = IsolatedCPUEmbeddingSession(*args)
        with pytest.raises(SessionRefused):
            obj._enter_fixed_end(end)
        assert forbidden == [] and obj._state == "closed"
        assert obj._stage is None and obj._tokenizer is None and obj._worker is None
        with pytest.raises(SessionRefused):
            obj._enter_fixed_end(time.monotonic() + 10.0)

    # The single new-state gate, the creator PID gate and the nonblocking
    # owner lock all admit no fixed entry and no work.
    obj = IsolatedCPUEmbeddingSession(*args)
    obj._state = "open"
    with pytest.raises(SessionRefused):
        obj._enter_fixed_end(time.monotonic() + 10.0)
    obj._state = "new"
    obj._pid = os.getpid() + 1
    with pytest.raises(SessionRefused):
        obj._enter_fixed_end(time.monotonic() + 10.0)
    obj._pid = os.getpid()
    obj._lock.acquire()
    try:
        with pytest.raises(SessionRefused, match="busy"):
            obj._enter_fixed_end(time.monotonic() + 10.0)
    finally:
        obj._lock.release()
    assert forbidden == []


def test_fixed_entry_late_after_actual_stage_return(args, tmp_path, monkeypatch):
    from slaif_raggedized_helper import embedding_staging
    from slaif_raggedized_helper import isolated_cpu_embedding as session_mod

    session_args, parent, _ = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(session_mod.time, "monotonic", clock)
    real_fixed = embedding_staging._stage_fixed_end

    def late_stage(*a, **k):
        context = real_fixed(*a, **k)

        class LateStage:
            def __enter__(self):
                staged = context.__enter__()
                clock.advance(5.0)
                return staged

            def __exit__(self, *exc):
                return context.__exit__(*exc)

        return LateStage()

    monkeypatch.setattr(embedding_staging, "_stage_fixed_end", late_stage)
    obj = IsolatedCPUEmbeddingSession(*session_args, parent=parent)
    with pytest.raises(SessionRefused) as caught:
        obj._enter_fixed_end(102.0)
    assert not caught.value.pending
    assert obj._state == "closed"
    assert obj._stage is None and obj._tokenizer is None and obj._worker is None
    assert list(parent.iterdir()) == []
    with pytest.raises(SessionRefused):
        obj._enter_fixed_end(110.0)
    with pytest.raises(SessionRefused):
        obj.encode(["late"])


def test_fixed_entry_late_after_tokenizer_allocation(args, tmp_path, monkeypatch):
    from slaif_raggedized_helper import embedding_tokenizer
    from slaif_raggedized_helper import isolated_cpu_embedding as session_mod

    session_args, parent, _ = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(session_mod.time, "monotonic", clock)
    real_new = embedding_tokenizer.TokenIDSession.__new__

    def late_new(cls, *a, **k):
        instance = real_new(cls, *a, **k)
        clock.advance(5.0)
        return instance

    monkeypatch.setattr(embedding_tokenizer.TokenIDSession, "__new__", late_new)
    obj = IsolatedCPUEmbeddingSession(*session_args, parent=parent)
    with pytest.raises(SessionRefused) as caught:
        obj._enter_fixed_end(102.0)
    # The original end expired at the genuine allocation boundary before any
    # tokenizer startup: known-clean release, no owner retained, no work.
    assert not caught.value.pending
    assert obj._state == "closed"
    assert obj._stage is None and obj._tokenizer is None and obj._worker is None
    assert list(parent.iterdir()) == []
    with pytest.raises(SessionRefused):
        obj._enter_fixed_end(110.0)
    with pytest.raises(SessionRefused):
        obj.encode(["late"])


def test_fixed_entry_late_after_worker_allocation(args, tmp_path, monkeypatch):
    from slaif_raggedized_helper import isolated_cpu_embedding as session_mod

    session_args, parent, _ = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(session_mod.time, "monotonic", clock)
    real_wnew = object.__new__

    def late_wnew(cls, *a, **k):
        instance = real_wnew(cls, *a, **k)
        clock.advance(5.0)
        return instance

    monkeypatch.setattr(cpu.CPUEmbeddingWorker, "__new__", late_wnew)
    children = []
    with adopted_children(tmp_path, children, [(TOKENIZER_PROBE, {})], 0.15):
        obj = IsolatedCPUEmbeddingSession(*session_args, parent=parent)
        with pytest.raises(SessionRefused) as caught:
            obj._enter_fixed_end(102.0)
    # The original end expired at the genuine worker allocation boundary
    # before any worker startup: the real tokenizer child is cleaned, no
    # owner is retained and the stage is released.
    assert not caught.value.pending
    assert obj._state == "closed"
    assert obj._stage is None and obj._tokenizer is None and obj._worker is None
    assert children[0].poll() is not None
    assert list(parent.iterdir()) == []
    with pytest.raises(SessionRefused):
        obj._enter_fixed_end(110.0)
    with pytest.raises(SessionRefused):
        obj.encode(["late"])


def test_fixed_entry_late_after_actual_tokenizer_return(args, tmp_path, monkeypatch):
    from slaif_raggedized_helper import embedding_tokenizer
    from slaif_raggedized_helper import isolated_cpu_embedding as session_mod

    session_args, parent, _ = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(session_mod.time, "monotonic", clock)
    real_tstart = embedding_tokenizer.TokenIDSession._start_fixed_end

    def late_tstart(self, *a, **k):
        real_tstart(self, *a, **k)
        clock.advance(5.0)

    monkeypatch.setattr(embedding_tokenizer.TokenIDSession, "_start_fixed_end", late_tstart)
    children = []
    with adopted_children(tmp_path, children, [(TOKENIZER_PROBE, {})], 0.15):
        obj = IsolatedCPUEmbeddingSession(*session_args, parent=parent)
        with pytest.raises(SessionRefused) as caught:
            obj._enter_fixed_end(102.0)
    assert not caught.value.pending
    assert obj._state == "closed"
    assert obj._tokenizer is None and obj._worker is None
    assert children[0].poll() is not None
    assert list(parent.iterdir()) == []
    with pytest.raises(SessionRefused):
        obj._enter_fixed_end(110.0)
    with pytest.raises(SessionRefused):
        obj.encode(["late"])


def test_fixed_entry_late_after_actual_worker_return(args, tmp_path, monkeypatch):
    from slaif_raggedized_helper import isolated_cpu_embedding as session_mod

    session_args, parent, packages = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(session_mod.time, "monotonic", clock)
    real_wstart = cpu.CPUEmbeddingWorker._start_fixed_end

    def late_wstart(self, *a, **k):
        real_wstart(self, *a, **k)
        clock.advance(5.0)

    monkeypatch.setattr(cpu.CPUEmbeddingWorker, "_start_fixed_end", late_wstart)
    values = worker_probe_values(args, packages)
    children = []
    with adopted_children(
        tmp_path, children, [(TOKENIZER_PROBE, {}), (WORKER_PROBE, values)], 0.15
    ):
        obj = IsolatedCPUEmbeddingSession(*session_args, parent=parent)
        with pytest.raises(SessionRefused) as caught:
            obj._enter_fixed_end(102.0)
    assert not caught.value.pending
    assert obj._state == "closed"
    assert not hasattr(obj, "space")
    assert obj._tokenizer is None and obj._worker is None
    assert children[0].poll() is not None and children[1].poll() is not None
    assert list(parent.iterdir()) == []
    with pytest.raises(SessionRefused):
        obj._enter_fixed_end(110.0)
    with pytest.raises(SessionRefused):
        obj.encode(["late"])


def test_fixed_entry_late_after_actual_record(args, tmp_path, monkeypatch):
    from slaif_raggedized_helper import isolated_cpu_embedding as session_mod

    session_args, parent, packages = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(session_mod.time, "monotonic", clock)
    real_record = session_mod.cpu_execution_contract._record

    def late_record(*a, **k):
        result = real_record(*a, **k)
        clock.advance(5.0)
        return result

    monkeypatch.setattr(session_mod.cpu_execution_contract, "_record", late_record)
    values = worker_probe_values(args, packages)
    children = []
    with adopted_children(
        tmp_path, children, [(TOKENIZER_PROBE, {}), (WORKER_PROBE, values)], 0.15
    ):
        obj = IsolatedCPUEmbeddingSession(*session_args, parent=parent)
        with pytest.raises(SessionRefused) as caught:
            obj._enter_fixed_end(102.0)
    assert not caught.value.pending
    # The genuine measured record ran, but the open state never became usable.
    assert type(obj.execution_record) is bytes and obj._state == "closed"
    assert obj._tokenizer is None and obj._worker is None
    assert children[0].poll() is not None and children[1].poll() is not None
    assert list(parent.iterdir()) == []
    with pytest.raises(SessionRefused):
        obj._enter_fixed_end(110.0)
    with pytest.raises(SessionRefused):
        obj.encode(["late"])


def test_fixed_entry_positive_real_record_and_release(args, tmp_path, monkeypatch):
    from slaif_raggedized_helper import isolated_cpu_embedding as session_mod

    session_args, parent, packages = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(session_mod.time, "monotonic", clock)
    values = worker_probe_values(args, packages)
    children = []
    with adopted_children(
        tmp_path, children, [(TOKENIZER_PROBE, {}), (WORKER_PROBE, values)], 0.15
    ):
        obj = IsolatedCPUEmbeddingSession(*session_args, parent=parent)
        returned = obj._enter_fixed_end(120.0)
        assert returned is obj and obj._state == "open"
        assert obj._tokenizer._child.pid == children[0].pid
        assert obj._worker._child.pid == children[1].pid
        assert obj._worker.vocab_size == 20
        # The real measured record carries the actual changed owner bridge
        # digest and retains the other source digests.
        record = json.loads(obj.execution_record)
        source = Path(session_mod.__file__).resolve()
        assert record["bridge"]["isolated_cpu_embedding.py"] == hashlib.sha256(
            source.read_bytes()
        ).hexdigest()
        for name in (
            "cpu_execution_contract.py",
            "embedding_tokenizer.py",
            "embedding_vectors.py",
        ):
            assert record["bridge"][name] == hashlib.sha256(
                (source.parent / name).read_bytes()
            ).hexdigest()
        assert record["bridge"] == session_mod.cpu_execution_contract._bridge()
        assert obj.execution_fingerprint == session_mod.fingerprint(
            {"kind": "isolated-cpu-embedding-execution-v2", **record}
        )
        obj.close()
    assert children[0].poll() is not None and children[1].poll() is not None
    assert obj._state == "closed"
    assert obj._stage is None and obj._tokenizer is None and obj._worker is None
    assert list(parent.iterdir()) == []
    with pytest.raises(SessionRefused):
        obj.encode(["late"])


def test_fixed_entry_retained_child_stage_until_known_release(args, tmp_path, monkeypatch):
    from slaif_raggedized_helper import isolated_cpu_embedding as session_mod

    session_args, parent, packages = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(session_mod.time, "monotonic", clock)
    values = worker_probe_values(args, packages)
    children = []
    binds = []

    def on_bind(prod, adopted):
        binds.append(prod)
        if len(binds) == 1:
            # The actual tokenizer child cannot be reaped while the
            # hostile wait seam is armed; the exact partially initialized
            # owner and the stage it owns are retained.
            monkeypatch.setattr(
                prod, "wait", lambda **kw: (_ for _ in ()).throw(OSError("wait"))
            )
        elif len(binds) == 2:
            # The end expires while the genuine worker Popen adoption
            # completes; zero handshake work follows.
            clock.advance(5.0)

    with adopted_children(
        tmp_path,
        children,
        [(TOKENIZER_PROBE, {}), (WORKER_PROBE, values)],
        0.15,
        on_bind=on_bind,
    ):
        obj = IsolatedCPUEmbeddingSession(*session_args, parent=parent)
        with pytest.raises(SessionRefused) as caught:
            obj._enter_fixed_end(102.0)
        assert caught.value.owner is obj and caught.value.pending
        assert obj._tokenizer is not None and obj._tokenizer._child is binds[0]
        assert binds[0].pid == children[0].pid
        assert obj._worker is None
        assert obj._stage is not None
        assert any(p.name.startswith("embedding-stage-") for p in parent.iterdir())
        tmp_name = obj._tokenizer._tmp.name
        assert Path(tmp_name).exists()
        monkeypatch.delattr(binds[0], "wait")
        obj.close()
    assert binds[0].poll() is not None
    assert obj._state == "closed"
    assert obj._stage is None and obj._tokenizer is None and obj._worker is None
    assert list(parent.iterdir()) == []
    assert not Path(tmp_name).exists()
    with pytest.raises(SessionRefused):
        obj.encode(["late"])


def test_fixed_entry_first_interrupt_identity_through_owned_cleanup(args, tmp_path, monkeypatch):
    from slaif_raggedized_helper import isolated_cpu_embedding as session_mod

    session_args, parent, packages = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(session_mod.time, "monotonic", clock)
    values = worker_probe_values(args, packages)
    children = []
    interrupted = KeyboardInterrupt("startup interrupt")
    monkeypatch.setattr(
        cpu.CPUEmbeddingWorker,
        "_exchange",
        lambda *a, **k: (_ for _ in ()).throw(interrupted),
    )
    with adopted_children(
        tmp_path, children, [(TOKENIZER_PROBE, {}), (WORKER_PROBE, values)], 0.15
    ):
        obj = IsolatedCPUEmbeddingSession(*session_args, parent=parent)
        with pytest.raises(KeyboardInterrupt) as caught:
            obj._enter_fixed_end(120.0)
        # The first actual non-Exception identity outranks later cleanup and
        # no pending annotation is attached when nothing is retained.
        assert caught.value is interrupted
        assert not hasattr(interrupted, "cleanup_owner")
    assert children[0].poll() is not None and children[1].poll() is not None
    assert obj._state == "closed"
    assert obj._stage is None and obj._tokenizer is None and obj._worker is None
    assert list(parent.iterdir()) == []
    with pytest.raises(SessionRefused):
        obj.encode(["late"])


def test_fixed_entry_interrupt_at_tokenizer_handoff(args, tmp_path, monkeypatch):
    from slaif_raggedized_helper import embedding_tokenizer
    from slaif_raggedized_helper import isolated_cpu_embedding as session_mod

    session_args, parent, _ = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(session_mod.time, "monotonic", clock)
    interrupted = KeyboardInterrupt("returned startup handoff interrupt")
    children = []
    with adopted_children(tmp_path, children, [(TOKENIZER_PROBE, {})], 0.15):
        obj = IsolatedCPUEmbeddingSession(*session_args, parent=parent)
        with returned_startup_handoff_interrupt(
            interrupted,
            embedding_tokenizer.TokenIDSession._start_fixed_end.__code__,
            session_mod.IsolatedCPUEmbeddingSession._enter_body.__code__,
        ) as retained:
            with pytest.raises(KeyboardInterrupt) as caught:
                obj._enter_fixed_end(120.0)
        # The genuine fixed start returned with a live child, and the
        # bounded interruption landed on the returned startup handoff:
        # the first identity is preserved and nothing is retained.
        assert caught.value is interrupted
        assert not hasattr(interrupted, "cleanup_owner")
        assert len(retained) == 1 and retained[0][1]
    assert children[0].poll() is not None
    assert obj._state == "closed"
    assert obj._stage is None and obj._tokenizer is None and obj._worker is None
    assert list(parent.iterdir()) == []
    with pytest.raises(SessionRefused):
        obj.encode(["late"])


def test_fixed_entry_interrupt_at_worker_handoff(args, tmp_path, monkeypatch):
    from slaif_raggedized_helper import isolated_cpu_embedding as session_mod

    session_args, parent, packages = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(session_mod.time, "monotonic", clock)
    interrupted = KeyboardInterrupt("returned startup handoff interrupt")
    values = worker_probe_values(args, packages)
    children = []
    with adopted_children(
        tmp_path, children, [(TOKENIZER_PROBE, {}), (WORKER_PROBE, values)], 0.15
    ):
        obj = IsolatedCPUEmbeddingSession(*session_args, parent=parent)
        with returned_startup_handoff_interrupt(
            interrupted,
            cpu.CPUEmbeddingWorker._start_fixed_end.__code__,
            session_mod.IsolatedCPUEmbeddingSession._enter_body.__code__,
        ) as retained:
            with pytest.raises(KeyboardInterrupt) as caught:
                obj._enter_fixed_end(120.0)
        # The genuine worker fixed start returned with a live child, and
        # the bounded interruption landed on the returned startup handoff:
        # both started children are reaped and nothing is retained.
        assert caught.value is interrupted
        assert not hasattr(interrupted, "cleanup_owner")
        assert len(retained) == 1 and retained[0][1]
    assert children[0].poll() is not None and children[1].poll() is not None
    assert obj._state == "closed"
    assert not hasattr(obj, "space")
    assert obj._stage is None and obj._tokenizer is None and obj._worker is None
    assert list(parent.iterdir()) == []
    with pytest.raises(SessionRefused):
        obj.encode(["late"])


def test_fixed_entry_interrupt_at_tokenizer_prestart_call(args, tmp_path, monkeypatch):
    from slaif_raggedized_helper import embedding_tokenizer
    from slaif_raggedized_helper import isolated_cpu_embedding as session_mod

    session_args, parent, _ = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(session_mod.time, "monotonic", clock)
    startup_code = embedding_tokenizer.TokenIDSession._start_fixed_end.__code__

    def ready(owner):
        return hasattr(owner, "_child") and hasattr(owner, "_tmp")

    children = []
    with adopted_children(tmp_path, children, [], 0.15):
        # Prestart call: after the bare owner is adopted, the interruption
        # lands on the genuine startup call before any startup
        # instruction runs.
        obj = IsolatedCPUEmbeddingSession(*session_args, parent=parent)
        interrupted = KeyboardInterrupt("prestart call interrupt")
        with prestart_call_interrupt(interrupted, startup_code) as fired:
            with pytest.raises(KeyboardInterrupt) as caught:
                obj._enter_fixed_end(120.0)
        assert caught.value is interrupted
        assert not hasattr(interrupted, "cleanup_owner")
        assert len(fired) == 1
        assert obj._state == "closed"
        assert obj._stage is None and obj._tokenizer is None and obj._worker is None
        assert list(parent.iterdir()) == []
        with pytest.raises(SessionRefused):
            obj.encode(["late"])
        # Partial initialization: the interruption lands after the genuine
        # first assignment, before the mandatory temp field exists; the
        # known resource-free state is released the same way.
        obj = IsolatedCPUEmbeddingSession(*session_args, parent=parent)
        interrupted = KeyboardInterrupt("partial init interrupt")
        with partial_init_interrupt(interrupted, startup_code, ready) as fired:
            with pytest.raises(KeyboardInterrupt) as caught:
                obj._enter_fixed_end(120.0)
        assert caught.value is interrupted
        assert not hasattr(interrupted, "cleanup_owner")
        assert len(fired) == 1
        assert obj._state == "closed"
        assert obj._stage is None and obj._tokenizer is None and obj._worker is None
        assert list(parent.iterdir()) == []
        with pytest.raises(SessionRefused):
            obj.encode(["late"])
    assert children == []


def test_fixed_entry_interrupt_at_worker_prestart_call(args, tmp_path, monkeypatch):
    from slaif_raggedized_helper import isolated_cpu_embedding as session_mod

    session_args, parent, _ = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(session_mod.time, "monotonic", clock)
    startup_code = cpu.CPUEmbeddingWorker._start_fixed_end.__code__

    def ready(owner):
        return (
            hasattr(owner, "_guard")
            and hasattr(owner, "_close_guard")
            and hasattr(owner, "_timer")
        )

    children = []
    with adopted_children(
        tmp_path, children, [(TOKENIZER_PROBE, {}), (TOKENIZER_PROBE, {})], 0.15
    ):
        # Prestart call: after the bare worker owner is adopted, the
        # interruption lands on the genuine startup call before any
        # startup instruction runs.
        obj = IsolatedCPUEmbeddingSession(*session_args, parent=parent)
        interrupted = KeyboardInterrupt("prestart call interrupt")
        with prestart_call_interrupt(interrupted, startup_code) as fired:
            with pytest.raises(KeyboardInterrupt) as caught:
                obj._enter_fixed_end(120.0)
        assert caught.value is interrupted
        assert not hasattr(interrupted, "cleanup_owner")
        assert len(fired) == 1
        assert children[0].poll() is not None
        assert obj._state == "closed"
        assert not hasattr(obj, "space")
        assert obj._stage is None and obj._tokenizer is None and obj._worker is None
        assert list(parent.iterdir()) == []
        with pytest.raises(SessionRefused):
            obj.encode(["late"])
        # Partial initialization: the interruption lands after the
        # genuine first assignment, before the mandatory close guard and
        # timer initialization exists; the started tokenizer child is
        # still reaped through its held owner.
        obj = IsolatedCPUEmbeddingSession(*session_args, parent=parent)
        interrupted = KeyboardInterrupt("partial init interrupt")
        with partial_init_interrupt(interrupted, startup_code, ready) as fired:
            with pytest.raises(KeyboardInterrupt) as caught:
                obj._enter_fixed_end(120.0)
        assert caught.value is interrupted
        assert not hasattr(interrupted, "cleanup_owner")
        assert len(fired) == 1
    assert children[0].poll() is not None
    assert children[1].poll() is not None
    assert obj._state == "closed"
    assert not hasattr(obj, "space")
    assert obj._stage is None and obj._tokenizer is None and obj._worker is None
    assert list(parent.iterdir()) == []
    with pytest.raises(SessionRefused):
        obj.encode(["late"])


def test_fixed_entry_interrupt_at_tokenizer_adoption(args, tmp_path, monkeypatch):
    from slaif_raggedized_helper import embedding_tokenizer
    from slaif_raggedized_helper import isolated_cpu_embedding as session_mod

    session_args, parent, _ = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(session_mod.time, "monotonic", clock)
    body_code = session_mod.IsolatedCPUEmbeddingSession._enter_body.__code__
    children = []
    with adopted_children(tmp_path, children, [], 0.15):
        # Adoption: the interruption lands on the first entry body line
        # after the exact bare owner is adopted inside the startup guard,
        # before the actual tokenizer startup call runs.
        obj = IsolatedCPUEmbeddingSession(*session_args, parent=parent)
        interrupted = KeyboardInterrupt("adoption interrupt")
        with adoption_interrupt(
            interrupted,
            body_code,
            "tokenizer",
            embedding_tokenizer.TokenIDSession,
        ) as fired:
            with pytest.raises(KeyboardInterrupt) as caught:
                obj._enter_fixed_end(120.0)
        assert caught.value is interrupted
        assert not hasattr(interrupted, "cleanup_owner")
        assert len(fired) == 1
        assert obj._state == "closed"
        assert obj._stage is obj._tokenizer is obj._worker is None
        assert list(parent.iterdir()) == []
        with pytest.raises(SessionRefused):
            obj.encode(["late"])
    assert children == []


def test_fixed_entry_interrupt_at_worker_adoption(args, tmp_path, monkeypatch):
    from slaif_raggedized_helper import isolated_cpu_embedding as session_mod

    session_args, parent, packages = fixed_args(tmp_path, args)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(session_mod.time, "monotonic", clock)
    values = worker_probe_values(args, packages)
    body_code = session_mod.IsolatedCPUEmbeddingSession._enter_body.__code__
    children = []
    with adopted_children(
        tmp_path, children, [(TOKENIZER_PROBE, {}), (WORKER_PROBE, values)], 0.15
    ):
        # Adoption: the started tokenizer child is reaped through its held
        # owner, and the interruption lands on the first entry body line
        # after the exact bare worker owner is adopted inside the startup
        # guard, before the actual worker startup call runs.
        obj = IsolatedCPUEmbeddingSession(*session_args, parent=parent)
        interrupted = KeyboardInterrupt("adoption interrupt")
        with adoption_interrupt(
            interrupted, body_code, "worker", cpu.CPUEmbeddingWorker
        ) as fired:
            with pytest.raises(KeyboardInterrupt) as caught:
                obj._enter_fixed_end(120.0)
        assert caught.value is interrupted
        assert not hasattr(interrupted, "cleanup_owner")
        assert len(fired) == 1
        assert children[0].poll() is not None
        assert obj._state == "closed"
        assert not hasattr(obj, "space")
        assert obj._stage is obj._tokenizer is obj._worker is None
        assert list(parent.iterdir()) == []
        with pytest.raises(SessionRefused):
            obj.encode(["late"])
    assert children[0].poll() is not None
    # The never-bound worker probe is a test-process orphan: release it.
    if children[1].poll() is None:
        children[1].kill()
    children[1].wait(timeout=1)
    children[1].stdin.close()
    children[1].stdout.close()
