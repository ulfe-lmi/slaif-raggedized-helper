"""Current reader authority across synthetic enriched data rollback."""

from hashlib import sha256
import time

from slaif_raggedized_helper import (
    private_online_query_authority as authority,
    private_online_query_restrictions as narrowing,
    private_policy_capture,
    private_policy_payload,
    private_policy_selection,
    provenance_records as records,
    raw_snapshot_pin,
    raw_snapshot_query,
    raw_snapshot_selection,
)
from slaif_raggedized_helper.private_online_request_body import OnlineRoute
from slaif_raggedized_helper.schema import fingerprint
from test_mixed_corpus_replacement import (
    _publish,
    _selection_inputs,
    pdf_stores,  # noqa: F401
    replacement_corpus,  # noqa: F401
)
from test_private_online_retained_request_query import (
    SEARCH_PRINCIPAL,
    _route_admission,
    _search_doc,
    encode_policy,
)


def _select(corpus, snapshot_id, expected, groups, generation):
    selected = raw_snapshot_selection.compare_and_select_enriched_data(
        *corpus.stores, snapshot_id, expected, **_selection_inputs(corpus, groups),
    )
    assert (selected.pointer.snapshot_id, selected.pointer.generation) == (snapshot_id, generation)
    return selected


def _reader_policy(root, scopes):
    granted = {}
    for scope in scopes:
        digest = fingerprint({
            "kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json"),
        })[7:]
        granted.setdefault(scope.document_id, []).append((scope.revision_id, digest))
    documents = [(key, tuple(sorted(pairs))) for key, pairs in sorted(granted.items())]
    principal = (*SEARCH_PRINCIPAL[:3], ("private", "text"), ("v1", "v2"), ("label", "text-label"))
    wire = encode_policy([principal], documents)
    root.mkdir(mode=0o700)
    directory = str(root)
    empty = encode_policy([], [])
    private_policy_payload.install_policy_payload(empty, directory=directory)
    # First selection on this fresh root is the empty policy.
    initial = private_policy_selection._initialize_empty_policy(empty, directory=directory)
    receipt = private_policy_payload.install_policy_payload(wire, directory=directory)
    assert receipt.outcome is private_policy_payload.PayloadInstallOutcome.INSTALLED
    selected = private_policy_selection.select_installed_policy(wire, directory=directory)
    reader = private_policy_capture.PolicyCaptureReader(directory)
    captured = reader.capture()
    assert initial.generation == 1
    assert captured.selection.generation == selected.generation == 2
    assert captured.selection.selection_bytes == selected.selection_bytes
    assert captured.wire_bytes == wire
    return reader, captured


def test_withdrawn_shared_partition_stays_unavailable_after_data_rollback(
    replacement_corpus, tmp_path,  # noqa: F811
):
    fixture = replacement_corpus
    corpus, ids = fixture.corpus, fixture.ids
    before, after = fixture.original_groups, fixture.replacement_groups
    old_id = _publish(corpus, before, ())
    old = _select(corpus, old_id, None, before, 1)

    a1, a2, pdf, b1 = (
        doc.bundle.scope for doc in (
            fixture.documents.a1, fixture.documents.a2, fixture.documents.pdf, fixture.documents.b1,
        )
    )
    assert a1.document_id == a2.document_id != b1.document_id
    reader, policy = _reader_policy(tmp_path / "reader-policy", (a1, a2, pdf))
    withdrawn = (b1.revision_id,)
    new_id = _publish(corpus, after, withdrawn)
    assert new_id != old_id
    new = _select(corpus, new_id, old.pointer.pointer_bytes, after, 2)
    assert new.data.membership.withdrawn_revisions == withdrawn
    assert reader.capture() == policy

    rolled = _select(corpus, old_id, new.pointer.pointer_bytes, before, 3)
    assert rolled.data.membership == old.data.membership
    assert rolled.data.membership.withdrawn_revisions == ()
    assert reader.capture() == policy

    doc = _search_doc()
    end = time.monotonic() + 30.0
    route = _route_admission(doc, reader, OnlineRoute.SEARCH, end)
    admission = route.operation.admission
    assert admission.selection == policy.selection
    owner = raw_snapshot_pin.PinOwner()
    with owner:
        held = owner._acquire_admitted_online_route(
            route, *corpus.stores, expected_snapshot_id=old_id, expected_generation=3,
            **_selection_inputs(corpus, before),
        )
        pointer, data = held.pointer, held.data
        assert pointer == rolled.pointer
        entries = {entry.bundle_container_id: entry for entry in data.membership.entries}
        shared = entries[ids.a1].partition_id
        disjoint = entries[ids.pdf].partition_id
        assert shared == entries[ids.b1].partition_id != disjoint

        bound_query = raw_snapshot_query.QueryAdmission(
            pointer.snapshot_id, pointer.core_sha256,
            sha256(doc["question"].encode("utf-8")).hexdigest(),
        )
        provider = authority.prepare_online_query_authority(
            admission, owner, question=doc["question"])
        observed = provider("before_encode", bound_query)
        assert observed.epoch == admission.policy_id[7:]
        assert observed.unavailable_partitions == (shared,)
        # The admitted A1 remains within reader grants, so its shared partition blocks the query.
        scope = records.admit_record("Scope", entries[ids.a1].scope_bytes)
        assert scope == a1 and records.reader_allows(scope, observed.grants, observed.restrictions)

        restricted = narrowing.compose_query_restrictions(
            admission, None, narrowing.QueryRestrictionNarrowing(corpora=("private",)),
        )
        pdf_provider = authority.prepare_online_query_authority(
            admission, owner, question=doc["question"], restrictions=restricted.restrictions,
        )
        pdf_authority = pdf_provider("before_encode", bound_query)
        assert pdf_authority.epoch == observed.epoch
        assert pdf_authority.unavailable_partitions == (shared,)
        visible_partitions = {
            entry.partition_id for entry in entries.values()
            if records.reader_allows(
                records.admit_record("Scope", entry.scope_bytes),
                pdf_authority.grants, pdf_authority.restrictions,
            )
        }
        assert visible_partitions == {disjoint}
        assert visible_partitions.isdisjoint(pdf_authority.unavailable_partitions)
    assert owner.state == "CLOSED"
    assert reader.capture() == policy
