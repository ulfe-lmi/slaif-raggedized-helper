"""Owned integration witness: the single gated job-plan translation (010).

A true positive flows through the normal public entry on the real bound
original target and corrected builder, with the independent real builder
as the parity oracle.  The v2 plan still stores the admitted tagged
instruction digest; the derived V1 generation payload is the builder's
actual value.  Mismatching target or template, changed request items and
unsupported shapes give one input-free refusal and no usable plan.  The
existing owned source fixtures (seam ``build_journey`` /
``build_three_block_journey``) are reused unchanged.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json

import pytest

from test_parent_request_seam_composition import (
    INSTRUCTION,
    MODEL,
    SAMPLING,
    TEMPLATE_ID,
    GRANTS_OK,
    build_journey,
    build_three_block_journey,
    make_builder,
)

from slaif_raggedized_helper import jobs
from slaif_raggedized_helper import provenance_records as p
from slaif_raggedized_helper.context_generation import (
    ParentRequestBuilder,
    Sampling,
    parent_fingerprint,
    parent_serialization,
    target_serialization,
)
from slaif_raggedized_helper.context_job_plan import JobPlanError, build_job_plan
from slaif_raggedized_helper.schema import (
    Capability,
    ImageRef,
    MAX_INPUT_CHARS,
    TextItem,
    fingerprint,
)

POLICY = fingerprint(
    {"kind": "context-annotation-policy-v1", "definition": "owned-annotation-policy"}
)
POLICY_ALT = fingerprint(
    {"kind": "context-annotation-policy-v1", "definition": "owned-annotation-policy-alt"}
)
RUNTIME_DEP = fingerprint({"kind": "declared-runtime-v1", "name": "owned-runtime"})
ALT_INSTRUCTION = INSTRUCTION + " Cite the parent section headings only."
ALT_TEMPLATE = TEMPLATE_ID + "-alt"


def parse(plan):
    return json.loads(plan.plan_bytes.decode("utf-8"))


def base_built(tmp_path):
    """One real built whole-parent request for the first rev_a target."""
    _, rev_a, rev_b, struct_a, struct_b, registry, result_a, result_b = build_journey(tmp_path)
    chunk = result_a.chunks[0]
    extraction = struct_a.dependency.extraction_id
    built = make_builder(registry).build_request(
        rev_a.revision_id, extraction, struct_a.blocks, chunk
    )
    return rev_a, rev_b, struct_a, struct_b, registry, result_a, result_b, chunk, built


def test_gated_translation_true_positive_with_real_builder(tmp_path):
    rev_a, _, struct_a, _, _, _, _, chunk, built = base_built(tmp_path)
    # The true positive through the normal public entry.
    plan = build_job_plan(built, chunk, template_id=TEMPLATE_ID, policy=POLICY)

    parsed = json.loads(plan.plan_bytes.decode("utf-8"))
    # Exact deterministic canonical v2 bytes: the re-serialization is stable.
    assert plan.plan_bytes == json.dumps(
        parsed, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).encode("utf-8")
    assert parsed["format"] == "annotation-job-plan-v2"
    assert parsed["purpose"] == "prepare"
    assert parsed["parent_view_fingerprint"] == built.parent.fingerprint
    # The actual model, adapter, model revision, instruction digest, finite
    # sampling, output cap and the explicit trusted template are copied.
    assert parsed["model"] == MODEL.name
    assert parsed["adapter"] == MODEL.adapter
    assert parsed["model_revision"] == MODEL.revision
    assert parsed["template_id"] == TEMPLATE_ID
    # The v2 data plan still stores the admitted tagged instruction digest.
    hexdigest = hashlib.sha256(INSTRUCTION.encode("utf-8")).hexdigest()
    assert parsed["instruction_sha256"] == "sha256:" + hexdigest
    assert parsed["temperature"] == float(SAMPLING.temperature)
    assert parsed["top_p"] == float(SAMPLING.top_p)
    assert parsed["max_output_tokens"] == SAMPLING.max_output_tokens
    assert parsed["policy"] == POLICY
    assert parsed["runtime"] is None
    # One target with the exact canonical target chunk identity.
    assert len(parsed["targets"]) == 1
    target = parsed["targets"][0]
    assert target["chunk_id"] == chunk.chunk_id
    assert target["target_text_sha256"] == hashlib.sha256(
        chunk.text.encode("utf-8")
    ).hexdigest() == chunk.text_sha256
    # Original fragments in actual order: stable block IDs, code-point
    # offsets, exact copied-text digests.
    expected = [
        {
            "block_id": fragment.block_id,
            "start": fragment.start,
            "end": fragment.end,
            "text_sha256": hashlib.sha256(fragment.copied_text.encode("utf-8")).hexdigest(),
        }
        for fragment in chunk.fragments
        if isinstance(fragment, p.SourceFragment)
    ]
    assert expected and target["fragments"] == expected
    # Separators stay represented by the canonical target chunk identity.
    assert sum(isinstance(f, p.Separator) for f in chunk.fragments) == (
        len(chunk.fragments) - len(expected)
    )
    # Parity: the derived generation is the actual exact builder value
    # (the independent real builder is the oracle; the bare-form
    # normalization in the derived V1 payload is what makes this hold).
    assert plan.generation_fingerprint == built.generation_fingerprint
    assert jobs.plan_generation_fingerprints(parsed) == (built.generation_fingerprint,)
    # The nominal job parser admits the bytes; the job identity is distinct
    # and stable, and the same policy and request converge.
    spec = jobs.make_spec(plan.plan_bytes)
    assert spec.kind == "annotation" and spec.purpose == "prepare"
    assert spec.job_id == plan.job_id
    assert len(spec.inputs) == 3
    assert plan.job_id != plan.generation_fingerprint
    again = build_job_plan(built, chunk, template_id=TEMPLATE_ID, policy=POLICY)
    assert again.plan_bytes == plan.plan_bytes and again.job_id == plan.job_id
    # Parent/target revision binding, proven through the real objects.
    assert built.parent.revision_id == chunk.revision_id == rev_a.revision_id
    assert built.parent.extraction_id == chunk.extraction_id
    assert parent_fingerprint(
        rev_a.revision_id, struct_a.dependency.extraction_id, struct_a.blocks
    ) == built.parent.fingerprint


def test_repeated_block_target_is_valid(tmp_path):
    _, rev, struct, _, registry, result = build_three_block_journey(tmp_path)
    block = struct.blocks[0]
    assert len(block.text) > 50
    fragment_a = p.SourceFragment(
        schema_version=1,
        kind="source",
        block_id=block.block_id,
        start=0,
        end=25,
        copied_text=block.text[0:25],
    )
    fragment_b = p.SourceFragment(
        schema_version=1,
        kind="source",
        block_id=block.block_id,
        start=25,
        end=50,
        copied_text=block.text[25:50],
    )
    text = fragment_a.copied_text + fragment_b.copied_text
    raw = p.Chunk(
        schema_version=1,
        chunk_id="sha256:" + "0" * 64,
        revision_id=rev.revision_id,
        extraction_id=struct.dependency.extraction_id,
        policy_id=p.policy_id("owned-job-plan-repeat-block"),
        fragments=(fragment_a, fragment_b),
        text=text,
        text_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
    )
    repeated = raw.model_copy(update={"chunk_id": p.chunk_id(raw)})
    # The real registry binds the repeated-block chunk (identity rechecked).
    assert registry.bind_chunk(repeated).revision_id == rev.revision_id
    built = make_builder(registry).build_request(
        rev.revision_id, struct.dependency.extraction_id, struct.blocks, repeated
    )
    plan = build_job_plan(built, repeated, template_id=TEMPLATE_ID, policy=POLICY)
    assert plan.generation_fingerprint == built.generation_fingerprint
    target = parse(plan)["targets"][0]
    assert [f["block_id"] for f in target["fragments"]] == [block.block_id, block.block_id]
    assert target["fragments"][0] == {
        "block_id": block.block_id,
        "start": 0,
        "end": 25,
        "text_sha256": hashlib.sha256(fragment_a.copied_text.encode("utf-8")).hexdigest(),
    }
    assert (target["fragments"][1]["start"], target["fragments"][1]["end"]) == (25, 50)


def test_changed_parent_retained_target_requires_new_generation(tmp_path):
    rev_a, rev_b, struct_a, struct_b, _, _, _, chunk, built = base_built(tmp_path)
    extraction = struct_a.dependency.extraction_id
    extra_text = "Extra parent paragraph carried by the changed parent view."
    extra = struct_a.blocks[-1].model_copy(
        update={
            "block_id": "job-plan-extra-block",
            "order": max(b.order for b in struct_a.blocks) + 1,
            "text": extra_text,
            "text_sha256": hashlib.sha256(extra_text.encode("utf-8")).hexdigest(),
        }
    )
    registry_two = p.Registry(
        (rev_a, rev_b),
        (struct_a.dependency, struct_b.dependency),
        (*struct_a.blocks, extra, *struct_b.blocks),
    )
    built_two = make_builder(registry_two).build_request(
        rev_a.revision_id, extraction, (*struct_a.blocks, extra), chunk
    )
    # The real builders: changed parent, retained target.
    assert built_two.parent.fingerprint != built.parent.fingerprint
    assert built_two.generation_fingerprint != built.generation_fingerprint
    plan = build_job_plan(built, chunk, template_id=TEMPLATE_ID, policy=POLICY)
    plan_two = build_job_plan(built_two, chunk, template_id=TEMPLATE_ID, policy=POLICY)
    assert plan_two.generation_fingerprint == built_two.generation_fingerprint
    assert plan_two.generation_fingerprint != plan.generation_fingerprint
    assert plan_two.job_id != plan.job_id
    # The retained target is byte-identical across the two plans.
    assert parse(plan_two)["targets"] == parse(plan)["targets"]
    assert parse(plan_two)["parent_view_fingerprint"] == built_two.parent.fingerprint


def test_changed_trusted_prompt_requires_new_generation(tmp_path):
    rev_a, _, struct_a, _, registry, _, _, chunk, built = base_built(tmp_path)
    extraction = struct_a.dependency.extraction_id
    builder_alt = ParentRequestBuilder(
        registry,
        grants=GRANTS_OK,
        model=MODEL,
        template_id=TEMPLATE_ID,
        instruction=ALT_INSTRUCTION,
        sampling=SAMPLING,
        deadline_seconds=30.0,
    )
    built_alt = builder_alt.build_request(
        rev_a.revision_id, extraction, struct_a.blocks, chunk
    )
    assert built_alt.generation_fingerprint != built.generation_fingerprint
    plan = build_job_plan(built, chunk, template_id=TEMPLATE_ID, policy=POLICY)
    plan_alt = build_job_plan(built_alt, chunk, template_id=TEMPLATE_ID, policy=POLICY)
    assert plan_alt.generation_fingerprint == built_alt.generation_fingerprint
    assert plan_alt.generation_fingerprint != plan.generation_fingerprint
    assert plan_alt.job_id != plan.job_id


def test_changed_policy_alone_changes_job_not_generation(tmp_path):
    _, _, _, _, _, _, _, chunk, built = base_built(tmp_path)
    plan = build_job_plan(built, chunk, template_id=TEMPLATE_ID, policy=POLICY)
    plan_alt = build_job_plan(built, chunk, template_id=TEMPLATE_ID, policy=POLICY_ALT)
    assert plan_alt.generation_fingerprint == plan.generation_fingerprint
    assert plan_alt.job_id != plan.job_id
    base, alt = parse(plan), parse(plan_alt)
    assert {key for key in base if base[key] != alt[key]} == {"policy"}


def test_declared_runtime_dependency_copied_not_relabelled(tmp_path):
    _, _, _, _, _, _, _, chunk, built = base_built(tmp_path)
    plan = build_job_plan(built, chunk, template_id=TEMPLATE_ID, policy=POLICY)
    plan_rt = build_job_plan(
        built, chunk, template_id=TEMPLATE_ID, policy=POLICY, runtime=RUNTIME_DEP
    )
    assert parse(plan_rt)["runtime"] == RUNTIME_DEP
    # A declared runtime dependency is never a generation dependency.
    assert plan_rt.generation_fingerprint == plan.generation_fingerprint
    assert plan_rt.job_id != plan.job_id


def test_mismatching_target_refused(tmp_path):
    _, _, _, _, _, result_a, result_b, chunk, built = base_built(tmp_path)
    # Same parent, different target: the exact serialized item check
    # refuses; no usable plan.
    with pytest.raises(JobPlanError):
        build_job_plan(built, result_a.chunks[1], template_id=TEMPLATE_ID, policy=POLICY)
    # A target of another parent breaks the revision binding.
    with pytest.raises(JobPlanError):
        build_job_plan(built, result_b.chunks[0], template_id=TEMPLATE_ID, policy=POLICY)


def test_mismatching_template_refused(tmp_path):
    _, _, _, _, _, _, _, chunk, built = base_built(tmp_path)
    # The template is bound into the generation payload; the gate refuses.
    with pytest.raises(JobPlanError):
        build_job_plan(built, chunk, template_id=ALT_TEMPLATE, policy=POLICY)


def test_tampered_serialized_items_refused(tmp_path):
    _, _, _, _, _, _, _, chunk, built = base_built(tmp_path)
    tampered_target = dataclasses.replace(
        built,
        request=built.request.model_copy(
            update={
                "items": [
                    built.request.items[0],
                    TextItem(text=target_serialization(chunk) + "\n"),
                ]
            }
        ),
    )
    with pytest.raises(JobPlanError):
        build_job_plan(tampered_target, chunk, template_id=TEMPLATE_ID, policy=POLICY)
    tampered_parent = dataclasses.replace(
        built,
        request=built.request.model_copy(
            update={
                "items": [
                    TextItem(
                        text=parent_serialization(
                            built.parent.revision_id,
                            built.parent.extraction_id,
                            built.parent.blocks,
                        )
                        + "x"
                    ),
                    built.request.items[1],
                ]
            }
        ),
    )
    with pytest.raises(JobPlanError):
        build_job_plan(tampered_parent, chunk, template_id=TEMPLATE_ID, policy=POLICY)


def test_unsupported_shapes_refused(tmp_path):
    _, _, _, _, _, _, _, chunk, built = base_built(tmp_path)
    with pytest.raises(JobPlanError):
        build_job_plan(built, chunk, template_id=TEMPLATE_ID, policy=POLICY, purpose="dispatch")
    with pytest.raises(JobPlanError):
        build_job_plan(built, chunk, template_id=TEMPLATE_ID, policy="not-a-digest")
    with pytest.raises(JobPlanError):
        build_job_plan(
            built, chunk, template_id=TEMPLATE_ID, policy=POLICY, runtime="not-a-digest"
        )
    with pytest.raises(JobPlanError):
        build_job_plan("not a request", chunk, template_id=TEMPLATE_ID, policy=POLICY)


def test_absent_top_p_sampling_is_finite_and_copied(tmp_path):
    rev_a, _, struct_a, _, registry, _, _, chunk, _ = base_built(tmp_path)
    built_nop = make_builder(registry, sampling=Sampling(temperature=0.4)).build_request(
        rev_a.revision_id, struct_a.dependency.extraction_id, struct_a.blocks, chunk
    )
    plan = build_job_plan(built_nop, chunk, template_id=TEMPLATE_ID, policy=POLICY)
    parsed = parse(plan)
    assert parsed["temperature"] == 0.4 and parsed["top_p"] is None
    assert plan.generation_fingerprint == built_nop.generation_fingerprint
    assert jobs.make_spec(plan.plan_bytes).job_id == plan.job_id


def test_swapped_builder_identity_refused_by_parity_gate(tmp_path):
    _, _, struct_a, _, registry, result_a, _, chunk, built = base_built(tmp_path)
    # A second real builder result supplies a real foreign identity.
    built_other = make_builder(registry).build_request(
        struct_a.blocks[0].revision_id,
        struct_a.dependency.extraction_id,
        struct_a.blocks,
        result_a.chunks[1],
    )
    assert built_other.generation_fingerprint != built.generation_fingerprint
    swapped = dataclasses.replace(
        built, generation_fingerprint=built_other.generation_fingerprint
    )
    # The calculated generation matches the request items, not the
    # swapped actual builder identity: the gate refuses, no usable plan.
    with pytest.raises(JobPlanError):
        build_job_plan(swapped, chunk, template_id=TEMPLATE_ID, policy=POLICY)


def test_mismatching_request_configuration_refused(tmp_path):
    rev_a, _, _, _, _, _, _, chunk, built = base_built(tmp_path)
    # A controlled expected request with a different request ID: the
    # builder-derived ID must match the matched generation.
    foreign_id = dataclasses.replace(
        built,
        request=built.request.model_copy(update={"request_id": "ctx-" + "f" * 32}),
    )
    with pytest.raises(JobPlanError):
        build_job_plan(foreign_id, chunk, template_id=TEMPLATE_ID, policy=POLICY)
    # The whole-parent annotation output shape is the JSON object only.
    text_output = dataclasses.replace(
        built,
        request=built.request.model_copy(update={"response_format": "text"}),
    )
    with pytest.raises(JobPlanError):
        build_job_plan(text_output, chunk, template_id=TEMPLATE_ID, policy=POLICY)
    # No image/schema/cache additions to the required capabilities.
    cached = dataclasses.replace(
        built,
        request=built.request.model_copy(
            update={
                "required_capabilities": frozenset(
                    {Capability.JSON_MODE, Capability.PROMPT_CACHING}
                )
            }
        ),
    )
    with pytest.raises(JobPlanError):
        build_job_plan(cached, chunk, template_id=TEMPLATE_ID, policy=POLICY)
    # The actual image/schema/cache fields stay None, as on the exact
    # whole-parent builder; the capabilities are left untouched.
    with_image = dataclasses.replace(
        built,
        request=built.request.model_copy(
            update={
                "images": [
                    ImageRef(image_id="img-one", source_revision=rev_a.revision_id)
                ]
            }
        ),
    )
    with pytest.raises(JobPlanError):
        build_job_plan(with_image, chunk, template_id=TEMPLATE_ID, policy=POLICY)
    with_schema = dataclasses.replace(
        built,
        request=built.request.model_copy(update={"json_schema": {"type": "object"}}),
    )
    with pytest.raises(JobPlanError):
        build_job_plan(with_schema, chunk, template_id=TEMPLATE_ID, policy=POLICY)
    with_cache = dataclasses.replace(
        built,
        request=built.request.model_copy(update={"prompt_cache_key": "ctx-cache-one"}),
    )
    with pytest.raises(JobPlanError):
        build_job_plan(with_cache, chunk, template_id=TEMPLATE_ID, policy=POLICY)


def test_parent_size_boundary_refused(tmp_path):
    _, _, _, _, _, _, _, chunk, built = base_built(tmp_path)
    actual = built.parent.serialization_bytes

    def view(**over):
        return dataclasses.replace(built, parent=dataclasses.replace(built.parent, **over))

    # Positive configured bytes exactly the nominal first text item's
    # UTF-8 count: a byte off in either direction refuses.
    with pytest.raises(JobPlanError):
        build_job_plan(
            view(serialization_bytes=actual + 1), chunk, template_id=TEMPLATE_ID, policy=POLICY
        )
    with pytest.raises(JobPlanError):
        build_job_plan(
            view(serialization_bytes=actual - 1), chunk, template_id=TEMPLATE_ID, policy=POLICY
        )
    # Not positive, or beyond the existing per-item bound.
    with pytest.raises(JobPlanError):
        build_job_plan(view(serialization_bytes=0), chunk, template_id=TEMPLATE_ID, policy=POLICY)
    with pytest.raises(JobPlanError):
        build_job_plan(
            view(serialization_bytes=MAX_INPUT_CHARS + 1),
            chunk,
            template_id=TEMPLATE_ID,
            policy=POLICY,
        )
    # The block tuple length is bounded by the existing registry cap.
    with pytest.raises(JobPlanError):
        build_job_plan(
            view(blocks=built.parent.blocks * 1000), chunk, template_id=TEMPLATE_ID, policy=POLICY
        )
    with pytest.raises(JobPlanError):
        build_job_plan(view(blocks=list(built.parent.blocks)), chunk, template_id=TEMPLATE_ID,
                       policy=POLICY)
