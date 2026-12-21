"""Bounded named input loading evidence; no source, native, model or network.

Fully default-collected and offline.  The valid route drives the genuine
bounded reads of the owned synthetic declaration, Plan and dataset files
and the genuine declaration and Plan wire admissions through delegating
witnesses that invoke the real private functions unchanged and record
call order, arguments and results, so neither reader nor parser is its
own oracle; it proves the declaration/Plan/dataset read order, the
single actual declaration and Plan admission under the identical
original end, the preserved genuine Plan concordance, the exact dataset
bytes, the frozen record and the content-free repr - with the bounded
forbidden execution seams installed, so any touch would surface instead
of returning a record.  The refusal route is a bounded fixed list:
invalid command path type, malformed and expired command grammar and
ends before any file work, the real missing declaration, Plan and
dataset sources with ownership closure of every opened descriptor, the
wrong commanded name before the Plan, the wrong actual Plan name and
snapshot before the dataset, the actual graded cohort raw dataset
envelope of 1 MiB inclusive observed after the actual release with the
over-cap refusal keeping full descriptor closure, deadline
observations after the actual declaration, Plan read, Plan admission
and dataset phases under a controlled clock, the expiry after the
genuine declaration admission reaching no Plan reader invocation, the
first actual clock fault inside the fixed named refusal boundary, the
first interruption at the shared Plan concordance entry clock, and the
fixed
content-free refusal with suppressed cause, display and the actual
first interruption identity from the actual read and parser seams,
each with the independent retained-frame assertion that no retained
loader or shared-helper frame holds an owned transient input,
provisional record or replaced ordinary exception.  The sentinels are
monkeypatched attributes of the real private modules (auto-restored):
no fake modules, no ``sys.modules`` pollution.
"""

import dataclasses
import os
import time
import traceback

import pytest

import test_private_evaluate_declaration as decl_fixture
import test_private_evaluate_plan as plan_fixture
import test_private_evaluation_preflight as preflight_fixture
from slaif_raggedized_helper import evaluation_plan_wire as wire
from slaif_raggedized_helper import evaluation_program as program
from slaif_raggedized_helper import private_evaluate_declaration as decl
from slaif_raggedized_helper import private_evaluate_input_file as input_file
from slaif_raggedized_helper import private_evaluate_plan as loader
from slaif_raggedized_helper import source_cohort_runner as runner

_MESSAGE = "private named evaluation input loading refused"
_PLAN_ID = "evaluation-plan"
_SNAPSHOT_ID = "sha256:" + "3" * 64
_GENERATION = 7


def _is_file_open(flags):
    # Directory opens of the walk carry O_DIRECTORY and never O_NONBLOCK;
    # the owned leaf open is the only O_NONBLOCK open of the operation.
    return bool(flags & os.O_NONBLOCK)


_RETAINED_TYPES = (
    bytes,
    loader.PlanConcordance,
    loader.NamedInput,
    decl.NamedDeclaration,
    input_file.InputFileError,
    decl.DeclarationError,
    loader.PlanConcordanceError,
)


def _retained_input_refs(error):
    # Independent retained-frame assertion: no retained loader or
    # shared-helper frame of the module may still hold an owned
    # transient input, a provisional record or a replaced ordinary
    # exception after a failure.  Type observation only; no value is
    # compared or recorded.
    found = []
    tb = error.__traceback__
    while tb is not None:
        frame = tb.tb_frame
        if frame.f_code.co_filename.endswith("private_evaluate_plan.py"):
            for name, value in frame.f_locals.items():
                if type(value) in _RETAINED_TYPES:
                    found.append((frame.f_code.co_name, name))
        tb = tb.tb_next
    return found


def test_valid_named_load_proves_order_admissions_and_dataset(tmp_path, monkeypatch):
    # The bounded forbidden execution seams normalize any touch to an
    # escaping sentinel, so a successful load proves the named input
    # loading boundary.
    preflight_fixture.no_execution_boundaries(monkeypatch)

    # The owned dataset is exactly the actual graded cohort raw dataset
    # envelope, proving the inclusive 1 MiB cap with real transport.
    payload = (b"synthetic-dataset-payload-" * 40331)[:1048576]
    assert len(payload) == 1048576
    plan_raw = plan_fixture._plan_raw()
    root = tmp_path / "root"
    root.mkdir()
    root.chmod(0o700)
    declaration_path = root / "declaration.json"
    plan_path = root / "plan.json"
    dataset_path = root / "dataset.bin"
    paths = decl_fixture._paths(plan=str(plan_path), dataset=str(dataset_path))
    declaration_path.write_bytes(decl_fixture._raw(decl_fixture._obj(paths=paths)))
    declaration_path.chmod(0o400)
    plan_path.write_bytes(plan_raw)
    plan_path.chmod(0o400)
    dataset_path.write_bytes(payload)
    dataset_path.chmod(0o400)

    reads = []
    decls = []
    wires = []
    real_read = input_file.read
    real_declaration = decl.admit
    real_wire = wire.admit

    def read_witness(kind, path, end):
        reads.append((kind, path, end, None))
        result = real_read(kind, path, end)
        reads[-1] = (kind, path, end, result)
        return result

    def declaration_witness(raw):
        decls.append((raw, None))
        result = real_declaration(raw)
        decls[-1] = (raw, result)
        return result

    def wire_witness(raw):
        wires.append((raw, None))
        result = real_wire(raw)
        wires[-1] = (raw, result)
        return result

    monkeypatch.setattr(input_file, "read", read_witness)
    monkeypatch.setattr(decl, "admit", declaration_witness)
    monkeypatch.setattr(wire, "admit", wire_witness)

    end = time.monotonic() + 10.0
    record = loader.load(str(declaration_path), _PLAN_ID, _SNAPSHOT_ID, end)

    # The genuine bounded reads happen in declaration, Plan and dataset
    # order, each under the identical original end.
    assert [item[0] for item in reads] == ["declaration", "plan", "dataset"]
    assert [item[1] for item in reads] == [
        str(declaration_path), str(plan_path), str(dataset_path)
    ]
    for item in reads:
        assert item[2] is end

    # One actual declaration admission and one actual Plan wire
    # admission, each over the exact genuine read result bytes.
    assert len(decls) == 1
    assert decls[0][0] is reads[0][3]
    assert len(wires) == 1
    assert wires[0][0] is reads[1][3]

    assert type(record) is loader.NamedInput
    concordance = record.concordance
    assert type(concordance) is loader.PlanConcordance
    # The admitted declaration is retained by identity, and its exact
    # existing nominal DTOs stay the nominal types.
    assert concordance.declaration is decls[0][1]
    assert type(concordance.declaration) is decl.NamedDeclaration
    assert type(concordance.declaration.config) is runner.Config
    # The exact Plan wire bytes are preserved by identity for the later
    # genuine check; the snapshot ID is the admitted one and the
    # generation comes only from the admitted Plan.
    assert concordance.plan_wire is reads[1][3]
    assert concordance.snapshot_id == _SNAPSHOT_ID
    assert concordance.generation == _GENERATION
    # The exact existing nominal source Cohort holds the trusted
    # declaration split and the Plan judgment case IDs in admitted
    # order, with one declared resident identity tuple per ordered case.
    assert type(concordance.cohort) is runner.Cohort
    assert concordance.cohort.split == "held_out"
    assert concordance.cohort.case_ids == ("case000", "case001", "case002")
    declared = concordance.declaration.encoder_identity
    assert concordance.encoder_identities == (declared, declared, declared)
    # The exact raw dataset bytes are retained by identity and value.
    assert record.dataset is reads[2][3]
    assert record.dataset == payload

    # The input declaration bytes stay out of the result, and no Plan
    # object is retained.
    values = [getattr(record, item.name) for item in dataclasses.fields(record)]
    inner = [
        getattr(concordance, item.name) for item in dataclasses.fields(concordance)
    ]
    assert decls[0][0] not in values
    assert decls[0][0] not in inner
    assert not any(type(value) is program.Plan for value in values + inner)

    # The closed record is immutable and its repr carries no
    # identifier, digest, path, case or dataset value.
    with pytest.raises(dataclasses.FrozenInstanceError):
        record.dataset = b"other"
    with pytest.raises(dataclasses.FrozenInstanceError):
        record.concordance = None
    rendered = repr(record)
    for value in (
        "evaluation-plan",
        "case000",
        str(declaration_path),
        str(plan_path),
        str(dataset_path),
        _SNAPSHOT_ID,
        payload[:26].decode("ascii"),
    ):
        assert value not in rendered

    # The whole operation finished strictly under the one shared
    # original cutoff.
    assert time.monotonic() < end


def test_bounded_refusal_proves_zero_later_work_and_identity(tmp_path, monkeypatch):
    preflight_fixture.no_execution_boundaries(monkeypatch)

    root = tmp_path / "root"
    root.mkdir()
    root.chmod(0o700)

    payload = b"synthetic-dataset-payload-" * 8
    plan_raw = plan_fixture._plan_raw()
    declaration_path = root / "declaration.json"
    plan_path = root / "plan.json"
    dataset_path = root / "dataset.bin"
    paths = decl_fixture._paths(plan=str(plan_path), dataset=str(dataset_path))
    declaration_path.write_bytes(decl_fixture._raw(decl_fixture._obj(paths=paths)))
    declaration_path.chmod(0o400)
    plan_path.write_bytes(plan_raw)
    plan_path.chmod(0o400)
    dataset_path.write_bytes(payload)
    dataset_path.chmod(0o400)

    open_events = []
    close_events = []
    real_open = os.open
    real_close = os.close
    real_read = input_file.read
    real_declaration = decl.admit
    real_wire = wire.admit

    def spying_open(name, flags, *args, **kwargs):
        fd = real_open(name, flags, *args, **kwargs)
        open_events.append((fd, name, flags))
        return fd

    def spying_close(fd, *args, **kwargs):
        close_events.append(fd)
        return real_close(fd, *args, **kwargs)

    monkeypatch.setattr(os, "open", spying_open)
    monkeypatch.setattr(os, "close", spying_close)

    reads = []
    decls = []
    wires = []

    def plain_read(kind, path, end):
        reads.append((kind, path, end, None))
        result = real_read(kind, path, end)
        reads[-1] = (kind, path, end, result)
        return result

    def plain_declaration(raw):
        decls.append((raw, None))
        result = real_declaration(raw)
        decls[-1] = (raw, result)
        return result

    def plain_wire(raw):
        wires.append((raw, None))
        result = real_wire(raw)
        wires[-1] = (raw, result)
        return result

    monkeypatch.setattr(input_file, "read", plain_read)
    monkeypatch.setattr(decl, "admit", plain_declaration)
    monkeypatch.setattr(wire, "admit", plain_wire)

    def attempt(**overrides):
        args = {
            "declaration_path": str(declaration_path),
            "plan_id": _PLAN_ID,
            "snapshot_id": _SNAPSHOT_ID,
            "end": time.monotonic() + 10.0,
        }
        args.update(overrides)
        return loader.load(**args)

    def read_kinds():
        return [item[0] for item in reads]

    def no_leaf_open_for(names):
        # No owned leaf (O_NONBLOCK) open for any of the given actual
        # relative leaf names (the walk opens basenames through the
        # held parent directory).
        assert not any(
            _is_file_open(flags) and name in names
            for _, name, flags in open_events
        )

    def closed_and_balanced():
        # Ownership closure: every opened descriptor was closed and no
        # opened descriptor number is still open.
        assert len(close_events) == len(open_events)
        for fd, _, _ in open_events:
            with pytest.raises(OSError):
                os.fstat(fd)

    def fixed_refusal(call):
        reads.clear()
        decls.clear()
        wires.clear()
        open_events.clear()
        close_events.clear()
        with pytest.raises(loader.NamedInputLoadingError) as caught:
            call()
        value = caught.value
        # The one fixed input-free diagnostic: no path or value escapes.
        assert str(value) == _MESSAGE
        assert value.__cause__ is None
        assert value.__context__ is None
        return value

    # --- invalid command path type before any file work
    for path in (5, None, b"/srv/raggedized/evaluation/declaration.json"):
        fixed_refusal(lambda path=path: attempt(declaration_path=path))
        assert read_kinds() == []
        assert len(open_events) == 0

    # --- the genuine bounded reader admits the malformed declaration
    # path before any filesystem work
    for path in ("relative", "", "/", "/x/../y"):
        fixed_refusal(lambda path=path: attempt(declaration_path=path))
        assert read_kinds() == ["declaration"]
        assert len(open_events) == 0

    # --- invalid command grammar and ends before any file work
    for plan_id in (5, b"evaluation-plan", "", "-plan", "a" * 129, "plan\u0161"):
        fixed_refusal(lambda plan_id=plan_id: attempt(plan_id=plan_id))
        assert read_kinds() == []
        assert len(open_events) == 0
    for snapshot_id in (
        5, "3" * 64, "sha256:" + "3" * 63, "sha256:" + "3" * 65,
        "sha256:" + "C" * 64, "sha257:" + "3" * 64,
    ):
        fixed_refusal(
            lambda snapshot_id=snapshot_id: attempt(snapshot_id=snapshot_id)
        )
        assert read_kinds() == []
        assert len(open_events) == 0
    for end in (
        30, "30.0", None, float("nan"), float("inf"), float("-inf"),
        time.monotonic() - 1.0, time.monotonic() + 30.5,
    ):
        fixed_refusal(lambda end=end: attempt(end=end))
        assert read_kinds() == []
        assert len(open_events) == 0

    # --- the real missing declaration source: zero Plan and dataset
    # file observation, and ownership closure
    exc = fixed_refusal(
        lambda: attempt(declaration_path=str(root / "missing-declaration.json"))
    )
    assert read_kinds() == ["declaration"]
    assert decls == [] and wires == []
    no_leaf_open_for({declaration_path.name})
    closed_and_balanced()
    assert _retained_input_refs(exc) == []

    # --- the real missing Plan source: the declaration was read and
    # admitted once, and zero dataset file observation
    plan_missing = tmp_path / "plan-missing"
    plan_missing.mkdir()
    plan_missing.chmod(0o700)
    plan_missing_declaration = plan_missing / "declaration.json"
    plan_missing_plan = plan_missing / "plan.json"
    plan_missing_dataset = plan_missing / "dataset.bin"
    plan_missing_paths = decl_fixture._paths(
        plan=str(plan_missing_plan), dataset=str(plan_missing_dataset)
    )
    plan_missing_declaration.write_bytes(
        decl_fixture._raw(decl_fixture._obj(paths=plan_missing_paths))
    )
    plan_missing_declaration.chmod(0o400)

    exc = fixed_refusal(
        lambda: attempt(declaration_path=str(plan_missing_declaration))
    )
    assert read_kinds() == ["declaration", "plan"]
    assert len(decls) == 1 and wires == []
    no_leaf_open_for({plan_missing_plan.name, plan_missing_dataset.name})
    closed_and_balanced()
    assert _retained_input_refs(exc) == []

    # --- the real missing dataset source: the declaration and the Plan
    # were each read and admitted once
    dataset_missing = tmp_path / "dataset-missing"
    dataset_missing.mkdir()
    dataset_missing.chmod(0o700)
    dataset_missing_declaration = dataset_missing / "declaration.json"
    dataset_missing_plan = dataset_missing / "plan.json"
    dataset_missing_dataset = dataset_missing / "dataset.bin"
    dataset_missing_paths = decl_fixture._paths(
        plan=str(dataset_missing_plan), dataset=str(dataset_missing_dataset)
    )
    dataset_missing_declaration.write_bytes(
        decl_fixture._raw(decl_fixture._obj(paths=dataset_missing_paths))
    )
    dataset_missing_declaration.chmod(0o400)
    dataset_missing_plan.write_bytes(plan_raw)
    dataset_missing_plan.chmod(0o400)

    exc = fixed_refusal(
        lambda: attempt(declaration_path=str(dataset_missing_declaration))
    )
    assert read_kinds() == ["declaration", "plan", "dataset"]
    assert len(decls) == 1 and len(wires) == 1
    no_leaf_open_for({dataset_missing_dataset.name})
    closed_and_balanced()
    assert _retained_input_refs(exc) == []

    # --- the wrong commanded name before the Plan: zero Plan and
    # dataset file observation
    exc = fixed_refusal(lambda: attempt(plan_id="other-plan"))
    assert read_kinds() == ["declaration"]
    assert len(decls) == 1 and wires == []
    no_leaf_open_for({plan_path.name, dataset_path.name})
    closed_and_balanced()
    assert _retained_input_refs(exc) == []

    # --- the wrong actual Plan name before the dataset
    name_mismatch = tmp_path / "plan-name-mismatch"
    name_mismatch.mkdir()
    name_mismatch.chmod(0o700)
    name_mismatch_declaration = name_mismatch / "declaration.json"
    name_mismatch_plan = name_mismatch / "plan.json"
    name_mismatch_dataset = name_mismatch / "dataset.bin"
    name_mismatch_paths = decl_fixture._paths(
        plan=str(name_mismatch_plan), dataset=str(name_mismatch_dataset)
    )
    name_mismatch_declaration.write_bytes(
        decl_fixture._raw(decl_fixture._obj(paths=name_mismatch_paths))
    )
    name_mismatch_declaration.chmod(0o400)
    name_mismatch_plan.write_bytes(plan_fixture._plan_raw(plan_id="other-plan"))
    name_mismatch_plan.chmod(0o400)
    name_mismatch_dataset.write_bytes(payload)
    name_mismatch_dataset.chmod(0o400)

    exc = fixed_refusal(
        lambda: attempt(declaration_path=str(name_mismatch_declaration))
    )
    assert read_kinds() == ["declaration", "plan"]
    assert len(decls) == 1 and len(wires) == 1
    no_leaf_open_for({name_mismatch_dataset.name})
    closed_and_balanced()
    assert _retained_input_refs(exc) == []

    # --- the wrong actual Plan snapshot before the dataset
    snapshot_mismatch = tmp_path / "plan-snapshot-mismatch"
    snapshot_mismatch.mkdir()
    snapshot_mismatch.chmod(0o700)
    snapshot_mismatch_declaration = snapshot_mismatch / "declaration.json"
    snapshot_mismatch_plan = snapshot_mismatch / "plan.json"
    snapshot_mismatch_dataset = snapshot_mismatch / "dataset.bin"
    snapshot_mismatch_paths = decl_fixture._paths(
        plan=str(snapshot_mismatch_plan), dataset=str(snapshot_mismatch_dataset)
    )
    snapshot_mismatch_declaration.write_bytes(
        decl_fixture._raw(decl_fixture._obj(paths=snapshot_mismatch_paths))
    )
    snapshot_mismatch_declaration.chmod(0o400)
    snapshot_mismatch_plan.write_bytes(
        plan_fixture._plan_raw(snapshot_id="sha256:" + "9" * 64)
    )
    snapshot_mismatch_plan.chmod(0o400)
    snapshot_mismatch_dataset.write_bytes(payload)
    snapshot_mismatch_dataset.chmod(0o400)

    exc = fixed_refusal(
        lambda: attempt(declaration_path=str(snapshot_mismatch_declaration))
    )
    assert read_kinds() == ["declaration", "plan"]
    assert len(decls) == 1 and len(wires) == 1
    no_leaf_open_for({snapshot_mismatch_dataset.name})
    closed_and_balanced()
    assert _retained_input_refs(exc) == []

    real_monotonic = time.monotonic

    # --- the actual graded cohort raw dataset envelope: exactly 1 MiB
    # completes the raw transport after release, and 1 MiB plus one
    # byte refuses before a usable record with full descriptor closure
    envelope = tmp_path / "dataset-envelope"
    envelope.mkdir()
    envelope.chmod(0o700)
    envelope_declaration = envelope / "declaration.json"
    envelope_plan = envelope / "plan.json"
    envelope_dataset = envelope / "dataset.bin"
    envelope_paths = decl_fixture._paths(
        plan=str(envelope_plan), dataset=str(envelope_dataset)
    )
    envelope_declaration.write_bytes(
        decl_fixture._raw(decl_fixture._obj(paths=envelope_paths))
    )
    envelope_declaration.chmod(0o400)
    envelope_plan.write_bytes(plan_raw)
    envelope_plan.chmod(0o400)
    envelope_dataset.write_bytes(b"x" * 1048577)
    envelope_dataset.chmod(0o400)

    exc = fixed_refusal(
        lambda: attempt(declaration_path=str(envelope_declaration))
    )
    assert read_kinds() == ["declaration", "plan", "dataset"]
    assert len(decls) == 1 and len(wires) == 1
    closed_and_balanced()
    assert _retained_input_refs(exc) == []

    class _Clock:
        # The real clock plus the advance applied by the armed genuine
        # phase return: the bounded late-work observation after the
        # actual phase.
        advance = 0.0

        def monotonic(self):
            return real_monotonic() + self.advance

    clock = _Clock()
    monkeypatch.setattr(time, "monotonic", clock.monotonic)

    def arming_read(kind):
        def read(kind_, path, end):
            result = real_read(kind_, path, end)
            reads.append((kind_, path, end, result))
            if kind_ == kind:
                # The genuine bounded and release-complete phase return
                # completed; the identical original end now observes
                # actual late work before the next work.
                clock.advance = 11.0
            return result

        return read

    def arming_wire():
        def wire_admit(raw):
            result = real_wire(raw)
            wires.append((raw, result))
            # The genuine Plan admission completed; the identical
            # original end now observes actual late work before the
            # next work.
            clock.advance = 11.0
            return result

        return wire_admit

    # late after the actual declaration phase: the end is observed
    # before the actual declaration parser work, so the genuine
    # declaration parse is never invoked
    clock.advance = 0.0
    monkeypatch.setattr(input_file, "read", arming_read("declaration"))
    end = time.monotonic() + 10.0
    exc = fixed_refusal(lambda: attempt(end=end))
    assert read_kinds() == ["declaration"]
    assert decls == [] and wires == []
    no_leaf_open_for({plan_path.name, dataset_path.name})
    closed_and_balanced()
    assert _retained_input_refs(exc) == []

    def arming_declaration():
        def declaration_admit(raw):
            result = real_declaration(raw)
            decls.append((raw, result))
            # The genuine declaration admission completed; the identical
            # original end now observes actual late work before the
            # Plan reader invocation.
            clock.advance = 11.0
            return result

        return declaration_admit

    # late after the actual declaration admission, before the Plan
    # reader invocation: both declaration gates are retained
    clock.advance = 0.0
    monkeypatch.setattr(input_file, "read", plain_read)
    monkeypatch.setattr(decl, "admit", arming_declaration())
    end = time.monotonic() + 10.0
    exc = fixed_refusal(lambda: attempt(end=end))
    assert read_kinds() == ["declaration"]
    assert len(decls) == 1 and wires == []
    no_leaf_open_for({plan_path.name, dataset_path.name})
    closed_and_balanced()
    assert _retained_input_refs(exc) == []

    # late after the actual Plan read, before the Plan concordance work
    clock.advance = 0.0
    monkeypatch.setattr(input_file, "read", arming_read("plan"))
    monkeypatch.setattr(decl, "admit", plain_declaration)
    end = time.monotonic() + 10.0
    exc = fixed_refusal(lambda: attempt(end=end))
    assert read_kinds() == ["declaration", "plan"]
    assert len(decls) == 1 and wires == []
    no_leaf_open_for({dataset_path.name})
    closed_and_balanced()
    assert _retained_input_refs(exc) == []

    # late after the actual Plan admission, before the dataset work
    clock.advance = 0.0
    monkeypatch.setattr(input_file, "read", plain_read)
    monkeypatch.setattr(decl, "admit", plain_declaration)
    monkeypatch.setattr(wire, "admit", arming_wire())
    end = time.monotonic() + 10.0
    exc = fixed_refusal(lambda: attempt(end=end))
    assert read_kinds() == ["declaration", "plan"]
    assert len(decls) == 1 and len(wires) == 1
    no_leaf_open_for({dataset_path.name})
    closed_and_balanced()
    assert _retained_input_refs(exc) == []

    # late after the actual dataset read, before the usable return
    clock.advance = 0.0
    monkeypatch.setattr(wire, "admit", plain_wire)
    monkeypatch.setattr(decl, "admit", plain_declaration)
    monkeypatch.setattr(input_file, "read", arming_read("dataset"))
    end = time.monotonic() + 10.0
    exc = fixed_refusal(lambda: attempt(end=end))
    assert read_kinds() == ["declaration", "plan", "dataset"]
    assert len(decls) == 1 and len(wires) == 1
    closed_and_balanced()
    assert _retained_input_refs(exc) == []

    # --- the fixed ordinary refusal display during unrelated caller
    # recovery: a synthetic incidental caller exception raised and
    # caught around the call stays out of the formatted refusal chain
    # for each representative ordinary refusal arm
    monkeypatch.setattr(input_file, "read", plain_read)
    monkeypatch.setattr(decl, "admit", plain_declaration)
    monkeypatch.setattr(wire, "admit", plain_wire)
    marker = "synthetic incidental caller exception marker"

    def display_suppressed(**overrides):
        original = ValueError(marker)
        error = None
        try:
            raise original
        except ValueError:
            try:
                attempt(**overrides)
            except loader.NamedInputLoadingError as caught:
                error = caught
        assert error is not None
        assert type(error) is loader.NamedInputLoadingError
        assert error.__cause__ is None
        assert str(error) == _MESSAGE
        rendered = "".join(traceback.format_exception(error))
        return marker not in rendered

    assert display_suppressed(plan_id=None) is True
    assert display_suppressed(end=time.monotonic() - 1.0) is True
    assert display_suppressed(
        declaration_path=str(root / "missing-declaration.json")
    ) is True
    assert display_suppressed(plan_id="other-plan") is True

    # --- the actual first interruption from the actual read, parser
    # and concordance seams keeps its identity
    sentinel = type("NamedLoadInterruptSentinel", (BaseException,), {})()

    class _InterruptClock:
        # The real clock until the armed shared Plan concordance entry;
        # the first clock observation after it keeps the actual first
        # interruption identity.
        armed = False

        def observe(self):
            if self.armed:
                raise sentinel
            return real_monotonic()

    interrupt_clock = _InterruptClock()
    real_load_concordance = loader._load_concordance

    def entering_concordance(*args):
        interrupt_clock.armed = True
        return real_load_concordance(*args)

    # at the shared Plan concordance entry clock: the genuine Plan
    # read and the one actual declaration admission completed, the
    # dataset read was never called, and the entry interruption
    # releases the helper-owned transient inputs
    monkeypatch.setattr(time, "monotonic", interrupt_clock.observe)
    monkeypatch.setattr(loader, "_load_concordance", entering_concordance)
    monkeypatch.setattr(input_file, "read", plain_read)
    monkeypatch.setattr(decl, "admit", plain_declaration)
    monkeypatch.setattr(wire, "admit", plain_wire)
    reads.clear()
    decls.clear()
    wires.clear()
    open_events.clear()
    close_events.clear()
    with pytest.raises(type(sentinel)) as info:
        attempt()
    assert info.value is sentinel
    assert read_kinds() == ["declaration", "plan"]
    assert len(decls) == 1 and wires == []
    no_leaf_open_for({dataset_path.name})
    closed_and_balanced()
    assert _retained_input_refs(info.value) == []
    # Disarm the interrupt clock and restore the real shared Plan
    # concordance entry for the remaining read and parser seam
    # subcases, so each keeps exercising its own actual seam.
    interrupt_clock.armed = False
    monkeypatch.setattr(loader, "_load_concordance", real_load_concordance)

    # at the actual declaration read seam: zero file work
    def interrupt_declaration(kind, path, end):
        raise sentinel

    monkeypatch.setattr(input_file, "read", interrupt_declaration)
    reads.clear()
    decls.clear()
    wires.clear()
    open_events.clear()
    close_events.clear()
    with pytest.raises(type(sentinel)) as info:
        attempt()
    assert info.value is sentinel
    assert read_kinds() == []
    assert len(open_events) == 0
    assert _retained_input_refs(info.value) == []

    # at the actual Plan wire admission seam: the declaration and Plan
    # reads completed, and the dataset read was never called
    def interrupt_wire(raw):
        raise sentinel

    monkeypatch.setattr(input_file, "read", plain_read)
    monkeypatch.setattr(wire, "admit", interrupt_wire)
    reads.clear()
    decls.clear()
    wires.clear()
    open_events.clear()
    close_events.clear()
    with pytest.raises(type(sentinel)) as info:
        attempt()
    assert info.value is sentinel
    assert read_kinds() == ["declaration", "plan"]
    assert len(decls) == 1 and wires == []
    no_leaf_open_for({dataset_path.name})
    closed_and_balanced()
    assert _retained_input_refs(info.value) == []

    # at the actual dataset read seam, under unrelated caller recovery,
    # with the transient admitted inputs released from the loader-owned
    # retained frames
    def interrupt_dataset(kind, path, end):
        if kind == "dataset":
            raise sentinel
        result = real_read(kind, path, end)
        reads.append((kind, path, end, result))
        return result

    monkeypatch.setattr(input_file, "read", interrupt_dataset)
    monkeypatch.setattr(wire, "admit", plain_wire)
    reads.clear()
    decls.clear()
    wires.clear()
    open_events.clear()
    close_events.clear()
    unrelated = ValueError("unrelated caller fault")
    caught = []
    try:
        raise unrelated
    except ValueError:
        try:
            attempt()
        except type(sentinel) as exc:
            caught.append(exc)
    assert len(caught) == 1
    assert caught[0] is sentinel
    assert read_kinds() == ["declaration", "plan"]
    assert len(decls) == 1 and len(wires) == 1
    no_leaf_open_for({dataset_path.name})
    closed_and_balanced()
    assert _retained_input_refs(caught[0]) == []
