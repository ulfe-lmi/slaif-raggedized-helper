"""Prepare approved v2 annotation owners for one selected enriched snapshot."""

from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import re
from time import monotonic

from . import context_bundle_inputs as bundle_inputs
from . import context_command_builder as command_builder
from . import jobs
from . import provenance_records as provenance
from . import raw_snapshot_directory as directory
from . import raw_snapshot_selection as selection
from .enriched_snapshot_partitions import OwnerDeclaration
from .private_policy_capture import _root_path_ok
from .schema import ModelIdentity
from .source_admission import Revision
from .structured_text import MAX_BLOCKS

__all__ = ["ApprovedServingOwner", "ServingOwnerInventory", "ServingOwnerInventoryError",
           "prepare_serving_owner_inventory"]

_MAX_ROWS = 128
_MAX_PLAN_BYTES = 8_388_608
_MAX_BLOCK_CHARS = 33_554_432
_PLAN_DIGEST = re.compile(r"[0-9a-f]{64}\Z")
_ANNOTATION_INSTRUCTION_DIGESTS = {
    template_id: digest
    for template_id, (_, digest) in command_builder._ANNOTATION_TEMPLATES.items()
}


@dataclass(frozen=True, repr=False, slots=True)
class ApprovedServingOwner:
    """One trusted target, verified bundle, and independently approved annotation job."""

    chunk_id: str
    job_id: str
    plan_sha256: str
    plan_bytes: bytes
    bundle: bundle_inputs.BundleInputs
    model: ModelIdentity
    output_reserve: int
    journal_root: str
    journal_identity: tuple[int, int]


@dataclass(frozen=True, repr=False, slots=True)
class ServingOwnerInventory:
    """Prepared owner inputs for one expected selection and the caller's original end."""

    snapshot_id: str
    generation: int
    end: float
    owners: tuple[OwnerDeclaration, ...]


class ServingOwnerInventoryError(ValueError):
    """Fixed refusal at the approved inventory preparation boundary."""

    def __init__(self) -> None:
        super().__init__("private serving owner inventory refused")


def _check(condition: bool) -> None:
    if not condition:
        raise ServingOwnerInventoryError()


def _check_end(end: float) -> None:
    _check(monotonic() < end)


def _bundle_text_chars(bundle, chunk_id, grants, restrictions):
    _check(type(bundle) is bundle_inputs.BundleInputs
           and type(bundle.target) is provenance.Chunk and bundle.target.chunk_id == chunk_id
           and type(bundle.revision) is Revision
           and type(bundle.scope) is provenance.Scope
           and type(bundle.dependency) is provenance.Dependency
           and type(bundle.registry) is provenance.Registry
           and bundle.grants is grants and bundle.restrictions is restrictions
           and type(bundle.blocks) is tuple and 0 < len(bundle.blocks) <= MAX_BLOCKS)
    _check(bundle.target.revision_id == bundle.revision.revision_id
           == bundle.dependency.revision_id == bundle.scope.revision_id
           and bundle.target.extraction_id == bundle.dependency.extraction_id)
    registered = bundle.registry._blocks
    _check(type(registered) is dict and len(registered) == len(bundle.blocks))
    block_ids = set()
    characters = 0
    for block in bundle.blocks:
        _check(type(block) is provenance.Block and type(block.block_id) is str
               and type(block.text) is str and block.block_id not in block_ids
               and registered.get(block.block_id) == block)
        block_ids.add(block.block_id)
        characters += len(block.text)
    return characters


def _admit_shape(rows, grants, restrictions, end):
    _check(type(rows) is tuple and 0 < len(rows) <= _MAX_ROWS)
    roots = {}
    chunks = set()
    plan_bytes = block_chars = 0
    for row in rows:
        _check_end(end)
        _check(type(row) is ApprovedServingOwner
               and command_builder._digest(row.chunk_id)
               and command_builder._digest(row.job_id)
               and type(row.plan_sha256) is str
               and _PLAN_DIGEST.fullmatch(row.plan_sha256) is not None
               and type(row.plan_bytes) is bytes and 0 < len(row.plan_bytes) <= jobs.PLAN_BYTES
               and type(row.model) is ModelIdentity
               and type(row.output_reserve) is int and row.output_reserve > 0
               and _root_path_ok(row.journal_root))
        identity = row.journal_identity
        _check(type(identity) is tuple and len(identity) == 2
               and type(identity[0]) is int and identity[0] >= 0
               and type(identity[1]) is int and identity[1] > 0
               and roots.setdefault(row.journal_root, identity) == identity
               and row.chunk_id not in chunks)
        chunks.add(row.chunk_id)
        plan_bytes += len(row.plan_bytes)
        block_chars += _bundle_text_chars(row.bundle, row.chunk_id, grants, restrictions)
        _check(plan_bytes <= _MAX_PLAN_BYTES and block_chars <= _MAX_BLOCK_CHARS)
    return roots


def _check_plans(rows, template_id, policy, runtime, end):
    instruction_sha256 = _ANNOTATION_INSTRUCTION_DIGESTS[template_id]
    for row in rows:
        _check_end(end)
        _check(hashlib.sha256(row.plan_bytes).hexdigest() == row.plan_sha256)
        spec = jobs.make_spec(row.plan_bytes)
        plan = jobs._plan(row.plan_bytes)
        targets = plan["targets"]
        _check(jobs._json(plan) == row.plan_bytes
               and plan["template_id"] == template_id
               and plan["instruction_sha256"] == instruction_sha256
               and spec.job_id == row.job_id and spec.purpose == "prepare"
               and spec.configuration.policy == policy and spec.configuration.runtime == runtime
               and len(targets) == 1 and targets[0]["chunk_id"] == row.chunk_id)


def _check_journal_roots(roots, end):
    owner = directory._Owner()
    failure = None
    try:
        for path, identity in roots.items():
            _check_end(end)
            fd = directory._root(owner, path)
            observed = os.fstat(fd)
            _check((observed.st_dev, observed.st_ino) == identity)
            owner.close(fd)
    except BaseException as error:
        failure = error
    cleanup = owner.cleanup()
    if cleanup is not None and (
        failure is None or isinstance(failure, Exception) and not isinstance(cleanup, Exception)
    ):
        failure = cleanup
    if failure is not None:
        raise failure
    _check(not owner.fds and not owner.unknown)


def prepare_serving_owner_inventory(
    snapshot_id: str,
    generation: int,
    rows: tuple[ApprovedServingOwner, ...],
    *,
    grants: provenance.Grants,
    restrictions: provenance.Restrictions | None,
    template_id: str,
    policy: str,
    runtime: str | None,
    end: float,
) -> ServingOwnerInventory:
    """Rebuild the approved tuple under the original selected startup end.

    The operator keeps the approved namespace protected through verification.
    The selected loader owns current membership and COMPLETE journal checks.
    """
    owners = []
    try:
        _check(selection._startup_expectation(end, snapshot_id, generation)
               and type(grants) is provenance.Grants
               and (restrictions is None or type(restrictions) is provenance.Restrictions)
               and type(template_id) is str
               and template_id in _ANNOTATION_INSTRUCTION_DIGESTS
               and command_builder._digest(policy)
               and (runtime is None or command_builder._digest(runtime)))
        selection._startup_deadline_ms(end)
        roots = _admit_shape(rows, grants, restrictions, end)
        _check_plans(rows, template_id, policy, runtime, end)
        _check_journal_roots(roots, end)
        for row in rows:
            _check_end(end)
            builder = command_builder.rebuild_command(
                row.bundle, row.plan_bytes, model=row.model, policy=policy, runtime=runtime,
                output_reserve=row.output_reserve, end=end, template_id=template_id,
            )
            owners.append(OwnerDeclaration(row.chunk_id, Path(row.journal_root), row.plan_bytes,
                                           builder))
        inventory = ServingOwnerInventory(snapshot_id, generation, end, tuple(owners))
        _check_end(end)
        return inventory
    except Exception:
        pass
    finally:
        rows = row = builder = inventory = None
        owners.clear()
    raise ServingOwnerInventoryError()
