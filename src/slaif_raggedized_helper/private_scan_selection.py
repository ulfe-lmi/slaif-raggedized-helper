"""Private checks for one operator-pinned reviewed visual selection.

The operator supplies the independent roster pin, generation and current
review decision. Neither check grants reader authority or changes native
selection. Review callbacks must cooperate with the original absolute end.
"""

from collections.abc import Callable
from dataclasses import dataclass, replace
from types import MappingProxyType

from .config import ServingStoreRootsConfig
from .context_command_input import _check_end
from .private_online_page_inventory import PageInventory
from .private_online_revision_binding import RevisionBinding, _valid_aggregate_read_cap
from .private_scan_profile import _roster_rows
from .private_scan_roster import check_scan_roster
from .private_scan_roster_sources import verify_scan_sources
from .private_visual_lookup import ReviewedPage

_FAILURE = "private scan selection refused"


@dataclass(frozen=True, slots=True, repr=False, kw_only=True)
class ScanSelection:
    """Trusted roster reference and independent current review callback."""

    path: str
    expected_sha256: str
    generation: int
    authorize_review: Callable[[ReviewedPage, float], bool]


def _snapshot(selection, end):
    _check_end(end)
    if type(selection) is not ScanSelection or not callable(selection.authorize_review):
        raise ValueError
    return replace(selection)


def _check_selection(selection, expected, end):
    _check_end(end)
    if (
        selection.path is not expected.path
        or selection.expected_sha256 is not expected.expected_sha256
        or selection.generation is not expected.generation
        or selection.authorize_review is not expected.authorize_review
    ):
        raise ValueError


def _check_pin(selection, expected, pages, end):
    _check_selection(selection, expected, end)
    if not check_scan_roster(
        expected.path, expected.expected_sha256, pages, generation=expected.generation, end=end,
    ):
        raise ValueError
    _check_selection(selection, expected, end)


def _review(selection, expected, page, end):
    _check_selection(selection, expected, end)
    if expected.authorize_review(page, end) is not True:
        raise ValueError
    _check_selection(selection, expected, end)
    return True


def scan_selection_current(selection, pages, *, end) -> bool:
    """Recheck the pinned roster around one bounded review sweep without store reads."""
    try:
        expected = _snapshot(selection, end)
        _check_pin(selection, expected, pages, end)
        for page in pages:
            _review(selection, expected, page, end)
        _check_pin(selection, expected, pages, end)
        return True
    except Exception:
        return False


def prepare_scan_selection(
    selection, pages, *, inventory, store_roots, aggregate_read_cap,
    byte_ceiling, body_cap_bytes, end,
) -> dict[str, RevisionBinding]:
    """Release complete source bindings only for the exact current page inventory."""
    try:
        expected = _snapshot(selection, end)
        _check_pin(selection, expected, pages, end)
        if (
            type(inventory) is not PageInventory
            or type(inventory._pages) is not MappingProxyType
            or len(inventory._pages) != len(pages)
            or type(store_roots) is not ServingStoreRootsConfig
            or not _valid_aggregate_read_cap(aggregate_read_cap)
            or type(byte_ceiling) is not int or byte_ceiling < 1
            or type(body_cap_bytes) is not int or body_cap_bytes < 1
        ):
            raise ValueError
        records = inventory._pages
        if records.keys() != {page.work.binding.image_ref.image_id for page in pages}:
            raise ValueError
        originals = ServingStoreRootsConfig._check_path(store_roots.originals)
        derived = ServingStoreRootsConfig._check_path(store_roots.derived)
        snapshots = ServingStoreRootsConfig._check_path(store_roots.snapshots)

        def authorize(page, cutoff):
            if cutoff is not end:
                raise ValueError
            return _review(selection, expected, page, end)

        bindings = verify_scan_sources(
            pages, originals_root=originals, derived_root=derived,
            aggregate_read_cap=aggregate_read_cap, authorize_review=authorize, end=end,
        )
        _check_pin(selection, expected, pages, end)
        for page in pages:
            _review(selection, expected, page, end)
        if (
            inventory._pages is not records
            or (store_roots.originals, store_roots.derived, store_roots.snapshots)
            != (originals, derived, snapshots)
        ):
            raise ValueError
        _roster_rows(pages, inventory, None, bindings, byte_ceiling, body_cap_bytes)
        _check_pin(selection, expected, pages, end)
        return bindings
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
