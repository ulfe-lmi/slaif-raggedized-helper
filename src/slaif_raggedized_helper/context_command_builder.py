"""Trusted whole-parent and v3 section command reconstruction (010).

Orders PAR-010-CONTEXTUALIZE-COMMAND-BUILDER-A and
PAR-010-SECTION-COMMAND-BUILDER-A.  The production reconstruction
between the separately owned command input/route and the resume owners:
from an already verified one-target
:class:`.context_bundle_inputs.BundleInputs`, the selected route's
nominal :class:`~slaif_raggedized_helper.schema.ModelIdentity`, the exact
v3 one-target section plan bytes for the explicit section entry or the
exact v2 one-target plan bytes for the established whole-parent entry,
the explicitly declared current policy and optional runtime, the selected
route's actual output reserve and the same caller monotonic end, rebuild
the real
:class:`.context_generation.ParentRequestBuilder` and prove it through the
existing pure worker admission.

- the admitted plan is DATA ONLY: the trusted configuration (the verified
  registry, the exact original, the ordered blocks and the target) comes
  from the verified bundle, the exact model/adapter/revision identity
  comes from the selected route's nominal identity (the prepared
  client's), and the annotation template and instruction are the
  shipped versioned constants selected by the trusted caller.  V2 is an
  explicit whole-parent opt-in on the gateway Responses adapter.  No raw
  instruction, model capabilities, scope or target content is sourced
  from the plan;
- each entry requires its own strict wire, the prepare purpose,
  exactly one target, the exact selected identity, the existing trusted
  template ID and instruction digest, and the plan's nominal sampling
  to be supported and within the route's actual output reserve: the
  whole-parent entry admits the v2 whole-parent wire only and the
  section entry the strict v3 section wire only, so a shape cannot
  become another mode on refusal;
- trusted reconstruction passes a verified native-page binding from
  the bundle to the whole-parent builder before worker admission;
- the shared pure worker admission
  (:func:`.context_worker._admit`) compares every rebuilt plan byte and
  the actual :class:`~slaif_raggedized_helper.jobs` JobSpec identity over
  the verified original/registry/blocks/target; the same caller end is
  kept across the operation and reasserted before the builder is
  constructed (the actual remaining duration), at the admission boundary
  (an end passed by then is refused with zero pure admission calls) and
  after the pure admission, and the builder deadline is only the finite
  positive remaining duration bounded by the current request schema;
- the admitted typed builder is returned for the existing owner to re-use
  and recheck.  No config, file, store, journal or transport activity
  happens here, and a refusal provisions no owner and produces no request
  for dispatch;
- the CLI orchestration stays outside this scope.
"""

from __future__ import annotations

import hashlib
import math
import re
import time

from . import context_bundle_inputs as cbi
from . import context_worker as cw
from . import jobs
from .context_generation import (
    ANNOTATION_INSTRUCTION_V1,
    ANNOTATION_TEMPLATE_ID_V1,
    MAX_DEADLINE_SECONDS,
    ContextualizationError,
    ParentRequestBuilder,
    Sampling,
)
from .context_job_plan import JobPlanError
from .context_order_labels import ANNOTATION_INSTRUCTION_V2, ANNOTATION_TEMPLATE_ID_V2
from .schema import ModelIdentity

__all__ = ["CommandBuilderError", "rebuild_command", "rebuild_section_command"]

_DIGEST = re.compile(r"sha256:[0-9a-f]{64}\Z")
_ANNOTATION_TEMPLATES = {
    template_id: (instruction, "sha256:" + hashlib.sha256(instruction.encode("utf-8")).hexdigest())
    for template_id, instruction in (
        (ANNOTATION_TEMPLATE_ID_V1, ANNOTATION_INSTRUCTION_V1),
        (ANNOTATION_TEMPLATE_ID_V2, ANNOTATION_INSTRUCTION_V2),
    )
}


class CommandBuilderError(ValueError):
    """A fixed input-free refusal at the trusted command reconstruction.

    ``code`` is one of the closed fixed codes of this module: identity,
    expired, plan, request, scope and output (the last four shared with
    the pure worker admission pass through unchanged); the message
    carries no input data.
    """

    def __init__(self, code: str) -> None:
        super().__init__("command reconstruction refused: " + code)
        self.code = code


def _digest(value: object) -> bool:
    return type(value) is str and bool(_DIGEST.fullmatch(value))


def rebuild_command(
    bundle: object,
    plan_bytes: object,
    *,
    model: object,
    policy: object,
    runtime: object,
    output_reserve: object,
    end: object,
    template_id: str = ANNOTATION_TEMPLATE_ID_V1,
    clock=time.monotonic,
) -> ParentRequestBuilder:
    """Rebuild and admit the real whole-parent command for one verified bundle.

    ``bundle`` is the already verified one-target
    :class:`.context_bundle_inputs.BundleInputs`; ``plan_bytes`` the exact
    admitted v2 one-target plan; ``model`` the selected route's
    nominal identity from the prepared client; ``policy`` and the optional
    ``runtime`` the explicitly declared current dependencies;
    ``output_reserve`` the selected route's actual output reserve and
    ``end`` the same caller monotonic end.  The trusted caller may select
    the shipped V2 pair through ``template_id``.  Returns the admitted typed
    builder for the existing owner to re-use and recheck, or raises the
    fixed content-free :class:`CommandBuilderError`; the actual first
    non-ordinary interruption is preserved with its identity.
    """
    try:
        return _rebuild(
            bundle, plan_bytes, model, policy, runtime, output_reserve, end, clock,
            template_id=template_id,
        )
    except BaseException as error:
        if not isinstance(error, Exception):
            raise
        if isinstance(error, CommandBuilderError):
            raise
        if isinstance(error, cw.ContextWorkerError):
            raise CommandBuilderError(error.code) from None
        if isinstance(error, ContextualizationError):
            raise CommandBuilderError("request") from None
        if isinstance(error, JobPlanError):
            raise CommandBuilderError("plan") from None
        if isinstance(error, jobs.JobError):
            raise CommandBuilderError("plan") from None
        raise


def rebuild_section_command(
    bundle: object,
    plan_bytes: object,
    *,
    model: object,
    policy: object,
    runtime: object,
    output_reserve: object,
    end: object,
    clock=time.monotonic,
) -> ParentRequestBuilder:
    """Rebuild and admit the real v3 section command for one verified bundle.

    ``bundle`` is the already verified one-target
    :class:`.context_bundle_inputs.BundleInputs`; ``plan_bytes`` the exact
    admitted v3 one-target section plan; ``model`` the selected route's
    nominal identity from the prepared client; ``policy`` and the optional
    ``runtime`` the explicitly declared current dependencies;
    ``output_reserve`` the selected route's actual output reserve and
    ``end`` the same caller monotonic end.  The explicit section
    invocation admits only the strict v3 section wire for one prepare
    target in the actual section-plus-references mode; the established
    whole-parent entry stays v2-only, and a shape cannot become another
    mode on refusal.  Returns the admitted typed builder for the existing
    owner to re-use and recheck, or raises the fixed content-free
    :class:`CommandBuilderError`; the actual first non-ordinary
    interruption is preserved with its identity.
    """
    try:
        return _rebuild(
            bundle,
            plan_bytes,
            model,
            policy,
            runtime,
            output_reserve,
            end,
            clock,
            plan_parse=jobs._section_plan,
        )
    except BaseException as error:
        if not isinstance(error, Exception):
            raise
        if isinstance(error, CommandBuilderError):
            raise
        if isinstance(error, cw.ContextWorkerError):
            raise CommandBuilderError(error.code) from None
        if isinstance(error, ContextualizationError):
            raise CommandBuilderError("request") from None
        if isinstance(error, JobPlanError):
            raise CommandBuilderError("plan") from None
        if isinstance(error, jobs.JobError):
            raise CommandBuilderError("plan") from None
        raise


def _rebuild(
    bundle,
    plan_bytes,
    model,
    policy,
    runtime,
    output_reserve,
    end,
    clock,
    *,
    plan_parse=jobs._plan,
    template_id=ANNOTATION_TEMPLATE_ID_V1,
) -> ParentRequestBuilder:
    # Fixed boundary: the exact trusted types and declarations before
    # anything else.
    if (
        type(bundle) is not cbi.BundleInputs
        or type(plan_bytes) is not bytes
        or type(model) is not ModelIdentity
        or type(template_id) is not str
        or template_id not in _ANNOTATION_TEMPLATES
        or not _digest(policy)
        or (runtime is not None and not _digest(runtime))
        or isinstance(output_reserve, bool)
        or not isinstance(output_reserve, int)
        or output_reserve < 1
        or type(end) is not float
        or not math.isfinite(end)
    ):
        raise CommandBuilderError("identity")
    if not clock() < end:
        raise CommandBuilderError("expired")
    instruction, instruction_sha256 = _ANNOTATION_TEMPLATES[template_id]
    # The admitted plan data: the nominal declarations only, read through
    # the entry's existing strict plan validation, never a second
    # permissive grammar.
    try:
        supplied = plan_parse(plan_bytes)
    except Exception:
        raise CommandBuilderError("plan") from None
    if (
        supplied.get("purpose") != "prepare"
        or type(supplied.get("targets")) is not list
        or len(supplied.get("targets")) != 1
        or supplied.get("template_id") != template_id
        or supplied.get("instruction_sha256") != instruction_sha256
        or supplied.get("model") != model.name
        or supplied.get("adapter") != model.adapter
        or supplied.get("model_revision") != model.revision
    ):
        raise CommandBuilderError("plan")
    if template_id == ANNOTATION_TEMPLATE_ID_V2 and (
        plan_parse is not jobs._plan or model.adapter != "gateway-responses"
    ):
        raise CommandBuilderError("request")
    # The nominal supported sampling, sourced from the plan data only.
    try:
        sampling = Sampling(
            temperature=supplied.get("temperature"),
            top_p=supplied.get("top_p"),
            max_output_tokens=supplied.get("max_output_tokens"),
        )
    except Exception:
        raise CommandBuilderError("plan") from None
    if sampling.max_output_tokens > output_reserve:
        raise CommandBuilderError("output")
    # The same caller end across the operation: the actual remaining
    # duration is checked before the builder is constructed, so an end
    # passed by then is expired, never a request refusal.
    deadline = end - clock()
    if not 0.0 < deadline:
        raise CommandBuilderError("expired")
    # Bounded by the current request schema.
    if deadline > MAX_DEADLINE_SECONDS:
        deadline = MAX_DEADLINE_SECONDS
    # The real whole-parent builder over the verified bundle records and
    # the selected route's nominal identity, on the shipped template.
    try:
        builder = ParentRequestBuilder(
            bundle.registry,
            grants=bundle.grants,
            restrictions=bundle.restrictions,
            model=model,
            template_id=template_id,
            instruction=instruction,
            sampling=sampling,
            deadline_seconds=deadline,
        )
    except ContextualizationError:
        raise CommandBuilderError("request") from None
    binding = bundle.native_page
    if binding is not None:
        if (
            plan_parse is not jobs._plan
            or type(binding) is not cbi.NativePageBinding
            or binding.dependency != bundle.dependency
        ):
            raise CommandBuilderError("scope")
        builder._native_page = binding
    # The same end is reasserted at the admission boundary: an end passed
    # by then is refused before the pure worker runs at all.
    if not clock() < end:
        raise CommandBuilderError("expired")
    # The shared pure worker admission: every rebuilt plan byte and the
    # actual JobSpec identity over the verified original/registry/blocks/
    # target, with the same trusted declarations.
    cw._admit(
        plan_bytes,
        builder,
        bundle.revision,
        bundle.registry,
        bundle.blocks,
        bundle.target,
        bundle.grants,
        bundle.restrictions,
        template_id,
        policy,
        runtime,
    )
    # The existing recheck just after the pure admission.
    if not clock() < end:
        raise CommandBuilderError("expired")
    return builder
