"""Own one admitted, supervised reviewed-page search under its original end."""

from copy import deepcopy
from math import isfinite
from pathlib import Path
from time import monotonic

from . import private_online_http_response as http
from .config import ServingStoreRootsConfig
from .private_online_page_inventory import PageInventory
from .private_online_page_read import _verify_owned_page, read_original_page
from .private_online_serving_pages import ServingPages
from .private_online_serving_response import stage_serving_route_response
from .private_online_serving_slots import (
    _SLOT_LIMIT,
    ServingOperationSlot,
    ServingOperationSlots,
    ServingSlotOutcome,
    admit_serving_operation,
)
from .private_online_serving_stores import ExistingStorePair, PageStoreCustody, _first_fault
from .private_page_visual_blocks import read_reviewed_page_blocks
from .private_policy_request import _call_deadline_ms
from .private_scan_profile import _roster_rows, _store_matches
from .private_visual_lookup import VisualHit, _page_identity, search_reviewed_pages
from .private_visual_search_input import _live_end, _values, bind_visual_search, eligible_pages
from .private_visual_search_response import stage_visual_search
from .provenance_records import Scope
from .raw_lexical_search import _authority

__all__ = ("stage_owned_visual_search",)

_FAILURE = "private visual search refused"


def _hit_pages(hits, eligible, rows, limit):
    if type(hits) is not tuple or len(hits) > limit:
        raise ValueError
    index = {
        image: (page, identity)
        for page, (image, identity, _, _, _) in zip(eligible, rows, strict=True)
    }
    selected = []
    seen = set()
    previous = None
    for hit in hits:
        if type(hit) is not VisualHit or type(hit.image_id) is not str:
            raise ValueError
        page, (scope, manifest, work_key) = index[hit.image_id]
        if (
            type(hit.scope) is not Scope or hit.scope != scope
            or type(hit.revision_id) is not str or hit.revision_id != scope.revision_id
            or type(hit.page_number) is not int or hit.page_number != page.work.binding.page_number
            or type(hit.manifest_id) is not str or hit.manifest_id != manifest
            or type(hit.work_key) is not str or hit.work_key != work_key
            or type(hit.score) is not float or not isfinite(hit.score) or hit.score <= 0
            or hit.image_id in seen
        ):
            raise ValueError
        key = (-hit.score, hit.revision_id, hit.page_number)
        if previous is not None and key <= previous:
            raise ValueError
        previous = key
        seen.add(hit.image_id)
        selected.append(page)
    return tuple(selected)


def stage_owned_visual_search(
    handoff, *, reader, request_id, restrictions, end, pool, pages, page_records,
    store_roots, revision_bindings, byte_ceiling, body_cap_bytes, authorize_search, current,
    authorize_layout=None,
) -> http.HTTPResponseStaged | http.HTTPResponseStagingRefused:
    """Stage local lexical hits after owned source verification and release approval.

    The supervisor owns the independently pinned roster and current profile
    check. Reader scope and original verification remain separate from lookup
    and release approval. Layout disclosure requires independent approval for
    each selected layout page. No usable response leaves a busy page lease or slot.
    """
    supplied = suffix = bound = admission = record = envelope = None
    staged = slot = held_pair = fault = None
    try:
        if (
            not _live_end(end) or type(pool) is not ServingOperationSlots
            or type(page_records) is not ServingPages
            or type(store_roots) is not ServingStoreRootsConfig
            or type(revision_bindings) is not dict
            or type(pages) is not tuple or not 1 <= len(pages) <= 32
            or type(byte_ceiling) is not int or byte_ceiling < 1
            or type(body_cap_bytes) is not int or body_cap_bytes < 1
            or not callable(authorize_search) or not callable(current)
            or (authorize_layout is not None and not callable(authorize_layout))
        ):
            raise ValueError
        custody, inventory = page_records.custody, page_records.inventory
        if (
            type(custody) is not PageStoreCustody or not custody._initialized()
            or custody.pair is not None or custody._reservation.locked()
            or type(inventory) is not PageInventory
        ):
            raise ValueError
        reservation = custody._reservation
        index, spans = inventory._pages, inventory._span_pages
        roles = (store_roots.originals, store_roots.derived, store_roots.snapshots)
        for path in roles:
            ServingStoreRootsConfig._check_path(path)
        root = Path(roles[0])
        from .private_visual_lookup import _pin_reviewed_pages

        for page in pages:
            _page_identity(page)
        roster_matches = _pin_reviewed_pages(pages)
        revisions = revision_bindings.copy()
        cap = min(byte_ceiling, body_cap_bytes)
        bound = bind_visual_search(
            handoff, reader=reader, request_id=request_id, restrictions=restrictions, end=end,
        )
        admission = bound.admission
        request, operation = admission.request, admission.operation
        record, envelope = operation.admission, handoff.envelope
        supplied, suffix = handoff.supplied_form, handoff.unconsumed_suffix
        input_end, consumed = handoff.end, handoff.consumed_prefix_bytes
        frozen = (
            bound, envelope, admission, request, operation, record, record.selection, record.policy,
        )
        snapshots = tuple(_values(value) for value in frozen)
        question, effective, limit = bound.question, bound.restrictions, bound.limit
        authority = _authority(record.grants, restrictions)
        effective_snapshot = _authority(None, effective)[1]
        grants = authority[0]
        eligible = eligible_pages(bound, pages)
        rows = _roster_rows(
            eligible, inventory, None, revision_bindings, byte_ceiling, body_cap_bytes,
        )
        original_rows = deepcopy(rows)
        page_index = {row[0]: row[2] for row in rows}
        eligible_identities = tuple(row[1] for row in rows)
        hits = hit_pages = hit_snapshot = ()
        layout_pages = []

        def unchanged(originals):
            return (
                monotonic() < end and handoff.route_admission is admission
                and handoff.envelope is envelope and handoff.end is input_end
                and handoff.supplied_form is supplied and handoff.unconsumed_suffix is suffix
                and handoff.consumed_prefix_bytes is consumed
                and all(
                    all(a is b for a, b in zip(_values(value), saved, strict=True))
                    for value, saved in zip(frozen, snapshots, strict=True)
                )
                and record._reader is reader and record._invalid is False
                and _authority(record.grants, restrictions) == authority
                and _authority(None, effective)[1] == effective_snapshot
                and (store_roots.originals, store_roots.derived, store_roots.snapshots) == roles
                and page_records.inventory is inventory and page_records.custody is custody
                and custody._initialized() and custody._reservation is reservation
                and inventory._pages is index and inventory._span_pages is spans
                and revision_bindings.keys() == revisions.keys()
                and all(revision_bindings[key] is value for key, value in revisions.items())
                and roster_matches() is True
                and all(
                    inventory.lookup(image) is prepared and prepared == saved[2]
                    and revision == saved[4]
                    for (image, _, prepared, _, revision), saved
                    in zip(rows, original_rows, strict=True)
                )
                and (
                    (custody.pair is None and not reservation.locked()) if originals is None else (
                        type(held_pair) is ExistingStorePair and custody.pair is held_pair
                        and held_pair.original is originals and held_pair.derived is None
                        and held_pair.end is end and reservation.locked()
                        and _store_matches(originals, root)
                    )
                )
                and monotonic() < end
            )

        def live(originals=None):
            return (
                unchanged(originals) and record.recheck(deadline_ms=_call_deadline_ms(end)) is True
                and unchanged(originals) and current(end) is True and unchanged(originals)
                and record.recheck(deadline_ms=_call_deadline_ms(end)) is True
                and unchanged(originals)
            )

        def approved(selected, phase, originals=None):
            return (
                live(originals) and authorize_search(selected, question, phase, end) is True
                and live(originals)
            )

        def verify_originals(selected, originals):
            verified = set()
            for page in selected:
                revision_id = page.revision.revision_id
                if revision_id in verified:
                    continue
                image = page.work.binding.image_ref.image_id
                if not live(originals) or read_original_page(
                    image, supplied, reader, restrictions=effective, end=end,
                    originals=originals, record=page_index[image], max_bytes=body_cap_bytes,
                ) is None:
                    raise ValueError
                verified.add(revision_id)
            if not live(originals):
                raise ValueError

        def release_approved(originals=None):
            return (
                hits == hit_snapshot and approved(hit_pages, "release", originals)
                and hits == hit_snapshot
            )

        def layout_approved(page, originals=None):
            return (
                hits == hit_snapshot and live(originals)
                and authorize_layout(page, question, end) is True
                and live(originals) and hits == hit_snapshot
            )

        def verify(originals):
            nonlocal staged, held_pair, hits, hit_pages, hit_snapshot
            held_pair = custody.pair
            verify_originals(eligible, originals)

            checked_candidates = None
            candidates_match = None

            def lookup_approved(candidates, cutoff):
                nonlocal checked_candidates, candidates_match
                if cutoff is not end:
                    return False
                if candidates is not checked_candidates:
                    if tuple(_page_identity(page) for page in candidates) != eligible_identities:
                        return False
                    candidates_match = _pin_reviewed_pages(candidates)
                    checked_candidates = candidates
                # Retain structure only. Each invocation still checks live approval.
                return candidates_match() is True and approved(eligible, "lookup", originals)

            hits = search_reviewed_pages(
                roles[1], eligible, question, grants=grants, restrictions=effective,
                authorize=lookup_approved, end=end, k=limit,
            )
            hit_pages = _hit_pages(hits, eligible, rows, limit)
            hit_snapshot = deepcopy(hits)
            fresh = []
            layouts = []
            if hit_pages:
                if not release_approved(originals):
                    raise ValueError
                verify_originals(hit_pages, originals)
                for page in hit_pages:
                    def reopen_approved(work, cutoff):
                        return work is page.work and cutoff is end and release_approved(originals)

                    layout = None
                    if authorize_layout is not None and page.work.observation_format == "layout-v1":
                        if not layout_approved(page, originals):
                            raise ValueError
                        from .private_page_layout import PageLayout
                        from .private_page_visual_blocks import read_reviewed_page_projection

                        _, blocks, layout = read_reviewed_page_projection(
                            roles[1], page.manifest_id, page.work, revision=page.revision,
                            authorize=reopen_approved, end=end,
                        )
                        if type(layout) is not PageLayout:
                            raise ValueError
                        layout_pages.append(page)
                    else:
                        _, blocks = read_reviewed_page_blocks(
                            roles[1], page.manifest_id, page.work, revision=page.revision,
                            authorize=reopen_approved, end=end,
                        )
                    fresh.append(blocks)
                    layouts.append(layout)
            if not live(originals) or hits != hit_snapshot:
                raise ValueError
            layout_options = {"layouts": tuple(layouts)} if layout_pages else {}
            staged = stage_visual_search(
                hits, hit_pages, tuple(fresh), request_id=request_id, end=end, byte_ceiling=cap,
                **layout_options,
            )
            return True

        if not live():
            raise ValueError
        slot = admit_serving_operation(admission, pool)
        if type(slot) is ServingSlotOutcome and slot.kind == _SLOT_LIMIT and live():
            return stage_serving_route_response(
                request_id, slot, end=end, body_ceiling_bytes=body_cap_bytes,
            )
        if type(slot) is not ServingOperationSlot:
            raise ValueError
        try:
            if eligible:
                if not live() or not _verify_owned_page(roles[0], custody, end, verify):
                    raise ValueError
            else:
                if not approved((), "lookup"):
                    raise ValueError
                staged = stage_visual_search(
                    (), (), (), request_id=request_id, end=end, byte_ceiling=cap,
                )
        except BaseException as exc:
            fault = exc
        try:
            slot.release()
        except BaseException as exc:
            fault = _first_fault(fault, exc)
        if fault is not None:
            raise fault
        if type(staged) not in (http.HTTPResponseStaged, http.HTTPResponseStagingRefused):
            raise ValueError
        final_current = release_approved() if hit_pages else live()
        if final_current and all(layout_approved(page) for page in layout_pages):
            return staged
    except Exception:
        pass
    finally:
        handoff = supplied = suffix = bound = admission = record = envelope = None
        staged = slot = held_pair = fault = None
    raise ValueError(_FAILURE) from None
