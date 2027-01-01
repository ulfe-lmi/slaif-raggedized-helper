# Private text API

This contract describes the checked private serving launcher. It uses a loopback
HTTP/1.1 listener for text search, answers, and retained source views.

Run the [synthetic text serving demo](parallel/text-demo.md) to see an answer
and its citation. The test simulates the Gateway, encoder, and reranker,
then verifies the literal cited excerpt over HTTP on the real loopback listener.

Raggedized Helper enforces document scope, retrieves within that scope, fits
evidence to the answer budget, verifies citations against retained sources, and
passes through observed Gateway usage on answered results. The existing SLAIF
API Gateway owns model routing, generation quota admission, and usage
accounting. The checked path uses its configured Responses route without a
provider fallback, mirrored billing, or additional services.

## Routes

| Method and path | Request and authority | Response after admission |
| --- | --- | --- |
| `GET /healthz` | Body-free. Omit authorization for status probes. | `200` with `alive` as `text/plain`. Indicates process liveness only. |
| `GET /readyz` | Body-free. Uses the current trusted policy observation and the server's selected snapshot, Gateway, and profile observations. | `200` with `ready`, or `503` with `unavailable`, both `text/plain`. Detailed reasons stay private. Polls do no inference. |
| `POST /v1/search` | Fixed-length JSON with a bearer for `search` and `sources:read`. The current principal and held snapshot bound the scope. Body filters only narrow it. | `200` with bounded search hits, including an empty success. `503 profile-unavailable` when the selected serving profile is unavailable. The shared `503 scope-unavailable` response is described below. Other shared query refusals below also apply. |
| `POST /v1/answer` | Fixed-length JSON with a bearer for `answer` and `sources:read`. Uses the same server-owned scope and narrowing, with optional history and response language. | `200` with one terminal answer outcome. `503 profile-unavailable` for unavailable readiness, or `502 provider-failure` for an attributable downstream failure. The shared `503 scope-unavailable` response is described below. Other shared query refusals also apply. |
| `GET /v1/sources/{revision}` | Body-free, with a bearer for current `sources:read` on a server-known immutable revision. | `200` JSON with `request_id`, `document_id`, `revision_id`, and `media_type`. The body contains metadata only. An unavailable or unauthorized revision gives the same `404 source-unavailable`. |
| `GET /v1/sources/{revision}/spans/{span_id}` | Body-free, with a bearer for current `sources:read` on the exact retained source. Use the server-issued citation path. | `200` JSON with `request_id`, `snapshot_id`, `document_id`, `revision_id`, `excerpt`, and `source_span` (`block_id`, `start`, `end`, `anchor`). An owned excerpt can include an optional top-level `image_path` string. An unavailable or unauthorized span gives the same `404 source-unavailable`. |
| `GET /v1/images/{image_id}` | Body-free, with a bearer for current `sources:read` on the exact citation revision. | Explicit private page provisioning can return `200 image/png` with `Cache-Control: private, no-store` and `X-Content-Type-Options: nosniff`. Unavailable pages and denied reads share `404 source-unavailable`. |

Use the literal origin-form path with a maximum of 256 ASCII characters.
Query strings, fragments, escapes, and trailing slashes are outside the path
grammar. A revision is `sha256:` followed by 64 lowercase hex characters.
By default the configured launcher has no page inventory. Admitted image
requests then receive the fixed unavailable response without page lookup.

A span ID is 64 lowercase hex characters. The image segment allows 1–128
ASCII letters, digits, or characters from `._~-`, subject to the same path grammar.
Span offsets are start-inclusive and end-exclusive Unicode code-point offsets
in the original extracted block. The span view returns the exact retained
excerpt. The text interface provides these two source views only.
[Envelope](../src/slaif_raggedized_helper/private_online_http_envelope.py) ·
[Dispatcher](../src/slaif_raggedized_helper/private_online_serving_connection.py) ·
[Evidence contract](evidence-contract.md)

### Follow a citation to an approved page

Follow the answer citation's `source_path` with a body-free GET for the
original excerpt. When the owned span route has an approved page inventory,
the response can include an optional top-level JSON string `image_path`, for example
`"image_path": "/v1/images/0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"`.

Discovery uses only a verified, currently authorized owned original span.
It requires one exact approved page match for the original anchor, revision
and canonical scope. If no eligible unique match fits the lookup limits,
or the link would exceed the response byte ceiling, the ordinary excerpt
payload omits the field. Page discovery is absent by default. Search,
answer and model output carry no page discovery link.

When present, follow the literal `image_path` with a separate body-free
`GET /v1/images/{image_id}` and a bearer with current `sources:read`.
The image GET independently checks the exact source and current access.
A revoked read receives the same `404 source-unavailable` as a missing page.

## Framing and refusals

Send one request per connection. The ASCII request line is
`METHOD SP TARGET SP HTTP/1.1`, with exactly one space at each `SP`.
End every line with CRLF and end the head with an empty CRLF line. Every
header, even one the server otherwise ignores, must have a nonempty HTTP
field-name token immediately followed by a colon, exactly one ASCII space,
and a nonempty value. Values allow visible ASCII (0x21–0x7E) and internal
ASCII spaces only. Tabs, leading or trailing value whitespace, and folded
lines are refused. Omit `Transfer-Encoding`, `Expect`, and `Connection`
request headers. Send one `Authorization: Bearer <application bearer>`
header on protected routes.

For each POST, send one `Content-Length` in bytes as ASCII decimal digits
and one strict UTF-8 JSON object. The declaration may have at most
`len(str(sys.maxsize))` digits (19 on 64-bit Python). A wider declaration
maps to `400 body-framing-ambiguous` before numeric conversion. A valid
declaration within that width whose numeric value exceeds the configured
body ceiling maps to `413 body-too-large`. GET uses no body and accepts
an absent length or the literal `Content-Length: 0`. Responses use an
exact byte `Content-Length` and `Connection: close`. Application results
and refusals use `application/json`.
[Request head](../src/slaif_raggedized_helper/private_online_http_request_head.py) ·
[Response framing](../src/slaif_raggedized_helper/private_online_http_response.py)

The shared refusal document has `code`, `message`, and server-assigned
`request_id`, plus `field` when a typed field refusal identifies an allowlisted
field. Messages and codes use fixed safe values.

| HTTP status | Condition |
| --- | --- |
| `400` | Invalid head, method, path syntax or body framing, incomplete fixed body, or invalid JSON object. Duplicate JSON keys and unknown or authority-bearing body fields produce a body refusal. A known method on the wrong route also maps to `400`. |
| `401 unauthenticated` | Invalid bearer form, or missing or unverified application bearer on a query route. |
| `403 operation-denied` | The authenticated principal lacks a required query operation. |
| `404 source-unavailable` | Unknown path or unavailable resource, including access denied by a source owner. |
| `413 body-too-large` | Fixed request body exceeds the configured request byte ceiling. |
| `422` | Invalid typed query field, such as a disallowed `retrieval_mode`. |
| `429 capacity-exhausted` | Query slot limit reached. |
| `500` | Fixed internal or configuration refusal. |
| `502 provider-failure` | Attributable answer Gateway failure. |
| `503 profile-unavailable` | Query readiness gate refused the selected serving profile. Readiness probes use the plain `unavailable` body described above. |
| `503 scope-unavailable` | Fixed JSON refusal for an unavailable scope from an admitted search or answer query. It gives the request ID and the message `query scope unavailable`. Operators can use the request ID to correlate the refusal with authorized diagnostics. The body omits scope identifiers. |
| `504 deadline-exceeded` | A projected deadline outcome. The same cutoff governs delivery, so an expired or interrupted transfer can end with an incomplete response or no usable bytes. |

For search and answer, the authorized scope and the requested corpus and
version filters determine the effective query scope. These filters can
only narrow it. If the effective scope needs a blocked partition, an
otherwise eligible neighboring document in that partition also remains
unavailable. The scope refusal leaves the affected partition private.

[Refusal wire](../src/slaif_raggedized_helper/private_online_refusal_wire.py) ·
[Response stage](../src/slaif_raggedized_helper/private_online_serving_response.py)

## Search and answer requests

The request and result fields below describe native search and answer. See
the [reviewed visual search contract](parallel/visual-serving.md#reviewed-visual-search-contract)
for opt-in search on the supervised visual-only listener. The launcher
requires a trusted `authorize_search` callback. Admitted search without it
returns `503 profile-unavailable`. The opted-in profile returns
`422 request-product` for a supplied product and `422 request-retrieval-mode`
for unsupported modes. Stale profile evidence or a search owner refusal
returns `503 profile-unavailable`.

Both POSTs require a nonblank `question` of at most 8,192 Unicode code points
and 32,768 UTF-8 bytes. Optional `corpus_ids`, `product`, and
`product_version` narrow the authorized scope. The corpus list allows 1–64
nonempty strings totaling at most 65,536 code points. `product` allows 1–256
code points and `product_version` allows 1–65,536. Omit a filter to keep the
server's scope for that field. The policy owns access labels and checks
authority before scoring. The server owns the snapshot, ranking, model
destination, instructions and source paths.

Search uses an integer `limit` from 1 through configured `max_result_count`,
or `default_result_count` when omitted. Both configured counts are within
1–60. Answer accepts the same field shape and uses its operator-supplied
evidence hit count. For either POST, omit `retrieval_mode` or send
`contextual_hybrid_reranked`, the sole explicit mode admitted by the checked
launcher. Other names receive `422 request-retrieval-mode`.

Answer also accepts `history`, an ordered array of up to 32 two-element
arrays of the form `["user", "…"]` or `["assistant", "…"]`. Each text is
nonempty and each server-labeled entry is at most 200,000 code points,
including its role label. History is conversational input for that request.
`response_language` must be in the operator's allowlist, whose names are
bounded to 128 code points. On omission, the server instructs the model to
answer in the question language. All fields share the configured request
body byte ceiling, and the rendered model input has separate token budgets.
[Request fields](../src/slaif_raggedized_helper/private_online_request.py) ·
[Query scope](../src/slaif_raggedized_helper/private_online_query_request.py)

## Search results and terminal answers

Search returns `request_id`, `snapshot_id`, `status: "success"`,
`retrieval_mode`, `degraded`, `degradation_reason`, `timings_ms`, and
`hits`. Hits contain `chunk_id`, `document_id`, `document_revision`, `title`,
`excerpt`, `source_spans`, and the four score fields `dense_score`,
`lexical_score`, `fused_score`, and `rerank_score`. Each span has `block_id`,
`start`, `end`, and `anchor`. Use the reported mode and degradation fields
to interpret the result. A normal reranked success reports
`contextual_hybrid_reranked`. An empty success reports `contextual_hybrid`
and `hits: []`. The timing object lists `rerank_queue_ms` and
`rerank_compute_ms` first, preserving the worker-reported values in
milliseconds or `null` when unavailable. The next fields, `retrieval_ms`
and `reranking_ms`, are same-request elapsed durations for the retained
snapshot. Retrieval covers the retained query through candidate projection.
Reranking covers pair preparation through the worker exchange and validated
ranking. Final release checks, original excerpt projection, and response
delivery occur outside both measurements. The two durations are truncated
individually to whole milliseconds after validation under a combined
120,000 ms bound. A measured duration below one millisecond is `0`.
Reranked success with a valid observation carries both durations. Empty
success and authorized RRF-only degradation carry retrieval with
`reranking_ms: null`. A missing or invalid observation leaves both stage
durations `null`. The timing object counts toward the response byte ceilings.
The checked launcher has no configured alternate mode.
[Search wire](../src/slaif_raggedized_helper/private_online_search_wire.py)

Answers return `request_id`, `snapshot_id`, `status`, `answer`, `citations`,
`retrieval_mode`, `degraded`, `limitations`, `usage`, and `timings_ms`.

- `answered` carries validated nonempty text and server-owned citations.
  Each citation includes `id`, `document_id`, `document_revision`, `title`,
  `product_version`, `source_spans` (`block_id`, `start`, `end`), and
  `source_path`. The server validates links to evidence from the held
  snapshot. Factual support still requires separate evaluation.
- `clarification_required` is available only with nonempty admitted
  history and carries `limitations: ["unresolved_referent"]`.
- `insufficient_evidence` carries an empty `limitations` array or one fixed
  reason. Insufficiency can arise before generation, for example when a
  coherent evidence pack cannot be formed.

Both no-answer outcomes have `answer: null`, `citations: []`,
`retrieval_mode: null`, and `degraded: null`. Only `answered` can report token
usage. When the Gateway's terminal response that produced the answer for the
same request supplies at least one valid count, `usage.source` is `"gateway"`.
`usage.input_tokens` and `usage.output_tokens` carry the reported counts. An
unavailable count is `null`, and a reported zero stays `0`. Counts are never
estimated. All three `usage` fields are `null` for `answered` without valid
usage and for `clarification_required` and `insufficient_evidence`, even when
the Gateway reports counts for a no-answer outcome. Provider failures use the
refusal document described above.

For `answered`, the three `timings_ms` entries are same-request elapsed
durations from the process monotonic clock. The server truncates measured
nanoseconds to whole, nonnegative milliseconds. A measured zero stays
`0`; an unavailable interval is `null`.

- `retrieval` covers the retained query kernel through candidate projection.
- `reranking` runs from candidate projection through native pair preparation,
  queueing and the worker exchange to the validated result join. It is
  `null` for RRF-only answers.
- `generation` covers the logical guarded generation call, including admitted
  retries. Caller-side rendering, release guards and result interpretation
  fall outside the interval.

Both no-answer outcomes have three `null` timing entries. The measurements
exclude the final HTTP release and delivery.

An answer does one retrieval with the original question and, when evidence
permits, one logical guarded text generation call. The adapter can retry a
definite pre-dispatch failure within the same budget. An ambiguous dispatch
ends without replay. History reaches the final call as data. This path has no
query rewrite or extra retrieval round. Before
an answered result is released to the connection, the server stages the
complete answer under the smaller of `byte_ceiling` and `body_cap_bytes`,
checks the staged timings against the original observations, and publishes
its citation paths in the bounded process-local registry under the
same policy and deadline. The two no-answer outcomes publish no paths.
Publication precedes network delivery, so a failed transfer can leave
published paths. Each later GET checks current access to the exact retained
revision. A path alone grants no access.
[Answer wire](../src/slaif_raggedized_helper/private_online_answer_wire.py) ·
[Publication](../src/slaif_raggedized_helper/private_online_answer_route.py) ·
[Clarification](parallel/online-followup-clarification-api.md)

## Operator prerequisites and runtime limits

The installed `raggedized doctor --config` checks configuration offline.
`raggedized serve --check-plan --plan PATH --plan-sha256 HEX` verifies one
plan file offline. Use the approved absolute path and an independently
approved 64-character lowercase SHA-256 digest of the exact plan bytes.
Inspection verifies the digest and validates the plan format. It checks
references as fields and opens only the plan file. The check writes one
fixed JSON line to standard output with `schema: 1` and `scope: "plan_only"`.
Success reports `plan_checked` and exits 0. A refused check reports
`plan_check_failed` and exits 2. `raggedized serve --help` prints usage and
exits 0.
[Offline plan inspection](parallel/serve-plan-inspection.md)

For a checked serving run, use `run_serving_plan_with_approved_counts` from the
[checked plan run guide](parallel/serving-plan-run.md). The trusted caller supplies
the approved absolute plan path and SHA-256 pin, the original `startup_end`, and
both counter roles with their independent `ServingPlanCountApproval`. Preflight
matches the declarations to that approval before the owner's one startup attempt.
The counters stay dormant during startup. The evidence counter counts tokens
for grouped original excerpts, and the Gateway counter counts input tokens
from the final request bytes. Matching declarations checks identity and
limits. Actual count parity requires separate evidence from the deployed
tokenizer and rendering. Keep the same `ServingPlanRunOwner` through cleanup
and any reconciliation.

The lower-level `ServingPlanRunOwner.run` accepts the Gateway count declaration
and evidence sequence counter directly, leaving joint approval to the caller.
The serving process owns its resident CPU encoder and local stores. The Gateway
model and the separate reranker worker and GPU remain under their respective
operators.

### Provision approved citation pages

The [checked plan entry](parallel/serving-plan-run.md) accepts an optional
`page_inventory` from trusted Python code in the serving process. For pages
prepared externally, the operator approves complete, valid, immutable
full-page PNGs and verifies their
[full-page provenance](../src/slaif_raggedized_helper/private_online_page_image.py)
from a qualified renderer. Follow the
[external tool qualification checks](parallel/external-tool-requirements.md#qualification-before-use)
and [plan input approval checks](parallel/serving-plan-run.md#approve-the-inputs)
as separate steps.

For explicitly selected stored PDF revisions and page numbers, see
[preparing an inventory from approved stored PDF pages](parallel/external-tool-requirements.md#prepare-an-inventory-from-approved-stored-pdf-pages).
In builds with `prepare_rendered_page_inventory`, the batch helper uses one
preparation deadline, independent count and byte caps, and approved renderer
and runtime pins. Review the resulting inventory before handoff. Current
authorization and original revision checks still apply to each page read.

For an existing original store, use `prepare_stored_page_inventory` with
its absolute path as a string and a nonempty tuple of approved in-memory
`(OriginalPageImageBinding, bytes)` pairs. It derives the document ID and
canonical scope from each verified stored revision. Supply independently
approved positive integer page and aggregate PNG byte caps. Every pair
counts toward both caps, even when pairs share PNG bytes. Pass one finite
absolute monotonic deadline with at most 30 seconds remaining. It covers
validation, assembly and store close. Ordinary refusals raise `ValueError`.

```python
from time import monotonic

from slaif_raggedized_helper.private_online_page_inventory import (
    prepare_stored_page_inventory,
)


def build_page_inventory(store_path, approved_pages, *, max_pages, max_bytes):
    end = monotonic() + 25.0
    return prepare_stored_page_inventory(
        store_path, approved_pages, max_pages=max_pages, max_bytes=max_bytes, end=end,
    )
```

When trusted code already holds verified, authoritative metadata, use
`prepare_page_inventory` with an exact tuple of `OriginalPageReadRecord`
values. Each record carries the immutable original PDF `Revision`, its
document ID and canonical serialized scope bytes, an
`OriginalPageImageBinding`, and the approved full-page PNG as immutable bytes.
The binding covers the exact revision and original SHA-256, one-based page
number, pixel dimensions, qualified renderer fingerprint, and PNG SHA-256.
Use its `image_ref.image_id` for the exact page request in an approved probe.

Both paths apply the same cap and deadline rules and check the PDF revision,
document and canonical scope, processing
approval, explicit `allowed` redistribution, and matching PNG header,
dimensions and digest. Duplicate image IDs are refused. Distinct approved
renderings for the same revision and page make the span-to-page link
ambiguous, so automatic discovery omits it. Exact image lookup still
requires an independently authorized fresh read.

With an inventory and approved plan and counter inputs, invoke the checked
entry on the main thread in the supervised serving process. The example
below shows the direct-record preparation path. If you prepared the
inventory from stored pages, pass that returned inventory to the same
entry.

```python
from time import monotonic

from slaif_raggedized_helper.private_online_page_inventory import prepare_page_inventory
from slaif_raggedized_helper.private_online_serving_plan_counts import (
    run_serving_plan_with_approved_counts,
)
from slaif_raggedized_helper.private_online_serving_plan_run import ServingPlanRunOwner

inventory = prepare_page_inventory(
    approved_page_records, max_pages=approved_max_pages,
    max_bytes=approved_max_bytes, end=monotonic() + 25.0,
)
owner = ServingPlanRunOwner()
outcome = run_serving_plan_with_approved_counts(
    owner, approved_plan_path, approved_plan_sha256,
    startup_end=monotonic() + 25.0,
    approval=approval, evidence=evidence, gateway=gateway,
    page_inventory=inventory,
)
```

Keep the same owner on return or interruption. If cleanup is unconfirmed or
the run is interrupted, retain any `pending_supply` with that owner and use
its [cleanup procedure](parallel/serving-plan-run.md#keep-the-run-owner-through-cleanup).
Call `owner.reconcile()` after unwind and quiescence with exclusive control.
A false result leaves release unconfirmed for a later explicit reconciliation.

A direct private connection caller can instead supply a request-local
`page_records` dictionary keyed by exact image ID with a borrowed
`OriginalStore`, matching held revision bindings and the policy reader.
For each admitted GET, the selected page must match the held revision and
canonical scope. The server freshly checks the principal's current
`sources:read` access to that document and revision under the effective
scope, verifies the exact original in its store, and rechecks authorization
within the original request deadline. The checked plan path opens only the
original store for this read. On that owned GET, the last current-policy
check follows confirmed original-store settlement and precedes HTTP
response framing. Policy changes take effect at the next authorization
check, and bytes already delivered cannot be recalled.

`byte_ceiling` limits application JSON and the size of the original PDF
verified by the page route. The approved PNG must fit `body_cap_bytes` and
the fixed page-image byte maximum. A span response carrying a page link
must fit both `byte_ceiling` and `body_cap_bytes`, including the link.

Success returns the exact approved PNG with `Content-Type: image/png`, a
matching `Content-Length`, `Cache-Control: private, no-store` and
`X-Content-Type-Options: nosniff`. Once admitted, missing pages, denied
reads and failed source checks share the fixed `404 source-unavailable` row.
The GET performs no model call.
[Inventory](../src/slaif_raggedized_helper/private_online_page_inventory.py) ·
[Page read](../src/slaif_raggedized_helper/private_online_page_read.py)

### Prepare and run the private launch

The lower-level private Python pair is `prepare_private_serving_launch` and
`run_private_serving_launch`. Preparation takes approved application
configuration with explicit `serving_listener`, `serving_process`, and
`serving_store_roots`, a checked operator declaration, and an approved job
batch bound to its expected SHA-256. The caller retains the prepared bundle,
worker client, and store holders through cleanup. The caller supplies the
Gateway and reranker startup inputs, evidence budgets, and counting inputs
directly.
[Launcher](../src/slaif_raggedized_helper/private_online_serving_launch.py)

The listener binds IPv4 loopback only. Provide the expected snapshot ID and
generation, selected CPU query encoder and reranker profiles, and the
approved policy root with its `current-policy.json` selection. Readiness
requires matching trusted observations and applicable qualification evidence
for the configured Gateway Responses route and warm reranker. The checked
online selection requires Gateway generation and excludes a configured
fallback.
[Listener configuration](parallel/private-serving-listener-api.md) ·
[Policy selection](../src/slaif_raggedized_helper/private_policy_capture.py)

Keep the policy and application bearers private and use separate Gateway
authentication. Provision high-entropy application bearers and keep their
SHA-256 verifiers in protected operator policy. Routine full query, prompt,
and answer logging is off by policy. Any explicit full-text diagnostics
require restricted access and short retention. Status and refusal bodies
omit request text, supplied values, private paths, and provider error bodies.
[Security invariants](../SECURITY.md) ·
[Operator policy](../ARCHITECTURE-for-agents.md)

The declaration sets `head_bound_bytes`, `read_bound_bytes`,
`body_ceiling_bytes` for requests, `byte_ceiling` for application output,
`body_cap_bytes` for HTTP response bodies, and `send_chunk_bytes` for
delivery writes. It also sets `total_slots`, `per_principal_slots`, and
`address_capacity` as counts. These settings are separate from the fixed
request and history maxima and from token budgets.

For a checked plan run, `startup_end` is a finite absolute monotonic time
with positive time remaining and at most 30 seconds remaining on entry. It
bounds startup and is separate from the accepted-operation deadline.
Checked operator preparation requires `operation_duration_seconds` to be
finite, positive, and at most 30 seconds. Set `accept_wait_seconds`
separately for the listener's wait for a connection. Each accepted
operation uses one original monotonic end for input, work, release, and
delivery. Query admission requires positive time remaining of at most 30
seconds at its check. The Gateway uses the shortest of the trusted request
`deadline_seconds`, its configured duration, and the remaining operation
time. Clients have no deadline or budget field.
[Declaration](../src/slaif_raggedized_helper/private_online_serving_operator_input.py) ·
[Process](../src/slaif_raggedized_helper/private_online_serving_process.py)

The client receives one final body. The checked answer path uses a
nonstreaming Gateway request and exposes no SSE or token relay. The
Gateway adapter's separate qualified streaming support has its own terminal
checks. A short HTTP response is a delivery failure. The partial-write tests
observe close without replay, and the process checks cooperative stop between
listener turns. Active cancellation of in-flight upstream work on client
disconnect is unverified. A listener processes one accepted connection at a
time. Slot bounds and the listener backlog confer no parallel service or
concurrent logging and cache isolation guarantees.
[Gateway adapter](../src/slaif_raggedized_helper/model_clients/gateway.py) ·
[Delivery tests](../tests/integration/test_private_online_http_response_delivery.py)

The text contract is supported by source and synthetic software evidence.
Live Gateway, worker and model qualification, hardware capacity, visual
delivery, installed serving integration, and deployed operational and privacy
controls remain separate gates.
