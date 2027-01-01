"""Offline publication, replacement and rollback of synthetic enriched rosters."""

from contextlib import closing
import json
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import (
    private_enriched_batch_publication as publication,
    raw_snapshot_selection as selection,
)
from test_mixed_corpus_selection import _mixed_corpus, pdf_stores  # noqa: F401


@pytest.fixture
def replacement_corpus(pdf_stores, tmp_path, server, monkeypatch):  # noqa: F811
    """Expose the actual publication groups and original documents by test role."""
    worlds = _mixed_corpus(pdf_stores, tmp_path, server, monkeypatch, replacement=True)
    with closing(worlds):
        corpus = next(worlds)
        groups_by_bundle = {group[0]: group for group in corpus.groups}
        by_source = {
            (doc.bundle.revision.source.logical_id, doc.bundle.revision.source.version): bundle_id
            for bundle_id, doc in corpus.documents.items() if doc.pin is None
        }
        (pdf_id,) = (
            bundle_id for bundle_id, doc in corpus.documents.items() if doc.pin is not None
        )
        ids = SimpleNamespace(
            a1=by_source["valve", "v1"], a2=by_source["valve", "v2"],
            b1=by_source["pump", "v1"], pdf=pdf_id,
        )
        yield SimpleNamespace(
            corpus=corpus,
            ids=ids,
            documents=SimpleNamespace(**{
                name: corpus.documents[bundle_id] for name, bundle_id in vars(ids).items()
            }),
            original_groups=tuple(groups_by_bundle[key] for key in (ids.a1, ids.b1, ids.pdf)),
            replacement_groups=tuple(groups_by_bundle[key] for key in (ids.a2, ids.pdf)),
        )


def _publish(corpus, groups, withdrawn):
    result = publication.publish_enriched_corpus(
        *corpus.stores, groups, query=corpus.query,
        active_bundle_ids=tuple(sorted(group[0] for group in groups)),
        withdrawn_revisions=withdrawn,
        **corpus.current_authority(time.monotonic() + 120.0),
    )
    assert (result.state, result.qualification) == ("PUBLISHED_DATA", "NOT_QUALIFIED")
    assert result.row_count == result.source_count == len(groups)
    assert result.partition_count == 2
    return result.snapshot_id


def _selection_inputs(corpus, groups):
    return dict(
        owners=tuple(owner for _, _, owners in groups for owner in owners),
        **corpus.current_authority(time.monotonic() + 30.0),
    )


def _read_originals(corpus):
    for doc in corpus.documents.values():
        assert corpus.stores[0].read_original(doc.bundle.revision.revision_id) == doc.raw


def _select_and_reopen(corpus, snapshot_id, expected, groups, generation, withdrawn):
    selected = selection.compare_and_select_enriched_data(
        *corpus.stores, snapshot_id, expected, **_selection_inputs(corpus, groups),
    )
    reopened = selection.read_selected_enriched_data(
        *corpus.stores, **_selection_inputs(corpus, groups),
    )
    assert reopened == selected
    assert (reopened.pointer.snapshot_id, reopened.pointer.generation) == (snapshot_id, generation)
    assert (corpus.root / "current.json").read_bytes() == reopened.pointer.pointer_bytes

    data = reopened.data
    entries = {entry.bundle_container_id: entry for entry in data.membership.entries}
    rows = {row.bundle_container_id: row for row in data.row_map.rows}
    refs = {ref.ordinal: ref for ref in data.membership.references}
    assert set(entries) == set(rows) == {group[0] for group in groups}
    assert len(entries) == len(data.membership.entries) == len(data.row_map.rows) == len(refs)
    assert data.membership.withdrawn_revisions == withdrawn
    revisions = tuple(sorted(row.revision_id for row in rows.values()))
    assert tuple(entry.revision_id for entry in data.membership.entries) == revisions
    assert tuple(json.loads(data.core_bytes)["sources"]["active_revisions"]) == revisions
    for bundle_id, batch, owners in groups:
        doc = corpus.documents[bundle_id]
        row, entry = rows[bundle_id], entries[bundle_id]
        ref = refs[row.ordinal]
        assert row.revision_id == entry.revision_id == doc.bundle.revision.revision_id
        assert (entry.ordinals, entry.partition_id) == ((row.ordinal,), row.partition_id)
        assert (row.chunk_id, row.batch_container_id, row.batch_row) == (
            owners[0].chunk_id, batch.batch.container_id, 0,
        )
        assert (ref.job_id, ref.plan_sha256, ref.member_sha256) == (
            doc.receipt.job_id, doc.receipt.plan_sha256, doc.receipt.member_sha256,
        )
    _read_originals(corpus)
    return reopened, entries


def test_replacement_roster_selection_and_rollback(replacement_corpus):
    fixture = replacement_corpus
    corpus, ids = fixture.corpus, fixture.ids
    before, after = fixture.original_groups, fixture.replacement_groups
    a1, a2, b1 = (doc.bundle.scope for doc in (
        fixture.documents.a1, fixture.documents.a2, fixture.documents.b1,
    ))
    assert a1.document_id == a2.document_id != b1.document_id
    assert len({a1.revision_id, a2.revision_id, b1.revision_id}) == 3
    assert fixture.documents.a1.raw != fixture.documents.a2.raw

    old_id = _publish(corpus, before, ())
    old, entries = _select_and_reopen(corpus, old_id, None, before, 1, ())
    assert entries[ids.a1].partition_id == entries[ids.b1].partition_id
    pdf_partition = entries[ids.pdf].partition_id
    assert pdf_partition != entries[ids.a1].partition_id

    # A1 is superseded in the active roster. B1 is explicitly withdrawn in the replacement.
    withdrawn = (b1.revision_id,)
    new_id = _publish(corpus, after, withdrawn)
    assert new_id != old_id
    pointer = corpus.root / "current.json"
    assert pointer.read_bytes() == old.pointer.pointer_bytes
    with pytest.raises(selection.SelectionError) as caught:
        selection.compare_and_select_enriched_data(
            *corpus.stores, new_id, None, **_selection_inputs(corpus, after),
        )
    assert not caught.value.selection_may_have_changed
    assert pointer.read_bytes() == old.pointer.pointer_bytes

    new, entries = _select_and_reopen(
        corpus, new_id, old.pointer.pointer_bytes, after, 2, withdrawn,
    )
    assert entries[ids.pdf].partition_id == pdf_partition != entries[ids.a2].partition_id
    assert {path.name for path in (corpus.root / "snapshots").iterdir()} == {
        old_id.removeprefix("sha256:"), new_id.removeprefix("sha256:"),
    }

    rolled, _ = _select_and_reopen(corpus, old_id, new.pointer.pointer_bytes, before, 3, ())
    assert rolled.data == old.data
    assert rolled.pointer.pointer_bytes != old.pointer.pointer_bytes
