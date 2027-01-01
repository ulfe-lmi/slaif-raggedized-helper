"""Private discovery of prepared citation pages."""

from dataclasses import dataclass
from math import isfinite
from os import getpid
from time import monotonic

from .private_citation_source import CitedOriginalSpan
from .private_online_page_image import _MAX_PNG_BYTES
from .private_online_page_inventory import PageInventory
from .private_online_page_read import OriginalPageReadRecord
from .private_online_revision_binding import RevisionBinding
from .private_online_serving_pages import ServingPages
from .private_online_serving_stores import PageStoreCustody
from .private_source_read import SourceReadAuthorization
from .provenance_records import Scope
from .source_admission import Revision
from .source_evidence import _json


@dataclass(frozen=True, slots=True, repr=False)
class PageLinks:
    """Trusted configuration for optional page discovery."""

    pages: ServingPages
    revision_bindings: dict[str, RevisionBinding]
    byte_ceiling: int
    body_cap_bytes: int

    def __repr__(self) -> str:
        return "PageLinks(<redacted>)"

    def image_id_for(
        self, span: CitedOriginalSpan, authorization: SourceReadAuthorization, *, end: float
    ) -> str | None:
        """Select a canonical image ID for an already verified authorized original span.

        The caller performs the final current authorization and delivery checks.
        The image GET independently authenticates and authorizes its request.
        """
        try:
            if (
                type(self.pages) is not ServingPages
                or type(self.pages.inventory) is not PageInventory
                or type(self.pages.custody) is not PageStoreCustody
                or not self.pages.custody._initialized()
                or type(self.revision_bindings) is not dict
                or type(self.byte_ceiling) is not int
                or self.byte_ceiling < 1
                or type(self.body_cap_bytes) is not int
                or self.body_cap_bytes < 1
                or type(span) is not CitedOriginalSpan
                or type(authorization) is not SourceReadAuthorization
                or type(end) is not float
                or not isfinite(end)
                or type(authorization._end) is not float
                or end != authorization._end
                or authorization._owner_pid != getpid()
                or authorization._invalid is not False
                or not monotonic() < end
            ):
                return None

            page = self.pages.inventory.page_for_span(span)
            if (
                type(page) is not OriginalPageReadRecord
                or type(page.revision) is not Revision
                or type(page.scope_bytes) is not bytes
                or type(page.png) is not bytes
                or not 33 <= len(page.png) <= min(self.body_cap_bytes, _MAX_PNG_BYTES)
                or authorization.document_id != span.document_id
                or authorization.revision_id != span.revision_id
                or type(span.scope_digest) is not str
                or authorization.scope_digest != span.scope_digest
                or type(span.authorization_status) is not str
                or authorization.authorization_status != span.authorization_status
                or authorization.scope_bytes != page.scope_bytes
            ):
                return None

            binding = self.revision_bindings.get(span.revision_id)
            if (
                type(binding) is not RevisionBinding
                or type(binding.revision) is not Revision
                or type(binding.scope) is not Scope
                or binding.revision != page.revision
                or _json(binding.scope.model_dump(mode="json")) != page.scope_bytes
                or not 0 < binding.revision.source.size <= self.byte_ceiling
            ):
                return None

            image_id = page.binding.image_ref.image_id
            return image_id if monotonic() < end else None
        except Exception:
            return None
