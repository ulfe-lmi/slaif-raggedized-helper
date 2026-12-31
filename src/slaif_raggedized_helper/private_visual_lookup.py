"""Private offline lookup of specifically reviewed retained page transcriptions."""

from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass, fields
from math import isfinite
import re
from time import monotonic

from .private_online_page_image import OriginalPageImageBinding
from .private_page_observation_record import PageWork, page_work_key
from .private_page_visual_blocks import _check_revision, read_reviewed_page_blocks
from .private_policy_capture import _root_path_ok
from .provenance_records import Block, Grants, Restrictions, Scope, catalog, reader_allows
from .raw_lexical_search import _authority
from .schema import Capability, ModelIdentity
from .source_admission import Revision, Source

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


def _pin_reviewed_pages(pages: tuple[ReviewedPage, ...]) -> Callable[[], bool]:
    """Capture validated page inputs for structural checks within one operation."""
    slotted = []
    records = []
    capabilities = []
    try:
        if type(pages) is not tuple or not 1 <= len(pages) <= 32:
            raise ValueError
        for page in pages:
            if type(page) is not ReviewedPage or type(page.work) is not PageWork:
                raise ValueError
            work, revision = page.work, page.revision
            if type(revision) is not Revision or type(work.binding) is not OriginalPageImageBinding:
                raise ValueError
            model, source = work.model, revision.source
            if type(model) is not ModelIdentity or type(source) is not Source:
                raise ValueError
            labels, declared = source.access_labels, model.declared_capabilities
            if (
                type(labels) is not tuple or any(type(label) is not str for label in labels)
                or type(declared) is not frozenset
                or any(type(capability) is not Capability for capability in declared)
            ):
                raise ValueError
            capabilities.extend(
                (capability, capability.name, capability.value) for capability in declared
            )
            for value, children in (
                (page, {"work": PageWork, "revision": Revision}),
                (work, {"binding": OriginalPageImageBinding, "model": ModelIdentity}),
                (work.binding, {"page_number": int, "width": int, "height": int}),
            ):
                names = tuple(field.name for field in fields(value))
                saved = tuple(getattr(value, name) for name in names)
                if any(type(leaf) is not children.get(name, str)
                       for name, leaf in zip(names, saved, strict=True)):
                    raise ValueError
                slotted.append((value, type(value), names, saved))
            for value, special_fields in (
                (revision, {"schema_version": (int,), "source": (Source,)}),
                (source, {"access_labels": (tuple,), "size": (int,),
                          "processing_approved": (bool,)}),
                (model, {"declared_capabilities": (frozenset,)}),
            ):
                data = vars(value)
                if (
                    type(data) is not dict or data.keys() != type(value).model_fields.keys()
                    or value.__pydantic_extra__ is not None
                    or any(type(name) is not str
                           or type(leaf) not in special_fields.get(name, (str, type(None)))
                           for name, leaf in data.items())
                ):
                    raise ValueError
                # Keep the dictionary reference and a separate snapshot of its entries.
                records.append((value, type(value), data, tuple(data.items())))
    except (AttributeError, TypeError, ValueError):
        raise ValueError from None

    def unchanged() -> bool:
        try:
            return (
                all(
                    type(value) is expected
                    and all(getattr(value, name) is leaf for name, leaf in zip(names, saved))
                    for value, expected, names, saved in slotted
                )
                and all(
                    type(value) is expected and vars(value) is data
                    and value.__pydantic_extra__ is None and len(data) == len(saved)
                    and all(
                        name is before_name and leaf is before_leaf
                        for (name, leaf), (before_name, before_leaf) in zip(
                            data.items(), saved, strict=True,
                        )
                    )
                    for value, expected, data, saved in records
                )
                and all(capability.name is name and capability.value is value
                        for capability, name, value in capabilities)
            )
        except (AttributeError, RuntimeError, TypeError, ValueError):
            return False

    return unchanged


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

        original_current = _pin_reviewed_pages(pages)
        eligible = deepcopy(tuple(pages[index] for index in eligible_indices))
        callback_pages = deepcopy(eligible)
        eligible_identities = tuple(identities[index] for index in eligible_indices)
        for page in eligible:
            _check_revision(page.revision, page.work)
        if tuple(_page_identity(page) for page in callback_pages) != eligible_identities:
            raise ValueError
        callback_current = _pin_reviewed_pages(callback_pages)

        def unchanged() -> bool:
            return (
                monotonic() < end and _authority(grants, restrictions) == authority
                and original_current() and callback_current()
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
