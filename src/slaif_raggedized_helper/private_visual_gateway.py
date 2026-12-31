"""Private Gateway association for a supervisor's independently pinned visual roster.

The caller supplies current qualification and counting approvals. The online
status record is used only to associate the Gateway with the roster digest,
reader epoch and trusted scopes. It does not describe native serving readiness.
Roster verification, review and per-request authorization belong to their owners.
"""

from collections.abc import Callable
from dataclasses import dataclass

from . import private_online_serving_status as status
from .config import GeneratorConfig, ServingStoreRootsConfig
from .context_command_input import _check_end
from .policy_selection import PolicySelection
from .private_online_serving_gateway import ServingGatewayBudget, prepare_serving_gateway
from .private_online_serving_gateway_current_file import read_approved_serving_gateway_current
from .private_online_serving_pages import ServingPages
from .private_online_serving_plan import ServingPlanReference, _valid_pin
from .private_online_serving_policy_observation import (
    _capture_startup_policy_selection,
    _startup_policy_selection_matches,
)
from .private_policy_capture import PolicyCaptureReader
from .private_scan_plan import ScanPlanApproval, bind_scan_profile
from .private_scan_profile import ScanProfile
from .private_scan_selection_profile import _hold_layout_review

__all__ = ("VisualGateway", "prepare_visual_gateway")

_FAILURE = "private visual Gateway refused"


@dataclass(frozen=True, slots=True, repr=False)
class VisualGateway:
    """Bound scan inputs and a fresh, operation-bounded evidence check."""

    profile: ScanProfile
    policy_epoch: int
    _check_current: Callable[[float], bool]

    def __repr__(self) -> str:
        return "VisualGateway(<redacted>)"

    def current(self, end: float) -> bool:
        """Observe the original reference and reader under a new absolute end."""
        try:
            _check_end(end)
            matches = self._check_current(end)
            _check_end(end)
            return matches is True
        except Exception:
            return False


def prepare_visual_gateway(
    approval: ScanPlanApproval,
    *,
    config: GeneratorConfig,
    roster_sha256: str,
    reference: ServingPlanReference,
    reader: PolicyCaptureReader,
    code_scope: str,
    model_scope: str,
    runtime_scope: str,
    text_budget: ServingGatewayBudget,
    page_records: ServingPages,
    store_roots: ServingStoreRootsConfig,
    output_reserve: int,
    deadline_seconds: float,
    end: float,
    api_key: str | None = None,
) -> VisualGateway:
    """Bind the Gateway, scan profile and optional review without running the callbacks."""
    try:
        _check_end(end)
        if (
            type(approval) is not ScanPlanApproval
            or not _valid_pin(roster_sha256)
            or not _valid_pin(approval.plan_sha256)
            or approval.plan_sha256 != roster_sha256
            or type(config) is not GeneratorConfig
            or type(reference) is not ServingPlanReference
            or not _valid_pin(reference.sha256)
            or type(reader) is not PolicyCaptureReader
        ):
            raise ValueError
        path = ServingStoreRootsConfig._check_path(reference.path)
        pin = reference.sha256
        reader_root = reader._root
        approval_pin = approval.plan_sha256
        review_matches = _hold_layout_review(approval)

        def association_unchanged() -> bool:
            return (
                type(reference.path) is str and reference.path == path
                and type(reference.sha256) is str and reference.sha256 == pin
                and type(reader._root) is str and reader._root == reader_root
                and approval.plan_sha256 is approval_pin and review_matches(approval)
            )

        initial = _capture_startup_policy_selection(reader, end)
        if type(initial) is not PolicySelection or not association_unchanged():
            raise ValueError
        route = status.nominal_route_evidence(config.route)
        selection = status.ServingStatusSelection(
            serving_mode=status.SERVING_MODE_ONLINE, snapshot_id="sha256:" + roster_sha256,
            policy_epoch=initial.generation, route_identity=route.route_identity,
            code_scope=code_scope, model_scope=model_scope, runtime_scope=runtime_scope,
        )
        evidence = read_approved_serving_gateway_current(path, pin, end)
        if not association_unchanged():
            raise ValueError
        prepared = prepare_serving_gateway(
            config, selection, route, end=end, budget=text_budget, current=evidence,
            api_key=api_key,
        )
        if not association_unchanged():
            raise ValueError
        profile = bind_scan_profile(
            approval, plan_sha256=roster_sha256, prepared_gateway=prepared, selection=selection,
            page_records=page_records, store_roots=store_roots, output_reserve=output_reserve,
            deadline_seconds=deadline_seconds, end=end,
        )
        if type(profile) is not ScanProfile or not review_matches(profile):
            raise ValueError

        def bound():
            return (
                gateway.profile is profile and gateway._check_current is check_current
                and review_matches(profile)
            )

        def check_current(operation_end: float) -> bool:
            return (
                association_unchanged() and bound()
                and read_approved_serving_gateway_current(path, pin, operation_end) == evidence
                and _startup_policy_selection_matches(reader, initial, operation_end)
                and association_unchanged() and bound()
            )

        gateway = VisualGateway(profile, initial.generation, check_current)
        if not check_current(end):
            raise ValueError
        _check_end(end)
        return gateway
    except Exception:
        pass
    finally:
        api_key = None
    raise ValueError(_FAILURE) from None
