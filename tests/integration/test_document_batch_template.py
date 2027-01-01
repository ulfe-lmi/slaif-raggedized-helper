"""Approved whole-parent V2 preparation and readback with synthetic native inputs."""

from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import time
from unittest.mock import Mock

import pytest

from slaif_raggedized_helper import enriched_retrieval
from slaif_raggedized_helper.context_artifacts import decode_accepted
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.provenance_records import Restrictions
from test_annotation_command_template import V2, v2_plan
from test_contextualization_native_page_inputs import (
    GRANTS,
    authored_pdf,  # noqa: F401
    pdf_stores,  # noqa: F401
    pinned_pdf,  # noqa: F401
)
from test_document_annotation_template import _approved_template, _config, _journal_files, _peer
from test_parent_request_seam_composition import TEMPLATE_ID
from test_private_document_batch_owner import _prepare as prepare_owner
from test_private_document_batch_owner import _refused as owner_refused
from test_private_native_annotation_journey import native_document  # noqa: F401
from test_private_online_serving_document_annotation import (
    PROMPT_COUNT,
    POLICY,
    RESPONSES_PATH,
    _change_authority,
    _inventory,
    _refused,
    _run,
)
from test_private_online_serving_document_job import prepare
from test_private_online_serving_document_packet import _prepare as prepare_packet
from test_private_online_serving_document_packet import _refused as packet_refused
from test_private_online_serving_document_packet import paths  # noqa: F401


@pytest.fixture
def approved_pdf_v2(native_document):  # noqa: F811
    (args, target, _, approval), verified, pin = native_document
    inputs = prepare(
        args, grants=GRANTS, restrictions=Restrictions(schema_version=1, versions=("v1",)),
        native_page_sha256=pin,
    ).inputs
    plan = v2_plan(inputs, approval.model, POLICY)
    approval = _approved_template(approval, V2)
    return (args, target, plan, replace(
        approval, job_id=plan.job_id, plan_sha256=sha256(plan.plan_bytes).hexdigest(),
    )), verified.blocks[0], pin


def test_packet_annotation_and_batch_owner_share_approved_v2(approved_pdf_v2, paths, server):  # noqa: F811
    case, block, pin = approved_pdf_v2
    args, target, plan, approval = case
    peer = _peer(server, block, "AAAA")
    config = _config(peer, json_mode=True, reasoning_none=True)
    count = Mock(return_value=PROMPT_COUNT)
    end = time.monotonic() + 20
    packet = prepare_packet(case, paths, end=end, native_page_sha256=pin)
    assert packet.plan_bytes == plan.plan_bytes
    assert json.loads(packet.plan_bytes)["template_id"] == V2
    assert packet.reference.job_id == approval.job_id == plan.job_id
    assert packet.reference.plan_sha256 == approval.plan_sha256
    assert packet.reference.native_page_sha256 == pin
    assert not peer.paths and not _journal_files(approval)

    receipt = _run(case, config, count, end=end, native_page_sha256=pin)
    assert receipt.result == receipt.durable_status == "COMPLETE"
    assert receipt.resume_path == "dispatch"
    assert (receipt.job_id, receipt.plan_sha256) == (plan.job_id, approval.plan_sha256)
    assert receipt.count_invocations == receipt.adapter_invocations == count.call_count == 1
    assert peer.paths == [RESPONSES_PATH]
    assert peer.requests[0].body == count.call_args.args[0]
    assert json.loads(peer.requests[0].body)["reasoning"] == {"effort": "none"}

    before = _inventory(case), _journal_files(approval)
    with Store._open_existing(args[1], end=end) as store:
        member, = store.load(receipt.container_id.removeprefix("sha256:")).members
        assert sha256(member.data).hexdigest() == receipt.member_sha256
        accepted = decode_accepted(member.data)
        assert accepted.support_block_ids == (block.block_id,)
        assert accepted.target_chunk_id == target.chunk_id and accepted.context == "AAAA"

        def borrow(until):
            assert until is end
            return store

        prepared = prepare_owner(case, borrow, end=end, native_page_sha256=pin)
        owner = prepared.request
        assert owner.plan_bytes == packet.plan_bytes
        assert owner.template_id == prepared.authority.template_id == V2
        assert owner.builder._native_page.native_page_sha256 == pin
        rendered, evidence = enriched_retrieval._owned_enriched_text_complete(**vars(owner))
        assert rendered.chunk_id == target.chunk_id and rendered.text.endswith(target.text)
        assert (evidence.job_id, evidence.plan_sha256, evidence.accepted_member_sha256) == (
            receipt.job_id, receipt.plan_sha256, receipt.member_sha256,
        )

    reused = _run(case, config, count, end=end, native_page_sha256=pin, call_allowance=0)
    assert reused.result == reused.durable_status == "COMPLETE"
    assert reused.resume_path == "reuse"
    assert (reused.container_id, reused.member_sha256) == (
        receipt.container_id, receipt.member_sha256,
    )
    assert reused.count_invocations == reused.adapter_invocations == 0
    assert count.call_count == 1 and peer.paths == [RESPONSES_PATH]
    assert (_inventory(case), _journal_files(approval)) == before
    assert all(not Path(path).exists() for path in paths.values())


@pytest.mark.parametrize("change", ["authority", "template", "approval-digest", "native-pin"])
def test_changed_approval_inputs_refuse_without_calls_or_writes(
    approved_pdf_v2, paths, server, change,  # noqa: F811
):
    case, block, pin = approved_pdf_v2
    approval = case[3]
    if change == "authority":
        _change_authority(approval)
    elif change == "template":
        approval = _approved_template(approval, TEMPLATE_ID)
    elif change == "approval-digest":
        approval = replace(approval, plan_sha256="0" * 64)
    else:
        pin = "0" * 64

    peer = _peer(server, block, "AAAA")
    config = _config(peer, json_mode=True, reasoning_none=True)
    count = Mock(return_value=PROMPT_COUNT)
    authority_path = Path(approval.authority_path)
    before = _inventory(case), _journal_files(approval), authority_path.read_bytes()
    options = dict(approval=approval, native_page_sha256=pin)
    packet_refused(case, paths, **options)
    owner_refused(case, **options)
    receipt = _run(case, config, count, **options)
    _refused(receipt)
    assert receipt.count_invocations == receipt.adapter_invocations == 0
    count.assert_not_called()
    assert not peer.paths
    assert (_inventory(case), _journal_files(approval), authority_path.read_bytes()) == before
    assert all(not Path(path).exists() for path in paths.values())
