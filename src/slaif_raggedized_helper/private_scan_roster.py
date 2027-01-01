"""Private roster bytes for one explicitly approved visual selection.

The operator owns review approval, the independent pin, private file placement
and retention. The v1 kind identifies the wire version. Neither entry grants
reader authority or changes native selection. Source bytes and retained review
records are checked by their respective consumers, outside this record check.
"""

from hashlib import sha256

from . import private_evaluate_input_file as checked_file
from .context_command_input import _check_end
from .private_online_serving_plan import _valid_pin
from .private_page_visual_blocks import _check_revision
from .private_visual_lookup import ReviewedPage, _page_identity
from .source_admission import Source
from .source_evidence import _json

__all__ = ("scan_roster_bytes", "check_scan_roster")

_MAX_BYTES = 32768
_FAILURE = "private scan roster refused"


def scan_roster_bytes(pages: tuple[ReviewedPage, ...], *, generation: int, end: float) -> bytes:
    """Return canonical bytes with the reviewed page identities in caller order."""
    try:
        _check_end(end)
        if (
            type(pages) is not tuple or not 1 <= len(pages) <= 32
            or type(generation) is not int or not 1 <= generation <= 2**53 - 1
        ):
            raise ValueError
        rows = []
        image_ids = set()
        coordinates = set()
        revisions = {}
        for page in pages:
            _check_end(end)
            scope, manifest_id, work_key = _page_identity(page)
            revision = page.revision
            source = revision.source
            if (
                type(revision.revision_id) is not str or type(revision.blob) is not str
                or Source.model_validate(vars(source), strict=True) != source
            ):
                raise ValueError
            _check_revision(revision, page.work)
            binding = page.work.binding
            image_id = binding.image_ref.image_id
            coordinate = (scope.revision_id, binding.page_number)
            if (
                image_id in image_ids or coordinate in coordinates
                or revisions.setdefault(scope.document_id, scope.revision_id) != scope.revision_id
            ):
                raise ValueError
            image_ids.add(image_id)
            coordinates.add(coordinate)
            rows.append(dict(
                revision_id=scope.revision_id, scope_fingerprint=page.work.scope_fingerprint,
                page_number=binding.page_number, image_id=image_id,
                manifest_id=manifest_id, work_key=work_key,
            ))
        raw = _json(dict(kind="reviewed-scan-roster-v1", generation=generation, pages=rows))
        if len(raw) > _MAX_BYTES:
            raise ValueError
        _check_end(end)
        return raw
    except Exception:
        pass
    raise ValueError(_FAILURE) from None


def _check_roster_file(path: str, expected_sha256: str, canonical: bytes, end: float) -> bool:
    raw = checked_file._read_checked(path, end, _MAX_BYTES, checked_file.InputFileError)
    matches = sha256(raw).hexdigest() == expected_sha256 and raw == canonical
    _check_end(end)
    return matches


def check_scan_roster(
    path: str, expected_sha256: str, pages: tuple[ReviewedPage, ...], *,
    generation: int, end: float,
) -> bool:
    """Check one private regular file against the independent pin and exact roster."""
    try:
        if not _valid_pin(expected_sha256):
            return False
        canonical = scan_roster_bytes(pages, generation=generation, end=end)
        return _check_roster_file(path, expected_sha256, canonical, end)
    except Exception:
        return False
