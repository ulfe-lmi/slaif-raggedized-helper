"""Run one supervisor's independently selected visual service on private loopback."""

from dataclasses import fields, replace
from types import MappingProxyType

from . import private_online_serving_process as process
from .config import GeneratorConfig, ServingStoreRootsConfig
from .context_command_input import _check_end
from .private_online_page_inventory import PageInventory
from .private_online_revision_binding import _valid_aggregate_read_cap
from .private_online_serving_gateway import ServingGatewayBudget
from .private_online_serving_pages import ServingPages
from .private_online_serving_plan import ServingPlanReference, _valid_pin
from .private_online_serving_slots import ServingOperationSlots
from .private_online_serving_stores import PageStoreCustody
from .private_online_serving_supply_release import _release_owner
from .private_policy_capture import PolicyCaptureReader
from .private_scan_plan import ScanPlanApproval
from .private_scan_selection import ScanSelection, _hold_scan_selection, prepare_scan_selection
from .private_scan_selection_profile import (
    _hold_answer_reviews,
    _literal_approval,
    guard_selected_profile,
)
from .private_visual_dispatch import VisualDispatch
from .private_visual_gateway import VisualGateway, prepare_visual_gateway
from .private_visual_search_input import _MODE
from .provenance_records import Restrictions

__all__ = ("run_visual_serving",)

_HOST = "127.0.0.1"


def _same_fields(original, captured):
    return all(getattr(original, field.name) is getattr(captured, field.name)
               for field in fields(captured))


def _quiescent(custody, reservation) -> bool:
    return (
        type(custody) is PageStoreCustody and custody._initialized()
        and custody._reservation is reservation and not reservation.locked()
    )


def run_visual_serving(
    selection, approval, *, config, reference, reader, code_scope, model_scope, runtime_scope,
    text_budget, page_records, store_roots, output_reserve, deadline_seconds, aggregate_read_cap,
    byte_ceiling, body_cap_bytes, port, backlog, accept_wait_seconds, operation_duration_seconds,
    stop_requested, startup_end, restrictions=None, api_key=None, authorize_search=None,
    authorize_layout=None,
) -> process.PrivateServingProcessOutcome:
    """Prepare a pinned visual roster and serve serial turns on private loopback.

    The supervisor holds the exact page owner through shutdown and any explicit
    later release. The independent roster and Gateway association are checked
    under the startup end, then under each operation's own cutoff. Source
    authorization stays with the existing connection owners. A trusted callable
    opts into reviewed search with separate lookup and release approval. Layout requires
    an additional independent search approval for the exact reviewed page. The plan
    can separately supply layout answer review callbacks. Synthetic setup
    tests exercise the composition and cleanup boundaries without a listener
    or a live Gateway.
    """
    gateway = pinned = prepared_approval = prepared_reference = guarded = dispatch = bindings = None
    custody = reservation = inventory = records = spans = primary = None
    try:
        try:
            _check_end(startup_end)
            if (
                process._admit_setup(
                    _HOST, port, backlog, accept_wait_seconds,
                    operation_duration_seconds, stop_requested,
                ) is not None
                or operation_duration_seconds > 30
                or type(selection) is not ScanSelection or type(approval) is not ScanPlanApproval
                or type(config) is not GeneratorConfig
                or type(reference) is not ServingPlanReference
                or type(reader) is not PolicyCaptureReader
                or type(text_budget) is not ServingGatewayBudget
                or type(page_records) is not ServingPages
                or type(store_roots) is not ServingStoreRootsConfig
                or (restrictions is not None and type(restrictions) is not Restrictions)
                or (api_key is not None and type(api_key) is not str)
                or (authorize_search is not None and not callable(authorize_search))
                or (authorize_layout is not None and (
                    not callable(authorize_layout) or authorize_search is None
                ))
                or not _valid_aggregate_read_cap(aggregate_read_cap)
                or type(byte_ceiling) is not int or byte_ceiling < 1
                or type(body_cap_bytes) is not int or body_cap_bytes < 1
                or type(output_reserve) is not int or output_reserve < 1
                or type(deadline_seconds) is not float or not 0 < deadline_seconds <= 30
                or any(type(scope) is not str for scope in (code_scope, model_scope, runtime_scope))
            ):
                raise ValueError
            custody, inventory = page_records.custody, page_records.inventory
            if type(custody) is PageStoreCustody:
                reservation = getattr(custody, "_reservation", None)
            if (
                not _quiescent(custody, reservation) or custody.pair is not None
                or type(inventory) is not PageInventory or inventory is not approval.inventory
                or type(inventory._pages) is not MappingProxyType
                or type(inventory._span_pages) is not MappingProxyType
                or type(approval.pages) is not tuple or not 1 <= len(approval.pages) <= 32
                or not _valid_pin(selection.expected_sha256)
                or not _valid_pin(approval.plan_sha256)
                or selection.expected_sha256 != approval.plan_sha256
                or not callable(selection.authorize_review)
            ):
                raise ValueError

            review_matches = _hold_answer_reviews(approval)
            pinned, prepared_approval, prepared_reference = (
                replace(selection), replace(approval), replace(reference),
            )
            pages = prepared_approval.pages
            records, spans = inventory._pages, inventory._span_pages
            roots = (store_roots.originals, store_roots.derived, store_roots.snapshots)
            reader_root = reader._root

            def associated():
                return (
                    _same_fields(selection, pinned)
                    and _same_fields(approval, prepared_approval)
                    and review_matches(prepared_approval)
                    and _same_fields(reference, prepared_reference)
                    and reader._root is reader_root
                    and page_records.inventory is inventory and page_records.custody is custody
                    and inventory._pages is records and inventory._span_pages is spans
                    and custody._initialized() and custody._reservation is reservation
                    and all(a is b for a, b in zip(
                        (store_roots.originals, store_roots.derived, store_roots.snapshots),
                        roots, strict=True,
                    ))
                )

            if not associated():
                raise ValueError
            roster_current = _hold_scan_selection(pinned, pages, end=startup_end)
            if not associated():
                raise ValueError

            gateway = prepare_visual_gateway(
                prepared_approval, config=config, roster_sha256=pinned.expected_sha256,
                reference=prepared_reference, reader=reader, code_scope=code_scope,
                model_scope=model_scope, runtime_scope=runtime_scope, text_budget=text_budget,
                page_records=page_records, store_roots=store_roots, output_reserve=output_reserve,
                deadline_seconds=deadline_seconds, end=startup_end, api_key=api_key,
            )
            if type(gateway) is not VisualGateway or not associated():
                raise ValueError
            gateway_profile = gateway.profile
            gateway_check = gateway._check_current

            def gateway_associated():
                return (
                    associated() and gateway.profile is gateway_profile
                    and gateway._check_current is gateway_check and review_matches(gateway_profile)
                )

            def startup_review(page, end):
                if (
                    end is not startup_end or not gateway_associated()
                    or not _quiescent(custody, reservation) or custody.pair is not None
                ):
                    return False
                allowed = pinned.authorize_review(page, end) is True
                return (
                    gateway_associated() and _quiescent(custody, reservation)
                    and custody.pair is None and allowed
                )

            if not gateway_associated():
                raise ValueError

            bindings = prepare_scan_selection(
                replace(pinned, authorize_review=startup_review), pages, inventory=inventory,
                store_roots=store_roots,
                aggregate_read_cap=aggregate_read_cap, byte_ceiling=byte_ceiling,
                body_cap_bytes=body_cap_bytes, end=startup_end,
            )

            if (
                type(bindings) is not dict or not gateway_associated()
                or not _quiescent(custody, reservation) or custody.pair is not None
                or gateway.profile.pages is not pages or gateway.profile.inventory is not inventory
            ):
                raise ValueError

            def current(end):
                try:
                    return (
                        gateway_associated() and dispatch_current() and roster_current(end) is True
                        and gateway.current(end) is True and gateway_associated()
                        and dispatch_current()
                    )
                except Exception:
                    return False

            def review_with_gateway(page, end):
                if not gateway_associated() or (guarded is not None and not dispatch_current()):
                    return False
                allowed = pinned.authorize_review(page, end) is True
                return (
                    gateway_associated()
                    and (guarded is None or dispatch_current())
                    and allowed and (page is not pages[-1] or gateway.current(end) is True)
                    and gateway_associated() and (guarded is None or dispatch_current())
                )

            def dispatch_current():
                return (
                    dispatch.profile is guarded and dispatch.current is current
                    and guarded_review_matches(guarded)
                )

            guarded = guard_selected_profile(
                gateway_profile, replace(pinned, authorize_review=review_with_gateway),
                end=startup_end,
            )
            source_review = getattr(gateway_profile, "layout_review", None)
            guarded_review = getattr(guarded, "layout_review", None)
            if (source_review is None) != (guarded_review is None) or (
                source_review is not None and source_review is guarded_review
            ):
                raise ValueError
            source_literal = _literal_approval(gateway_profile)
            guarded_literal = _literal_approval(guarded)
            if (source_literal is None) != (guarded_literal is None) or (
                source_literal is not None and (
                    source_literal is guarded_literal
                    or (guarded_review is not None and (
                        guarded_literal is guarded_review.approve_choices
                        or guarded_literal is guarded_review.approve_answer
                    ))
                )
            ):
                raise ValueError
            guarded_review_matches = _hold_answer_reviews(guarded)
            layout_options = ({} if authorize_layout is None else
                              {"authorize_layout": authorize_layout})
            dispatch = VisualDispatch(
                profile=guarded, reader=reader, store_roots=store_roots,
                page_records=page_records, revision_bindings=bindings, current=current,
                authorize_search=authorize_search, **layout_options,
            )
            slots = ServingOperationSlots(1, 1)
            if (
                not associated() or not _quiescent(custody, reservation) or custody.pair is not None
                or not current(startup_end) or not _quiescent(custody, reservation)
                or custody.pair is not None
            ):
                raise ValueError
            _check_end(startup_end)
        except Exception:
            return process.PrivateServingProcessOutcome(
                process.KIND_REFUSED, process.REASON_STARTUP,
            )

        try:
            outcome = process.serve_private_serving_process(
                _HOST, port, backlog, accept_wait_seconds=accept_wait_seconds,
                operation_duration_seconds=operation_duration_seconds,
                stop_requested=stop_requested,
                head_bound_bytes=8192, read_bound_bytes=1024, body_ceiling_bytes=4096,
                body_cap_bytes=body_cap_bytes, send_chunk_bytes=65536,
                max_result_count=32 if authorize_search is not None else 1,
                supported_retrieval_modes=frozenset({
                    _MODE if authorize_search is not None else "hybrid",
                }),
                supported_response_languages=frozenset({"en"}),
                slots=slots, originals=None, derived=None, store_root=roots[2],
                encoder=None, composition=None, expected_snapshot_id=None,
                expected_generation=None, owners=None, grants=None, restrictions=restrictions,
                template_id=None, policy=None, policy_observation=None,
                default_result_count=5 if authorize_search is not None else 1,
                count=None, budget=None, count_sequence=(), generator=None,
                output_reserve=output_reserve, deadline_seconds=deadline_seconds, support_plan=None,
                annotation_owner=None, address_owner=None, byte_ceiling=byte_ceiling,
                revision_bindings=bindings, reader=reader, store_roots=store_roots,
                page_records=page_records, scan_profile=dispatch,
            )
        except Exception:
            outcome = process.PrivateServingProcessOutcome(
                process.KIND_REFUSED, process.REASON_RUNTIME,
            )
        except BaseException as exc:
            primary = exc

        try:
            clean = (
                page_records.custody is custody and _quiescent(custody, reservation)
                and (custody.pair is None or _release_owner(custody) is True)
            )
        except Exception:
            clean = False
        except BaseException as exc:
            if primary is None:
                primary = exc
        if primary is not None:
            raise primary
        if clean and type(outcome) is process.PrivateServingProcessOutcome:
            return outcome
        return process.PrivateServingProcessOutcome(process.KIND_REFUSED, process.REASON_RUNTIME)
    finally:
        api_key = selection = approval = config = reference = reader = None
        authorize_search = authorize_layout = None
        text_budget = store_roots = page_records = None
        gateway = pinned = prepared_approval = prepared_reference = None
        guarded = dispatch = bindings = None
        custody = reservation = inventory = records = spans = primary = None
