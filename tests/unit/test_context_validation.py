"""Boxed unit tests for source-bound contextualization result admission."""

import hashlib
import json

import pytest

from slaif_raggedized_helper import context_validation as cv
from slaif_raggedized_helper import provenance_records as p
from slaif_raggedized_helper.context_generation import (
    ANNOTATION_INSTRUCTION_V1,
    ANNOTATION_TEMPLATE_ID_V1,
    ParentRequestBuilder,
    Sampling,
    parent_fingerprint,
)
from slaif_raggedized_helper.schema import (
    Capability,
    CompletionOutcome,
    GeneratorPurpose,
    GeneratorResult,
    ModelIdentity,
    fingerprint,
)
from slaif_raggedized_helper.source_admission import Revision, Source

BLOCK1 = "Release v2.4.1 ships 512 MiB of cache and 2048 chunks per 128 pages."
BLOCK2 = "The gateway does not retry failed requests."
CTX1 = "Cache 512 MiB, 2048 chunks, 128 pages (v2.4.1)."
CTX2 = "Gateway: does not retry failed requests."

# The trusted dispatch builder's explicit generation dependencies. The
# builder requires the JSON mode capability and a finite deadline.
MODEL = ModelIdentity(
    name="qwen-fixture",
    declared_capabilities=frozenset({Capability.TEXT, Capability.JSON_MODE}),
)
SAMPLING = Sampling(temperature=0.2, top_p=0.9)


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def make_builder(registry, grants, restrictions=None):
    return ParentRequestBuilder(
        registry,
        grants=grants,
        restrictions=restrictions,
        model=MODEL,
        template_id=ANNOTATION_TEMPLATE_ID_V1,
        instruction=ANNOTATION_INSTRUCTION_V1,
        sampling=SAMPLING,
        deadline_seconds=30.0,
    )


def revision(**changes):
    data = dict(
        logical_id="doc",
        relative_path="a",
        display_uri="urn:x",
        corpus="c",
        access_labels=("private",),
        processing_approved=True,
        redistribution_rights="prohibited",
        media_type="text/plain",
        size=1,
        sha256="a" * 64,
        version="v1",
    )
    data.update(changes)
    source = Source(**data)
    return Revision(
        schema_version=1,
        revision_id=fingerprint(
            {"version": 1, "kind": "source-revision", "source": source.model_dump()}
        ),
        source=source,
        blob=source.sha256,
    )


def block(bid: str, text: str, order: int, rev, dep) -> p.Block:
    return p.Block(
        schema_version=1,
        block_id=bid,
        revision_id=rev.revision_id,
        extraction_id=dep.extraction_id,
        order=order,
        kind="text",
        anchor="page 1",
        text=text,
        text_sha256=digest(text),
        origin="native",
    )


def chunk_of(rev, dep, text: str) -> p.Chunk:
    fragment = p.SourceFragment(
        schema_version=1, kind="source", block_id="placeholder", start=0,
        end=len(text), copied_text=text,
    )
    chunk = p.Chunk(
        schema_version=1,
        chunk_id="temporary",
        revision_id=rev.revision_id,
        extraction_id=dep.extraction_id,
        policy_id=p.policy_id("fixture"),
        fragments=(fragment,),
        text=text,
        text_sha256=digest(text),
    )
    return chunk.model_copy(update={"chunk_id": p.chunk_id(chunk)})


def retarget(chunk: p.Chunk, bid: str) -> p.Chunk:
    """Rebind the single source fragment to a registered block id."""
    fragments = (chunk.fragments[0].model_copy(update={"block_id": bid}),)
    interim = chunk.model_copy(update={"fragments": fragments, "chunk_id": "tmp"})
    return interim.model_copy(update={"chunk_id": p.chunk_id(interim)})


def fixture():
    rev = revision()
    dep = p.Dependency(
        schema_version=1,
        revision_id=rev.revision_id,
        extraction_id=p.extraction_id("synthetic"),
        definition="synthetic",
    )
    b1 = block("b1", BLOCK1, 0, rev, dep)
    b2 = block("b2", BLOCK2, 1, rev, dep)
    registry = p.Registry((rev,), (dep,), (b1, b2))
    target = retarget(chunk_of(rev, dep, BLOCK1), "b1")
    target2 = retarget(chunk_of(rev, dep, BLOCK2), "b2")
    view_whole = (b1, b2)
    view1 = (b1,)
    view2 = (b2,)
    grants = p.Grants(schema_version=1, corpora=("c",), versions=("v1",), labels=("private",))
    builder = make_builder(registry, grants)
    # Only valid complete expected requests are constructed in the shared
    # fixture: the positive cases use the complete builder-emitted
    # approved view, and the incomplete-view cases below supply their
    # incomplete explicit view without ever requesting it from the
    # builder.
    built1 = builder.build_request(rev.revision_id, dep.extraction_id, view_whole, target)
    built2 = builder.build_request(rev.revision_id, dep.extraction_id, view_whole, target2)
    return dict(
        rev=rev, dep=dep, b1=b1, b2=b2, registry=registry,
        target=target, target2=target2,
        builder=builder, grants=grants,
        view_whole=view_whole, view1=view1, view2=view2,
        expected=built1.request, expected2=built2.request,
        parent_fp=built1.parent.fingerprint, gen_fp=built1.generation_fingerprint,
        parent_fp2=built2.parent.fingerprint, gen_fp2=built2.generation_fingerprint,
    )


def result_for(expected, text, outcome=CompletionOutcome.TERMINAL, **changes):
    data = dict(request_id=expected.request_id, outcome=outcome, text=text)
    if outcome in (CompletionOutcome.FAILED, CompletionOutcome.UNKNOWN_COMPLETION):
        data["error"] = "safe-reason"
    data.update(changes)
    return GeneratorResult(**data)


def payload(context: str, supports, review: bool = False) -> str:
    return json.dumps(
        {"context": context, "support_block_ids": supports, "needs_review": review}
    )


def call(fx, **changes):
    base = dict(
        builder=fx["builder"],
        expected=fx["expected"],
        result=result_for(fx["expected"], payload(CTX1, ["b1"])),
        original=fx["rev"],
        registry=fx["registry"],
        approved_blocks=fx["view_whole"],
        target=fx["target"],
        grants=fx["grants"],
        restrictions=None,
        original_view_fingerprint=fx["parent_fp"],
        generation_fingerprint=fx["gen_fp"],
    )
    base.update(changes)
    return cv.validate_result(**base)


def call_target2(fx, **changes):
    base = dict(
        expected=fx["expected2"],
        approved_blocks=fx["view_whole"],
        target=fx["target2"],
        original_view_fingerprint=fx["parent_fp2"],
        generation_fingerprint=fx["gen_fp2"],
    )
    base.update(changes)
    return call(fx, **base)


def test_accepted_result_binds_generation_target_and_support():
    fx = fixture()
    out = call(fx)
    assert out.status == "accepted"
    accepted = out.accepted
    assert out.reason is None
    assert accepted is not None
    assert accepted.generation_fingerprint == fx["gen_fp"]
    assert accepted.original_view_fingerprint == fx["parent_fp"]
    assert accepted.request_id == fx["expected"].request_id
    assert accepted.request_id.startswith("ctx-")
    assert accepted.model == fx["expected"].model
    assert accepted.target_chunk_id == fx["target"].chunk_id
    assert accepted.context == CTX1
    assert accepted.support_block_ids == ("b1",)
    assert accepted.enriched_scope.labels == ("private",)
    assert accepted.enriched_scope.revision_id == fx["rev"].revision_id
    # The positive view is the complete builder-emitted parent view with
    # its full original scope.
    assert len(fx["view_whole"]) == 2
    # Source text remains unchanged; the raw path still binds.
    assert fx["b1"].text_sha256 == digest(fx["b1"].text)
    assert fx["target"].text == BLOCK1
    assert fx["registry"].bind_chunk(fx["target"]).revision_id == fx["rev"].revision_id
    # Repeated admission is stable.
    assert call(fx).accepted == accepted


@pytest.mark.parametrize(
    ("outcome", "status", "reason"),
    [
        (CompletionOutcome.REFUSAL, "refused", "refusal"),
        (CompletionOutcome.FAILED, "failed", "failure"),
        (CompletionOutcome.UNKNOWN_COMPLETION, "unknown_completion", "unknown"),
        (CompletionOutcome.INCOMPLETE, "incomplete", "non_terminal"),
    ],
)
def test_non_terminal_outcomes_classify_without_parsing(outcome, status, reason):
    fx = fixture()
    out = call(
        fx, result=result_for(fx["expected"], payload(CTX1, ["b1"]), outcome=outcome)
    )
    assert out.status == status
    assert out.reason == reason
    assert out.accepted is None


def test_mismatched_identity_is_rejected():
    fx = fixture()
    out = call(fx, result=result_for(fx["expected"], CTX1, request_id="req-2"))
    assert (out.status, out.reason) == ("rejected", "identity")
    answer = fx["expected"].model_copy(update={"purpose": GeneratorPurpose.ANSWER})
    out = call(fx, expected=answer)
    assert (out.status, out.reason) == ("rejected", "identity")
    # Not the construction's request: missing generation dependencies.
    plain = fx["expected"].model_copy(update={"instructions": None})
    out = call(fx, expected=plain)
    assert (out.status, out.reason) == ("rejected", "identity")
    out = call(fx, approved_blocks=list(fx["view_whole"]))
    assert (out.status, out.reason) == ("rejected", "identity")
    # Builder configuration correlation: an equal but distinct grants
    # object is not the trusted configuration of the supplied
    # construction.
    other_grants = fx["grants"].model_copy()
    out = call(fx, builder=make_builder(fx["registry"], other_grants))
    assert (out.status, out.reason) == ("rejected", "identity")
    # An equal but distinct registry object is not the trusted snapshot.
    registry2 = p.Registry((fx["rev"],), (fx["dep"],), (fx["b1"], fx["b2"]))
    out = call(fx, builder=make_builder(registry2, fx["grants"]))
    assert (out.status, out.reason) == ("rejected", "identity")


def test_mismatched_request_id_is_identity():
    fx = fixture()
    # A tampered request ID is not the construction's request.
    out = call(fx, expected=fx["expected"].model_copy(update={"request_id": "ctx-" + "0" * 32}))
    assert (out.status, out.reason) == ("rejected", "identity")
    out = call(
        fx, expected=fx["expected"].model_copy(update={"request_id": "ctx-" + "f" * 32})
    )
    assert (out.status, out.reason) == ("rejected", "identity")


def test_boxed_item_mismatch_is_identity():
    fx = fixture()
    parent_item, target_item = fx["expected"].items
    assert parent_item.text.startswith("slaif-parent-v1")
    assert target_item.text.startswith("slaif-target-v1")
    # A changed parent item retaining the original request ID and
    # generation identity is a fixed input-free refusal.
    altered_parent = parent_item.model_copy(update={"text": parent_item.text + " altered"})
    out = call(
        fx,
        expected=fx["expected"].model_copy(
            update={"items": [altered_parent, target_item]}
        ),
    )
    assert (out.status, out.reason) == ("rejected", "identity")
    assert out.accepted is None
    # Same for a changed target item.
    altered_target = target_item.model_copy(update={"text": target_item.text + " altered"})
    out = call(
        fx,
        expected=fx["expected"].model_copy(
            update={"items": [parent_item, altered_target]}
        ),
    )
    assert (out.status, out.reason) == ("rejected", "identity")
    assert out.accepted is None


@pytest.mark.parametrize(
    "text",
    [
        '{"context":"x","support_block_ids":["b1"],"needs_review":false,"extra":true}',
        '{"context":"x","support_block_ids":["b1"]}',
        '{"context":"x","support_block_ids":"b1","needs_review":false}',
        '{"context":"x","support_block_ids":[],"needs_review":false}',
        '{"context":"x","support_block_ids":["b1","b1"],"needs_review":false}',
        '{"context":"x","support_block_ids":[""],"needs_review":false}',
        '{"context":"","support_block_ids":["b1"],"needs_review":false}',
        '{"context":"   ","support_block_ids":["b1"],"needs_review":false}',
        '{"context":"x","support_block_ids":[123],"needs_review":false}',
        '{"context":true,"support_block_ids":["b1"],"needs_review":false}',
        '{"context":"x","support_block_ids":["b1"],"needs_review":1}',
        '{"context":"x","support_block_ids":["b1"],"needs_review":false',
        '{"context":"x","support_block_ids":["b1"],"needs_review":false,"context":"y"}',
        '{"context":"' + "a" * 8001 + '","support_block_ids":["b1"],"needs_review":false}',
        '{"context":"' + "证" * 8000 + '","support_block_ids":["b1"],"needs_review":false}',
    ],
)
def test_malformed_output_rejected(text):
    fx = fixture()
    out = call(fx, result=result_for(fx["expected"], text))
    assert (out.status, out.reason) == ("rejected", "output")
    assert out.accepted is None


def test_non_utf8_payload_rejected():
    fx = fixture()
    raw_context = '{"context":"\ud800","support_block_ids":["b1"],"needs_review":false}'
    raw_support = '{"context":"x","support_block_ids":["b1\ud800"],"needs_review":false}'
    decoded = '{"context":"\\ud800","support_block_ids":["b1"],"needs_review":false}'
    for text in (raw_context, raw_support, decoded):
        out = call(fx, result=result_for(fx["expected"], text))
        assert (out.status, out.reason) == ("rejected", "output")
        assert out.accepted is None


def test_incomplete_view_subset_including_target_refused():
    fx = fixture()
    # The genuine complete request and its exact returned result and
    # identities are retained while the explicit supplied view is the
    # one-block subset that includes the target's source block but omits
    # the other original block. On the received 010-a builder the full
    # nominal request inequality fires (identity); on the corrected
    # 010-b builder the builder's own complete-view refusal fires first
    # (view). Either way a fixed input-free refusal with no accepted
    # annotation.
    out = call(
        fx,
        approved_blocks=fx["view1"],
        result=result_for(fx["expected"], payload(CTX1, ["b1"])),
    )
    assert out.status == "rejected"
    assert out.accepted is None
    assert out.reason in ("identity", "view")


def test_same_revision_other_extraction_refused():
    fx = fixture()
    alt = p.Dependency(
        schema_version=1,
        revision_id=fx["rev"].revision_id,
        extraction_id=p.extraction_id("synthetic-alt"),
        definition="synthetic-alt",
    )
    b3 = block("b3", "Another paragraph.", 0, fx["rev"], alt)
    registry = p.Registry((fx["rev"],), (fx["dep"], alt), (fx["b1"], fx["b2"], b3))
    builder = make_builder(registry, fx["grants"])
    # Support from another extraction of the same revision is refused.
    out = call(
        fx,
        registry=registry,
        builder=builder,
        result=result_for(fx["expected"], payload(CTX1, ["b3"])),
    )
    assert (out.status, out.reason) == ("rejected", "view")
    # Another extraction cannot enter the approved view.
    out = call(
        fx, registry=registry, builder=builder, approved_blocks=(fx["b1"], b3)
    )
    assert (out.status, out.reason) == ("rejected", "view")


def test_foreign_support_refused_by_view():
    fx = fixture()
    out = call(fx, result=result_for(fx["expected"], payload(CTX1, ["nope"])))
    assert (out.status, out.reason) == ("rejected", "view")
    rev2 = revision(corpus="d", access_labels=("other",), version="v2", logical_id="other")
    dep2 = p.Dependency(
        schema_version=1,
        revision_id=rev2.revision_id,
        extraction_id=p.extraction_id("synthetic-2"),
        definition="synthetic-2",
    )
    b_other = block("b-other", "Another release note.", 0, rev2, dep2)
    registry = p.Registry(
        (fx["rev"], rev2), (fx["dep"], dep2), (fx["b1"], fx["b2"], b_other)
    )
    builder = make_builder(registry, fx["grants"])
    out = call(
        fx,
        registry=registry,
        builder=builder,
        result=result_for(fx["expected"], payload(CTX1, ["b-other"])),
    )
    assert (out.status, out.reason) == ("rejected", "view")
    assert out.accepted is None


def test_registry_without_source_block_refused_by_binding():
    fx = fixture()
    # The target source block must exist in the exact registry snapshot;
    # the trusted builder refuses the target binding at reconstruction.
    registry = p.Registry((fx["rev"],), (fx["dep"],), (fx["b2"],))
    builder = make_builder(registry, fx["grants"])
    out = call(fx, registry=registry, builder=builder)
    assert (out.status, out.reason) == ("rejected", "binding")
    assert out.accepted is None


def test_view_must_match_registry_snapshot_and_window():
    fx = fixture()
    # Same ID/revision/extraction but a tampered body and digest.
    forged = fx["b1"].model_copy(
        update={"text": BLOCK1 + " tampered", "text_sha256": digest(BLOCK1 + " tampered")}
    )
    out = call(fx, approved_blocks=(forged,))
    assert (out.status, out.reason) == ("rejected", "view")
    # The builder window is contiguous in block order.
    out = call(fx, approved_blocks=(fx["b2"], fx["b1"]))
    assert (out.status, out.reason) == ("rejected", "view")
    # The view length is bounded before the identity is built.
    out = call(fx, approved_blocks=())
    assert (out.status, out.reason) == ("rejected", "view")
    out = call(fx, approved_blocks=(fx["b1"],) * 4097)
    assert (out.status, out.reason) == ("rejected", "view")


def test_forged_target_refused_by_binding():
    fx = fixture()
    # A target whose own digest does not match its text cannot bind.
    forged = fx["target"].model_copy(update={"text_sha256": "0" * 64})
    out = call(fx, target=forged)
    assert (out.status, out.reason) == ("rejected", "binding")
    assert out.accepted is None


def test_incomplete_view_subset_omitting_target_refused():
    fx = fixture()
    # The same genuine complete request and exact identities, but the
    # explicit supplied view omits the target's own source block. The
    # receiving composition refuses before any support is admitted, with
    # no accepted annotation, under both the received 010-a builder and
    # the corrected 010-b builder.
    out = call(
        fx,
        approved_blocks=fx["view2"],
        result=result_for(fx["expected"], payload(CTX1, ["b1"])),
    )
    assert out.status == "rejected"
    assert out.accepted is None
    assert out.reason in ("identity", "view")


def test_grant_and_restriction_scope():
    fx = fixture()
    poor = fx["grants"].model_copy(update={"labels": ()})
    out = call(fx, builder=make_builder(fx["registry"], poor), grants=poor)
    assert (out.status, out.reason) == ("rejected", "scope")
    restriction = p.Restrictions(schema_version=1, corpora=("d",))
    out = call(
        fx,
        builder=make_builder(fx["registry"], fx["grants"], restriction),
        restrictions=restriction,
    )
    assert (out.status, out.reason) == ("rejected", "scope")
    ok = p.Restrictions(schema_version=1, corpora=("c",))
    out = call(
        fx, builder=make_builder(fx["registry"], fx["grants"], ok), restrictions=ok
    )
    assert out.status == "accepted"


@pytest.mark.parametrize(
    ("context", "expected_violation"),
    [
        ("Cache 513 MiB, 2048 chunks, 128 pages (v2.4.1).", "number"),
        ("Cache 512 MiB, 2048 chunks, 128 pages (v9.9.9).", "number"),
        ("Cache 512 MiB, 2048 chunks, 128 pages (model-x).", "identifier"),
        ("a 6 ms window", "number"),
    ],
)
def test_protected_fact_rules_refuse_substitutions(context, expected_violation):
    assert cv.protected_fact_violation(BLOCK1, context) == expected_violation
    assert cv.protected_fact_violation("a 5 ms window", "a 5 ms window") is None
    assert cv.protected_fact_violation("does not cache data", "cache data") == "negation"


def test_protected_fact_direct_cases():
    # A kept value with a changed unit is refused as a unit change.
    assert cv.protected_fact_violation("rated 12 V", "rated 12 A") == "unit"
    assert cv.protected_fact_violation(
        "rated 12 V and 48 A", "rated 48 V and 12 A"
    ) == "unit"
    # A changed value is a new numeric token.
    assert cv.protected_fact_violation("rated 12 V", "rated 13 V") == "number"
    # General and short-prefix identifier syntax are covered.
    assert cv.protected_fact_violation("code model-x live", "code model-y live") == "identifier"
    assert cv.protected_fact_violation("code AB-x active", "code AB-y active") == "identifier"
    assert cv.protected_fact_violation("code AB-17 active", "code AB-17 active") is None
    # A changed short prefix also introduces a new numeric token.
    assert cv.protected_fact_violation("code AB-17 active", "code AB-18 active") == "number"


def test_negation_rules_with_case_folding():
    # Consistent case folding: an uppercase original still protects.
    assert cv.protected_fact_violation(
        "The buffer DOES NOT retry timed writes.", "retry now"
    ) == "negation"
    assert cv.protected_fact_violation(
        "The buffer does not retry timed writes.", "RETRY now"
    ) == "negation"
    # A mixed context that keeps the negated form is not a violation.
    mixed = "The buffer does not retry timed writes; retry limits apply."
    assert cv.protected_fact_violation(
        "The buffer does not retry timed writes.", mixed
    ) is None
    # Mere neutral use of the core alongside the negated form.
    neutral = "The buffer does not retry timed writes. Retry limits are documented."
    assert cv.protected_fact_violation(
        "The buffer does not retry timed writes.", neutral
    ) is None
    # A concrete contradictory pair is refused.
    contradictory = (
        "The buffer does not retry timed writes. "
        "The buffer will retry timed writes."
    )
    assert cv.protected_fact_violation(
        "The buffer does not retry timed writes.", contradictory
    ) == "negation"
    # A substring of the core word is not the core.
    assert cv.protected_fact_violation(
        "The gateway does not retry failed requests.",
        "The gateway is retrying now.",
    ) is None
    assert cv.protected_fact_violation(
        "The gateway does not retry failed requests.",
        "The gateway retry failed requests.",
    ) == "negation"


def test_negation_and_facts_gate_the_result():
    fx = fixture()
    stripped = "The gateway retry failed requests."
    out = call_target2(
        fx, result=result_for(fx["expected2"], payload(stripped, ["b2"]))
    )
    assert (out.status, out.reason) == ("rejected", "facts")
    assert cv.protected_fact_violation(BLOCK2, stripped) == "negation"
    out = call_target2(
        fx, result=result_for(fx["expected2"], payload(CTX2, ["b2"]))
    )
    assert out.status == "accepted"
    assert out.accepted.context == CTX2


def test_needs_review_held_out():
    fx = fixture()
    out = call(fx, result=result_for(fx["expected"], payload(CTX1, ["b1"], True)))
    assert (out.status, out.reason) == ("needs_review", "review")
    assert out.accepted is None


def test_rejected_result_leaves_raw_path_unchanged():
    fx = fixture()
    out = call(fx, result=result_for(fx["expected"], payload(CTX1, ["nope"])))
    assert out.status == "rejected"
    # The original chunk stays eligible on its existing raw path.
    scope = fx["registry"].bind_chunk(fx["target"])
    assert scope.revision_id == fx["rev"].revision_id
    assert fx["target"].text == BLOCK1
    assert fx["b1"].text_sha256 == digest(fx["b1"].text)
    assert call(fx).status == "accepted"


def test_portable_scope_and_artifact_format():
    fx = fixture()
    pdf = revision(media_type="application/pdf")
    out = call(fx, original=pdf)
    assert (out.status, out.reason) == ("rejected", "scope")
    other = revision(corpus="d", access_labels=("other",), version="v2", logical_id="other")
    out = call(fx, original=other)
    assert (out.status, out.reason) == ("rejected", "scope")
    # Malformed supplied identities are not the construction's.
    out = call(fx, generation_fingerprint="sha256:" + "0" * 63)
    assert (out.status, out.reason) == ("rejected", "artifact")
    out = call(fx, original_view_fingerprint="sha256:zzz")
    assert (out.status, out.reason) == ("rejected", "artifact")


def test_rejected_identities_must_match_construction():
    fx = fixture()
    # A different view construction cannot carry the supplied digest:
    # the canonical parent fingerprint of the other one-block view.
    other_view_fp = parent_fingerprint(
        fx["rev"].revision_id, fx["dep"].extraction_id, fx["view2"]
    )
    out = call(fx, original_view_fingerprint=other_view_fp)
    assert (out.status, out.reason) == ("rejected", "artifact")
    # A different target's generation identity over the same view.
    out = call(fx, generation_fingerprint=fx["gen_fp2"])
    assert (out.status, out.reason) == ("rejected", "artifact")
    # The other target's full request on this target is an identity
    # refusal (retaining its own request ID and identities).
    out = call(
        fx,
        expected=fx["expected2"],
        result=result_for(fx["expected2"], payload(CTX2, ["b2"])),
    )
    assert (out.status, out.reason) == ("rejected", "identity")
    assert out.accepted is None
