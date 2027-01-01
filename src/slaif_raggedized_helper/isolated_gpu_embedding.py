"""Borrowed GPU parent and independent native tokenizer composition.

Identity declarations describe software inputs; they are not execution authority.
"""

import dataclasses
import hashlib
import io
import json
import os
import re
import selectors
import stat
import time
import uuid
import weakref
from pathlib import Path

from . import embedding_native_identity as native_identity
from . import embedding_vectors, gpu_worker_identity, gpu_worker_protocol as wire
from . import native_tokenizers
from .schema import EmbeddingDefinition, EmbeddingExecution, FINGERPRINT_VERSION, fingerprint

DOMAIN = b"slaif-isolated-gpu-fp16-cls-execution-v1\n"
SCOPE = (
    "Native selected Python/package/source FILE identity plus raw GPU worker pinned "
    "Python/driver/source/profile and package metadata; excludes stdlib/system/launcher "
    "libraries, GPU package contents, actual ABI/runtime execution, publisher/authenticity, "
    "current authorization and model/hardware/security/license qualification."
)
SOURCES = (
    "isolated_gpu_embedding.py",
    "gpu_worker_identity.py",
    "embedding_native_identity.py",
    "embedding_tokenizer.py",
    "embedding_tokenizer_worker.py",
    "native_tokenizers.py",
    "embedding_vectors.py",
    "schema.py",
)
HEX = re.compile(r"[0-9a-f]{64}\Z")


class SessionRefused(ValueError):
    """Content-free refusal; no declaration confers execution authority."""


@dataclasses.dataclass(frozen=True)
class PlannedContract:
    execution_record: bytes
    execution_fingerprint: str
    native_runtime_record: bytes
    space_id: str
    definition_fingerprint: str
    intended_execution_fingerprint: str


def _json(value):
    return json.dumps(
        value, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False
    ).encode("ascii")


def _digest(raw):
    return "sha256:" + hashlib.sha256(DOMAIN + raw).hexdigest()


def _hex(value):
    return type(value) is str and HEX.fullmatch(value) is not None


def _keys(value, keys):
    if type(value) is not dict or set(value) != set(keys):
        raise ValueError


def _intended(definition):
    return fingerprint(
        {
            "version": FINGERPRINT_VERSION,
            "kind": "embedding-execution",
            "space": definition,
            "device": "gpu",
            "dtype": "fp16",
        }
    )


def _bridge():
    root = Path(__file__).parent
    return {
        name: hashlib.sha256(native_tokenizers._read_artifact(root / name, 1024 * 1024)).hexdigest()
        for name in SOURCES
    }


def validate_record(execution_record, native_runtime_record):
    """Validate canonical persisted declarations; do not infer live ownership."""
    try:
        if type(execution_record) is not bytes or len(execution_record) > 32768:
            raise ValueError
        obj = wire.parse(execution_record)
        if _json(obj) != execution_record:
            raise ValueError
        _keys(
            obj,
            (
                "schema",
                "contract",
                "space_id",
                "definition_fingerprint",
                "intended_execution_fingerprint",
                "worker",
                "native",
                "normalization_policy_id",
                "bridge",
                "hardware_qualification",
                "runtime_integrity_scope",
            ),
        )
        if (
            type(obj["schema"]) is not int
            or obj["schema"] != 1
            or obj["contract"] != "isolated-gpu-fp16-cls-v1"
            or obj["hardware_qualification"] != "unknown"
            or obj["runtime_integrity_scope"] != SCOPE
            or obj["normalization_policy_id"] != embedding_vectors.POLICY_ID
            or not _hex(obj["space_id"])
        ):
            raise ValueError
        definition = obj["definition_fingerprint"]
        if (
            type(definition) is not str
            or not definition.startswith("sha256:")
            or not _hex(definition[7:])
            or obj["intended_execution_fingerprint"] != _intended(definition)
        ):
            raise ValueError
        worker = obj["worker"]
        _keys(worker, ("record", "fingerprint"))
        worker_raw = _json(worker["record"])
        if (
            gpu_worker_identity.validate_record(worker_raw) != worker["fingerprint"]
            or worker["record"]["space_id"] != obj["space_id"]
            or worker["record"]["definition_fingerprint"] != definition
        ):
            raise ValueError
        native = obj["native"]
        _keys(
            native,
            (
                "artifact_sha256",
                "backend_version",
                "role",
                "model_revision",
                "preprocessing",
                "runtime_fingerprint",
                "runtime_record_sha256",
            ),
        )
        if (
            not _hex(native["artifact_sha256"])
            or native["backend_version"] != "0.21.4"
            or native["role"] != "bge_representation"
            or native["preprocessing"] != "identity"
            or type(native["model_revision"]) is not str
            or re.fullmatch(r"[0-9a-f]{40}", native["model_revision"]) is None
            or native_identity.validate_record(native_runtime_record)
            != native["runtime_fingerprint"]
            or hashlib.sha256(native_runtime_record).hexdigest() != native["runtime_record_sha256"]
        ):
            raise ValueError
        _keys(obj["bridge"], SOURCES)
        if any(not _hex(value) for value in obj["bridge"].values()):
            raise ValueError
        detached = json.loads(native_runtime_record)
        if any(
            detached["sources"][name] != obj["bridge"][name] for name in native_identity.SOURCES
        ):
            raise ValueError
        return _digest(execution_record)
    except Exception:
        raise SessionRefused("embedding session refused") from None


def _read_prepared_token(prepared):
    start = wire.parse(prepared.startup)
    definition = EmbeddingDefinition.model_validate(start["definition"], strict=True)
    token = start["tokenizer"]
    _keys(token, ("sha256", "backend_version", "role", "model_revision", "preprocessing"))
    if (
        not _hex(token["sha256"])
        or token["backend_version"] != "0.21.4"
        or token["role"] != "bge_representation"
        or token["preprocessing"] != "identity"
        or type(token["model_revision"]) is not str
        or re.fullmatch(r"[0-9a-f]{40}", token["model_revision"]) is None
        or definition.checkpoint_revision != token["model_revision"]
        or definition.tokenizer_revision != token["model_revision"]
    ):
        raise ValueError
    path = Path("/proc/self/fd") / str(prepared._descriptors["artifacts"]) / "tokenizer.json"
    if (
        hashlib.sha256(native_tokenizers._read_artifact(path, 32_000_000)).hexdigest()
        != token["sha256"]
    ):
        raise ValueError
    return definition, native_tokenizers.Definition(path, **token)


def _prepared_token(prepared):
    prepared.revalidate()
    result = _read_prepared_token(prepared)
    prepared.revalidate()
    return result


def _prediction_records(prepared):
    from . import gpu_worker_launch

    if type(prepared) is not gpu_worker_launch.PreparedLaunch or prepared._pid != os.getpid():
        raise ValueError
    # Each observation brackets both record reads with full validation.
    # The second observation starts afresh after native prediction.
    prepared.revalidate()
    worker = gpu_worker_identity._compose_record(prepared)
    definition, token = _read_prepared_token(prepared)
    prepared.revalidate()
    return worker, definition, token


def _compose_plan(worker, definition, token, native, bridge):
    worker_record = wire.parse(worker.record_bytes)
    intended = EmbeddingExecution(definition=definition, device="gpu", dtype="fp16").fingerprint()
    obj = {
        "schema": 1,
        "contract": "isolated-gpu-fp16-cls-v1",
        "space_id": worker_record["space_id"],
        "definition_fingerprint": definition.fingerprint(),
        "intended_execution_fingerprint": intended,
        "worker": {"record": worker_record, "fingerprint": worker.fingerprint},
        "native": {
            "artifact_sha256": token.sha256,
            "backend_version": token.backend_version,
            "role": token.role,
            "model_revision": token.model_revision,
            "preprocessing": token.preprocessing,
            "runtime_fingerprint": native.fingerprint,
            "runtime_record_sha256": hashlib.sha256(native.record_bytes).hexdigest(),
        },
        "normalization_policy_id": embedding_vectors.POLICY_ID,
        "bridge": bridge,
        "hardware_qualification": "unknown",
        "runtime_integrity_scope": SCOPE,
    }
    raw = _json(obj)
    return PlannedContract(
        raw,
        validate_record(raw, native.record_bytes),
        native.record_bytes,
        obj["space_id"],
        definition.fingerprint(),
        intended,
    )


def predict(prepared, tokenizer_runtime):
    """Revalidate prepared inputs without launching a worker."""
    try:
        records = _prediction_records(prepared)
        worker, definition, token = records
        native = native_identity.predict(tokenizer_runtime)
        bridge = _bridge()
        result = _compose_plan(worker, definition, token, native, bridge)
        if _prediction_records(prepared) != records or _bridge() != bridge:
            raise ValueError
        return result
    except Exception:
        raise SessionRefused("embedding session refused") from None


def _raw_rows(result, ready, count):
    from . import gpu_embedding_worker

    if (
        type(result) is not gpu_embedding_worker.RawCLSResult
        or type(result.binding) is not tuple
        or result.binding != tuple(sorted(wire.parse(ready).items()))
    ):
        raise ValueError
    wire.output_ok(result.rows, count)
    return result.rows


@dataclasses.dataclass(frozen=True)
class EncodedBatch:
    vectors: embedding_vectors.NormalizedVectors
    receipts: tuple
    space_id: str
    definition_fingerprint: str
    intended_execution_fingerprint: str
    execution_record: bytes
    execution_fingerprint: str
    native_runtime_record: bytes


# Strong references retain cleanup owners even if a caller loses its session.
_owners = {}
_closed = weakref.WeakKeyDictionary()


def _note(error, owner):
    try:
        error.add_note("embedding session cleanup pending")
    except BaseException:
        pass
    try:
        error.cleanup_owner = owner
    except BaseException:
        pass


class GPUTextEmbeddingSession:
    """Own only a native tokenizer; borrow the caller's registered GPU parent."""

    def __new__(cls, *args, **kwargs):
        import threading

        if cls is not GPUTextEmbeddingSession:
            raise SessionRefused("embedding session refused")
        obj = super().__new__(cls)
        obj._creator = os.getpid()
        obj._initialized = False
        obj._lock = threading.Lock()
        _owners[id(obj)] = [
            obj,
            obj._creator,
            obj._lock,
            None,
            None,
            None,
            None,
            None,
            set(),
            False,
        ]
        return obj

    def __init__(self, worker, tokenizer_runtime):
        from . import embedding_tokenizer

        record = self._acquire()
        if record[9] or self._initialized:
            record[2].release()
            raise SessionRefused("embedding session refused")
        record[9] = True
        self._initialized = True
        self._state = "initializing"
        try:
            guards = self._guards()
            observed = gpu_worker_identity.observe(worker)
            self._worker = worker
            self._prepared = worker._prepared
            self._runtime = tokenizer_runtime
            startup = self._prepared.startup
            artifacts_fd = self._prepared._descriptors["artifacts"]
            definition, self._definition = _prepared_token(self._prepared)
            native = native_identity.predict(tokenizer_runtime)
            bridge = _bridge()
            self._plan = _compose_plan(observed, definition, self._definition, native, bridge)
            self._ready = observed.ready_binding_bytes
            self._vocab = worker._vocab
            self._max_rows = worker._policy.max_rows
            current_worker = gpu_worker_identity.observe(worker)
            current_native = native_identity.predict(tokenizer_runtime)
            current_bridge = _bridge()
            planned = wire.parse(self._plan.execution_record)
            if (
                current_worker != observed
                or current_worker.record_bytes != _json(planned["worker"]["record"])
                or current_worker.fingerprint != planned["worker"]["fingerprint"]
                or current_native != native
                or current_native.record_bytes != self._plan.native_runtime_record
                or current_native.fingerprint != planned["native"]["runtime_fingerprint"]
                or current_bridge != bridge
                or current_bridge != planned["bridge"]
                or self._guards() != guards
            ):
                raise ValueError
            GPUTextEmbeddingSession._check_pinned_token(self, startup, artifacts_fd)
            self._native = embedding_tokenizer.TokenIDSession.__new__(
                embedding_tokenizer.TokenIDSession
            )
            record[3] = self._native
            embedding_tokenizer.TokenIDSession.__init__(
                self._native, self._definition, self._runtime
            )
            record[5] = (
                self._native._child,
                self._native._tmp,
                self._native._deadline,
                self._native._tmp.name,
                GPUTextEmbeddingSession._pipes(self._native._child),
            )
            record[6] = dataclasses.astuple(self._plan)
            record[7] = (dataclasses.astuple(self._runtime), dataclasses.astuple(self._definition))
            record[4] = (
                worker,
                self._prepared,
                tokenizer_runtime,
                self._plan,
                self._ready,
                self._vocab,
                self._max_rows,
                self._definition,
                guards,
                startup,
                artifacts_fd,
            )
            self._state = "open"
            self._check()
        except BaseException as error:
            self._fail(error)
        finally:
            record[2].release()

    def _admit(self):
        record = _owners.get(id(self))
        if record is None:
            record = _closed.get(self)
        if (
            record is None
            or (
                record[0] is not self
                and (not isinstance(record[0], weakref.ReferenceType) or record[0]() is not self)
            )
            or record[1] != os.getpid()
            or self._creator != record[1]
            or self._lock is not record[2]
            or self._initialized is not record[9]
        ):
            raise SessionRefused("embedding session refused")
        return record

    def _acquire(self):
        record = self._admit()
        if not record[2].acquire(blocking=False):
            raise SessionRefused("embedding session refused")
        return record

    @staticmethod
    def _guards():
        from . import embedding_tokenizer, gpu_embedding_worker

        cls = GPUTextEmbeddingSession
        return (
            predict,
            validate_record,
            _prepared_token,
            _read_prepared_token,
            _compose_plan,
            native_tokenizers._read_artifact,
            cls._check_pinned_token,
            _bridge,
            _raw_rows,
            gpu_worker_identity.observe,
            native_identity.predict,
            embedding_vectors.normalize_rows,
            cls._check,
            cls.encode,
            cls.close,
            cls._renew,
            cls._receipt,
            cls._pipes,
            cls._exchange_group,
            cls._group_budget,
            cls._read_group,
            cls._quiet,
            gpu_embedding_worker.GPUEmbeddingWorker.forward_cls,
            embedding_tokenizer.TokenIDSession.__new__,
            embedding_tokenizer.TokenIDSession._check_creator,
            embedding_tokenizer.TokenIDSession._prepare,
            embedding_tokenizer.TokenIDSession._start_body,
            embedding_tokenizer.TokenIDSession._encode_body,
            embedding_tokenizer.TokenIDSession._read,
            embedding_tokenizer.TokenIDSession._parse,
            embedding_tokenizer.TokenIDSession._refuse,
            cls._drain,
            cls._preflight,
            cls._budget,
            cls.__init__,
            cls.__enter__,
            cls.__exit__,
            cls._admit,
            cls._acquire,
            cls._fail,
            cls._guards,
            embedding_tokenizer.TokenIDSession.__init__,
            embedding_tokenizer.TokenIDSession.encode,
            embedding_tokenizer.TokenIDSession.close,
        )

    def _check_pinned_token(self, startup, artifacts_fd):
        """Check the token binding immediately after a full live observation.

        The locked worker observation admits the prepared launch, including its
        startup bytes and descriptor identities. The constructor checked the exact
        definition from these same bytes. Independently hash the pinned tokenizer
        here, with no reuse of validation across observations.
        """
        prepared = self._prepared
        path = Path("/proc/self/fd") / str(artifacts_fd) / "tokenizer.json"
        if (
            self._worker._prepared is not prepared
            or type(prepared.startup) is not bytes
            or prepared.startup != startup
            or prepared._descriptors["artifacts"] != artifacts_fd
            or self._definition.artifact != path
            or hashlib.sha256(native_tokenizers._read_artifact(path, 32_000_000)).hexdigest()
            != self._definition.sha256
        ):
            raise ValueError

    def _check(self):
        record = self._admit()
        if (
            record[4][:9]
            != (
                self._worker,
                self._prepared,
                self._runtime,
                self._plan,
                self._ready,
                self._vocab,
                self._max_rows,
                self._definition,
                self._guards(),
            )
            or self._state != "open"
            or record[3] is not self._native
            or self._worker._prepared is not self._prepared
        ):
            raise ValueError
        if (
            dataclasses.astuple(self._plan) != record[6]
            or (dataclasses.astuple(self._runtime), dataclasses.astuple(self._definition))
            != record[7]
            or validate_record(self._plan.execution_record, self._plan.native_runtime_record)
            != self._plan.execution_fingerprint
        ):
            raise ValueError
        observed = gpu_worker_identity.observe(self._worker)
        planned = json.loads(self._plan.execution_record)
        current_native = native_identity.predict(self._runtime)
        if (
            observed.ready_binding_bytes != self._ready
            or current_native.record_bytes != self._plan.native_runtime_record
            or current_native.fingerprint != planned["native"]["runtime_fingerprint"]
            or _bridge() != planned["bridge"]
            or observed.record_bytes != _json(planned["worker"]["record"])
            or observed.fingerprint != planned["worker"]["fingerprint"]
            or self._worker._vocab != self._vocab
            or self._worker._policy.max_rows != self._max_rows
        ):
            raise ValueError
        from . import embedding_tokenizer

        policy = dataclasses.asdict(self._native._policy)
        expected_policy = dataclasses.asdict(embedding_tokenizer.Policy())
        if (
            type(self._native._policy) is not embedding_tokenizer.Policy
            or any(
                type(policy[name]) is not type(value) or policy[name] != value
                for name, value in expected_policy.items()
            )
            or type(self._native) is not embedding_tokenizer.TokenIDSession
            or self._native not in embedding_tokenizer._OWNERS
            or self._native._creator_pid != os.getpid()
            or not self._native._initialized
            or self._native._child is None
            or record[5]
            != (
                self._native._child,
                self._native._tmp,
                self._native._deadline,
                self._native._tmp.name,
                GPUTextEmbeddingSession._pipes(self._native._child),
            )
            or self._native._child.poll() is not None
            or hashlib.sha256(
                native_tokenizers._read_artifact(Path(record[5][3]) / "artifact.json", 32_000_000)
            ).hexdigest()
            != self._definition.sha256
            or self._native._definition != self._definition
        ):
            raise ValueError

        GPUTextEmbeddingSession._check_pinned_token(self, *record[4][9:])

    def _drain(self):
        record = self._admit()
        native = record[3]
        if native is not None:
            native.close()
            if native._child is not None or native._tmp is not None:
                raise SessionRefused("embedding session refused")
            record[3] = None
            record[5] = None
        self._state = "closed"
        if _owners.get(id(self)) is record:
            closed = [
                weakref.ref(self),
                record[1],
                record[2],
                None,
                None,
                None,
                None,
                None,
                None,
                record[9],
            ]
            _closed[self] = closed
            del _owners[id(self)]

    def _fail(self, error):
        cleanup = None
        try:
            self._drain()
        except BaseException as caught:
            cleanup = caught
        pending = self._admit()[3] is not None
        if not isinstance(error, Exception):
            selected = error
        elif cleanup is not None and not isinstance(cleanup, Exception):
            selected = cleanup
        else:
            selected = SessionRefused("embedding session refused")
            if pending:
                _note(selected, self)
        if pending:
            _note(selected, self)
        raise selected from None

    def close(self):
        record = self._acquire()
        try:
            record[9] = True
            self._initialized = True
            self._drain()
        finally:
            record[2].release()

    def __enter__(self):
        self._admit()
        if self._state != "open":
            raise SessionRefused("embedding session refused")
        return self

    def __exit__(self, exc_type, exc, tb):
        try:
            self.close()
        except BaseException as cleanup:
            if exc is None or (isinstance(exc, Exception) and not isinstance(cleanup, Exception)):
                raise
            _note(exc, self)
        return False

    def _preflight(self, texts):
        if type(texts) not in (list, tuple) or not 1 <= len(texts) <= min(128, self._max_rows):
            raise ValueError
        texts = tuple(texts)
        if (
            any(type(t) is not str or len(t) > 100000 for t in texts)
            or sum(map(len, texts)) > 1000000
        ):
            raise ValueError
        sizes = []
        for text in texts:
            text.encode("utf-8", "strict")
            sizes.append(
                len(
                    json.dumps(
                        {"text": text, "nonce": "0" * 32}, ensure_ascii=True, separators=(",", ":")
                    ).encode()
                )
                + 1
            )
        if any(size > 200000 for size in sizes) or sum(sizes) > 4000000:
            raise ValueError
        return texts, sizes

    def _budget(self, count):
        """Refuse before text exposure if the borrowed parent lacks worst-case room."""
        worker = self._worker
        pump = worker._pump
        policy = worker._policy
        worst_rows = [[self._vocab - 1] * 1024 for _ in range(count)]
        request = wire.encode({"nonce": "0" * 32, "digest": "0" * 64, "rows": worst_rows})
        response = len(self._ready) + count * 32770 + 512
        if (
            worker._calls + 1 >= policy.calls
            or len(request) + 1 > policy.request_bytes
            or response > policy.response_bytes
            or pump.written + len(request) + 1 > policy.total_input_bytes
            or pump.read + response > policy.total_output_bytes
            or pump.read + response > pump.resource.output_bytes
            or pump.deadline <= time.monotonic()
        ):
            raise ValueError

    def _renew(self, sizes):
        from . import embedding_tokenizer

        old = self._native
        policy = old._policy

        def insufficient(owner):
            return (
                owner._deadline - time.monotonic() <= 5 + 2 * len(sizes)
                or owner._calls + len(sizes) > policy.max_calls
                or owner._input + sum(sizes) > policy.max_input_bytes
                or owner._output + len(sizes) * (policy.max_response_bytes + 1)
                > policy.max_output_bytes
            )

        if insufficient(old):
            old.close()
            if old._child is not None or old._tmp is not None:
                raise ValueError
            record = self._admit()
            record[3] = None
            fresh = embedding_tokenizer.TokenIDSession.__new__(embedding_tokenizer.TokenIDSession)
            self._native = fresh
            record[3] = fresh
            embedding_tokenizer.TokenIDSession.__init__(fresh, self._definition, self._runtime)
            record[5] = (
                fresh._child, fresh._tmp, fresh._deadline, fresh._tmp.name,
                GPUTextEmbeddingSession._pipes(fresh._child),
            )
            if insufficient(fresh):
                raise ValueError
            return True
        return False

    @staticmethod
    def _pipes(child):
        """Pin the exact handles and their kernel pipe identities."""
        pipes = []
        streams = ((child.stdin, io.BufferedWriter), (child.stdout, io.BufferedReader))
        for stream, expected in streams:
            if type(stream) is not expected:
                raise ValueError
            fd = stream.fileno()
            info = os.fstat(fd)
            if not stat.S_ISFIFO(info.st_mode) or os.get_blocking(fd):
                raise ValueError
            pipes.append((stream, fd, info.st_dev, info.st_ino))
        return tuple(pipes)

    @staticmethod
    def _group_budget(owner, count, size):
        policy = owner._policy
        if (
            owner._buffer
            or owner._calls + count > policy.max_calls
            or owner._input + size > policy.max_input_bytes
            or owner._output + count * (policy.max_response_bytes + 1)
            > policy.max_output_bytes
        ):
            raise ValueError

    def _exchange_group(self, record, texts, sizes, pipe_bound):
        from . import embedding_tokenizer

        owner = record[3]
        child, temporary, lifetime, _, pipes = record[5]
        (_, write_fd, _, _), (_, read_fd, _, _) = pipes
        policy = owner._policy
        policy_values = dataclasses.astuple(policy)
        nonces = [uuid.uuid4().hex for _ in texts]
        if (
            any(re.fullmatch(r"[0-9a-f]{32}", nonce) is None for nonce in nonces)
            or len(set(nonces)) != len(nonces)
            or record[8].intersection(nonces)
        ):
            raise ValueError
        frames = [
            json.dumps({"text": text, "nonce": nonce}, ensure_ascii=True, separators=(",", ":"))
            .encode("ascii") + b"\n"
            for text, nonce in zip(texts, nonces, strict=True)
        ]
        if [len(frame) for frame in frames] != sizes or max(sizes) > policy.max_request_bytes:
            raise ValueError
        payload = b"".join(frames)
        GPUTextEmbeddingSession._group_budget(owner, len(texts), len(payload))

        end = min(lifetime, time.monotonic() + policy.request_seconds)
        with selectors.DefaultSelector() as selector:
            selector.register(write_fd, selectors.EVENT_WRITE)
            remaining = end - time.monotonic()
            if remaining <= 0 or not selector.select(remaining):
                raise ValueError
            if (
                self._admit() is not record
                or self._native is not owner or record[3] is not owner
                or owner._creator_pid != os.getpid() or owner not in embedding_tokenizer._OWNERS
                or owner._child is not child or child.poll() is not None
                or owner._tmp is not temporary or owner._definition != self._definition
                or owner._deadline != lifetime or owner._policy is not policy
                or dataclasses.astuple(policy) != policy_values
                or self._guards() != record[4][8]
                or GPUTextEmbeddingSession._pipes(child) != pipes
                or not len(payload) <= min(pipe_bound, os.fpathconf(write_fd, "PC_PIPE_BUF"))
            ):
                raise ValueError
            GPUTextEmbeddingSession._group_budget(owner, len(texts), len(payload))
            GPUTextEmbeddingSession._quiet(read_fd)
            if time.monotonic() >= end:
                raise ValueError
            owner._calls += len(texts)
            owner._input += len(payload)
            # One nonblocking atomic attempt. Any short or interrupted write
            # stays spent and the bridge drains the native owner.
            if os.write(write_fd, payload) != len(payload):
                raise ValueError

        replies = GPUTextEmbeddingSession._read_group(owner, read_fd, len(texts), end)
        definition = self._definition
        receipts = []
        for reply, text, nonce in zip(replies, texts, nonces, strict=True):
            result = embedding_tokenizer.TokenIDSession._parse(reply)
            _keys(result, {"nonce", "count", "ids", "digest", "version"})
            if (
                type(result["nonce"]) is not str or result["nonce"] != nonce
                or type(result["digest"]) is not str
                or type(result["version"]) is not str
                or result["version"] != definition.backend_version
                or type(result["ids"]) is not list
                or type(result["count"]) is not int
                or not 2 <= result["count"] <= policy.max_ids
                or any(type(i) is not int or not 0 <= i <= 2**31 - 1 for i in result["ids"])
            ):
                raise ValueError
            receipt = embedding_tokenizer.TokenIDReceipt(
                tuple(result["ids"]), result["count"], definition.sha256,
                definition.backend_version, definition.role, definition.model_revision,
                definition.preprocessing, result["digest"], nonce,
            )
            self._receipt(receipt, text)
            receipts.append(receipt)
        if time.monotonic() >= end:
            raise ValueError
        return receipts

    @staticmethod
    def _quiet(fd):
        with selectors.DefaultSelector() as selector:
            selector.register(fd, selectors.EVENT_READ)
            if selector.select(0):
                raise ValueError

    @staticmethod
    def _read_group(owner, fd, count, end):
        policy = owner._policy
        limit = policy.max_response_bytes
        buffer = bytearray()
        replies = []
        with selectors.DefaultSelector() as selector:
            selector.register(fd, selectors.EVENT_READ)
            while len(replies) < count:
                remaining = end - time.monotonic()
                if remaining <= 0 or not selector.select(remaining):
                    raise ValueError
                block = os.read(fd, min(limit + 1, policy.max_output_bytes - owner._output + 1))
                owner._output += len(block)
                if not block or owner._output > policy.max_output_bytes:
                    raise ValueError
                buffer.extend(block)
                while (newline := buffer.find(b"\n")) >= 0:
                    if newline > limit or len(replies) == count:
                        raise ValueError
                    replies.append(bytes(buffer[:newline]))
                    del buffer[:newline + 1]
                if len(buffer) > limit:
                    raise ValueError
            if buffer or selector.select(0) or time.monotonic() >= end:
                raise ValueError
        return replies

    def _receipt(self, receipt, text):
        from . import embedding_tokenizer

        digest = hashlib.sha256(
            json.dumps([text, None], ensure_ascii=True, separators=(",", ":")).encode()
        ).hexdigest()
        d = self._definition
        if (
            type(receipt) is not embedding_tokenizer.TokenIDReceipt
            or type(receipt.ids) is not tuple
            or type(receipt.count) is not int
            or receipt.count != len(receipt.ids)
            or not 2 <= receipt.count <= 1024
            or any(type(i) is not int or not 0 <= i < self._vocab for i in receipt.ids)
            or (
                receipt.artifact_sha256,
                receipt.backend_version,
                receipt.role,
                receipt.model_revision,
                receipt.preprocessing,
            )
            != (d.sha256, d.backend_version, d.role, d.model_revision, d.preprocessing)
            or receipt.input_sha256 != digest
            or type(receipt.nonce) is not str
            or re.fullmatch(r"[0-9a-f]{32}", receipt.nonce) is None
            or receipt.serialization != "utf8-json-v1;no-truncation;no-padding;special-tokens"
        ):
            raise ValueError

    def encode(self, texts):
        from . import embedding_tokenizer, gpu_embedding_worker

        record = self._acquire()
        try:
            try:
                texts, sizes = self._preflight(texts)
                self._check()
                self._budget(len(texts))
                if self._renew(sizes):
                    self._check()
                receipts = []
                index = 0
                grouped = False
                pipe_bound = 0
                if len(texts) > 1:
                    pipe_bound = os.fpathconf(record[5][4][0][1], "PC_PIPE_BUF")
                while index < len(texts):
                    end = index + 1
                    size = sizes[index]
                    while end < len(texts) and size + sizes[end] <= pipe_bound:
                        size += sizes[end]
                        end += 1
                    if receipts:
                        self._check()
                    if end == index + 1:
                        receipt = embedding_tokenizer.TokenIDSession.encode(record[3], texts[index])
                        self._receipt(receipt, texts[index])
                        group = (receipt,)
                    else:
                        grouped = True
                        group = GPUTextEmbeddingSession._exchange_group(
                            self, record, texts[index:end], sizes[index:end], pipe_bound
                        )
                    for receipt in group:
                        if receipt.nonce in record[8]:
                            raise ValueError
                        record[8].add(receipt.nonce)
                        receipts.append(receipt)
                    index = end
                self._check()
                if grouped:
                    GPUTextEmbeddingSession._quiet(record[5][4][1][1])
                result = gpu_embedding_worker.GPUEmbeddingWorker.forward_cls(
                    record[4][0], [list(r.ids) for r in receipts]
                )
                rows = _raw_rows(result, self._ready, len(texts))
                self._check()
                vectors = embedding_vectors.normalize_rows(rows)
                self._check()
                if grouped:
                    GPUTextEmbeddingSession._quiet(record[5][4][1][1])
                if len(vectors.rows) != len(texts):
                    raise ValueError
                plan = self._plan
                return EncodedBatch(
                    vectors,
                    tuple(receipts),
                    plan.space_id,
                    plan.definition_fingerprint,
                    plan.intended_execution_fingerprint,
                    plan.execution_record,
                    plan.execution_fingerprint,
                    plan.native_runtime_record,
                )
            except BaseException as error:
                self._fail(error)
        finally:
            record[2].release()
