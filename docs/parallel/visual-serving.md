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
  citation release. Supply the private usage observer.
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
    stop_requested, startup_end, restrictions=None, api_key=None,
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
        restrictions=restrictions, api_key=api_key,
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
- `POST /v1/search` is unavailable with `503 profile-unavailable`
  after admission. The native revision and retained-span routes return
  `404 source-unavailable` after admission. Visual answers have no
  native fallback.

The [visual dispatch journey](../../tests/integration/test_private_visual_dispatch_journey.py)
uses disposable scan evidence, synthetic Gateway responses and a real
loopback listener. The [Gateway association cases](../../tests/integration/test_private_visual_gateway.py)
use synthetic current evidence and make no POST or count calls.
These checks cover the tested routing, evidence and ownership boundaries.
Deployed renderer counts, Gateway qualification, real document quality
and service readiness require their own evidence.
