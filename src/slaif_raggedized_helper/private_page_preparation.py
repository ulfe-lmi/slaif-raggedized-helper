"""One supervised durable attempt for an independently approved page work key.

The operator owns the stable private roots, original and producer pins,
and current phase-specific rights. Retention is provisional pending human
review. An attempt with no verified manifest requires explicit reconciliation.
The original end bounds cooperative checks and release. The legacy Derived
Store publication keeps its own 30-second timeout and can leave bytes after this end.
"""

from collections.abc import Callable
from dataclasses import dataclass
import os
import re
import stat
from typing import Literal

from .config import GeneratorConfig
from .context_command_input import _check_end
from .derived_store import Store
from .model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
    gateway_backend_fingerprint,
)
from .model_clients.transport import GatewayTransport, resolve_endpoint_url
from .private_online_page_image import _MAX_PNG_BYTES, _matches_page_png
from .private_page_attempt import PageAttempt, claim_page, record_manifest, record_result
from .private_page_observation_record import PageWork, page_work_key
from .private_page_observation_store import publish_observation, read_observation
from .private_page_transcription import (
    PageObservation,
    _checked_config,
    _transport_matches,
    observe_page,
)
from .private_policy_capture import _root_path_ok
from .schema import CompletionOutcome, UsageMetrics

_FAILURE = "private page preparation refused"
_REQUEST_ID = re.compile(r"[0-9a-f]{32}")
_MANIFEST_ID = re.compile(r"[0-9a-f]{64}")
_Phase = Literal["retain", "infer", "reopen"]


@dataclass(frozen=True, slots=True, repr=False)
class PreparedPage:
    status: Literal["retained", "reused"]
    work_key: str
    request_id: str
    manifest_id: str
    usage: UsageMetrics | None


def _private_directory(root):
    if not _root_path_ok(root):
        raise ValueError
    info = os.stat(root, follow_symlinks=False)
    if (
        not stat.S_ISDIR(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o700
        or info.st_uid != os.geteuid()
    ):
        raise ValueError
    return info.st_dev, info.st_ino


def _checked_usage(usage):
    if usage is None:
        return None
    if type(usage) is not UsageMetrics:
        raise ValueError
    return UsageMetrics.model_validate(vars(usage), strict=True)


def _publish(root, work, observation, check):
    primary = None
    try:
        with Store(root) as store:
            try:
                check()
                return publish_observation(store, work, observation)
            except BaseException as error:
                primary = error
                raise
    except BaseException:
        # The writable legacy Store can replace a body failure during close.
        if primary is not None and not isinstance(primary, Exception):
            raise primary from None
        raise


def prepare_page(
    work: PageWork,
    png: bytes,
    *,
    attempt_root: str,
    derived_root: str,
    request_id: str,
    config: GeneratorConfig,
    transport: GatewayTransport,
    budget: GatewayRenderedBudgetRoute,
    authorize: Callable[[PageWork, _Phase, float], bool],
    end: float,
) -> PreparedPage:
    """Claim, observe and retain once, or reopen a verified prior result."""
    try:
        _check_end(end)
        key = page_work_key(work)
        observation_format = work.observation_format
        if (
            type(request_id) is not str or not _REQUEST_ID.fullmatch(request_id)
            or not callable(authorize)
            or type(png) is not bytes or not 33 <= len(png) <= _MAX_PNG_BYTES
            or not _matches_page_png(png, work.binding)
        ):
            raise ValueError
        checked_config = _checked_config(config)
        route = checked_config.route
        if (
            type(budget) is not GatewayRenderedBudgetRoute
            or type(budget.observe) is not GatewayRenderedBudgetObserverWithEnd
            or not callable(budget.observe.callback)
            or type(budget.context_capacity) is not int
            or not checked_config.output_reserve_tokens < budget.context_capacity
            <= checked_config.context_expected_tokens
            or work.model.name != route.model
        ):
            raise ValueError
        endpoint = resolve_endpoint_url(route.base_url, RESPONSES_PATH)
        attempt_identity = _private_directory(attempt_root)
        derived_identity = _private_directory(derived_root)
        if attempt_identity == derived_identity:
            raise ValueError

        def check(cutoff):
            _check_end(cutoff)
            if (
                cutoff > end or page_work_key(work) != key
                or gateway_backend_fingerprint(config.route) != work.backend_fingerprint
                or not _transport_matches(transport, endpoint)
                or _private_directory(attempt_root) != attempt_identity
                or _private_directory(derived_root) != derived_identity
            ):
                raise ValueError
            _check_end(cutoff)

        def approved(phase, cutoff):
            check(cutoff)
            if authorize(work, phase, cutoff) is not True:
                raise ValueError
            check(cutoff)
            return True

        approved("retain", end)
        attempt = claim_page(attempt_root, key, request_id, end=end)
        if type(attempt) is not PageAttempt or type(attempt.created) is not bool:
            raise ValueError
        original_id = attempt.request_id
        if type(original_id) is not str or not _REQUEST_ID.fullmatch(original_id):
            raise ValueError

        if attempt.created:
            if original_id != request_id or any(
                value is not None for value in (attempt.outcome, attempt.usage, attempt.manifest_id)
            ):
                raise ValueError
            recorded = None

            def infer(binding, cutoff):
                return binding == work.binding and approved("infer", cutoff)

            def record(observed_id, outcome, usage, cutoff):
                nonlocal recorded
                _check_end(cutoff)
                if (
                    recorded is not None or type(observed_id) is not str
                    or observed_id != original_id or type(outcome) is not CompletionOutcome
                    or cutoff > end or _private_directory(attempt_root) != attempt_identity
                ):
                    raise ValueError
                copied = _checked_usage(usage)
                record_result(attempt_root, key, original_id, outcome, copied, end=cutoff)
                recorded = (outcome, copied)
                _check_end(cutoff)
                return True

            observation = observe_page(
                work.binding, png, request_id=original_id, model=work.model,
                projector_fingerprint=work.projector_fingerprint, config=checked_config,
                transport=transport, budget=budget, authorize=infer,
                record_result=record, end=end, observation_format=observation_format,
            )
            if recorded is None:
                raise ValueError
            outcome, usage = recorded
            if (
                outcome is not CompletionOutcome.TERMINAL
                or type(observation) is not PageObservation
                or observation.request_id != original_id
                or _checked_usage(observation.usage) != usage
            ):
                raise ValueError
            approved("retain", end)
            manifest = _publish(derived_root, work, observation, lambda: check(end))
            check(end)
            if type(manifest) is not str or not _MANIFEST_ID.fullmatch(manifest):
                raise ValueError
            record_manifest(attempt_root, key, original_id, manifest, end=end)
            status = "retained"
        else:
            manifest = attempt.manifest_id
            if (
                attempt.outcome is not CompletionOutcome.TERMINAL
                or type(manifest) is not str or not _MANIFEST_ID.fullmatch(manifest)
            ):
                raise ValueError
            usage = _checked_usage(attempt.usage)
            status = "reused"

        retained = read_observation(
            derived_root, manifest, work,
            authorize=lambda candidate, cutoff: candidate is work and approved("reopen", cutoff),
            end=end,
        )
        if (
            type(retained) is not PageObservation or retained.request_id != original_id
            or _checked_usage(retained.usage) != usage
        ):
            raise ValueError
        result = PreparedPage(status, key, original_id, manifest, usage)
        check(end)
        return result
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
