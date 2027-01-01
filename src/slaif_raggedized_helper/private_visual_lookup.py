"""Private offline lookup of specifically reviewed retained page transcriptions."""

from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass
from math import isfinite
import re
from time import monotonic

from .private_page_observation_record import PageWork, page_work_key
from .private_page_visual_blocks import _check_revision, read_reviewed_page_blocks
from .private_policy_capture import _root_path_ok
from .provenance_records import Block, Grants, Restrictions, Scope, catalog, reader_allows
from .raw_lexical_search import _authority
from .source_admission import Revision

_FAILURE = "private visual lookup refused"
_MANIFEST = re.compile(r"[0-9a-f]{64}")


@dataclass(frozen=True, slots=True, repr=False)
class ReviewedPage:
    manifest_id: str
    work: PageWork
    revision: Revision


@dataclass(frozen=True, slots=True, repr=False)
class VisualHit:
    revision_id: str
    page_number: int
    image_id: str
    manifest_id: str
    work_key: str
    extraction_id: str
    scope: Scope
    blocks: tuple[Block, ...]
    score: float


def _page_identity(page: ReviewedPage) -> tuple[Scope, str, str]:
    if (
        type(page) is not ReviewedPage
        or type(page.manifest_id) is not str
        or not _MANIFEST.fullmatch(page.manifest_id)
    ):
        raise ValueError
    scope, = catalog((page.revision,))
    return scope, page.manifest_id, page_work_key(page.work)


def _checked_ranks(ranks: object, size: int) -> tuple[tuple[int, float], ...]:
    if type(ranks) is not tuple or len(ranks) > size:
        raise ValueError
    previous = -1
    for pair in ranks:
        if type(pair) is not tuple or len(pair) != 2:
            raise ValueError
        index, score = pair
        if (
            type(index) is not int or not previous < index < size
            or type(score) is not float or not isfinite(score) or score <= 0.0
        ):
            raise ValueError
        previous = index
    return ranks


def search_reviewed_pages(
    root: str,
    pages: tuple[ReviewedPage, ...],
    query: str,
    *,
    grants: Grants | None,
    restrictions: Restrictions | None = None,
    authorize: Callable[[tuple[ReviewedPage, ...], float], bool],
    end: float,
    k: int = 5,
) -> tuple[VisualHit, ...]:
    """Rank eligible pages under one cooperative, current operator decision.

    The trusted callback checks current reader scope, original bytes, producer
    approval, access and retention, and positive human fidelity review of each
    exact manifest and work key for visual lookup. It receives only eligible
    pages in input order and must finish under the supplied absolute cutoff.
    Its decision grants no release authority to the returned visual evidence.
    """
    try:
        if (
            type(end) is not float or not isfinite(end) or not 0 < end - monotonic() <= 30
            or not _root_path_ok(root)
            or type(pages) is not tuple or not 1 <= len(pages) <= 32
            or type(query) is not str or not 1 <= len(query) <= 8192
            or not query.strip() or len(query.encode("utf-8")) > 32768
            or type(k) is not int or not 1 <= k <= 32
            or not callable(authorize)
        ):
            raise ValueError
        authority = _authority(grants, restrictions)
        identities = tuple(_page_identity(page) for page in pages)
        coordinates = {
            (scope.revision_id, page.work.binding.page_number)
            for page, (scope, _, _) in zip(pages, identities, strict=True)
        }
        if len(coordinates) != len(pages) or monotonic() >= end:
            raise ValueError

        eligible_indices = tuple(
            index for index, (scope, _, _) in enumerate(identities)
            if reader_allows(scope, *authority)
        )
        if monotonic() >= end:
            raise ValueError
        if not eligible_indices:
            return ()

        eligible = deepcopy(tuple(pages[index] for index in eligible_indices))
        callback_pages = deepcopy(eligible)
        eligible_identities = tuple(identities[index] for index in eligible_indices)
        for page in eligible:
            _check_revision(page.revision, page.work)

        def unchanged() -> bool:
            return (
                monotonic() < end and _authority(grants, restrictions) == authority
                and all(_page_identity(page) == identity
                        for page, identity in zip(pages, identities, strict=True))
                and all(_page_identity(page) == identity
                        for page, identity in zip(callback_pages, eligible_identities, strict=True))
                and monotonic() < end
            )

        def approved() -> bool:
            return unchanged() and authorize(callback_pages, end) is True and unchanged()

        if not approved():
            raise ValueError
        projected = []
        texts = []
        for page in eligible:
            def authorize_page(work: PageWork, cutoff: float) -> bool:
                return work is page.work and cutoff == end and approved()

            dependency, blocks = read_reviewed_page_blocks(
                root, page.manifest_id, page.work, revision=page.revision,
                authorize=authorize_page, end=end,
            )
            if monotonic() >= end:
                raise ValueError
            text = "\n".join(block.text for block in blocks)
            if not text.strip() or len(text.encode("utf-8")) > 8448:
                raise ValueError
            projected.append((dependency, blocks))
            texts.append(text)

        from .private_visual_ranking import rank_page_texts

        ranks = _checked_ranks(rank_page_texts(query, tuple(texts), end=end), len(eligible))
        hits = []
        for index, score in ranks:
            page = eligible[index]
            scope, manifest_id, key = eligible_identities[index]
            dependency, blocks = projected[index]
            binding = page.work.binding
            hits.append(VisualHit(
                scope.revision_id, binding.page_number, binding.image_ref.image_id,
                manifest_id, key, dependency.extraction_id, scope, blocks, score,
            ))
        hits.sort(key=lambda hit: (-hit.score, hit.revision_id, hit.page_number))
        result = tuple(hits[:k])
        if approved():
            return result
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
