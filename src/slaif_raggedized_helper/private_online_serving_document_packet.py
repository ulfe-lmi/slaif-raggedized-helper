"""Prepare one document's existing job inputs for operator review.

The caller supplies the original annotation approval, keeps all path
associations protected, and supplies one absolute monotonic end with at
most 30 seconds remaining. Authority and journal checks are point-in-time.
The config and output paths identify later command inputs.

Review the returned plan, declaration, and reference separately before
authorizing their use. Place the exact plan and declaration bytes in
operator-owned 0400 or 0600 files in protected 0700 directories that satisfy
the checked reader's ancestor rules. Independently review the config,
output root, and inventory inputs at use. Serving still requires its
current approval, selected ownership, and verified COMPLETE evidence from
the pinned journal and accepted output.
"""

from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
import os

from . import context_command_input as commands
from . import jobs
from . import private_online_serving_job_inputs as references
from . import private_online_serving_owner_inventory as inventory
from .context_command import _real_under, _root_identity
from .private_online_serving_annotation_authority import read_approved_serving_annotation_authority
from .private_online_serving_document_annotation import ServingDocumentAnnotationApproval
from .private_online_serving_document_job import _remaining, prepare_serving_document_job
from .private_policy_capture import _root_path_ok


class ServingDocumentPacketRefused(ValueError):
    """Fixed input-free refusal for ordinary packet preparation failures."""

    def __init__(self) -> None:
        super().__init__("private serving document packet refused")


@dataclass(frozen=True, repr=False, slots=True)
class PreparedServingDocumentPacket:
    """Exact in-memory bytes and the corresponding inventory input."""

    plan_bytes: bytes
    declaration_bytes: bytes
    reference: references.ApprovedServingJobInput


def _check_path_roles(roots, files):
    if not all(_root_path_ok(path) for path in (*roots, *files)):
        raise ServingDocumentPacketRefused()

    resolved_roots = tuple(os.path.realpath(path) for path in roots)
    resolved_files = tuple(os.path.realpath(path) for path in files)
    for paths in (resolved_roots, resolved_files):
        if any(_real_under(left, right) or _real_under(right, left)
               for left, right in combinations(paths, 2)):
            raise ServingDocumentPacketRefused()
    if set(resolved_roots).intersection(resolved_files):
        raise ServingDocumentPacketRefused()

    # Future declaration and plan placement stays outside the store roots.
    if any(_real_under(path, root) or _real_under(root, path)
           for path in resolved_files[:2] for root in resolved_roots):
        raise ServingDocumentPacketRefused()


def prepare_serving_document_packet(
    original_root: str,
    derived_root: str,
    bundle_id: str,
    target_chunk_id: str,
    *,
    approval: ServingDocumentAnnotationApproval,
    declaration_path: str,
    plan_path: str,
    config_path: str,
    output_root: str,
    end: float,
    native_page_sha256: str | None = None,
) -> PreparedServingDocumentPacket:
    """Reconstruct a private whole-parent Gateway packet under the original end.

    The checked authority selects the approved V1 or V2 template.
    Packet admission verifies plan and declaration inputs only. V2 command
    execution is outside this preparation contract.
    """
    try:
        _remaining(end)
        if type(approval) is not ServingDocumentAnnotationApproval:
            raise ServingDocumentPacketRefused()

        reference = references.ApprovedServingJobInput(
            declaration_path=declaration_path,
            job_id=approval.job_id,
            chunk_id=target_chunk_id,
            bundle_id=bundle_id,
            plan_sha256=approval.plan_sha256,
            model=approval.model,
            output_reserve=approval.output_reserve,
            journal_root=approval.journal_root,
            journal_identity=(approval.journal_device, approval.journal_inode),
            native_page_sha256=native_page_sha256,
        )
        references._admit_references((reference,))
        if reference.model.adapter != "gateway-responses":
            raise ServingDocumentPacketRefused()

        protected = (original_root, derived_root, approval.journal_root)
        files = (declaration_path, plan_path, config_path, approval.authority_path)
        _check_path_roles((*protected, output_root), files)
        identities = tuple(_root_identity(path) for path in protected)
        if len({identity for _, identity in identities}) != len(protected):
            raise ServingDocumentPacketRefused()

        journal = {reference.journal_root: reference.journal_identity}
        inventory._check_journal_roots(journal, end)
        authority = read_approved_serving_annotation_authority(
            approval.authority_path, approval.authority_sha256, end,
        )
        if authority is None:
            raise ServingDocumentPacketRefused()

        prepared = prepare_serving_document_job(
            original_root, derived_root, bundle_id, target_chunk_id,
            grants=authority.grants, restrictions=authority.restrictions,
            model=reference.model, sampling=approval.sampling,
            output_reserve=reference.output_reserve, policy=authority.policy,
            runtime=authority.runtime, end=end, native_page_sha256=native_page_sha256,
            template_id=authority.template_id,
        )
        plan = prepared.plan
        if (
            plan.job_id != reference.job_id
            or sha256(plan.plan_bytes).hexdigest() != reference.plan_sha256
        ):
            raise ServingDocumentPacketRefused()

        spec = jobs.make_spec(plan.plan_bytes)
        declaration_bytes = jobs._json({
            "schema": 1,
            "mode": "gateway",
            "config": config_path,
            "paths": {
                "original": original_root,
                "bundle": derived_root,
                "output": output_root,
                "journal": reference.journal_root,
                "plan": plan_path,
            },
            "bundle": reference.bundle_id,
            "parent_view_fingerprint": spec.inputs[0].ref,
            "target": reference.chunk_id,
            "grants": authority.grants.model_dump(mode="json"),
            "restrictions": (
                None if authority.restrictions is None
                else authority.restrictions.model_dump(mode="json")
            ),
            "policy": authority.policy,
            "runtime": authority.runtime,
            "adapter_allowance": 0,
            "transport_allowance": 1,
        })
        declared = commands._admit_declared_bytes(declaration_bytes, commands._validate_declaration)
        commands._admit_plan_entry(
            spec, plan.plan_bytes, reference.job_id,
            view_ref=declared.parent_view_fingerprint, target_identity=declared.target_identity,
            policy=declared.policy, runtime=declared.runtime, plan_parse=jobs._plan,
        )

        _remaining(end)
        if tuple(_root_identity(path) for path in protected) != identities:
            raise ServingDocumentPacketRefused()
        inventory._check_journal_roots(journal, end)
        if authority.bind(end)() != authority.policy:
            raise ServingDocumentPacketRefused()
        _remaining(end)
        return PreparedServingDocumentPacket(plan.plan_bytes, declaration_bytes, reference)
    except Exception:
        pass
    raise ServingDocumentPacketRefused() from None
