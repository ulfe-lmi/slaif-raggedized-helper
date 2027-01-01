"""Read-only preflight of a detached candidate against an approved serving plan."""

from pathlib import Path

from . import private_online_serving_annotation_authority as annotation_authority
from . import private_online_serving_launch as launch
from . import private_online_serving_plan as plan_file
from . import raw_snapshot_selection as selection
from .context_command_input import _check_end
from .derived_store import Store
from .private_online_serving_owner_inventory import ServingOwnerInventory
from .private_online_serving_stores import ExistingStorePair, _first_fault
from .source_admission import OriginalStore

__all__ = ("check_serving_candidate",)


def _fresh(pair):
    return pair._claimed is False and pair.original is None and pair.derived is None


def check_serving_candidate(
    path: str,
    expected_sha256: str,
    *,
    candidate_snapshot_id: str,
    expected_generation: int,
    pair: ExistingStorePair,
) -> bool:
    """Check inventory fit and final detached data under pinned annotation authority.

    The caller retains the single-use pair, including any pending cleanup.
    The original end bounds admission and every cooperative observation.
    """
    try:
        if type(pair) is not ExistingStorePair or not _fresh(pair):
            return False
        end = pair.end

        def check_end():
            _check_end(end)
            if pair.end is not end:
                raise ValueError

        check_end()
        if not selection._startup_expectation(end, candidate_snapshot_id, expected_generation):
            return False

        plan = plan_file.read_approved_serving_plan(path, expected_sha256, end)
        check_end()
        if plan is None:
            return False
        authority = annotation_authority.read_approved_serving_annotation_authority(
            plan.annotation.path, plan.annotation.sha256, end,
        )
        check_end()
        if authority is None:
            return False

        approved = authority.bind(end)
        scope = dict(
            grants=authority.grants, restrictions=authority.restrictions,
            template_id=authority.template_id, policy=authority.policy,
            runtime=authority.runtime,
        )

        def observe_policy():
            check_end()
            policy = approved()
            check_end()
            if policy != scope["policy"]:
                raise ValueError
            return policy

        prepared = launch.prepare_private_serving_launch(
            plan.declaration_path, plan.config_path, plan.batch.path, plan.batch.sha256,
            startup_end=end, policy_observation=observe_policy, **scope,
        )
        check_end()
        if type(prepared) is not launch.PreparedPrivateServingLaunch or not _fresh(pair):
            return False
        application = prepared.resources.prepared
        declaration = application.declaration
        inventory = prepared.inventory
        roots = application.roots
        if type(inventory) is not ServingOwnerInventory:
            return False

        original_root, derived_root, snapshot_root = roots.originals, roots.derived, roots.snapshots
        owners = inventory.owners

        def check_prepared():
            check_end()
            if (
                prepared.resources.prepared is not application
                or application.declaration is not declaration
                or prepared.inventory is not inventory or inventory.owners is not owners
                or application.startup_end is not end or inventory.end is not end
                or application.roots is not roots
                or application.config.serving_store_roots is not roots
                or declaration.expected_snapshot_id != candidate_snapshot_id
                or declaration.expected_generation != expected_generation
                or inventory.snapshot_id != candidate_snapshot_id
                or inventory.generation != expected_generation
                or roots.originals is not original_root or roots.derived is not derived_root
                or roots.snapshots is not snapshot_root
                or prepared.policy_observation is not observe_policy
                or any(getattr(prepared, name) is not value for name, value in scope.items())
            ):
                raise ValueError

        load = selection._enriched_directory(owners, policy_observation=observe_policy, **scope)
        check_prepared()
        if not _fresh(pair):
            return False
        acquired = pair.acquire(original_root, derived_root)
        originals, derived = pair.original, pair.derived

        def check_stores(*, closed):
            check_prepared()
            if (
                acquired is not pair or pair._claimed is not True
                or pair.original is not originals or pair.derived is not derived
                or type(originals) is not OriginalStore or type(derived) is not Store
                or originals.root != Path(original_root) or derived._root != derived_root
                or originals._end is not end or derived._end is not end
                or originals._closed is not closed or derived._closed is not closed
                or originals._pending or derived._pending
            ):
                raise ValueError

        fault = release_fault = None
        try:
            check_stores(closed=False)
            load(originals, derived, snapshot_root, candidate_snapshot_id)
            check_stores(closed=False)
        except BaseException as exc:
            fault = exc
        finally:
            # Release the handles acquired here even if their slots drifted.
            pair.original, pair.derived = originals, derived
            try:
                pair.release()
            except BaseException as exc:
                release_fault = exc
        failure = _first_fault(fault, release_fault)
        if failure is not None:
            raise failure

        check_stores(closed=True)
        observe_policy()
        check_stores(closed=True)
        return True
    except Exception:
        return False
