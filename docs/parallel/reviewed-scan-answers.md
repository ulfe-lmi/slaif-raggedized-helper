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
3. **Two current checks.** Pass the actual reader's `Grants` and any narrower
   `Restrictions`. Provide a trusted, cooperative
   `authorize(eligible_pages, cutoff)` that returns exact `True` only if the
   full eligible tuple is currently approved. Check reader access, exact
   canonical scope, verified originals, retention and derivative rights,
   actual approved producers, and human review tied to each manifest, work
   key and lookup purpose. Independently provide
   `allow_image(selected_reviewed_page, cutoff)`, bound to the exact
   question, approved original bytes, binding and PNG, and the intended
   Gateway route, model and projector. It checks current image processing
   and answer rights and returns exact `True` only on approval. The operation
   excludes out-of-scope pages before lookup reads and callbacks and repeats
   the two checks around image use, dispatch, completion and return.
4. **Qualified Gateway objects.** Use the existing approved vision and JSON
   route, its matching `ModelIdentity` and projector fingerprint,
   `GeneratorConfig` and `GatewayTransport`, and the approved
   `GatewayRenderedBudgetRoute`. The budget observer must cooperate with
   the supplied cutoff and account for the actual rendered request,
   including vision overhead and output reserve. Use the guarded
   single-dispatch configuration with retries and fallback disabled.

## Request one line

Pass a nonblank UTF-8 question of at most 8,192 characters and 32,768 bytes,
and a unique request ID. In this example one absolute monotonic end covers
lookup, image selection and the guarded answer. Use an end no more than
30 seconds ahead. Neither callback may extend its supplied cutoff.

```python
from collections.abc import Callable
from time import monotonic

from slaif_raggedized_helper.config import GeneratorConfig
from slaif_raggedized_helper.model_clients.gateway import GatewayRenderedBudgetRoute
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_page_inventory import PageInventory
from slaif_raggedized_helper.private_scan_answer import ScanLineAnswer, answer_scan_line
from slaif_raggedized_helper.private_visual_lookup import ReviewedPage
from slaif_raggedized_helper.provenance_records import Grants, Restrictions
from slaif_raggedized_helper.schema import ModelIdentity


def inspectable_scan_answer(
    root: str,
    pages: tuple[ReviewedPage, ...],
    question: str,
    *,
    grants: Grants,
    restrictions: Restrictions | None = None,
    authorize: Callable[[tuple[ReviewedPage, ...], float], bool],
    inventory: PageInventory,
    allow_image: Callable[[ReviewedPage, float], bool],
    request_id: str,
    model: ModelIdentity,
    projector_fingerprint: str,
    config: GeneratorConfig,
    transport: GatewayTransport,
    budget: GatewayRenderedBudgetRoute,
) -> ScanLineAnswer | None:
    end = monotonic() + 20.0
    return answer_scan_line(
        root, pages, question,
        grants=grants, restrictions=restrictions, authorize=authorize,
        inventory=inventory, allow_image=allow_image, request_id=request_id,
        model=model, projector_fingerprint=projector_fingerprint,
        config=config, transport=transport, budget=budget, end=end,
    )
```

Lookup compares the two highest scores from eligible pages. No match or a
tied first score returns `None` before model dispatch. For a unique first hit,
the request contains the question and the selected original page image.
Retained transcriptions stay local. The candidate quote must match exactly
one reviewed line on that same page. A null, unmatched, or duplicate quote
returns `None`. Malformed output, denied or withdrawn required approval,
identity drift, and expiry are ordinary refusals reported as a fixed
`ValueError`. Interruptions propagate. Treat both refusal and `None` as no
answer for this call and preserve the single-dispatch boundary.

## Inspect the result

- Read `answer.observation.quote` alongside `answer.block.text`. Preserve the
  exact line, including whitespace, units and labels. Keep usage from
  `answer.observation.usage` as available.
- Locate the original with `answer.hit.revision_id`, `answer.hit.page_number`
  and `answer.hit.image_id`. To inspect the PNG, use the same inventory record
  selected by that image ID and reauthorize the current viewer for that exact
  original and scope before opening it in the private review environment.
  The manifest ID and work key identify the reviewed retained observation.
- Use `answer.block.page_ref` and `answer.block.anchor` to locate the reviewed
  line. Keep `answer.block.origin` as `visual_transcription` and retain
  `answer.block.uncertainty` when comparing the line with the original image.
  An exact match establishes correspondence with a retained reviewed line.
  Any later use requires its own current access, provenance and release
  checks.
