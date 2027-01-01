"""Prepare selected startup owners from independently approved v2 job references."""

from dataclasses import dataclass
from hashlib import sha256

from . import config
from . import context_bundle_inputs as bundles
from . import context_command_input as commands
from . import context_generation, provenance_records as provenance
from . import private_online_serving_owner_inventory as inventory
from . import raw_snapshot_selection as selection
from .private_online_serving_operator_input import OperatorInput, PreparedOperatorInput
from .private_policy_capture import _root_path_ok
from .schema import ModelIdentity


@dataclass(frozen=True, repr=False, slots=True)
class ApprovedServingJobInput:
    """Independent private pins for one retained whole-parent prepare job.

    An optional native page pin is a bare lowercase SHA-256 digest for the
    approved PDF bundle on this row. Text inputs keep the default of None.
    """

    declaration_path: str
    job_id: str
    chunk_id: str
    bundle_id: str
    plan_sha256: str
    model: ModelIdentity
    output_reserve: int
    journal_root: str
    journal_identity: tuple[int, int]
    native_page_sha256: str | None = None


class ServingJobInputsRefused(ValueError):
    """Fixed private failure for an ordinary preparation refusal."""

    def __init__(self) -> None:
        super().__init__("private serving job inputs refused")


def _require(condition: bool) -> None:
    if not condition:
        raise ServingJobInputsRefused()


def _admit_references(references: tuple[ApprovedServingJobInput, ...]) -> None:
    _require(type(references) is tuple and 0 < len(references) <= inventory._MAX_ROWS)
    declarations, jobs, targets = set(), set(), set()
    journal_roots = {}
    for reference in references:
        _require(type(reference) is ApprovedServingJobInput)
        identity = reference.journal_identity
        pin = reference.native_page_sha256
        _require(
            _root_path_ok(reference.declaration_path)
            and commands._digest(reference.job_id)
            and commands._digest(reference.chunk_id)
            and type(reference.bundle_id) is str
            and inventory._PLAN_DIGEST.fullmatch(reference.bundle_id) is not None
            and type(reference.plan_sha256) is str
            and inventory._PLAN_DIGEST.fullmatch(reference.plan_sha256) is not None
            and (pin is None or (
                type(pin) is str and inventory._PLAN_DIGEST.fullmatch(pin) is not None
            ))
            and type(reference.model) is ModelIdentity
            and type(reference.output_reserve) is int and reference.output_reserve > 0
            and _root_path_ok(reference.journal_root)
            and type(identity) is tuple and len(identity) == 2
            and type(identity[0]) is int and identity[0] >= 0
            and type(identity[1]) is int and identity[1] > 0
            and journal_roots.setdefault(reference.journal_root, identity) == identity
            and reference.declaration_path not in declarations
            and reference.job_id not in jobs
            and reference.chunk_id not in targets
        )
        declarations.add(reference.declaration_path)
        jobs.add(reference.job_id)
        targets.add(reference.chunk_id)


def _scope(grants, restrictions):
    corpora = versions = None
    if restrictions is not None:
        if restrictions.corpora is not None:
            corpora = frozenset(restrictions.corpora)
        if restrictions.versions is not None:
            versions = frozenset(restrictions.versions)
    return (frozenset(grants.corpora), frozenset(grants.versions), frozenset(grants.labels),
            corpora, versions)


def prepare_serving_job_inventory(
    prepared: PreparedOperatorInput,
    references: tuple[ApprovedServingJobInput, ...],
    *,
    grants: provenance.Grants,
    restrictions: provenance.Restrictions | None,
    template_id: str,
    policy: str,
    runtime: str | None,
) -> inventory.ServingOwnerInventory:
    """Read approved inputs under the original end and prepare one complete inventory.

    The caller protects the approved journal namespace through the later
    selected check. That check owns current membership and COMPLETE evidence.
    Each supplied native page pin applies to its own selected bundle under
    the same scope and end.
    """
    rows = []
    try:
        _require(type(prepared) is PreparedOperatorInput
                 and type(prepared.declaration) is OperatorInput
                 and type(prepared.config) is config.RaggedizedConfig
                 and type(prepared.roots) is config.ServingStoreRootsConfig
                 and prepared.roots is prepared.config.serving_store_roots)
        end = prepared.startup_end
        commands._check_end(end)
        snapshot_id = prepared.declaration.expected_snapshot_id
        generation = prepared.declaration.expected_generation
        _require(selection._startup_expectation(end, snapshot_id, generation)
                 and type(template_id) is str
                 and template_id == context_generation.ANNOTATION_TEMPLATE_ID_V1
                 and commands._digest(policy)
                 and (runtime is None or commands._digest(runtime)))
        approved_grants = provenance._snapshot(grants, provenance.Grants)
        approved_restrictions = (None if restrictions is None else
                                 provenance._snapshot(restrictions, provenance.Restrictions))
        scope = _scope(approved_grants, approved_restrictions)
        _admit_references(references)

        plan_bytes = block_chars = 0
        for reference in references:
            command = commands.load_command_input(reference.declaration_path, reference.job_id, end)
            _require(command.end is end and command.job_id == reference.job_id
                     and command.target_identity == reference.chunk_id
                     and command.bundle_id == reference.bundle_id
                     and command.journal == reference.journal_root
                     and command.policy == policy and command.runtime == runtime
                     and _scope(command.grants, command.restrictions) == scope
                     and sha256(command.plan_bytes).hexdigest() == reference.plan_sha256)
            plan_bytes += len(command.plan_bytes)
            _require(plan_bytes <= inventory._MAX_PLAN_BYTES)

            pin = reference.native_page_sha256
            native_options = {} if pin is None else {"native_page_sha256": pin}
            with bundles.verified_bundle_inputs(
                prepared.roots.originals, prepared.roots.derived,
                reference.bundle_id, reference.chunk_id,
                grants=grants, restrictions=restrictions, end=end, **native_options,
            ) as bundle:
                pass
            commands._check_end(end)
            if pin is not None:
                _require(type(bundle.native_page) is bundles.NativePageBinding
                         and bundle.native_page.native_page_sha256 == pin
                         and bundle.native_page.bundle_id == reference.bundle_id)
            block_chars += inventory._bundle_text_chars(bundle, reference.chunk_id, grants,
                                                        restrictions)
            _require(block_chars <= inventory._MAX_BLOCK_CHARS)
            rows.append(inventory.ApprovedServingOwner(
                reference.chunk_id, reference.job_id, reference.plan_sha256, command.plan_bytes,
                bundle, reference.model, reference.output_reserve,
                reference.journal_root, reference.journal_identity,
            ))
            command = bundle = None

        commands._check_end(end)
        result = inventory.prepare_serving_owner_inventory(
            snapshot_id, generation, tuple(rows), grants=grants, restrictions=restrictions,
            template_id=template_id, policy=policy, runtime=runtime, end=end,
        )
        commands._check_end(end)
        return result
    except Exception:
        pass
    finally:
        rows.clear()
        prepared = references = reference = command = bundle = result = None
        grants = restrictions = approved_grants = approved_restrictions = scope = None
        pin = native_options = None
    raise ServingJobInputsRefused() from None
