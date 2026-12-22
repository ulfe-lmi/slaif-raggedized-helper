"""Owned owner-to-render composition witness (PAR-011-OWNED-RENDERING-A).

ONE actual combined seam: the verified 011-a owner-verified source
handoff (``context_worker._owned_source_handoff`` over the reopened
verified COMPLETE evidence) composed with the verified private enriched
render/count seam (``retrieval_representation._build_enriched``) through
the smallest adapter (``enriched_retrieval._owned_enriched_render``):
the exact owner path re-verifies the durable accepted evidence inside
its live ownership, and the adapter renders the versioned enriched text
in Architecture 11.1 order (trusted title, trusted heading path,
validated contextual description, original chunk text) and counts it
while the exact owner remains open.

Acceptance coverage (order PAR-011-OWNED-RENDERING-A):

- one real positive construction on an owned synthetic source (the
  established v2 whole-parent plan): completion -> publication -> the
  actual owner reopen over the verified evidence -> the enriched
  representation with the exact text order/bytes, the actual
  accepted-member digest as annotation provenance, the restrictive
  scope and the exact count receipt on the isolated cached native
  fixture, with a counted no-new-transport observation; the current
  annotation policy is observed by the owner gate on the same live
  path (the bounded observation before reusable data is returned) and
  the identity is the route-attested model of the durably verified
  record the same owner yielded;
- focused parity across the established v3 section mode (explicitly
  controlled receipt): the same adapter, the same 11.1 render order
  and identity formula, the current reader gate re-applied at the
  moment of representation use immediately before the count worker,
  and the raw/enriched variant separation;
- bounded fixed refusals: a terminal rejected job and stale current
  policy owner evidence refuse before any tokenizer invocation with no
  new transport and no alteration of the original text or the durable
  accepted evidence; the current reader gate refuses a scope the
  supplied grants do not cover before any tokenizer invocation;
- the emitted representation carries the actual accepted-member digest
  (the digest of the canonical re-encoding of the accepted member from
  the exact owner) and it changes the representation identity; a real
  count overflow (the declared bounded token policy at max_tokens=1
  against the actual fixture count) refuses through the same actual
  owned adapter after the owner reopen with the private content-free
  typed token-budget refusal - an ordinary RepresentationError with the
  exact content-free message and the bounded evidence (the exact
  over-budget count, the applicable limit, the exact committed
  accepted-member and rendered input identities and the immutable
  original identity; no rendered text, count receipt, policy, full
  source or scope object or annotation record) - with identical durable
  accepted bytes, the unchanged complete original, no new annotation
  transport and no recovery authority (the pre-worker character/byte
  caps are covered by the existing frozen renderer tests).

PAR-011-OWNED-ENRICHED-TEXT-REOPEN-A additions: both adapters now
consume the shared private original-owner context
(``enriched_retrieval._owned_enriched_components``) that performs the
owner reopen, the current reader check, the exact accepted-member
digest and the exact component assembly once, so the two focused
adapter witnesses below prove the unchanged counted behavior (the
existing real native counted representation on an owned synthetic
COMPLETE source, with the shared verified data re-derived by the
count-free read-side operation at exact rendered and canonical input
hashes and the annotation-bound representation ID, no worker startup
on the read side, no new annotation transport, and the original source
span content and the accepted storage preserved) and the bounded
wrong target, stale or rejected owner evidence plus the reader gate
refusing through the actual shared owner path before any render
evidence is handed back.

PAR-011-ENRICHED-TOKEN-OVERFLOW-A: the verified native receipt whose
count exceeds the declared bounded token policy now raises the private
``retrieval_representation._EnrichedTokenOverflowError`` refusal - a
RepresentationError carrying the exact existing content-free message
and the bounded evidence (the exact bounded count, the applicable
limit, and the immutable original, exact input and accepted-member
identities; no full source or scope objects) - constructed only after
the valid receipt checks and the successful Session closure, so it
propagates through the existing owner path and existing callers still
see the ordinary refusal with no counted result.  The extended real
bounded owner overflow witness below proves the refusal on the cached
synthetic native tokenizer, and the unit receipt controls keep a
receipt at the exact limit admitted and a malformed, mismatched,
unavailable or failed receipt, a closing failure and the pre-count
bounds as ordinary refusals.

All synthetic and offline: owned 127.0.0.1 loopback, unique synthetic
canary key, no external network, product services, real keys, GPU or
model downloads.  No raw entry changes, no encoder dispatch, no row or
snapshot admission, no CLI wiring or representative claim.  DHA NONE.
"""

import dataclasses
import hashlib
import json
import sys
from dataclasses import asdict
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))
from test_native_tokenizers import make_native  # noqa: E402

import test_contextualization_owned_reuse as v2  # noqa: E402
import test_contextualization_section_owned_worker as v3  # noqa: E402
from slaif_raggedized_helper import context_artifacts as ca  # noqa: E402
from slaif_raggedized_helper import context_job_plan  # noqa: E402
from slaif_raggedized_helper import context_worker as cw  # noqa: E402
from slaif_raggedized_helper import derived_store, jobs  # noqa: E402
from slaif_raggedized_helper import enriched_retrieval as er  # noqa: E402
from slaif_raggedized_helper import native_tokenizers as nt  # noqa: E402
from slaif_raggedized_helper import provenance_records as p  # noqa: E402
from slaif_raggedized_helper import retrieval_representation as rr  # noqa: E402


def _rendered_text(title, heading_path, description, chunk_text):
    """The exact Architecture 11.1 render order (donor seam formula)."""
    parts = [title, *heading_path, description, chunk_text]
    return "\n\n".join([x for x in parts[:-1] if x] + [parts[-1]])


def _identity(value, annotation_digest):
    """The pinned separate enriched identity formula (donor seam)."""
    identity = dict(
        revision_id=value.revision_id,
        extraction_id=value.extraction_id,
        chunk_id=value.chunk_id,
        source=value.source.model_dump(mode="json"),
        scope=value.scope.model_dump(mode="json"),
        variant="enriched",
        provenance=rr.ENRICHMENT_PROVENANCE,
        annotation_digest=annotation_digest,
        policy=asdict(rr.EnrichedPolicy()),
        rendered_sha256=value.rendered_sha256,
    )
    return hashlib.sha256(
        json.dumps(identity, sort_keys=True, ensure_ascii=True,
                   separators=(",", ":")).encode()
    ).hexdigest()


def _controlled_definition():
    return rr.native_tokenizers.Definition(
        Path("/unused"), "a" * 64, "0.21.4",
        "bge_representation", "revision", "raw",
    )


def _controlled_runtime():
    return rr.native_tokenizers.Runtime(Path("/unused"), Path("/unused"))


def _fake_session(monkeypatch, definition, count_value=4):
    """Explicitly controlled receipt: records worker order, no native run."""
    order = []

    class FakeSession:
        def __init__(self, *args):
            pass

        def __enter__(self):
            order.append("session")
            return self

        def __exit__(self, *args):
            pass

        def count(self, role, text):
            digest = hashlib.sha256(
                json.dumps([text, None], ensure_ascii=True,
                           separators=(",", ":")).encode()
            ).hexdigest()
            return rr.native_tokenizers.Count(
                count_value, definition.sha256, definition.backend_version, role,
                definition.model_revision, definition.preprocessing, digest, "single",
            )

    monkeypatch.setattr(rr, "Session", FakeSession)
    return order


def _forbidden_session(monkeypatch):
    reached = []

    def forbidden(*args, **kwargs):
        reached.append(True)
        raise AssertionError("tokenizer worker reached")

    monkeypatch.setattr(rr, "Session", forbidden)
    return reached


def test_owned_enriched_render_real_positive(tmp_path, server):
    """One real positive construction: the actual owner reopen over the
    verified evidence renders and counts the accepted enrichment on the
    isolated cached native fixture while the exact owner remains open."""
    (store, rev_a, rev_b, struct_a, struct_b, registry, blocks, extraction_id,
     target1, target2, result_a, result_b) = v2._journey(tmp_path)
    try:
        support = v2._widest_source_fragment(target1)
        ctx1 = v2._grounded_context(support)
        srv = server(v2._completed_scenario(
            [v2._message_item("m_eo", v2._annotation_json(ctx1, [support.block_id]))]))
        generator, _ = v2.make_generator(srv.url)
        builder = v2.make_builder(registry, model=v2.MODEL_ROUTE)
        built1, plan1 = v2._plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = v2._journal_root(tmp_path, "journal-owned-render")
        store_root = v2._store_root(tmp_path, "store-owned-render")
        store_pub = derived_store.Store(store_root)
        try:
            with v2._dispatch(journal_root, plan1.plan_bytes, builder, generator,
                              rev_a=rev_a, registry=registry, blocks=blocks,
                              target=target1) as outcome:
                assert outcome.status == "RUNNING"
                with outcome.publish(store_pub):
                    pass
        finally:
            store_pub.close()
        assert srv.count("/v1/responses") == 1
        # The annotation provenance expected from the exact owner: the
        # sha256 of the canonical re-encoding of the durably verified
        # accepted member.
        expected_digest = hashlib.sha256(ca.encode_accepted(outcome.accepted)).hexdigest()

        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")
        observed = {"policies": []}

        def observe():
            observed["policies"].append(v2.POLICY)
            return v2.POLICY

        store_reuse = derived_store.Store(store_root)
        try:
            value = er._owned_enriched_render(
                journal_root, plan1.plan_bytes, builder,
                original=rev_a, registry=registry, approved_blocks=blocks,
                target=target1, grants=v2.GRANTS_OK, restrictions=None,
                template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
                policy_observation=observe, store=store_reuse,
                definition=definition, native_runtime=runtime,
            )
        finally:
            store_reuse.close()

        # Exact Architecture 11.1 text order/bytes: the same admitted
        # original's source title (None in this fixture), the handoff
        # target's exact heading path, the same accepted record's
        # description and the complete original chunk text.
        expected_text = _rendered_text(rev_a.source.title, target1.heading_path,
                                       ctx1, target1.text)
        assert value.text == expected_text
        assert value.rendered_sha256 == hashlib.sha256(
            expected_text.encode("utf-8")).hexdigest()
        # The same admitted original's source record and the same
        # accepted record's restrictive scope.
        assert value.source == rev_a.source
        assert value.scope == outcome.accepted.enriched_scope
        assert value.scope == registry.bind_chunk(target1)
        # The actual accepted-member digest attached as provenance and
        # bound into the representation identity.
        assert value.annotation_digest == expected_digest
        assert value.variant == "enriched"
        assert value.provenance == rr.ENRICHMENT_PROVENANCE
        assert value.revision_id == rev_a.revision_id == target1.revision_id
        assert value.extraction_id == extraction_id
        assert value.chunk_id == target1.chunk_id
        assert value.representation_id == _identity(value, expected_digest)
        # The exact count receipt on the isolated cached native fixture:
        # parity with an independent one-shot native count of the exact
        # rendered text.
        direct = nt.count(definition, runtime, value.text)
        assert value.count == direct
        assert value.count.count > 0
        assert value.count.input_sha256 == hashlib.sha256(
            json.dumps([value.text, None], ensure_ascii=True,
                       separators=(",", ":")).encode()).hexdigest()
        # Recorded exactly where the current policy and identity were
        # observed: the bounded current-policy observation ran on the
        # same live owner path before reusable data was returned, and
        # the identity is the route-attested model of the durably
        # verified record the same owner yielded.
        assert observed["policies"] and set(observed["policies"]) == {v2.POLICY}
        assert outcome.accepted.model.name == v2.MODEL_NAME
        assert outcome.accepted.model.adapter == "gateway-responses"

        # Deterministic repetition on the verified evidence.
        store_again = derived_store.Store(store_root)
        try:
            again = er._owned_enriched_render(
                journal_root, plan1.plan_bytes, builder,
                original=rev_a, registry=registry, approved_blocks=blocks,
                target=target1, grants=v2.GRANTS_OK, restrictions=None,
                template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
                policy_observation=observe, store=store_again,
                definition=definition, native_runtime=runtime,
            )
        finally:
            store_again.close()
        assert again == value
        # Counted no-new-transport observation: the composition issued
        # no annotation call beyond the one dispatch invocation.
        assert srv.count("/v1/responses") == 1
        v2._assert_raw_available(store, rev_a, blocks)
    finally:
        store.close()


def test_owned_enriched_render_section_mode_parity(tmp_path, server, monkeypatch):
    """Focused parity on the established v3 section mode: the same
    adapter, the same 11.1 render order and identity formula, the reader
    gate re-applied immediately before the count worker, and the raw and
    enriched variants staying separate (explicitly controlled receipt)."""
    store_a, store_b, rev_a, rev_b, struct_a, struct_b, registry = v3._journey(tmp_path)
    try:
        blocks, note, target, builder, adapted = v3._section_request(
            registry, rev_a, struct_a)
        warm_decl = v3.block_by_prefix(blocks, '<a id="warmup">')
        ctx = v3._grounded_context(note)
        plan = context_job_plan.build_section_job_plan(
            adapted, target, template_id=v3.TEMPLATE_ID, policy=v3.POLICY)
        srv = server(v3._completed_scenario(
            [v3._message_item("m_eo_sec", v3._annotation_json(
                ctx, [note.block_id, warm_decl.block_id]))]))
        generator, _ = v3.make_generator(srv.url)
        journal_root = v3._journal_root(tmp_path, "journal-owned-render-sec")
        store_root = v3._store_root(tmp_path, "store-owned-render-sec")
        store_pub = derived_store.Store(store_root)
        try:
            with v3._dispatch(journal_root, plan.plan_bytes, builder, generator,
                              rev_a=rev_a, registry=registry, blocks=blocks,
                              target=target) as outcome:
                assert outcome.status == "RUNNING"
                with outcome.publish(store_pub):
                    pass
        finally:
            store_pub.close()
        assert srv.count("/v1/responses") == 1
        expected_digest = hashlib.sha256(ca.encode_accepted(outcome.accepted)).hexdigest()

        definition = _controlled_definition()
        order = _fake_session(monkeypatch, definition, count_value=4)
        real_allows = p.reader_allows

        def observing_allows(scope, grants, restrictions=None):
            order.append("gate")
            return real_allows(scope, grants, restrictions)

        monkeypatch.setattr(p, "reader_allows", observing_allows)

        store_reuse = derived_store.Store(store_root)
        try:
            value = er._owned_enriched_render(
                journal_root, plan.plan_bytes, builder,
                original=rev_a, registry=registry, approved_blocks=blocks,
                target=target, grants=v3.GRANTS_OK, restrictions=None,
                template_id=v3.TEMPLATE_ID, policy=v3.POLICY,
                store=store_reuse, definition=definition,
                native_runtime=_controlled_runtime(),
            )
        finally:
            store_reuse.close()

        # Same Architecture 11.1 render order and identity formula on
        # the section construction's exact target.
        expected_text = _rendered_text(rev_a.source.title, target.heading_path,
                                       ctx, target.text)
        assert value.text == expected_text
        assert value.rendered_sha256 == hashlib.sha256(
            expected_text.encode("utf-8")).hexdigest()
        assert value.source == rev_a.source
        assert value.scope == outcome.accepted.enriched_scope
        assert value.scope == registry.bind_chunk(target)
        assert value.annotation_digest == expected_digest
        assert value.representation_id == _identity(value, expected_digest)
        assert value.count.count == 4
        assert value.count.input_sha256 == hashlib.sha256(
            json.dumps([expected_text, None], ensure_ascii=True,
                       separators=(",", ":")).encode()).hexdigest()
        # The current reader gate was re-applied at the moment of
        # representation use, immediately before the count worker.
        assert order.count("session") == 1
        assert order[-2:] == ["gate", "session"]
        # The pinned separate enriched variant stays distinct from the
        # raw variant on the same chunk, source, scope and rendered
        # bytes.
        raw_identity = dict(
            revision_id=value.revision_id,
            extraction_id=value.extraction_id,
            chunk_id=value.chunk_id,
            source=value.source.model_dump(mode="json"),
            scope=value.scope.model_dump(mode="json"),
            variant="raw",
            policy=asdict(rr.Policy()),
            rendered_sha256=value.rendered_sha256,
        )
        raw_id = hashlib.sha256(
            json.dumps(raw_identity, sort_keys=True, ensure_ascii=True,
                       separators=(",", ":")).encode()).hexdigest()
        assert raw_id != value.representation_id
        # No new annotation transport on the composition path.
        assert srv.count("/v1/responses") == 1
    finally:
        store_a.close()
        store_b.close()


def test_owned_enriched_render_refuses_stale_or_rejected_owner_evidence(
        tmp_path, server, monkeypatch):
    """Bounded fixed refusals before any tokenizer invocation: a
    terminal rejected job (rejected owner evidence) and a verified
    COMPLETE journal whose current-policy observation is stale.  The
    stale refusal leaves the original text and the durable accepted
    evidence unaltered, with no new transport."""
    (store, rev_a, rev_b, struct_a, struct_b, registry, blocks, extraction_id,
     target1, target2, result_a, result_b) = v2._journey(tmp_path)
    try:
        builder = v2.make_builder(registry, model=v2.MODEL_ROUTE)
        support = v2._widest_source_fragment(target1)
        ctx1 = v2._grounded_context(support)

        # (a) A terminal rejected job: the review-required fixture
        #     persists the fixed terminal raw-only state; the
        #     composition refuses before any tokenizer invocation with
        #     no new transport.
        srv_ref = server(v2._completed_scenario(
            [v2._message_item("m_eo_ref", v2._annotation_json(
                ctx1, [support.block_id], needs_review=True))]))
        generator_ref, _ = v2.make_generator(srv_ref.url)
        built1, plan1 = v2._plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_ref = v2._journal_root(tmp_path, "journal-owned-render-ref")
        store_ref = derived_store.Store(v2._store_root(tmp_path, "store-owned-render-ref"))
        reached = _forbidden_session(monkeypatch)
        try:
            with v2._dispatch(journal_ref, plan1.plan_bytes, builder, generator_ref,
                              rev_a=rev_a, registry=registry, blocks=blocks,
                              target=target1) as out:
                assert out.status == "REJECTED"
                assert out.accepted is None
                event = out.journal.read()[0]["events"][-1]
                assert event["attempt"]["diagnostic_code"] == "CONTEXT_NEEDS_REVIEW"
            with pytest.raises(cw.ContextWorkerError) as refused:
                er._owned_enriched_render(
                    journal_ref, plan1.plan_bytes, builder,
                    original=rev_a, registry=registry, approved_blocks=blocks,
                    target=target1, grants=v2.GRANTS_OK, restrictions=None,
                    template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
                    store=store_ref, definition=_controlled_definition(),
                    native_runtime=_controlled_runtime(),
                )
            assert refused.value.code == "retry"
            assert not reached
        finally:
            store_ref.close()
        assert srv_ref.count("/v1/responses") == 1

        # (b) Stale current policy: the verified COMPLETE evidence with
        #     a current-policy observation that no longer matches the
        #     bound plan refuses before any tokenizer invocation,
        #     leaving the original text and the durable accepted
        #     evidence unaltered.
        srv_ok = server(v2._completed_scenario(
            [v2._message_item("m_eo_ok", v2._annotation_json(
                ctx1, [support.block_id]))]))
        generator_ok, _ = v2.make_generator(srv_ok.url)
        journal_ok = v2._journal_root(tmp_path, "journal-owned-render-stale")
        store_root = v2._store_root(tmp_path, "store-owned-render-stale")
        store_pub = derived_store.Store(store_root)
        try:
            with v2._dispatch(journal_ok, plan1.plan_bytes, builder, generator_ok,
                              rev_a=rev_a, registry=registry, blocks=blocks,
                              target=target1) as out:
                assert out.status == "RUNNING"
                with out.publish(store_pub):
                    pass
        finally:
            store_pub.close()
        assert srv_ok.count("/v1/responses") == 1

        def durable_evidence(store):
            handle = jobs.AnnotationJournal(journal_ok).own(plan1.plan_bytes)
            with handle:
                envelope, _ = handle.read()
                output = handle.verified_output(store)
                data = store.load(output.ref[7:]).members[0].data
            return envelope, data

        pre_store = derived_store.Store(store_root)
        try:
            before_envelope, before_bytes = durable_evidence(pre_store)
        finally:
            pre_store.close()
        original_text = target1.text

        store_reuse = derived_store.Store(store_root)
        try:
            with pytest.raises(cw.ContextWorkerError) as refused:
                er._owned_enriched_render(
                    journal_ok, plan1.plan_bytes, builder,
                    original=rev_a, registry=registry, approved_blocks=blocks,
                    target=target1, grants=v2.GRANTS_OK, restrictions=None,
                    template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
                    policy_observation=lambda: v2.POLICY_OTHER,
                    store=store_reuse, definition=_controlled_definition(),
                    native_runtime=_controlled_runtime(),
                )
            assert refused.value.code == "retry"
            assert not reached
        finally:
            store_reuse.close()

        post_store = derived_store.Store(store_root)
        try:
            after_envelope, after_bytes = durable_evidence(post_store)
        finally:
            post_store.close()
        assert (after_envelope, after_bytes) == (before_envelope, before_bytes)
        assert target1.text == original_text
        assert srv_ok.count("/v1/responses") == 1
        v2._assert_raw_available(store, rev_a, blocks)
    finally:
        store.close()


def test_owned_enriched_render_reader_gate_refuses_before_tokenizer(
        tmp_path, server, monkeypatch):
    """The current reader gate on the record's restrictive scope: a
    reader whose grants do not cover the scope is refused before any
    tokenizer invocation and no new transport is issued, with the
    verified evidence and raw availability intact."""
    (store, rev_a, rev_b, struct_a, struct_b, registry, blocks, extraction_id,
     target1, target2, result_a, result_b) = v2._journey(tmp_path)
    try:
        builder = v2.make_builder(registry, model=v2.MODEL_ROUTE)
        support = v2._widest_source_fragment(target1)
        ctx1 = v2._grounded_context(support)
        srv = server(v2._completed_scenario(
            [v2._message_item("m_eo_gate", v2._annotation_json(
                ctx1, [support.block_id]))]))
        generator, _ = v2.make_generator(srv.url)
        built1, plan1 = v2._plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = v2._journal_root(tmp_path, "journal-owned-render-gate")
        store_root = v2._store_root(tmp_path, "store-owned-render-gate")
        store_pub = derived_store.Store(store_root)
        try:
            with v2._dispatch(journal_root, plan1.plan_bytes, builder, generator,
                              rev_a=rev_a, registry=registry, blocks=blocks,
                              target=target1) as outcome:
                assert outcome.status == "RUNNING"
                with outcome.publish(store_pub):
                    pass
        finally:
            store_pub.close()
        assert srv.count("/v1/responses") == 1

        # A reader whose grants do not cover the record's restrictive
        # scope (the corpus is outside the grants).
        restricted = p.Grants(schema_version=1, corpora=("other",), versions=("1",),
                              labels=("internal",))
        restricted_builder = v2.make_builder(registry, grants=restricted,
                                             model=v2.MODEL_ROUTE)
        assert not p.reader_allows(outcome.accepted.enriched_scope, restricted, None)
        reached = _forbidden_session(monkeypatch)
        store_reuse = derived_store.Store(store_root)
        try:
            with pytest.raises(cw.ContextWorkerError) as refused:
                er._owned_enriched_render(
                    journal_root, plan1.plan_bytes, restricted_builder,
                    original=rev_a, registry=registry, approved_blocks=blocks,
                    target=target1, grants=restricted, restrictions=None,
                    template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
                    store=store_reuse, definition=_controlled_definition(),
                    native_runtime=_controlled_runtime(),
                )
            assert refused.value.code == "request"
            assert not reached
        finally:
            store_reuse.close()
        assert srv.count("/v1/responses") == 1
        v2._assert_raw_available(store, rev_a, blocks)
    finally:
        store.close()


def test_owned_enriched_render_count_overflow_typed_after_owner_reopen(
        tmp_path, server):
    """Real bounded owner overflow witness: the typed token-budget refusal.

    Reuses the existing verified COMPLETE fixture and a durable-evidence
    observation: the declared bounded token policy (max_tokens=1)
    against the actual cached native fixture count of the rendered
    text refuses after the owner reopen with the private content-free
    typed token-budget refusal - an ordinary RepresentationError with
    the exact content-free message and the bounded evidence (the exact
    over-budget count, the applicable limit, the exact committed
    accepted-member and rendered input identities and the immutable
    original identity) - with identical durable accepted bytes, the
    unchanged complete original, no new annotation transport and no
    recovery authority.  The pre-worker character/byte caps are covered
    by the existing frozen renderer tests.
    """
    (store, rev_a, rev_b, struct_a, struct_b, registry, blocks, extraction_id,
     target1, target2, result_a, result_b) = v2._journey(tmp_path)
    try:
        support = v2._widest_source_fragment(target1)
        ctx1 = v2._grounded_context(support)
        srv = server(v2._completed_scenario(
            [v2._message_item("m_eo_ovf", v2._annotation_json(
                ctx1, [support.block_id]))]))
        generator, _ = v2.make_generator(srv.url)
        builder = v2.make_builder(registry, model=v2.MODEL_ROUTE)
        built1, plan1 = v2._plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = v2._journal_root(tmp_path, "journal-owned-render-ovf")
        store_root = v2._store_root(tmp_path, "store-owned-render-ovf")
        store_pub = derived_store.Store(store_root)
        try:
            with v2._dispatch(journal_root, plan1.plan_bytes, builder, generator,
                              rev_a=rev_a, registry=registry, blocks=blocks,
                              target=target1) as outcome:
                assert outcome.status == "RUNNING"
                with outcome.publish(store_pub):
                    pass
        finally:
            store_pub.close()
        assert srv.count("/v1/responses") == 1

        # The durable accepted evidence observation before the refused
        # render: the verified COMPLETE journal envelope and the exact
        # canonical member bytes.
        def durable_evidence(store):
            handle = jobs.AnnotationJournal(journal_root).own(plan1.plan_bytes)
            with handle:
                envelope, _ = handle.read()
                output = handle.verified_output(store)
                data = store.load(output.ref[7:]).members[0].data
            return envelope, data

        pre_store = derived_store.Store(store_root)
        try:
            before_envelope, before_bytes = durable_evidence(pre_store)
        finally:
            pre_store.close()
        original_text = target1.text

        # The actual fixture count of the exact rendered text exceeds
        # the declared bounded token policy (max_tokens=1).
        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")
        rendered_text = _rendered_text(rev_a.source.title, target1.heading_path,
                                       ctx1, target1.text)
        direct = nt.count(definition, runtime, rendered_text)
        assert direct.count > 1
        expected_digest = hashlib.sha256(ca.encode_accepted(outcome.accepted)).hexdigest()
        overflow_policy = rr.EnrichedPolicy(max_tokens=1)

        store_reuse = derived_store.Store(store_root)
        try:
            with pytest.raises(rr._EnrichedTokenOverflowError,
                               match="^enriched representation refused$") as caught:
                er._owned_enriched_render(
                    journal_root, plan1.plan_bytes, builder,
                    original=rev_a, registry=registry, approved_blocks=blocks,
                    target=target1, grants=v2.GRANTS_OK, restrictions=None,
                    template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
                    store=store_reuse, definition=definition, native_runtime=runtime,
                    enriched_policy=overflow_policy,
                )
        finally:
            store_reuse.close()

        # The private content-free typed token-budget refusal through
        # the existing owner path: the ordinary RepresentationError
        # with the exact content-free message and the bounded evidence
        # - the exact over-budget count against the applicable limit,
        # the exact committed accepted-member and rendered input
        # identities, and the immutable original identity; no rendered
        # text, count receipt, policy, full source or scope objects or
        # annotation record, and no authority for a retry, plan or
        # journal change.
        assert isinstance(caught.value, rr.RepresentationError)
        evidence = caught.value.evidence
        assert (evidence.count, evidence.limit) == (direct.count, 1)
        assert evidence.revision_id == rev_a.revision_id == target1.revision_id
        assert evidence.extraction_id == extraction_id
        assert evidence.chunk_id == target1.chunk_id
        assert evidence.annotation_digest == expected_digest
        rendered_sha256 = hashlib.sha256(rendered_text.encode("utf-8")).hexdigest()
        assert evidence.rendered_sha256 == rendered_sha256
        assert evidence.input_sha256 == hashlib.sha256(
            json.dumps([rendered_text, None], ensure_ascii=True,
                       separators=(",", ":")).encode()).hexdigest()
        expected_rid = hashlib.sha256(json.dumps(dict(
            revision_id=target1.revision_id,
            extraction_id=extraction_id,
            chunk_id=target1.chunk_id,
            source=rev_a.source.model_dump(mode="json"),
            scope=outcome.accepted.enriched_scope.model_dump(mode="json"),
            variant="enriched",
            provenance=rr.ENRICHMENT_PROVENANCE,
            annotation_digest=expected_digest,
            policy=asdict(overflow_policy),
            rendered_sha256=rendered_sha256,
        ), sort_keys=True, ensure_ascii=True,
                          separators=(",", ":")).encode()).hexdigest()
        assert evidence.representation_id == expected_rid
        assert {f.name for f in dataclasses.fields(evidence)} == {
            "count", "limit", "revision_id", "extraction_id", "chunk_id",
            "rendered_sha256", "input_sha256", "annotation_digest",
            "representation_id",
        }
        assert type(evidence.count) is int

        # Identical durable accepted bytes and the unchanged complete
        # original; no new annotation transport was issued.
        post_store = derived_store.Store(store_root)
        try:
            after_envelope, after_bytes = durable_evidence(post_store)
        finally:
            post_store.close()
        assert (after_envelope, after_bytes) == (before_envelope, before_bytes)
        assert target1.text == original_text
        assert srv.count("/v1/responses") == 1
        v2._assert_raw_available(store, rev_a, blocks)
    finally:
        store.close()


def test_owned_enriched_text_reopen_parity_with_counted_representation(
        tmp_path, server, monkeypatch):
    """The two focused adapter witnesses: unchanged counted behavior and
    no worker startup on the read side.

    Reuses the existing composition fixture: the existing real native
    counted representation is built first on the owned synthetic
    COMPLETE source, and the count-free read-side operation then
    re-derives the same render evidence from the actual accepted owner
    through the shared original-owner context, with no tokenizer start
    and no new annotation transport, at exact rendered and canonical
    input hashes and the annotation-bound representation ID, leaving
    the original source span content and the accepted storage
    preserved.
    """
    (store, rev_a, rev_b, struct_a, struct_b, registry, blocks, extraction_id,
     target1, target2, result_a, result_b) = v2._journey(tmp_path)
    try:
        support = v2._widest_source_fragment(target1)
        ctx1 = v2._grounded_context(support)
        srv = server(v2._completed_scenario(
            [v2._message_item("m_eo_txt", v2._annotation_json(ctx1, [support.block_id]))]))
        generator, _ = v2.make_generator(srv.url)
        builder = v2.make_builder(registry, model=v2.MODEL_ROUTE)
        built1, plan1 = v2._plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_root = v2._journal_root(tmp_path, "journal-owned-text")
        store_root = v2._store_root(tmp_path, "store-owned-text")
        store_pub = derived_store.Store(store_root)
        try:
            with v2._dispatch(journal_root, plan1.plan_bytes, builder, generator,
                              rev_a=rev_a, registry=registry, blocks=blocks,
                              target=target1) as outcome:
                assert outcome.status == "RUNNING"
                with outcome.publish(store_pub):
                    pass
        finally:
            store_pub.close()
        assert srv.count("/v1/responses") == 1
        expected_digest = hashlib.sha256(ca.encode_accepted(outcome.accepted)).hexdigest()

        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")
        observed = {"policies": []}

        def observe():
            observed["policies"].append(v2.POLICY)
            return v2.POLICY

        # (1) Unchanged counted behavior: the existing real native
        #     counted representation on the cached synthetic fixture,
        #     with the exact count receipt and counted no-new-transport.
        store_reuse = derived_store.Store(store_root)
        try:
            counted = er._owned_enriched_render(
                journal_root, plan1.plan_bytes, builder,
                original=rev_a, registry=registry, approved_blocks=blocks,
                target=target1, grants=v2.GRANTS_OK, restrictions=None,
                template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
                policy_observation=observe, store=store_reuse,
                definition=definition, native_runtime=runtime,
            )
        finally:
            store_reuse.close()
        assert counted.text == _rendered_text(rev_a.source.title,
                                              target1.heading_path, ctx1,
                                              target1.text)
        assert counted.rendered_sha256 == hashlib.sha256(
            counted.text.encode("utf-8")).hexdigest()
        assert counted.source == rev_a.source
        assert counted.scope == outcome.accepted.enriched_scope
        assert counted.annotation_digest == expected_digest
        assert counted.representation_id == _identity(counted, expected_digest)
        direct = nt.count(definition, runtime, counted.text)
        assert counted.count == direct
        assert counted.count.input_sha256 == hashlib.sha256(
            json.dumps([counted.text, None], ensure_ascii=True,
                       separators=(",", ":")).encode()).hexdigest()
        assert observed["policies"] and set(observed["policies"]) == {v2.POLICY}
        assert srv.count("/v1/responses") == 1

        def durable_evidence(st):
            handle = jobs.AnnotationJournal(journal_root).own(plan1.plan_bytes)
            with handle:
                envelope, _ = handle.read()
                output = handle.verified_output(st)
                data = st.load(output.ref[7:]).members[0].data
            return envelope, data

        pre_store = derived_store.Store(store_root)
        try:
            before_envelope, before_bytes = durable_evidence(pre_store)
        finally:
            pre_store.close()
        original_text = target1.text

        # (2) No worker startup on the read side: the count-free
        #     operation re-derives the same render evidence from the
        #     actual accepted owner through the shared context without
        #     starting a tokenizer or issuing a new annotation call.
        reached = _forbidden_session(monkeypatch)
        store_reopen = derived_store.Store(store_root)
        try:
            evidence = er._owned_enriched_text(
                journal_root, plan1.plan_bytes, builder,
                original=rev_a, registry=registry, approved_blocks=blocks,
                target=target1, grants=v2.GRANTS_OK, restrictions=None,
                template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
                policy_observation=observe, store=store_reopen,
            )
        finally:
            store_reopen.close()
        assert not reached

        # Exact parity with the existing real native counted
        # representation: the shared verified data yields the exact
        # rendered and canonical input hashes and the annotation-bound
        # representation ID, on the same source identity, restrictive
        # scope, accepted-member digest, policy and variant.
        assert evidence.text == counted.text
        assert evidence.rendered_sha256 == counted.rendered_sha256
        assert evidence.input_sha256 == counted.count.input_sha256
        assert evidence.representation_id == counted.representation_id
        assert evidence.annotation_digest == counted.annotation_digest == expected_digest
        assert evidence.source == counted.source == rev_a.source
        assert evidence.scope == counted.scope == outcome.accepted.enriched_scope
        assert evidence.scope == registry.bind_chunk(target1)
        assert evidence.variant == counted.variant == "enriched"
        assert evidence.provenance == counted.provenance == rr.ENRICHMENT_PROVENANCE
        assert evidence.policy == counted.policy == rr.EnrichedPolicy()
        assert evidence.revision_id == counted.revision_id == rev_a.revision_id
        assert evidence.extraction_id == counted.extraction_id == extraction_id
        assert evidence.chunk_id == counted.chunk_id == target1.chunk_id
        # Read-side evidence carries no count and no session-derived
        # receipt field.
        assert not hasattr(evidence, "count")
        # The current annotation policy was observed by the owner gate
        # on the same live path during the reopen.
        assert observed["policies"] == [v2.POLICY, v2.POLICY]

        # No new annotation transport; the original source span
        # content and the accepted storage are preserved.
        assert srv.count("/v1/responses") == 1
        post_store = derived_store.Store(store_root)
        try:
            after_envelope, after_bytes = durable_evidence(post_store)
        finally:
            post_store.close()
        assert (after_envelope, after_bytes) == (before_envelope, before_bytes)
        assert target1.text == original_text
        v2._assert_raw_available(store, rev_a, blocks)
    finally:
        store.close()


def test_owned_enriched_text_owner_refusals_before_render_evidence(
        tmp_path, server, monkeypatch):
    """Bounded refusals through the actual shared owner path before any
    render evidence is handed back: a wrong target, a terminal rejected
    job, a stale current policy over verified COMPLETE evidence, and a
    reader whose grants do not cover the restrictive scope, with no
    tokenizer start, no new transport and the durable accepted evidence
    and the original text unaltered."""
    (store, rev_a, rev_b, struct_a, struct_b, registry, blocks, extraction_id,
     target1, target2, result_a, result_b) = v2._journey(tmp_path)
    try:
        builder = v2.make_builder(registry, model=v2.MODEL_ROUTE)
        support = v2._widest_source_fragment(target1)
        ctx1 = v2._grounded_context(support)

        # (a) A terminal rejected job: the review-required fixture
        #     persists the fixed terminal raw-only state; the read-side
        #     reopen refuses before any render evidence with no new
        #     transport.
        srv_ref = server(v2._completed_scenario(
            [v2._message_item("m_eo_txt_ref", v2._annotation_json(
                ctx1, [support.block_id], needs_review=True))]))
        generator_ref, _ = v2.make_generator(srv_ref.url)
        built1, plan1 = v2._plan_for(builder, rev_a, extraction_id, blocks, target1)
        journal_ref = v2._journal_root(tmp_path, "journal-owned-text-ref")
        store_ref = derived_store.Store(v2._store_root(tmp_path, "store-owned-text-ref"))
        reached = _forbidden_session(monkeypatch)
        try:
            with v2._dispatch(journal_ref, plan1.plan_bytes, builder, generator_ref,
                              rev_a=rev_a, registry=registry, blocks=blocks,
                              target=target1) as out:
                assert out.status == "REJECTED"
                assert out.accepted is None
            with pytest.raises(cw.ContextWorkerError) as refused:
                er._owned_enriched_text(
                    journal_ref, plan1.plan_bytes, builder,
                    original=rev_a, registry=registry, approved_blocks=blocks,
                    target=target1, grants=v2.GRANTS_OK, restrictions=None,
                    template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
                    store=store_ref,
                )
            assert refused.value.code == "retry"
            assert not reached
        finally:
            store_ref.close()
        assert srv_ref.count("/v1/responses") == 1

        # (b) Stale current policy: the verified COMPLETE evidence with
        #     a current-policy observation that no longer matches the
        #     bound plan refuses before any render evidence, leaving
        #     the original text and the durable accepted evidence
        #     unaltered.
        srv_ok = server(v2._completed_scenario(
            [v2._message_item("m_eo_txt_ok", v2._annotation_json(
                ctx1, [support.block_id]))]))
        generator_ok, _ = v2.make_generator(srv_ok.url)
        journal_ok = v2._journal_root(tmp_path, "journal-owned-text-stale")
        store_root = v2._store_root(tmp_path, "store-owned-text-stale")
        store_pub = derived_store.Store(store_root)
        try:
            with v2._dispatch(journal_ok, plan1.plan_bytes, builder, generator_ok,
                              rev_a=rev_a, registry=registry, blocks=blocks,
                              target=target1) as outcome:
                assert outcome.status == "RUNNING"
                with outcome.publish(store_pub):
                    pass
        finally:
            store_pub.close()
        assert srv_ok.count("/v1/responses") == 1

        def durable_evidence(st):
            handle = jobs.AnnotationJournal(journal_ok).own(plan1.plan_bytes)
            with handle:
                envelope, _ = handle.read()
                output = handle.verified_output(st)
                data = st.load(output.ref[7:]).members[0].data
            return envelope, data

        pre_store = derived_store.Store(store_root)
        try:
            before_envelope, before_bytes = durable_evidence(pre_store)
        finally:
            pre_store.close()
        original_text = target1.text

        store_reuse = derived_store.Store(store_root)
        try:
            with pytest.raises(cw.ContextWorkerError) as refused:
                er._owned_enriched_text(
                    journal_ok, plan1.plan_bytes, builder,
                    original=rev_a, registry=registry, approved_blocks=blocks,
                    target=target1, grants=v2.GRANTS_OK, restrictions=None,
                    template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
                    policy_observation=lambda: v2.POLICY_OTHER,
                    store=store_reuse,
                )
            assert refused.value.code == "retry"
            assert not reached
        finally:
            store_reuse.close()

        post_store = derived_store.Store(store_root)
        try:
            after_envelope, after_bytes = durable_evidence(post_store)
        finally:
            post_store.close()
        assert (after_envelope, after_bytes) == (before_envelope, before_bytes)
        assert target1.text == original_text
        assert srv_ok.count("/v1/responses") == 1

        # (c) A bounded wrong target through the actual owner gate:
        #     the supplied plan is not the complete admission plan of
        #     the reconstruction of that target; the fixed pre-journal
        #     refusal, no render evidence, no journal mutation.
        store_wrong = derived_store.Store(store_root)
        try:
            with pytest.raises(cw.ContextWorkerError) as refused:
                er._owned_enriched_text(
                    journal_ok, plan1.plan_bytes, builder,
                    original=rev_a, registry=registry, approved_blocks=blocks,
                    target=target2, grants=v2.GRANTS_OK, restrictions=None,
                    template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
                    store=store_wrong,
                )
            assert refused.value.code == "plan"
            assert not reached
        finally:
            store_wrong.close()
        assert srv_ok.count("/v1/responses") == 1

        # (d) The current reader gate: a reader whose grants do not
        #     cover the record's restrictive scope refuses before any
        #     render evidence with no new transport.
        restricted = p.Grants(schema_version=1, corpora=("other",), versions=("1",),
                              labels=("internal",))
        restricted_builder = v2.make_builder(registry, grants=restricted,
                                             model=v2.MODEL_ROUTE)
        assert not p.reader_allows(outcome.accepted.enriched_scope, restricted, None)
        store_gate = derived_store.Store(store_root)
        try:
            with pytest.raises(cw.ContextWorkerError) as refused:
                er._owned_enriched_text(
                    journal_ok, plan1.plan_bytes, restricted_builder,
                    original=rev_a, registry=registry, approved_blocks=blocks,
                    target=target1, grants=restricted, restrictions=None,
                    template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
                    store=store_gate,
                )
            assert refused.value.code == "request"
            assert not reached
        finally:
            store_gate.close()
        assert srv_ok.count("/v1/responses") == 1
        v2._assert_raw_available(store, rev_a, blocks)
    finally:
        store.close()
