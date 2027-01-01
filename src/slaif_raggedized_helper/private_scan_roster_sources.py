"""Verify retained sources for an independently selected, supervised scan roster."""

from collections.abc import Callable
from copy import deepcopy
from math import isfinite
from os import stat
from stat import S_ISDIR
from time import monotonic

from .config import ServingStoreRootsConfig
from .private_online_revision_binding import (
    RevisionBinding,
    _prepare_revision_binding_fixed_end,
    _valid_aggregate_read_cap,
)
from .private_page_visual_blocks import _check_revision, read_reviewed_page_blocks
from .private_visual_lookup import ReviewedPage, _page_identity
from .source_admission import MAX_ORIGINAL

_FAILURE = "private scan roster sources refused"


def verify_scan_sources(
    pages: tuple[ReviewedPage, ...],
    *,
    originals_root: str,
    derived_root: str,
    aggregate_read_cap: int,
    authorize_review: Callable[[ReviewedPage, float], bool],
    end: float,
) -> dict[str, RevisionBinding]:
    """Prepare owned revision bindings for a previously selected visual roster.

    Both roots are trusted operator inputs. The caller owns the independently
    pinned roster and current review decision for each exact manifest and work.
    This validation grants no reader authority or native snapshot membership.
    The cooperative callback and each store owner share the original absolute
    end. Store owners settle each reopen before the bindings can be returned.
    """
    try:
        if (
            type(end) is not float or not isfinite(end) or not 0 < end - monotonic() <= 30
            or type(pages) is not tuple or not 1 <= len(pages) <= 32
            or not _valid_aggregate_read_cap(aggregate_read_cap)
            or not callable(authorize_review)
        ):
            raise ValueError
        original_info = stat(ServingStoreRootsConfig._check_path(originals_root),
                             follow_symlinks=False)
        derived_info = stat(ServingStoreRootsConfig._check_path(derived_root),
                            follow_symlinks=False)
        if (
            not S_ISDIR(original_info.st_mode) or not S_ISDIR(derived_info.st_mode)
            or (original_info.st_dev, original_info.st_ino)
            == (derived_info.st_dev, derived_info.st_ino)
        ):
            raise ValueError

        identities = tuple(_page_identity(page) for page in pages)
        expected = {}
        documents = {}
        coordinates = set()
        images = set()
        for page, (scope, _, _) in zip(pages, identities, strict=True):
            _check_revision(page.revision, page.work)
            revision_id = scope.revision_id
            coordinate = (revision_id, page.work.binding.page_number)
            image_id = page.work.binding.image_ref.image_id
            if (
                coordinate in coordinates or image_id in images
                or documents.setdefault(scope.document_id, revision_id) != revision_id
            ):
                raise ValueError
            coordinates.add(coordinate)
            images.add(image_id)
            revision = page.revision
            if revision_id not in expected:
                expected[revision_id] = (deepcopy(revision), scope)
            elif expected[revision_id] != (revision, scope):
                raise ValueError

        bindings = {}

        def unchanged() -> bool:
            return (
                monotonic() < end
                and all(
                    _page_identity(page) == identity
                    and page.revision == expected[identity[0].revision_id][0]
                    for page, identity in zip(pages, identities, strict=True)
                )
                and all(
                    type(binding) is RevisionBinding
                    and (binding.revision, binding.scope) == expected[revision_id]
                    for revision_id, binding in bindings.items()
                )
                and monotonic() < end
            )

        def approved(page: ReviewedPage) -> bool:
            return unchanged() and authorize_review(page, end) is True and unchanged()

        remaining = aggregate_read_cap
        for revision_id, (revision, scope) in expected.items():
            if monotonic() >= end or revision.source.size > min(remaining, MAX_ORIGINAL):
                raise ValueError
            binding = _prepare_revision_binding_fixed_end(
                originals_root, revision_id, read_cap=min(remaining, MAX_ORIGINAL), end=end,
            )
            if type(binding) is not RevisionBinding or (binding.revision, binding.scope) != (
                revision, scope,
            ):
                raise ValueError
            remaining -= binding.revision.source.size
            bindings[revision_id] = binding

        for page in pages:
            def authorize_page(work, cutoff):
                return work is page.work and cutoff is end and approved(page)

            if not unchanged():
                raise ValueError
            _, blocks = read_reviewed_page_blocks(
                derived_root, page.manifest_id, page.work, revision=page.revision,
                authorize=authorize_page, end=end,
            )
            if not blocks:
                raise ValueError

        if all(approved(page) for page in pages) and unchanged():
            return bindings
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
