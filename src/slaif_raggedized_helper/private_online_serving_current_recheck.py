"""Recheck the current observations for a checked private text serving plan."""

from dataclasses import dataclass, field
import math

from . import private_online_serving_annotation_authority as annotation
from . import private_online_serving_gateway_current_file as gateway
from . import private_online_serving_rerank_current_file as rerank
from . import raw_snapshot_query as query
from . import raw_snapshot_selection as selection
from .context_command_input import _check_end, _digest
from .private_online_serving_gateway import ServingGatewayEvidence
from .private_online_serving_plan import _valid_pin
from .private_policy_capture import _root_path_ok
from .rerank_local_transport import RerankReadiness

__all__ = ("ServingCurrentPins", "recheck_serving_current")


@dataclass(frozen=True, slots=True)
class ServingCurrentPins:
    """Independent model observation file approvals from checked preparation."""

    gateway_path: str = field(repr=False)
    gateway_sha256: str = field(repr=False)
    rerank_path: str = field(repr=False)
    rerank_sha256: str = field(repr=False)


def recheck_serving_current(
    pins: ServingCurrentPins,
    *,
    policy_observation: annotation._BoundAnnotationPolicyObservation,
    policy: str,
    store_root: str,
    expected_snapshot_id: str,
    expected_generation: int,
    composition: query.RetainedRerankRuntime,
    end: float,
) -> bool:
    """Sample current evidence once under the original operation end.

    The caller supplies the checked plan's approvals and selected pointer,
    along with the runtime and qualifications already validated at startup.
    The samples confirm unchanged approved bytes, pointer identity and a warm
    worker with the startup fingerprints. They cover only the observed points
    in time. Worker incarnation and external changes beyond these observations
    require separate evidence.
    """
    try:
        _check_end(end)
        if (
            type(pins) is not ServingCurrentPins
            or not _root_path_ok(pins.gateway_path)
            or not _valid_pin(pins.gateway_sha256)
            or not _root_path_ok(pins.rerank_path)
            or not _valid_pin(pins.rerank_sha256)
            or not _root_path_ok(store_root)
            or not selection._startup_expectation(end, expected_snapshot_id, expected_generation)
            or not _digest(policy)
            or type(policy_observation) is not annotation._BoundAnnotationPolicyObservation
            or type(composition) is not query.RetainedRerankRuntime
        ):
            return False

        approved = policy_observation._approved
        if (
            type(approved) is not annotation.ApprovedServingAnnotationAuthority
            or not _root_path_ok(approved._path)
            or not _valid_pin(approved._expected_sha256)
            or not _digest(approved.policy)
            or approved.policy != policy
            or type(policy_observation._end) is not float
            or not math.isfinite(policy_observation._end)
        ):
            return False

        startup_worker = composition.worker
        query._check_retained_rerank_bound_facts(
            composition.definition, composition.runtime, composition.limit,
            composition.client, composition.profile, startup_worker,
            composition.policy, composition.artifact_sha256, composition.model_fingerprint,
        )

        observe_policy = annotation._bind_operation_policy_observation(policy_observation, end)
        _check_end(end)
        observed_policy = observe_policy()
        if type(observed_policy) is not str or observed_policy != policy:
            return False

        _check_end(end)
        if type(gateway.read_approved_serving_gateway_current(
            pins.gateway_path, pins.gateway_sha256, end,
        )) is not ServingGatewayEvidence:
            return False

        _check_end(end)
        if type(rerank.read_approved_serving_rerank_current(
            pins.rerank_path, pins.rerank_sha256, end,
        )) is not rerank.ServingRerankCurrentEvidence:
            return False

        _check_end(end)
        selection._confirm_selected_enriched_startup_pointer(
            end, expected_snapshot_id, expected_generation, store_root,
        )

        _check_end(end)
        worker = composition.client._readiness_fixed_end(end)
        matches = (
            type(worker) is RerankReadiness
            and type(worker.status) is str
            and worker.status == "warmed"
            and type(worker.model_fingerprint) is str
            and worker.model_fingerprint == startup_worker.model_fingerprint
            and type(worker.tokenizer_fingerprint) is str
            and worker.tokenizer_fingerprint == startup_worker.tokenizer_fingerprint
        )
        _check_end(end)
        return matches
    except Exception:
        return False
