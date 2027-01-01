"""Project one specifically reviewed retained page into private visual blocks.

The trusted operator supplies a cooperative authority callback closed over the
exact operator-held manifest ID and external review record. On each call it
checks current verified original bytes, derivative access and retention rights,
the actual approved producer and positive human fidelity review for that exact
manifest, work key and purpose. A locator carries no review or access authority.

The caller supplies the verified original revision. The projection preserves
visual provenance and uncertainty. The operator owns review, provenance
verification and current rights checks at every subsequent use. This helper
performs no inference, indexing, external release or evidence promotion.
"""

from collections.abc import Callable
from copy import deepcopy
from hashlib import sha256
import json
from math import isfinite
from time import monotonic

from .private_page_observation_record import PageWork, page_work_key
from .private_page_observation_store import read_observation
from .private_page_transcription_output import PageTranscription
from .provenance_records import Block, Dependency, Registry, catalog, extraction_id
from .schema import fingerprint
from .source_admission import Revision

_FAILURE = "private reviewed page blocks refused"


def _check_revision(revision: Revision, work: PageWork) -> None:
    scope, = catalog((revision,))
    if (
        revision.revision_id != work.binding.source_revision
        or revision.blob != work.binding.original_sha256
        or revision.source.media_type != "application/pdf"
        or scope.redistribution_rights != "allowed"
        or fingerprint({
            "kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json"),
        }) != work.scope_fingerprint
    ):
        raise ValueError


def _project(
    transcription: PageTranscription, revision: Revision, page_ref: str,
    work_key: str, manifest_id: str, image_id: str,
) -> tuple[Dependency, tuple[Block, ...]]:
    if not transcription.lines:
        raise ValueError
    definition = json.dumps({
        "kind": "reviewed-page-visual-blocks-v1",
        "page_work_key": work_key,
        "manifest_id": manifest_id,
        "image_id": image_id,
    }, sort_keys=True, separators=(",", ":"))
    dependency = Dependency(
        schema_version=1, revision_id=revision.revision_id,
        extraction_id=extraction_id(definition), definition=definition,
    )
    uncertainty = "reviewed visual transcription"
    if transcription.unreadable:
        uncertainty += " with unreadable material"
    blocks = []
    for order, text in enumerate(transcription.lines):
        anchor = f"{page_ref}:line:{order + 1}"
        digest = sha256(text.encode("utf-8")).hexdigest()
        blocks.append(Block(
            schema_version=1, revision_id=revision.revision_id,
            extraction_id=dependency.extraction_id,
            block_id=fingerprint({
                "kind": "reviewed-page-visual-block-v1",
                "extraction_id": dependency.extraction_id, "anchor": anchor, "text_sha256": digest,
            }),
            order=order, kind="visual", anchor=anchor, text=text, text_sha256=digest,
            origin="visual_transcription", page_ref=page_ref, uncertainty=uncertainty,
        ))
    result = tuple(blocks)
    Registry((revision,), (dependency,), result)
    return dependency, result


def read_reviewed_page_blocks(
    root: str,
    manifest_id: str,
    work: PageWork,
    *,
    revision: Revision,
    authorize: Callable[[PageWork, float], bool],
    end: float,
) -> tuple[Dependency, tuple[Block, ...]]:
    """Read one authorized observation and validate its private visual projection."""
    try:
        if (
            type(end) is not float or not isfinite(end) or not 0 < end - monotonic() <= 30
            or type(revision) is not Revision or not callable(authorize)
        ):
            raise ValueError
        key = page_work_key(work)
        _check_revision(revision, work)
        approved_revision = deepcopy(revision)
        page_ref = f"page:{work.binding.page_number}"
        image_id = work.binding.image_ref.image_id

        def current(candidate: PageWork) -> bool:
            if (
                monotonic() >= end or candidate is not work
                or page_work_key(candidate) != key or revision != approved_revision
            ):
                return False
            _check_revision(revision, candidate)
            return monotonic() < end

        def authorize_current(candidate: PageWork, cutoff: float) -> bool:
            return (
                cutoff == end and current(candidate)
                and authorize(candidate, end) is True and current(candidate)
            )

        if not current(work):
            raise ValueError
        observation = read_observation(
            root, manifest_id, work, authorize=authorize_current, end=end,
        )
        if not current(work):
            raise ValueError
        result = _project(
            observation.transcription, approved_revision, page_ref, key, manifest_id, image_id,
        )
        if authorize_current(work, end):
            return result
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
