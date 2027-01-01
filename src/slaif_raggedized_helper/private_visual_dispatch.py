"""Private visual-only dispatch over the existing admitted connection."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from time import monotonic
from typing import TYPE_CHECKING

from . import private_online_http_response as phr
from . import private_online_refusal_wire as prw
from . import private_online_route_admission as pra
from . import private_online_serving_response as psrv
from . import private_online_serving_status as pss
from . import private_online_serving_status_route as psst
from .config import ServingStoreRootsConfig
from .private_online_http_envelope import HTTPRouteKind
from .private_online_page_inventory import PageInventory
from .private_online_request import OnlineSearchRequest
from .private_online_serving_pages import ServingPages
from .private_online_serving_stores import PageStoreCustody
from .private_policy_capture import PolicyCaptureReader
from .private_visual_search_input import _MODE

if TYPE_CHECKING:
    from .private_online_revision_binding import RevisionBinding
    from .private_scan_profile import ScanProfile
    from .private_visual_lookup import ReviewedPage


@dataclass(frozen=True, slots=True, repr=False, kw_only=True)
class VisualDispatch:
    """Trusted supervisor input in the connection's existing scan profile slot.

    Use the same reader, configured roots, serving pages and revision dict at
    the connection. Native dependencies and borrowed handles are absent. The
    guarded profile and `current` carry the supervisor's independent visual
    roster, Gateway and reader-epoch checks under the operation's original end.
    The existing answer and image owners still decide per-request authority.
    """

    profile: ScanProfile
    reader: PolicyCaptureReader
    store_roots: ServingStoreRootsConfig
    page_records: ServingPages
    revision_bindings: dict[str, RevisionBinding]
    current: Callable[[float], bool]
    authorize_search: Callable[[tuple[ReviewedPage, ...], str, str, float], bool] | None = None
    authorize_layout: Callable[[ReviewedPage, str, float], bool] | None = None

    def __repr__(self) -> str:
        return "VisualDispatch(<redacted>)"


def _stage_visual_dispatch(
    handoff, request_id, end, *, visual, native_absent, stage_image, slots, reader,
    store_roots, store_root, page_records, revision_bindings, restrictions,
    byte_ceiling, body_cap_bytes,
):
    profile = inventory = custody = reservation = observe = roles = staged = None
    authorize_search = authorize_layout = pages = admission = request = None
    try:
        route = handoff.envelope.route
        if route is HTTPRouteKind.HEALTH:
            return psst.serve_status_route(handoff, end=end, body_cap_bytes=body_cap_bytes)
        if route is HTTPRouteKind.READINESS:
            refused = psst._admit_status_handoff(handoff)
            if refused is None:
                refused = psst._admit_status_end(handoff, end)
            if refused is not None:
                return refused

        def unavailable():
            return psrv.stage_serving_route_response(
                request_id, prw.make_profile_unavailable_refusal(request_id),
                end=end, body_ceiling_bytes=body_cap_bytes,
            )

        def missing():
            return psrv.stage_serving_route_response(
                request_id,
                prw.RouteRefusalWire(404, "source-unavailable", "resource unavailable",
                                     request_id, None),
                end=end, body_ceiling_bytes=body_cap_bytes,
            )

        if route is HTTPRouteKind.SEARCH:
            authorize_search = visual.authorize_search
            authorize_layout = visual.authorize_layout
            if not callable(authorize_search) or (
                authorize_layout is not None and not callable(authorize_layout)
            ):
                return unavailable()
        if route not in (
            HTTPRouteKind.READINESS, HTTPRouteKind.ANSWER, HTTPRouteKind.IMAGE,
            HTTPRouteKind.SEARCH,
        ):
            return missing()

        from .private_scan_profile import ScanProfile, stage_owned_profile_answer

        def matches():
            return (
                native_absent
                and type(profile) is ScanProfile and visual.profile is profile
                and type(reader) is PolicyCaptureReader and visual.reader is reader
                and type(store_roots) is ServingStoreRootsConfig
                and visual.store_roots is store_roots
                and roles is not None
                and all(getattr(store_roots, name) is path for name, path in zip(
                    ("originals", "derived", "snapshots"), roles, strict=True,
                ))
                and type(store_root) is str and store_root == roles[2]
                and type(profile.root) is str and profile.root == roles[1]
                and type(page_records) is ServingPages and visual.page_records is page_records
                and type(revision_bindings) is dict
                and visual.revision_bindings is revision_bindings
                and type(inventory) is PageInventory
                and inventory is profile.inventory and inventory is page_records.inventory
                and type(custody) is PageStoreCustody and page_records.custody is custody
                and custody._initialized() and custody._reservation is reservation
                and custody.pair is None and not reservation.locked()
                and callable(observe) and visual.current is observe
                and (route is not HTTPRouteKind.SEARCH or (
                    visual.authorize_search is authorize_search and profile.pages is pages
                    and visual.authorize_layout is authorize_layout
                ))
            )

        def current():
            try:
                return (
                    monotonic() < end and matches() and observe(end) is True
                    and matches() and monotonic() < end
                )
            except Exception:
                return False

        profile = getattr(visual, "profile", None)
        inventory = getattr(profile, "inventory", None) if type(profile) is ScanProfile else None
        if type(page_records) is ServingPages:
            custody = getattr(page_records, "custody", None)
        if type(custody) is PageStoreCustody:
            reservation = getattr(custody, "_reservation", None)
        observe = getattr(visual, "current", None)
        if type(store_roots) is ServingStoreRootsConfig and native_absent:
            try:
                roles = tuple(ServingStoreRootsConfig._check_path(getattr(store_roots, name))
                              for name in ("originals", "derived", "snapshots"))
            except (AttributeError, ValueError):
                pass
        if route is HTTPRouteKind.SEARCH and type(profile) is ScanProfile:
            pages = profile.pages
        ready = current()
        if route is HTTPRouteKind.READINESS:
            return phr.stage_http_response(
                200 if ready else 503, phr.CONTENT_STATUS,
                pss.READINESS_READY if ready else pss.READINESS_UNAVAILABLE,
                end=end, body_cap_bytes=body_cap_bytes,
            )
        if route is HTTPRouteKind.IMAGE:
            if ready:
                staged = stage_image(
                    handoff, end, page_records=page_records, revision_bindings=revision_bindings,
                    reader=reader, originals=None, store_roots=store_roots, store_root=store_root,
                    restrictions=restrictions, byte_ceiling=byte_ceiling,
                    body_cap_bytes=body_cap_bytes,
                )
                if current() and staged is not None:
                    return staged
            return missing()
        if not ready:
            return unavailable()
        if route is HTTPRouteKind.SEARCH:
            admission = handoff.route_admission
            if type(admission) is not pra.OnlineRouteAdmission:
                return unavailable()
            request = admission.request
            if type(request) is not OnlineSearchRequest:
                return unavailable()
            if request.product is not None:
                raise pra.OnlineRouteRefused("product", "product")
            mode = request.retrieval_mode
            if mode is not None and (type(mode) is not str or mode != _MODE):
                raise pra.OnlineRouteRefused("retrieval_mode", "retrieval_mode")
            from .private_visual_search import stage_owned_visual_search

            def layout_current(cutoff):
                # The search owner can hold a page lease during this check.
                return (
                    visual.authorize_layout is authorize_layout and observe(cutoff) is True
                    and visual.authorize_layout is authorize_layout
                )

            layout_options = {}
            search_current = observe
            if authorize_layout is not None:
                layout_options["authorize_layout"] = authorize_layout
                search_current = layout_current
            try:
                staged = stage_owned_visual_search(
                    handoff, reader=reader, request_id=request_id, restrictions=restrictions,
                    end=end, pool=slots, pages=pages, page_records=page_records,
                    store_roots=store_roots, revision_bindings=revision_bindings,
                    byte_ceiling=byte_ceiling, body_cap_bytes=body_cap_bytes,
                    authorize_search=authorize_search, current=search_current, **layout_options,
                )
            except ValueError:
                return unavailable()
            if type(staged) not in (phr.HTTPResponseStaged, phr.HTTPResponseStagingRefused):
                return unavailable()
            return staged if current() else unavailable()
        try:
            staged = stage_owned_profile_answer(
                handoff, scan_profile=profile, reader=reader, request_id=request_id,
                restrictions=restrictions, end=end, pool=slots, store_roots=store_roots,
                store_root=store_root, page_records=page_records,
                revision_bindings=revision_bindings,
                byte_ceiling=byte_ceiling, body_cap_bytes=body_cap_bytes,
            )
        except Exception:
            if not current():
                return unavailable()
            raise
        return staged if current() else unavailable()
    finally:
        handoff = visual = reader = store_roots = page_records = revision_bindings = None
        authorize_search = authorize_layout = pages = admission = request = None
        profile = inventory = custody = reservation = observe = roles = staged = None
