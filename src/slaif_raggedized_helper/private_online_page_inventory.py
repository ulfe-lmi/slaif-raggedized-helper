"""Private in-memory preparation of an operator-approved citation page roster."""

import hashlib
import math
import re
from collections.abc import Mapping
from dataclasses import dataclass, replace
from time import monotonic
from types import MappingProxyType

from .private_citation_source import CitedOriginalSpan
from .private_online_page_image import (
    _MAX_PNG_BYTES,
    OriginalPageImageBinding,
    _matches_page_png,
)
from .private_online_page_read import OriginalPageReadRecord
from .private_policy_request import _MAX_DEADLINE_MS
from .provenance_records import catalog
from .source_admission import OriginalStore, Revision, Source
from .source_evidence import _json

_FAILURE = "private page inventory unavailable"
_PAGE_ANCHOR = re.compile(r"page:([1-9][0-9]{0,9})")


@dataclass(frozen=True, slots=True, repr=False, init=False)
class PageInventory:
    """Immutable, redacted index of prepared private page records."""

    _pages: Mapping[str, OriginalPageReadRecord]
    _span_pages: Mapping[tuple[str, int], tuple[OriginalPageReadRecord, str] | None]

    def __init__(self) -> None:
        raise ValueError(_FAILURE)

    def lookup(self, image_id: str) -> OriginalPageReadRecord | None:
        """Find the exact image ID for subsequent selection and authorization."""
        if type(image_id) is str and len(image_id) == 64:
            return self._pages.get(image_id)
        return None

    def page_for_span(self, span: CitedOriginalSpan) -> OriginalPageReadRecord | None:
        """Find a unique page for a span from an already verified authorized read.

        This private lookup supplies no authority. The caller must match the
        current selected revision and authorized scope and perform all final checks.
        """
        if type(span) is not CitedOriginalSpan:
            return None
        try:
            anchor = span.anchor
            document_id = span.document_id
            revision_id = span.revision_id
            source_digest = span.source_sha256
            scope_digest = span.scope_sha256
            span_pages = self._span_pages
        except AttributeError:
            return None
        if (
            type(anchor) is not str
            or type(document_id) is not str
            or type(revision_id) is not str
            or len(revision_id) != 71
            or type(source_digest) is not str
            or type(scope_digest) is not str
        ):
            return None
        match = _PAGE_ANCHOR.fullmatch(anchor)
        if match is None:
            return None
        page_number = int(match[1])
        if page_number > 2**31 - 1:
            return None

        entry = span_pages.get((revision_id, page_number))
        if entry is None:
            return None
        page, scope_sha256 = entry
        if (
            document_id == page.document_id
            and source_digest == page.binding.original_sha256
            and scope_digest == scope_sha256
        ):
            return page
        return None


def _snapshot_page(record: OriginalPageReadRecord) -> OriginalPageReadRecord:
    original = record.revision
    if (
        type(original) is not Revision
        or type(original.source) is not Source
        or type(record.binding) is not OriginalPageImageBinding
        or type(record.document_id) is not str
        or type(record.scope_bytes) is not bytes
    ):
        raise ValueError

    # Own validated metadata, including fields supplied via model_copy.
    revision = Revision.model_validate({
        "schema_version": original.schema_version,
        "revision_id": original.revision_id,
        "blob": original.blob,
        "source": {name: getattr(original.source, name) for name in Source.model_fields},
    })
    binding = replace(record.binding)
    (scope,) = catalog((revision,))
    if (
        revision.source.media_type != "application/pdf"
        or revision.source.sha256 != binding.original_sha256
        or revision.revision_id != binding.source_revision
        or scope.document_id != record.document_id
        or scope.redistribution_rights != "allowed"
        or record.scope_bytes != _json(scope.model_dump(mode="json"))
    ):
        raise ValueError
    return OriginalPageReadRecord(
        revision, record.document_id, record.scope_bytes, binding, record.png
    )


def _limits_ok(count: int, max_pages: int, max_bytes: int, end: float) -> bool:
    return (
        type(max_pages) is int
        and max_pages > 0
        and count <= max_pages
        and type(max_bytes) is int
        and max_bytes > 0
        and type(end) is float
        and math.isfinite(end)
        and 0.0 < end - monotonic() <= _MAX_DEADLINE_MS / 1000.0
    )


def _png_fits(png: bytes, remaining: int) -> bool:
    return type(png) is bytes and 33 <= len(png) <= min(remaining, _MAX_PNG_BYTES)


def prepare_page_inventory(
    records: tuple[OriginalPageReadRecord, ...], *, max_pages: int, max_bytes: int, end: float
) -> PageInventory:
    """Prepare a trusted exact tuple under positive aggregate page and PNG byte caps.

    The caller supplies immutable valid full PNGs and qualified renderer
    provenance. Preparation checks identity, canonical approved PDF scope,
    dimensions and digest. The absolute monotonic end must be in the next
    30 seconds at entry and applies through final assembly. Each record
    counts toward both caps, including pages that share the same PNG.
    The caller must match the selected revision and authorize every read.
    Ordinary failures raise one content-free ValueError.
    """
    try:
        if type(records) is not tuple or not _limits_ok(len(records), max_pages, max_bytes, end):
            raise ValueError

        remaining = max_bytes
        for record in records:
            if (
                monotonic() >= end
                or type(record) is not OriginalPageReadRecord
                or not _png_fits(record.png, remaining)
            ):
                raise ValueError
            remaining -= len(record.png)

        pages = {}
        span_pages = {}
        for record in records:
            if monotonic() >= end:
                raise ValueError
            page = _snapshot_page(record)
            image_id = page.binding.image_ref.image_id
            if image_id in pages or monotonic() >= end:
                raise ValueError
            if not _matches_page_png(page.png, page.binding):
                raise ValueError
            pages[image_id] = page
            key = (page.binding.source_revision, page.binding.page_number)
            if key in span_pages:
                # Every later rendering leaves the page ambiguous.
                span_pages[key] = None
            else:
                span_pages[key] = (page, hashlib.sha256(page.scope_bytes).hexdigest())

        inventory = object.__new__(PageInventory)
        object.__setattr__(inventory, "_pages", MappingProxyType(pages))
        object.__setattr__(inventory, "_span_pages", MappingProxyType(span_pages))
        if monotonic() < end:
            return inventory
    except Exception:
        pass
    raise ValueError(_FAILURE)


def _stored_records(
    store: OriginalStore, pages: tuple[tuple[OriginalPageImageBinding, bytes], ...], end: float
) -> tuple[OriginalPageReadRecord, ...]:
    revisions = {}
    records = []
    for binding, png in pages:
        if monotonic() >= end:
            raise ValueError
        revision_id = binding.source_revision
        if revision_id not in revisions:
            revision = store.inspect(revision_id)
            if (
                monotonic() >= end
                or revision.source.media_type != "application/pdf"
                or not revision.source.processing_approved
                or revision.source.redistribution_rights != "allowed"
            ):
                raise ValueError
            (scope,) = catalog((revision,))
            revisions[revision_id] = (
                revision, scope.document_id, _json(scope.model_dump(mode="json"))
            )
        revision, document_id, scope_bytes = revisions[revision_id]
        records.append(OriginalPageReadRecord(revision, document_id, scope_bytes, binding, png))
    return tuple(records)


def prepare_stored_page_inventory(
    root: str,
    pages: tuple[tuple[OriginalPageImageBinding, bytes], ...],
    *,
    max_pages: int,
    max_bytes: int,
    end: float,
) -> PageInventory:
    """Prepare a private inventory from an existing approved original store.

    The trusted operator supplies complete, valid, immutable full-page PNGs
    and bindings from a qualified renderer and approves their provenance.
    Preparation verifies stored PDF revisions and allowed redistribution,
    derives canonical scopes, and applies the page and aggregate byte caps.
    The same absolute monotonic deadline governs the whole operation, including
    close. This inventory confers no authority. A fresh authorized original
    read and current scope checks are still required before page release.
    """
    try:
        if (
            type(root) is not str
            or not 1 <= len(root) <= 4096
            or type(pages) is not tuple
            or not pages
            or not _limits_ok(len(pages), max_pages, max_bytes, end)
        ):
            raise ValueError
        remaining = max_bytes
        checked = []
        for pair in pages:
            if (
                monotonic() >= end
                or type(pair) is not tuple
                or len(pair) != 2
                or type(pair[0]) is not OriginalPageImageBinding
                or not _png_fits(pair[1], remaining)
            ):
                raise ValueError
            binding, png = pair
            checked.append((replace(binding), png))
            remaining -= len(png)

        store = OriginalStore._open_existing(root, end=end)
        failure = None
        try:
            records = _stored_records(store, tuple(checked), end)
            result = prepare_page_inventory(
                records, max_pages=max_pages, max_bytes=max_bytes, end=end
            )
        except BaseException as exc:
            failure = exc
        try:
            store.close()
        except BaseException as exc:
            # The first interruption survives cleanup, even if close fails.
            if failure is None or (
                isinstance(failure, Exception) and not isinstance(exc, Exception)
            ):
                failure = exc
        if failure is not None:
            raise failure
        if monotonic() < end:
            return result
    except Exception:
        pass
    raise ValueError(_FAILURE)
