"""Trusted scan-answer opt-in for one supervised connected stream.

The supervisor owns the reviewed roster and the local usage observer.
Staging can borrow an original store or lease one through the serving page
holder, with separate roots for originals and derived observations.
The profile stages a response without creating a listener or authorizing
a later image request.
"""

from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass, replace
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
from .private_online_page_read import (
    OriginalPageReadRecord,
    _verify_owned_page,
    read_original_page,
)
from .private_online_revision_binding import RevisionBinding
from .private_online_serving_pages import ServingPages
from .private_online_serving_slots import ServingOperationSlots, ServingSlotOutcome, _SLOT_LIMIT
from .private_online_serving_stores import PageStoreCustody
from .private_page_visual_blocks import _check_revision
from .private_policy_request import _call_deadline_ms
from .private_scan_handoff import bind_scan_handoff
from .private_scan_serving import (
    LayoutCitation,
    LayoutReview,
    ServedScan,
    _pin_choices,
    execute_scan_answer,
)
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
    layout_review: LayoutReview | None = None
    approve_literal: Callable[[ReviewedPage, str, bytes, float], bool] | None = None


def _pin_layout_review(
    review: LayoutReview | None,
) -> Callable[[LayoutReview | None], bool]:
    """Pin the exact review and both approval callables at an ownership boundary."""
    if review is None:
        return lambda candidate: candidate is None
    if type(review) is not LayoutReview:
        raise ValueError
    choices, answer = review.approve_choices, review.approve_answer
    if not callable(choices) or not callable(answer):
        raise ValueError

    def matches(candidate):
        return (
            candidate is review and type(candidate) is LayoutReview
            and candidate.approve_choices is choices and candidate.approve_answer is answer
        )

    return matches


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

        literal = profile.approve_literal
        if literal is not None and not callable(literal):
            raise ValueError
        layout_review = profile.layout_review
        review_matches = _pin_layout_review(layout_review)
        root_text = profile.root
        root = Path(root_text)
        original_root = root
        serving_pages = custody = reservation = span_index = roles = owner_pair = None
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
                and profile.approve_literal is literal
                and review_matches(profile.layout_review)
                and budget.observe is observer
                and all(a is b for a, b in zip(callbacks, live_callbacks, strict=True))
                and fields() == snapshot and roster_unchanged()
                and (not owned or owned_unchanged())
                and (held is None or _store_matches(held, original_root))
                and (
                    not owned or held is None
                    or (custody.pair is owner_pair and owner_pair.original is held
                        and reservation.locked())
                )
            )

        def current(held=None, cutoff=end):
            return (
                type(cutoff) is float and monotonic() < cutoff <= end and unchanged(held)
                and record.recheck(deadline_ms=_call_deadline_ms(cutoff)) is True
                and unchanged(held) and monotonic() < cutoff
            )

        def release_current(owner):
            return current(owner) and (
                not owned or (custody.pair is None and not reservation.locked())
            )

        def stage(held):
            selected = literal_support = None

            def original_identity():
                entry = original_root.stat(follow_symlinks=False)
                return entry.st_dev, entry.st_ino

            original_pin = original_identity() if literal is not None else None

            def approve_literal(page, admitted_question, citation, cutoff):
                nonlocal literal_support
                if (
                    type(admitted_question) is not str or admitted_question != question
                    or type(citation) is not bytes or cutoff is not end or not current(held)
                ):
                    raise ValueError
                page_matches = _pin_reviewed_pages((page,))
                if literal_support is not None and (
                    page != literal_support[0] or citation is not literal_support[1]
                ):
                    raise ValueError
                accepted = literal(page, question, citation, cutoff) is True
                if not current(held) or not page_matches():
                    raise ValueError
                if accepted and literal_support is None:
                    literal_support = deepcopy(page), citation
                return accepted

            def review(callback, page, admitted_question, value, cutoff):
                if (
                    type(admitted_question) is not str or admitted_question != question
                    or not current(held, cutoff)
                ):
                    raise ValueError
                page_matches = _pin_reviewed_pages((page,))
                choices_match = _pin_choices(value if type(value) is tuple else (value,))
                accepted = callback(page, question, value, cutoff) is True
                if not current(held, cutoff) or not page_matches() or not choices_match():
                    raise ValueError
                return accepted

            def approve_choices(page, admitted_question, choices, cutoff):
                return review(
                    layout_review.approve_choices, page, admitted_question, choices, cutoff,
                )

            def approve_answer(page, admitted_question, choice, cutoff):
                nonlocal selected
                if not review(
                    layout_review.approve_answer, page, admitted_question, choice, cutoff,
                ):
                    return False
                selected = (deepcopy(page), replace(choice))
                return True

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
                **({} if literal is None else {"approve_literal": approve_literal}),
                **({} if layout_review is None else {
                    "layout_review": LayoutReview(approve_choices, approve_answer),
                }),
            )
            if not current(held):
                raise ValueError
            final_approval = None
            if type(result) is ServedScan:
                citation = result.citation
                if result.status == "answered" and type(citation) is LayoutCitation:
                    outcome_status = result.status
                    choice, citations = citation.choice, citation.citations
                    if selected is None or selected[1] != choice:
                        raise ValueError
                    choice_matches = _pin_choices((choice, selected[1]))

                    def support_matches():
                        return (
                            result.status is outcome_status and result.citation is citation
                            and citation.choice is choice
                            and citation.citations is citations and choice_matches()
                        )

                    def final_approval(owner):
                        page, selected_choice = selected
                        page_matches = _pin_reviewed_pages((page,))
                        if not release_current(owner) or not support_matches():
                            raise ValueError
                        accepted = layout_review.approve_answer(
                            page, question, selected_choice, end,
                        ) is True
                        if (
                            not release_current(owner) or not support_matches()
                            or not page_matches() or not accepted
                        ):
                            raise ValueError

                elif literal_support is not None:
                    page, approved_citation = literal_support
                    if result.status != "answered" or citation is not approved_citation:
                        raise ValueError
                    image_id = page.work.binding.image_ref.image_id
                    image_record = inventory.lookup(image_id)

                    def support_matches():
                        return result.status == "answered" and result.citation is approved_citation

                    def final_approval(owner):
                        from .private_scan_response import _checked_citation

                        def verify_original():
                            return read_original_page(
                                image_id, handoff.supplied_form, reader,
                                restrictions=effective, end=end, record=image_record,
                                max_bytes=body_cap_bytes, originals=owner,
                                **({"original_root": roles[0], "page_store_custody": custody}
                                   if owned else {}),
                            ) is not None

                        def evidence_matches():
                            return (
                                staged.status == 200 and staged.body is staged_body
                                and staged.head is staged_head and support_matches()
                                and original_identity() == original_pin
                            )

                        candidate = deepcopy(page)
                        page_matches = _pin_reviewed_pages((candidate,))
                        checked = _checked_citation(approved_citation, request_id)
                        expected_body = _json({
                            "request_id": request_id, "evidence_kind": "reviewed_scan",
                            "status": "answered", "answer": checked["excerpt"],
                            "citations": [checked],
                        })
                        if (
                            staged_body != expected_body or not release_current(owner)
                            or not evidence_matches() or not verify_original()
                            or not release_current(owner) or not evidence_matches()
                        ):
                            raise ValueError
                        accepted = literal(candidate, question, approved_citation, end) is True
                        if (
                            not release_current(owner) or not evidence_matches()
                            or not verify_original() or not release_current(owner)
                            or not evidence_matches() or not page_matches() or not accepted
                        ):
                            raise ValueError
                elif (
                    literal is not None and result.status == "answered" and type(citation) is bytes
                ):
                    raise ValueError

                outcome_snapshot = deepcopy(result)
                accepted = callbacks[3](request_id, result.status, result.usage, end) is True
                if (
                    not current(held) or not accepted or result != outcome_snapshot
                    or (final_approval is not None and not support_matches())
                ):
                    raise ValueError
            elif type(result) is not ServingSlotOutcome or result.kind != _SLOT_LIMIT:
                raise ValueError

            staged = _stage_response(result, request_id=request_id, end=end, byte_ceiling=cap)
            if type(staged) in (HTTPResponseStaged, HTTPResponseStagingRefused) and current(held):
                if type(staged) is HTTPResponseStaged:
                    staged_body, staged_head = staged.body, staged.head
                    return staged, final_approval
                return staged, None
            raise ValueError

        if not owned:
            staged, final_approval = stage(originals)
            if final_approval is not None:
                final_approval(originals)
            return staged
        if not current():
            raise ValueError

        def verify(held):
            nonlocal owner_pair, released
            owner_pair = custody.pair
            if type(held) is not OriginalStore or owner_pair is None:
                raise ValueError
            released = stage(held)
            return True

        if (
            _verify_owned_page(roles[0], custody, end, verify)
            and custody.pair is None and current()
        ):
            staged, final_approval = released
            if final_approval is not None:
                final_approval(None)
            return staged
    except Exception:
        pass
    finally:
        handoff = bound = admission = request = operation = record = envelope = snapshot = None
        released = record_result = None
    raise ValueError(_FAILURE) from None
