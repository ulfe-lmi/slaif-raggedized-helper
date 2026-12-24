"""The typed owner's optional exact product carried through the
existing private fixed-end retained rerank entry (PAR-014-
RETAINED-PRODUCT-QUERY-A).

The bounded internal caller-owned absolute end entry
``raw_snapshot_query._search_retained_rerank_data_fixed_end`` and the
shared internal kernel admit the optional exact product through the
exact strict UTF-8 product bound established by the typed request
owner (the ``private_online_request.MAX_PRODUCT_CHARS`` nonempty
strictly UTF-8-encodable str bound) before the bound-state validation
and any policy, model or catalog work, and carry it unchanged with the
same exact end into the reviewed private product hybrid path
(``raw_hybrid_search._search_enriched_product``) over the same held
catalog; the two hybrid dispatches share the validated ranking
arguments and differ only where the product and catalog binding
require it.  The exported relative ``search_retained_rerank_data``
signature and unfiltered behavior stay exact.  Over the genuine
mixed-product finalized fixture (the admitted original sources of the
dual pipeline carry the distinct verified products alpha and beta; a
third explicitly selected original has no enriched row, so the
retained catalog is exactly the dual's two product rows), the current
policy witnesses, the resident encoder and the private test-owned
socket, each product case on a fresh bounded original end:

- the exact product match composes the exact owning row through the
  reviewed private product hybrid path: under small limits the
  competing other product stays out of both the dense matrix and the
  BM25 index and out of the native candidate pairs, and the selected
  catalog and candidate identity are witnessed from the already held
  source;
- an explicit empty product selection keeps the existing empty
  outcome and starts neither scorer nor the private rerank exchange;
- the readable mixed partition withdrawal refuses at the existing
  conservative decision before scoring, with a valid product
  admitted;
- a bounded deadline or an independently changed current policy
  refuses at the applicable effect before release with the same
  fail-closed behavior;
- a failed product composition refuses and cannot select the
  unfiltered path;
- the fixed end is carried unchanged to the trusted rerank dispatch;
- a direct ordinary relative no-product parity witness keeps the
  existing normal call shape, the established unfiltered query
  identity and the shared lifecycle over the same held catalog;
- a closed pin refuses content-free before any work.

All synthetic and offline: the owned loopback session over the
controlled synthetic worker and the cached synthetic CPU fixture are
the only execution; the resident session loads no model package or
weights.  Bounded pytest in owned scratch: wall 120s, CPU 60s,
address space 1 GiB, one thread.  Baseline NOT_RUN.  DHA NONE.
"""
import hashlib
import json
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_rerank_candidate_projection as projection_test  # noqa: E402
import test_rerank_pair_request as pair_test  # noqa: E402
from test_online_hybrid_product_narrowing import (  # noqa: E402
    _exclusive_token,
    _product_ordinal,
    _products,
    _scorer_spies,
    _terms,
    dual_product,  # noqa: F401
)
from test_rerank_normal_composition import (  # noqa: E402
    _authority_state,
    _transport_setup,
    DEADLINE_MS,
    MODEL_FP,
    OWNER,
    REQUEST_ID,
)

from slaif_raggedized_helper import (  # noqa: E402
    raw_hybrid_search as hybrid,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_query as q,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_local_transport as rlt,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_result_ordering as ordering,
)

DOC = pair_test.DOC
BOUNDARIES = [
    "before_encode",
    "before_encode",
    "before_retrieval",
    "before_pair_exposure",
    "before_dispatch",
    "before_return",
]


def _fixture(d, tmp_path, monkeypatch):
    """One genuine final retained enriched publication of the
    mixed-product dual pipeline under its generation-1 selection,
    held by an actual active pin; the retained catalog is exactly
    the dual's two product rows."""
    # The mixed-product dual pipeline keeps its store under
    # tmp_path/"product"; the retained publication helper writes the
    # third original under tmp_path/"root", the dual fixture's own
    # root, which the product pipeline does not create.
    (tmp_path / "root").mkdir(mode=0o700, exist_ok=True)
    (d, root, encoder, identity, final1, first, owner, held, reached) = (
        projection_test._setup(d, tmp_path, monkeypatch))
    source = catalog.load_retained_enriched_catalog(
        owner, d["store"], d["derived"], str(root), deadline_ms=30000)
    assert type(source) is catalog.EnrichedCatalog
    assert source.snapshot_id == final1
    assert len(source.rows) == 2
    assert sorted(_products(source).values()) == ["alpha", "beta"]
    return dict(d=d, root=root, encoder=encoder, identity=identity,
                final1=final1, first=first, owner=owner, held=held,
                reached=reached, source=source)


def _counted_encode(encoder, encodes, monkeypatch):
    real_encode = encoder.encode_query

    def counted_encode(text):
        value = real_encode(text)
        encodes.append(text)
        return value

    monkeypatch.setattr(encoder, "encode_query", counted_encode)


def _refused_socket(monkeypatch, socket_calls):
    def refused(*args, **kwargs):
        socket_calls.append(1)
        raise AssertionError("per-query private socket activity")

    monkeypatch.setattr(rlt.RerankLocalClient, "rerank", refused)
    monkeypatch.setattr(rlt.RerankLocalClient, "readiness", refused)


def test_product_match_narrows_both_scorer_inputs_and_native_pairs(
        dual_product, tmp_path, monkeypatch):  # noqa: F811
    """The exact product match composes the exact owning row through
    the reviewed private product hybrid path; the competing other
    product stays out of both scorer inputs and the native candidate
    pairs under small limits."""
    fx = _fixture(dual_product, tmp_path, monkeypatch)
    d, root, encoder = fx["d"], fx["root"], fx["encoder"]
    owner, held, reached, source = (
        fx["owner"], fx["held"], fx["reached"], fx["source"])
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            end = time.monotonic() + 10.0
            product = "alpha"
            sel = _product_ordinal(source, product)
            text = _exclusive_token(source, sel)
            spies = _scorer_spies(monkeypatch)
            provider = projection_test._provider(
                [projection_test._authority()])
            result = q._search_retained_rerank_data_fixed_end(
                d["store"], d["derived"], str(root), owner, encoder, text,
                provider, end=end, dense_k=1, lexical_k=1,
                partition_cap=1, k=1, pair_cap=2,
                product=product, composition=composition)
            assert type(result) is q.RetainedRerankCompositionResult
            # The one owned end keeps the full shared lifecycle
            # boundary sequence on the product path.
            assert provider.boundaries == BOUNDARIES
            query = result.query
            # The selected catalog identity is witnessed from the
            # already held source.
            assert query.snapshot_id == fx["final1"]
            assert query.hybrid.snapshot_id == fx["final1"]
            assert query.hybrid.catalog_id == source.catalog_id
            assert (query.hybrid.dense.catalog_id
                    == query.hybrid.lexical.catalog_id == source.catalog_id)
            assert query.hybrid.query_text_sha256 == hashlib.sha256(
                text.encode("utf-8")).hexdigest()
            # Only the selected row: the competing product never
            # enters the dense matrix or the BM25 index.
            assert spies["matrix"] == [[source.rows[sel].vector_bytes]]
            assert spies["index"] == [[_terms(source, sel)]]
            assert len(spies["score"]) == 1
            h = query.hybrid
            assert [hit.ordinal for hit in h.dense.hits] == [sel]
            assert [hit.ordinal for hit in h.lexical.hits] == [sel]
            assert (h.dense.eligible, h.dense.selected, h.dense.returned) == (1, 1, 1)
            assert (h.lexical.eligible, h.lexical.matching,
                    h.lexical.selected, h.lexical.returned) == (1, 1, 1, 1)
            hits = h.fusion.hits
            assert len(hits) == 1
            hit = hits[0]
            assert (hit.ordinal, hit.dense_rank, hit.lexical_rank,
                    hit.rank) == (sel, 1, 1, 1)
            # The candidate identity is witnessed from the already
            # held source row.
            assert hit.scope_bytes == source.rows[sel].scope_bytes
            assert hit.original_chunk_bytes == source.rows[sel].chunk_bytes
            # The bounded stage result over the real private socket:
            # only the selected product's row is exposed as the
            # native candidate pair.
            assert type(result.stage) is ordering.OrderedRerankResult
            stage = result.stage
            assert stage.kind == ordering.KIND_RERANKED
            assert [(row.hit.ordinal, row.rerank_score)
                    for row in stage.hits] == [(sel, 0.25)]
            assert stage.model_fingerprint == MODEL_FP
            assert (stage.queue_seconds, stage.compute_seconds) == (0.001, 0.002)
            assert len(collaborator.starts) == 1
            wire = collaborator.starts[0].wire
            assert [pair.query for pair in wire.pairs] == [text]
            assert (wire.pairs[0].passage.encode("utf-8")
                    == source.rows[sel].rendered_bytes)
            assert transport.results(OWNER) == {
                REQUEST_ID: {
                    "scores": {wire.pairs[0].pair_id: 0.25},
                    "queue_seconds": 0.001,
                    "compute_seconds": 0.002,
                }}
            # The held pin stays intact through the private effects.
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_explicit_empty_product_selection_keeps_the_empty_outcome(
        dual_product, tmp_path, monkeypatch):  # noqa: F811
    """An explicit empty product selection keeps the existing empty
    outcome and starts neither scorer nor the private rerank
    exchange."""
    fx = _fixture(dual_product, tmp_path, monkeypatch)
    d, root, encoder = fx["d"], fx["root"], fx["encoder"]
    owner, held, reached, source = (
        fx["owner"], fx["held"], fx["reached"], fx["source"])
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            end = time.monotonic() + 10.0
            socket_calls = []
            _refused_socket(monkeypatch, socket_calls)
            spies = _scorer_spies(monkeypatch)
            provider = projection_test._provider(
                [projection_test._authority()])
            result = q._search_retained_rerank_data_fixed_end(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider, end=end, dense_k=1, lexical_k=1,
                partition_cap=1, k=1, pair_cap=2,
                product="gamma", composition=composition)
            assert type(result) is q.RetainedRerankCompositionResult
            # The distinct empty interaction: the stage result is
            # absent.
            assert result.stage is None
            # No scoring at all: no dense matrix, no BM25 index or
            # scorer.
            assert spies["matrix"] == [] and spies["index"] == []
            assert spies["score"] == []
            h = result.query.hybrid
            assert h.fusion.hits == ()
            assert (h.dense.eligible, h.dense.selected,
                    h.dense.returned) == (0, 0, 0)
            assert h.dense.allowed_partition_counts == ()
            assert (h.lexical.eligible, h.lexical.matching,
                    h.lexical.selected, h.lexical.returned) == (0, 0, 0, 0)
            assert h.lexical.partitions == ()
            fr = h.fusion
            assert (fr.dense_input_rows, fr.lexical_input_rows,
                    fr.unique_candidates, fr.overlap_candidates,
                    fr.returned) == (0, 0, 0, 0, 0)
            assert not fr.global_cap_applied
            assert (fr.dense_status, fr.lexical_status, fr.degraded) == (
                "COMPLETE", "COMPLETE", False)
            assert h.catalog_id == source.catalog_id
            # The private rerank exchange never started.
            assert socket_calls == []
            assert collaborator.starts == []
            assert transport.live_operations() == ()
            assert transport.results(OWNER) == {}
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_withdrawn_readable_mixed_partition_refuses_before_scoring(
        dual_product, tmp_path, monkeypatch):  # noqa: F811
    """The readable mixed partition withdrawal refuses at the
    existing conservative decision before scoring, with a valid
    product admitted."""
    fx = _fixture(dual_product, tmp_path, monkeypatch)
    d, root, encoder = fx["d"], fx["root"], fx["encoder"]
    owner, held, reached, source = (
        fx["owner"], fx["held"], fx["reached"], fx["source"])
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            # Both product rows share the one readable partition.
            for row in source.rows:
                assert json.loads(
                    row.declaration_bytes)["partition_id"] == d["partition"]
            end = time.monotonic() + 10.0
            encodes = []
            _counted_encode(encoder, encodes, monkeypatch)
            spies = _scorer_spies(monkeypatch)
            provider = projection_test._provider(
                [projection_test._authority(unavailable=(d["partition"],))])
            with pytest.raises(q.ScopeUnavailableError) as error:
                q._search_retained_rerank_data_fixed_end(
                    d["store"], d["derived"], str(root), owner, encoder,
                    DOC, provider, end=end, dense_k=1, lexical_k=1,
                    partition_cap=1, k=1, pair_cap=2,
                    product="alpha", composition=composition)
            assert str(error.value) == "query scope unavailable"
            # The conservative decision precedes scoring: the first
            # policy boundary is observed, no encoding, no matrix,
            # no index, no dispatch and no socket activity.
            assert provider.boundaries == ["before_encode"]
            assert encodes == []
            assert spies["matrix"] == [] and spies["index"] == []
            assert spies["score"] == []
            assert collaborator.starts == []
            assert transport.results(OWNER) == {}
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_bounded_time_and_policy_change_before_release(
        dual_product, tmp_path, monkeypatch):  # noqa: F811
    """A bounded deadline or an independently changed current policy
    refuses at the applicable effect before release, with the same
    fail-closed behavior, each case on a fresh bounded original
    end."""
    fx = _fixture(dual_product, tmp_path, monkeypatch)
    d, root, encoder = fx["d"], fx["root"], fx["encoder"]
    owner, held, reached, _source = (
        fx["owner"], fx["held"], fx["reached"], fx["source"])
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            # The 1 ms bounded end is spent before scoring or any
            # private socket work on the product path.
            end = time.monotonic() + 0.001
            provider = projection_test._provider(
                [projection_test._authority()])
            with pytest.raises(q.PinnedQueryError) as error:
                q._search_retained_rerank_data_fixed_end(
                    d["store"], d["derived"], str(root), owner, encoder,
                    DOC, provider, end=end, dense_k=1, lexical_k=1,
                    partition_cap=1, k=1, pair_cap=2,
                    product="alpha", composition=composition)
            assert str(error.value) == "pinned query refused"
            # The bounded end can be spent at the first deadline
            # observation before any policy boundary.
            assert provider.boundaries in (
                [],
                ["before_encode"],
                ["before_encode", "before_encode"],
            )
            assert collaborator.starts == []
            assert transport.results(OWNER) == {}
            assert owner.check() == held
            # The same current policy holds through exposure and
            # dispatch and changes at the release boundary: the
            # actual exchange happened before the release refusal.
            end = time.monotonic() + 10.0
            provider2 = projection_test._provider(_authority_state(
                projection_test.EPOCH, projection_test.EPOCH,
                projection_test.EPOCH, projection_test.EPOCH,
                projection_test.EPOCH, projection_test.EPOCH_OTHER))
            with pytest.raises(q.PinnedQueryError) as error:
                q._search_retained_rerank_data_fixed_end(
                    d["store"], d["derived"], str(root), owner, encoder,
                    DOC, provider2, end=end, dense_k=1, lexical_k=1,
                    partition_cap=1, k=1, pair_cap=2,
                    product="alpha", composition=composition)
            assert str(error.value) == "pinned query refused"
            assert provider2.boundaries == BOUNDARIES
            assert len(collaborator.starts) == 1
            pid = collaborator.starts[0].wire.pairs[0].pair_id
            assert transport.results(OWNER) == {
                REQUEST_ID: {
                    "scores": {pid: 0.25},
                    "queue_seconds": 0.001,
                    "compute_seconds": 0.002,
                }}
            assert owner.state == "ACTIVE"
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_no_product_keeps_the_established_identity_and_shared_lifecycle(
        dual_product, tmp_path, monkeypatch):  # noqa: F811
    """A direct ordinary relative no-product parity witness: the
    exported relative entry keeps the existing normal call shape, the
    established unfiltered query identity and the shared lifecycle
    over the same held catalog."""
    fx = _fixture(dual_product, tmp_path, monkeypatch)
    d, root, encoder = fx["d"], fx["root"], fx["encoder"]
    owner, held, reached, source = (
        fx["owner"], fx["held"], fx["reached"], fx["source"])
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            spies = _scorer_spies(monkeypatch)
            provider = projection_test._provider(
                [projection_test._authority()])
            result = q.search_retained_rerank_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider, dense_k=1, lexical_k=1,
                deadline_ms=DEADLINE_MS, pair_cap=2,
                composition=composition)
            assert type(result) is q.RetainedRerankCompositionResult
            assert provider.boundaries == BOUNDARIES
            # The full reader allowance: both product rows form the
            # scorer inputs unfiltered.
            assert spies["matrix"] == [
                [source.rows[0].vector_bytes, source.rows[1].vector_bytes]]
            assert spies["index"] == [
                [_terms(source, 0), _terms(source, 1)]]
            # The established unfiltered identity: the ordinary
            # retained entry returns the same query evidence with
            # the same hybrid query identity.
            provider2 = projection_test._provider(
                [projection_test._authority()])
            ordinary = q.search_retained_enriched_data(
                d["store"], d["derived"], str(root), owner, encoder, DOC,
                provider2, dense_k=1, lexical_k=1)
            assert ordinary == result.query
            assert (result.query.hybrid.query_id
                    == ordinary.hybrid.query_id)
            assert type(result.stage) is ordering.OrderedRerankResult
            kernel_hits = result.query.hybrid.fusion.hits
            assert len(kernel_hits) == 1
            assert [(row.hit.ordinal, row.rerank_score)
                    for row in result.stage.hits] == [
                        (kernel_hits[0].ordinal, 0.25)]
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_failed_product_composition_refuses_without_the_unfiltered_path(
        dual_product, tmp_path, monkeypatch):  # noqa: F811
    """The exact strict UTF-8 product bound refuses a malformed
    product before any work, and a failed product composition refuses
    without selecting the unfiltered path, each case on a fresh
    bounded original end."""
    fx = _fixture(dual_product, tmp_path, monkeypatch)
    d, root, encoder = fx["d"], fx["root"], fx["encoder"]
    owner, held, reached, _source = (
        fx["owner"], fx["held"], fx["reached"], fx["source"])
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            unfiltered = []

            def unfiltered_raiser(*args, **kwargs):
                unfiltered.append(1)
                raise AssertionError("unfiltered path selected")

            monkeypatch.setattr(hybrid, "search_enriched",
                                unfiltered_raiser)
            encodes = []
            _counted_encode(encoder, encodes, monkeypatch)
            # The typed request owner's exact strict UTF-8 bound:
            # nonempty str within MAX_PRODUCT_CHARS, strictly
            # UTF-8 encodable.
            for malformed in ("x" * 257, "", 123, b"alpha", "\ud800"):
                end = time.monotonic() + 10.0
                provider = projection_test._provider(
                    [projection_test._authority()])
                with pytest.raises(q.PinnedQueryError) as error:
                    q._search_retained_rerank_data_fixed_end(
                        d["store"], d["derived"], str(root), owner,
                        encoder, DOC, provider, end=end, dense_k=1,
                        lexical_k=1, pair_cap=2,
                        product=malformed, composition=composition)
                assert str(error.value) == "pinned query refused"
                assert provider.boundaries == []
            assert encodes == []
            # A failed product composition under a fresh bounded
            # end likewise refuses: the kernel reaches the private
            # product hybrid path and the refusal stays there.
            def product_raiser(*args, **kwargs):
                raise hybrid.HybridSearchError(
                    "hybrid enriched product search refused")

            monkeypatch.setattr(hybrid, "_search_enriched_product",
                                product_raiser)
            end = time.monotonic() + 10.0
            provider2 = projection_test._provider(
                [projection_test._authority()])
            with pytest.raises(q.PinnedQueryError) as error:
                q._search_retained_rerank_data_fixed_end(
                    d["store"], d["derived"], str(root), owner, encoder,
                    DOC, provider2, end=end, dense_k=1, lexical_k=1,
                    partition_cap=1, k=1, pair_cap=2,
                    product="alpha", composition=composition)
            assert str(error.value) == "pinned query refused"
            assert provider2.boundaries == [
                "before_encode",
                "before_encode",
                "before_retrieval",
            ]
            assert encodes == [DOC]
            # In neither case is the unfiltered path selected, no
            # socket activity occurs and the held pin is intact.
            assert unfiltered == []
            assert collaborator.starts == []
            assert transport.results(OWNER) == {}
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_fixed_end_carries_product_through_the_same_owned_end(
        dual_product, tmp_path, monkeypatch):  # noqa: F811
    """The fixed-end entry admits the product before the bound-state
    validation and carries the same exact end unchanged to the
    trusted rerank dispatch."""
    fx = _fixture(dual_product, tmp_path, monkeypatch)
    d, root, encoder = fx["d"], fx["root"], fx["encoder"]
    owner, held, reached, source = (
        fx["owner"], fx["held"], fx["reached"], fx["source"])
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            end = time.monotonic() + 10.0
            dispatch_ends = []
            real_rerank = rlt.RerankLocalClient.rerank

            def recording_rerank(self, request, operation_end=None):
                dispatch_ends.append(operation_end)
                return real_rerank(self, request, operation_end)

            monkeypatch.setattr(rlt.RerankLocalClient, "rerank",
                                recording_rerank)
            spies = _scorer_spies(monkeypatch)
            product = "alpha"
            sel = _product_ordinal(source, product)
            provider = projection_test._provider(
                [projection_test._authority()])
            result = q._search_retained_rerank_data_fixed_end(
                d["store"], d["derived"], str(root), owner, encoder,
                _exclusive_token(source, sel),
                provider, end=end, dense_k=1, lexical_k=1,
                partition_cap=1, k=1, pair_cap=2, product=product,
                composition=composition)
            # The unchanged exact end reaches the trusted rerank
            # dispatch, with no relative reset.
            assert dispatch_ends == [end]
            assert type(result) is q.RetainedRerankCompositionResult
            assert provider.boundaries == BOUNDARIES
            assert type(result.stage) is ordering.OrderedRerankResult
            assert [(row.hit.ordinal, row.rerank_score)
                    for row in result.stage.hits] == [(sel, 0.25)]
            assert spies["matrix"] == [[source.rows[sel].vector_bytes]]
            assert spies["index"] == [[_terms(source, sel)]]
            assert result.query.hybrid.catalog_id == source.catalog_id
            assert len(collaborator.starts) == 1
            pid = collaborator.starts[0].wire.pairs[0].pair_id
            assert transport.results(OWNER) == {
                REQUEST_ID: {
                    "scores": {pid: 0.25},
                    "queue_seconds": 0.001,
                    "compute_seconds": 0.002,
                }}
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_closed_pin_refuses_before_any_work(
        dual_product, tmp_path, monkeypatch):  # noqa: F811
    """A closed pin refuses content-free before any work, with a
    valid product supplied under a fresh bounded original end."""
    fx = _fixture(dual_product, tmp_path, monkeypatch)
    d, root, encoder = fx["d"], fx["root"], fx["encoder"]
    owner, _held, reached, _source = (
        fx["owner"], fx["held"], fx["reached"], fx["source"])
    try:
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            end = time.monotonic() + 10.0
            owner.close()
            provider = projection_test._provider(
                [projection_test._authority()])
            with pytest.raises(q.PinnedQueryError) as error:
                q._search_retained_rerank_data_fixed_end(
                    d["store"], d["derived"], str(root), owner, encoder,
                    DOC, provider, end=end, dense_k=1, lexical_k=1,
                    pair_cap=2, product="alpha", composition=composition)
            assert str(error.value) == "pinned query refused"
            # No policy observation, no kernel work and no socket
            # activity.
            assert provider.boundaries == []
            assert collaborator.starts == []
            assert transport.results(OWNER) == {}
            assert not reached
        finally:
            client.close()
            transport.close()
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()
