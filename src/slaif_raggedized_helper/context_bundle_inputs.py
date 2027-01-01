"""Bounded verified one-target input for private contextualization.

The loader admits the exact bounded identifiers and caller DTOs, revalidated
through the existing nominal provenance snapshot rules, before any
store is opened, then performs one real ``ingestion_store.load`` under
existing-only read owners.  The genuine loader re-parses the bounded
structured text of the already-admitted original, so no separate
extraction, rechunking or rewriting happens here and the selected chunk
keeps its exact fragment order.  An explicit operator pin also permits a
fully native PDF through the same load, without fresh PDF extraction.
The read owners create nothing and cannot publish. Their only release
path is the existing bounded close. The same
finite ``end`` is reasserted across every phase.  A first non-ordinary
interruption keeps its identity, every ordinary refusal is a fixed
content-free ``BundleInputError`` carrying truthful fixed release-state
codes, and owners release in reverse acquisition order even after an
ordinary peer release failure.  The yielded receipt names no owner, byte
or diagnostic path.
"""

from __future__ import annotations

import contextlib
import math
import re
import time
from dataclasses import dataclass, field
from hmac import compare_digest

from . import derived_store, ingestion_store
from . import provenance_records as p
from .ingestion_bundle import Validated
from .private_native_page_comparison import verify_native_pages
from .schema import fingerprint
from .source_admission import AdmissionError, OriginalStore

_BUNDLE_ID = re.compile(r"[0-9a-f]{64}\Z")
_TARGET_ID = re.compile(r"sha256:[0-9a-f]{64}\Z")
_ROOT_MAX = 1024

# Polling-clock seam; every phase reasserts the same finite end through it.
_now = time.monotonic


class BundleInputError(ValueError):
    """Fixed content-free refusal of a verified bundle input."""

    def __init__(self, code, *, releases=()):
        super().__init__("bundle input refused: " + code)
        self.code = code
        self.releases = tuple(releases)


@dataclass(frozen=True, slots=True)
class NativePageBinding:
    """Exact verified records for the selected target of a pinned native PDF."""

    bundle_id: str
    native_page_sha256: str
    revision: p.Revision = field(repr=False)
    dependency: p.Dependency = field(repr=False)
    blocks: tuple[p.Block, ...] = field(repr=False)
    target: p.Chunk = field(repr=False)


@dataclass(frozen=True)
class BundleInputs:
    """Authoritative verified records for exactly one admitted target chunk."""

    revision: p.Revision
    scope: p.Scope
    dependency: p.Dependency
    blocks: tuple
    target: p.Chunk
    registry: p.Registry
    grants: p.Grants
    restrictions: p.Restrictions | None
    native_page: NativePageBinding | None = None


def _native_page_digest(bundle_id: str, verified: Validated) -> str:
    return fingerprint(
        {
            "kind": "native-page-pin",
            "version": 1,
            "bundle_id": bundle_id,
            "source_sha256": verified.revision.source.sha256,
            "revision_id": verified.revision.revision_id,
            "extraction_id": verified.dependency.extraction_id,
        }
    ).removeprefix("sha256:")


def native_page_pin(originals, derived, bundle_id, runtime, *, policy) -> str:
    """Compare the exact PDF bundle afresh for a trusted offline caller.

    The operator records the returned v1 digest in protected approval only
    after this fresh comparison. A matching pin establishes identity only.
    Existing approvals, policy and current scope remain necessary.
    """
    verified = verify_native_pages(originals, derived, bundle_id, runtime, policy=policy)
    return _native_page_digest(bundle_id, verified)


def _admit(original_root, derived_root, bundle_id, target_chunk_id, grants, restrictions, end):
    """Admit the exact bounded identifiers and DTOs before any store opens."""
    for root in (original_root, derived_root):
        if type(root) is not str or not root.startswith("/") or not 1 <= len(root) <= _ROOT_MAX:
            raise BundleInputError("identity")
    if type(bundle_id) is not str or _BUNDLE_ID.fullmatch(bundle_id) is None:
        raise BundleInputError("identity")
    if type(target_chunk_id) is not str or _TARGET_ID.fullmatch(target_chunk_id) is None:
        raise BundleInputError("identity")
    if type(grants) is not p.Grants:
        raise BundleInputError("identity")
    if restrictions is not None and type(restrictions) is not p.Restrictions:
        raise BundleInputError("identity")
    # The existing nominal provenance snapshot rules revalidate the actual
    # caller DTO shapes, including copies with bypassed validators, so a
    # malformed DTO is refused here and no store is ever opened.  The
    # original verified caller objects are preserved for the downstream
    # builder.
    try:
        p._snapshot(grants, p.Grants)
        if restrictions is not None:
            p._snapshot(restrictions, p.Restrictions)
    except (ValueError, TypeError, AttributeError):
        raise BundleInputError("identity") from None
    if type(end) is not float or not math.isfinite(end):
        raise BundleInputError("identity")
    if not _now() < end:
        raise BundleInputError("expired")


def _check_end(end):
    """Reassert the same finite end across every phase."""
    if not _now() < end:
        raise BundleInputError("expired")


def _release(*owners):
    """Release in reverse acquisition order; keep going after ordinary failures."""
    releases = []
    nonordinary = None
    for owner in owners:
        if owner is None:
            continue
        try:
            owner.close()
        except BaseException as error:
            releases.append("refused")
            if nonordinary is None and not isinstance(error, Exception):
                nonordinary = error
        else:
            releases.append("clean")
    return releases, nonordinary


def _propagate(releases, nonordinary, error):
    """Apply the fixed first-interruption priority to the phase outcome."""
    if nonordinary is not None and isinstance(error, Exception):
        raise nonordinary
    if not isinstance(error, Exception):
        raise error
    if isinstance(error, BundleInputError):
        raise type(error)(error.code, releases=tuple(releases)) from None
    if isinstance(
        error, (ingestion_store.IngestionStoreError, derived_store.StoreError, AdmissionError)
    ):
        raise BundleInputError("store", releases=tuple(releases)) from None
    raise error


@contextlib.contextmanager
def verified_bundle_inputs(
    original_root,
    derived_root,
    bundle_id,
    target_chunk_id,
    *,
    grants,
    restrictions,
    end,
    native_page_sha256=None,
):
    """Yield the verified records of exactly one admitted existing chunk.

    By default the loader re-parses bounded structured text under existing-only
    read owners. A trusted operator may supply the protected pin of a fully
    native PDF for a recheck of the stored records without launching the PDF
    parser. The registry binds the exact requested chunk and its scope must
    satisfy the supplied current grants and restrictions before the yield.
    Refusals use fixed content-free errors.
    """
    _admit(original_root, derived_root, bundle_id, target_chunk_id, grants, restrictions, end)
    if native_page_sha256 is not None and (
        type(native_page_sha256) is not str or _BUNDLE_ID.fullmatch(native_page_sha256) is None
    ):
        raise BundleInputError("identity")
    _check_end(end)
    original = None
    derived = None
    try:
        original = OriginalStore._open_existing(original_root, end=end)
        _check_end(end)
        derived = derived_store.Store._open_existing(derived_root, end=end)
        _check_end(end)
        verified = ingestion_store.load(original, derived, bundle_id)
        _check_end(end)
        if native_page_sha256 is None:
            if verified.adapter != "structured_text" or verified.status != "complete_text":
                raise BundleInputError("media")
        else:
            source = verified.revision.source
            if (
                verified.adapter != "pdf_extraction"
                or source.media_type != "application/pdf"
                or verified.coverage_kind != "pdf_pages"
                or verified.status != "native_text"
                or not verified.pages
                or not verified.blocks
                or any(status != "native_text" for _, status in verified.pages)
                or not (source.title or "").strip()
                or not (source.version or "").strip()
                or not compare_digest(native_page_sha256, _native_page_digest(bundle_id, verified))
            ):
                raise BundleInputError("media")
        selected = [chunk for chunk in verified.chunks if chunk.chunk_id == target_chunk_id]
        if len(selected) != 1:
            raise BundleInputError("target")
        target = selected[0]
        try:
            registry = p.Registry((verified.revision,), (verified.dependency,), verified.blocks)
            scope = registry.bind_chunk(target)
            allowed = p.reader_allows(scope, grants, restrictions)
        except p.ProvenanceError:
            raise BundleInputError("scope") from None
        if not allowed:
            raise BundleInputError("scope")
        _check_end(end)
    except BaseException as error:
        releases, nonordinary = _release(derived, original)
        _propagate(releases, nonordinary, error)
    try:
        yield BundleInputs(
            revision=verified.revision,
            scope=scope,
            dependency=verified.dependency,
            blocks=verified.blocks,
            target=target,
            registry=registry,
            grants=grants,
            restrictions=restrictions,
            native_page=(
                NativePageBinding(
                    bundle_id=bundle_id,
                    native_page_sha256=native_page_sha256,
                    revision=verified.revision,
                    dependency=verified.dependency,
                    blocks=verified.blocks,
                    target=target,
                )
                if native_page_sha256 is not None
                else None
            ),
        )
    except BaseException as error:
        releases, nonordinary = _release(derived, original)
        _propagate(releases, nonordinary, error)
    releases, nonordinary = _release(derived, original)
    if nonordinary is not None:
        raise nonordinary
    if "refused" in releases:
        raise BundleInputError("release", releases=tuple(releases)) from None
    return
