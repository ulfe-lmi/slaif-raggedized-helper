"""Measure an independently selected document job without dispatching it."""

from dataclasses import dataclass, replace
from hashlib import sha256
import json

from . import private_document_job_review as review
from . import private_document_review_cli as review_cli
from .config import RaggedizedConfig
from .context_command_input import _digest
from .context_order_labels import ANNOTATION_TEMPLATE_ID_V2
from .model_clients.gateway import GatewayGenerator
from .private_online_serving_annotation_authority import read_approved_serving_annotation_authority
from .private_online_serving_document_job import _remaining, prepare_serving_document_job
from .private_online_serving_gateway_budget import (
    GatewayTextCountDeclaration,
    GatewayTextCounterWithEnd,
    _text_request,
    prepare_serving_gateway_budget,
)
from .private_online_serving_owner_inventory import _check_journal_roots
from .private_online_serving_plan import _MAX_TOTAL_BUDGET
from .private_policy_capture import _root_path_ok
from .schema import Capability

__all__ = ["DocumentJobCount", "DocumentJobCountRefused", "measure_document_job"]


@dataclass(frozen=True, slots=True, repr=False)
class DocumentJobCount:
    job_id: str
    plan_sha256: str
    chunk_id: str
    wire_sha256: str
    input_tokens: int
    output_reserve: int


class DocumentJobCountRefused(ValueError):
    """Fixed refusal at the offline measurement boundary."""

    def __init__(self) -> None:
        super().__init__("private document job count refused")


def _measure(selection, input_sha256, review_sha256, job_id, plan_sha256,
             config, expected_runtime_scope, declaration, end):
    generator = config.generator
    route = generator.route
    reserve = selection["output_reserve"]
    if (generator.fallback is not None or route.capabilities.json_mode is not True
            or type(reserve) is not int or type(generator.output_reserve_tokens) is not int
            or not 0 < reserve == generator.output_reserve_tokens):
        raise DocumentJobCountRefused()

    input_tokens = None

    def count(payload: bytes, until: float) -> int | None:
        nonlocal input_tokens
        input_tokens = declaration.count_bytes(payload, until)
        return input_tokens

    budget = prepare_serving_gateway_budget(
        generator, expected_runtime_scope,
        replace(declaration, count_bytes=GatewayTextCounterWithEnd(count)), end=end,
    )
    capacity = min(budget.route.context_capacity, _MAX_TOTAL_BUDGET)
    if reserve >= capacity:
        raise DocumentJobCountRefused()
    # The adapter's constructor and preflight are local. Neither resolves
    # a transport or secret; the envelope follows the actual Gateway format.
    adapter = GatewayGenerator(generator, rendered_budget=budget.route)
    identity = adapter.identity
    model = identity.model_copy(update={
        "declared_capabilities": identity.declared_capabilities | frozenset({Capability.JSON_MODE}),
    })
    if model != selection["model"]:
        raise DocumentJobCountRefused()

    journals = review._journal_pins(selection["targets"])
    paths = (selection["original_root"], selection["derived_root"], *journals)
    if not all(_root_path_ok(path) for path in paths):
        raise DocumentJobCountRefused()
    roots = review._observe_roots(paths, end)
    line = review_cli._review_selection(selection, input_sha256, end)
    if sha256((line + "\n").encode("ascii")).hexdigest() != review_sha256:
        raise DocumentJobCountRefused()
    (job,) = (row for row in json.loads(line)["jobs"] if row["job_id"] == job_id)
    if job["plan_sha256"] != plan_sha256:
        raise DocumentJobCountRefused()
    chunk_id = job["chunk_id"]
    (target,) = (row for row in selection["targets"] if row[0] == chunk_id)
    if target[2:] != (job["journal_device"], job["journal_inode"]):
        raise DocumentJobCountRefused()
    reviewed_plan = job["plan"].encode("utf-8")

    authority = read_approved_serving_annotation_authority(
        selection["authority_path"], selection["authority_sha256"], end,
    )
    if authority is None or (
        authority.template_id == ANNOTATION_TEMPLATE_ID_V2
        and route.capabilities.reasoning_none is not True
    ):
        raise DocumentJobCountRefused()
    policy_observation = authority.bind(end)

    def verify_current():
        if review._observe_roots(paths, end) != roots or policy_observation() != authority.policy:
            raise DocumentJobCountRefused()
        _check_journal_roots(journals, end)
        _remaining(end)

    def rebuild():
        prepared = prepare_serving_document_job(
            *paths[:2], selection["bundle_id"], chunk_id, grants=authority.grants,
            restrictions=authority.restrictions, model=model, sampling=selection["sampling"],
            output_reserve=reserve, policy=authority.policy, runtime=authority.runtime,
            template_id=authority.template_id, native_page_sha256=selection["native_page_sha256"],
            end=end,
        )
        plan = prepared.plan
        if (plan.job_id != job_id or plan.plan_bytes != reviewed_plan
                or sha256(plan.plan_bytes).hexdigest() != plan_sha256):
            raise DocumentJobCountRefused()
        return prepared

    verify_current()
    prepared = rebuild()
    inputs = prepared.inputs
    request = prepared.builder.build_request(
        inputs.target.revision_id, inputs.target.extraction_id, inputs.blocks, inputs.target,
    ).request
    if not _text_request(request):
        raise DocumentJobCountRefused()
    preflight = adapter._preflight(request, guarded_end=end)
    if isinstance(preflight, str):
        raise DocumentJobCountRefused()
    envelope, _ = preflight
    # Same serialization as GatewayGenerator._dispatch_bounded.
    payload = json.dumps(envelope, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=True).encode("utf-8")
    if len(payload) > declaration.payload_cap_bytes:
        raise DocumentJobCountRefused()
    verify_current()
    if adapter._admit_rendered_budget(request, payload, end) is not None:
        raise DocumentJobCountRefused()
    if type(input_tokens) is not int or not 0 < input_tokens <= capacity - reserve:
        raise DocumentJobCountRefused()
    verify_current()
    rebuild()
    verify_current()
    return DocumentJobCount(
        job_id, plan_sha256, chunk_id, sha256(payload).hexdigest(), input_tokens, reserve,
    )


def measure_document_job(
    input_path: str,
    input_sha256: str,
    *,
    review_sha256: str,
    job_id: str,
    plan_sha256: str,
    config: RaggedizedConfig,
    expected_runtime_scope: str,
    count_declaration: GatewayTextCountDeclaration,
    end: float,
) -> DocumentJobCount:
    """Count the exact Gateway bytes for one reviewed and independently pinned job."""
    try:
        _remaining(end)
        if (not all(review._bare_digest(value)
                    for value in (input_sha256, review_sha256, plan_sha256))
                or not _digest(job_id)
                or type(config) is not RaggedizedConfig
                or type(count_declaration) is not GatewayTextCountDeclaration
                or type(count_declaration.count_bytes) is not GatewayTextCounterWithEnd
                or not callable(count_declaration.count_bytes.callback)):
            raise DocumentJobCountRefused()
        selection = review_cli._read_selection(input_path, input_sha256, end)
        receipt = _measure(
            selection, input_sha256, review_sha256, job_id, plan_sha256,
            config, expected_runtime_scope, count_declaration, end,
        )
        _remaining(end)
        return receipt
    except Exception:
        pass
    raise DocumentJobCountRefused() from None
