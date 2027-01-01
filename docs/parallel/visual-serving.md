# Serve a reviewed visual roster on loopback

A trusted supervisor runs one approved visual roster in process on
`127.0.0.1` with one serial operation slot. The launcher uses the
existing serving process and configured Gateway Responses route.
Use the [checked text guide](serving-plan-run.md) for native or mixed
enriched serving. Visual-only serving requires no native snapshot,
encoder, reranker or fallback. Clients use the existing private HTTP
routes and the supervisor selects the roster.

## Approve the inputs

Use [offline page preparation](external-tool-requirements.md#prepare-or-reopen-one-page)
to retain provisional observations before independent review.

- Select an exact ordered tuple of one to 32 reviewed pages. Use
  `scan_roster_bytes(pages, generation=generation, end=end)` from the [roster module](../../src/slaif_raggedized_helper/private_scan_roster.py)
  to prepare a generation of canonical bytes. Independently approve the
  exact file path, bare lowercase SHA-256 pin and generation. Retain the
  reviewed manifests and work in the derived store and the original PDF in
  the original store. Supply the original, derived and snapshot role paths
  explicitly. The snapshot role path binds the serving arguments and does
  not supply a native selection. Follow the
  [reviewed evidence workflow](reviewed-scan-answers.md#prepare-the-trusted-inputs)
  to approve each exact manifest and work identity.
- Prepare the [page inventory](../../src/slaif_raggedized_helper/private_online_page_inventory.py)
  from the approved original page records. It must cover exactly the
  selected pages. Keep the same inventory object in
  `ServingPages(inventory, PageStoreCustody())` and in the
  [ScanPlanApproval](../../src/slaif_raggedized_helper/private_scan_plan.py).
  Set the approval's `plan_sha256` to the bare roster pin. Keep the
  exact ordered pages and separately approve lookup, image exposure and
  citation release. Supply the private serving disposition callback
  `record_usage`. For attributed quote results, optionally supply
  `record_result` on the same approval. Its default is `None`.
- Use the trusted `PolicyCaptureReader` for the installed current reader
  policy. Its document rules must cover the exact revision and source
  scope. The roster and review approvals identify evidence. Each request
  also needs its own reader permission. Optional server restrictions
  and request filters can only narrow that permission.
- Independently approve the exact [current Gateway evidence file](../../src/slaif_raggedized_helper/private_online_serving_gateway_current_file.py)
  and its bare SHA-256 pin. Take the code, model and runtime scopes from
  the trusted deployment and its applicable Gateway qualification. The
  evidence must match the configured route and current reader policy
  epoch. The roster generation is a separate value. Supply the approved
  text budget for the route and the separate deadline-aware image
  budget in the scan approval. The image observer must account for the
  rendered request including its image. Use operator-approved counters,
  reserve and deadline limits. Supply any required Gateway authentication
  privately through the supervisor.

Keep the two approved files in protected operator-owned locations using
the [checked file rules](../../src/slaif_raggedized_helper/private_evaluate_input_file.py).
The launcher rechecks them through their separate approvals. If the
roster, selected reader policy, Gateway evidence or approved inputs
change, stop the current launch and start again with freshly approved
inputs. A review or permission change can withhold an answer or image
before the current launch stops.

## Review offline page layout

The private preparation owner defaults to `literal-v1`. To retain layout
for independent review, explicitly set `PageWork.observation_format` to
`"layout-v1"` for one approved page image. The result keeps literal lines
in reading order and records tables and directed arrows separately. For
example, positions below are one-based indexes into `lines`, and both
arrows start at the printed `PUMP` label.

```json
{
  "lines": ["Flow (L/min)", "Station", "Rate", "North", "37", "South", "84",
            "PUMP", "A", "B"],
  "unreadable": false,
  "tables": [{"title": 1, "headers": [2, 3], "rows": [[4, 5], [6, 7]]}],
  "arrows": [[8, 9], [8, 10]]
}
```

Review the exact reopened observation against the original page under
current original and derived-review rights. Check the printed literals,
every table cell and the direction of each arrow. An absent table title
uses `null`. Omit uncertain relationships and unreadable references.
The format allows up to 256 lines, 1,024 characters per line and 8,192
UTF-8 bytes of line text, with up to eight tables of 2–16 columns and
1–64 rows each and up to 64 arrows.

Identical approved work can reopen its verified retained observation
without another dispatch. The layout format has a distinct work identity
from literal preparation. Refused or unresolved observations require
explicit reconciliation before any new work. Review approval is separate
from retention.

Reviewed visual blocks carry only the literal lines. Keep layout
relationships separate from native text and quoted evidence. Review each
header, row and unit association against the original, including any title
that carries units. For each arrow, verify both printed labels, the visible
connection and which label the arrowhead points to.

### Private provisional layout choices

A trusted private integration can derive a bounded list of choices from an
exact reviewed layout and pass it with the approved question and original
page to `choose_page`. A choice describes one table cell, one source with
its directed destinations, or one complete literal line. Each entry refers
to exact positions in the reviewed lines. The request uses one approved
page image, at most 64 choices, and at most 16,384 UTF-8 bytes for the choice
list. The guarded result is a one-based index in that list or `null`.
One attributed attempt is accounted for before parsing, including a result
that later fails review. The operation has no fallback or retry.

Separately approve the exact page, question and choices for inference.
Before any use of an index, independently verify its relevance, the exact
literal values and units, the table headings and row association, or the
complete directed connections against that page. Recheck current review
and source rights before any separately authorized interpretation citation.
A selection is provisional and establishes neither relevance nor a
quotation. Calling `choose_page` alone leaves the served answer and search
routes unchanged.

### Recover mixed reviewed pages

On restart, the supervisor's `resolve_approved_work(row, end)` returns
an [`ApprovedScanProducer`](../../src/slaif_raggedized_helper/private_scan_restart.py)
for each exact pinned roster row. Its trailing `observation_format`
defaults to `"literal-v1"`. Return `observation_format="layout-v1"` only for
a row independently approved for that format. One roster can include both.
Restart rerenders the bound originals, reconstructs the approved work, and
requires its work key to match the row before reviewing the retained
observation. A format mismatch refuses without trying the other format.
The original cutoff, roster schema and independent review remain in
force. Recovery performs no model calls.

## Run and stop

This module accepts supervisor-supplied values. Pass the approved file
paths and pins independently, the exact page approval and retained
`ServingPages`, a known private port, and explicit limits. Give startup
one absolute monotonic end within 30 seconds. The accept wait is a separate
budget. Supply a positive float operation duration of at most 30 seconds
for each accepted connection.

```python
from slaif_raggedized_helper.private_online_serving_plan import ServingPlanReference
from slaif_raggedized_helper.private_online_serving_supply_release import _release_owner
from slaif_raggedized_helper.private_scan_selection import ScanSelection
from slaif_raggedized_helper.private_visual_launch import run_visual_serving


def serve_reviewed_visual(
    *,
    roster_path, roster_sha256, generation, authorize_review, approval,
    gateway_path, gateway_sha256, config, reader, code_scope, model_scope,
    runtime_scope, text_budget, page_records, store_roots, output_reserve,
    deadline_seconds, aggregate_read_cap, byte_ceiling, body_cap_bytes,
    port, backlog, accept_wait_seconds, operation_duration_seconds,
    stop_requested, startup_end, restrictions=None, api_key=None, authorize_search=None,
):
    selection = ScanSelection(
        path=roster_path,
        expected_sha256=roster_sha256,
        generation=generation,
        authorize_review=authorize_review,
    )
    reference = ServingPlanReference(path=gateway_path, sha256=gateway_sha256)
    return run_visual_serving(
        selection, approval, config=config, reference=reference, reader=reader,
        code_scope=code_scope, model_scope=model_scope, runtime_scope=runtime_scope,
        text_budget=text_budget, page_records=page_records, store_roots=store_roots,
        output_reserve=output_reserve, deadline_seconds=deadline_seconds,
        aggregate_read_cap=aggregate_read_cap, byte_ceiling=byte_ceiling,
        body_cap_bytes=body_cap_bytes, port=port, backlog=backlog,
        accept_wait_seconds=accept_wait_seconds,
        operation_duration_seconds=operation_duration_seconds,
        stop_requested=stop_requested, startup_end=startup_end,
        restrictions=restrictions, api_key=api_key, authorize_search=authorize_search,
    )


def confirm_page_release_after_quiescence(page_records):
    return _release_owner(page_records.custody)
```

The launch call blocks. A cooperative stop callback such as a
`threading.Event.is_set` method is sampled between accept waits and
operations. Set the event from the supervisor and wait for the launch
to unwind. A `PrivateServingProcessOutcome` with kind `stopped` records
a completed stop. A kind of `refused` carries a bounded reason for a
startup or runtime refusal. If it is a busy startup refusal, wait for
the active owner to unwind before attempting release.

Keep the same `ServingPages` reachable through shutdown and interruption.
Call `confirm_page_release_after_quiescence` only after confirming that
no launch or page operation still owns the holder. The existing release
helper checks that the pair is detached and the reservation is free. If
it returns false or raises, retain that exact holder for later
reconciliation.
[Holder contract](../../src/slaif_raggedized_helper/private_online_serving_stores.py#L368) ·
[Release helper](../../src/slaif_raggedized_helper/private_online_serving_supply_release.py#L68).

## Observe requests

- `GET /healthz` returns `200 alive` for the listener. `GET /readyz`
  returns `200 ready` when the selected roster, current review, reader
  epoch and Gateway evidence pass, or `503 unavailable`. Status probes
  are body-free and do no inference.
- `POST /v1/answer` uses fixed-length JSON with a `question` and
  optional narrowing through `corpus_ids` and `product_version`.
  Omit `product`, `limit`, `retrieval_mode`, `history` and
  `response_language`. The current bearer needs `answer` and
  `sources:read`. A successful `200` with `evidence_kind` of
  `reviewed_scan` carries the exact reviewed line and citation, or
  `insufficient_evidence` with a null answer and no citations.
  Stale readiness yields `503 profile-unavailable`. Slot exhaustion
  retains the existing `429` capacity refusal.
- Follow the citation's `image_path` with a separate body-free
  `GET /v1/images/{image_id}` and current `sources:read`. The handler
  checks the exact original revision and page independently and returns
  `200 image/png` for the admitted PNG. A missing, stale or denied page
  yields `404 source-unavailable`. The citation itself grants no access.
- By default, `POST /v1/search` is unavailable with `503 profile-unavailable`
  after admission. The native revision and retained-span routes return
  `404 source-unavailable` after admission. Visual answers have no
  native fallback.

The quote prompt asks for one complete visible line that answers the
question on its own. It asks for a null quote when the answer needs a
separate header or unit, a chart-to-legend association, or illegible
context. A bare label or detached value lacks the context needed for a
value question. A complete legend line can answer a label question even
when an unrelated area is unreadable.

The scan answer path checks that the quote matches exactly one
independently reviewed line. That check verifies the literal text.
Whether the line answers the question still requires independent review.

The private `record_result(request_id, outcome, usage, cutoff)` callback
receives a typed `CompletionOutcome` and copied nullable `UsageMetrics`
for one attributed Gateway attempt. It runs after dispatch returns an
attributed result, before quote parsing and final authorization. It can
observe a result whose quote is malformed or whose review is subsequently
found withdrawn. It must return exact `True` within the clipped absolute
model cutoff. An unknown outcome or unknown usage stays unknown. A refusal
before dispatch or a result that cannot be attributed produces no receipt.

The existing `record_usage(request_id, status, usage, end)` callback receives
the later serving disposition when the scan operation completes. A completed
answer or insufficient-evidence result can produce both observations. Match
them by request ID and count the model usage once. Both callbacks are private,
and the Gateway still owns route admission, quota and charging.

The [visual dispatch journey](../../tests/integration/test_private_visual_dispatch_journey.py)
uses disposable scan evidence, synthetic Gateway responses and a real
loopback listener. The [Gateway association cases](../../tests/integration/test_private_visual_gateway.py)
use synthetic current evidence and make no POST or count calls.
These checks cover the tested routing, evidence and ownership boundaries.
Deployed renderer counts, Gateway qualification, real document quality
and service readiness require their own evidence.

## Reviewed visual search contract

A supervisor opts into reviewed search on the private visual-only listener
by supplying a callable as the in-process launch keyword `authorize_search`.
Without it, admitted `POST /v1/search` requests on the visual listener
continue to receive `503 profile-unavailable`. Native search and the
reviewed visual answer route keep their existing contracts. The selected
visual roster contains 1–32 reviewed pages and has its own generation
and independent file pin.

Use the existing fixed-length JSON request and a current bearer with
both `search` and `sources:read`. The nonblank `question` allows up to
8,192 Unicode code points and 32,768 UTF-8 bytes within the listener's
4,096-byte request body limit. Optional `corpus_ids` and `product_version` narrow the
current policy scope within the [shared request bounds](../api.md#search-and-answer-requests).
A supplied `product` yields `422 request-product`.
Omit `retrieval_mode` or send `reviewed_scan_lexical`. Other modes yield
`422 request-retrieval-mode`. The integer `limit` defaults to 5 and accepts values from 1
through 32.

```json
{
  "question": "pressure valve",
  "corpus_ids": ["reviewed-manuals"],
  "product_version": "1",
  "retrieval_mode": "reviewed_scan_lexical",
  "limit": 5
}
```

The current reader grants, trusted restrictions, and body filters must
admit each page. The current policy must also allow the exact document
rule for the page's revision and source-scope fingerprint. The service
checks the bound original and retained reviewed page under current
authority. The independently pinned roster, retained review, reader
epoch, and current Gateway association must still agree. Search runs
local BM25 over eligible reviewed page text only and makes no model call
or usage charge. Results sort by descending lexical score, then by
ascending revision and page number for ties.

The trusted `authorize_search(pages, question, phase, end)` callback must
return exact `True` for each called phase. At `lookup`, it receives the
tuple of eligible `ReviewedPage` values in roster order before ranking. At
`release`, it
receives the tuple of pages for the exact ordered hits and approves
release of their reviewed lines and image locators. Each call receives
the same question and original absolute monotonic end, a finite float
with up to 30 seconds remaining. The caller must bound callback work
by that end. Lookup approval supplies no release or reader authority.

A successful `200` returns the following shape. An authorized lookup
with no eligible matches returns the same fields with an empty `hits`
list. A refused operation withholds the hits and uses the existing
bounded refusal response. Stale profile evidence or a search owner refusal yields
`503 profile-unavailable`. Search slot exhaustion yields
`429 capacity-exhausted`. Final staging rechecks release under the
original end. The delivery owner independently checks that same cutoff
while writing the response.

```json
{
  "request_id": "0123456789abcdef0123456789abcdef",
  "status": "success",
  "evidence_kind": "reviewed_scan",
  "retrieval_mode": "reviewed_scan_lexical",
  "hits": [
    {
      "document_id": "reviewed-manual",
      "document_revision": "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "product_version": "1",
      "page_number": 2,
      "image_path": "/v1/images/bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
      "lexical_score": 1.25,
      "origin": "visual_transcription",
      "uncertainty": "reviewed visual transcription",
      "lines": [
        {
          "excerpt": "Pressure valve",
          "source_span": {
            "block_id": "sha256:cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc",
            "start": 0,
            "end": 14,
            "anchor": "page:2:line:1"
          }
        }
      ]
    }
  ]
}
```

Each `lexical_score` is a positive finite number. Each `excerpt` is one
retained reviewed line. Its span covers that line
from zero through the exclusive Unicode code-point length of the
excerpt. The page number and anchor locate the line in the reviewed
transcription. The `uncertainty` field carries the review label, which
can indicate unreadable material. Inspect the original page through a
separate current `sources:read` request to `image_path`. The image
response is the approved PNG of that original page. A hit grants no
image access, and its span has no native retained-span API. The
visual profile uses no native snapshot or worker.

### Opt-in layout in reviewed search

`run_visual_serving` accepts `authorize_layout(page, question, end)`
alongside `authorize_search`. This callback approves release of every reviewed
relationship for the exact `ReviewedPage` manifest and question under the
original cutoff. It must return exact `True` for layout release. This
approval is additional to current reader access, independent review
against the original page and the search release decision. Recheck
approval on release. Ordinary search keeps the existing shape when
layout is disabled, and literal work carries no layout field.

For the approved page in the example above, a layout hit adds this field.
The indexes refer to the same hit's ordered `lines` entries.

```json
{
  "layout": {
    "origin": "visual_interpretation",
    "uncertainty": "reviewed layout interpretation",
    "tables": [{"title": 1, "headers": [2, 3], "rows": [[4, 5], [6, 7]]}],
    "arrows": [[8, 9], [8, 10]]
  }
}
```

The layout field adds no copies of literal text. It uses the same
layout limits above, the existing cap of 32 hits and the response byte
ceiling. Inspect the original through the existing independently
authorized image path. Layout interpretations carry no quotation
authority. The one-line answer contract applies to ordinary `literal-v1`
answers. Search approval alone never enables answers, including for
`layout-v1` pages.

### Opt-in layout in supervised answers

Supply an in-memory `LayoutReview` on the approved `ScanPlanApproval` to
enable bounded answers over reviewed layout pages. The callback
`approve_choices(page, question, choices, cutoff)` approves the exact page,
question and complete positional choices for one inference. The callback
`approve_answer(page, question, choice, cutoff)` independently checks the
selected choice for relevance and verifies its roles, values, units and
supporting positions against the original. Each callback must return exact
`True` under the supplied cutoff. The selection alone carries no approval.

Cell and outgoing answers group ordered literal citations from the same
readable page and identify the interpretation separately. Following an image
requires current image access. The supervisor retains private result usage
and the answer disposition. Release requires current rights and independent
relevance approval after usage accounting and store settlement. If authority
is withdrawn or the final review declines, the response withholds evidence.
The recorded usage disposition still accounts for work already performed.
Missing initial answer approval or a valid insufficient selection yields
insufficient evidence. The existing deadline, byte ceilings and access restrictions
continue to apply.
