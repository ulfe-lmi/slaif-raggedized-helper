"""Private publication and fresh semantic verification of native bundles."""

from copy import deepcopy
from dataclasses import dataclass
import time
from weakref import ref

from . import derived_store, ingestion_bundle, structured_text
from .provenance_records import catalog
from .source_admission import OriginalStore


_MAX_RECHECK_BYTES = 512 * 1024
_MAX_RECHECK_CHUNKS = 128
_MAX_RECHECK_BLOCKS = 512


@dataclass(frozen=True, slots=True, repr=False)
class _BundleParse:
    originals: ref
    derived: ref
    container_id: str
    manifest: bytes
    members: tuple
    original: bytes
    parsed: ingestion_bundle.Validated


class _AdjacentBundleParse:
    """One private parse slot for consecutive verified partition rows."""

    def __init__(self):
        self._entry = None

    def clear(self):
        self._entry = None

    def load(self, originals, derived, container_id):
        entry = self._entry
        self.clear()
        try:
            return _load(originals, derived, container_id, self, entry)
        finally:
            entry = None


class IngestionStoreError(ValueError):
    """Input-free refusal of publication or load."""


def _check(end):
    if time.monotonic() >= end:
        raise ValueError


def _stores(originals, derived):
    if type(originals) is not OriginalStore or type(derived) is not derived_store.Store:
        raise ValueError


def publish(originals, derived, metadata, members):
    """Validate against the original, then publish canonical bytes."""
    end = time.monotonic() + 60
    try:
        _stores(originals, derived)
        _check(end)
        value = ingestion_bundle.validate(originals, metadata, members)
        _check(end)
        fixed = tuple(derived_store.Member(name, data) for name, data in value.members)
        ident = derived.publish(value.metadata_json, fixed)
        _check(end)
        return ident
    except Exception:
        raise IngestionStoreError('ingestion store refused') from None


def load(originals, derived, container_id):
    """Verify container integrity and revalidate against the current original."""
    return _load(originals, derived, container_id)


def _load(originals, derived, container_id, scratch=None, entry=None):
    end = time.monotonic() + 60
    try:
        _stores(originals, derived)
        if type(container_id) is not str or not derived_store.HEX.fullmatch(container_id):
            raise ValueError
        _check(end)
        snapshot = derived.load(container_id)
        _check(end)
        manifest = derived_store._parse(snapshot.manifest)
        metadata = derived_store._encode(manifest['metadata'])
        members = tuple((member.name, member.data) for member in snapshot.members)
        _check(end)
        if (
            entry is not None
            and entry.originals() is originals and entry.derived() is derived
            and entry.container_id == container_id
            and entry.manifest == snapshot.manifest and entry.members == members
        ):
            recheck_end = min(end, time.monotonic() + structured_text.MAX_SECONDS)
            revision, raw = originals.read_verified(
                entry.parsed.revision.revision_id, max_bytes=len(entry.original),
            )
            scope, = catalog((revision,))
            _check(recheck_end)
            if (
                revision == entry.parsed.revision and raw == entry.original
                and scope == entry.parsed.scope
            ):
                value = deepcopy(entry.parsed)
                _check(recheck_end)
                scratch._entry = entry
                return value
        entry = None
        value = ingestion_bundle.validate(originals, metadata, members)
        saved = None
        if (
            scratch is not None and value.adapter == 'structured_text'
            and len(value.blocks) <= _MAX_RECHECK_BLOCKS
            and len(value.chunks) <= _MAX_RECHECK_CHUNKS
        ):
            size = len(snapshot.manifest) + sum(len(data) for _, data in members)
            if size + value.revision.source.size <= _MAX_RECHECK_BYTES:
                # The structured validator compared these blocks to the exact original.
                original = ''.join(block.text for block in value.blocks).encode('utf-8')
                if len(original) == value.revision.source.size:
                    saved = _BundleParse(ref(originals), ref(derived), container_id,
                                         snapshot.manifest, members, original, deepcopy(value))
        _check(end)
        if scratch is not None:
            scratch._entry = saved
        return value
    except Exception:
        if scratch is not None:
            scratch.clear()
        raise IngestionStoreError('ingestion store refused') from None
    finally:
        entry = None
