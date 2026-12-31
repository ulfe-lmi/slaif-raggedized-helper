"""Private original-page release admission for a citation reopen."""

from time import monotonic

from .private_online_page_image import OriginalPageImageBinding
from .private_policy_request import _MAX_DEADLINE_MS
from .private_source_read import SourceReadAuthorization
from .provenance_records import catalog
from .schema import ImageRef, fingerprint
from .source_admission import OriginalStore, Revision
from .source_evidence import _json, verify_original_read


def recheck_original_page(
    originals: OriginalStore,
    authorization: SourceReadAuthorization,
    *,
    revision: Revision,
    document_id: str,
    scope_bytes: bytes,
    binding: OriginalPageImageBinding,
    image_ref: ImageRef,
) -> bool:
    """Check one server-held citation page immediately before release.

    The caller owns the exact revision, canonical scope and page binding.
    Trusted page geometry and renderer provenance are upstream prerequisites.
    The verdict applies to this release attempt only. It carries no material
    or reusable authority and must never be used to approve model exposure.
    """
    try:
        if (
            type(originals) is not OriginalStore
            or type(authorization) is not SourceReadAuthorization
            or type(revision) is not Revision
            or type(document_id) is not str
            or type(scope_bytes) is not bytes
            or type(binding) is not OriginalPageImageBinding
            or type(image_ref) is not ImageRef
            or type(image_ref.image_id) is not str
            or type(image_ref.source_revision) is not str
        ):
            return False

        end = authorization._end
        if (
            monotonic() >= end
            or image_ref != binding.image_ref
            or binding.source_revision != revision.revision_id
            or binding.source_revision != authorization.revision_id
            or document_id != authorization.document_id
            or scope_bytes != authorization.scope_bytes
        ):
            return False

        (scope,) = catalog((revision,))
        scope_value = scope.model_dump(mode="json")
        if (
            scope.document_id != document_id
            or scope_bytes != _json(scope_value)
            or authorization.scope_digest
            != fingerprint({"kind": "embedding-source-scope-v1", "scope": scope_value})[7:]
            or revision.source.media_type != "application/pdf"
            or revision.source.sha256 != binding.original_sha256
            or scope.redistribution_rights != "allowed"
        ):
            return False

        if authorization.recheck(deadline_ms=_MAX_DEADLINE_MS) is not True:
            return False
        verify_original_read(originals, revision, end=end)
        return authorization.recheck(deadline_ms=_MAX_DEADLINE_MS) is True and monotonic() < end
    except Exception:
        return False
