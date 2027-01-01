"""Private composition of fresh DATA validation, publication, and selection.

The raw entry composes admission, locator, coverage, files,
publication and selection over supplied execution evidence.  The
fixed enriched entry composes the same normal stored-batch builder
(the fixed private enriched row-map entry), the existing enriched
staged file builder and the actual immutable enriched publisher: it
publishes the final enriched snapshot variant for the separate
expected-generation selection step without performing that
selection, reusing the established bounded admission, the shared
remaining deadline and the content-free construction error
handling.  A supplied detached stage, payload, digest or accepted
object supplies no authority on either path.
"""

from dataclasses import dataclass
import hashlib
import re
import time

from . import raw_snapshot_completion_locator as locator
from . import raw_snapshot_program_coverage as coverage
from . import raw_snapshot_file_builder as builder
from . import raw_snapshot_row_builder as row_builder
from . import raw_snapshot_publication as publication
from . import raw_snapshot_selection as selection
from . import raw_snapshot_files as files
from . import derived_store
from . import enriched_snapshot_partitions
from . import provenance_records
from .source_admission import OriginalStore


@dataclass(frozen=True, slots=True)
class ConstructionResult:
    source_program_id: str
    snapshot_id: str
    pointer_bytes: bytes
    generation: int
    row_count: int
    partition_count: int
    source_count: int
    execution_origin: str = "SUPPLIED_UNVERIFIED"
    qualification: str = "NOT_QUALIFIED"
    state: str = "SELECTED_DATA"


@dataclass(frozen=True, slots=True)
class EnrichedConstructionResult:
    snapshot_id: str
    row_count: int
    partition_count: int
    source_count: int
    execution_origin: str = "VERIFIED_EXISTING_COMPLETE"
    qualification: str = "NOT_QUALIFIED"
    state: str = "PUBLISHED_DATA"


class ConstructionError(ValueError):
    """Content-free refusal; attempted operations require independent reconciliation."""

    def __init__(self, stage, candidate_snapshot_id, publication_attempted, selection_attempted):
        super().__init__("snapshot construction refused")
        self.stage = stage
        self.candidate_snapshot_id = candidate_snapshot_id
        self.publication_attempted = publication_attempted
        self.selection_attempted = selection_attempted


class EnrichedConstructionError(ConstructionError):
    """The enriched refusal carrier with the real candidate outcome.

    ``publication_may_exist`` is the actual publisher outcome for the
    exact final candidate: a pre-rename refusal and a post-rename
    failure report distinguishable outcomes, and a successful
    publisher return has already established existence for every
    later construction refusal.  Existing ConstructionError catchers
    keep working unchanged.
    """

    def __init__(
        self,
        stage,
        candidate_snapshot_id,
        publication_attempted,
        selection_attempted,
        publication_may_exist,
    ):
        super().__init__(stage, candidate_snapshot_id, publication_attempted, selection_attempted)
        self.publication_may_exist = publication_may_exist


def _check(value):
    if not value:
        raise ValueError


def _declared_policy(value):
    return (
        type(value) is str
        and len(value) == 71
        and value.startswith("sha256:")
        and re.fullmatch(r"[0-9a-f]{64}", value[7:]) is not None
    )


def build_publish_select_data(
    originals,
    derived,
    store_root,
    program_bytes,
    execution_result,
    declaration_bytes,
    query_context_bytes,
    withdrawn_revisions,
    expected_pointer_bytes,
    *,
    deadline_ms=120000,
):
    """Construct and select supplied DATA; the stores remain owned by the caller."""
    stage, candidate, pub_attempted, sel_attempted = "admission", None, False, False
    try:
        _check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
        end = time.monotonic() + deadline_ms / 1000

        def remaining():
            left = int((end - time.monotonic()) * 1000)
            _check(left >= 1)
            return min(left, 120000)

        remaining()
        _check(type(originals) is OriginalStore and type(derived) is derived_store.Store)
        publication._path_check(store_root)
        for value, limit in (
            (program_bytes, 16777216),
            (declaration_bytes, 4096),
            (query_context_bytes, 4096),
        ):
            _check(type(value) is bytes and 1 <= len(value) <= limit)
        _check(type(withdrawn_revisions) is tuple and len(withdrawn_revisions) <= 1024)
        _check(
            all(
                type(v) is str and re.fullmatch(r"sha256:[0-9a-f]{64}", v)
                for v in withdrawn_revisions
            )
        )
        _check(tuple(sorted(set(withdrawn_revisions))) == withdrawn_revisions)
        expected = None
        if expected_pointer_bytes is not None:
            _check(type(expected_pointer_bytes) is bytes and len(expected_pointer_bytes) <= 512)
            expected = selection.parse_pointer(expected_pointer_bytes)
            _check(type(expected) is selection.Pointer and expected.generation < 2**63 - 1)
        remaining()
        stage = "locator"
        loc = locator.encode(program_bytes, execution_result, deadline_ms=remaining())
        remaining()
        _check(type(loc) is bytes and 1 <= len(loc) <= 65536)
        stage = "coverage"
        covered = coverage.build(
            originals, derived, program_bytes, declaration_bytes, loc, deadline_ms=remaining()
        )
        remaining()
        _check(
            type(covered) is coverage.CoveredRowMap
            and covered.program_id == execution_result.source_program_id
            and covered.row_count == execution_result.row_count
            and type(covered.row_count) is int
            and 1 <= covered.row_count <= 4096
            and type(covered.source_count) is int
            and 1 <= covered.source_count <= 128
            and type(covered.batch_count) is int
            and 1 <= covered.batch_count <= 128
        )
        stage = "files"
        built = builder.build(
            originals,
            derived,
            covered.map_bytes,
            covered.active_bundle_ids,
            withdrawn_revisions,
            query_context_bytes,
            deadline_ms=remaining(),
        )
        remaining()
        _check(
            type(built) is builder.BuiltSnapshotFiles
            and built.row_count == covered.row_count
            and built.member_count == covered.source_count
            and type(built.core_bytes) is bytes
            and type(built.row_count) is int
            and type(built.member_count) is int
            and type(built.partition_count) is int
            and 1 <= built.partition_count <= 128
        )
        ident = "sha256:" + hashlib.sha256(built.core_bytes).hexdigest()
        _check(built.snapshot_id == ident)
        candidate = ident
        remaining()
        stage = "publication"
        pub_attempted = True
        published = publication.publish_directory(
            originals, derived, store_root, built.core_bytes, built.files
        )
        remaining()
        _check(
            type(published) is publication.Publication
            and published.snapshot_id == candidate
            and type(published.data) is files.BoundSnapshotData
        )
        data = published.data
        _check(
            data.snapshot_id == candidate
            and data.core_bytes == built.core_bytes
            and data.row_map.map_bytes == covered.map_bytes
            and len(data.row_map.rows) == built.row_count
            and len(data.partitions) == built.partition_count
            and len(data.membership.entries) == built.member_count
        )
        remaining()
        stage = "selection"
        budget = remaining()
        sel_attempted = True
        selected = selection.compare_and_select_data(
            originals, derived, store_root, candidate, expected_pointer_bytes, deadline_ms=budget
        )
        remaining()
        _check(
            type(selected) is selection.Selection
            and type(selected.pointer) is selection.Pointer
            and type(selected.data) is files.BoundSnapshotData
            and selected.data == data
        )
        pointer = selected.pointer
        _check(
            selection.parse_pointer(pointer.pointer_bytes) == pointer
            and pointer.snapshot_id == candidate
            and pointer.core_sha256 == candidate[7:]
            and pointer.generation == (1 if expected is None else expected.generation + 1)
        )
        remaining()
        stage = "final"
        result = ConstructionResult(
            covered.program_id,
            candidate,
            pointer.pointer_bytes,
            pointer.generation,
            built.row_count,
            built.partition_count,
            covered.source_count,
        )
        remaining()
        return result
    except Exception:
        raise ConstructionError(stage, candidate, pub_attempted, sel_attempted) from None


def build_publish_enriched_data(
    originals,
    derived,
    store_root,
    declaration_bytes,
    groups,
    active_bundle_ids,
    query_context_bytes,
    withdrawn_revisions,
    *,
    owners,
    grants,
    restrictions,
    template_id,
    policy,
    runtime=None,
    policy_observation=None,
    deadline_ms=120000,
):
    """Construct and publish the admitted enriched stored-batch DATA; no selection.

    The fixed enriched composition reuses the established bounded
    admission, the shared remaining deadline and the content-free
    construction error handling of the raw entry: the same normal
    stored-batch builder (the fixed private enriched row-map entry)
    opens and checks the actual selected durable bundle/batch pair
    evidence, the existing enriched staged file builder is used on
    that row map with the exact source correspondence and the
    explicit original-only member, and the actual immutable enriched
    publisher independently verifies the staged source, membership,
    owners and both projections before any snapshot namespace
    mutation, binding the staged candidate identity to its distinct
    final core and immutable reopened result.  The returned final
    snapshot identity is the one the fixed enriched directory reader
    freshly reopens; the separate expected-generation selection step
    stays outside this entry, so selection is never attempted.  A
    supplied detached stage, payload, digest or accepted object
    supplies no authority, and the current raw construction and
    selection path is preserved.
    """
    stage, candidate, pub_attempted, pub_may_exist = "admission", None, False, False
    try:
        _check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
        end = time.monotonic() + deadline_ms / 1000

        def remaining():
            left = int((end - time.monotonic()) * 1000)
            _check(left >= 1)
            return min(left, 120000)

        remaining()
        _check(type(originals) is OriginalStore and type(derived) is derived_store.Store)
        publication._path_check(store_root)
        for value, limit in (
            (declaration_bytes, 4096),
            (query_context_bytes, 4096),
        ):
            _check(type(value) is bytes and 1 <= len(value) <= limit)
        _check(type(groups) is tuple and len(groups) <= 128)
        for pair in groups:
            _check(type(pair) is tuple and len(pair) == 2)
            _check(all(type(x) is str and re.fullmatch(r"[0-9a-f]{64}", x) for x in pair))
        _check(tuple(sorted(groups)) == groups and len(set(groups)) == len(groups))
        _check(type(active_bundle_ids) is tuple and len(active_bundle_ids) <= 128)
        _check(
            all(
                type(item) is str and re.fullmatch(r"[0-9a-f]{64}", item)
                for item in active_bundle_ids
            )
        )
        _check(tuple(sorted(set(active_bundle_ids))) == active_bundle_ids)
        _check(type(withdrawn_revisions) is tuple and len(withdrawn_revisions) <= 1024)
        _check(
            all(
                type(v) is str and re.fullmatch(r"sha256:[0-9a-f]{64}", v)
                for v in withdrawn_revisions
            )
        )
        _check(tuple(sorted(set(withdrawn_revisions))) == withdrawn_revisions)
        _check(type(owners) is tuple and 1 <= len(owners) <= 4096)
        for declaration in owners:
            _check(type(declaration) is enriched_snapshot_partitions.OwnerDeclaration)
        _check(type(grants) is provenance_records.Grants)
        _check(restrictions is None or type(restrictions) is provenance_records.Restrictions)
        _check(type(template_id) is str and 1 <= len(template_id) <= 128)
        _check(_declared_policy(policy))
        _check(runtime is None or _declared_policy(runtime))
        _check(policy_observation is None or callable(policy_observation))
        remaining()
        stage = "rowmap"
        row_map = row_builder._build_enriched(
            originals, derived, declaration_bytes, groups, deadline_ms=remaining()
        )
        remaining()
        _check(
            type(row_map) is row_builder.BuiltRowMap
            and type(row_map.map_bytes) is bytes
            and row_map.map_sha256 == hashlib.sha256(row_map.map_bytes).hexdigest()
            and type(row_map.row_count) is int
            and 1 <= row_map.row_count <= 4096
            and type(row_map.group_count) is int
            and row_map.group_count == len(groups)
        )
        stage = "files"
        staged = builder.build_enriched(
            originals,
            derived,
            row_map.map_bytes,
            active_bundle_ids,
            withdrawn_revisions,
            query_context_bytes,
            owners=owners,
            grants=grants,
            restrictions=restrictions,
            template_id=template_id,
            policy=policy,
            runtime=runtime,
            policy_observation=policy_observation,
            deadline_ms=remaining(),
        )
        remaining()
        _check(
            type(staged) is builder.BuiltEnrichedSnapshotFiles
            and staged.row_count == row_map.row_count
            and staged.member_count == len(active_bundle_ids)
            and type(staged.partition_count) is int
            and 1 <= staged.partition_count <= 128
            and type(staged.core_bytes) is bytes
            and staged.validation_state == "unproven"
            and staged.validator_fingerprint is None
            and staged.candidate_id == "sha256:" + hashlib.sha256(staged.core_bytes).hexdigest()
        )
        # The staged candidate identity binds to its distinct final
        # core and snapshot identity through the exact same canonical
        # finalization the publisher applies.
        final_core, final_id = publication._finalize_enriched(staged.core_bytes)
        candidate = final_id
        remaining()
        stage = "publication"
        pub_attempted = True
        try:
            published = publication.publish_enriched_directory(
                originals,
                derived,
                store_root,
                staged.core_bytes,
                staged.files,
                owners=owners,
                grants=grants,
                restrictions=restrictions,
                template_id=template_id,
                policy=policy,
                runtime=runtime,
                policy_observation=policy_observation,
                end=end,
            )
        except publication.PublicationError as err:
            # The real candidate publication-may-exist outcome: a
            # pre-rename refusal and a post-rename failure report
            # distinguishable outcomes for the exact final candidate.
            candidate = err.snapshot_id if err.snapshot_id is not None else candidate
            raise EnrichedConstructionError(
                stage, candidate, pub_attempted, False, err.publication_may_exist
            ) from None
        # A successful publisher return has already established the
        # final directory's existence for every later refusal.
        pub_may_exist = True
        remaining()
        _check(
            type(published) is publication.Publication
            and published.snapshot_id == final_id
            and final_id != staged.candidate_id
            and type(published.data) is files.BoundEnrichedSnapshotData
        )
        data = published.data
        _check(
            data.snapshot_id == final_id
            and data.core_bytes == final_core
            and data.row_map.map_bytes == row_map.map_bytes
            and len(data.row_map.rows) == staged.row_count
            and len(data.partitions) == staged.partition_count
            and data.membership.row_map_sha256 == row_map.map_sha256
            and len(data.membership.entries) == staged.member_count
            and len(data.membership.references) == staged.row_count
        )
        remaining()
        stage = "final"
        result = EnrichedConstructionResult(
            final_id,
            staged.row_count,
            staged.partition_count,
            staged.member_count,
        )
        remaining()
        return result
    except EnrichedConstructionError:
        raise
    except Exception:
        raise EnrichedConstructionError(
            stage, candidate, pub_attempted, False, pub_may_exist
        ) from None
