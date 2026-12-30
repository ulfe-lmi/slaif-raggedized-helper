"""Actual named evaluation CLI composition (PAR-009, hosted gate).

Black-box witnesses of the fixed public entry
``cli.main(["evaluate", "--declaration", PATH, "--plan", ID,
"--snapshot", ID])`` composed in parallel with the command
implementation.  Every fixture is the reviewed current graded-cohort
positive scenario reused exactly: the actual selected snapshot through
the real raw snapshot selector and ``PinOwner``, the actual source
namespaces, the synthetic current policy installed from the actual held
membership, the genuine tokenizer and the hosted test CPU worker
fixture of the guarded encoder transport scenario with its measured
runtimes, and the six exact named inputs materialized by the reviewed
``materialize_named_inputs`` of
``test_named_evaluate_input_witness``.  The fixture's preparatory
owners are released independently before the actual command owns its
own genuine admission, stores, guarded selected acquisition, resident,
grade and publication transaction; the command creates and releases
all of them itself.

Two genuine CLI observations are witnessed.  The positive witness
observes the actual safe PUBLISHED, DURABLE, CLEAN receipt on exit
success, the actual private published result on test-owned disk
through the existing canonical report proof of the graded publication
composition (one real staging/link transaction attributed by the
actual held fds and live inode identity), binds the two graded cases
to the exact per-case records of the reviewed graded-cohort positive
witness (h1 ORIGINALS_REVALIDATED_AT_BIND_TIME with its one real row
and the canonical judgment fingerprint recomputed through the stage
loss canonical hash, h4 NO_SELECTED_SOURCE_VALIDATED with none), the
expected selection and Plan identity fields and the concrete
owner-release facts (fixture owners closed with reaped children, the
unchanged actual selected pointer, the exactly one 0400 final report
file and the actual command owners released: the real pin owners at
CLOSED, the real resident owners at closed and the real held
existing-only stores at closed without pending), and the repeated
invocation asserts EXISTING with the same immutable object.  The
refusal witness declares the test-owned Plan at a different admissible
generation through the same reviewed Plan emitter while the actual
published pointer stays unchanged, so the admissible matching named
Plan request reaches the real guarded comparison against the actual
selected pointer; it observes zero protected full loads, zero
resident starts, zero command report files, empty stdout and the
fixed coarse stderr, byte-identical across a second refusal over the
unchanged state, with the real guarded acquisition's owners released
(the pin owner at CLOSED and both held existing-only stores at closed
without pending) and no resident owner reaching start.  The general
late-phase and cleanup-fault matrix stays owned by the command unit
lane.

Real downstream boundaries are counted only after the fixture is built:
the observation seams install after the reviewed scenario completes, so
every counted call is attributed to the command invocation only.  The
seams delegate the real calls (the full-load counter wraps the genuine
raw_snapshot_directory.load_directory, the resident-start and
acquisition-body counters wrap the genuine class methods and retain
their self owners, the named-resource wrapper wraps the genuine
private_evaluate_resources.new_owner and retains the exact real owners
it returns, and the canonical ``_io_witness`` wraps the real os.open/
os.write/os.link and publisher internals); no seam replaces the
authority gate, execution, grading or publisher with a supplied
result, and no production flag or product callback is introduced.

No local native witness execution: only the configured hosted CI
executes the two hosted nodes; local proof of this module is
collection only.
"""
import hashlib
import io
import json
import os
import re
import stat
import sys
from contextlib import ExitStack
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from slaif_raggedized_helper import cli  # noqa: E402
from slaif_raggedized_helper import cpu_embedding_worker as cpu  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    private_evaluate_resources as evaluate_resources)
from slaif_raggedized_helper import raw_snapshot_directory  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_pin as pin_module  # noqa: E402
from slaif_raggedized_helper import raw_snapshot_selection as selection  # noqa: E402
from slaif_raggedized_helper import query_embedding as resident  # noqa: E402
from slaif_raggedized_helper import source_bound_stage_loss as stage_loss  # noqa: E402
from slaif_raggedized_helper import text_evaluation_dataset  # noqa: E402
import test_current_cohort_encoder_producer_composition as producer_fixture  # noqa: E402
import test_current_grade_catalog_composition as grade_fixture  # noqa: E402
import test_current_graded_cohort_composition as graded_fixture  # noqa: E402
import test_current_gold_dispatch_composition as gold_fixture  # noqa: E402
import test_current_graded_report_publication_composition as publication  # noqa: E402
import test_guarded_encoder_transport_composition as transport  # noqa: E402
import test_named_evaluate_input_witness as input_witness  # noqa: E402

_PLAN_ID = "plan"
_SPLIT = "held_out"
_CASES = ("h1", "h4")
_CONFIG_ID = "cgc-cfg"
_SCHEMA = "slaif-graded-evaluation-program-v1"
_HASH_RE = re.compile(r"sha256:[0-9a-f]{64}\Z", re.ASCII)


class _StreamCapture:
    """One bounded in-memory replacement for a process text stream."""

    def __init__(self):
        self._data = io.BytesIO()

    @property
    def buffer(self):
        return self._data

    def write(self, block):
        if isinstance(block, memoryview):
            block = bytes(block)
        if isinstance(block, str):
            block = block.encode("utf-8")
        return self._data.write(block)

    def flush(self):
        pass

    def getvalue(self):
        return self._data.getvalue()


def _run_cli(monkeypatch, declaration_path, snapshot_id):
    """One public entry invocation with captured process streams."""
    stdout = _StreamCapture()
    stderr = _StreamCapture()
    monkeypatch.setattr(sys, "stdout", stdout)
    monkeypatch.setattr(sys, "stderr", stderr)
    code = cli.main([
        "evaluate",
        "--declaration", str(declaration_path),
        "--plan", _PLAN_ID,
        "--snapshot", snapshot_id,
    ])
    return code, stdout.getvalue(), stderr.getvalue()


def _live_children():
    """The exact set of live or unreaped children of this process."""
    tasks = os.listdir("/proc/self/task")
    with (Path("/proc/self/task") / tasks[0] / "children").open() as handle:
        return {int(token) for token in handle.read().split()}


def _full_load_counter(monkeypatch):
    """Count every protected full load through the real directory body."""
    counts = {"full_load": 0}
    real = raw_snapshot_directory.load_directory

    def counting(*args, **kwargs):
        counts["full_load"] += 1
        return real(*args, **kwargs)

    monkeypatch.setattr(raw_snapshot_directory, "load_directory", counting)
    return counts


def _resident_start_counter(monkeypatch):
    """Count the real fixed resident starts through the real entry
    and retain the real resident owners whose fixed entry runs."""
    counts = {"start": 0}
    owners = []
    real = resident.ResidentQueryEncoder._enter_fixed_end

    def counting(self):
        counts["start"] += 1
        if self not in owners:
            owners.append(self)
        return real(self)

    monkeypatch.setattr(
        resident.ResidentQueryEncoder, "_enter_fixed_end", counting)
    return counts, owners


def _acquisition_body_counter(monkeypatch):
    """Count the real shared selected-acquisition body executions
    and retain the real pin owners whose bodies run."""
    counts = {"body": 0}
    owners = []
    real = pin_module.PinOwner._selected_acquisition

    def counting(self, *args, **kwargs):
        counts["body"] += 1
        if self not in owners:
            owners.append(self)
        return real(self, *args, **kwargs)

    monkeypatch.setattr(
        pin_module.PinOwner, "_selected_acquisition", counting)
    return counts, owners


def _resource_owner_retainer(monkeypatch):
    """Retain the exact real named-resource owners the command
    creates; the wrapper delegates to the genuine new_owner factory
    and returns the real owner unchanged."""
    owners = []
    real = evaluate_resources.new_owner

    def retaining(end):
        owner = real(end)
        owners.append(owner)
        return owner

    monkeypatch.setattr(evaluate_resources, "new_owner", retaining)
    return owners


def _assert_pins_released(pin_owners):
    """Every real pin owner whose guarded body ran reached the real
    CLOSED release state after the command exit."""
    for owner in pin_owners:
        assert owner.state == "CLOSED"


def _assert_residents_released(resident_owners):
    """Every real resident owner whose fixed entry ran reached the
    real closed release state after the command exit."""
    for owner in resident_owners:
        assert owner._state == "closed"


def _assert_resource_stores_released(resource_owners, *, min_set_up):
    """Every real named-resource owner the command created released
    its held existing-only stores after the command exit: closed
    without pending on each held store, with at least the journey's
    store setup observed."""
    set_up = sum(
        1 for owner in resource_owners
        if owner._original is not None and owner._derived is not None)
    assert set_up >= min_set_up
    for owner in resource_owners:
        for store in (owner._original, owner._derived):
            if store is None:
                continue
            assert store._closed is True
            assert store._pending is False


def _build_fixture(tmp_path, monkeypatch, generation_delta=0):
    """The reviewed graded-cohort positive scenario with the six exact
    named inputs materialized; the fixture owners stay open for the
    test to release at the ordered moment.  ``generation_delta``
    declares the test-owned Plan at the actual published generation
    plus the offset (zero keeps the concordant value), while the
    published pointer itself is never mutated."""
    real_argv = cpu._argv
    encoder_root = tmp_path / "encoder"
    encoder_root.mkdir(mode=0o700)
    sc = transport._scenario(encoder_root, monkeypatch, real_argv)
    sc["encoder"].__enter__()
    ctx = owner = None
    try:
        session = sc["encoder"].cleanup_owner
        worker_child = session._worker._child
        token_child = session._tokenizer._child
        expected = transport._expected_tuple(session)
        (ctx, dataset, bundle_ids, owner, policy_root, _reader, payload) = (
            producer_fixture._scenario(tmp_path, monkeypatch, expected))
        published = owner.value.pointer.generation
        a, _c, _b = ctx.chunk_ids
        dataset_ac, declared, _member_b = graded_fixture._projected_declaration(
            owner, dataset, bundle_ids)
        admitted = text_evaluation_dataset.admit(dataset_ac)
        assert admitted.case_count == 5
        assert admitted.gold_atom_count == 6
        assert len(declared) == 2
        # The reviewed Plan emitter reads ctx.pointer_generation, so
        # the test-owned declared generation is exact here.
        ctx.pointer_generation = published + generation_delta
        wire = grade_fixture._plan_wire(
            ctx, admitted, ctx.catalog_id,
            (("h1", ((a, 3),)), ("h4", ())),
        )
        bundle = input_witness.materialize_named_inputs(
            tmp_path, sc, ctx, policy_root, admitted, wire,
            dataset_ac, declared, payload, expected)
        return {
            "sc": sc,
            "ctx": ctx,
            "owner": owner,
            "worker_child": worker_child,
            "token_child": token_child,
            "admitted": admitted,
            "bundle": bundle,
            "chunk_a": a,
            "published_generation": published,
        }
    except BaseException:
        if ctx is not None:
            gold_fixture._close_owned(ctx, owner)
        sc["encoder"].close()
        raise


def _release_fixture(fx):
    """One release of the fixture preparatory owners.

    Ownership is single-release per fixture: each test registers exactly
    this callback with its one ExitStack, the pre-CLI stack close runs it
    once before command ownership, and a later test exit performs no
    duplicate release, so the ordinary original store close is never
    repeated.
    """
    owner, ctx, sc = fx["owner"], fx["ctx"], fx["sc"]
    if owner.state != "CLOSED":
        owner.close()
    ctx.derived.close()
    ctx.originals.close()
    if sc["encoder"]._state != "closed":
        sc["encoder"].close()


def _assert_selection_pointer(ctx, expected_generation, expected_bytes=None):
    pointer_path = Path(ctx.root) / "current.json"
    st = os.lstat(str(pointer_path))
    assert stat.S_ISREG(st.st_mode)
    assert st.st_nlink == 1
    assert stat.S_IMODE(st.st_mode) == 0o400
    data = pointer_path.read_bytes()
    pointer = selection.parse_pointer(data)
    assert pointer.snapshot_id == ctx.snapshot_id
    assert pointer.generation == expected_generation
    if expected_bytes is not None:
        assert data == expected_bytes


def _assert_content_free(stdout, stderr, fx, tmp_path):
    """No path, data or raw supplied bytes leave the process."""
    ctx, bundle = fx["ctx"], fx["bundle"]
    raw = stdout + stderr
    text = raw.decode("ascii")
    for forbidden in (
        str(tmp_path),
        str(bundle.named_root),
        str(bundle.declaration_path),
        str(bundle.supplied_path),
        str(bundle.reports),
        ctx.snapshot_id,
        ctx.catalog_id,
        _PLAN_ID,
        _CONFIG_ID,
        "sha256:",
    ):
        assert forbidden not in text
    assert gold_fixture.SUPPLIED not in raw
    assert hashlib.sha256(gold_fixture.SUPPLIED).hexdigest() not in text


def _assert_published_payload(payload, fx):
    """Bind the two graded cases and the expected selection and Plan
    identity fields of the actual private published result."""
    ctx, admitted = fx["ctx"], fx["admitted"]
    doc = json.loads(payload)
    assert doc["schema"] == _SCHEMA
    assert doc["plan_id"] == _PLAN_ID
    assert doc["dataset_id"] == admitted.dataset_id
    assert doc["split_id"] == admitted.split_id
    assert doc["split"] == _SPLIT
    assert doc["selection"] == "DECLARED_SUBSET"
    assert doc["dataset_case_count"] == 5
    assert doc["selected_case_count"] == 2
    assert doc["snapshot_id"] == ctx.snapshot_id
    assert doc["generation"] == fx["published_generation"]
    assert doc["catalog_id"] == ctx.catalog_id
    assert doc["config_id"] == _CONFIG_ID
    assert _HASH_RE.fullmatch(doc["plan_identity"])
    assert _HASH_RE.fullmatch(doc["source_identity"])
    assert type(doc["source_final_work"]) is int
    assert doc["source_final_work"] >= 0
    assert type(doc["source_final_payload"]) is int
    assert doc["source_final_payload"] >= 0
    statuses = doc["statuses"]
    assert statuses["current_policy"] == "CHECKED"
    assert statuses["baseline"] == "NOT_RUN"
    assert set(doc["variants"]) == {"dense", "lexical", "fusion"}
    cases = doc["cases"]
    assert [case["case_id"] for case in cases] == list(_CASES)
    by_id = {case["case_id"]: case for case in cases}
    for case in cases:
        assert _HASH_RE.fullmatch(case["judgment_fingerprint"])
    # The graded case records bound to the exact per-case oracle of
    # the reviewed graded-cohort positive witness: the nonempty h1
    # judgment grade 3 on the a chunk bound its one real row and
    # fragments with the originals revalidated at bind time, and its
    # judgment fingerprint recomputed through the stage loss
    # canonical hash; the empty h4 judgment bound none with no
    # selected source validated.
    assert by_id["h1"]["row_count"] == 1
    assert by_id["h1"]["fragment_count"] > 0
    assert by_id["h1"]["source_binding_status"] == \
        "ORIGINALS_REVALIDATED_AT_BIND_TIME"
    assert by_id["h1"]["judgment_fingerprint"] == "sha256:" + \
        stage_loss._canonical_hash(
            ((fx["chunk_a"], 3),), b"slaif-graded-judgments-v1\n",
            stage_loss._Meter(), lambda: None, limit=1048576)
    assert by_id["h4"]["row_count"] == 0
    assert by_id["h4"]["fragment_count"] == 0
    assert by_id["h4"]["source_binding_status"] == "NO_SELECTED_SOURCE_VALIDATED"
    assert by_id["h1"]["judgment_fingerprint"] != by_id["h4"][
        "judgment_fingerprint"]


def test_named_evaluate_cli_publishes_and_repeated_existing(tmp_path,
                                                            monkeypatch):
    from slaif_raggedized_helper import declared_stage_geometry

    fx = _build_fixture(tmp_path, monkeypatch)
    ctx, owner, bundle = fx["ctx"], fx["owner"], fx["bundle"]
    with ExitStack() as stack:
        stack.callback(_release_fixture, fx)
        raw_pointer = owner.value.pointer
        # The fixture's preparatory owners are released independently
        # before the actual command owns its resources.
        stack.close()
        assert owner.state == "CLOSED"
        assert fx["worker_child"].poll() is not None
        assert fx["token_child"].poll() is not None
        assert _live_children() == set()
        # Every observed counter is attributed to this command only:
        # the fixture work finished before the seams installed.
        load_counts = _full_load_counter(monkeypatch)
        start_counts, resident_owners = _resident_start_counter(monkeypatch)
        body_counts, pin_owners = _acquisition_body_counter(monkeypatch)
        resource_owners = _resource_owner_retainer(monkeypatch)
        witness = publication._io_witness(str(bundle.reports))
        witness.install(monkeypatch)
        remaining = stage_loss._Deadline.remaining
        diagnose = declared_stage_geometry.diagnose
        geometry_inputs = []
        geometry_ids = []
        geometry_budget_ms = 2000

        # The geometry identity includes its budget. Byte-identical
        # publication needs equal budgets even when elapsed time differs.
        def bounded_remaining(deadline, cap):
            available = remaining(deadline, cap)
            if cap == 10000:
                return min(available, geometry_budget_ms)
            return available

        def observe_geometry(dataset_bytes, case_id, rows, stages, *, deadline_ms):
            result = diagnose(dataset_bytes, case_id, rows, stages,
                              deadline_ms=deadline_ms)
            geometry_inputs.append((case_id, dataset_bytes, rows, stages, deadline_ms))
            geometry_ids.append((case_id, result.invocation_id))
            return result

        monkeypatch.setattr(stage_loss._Deadline, "remaining", bounded_remaining)
        monkeypatch.setattr(declared_stage_geometry, "diagnose", observe_geometry)
        witness.new_attempt()
        code, stdout, stderr = _run_cli(
            monkeypatch, bundle.declaration_path, ctx.snapshot_id)
        # The fixed success interface: exit zero, only the three safe
        # receipt fields, and no data-bearing output.
        assert code == cli.EXIT_OK
        doc = json.loads(stdout)
        assert set(doc) == {"outcome", "durability", "cleanup"}
        assert doc == {"outcome": "PUBLISHED", "durability": "DURABLE",
                       "cleanup": "CLEAN"}
        _assert_content_free(stdout, stderr, fx, tmp_path)
        # The actual protected work ran under this command: the guarded
        # acquisition's real shared body, its real full loads plus the
        # real grade work through one real fixed resident start.
        assert body_counts["body"] >= 1
        assert load_counts["full_load"] > 2
        assert start_counts["start"] == 1
        # The actual owners of this journey released after the command
        # exit: the real pin owners at CLOSED, the real resident owners
        # at closed and the real held existing-only stores at closed
        # without pending.
        _assert_pins_released(pin_owners)
        _assert_residents_released(resident_owners)
        _assert_resource_stores_released(resource_owners, min_set_up=1)
        # The canonical report proof: one real staging/link
        # transaction to the test-owned report root, with the genuine
        # owned cleanup and pool retirement.
        assert witness.stage_bytes > 0
        assert witness.stage_write_attempts > 0
        assert witness.link_attempts == 1
        assert witness.cleanup_done is True
        assert witness.retired is True
        # The actual private published result on test-owned disk:
        # exactly one 0400 single-link digest-addressed final file.
        (final,) = sorted(bundle.reports.iterdir())
        st = os.lstat(str(final))
        assert stat.S_ISREG(st.st_mode)
        assert st.st_nlink == 1
        assert stat.S_IMODE(st.st_mode) == 0o400
        payload = final.read_bytes()
        identity = "sha256:" + hashlib.sha256(
            _SCHEMA.encode("ascii") + b"\n" + payload).hexdigest()
        assert final.name == "graded-" + identity[7:] + ".json"
        _assert_published_payload(payload, fx)
        # The actual selected pointer stayed the expected value: the
        # command acquired existing data without republishing.
        _assert_selection_pointer(ctx, fx["published_generation"],
                                  raw_pointer.pointer_bytes)
        # The repeated invocation asserts EXISTING with the same
        # immutable object: no new staging bytes and no second link.
        assert [(case_id, budget) for case_id, _, _, _, budget in geometry_inputs] == [
            (case_id, geometry_budget_ms) for case_id in _CASES
        ]
        first_geometry_inputs = geometry_inputs.copy()
        first_geometry_ids = geometry_ids.copy()
        geometry_inputs.clear()
        geometry_ids.clear()
        witness.new_attempt()
        code2, stdout2, stderr2 = _run_cli(
            monkeypatch, bundle.declaration_path, ctx.snapshot_id)
        assert code2 == cli.EXIT_OK
        assert geometry_inputs == first_geometry_inputs
        assert geometry_ids == first_geometry_ids
        doc2 = json.loads(stdout2)
        assert doc2 == {"outcome": "EXISTING", "durability": "DURABLE",
                        "cleanup": "CLEAN"}
        _assert_content_free(stdout2, stderr2, fx, tmp_path)
        assert list(bundle.reports.iterdir()) == [final]
        repeated_stat = final.lstat()
        assert (repeated_stat.st_dev, repeated_stat.st_ino) == (st.st_dev, st.st_ino)
        assert final.read_bytes() == payload
        assert witness.stage_write_attempts == 0
        assert witness.link_attempts == 1
        assert witness.cleanup_done is True
        assert witness.retired is True
        # The repeated invocation's real owners, whatever its exact
        # lifecycle, released to their actual post-release states.
        _assert_pins_released(pin_owners)
        _assert_residents_released(resident_owners)
        _assert_resource_stores_released(resource_owners, min_set_up=1)
        # Concrete owner-release facts after both invocations: every
        # real child of the process is closed and reaped.
        assert _live_children() == set()
        _assert_selection_pointer(ctx, fx["published_generation"],
                                  raw_pointer.pointer_bytes)


def test_named_evaluate_cli_guarded_selection_refusal(tmp_path, monkeypatch):
    fx = _build_fixture(tmp_path, monkeypatch, generation_delta=1)
    ctx, owner, bundle = fx["ctx"], fx["owner"], fx["bundle"]
    with ExitStack() as stack:
        stack.callback(_release_fixture, fx)
        raw_pointer = owner.value.pointer
        # The test-owned Plan declares the next admissible generation
        # while the actual published pointer stays unchanged.
        assert raw_pointer.generation == fx["published_generation"]
        stack.close()
        load_counts = _full_load_counter(monkeypatch)
        start_counts, resident_owners = _resident_start_counter(monkeypatch)
        body_counts, pin_owners = _acquisition_body_counter(monkeypatch)
        resource_owners = _resource_owner_retainer(monkeypatch)
        witness = publication._io_witness(str(bundle.reports))
        witness.install(monkeypatch)
        witness.new_attempt()
        code, stdout, stderr = _run_cli(
            monkeypatch, bundle.declaration_path, ctx.snapshot_id)
        # The admissible matching request reaches the real guarded
        # comparison: the real shared acquisition body runs once
        # against the unchanged actual selected pointer.
        assert body_counts["body"] == 1
        # The fixed non-success output: EXIT_ISSUES, empty stdout,
        # fixed coarse stderr.
        assert code == cli.EXIT_ISSUES
        assert stdout == b""
        first_stderr = stderr
        assert first_stderr != b""
        _assert_content_free(stdout, first_stderr, fx, tmp_path)
        # Zero protected full loads, zero resident starts and zero
        # command report files; no resident owner reached start.
        assert load_counts["full_load"] == 0
        assert start_counts["start"] == 0
        assert resident_owners == []
        assert list(bundle.reports.iterdir()) == []
        assert witness.link_attempts == 0
        assert witness.stage_bytes == 0
        # The real guarded acquisition's owners released after the
        # command exit: the pin owner at CLOSED and both held
        # existing-only stores at closed without pending.
        _assert_pins_released(pin_owners)
        _assert_resource_stores_released(resource_owners, min_set_up=1)
        # The original fixture releases are preserved and the actual
        # published pointer stayed byte-unchanged.
        assert owner.state == "CLOSED"
        _assert_selection_pointer(ctx, fx["published_generation"],
                                  raw_pointer.pointer_bytes)
        assert _live_children() == set()
        # The fixed coarse stderr is byte-identical for a second
        # refusal over the unchanged state, with zero later work.
        code2, stdout2, stderr2 = _run_cli(
            monkeypatch, bundle.declaration_path, ctx.snapshot_id)
        assert code2 == cli.EXIT_ISSUES
        assert stdout2 == b""
        assert stderr2 == first_stderr
        assert body_counts["body"] == 2
        assert load_counts["full_load"] == 0
        assert start_counts["start"] == 0
        assert resident_owners == []
        assert list(bundle.reports.iterdir()) == []
        _assert_pins_released(pin_owners)
        _assert_resource_stores_released(resource_owners, min_set_up=1)
        assert _live_children() == set()
        _assert_selection_pointer(ctx, fx["published_generation"],
                                  raw_pointer.pointer_bytes)
