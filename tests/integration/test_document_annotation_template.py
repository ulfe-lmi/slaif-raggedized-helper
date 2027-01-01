"""Approved V2 document annotation over disposable stores and a loopback peer."""

import json
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from unittest.mock import Mock

import pytest

from slaif_raggedized_helper import private_online_serving_document_job as job
from slaif_raggedized_helper.config import RouteCapabilities
from slaif_raggedized_helper.context_artifacts import decode_accepted
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.provenance_records import Restrictions
from test_annotation_command_template import V2, TemplateString, build, v2_plan
from test_contextualization_native_page_inputs import (
    authored_pdf,  # noqa: F401
    no_pdf_work,
    pdf_stores,  # noqa: F401
    pinned_pdf,  # noqa: F401
)
from test_contextualization_owned_reuse import (
    MODEL_ROUTE,
    POLICY,
    _annotation_json,
    _completed_scenario,
    _grounded_context,
    _message_item,
    _widest_source_fragment,
)
from test_private_online_serving_document_annotation import (
    PROMPT_COUNT,
    RESPONSES_PATH,
    _gateway_config,
    _inventory,
    _journal,
    _refused,
    _run,
    document,  # noqa: F401
)
from test_private_online_serving_document_job import (
    PDF_GRANTS,
    RUNTIME,
    assert_refused,
    prepare,
    text_input,  # noqa: F401
)


def _approved_template(approval, template):
    path = Path(approval.authority_path)
    authority = json.loads(path.read_bytes())
    authority["template_id"] = template
    raw = json.dumps(authority).encode()
    path.write_bytes(raw)
    return replace(approval, authority_sha256=sha256(raw).hexdigest())


@pytest.fixture
def v2_document(document):  # noqa: F811
    args, target, _, approval = document
    restrictions = Restrictions(schema_version=1, versions=("v1",))
    prepared = prepare(args, restrictions=restrictions, runtime=RUNTIME)
    plan = v2_plan(prepared.inputs, MODEL_ROUTE, POLICY, RUNTIME)
    approval = _approved_template(approval, V2)
    approval = replace(
        approval, job_id=plan.job_id, plan_sha256=sha256(plan.plan_bytes).hexdigest(),
    )
    fragment = _widest_source_fragment(target)
    block = next(b for b in prepared.inputs.blocks if b.block_id == fragment.block_id)
    return (args, target, plan, approval), block, _grounded_context(fragment)


def _config(peer, **caps):
    config = _gateway_config(peer.port)
    generator = config.generator
    route = generator.route.model_copy(update={"capabilities": RouteCapabilities(**caps)})
    return config.model_copy(update={"generator": generator.model_copy(update={"route": route})})


def _peer(server, block, context):
    label = f"B{block.order}"
    reply = _annotation_json(context, [label])
    return server(_completed_scenario([_message_item("msg_document_v2", reply)]))


def _journal_files(approval):
    root = Path(approval.journal_root)
    return {p.relative_to(root): p.read_bytes() if p.is_file() else None for p in root.rglob("*")}


def test_approved_v2_dispatch_and_durable_original_id_reuse(v2_document, server):
    doc, block, context = v2_document
    args, target, plan, approval = doc
    peer = _peer(server, block, context)
    config = _config(peer, json_mode=True, reasoning_none=True)
    count = Mock(return_value=PROMPT_COUNT)

    first = _run(doc, config, count)
    assert first.result == first.durable_status == "COMPLETE"
    assert first.resume_path == "dispatch"
    assert first.job_id == plan.job_id and first.plan_sha256 == approval.plan_sha256
    assert first.count_invocations == first.adapter_invocations == count.call_count == 1
    assert peer.paths == [RESPONSES_PATH]
    assert count.call_args.args[0] == peer.requests[0].body
    wire = json.loads(peer.requests[0].body)
    assert wire["reasoning"] == {"effort": "none"}
    assert wire["text"] == {"format": {"type": "json_object"}}
    assert wire["max_output_tokens"] == approval.output_reserve
    message, = wire["input"]
    assert (message["type"], message["role"]) == ("message", "user")
    parent, target_input = message["content"]
    assert parent["type"] == target_input["type"] == "input_text"
    assert f"order={block.order} " in parent["text"] and block.block_id in parent["text"]
    assert target.chunk_id in target_input["text"]
    journal = _journal(doc)
    with Store(args[1]) as store:
        member, = store.load(first.container_id.removeprefix("sha256:")).members
        assert sha256(member.data).hexdigest() == first.member_sha256
        accepted = decode_accepted(member.data)
    assert accepted.support_block_ids == (block.block_id,)
    assert accepted.context == context and accepted.target_chunk_id == target.chunk_id

    second = _run(doc, config, count, call_allowance=0)
    assert second.result == second.durable_status == "COMPLETE"
    assert second.resume_path == "reuse"
    assert (second.container_id, second.member_sha256) == (first.container_id, first.member_sha256)
    assert second.count_invocations == second.adapter_invocations == 0
    assert count.call_count == 1 and peer.paths == [RESPONSES_PATH]
    assert _journal(doc) == journal


@pytest.mark.parametrize("case", ["changed-template", "digest", "unknown"])
def test_changed_selection_or_digest_refuses_before_work(v2_document, server, case):
    doc, block, context = v2_document
    approval = doc[3]
    if case == "digest":
        approval = replace(approval, plan_sha256="0" * 64)
    else:
        template = "context-annotation-template-v1" if case == "changed-template" else "unknown"
        approval = _approved_template(approval, template)
    peer = _peer(server, block, context)
    config = _config(peer, json_mode=True, reasoning_none=True)
    _assert_no_work(doc, config, peer, approval=approval)


def _assert_no_work(doc, config, peer, *, call_allowance=1, **overrides):
    before = _inventory(doc), _journal_files(doc[3])
    paths = peer.paths.copy()
    count = Mock(return_value=PROMPT_COUNT)
    receipt = _run(doc, config, count, call_allowance=call_allowance, **overrides)
    _refused(receipt)
    assert receipt.count_invocations == receipt.adapter_invocations == 0
    count.assert_not_called()
    assert peer.paths == paths
    assert (_inventory(doc), _journal_files(doc[3])) == before


@pytest.mark.parametrize("capability", ["json_mode", "reasoning_none"])
@pytest.mark.parametrize("declared", [False, None])
def test_route_requires_both_capabilities_on_fresh_run_and_reuse(
    v2_document, server, capability, declared,
):
    doc, block, context = v2_document
    peer = _peer(server, block, context)
    caps = dict(json_mode=True, reasoning_none=True)
    if declared is None:
        del caps[capability]
    else:
        caps[capability] = declared
    unqualified = _config(peer, **caps)
    _assert_no_work(doc, unqualified, peer)
    count = Mock(return_value=PROMPT_COUNT)
    assert _run(doc, _config(peer, json_mode=True, reasoning_none=True), count).result == "COMPLETE"
    assert count.call_count == 1 and peer.paths == [RESPONSES_PATH]
    _assert_no_work(doc, unqualified, peer, call_allowance=0)


@pytest.mark.parametrize("template", ["unknown", None, TemplateString(V2)])
def test_invalid_preparation_template_refuses_before_store_open(text_input, monkeypatch, template):  # noqa: F811
    load = Mock(side_effect=AssertionError("the refusal test reached store admission"))
    monkeypatch.setattr(job.bundles, "verified_bundle_inputs", load)
    assert_refused(text_input[0], template_id=template)
    load.assert_not_called()


def test_v2_preparation_refuses_other_adapter_before_store_open(text_input, monkeypatch):  # noqa: F811
    load = Mock(side_effect=AssertionError("the refusal test reached store admission"))
    monkeypatch.setattr(job.bundles, "verified_bundle_inputs", load)
    assert_refused(text_input[0], template_id=V2, model=MODEL_ROUTE.model_copy(
        update={"adapter": "direct-llama"},
    ))
    load.assert_not_called()


def test_v2_preparation_preserves_native_pdf_pin(pinned_pdf, monkeypatch):  # noqa: F811
    args, verified, pin = pinned_pdf
    no_pdf_work(monkeypatch)
    prepared = prepare(args, grants=PDF_GRANTS, native_page_sha256=pin, template_id=V2)
    assert prepared.plan == v2_plan(prepared.inputs, MODEL_ROUTE, POLICY)
    assert prepared.inputs.native_page.native_page_sha256 == pin
    assert prepared.inputs.target == verified.chunks[0]
    assert build(prepared.inputs, prepared.builder).request.reasoning_effort == "none"
    for wrong_pin in (None, "0" * 64):
        assert_refused(args, grants=PDF_GRANTS, native_page_sha256=wrong_pin, template_id=V2)
