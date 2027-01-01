"""Offline batch review of verified synthetic text and native PDF jobs."""

from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import time

import pytest

from slaif_raggedized_helper import ingestion_store
from slaif_raggedized_helper import private_document_job_review as review
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.private_online_serving_document_annotation import (
    ServingDocumentAnnotationApproval,
)
from slaif_raggedized_helper.private_online_serving_document_job import (
    prepare_serving_document_job,
)
from slaif_raggedized_helper.private_online_serving_document_packet import (
    prepare_serving_document_packet,
)
from slaif_raggedized_helper.provenance_records import Restrictions
from slaif_raggedized_helper.source_admission import OriginalStore
from test_annotation_command_template import V2
from test_contextualization_bundle_inputs import GRANTS_OK
from test_contextualization_bundle_inputs import fixture as publish_text
from test_contextualization_command_input import _write_private
from test_contextualization_native_page_inputs import (
    GRANTS,
    authored_pdf as authored_pdf,
    no_pdf_work,
    pdf_stores as pdf_stores,
    pinned_pdf as pinned_pdf,
)
from test_contextualization_owned_reuse import MODEL_ROUTE, POLICY, _journal_root
from test_parent_request_seam_composition import SAMPLING
from test_private_native_annotation_journey import _guard_transport


@pytest.fixture
def text_bundle(tmp_path):
    original, derived, bundle, *_ = publish_text(tmp_path)
    with closing(OriginalStore(original)) as originals, Store(derived) as bundles:
        chunks = ingestion_store.load(originals, bundles, bundle).chunks
    assert len(chunks) >= 2
    return (original, derived, bundle), tuple(chunk.chunk_id for chunk in chunks[:2]), GRANTS_OK


def review_inputs(tmp_path, chunk_ids, grants):
    restrictions = Restrictions(schema_version=1, versions=("v1",))
    authority = json.dumps({
        "schema": 1,
        "grants": grants.model_dump(mode="json"),
        "restrictions": restrictions.model_dump(mode="json"),
        "template_id": V2,
        "policy": POLICY,
        "runtime": None,
    }).encode()
    authority_path = _write_private(tmp_path / "authority", "scope.json", authority)
    targets = []
    for index, chunk_id in enumerate(chunk_ids):
        journal = _journal_root(tmp_path, f"review-journal-{index}")
        identity = journal.stat()
        targets.append((chunk_id, str(journal), identity.st_dev, identity.st_ino))
    options = dict(
        authority_path=authority_path,
        authority_sha256=sha256(authority).hexdigest(),
        model=MODEL_ROUTE,
        sampling=SAMPLING,
        output_reserve=SAMPLING.max_output_tokens,
    )
    return tuple(targets), options, restrictions


def inventory(bundle, targets, authority_path):
    roots = tuple(Path(root) for root in bundle[:2]) + tuple(Path(row[1]) for row in targets)
    entries = {}
    for root in roots:
        for path in (root, *root.rglob("*")):
            stat = path.lstat()
            entries[path] = (stat.st_mode, stat.st_dev, stat.st_ino,
                             path.read_bytes() if path.is_file() else None)
    return entries, Path(authority_path).read_bytes()


def unexpected_approval(*args, **kwargs):
    pytest.fail("document review constructed an annotation approval")


@pytest.mark.parametrize("medium", ["text", "native-pdf"])
def test_review_matches_single_job_and_prepares_approved_packet(
    tmp_path, request, monkeypatch, medium,
):
    if medium == "text":
        bundle, chunk_ids, grants = request.getfixturevalue("text_bundle")
        chunk_ids = chunk_ids[::-1]
        pin = None
    else:
        args, stored, pin = request.getfixturevalue("pinned_pdf")
        bundle, chunk_ids, grants = args[:3], (stored.chunks[0].chunk_id,), GRANTS
        no_pdf_work(monkeypatch)
    targets, options, restrictions = review_inputs(tmp_path, chunk_ids, grants)
    before = inventory(bundle, targets, options["authority_path"])
    end = time.monotonic() + 25.0
    expected = tuple(
        prepare_serving_document_job(
            *bundle, chunk_id, grants=grants, restrictions=restrictions,
            model=MODEL_ROUTE, sampling=SAMPLING, output_reserve=SAMPLING.max_output_tokens,
            policy=POLICY, template_id=V2, native_page_sha256=pin, end=end,
        ).plan
        for chunk_id in chunk_ids
    )

    _guard_transport(monkeypatch)
    with monkeypatch.context() as guards:
        guards.setattr(ServingDocumentAnnotationApproval, "__init__", unexpected_approval)
        rows = review.prepare_document_job_review(
            *bundle, targets, **options, native_page_sha256=pin, end=end,
        )
        repeated = review.prepare_document_job_review(
            *bundle, targets, **options, native_page_sha256=pin, end=end,
        )

    assert type(rows) is tuple
    assert len(rows) == len(repeated) == len(expected)
    assert inventory(bundle, targets, options["authority_path"]) == before
    for row, again, target, plan in zip(rows, repeated, targets, expected, strict=True):
        assert type(row) is type(again) is review.DocumentJobReview
        assert (row.chunk_id, row.journal_root, row.journal_device, row.journal_inode) == target
        assert row.job_id == again.job_id == plan.job_id
        assert row.plan_bytes == again.plan_bytes == plan.plan_bytes
        assert row.plan_sha256 == again.plan_sha256 == sha256(plan.plan_bytes).hexdigest()
        assert row.native_page_sha256 == again.native_page_sha256 == pin
        assert json.loads(row.plan_bytes)["template_id"] == V2

    # This fixture makes a separate explicit approval only after checking the review rows.
    row = rows[0]
    approval = ServingDocumentAnnotationApproval(
        **options, job_id=row.job_id, plan_sha256=row.plan_sha256, journal_root=row.journal_root,
        journal_device=row.journal_device, journal_inode=row.journal_inode,
    )
    paths = dict(
        declaration_path=str(tmp_path / "packet" / "declaration.json"),
        plan_path=str(tmp_path / "packet" / "plan.json"),
        config_path=str(tmp_path / "operator" / "config.json"),
        output_root=str(tmp_path / "output"),
    )
    packet = prepare_serving_document_packet(
        *bundle, row.chunk_id, approval=approval, **paths, native_page_sha256=pin, end=end,
    )
    assert packet.plan_bytes == row.plan_bytes
    reference = packet.reference
    assert reference.bundle_id == bundle[2] and reference.chunk_id == row.chunk_id
    assert (reference.job_id, reference.plan_sha256) == (row.job_id, row.plan_sha256)
    assert reference.native_page_sha256 == pin
    assert reference.journal_root == row.journal_root
    assert reference.journal_identity == (row.journal_device, row.journal_inode)
    assert inventory(bundle, targets, options["authority_path"]) == before
    assert all(not Path(path).exists() for path in paths.values())


def test_review_refuses_invalid_pdf_and_targets_without_side_effects(
    tmp_path, request, pinned_pdf, monkeypatch,  # noqa: F811 - imported fixture
):
    args, stored, pin = pinned_pdf
    _, foreign_ids, _ = request.getfixturevalue("text_bundle")
    bundle = args[:3]
    targets, options, _ = review_inputs(
        tmp_path, (stored.chunks[0].chunk_id, foreign_ids[0]), GRANTS,
    )
    first, foreign = targets
    bad_journal = (*first[:3], first[3] + 1)
    wrong_pin = ("0" if pin[0] != "0" else "1") + pin[1:]
    cases = (
        (targets[:1], None), (targets[:1], wrong_pin), (targets, pin), ((bad_journal,), pin),
    )
    assert foreign[0] not in {chunk.chunk_id for chunk in stored.chunks}
    before = inventory(bundle, targets, options["authority_path"])
    _guard_transport(monkeypatch)
    no_pdf_work(monkeypatch)
    monkeypatch.setattr(ServingDocumentAnnotationApproval, "__init__", unexpected_approval)
    errors = []
    for selected, selected_pin in cases:
        with pytest.raises(review.DocumentJobReviewRefused) as refused:
            review.prepare_document_job_review(
                *bundle, selected, **options, native_page_sha256=selected_pin,
                end=time.monotonic() + 25.0,
            )
        errors.append(refused.value.args)
        assert inventory(bundle, targets, options["authority_path"]) == before

    assert errors[0] and all(error == errors[0] for error in errors)
    error_text = str(errors[0])
    assert all(value not in error_text for value in (pin, first[0], foreign[0], first[1]))
