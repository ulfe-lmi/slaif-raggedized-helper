"""Private preparation and cooperative launch of one configured serving process."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import math

from . import private_online_serving_entry as entry
from . import private_online_serving_job_batch_file as batch_file
from . import private_online_serving_job_inputs as job_inputs
from . import private_online_serving_operator_resources as operator
from . import private_online_serving_process as process
from . import private_online_serving_stop as stop
from . import private_online_serving_stores as stores
from .config import ServingStoreRootsConfig
from .private_online_page_inventory import PageInventory
from .private_online_search_result import MODE_RERANKED
from .private_online_serving_operator_input import OperatorInput, PreparedOperatorInput
from .private_online_serving_owner_inventory import ServingOwnerInventory
from .private_online_serving_pages import ServingPages
from .provenance_records import Grants, Restrictions

__all__ = ("PreparedPrivateServingLaunch", "prepare_private_serving_launch",
           "run_private_serving_launch")


@dataclass(frozen=True, repr=False, slots=True)
class PreparedPrivateServingLaunch:
    """The caller's checked startup resources and matching approved inventory."""

    resources: operator.PreparedServingOperatorResources
    inventory: ServingOwnerInventory
    grants: Grants
    restrictions: Restrictions | None
    template_id: str
    policy: str
    runtime: str | None
    policy_observation: Callable[[], str] | None

    def __repr__(self) -> str:
        return "PreparedPrivateServingLaunch(<redacted>)"


def _configuration_refused() -> entry.PrivateServingEntryOutcome:
    return entry.PrivateServingEntryOutcome(entry.KIND_REFUSED, entry.REASON_CONFIG)


def prepare_private_serving_launch(
    declaration_path: str, config_path: str, batch_path: str,
    expected_batch_sha256: str, *, startup_end: float, grants: Grants,
    restrictions: Restrictions | None, template_id: str, policy: str,
    runtime: str | None = None, policy_observation: Callable[[], str] | None = None,
) -> PreparedPrivateServingLaunch | entry.PrivateServingEntryOutcome:
    """Prepare the approved files and return their owners before serving starts."""
    bundle = references = inventory = None
    try:
        bundle = operator.prepare_serving_operator_resources(
            declaration_path, config_path, startup_end=startup_end,
        )
        references = batch_file.read_approved_serving_job_batch(
            batch_path, expected_batch_sha256, startup_end,
        )
        inventory = job_inputs.prepare_serving_job_inventory(
            bundle.prepared, references, grants=grants, restrictions=restrictions,
            template_id=template_id, policy=policy, runtime=runtime,
        )
        return PreparedPrivateServingLaunch(
            bundle, inventory, grants, restrictions, template_id,
            policy, runtime, policy_observation,
        )
    except (
        operator.ServingOperatorResourcesRefused,
        batch_file.ServingJobBatchFileRefused,
        job_inputs.ServingJobInputsRefused,
    ):
        return _configuration_refused()
    finally:
        bundle = references = inventory = None
        declaration_path = config_path = batch_path = expected_batch_sha256 = None
        grants = restrictions = policy_observation = None


def _entry_arguments(prepared):
    """Project the agreed application, inventory and policy to the configured entry."""
    bundle = application = declaration = inventory = None
    try:
        if type(prepared) is not PreparedPrivateServingLaunch:
            return None
        bundle = prepared.resources
        inventory = prepared.inventory
        if (
            type(bundle) is not operator.PreparedServingOperatorResources
            or type(inventory) is not ServingOwnerInventory
        ):
            return None
        application = bundle.prepared
        if type(application) is not PreparedOperatorInput:
            return None
        declaration = application.declaration
        if (
            type(declaration) is not OperatorInput
            or type(inventory.owners) is not tuple
            or not inventory.owners
            or type(inventory.snapshot_id) is not str
            or type(declaration.expected_snapshot_id) is not str
            or inventory.snapshot_id != declaration.expected_snapshot_id
            or type(inventory.generation) is not int
            or type(declaration.expected_generation) is not int
            or inventory.generation != declaration.expected_generation
            or type(application.roots) is not ServingStoreRootsConfig
            or type(application.startup_end) is not float
            or not math.isfinite(application.startup_end)
            or inventory.end is not application.startup_end
        ):
            return None
        return dict(
            config_path=bundle, reader=bundle.reader, slots=bundle.slots,
            startup_selection=bundle.startup_selection, startup_resources=bundle.startup_resources,
            head_bound_bytes=declaration.head_bound_bytes,
            read_bound_bytes=declaration.read_bound_bytes,
            body_ceiling_bytes=declaration.body_ceiling_bytes,
            body_cap_bytes=declaration.body_cap_bytes,
            send_chunk_bytes=declaration.send_chunk_bytes, byte_ceiling=declaration.byte_ceiling,
            default_result_count=declaration.default_result_count,
            max_result_count=declaration.max_result_count,
            supported_retrieval_modes=declaration.supported_retrieval_modes,
            supported_response_languages=declaration.supported_response_languages,
            expected_snapshot_id=declaration.expected_snapshot_id,
            expected_generation=declaration.expected_generation, store_root=application.store_root,
            owners=inventory.owners, support_plan=inventory,
            grants=prepared.grants, restrictions=prepared.restrictions,
            template_id=prepared.template_id, policy=prepared.policy,
            policy_observation=prepared.policy_observation, runtime=prepared.runtime,
        )
    except AttributeError:
        return None
    finally:
        prepared = bundle = application = declaration = inventory = None


def run_private_serving_launch(
    prepared: PreparedPrivateServingLaunch, *,
    startup_gateway: entry.PrivateServingStartupGateway,
    startup_rerank: entry.PrivateServingStartupRerank,
    search_store_custody: stores.SearchStoreCustody,
    answer_store_custody: stores.AnswerStoreCustody,
    span_store_custody: stores.RetainedSpanStoreCustody,
    count, budget, count_sequence, output_reserve, deadline_seconds,
    page_inventory: PageInventory | None = None,
    page_store_custody: stores.PageStoreCustody | None = None,
    scan_input: tuple[str, object] | None = None,
) -> process.PrivateServingProcessOutcome | entry.PrivateServingEntryOutcome:
    """Run the prepared entry with caller-held runtime inputs and cooperative stop.

    The caller retains the prepared bundle, worker client and three route
    holders. Pending releases use the exact corresponding owner after the
    operation is quiescent. For private in-process citation page reads, supply
    a prepared page inventory together with dedicated page store custody.
    The caller retains that custody for any pending release after quiescence.
    """
    arguments = outcome = None
    entered = False
    try:
        arguments = _entry_arguments(prepared)
        if (
            arguments is None
            or type(startup_gateway) is not entry.PrivateServingStartupGateway
            or type(startup_rerank) is not entry.PrivateServingStartupRerank
            or type(search_store_custody) is not stores.SearchStoreCustody
            or type(answer_store_custody) is not stores.AnswerStoreCustody
            or type(span_store_custody) is not stores.RetainedSpanStoreCustody
        ):
            return _configuration_refused()
        declared_modes = arguments["supported_retrieval_modes"]
        if type(declared_modes) is not frozenset or MODE_RERANKED not in declared_modes:
            return _configuration_refused()
        # The checked launcher serves the configured reranked mode.
        arguments["supported_retrieval_modes"] = frozenset({MODE_RERANKED})
        if page_inventory is not None or page_store_custody is not None or scan_input is not None:
            if (
                type(page_inventory) is not PageInventory
                or type(page_store_custody) is not stores.PageStoreCustody
            ):
                return _configuration_refused()
            try:
                arguments["page_records"] = ServingPages(
                    page_inventory, page_store_custody,
                    **({} if scan_input is None else {"scan_input": scan_input}),
                )
            except ValueError:
                return _configuration_refused()
        with stop.serving_stop_scope() as stop_requested:
            entered = True
            outcome = entry.serve_private_serving_entry(
                stop_requested=stop_requested, startup_gateway=startup_gateway,
                startup_rerank=startup_rerank, store_custody=search_store_custody,
                answer_store_custody=answer_store_custody, span_store_custody=span_store_custody,
                originals=None, derived=None, encoder=None, composition=None, generator=None,
                annotation_owner=None, address_owner=None, revision_bindings=None,
                count=count, budget=budget, count_sequence=count_sequence,
                output_reserve=output_reserve, deadline_seconds=deadline_seconds,
                **arguments,
            )
        return outcome
    except stop.ServingStopError:
        if not entered:
            return _configuration_refused()
        if (
            type(outcome) is entry.PrivateServingEntryOutcome
            or (type(outcome) is process.PrivateServingProcessOutcome
                and outcome.kind == process.KIND_REFUSED)
        ):
            return outcome
        raise
    finally:
        prepared = arguments = declared_modes = outcome = stop_requested = None
        startup_gateway = startup_rerank = count_sequence = None
        page_inventory = page_store_custody = scan_input = None
        search_store_custody = answer_store_custody = span_store_custody = None
