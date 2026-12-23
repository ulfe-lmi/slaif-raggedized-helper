"""Trusted restricted ordinal selection over the fixed admitted
enriched catalog (PAR-014-ENRICHED-DENSE-SELECTION-A).

The private enriched dense entry consumes a trusted restricted ordinal
selection for the exact existing admitted catalog through the genuine
two-original enriched setup of the retained ranking composition: the
actual staged candidate publishes through the genuine private enriched
entry and the fixed private enriched load materializes the admitted
``EnrichedCatalog`` that the entry under test consumes:

- the genuinely admitted existing enriched fixture demonstrates that
  the winner outside the selection cannot consume a cap and that the
  actual scorer sees only the scoped vectors;
- the explicit empty selection is an empty successful ranking with
  zero score work;
- a mismatched expected canonical catalog ID and every malformed
  ordinal selection refuse content-free with no score work;
- the existing reader allowance still intersects the selection: an
  empty allowance (null grants or the non-matching restriction set)
  leaves an empty successful ranking with zero score work, and the
  matching restriction set leaves the full selection byte-equal to
  the unfiltered enriched ranking;
- the original public raw and enriched call shapes and outcomes for
  every existing caller stay exact.

All synthetic and offline: the owned 127.0.0.1 loopback and the cached
synthetic native fixture are the only execution; the entry under test
starts no worker, dispatches no query and issues no new annotation
transport.  No product-name lookup, partition availability decision,
source exposure, hybrid wiring, cache, model dispatch or public
interface is added.  Baseline NOT_RUN.  DHA NONE.
"""

import dataclasses
import hashlib
import inspect
import json

import numpy as np
import pytest

from test_parent_request_seam_composition import GRANTS_OK  # noqa: E402
from test_enriched_catalog_ranking_composition import (  # noqa: E402
    _identity,
    _unit,
    published as published_catalog,  # noqa: F401
)
from test_owned_enriched_dual_partition_composition import dual  # noqa: E402, F401

from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_dense_search as dense,
)

_SEL_MSG = "dense enriched search refused"


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _selected(ctx, ordinals, **overrides):
    kwargs = dict(_identity(ctx), grants=GRANTS_OK)
    kwargs.update(overrides)
    return dense._search_enriched_selected(
        ctx["source"], ctx["source"].catalog_id, ordinals, _unit(0), **kwargs)


def _win_lose(source, query):
    assert len(source.rows) == 2
    scores = [
        float(np.dot(np.frombuffer(query, dtype="<f4"),
                     np.frombuffer(row.vector_bytes, dtype="<f4")))
        for row in source.rows
    ]
    winner = max(range(len(scores)), key=lambda i: scores[i])
    loser = 1 - winner
    return winner, loser, scores


def _counting_score(monkeypatch):
    calls = []
    real = dense._score

    def counting(matrix, query):
        calls.append(tuple(matrix.shape))
        return real(matrix, query)

    monkeypatch.setattr(dense, "_score", counting)
    return calls


def test_public_call_shapes_stay_exact(published_catalog):  # noqa: F811
    """The original public raw and enriched call shapes stay exact and
    the new entry is a private module-level function only."""
    source = published_catalog["source"]
    params = list(inspect.signature(dense.search_enriched).parameters)
    assert params == [
        "source", "query_payload", "query_space_id",
        "query_definition_fingerprint", "query_policy_id",
        "query_execution_fingerprint", "grants", "restrictions", "k",
        "partition_cap", "deadline_ms"]
    sig = inspect.signature(dense.search_enriched)
    assert sig.parameters["restrictions"].default is None
    assert (sig.parameters["k"].default,
            sig.parameters["partition_cap"].default,
            sig.parameters["deadline_ms"].default) == (60, 60, 120000)
    params = list(inspect.signature(dense.search).parameters)
    assert params[:5] == ["originals", "derived", "store_root",
                          "snapshot_id", "query_payload"]
    # The new private entry: the expected canonical catalog ID and the
    # bounded sorted unique ordinal tuple precede the query payload.
    params = list(inspect.signature(dense._search_enriched_selected).parameters)
    assert params == [
        "source", "expected_catalog_id", "ordinals", "query_payload",
        "query_space_id", "query_definition_fingerprint", "query_policy_id",
        "query_execution_fingerprint", "grants", "restrictions", "k",
        "partition_cap", "deadline_ms"]
    # The original enriched outcome over the whole allowance stays
    # exact for the existing caller.
    result = dense.search_enriched(source, _unit(0), grants=GRANTS_OK,
                                   **_identity(published_catalog))
    assert (result.eligible, result.selected, result.returned) == (2, 2, 2)
    assert [h.ordinal for h in result.hits] in ([0, 1], [1, 0])


def test_winner_outside_selection_cannot_consume_cap(published_catalog, monkeypatch):  # noqa: F811
    """The winner outside the selection cannot consume a cap and the
    actual scorer sees only the scoped vectors."""
    ctx, source = published_catalog, published_catalog["source"]
    query = _unit(0)
    winner, loser, scores = _win_lose(source, query)
    assert scores[winner] == pytest.approx(1.0, abs=1e-6)
    assert scores[loser] == pytest.approx(0.0, abs=1e-6)
    calls = _counting_score(monkeypatch)
    # The tightest partition cap: the unfiltered catalog would spend
    # it on the winner, but the winner is outside the selection.
    result = _selected(ctx, (loser,), partition_cap=1)
    # The actual scorer saw exactly the scoped vectors: one matrix of
    # one row, and never the winner's vector.
    assert calls == [(1, 1024)]
    assert [h.ordinal for h in result.hits] == [loser]
    assert winner not in [h.ordinal for h in result.hits]
    hit = result.hits[0]
    assert hit.rank == 1 and hit.score == pytest.approx(scores[loser], abs=1e-6)
    decl = json.loads(source.rows[loser].declaration_bytes)
    assert (hit.partition_id, hit.chunk_id, hit.revision_id,
            hit.representation_id) == (
        decl["partition_id"], decl["chunk_id"], decl["revision_id"],
        decl["representation_id"])
    assert hit.scope_bytes == source.rows[loser].scope_bytes
    assert hit.original_chunk_bytes == source.rows[loser].chunk_bytes
    # The counts and the caps refer only to the actually ranked
    # selection: the winner outside it consumes nothing.
    assert (result.eligible, result.selected, result.returned) == (1, 1, 1)
    assert [(c.partition_id, c.eligible, c.selected, c.returned)
            for c in result.allowed_partition_counts] == [
        (ctx["partition"], 1, 1, 1)]
    assert not result.partition_cap_applied and not result.global_cap_applied
    # The original catalog and ordinal identities are retained.
    assert result.catalog_id == source.catalog_id
    assert result.snapshot_id == ctx["final_id"]
    assert result.query_payload_sha256 == _sha(query)
    assert (result.query_origin, result.qualification) == (
        "SUPPLIED_UNVERIFIED", "NOT_QUALIFIED")
    assert result.trace is None


def test_full_selection_is_the_unfiltered_ranking(published_catalog, monkeypatch):  # noqa: F811
    """The full ordinal selection under the full reader allowance is
    byte-equal to the original unfiltered enriched ranking."""
    ctx, source = published_catalog, published_catalog["source"]
    query = _unit(0)
    calls = _counting_score(monkeypatch)
    winner, loser, _ = _win_lose(source, query)
    full = tuple(sorted((winner, loser)))
    result = _selected(ctx, full)
    assert calls == [(2, 1024)]
    unfiltered = dense.search_enriched(source, query, grants=GRANTS_OK,
                                       **_identity(ctx))
    assert result == unfiltered
    assert (result.eligible, result.selected, result.returned) == (2, 2, 2)
    assert [(c.partition_id, c.eligible, c.selected, c.returned)
            for c in result.allowed_partition_counts] == [
        (ctx["partition"], 2, 2, 2)]
    assert result.catalog_id == source.catalog_id


def test_explicit_empty_selection_ranks_nothing_with_no_score_work(
        published_catalog, monkeypatch):  # noqa: F811
    """The explicit empty selection is an empty successful ranking and
    no score matrix is ever formed."""
    ctx, source = published_catalog, published_catalog["source"]
    query = _unit(0)
    calls = _counting_score(monkeypatch)
    result = _selected(ctx, ())
    assert calls == []
    assert result.hits == ()
    assert (result.eligible, result.selected, result.returned) == (0, 0, 0)
    assert result.allowed_partition_counts == ()
    assert not result.partition_cap_applied and not result.global_cap_applied
    assert result.catalog_id == source.catalog_id
    assert result.snapshot_id == ctx["final_id"]
    assert result.query_payload_sha256 == _sha(query)
    assert (result.query_origin, result.qualification) == (
        "SUPPLIED_UNVERIFIED", "NOT_QUALIFIED")


def test_mismatched_catalog_refuses_without_score_work(published_catalog, monkeypatch):  # noqa: F811
    """A mismatched expected canonical catalog ID refuses content-free
    with no score work."""
    ctx, source = published_catalog, published_catalog["source"]
    calls = _counting_score(monkeypatch)
    last = source.catalog_id[-1]
    mismatched = source.catalog_id[:-1] + ("0" if last != "0" else "1")
    with pytest.raises(dense.DenseSearchError) as exc:
        dense._search_enriched_selected(
            source, mismatched, (0,), _unit(0),
            **_identity(ctx), grants=GRANTS_OK)
    assert str(exc.value) == _SEL_MSG
    assert calls == []


def test_noncanonical_equal_catalog_id_refuses_without_score_work(
        published_catalog, monkeypatch):  # noqa: F811
    """A noncanonical catalog ID equal on both sides refuses before
    any score matrix is formed, and the admitted canonical ID stays
    the binding identity."""
    ctx, source = published_catalog, published_catalog["source"]
    noncanonical = dataclasses.replace(source,
                                       catalog_id="catalog-not-a-digest")
    calls = _counting_score(monkeypatch)
    with pytest.raises(dense.DenseSearchError) as exc:
        dense._search_enriched_selected(
            noncanonical, "catalog-not-a-digest", (0,), _unit(0),
            **_identity(ctx), grants=GRANTS_OK)
    assert str(exc.value) == _SEL_MSG
    assert calls == []
    # The canonical expected ID against the noncanonical catalog
    # refuses the same way: the binding is the canonical ID itself.
    calls = _counting_score(monkeypatch)
    with pytest.raises(dense.DenseSearchError) as exc:
        dense._search_enriched_selected(
            noncanonical, source.catalog_id, (0,), _unit(0),
            **_identity(ctx), grants=GRANTS_OK)
    assert str(exc.value) == _SEL_MSG
    assert calls == []


@pytest.mark.parametrize(
    "selection",
    [
        pytest.param([0], id="list-selection"),
        pytest.param({0}, id="set-selection"),
        pytest.param(0, id="bare-int"),
        pytest.param((0.0,), id="float-ordinal"),
        pytest.param(("0",), id="str-ordinal"),
        pytest.param((True,), id="bool-ordinal"),
        pytest.param((None,), id="none-ordinal"),
        pytest.param((1, 0), id="unsorted"),
        pytest.param((1, 1), id="duplicate"),
        pytest.param((-1,), id="negative"),
        pytest.param((2,), id="out-of-range"),
        pytest.param((0, 2), id="partial-out-of-range"),
        pytest.param((0, 1, 2), id="trailing-out-of-range"),
    ],
)
def test_malformed_selection_refuses_without_score_work(
        published_catalog, monkeypatch, selection):  # noqa: F811
    """Every malformed ordinal selection refuses content-free before
    any score matrix is formed."""
    ctx = published_catalog
    calls = _counting_score(monkeypatch)
    with pytest.raises(dense.DenseSearchError) as exc:
        _selected(ctx, selection)
    assert str(exc.value) == _SEL_MSG
    assert calls == []


def test_overlength_selection_refuses_without_score_work(
        published_catalog, monkeypatch):  # noqa: F811
    """A selection longer than the bounded catalog row count refuses
    before walking or copying any ordinal entry, with no score work."""
    ctx, source = published_catalog, published_catalog["source"]
    calls = _counting_score(monkeypatch)
    overlength = tuple(range(len(source.rows) + 1))
    with pytest.raises(dense.DenseSearchError) as exc:
        _selected(ctx, overlength)
    assert str(exc.value) == _SEL_MSG
    assert calls == []


def test_deadline_bound_refuses_without_score_work(published_catalog, monkeypatch):  # noqa: F811
    """The whole-request deadline bound stays exact on the new entry."""
    ctx = published_catalog
    calls = _counting_score(monkeypatch)
    with pytest.raises(dense.DenseSearchError):
        _selected(ctx, (0,), deadline_ms=0)
    assert calls == []


def test_clock_crossed_during_selected_admission_refuses_before_scoring(
        published_catalog, monkeypatch):  # noqa: F811
    """The selection preflight is charged to the one rank deadline: a
    clock that crosses the deadline during the selected admission
    refuses before any score matrix is formed."""
    ctx = published_catalog
    deadline_ms = 5000
    clock = {"now": 100.0}
    monkeypatch.setattr(dense.time, "monotonic", lambda: clock["now"])
    calls = _counting_score(monkeypatch)
    real_core = dense._admitted_enriched_core

    def crossing_core(source):
        admitted = real_core(source)
        clock["now"] += deadline_ms / 1000 + 1.0
        return admitted

    monkeypatch.setattr(dense, "_admitted_enriched_core", crossing_core)
    with pytest.raises(dense.DenseSearchError) as exc:
        _selected(ctx, (0, 1), deadline_ms=deadline_ms)
    assert str(exc.value) == _SEL_MSG
    assert calls == []


def test_reader_allowance_still_intersects(published_catalog, monkeypatch):  # noqa: F811
    """The existing reader allowance still intersects the selection:
    an empty allowance leaves an empty successful ranking with zero
    score work, and the matching restriction set leaves the full
    selection byte-equal to the unfiltered enriched ranking."""
    ctx, source = published_catalog, published_catalog["source"]
    query = _unit(0)
    # Null grants: the existing allowance is empty, so the intersection
    # is empty even though the selection covers the whole catalog.
    calls = _counting_score(monkeypatch)
    null = _selected(ctx, (0, 1), grants=None)
    assert calls == []
    assert null.hits == ()
    assert (null.eligible, null.selected, null.returned) == (0, 0, 0)
    assert null.allowed_partition_counts == ()
    assert null.catalog_id == source.catalog_id
    # The non-matching restriction set admits nothing of the catalog.
    narrowed = p.Restrictions(schema_version=1, corpora=("ctx",),
                              versions=("2",))
    calls = _counting_score(monkeypatch)
    none = _selected(ctx, (0, 1), restrictions=narrowed)
    assert calls == []
    assert none.hits == ()
    assert (none.eligible, none.selected, none.returned) == (0, 0, 0)
    assert none.allowed_partition_counts == ()
    # The matching restriction set admits everything the full allowance
    # admits, so the intersection is the whole selection and the
    # ranking is byte-equal to the unfiltered enriched ranking.
    matching = p.Restrictions(schema_version=1, corpora=("ctx",),
                              versions=("1",))
    calls = _counting_score(monkeypatch)
    kept = _selected(ctx, (0, 1), restrictions=matching)
    assert calls == [(2, 1024)]
    unfiltered = dense.search_enriched(source, query, grants=GRANTS_OK,
                                       restrictions=matching, **_identity(ctx))
    assert kept == unfiltered
    assert (kept.eligible, kept.selected, kept.returned) == (2, 2, 2)
