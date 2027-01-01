"""Trusted scan-answer opt-in for one supervised connected stream.

The supervisor owns the reviewed roster and the local usage observer.
Staging can borrow an original store or lease one through the serving page
holder, with separate roots for originals and derived observations.
The profile stages a response without creating a listener or authorizing
a later image request.
"""

from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass
from math import isfinite
import os
from pathlib import Path
from stat import S_ISDIR
from time import monotonic

from .config import GeneratorConfig, ServingStoreRootsConfig
from .model_clients.gateway import (
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from .model_clients.transport import GatewayTransport
from .private_online_http_response import HTTPResponseStaged, HTTPResponseStagingRefused
from .private_online_page_image import (
    OriginalPageImageBinding,
    _matches_page_png,
    _MAX_PNG_BYTES,
)
from .private_online_page_inventory import PageInventory
from .private_online_page_read import OriginalPageReadRecord, _verify_owned_page
from .private_online_revision_binding import RevisionBinding
from .private_online_serving_pages import ServingPages
from .private_online_serving_slots import ServingOperationSlots, ServingSlotOutcome, _SLOT_LIMIT
from .private_online_serving_stores import PageStoreCustody
from .private_page_visual_blocks import _check_revision
from .private_policy_request import _call_deadline_ms
from .private_scan_handoff import bind_scan_handoff
from .private_scan_serving import ServedScan, execute_scan_answer
from .private_visual_lookup import ReviewedPage, _page_identity, _pin_reviewed_pages
from .provenance_records import Scope
from .schema import CompletionOutcome, ModelIdentity, UsageMetrics
from .source_admission import OriginalStore, Revision
from .source_evidence import _json

_FAILURE = "private scan profile refused"


@dataclass(frozen=True, slots=True, repr=False, kw_only=True)
class ScanProfile:
    root: str
    pages: tuple[ReviewedPage, ...]
    inventory: PageInventory
    authorize: Callable[[tuple[ReviewedPage, ...], str, float], bool]
    allow_image: Callable[[ReviewedPage, str, float], bool]
    approve_citation: Callable[[ReviewedPage, str, float], bool]
    model: ModelIdentity
    projector_fingerprint: str
    config: GeneratorConfig
    transport: GatewayTransport
    budget: GatewayRenderedBudgetRoute
    record_usage: Callable[[str, str, UsageMetrics | None, float], bool]
    record_result: (
        Callable[[str, CompletionOutcome, UsageMetrics | None, float], bool] | None
    ) = None


def _store_matches(originals, root):
    if type(originals) is not OriginalStore or originals.root != root:
        return False
    if originals._existing:
        if originals._closed or originals._pid != os.getpid() or monotonic() >= originals._end:
            return False
        held = os.fstat(originals._root_fd)
    else:
        held = os.fstat(originals._fd)
    named = root.stat(follow_symlinks=False)
    return (
        S_ISDIR(named.st_mode)
        and (held.st_dev, held.st_ino) == (named.st_dev, named.st_ino)
    )


def _roster_rows(pages, inventory, page_records, revision_bindings, byte_ceiling, body_cap_bytes):
    rows = []
    for page in pages:
        identity = _page_identity(page)
        scope, _, _ = identity
        _check_revision(page.revision, page.work)
        binding = page.work.binding
        if type(binding) is not OriginalPageImageBinding:
            raise ValueError
        image_id = binding.image_ref.image_id
        record = inventory.lookup(image_id)
        borrowed = record if page_records is None else page_records.get(image_id)
        revision = revision_bindings.get(scope.revision_id)
        if (
            type(record) is not OriginalPageReadRecord
            or type(borrowed) is not OriginalPageReadRecord or borrowed != record
            or type(record.revision) is not Revision or record.revision != page.revision
            or type(revision) is not RevisionBinding or type(revision.revision) is not Revision
            or type(revision.scope) is not Scope or revision.scope != scope
            or revision.revision != page.revision
            or type(record.binding) is not OriginalPageImageBinding or record.binding != binding
            or type(borrowed.binding) is not OriginalPageImageBinding
            or type(borrowed.revision) is not Revision
            or record.document_id != scope.document_id
            or type(record.scope_bytes) is not bytes or type(borrowed.scope_bytes) is not bytes
            or record.scope_bytes != _json(scope.model_dump(mode="json"))
            or not 0 < page.revision.source.size <= byte_ceiling
            or type(record.png) is not bytes or type(borrowed.png) is not bytes
            or not 33 <= len(record.png) <= min(body_cap_bytes, _MAX_PNG_BYTES)
            or not _matches_page_png(record.png, binding)
        ):
            raise ValueError
        rows.append((image_id, identity, record, borrowed, revision))
    if len({row[0] for row in rows}) != len(rows):
        raise ValueError
    return tuple(rows)


def _stage_response(result, *, request_id, end, byte_ceiling):
    from .private_scan_response import stage_scan_response

    return stage_scan_response(result, request_id=request_id, end=end, byte_ceiling=byte_ceiling)


def stage_profile_answer(
    handoff, *, scan_profile, reader, request_id, restrictions, end, pool, originals,
    page_records, revision_bindings, byte_ceiling, body_cap_bytes,
) -> HTTPResponseStaged | HTTPResponseStagingRefused:
    """Stage one private reviewed-scan answer with a borrowed original store."""
    try:
        return _stage_profile_answer(
            handoff, scan_profile=scan_profile, reader=reader, request_id=request_id,
            restrictions=restrictions, end=end, pool=pool, originals=originals,
            page_records=page_records, revision_bindings=revision_bindings,
            byte_ceiling=byte_ceiling, body_cap_bytes=body_cap_bytes,
        )
    finally:
        handoff = None


def stage_owned_profile_answer(
    handoff, *, scan_profile, reader, request_id, restrictions, end, pool, store_roots,
    store_root, page_records, revision_bindings, byte_ceiling, body_cap_bytes,
) -> HTTPResponseStaged | HTTPResponseStagingRefused:
    """Stage a reviewed-scan answer after the owned original store settles."""
    try:
        return _stage_profile_answer(
            handoff, scan_profile=scan_profile, reader=reader, request_id=request_id,
            restrictions=restrictions, end=end, pool=pool, originals=None,
            page_records=page_records, revision_bindings=revision_bindings,
            byte_ceiling=byte_ceiling, body_cap_bytes=body_cap_bytes,
            owned=True, store_roots=store_roots, store_root=store_root,
        )
    finally:
        handoff = None


def _stage_profile_answer(
    handoff, *, scan_profile, reader, request_id, restrictions, end, pool, originals,
    page_records, revision_bindings, byte_ceiling, body_cap_bytes,
    owned=False, store_roots=None, store_root=None,
):
    bound = admission = request = operation = record = envelope = snapshot = released = None
    record_result = None
    try:
        if type(scan_profile) is ScanProfile:
            record_result = scan_profile.record_result
            if record_result is not None and not callable(record_result):
                raise ValueError
        bound = bind_scan_handoff(
            handoff, reader=reader, request_id=request_id, restrictions=restrictions, end=end,
        )
        profile = scan_profile
        if (
            type(profile) is not ScanProfile
            or type(end) is not float or not isfinite(end) or not 0 < end - monotonic() <= 30
            or type(pool) is not ServingOperationSlots
            or type(profile.root) is not str or not Path(profile.root).is_absolute()
            or type(profile.pages) is not tuple or not 1 <= len(profile.pages) <= 32
            or type(profile.inventory) is not PageInventory
            or type(revision_bindings) is not dict
            or type(byte_ceiling) is not int or byte_ceiling < 1
            or type(body_cap_bytes) is not int or body_cap_bytes < 1
            or type(profile.model) is not ModelIdentity
            or type(profile.projector_fingerprint) is not str
            or type(profile.config) is not GeneratorConfig
            or type(profile.transport) is not GatewayTransport
            or type(profile.budget) is not GatewayRenderedBudgetRoute
            or type(profile.budget.observe) is not GatewayRenderedBudgetObserverWithEnd
        ):
            raise ValueError

        root_text = profile.root
        root = Path(root_text)
        original_root = root
        serving_pages = custody = reservation = span_index = roles = None
        if owned:
            if (
                type(store_roots) is not ServingStoreRootsConfig or type(store_root) is not str
                or type(page_records) is not ServingPages
                or page_records.inventory is not profile.inventory
                or type(page_records.custody) is not PageStoreCustody
                or not page_records.custody._initialized()
            ):
                raise ValueError
            roles = (store_roots.originals, store_roots.derived, store_roots.snapshots)
            for path in roles:
                ServingStoreRootsConfig._check_path(path)
            if roles[1:] != (root_text, store_root):
                raise ValueError
            original_root = Path(roles[0])
            serving_pages, custody = page_records, page_records.custody
            reservation, span_index = custody._reservation, profile.inventory._span_pages
            page_records = None
        elif type(page_records) is not dict or not _store_matches(originals, root):
            raise ValueError
        admission = bound.admission
        request, operation = admission.request, admission.operation
        record, envelope, policy = operation.admission, handoff.envelope, operation.admission.policy
        question, effective = bound.question, bound.restrictions
        pages, inventory = profile.pages, profile.inventory
        model, config = profile.model, profile.config
        transport, budget = profile.transport, profile.budget
        observer = budget.observe
        callbacks = (profile.authorize, profile.allow_image, profile.approve_citation,
                     profile.record_usage, observer.callback)
        if not all(map(callable, callbacks)):
            raise ValueError

        def fields():
            return (
                handoff.supplied_form, handoff.end, handoff.consumed_prefix_bytes,
                handoff.unconsumed_suffix, envelope, request, admission.route,
                operation.required_operations, record.grants, record.principal_id,
                record.operations, record.policy_id, record.authorization_status,
                record.selection, record._expected_selection_bytes, record._owner_pid,
                restrictions, effective, model, config, vars(transport),
                profile.projector_fingerprint, budget.context_capacity,
                budget.template_build_id, budget.tokenizer_policy,
            )

        snapshot = deepcopy(fields())
        rows = _roster_rows(pages, inventory, page_records, revision_bindings,
                            byte_ceiling, body_cap_bytes)
        if owned:
            page_records = {image_id: prepared for image_id, _, prepared, _, _ in rows}
        pages_match = _pin_reviewed_pages(pages)
        row_snapshot = deepcopy(rows)
        page_index = inventory._pages

        def roster_unchanged():
            # Recheck the approved identities and the two borrowed bindings,
            # without rerendering or hashing the same PNG on each callback.
            return pages_match() is True and all(
                page.work.binding == prepared.binding and page.revision == prepared.revision
                and prepared == saved[2] and borrowed == saved[3] and revision == saved[4]
                and page_records.get(image_id) is borrowed
                and revision_bindings.get(identity[0].revision_id) is revision
                and inventory.lookup(image_id) is prepared
                for page, (image_id, identity, prepared, borrowed, revision), saved
                in zip(pages, rows, row_snapshot, strict=True)
            )

        def owned_unchanged():
            live_roles = (store_roots.originals, store_roots.derived, store_roots.snapshots)
            return (
                all(type(path) is str for path in live_roles) and live_roles == roles
                and type(profile.root) is str and profile.root == roles[1]
                and serving_pages.inventory is inventory and inventory._span_pages is span_index
                and serving_pages.custody is custody and custody._reservation is reservation
                and custody._initialized()
            )

        def unchanged(held):
            live_callbacks = (profile.authorize, profile.allow_image, profile.approve_citation,
                              profile.record_usage, observer.callback)
            return (
                handoff.route_admission is admission and handoff.envelope is envelope
                and admission.request is request and admission.operation is operation
                and operation.admission is record and record._reader is reader
                and record.policy is policy and record._invalid is False
                and bound.admission is admission and bound.restrictions is effective
                and bound.question == request.question == question
                and bound.request_id == admission.request_id == request_id
                and bound.end == admission.end == record._end == end
                and profile.root == root_text and profile.pages is pages
                and profile.inventory is inventory and inventory._pages is page_index
                and profile.model is model and profile.config is config
                and profile.transport is transport and profile.budget is budget
                and profile.record_result is record_result
                and budget.observe is observer
                and all(a is b for a, b in zip(callbacks, live_callbacks, strict=True))
                and fields() == snapshot and roster_unchanged()
                and (not owned or owned_unchanged())
                and (held is None or _store_matches(held, original_root))
            )

        def current(held=None):
            return (
                monotonic() < end and unchanged(held)
                and record.recheck(deadline_ms=_call_deadline_ms(end)) is True
                and unchanged(held) and monotonic() < end
            )

        def stage(held):
            def with_question(callback):
                def approve(value, cutoff):
                    if not monotonic() < cutoff <= end or not unchanged(held):
                        return False
                    accepted = callback(value, question, cutoff) is True
                    return unchanged(held) and monotonic() < cutoff and accepted

                return approve

            if not current(held):
                raise ValueError
            cap = min(byte_ceiling, body_cap_bytes)
            result = execute_scan_answer(
                handoff, reader=reader, request_id=request_id, restrictions=restrictions,
                end=end, pool=pool, root=profile.root, pages=pages,
                authorize=with_question(callbacks[0]), allow_image=with_question(callbacks[1]),
                approve_citation=with_question(callbacks[2]), inventory=inventory,
                originals=held, model=model, projector_fingerprint=profile.projector_fingerprint,
                config=config, transport=transport, budget=budget, byte_ceiling=cap,
                image_ceiling=body_cap_bytes,
                **({} if record_result is None else {"record_result": record_result}),
            )
            if not current(held):
                raise ValueError
            if type(result) is ServedScan:
                outcome_snapshot = deepcopy(result)
                accepted = callbacks[3](request_id, result.status, result.usage, end) is True
                if not current(held) or not accepted or result != outcome_snapshot:
                    raise ValueError
            elif type(result) is not ServingSlotOutcome or result.kind != _SLOT_LIMIT:
                raise ValueError

            staged = _stage_response(result, request_id=request_id, end=end, byte_ceiling=cap)
            if type(staged) in (HTTPResponseStaged, HTTPResponseStagingRefused) and current(held):
                return staged
            raise ValueError

        if not owned:
            return stage(originals)
        if not current():
            raise ValueError
        def verify(held):
            nonlocal released
            if type(held) is not OriginalStore:
                raise ValueError
            released = stage(held)
            return True

        if (
            _verify_owned_page(roles[0], custody, end, verify)
            and custody.pair is None and current()
        ):
            return released
    except Exception:
        pass
    finally:
        handoff = bound = admission = request = operation = record = envelope = snapshot = None
        released = record_result = None
    raise ValueError(_FAILURE) from None
