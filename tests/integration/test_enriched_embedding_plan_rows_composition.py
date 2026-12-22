"""Counted enriched plan-row projection with real native counts (private seam).

The qualified donor renderer supplies the counted enriched representation
from synthetic owned fixtures; the synthetic accepted-member digests are
non-authoritative stand-ins, not accepted annotations. The trusted internal
caller and the live-owner path both remain preconditions; nothing here is a
product entry, batch creation, store change, encoder run, row publication or
CLI.
"""

import hashlib
import json
import sys
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))
from test_embedding_batch_plan_composition import journey  # noqa: E402,F401

from slaif_raggedized_helper import embedding_batch_plan as plan  # noqa: E402
from slaif_raggedized_helper import embedding_space as space  # noqa: E402
from slaif_raggedized_helper import ingestion_bundle  # noqa: E402
from slaif_raggedized_helper import retrieval_representation as rr  # noqa: E402
from slaif_raggedized_helper import schema  # noqa: E402


def _make_rep(journey, annotation_digest):  # noqa: F811
    args, revisions, _, _, result = journey
    store, metadata, members, _, manifest, root, d, t, inventory, runtime = args
    valid = ingestion_bundle.validate(store, metadata, members)
    admitted = space.admit(manifest, root, d, t, inventory)
    chunk = result.chunks[0]
    components = rr.EnrichedComponents(
        revision_id=revisions[0].revision_id,
        extraction_id=chunk.extraction_id,
        chunk_id=chunk.chunk_id,
        title=revisions[0].source.title,
        heading_path=tuple(chunk.heading_path),
        description="synthetic contextual description",
        chunk_text=chunk.text,
        source=valid.revision.source,
        scope=valid.scope,
        annotation_digest=annotation_digest,
    )
    return rr._build_enriched(components, t, runtime), admitted, t, d, chunk, valid


def test_counted_enriched_row_projects_and_raw_plan_stays_byte_identical(journey):  # noqa: F811
    args, revisions, _, _, result = journey
    store, metadata, members, ids, manifest, root, d, t, inventory, runtime = args
    prepared = plan.build(*args)
    assert plan.build(*args) == prepared
    rep, admitted, t, d, chunk, valid = _make_rep(
        journey, hashlib.sha256(b"synthetic-accepted-member-A").hexdigest()
    )
    assert rep.count.count >= 2
    row, text = plan._project_enriched_counted_row(
        rep, chunk.chunk_id, rr.EnrichedPolicy(), admitted, t, d, rep.representation_id
    )
    expected_text = "\n\n".join(
        [x for x in [revisions[0].source.title, *chunk.heading_path] if x]
        + ["synthetic contextual description", chunk.text]
    )
    assert text == expected_text
    assert row == dict(
        chunk_id=chunk.chunk_id,
        revision_id=revisions[0].revision_id,
        extraction_id=chunk.extraction_id,
        representation_id=rep.representation_id,
        rendered_sha256=hashlib.sha256(expected_text.encode()).hexdigest(),
        source_scope_sha256=plan._unprefix(
            schema.fingerprint(
                {"kind": "embedding-source-scope-v1", "scope": valid.scope.model_dump(mode="json")}
            )
        ),
        input_sha256=hashlib.sha256(
            json.dumps([expected_text, None], ensure_ascii=True, separators=(",", ":")).encode()
        ).hexdigest(),
        token_count=rep.count.count,
    )
    raw_rows = json.loads(prepared.plan_bytes)["rows"]
    assert raw_rows[0]["representation_id"] != rep.representation_id
    assert prepared.texts[0] != text


def test_expected_identity_and_receipt_mismatches_refuse(journey):  # noqa: F811
    args, _revisions, _definitions, _item, _result = journey
    store, metadata, members, ids, _manifest, _root, d, t, _inventory, runtime = args
    digest_a = hashlib.sha256(b"synthetic-accepted-member-A").hexdigest()
    digest_b = hashlib.sha256(b"synthetic-accepted-member-B").hexdigest()
    rep, admitted, t, d, chunk, _valid = _make_rep(journey, digest_a)
    other, *_ = _make_rep(journey, digest_b)
    assert other.text == rep.text
    assert other.rendered_sha256 == rep.rendered_sha256
    assert other.representation_id != rep.representation_id

    def attempt(candidate, *args):
        with pytest.raises(ValueError):
            plan._project_enriched_counted_row(*((candidate,) + args))

    # A different accepted member is a separate valid identity; it refuses
    # against the expected identity in either direction.
    attempt(other, chunk.chunk_id, rr.EnrichedPolicy(), admitted, t, d, rep.representation_id)
    attempt(rep, chunk.chunk_id, rr.EnrichedPolicy(), admitted, t, d, other.representation_id)
    # Bounded receipt mismatches against the admitted space/definition.
    for candidate in (
        replace(rep, count=replace(rep.count, count=1)),
        replace(rep, count=replace(rep.count, artifact_sha256="0" * 64)),
        replace(rep, count=replace(rep.count, role="bge_body")),
        replace(rep, count=replace(rep.count, model_revision="0" * 40)),
        replace(rep, count=replace(rep.count, input_sha256="0" * 64)),
        replace(
            rep,
            count=replace(
                rep.count, serialization="utf8-json-v1;truncation;no-padding;special-tokens"
            ),
        ),
        replace(rep, count=replace(rep.count, preprocessing="nfkc")),
        replace(rep, chunk_id=ids[1]),
        replace(rep, provenance="other-provenance-v1"),
        replace(rep, variant="raw"),
        replace(rep, annotation_digest="z" * 64),
    ):
        attempt(
            candidate, chunk.chunk_id, rr.EnrichedPolicy(), admitted, t, d, rep.representation_id
        )
    # Expected chunk and expected policy mismatches.
    attempt(rep, ids[1], rr.EnrichedPolicy(), admitted, t, d, rep.representation_id)
    attempt(
        rep,
        chunk.chunk_id,
        rr.EnrichedPolicy(max_tokens=512),
        admitted,
        t,
        d,
        rep.representation_id,
    )
    # Bounded space-binding mismatches at the private enriched boundary: a
    # space with a different embedding definition fingerprint (same
    # tokenizer) or a different tokenizer/preprocessing is refused.
    for candidate_space in (
        replace(admitted, definition_fingerprint="sha256:" + "0" * 64),
        replace(admitted, tokenizer_sha256="0" * 64),
        replace(admitted, preprocessing="nfkc"),
    ):
        with pytest.raises(ValueError):
            plan._project_enriched_counted_row(
                rep,
                chunk.chunk_id,
                rr.EnrichedPolicy(),
                candidate_space,
                t,
                d,
                rep.representation_id,
            )
    # Wrong representation family and a forged expectation.
    raw_rep = rr.build(store, metadata, members, chunk.chunk_id, t, runtime)
    attempt(raw_rep, chunk.chunk_id, rr.EnrichedPolicy(), admitted, t, d, "0" * 64)
    attempt(rep, chunk.chunk_id, rr.EnrichedPolicy(), admitted, t, d, "0" * 64)
