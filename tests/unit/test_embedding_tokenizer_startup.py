"""Private fixed startup end boundary tests for the owned tokenizer session."""
import hashlib
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

import pytest

from slaif_raggedized_helper import embedding_tokenizer as e
from slaif_raggedized_helper import native_tokenizers as n


class Clock:
    """Controlled monotonic seam; production observes only the frozen values."""

    def __init__(self):
        self._now = time.monotonic()

    def __call__(self):
        return self._now

    def advance(self, seconds):
        self._now += seconds


def make_owned(tmp_path):
    """Owned synthetic artifact, metadata and runtime; no native worker."""
    artifact = tmp_path / 'artifact.json'
    payload = b'{"owned": "synthetic tokenizer artifact"}'
    artifact.write_bytes(payload)
    (tmp_path / 'native-root' / 'bin').mkdir(parents=True)
    (tmp_path / 'native-root' / 'bin' / 'python3.14').write_bytes(b'owned synthetic')
    (tmp_path / 'packages' / 'tokenizers').mkdir(parents=True)
    (tmp_path / 'packages' / 'tokenizers' / '__init__.py').write_bytes(b'')
    runtime = n.Runtime(tmp_path / 'native-root', tmp_path / 'packages', 'python3.14')
    definition = n.Definition(artifact, hashlib.sha256(payload).hexdigest(),
                              '0.21.4', 'bge_representation', '1' * 40, 'identity')
    return definition, runtime


def new_session():
    return e.TokenIDSession.__new__(e.TokenIDSession)


@contextmanager
def child_seam(tmp_path, children, binds, index, sleep_seconds, on_bind=None):
    """Explicitly controlled child seam with a test-owned handle.

    The probe is launched while no seam is armed; the production body then
    adopts the exact handle state, so its native worker argv is never
    launched locally.  The seam is disarmed on exit, before the next probe.
    """
    probe = tmp_path / f'readiness-probe-{index}.py'
    probe.write_text('import time\n'
                     f'time.sleep({sleep_seconds})\n'
                     'print(\'{"ready": "0.21.4"}\', flush=True)\n')
    owned = subprocess.Popen([sys.executable, str(probe)], stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             close_fds=True)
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


def test_invalid_and_late_artifact_or_preparation_refusal(tmp_path, monkeypatch):
    d, runtime = make_owned(tmp_path)
    read_calls = []
    prepared = []
    binds = []
    hook = {'read': None, 'argv': None}

    def forbidden_read(*args):
        read_calls.append(args)
        pytest.fail('artifact work after invalid end')

    original_read = n._read_artifact
    original_argv = n._argv

    def controlled_read(path, limit):
        read_calls.append((path, limit))
        result = original_read(path, limit)
        if hook['read'] is not None:
            hook['read']()
        return result

    def controlled_argv(rt, artifact, request):
        prepared.append(artifact)
        if hook['argv'] is not None:
            hook['argv']()
        return original_argv(rt, artifact, request)

    monkeypatch.setattr(n, '_read_artifact', forbidden_read)

    # Invalid ends refuse before any artifact, temporary-directory or child
    # work, and the refused owner cannot be re-started.
    for end in (None, '30.0', 30, True, float('nan'), float('inf'),
                time.monotonic() - 0.001, time.monotonic() + 30.5):
        session = new_session()
        with pytest.raises(n.TokenizerError, match='^tokenizer session refused$'):
            session._start_fixed_end(d, runtime, end)
        assert read_calls == [] and prepared == [] and binds == []
        assert session._initialized
        assert session._child is None and session._tmp is None
        with pytest.raises(n.TokenizerError, match='^tokenizer session refused$'):
            session._start_fixed_end(d, runtime, float('inf'))

    clock = Clock()
    monkeypatch.setattr(e.time, 'monotonic', clock)
    monkeypatch.setattr(n, '_read_artifact', controlled_read)
    monkeypatch.setattr(n, '_argv', controlled_argv)

    # Late actual artifact: the controlled clock expires the end after the
    # actual bounded read of the owned artifact returns; no temporary
    # directory or launch follows and the owner is refused.
    hook['read'] = lambda: clock.advance(5.0)
    session = new_session()
    with pytest.raises(n.TokenizerError, match='^tokenizer session refused$'):
        session._start_fixed_end(d, runtime, clock() + 2.0)
    assert len(read_calls) == 1 and read_calls[0][0] == d.artifact
    assert read_calls[0][1] == 32_000_000
    assert prepared == [] and binds == []
    assert session._child is None and session._tmp is None
    assert session not in e._OWNERS

    # Late owned preparation: the end expires after the real private temp
    # setup; no launch follows and the acquired temp state is cleaned.
    hook['read'] = None
    hook['argv'] = lambda: clock.advance(5.0)
    session = new_session()
    with pytest.raises(n.TokenizerError, match='^tokenizer session refused$'):
        session._start_fixed_end(d, runtime, clock() + 2.0)
    assert len(read_calls) == 2 and len(prepared) == 1
    tmp_dir = prepared[0].parent
    assert tmp_dir.name.startswith('embedding-tokenizer-')
    assert not tmp_dir.exists()
    assert binds == []
    assert session._child is None and session._tmp is None
    assert session not in e._OWNERS

    def faulting_clock(fault):
        calls = []

        def clock_fault():
            calls.append(1)
            if len(calls) == 1:
                raise fault
            return 1000.0

        return clock_fault, calls

    # The first genuine monotonic observation is inside the owned guard: a
    # synthetic ordinary first clock failure surfaces the fixed ordinary
    # refusal and releases the known-empty owner.
    clock_fault, calls = faulting_clock(RuntimeError('clock'))
    monkeypatch.setattr(e.time, 'monotonic', clock_fault)
    session = new_session()
    with pytest.raises(n.TokenizerError, match='^tokenizer session refused$'):
        session._start_fixed_end(d, runtime, 1002.0)
    assert len(calls) == 1
    assert session not in e._OWNERS
    assert session._initialized
    assert session._child is None and session._tmp is None
    with pytest.raises(n.TokenizerError, match='^tokenizer session refused$'):
        session._start_fixed_end(d, runtime, 1002.0)

    # The same first observation preserves a synthetic first interruption
    # identity and likewise releases the known-empty owner.
    interrupted = KeyboardInterrupt('clock interrupt')
    clock_fault, calls = faulting_clock(interrupted)
    monkeypatch.setattr(e.time, 'monotonic', clock_fault)
    session = new_session()
    with pytest.raises(KeyboardInterrupt, match='clock interrupt') as caught:
        session._start_fixed_end(d, runtime, 1002.0)
    assert caught.value is interrupted
    assert len(calls) == 1
    assert session not in e._OWNERS
    assert session._initialized
    assert session._child is None and session._tmp is None


def test_fixed_end_priority_and_readiness(tmp_path, monkeypatch):
    d, runtime = make_owned(tmp_path)
    clock = Clock()
    monkeypatch.setattr(e.time, 'monotonic', clock)
    children = []
    binds = []

    def ready_state(session):
        assert session._initialized
        assert session._child is not None and session._child.pid is not None
        assert session._tmp is not None and Path(session._tmp.name).exists()

    def closed_state(session, child):
        session.close()
        assert child.poll() is not None
        assert session._child is None and session._tmp is None

    # First original-end priority, bounded positive: the original caller end
    # is earlier than the legacy startup phase end, and a genuine readiness
    # inside it yields a usable session.
    with child_seam(tmp_path, children, binds, 1, 0.3) as child:
        session = new_session()
        session._start_fixed_end(d, runtime, clock() + 2.0)
        ready_state(session)
        assert session._child.pid == child.pid
        assert len(binds) == 1 and binds[0][0] == '/usr/bin/timeout'
        assert '--signal=KILL' in binds[0] and '/usr/bin/bwrap' in binds[0]
        assert binds[0][-1] == '/artifact.json'
        closed_state(session, child)

    # First original-end priority, late: the same original end is the
    # effective boundary, so readiness after it leaves no usable session and
    # the owned handle is cleaned.
    with child_seam(tmp_path, children, binds, 2, 2.0) as child:
        session = new_session()
        with pytest.raises(n.TokenizerError, match='^tokenizer session refused$'):
            session._start_fixed_end(d, runtime, clock() + 1.0)
        assert child.poll() is not None
        assert session._child is None and session._tmp is None
    assert session not in e._OWNERS

    # Late after child setup: the end expires between the actual test-owned
    # child setup and the readiness call; the readiness reader is not
    # invoked and the owned child and temp state are cleaned.
    reads = []
    real_read = e.TokenIDSession._read

    def readiness_recorded(owner, deadline):
        reads.append(deadline)
        raise AssertionError('readiness reader invoked after late child setup')

    def late_after_setup():
        clock.advance(5.0)

    with child_seam(tmp_path, children, binds, 7, 3.0, on_bind=late_after_setup) as child:
        session = new_session()
        monkeypatch.setattr(e.TokenIDSession, '_read', readiness_recorded)
        with pytest.raises(n.TokenizerError, match='^tokenizer session refused$'):
            session._start_fixed_end(d, runtime, clock() + 2.0)
        assert reads == []
        assert child.poll() is not None
        assert session._child is None and session._tmp is None
        monkeypatch.setattr(e.TokenIDSession, '_read', real_read)
    assert session not in e._OWNERS

    # Compatible legacy phase, bounded positive: a generous caller end leaves
    # the original startup phase end as the effective boundary.
    with child_seam(tmp_path, children, binds, 3, 0.3) as child:
        session = new_session()
        session._start_fixed_end(d, runtime, clock() + 29.9, e.Policy(startup_seconds=1.0))
        ready_state(session)
        closed_state(session, child)

    # Compatible legacy phase, late: the generous caller end does not extend
    # the startup, so late readiness refuses and cleans the owned state.
    with child_seam(tmp_path, children, binds, 4, 1.6) as child:
        session = new_session()
        with pytest.raises(n.TokenizerError, match='^tokenizer session refused$'):
            session._start_fixed_end(d, runtime, clock() + 29.9, e.Policy(startup_seconds=1.0))
        assert child.poll() is not None
        assert session._child is None and session._tmp is None

    # Interrupted readiness: the first actual non-Exception identity is
    # preserved ahead of later cleanup, which then runs to completion.
    with child_seam(tmp_path, children, binds, 5, 3.0) as child:
        session = new_session()
        interrupted = KeyboardInterrupt('startup interrupt')
        monkeypatch.setattr(e.TokenIDSession, '_read',
                            lambda *args: (_ for _ in ()).throw(interrupted))
        with pytest.raises(KeyboardInterrupt, match='startup interrupt') as caught:
            session._start_fixed_end(d, runtime, clock() + 2.0)
        assert caught.value is interrupted
        assert child.poll() is not None
        assert session._child is None and session._tmp is None

    # Interrupted readiness with a close fault: the same first identity is
    # preserved while the unresolved child and temp state stay retained.
    with child_seam(tmp_path, children, binds, 6, 3.0) as child:
        session = new_session()
        real_wait = subprocess.Popen.wait

        def wait_fault(self, timeout=None):
            raise OSError('wait')

        monkeypatch.setattr(subprocess.Popen, 'wait', wait_fault)
        interrupted = KeyboardInterrupt('startup interrupt')
        monkeypatch.setattr(e.TokenIDSession, '_read',
                            lambda *args: (_ for _ in ()).throw(interrupted))
        with pytest.raises(KeyboardInterrupt, match='startup interrupt') as caught:
            session._start_fixed_end(d, runtime, clock() + 2.0)
        assert caught.value is interrupted
        assert caught.value.cleanup_owner is session
        assert session._child is not None and session._child.pid == child.pid
        assert Path(session._tmp.name).exists()
        monkeypatch.setattr(subprocess.Popen, 'wait', real_wait)
        session.close()
        assert child.poll() is not None
        assert session._child is None and session._tmp is None
