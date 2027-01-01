"""Privately prepare and reopen one provisional observation for operator inspection."""

from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass

from .config import GeneratorConfig
from .context_command_input import _check_end
from .model_clients.gateway import GatewayRenderedBudgetRoute
from .model_clients.transport import GatewayTransport
from .private_online_page_image import _MAX_PNG_BYTES, OriginalPageImageBinding, _matches_page_png
from .private_page_observation_record import PageWork, encode_observation, page_work_key
from .private_page_observation_store import read_observation
from .private_page_preparation import (
    PreparedPage,
    _MANIFEST_ID,
    _Phase,
    _REQUEST_ID,
    _checked_usage,
    _private_directory,
    prepare_page,
)
from .private_page_render import (
    _MAX_PDF_BYTES,
    _check_page,
    _check_request,
    render_stored_citation_page,
)
from .private_page_render_process import _owned_cleanup
from .private_page_transcription import PageObservation
from .private_page_visual_blocks import _check_revision
from .private_scan_restart import ApprovedScanProducer, _capture_producer
from .provenance_records import catalog
from .schema import fingerprint
from .source_admission import OriginalStore, Revision

_FAILURE = "private page inspection refused"


@dataclass(frozen=True, slots=True, repr=False)
class PageInspection:
    revision: Revision
    work: PageWork
    png: bytes
    receipt: PreparedPage
    observation: PageObservation


def _receipt_fields(receipt, key, request_id):
    if (
        type(receipt) is not PreparedPage
        or type(receipt.status) is not str or receipt.status not in ("retained", "reused")
        or type(receipt.work_key) is not str or receipt.work_key != key
        or type(receipt.request_id) is not str or not _REQUEST_ID.fullmatch(receipt.request_id)
        or (receipt.status == "retained" and receipt.request_id != request_id)
        or type(receipt.manifest_id) is not str or not _MANIFEST_ID.fullmatch(receipt.manifest_id)
    ):
        raise ValueError
    return receipt.status, receipt.request_id, receipt.manifest_id, _checked_usage(receipt.usage)


def prepare_page_inspection(
    originals_root: str,
    revision_id: str,
    page: int,
    *,
    derived_root: str,
    attempt_root: str,
    tool_sha256: str,
    runtime_sha256: str,
    producer: ApprovedScanProducer,
    request_id: str,
    config: GeneratorConfig,
    transport: GatewayTransport,
    budget: GatewayRenderedBudgetRoute,
    authorize_source: Callable[[str, int, float], bool],
    authorize: Callable[[PageWork, _Phase, float], bool],
    authorize_inspection: Callable[[PageWork, str, float], bool],
    end: float,
) -> PageInspection:
    """Return one verified provisional page under current inspection authority."""
    try:
        _check_page(revision_id, page)
        _check_request(originals_root, tool_sha256, runtime_sha256, end)
        if (
            type(request_id) is not str or not _REQUEST_ID.fullmatch(request_id)
            or not all(map(callable, (authorize_source, authorize, authorize_inspection)))
        ):
            raise ValueError
        approved = _capture_producer(producer)
        roots = (originals_root, derived_root, attempt_root)
        identities = tuple(map(_private_directory, roots))
        if len(set(identities)) != len(roots):
            raise ValueError

        def check(cutoff):
            _check_end(cutoff)
            if (
                cutoff > end or _capture_producer(producer) != approved
                or tuple(map(_private_directory, roots)) != identities
            ):
                raise ValueError
            _check_end(cutoff)

        def source_authority(cutoff):
            check(cutoff)
            if authorize_source(revision_id, page, cutoff) is not True:
                raise ValueError
            check(cutoff)

        def read_original(store, cutoff):
            current, _ = store.read_verified(revision_id, max_bytes=_MAX_PDF_BYTES)
            check(cutoff)
            return current

        source_authority(end)
        original = OriginalStore._open_existing(originals_root, end=end)
        with _owned_cleanup(original.close):
            revision = read_original(original, end)
            approved_revision = deepcopy(revision)
            scope, = catalog((revision,))
            if (
                scope.revision_id != revision_id or scope.redistribution_rights != "allowed"
                or revision.source.media_type != "application/pdf"
            ):
                raise ValueError

            def current_source(cutoff):
                source_authority(cutoff)
                if (
                    read_original(original, cutoff) != approved_revision
                    or revision != approved_revision
                ):
                    raise ValueError

            current_source(end)
            binding, png = render_stored_citation_page(
                originals_root, revision_id, page, tool_sha256=tool_sha256,
                runtime_sha256=runtime_sha256, end=end,
            )
            if (
                type(binding) is not OriginalPageImageBinding or binding.page_number != page
                or type(png) is not bytes or not 33 <= len(png) <= _MAX_PNG_BYTES
                or not _matches_page_png(png, binding)
            ):
                raise ValueError
            work = PageWork(
                binding=binding, model=approved.model,
                backend_fingerprint=approved.backend_fingerprint,
                projector_fingerprint=approved.projector_fingerprint,
                producer_fingerprint=approved.producer_fingerprint,
                scope_fingerprint=fingerprint({
                    "kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json"),
                }),
                observation_format=approved.observation_format,
            )
            _check_revision(revision, work)
            key = page_work_key(work)

            def current_work(cutoff):
                current_source(cutoff)
                if page_work_key(work) != key:
                    raise ValueError

            def approve_phase(candidate, phase, cutoff):
                current_work(cutoff)
                if candidate is not work or authorize(work, phase, cutoff) is not True:
                    raise ValueError
                current_work(cutoff)
                return True

            current_work(end)
            receipt = prepare_page(
                work, png, attempt_root=attempt_root, derived_root=derived_root,
                request_id=request_id, config=config, transport=transport, budget=budget,
                authorize=approve_phase, end=end,
            )
            fields = _receipt_fields(receipt, key, request_id)
            _, original_request, manifest, usage = fields

        def verify_named_original(cutoff):
            store = OriginalStore._open_existing(originals_root, end=cutoff)
            with _owned_cleanup(store.close):
                if read_original(store, cutoff) != approved_revision:
                    raise ValueError
            check(cutoff)

        def approve_readback(candidate, cutoff):
            source_authority(cutoff)
            verify_named_original(cutoff)
            if (
                candidate is not work or page_work_key(work) != key
                or _receipt_fields(receipt, key, request_id) != fields
                or authorize_inspection(work, manifest, cutoff) is not True
            ):
                raise ValueError
            source_authority(cutoff)
            verify_named_original(cutoff)
            if page_work_key(work) != key or _receipt_fields(receipt, key, request_id) != fields:
                raise ValueError
            return True

        observation = read_observation(
            derived_root, manifest, work, authorize=approve_readback, end=end,
        )
        if (
            type(observation) is not PageObservation
            or observation.request_id != original_request
            or _checked_usage(observation.usage) != usage
        ):
            raise ValueError
        encoded = encode_observation(work, observation)
        source_authority(end)
        verify_named_original(end)
        if (
            page_work_key(work) != key or _receipt_fields(receipt, key, request_id) != fields
            or revision != approved_revision or encode_observation(work, observation) != encoded
        ):
            raise ValueError
        check(end)
        return PageInspection(revision, work, png, receipt, observation)
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
