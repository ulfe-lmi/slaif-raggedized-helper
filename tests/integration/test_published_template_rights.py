"""Current-rights enforcement for a published whole-parent V2 native PDF."""

from hashlib import sha256
import json

import test_private_online_serving_connection as policy_selection
import test_private_online_serving_native_page as native_http
from test_document_annotation_template import _journal_files
from test_published_template_journey import (  # noqa: F401 - shared journey fixtures
    V2,
    app_data,
    authored_pdf,
    completed_native,
    cpu_query_activity,
    declaration,
    encoder,
    native_document,
    native_pdf_source,
    native_peer,
    pdf_stores,
    pinned_pdf,
    published_native,
    published_native_plan,
    restore_owned_directories,
)


def test_published_v2_native_pdf_current_rights_narrowing(
    published_native_plan, published_native, native_document, native_peer,  # noqa: F811
    tmp_path, monkeypatch,
):
    fixture = published_native_plan
    publication = published_native
    (_, target, plan, approval), original, _ = native_document
    peer, _ = native_peer
    request, = peer.requests
    message, = json.loads(request.body)["input"]
    parent, target_input = message["content"]
    assert all(block.block_id in parent["text"] for block in original.blocks)
    assert target.chunk_id in target_input["text"]
    assert publication.receipt.resume_path == "dispatch"
    assert publication.authority.template_id == json.loads(plan.plan_bytes)["template_id"] == V2
    assert [(block.page_ref, block.text) for block in original.blocks] == [
        ("page:1", "AAAA\n"), ("page:2", "BBBBB\n"),
    ]
    selected = fixture.snapshot["held"]
    reference, = selected.data.membership.references
    assert reference.job_id == publication.receipt.job_id == approval.job_id == plan.job_id
    assert publication.receipt.plan_sha256 == approval.plan_sha256 == sha256(
        plan.plan_bytes,
    ).hexdigest()
    assert reference.member_sha256 == publication.receipt.member_sha256
    journal = _journal_files(approval)
    assert journal

    policy = native_http.answer_fixture
    grants = native_http.GRANTS
    assert grants.labels
    root = fixture.policy_root
    selection = root / policy_selection._SELECTION
    initial = selection.read_bytes()
    assert json.loads(initial)["generation"] == 1
    narrowed = policy.encode_policy(
        [("pdf-reader", policy.VERIFIER, policy.FULL_OPERATIONS,
          grants.corpora, grants.versions, ()), native_http.SOURCE_PRINCIPAL],
        fixture.policy_documents,
    )
    receipt = native_http.policy_payload.install_policy_payload(
        narrowed, directory=str(root), deadline_ms=30_000,
    )
    assert receipt.outcome is native_http.policy_payload.PayloadInstallOutcome.INSTALLED
    expected = policy_selection._render_selection(2, len(narrowed), sha256(narrowed).hexdigest())
    support = native_http.evidence_original_support
    read_original = support.verify_original_read
    reads = []

    def observe_original(originals, revision, *, end):
        assert selection.read_bytes() == initial
        data = read_original(originals, revision, end=end)
        assert selection.read_bytes() == initial
        policy._publish_selection(root, 2, narrowed)
        assert selection.read_bytes() == expected
        reads.append((revision, data, end))
        return data

    monkeypatch.setattr(support, "verify_original_read", observe_original)
    state, register, verified, refused = native_http._exercise_native_plan(
        fixture, tmp_path, monkeypatch, answer_status=500,
    )
    search, _ = state.responses
    assert search["snapshot_id"] == selected.data.snapshot_id
    complete, = verified
    assert complete.job_id == reference.job_id and complete.target == target
    accepted_bytes = support.ca.encode_accepted(complete.accepted)
    assert sha256(accepted_bytes).hexdigest() == reference.member_sha256
    assert not refused
    (revision, data, end), = reads
    assert revision == original.revision and data == native_http.native_pdf()
    assert end is state.connections[1][2]
    assert selection.read_bytes() == expected
    native_http._assert_refused_answer(fixture, state, register)
    assert peer.paths == [policy.RESPONSES_PATH]
    assert _journal_files(approval) == journal
