"""Owned loopback request-to-result witness for contextualization admission.

ONE actual combined seam: owned manifest -> OriginalStore -> real structured
text extraction -> provenance.Registry -> deterministic chunk-counter fixture
chunks -> ParentRequestBuilder (bind_chunk + all-labels parent scope gate)
-> the pinned gateway envelope on owned 127.0.0.1 loopback HTTP -> the exact
context result validator, which receives the same configured builder as the
sole identity implementation and performs its pure pre-admission
reconstruction (no dispatch) on the actual returned request ID, the exact
approved parent records, target, original and the builder-derived
generation/view identities.

Two distinct controlled responses are matched to the actual requests by the
target serialization carried on the wire:

- response 1 (target 1) carries original support inside the complete
  approved parent view and is admitted with an accepted context whose scope
  and original support are exact and whose emitted text is grounded in the
  declared support fragment;
- response 2 (target 2) cites a known synthetic original outside that
  request's approved parent view and is refused with no accepted
  annotation; the original target remains unchanged and still binds through
  the existing raw provenance path.

The canonical 010-b correction of the documented incomplete-parent gap runs
in parallel; this witness prepares receiving on the positive whole-parent
seam and requires an exact rerun after receipt. The proof is limited to
result admission: no attempt to implement durable jobs.

All synthetic and offline: owned 127.0.0.1 loopback, unique synthetic
canary key, no external network, product services, real keys, GPU or model
downloads. No hosted or installed runtime claims.
"""

from __future__ import annotations

import hashlib
import json

from slaif_raggedized_helper import context_validation as cv
from slaif_raggedized_helper import provenance_records as p
from slaif_raggedized_helper import structured_text as st
from slaif_raggedized_helper.schema import CompletionOutcome

from test_parent_request_seam_composition import (
    GRANTS_OK,
    MODEL_NAME,
    build_journey,
    make_builder,
    make_generator,
)


def _widest_source_fragment(target):
    """The target's substantive original fragment: the widest source fragment."""
    source = [f for f in target.fragments if f.kind == "source"]
    return max(source, key=lambda fragment: fragment.end - fragment.start)


def _grounded_context(fragment) -> str:
    """Controlled context taken directly from the fragment's own text."""
    return " ".join(fragment.copied_text.split()[:12])


def _chunk_id_on_wire(envelope: dict) -> str:
    """The target chunk ID from the pinned target serialization item."""
    target_text = envelope["input"][0]["content"][1]["text"]
    return target_text.splitlines()[1].split("=", 1)[1]


def witness_scenario(responses: dict) -> object:
    """Two distinct controlled responses, matched to the actual requests.

    ``responses`` maps the target chunk ID to (context, support_block_ids);
    the match key is the chunk ID carried in the request's target item, so
    each answered call is tied to the actual request that produced it.
    """

    def scenario(h, r) -> None:
        context, supports = responses[_chunk_id_on_wire(json.loads(r.body))]
        text = json.dumps(
            {
                "context": context,
                "support_block_ids": supports,
                "needs_review": False,
            }
        )
        h._send_json(
            200,
            {
                "id": "resp_witness",
                "object": "response",
                "created_at": 123,
                "status": "completed",
                "model": MODEL_NAME,
                "output": [
                    {
                        "id": "m_witness",
                        "type": "message",
                        "status": "completed",
                        "role": "assistant",
                        "content": [
                            {
                                "type": "output_text",
                                "text": text,
                                "annotations": [],
                                "logprobs": None,
                            }
                        ],
                        "phase": None,
                    }
                ],
                "usage": {"input_tokens": 111, "output_tokens": 6},
            },
        )

    return scenario


def test_request_to_result_witness_accepted_and_refused(tmp_path, server):
    store, rev_a, rev_b, struct_a, struct_b, registry, result_a, result_b = (
        build_journey(tmp_path)
    )
    try:
        chunks_a = result_a.chunks
        # Real fixture grounding: the whole parent owns exactly two chunks.
        assert len(chunks_a) == 2 and len(result_b.chunks) == 1
        target1, target2 = chunks_a

        # The complete approved parent view: every original block of rev_a.
        blocks = struct_a.blocks
        extraction_id = struct_a.dependency.extraction_id
        assert len(blocks) == 7

        # A known synthetic original outside the approved parent view.
        foreign_support = max(struct_b.blocks, key=lambda b: len(b.text)).block_id
        assert foreign_support not in {b.block_id for b in blocks}

        # The emitted positive text is grounded in its declared original
        # support: the selected exact fragment/block of the target.
        support_fragment = _widest_source_fragment(target1)
        support_in_view = support_fragment.block_id
        support_record = next(b for b in blocks if b.block_id == support_in_view)
        ctx1 = _grounded_context(support_fragment)
        ctx2 = _grounded_context(_widest_source_fragment(target2))
        srv = server(
            witness_scenario(
                {
                    target1.chunk_id: (ctx1, [support_in_view]),
                    target2.chunk_id: (ctx2, [foreign_support]),
                }
            )
        )
        generator, _ = make_generator(srv.url)
        builder = make_builder(registry)

        built1 = builder.build_request(
            rev_a.revision_id, extraction_id, blocks, target1
        )
        built2 = builder.build_request(
            rev_a.revision_id, extraction_id, blocks, target2
        )

        # The all-labels parent scope gate actually gated the requests.
        assert built1.parent.scope.labels == ("internal",)
        assert p.reader_allows(built1.parent.scope, GRANTS_OK, None) is True
        assert built1.parent.fingerprint == built2.parent.fingerprint

        result1 = generator.generate(built1.request)
        result2 = generator.generate(built2.request)

        # The actual number of owned loopback calls: exactly one per request.
        assert srv.count("/v1/responses") == 2
        assert srv.paths == ["/v1/responses", "/v1/responses"]

        # The accepted and refused results match the actual requests.
        for built, result in ((built1, result1), (built2, result2)):
            assert result.outcome is CompletionOutcome.TERMINAL
            assert result.attempts == 1
            assert result.request_id == built.request.request_id
        wire1, wire2 = json.loads(result1.text), json.loads(result2.text)
        assert wire1["context"] == ctx1
        assert wire1["support_block_ids"] == [support_in_view]
        assert wire2["context"] == ctx2
        assert wire2["support_block_ids"] == [foreign_support]
        # The actually emitted positive text is grounded in its declared
        # original support: an exact prefix of the named block's own text.
        assert wire1["context"].split() == support_record.text.split()[:12]

        # Result 1: admitted with exact scope and original support.
        out1 = cv.validate_result(
            builder=builder,
            expected=built1.request,
            result=result1,
            original=rev_a,
            registry=registry,
            approved_blocks=blocks,
            target=target1,
            grants=GRANTS_OK,
            restrictions=None,
            original_view_fingerprint=built1.parent.fingerprint,
            generation_fingerprint=built1.generation_fingerprint,
        )
        assert out1.status == "accepted"
        assert out1.reason is None
        accepted = out1.accepted
        assert accepted is not None
        assert accepted.context == ctx1
        assert accepted.support_block_ids == (support_in_view,)
        assert accepted.request_id == built1.request.request_id
        assert accepted.target_chunk_id == target1.chunk_id
        assert accepted.model == built1.request.model
        assert accepted.generation_fingerprint == built1.generation_fingerprint
        assert accepted.original_view_fingerprint == built1.parent.fingerprint
        # Exact scope: the whole accepted enriched scope equals the exact
        # source/request scope, unchanged by admission.
        assert accepted.enriched_scope == built1.parent.scope
        assert accepted.enriched_scope.labels == ("internal",)
        assert accepted.enriched_scope.revision_id == rev_a.revision_id
        assert accepted.enriched_scope.corpus == "ctx"
        assert accepted.enriched_scope.version == "1"

        # Result 2: refused with no accepted annotation.
        out2 = cv.validate_result(
            builder=builder,
            expected=built2.request,
            result=result2,
            original=rev_a,
            registry=registry,
            approved_blocks=blocks,
            target=target2,
            grants=GRANTS_OK,
            restrictions=None,
            original_view_fingerprint=built2.parent.fingerprint,
            generation_fingerprint=built2.generation_fingerprint,
        )
        assert out2.status == "rejected"
        assert out2.reason == "view"
        assert out2.accepted is None

        # The validator performed no dispatch: still exactly one owned
        # loopback call per request, two total.
        assert srv.count("/v1/responses") == 2

        # The original target remains unchanged and still binds through the
        # existing raw provenance path.
        scope = registry.bind_chunk(target2)
        assert scope.revision_id == rev_a.revision_id
        assert scope.labels == ("internal",)
        assert (
            target2.text_sha256
            == hashlib.sha256(target2.text.encode("utf-8")).hexdigest()
        )
        assert st.extract(store, rev_a.revision_id).blocks == blocks
        _, raw = store.read_verified(rev_a.revision_id, max_bytes=2**20)
        assert hashlib.sha256(raw).hexdigest() == rev_a.source.sha256
    finally:
        store.close()
