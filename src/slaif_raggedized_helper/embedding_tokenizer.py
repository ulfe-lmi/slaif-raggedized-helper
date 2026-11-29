"""Owned, isolated sessions producing exact native embedding tokenizer IDs."""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import selectors
import subprocess
import tempfile
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

from . import native_tokenizers as native

_POPEN = subprocess.Popen
_OWNERS = set()


def _disarm_inherited_temp_finalizers():
    # The forked copy must not remove the creator's private directory at exit.
    for owner in tuple(_OWNERS):
        tmp = owner._tmp
        if tmp is not None:
            tmp._finalizer.detach()


os.register_at_fork(after_in_child=_disarm_inherited_temp_finalizers)


def _diagnose(error, owner, *, pending, note):
    """Best-effort metadata; the real owner retains its resources."""
    if note:
        try:
            error.add_note('tokenizer cleanup pending or interrupted')
        except BaseException:
            pass
    if pending:
        try:
            error.cleanup_owner = owner
        except BaseException:
            pass


@dataclass(frozen=True)
class Policy:
    max_artifact_bytes: int = 32_000_000
    max_request_bytes: int = 200_000
    max_chars: int = 100_000
    max_response_bytes: int = 16_384
    max_ids: int = 1024
    max_calls: int = 1024
    max_input_bytes: int = 32_000_000
    max_output_bytes: int = 16_000_000
    lifetime_seconds: float = 300
    startup_seconds: float = 5
    request_seconds: float = 2

    def __post_init__(self):
        for value, maximum in ((self.max_artifact_bytes, 32_000_000),
                               (self.max_request_bytes, 200_000), (self.max_chars, 100_000),
                               (self.max_response_bytes, 16_384), (self.max_ids, 1024),
                               (self.max_calls, 1024), (self.max_input_bytes, 32_000_000),
                               (self.max_output_bytes, 16_000_000)):
            if type(value) is not int or not 1 <= value <= maximum:
                raise native.TokenizerError('invalid tokenizer policy')
        for value, maximum in ((self.lifetime_seconds, 300), (self.startup_seconds, 5),
                               (self.request_seconds, 2)):
            if (type(value) not in (int, float) or not math.isfinite(value)
                    or not 0 < value <= maximum):
                raise native.TokenizerError('invalid tokenizer policy')


@dataclass(frozen=True)
class TokenIDReceipt:
    ids: tuple[int, ...]
    count: int
    artifact_sha256: str
    backend_version: str
    role: str
    model_revision: str
    preprocessing: str
    input_sha256: str
    nonce: str
    serialization: str = 'utf8-json-v1;no-truncation;no-padding;special-tokens'


class TokenIDSession:
    """Own a fixed native worker and its private artifact for a bounded lifetime."""

    def __new__(cls, *args, **kwargs):
        instance = super().__new__(cls)
        instance._creator_pid = os.getpid()
        instance._initialized = False
        return instance

    def __init__(self, definition, runtime, policy=None):
        self._check_creator()
        if self._initialized:
            raise native.TokenizerError('tokenizer session refused')
        self._initialized = True
        self._child = None
        self._tmp = None
        _OWNERS.add(self)
        self._buffer = bytearray()
        self._calls = self._input = self._output = 0
        started = time.monotonic()
        try:
            self._prepare(definition, runtime, policy, started)
            # Legacy shape: the original startup phase end and this lifetime
            # bound the shared genuine startup body.
            self._start_body(runtime, min(self._deadline,
                                          started + self._policy.startup_seconds),
                             observe_end_boundaries=False)
        except BaseException as error:
            self._refuse(error)

    def _prepare(self, definition, runtime, policy, started):
        # Nominal validation shared by the legacy constructor and the private
        # fixed startup entry; the exact prompt-independent tokenizer identity
        # checks stay at their current contract.
        if policy is not None and type(policy) is not Policy:
            raise ValueError
        self._policy = Policy() if policy is None else Policy(**policy.__dict__)
        self._deadline = started + self._policy.lifetime_seconds
        d = definition
        if (type(d) is not native.Definition or type(runtime) is not native.Runtime
                or type(d.sha256) is not str or not re.fullmatch('[0-9a-f]{64}', d.sha256)
                or d.backend_version != '0.21.4' or type(d.backend_version) is not str
                or d.role != 'bge_representation' or type(d.role) is not str
                or type(d.model_revision) is not str
                or not re.fullmatch('[0-9a-f]{40}', d.model_revision)
                or type(d.preprocessing) is not str or d.preprocessing != 'identity'):
            raise ValueError
        self._definition = d

    def _start_fixed_end(self, definition, runtime, op_end, policy=None):
        # Explicit private fixed startup entry for the admitted operation,
        # callable on this exact owner without creating an alternate process
        # or runtime type.  The caller's original exact finite float end is
        # required, never None or a stand-in, with positive remaining time
        # at most 30 seconds.
        self._check_creator()
        if self._initialized:
            raise native.TokenizerError('tokenizer session refused')
        self._initialized = True
        self._child = None
        self._tmp = None
        self._buffer = bytearray()
        self._calls = self._input = self._output = 0
        try:
            # The first genuine monotonic observation is inside the owned
            # error/cleanup guard; one-shot ownership registers only once it
            # is real, and a known-empty owner is released by the refusal.
            started = time.monotonic()
            _OWNERS.add(self)
            if (type(op_end) is not float or not math.isfinite(op_end)
                    or not 0 < op_end - time.monotonic() <= 30):
                raise ValueError
            self._prepare(definition, runtime, policy, started)
            # The genuine boundary is the earliest of the original caller end,
            # the original tokenizer startup phase end and this lifetime.
            boundary = min(op_end, started + self._policy.startup_seconds,
                           self._deadline)
            self._start_body(runtime, boundary, observe_end_boundaries=True)
        except BaseException as error:
            self._refuse(error)

    def _start_body(self, runtime, boundary, observe_end_boundaries):
        # Shared genuine bounded startup body: one actual artifact read, one
        # owned temporary copy, one child and the readiness line, all bounded
        # by the one absolute monotonic boundary.  Cooperative phase checks
        # only; the source gives no kernel-interruption claim.
        d = self._definition

        def remaining():
            if boundary - time.monotonic() <= 0:
                raise ValueError

        if observe_end_boundaries:
            # Before the first actual bounded artifact access.
            remaining()
        raw = native._read_artifact(d.artifact, self._policy.max_artifact_bytes)
        if hashlib.sha256(raw).hexdigest() != d.sha256:
            raise ValueError
        if observe_end_boundaries:
            # After the actual bounded artifact read, before private temp setup.
            remaining()
        self._tmp = tempfile.TemporaryDirectory(prefix='embedding-tokenizer-')
        artifact = Path(self._tmp.name) / 'artifact.json'
        artifact.write_bytes(raw)
        del raw
        argv = native._argv(runtime, artifact, artifact)
        i = argv.index('--ro-bind', argv.index('/artifact.json') + 1)
        del argv[i:i + 3]
        i = argv.index('/worker.py')
        argv[i - 1] = str(Path(__file__).with_name('embedding_tokenizer_worker.py')
                          .resolve(strict=True))
        argv[1:3] = ['--as=1073741824', '--cpu=30']
        argv = ['/usr/bin/timeout', '--signal=KILL',
                str(self._policy.lifetime_seconds) + 's'] + argv
        argv.append('/artifact.json')
        if observe_end_boundaries:
            # Before actual child creation.
            remaining()
        if subprocess.Popen is not _POPEN:
            raise ValueError
        self._child = _POPEN.__new__(_POPEN)
        _POPEN.__init__(self._child, argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                        stderr=subprocess.DEVNULL, close_fds=True)
        os.set_blocking(self._child.stdin.fileno(), False)
        os.set_blocking(self._child.stdout.fileno(), False)
        if observe_end_boundaries:
            # After child setup, immediately before the readiness read.
            remaining()
        if (self._parse(self._read(boundary)) != {'ready': '0.21.4'}
                or time.monotonic() >= boundary):
            raise ValueError

    @staticmethod
    def _parse(data):
        def unique(pairs):
            result = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError
                result[key] = value
            return result
        return json.loads(data.decode('utf-8', 'strict'), object_pairs_hook=unique,
                          parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))

    def _read(self, deadline):
        with selectors.DefaultSelector() as sel:
            sel.register(self._child.stdout, selectors.EVENT_READ)
            while True:
                if b'\n' in self._buffer:
                    line, _, rest = self._buffer.partition(b'\n')
                    self._buffer = bytearray(rest)
                    if rest or len(line) > self._policy.max_response_bytes:
                        raise ValueError
                    return bytes(line)
                if len(self._buffer) > self._policy.max_response_bytes:
                    raise ValueError
                remaining = deadline - time.monotonic()
                if remaining <= 0 or not sel.select(remaining):
                    raise ValueError
                data = os.read(self._child.stdout.fileno(),
                               self._policy.max_response_bytes + 1 - len(self._buffer))
                if not data:
                    raise ValueError
                self._buffer.extend(data)
                self._output += len(data)
                if self._output > self._policy.max_output_bytes:
                    raise ValueError

    def _check_creator(self):
        if os.getpid() != self._creator_pid:
            raise native.TokenizerError('tokenizer session refused')

    def encode(self, text):
        # Public legacy entry: the original unguarded delegation shape.
        return self._encode_body(text, None, None)

    def _encode_guarded(self, text, admission, op_end):
        # Explicit private guarded entry for the admitted operation.  The
        # exact real admission is required, never None or a stand-in.
        from . import private_policy_request as ppr

        if (type(admission) is not ppr.PolicyRequestAdmission
                or type(op_end) is not float or not math.isfinite(op_end)
                or op_end <= 0):
            raise ValueError
        op_end = min(op_end, admission._end)
        return self._encode_body(text, admission, op_end)

    def _encode_body(self, text, admission, op_end):
        self._check_creator()
        try:
            if (self._child is None or self._child.poll() is not None or type(text) is not str
                    or len(text) > self._policy.max_chars):
                raise ValueError
            text.encode('utf-8', 'strict')
            inputs = json.dumps([text, None], ensure_ascii=True, separators=(',', ':')).encode()
            digest = hashlib.sha256(inputs).hexdigest()
            nonce = uuid.uuid4().hex
            wire = json.dumps({'text': text, 'nonce': nonce}, ensure_ascii=True,
                              separators=(',', ':')).encode() + b'\n'
            self._calls += 1
            self._input += len(wire)
            if (len(wire) > self._policy.max_request_bytes or self._calls > self._policy.max_calls
                    or self._input > self._policy.max_input_bytes):
                raise ValueError
            deadline = min(self._deadline, time.monotonic() + self._policy.request_seconds)
            if admission is not None:
                # Tighten the per-child wait against the one bounded
                # operation end; it can only shorten, never extend.
                deadline = min(deadline, op_end)
            with selectors.DefaultSelector() as sel:
                sel.register(self._child.stdin, selectors.EVENT_WRITE)
                sent = 0
                while sent < len(wire):
                    remaining = deadline - time.monotonic()
                    if remaining <= 0 or not sel.select(remaining):
                        raise ValueError
                    if admission is not None:
                        # Real remaining after genuine write readiness,
                        # before any guarded write.  The first selected read
                        # stays after that readiness and fires once; resumed
                        # partial writes re-check remaining only, without a
                        # second selected observation.
                        remaining = deadline - time.monotonic()
                        if remaining <= 0:
                            raise ValueError
                        if sent == 0:
                            # One genuine selected observation immediately
                            # before the first real host tokenizer text
                            # os.write; the fresh remaining is clamped to the
                            # accepted 1..30000 ms reader range, rechecked
                            # after the observation, and the admission's one
                            # absolute end is never reset.
                            call_ms = int(remaining * 1000)
                            if call_ms < 1:
                                raise ValueError
                            call_ms = min(call_ms, 30000)
                            if not admission.recheck(deadline_ms=call_ms):
                                raise ValueError
                            remaining = deadline - time.monotonic()
                            if remaining <= 0:
                                raise ValueError
                    sent += os.write(self._child.stdin.fileno(), wire[sent:])
            result = self._parse(self._read(deadline))
            with selectors.DefaultSelector() as sel:
                sel.register(self._child.stdout, selectors.EVENT_READ)
                if sel.select(0):
                    raise ValueError
            if (type(result) is not dict or set(result) !=
                    {'nonce', 'count', 'ids', 'digest', 'version'}
                    or result['nonce'] != nonce or result['digest'] != digest
                    or result['version'] != '0.21.4' or type(result['ids']) is not list
                    or type(result['count']) is not int or result['count'] != len(result['ids'])
                    or not 2 <= result['count'] <= self._policy.max_ids
                    or any(type(x) is not int or not 0 <= x <= 2**31 - 1 for x in result['ids'])
                    or time.monotonic() >= deadline):
                raise ValueError
            d = self._definition
            return TokenIDReceipt(tuple(result['ids']), result['count'], d.sha256,
                                  d.backend_version, d.role, d.model_revision, d.preprocessing,
                                  digest, nonce)
        except BaseException as error:
            self._refuse(error)

    def _refuse(self, error):
        self._check_creator()
        cleanup_error = None
        try:
            self.close()
        except BaseException as caught:
            cleanup_error = caught
        pending = self._child is not None or self._tmp is not None
        if not isinstance(error, Exception):
            selected = error
        elif cleanup_error is not None and not isinstance(cleanup_error, Exception):
            selected = cleanup_error
        else:
            refused = native.TokenizerError('tokenizer session refused')
            if pending:
                refused.owner = self
            raise refused from None
        _diagnose(selected, self, pending=pending, note=cleanup_error is not None)
        raise selected

    def close(self):
        self._check_creator()
        child = self._child
        first = None

        def remember(error):
            nonlocal first
            if first is None or (isinstance(first, Exception) and
                                 not isinstance(error, Exception)):
                first = error

        def attempt(fn):
            nonlocal first
            try:
                return fn()
            except ProcessLookupError:
                return None
            except BaseException as error:
                remember(error)
                return None

        if child is not None and not hasattr(child, '_waitpid_lock'):
            # The stdlib initializer creates its wait lock before any process creation.
            self._child = child = None
        if child is not None:
            # An interrupted Popen initializer can leave creation uncertain. Retain the
            # exact owner and artifact until the actual handle is known to be usable.
            if not getattr(child, '_child_created', False):
                raise native.TokenizerError('tokenizer cleanup pending')
            if child.stdin is not None:
                attempt(child.stdin.close)
            # Keep the exact handle until wait confirms the child was reaped.
            attempt(child.terminate)
            reaped = False
            try:
                child.wait(timeout=0.4)
                reaped = True
            except BaseException as error:
                if not isinstance(error, subprocess.TimeoutExpired):
                    remember(error)
                attempt(child.kill)
                try:
                    child.wait(timeout=0.4)
                    reaped = True
                except BaseException as later:
                    remember(later)
            if child.stdout is not None:
                attempt(child.stdout.close)
            if reaped and first is None:
                self._child = None
        if self._child is None and self._tmp is not None:
            tmp = self._tmp
            try:
                tmp.cleanup()
                self._tmp = None
            except BaseException as error:
                remember(error)
        if first is not None:
            raise first
        if self._child is None and self._tmp is None:
            _OWNERS.discard(self)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        try:
            self.close()
        except BaseException as cleanup_error:
            if exc is None or (isinstance(exc, Exception)
                               and not isinstance(cleanup_error, Exception)):
                raise
            _diagnose(exc, self, pending=True, note=True)
        return False
