"""Owned integration witness: the explicit section command input (010).

A genuine v3 section plan built from the frozen default-cap
feasibility fixture (the real stored 87,308-byte original, the
exactly verified published bundle of 20 chunks, the one target chunk
carrying the explicit warmup reference, the genuine structural
overflow at the 65,536-byte default parent cap and the exact
admitted 12,392-byte section serialization within the 32,768-byte
default section cap) is written as an exact private plan file beside
an exact private schema 2 declaration file; the bounded trusted
section command input loads both through the real shipped named-file
reader under one caller monotonic end, admits the exact schema 2
declaration carrying the section_plus_references construction and
the section-view fingerprint, and composes the shipped v3 section
plan and JobSpec admission with the initial section entry checks:
the actual caller's expected job identity, the one exact target, the
prepare purpose and the matching declared current policy/runtime,
with the exact admitted raw v3 plan bytes preserved for the separate
v3 builder or command.

Acceptance coverage (order PAR-010-SECTION-COMMAND-INPUT-A):

- the true positive selects the actual section plan/job/target and
  returns the typed pre-admitted section command inputs with the
  original absolute end still binding the scope (mode, config, the
  pinned locations, the actual stored bundle identity kept separate
  from the prefixed section view, the target identity, the typed
  grants and restrictions, the current declarations, the
  zero-or-one adapter allowance and the one-to-sixteen transport
  allowance), with the JobSpec binding the section view, the
  revision, the extraction and the explicit section mode, and no new
  owned descriptors;
- the direct mode and the typed restrictions admission are admitted;
- the exact v2/v3 cross refusals: a genuine v2 whole-parent plan
  refuses at the section entry and the genuine v3 section plan
  refuses at the whole-parent entry; the exact schema 1 declaration
  refuses at the section entry and the exact schema 2 declaration at
  the whole-parent entry, with no fallback across construction
  versions;
- the duplicate decoded key, the malformed fields, the wrong
  construction, the missing or parent-view-substituted section view,
  the malformed bundle identifier, the prefixed section-view
  identifier substituted as the bundle, the zero transport
  allowance, the invalid declared paths and the invalid declared
  budgets refuse, and each invalid declaration leaves zero plan file
  observations;
- the wrong view, wrong job, wrong target, evaluate purpose and
  mismatched current policy/runtime declarations each refuse;
- the expired or invalid outer end refuses before any file work, the
  late plan phase and the late final observation refuse with the one
  fixed ordinary refusal, and the successful path reads the exact
  plan exactly once;
- the actual first non-ordinary interruption keeps its identity and
  ordinary reader faults keep the fixed ordinary refusal.

All synthetic and offline: owned private 0700 input directories,
0600 leaves, no network, no store mutation, no journal, no
transport, no generator, no policy writer, no live models, no GPU
and no model downloads.  The fixture-generated plan is not a trusted
source authorization: actual reconstruction and current ownership
remain the verified bundle and owning worker's responsibility.
Whole 010 PARTIAL, representative baseline NOT_RUN.  DHA NONE.
"""

from __future__ import annotations

import json
import os
import time
from unittest.mock import patch

import pytest

from slaif_raggedized_helper import context_command_input as cci
from slaif_raggedized_helper import context_generation as gen
from slaif_raggedized_helper import jobs
from slaif_raggedized_helper import private_evaluate_input_file as input_file
from slaif_raggedized_helper import provenance_records as p
from slaif_raggedized_helper.context_bundle_inputs import verified_bundle_inputs
from slaif_raggedized_helper.context_job_plan import (
    build_job_plan,
    build_section_job_plan,
)
from slaif_raggedized_helper.schema import fingerprint

import test_contextualization_bundle_inputs as bundle
from test_contextualization_owned_reuse import MODEL_ROUTE, POLICY
from test_contextualization_section_request import DOC_REQ
from test_parent_request_seam_composition import (
    TEMPLATE_ID,
    build_journey,
    make_builder,
)

POLICY_ALT = fingerprint(
    {"kind": "context-annotation-policy-v1", "definition": "owned-annotation-policy-alt"}
)
RUNTIME_DEP = fingerprint({"kind": "declared-runtime-v1", "name": "owned-runtime"})
_MODE_FP = fingerprint(
    {"kind": "annotation-job-section-mode-v1", "mode": "section_plus_references"}
)
# The granted scope of the frozen feasibility fixture (typed).
_GRANTS_JSON = {
    "schema_version": 1,
    "corpora": ["fixture"],
    "versions": ["v1"],
    "labels": ["typed"],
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


def _split_fixture_paragraph(line: str) -> str:
    words = line.split()
    if len(words) <= 400:
        return line
    return "\n\n".join(
        " ".join(words[index:index + 400]).rstrip(".") + "."
        for index in range(0, len(words), 400)
    )


def _section_journey(tmp_path):
    """The frozen genuine default-cap section fixture.

    The real stored original, the exactly verified published bundle
    and the one target chunk carrying the explicit warmup reference;
    the default parent cap (65,536 bytes) overflows for real and the
    adapted builder returns the genuine section request within the
    32,768-byte default section cap.
    """
    root = tmp_path / "owned-bounded-paragraphs"
    root.mkdir(mode=0o700)
    source = "\n".join(_split_fixture_paragraph(line) for line in DOC_REQ.split("\n"))
    with patch.object(bundle, "RAW", source):
        (
            original,
            derived,
            bundle_id,
            revision,
            extraction,
            created,
        ) = bundle.fixture(root)
    assert len(source.encode("utf-8")) > gen.DEFAULT_MAX_PARENT_BYTES
    candidates = [chunk for chunk in created.chunks if "warmup pre-step" in chunk.text]
    assert len(candidates) == 1
    target = candidates[0]
    with verified_bundle_inputs(
        original,
        derived,
        bundle_id,
        target.chunk_id,
        grants=bundle.GRANTS_OK,
        restrictions=None,
        end=time.monotonic() + 25.0,
    ) as inputs:
        builder = gen.ParentRequestBuilder(
            inputs.registry,
            grants=inputs.grants,
            restrictions=inputs.restrictions,
            model=MODEL_ROUTE,
            template_id=gen.ANNOTATION_TEMPLATE_ID_V1,
            instruction=gen.ANNOTATION_INSTRUCTION_V1,
            sampling=gen.Sampling(temperature=0.1),
            deadline_seconds=20.0,
        )
        try:
            builder.build_request(
                revision.revision_id,
                extraction.dependency.extraction_id,
                inputs.blocks,
                inputs.target,
            )
        except gen.ContextualizationError as error:
            assert str(error) == "parent budget exceeded"
        else:
            raise AssertionError("Expected genuine default structural overflow")
        built = builder.build_adapted_request(
            inputs.revision,
            revision.revision_id,
            extraction.dependency.extraction_id,
            inputs.blocks,
            inputs.target,
        )
        assert type(built) is gen.SectionAnnotationRequest
        assert built.section.serialization_bytes <= gen.DEFAULT_MAX_SECTION_BYTES
    return bundle_id, revision, extraction, created, target, built


def _section_plan(tmp_path, *, policy=POLICY, runtime=None, purpose="prepare"):
    bundle_id, revision, extraction, created, target, built = _section_journey(tmp_path)
    plan = build_section_job_plan(
        built,
        target,
        template_id=gen.ANNOTATION_TEMPLATE_ID_V1,
        policy=policy,
        runtime=runtime,
        purpose=purpose,
    )
    return bundle_id, revision, extraction, created, target, plan


def _declaration_doc(*, config, paths, bundle, section_view, target, policy,
                     runtime=None, mode="gateway",
                     construction="section_plus_references",
                     grants=None, restrictions=None, adapter_allowance=1,
                     transport_allowance=2):
    if grants is None:
        grants = _GRANTS_JSON
    return {
        "schema": 2,
        "mode": mode,
        "construction": construction,
        "config": config,
        "paths": paths,
        "bundle": bundle,
        "section_view_fingerprint": section_view,
        "target": target,
        "grants": grants,
        "restrictions": restrictions,
        "policy": policy,
        "runtime": runtime,
        "adapter_allowance": adapter_allowance,
        "transport_allowance": transport_allowance,
    }


def _v1_declaration_doc(*, config, paths, bundle, parent_view, target, policy,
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


class _Control(BaseException):
    pass


def test_section_command_input_true_positive_real_reader(tmp_path):
    bundle_id, revision, extraction, created, target, plan = _section_plan(tmp_path)
    parsed = json.loads(plan.plan_bytes.decode("utf-8"))
    assert parsed["format"] == "annotation-job-plan-v3"
    assert parsed["mode"] == "section_plus_references"
    input_dir = tmp_path / "input"
    plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
    doc = _declaration_doc(
        config=str(tmp_path / "config" / "config.json"),
        paths=_paths(tmp_path, plan_path),
        bundle=bundle_id,
        section_view=parsed["section_view_fingerprint"],
        target=target.chunk_id,
        policy=POLICY,
    )
    decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
    end = _end()
    baseline = bundle.fd_count()
    result = cci.load_section_command_input(decl_path, plan.job_id, end)
    # The typed pre-admitted section command inputs.
    assert type(result) is cci.SectionCommandInput
    assert result.mode == "gateway"
    assert result.config == str(tmp_path / "config" / "config.json")
    assert result.original == str(tmp_path / "originals" / "a.md")
    assert result.bundle == str(tmp_path / "bundles" / "bundle.bin")
    assert result.output == str(tmp_path / "outputs")
    assert result.journal == str(tmp_path / "journals")
    assert result.plan_path == plan_path
    # The actual stored bundle identity stays the separate bare
    # container namespace; the section view is the prefixed section
    # view namespace, never a parent view field.
    assert result.bundle_id == bundle_id
    assert result.section_view_fingerprint == parsed["section_view_fingerprint"]
    assert result.bundle_id != result.section_view_fingerprint
    assert result.section_view_fingerprint.startswith("sha256:")
    assert result.target_identity == parsed["targets"][0]["chunk_id"] == target.chunk_id
    assert result.job_id == plan.job_id
    assert result.plan_bytes == plan.plan_bytes
    # The JobSpec binds the section view, the revision, the extraction
    # and the explicit section mode into the job identity.
    spec = jobs.make_section_spec(result.plan_bytes)
    assert spec.job_id == plan.job_id
    assert spec.purpose == "prepare"
    assert spec.inputs[0].ref == result.section_view_fingerprint
    assert spec.inputs[1].ref == revision.revision_id
    assert spec.inputs[2].ref == extraction.dependency.extraction_id
    assert spec.inputs[3].ref == _MODE_FP
    # The supplied typed grants and the declared current
    # declarations, the allowances, and the original absolute end
    # still binding the scope; no new owned descriptors remain.
    assert result.grants == bundle.GRANTS_OK
    assert result.restrictions is None
    assert result.policy == POLICY
    assert result.runtime is None
    assert result.adapter_allowance == 1
    assert result.transport_allowance == 2
    assert result.end == end
    assert bundle.fd_count() == baseline


def test_section_command_input_direct_mode_typed_restrictions(tmp_path):
    bundle_id, _revision, _extraction, _created, target, plan = _section_plan(tmp_path)
    parsed = json.loads(plan.plan_bytes.decode("utf-8"))
    input_dir = tmp_path / "input"
    plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
    doc = _declaration_doc(
        config=str(tmp_path / "config" / "config.json"),
        paths=_paths(tmp_path, plan_path),
        bundle=bundle_id,
        section_view=parsed["section_view_fingerprint"],
        target=target.chunk_id,
        policy=POLICY,
        mode="direct",
        restrictions=_RESTRICTIONS_JSON,
        adapter_allowance=0,
        transport_allowance=3,
    )
    decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
    result = cci.load_section_command_input(decl_path, plan.job_id, _end())
    assert result.mode == "direct"
    assert result.restrictions == p.Restrictions(
        schema_version=1, corpora=None, versions=None
    )
    assert result.adapter_allowance == 0
    assert result.transport_allowance == 3
    assert result.plan_bytes == plan.plan_bytes
    assert result.job_id == plan.job_id


def test_section_command_input_v2_v3_cross_refusals(tmp_path):
    # Direction one: a genuine v2 whole-parent plan refuses at the
    # explicit section entry.
    bundle_id, _revision, _extraction, _created, target, plan = _section_plan(tmp_path)
    parsed = json.loads(plan.plan_bytes.decode("utf-8"))
    journey = tmp_path / "journey"
    journey.mkdir()
    store, rev_a, _rev_b, struct_a, _struct_b, registry, result_a, _result_b = (
        build_journey(journey)
    )
    try:
        v2_chunk = result_a.chunks[0]
        v2_built = make_builder(registry).build_request(
            rev_a.revision_id, struct_a.dependency.extraction_id,
            struct_a.blocks, v2_chunk,
        )
        v2_plan = build_job_plan(v2_built, v2_chunk, template_id=TEMPLATE_ID, policy=POLICY)
        # A genuine admitted v2 plan: valid at its own entry.
        assert jobs.make_spec(v2_plan.plan_bytes).job_id == v2_plan.job_id
        assert v2_plan.job_id != plan.job_id
        input_dir = tmp_path / "input"
        v2_plan_path = _write_private(input_dir, "v2-plan.json", v2_plan.plan_bytes)
        doc = _declaration_doc(
            config=str(tmp_path / "config" / "config.json"),
            paths=_paths(tmp_path, v2_plan_path),
            bundle=bundle_id,
            section_view=parsed["section_view_fingerprint"],
            target=v2_chunk.chunk_id,
            policy=POLICY,
        )
        decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
        with pytest.raises(cci.CommandInputError):
            cci.load_section_command_input(decl_path, v2_plan.job_id, _end())
    finally:
        store.close()
    # Direction two: the genuine v3 section plan refuses at the
    # established whole-parent entry.
    input_dir2 = tmp_path / "input-v2"
    v3_plan_path = _write_private(input_dir2, "plan.json", plan.plan_bytes)
    v1_doc = _v1_declaration_doc(
        config=str(tmp_path / "config" / "config.json"),
        paths=_paths(tmp_path, v3_plan_path),
        bundle=bundle_id,
        parent_view=parsed["section_view_fingerprint"],
        target=target.chunk_id,
        policy=POLICY,
    )
    v1_decl_path = _write_private(input_dir2, "declaration.json", _declaration_bytes(v1_doc))
    with pytest.raises(cci.CommandInputError):
        cci.load_command_input(v1_decl_path, plan.job_id, _end())


def test_section_command_input_declaration_version_cross_refusals(tmp_path, monkeypatch):
    counts = _counting_reader(monkeypatch)
    bundle_id, _revision, _extraction, _created, target, plan = _section_plan(tmp_path)
    parsed = json.loads(plan.plan_bytes.decode("utf-8"))
    input_dir = tmp_path / "input"
    plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
    config = str(tmp_path / "config" / "config.json")
    paths = _paths(tmp_path, plan_path)
    # The exact schema 1 declaration refuses at the section entry.
    v1_doc = _v1_declaration_doc(
        config=config,
        paths=paths,
        bundle=bundle_id,
        parent_view=parsed["section_view_fingerprint"],
        target=target.chunk_id,
        policy=POLICY,
    )
    v1_decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(v1_doc))
    with pytest.raises(cci.CommandInputError):
        cci.load_section_command_input(v1_decl_path, plan.job_id, _end())
    # The exact schema 2 declaration refuses at the whole-parent entry.
    v2_doc = _declaration_doc(
        config=config,
        paths=paths,
        bundle=bundle_id,
        section_view=parsed["section_view_fingerprint"],
        target=target.chunk_id,
        policy=POLICY,
    )
    v2_decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(v2_doc))
    with pytest.raises(cci.CommandInputError):
        cci.load_command_input(v2_decl_path, plan.job_id, _end())
    # No construction-version fallback: each invalid declaration was
    # read exactly once; the later plan read is absent in both cases.
    assert counts == {"declaration": 2, "plan": 0}


def test_section_command_input_malformed_declaration_no_plan_read(tmp_path, monkeypatch):
    counts = _counting_reader(monkeypatch)
    bundle_id, _revision, _extraction, _created, target, plan = _section_plan(tmp_path)
    parsed = json.loads(plan.plan_bytes.decode("utf-8"))
    input_dir = tmp_path / "input"
    plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
    config = str(tmp_path / "config" / "config.json")
    paths = _paths(tmp_path, plan_path)

    def base_doc(**overrides):
        doc = _declaration_doc(
            config=config,
            paths=paths,
            bundle=bundle_id,
            section_view=parsed["section_view_fingerprint"],
            target=target.chunk_id,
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
                b'"schema":2,', b'"schema":2,"schema":2,', 1
            ),
        ),
        ("schema one", _declaration_bytes(base_doc(schema=1))),
        ("schema three", _declaration_bytes(base_doc(schema=3))),
        (
            "missing construction",
            _declaration_bytes(
                {k: v for k, v in base_doc().items() if k != "construction"}
            ),
        ),
        (
            "wrong construction",
            _declaration_bytes(base_doc(construction="whole_parent")),
        ),
        ("extra top-level key", _declaration_bytes(dict(base_doc(), extra=1))),
        (
            "missing key",
            _declaration_bytes(
                {k: v for k, v in base_doc().items() if k != "runtime"}
            ),
        ),
        ("mode cloud", _declaration_bytes(base_doc(mode="cloud"))),
        ("relative config path", _declaration_bytes(base_doc(config="config.json"))),
        (
            "dotdot plan path",
            _declaration_bytes(base_doc(paths={**paths, "plan": "/tmp/../x"})),
        ),
        ("malformed bundle", _declaration_bytes(base_doc(bundle="ZZ" * 32))),
        (
            "prefixed section view as bundle",
            _declaration_bytes(base_doc(bundle=parsed["section_view_fingerprint"])),
        ),
        (
            "missing section view",
            _declaration_bytes(
                {k: v for k, v in base_doc().items() if k != "section_view_fingerprint"}
            ),
        ),
        (
            "parent view field instead of section view",
            _declaration_bytes(
                {
                    k: v
                    for k, v in base_doc().items()
                    if k != "section_view_fingerprint"
                }
                | {"parent_view_fingerprint": parsed["section_view_fingerprint"]}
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
            cci.load_section_command_input(decl_path, plan.job_id, _end())
    # Each invalid declaration was read exactly once through the
    # real reader; the later plan read is absent in every case.
    assert counts["declaration"] == len(cases)
    assert counts["plan"] == 0


def test_section_command_input_wrong_view_refused(tmp_path):
    bundle_id, _revision, _extraction, _created, target, plan = _section_plan(tmp_path)
    input_dir = tmp_path / "input"
    plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
    doc = _declaration_doc(
        config=str(tmp_path / "config" / "config.json"),
        paths=_paths(tmp_path, plan_path),
        bundle=bundle_id,
        section_view="sha256:" + "2" * 64,
        target=target.chunk_id,
        policy=POLICY,
    )
    decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
    with pytest.raises(cci.CommandInputError):
        cci.load_section_command_input(decl_path, plan.job_id, _end())


def test_section_command_input_wrong_job_refused(tmp_path):
    # One genuine journey, two genuine distinct section jobs: the
    # bound plan and a real second plan under a different current
    # policy.
    bundle_id, _revision, _extraction, _created, target, built = _section_journey(tmp_path)
    plan = build_section_job_plan(
        built, target, template_id=gen.ANNOTATION_TEMPLATE_ID_V1, policy=POLICY
    )
    other = build_section_job_plan(
        built, target, template_id=gen.ANNOTATION_TEMPLATE_ID_V1, policy=POLICY_ALT
    )
    assert other.job_id != plan.job_id
    parsed = json.loads(plan.plan_bytes.decode("utf-8"))
    input_dir = tmp_path / "input"
    plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
    doc = _declaration_doc(
        config=str(tmp_path / "config" / "config.json"),
        paths=_paths(tmp_path, plan_path),
        bundle=bundle_id,
        section_view=parsed["section_view_fingerprint"],
        target=target.chunk_id,
        policy=POLICY,
    )
    decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
    with pytest.raises(cci.CommandInputError):
        cci.load_section_command_input(decl_path, other.job_id, _end())


def test_section_command_input_wrong_target_refused(tmp_path):
    bundle_id, _revision, _extraction, created, target, plan = _section_plan(tmp_path)
    other_chunk = next(c for c in created.chunks if c.chunk_id != target.chunk_id)
    assert other_chunk.chunk_id != target.chunk_id
    parsed = json.loads(plan.plan_bytes.decode("utf-8"))
    input_dir = tmp_path / "input"
    plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
    doc = _declaration_doc(
        config=str(tmp_path / "config" / "config.json"),
        paths=_paths(tmp_path, plan_path),
        bundle=bundle_id,
        section_view=parsed["section_view_fingerprint"],
        target=other_chunk.chunk_id,
        policy=POLICY,
    )
    decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
    with pytest.raises(cci.CommandInputError):
        cci.load_section_command_input(decl_path, plan.job_id, _end())


def test_section_command_input_evaluate_purpose_refused(tmp_path):
    bundle_id, _revision, _extraction, _created, target, built = _section_journey(tmp_path)
    # The same bound plan declared for the evaluate purpose: a valid
    # v3 JobSpec that this initial section entry (prepare only)
    # refuses.
    evaluate_plan = build_section_job_plan(
        built,
        target,
        template_id=gen.ANNOTATION_TEMPLATE_ID_V1,
        policy=POLICY,
        purpose="evaluate",
    )
    spec = jobs.make_section_spec(evaluate_plan.plan_bytes)
    assert spec.purpose == "evaluate"
    parsed = json.loads(evaluate_plan.plan_bytes.decode("utf-8"))
    input_dir = tmp_path / "input"
    plan_path = _write_private(input_dir, "plan.json", evaluate_plan.plan_bytes)
    doc = _declaration_doc(
        config=str(tmp_path / "config" / "config.json"),
        paths=_paths(tmp_path, plan_path),
        bundle=bundle_id,
        section_view=parsed["section_view_fingerprint"],
        target=target.chunk_id,
        policy=POLICY,
    )
    decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
    with pytest.raises(cci.CommandInputError):
        cci.load_section_command_input(decl_path, evaluate_plan.job_id, _end())


def test_section_command_input_wrong_current_declaration_refused(tmp_path):
    bundle_id, _revision, _extraction, _created, target, built = _section_journey(tmp_path)
    input_dir = tmp_path / "input"
    # A changed current policy declaration against the bound plan.
    plan = build_section_job_plan(
        built, target, template_id=gen.ANNOTATION_TEMPLATE_ID_V1, policy=POLICY
    )
    parsed = json.loads(plan.plan_bytes.decode("utf-8"))
    plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
    doc = _declaration_doc(
        config=str(tmp_path / "config" / "config.json"),
        paths=_paths(tmp_path, plan_path),
        bundle=bundle_id,
        section_view=parsed["section_view_fingerprint"],
        target=target.chunk_id,
        policy=POLICY_ALT,
    )
    decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
    with pytest.raises(cci.CommandInputError):
        cci.load_section_command_input(decl_path, plan.job_id, _end())
    # A declared current runtime absent from the bound plan.
    runtime_plan = build_section_job_plan(
        built,
        target,
        template_id=gen.ANNOTATION_TEMPLATE_ID_V1,
        policy=POLICY,
        runtime=RUNTIME_DEP,
    )
    runtime_parsed = json.loads(runtime_plan.plan_bytes.decode("utf-8"))
    assert runtime_parsed["runtime"] == RUNTIME_DEP
    runtime_plan_path = _write_private(input_dir, "runtime-plan.json", runtime_plan.plan_bytes)
    doc = _declaration_doc(
        config=str(tmp_path / "config" / "config.json"),
        paths=_paths(tmp_path, runtime_plan_path),
        bundle=bundle_id,
        section_view=runtime_parsed["section_view_fingerprint"],
        target=runtime_parsed["targets"][0]["chunk_id"],
        policy=POLICY,
        runtime=None,
    )
    decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
    with pytest.raises(cci.CommandInputError):
        cci.load_section_command_input(decl_path, runtime_plan.job_id, _end())


def test_section_command_input_expired_and_invalid_end_before_file_work(tmp_path, monkeypatch):
    counts = _counting_reader(monkeypatch)
    bundle_id, _revision, _extraction, _created, target, plan = _section_plan(tmp_path)
    parsed = json.loads(plan.plan_bytes.decode("utf-8"))
    input_dir = tmp_path / "input"
    plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
    doc = _declaration_doc(
        config=str(tmp_path / "config" / "config.json"),
        paths=_paths(tmp_path, plan_path),
        bundle=bundle_id,
        section_view=parsed["section_view_fingerprint"],
        target=target.chunk_id,
        policy=POLICY,
    )
    decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
    # The expired outer end: refused before any file work.
    with pytest.raises(cci.CommandInputError):
        cci.load_section_command_input(decl_path, plan.job_id, time.monotonic() - 0.5)
    # The remaining window beyond the reader's 30 seconds: refused
    # before any file work.
    with pytest.raises(cci.CommandInputError):
        cci.load_section_command_input(decl_path, plan.job_id, time.monotonic() + 40.0)
    # The invalid end types: refused before any file work.
    for bad_end in (5, True, "x", float("inf")):
        with pytest.raises(cci.CommandInputError):
            cci.load_section_command_input(decl_path, plan.job_id, bad_end)
    assert counts == {"declaration": 0, "plan": 0}


def test_section_command_input_late_input_refused(tmp_path, monkeypatch):
    bundle_id, _revision, _extraction, _created, target, plan = _section_plan(tmp_path)
    parsed = json.loads(plan.plan_bytes.decode("utf-8"))
    input_dir = tmp_path / "input"
    plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
    doc = _declaration_doc(
        config=str(tmp_path / "config" / "config.json"),
        paths=_paths(tmp_path, plan_path),
        bundle=bundle_id,
        section_view=parsed["section_view_fingerprint"],
        target=target.chunk_id,
        policy=POLICY,
    )
    decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
    real_read = input_file.read
    state = {"t": time.monotonic()}

    def fake_monotonic():
        return state["t"]

    monkeypatch.setattr(time, "monotonic", fake_monotonic)

    # Late plan phase: the reader work after the declaration crosses
    # the original end and refuses with the fixed ordinary refusal;
    # the plan payload is never observed.
    counts = {"declaration": 0, "plan": 0}

    def late_declaration(kind, path, end):
        result = real_read(kind, path, end)
        if kind == "declaration":
            state["t"] += 11.0
        counts[kind] = counts.get(kind, 0) + 1
        return result

    monkeypatch.setattr(input_file, "read", late_declaration)
    with pytest.raises(cci.CommandInputError):
        cci.load_section_command_input(decl_path, plan.job_id, state["t"] + 10.0)
    assert counts == {"declaration": 1, "plan": 0}

    # Late final: both reads complete under the end, but the original
    # end is crossed before the terminal observation; the fixed
    # ordinary refusal holds and no usable result is returned.
    counts = {"declaration": 0, "plan": 0}

    def late_plan(kind, path, end):
        result = real_read(kind, path, end)
        if kind == "plan":
            state["t"] += 11.0
        counts[kind] = counts.get(kind, 0) + 1
        return result

    monkeypatch.setattr(input_file, "read", late_plan)
    with pytest.raises(cci.CommandInputError):
        cci.load_section_command_input(decl_path, plan.job_id, state["t"] + 10.0)
    assert counts == {"declaration": 1, "plan": 1}


def test_section_command_input_interruption_identity(tmp_path, monkeypatch):
    bundle_id, _revision, _extraction, _created, target, plan = _section_plan(tmp_path)
    parsed = json.loads(plan.plan_bytes.decode("utf-8"))
    input_dir = tmp_path / "input"
    plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
    doc = _declaration_doc(
        config=str(tmp_path / "config" / "config.json"),
        paths=_paths(tmp_path, plan_path),
        bundle=bundle_id,
        section_view=parsed["section_view_fingerprint"],
        target=target.chunk_id,
        policy=POLICY,
    )
    decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
    real_read = input_file.read
    marker = _Control()
    state = {"raised": False}

    def interrupting(kind, path, end):
        if kind == "plan" and not state["raised"]:
            state["raised"] = True
            raise marker
        return real_read(kind, path, end)

    monkeypatch.setattr(input_file, "read", interrupting)
    with pytest.raises(_Control) as exc:
        cci.load_section_command_input(decl_path, plan.job_id, _end())
    assert exc.value is marker
    # An ordinary reader fault keeps the fixed ordinary refusal.
    state["raised"] = False

    def ordinary_fault(kind, path, end):
        if kind == "plan" and not state["raised"]:
            state["raised"] = True
            raise ValueError("reader ordinary")
        return real_read(kind, path, end)

    monkeypatch.setattr(input_file, "read", ordinary_fault)
    with pytest.raises(cci.CommandInputError):
        cci.load_section_command_input(decl_path, plan.job_id, _end())


def test_section_command_input_single_plan_read_on_success(tmp_path, monkeypatch):
    counts = _counting_reader(monkeypatch)
    bundle_id, _revision, _extraction, _created, target, plan = _section_plan(tmp_path)
    parsed = json.loads(plan.plan_bytes.decode("utf-8"))
    input_dir = tmp_path / "input"
    plan_path = _write_private(input_dir, "plan.json", plan.plan_bytes)
    doc = _declaration_doc(
        config=str(tmp_path / "config" / "config.json"),
        paths=_paths(tmp_path, plan_path),
        bundle=bundle_id,
        section_view=parsed["section_view_fingerprint"],
        target=target.chunk_id,
        policy=POLICY,
    )
    decl_path = _write_private(input_dir, "declaration.json", _declaration_bytes(doc))
    result = cci.load_section_command_input(decl_path, plan.job_id, _end())
    assert result.job_id == plan.job_id
    assert result.plan_bytes == plan.plan_bytes
    # The exact admission plan is read exactly once, through the
    # same caller end as the declaration.
    assert counts == {"declaration": 1, "plan": 1}
