"""Private enriched lexical entry over a trusted restricted ordinal
selection (PAR-014-ENRICHED-LEXICAL-SELECTION-A).

``raw_lexical_search._search_enriched_selected`` ranks a bounded
sorted unique tuple of exact integer ordinals over the exact existing
admitted enriched catalog, bound by the caller's expected canonical
sha256 catalog ID; the caller has already established the requested
product and the current policy.  Over the same genuine two-original
published catalog as
``test_enriched_catalog_ranking_composition`` (the actual staged
builder candidate published through ``publish_enriched_directory``
and materialized through the fixed private enriched load, with the
real bm25s lucene scorer):

- the rank operation's one deadline is established before the
  selection is validated, observed after the catalog identity
  preflight and before the selection work, and expiry - real or a
  bounded clock crossing - refuses content-free before any scoring;
- unselected winner material never enters the BM25 index or scorer
  and cannot take a candidate slot (the shared ``_index``/``_score``
  seams record exactly the selected token rows);
- an explicit empty selection is accepted, yields no rows and
  prevents scoring;
- a mismatched selected catalog, a noncanonical identity, a
  non-enriched catalog type and invalid, unsorted, duplicate or
  overlength ordinals each refuse content-free with no scoring;
- the existing reader allowance intersects the selection before any
  token row enters the index or scorer: a narrowed genuine
  restriction and null grants yield the zero-eligible empty
  ranking, and the counts refer to the real selected allowed rows;
- a genuine full selection is byte-equal to the unfiltered
  ``search_enriched`` entry, whose legacy ranking witnesses stay
  preserved in their own module, and both entries share the one
  enriched rank path for the analyzer, eligibility, BM25, ordering
  and results.

All synthetic and offline: the owned 127.0.0.1 loopback and the
cached synthetic native fixture are the only execution; the entry
under test starts no worker, dispatch no query and issues no new
annotation transport.  No serving, representative qualification,
deployment or hardware work is added.  Baseline NOT_RUN.  DHA NONE.
"""

import dataclasses
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_enriched_catalog_ranking_composition import (  # noqa: E402, F401
    published as _legacy_published,
)
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: F401
    dual,
)

from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_lexical_search as lexical,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    technical_analyzer as analyzer,
)


@pytest.fixture
def published(_legacy_published):  # noqa: F811
    """The locked two-original published enriched catalog from the
    legacy ranking witness module."""
    return _legacy_published


def _terms(source, ordinal):
    return [term[0] for term in source.rows[ordinal].terms]


def _exclusive_token(source, ordinal):
    """The lexicographically smallest token occurring in exactly one
    admitted row's indexed terms, for the given ordinal."""
    sets = [{term[0] for term in row.terms} for row in source.rows]
    exclusive = sorted(t for t in sets[ordinal]
                       if all(t not in other
                              for j, other in enumerate(sets) if j != ordinal))
    assert exclusive
    return exclusive[0]


def _scorer_spies(monkeypatch):
    """Observe the shared ``_index``/``_score`` seams; the real BM25
    scorer still runs through the recorded calls."""
    calls = {"index": [], "score": []}
    real_index = lexical._index
    real_score = lexical._score

    def spy_index(scorer, token_rows):
        calls["index"].append((scorer, [list(row) for row in token_rows]))
        real_index(scorer, token_rows)

    def spy_score(scorer, query_terms):
        scores = real_score(scorer, query_terms)
        calls["score"].append(list(query_terms))
        return scores

    monkeypatch.setattr(lexical, "_index", spy_index)
    monkeypatch.setattr(lexical, "_score", spy_score)
    return calls


def test_unselected_winner_material_never_enters_the_index(published, monkeypatch):
    """A query matched by both rows: the unfiltered winner is excluded
    by the selection, so its token row never enters the BM25 index or
    scorer and it cannot take a candidate slot."""
    source = published["source"]
    catalog_id = source.catalog_id
    tok_a = _exclusive_token(source, 0)
    tok_b = _exclusive_token(source, 1)
    query = f"{tok_a} {tok_b}"
    texts = {term.text for term in
             analyzer.analyze(query, analyzer.Policy()).terms}
    assert {tok_a, tok_b} <= texts
    base = lexical.search_enriched(source, query, grants=GRANTS_OK)
    assert base.matching == 2
    assert {h.ordinal for h in base.hits} == {0, 1}
    winner = base.hits[0].ordinal
    selected = 1 - winner
    calls = _scorer_spies(monkeypatch)
    res = lexical._search_enriched_selected(source, query, catalog_id,
                                            (selected,), grants=GRANTS_OK)
    # The unfiltered winner's material never entered the index or the
    # scorer; only the selected row's token row was indexed.
    scorer, rows = calls["index"][0]
    assert rows == [_terms(source, selected)]
    assert scorer.scores["num_docs"] == 1
    assert all(_exclusive_token(source, winner) not in row for row in rows)
    assert len(calls["score"]) == 1
    # The winner cannot take a candidate slot; the counts refer to
    # the real selected allowed row.
    assert [h.ordinal for h in res.hits] == [selected]
    assert winner not in {h.ordinal for h in res.hits}
    assert (res.eligible, res.matching, res.selected, res.returned) == (1, 1, 1, 1)
    assert res.snapshot_id == published["final_id"]
    assert res.catalog_id == catalog_id


def test_unselected_sole_match_cannot_take_a_candidate_slot(published, monkeypatch):
    """The sole unfiltered match is excluded by the selection: no
    scorer is constructed, nothing is indexed and the result yields
    no candidate slot for it."""
    source = published["source"]
    catalog_id = source.catalog_id
    partition = published["partition"]
    owner, other = 0, 1
    tok = _exclusive_token(source, owner)
    base = lexical.search_enriched(source, tok, grants=GRANTS_OK)
    assert [h.ordinal for h in base.hits] == [owner]
    calls = _scorer_spies(monkeypatch)
    res = lexical._search_enriched_selected(source, tok, catalog_id, (other,),
                                            grants=GRANTS_OK)
    assert calls["index"] == [] and calls["score"] == []
    assert res.hits == ()
    assert (res.eligible, res.matching, res.selected, res.returned) == (1, 0, 0, 0)
    assert [(c.partition_id, c.eligible, c.matching, c.selected, c.returned)
            for c in res.partitions] == [(partition, 1, 0, 0, 0)]
    assert res.snapshot_id == published["final_id"]
    assert res.catalog_id == catalog_id


def test_empty_selection_is_accepted_without_scoring(published, monkeypatch):
    """An explicit empty selection is accepted over the exact catalog
    and prevents scoring: no rows, no index, no candidate slots."""
    source = published["source"]
    catalog_id = source.catalog_id
    tok = _exclusive_token(source, 0)
    calls = _scorer_spies(monkeypatch)
    res = lexical._search_enriched_selected(source, tok, catalog_id, (),
                                            grants=GRANTS_OK)
    assert res.hits == ()
    assert (res.eligible, res.matching, res.selected, res.returned) == (0, 0, 0, 0)
    assert res.partitions == ()
    assert res.snapshot_id == published["final_id"]
    assert res.catalog_id == catalog_id
    assert calls["index"] == [] and calls["score"] == []


def test_catalog_and_selection_refusals_prevent_scoring(published, monkeypatch):
    """A mismatched selected catalog, a noncanonical identity, a
    non-enriched catalog type and invalid, unsorted, duplicate or
    overlength ordinals each refuse content-free before any BM25
    index or scorer work."""
    source = published["source"]
    catalog_id = source.catalog_id
    final_id = published["final_id"]
    tok = _exclusive_token(source, 0)
    calls = _scorer_spies(monkeypatch)
    bad_expected = (
        "sha256:" + "f" * 64,
        "sha256:" + "F" * 64,
        "sha256:" + "f" * 63,
        "catalog-014",
    )
    bad_selections = (
        (999,),
        (-1,),
        (True,),
        (0.0,),
        (1, 0),
        (0, 0),
        (0, 1, 0),
        (0, 1, 0, 1),
        tuple(i % 2 for i in range(4097)),
        [0, 1],
        ("sha256:" + "0" * 64,),
    )
    for expected in bad_expected:
        with pytest.raises(lexical.LexicalSearchError):
            lexical._search_enriched_selected(source, tok, expected, (0, 1),
                                              grants=GRANTS_OK)
    for selection in bad_selections:
        with pytest.raises(lexical.LexicalSearchError):
            lexical._search_enriched_selected(source, tok, catalog_id, selection,
                                              grants=GRANTS_OK)
    tampered = (
        dataclasses.replace(source, catalog_id="sha256:" + "f" * 63),
        dataclasses.replace(source, catalog_id=source.catalog_id.upper()),
        dataclasses.replace(source, snapshot_id="sha256:" + "f" * 64),
        catalog.Catalog(snapshot_id=final_id, core_bytes=b"{}", row_map_bytes=b"{}",
                        revisions=(), dependencies=(), blocks=(), rows=(),
                        catalog_id=catalog_id),
    )
    for candidate in tampered:
        with pytest.raises(lexical.LexicalSearchError):
            lexical._search_enriched_selected(candidate, tok, catalog_id, (0, 1),
                                              grants=GRANTS_OK)
    # Every refusal above stayed before the BM25 index and scorer.
    assert calls["index"] == [] and calls["score"] == []
    # The untouched catalog still ranks through the unfiltered entry.
    assert lexical.search_enriched(source, tok, grants=GRANTS_OK).matching == 1


def test_expiry_prevents_scoring(published, monkeypatch):
    """The rank operation's one deadline is established before the
    selection is validated and charged to; expiry refuses
    content-free before any scoring."""
    source = published["source"]
    catalog_id = source.catalog_id
    tok = _exclusive_token(source, 0)
    calls = _scorer_spies(monkeypatch)
    with pytest.raises(lexical.LexicalSearchError):
        lexical._search_enriched_selected(source, tok, catalog_id, (0, 1),
                                          grants=GRANTS_OK, deadline_ms=1)
    assert calls["index"] == [] and calls["score"] == []


def test_deadline_crossing_before_selection_work_refuses(published, monkeypatch):
    """A bounded clock crossing after the catalog identity preflight
    and before the selection work refuses content-free: the one
    deadline is established before the selection is validated and
    observed before any selection work, admission, index or scorer,
    so both entries share the one charged rank path."""
    source = published["source"]
    catalog_id = source.catalog_id
    tok = _exclusive_token(source, 0)
    calls = _scorer_spies(monkeypatch)
    t0 = time.monotonic()
    crossed = t0 + 0.002
    state = {"calls": 0}

    def fake_monotonic():
        state["calls"] += 1
        # The first observation is the entry start; every later
        # observation sees the crossed clock.
        return t0 if state["calls"] == 1 else crossed

    monkeypatch.setattr(time, "monotonic", fake_monotonic)
    with pytest.raises(lexical.LexicalSearchError):
        lexical._search_enriched_selected(source, tok, catalog_id, (0, 1),
                                          grants=GRANTS_OK, deadline_ms=1)
    # The crossing is caught at the preflight observation after the
    # catalog ID checks and before any selection work: the entry
    # start and the one preflight observation are the only clock
    # reads.
    assert state["calls"] == 2
    assert calls["index"] == [] and calls["score"] == []


def test_reader_allowance_intersects_the_selection(published, monkeypatch):
    """The existing reader allowance intersects the selection before
    any token row enters the BM25 index or scorer and before either
    cap; the counts refer to the real selected allowed rows."""
    source = published["source"]
    catalog_id = source.catalog_id
    tok_a = _exclusive_token(source, 0)
    tok_b = _exclusive_token(source, 1)
    query = f"{tok_a} {tok_b}"
    # A narrowed genuine restriction removes every selected row: the
    # intersection is empty, nothing is indexed and nothing is
    # scored, for every nonempty selection.
    narrowed = p.Restrictions(schema_version=1, corpora=("ctx",), versions=("2",))
    calls = _scorer_spies(monkeypatch)
    for selection in ((0, 1), (0,), (1,)):
        res = lexical._search_enriched_selected(source, query, catalog_id,
                                                selection, grants=GRANTS_OK,
                                                restrictions=narrowed)
        assert res.hits == ()
        assert (res.eligible, res.matching, res.selected, res.returned) == (
            0, 0, 0, 0)
        assert res.partitions == ()
    assert calls["index"] == [] and calls["score"] == []
    # A matching restriction keeps the selected row and keeps the
    # unselected row out of the index as well.
    matching = p.Restrictions(schema_version=1, corpora=("ctx",), versions=("1",))
    calls = _scorer_spies(monkeypatch)
    res = lexical._search_enriched_selected(source, query, catalog_id, (0,),
                                            grants=GRANTS_OK,
                                            restrictions=matching)
    assert [h.ordinal for h in res.hits] == [0]
    assert (res.eligible, res.matching) == (1, 1)
    scorer, rows = calls["index"][0]
    assert rows == [_terms(source, 0)]
    assert scorer.scores["num_docs"] == 1
    res = lexical._search_enriched_selected(source, query, catalog_id, (1,),
                                            grants=GRANTS_OK,
                                            restrictions=matching)
    assert [h.ordinal for h in res.hits] == [1]
    assert calls["index"][1][1] == [_terms(source, 1)]
    # Null grants are the fixed engine's zero-eligible empty ranking,
    # not a refusal, over the full selection.
    calls = _scorer_spies(monkeypatch)
    res = lexical._search_enriched_selected(source, query, catalog_id, (0, 1),
                                            grants=None)
    assert res.hits == () and res.eligible == 0 and res.partitions == ()
    assert calls["index"] == [] and calls["score"] == []


def test_full_selection_is_exact_parity_with_the_unfiltered_entry(published,
                                                                  monkeypatch):
    """A genuine full selection is byte-equal to the unfiltered
    ``search_enriched`` entry over the same admitted catalog, query
    and authority."""
    source = published["source"]
    catalog_id = source.catalog_id
    tok_a = _exclusive_token(source, 0)
    tok_b = _exclusive_token(source, 1)
    query = f"{tok_a} {tok_b}"
    base = lexical.search_enriched(source, query, grants=GRANTS_OK)
    calls = _scorer_spies(monkeypatch)
    res = lexical._search_enriched_selected(source, query, catalog_id, (0, 1),
                                            grants=GRANTS_OK)
    assert res == base
    scorer, rows = calls["index"][0]
    assert rows == [_terms(source, 0), _terms(source, 1)]
    assert scorer.scores["num_docs"] == 2
    assert len(calls["score"]) == 1
    # The legacy positive over the full selection.
    base = lexical.search_enriched(source, tok_a, grants=GRANTS_OK)
    res = lexical._search_enriched_selected(source, tok_a, catalog_id, (0, 1),
                                            grants=GRANTS_OK)
    assert res == base
    assert [h.ordinal for h in res.hits] == [0]
    # The non-occurring token stays empty over the full selection.
    none = lexical.search_enriched(source, "zebra", grants=GRANTS_OK)
    res = lexical._search_enriched_selected(source, "zebra", catalog_id, (0, 1),
                                            grants=GRANTS_OK)
    assert res == none
    assert res.hits == () and (res.eligible, res.matching) == (2, 0)
