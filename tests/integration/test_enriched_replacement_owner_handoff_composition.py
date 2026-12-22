"""Replacement owner handoff to the fixed enriched batch planner witness.

Order PAR-011-ENRICHED-REPLACEMENT-OWNER-HANDOFF-A.  The actual owner
selected by the bounded, original-preserving overflow recovery is
carried into the existing enriched embedding planner: the private
owner-request entry
(``enriched_overflow_recovery._owned_enriched_overflow_recovery_owner_request``)
takes one exact existing ``enriched_embedding_batch_plan.OwnerRequest``
- the admitted source's trusted owner declaration - plus the generator
adapter, tokenizer definition, native runtime and enriched policy,
runs the shared bounded overflow operation on the request's established
fields (the same actual fixed owner-counted render, the same fixed
rule, dispatch and COMPLETE-only counted gate, the same established
refusals), and returns the selected source's request - that same
request on ordinary fit, or the established ``dataclasses.replace``
changing just ``plan_bytes`` and ``builder`` to the exact replacement
builder and plan on a successful replacement.  The real fixed enriched
batch planner then independently re-opens the selected accepted owner
and binds the same exact rendered bytes, count, representation
identity and original source scope: a detached count, input digest or
plan cannot substitute for the live owner, and the current policy and
runtime verification stay on the existing current-owner route.

Witness: the genuine owned synthetic fixture with an accepted
overflowing original (the twelve-word grounded context over the
approved cached native tokenizer fixture), a single distinct bounded
accepted replacement (the one-word replacement context) and the
actual native fit: the original owner remains a real typed overflow
for the applicable representation budget, the replacement request
carries exactly the replacement builder and plan, the planner admits
the replacement declaration with the independently recomputed ordered
row and source identities, and no new annotation dispatch occurs when
the replacement request is consumed.  The ordinary fitted input
returns that same request with its original owner, the unverified or
unavailable replacement states (a terminal REJECTED, a retained
in-flight RUNNING, the minimum-cap close) retain the recorded original
typed refusal, and a stale current-policy observation on the
planner's own current-owner route refuses before any tokenizer or
transport.

All synthetic and offline: owned 127.0.0.1 loopback, controlled
generator responses, approved cached native tokenizer fixture, no
external network, product services, real keys, GPU or model
downloads, no encoder or representative claims, no publication or
snapshot, no CLI wiring, no persistent authority carrier.  DHA NONE.
"""

from __future__ import annotations

import hashlib
import json
import sys
from dataclasses import asdict
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))
from test_embedding_artifacts import setup_tree, write_config  # noqa: E402
from test_native_tokenizers import make_native  # noqa: E402
from test_retrieval_representation_composition import make_bundle  # noqa: E402

import test_contextualization_owned_reuse as v2  # noqa: E402
from slaif_raggedized_helper import context_generation as cg  # noqa: E402
from slaif_raggedized_helper import context_job_plan as cjp  # noqa: E402
from slaif_raggedized_helper import context_worker as cw  # noqa: E402
from slaif_raggedized_helper import derived_store  # noqa: E402
from slaif_raggedized_helper import embedding_artifacts  # noqa: E402
from slaif_raggedized_helper import (  # noqa: E402
    enriched_embedding_batch_plan as ebp,
)
from slaif_raggedized_helper import (  # noqa: E402
    enriched_overflow_recovery as eor,
)
from slaif_raggedized_helper import enriched_retrieval as er  # noqa: E402
from slaif_raggedized_helper import embedding_space as space  # noqa: E402
from slaif_raggedized_helper import jobs  # noqa: E402
from slaif_raggedized_helper import native_tokenizers as nt  # noqa: E402
from slaif_raggedized_helper import provenance_records as p  # noqa: E402
from slaif_raggedized_helper import retrieval_representation as rr  # noqa: E402
from slaif_raggedized_helper import schema  # noqa: E402

# The fixed applicable bounded token budget of the witness: the
# journey's exact rendered text measures 301 native tokens with the
# twelve-word grounded context and 290 with the one-word replacement
# context on the approved cached fixture, so 295 admits the
# replacement and overflows the original.
BUDGET = rr.EnrichedPolicy(max_tokens=295)
# The default admitted output cap (context_generation default).
ORIGINAL_CAP = 160
# The fixed bounded rule applied to the default admitted cap.
REPLACEMENT_CAP = 80
# The declared runtime digest carried by the witness plans.
RUNTIME = "sha256:" + "cd" * 32


@pytest.fixture
def journey(tmp_path):
    """The owned DOC_A journey plus its revalidated ingestion bundle."""
    paths, runtime, make = make_native(tmp_path)
    root = tmp_path / "model"
    manifest = setup_tree(root)
    write_config(root, manifest, "tokenizer", paths[0].read_bytes())
    raw = json.dumps(manifest).encode()
    inv = embedding_artifacts.verify_artifacts(raw, root)
    files = {x.role: x for x in inv.files}
    d = schema.EmbeddingDefinition(
        model_name="BAAI/bge-m3",
        checkpoint_revision=inv.model_revision,
        checkpoint_sha256=files["weights"].sha256,
        tokenizer_revision=inv.model_revision,
        pooling="cls",
        dimensions=1024,
    )
    t = nt.Definition(
        root / "tokenizer.json",
        files["tokenizer"].sha256,
        "0.21.4",
        "bge_representation",
        inv.model_revision,
        "identity",
    )
    (store, rev_a, _rev_b, _struct_a, _struct_b, _journey_registry,
     _journey_blocks, _journey_extraction_id, _target1, _target2,
     _result_a, _result_b) = v2._journey(tmp_path)
    try:
        defs = (make(paths[0], "bge_body"), t, make(paths[1], "reranker_pair"))
        metadata, members, item, result = make_bundle(store, rev_a, defs, runtime)
        assert len(result.chunks) >= 2
        yield dict(
            store=store,
            rev_a=rev_a,
            registry=p.Registry((rev_a,), (item.dependency,), item.blocks),
            blocks=item.blocks,
            extraction_id=item.dependency.extraction_id,
            targets=(result.chunks[0], result.chunks[1]),
            metadata=metadata,
            members=members,
            manifest=raw,
            root=root,
            d=d,
            t=t,
            inventory=inv.inventory_id,
            runtime=runtime,
        )
    finally:
        store.close()


def _rendered(title, heading_path, description, chunk_text):
    """The exact Architecture 11.1 render order (donor seam formula)."""
    parts = [title, *heading_path, description, chunk_text]
    return "\n\n".join([x for x in parts[:-1] if x] + [parts[-1]])


def _journal_dirs(journal_root):
    root = Path(journal_root) / jobs.JOURNAL_DIR
    if not root.is_dir():
        return []
    return sorted(entry.name for entry in root.iterdir())


def _original_owned(j, tmp_path, server, item_prefix, *, name="ho",
                    builder=None, sampling=None, original_uses_short=False,
                    needs_review_caps=frozenset()):
    """The actual owned accepted original job plus its loopback wiring.

    The controlled generator response is bound to the request's exact
    ``max_output_tokens``: the admitted original job's cap receives
    the witness context for that cap, so the original accepted
    description and the bounded replacement's constrained generation
    are distinct controlled responses on the same owned server.
    """
    target = j["targets"][0]
    support = v2._widest_source_fragment(target)
    long_ctx = v2._grounded_context(support)
    short_ctx = " ".join(support.copied_text.split()[:1])
    if builder is None:
        if sampling is None:
            builder = v2.make_builder(j["registry"], model=v2.MODEL_ROUTE)
        else:
            builder = v2.make_builder(j["registry"], model=v2.MODEL_ROUTE,
                                      sampling=sampling)
    original_cap = builder._sampling.max_output_tokens

    def context_for(cap):
        if cap == original_cap:
            return short_ctx if original_uses_short else long_ctx
        return short_ctx

    def scenario(h, record):
        body = json.loads(record.body)
        cap = body["max_output_tokens"]
        annotation = v2._annotation_json(
            context_for(cap), [support.block_id],
            needs_review=cap in needs_review_caps)
        h._send_json(
            200,
            {
                "id": "resp_ho", "object": "response", "created_at": 123,
                "status": "completed", "model": v2.MODEL_NAME,
                "output": [v2._message_item(item_prefix, annotation)],
                "usage": {"input_tokens": 111, "output_tokens": 6},
            },
        )

    srv = server(scenario)
    generator, _ = v2.make_generator(srv.url)
    built1 = builder.build_request(
        j["rev_a"].revision_id, j["extraction_id"], j["blocks"], target)
    plan1 = cjp.build_job_plan(
        built1, target, template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
        runtime=RUNTIME)
    journal_root = v2._journal_root(tmp_path, f"journal-{name}")
    store_root = v2._store_root(tmp_path, f"store-{name}")
    store_pub = derived_store.Store(store_root)
    try:
        with cw.owned_annotation_attempt(
                journal_root, plan1.plan_bytes, builder, generator,
                original=j["rev_a"], registry=j["registry"],
                approved_blocks=j["blocks"], target=target,
                grants=v2.GRANTS_OK, restrictions=None,
                template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
                runtime=RUNTIME) as outcome:
            assert outcome.status == "RUNNING"
            assert outcome.accepted is not None
            with outcome.publish(store_pub):
                pass
    finally:
        store_pub.close()
    assert srv.count("/v1/responses") == 1
    return dict(
        j=j, srv=srv, generator=generator, builder=builder,
        plan1=plan1, journal_root=journal_root, store_root=store_root,
        target=target, support=support, long_ctx=long_ctx,
        short_ctx=short_ctx,
    )


def _durable_evidence(journal_root, plan_bytes, store_root):
    """The verified COMPLETE journal envelope, output locator and member bytes."""
    store = derived_store.Store(store_root)
    try:
        handle = jobs.AnnotationJournal(journal_root).own(plan_bytes)
        with handle:
            envelope, _ = handle.read()
            output = handle.verified_output(store)
            data = store.load(output.ref[7:]).members[0].data
    finally:
        store.close()
    return envelope, output, data


def _read_envelope(journal_root, plan_bytes):
    """Reopen the durable journal and return its envelope (no publish)."""
    handle = jobs.AnnotationJournal(journal_root).own(plan_bytes)
    with handle:
        envelope, _ = handle.read()
    return envelope


def _replacement_plans(setup):
    """The test's independent reconstruction of the fixed-rule replacement."""
    j = setup["j"]
    sampling = cg.Sampling(temperature=0.2, top_p=0.9,
                           max_output_tokens=REPLACEMENT_CAP)
    builder80 = v2.make_builder(j["registry"], model=v2.MODEL_ROUTE,
                                sampling=sampling)
    built2 = builder80.build_request(
        j["rev_a"].revision_id, j["extraction_id"], j["blocks"],
        setup["target"])
    plan2 = cjp.build_job_plan(
        built2, setup["target"], template_id=v2.TEMPLATE_ID,
        policy=v2.POLICY, runtime=RUNTIME)
    return builder80, built2, plan2


def _request(j, setup, *, builder, plan, store_root, observation=None):
    """The trusted request input: one exact existing OwnerRequest."""
    return ebp.OwnerRequest(
        setup["journal_root"], plan.plan_bytes, builder,
        original=j["rev_a"], registry=j["registry"],
        approved_blocks=j["blocks"], target=setup["target"],
        grants=v2.GRANTS_OK, restrictions=None,
        template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
        runtime=RUNTIME, policy_observation=observation,
        store=derived_store.Store(store_root),
    )


def _entry(setup, request, definition, runtime, enriched_policy=BUDGET):
    """The new private owner-request entry (the caller keeps the store)."""
    return eor._owned_enriched_overflow_recovery_owner_request(
        request, setup["generator"], definition, runtime, enriched_policy,
    )


def _original_counted(setup, definition, runtime, enriched_policy=BUDGET):
    """The actual fixed owner-counted render on the original owner."""
    j = setup["j"]
    store = derived_store.Store(setup["store_root"])
    try:
        return er._owned_enriched_render(
            setup["journal_root"], setup["plan1"].plan_bytes,
            setup["builder"],
            original=j["rev_a"], registry=j["registry"],
            approved_blocks=j["blocks"], target=setup["target"],
            grants=v2.GRANTS_OK, restrictions=None,
            template_id=v2.TEMPLATE_ID, policy=v2.POLICY,
            store=store, definition=definition, native_runtime=runtime,
            enriched_policy=enriched_policy, runtime=RUNTIME,
        )
    finally:
        store.close()


def _wire_bodies(setup):
    return [json.loads(record.body)
            for record in setup["srv"].requests
            if record.path == "/v1/responses"]


def _plan_args(j, ids):
    return (
        j["store"], j["metadata"], j["members"], ids, j["manifest"],
        j["root"], j["d"], j["t"], j["inventory"], j["runtime"],
    )


def _forbidden_session(monkeypatch):
    reached = []

    def forbidden(*args, **kwargs):
        reached.append(True)
        raise AssertionError("tokenizer worker reached")

    monkeypatch.setattr(rr, "Session", forbidden)
    return reached


def _expected_row(j, target, scope, annotation_digest, text, count, policy):
    """The independent recomputation of the planner's exact source-bound row."""
    identity = dict(
        revision_id=target.revision_id,
        extraction_id=target.extraction_id,
        chunk_id=target.chunk_id,
        source=j["rev_a"].source.model_dump(mode="json"),
        scope=scope.model_dump(mode="json"),
        variant="enriched",
        provenance=rr.ENRICHMENT_PROVENANCE,
        annotation_digest=annotation_digest,
        policy=asdict(policy),
        rendered_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
    )
    representation_id = hashlib.sha256(
        json.dumps(identity, sort_keys=True, ensure_ascii=True,
                   separators=(",", ":")).encode()
    ).hexdigest()

    def strip(x):
        return x.removeprefix("sha256:")

    return dict(
        chunk_id=target.chunk_id,
        revision_id=target.revision_id,
        extraction_id=target.extraction_id,
        representation_id=representation_id,
        rendered_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
        source_scope_sha256=strip(
            schema.fingerprint(
                dict(kind="embedding-source-scope-v1",
                     scope=scope.model_dump(mode="json"))
            )
        ),
        input_sha256=hashlib.sha256(
            json.dumps([text, None], ensure_ascii=True,
                       separators=(",", ":")).encode()
        ).hexdigest(),
        token_count=count,
    )


def test_handoff_replacement_request_consumed_by_real_planner(
        journey, tmp_path, server):
    """The selected replacement owner enters the real planner as the exact
    replacement builder and plan, with the same ordered row and source
    identities, no new dispatch and the original durable bytes intact."""
    j = journey
    setup = _original_owned(j, tmp_path, server, "m_ho_main")
    target = setup["target"]
    try:
        builder80, _built2, plan2 = _replacement_plans(setup)
        assert plan2.plan_bytes != setup["plan1"].plan_bytes
        assert (jobs.make_spec(plan2.plan_bytes).job_id
                != jobs.make_spec(setup["plan1"].plan_bytes).job_id)

        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")

        # The exact existing OwnerRequest boundary: a bounded
        # non-owner declaration is refused before any field is read
        # or owner work begins (no attribute access, no transport,
        # no journal work).
        class _NotAnOwnerRequest:
            pass

        with pytest.raises(rr.RepresentationError,
                           match="^enriched representation refused$"):
            _entry(setup, _NotAnOwnerRequest(), definition, runtime)
        assert setup["srv"].count("/v1/responses") == 1
        assert _journal_dirs(setup["journal_root"]) == [
            jobs.make_spec(setup["plan1"].plan_bytes).job_id[7:]]

        # The direct native counts of the exact rendered texts (the
        # independent fit oracle, measured live on the cached fixture).
        rendered_orig = _rendered(
            j["rev_a"].source.title, target.heading_path,
            setup["long_ctx"], target.text)
        rendered_repl = _rendered(
            j["rev_a"].source.title, target.heading_path,
            setup["short_ctx"], target.text)
        direct_orig = nt.count(definition, runtime, rendered_orig)
        direct_repl = nt.count(definition, runtime, rendered_repl)
        assert direct_orig.count > BUDGET.max_tokens >= direct_repl.count

        before_envelope, before_output, before_bytes = _durable_evidence(
            setup["journal_root"], setup["plan1"].plan_bytes,
            setup["store_root"])

        observations = []

        def observe():
            observations.append(v2.POLICY)
            return v2.POLICY

        req = _request(
            j, setup, builder=setup["builder"], plan=setup["plan1"],
            store_root=setup["store_root"], observation=observe)
        selected = _entry(setup, req, definition, runtime)

        # The successful replacement carries only the exact replacement
        # builder and plan selected by that single owned operation;
        # original, target, reader, current policy, runtime and store
        # stay intact.
        assert type(selected) is ebp.OwnerRequest
        assert selected is not req
        assert selected.journal_root is setup["journal_root"]
        assert selected.plan_bytes == plan2.plan_bytes
        assert selected.builder is not setup["builder"]
        assert (selected.builder._sampling.max_output_tokens
                == REPLACEMENT_CAP)
        assert selected.builder._model == v2.MODEL_ROUTE
        assert selected.original is j["rev_a"]
        assert selected.registry is j["registry"]
        assert selected.approved_blocks is j["blocks"]
        assert selected.target is target
        assert selected.grants is v2.GRANTS_OK
        assert selected.restrictions is None
        assert selected.template_id == v2.TEMPLATE_ID
        assert selected.policy == v2.POLICY
        assert selected.runtime == RUNTIME
        assert selected.policy_observation is observe
        assert selected.store is req.store

        # The one fresh dispatch: the original (160) then the
        # replacement (80), the configured identity preserved.
        assert setup["srv"].count("/v1/responses") == 2
        bodies = _wire_bodies(setup)
        assert [body["max_output_tokens"] for body in bodies] == [
            ORIGINAL_CAP, REPLACEMENT_CAP]
        for field in ("model", "input", "instructions", "temperature",
                      "top_p", "text"):
            assert bodies[0][field] == bodies[1][field]

        # The original owner remains a real typed overflow for that
        # representation budget.
        with pytest.raises(rr._EnrichedTokenOverflowError,
                           match="^enriched representation refused$") \
                as caught:
            _original_counted(setup, definition, runtime)
        evidence = caught.value.evidence
        assert (evidence.count, evidence.limit) == (
            direct_orig.count, BUDGET.max_tokens)
        assert evidence.annotation_digest == hashlib.sha256(
            before_bytes).hexdigest()
        assert evidence.revision_id == j["rev_a"].revision_id
        assert evidence.chunk_id == target.chunk_id

        # The real enriched batch planner independently re-opens the
        # selected accepted replacement owner and binds the same exact
        # rendered bytes, count, representation identity and original
        # source scope; no new annotation dispatch on consumption.
        srv_before = setup["srv"].count("/v1/responses")
        prepared = ebp.build(
            *_plan_args(j, [target.chunk_id]),
            requests=(selected,), enriched_policy=BUDGET)
        assert setup["srv"].count("/v1/responses") == srv_before
        obj = json.loads(prepared.plan_bytes)
        assert obj["format"] == "embedding-job-plan-v1"
        assert obj["purpose"] == "prepare"

        # The distinct verified COMPLETE replacement job with its own
        # published member; the row's annotation provenance is the
        # independently read durable member digest.
        after_envelope, after_output, repl_bytes = _durable_evidence(
            setup["journal_root"], plan2.plan_bytes, setup["store_root"])
        assert (after_envelope["events"][-1]["state"]["status"]
                == "COMPLETE")
        assert after_output.ref != before_output.ref
        assert repl_bytes != before_bytes
        assert prepared.texts == (rendered_repl,)
        assert obj["rows"] == [_expected_row(
            j, target, j["registry"].bind_chunk(target),
            hashlib.sha256(repl_bytes).hexdigest(), rendered_repl,
            direct_repl.count, BUDGET)]

        # The exact enriched and batch policies are bound into the
        # dependencies under the pinned distinct policy identity.
        admitted = space.admit(j["manifest"], j["root"], j["d"], j["t"],
                               j["inventory"])

        def strip(x):
            return x.removeprefix("sha256:")

        assert obj["dependencies"]["space_id"] == admitted.space_id
        assert obj["dependencies"]["inventory_id"] == j["inventory"]
        assert obj["dependencies"]["tokenizer_sha256"] == j["t"].sha256
        assert obj["dependencies"]["representation_policy_fingerprint"] == \
            strip(schema.fingerprint(dict(
                kind="embedding-enriched-representation-policy-v1",
                enriched_policy=asdict(BUDGET),
                batch_policy=asdict(rr.BatchPolicy()),
            )))

        # Deterministic repetition on the selected owner: the second
        # live planner reopen yields the byte-identical plan with no
        # new transport.
        again = ebp.build(
            *_plan_args(j, [target.chunk_id]),
            requests=(selected,), enriched_policy=BUDGET)
        assert again.plan_bytes == prepared.plan_bytes
        assert setup["srv"].count("/v1/responses") == srv_before

        # Durable byte checks: the original accepted artifact is
        # unchanged and the trusted root holds exactly the two jobs.
        after_orig_envelope, after_orig_output, after_orig_bytes = \
            _durable_evidence(
                setup["journal_root"], setup["plan1"].plan_bytes,
                setup["store_root"])
        assert ((after_orig_envelope, after_orig_output, after_orig_bytes)
                == (before_envelope, before_output, before_bytes))
        assert _journal_dirs(setup["journal_root"]) == sorted([
            jobs.make_spec(setup["plan1"].plan_bytes).job_id[7:],
            jobs.make_spec(plan2.plan_bytes).job_id[7:],
        ])

        # The bounded current-policy observation was fresh and matching
        # at the entry's dispatch epochs.
        assert observations and all(
            observed == v2.POLICY for observed in observations)
        v2._assert_raw_available(j["store"], j["rev_a"], j["blocks"])
    finally:
        req.store.close()


def test_handoff_ordinary_fit_returns_same_request(journey, tmp_path, server):
    """A count within the applicable budget returns that same request with
    its original owner, and the real planner consumes the retained
    original owner."""
    j = journey
    setup = _original_owned(
        j, tmp_path, server, "m_ho_ok", original_uses_short=True)
    target = setup["target"]
    try:
        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")
        rendered = _rendered(
            j["rev_a"].source.title, target.heading_path,
            setup["short_ctx"], target.text)
        direct = nt.count(definition, runtime, rendered)
        assert 0 < direct.count <= BUDGET.max_tokens

        req = _request(
            j, setup, builder=setup["builder"], plan=setup["plan1"],
            store_root=setup["store_root"])
        selected = _entry(setup, req, definition, runtime)

        # The ordinary fitted input returns that same request; no
        # replacement dispatch, no replacement journal, no new
        # transport.
        assert selected is req
        assert setup["srv"].count("/v1/responses") == 1
        assert _journal_dirs(setup["journal_root"]) == [
            jobs.make_spec(setup["plan1"].plan_bytes).job_id[7:]]

        before_envelope, before_output, before_bytes = _durable_evidence(
            setup["journal_root"], setup["plan1"].plan_bytes,
            setup["store_root"])
        srv_before = setup["srv"].count("/v1/responses")
        prepared = ebp.build(
            *_plan_args(j, [target.chunk_id]),
            requests=(selected,), enriched_policy=BUDGET)
        assert setup["srv"].count("/v1/responses") == srv_before
        obj = json.loads(prepared.plan_bytes)
        assert prepared.texts == (rendered,)
        assert obj["rows"] == [_expected_row(
            j, target, j["registry"].bind_chunk(target),
            hashlib.sha256(before_bytes).hexdigest(), rendered,
            direct.count, BUDGET)]

        # The retained original owner is an ordinary counted success,
        # not a typed overflow.
        value = _original_counted(setup, definition, runtime)
        assert value.count == direct
        v2._assert_raw_available(j["store"], j["rev_a"], j["blocks"])
    finally:
        req.store.close()


def test_handoff_refuses_unverified_or_unavailable_replacement(
        journey, tmp_path, server):
    """A terminal REJECTED, a retained in-flight RUNNING and the
    minimum-cap close cannot be selected: the recorded original typed
    refusal is retained, the replacement state stays unchanged and no
    redispatch occurs."""
    j = journey
    paths, runtime, make = make_native(tmp_path)
    definition = make(paths[0], "bge_representation")
    target = j["targets"][0]
    rendered_orig = _rendered(
        j["rev_a"].source.title, target.heading_path,
        v2._grounded_context(v2._widest_source_fragment(target)),
        target.text)
    direct_orig = nt.count(definition, runtime, rendered_orig)

    # (a) A terminal rejected replacement (a needs_review constrained
    #     generation) is unverified and cannot be selected; re-entering
    #     with the retained rejected job keeps the state unchanged.
    setup = _original_owned(
        j, tmp_path, server, "m_ho_rej", name="ho-rej",
        needs_review_caps={REPLACEMENT_CAP})
    try:
        _builder80, _built2, plan2 = _replacement_plans(setup)
        before_envelope, before_output, before_bytes = _durable_evidence(
            setup["journal_root"], setup["plan1"].plan_bytes,
            setup["store_root"])
        req = _request(
            j, setup, builder=setup["builder"], plan=setup["plan1"],
            store_root=setup["store_root"])
        try:
            with pytest.raises(rr._EnrichedTokenOverflowError,
                               match="^enriched representation refused$") \
                    as caught:
                _entry(setup, req, definition, runtime)
        finally:
            req.store.close()
        assert (caught.value.evidence.count, caught.value.evidence.limit) \
            == (direct_orig.count, BUDGET.max_tokens)
        assert caught.value.evidence.annotation_digest == \
            hashlib.sha256(before_bytes).hexdigest()
        envelope = _read_envelope(setup["journal_root"], plan2.plan_bytes)
        assert (envelope["events"][-1]["state"]["status"] == "REJECTED")
        assert envelope["outputs"] == []
        assert setup["srv"].count("/v1/responses") == 2
        req = _request(
            j, setup, builder=setup["builder"], plan=setup["plan1"],
            store_root=setup["store_root"])
        try:
            with pytest.raises(rr._EnrichedTokenOverflowError,
                               match="^enriched representation refused$"):
                _entry(setup, req, definition, runtime)
        finally:
            req.store.close()
        assert setup["srv"].count("/v1/responses") == 2
        assert _read_envelope(
            setup["journal_root"], plan2.plan_bytes) == envelope
        after_envelope, after_output, after_bytes = _durable_evidence(
            setup["journal_root"], setup["plan1"].plan_bytes,
            setup["store_root"])
        assert ((after_envelope, after_output, after_bytes)
                == (before_envelope, before_output, before_bytes))
    finally:
        setup["srv"].shutdown()

    # (b) An in-flight uncertain replacement (a retained RUNNING with no
    #     verified locator) is unavailable and cannot be selected.
    setup = _original_owned(
        j, tmp_path, server, "m_ho_unc", name="ho-unc")
    try:
        builder80, built2, plan2 = _replacement_plans(setup)
        before_envelope, before_output, before_bytes = _durable_evidence(
            setup["journal_root"], setup["plan1"].plan_bytes,
            setup["store_root"])
        interrupting = v2._InterruptingGenerator(built2.request.model)
        with pytest.raises(ConnectionError):
            with cw.owned_annotation_attempt(
                    setup["journal_root"], plan2.plan_bytes, builder80,
                    interrupting,
                    original=j["rev_a"], registry=j["registry"],
                    approved_blocks=j["blocks"],
                    target=setup["target"], grants=v2.GRANTS_OK,
                    restrictions=None, template_id=v2.TEMPLATE_ID,
                    policy=v2.POLICY, runtime=RUNTIME):
                pass
        assert interrupting.calls == 1
        assert setup["srv"].count("/v1/responses") == 1
        envelope = _read_envelope(setup["journal_root"], plan2.plan_bytes)
        assert [event["state"]["status"] for event in envelope["events"]] \
            == ["PENDING", "CLAIMED", "RUNNING"]
        assert envelope["outputs"] == []
        req = _request(
            j, setup, builder=setup["builder"], plan=setup["plan1"],
            store_root=setup["store_root"])
        try:
            with pytest.raises(rr._EnrichedTokenOverflowError,
                               match="^enriched representation refused$") \
                    as caught:
                _entry(setup, req, definition, runtime)
        finally:
            req.store.close()
        assert (caught.value.evidence.count, caught.value.evidence.limit) \
            == (direct_orig.count, BUDGET.max_tokens)
        assert caught.value.evidence.annotation_digest == \
            hashlib.sha256(before_bytes).hexdigest()
        assert setup["srv"].count("/v1/responses") == 1
        assert _read_envelope(
            setup["journal_root"], plan2.plan_bytes) == envelope
        after_envelope, after_output, after_bytes = _durable_evidence(
            setup["journal_root"], setup["plan1"].plan_bytes,
            setup["store_root"])
        assert ((after_envelope, after_output, after_bytes)
                == (before_envelope, before_output, before_bytes))
    finally:
        setup["srv"].shutdown()

    # (c) The fixed rule closes when no strictly smaller bounded cap
    #     exists: no rebuild, no probe, no dispatch.
    min_sampling = cg.Sampling(temperature=0.2, top_p=0.9,
                               max_output_tokens=1)
    setup = _original_owned(
        j, tmp_path, server, "m_ho_min", name="ho-min",
        sampling=min_sampling)
    try:
        assert direct_orig.count > BUDGET.max_tokens
        req = _request(
            j, setup, builder=setup["builder"], plan=setup["plan1"],
            store_root=setup["store_root"])
        try:
            with pytest.raises(rr._EnrichedTokenOverflowError,
                               match="^enriched representation refused$") \
                    as caught:
                _entry(setup, req, definition, runtime)
        finally:
            req.store.close()
        assert (caught.value.evidence.count, caught.value.evidence.limit) \
            == (direct_orig.count, BUDGET.max_tokens)
        assert setup["srv"].count("/v1/responses") == 1
        assert _journal_dirs(setup["journal_root"]) == [
            jobs.make_spec(setup["plan1"].plan_bytes).job_id[7:]]
    finally:
        setup["srv"].shutdown()
    v2._assert_raw_available(j["store"], j["rev_a"], j["blocks"])


def test_handoff_planner_route_keeps_policy_verification(
        journey, tmp_path, server, monkeypatch):
    """A stale current-policy observation on the planner's own
    current-owner route refuses before any tokenizer invocation or
    transport, leaving the durable accepted evidence unaltered."""
    j = journey
    setup = _original_owned(j, tmp_path, server, "m_ho_stale", name="ho-stale")
    target = setup["target"]
    try:
        _builder80, _built2, plan2 = _replacement_plans(setup)
        paths, runtime, make = make_native(tmp_path)
        definition = make(paths[0], "bge_representation")
        before_envelope, before_output, before_bytes = _durable_evidence(
            setup["journal_root"], setup["plan1"].plan_bytes,
            setup["store_root"])

        observed = []
        flips = {"stale": False}

        def observe():
            # The entry's live render and dispatch epochs see the
            # current policy; the current policy changes only after
            # the entry, so the planner's independent reopen observes
            # a stale one.
            value = v2.POLICY_OTHER if flips["stale"] else v2.POLICY
            observed.append(value)
            return value

        req = _request(
            j, setup, builder=setup["builder"], plan=setup["plan1"],
            store_root=setup["store_root"], observation=observe)
        try:
            selected = _entry(setup, req, definition, runtime)
            assert selected.plan_bytes == plan2.plan_bytes
            assert observed and all(
                value == v2.POLICY for value in observed)
            flips["stale"] = True

            # The planner's own current-owner route: the verified
            # COMPLETE replacement evidence with an observation that no
            # longer matches the bound plan refuses before any
            # tokenizer invocation, with no new transport.
            reached = _forbidden_session(monkeypatch)
            srv_before = setup["srv"].count("/v1/responses")
            with pytest.raises(ebp.PlanError):
                ebp.build(
                    *_plan_args(j, [target.chunk_id]),
                    requests=(selected,), enriched_policy=BUDGET)
            assert not reached
            assert setup["srv"].count("/v1/responses") == srv_before
            assert observed and observed[-1] == v2.POLICY_OTHER

            after_envelope, after_output, after_bytes = _durable_evidence(
                setup["journal_root"], setup["plan1"].plan_bytes,
                setup["store_root"])
            assert ((after_envelope, after_output, after_bytes)
                    == (before_envelope, before_output, before_bytes))
        finally:
            req.store.close()
    finally:
        setup["srv"].shutdown()
