"""Focused witness for the bounded section job-plan parity (order
PAR-010-SECTION-JOB-PLAN-A).

ONE actual combined seam over a genuine admitted Markdown original:
owned manifest -> OriginalStore -> real structured text extraction ->
provenance.Registry -> deterministic manual target chunk -> the actual
adaptive builder's admitted section_plus_references request -> the
gated section job-plan translation (the distinct durable wire version
v3, with the real builder as the parity oracle) -> the real
AnnotationJournal (the caller's owned context, private fixture) with a
fresh-owner reopen of the same plan.

Acceptance coverage (order PAR-010-SECTION-JOB-PLAN-A criteria 1-3):

- criterion 1: the existing gated builder-to-job entry on the actual
  nominal admitted section construction; the section mode, exact stable
  section-view identity, original revision/extraction, ordered target
  fragments, model, template, sampling, policy and runtime declaration
  are bound; the durable plan derives the same per-target generation
  identity and exact JobSpec as the true section construction;
- criterion 2: the established whole-parent plan bytes and journal
  reads are preserved; the distinct durable wire version admits only
  its explicit mode and shape and preserves the old meaning; the same
  section prefix supports different target and job identities; a
  materially different section, prompt or policy binds a different
  generation or job identity;
- criterion 3: genuine admitted Markdown original, actual adapted
  request and the existing AnnotationJournal in a private fixture, the
  full plan and exact journal job identity with a fresh-owner reopen,
  the existing whole-parent witnesses run alongside, changed actual
  request material and invalid durable-mode shapes refused.

All synthetic and offline: no dispatch, no gateway call, no external
network, product services, real keys, GPU or model downloads.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import os

import pytest

from test_contextualization_section_request import (
    DOC_REQ,
    GRANTS_OK,
    INSTRUCTION,
    MODEL,
    SAMPLING,
    TEMPLATE_ID,
    block_by_prefix,
    build_req,
    derived_paths,
    make_builder,
    manual_chunk,
    req_target,
)
from test_parent_request_seam_composition import (
    TEMPLATE_ID as WHOLE_TEMPLATE_ID,
    build_journey,
    make_builder as make_whole_builder,
)
from slaif_raggedized_helper import job_records as records
from slaif_raggedized_helper import jobs
from slaif_raggedized_helper import provenance_records as p
from slaif_raggedized_helper.context_generation import (
    SECTION_MODE,
    ParentRequestBuilder,
    SectionAnnotationRequest,
    generation_fingerprint,
    parent_fingerprint,
    section_generation_fingerprint,
)
from slaif_raggedized_helper.context_job_plan import (
    JobPlanError,
    build_job_plan,
    build_section_job_plan,
)
from slaif_raggedized_helper.schema import ImageRef, TextItem, fingerprint

POLICY = fingerprint(
    {"kind": "context-annotation-policy-v1", "definition": "owned-section-job-policy"}
)
POLICY_ALT = fingerprint(
    {"kind": "context-annotation-policy-v1", "definition": "owned-section-job-policy-alt"}
)
RUNTIME_DEP = fingerprint({"kind": "declared-runtime-v1", "name": "owned-section-runtime"})
ALT_INSTRUCTION = INSTRUCTION + " Cite the section contents only."
ALT_TEMPLATE = TEMPLATE_ID + "-alt"


def parse(plan):
    return json.loads(plan.plan_bytes.decode("utf-8"))


def section_journey(tmp_path):
    """One genuine admitted oversized original selecting the section mode."""
    store, rev, struct, registry = build_req(tmp_path, "sjp", DOC_REQ)
    blocks = struct.blocks
    note, target = req_target(blocks, rev, struct)
    builder = make_builder(registry)
    adapted = builder.build_adapted_request(
        rev, rev.revision_id, struct.dependency.extraction_id, blocks, target
    )
    assert isinstance(adapted, SectionAnnotationRequest)
    return store, rev, struct, registry, blocks, builder, note, target, adapted


def test_section_plan_parity_and_journal_reopen(tmp_path):
    store, rev, struct, registry, blocks, builder, note, target, adapted = (
        section_journey(tmp_path)
    )
    try:
        plan = build_section_job_plan(adapted, target, template_id=TEMPLATE_ID, policy=POLICY)
        parsed = parse(plan)
        # The distinct durable wire version is explicit everywhere.
        assert parsed["format"] == jobs.SECTION_PLAN_FORMAT
        assert parsed["mode"] == SECTION_MODE
        assert parsed["purpose"] == "prepare"
        # Exact deterministic canonical v3 bytes: the re-serialization
        # is stable.
        assert plan.plan_bytes == json.dumps(
            parsed, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")
        ).encode("utf-8")
        # The exact stable section-view identity and the original
        # revision/extraction binding.
        assert parsed["section_view_fingerprint"] == adapted.section.fingerprint
        assert parsed["revision_id"] == rev.revision_id == adapted.section.revision_id
        assert parsed["extraction_id"] == struct.dependency.extraction_id
        # The actual model, adapter, model revision, instruction digest,
        # finite sampling, output cap and the explicit trusted template
        # are copied from the built request.
        assert parsed["model"] == MODEL.name
        assert parsed["adapter"] == MODEL.adapter
        assert parsed["model_revision"] == MODEL.revision
        assert parsed["template_id"] == TEMPLATE_ID
        hexdigest = hashlib.sha256(INSTRUCTION.encode("utf-8")).hexdigest()
        assert parsed["instruction_sha256"] == "sha256:" + hexdigest
        assert parsed["temperature"] == float(SAMPLING.temperature)
        assert parsed["top_p"] == float(SAMPLING.top_p)
        assert parsed["max_output_tokens"] == SAMPLING.max_output_tokens
        assert parsed["policy"] == POLICY
        assert parsed["runtime"] is None
        # One target with the exact canonical target chunk identity and
        # the ordered original fragments.
        assert len(parsed["targets"]) == 1
        target0 = parsed["targets"][0]
        assert target0["chunk_id"] == target.chunk_id
        assert target0["target_text_sha256"] == hashlib.sha256(
            target.text.encode("utf-8")
        ).hexdigest() == target.text_sha256
        assert target0["fragments"] == [
            {
                "block_id": note.block_id,
                "start": 0,
                "end": len(note.text),
                "text_sha256": hashlib.sha256(note.text.encode("utf-8")).hexdigest(),
            }
        ]
        # Parity: the derived generation is the actual exact section
        # builder value (the independent real builder is the oracle); it
        # is distinct from the whole-parent identity for the same target
        # and dependencies.
        assert plan.generation_fingerprint == adapted.generation_fingerprint
        assert plan.generation_fingerprint == section_generation_fingerprint(
            adapted.section.fingerprint, target, MODEL, TEMPLATE_ID, INSTRUCTION, SAMPLING
        )
        assert plan.generation_fingerprint != generation_fingerprint(
            parent_fingerprint(rev.revision_id, struct.dependency.extraction_id, blocks),
            target, MODEL, TEMPLATE_ID, INSTRUCTION, SAMPLING,
        )
        assert jobs.section_plan_generation_fingerprints(parsed) == (
            adapted.generation_fingerprint,
        )
        # The durable plan derives the exact JobSpec as the true section
        # construction: the nominal parser admits the bytes and derives
        # the same job identity.
        spec = jobs.make_section_spec(plan.plan_bytes)
        assert spec.kind == "annotation" and spec.purpose == "prepare"
        assert spec.job_id == plan.job_id
        # The exact JobSpec input order: the section view identity, the
        # declared revision/extraction identities, the explicit v3 mode
        # and the ordered per-target identities.
        assert len(spec.inputs) == 6
        assert spec.inputs[0].ref == adapted.section.fingerprint
        assert spec.inputs[1].ref == rev.revision_id
        assert spec.inputs[2].ref == struct.dependency.extraction_id
        assert spec.inputs[3].ref == fingerprint(
            {"kind": "annotation-job-section-mode-v1", "mode": SECTION_MODE}
        )
        assert plan.job_id != plan.generation_fingerprint
        # Deterministic: the same exact construction converges, and a
        # declared runtime dependency is copied, never relabelled.
        again = build_section_job_plan(adapted, target, template_id=TEMPLATE_ID, policy=POLICY)
        assert again.plan_bytes == plan.plan_bytes and again.job_id == plan.job_id
        plan_rt = build_section_job_plan(
            adapted, target, template_id=TEMPLATE_ID, policy=POLICY, runtime=RUNTIME_DEP
        )
        assert parse(plan_rt)["runtime"] == RUNTIME_DEP
        assert plan_rt.generation_fingerprint == plan.generation_fingerprint
        assert plan_rt.job_id != plan.job_id
        # The real AnnotationJournal in a private fixture: the full plan
        # and the exact journal job identity, then the same plan reopened
        # under a new owner.
        with jobs.AnnotationJournal(tmp_path).own(plan.plan_bytes) as handle:
            assert handle.spec.job_id == plan.job_id
            assert handle.plan == parsed
            assert handle.name == plan.job_id[7:]
            envelope, _ = handle.read()
            assert envelope["plan"] == parsed
            assert records.admit(records.JobSpec, envelope["spec"]).job_id == plan.job_id
            assert envelope["events"][0]["state"]["status"] == "PENDING"
            assert envelope["events"][0]["state"]["job_id"] == plan.job_id
        with jobs.AnnotationJournal(tmp_path).own(plan.plan_bytes) as second:
            assert second.spec.job_id == plan.job_id
            envelope2, _ = second.read()
            assert envelope2["plan"] == parsed
            assert envelope2["events"][0]["state"]["job_id"] == plan.job_id
    finally:
        store.close()


def test_same_section_prefix_distinct_targets_and_jobs(tmp_path):
    store, rev, struct, registry, blocks, builder, note, target, adapted = (
        section_journey(tmp_path)
    )
    try:
        extraction = struct.dependency.extraction_id
        calib_body = block_by_prefix(blocks, "calib0000")
        target2 = manual_chunk(
            (calib_body,),
            derived_paths(blocks)[calib_body.block_id],
            revision_id=rev.revision_id,
            extraction_id=extraction,
        )
        assert target2.chunk_id != target.chunk_id
        adapted2 = builder.build_adapted_request(
            rev, rev.revision_id, extraction, blocks, target2
        )
        plan = build_section_job_plan(adapted, target, template_id=TEMPLATE_ID, policy=POLICY)
        plan2 = build_section_job_plan(adapted2, target2, template_id=TEMPLATE_ID, policy=POLICY)
        parsed, parsed2 = parse(plan), parse(plan2)
        # The same actual section: one stable prefix, one view identity,
        # one mode.
        assert parsed["section_view_fingerprint"] == parsed2["section_view_fingerprint"]
        assert parsed["mode"] == parsed2["mode"] == SECTION_MODE
        assert parsed["targets"] != parsed2["targets"]
        # Distinct chunk views are never normalized into one identity:
        # the per-target generation and the job identity differ.
        assert plan.generation_fingerprint == adapted.generation_fingerprint
        assert plan2.generation_fingerprint == adapted2.generation_fingerprint
        assert plan.generation_fingerprint != plan2.generation_fingerprint
        assert plan.job_id != plan2.job_id
        # A materially different prompt binds a different generation and
        # job identity on the same exact section.
        builder_alt = ParentRequestBuilder(
            registry,
            grants=GRANTS_OK,
            model=MODEL,
            template_id=TEMPLATE_ID,
            instruction=ALT_INSTRUCTION,
            sampling=SAMPLING,
            deadline_seconds=30.0,
        )
        adapted_alt = builder_alt.build_adapted_request(
            rev, rev.revision_id, extraction, blocks, target
        )
        plan_alt = build_section_job_plan(
            adapted_alt, target, template_id=TEMPLATE_ID, policy=POLICY
        )
        assert plan_alt.generation_fingerprint == adapted_alt.generation_fingerprint
        assert plan_alt.generation_fingerprint != plan.generation_fingerprint
        assert plan_alt.job_id != plan.job_id
        # A changed policy changes the job identity, not the generation.
        plan_alt_pol = build_section_job_plan(
            adapted, target, template_id=TEMPLATE_ID, policy=POLICY_ALT
        )
        assert plan_alt_pol.generation_fingerprint == plan.generation_fingerprint
        assert plan_alt_pol.job_id != plan.job_id
        base, alt = parse(plan), parse(plan_alt_pol)
        assert {key for key in base if base[key] != alt[key]} == {"policy"}
    finally:
        store.close()


def test_whole_parent_plan_bytes_and_entry_preserved(tmp_path):
    _, rev_a, _, struct_a, _, registry, result_a, _ = build_journey(tmp_path)
    chunk = result_a.chunks[0]
    extraction = struct_a.dependency.extraction_id
    built = make_whole_builder(registry).build_request(
        rev_a.revision_id, extraction, struct_a.blocks, chunk
    )
    plan = build_job_plan(built, chunk, template_id=WHOLE_TEMPLATE_ID, policy=POLICY)
    parsed = parse(plan)
    # The established v2 wire is unchanged: no section mode field, the
    # parent view identity, and stable canonical bytes.
    assert parsed["format"] == jobs.PLAN_FORMAT
    assert "mode" not in parsed
    assert "section_view_fingerprint" not in parsed
    assert parsed["parent_view_fingerprint"] == built.parent.fingerprint
    assert plan.plan_bytes == json.dumps(
        parsed, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).encode("utf-8")
    assert jobs.make_spec(plan.plan_bytes).job_id == plan.job_id
    assert jobs.plan_generation_fingerprints(parsed) == (built.generation_fingerprint,)
    # The v2 entry refuses the distinct section construction: the
    # unsupported mode/identity gives one input-free refusal.
    store, rev_s, struct_s, registry_s, blocks_s, builder_s, note_s, target_s, adapted_s = (
        section_journey(tmp_path)
    )
    try:
        with pytest.raises(JobPlanError):
            build_job_plan(adapted_s, target_s, template_id=WHOLE_TEMPLATE_ID, policy=POLICY)
    finally:
        store.close()
    with jobs.AnnotationJournal(tmp_path).own(plan.plan_bytes) as handle:
        envelope, _ = handle.read()
        assert envelope["plan"] == parsed
        assert envelope["events"][0]["state"]["job_id"] == plan.job_id


def test_changed_actual_request_material_refused(tmp_path):
    store, rev, struct, registry, blocks, builder, note, target, adapted = (
        section_journey(tmp_path)
    )
    try:
        extraction = struct.dependency.extraction_id

        def request(**over):
            return dataclasses.replace(
                adapted, request=adapted.request.model_copy(update=over)
            )

        item0 = adapted.request.items[0].text
        item1 = adapted.request.items[1].text

        # Changed actual request items: the re-derivation from the view's
        # own records and the exact target serialization refuse.
        with pytest.raises(JobPlanError):
            build_section_job_plan(
                request(items=[TextItem(text=item0 + " x"), TextItem(text=item1)]),
                target, template_id=TEMPLATE_ID, policy=POLICY,
            )
        with pytest.raises(JobPlanError):
            build_section_job_plan(
                request(items=[TextItem(text=item0), TextItem(text=item1 + "\n")]),
                target, template_id=TEMPLATE_ID, policy=POLICY,
            )
        # A changed admitted view identity: the re-derived serialization
        # and the proven view identity refuse.
        with pytest.raises(JobPlanError):
            build_section_job_plan(
                dataclasses.replace(
                    adapted,
                    section=dataclasses.replace(
                        adapted.section,
                        serialization=adapted.section.serialization + " x",
                        serialization_bytes=adapted.section.serialization_bytes + 1,
                    ),
                ),
                target, template_id=TEMPLATE_ID, policy=POLICY,
            )
        # Swapped actual builder identity: the calculated generation
        # matches the request items, not the swapped identity.
        calib_body = block_by_prefix(blocks, "calib0000")
        target2 = manual_chunk(
            (calib_body,),
            derived_paths(blocks)[calib_body.block_id],
            revision_id=rev.revision_id,
            extraction_id=extraction,
        )
        adapted2 = builder.build_adapted_request(
            rev, rev.revision_id, extraction, blocks, target2
        )
        swapped = dataclasses.replace(
            adapted, generation_fingerprint=adapted2.generation_fingerprint
        )
        with pytest.raises(JobPlanError):
            build_section_job_plan(swapped, target, template_id=TEMPLATE_ID, policy=POLICY)
        # A real foreign target of the same section: the exact serialized
        # item check refuses; no usable plan.
        with pytest.raises(JobPlanError):
            build_section_job_plan(adapted, target2, template_id=TEMPLATE_ID, policy=POLICY)
        # Foreign request ID, changed output shape, image/schema/cache
        # additions, unsupported purpose, changed template, non-digest
        # policy/runtime, wrong request type.
        with pytest.raises(JobPlanError):
            build_section_job_plan(
                request(request_id="ctx-" + "f" * 32),
                target, template_id=TEMPLATE_ID, policy=POLICY,
            )
        with pytest.raises(JobPlanError):
            build_section_job_plan(
                request(response_format="text"),
                target, template_id=TEMPLATE_ID, policy=POLICY,
            )
        with pytest.raises(JobPlanError):
            build_section_job_plan(
                request(
                    images=[ImageRef(image_id="img-one", source_revision=rev.revision_id)]
                ),
                target, template_id=TEMPLATE_ID, policy=POLICY,
            )
        with pytest.raises(JobPlanError):
            build_section_job_plan(
                request(json_schema={"type": "object"}),
                target, template_id=TEMPLATE_ID, policy=POLICY,
            )
        with pytest.raises(JobPlanError):
            build_section_job_plan(
                request(prompt_cache_key="ctx-cache-one"),
                target, template_id=TEMPLATE_ID, policy=POLICY,
            )
        with pytest.raises(JobPlanError):
            build_section_job_plan(
                adapted, target, template_id=TEMPLATE_ID, policy=POLICY, purpose="dispatch"
            )
        with pytest.raises(JobPlanError):
            build_section_job_plan(adapted, target, template_id=ALT_TEMPLATE, policy=POLICY)
        with pytest.raises(JobPlanError):
            build_section_job_plan(
                adapted, target, template_id=TEMPLATE_ID, policy="not-a-digest"
            )
        with pytest.raises(JobPlanError):
            build_section_job_plan(
                adapted,
                target,
                template_id=TEMPLATE_ID,
                policy=POLICY,
                runtime="not-a-digest",
            )
        with pytest.raises(JobPlanError):
            build_section_job_plan(
                "not a request", target, template_id=TEMPLATE_ID, policy=POLICY
            )
    finally:
        store.close()


def test_invalid_durable_mode_shapes_refused(tmp_path):
    store, rev, struct, registry, blocks, builder, note, target, adapted = (
        section_journey(tmp_path)
    )
    try:
        plan = build_section_job_plan(adapted, target, template_id=TEMPLATE_ID, policy=POLICY)
        parsed = parse(plan)

        def wire(data):
            return json.dumps(
                data, sort_keys=True, ensure_ascii=False, allow_nan=False,
                separators=(",", ":"),
            ).encode("utf-8")

        # The explicit mode is the only admitted durable section mode,
        # and the exact v3 shape is the only admitted section shape.
        variants = [
            {key: value for key, value in parsed.items() if key != "mode"},
            dict(parsed, mode="whole_parent"),
            dict(parsed, mode="section_plus_references-v0"),
            dict(parsed, format="annotation-job-plan-v2"),
            dict(parsed, format="annotation-job-plan-v4"),
            dict(parsed, purpose="dispatch"),
            dict(parsed, section_view_fingerprint="not-a-digest"),
            dict(parsed, revision_id="not-a-digest"),
            dict(parsed, extraction_id="not-a-digest"),
            dict(parsed, targets=parsed["targets"] * 2),
            dict(parsed, extra_key="x"),
        ]
        for data in variants:
            data_bytes = wire(data)
            with pytest.raises(jobs.JobError, match="job refused"):
                jobs.make_section_spec(data_bytes)
            with pytest.raises(jobs.JobError, match="job refused"):
                jobs.AnnotationJournal(tmp_path).own(data_bytes)
        # The established v2 wire admits its own exact shape and each
        # wire refuses the other's bytes.
        v2_data = {
            key: value
            for key, value in parsed.items()
            if key not in ("mode", "section_view_fingerprint", "revision_id", "extraction_id")
        }
        v2_data["format"] = jobs.PLAN_FORMAT
        v2_data["parent_view_fingerprint"] = parsed["section_view_fingerprint"]
        v2_bytes = wire(v2_data)
        assert jobs.make_spec(v2_bytes).kind == "annotation"
        with pytest.raises(jobs.JobError, match="job refused"):
            jobs.make_spec(plan.plan_bytes)
        with pytest.raises(jobs.JobError, match="job refused"):
            jobs.make_section_spec(v2_bytes)
        # A valid alternative declaration (genuine tagged digests, one at
        # a time or together) is admitted and binds a distinct job
        # identity; the journal entry persists the new identity in a
        # fresh root.
        alt_revision = p.fingerprint({"version": 1, "kind": "alt-revision", "n": 1})
        alt_extraction = p.extraction_id("owned-section-job-alt-extraction")
        assert alt_revision != rev.revision_id
        assert alt_extraction != struct.dependency.extraction_id
        alt_spec = jobs.make_section_spec(
            wire(dict(parsed, revision_id=alt_revision, extraction_id=alt_extraction))
        )
        assert alt_spec.job_id != plan.job_id
        assert (
            jobs.make_section_spec(wire(dict(parsed, revision_id=alt_revision))).job_id
            != plan.job_id
        )
        assert (
            jobs.make_section_spec(
                wire(dict(parsed, extraction_id=alt_extraction))
            ).job_id
            != plan.job_id
        )
        fresh_root = tmp_path / "sjp-alt-journal"
        fresh_root.mkdir()
        os.chmod(fresh_root, 0o700)
        alt_bytes = wire(
            dict(parsed, revision_id=alt_revision, extraction_id=alt_extraction)
        )
        with jobs.AnnotationJournal(fresh_root).own(alt_bytes) as alt_handle:
            assert alt_handle.spec.job_id == alt_spec.job_id
            alt_envelope, _ = alt_handle.read()
            assert alt_envelope["plan"]["revision_id"] == alt_revision
            assert records.admit(
                records.JobSpec, alt_envelope["spec"]
            ).job_id == alt_spec.job_id
    finally:
        store.close()
