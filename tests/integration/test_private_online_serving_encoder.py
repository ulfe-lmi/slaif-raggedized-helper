"""Bounded private serving resident encoder evidence.

The owned synthetic witness drives the private serving owner over the
exact resident CPU encoder: the genuine shared declaration and
manifest load body reads the real declared inputs in their exact
order under one original end, the actual isolated tokenizer and CPU
query worker start through the existing resident fixed entry, the
exact encoder is retained on the owner before any live child
acquisition, and the existing selected-snapshot observer borrows
that exact open encoder under its own trusted observation end with
zero query encodes, leaving it available for normal use before the
independent release closes the owned children and the verified
disposable staging.  The refusal nodes are bounded: the malformed or
spent startup end refuses before any file work, the invalid declared
inputs refuse through the genuine shared load body with zero
construction, the elapsed cutoff after an actual load leaves zero
construction and the elapsed cutoff after the actual resident entry
rolls the attached owner back through its fixed close, and the
ordinary or interrupted cleanup keeps the fixed refusal with the
known-live handle reachable or the first actual interruption
identity intact.  The FAKE framework is the only execution: the
resident session runs the controlled synthetic worker and loads no
model package or weights.  Baseline NOT_RUN.  DHA NONE.
"""

import dataclasses
import hashlib
import inspect
import json
import os
import sys
import time
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_cpu_embedding_backend import make_tree  # noqa: E402
from test_cpu_embedding_worker_composition import FAKE  # noqa: E402
from test_native_tokenizers import make_native  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_enriched_snapshot_file_builder_composition import (  # noqa: E402
    _ids,
    _third_original,
)
from test_enriched_snapshot_query_composition import (  # noqa: E402
    TEXT,
    _bound_builder,
)
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    final_id_of,
    publish,
    select,
)
from test_enriched_verified_partition_composition import (  # noqa: E402
    _owners,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    dual,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    cpu_embedding_worker,
)
from slaif_raggedized_helper import (  # noqa: E402
    embedding_artifacts,
)
from slaif_raggedized_helper import (  # noqa: E402
    embedding_tokenizer as tokenizer,
)
from slaif_raggedized_helper import (  # noqa: E402
    native_tokenizers,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_evaluate_encoder_declaration as encoder_declaration,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_evaluate_encoder_input as encoder_input,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_evaluate_input_file as input_file,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_encoder as mod,
)
from slaif_raggedized_helper import (  # noqa: E402
    query_embedding as q,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_selection as selection,
)

_REFUSAL = "private serving resident encoder unavailable"
_LOADER_MESSAGE = "private named evaluation encoder input loading refused"

_POLICY = {
    "max_rows": 8,
    "request_bytes": 2 * 1024 * 1024,
    "response_bytes": 8 * 1024 * 1024,
    "startup_seconds": 120,
    "forward_seconds": 30,
    "lifetime_seconds": 120,
    "cpu_seconds": 30,
    "address_bytes": 1024**3,
    "calls": 1024,
    "total_input_bytes": 32 * 1024**2,
    "total_output_bytes": 256 * 1024**2,
}

_RETAINED_TYPES = (
    bytes,
    encoder_input.EncoderInput,
    q.ResidentQueryEncoder,
)


def _retained_refs(error):
    # Independent retained-frame assertion: no retained frame of the
    # serving encoder layer module may still hold an owned transient
    # value or a provisional owner after a refusal.  Type observation
    # only; no value is compared or recorded.
    found = []
    tb = error.__traceback__
    while tb is not None:
        frame = tb.tb_frame
        if frame.f_code.co_filename.endswith(
            "/src/slaif_raggedized_helper/private_online_serving_encoder.py"
        ):
            for name, value in frame.f_locals.items():
                if type(value) in _RETAINED_TYPES:
                    found.append((frame.f_code.co_name, name))
        tb = tb.tb_next
    return found


_SERVING_LAYER_FILE = \
    "/src/slaif_raggedized_helper/private_online_serving_encoder.py"
_LOADER_LAYER_FILE = \
    "/src/slaif_raggedized_helper/private_evaluate_encoder_input.py"


def _retained_identity_refs(error, value, module_file=_SERVING_LAYER_FILE):
    # Independent identity-retention assertion: no retained frame of
    # the named layer module may still hold the replaced object after
    # a refusal.  Identity observation only; no value is compared or
    # recorded beyond identity.
    found = []
    tb = error.__traceback__
    while tb is not None:
        frame = tb.tb_frame
        if frame.f_code.co_filename.endswith(module_file):
            for name, item in frame.f_locals.items():
                if item is value:
                    found.append((frame.f_code.co_name, name))
        tb = tb.tb_next
    return found


def _retained_exact_type_refs(error, exact_type):
    # Independent exact-type retention assertion: no retained frame
    # of the serving encoder layer module may still hold an owned
    # transient of the exact type after a refusal.  Type observation
    # only; no value is compared or recorded.
    found = []
    tb = error.__traceback__
    while tb is not None:
        frame = tb.tb_frame
        if frame.f_code.co_filename.endswith(
            "/src/slaif_raggedized_helper/private_online_serving_encoder.py"
        ):
            for name, item in frame.f_locals.items():
                if type(item) is exact_type:
                    found.append((frame.f_code.co_name, name))
        tb = tb.tb_next
    return found


def _policy_instance():
    return cpu_embedding_worker.Policy(**_POLICY)


def _serving_world(tmp_path, monkeypatch, *, tokenizer_path=None,
                   native_runtime=None):
    """One owned real isolated tokenizer and CPU worker setup under a
    private 0700 root with the approved declaration and manifest
    files; the FAKE framework is the only execution, and no model
    package or weight is loaded."""
    if tokenizer_path is None:
        native_tmp = tmp_path / "native-tmp"
        native_tmp.mkdir()
        paths, native_runtime, _ = make_native(native_tmp)
        tokenizer_path = paths[0]
    cpu_root = tmp_path / "serving-cpu-artifacts"
    manifest, _, _, definition, token = make_tree(cpu_root)
    data = tokenizer_path.read_bytes()
    (cpu_root / "tokenizer.json").write_bytes(data)
    entry = next(item for item in manifest["files"] if item["role"] == "tokenizer")
    entry.update(size=len(data), sha256=hashlib.sha256(data).hexdigest())
    raw = json.dumps(manifest).encode()
    inv = embedding_artifacts.verify_artifacts(raw, cpu_root)
    token = replace(token, sha256=entry["sha256"])

    script = tmp_path / "synthetic-framework.py"
    script.write_text(FAKE)
    original = cpu_embedding_worker._argv

    def isolated_fixture(*args):
        argv = original(*args)
        argv[argv.index("/worker.py") - 1] = str(script)
        return argv

    monkeypatch.setattr(cpu_embedding_worker, "_argv", isolated_fixture)

    cpu_runtime = native_tokenizers.Runtime(
        Path(os.environ["SLAIF_CPU_V2_TEST_ROOT"]),
        Path(os.environ["SLAIF_CPU_V2_TEST_PACKAGES"]),
        "python3.12",
    )
    worker_policy = _policy_instance()
    root = tmp_path / "serving-decl"
    root.mkdir(mode=0o700)
    manifest_path = root / "embedding-manifest.json"
    manifest_path.write_bytes(raw)
    manifest_path.chmod(0o600)
    weights_sha = next(
        item["sha256"] for item in manifest["files"] if item["role"] == "weights"
    )
    obj = {
        "schema": 1,
        "manifest": str(manifest_path),
        "artifact_root": str(cpu_root),
        "checkpoint_revision": "a" * 40,
        "checkpoint_sha256": weights_sha,
        "tokenizer_sha256": entry["sha256"],
        "inventory_id": inv.inventory_id,
        "tokenizer_runtime": {
            "root": str(native_runtime.root),
            "packages": str(native_runtime.packages),
        },
        "cpu_runtime": {
            "root": str(cpu_runtime.root),
            "packages": str(cpu_runtime.packages),
        },
        "worker_policy": dataclasses.asdict(worker_policy),
    }
    enc_path = root / "encoder-declaration.json"
    enc_path.write_bytes(
        json.dumps(obj, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    )
    enc_path.chmod(0o400)
    return dict(
        cpu_root=cpu_root,
        root=root,
        enc_path=enc_path,
        manifest_path=manifest_path,
        raw=raw,
        inv=inv,
        definition=definition,
        token=token,
        worker_policy=worker_policy,
    )


# ------------------------------------------------------------- origins/API


def test_module_origin_is_assigned_worktree():
    src = Path(__file__).resolve().parents[2] / "src"
    path = Path(mod.__file__).resolve()
    assert path.is_relative_to(src), "module origin outside assigned worktree"


def test_public_surface_pins_the_bounded_owner_api():
    # The bounded owner contract: the fixed closed vocabulary, the
    # exact constructor reference and end parameters, and the exact
    # single-argument acquire and release entries.
    assert mod.__all__ == ["ServingResidentEncoder", "ServingResidentEncoderError"]
    init = inspect.signature(mod.ServingResidentEncoder.__init__)
    assert list(init.parameters) == ["self", "encoder_declaration", "end"]
    for name in ("encoder_declaration", "end"):
        assert (init.parameters[name].kind
                is inspect.Parameter.POSITIONAL_OR_KEYWORD)
    assert (list(inspect.signature(mod.ServingResidentEncoder.acquire).parameters)
            == ["self"])
    assert (list(inspect.signature(mod.ServingResidentEncoder.release).parameters)
            == ["self"])


def test_module_performs_no_foreign_machinery():
    # The owner is bounded: no transport, model, header, source or
    # listener machinery enters the module.
    source = inspect.getsource(mod)
    for token in ("threading", "subprocess", "urllib", "http.client",
                  "requests", "signal", "socket.socket(", "listen(",
                  "bind(", "accept(", "Popen(", "fork("):
        assert token not in source, \
            "serving encoder owner gained " + token + " machinery"


# ------------------------------------------------------------- positive


def test_serving_owner_acquires_the_real_resident_encoder_and_startup_borrows_it(
        dual, tmp_path, monkeypatch):  # noqa: F811
    # The owned synthetic witness: the genuine shared load body reads
    # the real declared inputs in their exact order under one
    # original end, the actual isolated tokenizer and CPU query
    # worker start through the existing resident fixed entry, the
    # exact encoder is retained on the owner before any live child
    # acquisition, and the existing selected-snapshot observer
    # borrows that exact open encoder with zero query encodes,
    # leaving it available for normal use before the independent
    # release closes the owned children and the verified disposable
    # staging.
    d = dual
    w = _serving_world(
        tmp_path,
        monkeypatch,
        tokenizer_path=d["defs"][1].artifact,
        native_runtime=d["runtime"],
    )

    loads, reads, inits, enters = [], [], [], []
    real_load = encoder_input.load_approved
    real_read = input_file.read
    real_init = q.ResidentQueryEncoder._init_fixed_end
    real_enter = q.ResidentQueryEncoder.__enter__

    def load_witness(reference, end):
        loads.append((reference, end))
        return real_load(reference, end)

    def read_witness(kind, path, end):
        reads.append((kind, path, end))
        return real_read(kind, path, end)

    def init_witness(*args, **kwargs):
        inits.append(args)
        return real_init(*args, **kwargs)

    def enter_witness(self):
        enters.append(self)
        return real_enter(self)

    monkeypatch.setattr(encoder_input, "load_approved", load_witness)
    monkeypatch.setattr(input_file, "read", read_witness)
    monkeypatch.setattr(q.ResidentQueryEncoder, "_init_fixed_end",
                        staticmethod(init_witness))
    monkeypatch.setattr(q.ResidentQueryEncoder, "__enter__", enter_witness)

    end = time.monotonic() + 30.0
    owner = mod.ServingResidentEncoder(str(w["enc_path"]), end)
    assert owner.encoder is None
    assert owner.acquire() is owner

    # The shared bounded body ran exactly once for the approved
    # reference, the genuine reads happened in the exact order over
    # the exact paths under the identical original end, and the
    # actual fixed entry ran exactly once.
    assert [item[0] for item in loads] == [str(w["enc_path"])]
    assert loads[0][1] is end
    assert [item[0] for item in reads] == \
        ["encoder_declaration", "embedding_manifest"]
    assert [item[1] for item in reads] == \
        [str(w["enc_path"]), str(w["manifest_path"])]
    for item in reads:
        assert item[2] is end
    assert len(inits) == 1
    assert inits[0][0] is end
    assert len(enters) == 1

    # The owner retains the exact constructed resident owner, which
    # is open under the same original end with the actual tokenizer
    # and CPU worker children and the verified disposable staging
    # held on its session.
    encoder = owner.encoder
    assert type(encoder) is q.ResidentQueryEncoder
    assert encoder._state == "open"
    assert encoder._fixed_end is end
    session = encoder._session
    assert session._state == "open"
    assert type(session._tokenizer) is tokenizer.TokenIDSession
    assert type(session._worker) is cpu_embedding_worker.CPUEmbeddingWorker
    assert session._worker._child is not None
    assert session._stage is not None

    # One real encode reads the actual admitted identity of the
    # opened session.
    query = encoder.encode_query(TEXT)
    identity = dict(
        space=query.space_id,
        definition=query.definition_fingerprint,
        policy=query.query_policy_id,
        execution=query.execution_fingerprint[7:],
        query=query,
        inv=w["inv"],
    )

    # The already-reviewed startup snapshot observer borrows the
    # exact open nominal encoder under its own trusted observation
    # end: the actual final enriched publication bound to this
    # actual admitted session is selected at generation 1.
    rev_e, bundle_e_id = _third_original(d, tmp_path)
    enriched_root = tmp_path / "enriched-root"
    enriched_root.mkdir(mode=0o700)
    staged = _bound_builder(d, _ids(d, bundle_e_id), identity)
    final_id = final_id_of(staged.core_bytes)
    published = publish(d, enriched_root, staged.core_bytes, staged.files)
    assert published.created and published.snapshot_id == final_id
    first = select(d, enriched_root, final_id)
    assert first.pointer.generation == 1

    encoded = []
    real_guarded = q.ResidentQueryEncoder._encode_guarded

    def counted_guarded(self, *args, **kwargs):
        encoded.append(1)
        return real_guarded(self, *args, **kwargs)

    monkeypatch.setattr(q.ResidentQueryEncoder, "_encode_guarded",
                        counted_guarded)

    end2 = time.monotonic() + 30.0
    identity2 = selection.observe_selected_enriched_startup(
        end2,
        final_id,
        1,
        d["store"],
        d["derived"],
        str(enriched_root),
        owner.encoder,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )
    assert type(identity2) is selection.StartupSelectionIdentity
    assert (identity2.snapshot_id, identity2.generation) == (final_id, 1)
    # The startup verification reaches zero query encodes, and the
    # borrowed encoder is not closed by the observation.
    assert encoded == []
    assert encoder._state == "open"
    # The borrowed encoder stays available for normal use.
    probe = encoder.encode_query(TEXT)
    assert encoded == [1]
    assert probe.payload_sha256 == query.payload_sha256
    assert (
        probe.space_id,
        probe.definition_fingerprint,
        probe.query_policy_id,
        probe.execution_fingerprint,
    ) == (
        identity["space"],
        identity["definition"],
        identity["policy"],
        "sha256:" + identity["execution"],
    )
    # The independent encoder release closes the owned children and
    # the verified disposable staging; a clean repeat is quiet.
    owner.release()
    assert encoder._state == "closed"
    assert session._state == "closed"
    assert session._tokenizer is None
    assert session._worker is None
    assert session._stage is None
    owner.release()


# ------------------------------------------------------------- refusals


def test_serving_owner_refuses_malformed_ends_and_invalid_declared_inputs(
        tmp_path, monkeypatch):
    # The malformed or spent startup end refuses before any file
    # work, and the invalid declared inputs refuse through the
    # genuine shared load body with zero construction: every ordinary
    # refusal is the one fixed content-free refusal with no retained
    # layer-owned transient value or provisional owner.
    inits = []
    reads = []
    real_init = q.ResidentQueryEncoder._init_fixed_end
    real_read = input_file.read

    def init_witness(*args, **kwargs):
        inits.append(1)
        return real_init(*args, **kwargs)

    def read_witness(kind, path, end):
        reads.append(kind)
        return real_read(kind, path, end)

    monkeypatch.setattr(q.ResidentQueryEncoder, "_init_fixed_end",
                        staticmethod(init_witness))
    monkeypatch.setattr(input_file, "read", read_witness)

    def fixed_refusal(call):
        with pytest.raises(mod.ServingResidentEncoderError) as caught:
            call()
        assert str(caught.value) == _REFUSAL
        assert caught.value.__cause__ is None
        assert caught.value.__context__ is None
        return caught.value

    reference = str(tmp_path / "never-written-declaration.json")

    # --- the malformed or spent end refuses before any file work
    for end in (30, 30.0, "60", float("nan"), float("inf"), float("-inf"),
                time.monotonic(), time.monotonic() - 5.0,
                time.monotonic() + 30.5, time.monotonic() + 121.0):
        reads.clear()
        inits.clear()
        owner = mod.ServingResidentEncoder(reference, end)
        error = fixed_refusal(owner.acquire)
        assert owner.encoder is None
        assert reads == []
        assert inits == []
        assert _retained_refs(error) == []
        # A repeated acquisition is refused before any state change.
        before = len(reads)
        with pytest.raises(mod.ServingResidentEncoderError):
            owner.acquire()
        assert len(reads) == before

    # --- the missing declaration leaf refuses through the genuine
    # bounded reader with zero construction
    missing = tmp_path / "missing-declaration.json"
    reads.clear()
    inits.clear()
    owner = mod.ServingResidentEncoder(str(missing), time.monotonic() + 10.0)
    error = fixed_refusal(owner.acquire)
    assert owner.encoder is None
    assert reads == ["encoder_declaration"]
    assert inits == []
    assert _retained_refs(error) == []

    # --- the malformed declaration bytes refuse at the genuine pure
    # parser with zero manifest work and zero construction
    root = tmp_path / "decl"
    root.mkdir(mode=0o700)
    bad = root / "bad-declaration.json"
    bad.write_bytes(b"{malformed")
    bad.chmod(0o400)
    reads.clear()
    inits.clear()
    owner = mod.ServingResidentEncoder(str(bad), time.monotonic() + 10.0)
    error = fixed_refusal(owner.acquire)
    assert owner.encoder is None
    assert reads == ["encoder_declaration"]
    assert inits == []
    assert _retained_refs(error) == []

    # --- the admitted declaration with the missing manifest leaf
    # refuses at the genuine bounded manifest read with zero
    # construction
    obj = {
        "schema": 1,
        "manifest": str(root / "missing-manifest.json"),
        "artifact_root": "/srv/raggedized/artifacts",
        "checkpoint_revision": "a" * 40,
        "checkpoint_sha256": "b" * 64,
        "tokenizer_sha256": "c" * 64,
        "inventory_id": "d" * 64,
        "tokenizer_runtime": {
            "root": "/srv/raggedized/native",
            "packages": "/srv/raggedized/packages",
        },
        "cpu_runtime": {
            "root": "/srv/raggedized/native",
            "packages": "/srv/raggedized/packages",
        },
        "worker_policy": None,
    }
    leaf = root / "declaration-missing-manifest.json"
    leaf.write_bytes(
        json.dumps(obj, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    )
    leaf.chmod(0o400)
    reads.clear()
    inits.clear()
    owner = mod.ServingResidentEncoder(str(leaf), time.monotonic() + 10.0)
    error = fixed_refusal(owner.acquire)
    assert owner.encoder is None
    assert reads == ["encoder_declaration", "embedding_manifest"]
    assert inits == []
    assert _retained_refs(error) == []
    # A release before any successful acquisition is quiet.
    owner.release()


def test_serving_owner_refuses_late_cutoff_after_load_and_after_entry(
        tmp_path, monkeypatch):
    # The elapsed cutoff after the actual load leaves zero
    # construction, and the elapsed cutoff after the actual resident
    # entry rolls the attached owner back through its fixed close:
    # the fixed content-free refusal returns in both cases, the
    # original end is preserved, and no late usable release is
    # returned.
    w = _serving_world(tmp_path, monkeypatch)

    advance = [0.0]

    class _ArmedClock:
        def monotonic(self):
            return time.monotonic() + advance[0]

    monkeypatch.setattr(mod, "time", _ArmedClock())

    inits, enters = [], []
    real_load = encoder_input.load_approved
    real_init = q.ResidentQueryEncoder._init_fixed_end
    real_enter = q.ResidentQueryEncoder.__enter__

    def init_witness(*args, **kwargs):
        inits.append(1)
        return real_init(*args, **kwargs)

    def enter_witness(self):
        enters.append(1)
        return real_enter(self)

    monkeypatch.setattr(q.ResidentQueryEncoder, "_init_fixed_end",
                        staticmethod(init_witness))
    monkeypatch.setattr(q.ResidentQueryEncoder, "__enter__", enter_witness)

    # --- the actual load completes, then the same original end is
    # crossed: zero construction, fixed refusal, nothing held
    def late_load_witness(reference, end):
        result = real_load(reference, end)
        advance[0] = 31.0
        return result

    monkeypatch.setattr(encoder_input, "load_approved", late_load_witness)
    owner = mod.ServingResidentEncoder(str(w["enc_path"]),
                                       time.monotonic() + 30.0)
    with pytest.raises(mod.ServingResidentEncoderError) as caught:
        owner.acquire()
    assert str(caught.value) == _REFUSAL
    assert owner.encoder is None
    assert inits == []
    assert enters == []
    assert _retained_refs(caught.value) == []
    # The rolled-back nothing stays quiet on release.
    owner.release()

    # --- the actual fixed entry completes, then the same original
    # end is crossed: the attached owner is rolled back through its
    # fixed close, the fixed refusal returns, and the known-live
    # handle stays reachable
    advance[0] = 0.0
    monkeypatch.setattr(encoder_input, "load_approved", real_load)

    def late_enter_witness(self):
        enters.append(1)
        result = real_enter(self)
        advance[0] = 31.0
        return result

    monkeypatch.setattr(q.ResidentQueryEncoder, "__enter__", late_enter_witness)
    owner = mod.ServingResidentEncoder(str(w["enc_path"]),
                                       time.monotonic() + 30.0)
    with pytest.raises(mod.ServingResidentEncoderError) as caught:
        owner.acquire()
    assert str(caught.value) == _REFUSAL
    assert inits == [1]
    assert enters == [1]
    encoder = owner.encoder
    assert encoder is not None
    assert encoder._state == "closed"
    session = encoder._session
    assert session._state == "closed"
    assert session._tokenizer is None
    assert session._worker is None
    assert session._stage is None
    assert _retained_refs(caught.value) == []
    # The claimed owner admits no second acquisition, and the
    # rolled-back handle closes quietly.
    with pytest.raises(mod.ServingResidentEncoderError):
        owner.acquire()
    owner.release()


def test_serving_owner_preserves_cleanup_fault_identity_and_known_live_handle(
        tmp_path, monkeypatch):
    # The ordinary cleanup fault returns the fixed refusal with the
    # known-live handle reachable for the supported retry, and the
    # interrupted cleanup keeps the first actual interruption
    # identity intact with the handle still live across the fault.
    w = _serving_world(tmp_path, monkeypatch)

    # --- the ordinary cleanup fault: the fixed close is busy, the
    # fixed refusal is returned, the known-live handle stays
    # reachable, and the supported retry completes cleanly
    owner = mod.ServingResidentEncoder(str(w["enc_path"]),
                                       time.monotonic() + 30.0)
    assert owner.acquire() is owner
    encoder = owner.encoder
    assert encoder._state == "open"
    session = encoder._session
    assert encoder._lock.acquire(blocking=False)
    try:
        with pytest.raises(mod.ServingResidentEncoderError) as caught:
            owner.release()
        assert str(caught.value) == _REFUSAL
        # The known-live handle is reachable for the supported
        # cleanup retry.
        assert owner.encoder is encoder
        assert encoder._state == "open"
        assert session._tokenizer is not None
        assert session._worker is not None
        assert _retained_refs(caught.value) == []
    finally:
        encoder._lock.release()
    owner.release()
    assert encoder._state == "closed"
    assert session._state == "closed"
    assert session._tokenizer is None
    assert session._worker is None
    assert session._stage is None
    owner.release()

    # --- the interrupted cleanup: the first actual interruption
    # keeps its identity, the handle stays live across the fault,
    # and the supported retry completes cleanly
    owner = mod.ServingResidentEncoder(str(w["enc_path"]),
                                       time.monotonic() + 30.0)
    assert owner.acquire() is owner
    encoder = owner.encoder
    assert encoder._state == "open"

    class _Interrupt(BaseException):
        pass

    sentinel = _Interrupt()

    def interrupt_close():
        raise sentinel

    encoder.close = interrupt_close
    try:
        with pytest.raises(_Interrupt) as caught:
            owner.release()
        assert caught.value is sentinel
    finally:
        del encoder.close
    # The handle stayed live across the interrupted cleanup.
    assert encoder._state == "open"
    assert encoder._session._tokenizer is not None
    assert encoder._session._worker is not None
    assert _retained_refs(sentinel) == []
    owner.release()
    assert encoder._state == "closed"
    assert encoder._session._tokenizer is None
    assert encoder._session._worker is None
    owner.release()


def test_serving_owner_bounded_fix_regressions_retain_no_owned_state(
        tmp_path, monkeypatch):
    # Bounded fix-cycle regressions: the exact nominal named
    # admission keeps the established content-free loader refusal
    # with zero reads when the encoder member is absent, the fixed
    # serving refusal releases the replaced ordinary fault from
    # every retained serving frame, and the bounded fixed
    # initializer interruption keeps its identity with the exact end
    # observed once while releasing the parsed declaration from
    # every retained serving frame.
    # --- (a) the exact nominal declaration with the absent encoder
    # member: the fixed loader refusal with zero reads
    real_read = input_file.read
    partial = object.__new__(encoder_input.declaration.NamedDeclaration)
    reads = []

    def unused_read(*args):
        reads.append(True)
        raise AssertionError("unexpected synthetic read")

    monkeypatch.setattr(input_file, "read", unused_read)
    with pytest.raises(encoder_input.EncoderInputLoadingError) as caught:
        encoder_input.load(partial, time.monotonic() + 10.0)
    assert str(caught.value) == _LOADER_MESSAGE
    assert caught.value.__cause__ is None
    assert caught.value.__context__ is None
    assert reads == []
    monkeypatch.setattr(input_file, "read", real_read)

    # --- (b) the synthetic ordinary load fault: the fixed refusal
    # keeps an empty causal context and no retained serving frame
    # holds the replaced fault
    synthetic = OSError("synthetic ordinary declaration phase observation")
    real_load = encoder_input.load_approved

    def lower(*args):
        raise synthetic

    monkeypatch.setattr(encoder_input, "load_approved", lower)
    owner = mod.ServingResidentEncoder(
        str(tmp_path / "synthetic-declaration"), time.monotonic() + 10.0)
    with pytest.raises(mod.ServingResidentEncoderError) as caught:
        owner.acquire()
    assert str(caught.value) == _REFUSAL
    assert caught.value.__cause__ is None
    assert caught.value.__context__ is None
    assert owner.encoder is None
    assert _retained_identity_refs(caught.value, synthetic) == []
    monkeypatch.setattr(encoder_input, "load_approved", real_load)

    # --- (c) the bounded fixed initializer interruption: the same
    # interruption keeps its identity with the exact end observed
    # once, and no retained serving frame holds the parsed
    # declaration or the provisional input
    w = _serving_world(tmp_path, monkeypatch)
    end = time.monotonic() + 20.0
    owner = mod.ServingResidentEncoder(str(w["enc_path"]), end)
    primary = KeyboardInterrupt(
        "synthetic fixed resident initialization observation")
    observed = []

    def interrupted(*args, **kwargs):
        observed.append(args[0])
        raise primary

    monkeypatch.setattr(q.ResidentQueryEncoder, "_init_fixed_end",
                        staticmethod(interrupted))
    with pytest.raises(KeyboardInterrupt) as caught:
        owner.acquire()
    assert caught.value is primary
    assert observed == [end]
    assert owner.encoder is None
    assert _retained_exact_type_refs(
        caught.value, encoder_declaration.EncoderDeclaration) == []
    assert _retained_refs(caught.value) == []

    # --- (d) the synthetic ordinary initial clock fault at the
    # approved loader: the fixed loader refusal with zero file work
    # and no retained fault in a retained loader frame
    from types import SimpleNamespace

    clock_fault = OSError("synthetic ordinary initial clock observation")

    def interrupted_clock():
        raise clock_fault

    def unexpected_file_work(*args):
        pytest.fail("a clock fault reached the bounded declaration reader")

    monkeypatch.setattr(encoder_input, "time", SimpleNamespace(
        monotonic=interrupted_clock))
    monkeypatch.setattr(input_file, "read", unexpected_file_work)
    approved_end = time.monotonic() + 10.0
    with pytest.raises(encoder_input.EncoderInputLoadingError) as caught:
        encoder_input.load_approved(
            str(tmp_path / "synthetic-declaration"), approved_end)
    assert str(caught.value) == _LOADER_MESSAGE
    assert caught.value.__cause__ is None
    assert caught.value.__context__ is None
    assert _retained_identity_refs(
        caught.value, clock_fault, _LOADER_LAYER_FILE) == []
