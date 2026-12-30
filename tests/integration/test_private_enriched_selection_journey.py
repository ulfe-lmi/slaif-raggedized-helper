"""One checked batch through local operator selection and a fresh startup observation.

The annotation endpoint is an owned loopback fixture. The GPU producer uses a
synthetic device and worker, the resident CPU encoder uses a synthetic framework,
and native tokenization runs on toy artifacts. The checked publisher, selection
transaction, owner checks, fresh directory loads and startup identity check are
the product paths. Operator approval is a test-owned exact snapshot ID.
Baseline NOT_RUN. DHA NONE.
"""

from functools import partial
import json
from pathlib import Path
import time

import pytest

from test_private_enriched_batch_publication import (
    candidate,  # noqa: F401
    journey,  # noqa: F401
    restore_owned_directories,  # noqa: F401
    world,  # noqa: F401
)

from slaif_raggedized_helper import (
    cpu_embedding_worker,
    embedding_batch_store,
    private_enriched_batch_publication,
    query_embedding,
    raw_snapshot_selection as selection,
    vector_codec,
)


def test_checked_batch_selection_reopens_under_current_owners(request, monkeypatch):
    # The existing candidate observes its query with a real resident encoder.
    # The fresh startup opens another resident with those same fixture inputs.
    observed_launches = []
    resident = query_embedding.ResidentQueryEncoder
    init = resident.__init__

    def observe_launch(self, *args, **kwargs):
        observed_launches.append((partial(resident, *args, **kwargs), cpu_embedding_worker._argv))
        init(self, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(resident, "__init__", observe_launch)
        inputs = request.getfixturevalue("candidate")

    (launch,) = observed_launches
    open_resident, synthetic_worker_argv = launch
    root = Path(inputs["store_root"])
    pointer_path = root / "current.json"
    stores = (inputs["originals"], inputs["derived"], inputs["store_root"])
    current = {
        key: inputs[key]
        for key in (
            "owners",
            "grants",
            "restrictions",
            "template_id",
            "policy",
            "runtime",
            "policy_observation",
        )
    }
    publish = private_enriched_batch_publication.publish_enriched_batch
    first_batch = publish(**inputs)
    assert not pointer_path.exists()
    assert selection.read_selected_enriched_data(*stores, **current) is None

    approved_first_id = first_batch.snapshot_id
    first = selection.compare_and_select_enriched_data(*stores, approved_first_id, None, **current)
    prior_bytes = first.pointer.pointer_bytes
    assert (first.pointer.snapshot_id, first.pointer.generation) == (approved_first_id, 1)
    assert pointer_path.read_bytes() == prior_bytes

    # A synthetic unrelated withdrawal gives the same verified batch a distinct
    # manifest while the prior selection remains readable under the same owners.
    withdrawn = ("sha256:" + "1" * 64,)
    published = publish(**(inputs | {"withdrawn_revisions": withdrawn}))
    assert published.snapshot_id != approved_first_id
    assert (published.row_count, published.partition_count, published.source_count) == (1, 1, 1)
    assert pointer_path.read_bytes() == prior_bytes
    assert selection.read_selected_enriched_data(*stores, **current) == first

    approved_id = published.snapshot_id
    selected = selection.compare_and_select_enriched_data(
        *stores, approved_id, prior_bytes, **current
    )
    reopened = selection.read_selected_enriched_data(*stores, **current)
    assert reopened == selected
    pointer = reopened.pointer
    assert (pointer.snapshot_id, pointer.generation) == (approved_id, 2)
    assert pointer.core_sha256 == approved_id.removeprefix("sha256:")
    assert pointer_path.read_bytes() == pointer.pointer_bytes

    data = reopened.data
    produced, query = inputs["produced"], inputs["query"]
    assert data.snapshot_id == approved_id
    assert data.membership.withdrawn_revisions == withdrawn
    (row,) = data.row_map.rows
    (expected_row,) = json.loads(produced.metadata)["rows"]
    assert (row.ordinal, row.batch_row) == (0, 0)
    assert row.chunk_id == expected_row["chunk_id"] == inputs["owners"][0].chunk_id
    assert row.revision_id == expected_row["revision_id"]
    assert row.bundle_container_id == inputs["bundle_id"]
    assert row.batch_container_id == produced.batch.container_id
    embedding = json.loads(data.core_bytes)["embedding"]
    assert embedding["space_id"] == query.space_id
    assert embedding["definition_fingerprint"] == query.definition_fingerprint
    assert embedding["query_policy_fingerprint"] == query.query_policy_id
    assert embedding["query_execution_fingerprint"] == query.execution_fingerprint[7:]
    assert embedding["corpus_execution_fingerprints"] == [produced.execution_fingerprint]
    assert embedding["precision_qualification_ref"] is None
    (part,) = data.partitions
    dense = vector_codec.decode(
        part.dense.container_bytes, part.dense.container_sha256, embedding_batch_store.POLICY
    )
    assert dense.matrix.tobytes() == produced.batch.matrix.tobytes()

    with monkeypatch.context() as patch:
        patch.setattr(cpu_embedding_worker, "_argv", synthetic_worker_argv)
        with open_resident() as encoder:
            observed = selection.observe_selected_enriched_startup_source_view(
                time.monotonic() + 25.0, approved_id, 2, *stores, encoder, **current
            )
    assert (observed.snapshot_id, observed.generation) == (approved_id, 2)
    assert observed.revisions == ((row.revision_id, row.source_scope_sha256),)

    for _ in range(2):
        with pytest.raises(selection.SelectionError) as stale:
            selection.compare_and_select_enriched_data(*stores, approved_id, prior_bytes, **current)
        assert not stale.value.selection_may_have_changed
        assert pointer_path.read_bytes() == pointer.pointer_bytes

    with pytest.raises(selection.SelectionError) as missing_owner:
        selection.compare_and_select_enriched_data(
            *stores, approved_id, pointer.pointer_bytes, **(current | {"owners": ()})
        )
    assert not missing_owner.value.selection_may_have_changed
    assert pointer_path.read_bytes() == pointer.pointer_bytes
    assert selection.read_selected_enriched_data(*stores, **current) == reopened
