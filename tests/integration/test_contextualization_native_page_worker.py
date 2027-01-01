"""Pinned synthetic native PDF through private v2 admission and result validation."""

import json
from dataclasses import replace

import pytest

from slaif_raggedized_helper import context_command_builder as ccb
from slaif_raggedized_helper import context_job_plan as cjp
from slaif_raggedized_helper import context_validation as cv
from slaif_raggedized_helper import context_worker as cw
from slaif_raggedized_helper import provenance_records as p
from slaif_raggedized_helper.schema import CompletionOutcome, GeneratorResult, fingerprint
from test_contextualization_command_builder import _admitted as text_admitted
from test_contextualization_command_builder import _rebuild
from test_contextualization_native_page_inputs import (
    authored_pdf,  # noqa: F401 - dependency of pinned_pdf
    no_pdf_work,
    open_input,
    pdf_stores,  # noqa: F401 - dependency of pinned_pdf
    pinned_pdf,  # noqa: F401 - independently compared original
)
from test_contextualization_owned_reuse import MODEL_ROUTE, POLICY
from test_contextualization_section_command_builder import _rebuild_section, _section_admitted
from test_parent_request_seam_composition import TEMPLATE_ID, make_builder


@pytest.fixture
def worker_input(pinned_pdf, monkeypatch):  # noqa: F811 - imported pytest fixture
    args, verified, pin = pinned_pdf
    with monkeypatch.context() as guards:
        no_pdf_work(guards)
        with open_input(args, native_page_sha256=pin) as bundle:
            assert bundle.revision == verified.revision
            assert bundle.blocks == verified.blocks
    plain = make_builder(bundle.registry, grants=bundle.grants, model=MODEL_ROUTE)
    planned = plain.build_request(
        bundle.revision.revision_id, bundle.dependency.extraction_id,
        bundle.blocks, bundle.target,
    )
    plan = cjp.build_job_plan(planned, bundle.target, template_id=TEMPLATE_ID, policy=POLICY)
    return bundle, plan, plain, planned


def _admit(builder, bundle, plan_bytes):
    return cw._admit(
        plan_bytes, builder, bundle.revision, bundle.registry, bundle.blocks,
        bundle.target, bundle.grants, bundle.restrictions, TEMPLATE_ID, POLICY, None,
    )


def _validate(builder, bundle, built, **overrides):
    support = bundle.blocks[0].block_id
    result = GeneratorResult(
        request_id=built.request.request_id,
        outcome=CompletionOutcome.TERMINAL,
        text=json.dumps({"context": "AAAA", "support_block_ids": [support], "needs_review": False}),
    )
    fields = dict(
        builder=builder, expected=built.request, result=result, original=bundle.revision,
        registry=bundle.registry, approved_blocks=bundle.blocks, target=bundle.target,
        grants=bundle.grants, restrictions=bundle.restrictions,
        original_view_fingerprint=built.parent.fingerprint,
        generation_fingerprint=built.generation_fingerprint,
    )
    fields.update(overrides)
    return cv.validate_result(**fields)


def _assert_scope_refusal(builder, bundle, plan, built):
    with pytest.raises(cw.ContextWorkerError) as error:
        _admit(builder, bundle, plan.plan_bytes)
    assert error.value.code == "scope"
    outcome = _validate(builder, bundle, built)
    assert (outcome.status, outcome.reason, outcome.accepted) == ("rejected", "scope", None)


def test_pinned_pdf_reconstructs_and_validates_exact_whole_parent(worker_input, monkeypatch):
    bundle, plan, _, planned = worker_input
    no_pdf_work(monkeypatch)

    def unexpected_adaptation(*args, **kwargs):
        pytest.fail("the pinned PDF worker used the adaptive entry")

    monkeypatch.setattr(cw.ParentRequestBuilder, "build_adapted_request", unexpected_adaptation)
    builder = _rebuild(bundle, plan.plan_bytes)
    assert type(builder) is cw.ParentRequestBuilder
    assert builder._native_page is bundle.native_page
    admitted = _admit(builder, bundle, plan.plan_bytes)
    assert admitted.parent == planned.parent
    assert admitted.generation_fingerprint == planned.generation_fingerprint
    assert cjp.build_job_plan(
        admitted, bundle.target, template_id=TEMPLATE_ID, policy=POLICY
    ) == plan
    assert [(block.page_ref, block.text) for block in admitted.parent.blocks] == [
        ("page:1", "AAAA\n"), ("page:2", "BBBBB\n"),
    ]
    outcome = _validate(builder, bundle, admitted)
    assert outcome.status == "accepted"
    assert outcome.accepted is not None
    assert outcome.accepted.target_chunk_id == bundle.target.chunk_id
    assert outcome.accepted.support_block_ids == (bundle.blocks[0].block_id,)

    changed_request = admitted.request.model_copy(
        update={"deadline_seconds": admitted.request.deadline_seconds / 2}
    )
    mismatch = _validate(builder, bundle, admitted, expected=changed_request)
    assert (mismatch.status, mismatch.reason, mismatch.accepted) == ("rejected", "identity", None)
    bad_output = GeneratorResult(
        request_id=admitted.request.request_id, outcome=CompletionOutcome.TERMINAL, text="{}"
    )
    rejected = _validate(builder, bundle, admitted, result=bad_output)
    assert (rejected.status, rejected.reason, rejected.accepted) == ("rejected", "output", None)


def test_unpinned_pdf_refuses_at_command_worker_and_validation(worker_input):
    bundle, plan, plain, planned = worker_input
    missing = replace(bundle, native_page=None)
    with pytest.raises(ccb.CommandBuilderError) as error:
        _rebuild(missing, plan.plan_bytes)
    assert error.value.code == "scope"
    _assert_scope_refusal(plain, missing, plan, planned)


@pytest.mark.parametrize("change", ["nominal_type", "pin", "bundle", "dependency"])
def test_changed_binding_refuses(worker_input, change):
    bundle, plan, _, _ = worker_input
    builder = _rebuild(bundle, plan.plan_bytes)
    admitted = _admit(builder, bundle, plan.plan_bytes)
    binding = bundle.native_page
    if change == "nominal_type":
        changed = object()
    elif change == "pin":
        changed = replace(binding, native_page_sha256="0" * 64)
    elif change == "bundle":
        changed = replace(binding, bundle_id="0" * 64)
    else:
        dependency = binding.dependency.model_copy(update={"definition": "different extraction"})
        changed = replace(binding, dependency=dependency)
        bundle = replace(bundle, dependency=dependency)
    with pytest.raises(ccb.CommandBuilderError) as error:
        _rebuild(replace(bundle, native_page=changed), plan.plan_bytes)
    assert error.value.code == "scope"
    builder._native_page = changed
    _assert_scope_refusal(builder, bundle, plan, admitted)


@pytest.mark.parametrize("change", ["target", "original", "unapproved", "reordered", "incomplete"])
def test_changed_bound_inputs_refuse(worker_input, change):
    bundle, plan, _, _ = worker_input
    builder = _rebuild(bundle, plan.plan_bytes)
    admitted = _admit(builder, bundle, plan.plan_bytes)
    if change == "target":
        other_policy = fingerprint({"kind": "owned alternate chunk policy"})
        other = bundle.target.model_copy(update={"policy_id": other_policy})
        other = other.model_copy(update={"chunk_id": p.chunk_id(other)})
        assert bundle.registry.bind_chunk(other) == bundle.scope
        bundle = replace(bundle, target=other)
        # A real v2 plan for the alternate target still requires its own binding.
        planned = builder.build_request(
            other.revision_id, other.extraction_id, bundle.blocks, other
        )
        plan = cjp.build_job_plan(planned, other, template_id=TEMPLATE_ID, policy=POLICY)
    elif change in ("original", "unapproved"):
        update = (
            {"display_uri": "urn:other-owned-pdf"} if change == "original"
            else {"processing_approved": False}
        )
        source = bundle.revision.source.model_copy(update=update)
        bundle = replace(bundle, revision=bundle.revision.model_copy(update={"source": source}))
    elif change == "reordered":
        bundle = replace(bundle, blocks=bundle.blocks[::-1])
    else:
        bundle = replace(bundle, blocks=bundle.blocks[:1])
    _assert_scope_refusal(builder, bundle, plan, admitted)


def test_native_binding_refuses_for_text(worker_input, tmp_path):
    native, _, _, _ = worker_input
    bundle, _, plan, *_ = text_admitted(tmp_path)
    builder = _rebuild(bundle, plan.plan_bytes)
    admitted = _admit(builder, bundle, plan.plan_bytes)
    with pytest.raises(ccb.CommandBuilderError) as error:
        _rebuild(replace(bundle, native_page=native.native_page), plan.plan_bytes)
    assert error.value.code == "scope"
    builder._native_page = native.native_page
    _assert_scope_refusal(builder, bundle, plan, admitted)


def test_native_pdf_refuses_real_v3_plan_and_result(worker_input, tmp_path):
    bundle, plan, _, _ = worker_input
    builder = _rebuild(bundle, plan.plan_bytes)
    admitted = _admit(builder, bundle, plan.plan_bytes)
    _, section, section_plan, *_ = _section_admitted(tmp_path)
    with pytest.raises(ccb.CommandBuilderError) as command_refusal:
        _rebuild_section(bundle, section_plan.plan_bytes)
    assert command_refusal.value.code == "scope"
    with pytest.raises(cw.ContextWorkerError) as worker_refusal:
        _admit(builder, bundle, section_plan.plan_bytes)
    assert worker_refusal.value.code == "scope"
    section_result = GeneratorResult(
        request_id=section.request.request_id,
        outcome=CompletionOutcome.TERMINAL,
        text="{}",
    )
    outcome = _validate(
        builder, bundle, admitted, expected=section.request, result=section_result,
        original_view_fingerprint=section.section.fingerprint,
        generation_fingerprint=section.generation_fingerprint,
    )
    assert (outcome.status, outcome.reason, outcome.accepted) == ("rejected", "identity", None)
