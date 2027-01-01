"""Bounded trusted search request route from the existing typed
body/operation admission and the normal owned search (objective 014,
PAR-014-SEARCH-ROUTE-RESULT-OWNER-A).

One private bounded composition
(``private_online_search_route.
_execute_admitted_online_search_route``) of the existing typed
body/operation admission
(``private_online_route_admission.
_admit_online_route_request_fixed_end``) and the normal owned search
(``private_online_search_owner.
_execute_admitted_online_search_owner``): the trusted server
supplies the bounded request ID, the exact original absolute end,
the allowed body and result limits, the existing ready serving
resources and the trusted response byte ceiling, and the route
stages the complete projected response through the existing strict
search wire (``private_online_search_wire.
stage_search_response_wire``), observes the same current admitted
authority and original end immediately before the usable return -
the exact original admission providing the one final genuine
recheck bound to the exact original deadline before and after it -
and releases one transport-neutral private route result with the
correct server request identity, the fixed safe status and the
complete staged bytes, or projects the attributable refusal
through the already established shared refusal mapper
(``private_online_refusal_wire.project_route_refusal``): the
existing attributable route refusals keep their exact causes and
fixed wire rows, the definite observed expiry uses the existing
504, and an ambiguous policy, owner or staging refusal uses the
existing safe generic route failure without inferring an
authentication, scope or backend cause.  The focused witnesses
reuse the reviewed retained source test setup and the genuine
synthetic selected enriched publications of the locked dual
pipeline with the exact current search plus sources:read policy
admission over the same selected publication: the complete staged
bytes proven byte-identical against the independent re-derivation
through the reviewed owner and wire, with the authorized hit order,
the exact millisecond worker values and the independent
literal-byte excerpt oracle over the retained original provenance,
one genuine live policy cycle including the route's own terminal
recheck, the empty and the authorized RRF-only degraded staged
semantics, the bounded admission errors projecting their exact
wire values (413, 400, 422 with the exact allowlisted field, 403,
504 and the bounded 500 rows, the bound request identity failing
admission releasing the one fixed refusal to project) with zero
downstream work, the definite observed expiry at the terminal
observation refusing with the existing 504 and zero usable success
while the genuine exchange stays retained on the private socket and
the route's terminal recheck never runs, the genuine observed
withdrawal published between the owner's terminal release and the
route's terminal recheck refusing with the safe generic route
failure with the record latched invalid permanently and zero
usable success, the ambiguous staging refusal at the trusted byte
ceiling refusing with the safe generic route failure before any
terminal recheck, and a non-Exception BaseException propagating by
identity with the route owner frame's own cleanup, the owned pin
closed exactly once on every pin exit and the genuine synthetic
publications staying intact; the already admitted factory
envelope variant verifies the matching trusted request identity
and the exact original end before any expensive work over the
same retained world: the actual factory-produced search admission
feeds the already admitted call, which witnesses zero raw
admission inside the call and no additional policy capture after
the accepted handoff, the exact staged output byte-identical
against the independent re-derivation through the reviewed owner
and wire with the authorized hit order, the exact millisecond
worker values and the independent literal-byte excerpt oracle,
one bounded terminal current-policy observation after the staged
bytes are complete, and the wrong or incomplete nominal bindings
(the answer route, the mismatched request identity or original
end and the missing nominal request or operation) plus the
definite observed expiry and the malformed end each keeping the
existing safe fixed refusal, the existing 504 or the established
generic 500 row without model work.  All synthetic and offline:
the owned loopback session over the controlled synthetic worker
and the cached synthetic CPU fixture are the only execution; the
resident session loads no model package or weights.  Bounded
pytest in owned scratch: wall 120 s, CPU 60 s, address space 1
GiB, one thread.  Baseline NOT_RUN.  DHA NONE.
"""
import dataclasses
import errno
import json
import os
import socket
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_private_citation_source import (  # noqa: E402
    SUPPLIED,
    VERIFIER,
    _publish_selection,
    encode_policy,
)
from test_private_online_search_owner import (  # noqa: E402
    BOUNDARIES,
    EMPTY_BOUNDARIES,
    LANGUAGES,
    MAX_RESULT_COUNT,
    MODES,
    QUESTION,
    SEARCH_OPERATIONS,
    SEARCH_PRINCIPAL,
    _assert_public_oracle,
    _counted_close,
    _counted_encode,
    _counted_expose,
    _counting_full_loads,
    _policy_documents,
    _policy_world,
    _recorded_dispatch,
    _route_admission,
    _search_doc,
    _source_key,
    _tracking_evidence,
    _tracking_prepare,
    search_owner_world,  # noqa: F401
    short_titled_product,  # noqa: F401
)
from test_private_online_search_result import _stage_clock  # noqa: E402
from test_rerank_normal_composition import (  # noqa: E402
    OWNER,
    REQUEST_ID,
    _transport_setup,
)
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_enriched_verified_partition_composition import (  # noqa: E402
    _owners,
)
from test_rerank_pair_request import (  # noqa: E402
    native_fixture,
)
from test_contextualization_owned_reuse import (  # noqa: E402
    POLICY,
)
from test_online_hybrid_product_narrowing import (  # noqa: E402
    _product_ordinal,
    _scorer_spies,
)

from slaif_raggedized_helper import (  # noqa: E402
    config,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_refusal_wire as prw,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_request_body as rob,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_route_admission as pra,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_search_owner as poso,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_search_result as sor,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_search_route as psrt,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_search_wire as psw,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_request as ppr,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_local_transport as rlt,
)

# The trusted response byte ceiling for the ordinary staged runs: a
# finite positive int far above the complete two-hit document.
BYTE_CEILING = 1_000_000

# The denied operation binding for the bounded 403 witness: the
# same trusted verifier without the search operation.
DENIED_PRINCIPAL = ("so-denied", VERIFIER, ("sources:read",),
                    ("ctx",), ("1",), ("internal",))

# The exact finite outward field sets in their fixed wire order.
TOP_KEYS = ("request_id", "snapshot_id", "status", "retrieval_mode",
            "degraded", "degradation_reason", "timings_ms", "hits")
HIT_KEYS = ("chunk_id", "document_id", "document_revision", "title",
            "excerpt", "source_spans", "dense_score", "lexical_score",
            "fused_score", "rerank_score")


# The measured genuine recheck counts over the same selected
# publication, asserted by phase: the complete owned work of the
# normal run - the one guarded pin start (three genuine
# reobservations of the exact legacy record), one pre-write recheck
# each for the admitted tokenizer and CPU forward, the six kernel
# boundaries (two genuine rereads each) and the released
# two-source evidence sequence (two genuine rereads per provider
# call) plus the owner's one terminal release recheck - and the
# route's one final recheck after the staged bytes are complete.
RECHECKS_OWNER_FULL = 3 + 1 + 1 + 12 + 2 * 34 + 1
RECHECKS_ROUTE_FULL = RECHECKS_OWNER_FULL + 1


def _hit_spans(source, doc_key):
    # The admitted retained row's exact native source fragment
    # count, from the independent retained original provenance.
    product = {"a": "alpha", "c": "beta"}[doc_key]
    row = source.rows[_product_ordinal(source, product)]
    chunk = p.admit_record("Chunk", row.chunk_bytes)
    return [f for f in chunk.fragments
            if type(f) is p.SourceFragment]


def _route(fx, doc, reader, end, composition, *, request_id=REQUEST_ID,
           route=rob.OnlineRoute.SEARCH, raw=None,
           body_ceiling_bytes=None, max_result_count=MAX_RESULT_COUNT,
           supported_retrieval_modes=MODES,
           supported_response_languages=LANGUAGES,
           default_result_count=4, byte_ceiling=BYTE_CEILING):
    # One trusted search request route over the fixture serving
    # world; the fixture values supply the stores, root, encoder
    # and pointer identity, and the trusted supplied_bytes the
    # admission's exact admitted reader expects.
    d = fx["d"]
    if raw is None:
        raw = json.dumps(doc).encode("utf-8")
    if body_ceiling_bytes is None:
        body_ceiling_bytes = len(raw)
    return psrt._execute_admitted_online_search_route(
        raw, request_id, route=route, end=end, reader=reader,
        supplied_bytes=SUPPLIED,
        body_ceiling_bytes=body_ceiling_bytes,
        max_result_count=max_result_count,
        supported_retrieval_modes=supported_retrieval_modes,
        supported_response_languages=supported_response_languages,
        originals=d["store"],
        derived=d["derived"],
        store_root=str(fx["root"]),
        encoder=fx["encoder"],
        composition=composition,
        expected_snapshot_id=fx["final1"],
        expected_generation=1,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=POLICY,
        policy_observation=lambda: POLICY,
        default_result_count=default_result_count,
        byte_ceiling=byte_ceiling,
    )


def _route_admitted(fx, route_admission, end, composition, *,
                    request_id=REQUEST_ID,
                    max_result_count=MAX_RESULT_COUNT,
                    default_result_count=4, byte_ceiling=BYTE_CEILING):
    # One trusted search request route over the fixture serving
    # world on the already admitted factory envelope; the fixture
    # values supply the stores, root, encoder and pointer
    # identity.
    d = fx["d"]
    return psrt._execute_admitted_online_search_route_admitted(
        route_admission, request_id, end=end,
        max_result_count=max_result_count,
        originals=d["store"],
        derived=d["derived"],
        store_root=str(fx["root"]),
        encoder=fx["encoder"],
        composition=composition,
        expected_snapshot_id=fx["final1"],
        expected_generation=1,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=POLICY,
        policy_observation=lambda: POLICY,
        default_result_count=default_result_count,
        byte_ceiling=byte_ceiling,
    )


def _hit_from_json(hit):
    # The public hit reconstructed from the staged JSON for the
    # independent literal-byte, offset, identity and fragment-order
    # excerpt oracle.
    return sor.SearchHit(
        chunk_id=hit["chunk_id"],
        document_id=hit["document_id"],
        document_revision=hit["document_revision"],
        title=hit["title"],
        excerpt=hit["excerpt"].encode("utf-8"),
        source_spans=tuple(
            sor.SearchSourceSpan(
                block_id=span["block_id"], start=span["start"],
                end=span["end"], anchor=span["anchor"])
            for span in hit["source_spans"]
        ),
        dense_score=hit["dense_score"],
        lexical_score=hit["lexical_score"],
        fused_score=hit["fused_score"],
        rerank_score=hit["rerank_score"],
    )


def test_route_releases_the_complete_bytes_and_authorized_order(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The trusted route releases one private route result with the
    correct server request identity, the fixed safe status and the
    complete staged bytes: the exact authorized hit order with the
    literal original excerpts proven by the independent oracle, the
    preserved measured worker values as the exact millisecond
    products, one genuine live policy cycle including the route's
    own terminal recheck, and the staged bytes byte-identical
    against the independent re-derivation through the reviewed
    owner and wire."""
    fx = search_owner_world
    samples = (10_000_000, 17_999_999, 22_999_998) * 2
    stage_samples = _stage_clock(monkeypatch, samples)
    d, root, encoder = fx["d"], fx["root"], fx["encoder"]
    source = fx["source"]
    ordinal_a = _product_ordinal(source, "alpha")
    ordinal_c = _product_ordinal(source, "beta")
    assert sorted((ordinal_a, ordinal_c)) == [0, 1]
    documents = _policy_documents(fx["membership_entries"])
    # The envelope world proves the exact factory-produced bounded
    # envelope the route composes: the trusted server request
    # identity, the search route, the admitted immutable fields, the
    # exact bounded policy operation admission and the original end.
    env_root, env_payload, env_reader, env_counts = _policy_world(
        tmp_path, monkeypatch, "policy-route-env", SEARCH_PRINCIPAL,
        documents)
    env_end = time.monotonic() + 30.0
    env_admission = _route_admission(
        _search_doc(), env_reader, rob.OnlineRoute.SEARCH, env_end)
    assert type(env_admission) is pra.OnlineRouteAdmission
    assert env_admission.request_id == REQUEST_ID
    assert env_admission.route is rob.OnlineRoute.SEARCH
    assert env_admission.request.question == QUESTION
    assert env_admission.request.limit == 5
    assert env_admission.end == env_end
    assert env_admission.operation.required_operations == SEARCH_OPERATIONS
    env_record = env_admission.operation.admission
    assert type(env_record) is ppr.PolicyRequestAdmission
    assert env_record.principal_id == "so-search"
    assert env_record.operations == SEARCH_OPERATIONS
    assert env_record._end == env_end
    assert env_record._owner_pid == os.getpid()
    assert env_record._invalid is False
    assert env_counts == {
        "capture": 1,
        "read_selection": 1,
        "admit": 1,
        "match": 1,
        "match_operations": [SEARCH_OPERATIONS],
    }
    # The route world: one genuine policy cycle the route's own
    # admission, work and terminal release all observe.
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-route", SEARCH_PRINCIPAL,
        documents)
    end = time.monotonic() + 30.0
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        spies = _scorer_spies(monkeypatch)
        result = _route(fx, _search_doc(), reader, end, composition)
        # The candidate owns one private route result with the
        # correct server request identity and the fixed safe
        # status; the representation stays redacted.
        assert type(result) is psrt.OnlineSearchRouteResult
        assert result.request_id == REQUEST_ID
        assert result.status == psrt.STATUS_SUCCESS
        assert psrt.STATUS_SUCCESS == "success"
        assert repr(result) == "OnlineSearchRouteResult(<redacted>)"
        assert type(result.payload) is bytes
        assert 1 <= len(result.payload) <= BYTE_CEILING
        # The complete staged document: the exact finite outward
        # field set in its fixed wire order.
        document = json.loads(result.payload)
        assert list(document) == list(TOP_KEYS)
        assert document["request_id"] == REQUEST_ID
        assert document["snapshot_id"] == fx["final1"]
        assert document["status"] == "success"
        assert document["retrieval_mode"] == sor.MODE_RERANKED
        assert document["degraded"] is False
        assert document["degradation_reason"] is None
        # The preserved measured worker values from the reviewed
        # DTO as the exact millisecond products.
        assert document["timings_ms"] == {
            "rerank_queue_ms": 0.001 * 1000.0,
            "rerank_compute_ms": 0.002 * 1000.0,
            "retrieval_ms": 7,
            "reranking_ms": 4,
        }
        assert tuple(document["timings_ms"]) == (
            "rerank_queue_ms", "rerank_compute_ms", "retrieval_ms", "reranking_ms")
        assert document["timings_ms"]["rerank_queue_ms"] == 1.0
        assert document["timings_ms"]["rerank_compute_ms"] == 2.0
        # The complete bytes: the full reader allowance forms the
        # scorer inputs unfiltered, and the typed limit above the
        # two-row stage releases both truthful hits in the
        # executed stage order - the fused scores tie, the
        # canonical ordinal order breaks the tie so the sigma pair
        # is dispatched first, and the deterministic worker score
        # 0.25 times the wire index plus one gives sigma 0.25 and
        # alpha 0.5, so the stage releases alpha first.
        assert encodes == [QUESTION]
        assert spies["matrix"] == [
            [source.rows[0].vector_bytes, source.rows[1].vector_bytes]]
        assert boundaries == BOUNDARIES
        assert dispatch_ends == [end]
        assert len(collaborator.starts) == 1
        wire = collaborator.starts[0].wire
        assert [pair.query for pair in wire.pairs] == [QUESTION, QUESTION]
        pair_ids = [pair.pair_id for pair in wire.pairs]
        assert transport.results(OWNER) == {
            REQUEST_ID: {
                "scores": {
                    pair_ids[0]: 0.25,
                    pair_ids[1]: 0.5,
                },
                "queue_seconds": 0.001,
                "compute_seconds": 0.002,
            }}
        hits = document["hits"]
        assert len(hits) == 2
        for hit in hits:
            assert list(hit) == list(HIT_KEYS)
        hit_a, hit_c = hits
        assert hit_a["document_id"] == "a"
        assert hit_c["document_id"] == "c"
        assert hit_a["title"] == "Alpha Product"
        assert hit_c["title"] == "Sigma Product"
        assert (hit_a["rerank_score"], hit_c["rerank_score"]) == (
            0.5, 0.25)
        assert hit_a["fused_score"] == hit_c["fused_score"] == \
            1.0 / 61 + 1.0 / 62
        assert hit_a["dense_score"] == hit_c["dense_score"] > 0
        assert hit_a["lexical_score"] > hit_c["lexical_score"] > 0
        # The literal original excerpts proven by the independent
        # oracle over the retained original provenance, in original
        # fragment order, from the staged bytes themselves.
        _assert_public_oracle(d, source, _hit_from_json(hit_a), "a")
        _assert_public_oracle(d, source, _hit_from_json(hit_c), "c")
        n_a = len(hit_a["source_spans"])
        n_c = len(hit_c["source_spans"])
        assert n_c == n_a and 0 < n_c < 12
        # The search-only evidence provider was prepared once with
        # no nominal restriction for the full reader allowance, and
        # served the exact per-source sequence in stage order,
        # alpha first.
        assert preps == [None]
        key_a = _source_key(source.rows[ordinal_a])
        key_c = _source_key(source.rows[ordinal_c])

        def tri(key):
            return [("before_read", key), ("before_read", key),
                    ("before_return", key)]

        assert evidence_calls == (
            [("before_read", key_a)]
            + [entry for _ in range(n_a) for entry in tri(key_a)]
            + [("before_read", key_c)]
            + [entry for _ in range(n_c) for entry in tri(key_c)]
            + [("before_return", key_a), ("before_return", key_c)])
        assert len(exposes) == n_a + n_c
        # One genuine live policy cycle: the route's own admission,
        # the one guarded pin start (three genuine reobservations),
        # the tokenizer and CPU forward pre-write reads, the six
        # kernel boundaries (two genuine rereads each), the
        # released two-source evidence sequence (two genuine
        # rereads per provider call), the owner's one terminal
        # release recheck and the route's own final recheck after
        # the staged bytes are complete - the exact original
        # admission's recheck still matching the captured selected
        # publication, with no new capture, admit or match.
        assert counts["read_selection"] == \
            1 + 3 + 1 + 1 + 12 + 2 * len(evidence_calls) + 2
        assert counts["capture"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [SEARCH_OPERATIONS]
        # The genuine guarded full-load sequence: the one guarded
        # pin start (two full loads), the kernel's held
        # revalidations and catalog materialization, and the
        # projection's held revalidations and catalog
        # materialization, each through the existing exact enriched
        # directory reader.
        assert len(loads) == 2 + 9 + (
            1 + 2 + 7 * len(exposes) + len(hits) + 1)
        # The owned pin is closed exactly once and the route
        # authority is preserved (not latched): a fresh legacy
        # acquisition over the same selected snapshot serves the
        # same retained data.
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
        owner2 = pin.PinOwner()
        try:
            held2 = owner2._acquire_expected_enriched_selected_data(
                d["store"], d["derived"], str(root), fx["final1"], 1,
                end=time.monotonic() + 30.0,
                owners=_owners(d), grants=GRANTS_OK,
                restrictions=None, template_id=TEMPLATE_ID,
                policy=POLICY,
                policy_observation=lambda: POLICY)
            assert held2.data == fx["first"].data
        finally:
            owner2.close()
        assert owner2.state == "CLOSED"
        # The independent re-derivation through the reviewed owner
        # and wire over the same intact world releases
        # byte-identical staged bytes: the route released the
        # complete wire document of the authorized result and
        # nothing beyond it.  The bound private socket carries one
        # exchange per admitted request identity, so the
        # re-derivation runs over the same intact world through its
        # own separately scoped fixed trusted setup.
        rerun_root, rerun_payload, rerun_reader, rerun_counts = \
            _policy_world(
                tmp_path, monkeypatch, "policy-route-rerun",
                SEARCH_PRINCIPAL, documents)
        rerun_end = time.monotonic() + 30.0
        rerun_admission = _route_admission(
            _search_doc(), rerun_reader, rob.OnlineRoute.SEARCH,
            rerun_end)
        rerun_tdir = tmp_path / "private-rerun"
        rerun_tdir.mkdir(mode=0o700)
        (troot2, collaborator2, transport2, client2,
         composition2) = _transport_setup(
            rerun_tdir, definition, runtime)
        try:
            _scorer_spies(monkeypatch)
            response = poso._execute_admitted_online_search_owner(
                rerun_admission,
                d["store"],
                d["derived"],
                str(root),
                encoder,
                composition=composition2,
                expected_snapshot_id=fx["final1"],
                expected_generation=1,
                owners=_owners(d),
                grants=GRANTS_OK,
                restrictions=None,
                template_id=TEMPLATE_ID,
                policy=POLICY,
                policy_observation=lambda: POLICY,
                default_result_count=4,
                max_result_count=MAX_RESULT_COUNT,
            )
            assert type(response) is sor.SearchResponse
            rerun_staged = psw.stage_search_response_wire(
                response, BYTE_CEILING)
            assert type(rerun_staged) is psw.SearchWireStaged
            assert rerun_staged.payload == result.payload
            assert stage_samples == list(samples)
        finally:
            client2.close()
            transport2.close()
    finally:
        client.close()
        transport.close()


def test_route_empty_request_keeps_the_empty_stage(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The genuine successful empty request keeps the distinct empty
    staged semantics: the successful no-hit shape with the absent
    worker observations, no original read, no dispatch effect and no
    provider or projection, with the route's own terminal recheck
    still running over the same admitted authority."""
    fx = search_owner_world
    _stage_clock(monkeypatch, (1_000_000, 1_999_999))
    encoder = fx["encoder"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-route-empty", SEARCH_PRINCIPAL,
        documents)
    end = time.monotonic() + 30.0
    # The explicit product selection matches no admitted enriched
    # publication: the honest empty outcome.
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        spies = _scorer_spies(monkeypatch)
        result = _route(
            fx, _search_doc(product="gamma"), reader, end, composition)
        assert type(result) is psrt.OnlineSearchRouteResult
        assert result.request_id == REQUEST_ID
        assert result.status == psrt.STATUS_SUCCESS
        document = json.loads(result.payload)
        assert list(document) == list(TOP_KEYS)
        assert document["request_id"] == REQUEST_ID
        assert document["snapshot_id"] == fx["final1"]
        assert document["status"] == "success"
        assert document["retrieval_mode"] == sor.MODE_EMPTY
        assert document["degraded"] is False
        assert document["degradation_reason"] is None
        assert document["timings_ms"] == {
            "rerank_queue_ms": None,
            "rerank_compute_ms": None,
            "retrieval_ms": 0,
            "reranking_ms": None,
        }
        assert tuple(document["timings_ms"]) == (
            "rerank_queue_ms", "rerank_compute_ms", "retrieval_ms", "reranking_ms")
        assert document["hits"] == []
        # The distinct empty exchange serves no dispatch boundary
        # and starts no scorer or private rerank exchange, and no
        # original read, provider preparation or ranked-original
        # projection runs for the distinct empty interaction.
        assert encodes == [QUESTION]
        assert spies["matrix"] == [] and spies["index"] == [] \
            and spies["score"] == []
        assert boundaries == EMPTY_BOUNDARIES
        assert dispatch_ends == []
        assert collaborator.starts == []
        assert transport.results(OWNER) == {}
        assert preps == []
        assert evidence_calls == []
        assert exposes == []
        assert len(loads) == 10
        # The route's own terminal recheck runs over the same
        # admitted authority: the admission, the guarded pin
        # start's observations, the tokenizer and CPU forward pre-write
        # reads, the distinct empty exchange's boundary and release
        # observations, and the owner and route terminal rechecks.
        assert counts["read_selection"] == 1 + 3 + 1 + 1 + 10 + 1 + 1
        assert counts["capture"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [SEARCH_OPERATIONS]
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()


def test_route_rrf_only_fallback_keeps_the_labeled_stage(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The actual eligible configured RRF-only fallback over the
    crashed controlled worker keeps the authorized labeled staged
    semantics: the fixed degradation reason, the absent rerank
    timings, the fused top hit released by the typed limit without
    a rerank score, with no transport delivery."""
    fx = search_owner_world
    _stage_clock(monkeypatch, (1_000_000, 5_999_999))
    d, encoder = fx["d"], fx["encoder"]
    source = fx["source"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-route-rrf", SEARCH_PRINCIPAL,
        documents)
    end = time.monotonic() + 30.0
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = native_fixture(tmp_path)
    # The configured eligible fallback over the controlled crashed
    # worker: the prepared bound state's own degradation policy.
    policy = config.DegradationPolicy(
        enabled=True, allow=[config.DegradationStep(name="rrf-only")])
    (troot, collaborator, transport, client,
     composition) = _transport_setup(
        tmp_path, definition, runtime, policy=policy,
        collaborator_flags={"worker_crash": True})
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        spies = _scorer_spies(monkeypatch)
        result = _route(
            fx, _search_doc(limit=1), reader, end, composition)
        assert type(result) is psrt.OnlineSearchRouteResult
        assert result.request_id == REQUEST_ID
        assert result.status == psrt.STATUS_SUCCESS
        document = json.loads(result.payload)
        assert list(document) == list(TOP_KEYS)
        # The labeled authorized fallback: the fixed degradation
        # reason, no manufactured rerank score or timing, and the
        # fused top hit released by the typed limit.
        assert document["retrieval_mode"] == sor.MODE_RRF_ONLY
        assert document["degraded"] is True
        assert document["degradation_reason"] == "reranker unavailable"
        assert document["timings_ms"] == {
            "rerank_queue_ms": None,
            "rerank_compute_ms": None,
            "retrieval_ms": 4,
            "reranking_ms": None,
        }
        assert tuple(document["timings_ms"]) == (
            "rerank_queue_ms", "rerank_compute_ms", "retrieval_ms", "reranking_ms")
        assert document["request_id"] == REQUEST_ID
        assert document["snapshot_id"] == fx["final1"]
        assert document["status"] == "success"
        assert encodes == [QUESTION]
        assert spies["matrix"] == [
            [source.rows[0].vector_bytes, source.rows[1].vector_bytes]]
        assert boundaries == BOUNDARIES
        assert dispatch_ends == [end]
        assert len(collaborator.starts) == 1
        # The correlated typed worker refusal: the operation was
        # started on the real private socket and settled
        # unavailable without delivery.
        assert transport.results(OWNER) == {}
        hits = document["hits"]
        assert len(hits) == 1
        hit_c = hits[0]
        assert list(hit_c) == list(HIT_KEYS)
        assert hit_c["document_id"] == "c"
        assert hit_c["title"] == "Sigma Product"
        assert hit_c["rerank_score"] is None
        assert hit_c["fused_score"] == 1.0 / 61 + 1.0 / 62
        assert hit_c["dense_score"] == 0.03125
        assert hit_c["lexical_score"] > 0
        assert len(hit_c["source_spans"]) == 5
        _assert_public_oracle(d, source, _hit_from_json(hit_c), "c")
        # The released one-source evidence sequence: the baseline
        # read observation, the seam's three observations per
        # admitted excerpt and the release observation.
        assert preps == [None]
        key_c = _source_key(
            source.rows[_product_ordinal(source, "beta")])

        def tri(key):
            return [("before_read", key), ("before_read", key),
                    ("before_return", key)]

        assert evidence_calls == (
            [("before_read", key_c)]
            + [entry for _ in range(5) for entry in tri(key_c)]
            + [("before_return", key_c)])
        assert len(evidence_calls) == 17
        assert len(exposes) == 5
        # The admitted encode includes both pre-write reads. The owner's
        # terminal recheck and route's final recheck share that authority.
        assert counts["read_selection"] == 1 + 3 + 1 + 1 + 12 + \
            2 * len(evidence_calls) + 2
        assert counts["capture"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [SEARCH_OPERATIONS]
        assert len(loads) == 2 + 9 + (
            1 + 2 + 7 * len(exposes) + len(hits) + 1)
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()


def test_route_bounded_admission_errors_project_the_exact_wire(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """Every bounded admission error projects through the shared
    mapper to its exact fixed content-free wire value with zero
    downstream work: the parser's definite body ceiling, its
    unknown-field cause, the typed validator's caller-field shape
    cause with the exact allowlisted field, the policy owner's
    concrete operation denial, the definite expiry before any work
    and the bounded generic refused rows, the bound request
    identity failing admission releasing the one fixed refusal to
    project, no pin, no kernel boundary, no encoding, no scoring,
    no dispatch, no transport work and no original read anywhere."""
    fx = search_owner_world
    encoder = fx["encoder"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-route-denied", DENIED_PRINCIPAL,
        documents)
    baseline = dict(counts)
    assert baseline["capture"] == 0 and baseline["read_selection"] == 0
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        _scorer_spies(monkeypatch)

        def _zero_work():
            # Zero downstream work: no policy reread, no kernel
            # boundary, no provider, no encoding, no scoring, no
            # dispatch, no transport work, no original read and no
            # pin.
            assert counts == baseline
            assert boundaries == []
            assert preps == [] and evidence_calls == []
            assert exposes == []
            assert len(loads) == 0
            assert encodes == []
            assert dispatch_ends == []
            assert collaborator.starts == []
            assert transport.results(OWNER) == {}
            assert closes == []

        def _wire_case(expected, **route_kwargs):
            end = route_kwargs.pop("end", None)
            if end is None:
                end = time.monotonic() + 30.0
            out = _route(
                fx, _search_doc(), reader, end, composition,
                **route_kwargs)
            assert type(out) is not psrt.OnlineSearchRouteResult
            assert out == expected
            _zero_work()

        # The parser's definite body ceiling, applied before any
        # decode or parse, stays a distinct 413.
        base_raw = json.dumps(_search_doc()).encode("utf-8")
        _wire_case(
            prw.RouteRefusalWire(
                413, "body-too-large", "request body too large",
                REQUEST_ID, None),
            raw=base_raw + b"x", body_ceiling_bytes=len(base_raw))
        # The parser's unknown-field cause stays a bounded 400.
        _wire_case(
            prw.RouteRefusalWire(
                400, "body-unknown-field", "request body invalid",
                REQUEST_ID, None),
            raw=json.dumps({**_search_doc(), "bogus": 1}).encode())
        # The typed validator's caller-field shape cause keeps the
        # exact allowlisted field the cause establishes.
        _wire_case(
            prw.RouteRefusalWire(
                422, "request-limit", "request field invalid",
                REQUEST_ID, "limit"),
            raw=json.dumps(
                _search_doc(limit=MAX_RESULT_COUNT + 1)).encode())
        # The definite expiry against the one original end before
        # any parse or policy work uses the existing 504.
        _wire_case(
            prw.RouteRefusalWire(
                504, "deadline-exceeded", "deadline exceeded",
                REQUEST_ID, None),
            end=time.monotonic() - 1.0)
        # The trusted configured-input end shape failure is a fixed
        # server-side response: the one bounded generic 500 row.
        _wire_case(
            prw.RouteRefusalWire(
                500, "route-internal", "internal route failure",
                REQUEST_ID, None),
            end=30)
        # The bound request identity failing admission releases the
        # one fixed content-free refusal to project: no wire value
        # and no payload cross the projection boundary.
        out = _route(
            fx, _search_doc(), reader, time.monotonic() + 30.0,
            composition, request_id="x" * 129)
        assert type(out) is prw.RefusalToProject
        assert out == prw.RefusalToProject(
            prw.KIND_REFUSED, prw.REASON_REQUEST_ID)
        _zero_work()
        # The policy owner's concrete operation denial, verified
        # against the same selected publication with the current
        # selected-policy equality, keeps 403 without disclosing
        # private resource existence; the admission's own genuine
        # policy cycle ran, and no owner work followed.
        out = _route(
            fx, _search_doc(), reader, time.monotonic() + 30.0,
            composition)
        assert type(out) is prw.RouteRefusalWire
        assert out == prw.RouteRefusalWire(
            403, "operation-denied", "request refused",
            REQUEST_ID, None)
        assert counts == {
            "capture": 1,
            "read_selection": 1,
            "admit": 1,
            "match": 1,
            "match_operations": [SEARCH_OPERATIONS],
        }
        assert boundaries == []
        assert preps == [] and evidence_calls == []
        assert exposes == []
        assert len(loads) == 0
        assert encodes == []
        assert dispatch_ends == []
        assert collaborator.starts == []
        assert transport.results(OWNER) == {}
        assert closes == []
    finally:
        client.close()
        transport.close()


@pytest.mark.parametrize(("entry", "fault", "status"), [
    ("raw", "absent", 503),
    ("raw", "refused", 503),
    ("admitted", "absent", 503),
    ("admitted", "refused", 503),
    ("raw", "overall-expiry", 504),
    ("admitted", "overall-expiry", 504),
    ("raw", "permission", 500),
    ("admitted", "connect-timeout", 500),
    ("raw", "same-word", 500),
    ("admitted", "send-enoent", 500),
    ("raw", "server-refusal", 500),
    ("admitted", "close-error", 500),
])
def test_route_attributes_only_local_connect_unavailability(
        search_owner_world, tmp_path, monkeypatch, entry, fault, status):  # noqa: F811
    """The owned endpoint observations and bounded fault controls keep exact wire rows."""
    fx = search_owner_world
    _, _, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-route-connect", SEARCH_PRINCIPAL,
        _policy_documents(fx["membership_entries"]),
    )
    runtime, definition = native_fixture(tmp_path)
    policy = config.DegradationPolicy(
        enabled=True, allow=[config.DegradationStep(name="rrf-only")],
    )
    _, collaborator, transport, client, composition = _transport_setup(
        tmp_path, definition, runtime, policy=policy,
    )
    path = transport.socket_path
    dispatch_ends, connections, connect_errors, sends, closes = [], [], [], [], []
    boundaries, preps, evidence_calls = [], [], []
    _recorded_dispatch(client, dispatch_ends)
    _tracking_prepare(monkeypatch, boundaries)
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    real_connect = socket.socket.connect
    real_sendall = socket.socket.sendall
    real_client_connect = client._connect
    real_close = pin.PinOwner.close

    def observe_client_connect(conn, end):
        connections.append(conn)
        if fault == "same-word":
            raise rlt.RerankTransportRefusal("connect refused")
        return real_client_connect(conn, end)

    def observe_connect(conn, address):
        if address != str(path):
            return real_connect(conn, address)
        try:
            if fault == "permission":
                raise PermissionError(errno.EACCES, "connect refused")
            if fault == "connect-timeout":
                raise TimeoutError("connect refused")
            return real_connect(conn, address)
        except OSError as exc:
            connect_errors.append(exc.errno)
            raise

    def observe_sendall(conn, payload):
        if conn in connections:
            sends.append(conn)
            if fault == "send-enoent":
                raise OSError(errno.ENOENT, "connect refused")
        return real_sendall(conn, payload)

    def observe_close(owner):
        before = owner.state
        real_close(owner)
        closes.append((before, owner.state))
        if fault == "close-error":
            raise pin.PinError("snapshot lifetime refused")

    monkeypatch.setattr(client, "_connect", observe_client_connect)
    monkeypatch.setattr(socket.socket, "connect", observe_connect)
    monkeypatch.setattr(socket.socket, "sendall", observe_sendall)
    monkeypatch.setattr(pin.PinOwner, "close", observe_close)
    try:
        assert transport.close() is True
        assert not path.exists()
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as endpoint:
            if fault in {"refused", "send-enoent", "server-refusal"}:
                endpoint.bind(str(path))
            if fault in {"send-enoent", "server-refusal"}:
                endpoint.listen()
            if fault == "server-refusal":
                reply = b'{"error":"worker closed"}'
                monkeypatch.setattr(client, "_read_status", lambda reader: (503, len(reply)))
                monkeypatch.setattr(
                    client, "_read_body", lambda reader, count, limit, end: reply,
                )
            end = time.monotonic() + 30.0
            if fault == "overall-expiry":
                monkeypatch.setattr(psrt, "time", SimpleNamespace(
                    monotonic=lambda: end if closes else time.monotonic(),
                ))
            if entry == "admitted":
                admission = _route_admission(_search_doc(), reader, rob.OnlineRoute.SEARCH, end)
                out = _route_admitted(fx, admission, end, composition)
            else:
                out = _route(fx, _search_doc(), reader, end, composition)
    finally:
        client.close()
        transport.close()
        path.unlink(missing_ok=True)

    code, message = {
        503: ("profile-unavailable", "serving profile unavailable"),
        504: ("deadline-exceeded", "deadline exceeded"),
        500: ("route-internal", "internal route failure"),
    }[status]
    assert out == prw.RouteRefusalWire(status, code, message, REQUEST_ID, None)
    expected_body = json.dumps(
        {"code": code, "message": message, "request_id": REQUEST_ID},
        ensure_ascii=False, separators=(",", ":"),
    ).encode()
    assert prw.render_refusal_document(out, REQUEST_ID, BYTE_CEILING) == (
        prw.RefusalDocument(status, expected_body)
    )
    assert dispatch_ends == [end]
    assert len(connections) == 1 and connections[0].fileno() == -1
    assert sends == (connections if fault in {"send-enoent", "server-refusal"} else [])
    assert connect_errors == {
        "absent": [errno.ENOENT],
        "refused": [errno.ECONNREFUSED],
        "overall-expiry": [errno.ENOENT],
        "permission": [errno.EACCES],
        "connect-timeout": [None],
        "close-error": [errno.ENOENT],
    }.get(fault, [])
    assert closes == [("ACTIVE", "CLOSED")]
    assert boundaries == BOUNDARIES[:-1]
    # The admitted tokenizer and CPU forward each recheck before the
    # dispatch fault. The release boundary is absent.
    assert counts["capture"] == 1
    assert counts["read_selection"] == 1 + 3 + 1 + 1 + 2 * len(boundaries)
    assert not preps and not evidence_calls and not collaborator.starts
    assert not fx["reached"]


def test_route_terminal_expiry_refuses_with_504(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The definite observed expiry at the terminal observation -
    the original deadline crossed between the owner's terminal
    release and the route's final observation - refuses with the
    existing 504 and zero usable success: the complete owned work
    and the genuine exchange are retained on the private socket,
    the route's terminal recheck never runs, the record is not
    latched, the owned pin is closed exactly once, and the world
    stays intact."""
    fx = search_owner_world
    encoder = fx["encoder"]
    source = fx["source"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-route-expiry", SEARCH_PRINCIPAL,
        documents)
    # The owner's work must complete under this end; the staging
    # seam then carries the observation past it.
    end = time.monotonic() + 12.0
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    real_recheck = ppr.PolicyRequestAdmission.recheck
    recheck_calls = []
    phase = {"staged": False}

    def counting_recheck(self, *, deadline_ms):
        recheck_calls.append(
            (id(self), deadline_ms, phase["staged"]))
        return real_recheck(self, deadline_ms=deadline_ms)

    monkeypatch.setattr(ppr.PolicyRequestAdmission, "recheck",
                        counting_recheck)
    real_stage = psw.stage_search_response_wire

    def stage_after_expiry(response, byte_ceiling):
        # The bounded synthetic crossing: the observation reaches
        # the staged bytes only after the original deadline has
        # crossed; the real staging still runs to its existing
        # outcome, and the staged flag marks the route's own
        # terminal phase from the seam on.
        while time.monotonic() < end:
            time.sleep(0.02)
        assert time.monotonic() >= end
        staged = real_stage(response, byte_ceiling)
        phase["staged"] = True
        return staged

    monkeypatch.setattr(psw, "stage_search_response_wire",
                        stage_after_expiry)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        _scorer_spies(monkeypatch)
        out = _route(fx, _search_doc(), reader, end, composition)
        # The definite observed expiry uses the existing 504, with
        # zero usable success: no route result is released.
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            504, "deadline-exceeded", "deadline exceeded",
            REQUEST_ID, None)
        # The complete owned work ran to the owner's own terminal
        # release, and the genuine exchange is retained on the
        # private socket: the full reader allowance, the executed
        # stage order and the delivered worker result.
        assert encodes == [QUESTION]
        assert boundaries == BOUNDARIES
        assert dispatch_ends == [end]
        assert len(collaborator.starts) == 1
        wire = collaborator.starts[0].wire
        pair_ids = [pair.pair_id for pair in wire.pairs]
        assert transport.results(OWNER) == {
            REQUEST_ID: {
                "scores": {
                    pair_ids[0]: 0.25,
                    pair_ids[1]: 0.5,
                },
                "queue_seconds": 0.001,
                "compute_seconds": 0.002,
            }}
        n_a = len(_hit_spans(source, "a"))
        n_c = len(_hit_spans(source, "c"))
        assert preps == [None]
        assert evidence_calls
        assert len(exposes) == n_a + n_c
        # Every genuine recheck of the complete owned work ran in
        # the owner's phase - the guarded pin start's three
        # reobservations, the six kernel boundaries and the
        # released evidence sequence, the owner's own terminal
        # release recheck last - and the route's terminal
        # observation refused before its one final recheck, so no
        # further policy read, capture, admit or match followed
        # the staged bytes.
        assert len(recheck_calls) == RECHECKS_OWNER_FULL
        assert all(not staged for _record, _deadline, staged
                   in recheck_calls)
        assert 1 <= recheck_calls[-1][1] <= 30000
        assert counts["read_selection"] == \
            1 + 3 + 1 + 1 + 12 + 2 * len(evidence_calls) + 1
        assert counts["capture"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [SEARCH_OPERATIONS]
        assert len(loads) == 2 + 9 + (
            1 + 2 + 7 * len(exposes) + 2 + 1)
        # The owned pin is closed exactly once, the world stays
        # intact and the route authority is preserved.
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()


def test_route_withdrawn_selection_at_terminal_refuses_generically(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The genuine observed withdrawal published between the
    owner's terminal release and the route's terminal recheck
    refuses with the existing safe generic route failure and zero
    usable success: the complete owned work and the genuine
    exchange are retained on the private socket, the record is
    latched invalid permanently, and no usable result escapes."""
    fx = search_owner_world
    encoder = fx["encoder"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-route-withdraw", SEARCH_PRINCIPAL,
        documents)
    end = time.monotonic() + 30.0
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    # The changed current selection: the same admitted principal
    # without the catalog's document rules, published by the
    # trusted writer at the route's own terminal recheck - the one
    # recheck after the staged bytes are complete, after the
    # owner's terminal release already observed the original
    # selected publication.
    changed_payload = encode_policy([SEARCH_PRINCIPAL], [])
    assert changed_payload != payload
    real_recheck = ppr.PolicyRequestAdmission.recheck
    recheck_calls = []
    phase = {"staged": False}
    routed_record = {}

    def withdraw_at_route_terminal(self, *, deadline_ms):
        recheck_calls.append(
            (id(self), deadline_ms, phase["staged"]))
        if phase["staged"] and "record" not in routed_record:
            routed_record["record"] = self
            _publish_selection(policy_root, 2, changed_payload)
        return real_recheck(self, deadline_ms=deadline_ms)

    monkeypatch.setattr(ppr.PolicyRequestAdmission, "recheck",
                        withdraw_at_route_terminal)
    real_stage = psw.stage_search_response_wire

    def stage_then_mark(response, byte_ceiling):
        staged = real_stage(response, byte_ceiling)
        phase["staged"] = True
        return staged

    monkeypatch.setattr(psw, "stage_search_response_wire",
                        stage_then_mark)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        _scorer_spies(monkeypatch)
        out = _route(fx, _search_doc(), reader, end, composition)
        # The ambiguous observed withdrawal uses the existing safe
        # generic route failure: no inferred authentication, scope
        # or backend cause, and zero usable success.
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            500, "route-internal", "internal route failure",
            REQUEST_ID, None)
        # The complete owned work ran to the owner's terminal
        # release over the original selected publication, and the
        # genuine exchange is retained on the private socket.
        assert encodes == [QUESTION]
        assert boundaries == BOUNDARIES
        assert dispatch_ends == [end]
        assert len(collaborator.starts) == 1
        wire = collaborator.starts[0].wire
        pair_ids = [pair.pair_id for pair in wire.pairs]
        assert transport.results(OWNER) == {
            REQUEST_ID: {
                "scores": {
                    pair_ids[0]: 0.25,
                    pair_ids[1]: 0.5,
                },
                "queue_seconds": 0.001,
                "compute_seconds": 0.002,
            }}
        assert preps == [None]
        assert evidence_calls
        assert len(exposes) > 0
        # Every genuine recheck of the complete owned work ran in
        # the owner's phase over the original selected
        # publication, and exactly one further recheck ran in the
        # route's phase - its one final recheck after the staged
        # bytes are complete - which observed the genuine
        # withdrawal, under the remaining original end within the
        # reader floor and ceiling.
        assert len(recheck_calls) == RECHECKS_ROUTE_FULL
        post_stage = [call for call in recheck_calls if call[2]]
        assert len(post_stage) == 1
        assert 1 <= post_stage[0][1] <= 30000
        # The failed route terminal observation latches the record
        # invalid permanently, and the latched record serves no
        # further recheck without a reader call.
        record = routed_record["record"]
        assert record._invalid is True
        after_refusal = dict(counts)
        assert record.recheck(deadline_ms=30000) is False
        assert counts == after_refusal
        # The full genuine policy cycle with the route's own
        # terminal recheck: the admission, the pin start, both encode
        # pre-write reads, the six kernel boundaries, the released
        # evidence sequence and the two terminal rechecks.
        assert counts["read_selection"] == \
            1 + 3 + 1 + 1 + 12 + 2 * len(evidence_calls) + 2
        assert counts["capture"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [SEARCH_OPERATIONS]
        assert len(loads) == 2 + 9 + (
            1 + 2 + 7 * len(exposes) + 2 + 1)
        # The owned pin is closed exactly once and the world stays
        # intact.
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()


def test_route_staging_refusal_refuses_before_the_terminal(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The ambiguous staging refusal at the trusted response byte
    ceiling - the complete staged document cannot stay within the
    ceiling - refuses with the existing safe generic route failure
    and zero usable success before any terminal recheck: the
    complete owned work and the genuine exchange are retained on
    the private socket, the record is not latched, and the owned
    pin is closed exactly once."""
    fx = search_owner_world
    encoder = fx["encoder"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-route-ceiling", SEARCH_PRINCIPAL,
        documents)
    end = time.monotonic() + 30.0
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    real_recheck = ppr.PolicyRequestAdmission.recheck
    recheck_calls = []
    phase = {"staged": False}

    def counting_recheck(self, *, deadline_ms):
        recheck_calls.append(
            (id(self), deadline_ms, phase["staged"]))
        return real_recheck(self, deadline_ms=deadline_ms)

    monkeypatch.setattr(ppr.PolicyRequestAdmission, "recheck",
                        counting_recheck)
    real_stage = psw.stage_search_response_wire

    def stage_then_mark(response, byte_ceiling):
        staged = real_stage(response, byte_ceiling)
        phase["staged"] = True
        return staged

    monkeypatch.setattr(psw, "stage_search_response_wire",
                        stage_then_mark)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        _scorer_spies(monkeypatch)
        # The trusted response byte ceiling below the complete
        # two-hit document: the existing strict search wire refuses
        # before any response bytes are released.
        out = _route(
            fx, _search_doc(), reader, end, composition,
            byte_ceiling=10)
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            500, "route-internal", "internal route failure",
            REQUEST_ID, None)
        # The complete owned work ran to the owner's terminal
        # release, and the genuine exchange is retained on the
        # private socket.
        assert encodes == [QUESTION]
        assert boundaries == BOUNDARIES
        assert dispatch_ends == [end]
        assert len(collaborator.starts) == 1
        wire = collaborator.starts[0].wire
        pair_ids = [pair.pair_id for pair in wire.pairs]
        assert transport.results(OWNER) == {
            REQUEST_ID: {
                "scores": {
                    pair_ids[0]: 0.25,
                    pair_ids[1]: 0.5,
                },
                "queue_seconds": 0.001,
                "compute_seconds": 0.002,
            }}
        assert preps == [None]
        assert evidence_calls
        assert len(exposes) > 0
        # The staging refusal precedes the route's terminal
        # observation: the complete owned work's genuine rechecks
        # all ran in the owner's phase - the owner's own terminal
        # release recheck last - and the route's final recheck
        # never ran, with the record not latched and no further
        # policy read.
        assert len(recheck_calls) == RECHECKS_OWNER_FULL
        assert all(not staged for _record, _deadline, staged
                   in recheck_calls)
        assert counts["read_selection"] == \
            1 + 3 + 1 + 1 + 12 + 2 * len(evidence_calls) + 1
        assert counts["capture"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [SEARCH_OPERATIONS]
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()


def test_route_non_exception_propagates_by_identity(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """A non-Exception BaseException from the owned work
    propagates by identity through the route owner frame,
    preserving the owned reader's system interruption and cleanup
    semantics: the route's own admission cycle ran, and no pin, no
    kernel boundary, no encoding, no scoring, no dispatch, no
    transport work and no original read followed."""
    fx = search_owner_world
    encoder = fx["encoder"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-route-interrupt",
        SEARCH_PRINCIPAL, documents)
    end = time.monotonic() + 30.0
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        _scorer_spies(monkeypatch)
        marker = KeyboardInterrupt()

        def interrupt(*args, **kwargs):
            raise marker

        monkeypatch.setattr(poso, "_execute", interrupt)
        with pytest.raises(KeyboardInterrupt) as excinfo:
            _route(fx, _search_doc(), reader, end, composition)
        assert excinfo.value is marker
        # The route's own admission cycle ran, and nothing beyond
        # it: no pin, no kernel boundary, no provider, no encoding,
        # no scoring, no dispatch, no transport work, no original
        # read.
        assert counts == {
            "capture": 1,
            "read_selection": 1,
            "admit": 1,
            "match": 1,
            "match_operations": [SEARCH_OPERATIONS],
        }
        assert boundaries == []
        assert preps == [] and evidence_calls == []
        assert exposes == []
        assert len(loads) == 0
        assert encodes == []
        assert dispatch_ends == []
        assert collaborator.starts == []
        assert transport.results(OWNER) == {}
        assert closes == []
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()


def test_route_crossing_during_result_construction_refuses_with_504(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The definite observed crossing of the original end during the
    actual construction of the complete result refuses with the
    existing 504 and zero usable success: the complete result is
    staged and validated, then the fresh pre-observation check of
    the original end immediately before the route's one final
    genuine recheck observes the crossing and the definite observed
    expiry refuses with the existing definite deadline cause
    without the terminal read, so the route's terminal recheck
    never runs, no policy read follows the staged bytes, the record
    is not latched, and the complete owned work and the genuine
    exchange are retained on the private socket."""
    fx = search_owner_world
    encoder = fx["encoder"]
    source = fx["source"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-route-crossing",
        SEARCH_PRINCIPAL, documents)
    # The owner's work must complete under this end; the
    # construction seam then carries the observation past it.
    end = time.monotonic() + 12.0
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    real_recheck = ppr.PolicyRequestAdmission.recheck
    recheck_calls = []
    phase = {"staged": False}
    # The one admitted policy record, captured from the owner's
    # own first recheck: the route's terminal observation never
    # runs in this witness, so the owner's terminal release
    # rechecks observe the same record the terminal release would.
    routed_record = {}

    def counting_recheck(self, *, deadline_ms):
        recheck_calls.append(
            (id(self), deadline_ms, phase["staged"]))
        if "record" not in routed_record:
            routed_record["record"] = self
        return real_recheck(self, deadline_ms=deadline_ms)

    monkeypatch.setattr(ppr.PolicyRequestAdmission, "recheck",
                        counting_recheck)
    real_json = psrt.json

    class crossing_json:
        @staticmethod
        def loads(payload):
            # The bounded synthetic crossing: the construction
            # reaches the staged bytes only after the original
            # deadline has crossed; the real decode still runs to
            # its existing outcome.
            while time.monotonic() < end:
                time.sleep(0.02)
            return real_json.loads(payload)

    monkeypatch.setattr(psrt, "json", crossing_json)
    real_stage = psw.stage_search_response_wire

    def stage_then_mark(response, byte_ceiling):
        staged = real_stage(response, byte_ceiling)
        phase["staged"] = True
        return staged

    monkeypatch.setattr(psw, "stage_search_response_wire",
                        stage_then_mark)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        _scorer_spies(monkeypatch)
        out = _route(fx, _search_doc(), reader, end, composition)
        # The definite observed crossing uses the existing 504, with
        # zero usable success: no route result is released.
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            504, "deadline-exceeded", "deadline exceeded",
            REQUEST_ID, None)
        # The complete owned work ran to the owner's own terminal
        # release, and the genuine exchange is retained on the
        # private socket: the full reader allowance, the executed
        # stage order and the delivered worker result.
        assert encodes == [QUESTION]
        assert boundaries == BOUNDARIES
        assert dispatch_ends == [end]
        assert len(collaborator.starts) == 1
        wire = collaborator.starts[0].wire
        pair_ids = [pair.pair_id for pair in wire.pairs]
        assert transport.results(OWNER) == {
            REQUEST_ID: {
                "scores": {
                    pair_ids[0]: 0.25,
                    pair_ids[1]: 0.5,
                },
                "queue_seconds": 0.001,
                "compute_seconds": 0.002,
            }}
        n_a = len(_hit_spans(source, "a"))
        n_c = len(_hit_spans(source, "c"))
        assert preps == [None]
        assert evidence_calls
        assert len(exposes) == n_a + n_c
        # The complete owned work's genuine rechecks all ran in the
        # owner's phase - the guarded pin start's three
        # reobservations, the six kernel boundaries and the
        # released evidence sequence, the owner's own terminal
        # release recheck last - and the fresh pre-observation
        # check of the original end after the staged and validated
        # complete result observed the definite crossing, so the
        # route's one final recheck never ran: zero terminal reads
        # after the deadline was reached during the construction,
        # no policy read followed the staged bytes, and the record
        # is not latched.
        assert len(recheck_calls) == RECHECKS_OWNER_FULL
        post_stage = [call for call in recheck_calls if call[2]]
        assert len(post_stage) == 0
        record = routed_record["record"]
        assert record._invalid is False
        assert counts["read_selection"] == \
            1 + 3 + 1 + 1 + 12 + 2 * len(evidence_calls) + 1
        assert counts["capture"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [SEARCH_OPERATIONS]
        assert len(loads) == 2 + 9 + (
            1 + 2 + 7 * len(exposes) + 2 + 1)
        # The owned pin is closed exactly once, the world stays
        # intact and the route authority is preserved.
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()


def test_route_withdrawn_selection_during_construction_refuses_generically(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The genuine observed withdrawal published during the actual
    construction of the complete result refuses with the existing
    safe generic route failure and zero usable success: the complete
    result is staged and validated before the one final genuine
    recheck, which observes the changed selection under the remaining
    original end within the reader floor and ceiling, latches the
    record invalid permanently with its original read effects, and
    the final route cut refuses it with no second terminal
    observation."""
    fx = search_owner_world
    encoder = fx["encoder"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch,
        "policy-route-withdraw-construction", SEARCH_PRINCIPAL,
        documents)
    end = time.monotonic() + 30.0
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    # The changed current selection: the same admitted principal
    # without the catalog's document rules, published by the trusted
    # writer during the actual construction of the complete result -
    # after the staged bytes are complete and the owner's terminal
    # release already observed the original selected publication.
    changed_payload = encode_policy([SEARCH_PRINCIPAL], [])
    assert changed_payload != payload
    real_recheck = ppr.PolicyRequestAdmission.recheck
    recheck_calls = []
    phase = {"staged": False}
    routed_record = {}

    def counting_recheck(self, *, deadline_ms):
        recheck_calls.append(
            (id(self), deadline_ms, phase["staged"]))
        if phase["staged"] and "record" not in routed_record:
            routed_record["record"] = self
        return real_recheck(self, deadline_ms=deadline_ms)

    monkeypatch.setattr(ppr.PolicyRequestAdmission, "recheck",
                        counting_recheck)
    real_json = psrt.json

    class withdraw_json:
        @staticmethod
        def loads(payload):
            # The bounded synthetic withdrawal: the current
            # selection changes during the actual construction of
            # the complete result; the real decode still runs to
            # its existing outcome.
            _publish_selection(policy_root, 2, changed_payload)
            return real_json.loads(payload)

    monkeypatch.setattr(psrt, "json", withdraw_json)
    real_stage = psw.stage_search_response_wire

    def stage_then_mark(response, byte_ceiling):
        staged = real_stage(response, byte_ceiling)
        phase["staged"] = True
        return staged

    monkeypatch.setattr(psw, "stage_search_response_wire",
                        stage_then_mark)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        _scorer_spies(monkeypatch)
        out = _route(fx, _search_doc(), reader, end, composition)
        # The ambiguous observed withdrawal uses the existing safe
        # generic route failure: no inferred authentication, scope
        # or backend cause, and zero usable success.
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            500, "route-internal", "internal route failure",
            REQUEST_ID, None)
        # The complete owned work ran to the owner's terminal
        # release over the original selected publication, and the
        # genuine exchange is retained on the private socket.
        assert encodes == [QUESTION]
        assert boundaries == BOUNDARIES
        assert dispatch_ends == [end]
        assert len(collaborator.starts) == 1
        wire = collaborator.starts[0].wire
        pair_ids = [pair.pair_id for pair in wire.pairs]
        assert transport.results(OWNER) == {
            REQUEST_ID: {
                "scores": {
                    pair_ids[0]: 0.25,
                    pair_ids[1]: 0.5,
                },
                "queue_seconds": 0.001,
                "compute_seconds": 0.002,
            }}
        assert preps == [None]
        assert evidence_calls
        assert len(exposes) > 0
        # The complete owned work's genuine rechecks all ran in the
        # owner's phase over the original selected publication, and
        # exactly one further recheck ran in the route's phase - the
        # one final genuine recheck after the staged and validated
        # complete result, which observed the genuine withdrawal
        # under the remaining original end within the reader floor
        # and ceiling; no second terminal observation ran.
        assert len(recheck_calls) == RECHECKS_ROUTE_FULL
        post_stage = [call for call in recheck_calls if call[2]]
        assert len(post_stage) == 1
        assert 1 <= post_stage[0][1] <= 30000
        # The failed route terminal observation latches the record
        # invalid permanently, and the latched record serves no
        # further recheck without a reader call.
        record = routed_record["record"]
        assert record._invalid is True
        after_refusal = dict(counts)
        assert record.recheck(deadline_ms=30000) is False
        assert counts == after_refusal
        # The full genuine policy cycle with the route's own
        # terminal recheck: the admission, the pin start, both encode
        # pre-write reads, the six kernel boundaries, the released
        # evidence sequence and the two terminal rechecks.
        assert counts["read_selection"] == \
            1 + 3 + 1 + 1 + 12 + 2 * len(evidence_calls) + 2
        assert counts["capture"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [SEARCH_OPERATIONS]
        assert len(loads) == 2 + 9 + (
            1 + 2 + 7 * len(exposes) + 2 + 1)
        # The owned pin is closed exactly once and the world stays
        # intact.
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()


def test_route_replaced_bound_end_refuses_before_the_terminal(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The changed bound input - the admission envelope end and the
    recorded policy end both replaced at the staging seam with the
    same later finite value - receives the existing safe generic
    route refusal before the route's own terminal observation: the
    exact server request identity and the original end established at
    entry bind the terminal release, the route's final recheck never
    runs, the record is not latched, and the original clock and
    policy contracts are preserved."""
    fx = search_owner_world
    encoder = fx["encoder"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-route-replaced-end",
        SEARCH_PRINCIPAL, documents)
    end = time.monotonic() + 30.0
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    real_recheck = ppr.PolicyRequestAdmission.recheck
    recheck_calls = []
    phase = {"staged": False}

    def counting_recheck(self, *, deadline_ms):
        recheck_calls.append(
            (id(self), deadline_ms, phase["staged"]))
        return real_recheck(self, deadline_ms=deadline_ms)

    monkeypatch.setattr(ppr.PolicyRequestAdmission, "recheck",
                        counting_recheck)
    captured = {}
    real_admit = pra._admit_online_route_request_fixed_end

    def capture_admit(*args, **kwargs):
        admitted = real_admit(*args, **kwargs)
        captured["admission"] = admitted
        return admitted

    monkeypatch.setattr(pra, "_admit_online_route_request_fixed_end",
                        capture_admit)
    real_stage = psw.stage_search_response_wire

    def stage_then_replace(response, byte_ceiling):
        staged = real_stage(response, byte_ceiling)
        phase["staged"] = True
        # The bounded synthetic replacement: the bound admission
        # envelope end and the recorded policy end both change to
        # the same later finite value after staging.
        later = time.monotonic() + 60.0
        admitted = captured["admission"]
        object.__setattr__(admitted, "end", later)
        object.__setattr__(
            admitted.operation.admission, "_end", later)
        return staged

    monkeypatch.setattr(psw, "stage_search_response_wire",
                        stage_then_replace)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        _scorer_spies(monkeypatch)
        out = _route(fx, _search_doc(), reader, end, composition)
        # The changed bound input uses the existing safe generic
        # route failure: no inferred cause, and zero usable success.
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            500, "route-internal", "internal route failure",
            REQUEST_ID, None)
        # The complete owned work ran to the owner's terminal
        # release, and the genuine exchange is retained on the
        # private socket.
        assert encodes == [QUESTION]
        assert boundaries == BOUNDARIES
        assert dispatch_ends == [end]
        assert len(collaborator.starts) == 1
        wire = collaborator.starts[0].wire
        pair_ids = [pair.pair_id for pair in wire.pairs]
        assert transport.results(OWNER) == {
            REQUEST_ID: {
                "scores": {
                    pair_ids[0]: 0.25,
                    pair_ids[1]: 0.5,
                },
                "queue_seconds": 0.001,
                "compute_seconds": 0.002,
            }}
        assert preps == [None]
        assert evidence_calls
        assert len(exposes) > 0
        # The changed bound input refused before the route's own
        # terminal observation: the complete owned work's genuine
        # rechecks all ran in the owner's phase, the route's final
        # recheck never ran, and the original clock and policy
        # contracts are preserved with the record not latched and no
        # further policy read.
        assert len(recheck_calls) == RECHECKS_OWNER_FULL
        assert all(not staged for _record, _deadline, staged
                   in recheck_calls)
        record = captured["admission"].operation.admission
        assert record._invalid is False
        assert counts["read_selection"] == \
            1 + 3 + 1 + 1 + 12 + 2 * len(evidence_calls) + 1
        assert counts["capture"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [SEARCH_OPERATIONS]
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()

def test_route_post_staging_expiry_refuses_with_504_without_the_terminal_read(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The definite observed crossing of the original end at the
    route's first post-staging clock sample refuses with the
    existing 504 and zero usable success: the one fresh
    remaining-duration sample immediately before the route's one
    final genuine recheck is nonpositive - the original end reached
    at the sample - so the definite observed expiry uses the
    existing definite deadline cause without the terminal read, the
    route's terminal recheck never runs, no policy read follows the
    staged bytes, the record is not latched, and the complete
    owned work and the genuine exchange are retained on the private
    socket."""
    fx = search_owner_world
    encoder = fx["encoder"]
    source = fx["source"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-route-post-expiry",
        SEARCH_PRINCIPAL, documents)
    end = time.monotonic() + 12.0
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    real_recheck = ppr.PolicyRequestAdmission.recheck
    recheck_calls = []
    phase = {"staged": False}
    # The one admitted policy record, captured from the owner's
    # own first recheck: the route's terminal observation never
    # runs in this witness, so the owner's terminal release
    # rechecks observe the same record the terminal release would.
    routed_record = {}

    def counting_recheck(self, *, deadline_ms):
        recheck_calls.append(
            (id(self), deadline_ms, phase["staged"]))
        if "record" not in routed_record:
            routed_record["record"] = self
        return real_recheck(self, deadline_ms=deadline_ms)

    monkeypatch.setattr(ppr.PolicyRequestAdmission, "recheck",
                        counting_recheck)
    real_monotonic = time.monotonic
    clock = {"value": None, "samples": 0}

    def scripted_monotonic():
        # The bounded synthetic clock: the real monotonic time
        # until the seam enables the one scripted value, which the
        # route's post-staging samples read, then the real time.
        value = clock["value"]
        if value is None:
            return real_monotonic()
        clock["samples"] += 1
        if clock["samples"] <= 4:
            return value
        clock["value"] = None
        return real_monotonic()

    monkeypatch.setattr(time, "monotonic", scripted_monotonic)
    real_stage = psw.stage_search_response_wire

    def stage_then_script(response, byte_ceiling):
        # The bounded synthetic post-staging clock: from the seam
        # on, the route's clock samples read the one scripted
        # value; the real staging still runs to its existing
        # outcome.
        staged = real_stage(response, byte_ceiling)
        phase["staged"] = True
        clock["value"] = end
        return staged

    monkeypatch.setattr(psw, "stage_search_response_wire",
                        stage_then_script)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        _scorer_spies(monkeypatch)
        out = _route(fx, _search_doc(), reader, end, composition)
        # The definite observed expiry uses the existing 504, with
        # zero usable success: no route result is released.
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            504, "deadline-exceeded", "deadline exceeded",
            REQUEST_ID, None)
        # The complete owned work ran to the owner's own terminal
        # release, and the genuine exchange is retained on the
        # private socket: the full reader allowance, the executed
        # stage order and the delivered worker result.
        assert encodes == [QUESTION]
        assert boundaries == BOUNDARIES
        assert dispatch_ends == [end]
        assert len(collaborator.starts) == 1
        wire = collaborator.starts[0].wire
        pair_ids = [pair.pair_id for pair in wire.pairs]
        assert transport.results(OWNER) == {
            REQUEST_ID: {
                "scores": {
                    pair_ids[0]: 0.25,
                    pair_ids[1]: 0.5,
                },
                "queue_seconds": 0.001,
                "compute_seconds": 0.002,
            }}
        n_a = len(_hit_spans(source, "a"))
        n_c = len(_hit_spans(source, "c"))
        assert preps == [None]
        assert evidence_calls
        assert len(exposes) == n_a + n_c
        # Every genuine recheck of the complete owned work ran in
        # the owner's phase - the guarded pin start's three
        # reobservations, the six kernel boundaries and the
        # released evidence sequence, the owner's own terminal
        # release recheck last - and the nonpositive one fresh
        # remaining-duration sample after the staged and validated
        # complete result refused the definite observed crossing,
        # so the route's one final recheck never ran: zero
        # terminal reads, no policy read followed the staged
        # bytes, and the record is not latched.
        assert len(recheck_calls) == RECHECKS_OWNER_FULL
        post_stage = [call for call in recheck_calls if call[2]]
        assert len(post_stage) == 0
        record = routed_record["record"]
        assert record._invalid is False
        assert counts["read_selection"] == \
            1 + 3 + 1 + 1 + 12 + 2 * len(evidence_calls) + 1
        assert counts["capture"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [SEARCH_OPERATIONS]
        assert len(loads) == 2 + 9 + (
            1 + 2 + 7 * len(exposes) + 2 + 1)
        # The owned pin is closed exactly once, the world stays
        # intact and the route authority is preserved.
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()


def test_route_positive_submillisecond_remaining_refuses_generically(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The positive remaining duration below the reader's one
    millisecond floor at the route's first post-staging clock
    sample refuses with the existing safe generic route failure and
    zero usable success: the one fresh remaining-duration sample
    immediately before the route's one final genuine recheck is
    positive but below the floor, so the established ambiguous
    observation refusal holds instead of the definite expiry, the
    route's terminal recheck never runs, no policy read follows the
    staged bytes, the record is not latched, and the complete
    owned work and the genuine exchange are retained on the private
    socket."""
    fx = search_owner_world
    encoder = fx["encoder"]
    source = fx["source"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-route-submilli",
        SEARCH_PRINCIPAL, documents)
    end = time.monotonic() + 12.0
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    real_recheck = ppr.PolicyRequestAdmission.recheck
    recheck_calls = []
    phase = {"staged": False}
    # The one admitted policy record, captured from the owner's
    # own first recheck: the route's terminal observation never
    # runs in this witness, so the owner's terminal release
    # rechecks observe the same record the terminal release would.
    routed_record = {}

    def counting_recheck(self, *, deadline_ms):
        recheck_calls.append(
            (id(self), deadline_ms, phase["staged"]))
        if "record" not in routed_record:
            routed_record["record"] = self
        return real_recheck(self, deadline_ms=deadline_ms)

    monkeypatch.setattr(ppr.PolicyRequestAdmission, "recheck",
                        counting_recheck)
    real_monotonic = time.monotonic
    clock = {"value": None, "samples": 0}

    def scripted_monotonic():
        # The bounded synthetic clock: the real monotonic time
        # until the seam enables the one scripted value, which the
        # route's post-staging samples read, then the real time.
        value = clock["value"]
        if value is None:
            return real_monotonic()
        clock["samples"] += 1
        if clock["samples"] <= 4:
            return value
        clock["value"] = None
        return real_monotonic()

    monkeypatch.setattr(time, "monotonic", scripted_monotonic)
    real_stage = psw.stage_search_response_wire

    def stage_then_script(response, byte_ceiling):
        # The bounded synthetic post-staging clock: from the seam
        # on, the route's clock samples read the one scripted
        # value - positive but below the reader's one millisecond
        # floor - and the real staging still runs to its existing
        # outcome.
        staged = real_stage(response, byte_ceiling)
        phase["staged"] = True
        clock["value"] = end - 0.0004
        return staged

    monkeypatch.setattr(psw, "stage_search_response_wire",
                        stage_then_script)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        _scorer_spies(monkeypatch)
        out = _route(fx, _search_doc(), reader, end, composition)
        # The ambiguous observation below the reader floor uses
        # the existing safe generic route failure: no inferred
        # cause, and zero usable success.
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            500, "route-internal", "internal route failure",
            REQUEST_ID, None)
        # The complete owned work ran to the owner's own terminal
        # release, and the genuine exchange is retained on the
        # private socket: the full reader allowance, the executed
        # stage order and the delivered worker result.
        assert encodes == [QUESTION]
        assert boundaries == BOUNDARIES
        assert dispatch_ends == [end]
        assert len(collaborator.starts) == 1
        wire = collaborator.starts[0].wire
        pair_ids = [pair.pair_id for pair in wire.pairs]
        assert transport.results(OWNER) == {
            REQUEST_ID: {
                "scores": {
                    pair_ids[0]: 0.25,
                    pair_ids[1]: 0.5,
                },
                "queue_seconds": 0.001,
                "compute_seconds": 0.002,
            }}
        n_a = len(_hit_spans(source, "a"))
        n_c = len(_hit_spans(source, "c"))
        assert preps == [None]
        assert evidence_calls
        assert len(exposes) == n_a + n_c
        # Every genuine recheck of the complete owned work ran in
        # the owner's phase - the guarded pin start's three
        # reobservations, the six kernel boundaries and the
        # released evidence sequence, the owner's own terminal
        # release recheck last - and the positive sub-millisecond
        # one fresh remaining-duration sample after the staged and
        # validated complete result refused with the established
        # generic observation refusal, so the route's one final
        # recheck never ran: zero terminal reads, no policy read
        # followed the staged bytes, and the record is not latched.
        assert len(recheck_calls) == RECHECKS_OWNER_FULL
        post_stage = [call for call in recheck_calls if call[2]]
        assert len(post_stage) == 0
        record = routed_record["record"]
        assert record._invalid is False
        assert counts["read_selection"] == \
            1 + 3 + 1 + 1 + 12 + 2 * len(evidence_calls) + 1
        assert counts["capture"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [SEARCH_OPERATIONS]
        assert len(loads) == 2 + 9 + (
            1 + 2 + 7 * len(exposes) + 2 + 1)
        # The owned pin is closed exactly once, the world stays
        # intact and the route authority is preserved.
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()


def test_admitted_route_releases_the_exact_staged_output(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The trusted route over the already admitted factory
    envelope releases one private route result with the correct
    server request identity, the fixed safe status and the exact
    staged bytes: the actual factory-produced search admission
    feeds the already admitted call, which witnesses zero raw
    admission inside the call and no additional policy capture
    after the accepted handoff, the authorized hit order with the
    literal original excerpts proven by the independent oracle,
    the preserved measured worker values as the exact
    millisecond products, one bounded terminal current-policy
    observation after the staged bytes are complete, and the
    staged bytes byte-identical against the independent
    re-derivation through the reviewed owner and wire."""
    fx = search_owner_world
    samples = (10_000_000, 17_999_999, 22_999_998) * 2
    stage_samples = _stage_clock(monkeypatch, samples)
    d, root, encoder = fx["d"], fx["root"], fx["encoder"]
    source = fx["source"]
    ordinal_a = _product_ordinal(source, "alpha")
    ordinal_c = _product_ordinal(source, "beta")
    assert sorted((ordinal_a, ordinal_c)) == [0, 1]
    documents = _policy_documents(fx["membership_entries"])
    # One genuine policy cycle the factory admission, the
    # route's work and the terminal release all observe.
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-route-admitted",
        SEARCH_PRINCIPAL, documents)
    end = time.monotonic() + 30.0
    # The actual factory-produced search admission the already
    # admitted route consumes: the admission's own genuine policy
    # cycle is the only admission work of the witness.
    admission = _route_admission(
        _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
    assert type(admission) is pra.OnlineRouteAdmission
    assert admission.request_id == REQUEST_ID
    assert admission.route is rob.OnlineRoute.SEARCH
    assert admission.request.question == QUESTION
    assert admission.request.limit == 5
    assert admission.end == end
    assert admission.operation.required_operations == SEARCH_OPERATIONS
    record = admission.operation.admission
    assert type(record) is ppr.PolicyRequestAdmission
    assert record.principal_id == "so-search"
    assert record.operations == SEARCH_OPERATIONS
    assert record._end == end
    assert record._invalid is False
    assert counts == {
        "capture": 1,
        "read_selection": 1,
        "admit": 1,
        "match": 1,
        "match_operations": [SEARCH_OPERATIONS],
    }
    # The bounded witness that no raw admission occurs inside the
    # already admitted call and no policy recheck escapes the
    # genuine owner work and the one bounded terminal
    # current-policy observation.
    admission_calls = []
    real_admit = pra._admit_online_route_request_fixed_end

    def counting_admit(*args, **kwargs):
        admission_calls.append(1)
        return real_admit(*args, **kwargs)

    monkeypatch.setattr(pra, "_admit_online_route_request_fixed_end",
                        counting_admit)
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    real_recheck = ppr.PolicyRequestAdmission.recheck
    recheck_calls = []
    phase = {"staged": False}

    def counting_recheck(self, *, deadline_ms):
        recheck_calls.append(
            (id(self), deadline_ms, phase["staged"]))
        return real_recheck(self, deadline_ms=deadline_ms)

    monkeypatch.setattr(ppr.PolicyRequestAdmission, "recheck",
                        counting_recheck)
    real_stage = psw.stage_search_response_wire

    def stage_then_mark(response, byte_ceiling):
        staged = real_stage(response, byte_ceiling)
        phase["staged"] = True
        return staged

    monkeypatch.setattr(psw, "stage_search_response_wire",
                        stage_then_mark)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        spies = _scorer_spies(monkeypatch)
        result = _route_admitted(fx, admission, end, composition)
        # The candidate owns one private route result with the
        # correct server request identity and the fixed safe
        # status; the representation stays redacted.
        assert type(result) is psrt.OnlineSearchRouteResult
        assert result.request_id == REQUEST_ID
        assert result.status == psrt.STATUS_SUCCESS
        assert repr(result) == "OnlineSearchRouteResult(<redacted>)"
        assert type(result.payload) is bytes
        assert 1 <= len(result.payload) <= BYTE_CEILING
        # Zero raw admission inside the already admitted call and
        # no additional policy capture after the accepted
        # handoff: the admission's own genuine policy cycle is
        # the only admission work.
        assert admission_calls == []
        # The complete staged document: the exact finite outward
        # field set in its fixed wire order.
        document = json.loads(result.payload)
        assert list(document) == list(TOP_KEYS)
        assert document["request_id"] == REQUEST_ID
        assert document["snapshot_id"] == fx["final1"]
        assert document["status"] == "success"
        assert document["retrieval_mode"] == sor.MODE_RERANKED
        assert document["degraded"] is False
        assert document["degradation_reason"] is None
        # The preserved measured worker values from the reviewed
        # DTO as the exact millisecond products.
        assert document["timings_ms"] == {
            "rerank_queue_ms": 0.001 * 1000.0,
            "rerank_compute_ms": 0.002 * 1000.0,
            "retrieval_ms": 7,
            "reranking_ms": 4,
        }
        assert tuple(document["timings_ms"]) == (
            "rerank_queue_ms", "rerank_compute_ms", "retrieval_ms", "reranking_ms")
        assert document["timings_ms"]["rerank_queue_ms"] == 1.0
        assert document["timings_ms"]["rerank_compute_ms"] == 2.0
        # The exact staged output: the full reader allowance forms
        # the scorer inputs unfiltered, and the typed limit above
        # the two-row stage releases both truthful hits in the
        # executed stage order - the fused scores tie, the
        # canonical ordinal order breaks the tie so the sigma pair
        # is dispatched first, and the deterministic worker score
        # 0.25 times the wire index plus one gives sigma 0.25 and
        # alpha 0.5, so the stage releases alpha first.
        assert encodes == [QUESTION]
        assert spies["matrix"] == [
            [source.rows[0].vector_bytes, source.rows[1].vector_bytes]]
        assert boundaries == BOUNDARIES
        assert dispatch_ends == [end]
        assert len(collaborator.starts) == 1
        wire = collaborator.starts[0].wire
        assert [pair.query for pair in wire.pairs] == [QUESTION, QUESTION]
        pair_ids = [pair.pair_id for pair in wire.pairs]
        assert transport.results(OWNER) == {
            REQUEST_ID: {
                "scores": {
                    pair_ids[0]: 0.25,
                    pair_ids[1]: 0.5,
                },
                "queue_seconds": 0.001,
                "compute_seconds": 0.002,
            }}
        hits = document["hits"]
        assert len(hits) == 2
        for hit in hits:
            assert list(hit) == list(HIT_KEYS)
        hit_a, hit_c = hits
        assert hit_a["document_id"] == "a"
        assert hit_c["document_id"] == "c"
        assert hit_a["title"] == "Alpha Product"
        assert hit_c["title"] == "Sigma Product"
        assert (hit_a["rerank_score"], hit_c["rerank_score"]) == (
            0.5, 0.25)
        assert hit_a["fused_score"] == hit_c["fused_score"] == \
            1.0 / 61 + 1.0 / 62
        assert hit_a["dense_score"] == hit_c["dense_score"] > 0
        assert hit_a["lexical_score"] > hit_c["lexical_score"] > 0
        # The literal original excerpts proven by the independent
        # oracle over the retained original provenance, in
        # original fragment order, from the staged bytes
        # themselves.
        _assert_public_oracle(d, source, _hit_from_json(hit_a), "a")
        _assert_public_oracle(d, source, _hit_from_json(hit_c), "c")
        n_a = len(hit_a["source_spans"])
        n_c = len(hit_c["source_spans"])
        assert n_c == n_a and 0 < n_c < 12
        # The search-only evidence provider was prepared once
        # with no nominal restriction for the full reader
        # allowance, and served the exact per-source sequence in
        # stage order, alpha first.
        assert preps == [None]
        key_a = _source_key(source.rows[ordinal_a])
        key_c = _source_key(source.rows[ordinal_c])

        def tri(key):
            return [("before_read", key), ("before_read", key),
                    ("before_return", key)]

        assert evidence_calls == (
            [("before_read", key_a)]
            + [entry for _ in range(n_a) for entry in tri(key_a)]
            + [("before_read", key_c)]
            + [entry for _ in range(n_c) for entry in tri(key_c)]
            + [("before_return", key_a), ("before_return", key_c)])
        assert len(exposes) == n_a + n_c
        # One bounded terminal current-policy observation after
        # the staged bytes are complete: the complete owned
        # work's genuine rechecks all ran in the owner's phase,
        # and the route's one final recheck is the only recheck
        # after staging, with no new capture, admit or match.
        assert len(recheck_calls) == RECHECKS_ROUTE_FULL
        assert sum(staged for _record, _deadline, staged
                   in recheck_calls) == 1
        assert counts["read_selection"] == \
            1 + 3 + 1 + 1 + 12 + 2 * len(evidence_calls) + 2
        assert counts["capture"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [SEARCH_OPERATIONS]
        assert record._invalid is False
        # The genuine guarded full-load sequence: the one guarded
        # pin start (two full loads), the kernel's held
        # revalidations and catalog materialization, and the
        # projection's held revalidations and catalog
        # materialization, each through the existing exact
        # enriched directory reader.
        assert len(loads) == 2 + 9 + (
            1 + 2 + 7 * len(exposes) + len(hits) + 1)
        # The owned pin is closed exactly once and the route
        # authority is preserved (not latched): the record is not
        # latched by the ordinary terminal observation.
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
        # The independent re-derivation through the reviewed
        # owner and wire over the same intact world releases
        # byte-identical staged bytes: the already admitted route
        # released the complete wire document of the authorized
        # result and nothing beyond it.
        terminal_count = len(recheck_calls)
        rerun_root, rerun_payload, rerun_reader, rerun_counts = \
            _policy_world(
                tmp_path, monkeypatch, "policy-route-admitted-rerun",
                SEARCH_PRINCIPAL, documents)
        rerun_end = time.monotonic() + 30.0
        rerun_admission = _route_admission(
            _search_doc(), rerun_reader, rob.OnlineRoute.SEARCH,
            rerun_end)
        rerun_tdir = tmp_path / "private-rerun"
        rerun_tdir.mkdir(mode=0o700)
        (troot2, collaborator2, transport2, client2,
         composition2) = _transport_setup(
            rerun_tdir, definition, runtime)
        try:
            _scorer_spies(monkeypatch)
            response = poso._execute_admitted_online_search_owner(
                rerun_admission,
                d["store"],
                d["derived"],
                str(root),
                encoder,
                composition=composition2,
                expected_snapshot_id=fx["final1"],
                expected_generation=1,
                owners=_owners(d),
                grants=GRANTS_OK,
                restrictions=None,
                template_id=TEMPLATE_ID,
                policy=POLICY,
                policy_observation=lambda: POLICY,
                default_result_count=4,
                max_result_count=MAX_RESULT_COUNT,
            )
            assert type(response) is sor.SearchResponse
            rerun_staged = psw.stage_search_response_wire(
                response, BYTE_CEILING)
            assert type(rerun_staged) is psw.SearchWireStaged
            assert rerun_staged.payload == result.payload
            assert stage_samples == list(samples)
        finally:
            client2.close()
            transport2.close()
        # The re-derivation's complete owned work ran its own
        # genuine rechecks under the same selected publication
        # and no recheck of the already admitted route escaped.
        assert len(recheck_calls) == terminal_count + RECHECKS_OWNER_FULL
    finally:
        client.close()
        transport.close()


@pytest.mark.parametrize("case", [
    "route", "request-id", "end", "request", "operation",
    "expired-end", "malformed-end",
])
def test_admitted_route_wrong_or_incomplete_binding_refuses_fixed(
        search_owner_world, tmp_path, monkeypatch,  # noqa: F811
        case):
    """The wrong or incomplete nominal binding of the already
    admitted route keeps the existing safe fixed refusal before
    any model work: the answer route, the mismatched trusted
    request identity or original end and the missing nominal
    request or operation each keep the one bounded generic 500
    row, the definite observed expiry keeps the existing 504 and
    the malformed end keeps the established generic 500 row -
    zero raw admission inside the already admitted call, no
    additional policy capture, no pin, no kernel boundary, no
    encoding, no scoring, no dispatch, no transport work and no
    original read anywhere."""
    fx = search_owner_world
    encoder = fx["encoder"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-route-admitted-neg-" + case,
        SEARCH_PRINCIPAL, documents)
    end = time.monotonic() + 30.0
    # The actual factory-produced search admission over the
    # genuine policy cycle: the admission's own work is the only
    # admission work of the witness.
    admission = _route_admission(
        _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
    baseline = dict(counts)
    assert baseline["capture"] == 1
    assert baseline["read_selection"] == 1
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    recheck_calls = []
    real_recheck = ppr.PolicyRequestAdmission.recheck

    def counting_recheck(self, *, deadline_ms):
        recheck_calls.append(1)
        return real_recheck(self, deadline_ms=deadline_ms)

    monkeypatch.setattr(ppr.PolicyRequestAdmission, "recheck",
                        counting_recheck)
    admission_calls = []
    real_admit = pra._admit_online_route_request_fixed_end

    def counting_admit(*args, **kwargs):
        admission_calls.append(1)
        return real_admit(*args, **kwargs)

    monkeypatch.setattr(pra, "_admit_online_route_request_fixed_end",
                        counting_admit)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        if case == "route":
            # The bounded synthetic answer-route binding.
            bound = dataclasses.replace(
                admission, route=rob.OnlineRoute.ANSWER)
            out = _route_admitted(fx, bound, end, composition)
        elif case == "request-id":
            # The bounded synthetic foreign request identity.
            bound = dataclasses.replace(
                admission, request_id="other-request-identity")
            out = _route_admitted(fx, bound, end, composition)
        elif case == "end":
            # The bounded synthetic foreign original end.
            bound = dataclasses.replace(admission, end=end + 0.5)
            out = _route_admitted(fx, bound, end, composition)
        elif case in {"request", "operation"}:
            # The bounded synthetic missing nominal field.
            bound = admission
            object.__delattr__(bound, case)
            out = _route_admitted(fx, bound, end, composition)
        else:
            out = _route_admitted(
                fx, admission,
                (time.monotonic() - 1.0
                 if case == "expired-end" else 30),
                composition)
        # The existing safe fixed refusal, the existing 504 or
        # the established generic 500 row: zero usable success.
        assert type(out) is not psrt.OnlineSearchRouteResult
        if case == "expired-end":
            assert out == prw.RouteRefusalWire(
                504, "deadline-exceeded", "deadline exceeded",
                REQUEST_ID, None)
        else:
            assert out == prw.RouteRefusalWire(
                500, "route-internal", "internal route failure",
                REQUEST_ID, None)
        # Zero raw admission inside the already admitted call and
        # no additional policy capture or model work after the
        # accepted handoff: the admission's own genuine policy
        # cycle is the only policy work anywhere.
        assert admission_calls == []
        assert recheck_calls == []
        assert counts == baseline
        assert boundaries == []
        assert preps == [] and evidence_calls == []
        assert exposes == []
        assert len(loads) == 0
        assert encodes == []
        assert dispatch_ends == []
        assert collaborator.starts == []
        assert transport.results(OWNER) == {}
        assert closes == []
    finally:
        client.close()
        transport.close()


@pytest.mark.parametrize("case", ["request", "route"])
def test_admitted_route_changed_live_binding_after_staging_refuses_fixed(
        search_owner_world, tmp_path, monkeypatch,  # noqa: F811
        case):
    """The live envelope whose exact admitted typed request or
    route changed after the staged bytes are complete keeps the
    existing safe fixed refusal before the terminal policy
    observation: the actual factory-produced search admission
    feeds the already admitted call over the complete owned work
    to the one existing strict staging, the bounded synthetic
    replacement of the nominal typed request or route at the
    staging seam is re-verified with the exact captured request
    and route alongside the existing live operation, policy
    record, identity and end immediately before the terminal
    observation - the existing safe fixed refusal, zero terminal
    rechecks, no policy read after the staged bytes, the record
    not latched - with zero raw admission inside the already
    admitted call and the complete owned work retained on the
    private socket."""
    fx = search_owner_world
    encoder = fx["encoder"]
    source = fx["source"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-route-admitted-bound-" + case,
        SEARCH_PRINCIPAL, documents)
    end = time.monotonic() + 30.0
    admission = _route_admission(
        _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
    assert type(admission) is pra.OnlineRouteAdmission
    record = admission.operation.admission
    assert record._invalid is False
    # The bounded witness that no raw admission occurs inside the
    # already admitted call and no recheck escapes the genuine
    # owner work.
    admission_calls = []
    real_admit = pra._admit_online_route_request_fixed_end

    def counting_admit(*args, **kwargs):
        admission_calls.append(1)
        return real_admit(*args, **kwargs)

    monkeypatch.setattr(pra, "_admit_online_route_request_fixed_end",
                        counting_admit)
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    recheck_calls = []
    phase = {"staged": False}
    real_recheck = ppr.PolicyRequestAdmission.recheck

    def counting_recheck(self, *, deadline_ms):
        recheck_calls.append(
            (id(self), deadline_ms, phase["staged"]))
        return real_recheck(self, deadline_ms=deadline_ms)

    monkeypatch.setattr(ppr.PolicyRequestAdmission, "recheck",
                        counting_recheck)
    staged_reached = []
    real_stage = psw.stage_search_response_wire

    def swap_after_stage(response, byte_ceiling):
        # The bounded synthetic live envelope change at the
        # staging seam: the real staging still runs to its existing
        # outcome, then the nominal typed request or the nominal
        # route is replaced on the admitted envelope.
        staged = real_stage(response, byte_ceiling)
        phase["staged"] = True
        staged_reached.append(1)
        if case == "request":
            object.__setattr__(
                admission, "request",
                dataclasses.replace(
                    admission.request, question="SYN replacement"))
        else:
            object.__setattr__(
                admission, "route", rob.OnlineRoute.ANSWER)
        return staged

    monkeypatch.setattr(psw, "stage_search_response_wire",
                        swap_after_stage)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        _scorer_spies(monkeypatch)
        out = _route_admitted(fx, admission, end, composition)
        # The existing safe fixed refusal, with zero usable
        # success: the changed live envelope binding keeps the one
        # bounded generic 500 row.
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            500, "route-internal", "internal route failure",
            REQUEST_ID, None)
        # The complete owned work ran once to the staged bytes and
        # the genuine exchange is retained on the private socket:
        # the full reader allowance, the executed stage order and
        # the delivered worker result.
        assert staged_reached == [1]
        assert encodes == [QUESTION]
        assert boundaries == BOUNDARIES
        assert dispatch_ends == [end]
        assert len(collaborator.starts) == 1
        wire = collaborator.starts[0].wire
        pair_ids = [pair.pair_id for pair in wire.pairs]
        assert transport.results(OWNER) == {
            REQUEST_ID: {
                "scores": {
                    pair_ids[0]: 0.25,
                    pair_ids[1]: 0.5,
                },
                "queue_seconds": 0.001,
                "compute_seconds": 0.002,
            }}
        n_a = len(_hit_spans(source, "a"))
        n_c = len(_hit_spans(source, "c"))
        assert preps == [None]
        assert evidence_calls
        assert len(exposes) == n_a + n_c
        # Zero raw admission inside the already admitted call: the
        # admission's own genuine policy cycle is the only
        # admission work.
        assert admission_calls == []
        # Zero terminal rechecks: every genuine recheck of the
        # complete owned work ran in the owner's phase before the
        # staged bytes, the changed live envelope binding refused
        # before the route's one final recheck, and no policy read
        # followed the staged bytes.
        assert len(recheck_calls) == RECHECKS_OWNER_FULL
        post_stage = [call for call in recheck_calls if call[2]]
        assert len(post_stage) == 0
        assert counts["read_selection"] == \
            1 + 3 + 1 + 1 + 12 + 2 * len(evidence_calls) + 1
        assert counts["capture"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [SEARCH_OPERATIONS]
        assert record._invalid is False
        assert len(loads) == 2 + 9 + (
            1 + 2 + 7 * len(exposes) + 2 + 1)
        # The owned pin is closed exactly once, the world stays
        # intact and the route authority is preserved (not
        # latched by a terminal observation that never ran).
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()
