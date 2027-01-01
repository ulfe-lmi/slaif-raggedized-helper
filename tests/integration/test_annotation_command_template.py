"""Trusted template selection through pure whole-parent command admission."""

import json
from unittest.mock import Mock

import pytest

from slaif_raggedized_helper import context_command_builder as command
from slaif_raggedized_helper import context_job_plan, jobs
from slaif_raggedized_helper.context_generation import ParentRequestBuilder
from slaif_raggedized_helper.context_order_labels import (
    ANNOTATION_INSTRUCTION_V2,
    ANNOTATION_TEMPLATE_ID_V2,
)
from slaif_raggedized_helper.model_clients.direct import DirectNativeGenerator
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator

from test_contextualization_command_builder import _admitted, _rebuild
from test_contextualization_owned_reuse import MODEL_ROUTE, POLICY
from test_contextualization_section_command_builder import _rebuild_section, _section_admitted
from test_parent_request_seam_composition import SAMPLING, TEMPLATE_ID

V2 = ANNOTATION_TEMPLATE_ID_V2


def build(bundle, builder):
    return builder.build_request(
        bundle.revision.revision_id, bundle.dependency.extraction_id,
        bundle.blocks, bundle.target,
    )


def v2_plan(bundle, model, policy, runtime=None):
    builder = ParentRequestBuilder(
        bundle.registry, grants=bundle.grants, restrictions=bundle.restrictions,
        model=model, template_id=V2, instruction=ANNOTATION_INSTRUCTION_V2,
        sampling=SAMPLING, deadline_seconds=30.0,
    )
    return context_job_plan.build_job_plan(
        build(bundle, builder), bundle.target, template_id=V2, policy=policy, runtime=runtime,
    )


@pytest.fixture
def plans(tmp_path):
    bundle, _, v1, *_ = _admitted(tmp_path)
    return bundle, v1, v2_plan(bundle, MODEL_ROUTE, POLICY)


@pytest.fixture(autouse=True)
def no_adapter_calls(monkeypatch):
    dispatch = Mock(side_effect=AssertionError("unexpected adapter call"))
    monkeypatch.setattr(DirectNativeGenerator, "generate", dispatch)
    monkeypatch.setattr(GatewayGenerator, "generate", dispatch)
    monkeypatch.setattr(GatewayGenerator, "generate_guarded", dispatch)
    yield
    dispatch.assert_not_called()


def test_explicit_v2_and_default_v1_rebuild_exact_plans(plans):
    bundle, v1, v2 = plans
    for template, plan, options, effort in (
        (TEMPLATE_ID, v1, {}, None),
        (TEMPLATE_ID, v1, {"template_id": TEMPLATE_ID}, None),
        (V2, v2, {"template_id": V2}, "none"),
    ):
        request = build(bundle, _rebuild(bundle, plan.plan_bytes, **options))
        assert request.request.reasoning_effort == effort
        assert context_job_plan.build_job_plan(
            request, bundle.target, template_id=template, policy=POLICY,
        ) == plan


class TemplateString(str):
    pass


@pytest.mark.parametrize("template_id", [None, [], True, V2 + " ", TemplateString(V2)])
def test_malformed_template_refused(plans, template_id):
    bundle, _, v2 = plans
    with pytest.raises(command.CommandBuilderError) as caught:
        _rebuild(bundle, v2.plan_bytes, template_id=template_id)
    assert caught.value.code == "identity"


@pytest.mark.parametrize("case", ["default", "v1-plan", "instruction", "fingerprint", "adapter"])
def test_mismatched_trusted_selection_or_plan_refused(plans, case):
    bundle, v1, v2 = plans
    options = {"template_id": V2}
    data = json.loads(v2.plan_bytes)
    expected = "plan"
    if case == "default":
        options.clear()
    elif case == "v1-plan":
        data = json.loads(v1.plan_bytes)
    elif case == "instruction":
        data["instruction_sha256"] = json.loads(v1.plan_bytes)["instruction_sha256"]
    elif case == "fingerprint":
        data["policy"] = "sha256:" + "f" * 64
    else:
        data["adapter"] = "native-completion"
        options["model"] = MODEL_ROUTE.model_copy(update={"adapter": data["adapter"]})
        expected = "request"
    with pytest.raises(command.CommandBuilderError) as caught:
        _rebuild(bundle, jobs._json(data), **options)
    assert caught.value.code == expected


@pytest.mark.parametrize(
    ("overrides", "code"),
    [({"end": 1.0, "clock": lambda: 1.0}, "expired"), ({"output_reserve": 159}, "output")],
)
def test_v2_expiry_and_output_reserve_precede_admission(plans, monkeypatch, overrides, code):
    bundle, _, v2 = plans
    admit = Mock(side_effect=AssertionError("unexpected worker admission"))
    monkeypatch.setattr(command.cw, "_admit", admit)
    with pytest.raises(command.CommandBuilderError) as caught:
        _rebuild(bundle, v2.plan_bytes, template_id=V2, **overrides)
    assert caught.value.code == code
    admit.assert_not_called()


def test_sections_rebuild_v1_and_refuse_v2_labels(tmp_path, plans):
    section_root = tmp_path / "section"
    section_root.mkdir(mode=0o700)
    section, _, section_plan, *_ = _section_admitted(section_root)
    bundle, _, v2 = plans
    assert type(_rebuild_section(section, section_plan.plan_bytes)) is ParentRequestBuilder
    data = json.loads(section_plan.plan_bytes)
    data["template_id"] = V2
    data["instruction_sha256"] = json.loads(v2.plan_bytes)["instruction_sha256"]
    for supplied, raw in (
        (section, jobs._json(data)),
        (bundle, v2.plan_bytes),
    ):
        with pytest.raises(command.CommandBuilderError) as caught:
            _rebuild_section(supplied, raw)
        assert caught.value.code == "plan"
    with pytest.raises(command.CommandBuilderError) as caught:
        _rebuild(section, section_plan.plan_bytes, template_id=V2)
    assert caught.value.code == "plan"
