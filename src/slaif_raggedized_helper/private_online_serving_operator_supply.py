"""Join approved operator inputs for one private configured serving launch."""

from collections.abc import Callable
from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING

from . import native_tokenizers as native
from . import private_evidence_generation as generation
from . import private_evidence_pack as evidence
from . import private_online_serving_entry as entry
from . import private_online_serving_gateway_budget as gateway_budget
from . import private_online_serving_gateway_current_file as gateway_current_file
from . import private_online_serving_launch as launch
from . import private_online_serving_process as process
from . import private_online_serving_rerank_attachment as attachment
from . import private_online_serving_rerank_current_file as rerank_current_file
from . import private_online_serving_status as status
from . import private_online_serving_stores as stores
from . import rerank_profile_readiness as readiness
from .config import SecretRef
from .context_command_input import CommandInputError, _check_end
from .evidence_pack_budget import EvidenceSequenceCounterWithEnd
from .private_online_serving_gateway import ServingGatewayEvidence
from .private_online_serving_pages import _valid_scan_input
from .probes import SecretResolution, _header_value_unsafe_reason, resolve_secret_reference
from .provenance_records import Grants, Restrictions
from .schema import ModelManifest, QualificationRecord

if TYPE_CHECKING:
    from .private_online_page_inventory import PageInventory

__all__ = [
    "RerankAttachmentInputs",
    "PreparedServingOperatorSupply",
    "prepare_serving_operator_supply",
    "run_serving_operator_supply",
]


@dataclass(frozen=True, slots=True, repr=False)
class RerankAttachmentInputs:
    """Approved local attachment inputs with independent worker evidence."""

    private_root: str
    client_exchange_cap: float
    manifest: ModelManifest
    worker: readiness.WorkerObservation | None
    serving_scope: readiness.TrustedServingScope
    gate_evidence: dict[str, QualificationRecord]
    definition: native.Definition
    runtime: native.Runtime
    limit: int


@dataclass(frozen=True, slots=True, repr=False)
class PreparedServingOperatorSupply:
    """The exact values and cleanup owners retained by the private caller."""

    prepared: launch.PreparedPrivateServingLaunch
    startup_gateway: entry.PrivateServingStartupGateway
    startup_rerank: entry.PrivateServingStartupRerank
    search_store_custody: stores.SearchStoreCustody
    answer_store_custody: stores.AnswerStoreCustody
    span_store_custody: stores.RetainedSpanStoreCustody
    count: int
    budget: int
    count_sequence: Callable[[tuple[tuple[str, ...], ...]], int] | EvidenceSequenceCounterWithEnd
    output_reserve: int
    deadline_seconds: float
    page_inventory: "PageInventory | None" = None
    page_store_custody: stores.PageStoreCustody | None = None
    scan_input: tuple[str, object] | None = None

    def __repr__(self) -> str:
        return "PreparedServingOperatorSupply(<redacted>)"


def _usable_transport_input(value: object) -> bool:
    return type(value) is str and bool(value) and _header_value_unsafe_reason(value) is None


def _is_prepared_page_inventory(value: object) -> bool:
    # The inventory implementation arrives separately from the default supply path.
    module_name = f"{__package__}.private_online_page_inventory"
    try:
        from .private_online_page_inventory import PageInventory
    except ModuleNotFoundError as exc:
        if exc.name != module_name:
            raise
        return False
    return type(value) is PageInventory and type(getattr(value, "_pages", None)) is MappingProxyType


def _valid_page_supply(inventory: object, custody: object) -> bool:
    if inventory is None:
        return custody is None
    return (
        type(custody) is stores.PageStoreCustody
        and custody._initialized()
        and _is_prepared_page_inventory(inventory)
    )


def prepare_serving_operator_supply(
    declaration_path: str,
    config_path: str,
    batch_path: str,
    expected_batch_sha256: str,
    *,
    startup_end: float,
    grants: Grants,
    restrictions: Restrictions | None,
    template_id: str,
    policy: str,
    policy_observation: Callable[[], str],
    gateway_count: gateway_budget.GatewayTextCountDeclaration,
    rerank: RerankAttachmentInputs,
    count: int,
    budget: int,
    count_sequence: Callable[[tuple[tuple[str, ...], ...]], int] | EvidenceSequenceCounterWithEnd,
    output_reserve: int,
    deadline_seconds: float,
    runtime: str | None = None,
    gateway_current: ServingGatewayEvidence | None = None,
    gateway_current_path: str | None = None,
    expected_gateway_current_sha256: str | None = None,
    gateway_api_key: str | None = None,
    use_configured_gateway_input: bool = False,
    rerank_current_path: str | None = None,
    expected_rerank_current_sha256: str | None = None,
    page_inventory: "PageInventory | None" = None,
    scan_input: tuple[str, object] | None = None,
) -> PreparedServingOperatorSupply | entry.PrivateServingEntryOutcome:
    """Prepare checked files and attach supplied runtime declarations.

    Both counters remain dormant during preparation. During serving, an
    ``EvidenceSequenceCounterWithEnd`` receives ordered original excerpts and
    the accepted operation's original absolute monotonic end. A
    ``GatewayTextCounterWithEnd`` in the Gateway declaration receives the exact
    rendered bytes and the adapter's clipped absolute monotonic dispatch end.
    Each cooperative callback is responsible for bounding its own work by its
    end. Legacy counters still receive only their respective inputs.
    The configured entry owns current readiness and the warm observation.
    The caller retains the prepared launch, attachment and independent
    holders for their existing lifetimes.
    Pass the complete result to `run_serving_operator_supply` for serving.
    Current Gateway evidence can be supplied directly or read from an
    approved path with a separately supplied expected SHA-256. The file is
    read under the original preparation end after the checked launch inputs.
    The configured Gateway form selects the admitted application's reference
    and uses the existing resolver under the original preparation end.
    Reranker observations can be supplied directly in `rerank` or read from
    an approved path with a separately supplied expected SHA-256. The file
    form requires a null direct worker and an exact empty gate dictionary.
    Its retained client binds to the first warmed listener. After that
    listener is replaced, a newly prepared supply must observe the replacement
    as warmed before serving can resume.
    Either or both approved files can be read after checked launch admission,
    before configured transport input resolution, under the original end.
    The caller still supplies the reranker root, manifest, scope, limit,
    runtime, native definition and client cap. A null worker is unavailable
    to the configured entry's readiness assessment.
    Pass an exact prepared page inventory to opt in to an in-memory roster
    with fresh, independent page store custody. The caller retains both
    through serving and quiescent release. The roster adds no file or wire
    configuration and uses the existing approved original store root.
    """
    prepared = application = config = rendered_budget = startup_rerank = result = None
    reference = resolution = None
    rerank_current = worker = gate_evidence = None
    try:
        _check_end(startup_end)
        if (
            type(grants) is not Grants
            or type(restrictions) not in (type(None), Restrictions)
            or not evidence._admit_annotation_configuration(
                template_id, policy, policy_observation, runtime,
            )
            or type(gateway_count) is not gateway_budget.GatewayTextCountDeclaration
            or type(gateway_current) not in (type(None), ServingGatewayEvidence)
            or ((gateway_current_path is None) != (expected_gateway_current_sha256 is None))
            or (gateway_current is not None and gateway_current_path is not None)
            or type(rerank) is not RerankAttachmentInputs
            or ((rerank_current_path is None) != (expected_rerank_current_sha256 is None))
            or (rerank_current_path is not None and (
                rerank.worker is not None
                or type(rerank.gate_evidence) is not dict
                or rerank.gate_evidence
            ))
            or type(use_configured_gateway_input) is not bool
            or (use_configured_gateway_input and gateway_api_key is not None)
            or type(count) is not int or count < 1
            or type(budget) is not int or budget < 1
            or not callable(count_sequence)
            or (page_inventory is not None and not _is_prepared_page_inventory(page_inventory))
            or not _valid_scan_input(scan_input, page_inventory)
        ):
            return launch._configuration_refused()
        generation._admit_reserve(output_reserve)
        generation._admit_deadline(deadline_seconds)
        if gateway_current is not None:
            status._scope(gateway_current.runtime_scope, status.ERROR_GATEWAY, 256)
            if type(gateway_current.observation) is not status.GatewayObservation:
                return launch._configuration_refused()
            status._validate_gateway(gateway_current.observation)
        if gateway_api_key is not None and not _usable_transport_input(gateway_api_key):
            return launch._configuration_refused()

        prepared = launch.prepare_private_serving_launch(
            declaration_path, config_path, batch_path, expected_batch_sha256,
            startup_end=startup_end, grants=grants, restrictions=restrictions,
            template_id=template_id, policy=policy, runtime=runtime,
            policy_observation=policy_observation,
        )
        if type(prepared) is entry.PrivateServingEntryOutcome:
            return prepared
        if gateway_current_path is not None:
            _check_end(startup_end)
            gateway_current = gateway_current_file.read_approved_serving_gateway_current(
                gateway_current_path, expected_gateway_current_sha256, startup_end,
            )
            if gateway_current is None:
                return launch._configuration_refused()
            _check_end(startup_end)
        if rerank_current_path is not None:
            _check_end(startup_end)
            rerank_current = rerank_current_file.read_approved_serving_rerank_current(
                rerank_current_path, expected_rerank_current_sha256, startup_end,
            )
            if rerank_current is None:
                return launch._configuration_refused()
            _check_end(startup_end)
        application = prepared.resources.prepared.config
        config = application.generator
        if use_configured_gateway_input and config.api_key_ref is not None:
            reference = application.secrets.get(config.api_key_ref)
            if type(reference) is not SecretRef:
                return launch._configuration_refused()
            _check_end(startup_end)
            try:
                resolution = resolve_secret_reference(reference)
            except OSError:
                return launch._configuration_refused()
            _check_end(startup_end)
            if (
                type(resolution) is not SecretResolution
                or resolution.status != "resolved"
                or resolution.reason is not None
                or not _usable_transport_input(resolution.value)
            ):
                return launch._configuration_refused()
            gateway_api_key = resolution.value
            reference = resolution = None
        if config.api_key_ref is not None and gateway_api_key is None:
            return launch._configuration_refused()
        rendered_budget = gateway_budget.prepare_serving_gateway_budget(
            config, prepared.resources.startup_selection.runtime_scope,
            gateway_count, end=startup_end,
        )
        if rerank_current is None:
            worker, gate_evidence = rerank.worker, rerank.gate_evidence
        else:
            worker, gate_evidence = rerank_current.worker, rerank_current.gate_evidence
        startup_rerank = attachment.prepare_serving_rerank_attachment(
            rerank.private_root, end=startup_end,
            client_exchange_cap=rerank.client_exchange_cap,
            manifest=rerank.manifest, worker=worker,
            serving_scope=rerank.serving_scope, gate_evidence=gate_evidence,
            definition=rerank.definition, runtime=rerank.runtime, limit=rerank.limit,
            require_listener_continuity=rerank_current is not None,
        )
        result = PreparedServingOperatorSupply(
            prepared=prepared,
            startup_gateway=entry.PrivateServingStartupGateway(
                current=gateway_current, budget=rendered_budget, api_key=gateway_api_key,
            ),
            startup_rerank=startup_rerank,
            search_store_custody=stores.SearchStoreCustody(),
            answer_store_custody=stores.AnswerStoreCustody(),
            span_store_custody=stores.RetainedSpanStoreCustody(),
            count=count, budget=budget, count_sequence=count_sequence,
            output_reserve=output_reserve, deadline_seconds=deadline_seconds,
            page_inventory=page_inventory,
            page_store_custody=stores.PageStoreCustody() if page_inventory is not None else None,
            **({} if scan_input is None else {"scan_input": scan_input}),
        )
        _check_end(startup_end)
        return result
    except (
        AttributeError,
        CommandInputError,
        generation.EvidenceGenerationRefused,
        status.ServingStatusError,
        gateway_budget.ServingGatewayBudgetError,
        attachment.ServingRerankAttachmentError,
    ):
        return launch._configuration_refused()
    finally:
        prepared = application = config = rendered_budget = startup_rerank = result = None
        reference = resolution = None
        declaration_path = config_path = batch_path = expected_batch_sha256 = None
        grants = restrictions = policy_observation = count_sequence = None
        gateway_count = gateway_current = gateway_api_key = rerank = None
        gateway_current_path = expected_gateway_current_sha256 = None
        rerank_current_path = expected_rerank_current_sha256 = None
        rerank_current = worker = gate_evidence = page_inventory = scan_input = None


def run_serving_operator_supply(
    result: PreparedServingOperatorSupply | entry.PrivateServingEntryOutcome,
) -> process.PrivateServingProcessOutcome | entry.PrivateServingEntryOutcome:
    """Run one private serving launch with the original prepared inputs and end.

    The caller retains the bundle, its store holders, the optional roster,
    the startup owners and the reranker client through every outcome or interruption.
    After quiescence the caller uses the same owners for any pending release.
    A preparation refusal returns unchanged.
    """
    prepared = arguments = None
    try:
        if type(result) is entry.PrivateServingEntryOutcome:
            if (
                type(result.kind) is str and result.kind == entry.KIND_REFUSED
                and type(result.reason) is str and result.reason == entry.REASON_CONFIG
            ):
                return result
            return launch._configuration_refused()
        if type(result) is not PreparedServingOperatorSupply:
            return launch._configuration_refused()
        if (
            type(result.count) is not int or result.count < 1
            or type(result.budget) is not int or result.budget < 1
            or not callable(result.count_sequence)
            or not _valid_page_supply(result.page_inventory, result.page_store_custody)
            or not _valid_scan_input(result.scan_input, result.page_inventory)
        ):
            return launch._configuration_refused()
        generation._admit_reserve(result.output_reserve)
        generation._admit_deadline(result.deadline_seconds)
        prepared = result.prepared
        arguments = dict(
            startup_gateway=result.startup_gateway,
            startup_rerank=result.startup_rerank,
            search_store_custody=result.search_store_custody,
            answer_store_custody=result.answer_store_custody,
            span_store_custody=result.span_store_custody,
            count=result.count, budget=result.budget, count_sequence=result.count_sequence,
            output_reserve=result.output_reserve, deadline_seconds=result.deadline_seconds,
        )
        if result.page_inventory is not None:
            arguments.update(
                page_inventory=result.page_inventory, page_store_custody=result.page_store_custody,
            )
        if result.scan_input is not None:
            arguments["scan_input"] = result.scan_input
    except (AttributeError, generation.EvidenceGenerationRefused):
        return launch._configuration_refused()
    else:
        return launch.run_private_serving_launch(prepared, **arguments)
    finally:
        result = prepared = arguments = None
