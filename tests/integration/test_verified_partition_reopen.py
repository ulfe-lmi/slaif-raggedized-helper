"""Fresh verified partition reads over two real COMPLETE jobs from one bundle."""

from collections import Counter
from dataclasses import replace
from hashlib import sha256
import json

import numpy as np
import pytest

from slaif_raggedized_helper import context_artifacts as annotation
from slaif_raggedized_helper import derived_store
from slaif_raggedized_helper import enriched_snapshot_partitions as partitions
from slaif_raggedized_helper import ingestion_bundle, jobs, vector_codec
from slaif_raggedized_helper.source_admission import OriginalStore
import test_enriched_snapshot_source_rows_composition as source
from test_enriched_snapshot_source_rows_composition import journey, world  # noqa: F401
from test_owned_enriched_dual_partition_composition import canonical_map


def _digest(raw):
    return sha256(raw).hexdigest()


def _rows(case):
    second = case["rows"][1]
    sibling = replace(
        case["row"], batch_row=1,
        **{name: second[name] for name in (
            "chunk_id", "revision_id", "extraction_id", "representation_id", "rendered_sha256",
            "source_scope_sha256", "input_sha256", "token_count",
        )},
    )
    ordered = sorted((case["row"], sibling), key=lambda row: row.chunk_id)
    return tuple(replace(row, ordinal=index, partition_row=index)
                 for index, row in enumerate(ordered))


def _partition(case, rows, observe):
    ordered_handles = tuple(case["handles"][row.batch_row] for row in rows)
    deps = json.loads(case["batch_metadata"])["dependencies"]
    header = dict(
        space_id=deps["space_id"],
        definition_fingerprint="sha256:" + deps["definition_fingerprint"],
        representation_policy_fingerprint=deps["representation_policy_fingerprint"],
        chunk_policy_fingerprint=case["targets"][0].policy_id.removeprefix("sha256:"),
        normalization_policy_id=deps["normalization_policy_id"],
    )
    return partitions.load_verified_enriched_partition(
        case["journey"]["store"], case["derived"], canonical_map(header, rows),
        rows[0].partition_id,
        owners=tuple(
            partitions.OwnerDeclaration(row.chunk_id, handle[2], handle[1].plan_bytes, handle[0])
            for row, handle in zip(rows, ordered_handles, strict=True)
        ),
        grants=source.GRANTS_OK, restrictions=None, template_id=source.TEMPLATE_ID,
        policy=source.v2.POLICY, space_id=header["space_id"],
        definition_fingerprint=header["definition_fingerprint"], policy_observation=observe,
    )


def test_adjacent_partition_reopens_and_rechecks_each_complete_row(world, monkeypatch):  # noqa: F811
    case = world
    rows = _rows(case)
    ordered_handles = tuple(case["handles"][row.batch_row] for row in rows)
    assert rows[0].bundle_container_id == rows[1].bundle_container_id == case["bundle_id"]
    assert rows[0].revision_id == rows[1].revision_id
    assert rows[0].chunk_id != rows[1].chunk_id
    assert {row.batch_row for row in rows} == {0, 1}

    store = case["derived"]
    originals = case["journey"]["store"]
    bundle = case["bundle"]
    durable = tuple(source._durable_evidence(h[2], h[1].plan_bytes, store) for h in ordered_handles)
    for (envelope, _), handle in zip(durable, ordered_handles, strict=True):
        state = envelope["events"][-1]["state"]
        assert (state["status"], state["job_id"]) == ("COMPLETE", handle[1].job_id)
    before_calls = tuple(h[5].count("/v1/responses") for h in ordered_handles)
    bundle_manifest = store.load(case["bundle_id"]).manifest
    member_hashes = Counter(_digest(data) for _, data in bundle.members)
    expected_plans = tuple(h[1].plan_bytes for h in ordered_handles)
    revision = bundle.revision
    events = []
    real_derived_read = derived_store.Store._read
    real_original_read = OriginalStore._read
    real_validate = ingestion_bundle.validate
    real_spec = jobs.make_spec
    real_verify = jobs.AnnotationJournal.verify_complete
    real_decode = annotation.decode_accepted

    def derived_read(owner, directory, name, limit, end):
        raw = real_derived_read(owner, directory, name, limit, end)
        if owner is store:
            if directory == owner._manifests and name == case["bundle_id"]:
                assert raw == bundle_manifest
                events.append(("bundle", name))
            elif directory == owner._manifests and name == case["batch_id"]:
                events.append(("batch", name))
            elif directory == owner._objects and name in member_hashes:
                assert _digest(raw) == name
                events.append(("member", name))
        return raw

    def original_read(owner, directory, name, limit):
        raw = real_original_read(owner, directory, name, limit)
        if owner is originals and (directory, name) in (
            ("revisions", revision.revision_id[7:]), ("blobs", revision.blob),
        ):
            if directory == "blobs":
                assert _digest(raw) == revision.blob
            events.append((directory, name))
        return raw

    def validate(owner, metadata, members):
        result = real_validate(owner, metadata, members)
        if owner is originals and metadata == bundle.metadata_json:
            assert members == bundle.members
            events.append(("validate", case["bundle_id"]))
        return result

    def make_spec(raw):
        spec = real_spec(raw)
        if raw in expected_plans:
            events.append(("plan", spec.job_id))
        return spec

    def verify(journal, raw):
        handle = real_verify(journal, raw)
        events.append(("journal", (journal.root, raw)))
        return handle

    def decode(raw):
        result = real_decode(raw)
        events.append(("accepted", _digest(raw)))
        return result

    ids = tuple(h[1].job_id for h in ordered_handles)
    contents = tuple(_digest(raw) for _, raw in durable)
    with monkeypatch.context() as observe:
        observe.setattr(derived_store.Store, "_read", derived_read)
        observe.setattr(OriginalStore, "_read", original_read)
        observe.setattr(ingestion_bundle, "validate", validate)
        observe.setattr(jobs, "make_spec", make_spec)
        observe.setattr(jobs.AnnotationJournal, "verify_complete", verify)
        observe.setattr(annotation, "decode_accepted", decode)

        def verify_trace(policy_values, batch_reads):
            starts = [index for index, (event, _) in enumerate(events) if event == "bundle"]
            assert len(starts) == 2 and starts[0] == 0
            traces = (events[:starts[1]], events[starts[1]:])
            for index, (trace, handle, policy, batch_count) in enumerate(zip(
                traces, ordered_handles, policy_values, batch_reads, strict=True,
            )):
                def values(kind):
                    return [value for event, value in trace if event == kind]

                assert values("bundle") == [case["bundle_id"]]
                assert Counter(values("member")) == member_hashes
                assert values("revisions") == [revision.revision_id[7:]]
                assert values("blobs") == [revision.blob]
                assert values("validate") == ([case["bundle_id"]] if index == 0 else [])
                assert values("journal") == [(handle[2], handle[1].plan_bytes)]
                assert set(values("plan")) == {ids[index]} and len(values("plan")) >= 2
                assert values("accepted") == [contents[index]]
                assert values("policy") == [policy]
                assert values("batch") == [case["batch_id"]] * batch_count
            events.clear()

        def run(*policy_values):
            current = iter(policy_values)

            def policy():
                value = next(current)
                events.append(("policy", value))
                return value

            return _partition(case, rows, policy)

        first = run(source.v2.POLICY, source.v2.POLICY)
        verify_trace((source.v2.POLICY,) * 2, (2, 2))
        second = run(source.v2.POLICY, source.v2.POLICY)
        verify_trace((source.v2.POLICY,) * 2, (2, 2))
        with pytest.raises(partitions.EnrichedPartitionsError):
            run(source.v2.POLICY, source.v2.POLICY_OTHER)
        verify_trace((source.v2.POLICY, source.v2.POLICY_OTHER), (2, 0))

    assert first == second and first.rows == rows
    assert tuple(
        (item.job_id, item.plan_sha256, item.accepted_member_sha256)
        for item in first.owner_evidence
    ) == tuple(
        (job_id, _digest(plan), digest)
        for job_id, plan, digest in zip(ids, expected_plans, contents, strict=True)
    )
    decoded = vector_codec.decode(
        first.dense.container_bytes, first.dense.container_sha256, source.bs.POLICY,
    )
    np.testing.assert_array_equal(decoded.matrix, case["matrix"][[row.batch_row for row in rows]])
    for row, bound in zip(rows, first.bound_rows, strict=True):
        assert bound.declaration == row
        assert bound.rendered_text == case["reps"][row.batch_row].text
    assert tuple(
        source._durable_evidence(h[2], h[1].plan_bytes, store) for h in ordered_handles
    ) == durable
    assert tuple(h[5].count("/v1/responses") for h in ordered_handles) == before_calls
