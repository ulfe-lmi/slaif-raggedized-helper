"""Publish real retained mixed batches under one explicitly shared authority."""

from dataclasses import replace
from hashlib import sha256
from inspect import signature
import subprocess
from time import monotonic

import pytest

from slaif_raggedized_helper import context_worker
from slaif_raggedized_helper import private_document_batch_owner as batch
from slaif_raggedized_helper import private_enriched_batch_production as production
from slaif_raggedized_helper import raw_snapshot_construction as construction
from slaif_raggedized_helper import raw_snapshot_directory as directory
from slaif_raggedized_helper.enriched_snapshot_partitions import OwnerDeclaration
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from test_mixed_corpus_selection import (
    mixed_corpus,  # noqa: F401
    pdf_stores,  # noqa: F401
    publication,
    restore_owned_directories,  # noqa: F401
)
from test_private_enriched_batch_production import _accepted
from test_private_online_serving_native_page import _producer_guards


def _unexpected(*args, **kwargs):
    pytest.fail("the retained batch rebuild reached producer work")


def test_mixed_batch_publication_requires_shared_authority(mixed_corpus, monkeypatch):  # noqa: F811
    corpus = mixed_corpus
    originals, derived, root = corpus.stores
    pdf, text = sorted(corpus.documents.values(), key=lambda document: document.pin is None)
    assert pdf.pin is not None and text.pin is None
    _producer_guards(monkeypatch)
    for owner, method in (
        (subprocess.Popen, "__init__"),
        (GatewayGenerator, "generate"),
        (GatewayGenerator, "generate_guarded"),
        (GatewayTransport, "post_json"),
        (context_worker, "owned_annotation_attempt"),
    ):
        monkeypatch.setattr(owner, method, _unexpected)

    borrows = []

    def borrow(cutoff):
        assert cutoff is end and not derived._closed
        borrows.append(cutoff)
        return derived

    end = monotonic() + 25.0
    first = batch.prepare_document_batch_owner(
        *pdf.args, approval=pdf.approval, borrow_store=borrow, end=end,
        native_page_sha256=pdf.pin,
    )
    end = monotonic() + 25.0
    separate = batch.prepare_document_batch_group(
        *text.args[:3], (text.args[3],), approvals=(text.approval,), borrow_store=borrow, end=end,
    )
    assert first.authority.grants == separate.authority.grants
    assert first.authority.restrictions == separate.authority.restrictions
    assert first.authority.grants is not separate.authority.grants
    assert first.authority.restrictions is not separate.authority.restrictions
    assert first.authority is not separate.authority

    end = monotonic() + 25.0
    shared = batch.prepare_document_batch_group(
        *text.args[:3], (text.args[3],), approvals=(text.approval,), borrow_store=borrow, end=end,
        shared_authority=first.authority,
    )
    assert shared.authority is first.authority and len(borrows) == 3
    assert first.request.store is separate.requests[0].store is shared.requests[0].store is derived

    bound = batch.bind_document_batch_operation(first, operation_end=monotonic() + 115.0)
    observe = bound.policy_observation
    authority = bound.authority
    scope = dict(
        grants=authority.grants, restrictions=authority.restrictions,
        template_id=authority.template_id,
        policy=authority.policy, runtime=authority.runtime, policy_observation=observe,
    )
    assert bound.request.policy_observation is observe
    requests = (bound.request, replace(shared.requests[0], policy_observation=observe))
    split_request = replace(separate.requests[0], policy_observation=observe)
    for doc, request in zip((pdf, text, text), (*requests, split_request), strict=True):
        assert request.grants is request.builder._grants
        assert request.restrictions is request.builder._restrictions
        assert request.policy_observation is observe
        production._verify_complete(request, doc.target, doc.bundle.scope)
        job_id, accepted = _accepted(request, derived)
        assert (job_id, sha256(accepted).hexdigest()) == (
            doc.receipt.job_id, doc.receipt.member_sha256,
        )
    for request in requests:
        assert request.grants is authority.grants and request.restrictions is authority.restrictions
    assert split_request.grants is separate.authority.grants
    assert split_request.restrictions is separate.authority.restrictions

    def groups(owner_requests):
        owners = {
            request.target.chunk_id: OwnerDeclaration(
                request.target.chunk_id, request.journal_root, request.plan_bytes, request.builder,
            )
            for request in owner_requests
        }
        return tuple(
            (bundle_id, produced, (owners[group[0].chunk_id],))
            for bundle_id, produced, group in corpus.groups
        )

    def publish(grouped):
        return publication.publish_enriched_corpus(
            originals, derived, root, grouped, query=corpus.query, active_bundle_ids=corpus.roster,
            withdrawn_revisions=(), **scope,
        )

    admitted, refused = [], []
    admit = context_worker._admit
    parameters = signature(admit)

    def visit(*args, **kwargs):
        values = parameters.bind(*args, **kwargs).arguments
        builder = values["builder"]
        try:
            result = admit(*args, **kwargs)
        except context_worker.ContextWorkerError as error:
            refused.append((builder, values["grants"], values["restrictions"], error.code))
            raise
        admitted.append(builder)
        return result

    monkeypatch.setattr(context_worker, "_admit", visit)
    pointer = corpus.root / "current.json"
    assert not pointer.exists()
    with pytest.raises(construction.EnrichedConstructionError) as caught:
        publish(groups((bound.request, split_request)))
    assert not caught.value.publication_attempted
    (builder, grants, restrictions, code), = refused
    assert builder is split_request.builder and code == "identity"
    assert grants is authority.grants and restrictions is authority.restrictions
    assert not pointer.exists() and not (corpus.root / "snapshots").exists()

    grouped = groups(requests)
    result = publish(grouped)
    assert (result.state, result.row_count, result.source_count, result.partition_count) == (
        "PUBLISHED_DATA", 2, 2, 2,
    )
    owners = tuple(owner for _, _, group in grouped for owner in group)
    admitted.clear()
    reopened = directory.load_enriched_directory(
        originals, derived, root, result.snapshot_id, owners=owners, **scope,
    )
    assert reopened.snapshot_id == result.snapshot_id
    assert len(reopened.partitions) == 2
    assert {id(builder) for builder in admitted} == {id(owner.builder) for owner in owners}
    observed = {}
    for partition in reopened.partitions:
        (row,) = partition.bound_rows
        observed[row.declaration.bundle_container_id] = (
            row.declaration.revision_id, row.declaration.chunk_id,
        )
    assert observed == {
        key: (doc.bundle.revision.revision_id, doc.target.chunk_id)
        for key, doc in corpus.documents.items()
    }
    for doc in (pdf, text):
        assert originals.read_original(doc.bundle.revision.revision_id) == doc.raw
    assert not pointer.exists() and not derived._closed
