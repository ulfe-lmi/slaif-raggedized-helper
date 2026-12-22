"""Source-owned rerank pair request bridge (PAR-012-SOURCE-OWNED-PAIR-REQUEST-A).

The private preparation
(``rerank_pair_request.build_source_owned_pair_request``) binds one retained
candidate projection from the fixed retained-query composition
(``raw_snapshot_query.search_retained_enriched_projection_data``) to one
trusted worker request: one deterministic unique opaque pair ID per bounded
fused-prefix member bound to its retained candidate and the request, the
original query, the exact rendered UTF-8 bytes, the ordered
correspondence, the exact admitted order counted through the existing
native pair entry, the strict wire request with its exact bytes, and the
immutable ordered source associations - each retaining the exact immutable
retained candidate with its original chunk, source and scope bytes - for
later ranking.

The supplied finite deadline is one local monotonic budget: the pairing
and the serialization are charged against it, the wire carries the actual
remaining time, and a late result is refused; a deterministic scripted
clock (the module's own clock seam) proves the delayed and the expired
outcome while the native witness stays real.

Fixture identity (independent pinned native fixture):
- tests/unit/test_native_tokenizers.py make_native artifact 'a' - WordLevel
  vocabulary [UNK]/[CLS]/[SEP]/hello/café/世界, pair template
  '[CLS] $A [SEP] $B:1 [SEP]:1', deterministic bytes SHA-256
  1432b17ab7e9e4214568327a62acb0004515b6d23d920c3c8ed1150041f2ee32
  (1827 bytes), model_revision 'synthetic-revision', preprocessing
  'identity', backend 0.21.4, role reranker_pair.
- Approved native test bindings from /dev/shm/oap-011-focus-runtime.sh,
  verified against the indexed exact fixture evidence (runtime fields of
  audit/contextualization-order-preparation/
  Root-012-prospective-exact-native-pair-reference.json):
  SLAIF_NATIVE_TEST_ROOT
  /home/janezp/.local/share/uv/python/cpython-3.12.15-linux-x86_64-gnu
  (bin/python3.12, CPython 3.12.15), SLAIF_NATIVE_TEST_PYTHON=python3.12,
  SLAIF_NATIVE_TEST_PACKAGES
  /home/janezp/.oap-dev/native-test-backend-20261111/packages
  (tokenizers 0.21.4, engine-only).
- Genuine retained two-candidate fixture: the controlled two-row tie of
  the existing accepted product over the actual staged retained enriched
  snapshot (question 'document', dense_k=1, lexical_k=1, both fused
  scores exactly 1/61, existing fused ranks and rank origin preserved);
  the actual observed pair count for both admitted pairs under the pinned
  artifact is exactly 476 with the pinned input digests.

The bounded native test observes the actual paired count and a typed
over-limit result (trusted limit 475 below the observed 476) with no wire
request made available on refusal; a positive repeat on the same retained
identity and request ID has the same ordered associations, and changing
the retained input (the pair cap) or the request changes the affected
identities. An empty projection - genuinely empty through the same fixed
retained-query composition with the current authorization restricting all
rows - is a distinct interaction without any pair count or wire exposure,
with the original query's empty result preserved, the native count seam
provably unreached, and the existing native declaration and limit
validation still applying. The request-definition linkage is validated
before any accepted wire result; unsupported input sizes are typed bounds
with a fixed content-safe reason vocabulary; the evidence accounting stays
local to the private composition.

All synthetic and offline: the owned loopback session over the controlled
synthetic worker and the cached synthetic CPU fixture are the only
execution; the resident session loads no model package or weights, and no
representative measurement, deployed service, GPU, precision or
installed-service qualification is established.  Bounded pytest in owned
scratch: wall 120s, CPU 60s, address space 1 GiB, one thread.
RERANK-01 NOT_RUN. DHA NONE.
"""
import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_owned_enriched_dual_partition_composition import dual  # noqa: F401, E402
from test_native_tokenizers import make_native  # noqa: E402
import test_rerank_candidate_projection as projection_test  # noqa: E402

from slaif_raggedized_helper import (  # noqa: E402
    native_tokenizers as native,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_query as q,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_candidate_projection as projection,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_pair_admission as rpa,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_pair_request as rpr,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_wire as rw,
)

DOC = "document"
REQUEST_ID = "rpr-012-source-owned-a"
ARTIFACT_SHA = "1432b17ab7e9e4214568327a62acb0004515b6d23d920c3c8ed1150041f2ee32"
SERIALIZATION = "utf8-json-v1;no-truncation;no-padding;special-tokens"
# Pinned fixture observations (query 'document' over the exact rendered
# passage of each held bound row under the pinned artifact).
EXPECTED_COUNT = 476
DIGEST_0 = "7b8ec98b36ea15dc959bf406353b9bff77cdd447534e4b71f957f07278e7f65e"
DIGEST_1 = "19d34d13a2c4ee8cb8529050cda68160ac27b7547a00e8d98e9510824b8e0680"
DIGESTS = (DIGEST_0, DIGEST_1)
MODEL_BODY = {"version": 1, "kind": "source-owned-expected-model-identity",
              "model": "controlled fixture", "checkpoint": "synthetic",
              "tokenizer": "fixture"}
MODEL_FP = "sha256:" + hashlib.sha256(json.dumps(
    MODEL_BODY, ensure_ascii=True, sort_keys=True,
    separators=(",", ":")).encode("utf-8")).hexdigest()
FIXED_REASONS = {
    "projection identity refused",
    "model definition refused",
    "request identity refused",
    "deadline budget refused",
    "deadline budget exceeded",
    "pair text refused",
    "pair count refused",
    "wire envelope refused",
    "wire byte mismatch",
}
ADMISSION_REASONS = {
    "reranker pair validation refused",
    "reranker pair budget exceeded",
}


class scripted_clock:
    """Deterministic clock control over the module's own clock seam."""

    def __init__(self, values):
        self.values = list(values)
        self.calls = 0

    def __call__(self):
        self.calls += 1
        return self.values[min(self.calls - 1, len(self.values) - 1)]


def input_digest(query, passage):
    return hashlib.sha256(json.dumps([query, passage], ensure_ascii=True,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()


def expected_fingerprint(definition):
    # Independent recomputation of the version-1 definition identity.
    body = {"version": 1, "artifact_sha256": definition.sha256,
            "backend_version": "0.21.4", "role": "reranker_pair",
            "model_revision": "synthetic-revision", "preprocessing": "identity",
            "mode": "pair", "serialization": SERIALIZATION}
    return hashlib.sha256(json.dumps(body, ensure_ascii=True, sort_keys=True,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()


def expected_pair_id(request_id, proj, candidate):
    # Independent recomputation of the deterministic opaque pair ID.
    body = json.dumps({
        "kind": "source-owned-rerank-pair-id-v1",
        "request_id": request_id,
        "projection_id": proj.projection_id,
        "ordinal": candidate.ordinal,
        "partition_id": candidate.partition_id,
        "chunk_id": candidate.chunk_id,
        "revision_id": candidate.revision_id,
        "representation_id": candidate.representation_id,
        "rendered_sha256": hashlib.sha256(candidate.rendered_bytes).hexdigest(),
    }, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "rpr1-" + hashlib.sha256(body).hexdigest()[:48]


def native_fixture(tmp_path):
    paths, runtime, make = make_native(tmp_path)
    definition = make(paths[0], role="reranker_pair")
    assert definition.sha256 == ARTIFACT_SHA
    return runtime, definition


def _projection_fixture(dual, tmp_path, monkeypatch, **kwargs):  # noqa: F811
    (d, root, encoder, identity, final1, first, owner, held, reached) = \
        projection_test._setup(dual, tmp_path, monkeypatch)
    provider = projection_test._provider([projection_test._authority()])
    outcome = q.search_retained_enriched_projection_data(
        d["store"], d["derived"], str(root), owner, encoder, DOC, provider,
        dense_k=1, lexical_k=1, **kwargs)
    return (d, root, owner, encoder, held, reached, outcome)


def test_two_candidate_tie_builds_the_source_owned_request(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _projection_fixture(
        dual, tmp_path, monkeypatch)
    try:
        proj = outcome.projection
        assert len(proj.candidates) == 2
        # The controlled two-row tie: distinct modalities at the same
        # stage rank, equal finite fused scores, existing fused ranks.
        assert [(c.ordinal, c.dense_rank, c.lexical_rank, c.fused_rank, c.fused_score)
                for c in proj.candidates] == [
            (0, 1, None, 1, 1.0 / 61), (1, None, 1, 2, 1.0 / 61),
        ]
        runtime, definition = native_fixture(tmp_path)
        # Deterministic clock control: the pairing and the serialization
        # are charged 0.25s of the 1.0s budget; the native witness stays
        # real.
        with monkeypatch.context() as ctx:
            ctx.setattr(rpr, "_monotonic", scripted_clock([0.0, 0.0, 0.25, 0.25]))
            result = rpr.build_source_owned_pair_request(
                proj, definition, runtime, 500, REQUEST_ID, MODEL_FP, 1.0)
        assert type(result) is rpr.SourceOwnedPairRequest
        # The protected expected model and the observed definition
        # identity are carried by the strict wire request and its bytes;
        # the wire carries the actual remaining time.
        assert result.request.request_id == REQUEST_ID
        assert result.request.model_fingerprint == MODEL_FP
        assert result.request.tokenizer_fingerprint == \
            "sha256:" + expected_fingerprint(definition)
        assert result.request.deadline_seconds == 0.75
        assert result.definition_fingerprint == expected_fingerprint(definition)
        assert result.limit == 500
        assert result.projection_id == proj.projection_id
        assert (result.question, result.question_sha256) == (
            DOC, hashlib.sha256(DOC.encode("utf-8")).hexdigest())
        assert result.request_bytes_sha256 == \
            hashlib.sha256(result.request_bytes).hexdigest()
        # The qualified wire parser round-trips the exact admitted bytes.
        assert rw.decode_request(result.request_bytes) == result.request
        rw.check_envelope(result.request_bytes)
        result.request_bytes.decode("ascii")
        # The original query and the exact rendered source-backed values
        # are preserved with the ordered correspondence.
        assert [pair.query for pair in result.request.pairs] == [DOC] * 2
        for pair, candidate in zip(result.request.pairs, proj.candidates):
            assert pair.passage.encode("utf-8") == candidate.rendered_bytes
        # Ordered immutable source associations in the existing fused
        # order, each retaining the exact immutable retained candidate.
        associations = result.associations
        assert len(associations) == 2
        assert [a.pair_id for a in associations] == \
            [pair.pair_id for pair in result.request.pairs]
        assert [a.pair_id for a in associations] == [
            expected_pair_id(REQUEST_ID, proj, c) for c in proj.candidates]
        assert len({a.pair_id for a in associations}) == 2
        assert all(a.pair_id.startswith("rpr1-") and len(a.pair_id) == 53
                   for a in associations)
        held_by_ordinal = projection_test._held_by_ordinal(held)
        assert [(a.candidate.ordinal, a.candidate.fused_rank)
                for a in associations] == [(0, 1), (1, 2)]
        for a, c in zip(associations, proj.candidates):
            assert a.candidate is c
            bound = held_by_ordinal[c.ordinal]
            # The original chunk, source and scope bytes are compared to
            # the independently accessed held rows as well as the rendered
            # scorer input.
            assert (a.candidate.partition_id, a.candidate.chunk_id,
                    a.candidate.revision_id, a.candidate.representation_id) == (
                c.partition_id, c.chunk_id, c.revision_id, c.representation_id)
            assert (a.candidate.chunk_bytes, a.candidate.source_bytes,
                    a.candidate.scope_bytes) == (
                bound.chunk_bytes, bound.source_bytes, bound.scope_bytes)
            assert a.candidate.rendered_bytes == bound.rendered_text.encode("utf-8")
            assert a.candidate.fused_score == c.fused_score == 1.0 / 61
            assert a.query_sha256 == hashlib.sha256(DOC.encode("utf-8")).hexdigest()
            assert a.passage_sha256 == hashlib.sha256(c.rendered_bytes).hexdigest()
        # The actual observed counts bind the expected artifact and full
        # definition identity, the corresponding values and the limit.
        assert [a.count.count for a in associations] == [EXPECTED_COUNT] * 2
        for a, digest in zip(associations, DIGESTS):
            count = a.count
            assert type(count) is native.Count
            assert (count.artifact_sha256, count.backend_version, count.role,
                    count.model_revision, count.preprocessing) == (
                ARTIFACT_SHA, "0.21.4", "reranker_pair",
                "synthetic-revision", "identity")
            assert (count.mode, count.serialization) == ("pair", SERIALIZATION)
            assert count.input_sha256 == a.input_sha256 == digest
        # Independent recomputation of the pinned fixture observations.
        passages = [c.rendered_bytes.decode("utf-8") for c in proj.candidates]
        for passage, digest in zip(passages, DIGESTS):
            observed = native.count(definition, runtime, DOC, passage)
            assert (observed.count, observed.input_sha256) == (EXPECTED_COUNT, digest)
        assert [input_digest(DOC, passage) for passage in passages] == list(DIGESTS)
        # The existing ID-only view keeps the exact value-digest binding.
        id_only = result.request.id_only()
        assert [(pair.pair_id, pair.query_id, pair.passage_id)
                for pair in id_only.pairs] == [
            (a.pair_id, a.query_sha256, a.passage_sha256) for a in associations]
        assert id_only.deadline_seconds == 0.75
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_positive_repeat_and_changed_retained_input(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _projection_fixture(
        dual, tmp_path, monkeypatch)
    try:
        proj = outcome.projection
        provider = projection_test._provider([projection_test._authority()])
        again = q.search_retained_enriched_projection_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC, provider,
            dense_k=1, lexical_k=1)
        assert again.projection.projection_id == proj.projection_id
        runtime, definition = native_fixture(tmp_path)

        def build(value, rid):
            with monkeypatch.context() as ctx:
                ctx.setattr(rpr, "_monotonic", scripted_clock([0.0, 0.0, 0.25, 0.25]))
                return rpr.build_source_owned_pair_request(
                    value, definition, runtime, 500, rid, MODEL_FP, 1.0)

        first = build(proj, REQUEST_ID)
        second = build(again.projection, REQUEST_ID)
        # The positive repeat on the same retained identity and request ID
        # has the same ordered associations and the same exact bytes.
        assert first.associations == second.associations
        assert first.request_bytes == second.request_bytes
        assert first.request.deadline_seconds == 0.75
        # The same retained input under another request identity changes
        # the affected pair identities, not the source identity.
        other = build(again.projection, REQUEST_ID + "-2")
        assert [a.pair_id for a in other.associations] != \
            [a.pair_id for a in first.associations]
        assert [(a.candidate.ordinal, a.candidate.chunk_id)
                for a in other.associations] == \
            [(a.candidate.ordinal, a.candidate.chunk_id)
             for a in first.associations]
        # Changing the retained input under the controlled fixture: the
        # pair cap bounds the projection, and the affected identities
        # change with the projection while the source identity is kept.
        capped = q.search_retained_enriched_projection_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC,
            projection_test._provider([projection_test._authority()]),
            dense_k=1, lexical_k=1, pair_cap=1)
        assert capped.projection.projection_id != proj.projection_id
        assert len(capped.projection.candidates) == 1
        capped_result = build(capped.projection, REQUEST_ID)
        assert len(capped_result.associations) == 1
        survivor, original = capped_result.associations[0], first.associations[0]
        assert survivor.candidate == original.candidate
        assert (survivor.candidate.ordinal, survivor.candidate.chunk_id,
                survivor.candidate.revision_id,
                survivor.candidate.representation_id,
                survivor.candidate.fused_rank, survivor.candidate.fused_score) == (
            original.candidate.ordinal, original.candidate.chunk_id,
            original.candidate.revision_id, original.candidate.representation_id,
            original.candidate.fused_rank, original.candidate.fused_score)
        assert survivor.pair_id != original.pair_id
        assert survivor.pair_id == expected_pair_id(
            REQUEST_ID, capped.projection, capped.projection.candidates[0])
        assert survivor.count == original.count
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_over_limit_and_late_result_refuse_before_any_wire_result(
        dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, owner, encoder, held, reached, outcome) = _projection_fixture(
        dual, tmp_path, monkeypatch)
    try:
        proj = outcome.projection
        runtime, definition = native_fixture(tmp_path)
        # The bounded native test observes the actual paired count at the
        # real native entry for both admitted pairs.
        passages = [c.rendered_bytes.decode("utf-8") for c in proj.candidates]
        for passage, digest in zip(passages, DIGESTS):
            observed = native.count(definition, runtime, DOC, passage)
            assert (observed.count, observed.input_sha256) == (EXPECTED_COUNT, digest)
        # The trusted limit just below the actual observed count yields
        # the typed over-limit before any wire result is made available.
        with pytest.raises(rpa.PairBudgetExceeded) as error:
            rpr.build_source_owned_pair_request(
                proj, definition, runtime, EXPECTED_COUNT - 1, REQUEST_ID,
                MODEL_FP, 1.0)
        assert error.value.observed == EXPECTED_COUNT
        assert error.value.limit == EXPECTED_COUNT - 1
        assert error.value.pair_id == expected_pair_id(
            REQUEST_ID, proj, proj.candidates[0])
        assert error.value.input_sha256 == DIGEST_0
        assert not hasattr(error.value, "request")
        # The absolute end is verified before the native pair admission
        # starts: the scripted expiry refuses before any wire result.
        with monkeypatch.context() as ctx:
            ctx.setattr(rpr, "_monotonic", scripted_clock([0.0, 1.5]))
            with pytest.raises(rpr.PairRequestError) as error:
                rpr.build_source_owned_pair_request(
                    proj, definition, runtime, 500, REQUEST_ID, MODEL_FP, 1.0)
        assert str(error.value) == "deadline budget exceeded"
        # The end advances during the final encode/verify effect: the
        # real native witness still runs, but the actual final release
        # observes no wire result and no association.
        with monkeypatch.context() as ctx:
            ctx.setattr(rpr, "_monotonic", scripted_clock([0.0, 0.0, 0.1, 1.5]))
            with pytest.raises(rpr.PairRequestError) as error:
                rpr.build_source_owned_pair_request(
                    proj, definition, runtime, 500, REQUEST_ID, MODEL_FP, 1.0)
        assert str(error.value) == "deadline budget exceeded"
        # No truncation, selective dropping or fallback: the same retained
        # identity is still served in full through the admitted order.
        with monkeypatch.context() as ctx:
            ctx.setattr(rpr, "_monotonic", scripted_clock([0.0, 0.0, 0.25, 0.25]))
            result = rpr.build_source_owned_pair_request(
                proj, definition, runtime, 500, REQUEST_ID, MODEL_FP, 1.0)
        assert result.request.deadline_seconds == 0.75
        assert [a.pair_id for a in result.associations] == [
            expected_pair_id(REQUEST_ID, proj, c) for c in proj.candidates]
        assert [a.count.count for a in result.associations] == [EXPECTED_COUNT] * 2
        assert rw.decode_request(result.request_bytes) == result.request
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_empty_projection_is_a_distinct_interaction(dual, tmp_path, monkeypatch):  # noqa: F811
    (d, root, encoder, identity, final1, first, owner, held, reached) = \
        projection_test._setup(dual, tmp_path, monkeypatch)
    try:
        # The genuinely empty retained result: the current authorization
        # restricts every row of the held snapshot, so the fixed retained-
        # query composition returns the original query's empty result.
        restrictions = p.Restrictions(schema_version=1, corpora=(), versions=())
        provider = projection_test._provider(
            [projection_test._authority(restrictions=restrictions)])
        outcome = q.search_retained_enriched_projection_data(
            d["store"], d["derived"], str(root), owner, encoder, DOC, provider,
            dense_k=1, lexical_k=1)
        assert len(outcome.query.hybrid.fusion.hits) == 0
        assert len(outcome.projection.candidates) == 0
        assert outcome.query.question_sha256 == \
            hashlib.sha256(DOC.encode("utf-8")).hexdigest()
        proj = outcome.projection
        runtime, definition = native_fixture(tmp_path)
        # The native count seam must stay unreached on this interaction;
        # the scoped monkeypatch context keeps the shared fixture active
        # through cleanup.
        calls = []

        def refusing_session(definitions, runtime_value):
            calls.append(1)
            raise AssertionError("native count reached on empty interaction")

        with monkeypatch.context() as ctx:
            ctx.setattr(rpa, "Session", refusing_session)
            result = rpr.build_source_owned_pair_request(
                proj, definition, runtime, 500, REQUEST_ID, MODEL_FP, 1.0)
        assert calls == []
        assert type(result) is rpr.EmptySourceOwnedPairRequest
        # No pair count and no wire exposure: the distinct interaction
        # carries only the request-definition linkage and the preserved
        # original query, with the actual remaining time of the budget.
        for name in ("request", "request_bytes", "request_bytes_sha256",
                     "associations", "count"):
            assert not hasattr(result, name)
        assert result.projection_id == proj.projection_id
        assert (result.question, result.question_sha256) == (
            DOC, hashlib.sha256(DOC.encode("utf-8")).hexdigest())
        assert result.definition_fingerprint == expected_fingerprint(definition)
        assert (result.model_fingerprint, result.request_id, result.limit) == \
            (MODEL_FP, REQUEST_ID, 500)
        assert 0 < result.deadline_seconds <= 1.0
        # The existing native declaration and limit validation still
        # applies on the empty path, without entering the native count.
        bad_empty = (
            ("limit=200001", dict(limit=200001)),
            ("limit=0", dict(limit=0)),
            ("bad sha", dict(definition=native.Definition(
                definition.artifact, "z" * 64, "0.21.4", "reranker_pair",
                "synthetic-revision", "identity"))),
        )
        for _label, override in bad_empty:
            with monkeypatch.context() as ctx:
                ctx.setattr(rpa, "Session", refusing_session)
                with pytest.raises(rpa.PairValidationError) as error:
                    rpr.build_source_owned_pair_request(
                        proj, override["definition"] if "definition" in override
                        else definition, runtime,
                        override.get("limit", 500), REQUEST_ID, MODEL_FP, 1.0)
            assert str(error.value) in ADMISSION_REASONS
            assert calls == []
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def _synthetic_projection(candidates, question=DOC):
    question_sha = hashlib.sha256(question.encode("utf-8")).hexdigest()
    return projection.assemble(
        question, question_sha, "sha256:" + "a" * 64, 1, "sha256:" + "b" * 64,
        "c" * 64, "1" * 64, "2" * 64, tuple(candidates), 40)


def _synthetic_candidate(rendered=b"hello world", ordinal=0):
    return projection.RerankCandidate(
        ordinal, "sha256:" + "a" * 64, "sha256:" + "b" * 64,
        "sha256:" + "c" * 64, "d" * 64, 1, None, ordinal + 1, 0.5,
        rendered, b"chunk-bytes", b"source-bytes", b"scope-bytes")


def test_request_and_definition_linkage_refusals_are_typed_and_content_free(
        tmp_path, monkeypatch):
    runtime, definition = native_fixture(tmp_path)
    empty = _synthetic_projection(())
    nonempty = _synthetic_projection((_synthetic_candidate(),))
    # A sentinel native session: any count attempt on a refused path fails
    # loudly, proving the refusals are typed and content-free without
    # entering the native count; the scoped monkeypatch contexts keep the
    # shared fixture active through cleanup.
    calls = []

    def refusing_session(definitions, runtime_value):
        calls.append(1)
        raise AssertionError("native count reached on refused input")

    with monkeypatch.context() as ctx:
        ctx.setattr(rpa, "Session", refusing_session)
        base = dict(projection_value=empty, definition=definition,
                    runtime=runtime, limit=500, request_id=REQUEST_ID,
                    model_fingerprint=MODEL_FP, deadline_seconds=1.0)
        typed_bad = (
            dict(projection_value="not a projection"),
            dict(runtime="not a runtime"),
            dict(request_id=""),
            dict(request_id="x" * 129),
            dict(request_id=123),
            dict(model_fingerprint="sha256:" + "z" * 64),
            dict(model_fingerprint="sha256:" + "0" * 63),
            dict(model_fingerprint="abc"),
            dict(deadline_seconds=0),
            dict(deadline_seconds=-1.0),
            dict(deadline_seconds=float("inf")),
            dict(deadline_seconds=3601.0),
            dict(deadline_seconds=True),
            dict(deadline_seconds="1.0"),
            dict(deadline_seconds=10 ** 400),
        )
        for override in typed_bad:
            kwargs = dict(base)
            kwargs.update(override)
            with pytest.raises(rpr.PairRequestError) as error:
                rpr.build_source_owned_pair_request(**kwargs)
            message = str(error.value)
            assert message in FIXED_REASONS
            assert "document" not in message and "hello" not in message
        # The existing native declaration and limit validation applies on
        # the empty path as well: typed content-free refusal, no count.
        admission_bad = (
            dict(definition="not a definition"),
            dict(definition=native.Definition(
                definition.artifact, "z" * 64, "0.21.4", "reranker_pair",
                "synthetic-revision", "identity")),
            dict(definition=native.Definition(
                definition.artifact, definition.sha256, "0.21.4", "bge_body",
                "synthetic-revision", "identity")),
            dict(definition=native.Definition(
                definition.artifact, definition.sha256, "0.21.4", "reranker_pair",
                "", "identity")),
            dict(limit=0),
            dict(limit="200"),
            dict(limit=200001),
        )
        for override in admission_bad:
            kwargs = dict(base)
            kwargs.update(override)
            with pytest.raises(rpa.PairValidationError) as error:
                rpr.build_source_owned_pair_request(**kwargs)
            assert str(error.value) in ADMISSION_REASONS
            assert "document" not in str(error.value)
        # Unsupported input sizes are typed bounds before the native
        # count: the wire text ceiling on the original query and on the
        # rendered passage, and a rendered value that is not exact UTF-8.
        long_question = _synthetic_projection(
            (_synthetic_candidate(),), question="x" * 4097)
        with pytest.raises(rpr.PairRequestError) as error:
            rpr.build_source_owned_pair_request(
                long_question, definition, runtime, 500, REQUEST_ID, MODEL_FP, 1.0)
        assert str(error.value) == "pair text refused"
        overlong = _synthetic_projection(
            (_synthetic_candidate(rendered=b"a" * 4097),))
        with pytest.raises(rpr.PairRequestError) as error:
            rpr.build_source_owned_pair_request(
                overlong, definition, runtime, 500, REQUEST_ID, MODEL_FP, 1.0)
        assert str(error.value) == "pair text refused"
        invalid_utf8 = _synthetic_projection(
            (_synthetic_candidate(rendered=b"\xff\xfe"),))
        with pytest.raises(rpr.PairRequestError) as error:
            rpr.build_source_owned_pair_request(
                invalid_utf8, definition, runtime, 500, REQUEST_ID, MODEL_FP, 1.0)
        assert str(error.value) == "pair text refused"
        assert calls == []
        # The request-definition linkage holds for the valid empty path,
        # under the deterministic clock with the actual remaining time.
        with monkeypatch.context() as clock_ctx:
            clock_ctx.setattr(rpr, "_monotonic", scripted_clock([0.0, 0.1]))
            result = rpr.build_source_owned_pair_request(**base)
        assert type(result) is rpr.EmptySourceOwnedPairRequest
        assert result.deadline_seconds == 0.9
        assert calls == []
        # A wrong runtime type refuses content-free before any count.
        with pytest.raises(rpr.PairRequestError) as error:
            rpr.build_source_owned_pair_request(
                nonempty, definition, "not a runtime", 500, REQUEST_ID,
                MODEL_FP, 1.0)
        assert str(error.value) == "model definition refused"
        assert calls == []
