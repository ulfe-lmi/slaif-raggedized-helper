"""Bounded private named evaluation resident preparation.

This module is under construction and does not expose a product interface.

``prepare`` takes the exact admitted
:class:`private_evaluate_plan.NamedInput` and the
:class:`private_evaluate_plan.PlanConcordance` it holds, plus the
caller's one original exact finite float monotonic end, and returns the
genuine new
:class:`query_embedding.ResidentQueryEncoder` owner for the named
caller to retain before fixed entry and through cleanup.  It calls the
genuine ``private_evaluate_encoder_input.load`` exactly once for the
named declaration under the original end, keeps the exact existing
nominal definitions, runtimes, CPU worker policy, inventory ID and raw
manifest bytes, and constructs the actual resident owner through its
private fixed initialization, where the shape-only isolated session
preflight stays in its current owner.  The same end is observed at the
actual load boundary before construction, and the construction
boundary is observed inside the exact fixed initialization.  The
guarded named caller keeps its existing owners for startup, selected
policy observation, manifest semantic admission through actual stage,
expected identity and guarded evaluation; external output, case
dispatch and report publication stay in the named command
composition.  No runtime access, staging, child work, semantic
manifest admission, plan or pin selection or external result work
happens here.

Safety structure:

1. the named input must be the exact
   ``private_evaluate_plan.NamedInput`` type, the concordance the
   exact ``private_evaluate_plan.PlanConcordance`` type, and the
   concordance must be the exact one the named input holds, all
   before any end or file work; the one original exact finite float
   end keeps positive remaining time at most 30 seconds before the
   genuine encoder input load;
2. the genuine encoder input load runs exactly once for the named
   declaration under the original end, the same end is observed at
   the actual load boundary before construction, and the exact
   parsed nominal owner values and the held raw manifest bytes are
   passed unchanged to the actual resident owner's private fixed
   initialization, which observes the same end around its real
   source observation and preflight and retains the same real
   session object on the owner;
   the same end is observed immediately after the actual fixed
   initialization returns, before the owner is released, and a late
   preparation uses the actual unstarted owner's close path with the
   fixed ordinary refusal and the first non-Exception cleanup
   identity preserved;
3. the result is the actual new unstarted resident owner holding the
   original end, and every ordinary refusal - including a missing or
   malformed declaration or manifest, an invalid or late end, a
   late lower load result and a late construction return -
   normalizes to the one fixed content-free
   :class:`ResidentPreparationError` with explicit cause and context
   suppression while the replaced ordinary exception is not retained
   in the outer failure frame and this layer's own retained values
   are released from every retained layer frame;
4. ``BaseException`` subclasses keep their actual first interruption
   identity unchanged.
"""

import math
import time

from . import private_evaluate_encoder_input as encoder_input
from . import private_evaluate_plan as plan
from . import query_embedding as resident

__all__ = ("ResidentPreparationError", "prepare")

_MESSAGE = "private named evaluation resident preparation refused"
_MAX_REMAINING = 30.0


class ResidentPreparationError(ValueError):
    """Content-free refusal of the entire named resident preparation."""

    __slots__ = ()

    def __init__(self):
        super().__init__(_MESSAGE)


def _prepare_end(end):
    """One cooperative clock check against the original monotonic end.

    The caller's one exact finite float original monotonic end must
    keep positive remaining time at most 30 seconds; invalid and late
    values refuse with the one fixed preparation refusal and no load
    or construction cause.
    """
    if type(end) is not float or not math.isfinite(end):
        raise ResidentPreparationError() from None
    remaining = end - time.monotonic()
    if not 0.0 < remaining <= _MAX_REMAINING:
        raise ResidentPreparationError() from None


def prepare(named_input, concordance, end):
    """Prepare the actual unstarted resident owner for the named caller.

    The exact admitted named input, the exact PlanConcordance it
    holds and the one original exact finite float monotonic end are
    validated before any file work.  The genuine encoder input load
    runs exactly once for the named declaration under the original
    end, the same end is observed at the actual load boundary, and the
    exact parsed nominal owner values and the held raw manifest bytes
    construct the actual resident owner through its private fixed
    initialization; the same end is observed immediately after the
    actual fixed initialization returns, and a late preparation uses
    the actual unstarted owner's close path.  Every ordinary refusal
    normalizes to the one
    fixed content-free refusal with explicit cause and context
    suppression; ``BaseException`` subclasses keep their actual first
    interruption identity unchanged; the failure paths release this
    layer's own retained values from the preparation-owned retained
    frames.
    """
    if type(named_input) is not plan.NamedInput:
        raise ResidentPreparationError() from None
    if type(concordance) is not plan.PlanConcordance:
        raise ResidentPreparationError() from None
    if named_input.concordance is not concordance:
        raise ResidentPreparationError() from None
    encoder_record = None
    owner = None
    error = None
    try:
        _prepare_end(end)
        # Phase 1: the genuine encoder input load runs exactly once
        # for the named declaration under the identical original end;
        # the same end is observed at the actual load boundary before
        # construction (a late lower result leaves no construction).
        encoder_record = encoder_input.load(concordance.declaration, end)
        _prepare_end(end)
        # Phase 2: the actual resident owner through its private fixed
        # initialization with the exact parsed nominal owner values and
        # the held raw manifest bytes; the shape-only isolated session
        # preflight stays in its current owner.
        declaration = encoder_record.declaration
        owner = resident.ResidentQueryEncoder._init_fixed_end(
            end,
            encoder_record.manifest,
            declaration.artifact_root,
            declaration.definition,
            declaration.tokenizer_definition,
            declaration.inventory_id,
            declaration.tokenizer_runtime,
            declaration.cpu_runtime,
            worker_policy=declaration.worker_policy,
        )
        # The same end is observed immediately after the actual fixed
        # initialization returns, before the owner is released to the
        # named caller; a late preparation uses the actual unstarted
        # owner's close path, keeping the first non-Exception cleanup
        # identity ahead of the fixed ordinary refusal.
        if time.monotonic() >= end:
            try:
                owner.close()
            except BaseException as cleanup:
                if not isinstance(cleanup, Exception):
                    raise
            raise ResidentPreparationError() from None
        return owner
    except BaseException as exc:
        error = exc
    # Release this layer's own retained values from this
    # preparation-owned retained frame before propagation.
    encoder_record = None
    owner = None
    if isinstance(error, Exception):
        # One fixed ordinary refusal for every ordinary failure arm,
        # raised after the routine-exception handler has left, so this
        # boundary does not retain any caught error as cause or
        # context, and the replaced ordinary exception is not
        # retained here.
        error = None
        raise ResidentPreparationError() from None
    # The actual first interruption keeps its identity unchanged.
    raise error
