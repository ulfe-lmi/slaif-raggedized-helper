"""Synthetic V2 wire labels and durable original support readback."""

import hashlib
import json
from dataclasses import replace

import pytest
from test_annotation_template_request import INSTRUCTION_V1, V1, V2, builder, long_parent  # noqa: F401
from test_contextualization_owned_resume import _resume
from test_contextualization_owned_reuse import (
    MODEL_ROUTE,
    POLICY,
    POLICY_OTHER,
    _annotation_json,
    _completed_scenario,
    _journal_root,
    _message_item,
    _read_journal,
    _store_root,
)
from test_parent_request_seam_composition import (
    GRANTS_NARROW,
    GRANTS_OK,
    MODEL_NAME,
    SYNTHETIC_API_KEY,
    build_three_block_journey,
)

from slaif_raggedized_helper import context_artifacts as ca
from slaif_raggedized_helper import context_validation as cv
from slaif_raggedized_helper import context_worker as cw
from slaif_raggedized_helper import derived_store
from slaif_raggedized_helper.context_generation import SectionAnnotationRequest
from slaif_raggedized_helper.context_job_plan import build_job_plan
from slaif_raggedized_helper.config import GeneratorConfig, RouteCapabilities, RouteConfig
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.schema import CompletionOutcome, GeneratorResult

CONTEXT = "Set AB-17 to version v2.4 and use a 12 V supply."


@pytest.fixture
def original(tmp_path):
    store, rev, structure, _, registry, result = build_three_block_journey(tmp_path)
    try:
        yield rev, registry, structure.blocks, result.chunks[0]
    finally:
        store.close()


def _validate(original, configured, supports, context=CONTEXT, review=False):
    rev, registry, blocks, target = original
    built = configured.build_adapted_request(rev, rev.revision_id, target.extraction_id,
                                             blocks, target)
    view = built.section if isinstance(built, SectionAnnotationRequest) else built.parent
    return cv.validate_result(
        builder=configured,
        expected=built.request,
        result=GeneratorResult(request_id=built.request.request_id,
                               outcome=CompletionOutcome.TERMINAL,
                               text=_annotation_json(context, supports, review)),
        original=rev,
        registry=registry,
        approved_blocks=blocks,
        target=target,
        grants=GRANTS_OK,
        restrictions=None,
        original_view_fingerprint=view.fingerprint,
        generation_fingerprint=built.generation_fingerprint,
    )


@pytest.mark.parametrize(("supports", "context", "review", "status", "reason"), [
    (["B100"], CONTEXT, False, "rejected", "view"),
    (["B2", "B2"], CONTEXT, False, "rejected", "output"),
    (["B2", "<original>"], CONTEXT, False, "rejected", "view"),
    (["<original>"], CONTEXT, False, "rejected", "view"),
    (["B02"], CONTEXT, False, "rejected", "view"),
    ([2], CONTEXT, False, "rejected", "output"),
    (["B0"], CONTEXT.replace("12 V", "24 V"), False, "rejected", "facts"),
    (["B100"], CONTEXT, True, "needs_review", "review"),
])
def test_v2_wire_refusals(original, supports, context, review, status, reason):
    _, registry, blocks, _ = original
    supports = [blocks[0].block_id if entry == "<original>" else entry for entry in supports]
    outcome = _validate(original, builder(registry), supports, context, review)
    assert (outcome.status, outcome.reason, outcome.accepted) == (status, reason, None)


def test_v1_whole_parent_expects_original_ids(original):
    _, registry, blocks, _ = original
    configured = builder(registry, template_id=V1, instruction=INSTRUCTION_V1)
    result = _validate(original, configured, [blocks[0].block_id])
    assert result.status == "accepted"
    assert result.accepted.support_block_ids == (blocks[0].block_id,)
    assert _validate(original, configured, ["B0"]).reason == "view"


def test_v1_section_expects_exposed_original_ids(long_parent):  # noqa: F811
    registry, rev, args = long_parent
    _, _, blocks, target = args
    configured = builder(registry, template_id=V1, instruction=INSTRUCTION_V1)
    built = configured.build_adapted_request(rev, *args)
    assert isinstance(built, SectionAnnotationRequest)
    support = built.section.selection.selected[-1]
    result = _validate((rev, registry, blocks, target), configured, [support.block_id],
                       context="The guide covers the warmup procedure.")
    assert result.status == "accepted"
    assert result.accepted.support_block_ids == (support.block_id,)
    result = _validate((rev, registry, blocks, target), configured, [f"B{support.order}"],
                       context="The guide covers the warmup procedure.")
    assert (result.status, result.reason) == ("rejected", "view")


def test_v2_owner_completes_reads_back_and_refuses_changed_inputs(
    original, tmp_path, server, monkeypatch
):
    rev, registry, blocks, target = original
    configured = builder(registry, model=MODEL_ROUTE)
    built = configured.build_request(rev.revision_id, target.extraction_id, blocks, target)
    plan = build_job_plan(built, target, template_id=V2, policy=POLICY)
    response = _annotation_json(CONTEXT, ["B2", "B0"])
    scenario = _completed_scenario([_message_item("m_label", response)])

    def qualified_response(handler, request):
        assert json.loads(request.body)["reasoning"] == {"effort": "none"}
        scenario(handler, request)

    srv = server(qualified_response)
    generator = GatewayGenerator(
        GeneratorConfig(
            route=RouteConfig(
                base_url=f"{srv.url}/v1", model=MODEL_NAME, timeout_seconds=5.0,
                capabilities=RouteCapabilities(json_mode=True, reasoning_none=True),
            ),
            context_expected_tokens=2048, output_reserve_tokens=256,
            deadline_seconds=30.0, max_retries=0,
        ),
        api_key=SYNTHETIC_API_KEY,
    )
    root = _journal_root(tmp_path, "journal")
    store_root = _store_root(tmp_path, "artifacts")
    inputs = dict(rev_a=rev, registry=registry, blocks=blocks, target=target, template_id=V2)
    with derived_store.Store(store_root) as store:
        with _resume(root, plan.plan_bytes, configured, generator, **inputs, store=store) as done:
            assert (done.path, done.durable_status, done.adapter_invocations) == (
                "dispatch", "COMPLETE", 1,
            )
        snapshot = store.load(done.container_id.removeprefix("sha256:"))
        assert len(snapshot.members) == 1
        member = snapshot.members[0].data
        decoded = ca.decode_accepted(member)
        assert decoded.support_block_ids == (blocks[2].block_id, blocks[0].block_id)
        assert decoded.context == CONTEXT
        assert decoded.request_id == built.request.request_id
        assert decoded.original_view_fingerprint == built.parent.fingerprint
        assert decoded.generation_fingerprint == built.generation_fingerprint

    reuse_inputs = dict(
        original=rev, registry=registry, approved_blocks=blocks, target=target,
        grants=GRANTS_OK, restrictions=None, template_id=V2, policy=POLICY,
    )
    before = _read_journal(root, plan.plan_bytes)
    with derived_store.Store(store_root) as store:
        with cw.owned_annotation_reuse(
            root, plan.plan_bytes, configured, **reuse_inputs, store=store
        ) as reused:
            assert reused.status == "COMPLETE"
            assert reused.accepted == decoded

        with _resume(root, plan.plan_bytes, configured, generator, **inputs, store=store,
                     call_allowance=0) as resumed:
            assert (resumed.path, resumed.adapter_invocations, resumed.container_id) == (
                "reuse", 0, done.container_id,
            )

        for changes, code in (({"policy": POLICY_OTHER}, "retry"),
                              ({"grants": GRANTS_NARROW}, "identity")):
            with pytest.raises(cw.ContextWorkerError) as caught:
                with cw.owned_annotation_reuse(
                    root, plan.plan_bytes, configured, **(reuse_inputs | changes), store=store
                ):
                    pytest.fail("changed inputs admitted")
            assert caught.value.code == code

        # The decoder fault models a bounded record with a label occupying
        # an original-ID field. Full readback refuses it.
        changed = replace(decoded, support_block_ids=("B2", blocks[0].block_id))
        with monkeypatch.context() as patch:
            patch.setattr(ca, "decode_accepted", lambda data: changed)
            with pytest.raises(cw.ContextWorkerError) as caught:
                with cw.owned_annotation_reuse(
                    root, plan.plan_bytes, configured, **reuse_inputs, store=store
                ):
                    pytest.fail("changed support admitted")
            assert caught.value.code == "artifact"

        # A changed object containing reordered valid support IDs is still
        # inconsistent with the journal-bound immutable artifact.
        object_path = store_root / "derived/v1/objects" / hashlib.sha256(member).hexdigest()
        object_path.chmod(0o600)
        object_path.write_bytes(ca.encode_accepted(replace(
            decoded, support_block_ids=tuple(reversed(decoded.support_block_ids)),
        )))
        with pytest.raises(cw.ContextWorkerError) as caught:
            with cw.owned_annotation_reuse(
                root, plan.plan_bytes, configured, **reuse_inputs, store=store
            ):
                pytest.fail("changed artifact admitted")
        assert caught.value.code == "artifact"

    assert _read_journal(root, plan.plan_bytes) == before
    assert srv.count("/v1/responses") == 1
