"""Private release of one approved citation page."""

from __future__ import annotations

from dataclasses import dataclass
from functools import partial
from time import monotonic
from typing import TYPE_CHECKING

from .private_online_page_image import (
    _MAX_PNG_BYTES,
    OriginalPageImageBinding,
    _matches_page_png,
)
from .private_online_page_original import recheck_original_page
from .private_online_serving_stores import ExistingStorePair, _first_fault
from .private_policy_capture import PolicyCaptureReader
from .private_policy_request import _MAX_DEADLINE_MS
from .private_source_read import _authorize_source_read_fixed_end
from .provenance_records import Restrictions, catalog
from .source_admission import OriginalStore, Revision
from .source_evidence import _json

if TYPE_CHECKING:
    from .private_online_serving_stores import PageStoreCustody


@dataclass(frozen=True, slots=True, repr=False)
class OriginalPageReadRecord:
    """Server-owned page whose immutable PNG validity was verified upstream."""

    revision: Revision
    document_id: str
    scope_bytes: bytes
    binding: OriginalPageImageBinding
    png: bytes


def read_original_page(
    image_id: str,
    supplied_bytes: bytes,
    reader: PolicyCaptureReader,
    *,
    restrictions: Restrictions | None,
    end: float,
    originals: OriginalStore | None = None,
    original_root: str | None = None,
    page_store_custody: PageStoreCustody | None = None,
    record: OriginalPageReadRecord,
    max_bytes: int,
) -> bytes | None:
    """Release exact PNG bytes after a fresh source-read authorization.

    The trusted caller selects the approved record and sets the release cap.
    The original absolute monotonic request end covers authorization and
    original verification. Any later staging uses that same end and owns its
    delivery checks. PNG validity and renderer provenance are upstream
    prerequisites. The byte checks here confirm the bound shape and digest.
    Either borrow an exact OriginalStore or supply both the trusted existing
    original root and a caller-retained PageStoreCustody. The owned mode reserves
    after authorization and material checks, opens only the original store, and
    requires clean settlement and a final current authorization within the exact
    end before releasing bytes. Pending owners remain attached for explicit
    quiescent retry. Ordinary failures return None. The first interruption
    propagates after close and settlement have both been attempted.
    """
    try:
        if originals is None:
            if type(original_root) is not str or not original_root:
                return None
            from .private_online_serving_stores import PageStoreCustody

            if (
                type(page_store_custody) is not PageStoreCustody
                or not page_store_custody._initialized()
            ):
                return None
        elif type(originals) is not OriginalStore or (
            original_root is not None or page_store_custody is not None
        ):
            return None

        if (
            type(record) is not OriginalPageReadRecord
            or type(record.revision) is not Revision
            or type(record.binding) is not OriginalPageImageBinding
            or type(record.png) is not bytes
            or type(image_id) is not str
            or type(max_bytes) is not int
            or not 33 <= len(record.png) <= min(max_bytes, _MAX_PNG_BYTES)
        ):
            return None
        image_ref = record.binding.image_ref
        if image_id != image_ref.image_id:
            return None
        authorization = _authorize_source_read_fixed_end(
            reader,
            supplied_bytes,
            end=end,
            document=record.document_id,
            revision=record.revision.revision_id,
            scope_bytes=record.scope_bytes,
            restrictions=restrictions,
        )
        if not _matches_page_png(record.png, record.binding):
            return None
        verify = partial(
            recheck_original_page,
            authorization=authorization,
            revision=record.revision,
            document_id=record.document_id,
            scope_bytes=record.scope_bytes,
            binding=record.binding,
            image_ref=image_ref,
        )
        if originals is not None:
            return record.png if verify(originals) else None

        (scope,) = catalog((record.revision,))
        if (
            scope.redistribution_rights != "allowed"
            or _json(scope.model_dump(mode="json")) != record.scope_bytes
            or record.revision.source.media_type != "application/pdf"
            or record.binding.source_revision != record.revision.revision_id
            or record.binding.original_sha256 != record.revision.source.sha256
            or authorization.recheck(deadline_ms=_MAX_DEADLINE_MS) is not True
            or monotonic() >= end
        ):
            return None
        if (
            _verify_owned_page(original_root, page_store_custody, end, verify)
            and authorization.recheck(deadline_ms=_MAX_DEADLINE_MS) is True
            and monotonic() < end
        ):
            return record.png
        return None
    except Exception:
        return None
    finally:
        supplied_bytes = None


def _verify_owned_page(original_root, custody, end, verify) -> bool:
    pair = ExistingStorePair(end)
    acquired = verified = settled = False
    read_fault = close_fault = settle_fault = None

    custody.reserve()
    try:
        custody.attach(pair)
        pair.acquire_original(original_root)
        acquired = True
        verified = verify(pair.original)
    except BaseException as exc:
        read_fault = exc
    finally:
        try:
            # Acquisition owns its rollback. A pending rollback stays
            # attached for the caller's explicit retry.
            if acquired:
                pair.release()
        except BaseException as exc:
            close_fault = exc
        finally:
            try:
                settled = custody.settle()
            except BaseException as exc:
                settle_fault = exc

    fault = _first_fault(read_fault, close_fault, settle_fault)
    if fault is not None:
        raise fault
    return verified and settled is True
