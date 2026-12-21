"""Bounded named evaluation resident preparation evidence.

Fully default-collected and offline; no model, network, native or
hosted work.  The valid node drives the genuine named input load and
the genuine encoder declaration and manifest load through owned
synthetic files under a private 0700 root, with delegating witnesses
that invoke the real private functions unchanged, so the real loader,
the real parser and the real fixed resident preflight are never their
own oracle: it proves the single actual encoder input load for the
named declaration under the identical original end, the one actual
parser call over the exact admitted bytes, one real resident
source-file hash read, the exact parsed nominal owner values and raw
manifest bytes passed by identity to the exact qualified fixed
initialization, the actual session holding those exact values with
zero stage or child work during preparation, the original end held on
the actual new unstarted owner, and the deterministic release of the
unstarted owner.  The refusal node is a bounded fixed list: the real
missing or malformed declaration and manifest sources, and the
invalid or late end before any file work: every ordinary refusal is
the one fixed content-free refusal with zero construction, zero stage
or child work, and no retained layer-owned transient value or
provisional owner.  The late lower result is refused at the actual
load boundary before construction, and the late construction return
is refused after the actual fixed initialization returns with the
actual unstarted owner's close path and known release.  The first
interruption at the
genuine load or construction seam keeps its identity with no retained
layer frame holding an owned transient value or provisional owner.  The
bounded forbidden execution seams normalize any named command, staging
or child touch to an escaping sentinel, so a successful preparation
proves the boundary.
"""

import subprocess
from dataclasses import FrozenInstanceError

import pytest

import test_private_evaluate_declaration as decl_fixture
import test_private_evaluate_encoder_declaration as parser_fixture
import test_private_evaluate_plan as plan_fixture
import test_private_evaluation_preflight as preflight_fixture
from slaif_raggedized_helper import cpu_embedding_worker as cpu
from slaif_raggedized_helper import embedding_staging
from slaif_raggedized_helper import isolated_cpu_embedding
from slaif_raggedized_helper import private_evaluate_encoder_declaration as parser
from slaif_raggedized_helper import private_evaluate_encoder_input as encoder_input
from slaif_raggedized_helper import private_evaluate_input_file as input_file
from slaif_raggedized_helper import private_evaluate_plan as plan
from slaif_raggedized_helper import private_evaluate_resident as mod
from slaif_raggedized_helper import query_embedding as resident
from test_isolated_cpu_embedding import FIXED_CLOCK_START, FixedClock

_MESSAGE = "private named evaluation resident preparation refused"
_PLAN_ID = "evaluation-plan"
_SNAPSHOT_ID = "sha256:" + "3" * 64
_MANIFEST = b"embedding-manifest-payload-" * 96
_DATASET = (b"synthetic-dataset-payload-" * 40331)[:1048576]

_RETAINED_TYPES = (
    bytes,
    encoder_input.EncoderInput,
    resident.ResidentQueryEncoder,
)


def _retained_refs(error):
    # Independent retained-frame assertion: no retained preparation
    # frame of the module may still hold an owned transient value or a
    # provisional owner after a failure.  Type observation only.
    found = []
    tb = error.__traceback__
    while tb is not None:
        frame = tb.tb_frame
        if frame.f_code.co_filename.endswith(
            "/src/slaif_raggedized_helper/private_evaluate_resident.py"
        ):
            for name, value in frame.f_locals.items():
                if type(value) in _RETAINED_TYPES:
                    found.append((frame.f_code.co_name, name))
        tb = tb.tb_next
    return found


def _tree(tmp_path, encoder_target=None, manifest_target=None, encoder_bytes=None):
    # One owned 0700 root with the genuine named declaration, Plan,
    # dataset, encoder declaration and manifest files; the optional
    # targets let the refusal arms point at absent, malformed or
    # directory leaves without touching the genuine reader.
    root = tmp_path / "root"
    root.mkdir()
    root.chmod(0o700)
    manifest_path = root / "manifest.bin"
    enc_path = root / "encoder-declaration.json"
    plan_path = root / "plan.json"
    dataset_path = root / "dataset.bin"
    manifest_ref = manifest_target if manifest_target is not None else str(manifest_path)
    if manifest_target is None:
        manifest_path.write_bytes(_MANIFEST)
        manifest_path.chmod(0o600)
    if encoder_bytes is None:
        encoder_bytes = parser_fixture._raw(
            parser_fixture._obj(manifest=manifest_ref)
        )
    enc_path.write_bytes(encoder_bytes)
    enc_path.chmod(0o400)
    plan_path.write_bytes(plan_fixture._plan_raw())
    plan_path.chmod(0o400)
    dataset_path.write_bytes(_DATASET)
    dataset_path.chmod(0o400)
    enc_ref = encoder_target if encoder_target is not None else str(enc_path)
    paths = decl_fixture._paths(
        plan=str(plan_path), dataset=str(dataset_path), encoder=enc_ref
    )
    declaration_path = root / "declaration.json"
    declaration_path.write_bytes(
        decl_fixture._raw(decl_fixture._obj(paths=paths))
    )
    declaration_path.chmod(0o400)
    return root, declaration_path, enc_path, manifest_path


def _forbidden_seams(monkeypatch):
    # Any staging or child touch escapes as its own sentinel instead
    # of being absorbed by a fake.
    sentinel = type("PreparationTouch", (Exception,), {})()

    def touch(*args, **kwargs):
        raise sentinel

    monkeypatch.setattr(embedding_staging, "stage", touch)
    monkeypatch.setattr(embedding_staging, "_stage_fixed_end", touch)
    monkeypatch.setattr(subprocess, "Popen", touch)
    return sentinel


def _witness_load(monkeypatch):
    calls = []
    real = encoder_input.load

    def witness(named_declaration, end):
        calls.append([named_declaration, end, None])
        result = real(named_declaration, end)
        calls[-1][2] = result
        return result

    monkeypatch.setattr(encoder_input, "load", witness)
    return calls


def _witness_construction(monkeypatch):
    calls = []
    real = resident.ResidentQueryEncoder._init_fixed_end

    def witness(op_end, *args, **kwargs):
        calls.append([op_end, args, kwargs, None])
        result = real(op_end, *args, **kwargs)
        calls[-1][3] = result
        return result

    monkeypatch.setattr(
        resident.ResidentQueryEncoder, "_init_fixed_end", staticmethod(witness)
    )
    return calls


def _witness_reads(monkeypatch):
    reads = []
    real = input_file.read

    def witness(kind, path, end):
        reads.append((kind, path))
        return real(kind, path, end)

    monkeypatch.setattr(input_file, "read", witness)
    return reads


def _witness_parse(monkeypatch):
    parses = []
    real = parser.admit

    def witness(raw):
        parses.append(raw)
        return real(raw)

    monkeypatch.setattr(parser, "admit", witness)
    return parses


def _source_reads(monkeypatch):
    reads = []
    real = resident.native_tokenizers._read_artifact
    source_path = resident.__file__

    def counted(path, limit):
        if path == source_path or str(path) == source_path:
            reads.append(path)
        return real(path, limit)

    monkeypatch.setattr(resident.native_tokenizers, "_read_artifact", counted)
    return reads


def test_valid_preparation_returns_genuine_unstarted_resident_owner(tmp_path, monkeypatch):
    # The bounded forbidden execution seams normalize any named
    # command, staging or child touch to an escaping sentinel, so a
    # successful preparation proves the named resident preparation
    # boundary.
    preflight_fixture.no_execution_boundaries(monkeypatch)
    _forbidden_seams(monkeypatch)

    root, declaration_path, enc_path, manifest_path = _tree(tmp_path)
    manifest = manifest_path.read_bytes()
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(mod.time, "monotonic", clock)
    end = FIXED_CLOCK_START + 2.0

    named_input = plan.load(str(declaration_path), _PLAN_ID, _SNAPSHOT_ID, end)
    assert type(named_input) is plan.NamedInput
    concordance = named_input.concordance

    loads = _witness_load(monkeypatch)
    constructions = _witness_construction(monkeypatch)
    parses = _witness_parse(monkeypatch)
    reads = _source_reads(monkeypatch)

    owner = mod.prepare(named_input, concordance, end)

    # The genuine encoder input load ran exactly once for the named
    # declaration under the identical original end, the genuine pure
    # parser ran exactly once over the exact admitted bytes, and one
    # real resident source-file hash read happened during
    # construction.
    assert len(loads) == 1
    assert loads[0][0] is concordance.declaration
    assert loads[0][1] is end
    assert len(parses) == 1
    assert parses[0] == enc_path.read_bytes()
    assert len(reads) == 1

    # The exact parsed nominal owner values and the held raw manifest
    # bytes reached the exact qualified fixed initialization.
    assert len(constructions) == 1
    op_end, args, kwargs, owner_result = constructions[0]
    assert op_end is end
    record = loads[0][2]
    assert type(record) is encoder_input.EncoderInput
    assert args[0] is record.manifest
    assert args[1] == record.declaration.artifact_root
    assert args[2] is record.declaration.definition
    assert args[3] is record.declaration.tokenizer_definition
    assert args[4] == record.declaration.inventory_id
    assert args[5] is record.declaration.tokenizer_runtime
    assert args[6] is record.declaration.cpu_runtime
    assert kwargs == {"worker_policy": record.declaration.worker_policy}
    assert owner_result is owner
    with pytest.raises(FrozenInstanceError):
        record.manifest = b"other"

    # The result is the actual new unstarted resident owner holding
    # the original end, and its actual session holds the exact parsed
    # nominal values and the exact raw manifest bytes with zero stage
    # or child work during preparation.
    assert type(owner) is resident.ResidentQueryEncoder
    assert owner._state == "new"
    assert owner._fixed_end is end
    session = owner.cleanup_owner
    assert type(session) is isolated_cpu_embedding.IsolatedCPUEmbeddingSession
    assert session._state == "new"
    assert session._args[0] is record.manifest
    assert session._args[0] == manifest
    assert session._args[1] == record.declaration.artifact_root
    assert session._args[2] is record.declaration.definition
    assert session._args[3] is record.declaration.tokenizer_definition
    assert session._args[4] == record.declaration.inventory_id
    assert session._native_runtime is record.declaration.tokenizer_runtime
    assert session._cpu_runtime is record.declaration.cpu_runtime
    assert type(record.declaration.worker_policy) is cpu.Policy
    assert record.declaration.worker_policy == cpu.Policy()
    assert session._policy == record.declaration.worker_policy
    assert session._stage is None and session._tokenizer is None and session._worker is None

    # The actual unstarted owner supports deterministic release.
    owner.close()
    assert owner._state == "closed"
    assert session._state == "closed"
    owner.close()
    assert owner._state == "closed"
    with pytest.raises(resident.QueryRefused):
        owner._enter_fixed_end()
    with pytest.raises(resident.QueryRefused):
        owner.encode_query("late")


@pytest.mark.parametrize(
    "arm",
    [
        "missing-declaration",
        "malformed-declaration",
        "missing-manifest",
        "malformed-manifest",
        "past-end",
        "far-end",
    ],
)
def test_preparation_refusal_proves_zero_construction_and_work(tmp_path, monkeypatch, arm):
    preflight_fixture.no_execution_boundaries(monkeypatch)
    _forbidden_seams(monkeypatch)

    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(mod.time, "monotonic", clock)
    end = FIXED_CLOCK_START + 2.0
    if arm == "past-end":
        end = clock() - 0.001
    elif arm == "far-end":
        end = clock() + 30.5

    tree_kwargs = {}
    if arm == "missing-declaration":
        tree_kwargs["encoder_target"] = str(tmp_path / "root" / "absent-encoder.json")
    elif arm == "malformed-declaration":
        tree_kwargs["encoder_bytes"] = b"not a declaration"
    elif arm == "missing-manifest":
        tree_kwargs["manifest_target"] = str(tmp_path / "root" / "absent-manifest.bin")
    elif arm == "malformed-manifest":
        tree_kwargs["manifest_target"] = str(tmp_path / "root" / "manifest-dir")
    root, declaration_path, _, _ = _tree(tmp_path, **tree_kwargs)
    if arm == "malformed-manifest":
        # The manifest leaf exists as a directory: the genuine reader
        # refuses the non-leaf under its existing gate.
        (tmp_path / "root" / "manifest-dir").mkdir()

    # The named input itself is genuine under the good end; the arm
    # end applies to the preparation only.
    named_input = plan.load(
        str(declaration_path), _PLAN_ID, _SNAPSHOT_ID, FIXED_CLOCK_START + 2.0
    )
    loads = _witness_load(monkeypatch)
    constructions = _witness_construction(monkeypatch)
    reads = _witness_reads(monkeypatch)
    parses = _witness_parse(monkeypatch)

    with pytest.raises(mod.ResidentPreparationError) as caught:
        mod.prepare(named_input, named_input.concordance, end)
    # The one fixed content-free refusal with no retained layer-owned
    # transient value or provisional owner.
    assert str(caught.value) == _MESSAGE
    assert caught.value.__cause__ is None
    assert not _retained_refs(caught.value)
    # Zero construction, zero stage and zero child work.
    assert constructions == []
    if arm in ("past-end", "far-end"):
        # The invalid or late end refuses before any file work.
        assert loads == [] and reads == [] and parses == []
    else:
        # The genuine lower load ran once; its ordinary refusal
        # normalizes with zero construction.
        assert len(loads) == 1
        if arm == "missing-declaration":
            assert [item[0] for item in reads] == ["encoder_declaration"]
            assert parses == []
        elif arm == "malformed-declaration":
            assert [item[0] for item in reads] == ["encoder_declaration"]
            assert len(parses) == 1
        else:
            # The declaration read and the genuine parse completed;
            # the ordinary refusal is the actual manifest phase.
            assert [item[0] for item in reads] == [
                "encoder_declaration",
                "embedding_manifest",
            ]
            assert len(parses) == 1


def test_late_lower_result_refused_before_construction(tmp_path, monkeypatch):
    preflight_fixture.no_execution_boundaries(monkeypatch)
    _forbidden_seams(monkeypatch)

    root, declaration_path, _, _ = _tree(tmp_path)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(mod.time, "monotonic", clock)
    end = FIXED_CLOCK_START + 2.0

    named_input = plan.load(str(declaration_path), _PLAN_ID, _SNAPSHOT_ID, end)
    calls = []
    real_load = encoder_input.load

    def late_load(named_declaration, end_value):
        calls.append((named_declaration, end_value))
        record = real_load(named_declaration, end_value)
        clock.advance(5.0)
        return record

    monkeypatch.setattr(encoder_input, "load", late_load)
    constructions = _witness_construction(monkeypatch)

    with pytest.raises(mod.ResidentPreparationError) as caught:
        mod.prepare(named_input, named_input.concordance, end)
    # The genuine lower load ran once for the named declaration under
    # the original end; its late result is refused at the actual load
    # boundary before any construction, stage or child work.
    assert str(caught.value) == _MESSAGE
    assert caught.value.__cause__ is None
    assert not _retained_refs(caught.value)
    assert len(calls) == 1
    assert calls[0][0] is named_input.concordance.declaration
    assert calls[0][1] is end
    assert constructions == []
    assert clock() == FIXED_CLOCK_START + 5.0


def test_late_construction_return_refuses_with_known_release(tmp_path, monkeypatch):
    preflight_fixture.no_execution_boundaries(monkeypatch)
    _forbidden_seams(monkeypatch)

    root, declaration_path, _, _ = _tree(tmp_path)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(mod.time, "monotonic", clock)
    end = FIXED_CLOCK_START + 2.0

    named_input = plan.load(str(declaration_path), _PLAN_ID, _SNAPSHOT_ID, end)
    owners = []
    real_init = resident.ResidentQueryEncoder._init_fixed_end

    def late_init(op_end, *args, **kwargs):
        owner = real_init(op_end, *args, **kwargs)
        owners.append(owner)
        clock.advance(5.0)
        return owner

    monkeypatch.setattr(
        resident.ResidentQueryEncoder, "_init_fixed_end", staticmethod(late_init)
    )

    with pytest.raises(mod.ResidentPreparationError) as caught:
        mod.prepare(named_input, named_input.concordance, end)
    # The genuine fixed initializer returned the exact new owner; the
    # same original end is observed immediately after its return, the
    # late preparation uses the actual unstarted owner's close path,
    # and the fixed content-free refusal leaves zero stage or child
    # work with a known release.
    assert str(caught.value) == _MESSAGE
    assert caught.value.__cause__ is None
    assert caught.value.__context__ is None
    assert caught.value.__suppress_context__ is True
    assert not _retained_refs(caught.value)
    assert len(owners) == 1
    owner = owners[0]
    session = owner.cleanup_owner
    assert owner._state == "closed"
    assert session._state == "closed"
    assert session._stage is None and session._tokenizer is None and session._worker is None
    assert clock() == FIXED_CLOCK_START + 5.0


@pytest.mark.parametrize("seam", ["load", "construction"])
def test_first_interruption_identity_preserved(tmp_path, monkeypatch, seam):
    preflight_fixture.no_execution_boundaries(monkeypatch)
    _forbidden_seams(monkeypatch)

    root, declaration_path, _, _ = _tree(tmp_path)
    clock = FixedClock()
    clock._now = FIXED_CLOCK_START
    monkeypatch.setattr(mod.time, "monotonic", clock)
    end = FIXED_CLOCK_START + 2.0

    named_input = plan.load(str(declaration_path), _PLAN_ID, _SNAPSHOT_ID, end)
    interrupted = KeyboardInterrupt("resident preparation interrupt")

    if seam == "load":
        real_load = encoder_input.load

        def interrupting_load(named_declaration, end_value):
            real_load(named_declaration, end_value)
            raise interrupted

        monkeypatch.setattr(encoder_input, "load", interrupting_load)
    else:
        real_init = resident.ResidentQueryEncoder._init_fixed_end

        def interrupting_init(op_end, *args, **kwargs):
            real_init(op_end, *args, **kwargs)
            raise interrupted

        monkeypatch.setattr(
            resident.ResidentQueryEncoder,
            "_init_fixed_end",
            staticmethod(interrupting_init),
        )

    with pytest.raises(KeyboardInterrupt) as caught:
        mod.prepare(named_input, named_input.concordance, end)
    # The earliest interruption identity is preserved unchanged and
    # no retained preparation frame holds an owned transient value or
    # a provisional owner.
    assert caught.value is interrupted
    assert not _retained_refs(caught.value)
