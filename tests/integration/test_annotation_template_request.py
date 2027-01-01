"""Synthetic whole-parent V2 request and nominal plan evidence."""

import json
from dataclasses import replace
from unittest.mock import Mock

import pytest
from test_contextualization_job_plan import POLICY
from test_contextualization_section_request import DOC_REQ, build_req, req_target
from test_parent_request_seam_composition import GRANTS_OK, MODEL, SAMPLING, build_journey

from slaif_raggedized_helper import jobs
from slaif_raggedized_helper.context_generation import (
    ANNOTATION_INSTRUCTION_V1,
    ANNOTATION_TEMPLATE_ID_V1,
    ContextualizationError,
    ParentRequestBuilder,
    Sampling,
    SectionAnnotationRequest,
    generation_fingerprint,
    section_generation_fingerprint,
)
from slaif_raggedized_helper.context_job_plan import (
    JobPlanError,
    build_job_plan,
    build_section_job_plan,
)
from slaif_raggedized_helper.context_order_labels import (
    ANNOTATION_INSTRUCTION_V2,
    ANNOTATION_TEMPLATE_ID_V2,
)
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.schema import MAX_INPUT_CHARS, Capability

V1 = ANNOTATION_TEMPLATE_ID_V1
V2 = ANNOTATION_TEMPLATE_ID_V2
INSTRUCTION_V1 = ANNOTATION_INSTRUCTION_V1
INSTRUCTION_V2 = ANNOTATION_INSTRUCTION_V2
NATIVE = MODEL.model_copy(update={"adapter": "native-completion"})


@pytest.fixture
def parent(tmp_path):
    store, rev, _, struct, _, registry, result, _ = build_journey(tmp_path)
    try:
        yield registry, (rev.revision_id, struct.dependency.extraction_id,
                         struct.blocks, result.chunks[0])
    finally:
        store.close()


@pytest.fixture
def model_call(monkeypatch):
    call = Mock(side_effect=AssertionError("unexpected gateway model call"))
    monkeypatch.setattr(GatewayGenerator, "generate", call)
    yield call
    call.assert_not_called()


def builder(registry, **updates):
    return ParentRequestBuilder(registry, **(dict(
        grants=GRANTS_OK,
        model=MODEL,
        template_id=V2,
        instruction=INSTRUCTION_V2,
        sampling=SAMPLING,
        deadline_seconds=30.0,
    ) | updates))


def test_v2_whole_parent_plan_binds_exact_pair_and_has_disjoint_identity(parent):
    registry, args = parent
    chunk = args[-1]
    legacy_builder = builder(registry, template_id=V1, instruction=INSTRUCTION_V1)
    legacy = legacy_builder.build_request(*args)
    built = builder(registry).build_request(*args)
    request = built.request
    assert built.parent == legacy.parent
    assert request.items == legacy.request.items
    assert request.model == legacy.request.model == MODEL
    assert request.required_capabilities == frozenset({Capability.JSON_MODE})
    assert request.response_format == "json_object"
    assert request.temperature == SAMPLING.temperature
    assert request.top_p == SAMPLING.top_p
    assert request.max_output_tokens == SAMPLING.max_output_tokens == 160
    assert request.deadline_seconds == legacy.request.deadline_seconds
    assert request.instructions == INSTRUCTION_V2
    assert request.reasoning_effort == "none"
    assert legacy.request.reasoning_effort is None
    assert "reasoning_effort" not in legacy.request.model_fields_set
    assert request.permits_reasoning_none()
    assert request.request_id != legacy.request.request_id
    plan = build_job_plan(built, chunk, template_id=V2, policy=POLICY)
    old_plan = build_job_plan(legacy, chunk, template_id=V1, policy=POLICY)
    plan_data = json.loads(plan.plan_bytes)
    assert plan_data["template_id"] == V2
    assert plan.generation_fingerprint == built.generation_fingerprint
    assert jobs.plan_generation_fingerprints(plan_data) == (built.generation_fingerprint,)
    assert plan.generation_fingerprint != old_plan.generation_fingerprint
    assert plan.job_id == jobs.make_spec(plan.plan_bytes).job_id
    assert plan.job_id != old_plan.job_id
    assert build_job_plan(built, chunk, template_id=V2, policy=POLICY) == plan
    assert legacy_builder.build_request(*args) == legacy


@pytest.mark.parametrize("updates", [
    {"instruction": INSTRUCTION_V1},
    {"instruction": INSTRUCTION_V2 + " "},
    {"template_id": V1},
    {"template_id": V2 + "-other"},
    {"model": NATIVE},
    {"max_parent_bytes": 0},
    {"max_parent_bytes": MAX_INPUT_CHARS + 1},
    {"max_section_bytes": True},
    {"max_section_bytes": MAX_INPUT_CHARS + 1},
])
def test_invalid_v2_builder_configuration_refuses(parent, model_call, updates):
    registry, _ = parent
    with pytest.raises(ContextualizationError, match="^invalid builder configuration$"):
        builder(registry, **updates)


def test_output_bound_still_rejects_more_than_160_tokens():
    with pytest.raises(ContextualizationError):
        Sampling(temperature=0.2, top_p=0.9, max_output_tokens=161)


@pytest.mark.parametrize(("template", "instruction", "model", "effort"), [
    (V2, INSTRUCTION_V1, MODEL, "none"),
    (V1, INSTRUCTION_V2, MODEL, "none"),
    (V2, INSTRUCTION_V2, NATIVE, "none"),
    (V2, INSTRUCTION_V2, MODEL, None),
    (V2, INSTRUCTION_V2, MODEL, "low"),
    (V1, INSTRUCTION_V1, MODEL, "none"),
])
def test_whole_parent_plan_refuses_incompatible_binding(
    parent, model_call, template, instruction, model, effort
):
    registry, args = parent
    built = builder(registry).build_request(*args)
    chunk = args[-1]
    identity = generation_fingerprint(
        built.parent.fingerprint, chunk, model, template, instruction, SAMPLING
    )
    candidate = replace(built, generation_fingerprint=identity, request=built.request.model_copy(
        update=dict(model=model, instructions=instruction, reasoning_effort=effort,
                    request_id="ctx-" + identity.removeprefix("sha256:")[:32])
    ))
    with pytest.raises(JobPlanError, match="^annotation job plan refused$"):
        build_job_plan(candidate, chunk, template_id=template, policy=POLICY)


@pytest.fixture
def long_parent(tmp_path):
    store, rev, struct, registry = build_req(tmp_path, "request", DOC_REQ)
    try:
        _, target = req_target(struct.blocks, rev, struct)
        yield registry, rev, (rev.revision_id, struct.dependency.extraction_id,
                              struct.blocks, target)
    finally:
        store.close()


def test_v2_overflow_refuses_on_both_entries_with_v1_section_control(long_parent, model_call):
    registry, rev, args = long_parent
    v2 = builder(registry)
    with pytest.raises(ContextualizationError, match="^parent budget exceeded$"):
        v2.build_request(*args)
    with pytest.raises(ContextualizationError, match="^parent budget exceeded$"):
        v2.build_adapted_request(rev, *args)
    v1 = builder(registry, template_id=V1, instruction=INSTRUCTION_V1)
    section = v1.build_adapted_request(rev, *args)
    assert isinstance(section, SectionAnnotationRequest)
    assert section.request.reasoning_effort is None
    plan = build_section_job_plan(section, args[-1], template_id=V1, policy=POLICY)
    assert plan.job_id == jobs.make_section_spec(plan.plan_bytes).job_id


@pytest.mark.parametrize(("template", "instruction", "effort"), [
    (V2, INSTRUCTION_V2, "none"),
    (V2, INSTRUCTION_V2, None),
    (V2, INSTRUCTION_V1, None),
    (V1, INSTRUCTION_V2, None),
    (V1, INSTRUCTION_V1, "none"),
])
def test_section_plan_refuses_reserved_binding_or_effort(
    long_parent, model_call, template, instruction, effort
):
    registry, rev, args = long_parent
    legacy = builder(registry, template_id=V1, instruction=INSTRUCTION_V1)
    built = legacy.build_adapted_request(rev, *args)
    assert isinstance(built, SectionAnnotationRequest)
    chunk = args[-1]
    identity = section_generation_fingerprint(
        built.section.fingerprint, chunk, MODEL, template, instruction, SAMPLING
    )
    candidate = replace(built, generation_fingerprint=identity, request=built.request.model_copy(
        update=dict(instructions=instruction, reasoning_effort=effort,
                    request_id="ctx-" + identity.removeprefix("sha256:")[:32])
    ))
    with pytest.raises(JobPlanError, match="^annotation job plan refused$"):
        build_section_job_plan(candidate, chunk, template_id=template, policy=POLICY)


def test_other_existing_template_preserves_request_and_plan_behavior(parent):
    registry, args = parent
    template = "synthetic-legacy-template"
    instruction = "Summarize the supplied parent for the target."
    built = builder(registry, model=NATIVE, template_id=template,
                    instruction=instruction).build_request(*args)
    assert built.request.reasoning_effort is None
    assert built.request.model == NATIVE
    plan = build_job_plan(built, args[-1], template_id=template, policy=POLICY)
    assert plan.generation_fingerprint == built.generation_fingerprint
