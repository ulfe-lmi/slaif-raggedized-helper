"""Prepare the private serving producer's one-document annotation job.

The trusted offline caller selects an existing bundle and one chunk, and
supplies current grants, restrictions, and operator-owned model and policy
inputs. The existing read-only loader verifies the stored originals and
derived records. A native PDF requires an operator pin from a separate
fresh comparison. Preparation rechecks the stored binding and closes both
stores before building the bounded whole-parent request from original
evidence. V1 is the default. A trusted caller may explicitly choose the
shipped V2 pair for whole-parent Gateway Responses preparation. The single
monotonic end has at most 30 seconds remaining on entry, matching the
tighter existing-store allowance, and is checked after cleanup and
reconstruction.

The result carries data for a later owned annotation resume. The resume
owner must recheck current scope, exact plan and source binding, route and
output reserve, deadline, and journal custody before dispatch or
publication. Preparation performs no PDF extraction, model or transport
work, annotation execution, or writes.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass

from . import context_bundle_inputs as bundles
from . import context_command_builder as commands
from . import context_job_plan as plans
from . import provenance_records as provenance
from .context_generation import (
    ANNOTATION_TEMPLATE_ID_V1,
    ParentRequestBuilder,
    Sampling,
)
from .context_order_labels import ANNOTATION_TEMPLATE_ID_V2
from .private_policy_capture import _root_path_ok
from .schema import Capability, ModelIdentity

_MAX_REMAINING = 30.0
_now = time.monotonic


class ServingDocumentJobRefused(ValueError):
    """Fixed input-free refusal for ordinary preparation failures."""

    def __init__(self) -> None:
        super().__init__("private serving document job refused")


@dataclass(frozen=True, repr=False, slots=True)
class PreparedServingDocumentJob:
    """One reconstructed plan and its verified in-memory inputs."""

    plan: plans.JobPlan
    inputs: bundles.BundleInputs
    builder: ParentRequestBuilder


def _remaining(end: float) -> float:
    if type(end) is not float or not math.isfinite(end):
        raise ServingDocumentJobRefused()
    remaining = end - _now()
    if not 0.0 < remaining <= _MAX_REMAINING:
        raise ServingDocumentJobRefused()
    return remaining


def _admit_operator_inputs(model, sampling, output_reserve, policy, runtime) -> None:
    if (
        type(model) is not ModelIdentity
        or type(sampling) is not Sampling
        or type(output_reserve) is not int
        or output_reserve < 1
        or not commands._digest(policy)
        or (runtime is not None and not commands._digest(runtime))
    ):
        raise ServingDocumentJobRefused()

    ModelIdentity.model_validate(
        {
            "name": model.name,
            "adapter": model.adapter,
            "revision": model.revision,
            "declared_capabilities": model.declared_capabilities,
        },
        strict=True,
    )
    if Capability.JSON_MODE not in model.declared_capabilities:
        raise ServingDocumentJobRefused()
    Sampling(sampling.temperature, sampling.top_p, sampling.max_output_tokens)


def prepare_serving_document_job(
    original_root: str,
    derived_root: str,
    bundle_id: str,
    target_chunk_id: str,
    *,
    grants: provenance.Grants,
    restrictions: provenance.Restrictions | None,
    model: ModelIdentity,
    sampling: Sampling,
    output_reserve: int,
    policy: str,
    end: float,
    runtime: str | None = None,
    native_page_sha256: str | None = None,
    template_id: str = ANNOTATION_TEMPLATE_ID_V1,
) -> PreparedServingDocumentJob:
    """Build and reconstruct the exact v2 prepare plan for one verified chunk."""
    try:
        _remaining(end)
        if not _root_path_ok(original_root) or not _root_path_ok(derived_root):
            raise ServingDocumentJobRefused()
        _admit_operator_inputs(model, sampling, output_reserve, policy, runtime)
        if type(template_id) is not str or template_id not in commands._ANNOTATION_TEMPLATES:
            raise ServingDocumentJobRefused()
        if template_id == ANNOTATION_TEMPLATE_ID_V2 and model.adapter != "gateway-responses":
            raise ServingDocumentJobRefused()
        instruction, _ = commands._ANNOTATION_TEMPLATES[template_id]
        with bundles.verified_bundle_inputs(
            original_root,
            derived_root,
            bundle_id,
            target_chunk_id,
            grants=grants,
            restrictions=restrictions,
            native_page_sha256=native_page_sha256,
            end=end,
        ) as inputs:
            pass
        builder = ParentRequestBuilder(
            inputs.registry,
            grants=inputs.grants,
            restrictions=inputs.restrictions,
            model=model,
            template_id=template_id,
            instruction=instruction,
            sampling=sampling,
            deadline_seconds=_remaining(end),
        )
        _remaining(end)
        request = builder.build_request(
            inputs.revision.revision_id, inputs.dependency.extraction_id,
            inputs.blocks, inputs.target,
        )
        _remaining(end)
        plan = plans.build_job_plan(
            request, inputs.target, template_id=template_id,
            policy=policy, runtime=runtime, purpose="prepare",
        )
        rebuilt = commands.rebuild_command(
            inputs, plan.plan_bytes, model=model, policy=policy, runtime=runtime,
            output_reserve=output_reserve, end=end, template_id=template_id, clock=_now,
        )
        _remaining(end)
        return PreparedServingDocumentJob(plan, inputs, rebuilt)
    except Exception:
        pass
    raise ServingDocumentJobRefused() from None
