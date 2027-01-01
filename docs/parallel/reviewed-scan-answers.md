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

### Require independent relevance review for literal answers

In a build that supports the optional `approve_literal` hook, supply the
trusted reviewer on the `ScanPlanApproval` or `ScanProfile` for supervised
`literal-v1` answers. The callback
`approve_literal(page, question, citation, end)` receives the protected
reviewed page, the exact admitted question, the immutable canonical citation
bytes from fresh reopening, and the original operation end.

Use a separate operator decision for that operation. For example, inspect
the original page and verify that the exact excerpt answers the admitted
question. Check that the request ID, image reference and full source span
in the canonical citation match the page and the decision. Have the
callback return exact `True` only while that same decision and authority
remain current, and finish within the supplied end. Keep the question,
excerpt and review inputs inside the supervised operation and out of logs.
Page, image and citation permissions remain separate checks.

The first relevance check follows fresh citation reopening. A current,
ordinary decline produces insufficient evidence and retains the available
private usage. A candidate that passes remains subject to review through
release, including after usage accounting and owned-store settlement.
Withdrawal, changed authority, callback failure or expiry withholds the
evidence. The recorded usage still reflects work already performed. Review
requires no second inference.

Leaving the hook unset keeps the existing literal behavior. A unique
on-page quote can pass that path without an independent decision that it
answers the question. A supervisor requiring relevance review should
withhold supervised release when the reviewer is absent. Layout choices,
including a layout line choice, and search keep their separate approval
roles.

### Stage a reviewed layout answer privately

The opt-in internal staging boundary accepts one reviewed choice and its exact
ordered literal citations from a single readable page. The trusted caller
binds the question, current rights, independent review, fresh original image
and exact reviewed layout before staging. A provisional selection identifies a
candidate. The reviewer checks its relevance to the question and verifies the
roles, values, units or directed edges against the page before approval.

Cell support follows title, key header, key, value header and value order.
Outgoing support starts at the source and follows the reviewed destination
order. A line choice uses the existing literal response. Cell and outgoing
answers identify the interpretation separately from each literal
transcription. Following a cited image requires its own current access check.
This is a private staging operation for a later trusted owner.

The supervised reopen checks current source rights and independent citation
approval under the original request deadline. It verifies the original and
rereads the selected manifest before binding each supporting position to the
current layout. Prior inference approval and the held selection carry no
current citation authority. The caller retains ownership of the original
store, and an image follow still requires its own access check.

## Rebuild a reviewed roster after restart

Use the offline restart adapter in a build that includes it. Retain the
original PDFs, the reviewed observations in the Derived Store, and the
operator-approved references to their separate store roots. Keep the
ordered `reviewed-scan-roster-v1` file, its independently recorded SHA-256
pin and generation, and the review records that identify the exact
producer for each row. Those records must identify the approved model,
backend, projector and producer fingerprint. Retain the independently
qualified rendering tool and runtime pins. Consult current authority and
review records again after restart. A matching pin identifies retained
material. Current approval still has to come from the supervisor.

Supply a `ScanSelection` with that exact roster reference and a live
`authorize_review(page, end)` decision. The separate
`resolve_approved_work(row, end)` callback receives a frozen
`ScanRosterRow` and returns an exact `ApprovedScanProducer` from current
independent review, or refuses. That approval covers offline rerender and
recovery of the exact row. The adapter verifies the regenerated image
binding against the roster and checks current review before and after the
retained observation reads. A renderer or runtime change can alter the
image identity. The same PDF alone does not establish a match.

The wrapper uses the supervisor's one original absolute monotonic end
with at most 30 seconds remaining. It prepares the two launch inputs
without starting a listener, invoking inference or counting, or accessing
the preparation-attempt records. All policies, pins and callbacks come
from the caller.

```python
from collections.abc import Callable

from slaif_raggedized_helper.config import ServingStoreRootsConfig
from slaif_raggedized_helper.private_online_serving_gateway import ServingGatewayBudget
from slaif_raggedized_helper.private_online_serving_pages import ServingPages
from slaif_raggedized_helper.private_online_serving_stores import PageStoreCustody
from slaif_raggedized_helper.private_scan_plan import ScanPlanApproval
from slaif_raggedized_helper.private_scan_restart import (
    ApprovedScanProducer,
    ScanRosterRow,
    prepare_restarted_scan_selection,
)
from slaif_raggedized_helper.private_scan_selection import ScanSelection
from slaif_raggedized_helper.private_visual_lookup import ReviewedPage
from slaif_raggedized_helper.schema import ModelIdentity, UsageMetrics


def rebuild_visual_launch_inputs(
    selection: ScanSelection,
    *,
    store_roots: ServingStoreRootsConfig,
    resolve_approved_work: Callable[[ScanRosterRow, float], ApprovedScanProducer],
    tool_sha256: str,
    runtime_sha256: str,
    max_pages: int,
    max_bytes: int,
    aggregate_read_cap: int,
    byte_ceiling: int,
    body_cap_bytes: int,
    end: float,
    model: ModelIdentity,
    projector_fingerprint: str,
    image_budget: ServingGatewayBudget,
    authorize: Callable[[tuple[ReviewedPage, ...], str, float], bool],
    allow_image: Callable[[ReviewedPage, str, float], bool],
    approve_citation: Callable[[ReviewedPage, str, float], bool],
    record_usage: Callable[[str, str, UsageMetrics | None, float], bool],
) -> tuple[ServingPages, ScanPlanApproval]:
    pages, inventory = prepare_restarted_scan_selection(
        selection,
        store_roots=store_roots,
        resolve_approved_work=resolve_approved_work,
        tool_sha256=tool_sha256,
        runtime_sha256=runtime_sha256,
        max_pages=max_pages,
        max_bytes=max_bytes,
        aggregate_read_cap=aggregate_read_cap,
        byte_ceiling=byte_ceiling,
        body_cap_bytes=body_cap_bytes,
        end=end,
    )
    page_records = ServingPages(inventory, PageStoreCustody())
    approval = ScanPlanApproval(
        plan_sha256=selection.expected_sha256,
        pages=pages,
        inventory=inventory,
        model=model,
        projector_fingerprint=projector_fingerprint,
        image_budget=image_budget,
        authorize=authorize,
        allow_image=allow_image,
        approve_citation=approve_citation,
        record_usage=record_usage,
    )
    return page_records, approval
```

Use the same selection and matching store roots with these inputs in the
[visual serving workflow](visual-serving.md#run-and-stop). Keep the
returned page custody through shutdown. Supply the independently approved
Gateway model, projector, budget and serving callbacks for that later
step. A restart refusal raises a fixed `ValueError` without releasing
partial inputs. Interruptions propagate. See the
[stored PDF rendering guidance](external-tool-requirements.md#prepare-an-inventory-from-approved-stored-pdf-pages)
for the renderer qualification and byte limits.

## Listen for supervised scan answers on loopback

For an independently pinned visual-only roster, see the [visual serving guide](visual-serving.md).

Use a build that joins the private scan profile, connected-stream dispatch,
response staging, and listener forwarding. The supervisor opts in by passing
a prepared `ScanProfile` to the [private serving process](../../src/slaif_raggedized_helper/private_online_serving_process.py).
This selects the reviewed-scan path for `POST /v1/answer` on that listener.
Omitting the profile keeps native serving behavior. Clients cannot select the
profile, and a scan refusal or miss cannot fall back to a native answer.
Other routes keep their existing behavior. This function starts a temporary
listener on `127.0.0.1` for the duration of the call. It does not activate a
configured plan or start a public listener. Supply a known private port for
a client to connect to. Port zero requests an OS-selected port, which the
process outcome does not publish.

The supervisor prepares the [profile](../../src/slaif_raggedized_helper/private_scan_profile.py)
with the existing original and scan work store root, reviewed page roster,
inventory, and qualified Gateway objects described above. Keep that root
distinct from the serving snapshot root. Supply the exact borrowed
`OriginalStore` for the profile root and a dictionary of prepared
`RevisionBinding` records keyed by original revision ID. The inventory and
both dictionaries must agree on each page's revision, canonical scope and
image binding. The function derives the borrowed image records from the
profile inventory. Use borrowed mode, with no search, answer or span store
custody supplied for this path.

Pass the existing private serving keywords through `serving_kwargs`,
including the operation slot pool, readiness inputs, and request and response
limits. The scan route must match the current ready selection's Gateway route
identity. A missing readiness observation or a route mismatch leaves the
profile unavailable. Use bounded positive accept and operation durations.
The scan operation is limited to 30 seconds from accept under one absolute
monotonic end. The accept wait consumes a separate budget. Keep the profile,
bindings and borrowed store valid until the process returns. Have the
trusted stop check leave enough time for an entire accept wait and operation
before the borrowed store expires or closes.

```python
from slaif_raggedized_helper.private_online_serving_process import (
    serve_private_serving_process,
)
from slaif_raggedized_helper.private_scan_profile import ScanProfile


def serve_reviewed_scans(
    scan_profile: ScanProfile,
    *,
    originals,
    revision_bindings,
    reader,
    port,
    backlog,
    accept_wait_seconds,
    operation_duration_seconds,
    stop_requested,
    **serving_kwargs,
):
    """Serve the prepared profile until the supervisor's bounded stop."""
    page_records = {}
    for page in scan_profile.pages:
        image_id = page.work.binding.image_ref.image_id
        record = scan_profile.inventory.lookup(image_id)
        if record is None or image_id in page_records:
            raise ValueError("reviewed scan inventory mismatch")
        page_records[image_id] = record

    return serve_private_serving_process(
        "127.0.0.1", port, backlog,
        accept_wait_seconds=accept_wait_seconds,
        operation_duration_seconds=operation_duration_seconds,
        stop_requested=stop_requested,
        scan_profile=scan_profile,
        originals=originals,
        reader=reader,
        revision_bindings=revision_bindings,
        page_records=page_records,
        **serving_kwargs,
    )
```

The profile's `authorize`, `allow_image` and `approve_citation` callbacks
receive `(value, question, cutoff)`. The first receives the eligible tuple
and the other two receive the selected page. Use the exact admitted question
and cooperate with each supplied cutoff, which can be earlier than the
operation end. Return exact `True` only after the independent rights and
review checks above. Use the approved route, model, projector, transport and
rendered budget observer. Keep the retained transcription local. The usage
callback `record_usage(request_id, status, usage, end)` records each completed
private outcome locally and returns exact `True` while current, including
when usage is `None`. Unknown usage stays unknown.

Send a UTF-8 JSON object to `POST /v1/answer` with the reader's Bearer
authorization. The only body fields are the required nonblank `question`
and optional `corpus_ids` and `product_version` narrowing filters. Apply the
existing request body ceiling and the question limits above. Both `answer`
and `sources:read` are required, with current document and scope admission.

The HTTP 200 JSON object has exactly `request_id`, `evidence_kind`, `status`,
`answer` and `citations`. The evidence kind is `reviewed_scan`. An
`answered` result has the exact excerpt and one citation with `request_id`,
`document_id`, `document_revision`, `product_version`, `page_number`,
`image_path`, `excerpt`, `origin`, `uncertainty` and `source_span`.
The span carries `block_id`, `start`, `end` and `anchor`. The offsets are
code points in the literal line. Citation staging has an 8,192-byte UTF-8
limit, and the complete response body uses the lower of `byte_ceiling`
and `body_cap_bytes`. Misses, ties and unusable quotes all produce
`insufficient_evidence` with a null answer and an empty citation list. Usage
and detailed dispositions stay private. Capacity keeps the existing 429
response.

Follow `image_path` through the existing `GET /v1/images/<id>` route using
fresh Bearer authorization. The borrowed record and current source-read
admission govern that request under its own deadline. The prior answer or
image path confers no authority. The [connected-stream test](../../tests/integration/test_private_scan_connection.py)
covers the answer and image follow with synthetic inputs on the joined build.
