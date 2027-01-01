# Inspect an answer from a reviewed scan

Use this private, in-process workflow in a build that includes the reviewed
page lookup, guarded visual quote, and scan-line answer helpers. The result is
one inspectable line from an original PDF page. Native ingestion, HTTP serving,
and release have separate authorization and evidence requirements. See the
[external-tool guide](external-tool-requirements.md#offline-citation-page-preparation)
and [visual-answer architecture](../../ARCHITECTURE.md#183-online-visual-answer).

## Prepare the trusted inputs

1. **Reviewed pages.** Use the absolute root of the existing private stores.
   Build a tuple of 1–32 distinct `ReviewedPage(manifest_id, work, revision)`
   records from retained observations with positive human fidelity review
   for visual lookup. Use the operator-held manifest ID, exact pinned
   `PageWork`, and verified original revision for each page. The work key
   binds the original image, actual producer and canonical source scope.
   Review the retained literal lines against the exact page before use.
   Keep the review and trusted locator records outside the Derived Store.
   The [retention and projection guide](external-tool-requirements.md#retain-inspect-and-project-a-reviewed-page)
   describes that preparation.
2. **Original-page inventory.** Prepare the `PageInventory` from the exact
   approved PDF revisions and one-based page numbers. Verify the original
   bytes and scope, and use the qualified renderer and validated PNGs.
   Keep each original-page binding and its image ID. An inventory entry
   identifies an image. Authorization is checked at the point of use.
   Follow the [inventory preparation guide](external-tool-requirements.md#prepare-an-inventory-from-approved-stored-pdf-pages).
3. **Current policy and independent approvals.** Use a
   `PolicyCaptureReader` for the installed selected policy and the reader's
   supplied value. The private answer requires both `answer` and
   `sources:read`, plus eligibility for the exact document revision and
   canonical scope. Any `Restrictions` can only narrow that authority.
   Provide these cooperative checks, each returning exact `True` only for
   current approval within its supplied cutoff.

   - `authorize(eligible_pages, cutoff)` checks the full eligible tuple,
     including original bytes, scope, applicable retention and derivative
     rights, approved producers, and human fidelity review tied to the
     exact manifests, work keys and lookup purpose.
   - `allow_image(selected_page, cutoff)` independently approves sending
     the exact question and selected original PNG to the approved Gateway
     route, model and projector for this answer.
   - `approve_citation(selected_page, cutoff)` checks current fidelity
     approval for the exact reviewed manifest and work key for citation.
     Citation reopening and the image reader each admit current source
     access independently.

4. **Qualified Gateway objects.** Use the existing approved vision and JSON
   route, its matching `ModelIdentity` and projector fingerprint,
   `GeneratorConfig` and `GatewayTransport`, and the approved
   `GatewayRenderedBudgetRoute`. The budget observer must cooperate with
   the supplied cutoff and account for the actual rendered request,
   including vision overhead and output reserve. Use the guarded
   single-dispatch configuration with retries and fallback disabled.

## Follow one answer during private review

Pass a nonblank UTF-8 question of at most 8,192 characters and 32,768 bytes,
a unique request ID, a borrowed open `OriginalStore` for the same root, and
supervisor-approved byte ceilings. The function uses one absolute monotonic
end for lookup, quote, citation and PNG. Set the end no more than 30 seconds
ahead. The caller owns the store lifetime. Supply real approvals and a
private accounting callback that records available usage against the request
ID in a bounded local step, without waiting on external I/O. Keep supplied
bytes in the request frame and out of callbacks, accounting and returned
material.

```python
from collections.abc import Callable
from time import monotonic

from slaif_raggedized_helper.config import GeneratorConfig
from slaif_raggedized_helper.model_clients.gateway import GatewayRenderedBudgetRoute
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_page_inventory import PageInventory
from slaif_raggedized_helper.private_online_page_read import read_original_page
from slaif_raggedized_helper.private_page_observation_record import page_work_key
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_scan_policy import observe_current_scan_line
from slaif_raggedized_helper.private_scan_reopen import reopen_scan_citation
from slaif_raggedized_helper.private_visual_lookup import ReviewedPage
from slaif_raggedized_helper.provenance_records import Restrictions, catalog
from slaif_raggedized_helper.schema import ModelIdentity, UsageMetrics
from slaif_raggedized_helper.source_admission import OriginalStore


def inspect_current_scan_answer(
    root: str,
    pages: tuple[ReviewedPage, ...],
    question: str,
    *,
    reader: PolicyCaptureReader,
    supplied_bytes: bytes,
    restrictions: Restrictions | None = None,
    authorize: Callable[[tuple[ReviewedPage, ...], float], bool],
    allow_image: Callable[[ReviewedPage, float], bool],
    approve_citation: Callable[[ReviewedPage, float], bool],
    record_usage: Callable[[str, UsageMetrics | None], None],
    inventory: PageInventory,
    originals: OriginalStore,
    request_id: str,
    model: ModelIdentity,
    projector_fingerprint: str,
    config: GeneratorConfig,
    transport: GatewayTransport,
    budget: GatewayRenderedBudgetRoute,
    citation_ceiling: int,
    image_ceiling: int,
) -> tuple[bytes, bytes] | None:
    """Return citation JSON and PNG for private inspection within one cutoff."""
    end = monotonic() + 20.0
    try:
        try:
            outcome = observe_current_scan_line(
                root, pages, question, reader=reader, supplied_bytes=supplied_bytes,
                restrictions=restrictions, authorize=authorize, allow_image=allow_image,
                inventory=inventory, request_id=request_id, model=model,
                projector_fingerprint=projector_fingerprint, config=config,
                transport=transport, budget=budget, end=end,
            )
        except ValueError:
            record_usage(request_id, None)
            return None

        record_usage(request_id, outcome.usage)
        answer = outcome.answer
        if outcome.status != "answered" or answer is None or monotonic() >= end:
            return None

        hit = answer.hit
        try:
            page, = (
                page for page in pages
                if page.manifest_id == hit.manifest_id
                and page_work_key(page.work) == hit.work_key
                and page.revision.revision_id == hit.revision_id
                and catalog((page.revision,)) == (hit.scope,)
                and page.work.binding == answer.observation.binding
                and page.work.binding.page_number == hit.page_number
                and page.work.binding.image_ref.image_id == hit.image_id
            )
            citation = reopen_scan_citation(
                root, answer, page, reader=reader, supplied_bytes=supplied_bytes,
                restrictions=restrictions, authorize=approve_citation,
                inventory=inventory, originals=originals, request_id=request_id,
                byte_ceiling=citation_ceiling, image_ceiling=image_ceiling, end=end,
            )
        except ValueError:
            return None

        if monotonic() >= end:
            return None
        record = inventory.lookup(hit.image_id)
        if (
            record is None
            or record.binding != page.work.binding
            or record.revision != page.revision
        ):
            return None
        png = read_original_page(
            hit.image_id, supplied_bytes, reader, restrictions=restrictions, end=end,
            originals=originals, record=record, max_bytes=image_ceiling,
        )
        if png is None or monotonic() >= end:
            return None
        return citation, png
    finally:
        del supplied_bytes
```

## Handle outcomes and inspect evidence

- The lower-level `observe_scan_line` takes trusted grants and narrower
  restrictions. For a live selected policy, use `observe_current_scan_line`
  to obtain current admission before eligible pages enter lookup. A miss or
  top-score tie stops before image use. For one winner, the request carries
  the question and one original page image. Retained transcriptions stay
  local. The quote must match exactly one reviewed line on that same page.
- Keep dispositions private. A null, unmatched or duplicate quote can
  withhold the answer after a completed call. Record the observed usage
  when available, including withheld outcomes. Treat missing usage as
  unknown. A fixed refusal after possible dispatch can still incur usage.
  On withdrawal, expiry or ordinary refusal, keep the material withheld.
  Interruptions propagate. No branch retries or extends the cutoff.
- Compare the citation's literal excerpt, anchor, code-point offsets, origin
  and uncertainty with the original PNG. Preserve whitespace, units and
  labels. The manifest ID and work key identify the reviewed observation.
  The citation carries the revision, page number and image path. That
  path identifies an image and carries no access authority.
- The function returns material for private operator review. It calls
  the guarded Gateway HTTP model path at most once for an eligible winner.
  Citation and PNG follow use in-process helpers, including independent
  source admission for each read. A later HTTP delivery or image request
  requires its own current access, provenance and release checks. Native
  ingestion and serving retain separate evidence contracts.
