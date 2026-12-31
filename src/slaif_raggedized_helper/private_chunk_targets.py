"""Private metadata paging for one explicitly selected verified ingestion bundle.

Read existing stores under one cooperative deadline. Partial PDF status is
reported as stored. Listing a chunk supplies neither serving authority nor
any independently required approval or native PDF pin.
"""

from math import isfinite
import time

from . import derived_store, ingestion_store
from .context_bundle_inputs import _propagate, _release
from .ingestion_prepare import PrepareError, _check
from .private_policy_capture import _root_path_ok
from .source_admission import OriginalStore

_MAX_CHUNKS = 4096
MAX_LIMIT = 128


def _load(original_root, derived_root, bundle_id, end):
    original = derived = None
    try:
        try:
            now = time.monotonic()
            if type(end) is not float or not isfinite(end) or not now < end <= now + 30:
                raise PrepareError()
            original = OriginalStore._open_existing(original_root, end=end)
            _check(end)
            derived = derived_store.Store._open_existing(derived_root, end=end)
            _check(end)
            verified = ingestion_store.load(original, derived, bundle_id)
            _check(end)
        except BaseException as error:
            releases, interruption = _release(derived, original)
            _propagate(releases, interruption, error)
        releases, interruption = _release(derived, original)
        if interruption is not None:
            raise interruption
        if "refused" in releases:
            raise PrepareError()
        _check(end)
        return verified
    except Exception:
        pass
    raise PrepareError() from None


def list_chunk_targets(
    original_root: str,
    derived_root: str,
    bundle_id: str,
    *,
    offset: int = 0,
    limit: int = MAX_LIMIT,
    end: float,
) -> dict:
    """Return one ordered metadata page from the fully verified bundle."""
    if (
        not _root_path_ok(original_root) or not _root_path_ok(derived_root)
        or type(bundle_id) is not str or not derived_store.HEX.fullmatch(bundle_id)
        or type(offset) is not int or not 0 <= offset < _MAX_CHUNKS
        or type(limit) is not int or not 1 <= limit <= MAX_LIMIT
    ):
        raise ValueError
    verified = _load(original_root, derived_root, bundle_id, end)
    ids = tuple(chunk.chunk_id for chunk in verified.chunks)
    total = len(ids)
    if len(set(ids)) != total:
        raise PrepareError()
    if time.monotonic() >= end:
        raise PrepareError()
    if offset >= max(1, total):
        raise ValueError
    stop = min(offset + limit, total)
    return {
        "bundle_id": bundle_id,
        "revision_id": verified.revision.revision_id,
        "adapter": verified.adapter,
        "status": verified.status,
        "total": total,
        "offset": offset,
        "chunk_ids": ids[offset:stop],
        "next_offset": stop if stop < total else None,
    }
