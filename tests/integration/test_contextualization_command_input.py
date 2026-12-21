"""Owned integration witness: the first whole-parent command input (010).

A genuine whole-parent plan built against the owned synthetic original
and the deterministic builder is written as an exact private plan file
beside an exact private declaration file; the bounded trusted command
input loads both through the real shipped named-file reader under one
caller monotonic end, admits the minimal strict contextualize
declaration, and composes the shipped v2 whole-parent plan and JobSpec
admission with the initial whole-parent entry checks: the actual
caller's expected job identity, the one exact target, the prepare
purpose and the matching declared current policy/runtime, with the
actual admitted raw plan bytes preserved for the owning worker.

Acceptance coverage (order PAR-010-CONTEXTUALIZE-COMMAND-INPUT-A):

- the true positive selects the actual plan/job/target and returns the
  typed pre-admitted command inputs with the original absolute end
  still binding the scope (mode, config, the pinned original/bundle/
  output/journal locations, the actual stored bundle identity, the
  plan's parent-view fingerprint and the target identity, the typed
  grants and restrictions, the current declarations, the zero-or-one
  adapter allowance and the one-to-sixteen transport allowance);
- the gateway and direct modes and the typed restrictions admission
  are both admitted, and the zero adapter allowance with a positive
  transport allowance is admitted;
- the deterministic wrong job, wrong target, wrong scope declaration
  and wrong current declaration controls each refuse;
- the evaluate purpose and a v3 plan refuse at this initial
  whole-parent entry;
- the duplicate decoded key, the malformed fields, the malformed
  bundle identifier, the prefixed parent-view identifier substituted
  as the bundle, the zero transport allowance, the invalid declared
  paths and the invalid declared budgets refuse, and each invalid
  declaration leaves zero plan file observations (the later plan
  read is absent);
- the expired or invalid outer end refuses before any file work
  (zero declaration and plan reads), and the successful path reads
  the exact admission plan exactly once.

All synthetic and offline: owned private 0700 input directories,
0600 leaves, no network, no store, no journal, no transport, no
generator, no policy writer, no live models, no GPU and no model
downloads.  Whole 010 PARTIAL, representative baseline NOT_RUN.
DHA NONE.
"""

from __future__ import annotations

import json
import os
import time

import pytest

from slaif_raggedized_helper import context_command_input as cci
from slaif_raggedized_helper import jobs
from slaif_raggedized_helper import private_evaluate_input_file as input_file
from slaif_raggedized_helper import provenance_records as p
from slaif_raggedized_helper.context_job_plan import build_job_plan
from slaif_raggedized_helper.schema import fingerprint

from test_parent_request_seam_composition import (
    GRANTS_OK,
    TEMPLATE_ID,
    build_journey,
    make_builder,
)

POLICY = fingerprint(
    {"kind": "context-annotation-policy-v1", "definition": "owned-annotation-policy"}
)
POLICY_ALT = fingerprint(
    {"kind": "context-annotation-policy-v1", "definition": "owned-annotation-policy-alt"}
)
RUNTIME_DEP = fingerprint({"kind": "declared-runtime-v1", "name": "owned-runtime"})
# The owner-format stored bundle selector: the bare 64-character
# lowercase hex container ID, exactly as the derived container store
# and the verified bundle loader admit it, and distinct from the
# plan's parent view namespace.
BUNDLE_ID = fingerprint({"kind": "stored-bundle-v1", "name": "owned-bundle"})[7:]

_GRANTS_JSON = {
    "schema_version": 1,
    "corpora": ["ctx"],
    "versions": ["1"],
    "labels": ["internal", "restricted"],
}
_RESTRICTIONS_JSON = {"schema_version": 1, "corpora": None, "versions": None}


def _end(seconds: float = 10.0) -> float:
    return time.monotonic() + seconds


def _write_private(root, name: str, raw: bytes) -> str:
    """One exact private input leaf: the 0700 owned directory, 0600 leaf."""
    root.mkdir(mode=0o700, exist_ok=True)
    os.chmod(root, 0o700)
    path = root / name
    path.write_bytes(raw)
    path.chmod(0o600)
    return str(path)


def _plan(tmp_path, chunk_index):
    """One genuine whole-parent v2 prepare plan for the exact owned chunk."""
    (
        store, rev_a, rev_b, struct_a, struct_b, registry, result_a, result_b
    ) = build_journey(tmp_path)
    chunk = result_a.chunks[chunk_index]
    extraction = struct_a.dependency.extraction_id
    builder = make_builder(registry)
    built = builder.build_request(
        rev_a.revision_id, extraction, struct_a.blocks, chunk
    )
    plan = build_job_plan(built, chunk, template_id=TEMPLATE_ID, policy=POLICY)
    return store, result_a, chunk, built, plan


def _declaration_doc(*, config, paths, bundle, parent_view, target, policy,
                     runtime=None, mode="gateway", grants=None,
                     restrictions=None, adapter_allowance=1,
                     transport_allowance=2):
    if grants is None:
        grants = _GRANTS_JSON
    return {
        "schema": 1,
        "mode": mode,
        "config": config,
        "paths": paths,
        "bundle": bundle,
        "parent_view_fingerprint": parent_view,
        "target": target,
        "grants": grants,
        "restrictions": restrictions,
        "policy": policy,
        "runtime": runtime,
        "adapter_allowance": adapter_allowance,
        "transport_allowance": transport_allowance,
    }


def _declaration_bytes(doc) -> bytes:
    return json.dumps(doc, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _paths(tmp_path, plan_path):
    return {
        "original": str(tmp_path / "originals" / "a.md"),
        "bundle": str(tmp_path / "bundles" / "bundle.bin"),
        "output": str(tmp_path / "outputs"),
        "journal": str(tmp_path / "journals"),
        "plan": plan_path,
    }


def _counting_reader(monkeypatch):
    """The bounded reader seam: count the actual named reads per kind."""
    counts = {"declaration": 0, "plan": 0}
    real_read = input_file.read

    def counting(kind, path, end):
        counts[kind] = counts.get(kind, 0) + 1
        return real_read(kind, path, end)

    monkeypatch.setattr(input_file, "read", counting)
    return counts


def test_command_input_true_positive_real_reader(tmp_path):
    store, result_a, chunk, built, plan = _plan(tmp_path, 0)
    try:
        parsed = json.loads(plan.plan_bytes.decode("utf-8"))
        input_dir = tmp_path / "input"
        plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
        doc = _declaration_doc(
            config=str(tmp_path / "config" / "config.json"),
            paths=_paths(tmp_path, plan_path),
            bundle=BUNDLE_ID,
            parent_view=parsed["parent_view_fingerprint"],
            target=chunk.chunk_id,
            policy=POLICY,
        )
        decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
        end = _end()
        result = cci.load_command_input(decl_path, plan.job_id, end)
        # The typed pre-admitted command inputs.
        assert result.mode == "gateway"
        assert result.config == str(tmp_path / "config" / "config.json")
        assert result.original == str(tmp_path / "originals" / "a.md")
        assert result.bundle == str(tmp_path / "bundles" / "bundle.bin")
        assert result.output == str(tmp_path / "outputs")
        assert result.journal == str(tmp_path / "journals")
        assert result.plan_path == plan_path
        # The selected actual plan/job/target: the stored bundle
        # identity stays the separate bare container namespace, and
        # the parent-view fingerprint is the plan's parent view.
        assert result.bundle_id == BUNDLE_ID
        assert result.parent_view_fingerprint == parsed["parent_view_fingerprint"]
        assert BUNDLE_ID != result.parent_view_fingerprint
        assert result.target_identity == parsed["targets"][0]["chunk_id"] == chunk.chunk_id
        assert result.job_id == plan.job_id
        assert result.plan_bytes == plan.plan_bytes
        spec = jobs.make_spec(result.plan_bytes)
        assert spec.job_id == plan.job_id
        assert spec.purpose == "prepare"
        assert spec.inputs[0].ref == result.parent_view_fingerprint
        # The supplied typed grants and the declared current
        # declarations, the allowances, and the original absolute end
        # still binding the scope.
        assert result.grants == GRANTS_OK
        assert result.restrictions is None
        assert result.policy == POLICY
        assert result.runtime is None
        assert result.adapter_allowance == 1
        assert result.transport_allowance == 2
        assert result.end == end
    finally:
        store.close()


def test_command_input_direct_mode_typed_restrictions(tmp_path):
    store, result_a, chunk, built, plan = _plan(tmp_path, 0)
    try:
        parsed = json.loads(plan.plan_bytes.decode("utf-8"))
        input_dir = tmp_path / "input"
        plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
        doc = _declaration_doc(
            config=str(tmp_path / "config" / "config.json"),
            paths=_paths(tmp_path, plan_path),
            bundle=BUNDLE_ID,
            parent_view=parsed["parent_view_fingerprint"],
            target=chunk.chunk_id,
            policy=POLICY,
            mode="direct",
            restrictions=_RESTRICTIONS_JSON,
            adapter_allowance=0,
            transport_allowance=3,
        )
        decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
        result = cci.load_command_input(decl_path, plan.job_id, _end())
        assert result.mode == "direct"
        assert result.restrictions == p.Restrictions(
            schema_version=1, corpora=None, versions=None
        )
        assert result.adapter_allowance == 0
        assert result.transport_allowance == 3
        assert result.plan_bytes == plan.plan_bytes
        assert result.job_id == plan.job_id
    finally:
        store.close()


def test_command_input_wrong_job_refused(tmp_path):
    store, result_a, chunk, built, plan = _plan(tmp_path, 0)
    try:
        # A different genuine plan (the second owned chunk of a second
        # owned journey) carries a different exact job identity.
        journey2 = tmp_path / "journey2"
        journey2.mkdir()
        store2, _, chunk2, built2, other_plan = _plan(journey2, 1)
        try:
            assert other_plan.job_id != plan.job_id
            parsed = json.loads(plan.plan_bytes.decode("utf-8"))
            input_dir = tmp_path / "input"
            plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
            doc = _declaration_doc(
                config=str(tmp_path / "config" / "config.json"),
                paths=_paths(tmp_path, plan_path),
                bundle=BUNDLE_ID,
                parent_view=parsed["parent_view_fingerprint"],
                target=chunk.chunk_id,
                policy=POLICY,
            )
            decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
            with pytest.raises(cci.CommandInputError):
                cci.load_command_input(decl_path, other_plan.job_id, _end())
        finally:
            store2.close()
    finally:
        store.close()


def test_command_input_wrong_target_refused(tmp_path):
    store, result_a, chunk, built, plan = _plan(tmp_path, 0)
    try:
        second = result_a.chunks[1].chunk_id
        assert second != chunk.chunk_id
        parsed = json.loads(plan.plan_bytes.decode("utf-8"))
        input_dir = tmp_path / "input"
        plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
        doc = _declaration_doc(
            config=str(tmp_path / "config" / "config.json"),
            paths=_paths(tmp_path, plan_path),
            bundle=BUNDLE_ID,
            parent_view=parsed["parent_view_fingerprint"],
            target=second,
            policy=POLICY,
        )
        decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
        with pytest.raises(cci.CommandInputError):
            cci.load_command_input(decl_path, plan.job_id, _end())
    finally:
        store.close()


def test_command_input_wrong_scope_declaration_refused(tmp_path):
    store, result_a, chunk, built, plan = _plan(tmp_path, 0)
    try:
        input_dir = tmp_path / "input"
        plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
        doc = _declaration_doc(
            config=str(tmp_path / "config" / "config.json"),
            paths=_paths(tmp_path, plan_path),
            bundle=BUNDLE_ID,
            parent_view="sha256:" + "1" * 64,
            target=chunk.chunk_id,
            policy=POLICY,
        )
        decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
        with pytest.raises(cci.CommandInputError):
            cci.load_command_input(decl_path, plan.job_id, _end())
    finally:
        store.close()


def test_command_input_wrong_current_declaration_refused(tmp_path):
    store, result_a, chunk, built, plan = _plan(tmp_path, 0)
    try:
        parsed = json.loads(plan.plan_bytes.decode("utf-8"))
        input_dir = tmp_path / "input"
        plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
        # A changed current policy declaration against the bound plan.
        doc = _declaration_doc(
            config=str(tmp_path / "config" / "config.json"),
            paths=_paths(tmp_path, plan_path),
            bundle=BUNDLE_ID,
            parent_view=parsed["parent_view_fingerprint"],
            target=chunk.chunk_id,
            policy=POLICY_ALT,
        )
        decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
        with pytest.raises(cci.CommandInputError):
            cci.load_command_input(decl_path, plan.job_id, _end())
        # A declared current runtime absent from the bound plan.
        runtime_plan = build_job_plan(
            built, chunk, template_id=TEMPLATE_ID, policy=POLICY, runtime=RUNTIME_DEP
        )
        runtime_parsed = json.loads(runtime_plan.plan_bytes.decode("utf-8"))
        assert runtime_parsed["runtime"] == RUNTIME_DEP
        runtime_plan_path = _write_private(input_dir, "runtime-plan.json", runtime_plan.plan_bytes)
        doc = _declaration_doc(
            config=str(tmp_path / "config" / "config.json"),
            paths=_paths(tmp_path, runtime_plan_path),
            bundle=BUNDLE_ID,
            parent_view=runtime_parsed["parent_view_fingerprint"],
            target=runtime_parsed["targets"][0]["chunk_id"],
            policy=POLICY,
            runtime=None,
        )
        decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
        with pytest.raises(cci.CommandInputError):
            cci.load_command_input(decl_path, runtime_plan.job_id, _end())
    finally:
        store.close()


def test_command_input_evaluate_purpose_refused(tmp_path):
    store, result_a, chunk, built, plan = _plan(tmp_path, 0)
    try:
        # The same bound plan declared for the evaluate purpose: a
        # valid v2 JobSpec that this initial whole-parent entry
        # (prepare only) refuses.
        evaluate_plan = build_job_plan(
            built, chunk, template_id=TEMPLATE_ID, policy=POLICY, purpose="evaluate"
        )
        spec = jobs.make_spec(evaluate_plan.plan_bytes)
        assert spec.purpose == "evaluate"
        parsed = json.loads(evaluate_plan.plan_bytes.decode("utf-8"))
        input_dir = tmp_path / "input"
        plan_path = _write_private(input_dir, "plan.json", evaluate_plan.plan_bytes)
        doc = _declaration_doc(
            config=str(tmp_path / "config" / "config.json"),
            paths=_paths(tmp_path, plan_path),
            bundle=BUNDLE_ID,
            parent_view=parsed["parent_view_fingerprint"],
            target=parsed["targets"][0]["chunk_id"],
            policy=POLICY,
        )
        decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
        with pytest.raises(cci.CommandInputError):
            cci.load_command_input(decl_path, evaluate_plan.job_id, _end())
    finally:
        store.close()


def test_command_input_v3_plan_refused(tmp_path):
    store, result_a, chunk, built, plan = _plan(tmp_path, 0)
    try:
        parsed = json.loads(plan.plan_bytes.decode("utf-8"))
        assert parsed["format"] == "annotation-job-plan-v2"
        parsed["format"] = "annotation-job-plan-v3"
        v3 = json.dumps(parsed, sort_keys=True, separators=(",", ":")).encode("utf-8")
        input_dir = tmp_path / "input"
        plan_path = _write_private(input_dir, "plan.json", v3)
        doc = _declaration_doc(
            config=str(tmp_path / "config" / "config.json"),
            paths=_paths(tmp_path, plan_path),
            bundle=BUNDLE_ID,
            parent_view=parsed["parent_view_fingerprint"],
            target=chunk.chunk_id,
            policy=POLICY,
        )
        decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
        with pytest.raises(cci.CommandInputError):
            cci.load_command_input(decl_path, plan.job_id, _end())
    finally:
        store.close()


def test_command_input_invalid_declaration_inputs_no_plan_read(tmp_path, monkeypatch):
    counts = _counting_reader(monkeypatch)
    store, result_a, chunk, built, plan = _plan(tmp_path, 0)
    try:
        parsed = json.loads(plan.plan_bytes.decode("utf-8"))
        input_dir = tmp_path / "input"
        plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)

        def base_doc(**overrides):
            doc = _declaration_doc(
                config=str(tmp_path / "config" / "config.json"),
                paths=_paths(tmp_path, plan_path),
                bundle=BUNDLE_ID,
                parent_view=parsed["parent_view_fingerprint"],
                target=chunk.chunk_id,
                policy=POLICY,
            )
            doc.update(overrides)
            return doc

        # (label, declaration bytes) - every case is an ordinary
        # declaration refusal, and none may reach the plan read.
        cases = [
            (
                "duplicate decoded key",
                _declaration_bytes(base_doc()).replace(
                    b'"schema":1,', b'"schema":1,"schema":1,', 1
                ),
            ),
            ("schema two", _declaration_bytes(base_doc(schema=2))),
            ("mode cloud", _declaration_bytes(base_doc(mode="cloud"))),
            ("extra top-level key", _declaration_bytes(dict(base_doc(), extra=1))),
            (
                "missing key",
                _declaration_bytes(
                    {k: v for k, v in base_doc().items() if k != "runtime"}
                ),
            ),
            ("relative config path", _declaration_bytes(base_doc(config="config.json"))),
            (
                "dotdot plan path",
                _declaration_bytes(
                    base_doc(paths={**_paths(tmp_path, plan_path), "plan": "/tmp/../x"})
                ),
            ),
            ("malformed bundle", _declaration_bytes(base_doc(bundle="ZZ" * 32))),
            (
                "prefixed parent view as bundle",
                _declaration_bytes(base_doc(bundle=parsed["parent_view_fingerprint"])),
            ),
            (
                "missing parent view",
                _declaration_bytes(
                    {
                        k: v
                        for k, v in base_doc().items()
                        if k != "parent_view_fingerprint"
                    }
                ),
            ),
            ("zero transport", _declaration_bytes(base_doc(transport_allowance=0))),
            ("adapter allowance two", _declaration_bytes(base_doc(adapter_allowance=2))),
            (
                "adapter allowance negative",
                _declaration_bytes(base_doc(adapter_allowance=-1)),
            ),
            (
                "adapter allowance string",
                _declaration_bytes(base_doc(adapter_allowance="1")),
            ),
            (
                "adapter allowance boolean",
                _declaration_bytes(base_doc(adapter_allowance=True)),
            ),
            (
                "transport allowance negative",
                _declaration_bytes(base_doc(transport_allowance=-1)),
            ),
            (
                "transport allowance above cap",
                _declaration_bytes(base_doc(transport_allowance=17)),
            ),
            (
                "transport allowance string",
                _declaration_bytes(base_doc(transport_allowance="2")),
            ),
            (
                "transport allowance boolean",
                _declaration_bytes(base_doc(transport_allowance=True)),
            ),
            (
                "invalid grants record",
                _declaration_bytes(base_doc(grants={**_GRANTS_JSON, "schema_version": 2})),
            ),
            (
                "seventeen digit integer",
                _declaration_bytes(base_doc()).replace(
                    b'"transport_allowance":2', b'"transport_allowance":12345678901234567'
                ),
            ),
            (
                "float token",
                _declaration_bytes(base_doc()).replace(
                    b'"adapter_allowance":1,', b'"adapter_allowance":1.0,', 1
                ),
            ),
            (
                "nonstandard constant",
                _declaration_bytes(base_doc()).replace(
                    b'"restrictions":null', b'"restrictions":NaN', 1
                ),
            ),
        ]
        for label, raw in cases:
            decl_path = _write_private(input_dir, "declaration.json", raw)
            with pytest.raises(cci.CommandInputError):
                cci.load_command_input(decl_path, plan.job_id, _end())
        # Each invalid declaration was read exactly once through the
        # real reader; the later plan read is absent in every case.
        assert counts["declaration"] == len(cases)
        assert counts["plan"] == 0
    finally:
        store.close()


def test_command_input_expired_and_invalid_end_before_file_work(tmp_path, monkeypatch):
    counts = _counting_reader(monkeypatch)
    store, result_a, chunk, built, plan = _plan(tmp_path, 0)
    try:
        parsed = json.loads(plan.plan_bytes.decode("utf-8"))
        input_dir = tmp_path / "input"
        plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
        doc = _declaration_doc(
            config=str(tmp_path / "config" / "config.json"),
            paths=_paths(tmp_path, plan_path),
            bundle=BUNDLE_ID,
            parent_view=parsed["parent_view_fingerprint"],
            target=chunk.chunk_id,
            policy=POLICY,
        )
        decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
        # The expired outer end: refused before any file work.
        with pytest.raises(cci.CommandInputError):
            cci.load_command_input(decl_path, plan.job_id, time.monotonic() - 0.5)
        # The remaining window beyond the reader's 30 seconds: refused
        # before any file work.
        with pytest.raises(cci.CommandInputError):
            cci.load_command_input(decl_path, plan.job_id, time.monotonic() + 40.0)
        # The invalid end types: refused before any file work.
        for bad_end in (5, True, "x", float("inf")):
            with pytest.raises(cci.CommandInputError):
                cci.load_command_input(decl_path, plan.job_id, bad_end)
        assert counts == {"declaration": 0, "plan": 0}
    finally:
        store.close()


def test_command_input_single_plan_read_on_success(tmp_path, monkeypatch):
    counts = _counting_reader(monkeypatch)
    store, result_a, chunk, built, plan = _plan(tmp_path, 0)
    try:
        parsed = json.loads(plan.plan_bytes.decode("utf-8"))
        input_dir = tmp_path / "input"
        plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
        doc = _declaration_doc(
            config=str(tmp_path / "config" / "config.json"),
            paths=_paths(tmp_path, plan_path),
            bundle=BUNDLE_ID,
            parent_view=parsed["parent_view_fingerprint"],
            target=chunk.chunk_id,
            policy=POLICY,
        )
        decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
        result = cci.load_command_input(decl_path, plan.job_id, _end())
        assert result.job_id == plan.job_id
        assert result.plan_bytes == plan.plan_bytes
        # The exact admission plan is read exactly once, through the
        # same caller end as the declaration.
        assert counts == {"declaration": 1, "plan": 1}
    finally:
        store.close()
