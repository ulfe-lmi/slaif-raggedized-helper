"""Bounded normal retained evidence pack owner over the actual ordered
rerank composition output (objective 013).

One private bounded entry that composes the reviewed 013 parts for the
normal retained evidence path: the ranked-selection projection
(``private_ranked_originals.project_ranked_originals``) over the actual
ordered rerank composition result and its retained snapshot, the
reviewed original support owner (``evidence_original_support.expand_
retained_original_support``) for the primary's bounded coherent unit,
the coherent evidence-budget accounting (``evidence_pack_budget.
select_evidence_pack_budget``) before any citation allocation, and the
exact citation pack owner adapter (``evidence_citation_pack.build_
evidence_citation_pack``) with the same trusted request identity the
downstream guard and generation consumer preserve from allocation
through release.

Each selected hit re-binds to the same held enriched snapshot and
catalog row, exact revision and representation identity, and its
retained original chunk and ordered native SourceFragment selectors
are re-admitted against the same immutable provenance; the original
source evidence renders only through the approved excerpt owner, so
generated context annotations, separator text and visual
transcription supply no literal source evidence.  The primary always
constitutes one required evidence group: without a support expansion
the group is the primary's own ordered native spans, and when the
bounded support expansion is released the group is the finished
coherent unit - its selected primary span, the authorized original
support and, when released, the authoritative warning with its
qualifier - plus every remaining primary record needed for the
planned evidence - the support target being the first eligible exact
retained primary fragment of the projected hit over the plan's
approved support block IDs, preferring the matching warning block
when a warning unit is supplied, with the typed
source-support-unknown outcome when no fragment is eligible - the
originals already fully covered by the unit's approved source
intervals are removed, every disjoint primary record
is retained under its own verified coverage, and a partial overlap
that would leave required original content outside the verified
coverage carries the fixed typed span insufficiency - no detached
resized excerpt, no original character counted twice; the
authoritative warning qualifier and reason are preserved alongside
the whole group in stage order - except that every selected
document carrying distinct retained revisions among the selected
hits constitutes a coherent required set: each of its version
groups is a required whole group preserving its separate source
associations, never one revision admitted with its counterpart
shed, its indivisible budget unaffordability carrying the typed
budget insufficiency at the budget step, and a selected document
with a single retained revision other than the primary stays
optional - the classification applied through the shared pure
group-classification helper the entry and the focused accounting
test both call.  The
support owner's two-argument authority callback is served by the
projection's reviewed source-bound adapter, which passes the selected
bounded source key to the normal three-argument trusted provider.
Only the exact retained and currently authorized contributors in the
admitted result are bound to the citation pack, and the release check
observes them through the same held pin, current per-document source
policy and the same absolute end, including the contributors of the
optional groups that fit: one fresh observation per source key
compares its authority digest and immutable scope admission against
every selected excerpt carrying that key - including earlier primary
records retained after a support expansion - and the held pin
revalidates after the final provider call under the original end, so
detached evidence is never trusted at the normal entry.  Explicit
contradictory versions remain separate source associations, never
merged.

Distinct fixed outcomes: the distinct empty successful query carries
the unavailable-evidence result; the bound, span and citation-ceiling
insufficiencies - including an otherwise valid coherent group that
exceeds the finite selector ceiling at the budget step - and the
budget's insufficient-evidence outcome carry the typed insufficiency
with no citation allocation and no generator work; a support
expansion that cannot be verified over the retained contributors
carries the distinct source-support-unknown outcome with no returned
evidence and no gateway exposure; and every inconsistent
query, count, owner, end, binding, exposure or release state, request
identity, support plan shape, budget or pack state carries the fixed
typed refusal with a fixed content-safe reason.  The entry holds one
actual enriched pin, one current authority boundary and one existing
absolute end carried through every retained read, support expansion
and excerpt exposure with no relative reset, and it owns no transport,
socket, worker, fusion, rerank dispatch, support publication or
gateway work; the follow-on invocation proof owns the actual gateway
admission and later citation reopening.
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from pathlib import Path

from . import enriched_snapshot_partitions as esp
from . import evidence_citation_pack as ecp
from . import evidence_original_support as eos
from . import evidence_pack_budget as ebp
from . import private_online_serving_owner_inventory as serving_inventory
from . import private_ranked_originals as projo
from . import provenance_records as p
from . import raw_snapshot_catalog as catalog
from . import raw_snapshot_pin as pin
from . import raw_snapshot_query as q
from . import raw_snapshot_selection as selection_owner
from . import source_evidence as se
from .citation_registry import MAX_REQUEST_ID

# Fixed result kinds and a fixed content-safe reason vocabulary, so hit,
# row, stage, provider, counter or caller bytes cannot supply a query or
# passage as a diagnostic.  The carried reasons are the reviewed
# selection and projection's own fixed reasons, losslessly carried.
KIND_PACK = "PACK"
KIND_EMPTY = "EMPTY"
KIND_REFUSED = "REFUSED"
KIND_INSUFFICIENT = "INSUFFICIENT"
KIND_SUPPORT_UNKNOWN = "SUPPORT_UNKNOWN"
REASON_QUERY = projo.REASON_QUERY
REASON_COUNT = projo.REASON_COUNT
REASON_STAGE_MISSING = projo.REASON_STAGE_MISSING
REASON_STAGE = projo.REASON_STAGE
REASON_PREFIX = projo.REASON_PREFIX
REASON_OWNER = projo.REASON_OWNER
REASON_END = projo.REASON_END
REASON_BINDING = projo.REASON_BINDING
REASON_EXPOSURE = projo.REASON_EXPOSURE
REASON_RELEASE = projo.REASON_RELEASE
REASON_REQUEST = "request refused"
REASON_SUPPORT = "support refused"
REASON_BUDGET = "budget refused"
REASON_GROUPS = "groups refused"
REASON_COUNTER = "counter refused"
REASON_DUPLICATE = "duplicate refused"
REASON_PACK = "pack refused"
INSUFF_BOUND = projo.INSUFF_BOUND
INSUFF_SPAN = projo.INSUFF_SPAN
INSUFF_CEILING = projo.INSUFF_CEILING
INSUFF_EVIDENCE = "insufficient-evidence"
SUPPORT_UNKNOWN = "source support unknown"

_MAX_SUPPORT_CONTRIBUTORS = 128

_BUDGET_REASONS = {
    "budget": REASON_BUDGET,
    "groups": REASON_GROUPS,
    "counter": REASON_COUNTER,
    "duplicate": REASON_DUPLICATE,
    "end": REASON_END,
}


@dataclass(frozen=True, slots=True, repr=False)
class RequestBoundSupport:
    """Private nominations bound to one exact retained enriched catalog."""

    snapshot_id: str
    generation: int
    catalog_id: str
    declarations: tuple[eos.PinnedSupportDeclaration, ...]


@dataclass(frozen=True, slots=True)
class NormalEvidencePack:
    """The released normal retained evidence pack: the exact trusted
    request identity, the approved citation pack over the admitted
    ordered original evidence, the exact accounted total under the
    supplied trusted count, the selected complete coherent groups in
    the final order, the real stage label and explicit authorized
    degradation reason, the exact retained snapshot and catalog
    identities, the distinct admitted source associations (contradictory
    versions stay separate, never merged), and the primary's bounded
    explicit support expansion reason, neighbor identities and
    authoritative warning status, reason and qualifier."""

    kind: str
    request_id: str
    pack: ecp.EvidenceCitationPack
    admitted_total: int
    groups: tuple
    stage_kind: str
    reason: str | None
    snapshot_id: str
    catalog_id: str
    sources: tuple
    support_reason: str | None
    neighbor_chunk_ids: tuple
    warning_status: str | None
    warning_reason: str | None
    qualifier_bytes: bytes | None


@dataclass(frozen=True, slots=True)
class NormalEvidenceEmpty:
    """The distinct unavailable-evidence result: the distinct empty
    successful query with no stage carries no evidence and is neither
    a pack, a refusal nor an insufficiency."""

    kind: str


@dataclass(frozen=True, slots=True)
class NormalEvidenceRefused:
    """The fixed typed refusal for an inconsistent query, count, owner,
    end, binding, exposure, release, request, support, budget or pack
    state, carrying only the fixed content-free reason."""

    kind: str
    reason: str


@dataclass(frozen=True, slots=True)
class NormalEvidenceInsufficient:
    """The typed insufficient-evidence outcome: the bound, span and
    citation-ceiling insufficiencies of the reviewed projection and the
    budget's insufficient-evidence outcome, with no citation
    allocation, no generator work and no released partial pack."""

    kind: str
    reason: str


@dataclass(frozen=True, slots=True)
class NormalEvidenceSupportUnknown:
    """The distinct source-support-unknown outcome: the requested
    original support cannot be verified over the retained contributors,
    with no returned evidence and no gateway exposure."""

    kind: str
    reason: str = SUPPORT_UNKNOWN


def _refused(reason):
    return NormalEvidenceRefused(KIND_REFUSED, reason)


def _admit_request(request_id):
    """The trusted request identity within the registry's request
    bound, admitted content-free before any retained read."""
    if type(request_id) is not str or not 1 <= len(request_id) <= MAX_REQUEST_ID:
        return False
    try:
        request_id.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        return False
    return True


def _digest_identity(value, prefix=""):
    return type(value) is str and re.fullmatch(prefix + r"[0-9a-f]{64}", value) is not None


def _support_owner_matches(owner, chunk_id):
    return (
        type(owner) is esp.OwnerDeclaration
        and type(owner.chunk_id) is str and owner.chunk_id == chunk_id
        and type(owner.journal_root) is type(Path())
        and type(owner.plan_bytes) is bytes
        and 1 <= len(owner.plan_bytes) <= esp._PLAN_BYTES
        and type(owner.builder) is eos.ParentRequestBuilder
    )


def _admit_request_bound_support(support, end):
    """Admit the finite pinned inventory before reading the selected row."""
    try:
        if (
            not _digest_identity(support.snapshot_id, "sha256:")
            or type(support.generation) is not int
            or not 1 <= support.generation <= selection_owner._MAX_GENERATION
            or not _digest_identity(support.catalog_id, "sha256:")
            or type(support.declarations) is not tuple
            or len(support.declarations) > 4096
        ):
            return None
        by_ordinal = {}
        for declaration in support.declarations:
            if not projo._admit_end(end):
                return None
            if type(declaration) is not eos.PinnedSupportDeclaration:
                return None
            ordinal = declaration.ordinal
            neighbors = declaration.contributor_ordinals
            owner = declaration.annotation_owner
            if (
                type(ordinal) is not int or not 0 <= ordinal < 4096 or ordinal in by_ordinal
                or not _digest_identity(declaration.revision_id, "sha256:")
                or not _digest_identity(declaration.chunk_id, "sha256:")
                or not _digest_identity(declaration.representation_id)
                or not _digest_identity(declaration.scope_sha256)
                or not _support_owner_matches(owner, declaration.chunk_id)
                or type(neighbors) is not tuple or len(neighbors) > _MAX_SUPPORT_CONTRIBUTORS
                or any(type(value) is not int or not 0 <= value < 4096 or value == ordinal
                       for value in neighbors)
                or len(set(neighbors)) != len(neighbors)
                or (declaration.warning is not None
                    and type(declaration.warning) is not eos.WarningUnit)
            ):
                return None
            by_ordinal[ordinal] = declaration
        return by_ordinal
    except AttributeError:
        return None


def _admit_serving_support_owners(inventory, end):
    """Index only the bounded independently approved owner declarations."""
    try:
        if (
            not _digest_identity(inventory.snapshot_id, "sha256:")
            or type(inventory.generation) is not int
            or not 1 <= inventory.generation <= selection_owner._MAX_GENERATION
            or type(inventory.end) is not float or not math.isfinite(inventory.end)
            or type(inventory.owners) is not tuple
            or not 1 <= len(inventory.owners) <= serving_inventory._MAX_ROWS
        ):
            return None
        by_chunk = {}
        for owner in inventory.owners:
            if not projo._admit_end(end) or type(owner) is not esp.OwnerDeclaration:
                return None
            chunk_id = owner.chunk_id
            if (
                not _digest_identity(chunk_id, "sha256:")
                or chunk_id in by_chunk
                or not _support_owner_matches(owner, chunk_id)
            ):
                return None
            by_chunk[chunk_id] = owner
        return by_chunk
    except AttributeError:
        return None


def _original_group(row, declaration):
    return (declaration["bundle_container_id"], declaration["revision_id"],
            declaration["extraction_id"], row.scope_bytes)


def _bind_serving_support(owners, pointer, source, hit, scope_sha256, end):
    """Nominate exact retained rows for the already bound first hit."""
    if len(owners) != len(source.rows):
        return None
    remaining = set(owners)
    try:
        target = source.rows[hit.ordinal]
        group = _original_group(target, json.loads(target.declaration_bytes))
        contributors = []
        for ordinal, row in enumerate(source.rows):
            if not projo._admit_end(end):
                return None
            declaration = json.loads(row.declaration_bytes)
            if type(declaration["ordinal"]) is not int or declaration["ordinal"] != ordinal:
                return None
            remaining.remove(declaration["chunk_id"])
            if ordinal != hit.ordinal and _original_group(row, declaration) == group:
                if len(contributors) == _MAX_SUPPORT_CONTRIBUTORS:
                    return None
                contributors.append(ordinal)
        declaration = eos.PinnedSupportDeclaration(
            hit.ordinal, hit.revision_id, hit.chunk_id, hit.representation_id,
            scope_sha256, owners[hit.chunk_id], tuple(contributors),
        )
        support = RequestBoundSupport(
            pointer.snapshot_id, pointer.generation, source.catalog_id, (declaration,),
        )
        return _admit_request_bound_support(support, end)
    except (AttributeError, IndexError, KeyError, TypeError, ValueError):
        return None


def _admit_annotation_configuration(template_id, policy, policy_observation, runtime):
    return (
        type(template_id) is str and 1 <= len(template_id) <= 128
        and _digest_identity(policy, "sha256:")
        and callable(policy_observation)
        and (runtime is None or _digest_identity(runtime, "sha256:"))
    )


def _admit_support(support_plan, annotation_owner, template_id, policy,
                   policy_observation, warning, runtime):
    """The bounded support configuration shape: either entirely absent
    or the exact support plan with its verified COMPLETE owner
    declaration and trusted annotation configuration, mirroring the
    support owner's own shape admission; verification against the
    retained contributors remains the support owner's."""
    if type(support_plan) in (RequestBoundSupport, serving_inventory.ServingOwnerInventory):
        return (
            annotation_owner is None
            and warning is None
            and _admit_annotation_configuration(template_id, policy, policy_observation, runtime)
        )
    if support_plan is None:
        return (annotation_owner is None and template_id is None
                and policy is None and policy_observation is None
                and warning is None and runtime is None)
    if not (
        type(support_plan) is eos.SupportPlan
        and type(support_plan.support) is p.Derived
        and support_plan.support.origin == "context"
        and re.fullmatch(r"sha256:[0-9a-f]{64}",
                         support_plan.support.target_revision) is not None
        and 1 <= len(support_plan.support.support_blocks) <= 4096
        and type(support_plan.neighbors) is tuple
        and len(support_plan.neighbors) <= 128
        and all(type(c) is p.Chunk for c in support_plan.neighbors)
        and type(support_plan.links) is tuple
        and len(support_plan.links) <= 128
        and all(type(n) is p.Neighbors for n in support_plan.links)
        and type(support_plan.expansion_reason) is str
        and 1 <= len(support_plan.expansion_reason) <= 256
    ):
        return False
    return (
        type(annotation_owner) is esp.OwnerDeclaration
        and _admit_annotation_configuration(template_id, policy, policy_observation, runtime)
        and (warning is None or type(warning) is eos.WarningUnit)
    )


def build_coherent_evidence_groups(group_inputs):
    """The entry's competing-version group classification: one
    input per projected approved group in stage order, each the
    bounded document/revision pair of the bound scope with the
    group's exact original records (the selected primary excerpt
    and the ordered support excerpts).  The primary (index zero)
    is always a required group; a selected document carrying
    distinct retained revisions among the selected groups keeps
    every one of its version groups as a required whole group - a
    coherent required set of separate source associations, never
    one revision admitted with its counterpart shed, its
    indivisible budget unaffordability carrying the typed budget
    insufficiency at the budget step; a selected document with a
    single retained revision other than the primary stays an
    optional whole group in stage order.  Returns the ordered
    ``evidence_pack_budget.EvidenceGroup`` sequence with the exact
    required flags; malformed shapes raise content-free."""
    if type(group_inputs) is not tuple or not group_inputs:
        raise ValueError
    for group_input in group_inputs:
        if (type(group_input) is not tuple or len(group_input) != 4
                or type(group_input[0]) is not str
                or type(group_input[1]) is not str
                or type(group_input[2]) is not se.OriginalExcerpt
                or type(group_input[3]) is not tuple):
            raise ValueError
        for record in group_input[3]:
            if type(record) is not se.OriginalExcerpt:
                raise ValueError
    revisions_by_document = {}
    for document_id, revision_id, _first, _support in group_inputs:
        revisions_by_document.setdefault(
            document_id, set()).add(revision_id)
    competing_documents = {
        document for document, revisions
        in revisions_by_document.items() if len(revisions) >= 2}
    groups = []
    for index, (document_id, _revision_id, first, support) in enumerate(
            group_inputs):
        groups.append(ebp.EvidenceGroup(
            first, tuple(support),
            required=index == 0
            or document_id in competing_documents))
    return tuple(groups)


def project_normal_evidence_pack(
    composition,
    originals,
    derived,
    store_root,
    owner,
    authorization_provider,
    *,
    count,
    end,
    request_id,
    budget,
    count_sequence,
    support_plan=None,
    annotation_owner=None,
    template_id=None,
    policy=None,
    policy_observation=None,
    warning=None,
    runtime=None,
):
    """Project the selected stage of one normal retained rerank
    composition into the approved request-local evidence citation pack.

    ``composition`` is the normal caller surface
    (``raw_snapshot_query.RetainedRerankCompositionResult``);
    ``originals``/``derived``/``store_root``/``owner`` are the exact
    held enriched boundary the query result was served under;
    ``authorization_provider`` is the trusted owner's current-
    authorization boundary; ``count`` is the configured selected-stage
    bound; ``end`` is the one existing absolute monotonic end carried
    through every retained read, support expansion and excerpt exposure
    with no relative reset; ``request_id`` is the trusted request
    identity preserved from allocation through the downstream guard;
    ``budget`` and ``count_sequence`` are the trusted evidence count
    capacity and the trusted count operation over the complete exact
    ordered candidate evidence sequence. The same ``end`` guards
    measurement and citation allocation. The trusted count observer
    remains responsible for bounding work once called. When the original
    support for the primary excerpt is required, ``support_plan`` carries either an
    exact private pinned inventory, the approved serving owner inventory for
    the first bound selected hit, or the existing accepted support reference,
    explicit neighbor chunks and links
    and the bounded explicit expansion reason, and ``annotation_owner``
    with ``template_id``/``policy``/``policy_observation``/``runtime``
    the verified COMPLETE contextualization owner declaration and the
    caller's trusted annotation configuration; an optional ``warning``
    unit over the same admitted original completes the coherent unit.
    Returns the released :class:`NormalEvidencePack`, the distinct
    :class:`NormalEvidenceEmpty` for the distinct empty successful
    query, the fixed typed insufficiency (no citation allocation, no
    generator work), the distinct source-support-unknown outcome (no
    returned evidence, no gateway exposure), or the fixed typed refusal
    with no released partial pack.
    """
    if type(count) is not int or type(count) is bool or count < 0:
        return _refused(REASON_COUNT)
    if not _admit_request(request_id):
        return _refused(REASON_REQUEST)
    if type(budget) is not int or type(budget) is bool or budget <= 0:
        return _refused(REASON_BUDGET)
    if not callable(count_sequence):
        return _refused(REASON_COUNTER)
    if type(composition) is not q.RetainedRerankCompositionResult:
        return _refused(REASON_QUERY)
    if not _admit_support(support_plan, annotation_owner, template_id,
                          policy, policy_observation, warning, runtime):
        return _refused(REASON_SUPPORT)
    if not projo._admit_owner(originals, derived, store_root, owner,
                              authorization_provider):
        return _refused(REASON_OWNER)
    if not projo._admit_end(end):
        return _refused(REASON_END)

    inventory_backed = type(support_plan) is serving_inventory.ServingOwnerInventory
    request_bound = type(support_plan) is RequestBoundSupport or inventory_backed
    declared_rows = approved_owners = None
    if inventory_backed:
        approved_owners = _admit_serving_support_owners(support_plan, end)
        if approved_owners is None:
            return _refused(REASON_SUPPORT)
    elif request_bound:
        declared_rows = _admit_request_bound_support(support_plan, end)
        if declared_rows is None:
            return _refused(REASON_SUPPORT)
    # The reviewed ranked-selection projection over the normal caller
    # surface: its fixed typed outcomes carry through losslessly, and
    # its ordered approved excerpt groups are the admitted original
    # evidence of each complete selected hit.
    projected = projo.project_ranked_originals(
        composition, originals, derived, store_root, owner,
        authorization_provider, count=count, end=end)
    if type(projected) is projo.RankedOriginalRefused:
        return _refused(projected.reason)
    if type(projected) is projo.RankedOriginalEmpty:
        return NormalEvidenceEmpty(KIND_EMPTY)
    if type(projected) is projo.RankedOriginalInsufficient:
        return NormalEvidenceInsufficient(KIND_INSUFFICIENT,
                                          projected.reason)

    # The same held enriched snapshot and verified catalog the result
    # was served under: the exact pointer identity re-binds to the held
    # pin, and every selected hit re-binds to the same catalog row with
    # its retained original chunk and ordered native SourceFragment
    # selectors re-admitted against the same immutable provenance.
    deadline_ms = projo._deadline_ms(end)
    if deadline_ms is None:
        return _refused(REASON_END)
    try:
        captured = owner.check(deadline_ms=deadline_ms)
    except Exception:
        return _refused(REASON_BINDING)
    if (type(captured) is not pin.PinData
            or captured.pointer.snapshot_id != composition.query.snapshot_id
            or captured.pointer.generation != composition.query.generation
            or captured.pointer.pointer_bytes != composition.query.pointer_bytes):
        return _refused(REASON_BINDING)
    deadline_ms = projo._deadline_ms(end)
    if deadline_ms is None:
        return _refused(REASON_END)
    try:
        source = catalog.load_retained_enriched_catalog(
            owner, originals, derived, store_root, deadline_ms=deadline_ms)
    except Exception:
        return _refused(REASON_BINDING)
    if (type(source) is not catalog.EnrichedCatalog
            or source.snapshot_id != captured.pointer.snapshot_id
            or source.catalog_id != composition.query.hybrid.catalog_id):
        return _refused(REASON_BINDING)
    if request_bound and (
        support_plan.snapshot_id != captured.pointer.snapshot_id
        or support_plan.generation != captured.pointer.generation
        or (not inventory_backed and support_plan.catalog_id != source.catalog_id)
    ):
        return _refused(REASON_SUPPORT)
    blocks_by_id = {}
    try:
        for raw_block in source.blocks:
            block = p.admit_record("Block", raw_block)
            blocks_by_id.setdefault(block.block_id, block)
    except Exception:
        return _refused(REASON_BINDING)

    # The coherent groups: the primary always constitutes one required
    # group.  Without a support expansion the group is the primary's
    # own ordered native spans; when the bounded support expansion is
    # released the group is the finished coherent unit - the selected
    # primary span, the authorized original support and, when released,
    # the authoritative warning with its qualifier - plus every
    # remaining primary record needed for the planned evidence,
    # deduplicating only genuine overlap.  Every other selected hit
    # enters as an optional whole group in stage order - except
    # that every selected document carrying distinct retained
    # revisions among the selected hits constitutes a coherent
    # required set: each of its version groups is a required whole
    # group preserving its separate source associations, never one
    # revision admitted with its counterpart shed (its indivisible
    # budget unaffordability carrying the typed budget
    # insufficiency at the budget step), and a selected document
    # with a single retained revision other than the primary stays
    # optional.
    bound = []
    unit = None
    remaining = ()
    for index, (hit, hit_group) in enumerate(
            zip(projected.hits, projected.groups)):
        if not projo._admit_end(end):
            return _refused(REASON_END)
        try:
            scope, scope_sha256 = projo._bind_hit(hit, source)
            chunk = p.admit_record("Chunk", hit.original_chunk_bytes)
            spans = projo._native_spans(chunk, blocks_by_id)
        except Exception:
            return _refused(REASON_BINDING)
        if not spans or not hit_group:
            return NormalEvidenceInsufficient(KIND_INSUFFICIENT,
                                              INSUFF_SPAN)
        if spans != tuple((record.block_id, record.start, record.end) for record in hit_group):
            return _refused(REASON_BINDING)
        if index == 0 and support_plan is not None:
            # The primary's one bounded coherent unit over the same
            # stored provenance and current authority: the support
            # owner's two-argument authority callback is served by the
            # projection's reviewed source-bound adapter, which passes
            # the selected bounded source key to the normal
            # three-argument trusted provider.
            # The support owner's accepted support reference admits
            # the primary's bounded target blocks: select the first
            # eligible exact retained primary fragment from the
            # projected hit's ordered native spans and the plan's
            # block IDs, preferring the matching warning block when a
            # warning unit is supplied; the existing support owner
            # then verifies the accepted binding.  No eligible
            # fragment carries the typed source-support-unknown
            # outcome with no returned evidence.
            if request_bound:
                if inventory_backed:
                    declared_rows = _bind_serving_support(
                        approved_owners, captured.pointer, source, hit,
                        scope_sha256, end,
                    )
                    if declared_rows is None:
                        return _refused(REASON_SUPPORT)
                declaration = declared_rows.get(hit.ordinal)
                if declaration is None:
                    return _refused(REASON_SUPPORT)
                target_block, target_start, target_stop = spans[0]
            else:
                plan_blocks = set(support_plan.support.support_blocks)
                eligible = [
                    (block_id, start, stop) for block_id, start, stop in spans
                    if block_id in plan_blocks
                ]
                if not eligible:
                    return NormalEvidenceSupportUnknown(KIND_SUPPORT_UNKNOWN)
                if warning is not None:
                    warning_eligible = [
                        candidate for candidate in eligible
                        if candidate[0] == warning.block_id
                    ]
                    if warning_eligible:
                        eligible = warning_eligible
                target_block, target_start, target_stop = eligible[0]
            primary_hit = se.OriginalHit(
                hit.ordinal, hit.revision_id, scope_sha256, hit.chunk_id,
                hit.representation_id,
                target_block, target_start, target_stop)
            adapter = projo._SourceBoundAuthority(
                authorization_provider, scope, scope_sha256)
            try:
                if request_bound:
                    unit = eos._expand_request_bound_support(
                        originals, derived, store_root, owner, primary_hit, declaration, adapter,
                        end=end, template_id=template_id, policy=policy,
                        policy_observation=policy_observation, runtime=runtime)
                else:
                    unit = eos.expand_retained_original_support(
                        originals, derived, store_root, owner, primary_hit,
                        support_plan, adapter, end=end,
                        annotation_owner=annotation_owner,
                        template_id=template_id, policy=policy,
                        policy_observation=policy_observation,
                        warning=warning, runtime=runtime)
            except eos._RequiredSupportIncomplete:
                return NormalEvidenceInsufficient(KIND_INSUFFICIENT, INSUFF_SPAN)
            except eos.EvidenceOriginalSupportError:
                return NormalEvidenceSupportUnknown(KIND_SUPPORT_UNKNOWN)
            if not unit.excerpts:
                return NormalEvidenceInsufficient(KIND_INSUFFICIENT,
                                                  INSUFF_SPAN)
            # The unit's approved source intervals per block of the
            # unit's exact document and revision: repeated and
            # partially overlapping ranges are already merged, so the
            # intervals are the verified coverage of the finished
            # coherent unit.
            unit_intervals = {}
            for span in unit.spans:
                unit_intervals.setdefault(span.block_id, []).append(
                    (span.start, span.end))

            def covered(block_id, start, stop):
                for unit_start, unit_end in unit_intervals.get(
                        block_id, ()):
                    if unit_start <= start and stop <= unit_end:
                        return "covered"
                for unit_start, unit_end in unit_intervals.get(
                        block_id, ()):
                    if unit_start < stop and start < unit_end:
                        return "partial"
                return "disjoint"

            # The originals already fully covered by the unit's
            # approved source intervals are removed; every disjoint
            # primary record is retained under its own verified
            # coverage; a partial overlap that would leave required
            # original content outside the verified coverage carries
            # the fixed typed span insufficiency - no detached
            # resized excerpt, no original character counted twice.
            remaining = []
            for record in hit_group:
                if (record.document_id != unit.document_id
                        or record.revision_id != unit.revision_id):
                    remaining.append(record)
                    continue
                state = covered(record.block_id, record.start, record.end)
                if state == "covered":
                    continue
                if state == "partial":
                    return NormalEvidenceInsufficient(
                        KIND_INSUFFICIENT, INSUFF_SPAN)
                remaining.append(record)
        bound.append((scope, hit_group))
    # The bounded document/revision pairs of every projected
    # approved group feed the shared pure competing-version
    # classification: the primary always required, every version
    # group of a selected document carrying distinct retained
    # revisions required as a coherent required set, and every
    # other single-revision later group optional in stage order.
    group_inputs = []
    for index, (scope, hit_group) in enumerate(bound):
        if index == 0 and support_plan is not None:
            group_inputs.append((
                scope.document_id, scope.revision_id,
                unit.excerpts[0],
                unit.excerpts[1:] + tuple(remaining)))
        else:
            group_inputs.append((
                scope.document_id, scope.revision_id,
                hit_group[0], hit_group[1:]))
    groups = build_coherent_evidence_groups(tuple(group_inputs))

    # The coherent-group counter before any citation allocation: the
    # required whole group is indivisible, the optional groups enter
    # only whole, and the exact admitted total is accounted over the
    # complete ordered candidate sequence.
    try:
        selection = ebp.select_evidence_pack_budget(
            groups, budget, count_sequence, end=end)
    except ebp.PackBudgetRefused as exc:
        # The entry builds only exact group shapes, so the budget's
        # group-shape refusal here can only be an otherwise valid
        # coherent group exceeding the finite selector ceiling: a
        # typed insufficiency before any citation allocation.
        if exc.reason == "groups":
            return NormalEvidenceInsufficient(KIND_INSUFFICIENT,
                                              INSUFF_CEILING)
        return _refused(_BUDGET_REASONS.get(exc.reason, REASON_BUDGET))
    if type(selection) is ebp.EvidenceBudgetInsufficient:
        return NormalEvidenceInsufficient(KIND_INSUFFICIENT,
                                          INSUFF_EVIDENCE)

    # The exact citation pack owner adapter over the admitted ordered
    # original evidence: the same single retained snapshot and catalog
    # custody on every record, the same trusted request identity.
    snapshot_id = composition.query.snapshot_id
    catalog_id = composition.query.hybrid.catalog_id
    if not projo._admit_end(end):
        return _refused(REASON_END)
    try:
        pack = ecp.build_evidence_citation_pack(
            selection.excerpts, snapshot_id, catalog_id, request_id)
    except ecp.PackCompositionRefused:
        return _refused(REASON_PACK)

    # The release check: the current per-document source policy of
    # every contributor in the admitted result - including the
    # contributors of the optional groups that fit - with every carried
    # authority digest compared against the release observation, the
    # held pin revalidating after the final provider call under the
    # original end, and contradictory versions observed as separate
    # associations.
    records_by_key = {}
    for record in selection.excerpts:
        key = (record.document_id, record.revision_id,
               record.scope_sha256)
        records_by_key.setdefault(key, []).append(record)
    admission = se.ExcerptAdmission(
        captured.pointer.snapshot_id, captured.pointer.core_sha256)
    # One fresh observation per source key: the release observation's
    # authority digest and immutable scope admission are compared
    # against every selected excerpt carrying that key - including
    # earlier primary records retained after a support expansion - so
    # detached evidence is never trusted at the normal entry.
    for key, records in records_by_key.items():
        if not projo._admit_end(end):
            return _refused(REASON_END)
        try:
            observation = se._observation(
                authorization_provider("before_return", admission, key))
        except Exception:
            return _refused(REASON_RELEASE)
        if (observation[2] != key[0] or observation[3] != key[1]
                or observation[4] != key[2]):
            return _refused(REASON_RELEASE)
        digest = se._authority_hash(*observation)
        for record in records:
            if (record.authority_sha256 != digest
                    or not p.reader_allows(record.scope, observation[0],
                                           observation[1])):
                return _refused(REASON_RELEASE)
    deadline_ms = projo._deadline_ms(end)
    if deadline_ms is None:
        return _refused(REASON_END)
    try:
        final = owner.check(deadline_ms=deadline_ms)
    except Exception:
        return _refused(REASON_RELEASE)
    if final != captured:
        return _refused(REASON_RELEASE)
    if not projo._admit_end(end):
        return _refused(REASON_END)

    sources = tuple(
        (records[0].document_id, records[0].revision_id,
         records[0].version, records[0].scope_sha256)
        for _key, records in records_by_key.items())
    return NormalEvidencePack(
        KIND_PACK, request_id, pack, selection.admitted_total,
        selection.groups, projected.stage_kind, projected.reason,
        snapshot_id, catalog_id, sources,
        unit.expansion_reason if unit is not None else None,
        unit.neighbor_chunk_ids if unit is not None else (),
        unit.warning_status if unit is not None else None,
        unit.warning_reason if unit is not None else None,
        unit.qualifier_bytes if unit is not None else None)
