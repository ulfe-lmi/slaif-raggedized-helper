"""Execute one approved document annotation as a trusted offline caller.

The caller supplies separately approved authority bytes, the exact prepared job
and plan digest, the selected model and sampling, and the configured reserve.
The Gateway declaration and expected runtime scope are independently approved.
The declaration's counter must measure the exact Gateway payload under its
installed tokenizer and render policy, and must finish within its supplied end.

The caller protects the original, derived and distinct private journal roots
and their path associations throughout the operation. Policy and journal
observations are point-in-time checks. The store and journal operations have
cooperative deadline checks around them, and individual filesystem operations
may block. The synthetic loopback witness covers composition and byte parity.
It supplies a fixture count and does not qualify an installed counter, model,
native PDF execution or deployment.
"""

from __future__ import annotations

import os
import stat
from contextlib import contextmanager
from dataclasses import dataclass, replace
from hashlib import sha256
from itertools import combinations
from typing import Literal

from .config import RaggedizedConfig
from .context_command import _real_under, _root_identity
from .context_generation import Sampling
from .context_job_plan import _digest
from .context_model_route import RouteBoundaryEvidence, prepare_guarded_gateway_annotation_route
from .context_order_labels import ANNOTATION_TEMPLATE_ID_V2
from .context_resume import ContextResumeError, owned_annotation_resume
from .derived_store import HEX, Store
from .jobs import AnnotationJournal
from .private_online_serving_annotation_authority import read_approved_serving_annotation_authority
from .private_online_serving_document_job import _remaining, prepare_serving_document_job
from .private_online_serving_gateway_budget import (
    GatewayTextCountDeclaration,
    GatewayTextCounterWithEnd,
    prepare_serving_gateway_budget,
)
from .private_policy_capture import _root_path_ok
from .schema import GeneratorRequest, ModelIdentity, UsageMetrics


@dataclass(frozen=True, repr=False, slots=True)
class ServingDocumentAnnotationApproval:
    """Trusted caller pins, including the bare SHA-256 of exact plan bytes."""

    authority_path: str
    authority_sha256: str
    job_id: str
    plan_sha256: str
    model: ModelIdentity
    sampling: Sampling
    output_reserve: int
    journal_root: str
    journal_device: int
    journal_inode: int


@dataclass(frozen=True, slots=True)
class ServingDocumentAnnotationReceipt:
    """Bounded private facts from the operation and its writable-store cleanup."""

    result: Literal["COMPLETE", "RETAINED", "REFUSED"]
    resume_path: Literal["inspect", "dispatch", "reuse", "repair"] | None
    durable_status: str | None
    job_id: str | None
    plan_sha256: str | None
    container_id: str | None
    member_sha256: str | None
    count_invocations: int
    adapter_invocations: int
    usage: UsageMetrics | None
    boundary: RouteBoundaryEvidence | None
    store_cleanup: Literal["clean", "pending"] | None


class _Refused(ValueError):
    def __init__(self) -> None:
        super().__init__("private serving document annotation refused")


def _check_journal(approval: ServingDocumentAnnotationApproval) -> None:
    st = os.stat(approval.journal_root, follow_symlinks=False)
    if (
        not stat.S_ISDIR(st.st_mode)
        or stat.S_IMODE(st.st_mode) != 0o700
        or st.st_uid != os.geteuid()
        or (st.st_dev, st.st_ino) != (approval.journal_device, approval.journal_inode)
    ):
        raise _Refused()


class _ObservedCall:
    """A single selected call with an independently enforced caller allowance."""

    def __init__(self, client, allowance: int) -> None:
        self.client = client
        self.identity = client.identity
        self.allowance = allowance
        self.invocations = 0
        self.usage: UsageMetrics | None = None

    def generate(self, request: GeneratorRequest):
        if self.invocations >= self.allowance:
            raise _Refused()
        self.invocations += 1
        result = self.client.generate(request)
        self.usage = result.usage
        return result

    def boundary(self) -> RouteBoundaryEvidence:
        evidence = self.client.boundary_evidence()
        return evidence if self.allowance else replace(evidence, remaining_dispatches=0)


def run_serving_document_annotation(
    original_root: str,
    derived_root: str,
    bundle_id: str,
    target_chunk_id: str,
    *,
    approval: ServingDocumentAnnotationApproval,
    config: RaggedizedConfig,
    expected_runtime_scope: str,
    count_declaration: GatewayTextCountDeclaration,
    call_allowance: int,
    end: float,
    native_page_sha256: str | None = None,
) -> ServingDocumentAnnotationReceipt:
    """Run or inspect the approved one-target job under one absolute monotonic end.

    An ordinary failure yields a fixed refusal receipt. A non-ordinary
    interruption propagates with its identity. The receipt carries opaque job
    and plan identities only after approval matching, and carries a locator and
    accepted member digest only on verified COMPLETE with clean store release.
    """
    call = None
    count_invocations = 0
    observed = None
    job_id = plan_sha256 = container_id = member_sha256 = None
    cleanup = None
    result = "REFUSED"

    @contextmanager
    def writable_store():
        nonlocal cleanup
        store = Store(derived_root)
        cleanup = "pending"
        body_error = None
        try:
            yield store
        except BaseException as error:
            body_error = error
            raise
        finally:
            try:
                store.close()
            except BaseException as error:
                # The first interruption survives any later cleanup fault.
                if body_error is None or (
                    isinstance(body_error, Exception) and not isinstance(error, Exception)
                ):
                    raise
            else:
                cleanup = "clean"

    try:
        _remaining(end)
        if (
            type(approval) is not ServingDocumentAnnotationApproval
            or type(config) is not RaggedizedConfig
            or type(call_allowance) is not int
            or call_allowance not in (0, 1)
            or not _digest(approval.job_id)
            or type(approval.plan_sha256) is not str
            or HEX.fullmatch(approval.plan_sha256) is None
            or type(approval.model) is not ModelIdentity
            or type(approval.output_reserve) is not int
            or type(config.generator.output_reserve_tokens) is not int
            or not 0 < approval.output_reserve == config.generator.output_reserve_tokens
            or type(approval.journal_device) is not int
            or type(approval.journal_inode) is not int
            or type(count_declaration) is not GatewayTextCountDeclaration
            or type(count_declaration.count_bytes) is not GatewayTextCounterWithEnd
        ):
            raise _Refused()

        paths = (original_root, derived_root, approval.journal_root)
        if not all(_root_path_ok(path) for path in paths):
            raise _Refused()
        roots = tuple(_root_identity(path) for path in paths)
        for (left, left_id), (right, right_id) in combinations(roots, 2):
            if left_id == right_id or _real_under(left, right) or _real_under(right, left):
                raise _Refused()
        _check_journal(approval)

        authority = read_approved_serving_annotation_authority(
            approval.authority_path, approval.authority_sha256, end,
        )
        if authority is None:
            raise _Refused()

        # The approved V2 template requires both route declarations even on reuse.
        capabilities = config.generator.route.capabilities
        if authority.template_id == ANNOTATION_TEMPLATE_ID_V2 and (
            capabilities.json_mode is not True or capabilities.reasoning_none is not True
        ):
            raise _Refused()

        def observe(until: float) -> str:
            policy = authority.bind(until)()
            _check_journal(approval)
            _remaining(until)
            return policy

        def dispatch_check(dispatch_end: float) -> bool:
            return dispatch_end <= end and observe(dispatch_end) == authority.policy

        counter = count_declaration.count_bytes

        def count(payload: bytes, dispatch_end: float) -> int | None:
            nonlocal count_invocations
            count_invocations += 1
            return counter(payload, dispatch_end)

        # The operation owns a single-call ceiling, including pre-dispatch
        # transport failures that the ordinary Gateway may otherwise retry.
        gateway_config = config.generator.model_copy(update={"max_retries": 0})
        budget = prepare_serving_gateway_budget(
            gateway_config,
            expected_runtime_scope,
            replace(count_declaration, count_bytes=GatewayTextCounterWithEnd(count)),
            end=end,
        )
        client = prepare_guarded_gateway_annotation_route(
            config.model_copy(update={"generator": gateway_config}),
            end=end,
            # The selected route requires positive capacity at construction.
            # The observed call and resume both enforce zero for inspection.
            max_dispatches=1,
            rendered_budget=budget.route,
            dispatch_check=dispatch_check,
        )
        call = _ObservedCall(client, call_allowance)
        if client.identity != approval.model:
            raise _Refused()

        prepared = prepare_serving_document_job(
            original_root,
            derived_root,
            bundle_id,
            target_chunk_id,
            grants=authority.grants,
            restrictions=authority.restrictions,
            model=client.identity,
            sampling=approval.sampling,
            output_reserve=approval.output_reserve,
            policy=authority.policy,
            runtime=authority.runtime,
            end=end,
            native_page_sha256=native_page_sha256,
            template_id=authority.template_id,
        )
        plan = prepared.plan
        plan_digest = sha256(plan.plan_bytes).hexdigest()
        if plan.job_id != approval.job_id or plan_digest != approval.plan_sha256:
            raise _Refused()
        job_id, plan_sha256 = plan.job_id, plan_digest

        # The prepare entry releases both verified readers before returning.
        if _root_identity(derived_root) != roots[1] or observe(end) != authority.policy:
            raise _Refused()
        inputs = prepared.inputs
        with writable_store() as store:
            with owned_annotation_resume(
                approval.journal_root,
                plan.plan_bytes,
                prepared.builder,
                call,
                original=inputs.revision,
                registry=inputs.registry,
                approved_blocks=inputs.blocks,
                target=inputs.target,
                grants=inputs.grants,
                restrictions=inputs.restrictions,
                template_id=authority.template_id,
                policy=authority.policy,
                runtime=authority.runtime,
                call_allowance=call_allowance,
                outer_end=end,
                store=store,
                policy_observation=lambda: observe(end),
            ) as resumed:
                observed = resumed

            _remaining(end)
            if observed.durable_status == "COMPLETE":
                _check_journal(approval)
                journal_owner = AnnotationJournal(approval.journal_root)
                with journal_owner.verify_complete(plan.plan_bytes) as journal:
                    output = journal.verified_output(store)
                    if output.ref != observed.container_id or observed.job_id != job_id:
                        raise _Refused()
                    snapshot = store.load(output.ref.removeprefix("sha256:"))
                    (member,) = snapshot.members
                    container_id = output.ref
                    member_sha256 = sha256(member.data).hexdigest()
            if observe(end) != authority.policy:
                raise _Refused()
        _remaining(end)
        if container_id is not None:
            result = "COMPLETE"
        elif observed.path == "inspect" and observed.durable_status != "UNREADABLE":
            result = "RETAINED"
    except ContextResumeError as error:
        observed = getattr(error, "context_resume_outcome", None)
    except Exception:
        pass

    return ServingDocumentAnnotationReceipt(
        result=result,
        resume_path=None if observed is None else observed.path,
        durable_status=None if observed is None else observed.durable_status,
        job_id=job_id,
        plan_sha256=plan_sha256,
        container_id=container_id if result == "COMPLETE" else None,
        member_sha256=member_sha256 if result == "COMPLETE" else None,
        count_invocations=count_invocations,
        adapter_invocations=0 if call is None else call.invocations,
        usage=None if call is None else call.usage,
        boundary=None if call is None else call.boundary(),
        store_cleanup=cleanup,
    )
