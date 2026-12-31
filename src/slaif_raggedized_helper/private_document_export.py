"""Prepare an ordered private export of independently approved completed jobs."""

from dataclasses import dataclass
import json
import os

from . import context_command_input as commands
from . import private_document_job_review as review
from . import private_document_reopen as reopen
from . import private_document_review_cli as review_cli
from . import private_document_run_cli as run_cli
from . import private_online_serving_job_batch_file as batch_file
from .context_command import _real_under
from .derived_store import Store
from .private_online_serving_document_job import _remaining
from .private_online_serving_document_packet import (
    PreparedServingDocumentPacket,
    prepare_serving_document_packet,
)
from .private_online_serving_job_batch_wire import prepare_serving_job_batch_wire
from .private_online_serving_job_inputs import ApprovedServingJobInput
from .private_online_serving_owner_inventory import _MAX_PLAN_BYTES, _MAX_ROWS, _check_journal_roots
from .private_policy_capture import _root_path_ok

_MAX_INPUT_BYTES = 1024**2
_FIELDS = {
    "schema", "selection_path", "selection_sha256", "directory",
    "directory_device", "directory_inode", "jobs",
}
_JOB_FIELDS = {"approval_path", "approval_sha256", "job_id", "member_sha256", "output_root"}


@dataclass(frozen=True, slots=True, repr=False)
class PreparedDocumentExport:
    directory: str
    directory_identity: tuple[int, int]
    files: tuple[tuple[str, bytes], ...]
    jobs_bytes: bytes
    jobs_sha256: str


class DocumentExportRefused(ValueError):
    """Fixed refusal for an incomplete or mismatched private export."""

    def __init__(self) -> None:
        super().__init__("private document export refused")


def _read_manifest(path, pin, end):
    if not review._bare_digest(pin):
        raise DocumentExportRefused()
    raw = run_cli._read_pinned(path, pin, _MAX_INPUT_BYTES, end)
    text = raw.decode("utf-8", "strict")
    batch_file._check_structure(text)
    manifest = json.loads(
        text, object_pairs_hook=batch_file._unique_members, parse_int=batch_file._unsigned,
        parse_float=batch_file._reject_number, parse_constant=batch_file._reject_number,
    )
    if (
        type(manifest) is not dict or manifest.keys() != _FIELDS
        or type(manifest["schema"]) is not int or manifest["schema"] != 1
        or not _root_path_ok(manifest["selection_path"])
        or not review._bare_digest(manifest["selection_sha256"])
        or not _root_path_ok(manifest["directory"])
        or type(manifest["directory_device"]) is not int
        or type(manifest["directory_inode"]) is not int or manifest["directory_inode"] <= 0
    ):
        raise DocumentExportRefused()
    rows = manifest["jobs"]
    if type(rows) is not list or not 1 <= len(rows) <= _MAX_ROWS:
        raise DocumentExportRefused()
    for row in rows:
        if (
            type(row) is not dict or row.keys() != _JOB_FIELDS
            or not _root_path_ok(row["approval_path"])
            or not review._bare_digest(row["approval_sha256"])
            or not commands._digest(row["job_id"])
            or not review._bare_digest(row["member_sha256"])
            or not _root_path_ok(row["output_root"])
        ):
            raise DocumentExportRefused()
    if len({row["job_id"] for row in rows}) != len(rows):
        raise DocumentExportRefused()
    return manifest


def _check_destination(directory, protected, end):
    resolved_directory = os.path.realpath(directory)
    for path in protected:
        _remaining(end)
        if not _root_path_ok(path):
            raise DocumentExportRefused()
        resolved = os.path.realpath(path)
        if (
            _real_under(directory, path) or _real_under(path, directory)
            or _real_under(resolved_directory, resolved)
            or _real_under(resolved, resolved_directory)
        ):
            raise DocumentExportRefused()


def _prepare_packets(batch, rows, approved, directory, end):
    files, references = [], []
    total_plan_bytes = 0
    entries = zip(
        rows, approved, batch.chunk_ids, batch.approvals, batch.group.requests,
        batch.evidence, strict=True,
    )
    for index, (row, run, chunk, approval, request, evidence) in enumerate(entries, 1):
        _remaining(end)
        job_id = row["job_id"]
        if (
            approval.job_id != job_id or run["job_id"] != job_id or evidence.job_id != job_id
            or run["plan_sha256"] != approval.plan_sha256
            or evidence.plan_sha256 != approval.plan_sha256
            or evidence.accepted_member_sha256 != row["member_sha256"]
            or request.target.chunk_id != chunk
        ):
            raise DocumentExportRefused()
        plan, declaration = f"plan-{index:03d}.json", f"declaration-{index:03d}.json"
        plan_path, declaration_path = f"{directory}/{plan}", f"{directory}/{declaration}"
        reference = ApprovedServingJobInput(
            declaration_path, job_id, chunk, batch.bundle_id, approval.plan_sha256,
            approval.model, approval.output_reserve, approval.journal_root,
            (approval.journal_device, approval.journal_inode), batch.native_page_sha256,
        )
        packet = prepare_serving_document_packet(
            batch.original_root, batch.derived_root, batch.bundle_id, chunk,
            approval=approval, declaration_path=declaration_path, plan_path=plan_path,
            config_path=run["config_path"], output_root=row["output_root"],
            native_page_sha256=batch.native_page_sha256, end=end,
        )
        if (
            type(packet) is not PreparedServingDocumentPacket or packet.reference != reference
            or type(packet.plan_bytes) is not bytes or packet.plan_bytes != request.plan_bytes
        ):
            raise DocumentExportRefused()
        declared = commands._admit_declared_bytes(
            packet.declaration_bytes, commands._validate_declaration,
        )
        authority = batch.group.authority
        if (
            declared.mode != "gateway" or declared.config != run["config_path"]
            or declared.original != batch.original_root or declared.bundle != batch.derived_root
            or declared.output != row["output_root"] or declared.journal != approval.journal_root
            or declared.plan_path != plan_path or declared.bundle_id != batch.bundle_id
            or declared.target_identity != chunk or declared.policy != authority.policy
            or declared.runtime != authority.runtime or declared.grants != authority.grants
            or declared.restrictions != authority.restrictions
            or declared.adapter_allowance != 0 or declared.transport_allowance != 1
        ):
            raise DocumentExportRefused()
        total_plan_bytes += len(packet.plan_bytes)
        if total_plan_bytes > _MAX_PLAN_BYTES:
            raise DocumentExportRefused()
        files.extend(((plan, packet.plan_bytes), (declaration, packet.declaration_bytes)))
        references.append(reference)
    jobs_bytes, jobs_sha256 = prepare_serving_job_batch_wire(tuple(references))
    return tuple(files), jobs_bytes, jobs_sha256


def prepare_document_export(
    input_path: str, input_sha256: str, *, end: float,
) -> PreparedDocumentExport:
    """Verify completed evidence and assemble exact packet bytes in caller order."""
    try:
        _remaining(end)
        manifest = _read_manifest(input_path, input_sha256, end)
        directory = manifest["directory"]
        identity = manifest["directory_device"], manifest["directory_inode"]
        selection_path, selection_pin = manifest["selection_path"], manifest["selection_sha256"]
        rows = manifest["jobs"]
        pins = tuple((row["approval_path"], row["approval_sha256"]) for row in rows)
        approved = reopen._read_approvals(pins, selection_pin, end)
        if any(row["job_id"] != run["job_id"] for row, run in zip(rows, approved, strict=True)):
            raise DocumentExportRefused()
        selection = review_cli._read_selection(selection_path, selection_pin, end)
        journals = review._journal_pins(selection["targets"])
        original, derived = selection["original_root"], selection["derived_root"]
        roots = (original, derived, *journals)
        protected = (
            input_path, selection_path, selection["authority_path"], *roots,
            *(path for path, _ in pins), *(run["config_path"] for run in approved),
            *(row["output_root"] for row in rows),
        )
        _check_destination(directory, protected, end)
        identities = review._observe_roots(roots, end)
        if any(root_identity == identity for _, root_identity in identities):
            raise DocumentExportRefused()

        with Store._open_existing(derived, end=end) as store:
            def borrow_store(cutoff):
                if cutoff is not end:
                    raise DocumentExportRefused()
                return store

            batch = reopen.reopen_document_batch(
                selection_path, selection_pin, approval_pins=pins, borrow_store=borrow_store,
                end=end,
            )
            if (
                batch.original_root != original or batch.derived_root != derived
                or batch.bundle_id != selection["bundle_id"]
                or batch.native_page_sha256 != selection["native_page_sha256"]
            ):
                raise DocumentExportRefused()
            result = PreparedDocumentExport(
                directory, identity, *_prepare_packets(batch, rows, approved, directory, end),
            )
            if reopen._observe_complete(
                batch.group, batch.chunk_ids, batch.approvals, end,
            ) != batch.evidence:
                raise DocumentExportRefused()

        run_cli._read_pinned(input_path, input_sha256, _MAX_INPUT_BYTES, end)
        run_cli._read_pinned(selection_path, selection_pin, review_cli._MAX_INPUT_BYTES, end)
        for path, pin in pins:
            run_cli._read_pinned(path, pin, run_cli._APPROVAL_CAP, end)
        if review._observe_roots(roots, end) != identities:
            raise DocumentExportRefused()
        _check_destination(directory, protected, end)
        _check_journal_roots(journals, end)
        if batch.group.policy_observation() != batch.group.authority.policy:
            raise DocumentExportRefused()
        _remaining(end)
        return result
    except Exception:
        pass
    raise DocumentExportRefused() from None
