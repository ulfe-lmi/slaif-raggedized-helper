"""Checked loopback search over the synthetic generation-two replacement roster."""

from test_mixed_corpus_replacement import (  # noqa: F401 - shared publication fixtures
    _publish,
    _select_and_reopen,
    pdf_stores,
    replacement_corpus,
)
from test_mixed_selected_search import (  # noqa: F401 - shared checked-plan fixtures
    _assert_checked_mixed_search,
    _mixed_checked_plan,
    cpu_query_activity,
    declaration,
    restore_owned_directories,
)


def test_checked_mixed_replacement_serving(
    cpu_query_activity, replacement_corpus, pdf_stores, declaration,  # noqa: F811
    server, tmp_path, monkeypatch,
):
    replacement = replacement_corpus
    corpus = replacement.corpus
    docs = replacement.documents
    before, after = replacement.original_groups, replacement.replacement_groups
    old_id = _publish(corpus, before, ())
    old, old_entries = _select_and_reopen(corpus, old_id, None, before, 1, ())

    withdrawn = (docs.b1.bundle.revision.revision_id,)
    new_id = _publish(corpus, after, withdrawn)
    assert new_id != old_id
    selected, entries = _select_and_reopen(
        corpus, new_id, old.pointer.pointer_bytes, after, 2, withdrawn,
    )
    ids = replacement.ids
    assert old_entries[ids.a1].partition_id == old_entries[ids.b1].partition_id
    assert entries[ids.pdf].partition_id == old_entries[ids.pdf].partition_id
    assert entries[ids.pdf].partition_id != entries[ids.a2].partition_id
    assert (docs.a2.bundle.scope.version, docs.pdf.bundle.scope.version) == ("v2", "v1")

    offline = {bundle: owners[0] for bundle, _, owners in after}
    with _mixed_checked_plan(
        corpus, selected, offline, (docs.a2, docs.pdf), pdf_stores, declaration,
        server, tmp_path, monkeypatch, cpu_query_activity,
    ) as plan:
        _, updated = _assert_checked_mixed_search(
            plan, tmp_path, monkeypatch, generation=2, excluded=(docs.a1, docs.b1),
        )
        hit, = updated["hits"]
        assert "hello revised valve." in hit["excerpt"]
