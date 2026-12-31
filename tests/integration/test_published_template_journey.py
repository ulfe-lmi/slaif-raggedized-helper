"""Approved whole-parent V2 annotation through published native PDF HTTP serving."""

from dataclasses import replace
from hashlib import sha256
import json
import time

import pytest

from slaif_raggedized_helper.context_artifacts import decode_accepted
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_online_serving_annotation_authority import (
    read_approved_serving_annotation_authority,
)
from slaif_raggedized_helper.provenance_records import Restrictions
from test_annotation_command_template import V2, v2_plan
from test_document_annotation_template import _approved_template, _config, _journal_files, _peer
from test_private_native_annotation_journey import native_document as native_pdf_source  # noqa: F401
from test_private_online_serving_document_annotation import POLICY, RESPONSES_PATH
from test_private_online_serving_document_job import prepare
import test_private_online_serving_native_page as native_http
from test_private_online_serving_native_page import (  # noqa: F401 - shared journey fixtures
    GRANTS,
    app_data,
    authored_pdf,
    completed_native,
    cpu_query_activity,
    declaration,
    encoder,
    pdf_stores,
    pinned_pdf,
    published_native,
    published_native_plan,
    restore_owned_directories,
)


@pytest.fixture
def native_document(native_pdf_source):  # noqa: F811
    (args, target, _, approval), verified, pin = native_pdf_source
    prepared = prepare(
        args, grants=GRANTS, restrictions=Restrictions(schema_version=1, versions=("v1",)),
        native_page_sha256=pin,
    )
    plan = v2_plan(prepared.inputs, approval.model, POLICY)
    approval = replace(
        _approved_template(approval, V2),
        job_id=plan.job_id,
        plan_sha256=sha256(plan.plan_bytes).hexdigest(),
    )
    return (args, target, plan, approval), verified, pin


@pytest.fixture
def native_peer(native_document, server):
    _, verified, _ = native_document
    # The V2 peer replies with the short B-order label for this original block.
    peer = _peer(server, verified.blocks[0], "AAAA")
    return peer, _config(peer, json_mode=True, reasoning_none=True)


def test_published_v2_native_pdf_search_answer_and_reopen(
    published_native_plan, published_native, cpu_query_activity, pdf_stores,  # noqa: F811
    native_document, native_peer, tmp_path, monkeypatch,
):
    (args, target, plan, approval), verified, pin = native_document
    peer, _ = native_peer
    publication = published_native
    receipt = publication.receipt
    assert receipt.resume_path == "dispatch"
    request, = peer.requests
    wire = json.loads(request.body)
    assert wire["reasoning"] == {"effort": "none"}
    message, = wire["input"]
    parent, target_input = message["content"]
    assert [(block.page_ref, block.text) for block in verified.blocks] == [
        ("page:1", "AAAA\n"), ("page:2", "BBBBB\n"),
    ]
    assert all(block.block_id in parent["text"] for block in verified.blocks)
    assert target.chunk_id in target_input["text"]

    end = time.monotonic() + 20
    current = read_approved_serving_annotation_authority(
        approval.authority_path, approval.authority_sha256, end,
    )
    assert current == publication.authority
    assert current.template_id == json.loads(plan.plan_bytes)["template_id"] == V2
    owner, = publication.owners
    assert (owner.chunk_id, owner.plan_bytes, str(owner.journal_root)) == (
        target.chunk_id, plan.plan_bytes, approval.journal_root,
    )
    assert owner.builder._native_page.native_page_sha256 == pin
    assert (receipt.job_id, receipt.plan_sha256) == (approval.job_id, approval.plan_sha256)
    with Store._open_existing(args[1], end=end) as store:
        member, = store.load(receipt.container_id.removeprefix("sha256:")).members
        assert sha256(member.data).hexdigest() == receipt.member_sha256
        accepted = decode_accepted(member.data)
    assert accepted.support_block_ids == (verified.blocks[0].block_id,)
    assert accepted.context == "AAAA" and accepted.target_chunk_id == target.chunk_id

    journal = _journal_files(approval)
    native_http.test_checked_published_native_pdf_search_answer_and_reopen(
        published_native_plan, publication, cpu_query_activity, pdf_stores, tmp_path, monkeypatch,
    )
    assert peer.paths == [RESPONSES_PATH]
    assert _journal_files(approval) == journal
