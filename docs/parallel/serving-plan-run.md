# Checked private text serving plan

`run_serving_plan_with_approved_counts` is the recommended private Python
entry for one checked text serving run with an independently approved pair
of counters. The trusted caller retains a `ServingPlanRunOwner` and supplies
the approved absolute plan path, an independently approved SHA-256 of the
exact plan bytes, and the original `startup_end`. The end is a finite
absolute monotonic time in seconds with positive time remaining and at most
30 seconds remaining on entry.
[Plan reader](../../src/slaif_raggedized_helper/private_online_serving_plan.py) ·
[Run owner](../../src/slaif_raggedized_helper/private_online_serving_plan_run.py) ·
[Approved counts entry](../../src/slaif_raggedized_helper/private_online_serving_plan_counts.py)

## Approve the inputs

Approve each referenced file and its exact byte pin before placing its path and
pin in the plan. The five pinned files are the job batch (`batch`), annotation
authority (`annotation`), reranker attachment declaration (`rerank`), current
Gateway observation (`gateway_current`), and current reranker and gate evidence
(`rerank_current`). Keep the plan path and its pin in the trusted caller's
approved inputs. The plan's two unpinned references, `declaration_path` and
`config_path`, still require operator approval and go through their own checked
readers. The application configuration reader expects UTF-8 JSON. The
configuration selects the configured Gateway input through its existing
reference resolver.

The plan reader checks the file and pin over the exact bytes, then admits the
reference strings lexically. It requires a singly linked regular file owned by
the caller with mode `0400` or `0600` in an owned `0700` directory and checks
the path without following symlinks. A valid plan is a UTF-8 JSON object at most 64 KiB
with exactly the fields below and unique member names. Use absolute paths and
bare lowercase 64-digit SHA-256 pins. `schema` is the integer 1, `count` is an
integer from 1 to 60, and `budget` and `output_reserve` are positive integers
whose sum is at most 32,768. `deadline_ms` is an integer from 1 to 30,000.
The following synthetic example uses illustrative paths and hashes. It shows
plan admission only and confers no approval.

```json
{
  "schema": 1,
  "declaration_path": "/example/serving/operator.json",
  "config_path": "/example/serving/app.json",
  "batch": {
    "path": "/example/serving/batch.json",
    "sha256": "1111111111111111111111111111111111111111111111111111111111111111"
  },
  "annotation": {
    "path": "/example/serving/annotation.json",
    "sha256": "2222222222222222222222222222222222222222222222222222222222222222"
  },
  "rerank": {
    "path": "/example/serving/rerank.json",
    "sha256": "3333333333333333333333333333333333333333333333333333333333333333"
  },
  "gateway_current": {
    "path": "/example/serving/gateway-current.json",
    "sha256": "4444444444444444444444444444444444444444444444444444444444444444"
  },
  "rerank_current": {
    "path": "/example/serving/rerank-current.json",
    "sha256": "5555555555555555555555555555555555555555555555555555555555555555"
  },
  "count": 2,
  "budget": 4096,
  "output_reserve": 512,
  "deadline_ms": 20000
}
```

Checked startup reads the referenced files under the original startup end. It
requires the approved listener, process and store-root configuration, current
policy and matching snapshot ID and generation, CPU encoder and reranker
profiles, and matching scope and attachment inputs. The serving process owns
its resident CPU encoder and local stores. The Gateway model stays with its
existing supervisor. The separate reranker worker and GPU stay with their own
operator. Route readiness requires matching current Gateway Responses evidence
and a warm reranker with applicable qualification evidence. The checked path
uses reranked mode and the configured Gateway. Generation, routing, quota, and
accounting stay with the external Gateway.
[Operator declaration](../../src/slaif_raggedized_helper/private_online_serving_operator_input.py) ·
[Checked supply](../../src/slaif_raggedized_helper/private_online_serving_plan_supply.py) ·
[Listener configuration](private-serving-listener-api.md) ·
[Supply tests](../../tests/integration/test_private_online_serving_plan_supply.py)

## Check runtime readiness

- **Approved files.** Run the existing offline inspections and confirm the
  approved inputs above. `raggedized serve --check-plan` opens only the plan
  and checks its pin and format. Reranker plan inspection covers its input
  and metadata checks. Keep execution and service readiness evidence
  separately.
  [Serving plan inspection](serve-plan-inspection.md) ·
  [Reranker input inspection](rerank-plan.md#offline-input-inspection)
- **Policy epoch preflight.** Where epoch inspection is available, use the
  [offline epoch check](serve-plan-inspection.md#compare-the-selected-policy-epoch)
  on the approved plan before launch. The fixed refusal does not distinguish
  file access, pin or deadline failures from stale epochs. Diagnose the
  approved inputs and selected policy before changing evidence. A confirmed
  policy change calls for fresh, independently approved Gateway and worker
  observations. Agreement covers their epochs only. Continue with the runtime
  readiness checks below.
- **Serving CPU encoder.** Supply the approved encoder declaration, model
  files, and locked CPU and native tokenizer package roots. Confirm an
  observed encode in the resident CPU runtime and match its embedding space,
  encoder definition, query policy, and execution identity to the selected
  snapshot under current policy.
  [Isolated CPU session](isolated-cpu-embedding-api.md) ·
  [Serving encoder test](../../tests/integration/test_private_online_serving_encoder.py)
- **API-side native pair tokenizer.** Supply the pinned full pair definition
  and artifact, local Python 3.12 native runtime, and working isolation. A
  warm socket reports the worker's status and model and tokenizer fingerprints
  from a separate process. Before opening the listener, the checked run
  admits one fixed synthetic query and passage through the actual API-side
  native tokenizer and completes session cleanup under the original
  `startup_end`. This check runs with either encoder setup. A nonempty
  reranked request also exercises local pair admission before worker dispatch.
  [Pair admission](../../src/slaif_raggedized_helper/rerank_pair_admission.py) ·
  [Warm-check test](../../tests/integration/test_private_online_serving_rerank_declaration.py)
- **Separate same-host reranker.** The worker operator supplies the worker's
  own native runtime and pinned classifier and tokenizer inputs, holds the
  device lease, and warms the worker on the approved private Unix socket.
  Match the serving attachment's socket and authorized UID, scope, model and
  tokenizer fingerprints, and pair limits to the worker. Confirm native
  warmup at the qualified pair width and batch size, current worker and gate
  evidence, and a successful scoped reranked request.
  [Worker plan and lifecycle](rerank-plan.md#running-an-approved-plan) ·
  [Worker plan tests](../../tests/integration/test_private_rerank_plan_process.py)
- **Approved generator counters.** Supply both callbacks from the independent
  approval below. Confirm counts for grouped original excerpts and final
  request bytes against the deployed tokenizer and rendering under their
  respective ends. The checked answer test supplies synthetic counters.
  Gateway usage arrives after dispatch.
  [Approved counts test](../../tests/integration/test_private_online_serving_plan_approved_counts.py)

For a checked plan with a startup selection and snapshot, admitted
`GET /readyz`, `POST /v1/search` and `POST /v1/answer` requests recheck current
observations under the same accepted operation end. The check relies on the
startup runtime bindings and qualification evidence. It checks the pinned
annotation authority and policy, the pinned Gateway and reranker evidence
files, the selected snapshot ID and generation, and the worker's warmed
status and startup model and tokenizer fingerprints. Missing, changed or
invalid observations leave readiness unavailable and refuse queries before
slot acquisition. `GET /healthz` reports process liveness only. Each sample
covers its observation time. A replacement worker can report the same
fingerprints, and external changes can leave the evidence files unchanged.
[Current recheck](../../src/slaif_raggedized_helper/private_online_serving_current_recheck.py) ·
[Checked readiness test](../../tests/integration/test_private_online_serving_current_gate.py)

## Approve the counting and time bounds

Build `ServingPlanCountApproval` from an independent approval record for the
exact plan pin, Gateway route identity and runtime scope, shared generator
tokenizer artifact SHA-256 and preprocessing identity, grouped excerpt policy,
Gateway tokenizer policy, template build ID, approved context capacity, and
payload byte cap. Obtain those values from the operator's approval record.
Build each role record from the corresponding counter implementation's
declared identity and policy.

- `EvidenceCountRole` declares the shared tokenizer artifact and preprocessing
  identity, the grouped excerpt policy, and an `EvidenceSequenceCounterWithEnd`.
  Its callback has signature
  `count(sequence: tuple[tuple[str, ...], ...], end: float) -> int`. The sequence
  preserves the ordered groups of original excerpts. The callback receives the
  accepted operation's original absolute monotonic end and returns a
  nonnegative token count for the evidence budget.
- `GatewayCountRole` declares the same tokenizer artifact and preprocessing
  identity and carries a `GatewayTextCountDeclaration`. That declaration binds
  the route identity, runtime scope, tokenizer policy, template build ID,
  context capacity, and payload byte cap. Its `GatewayTextCounterWithEnd`
  wraps the declaration's `count_bytes` callback
  with signature `count(payload: bytes, dispatch_end: float) -> int | None`.
  The callback receives the exact final Gateway request bytes for each
  permitted dispatch attempt and the clipped absolute monotonic end. It
  reports the measured input count or `None` if unavailable.

Joint preflight checks the original startup end and both cooperative callback
forms. It matches the supplied plan pin, role identities, and declaration
fields against the independent approval. A joint preflight refusal returns
`REFUSED` before the plan read and leaves the owner's one startup attempt
available. A match delegates to the owner with the same startup end. Checked
startup reads the plan and checks declaration compatibility with the
configured route, runtime, and limits while both callbacks remain dormant.

The declaration checks establish that the supplied identities match the
approval. Actual parity requires separate evidence from the approved serving
generator and its deployed rendering. Compare each callback's observed counts
with reference counts from independently verified renders or token traces.
The reference uses the exact tokenizer artifact and preprocessing, including
special tokens and deployed template overhead.
Exercise representative grouped excerpts and complete Gateway requests,
including Unicode, ordering, and context limits. The roles count different
inputs. The synthetic loopback tests establish request wiring and bounds.
Live tokenizer and renderer qualification remains an operator obligation.

Both callbacks must bound their own work by the supplied ends. The checks are
cooperative. The lower-level `ServingPlanRunOwner.run` entry accepts the
Gateway declaration as `gateway_count` and the evidence callback as
`count_sequence` under the same checked startup and lifecycle. Its legacy
one-argument forms receive only their respective counting inputs. Callers to
that entry are responsible for approving the pair.

The plan's evidence budget plus output reserve must fit the declared context
capacity, which is bounded by the generator's configured context. The plan
reserve must also fit the configured output allowance. At dispatch, the
adapter checks the rendered input count plus requested output reserve against
the approved context capacity. The dispatch end is the earlier of the accepted
operation end and the generation start plus the shorter of the trusted plan
duration (`deadline_ms` converted to seconds) and the configured generator
duration. Query admission requires positive time remaining of at most 30
seconds. Checked operator preparation requires
`operation_duration_seconds` to be finite, positive, and at most 30
seconds. Configure `accept_wait_seconds` separately for waiting on connections.
[Evidence budget](../../src/slaif_raggedized_helper/evidence_pack_budget.py) ·
[Gateway budget](../../src/slaif_raggedized_helper/private_online_serving_gateway_budget.py) ·
[Query admission](../../src/slaif_raggedized_helper/private_online_route_admission.py) ·
[Counter tests](../../tests/integration/test_private_online_serving_plan_counters.py) ·
[Approved counts journey](../../tests/integration/test_private_online_serving_plan_approved_counts.py)

## Choose cold startup or prepare the encoder

For cold startup, create `ServingPlanRunOwner()` and invoke the checked entry
with a fresh `startup_end`. The checked startup loads, stages, and opens the
resident encoder under that end.

To prepare the encoder in advance, the same trusted process holds a
single-use `ServingEncoderWarmup` exclusively. Use the exact approved
encoder declaration path selected by the serving operator declaration.
`read_end` bounds the declaration and manifest reads and has at most 30
seconds remaining at warmup entry. The subsequent standalone load uses its
own staging, tokenizer, and CPU worker bounds. Create `startup_end` after
`warm()` completes, just before the checked entry on the main thread.

```python
from time import monotonic

from slaif_raggedized_helper.private_online_serving_encoder_warmup import ServingEncoderWarmup
from slaif_raggedized_helper.private_online_serving_plan_counts import (
    run_serving_plan_with_approved_counts,
)
from slaif_raggedized_helper.private_online_serving_plan_run import ServingPlanRunOwner

warmup = ServingEncoderWarmup()
try:
    warmup.warm(approved_encoder_declaration, read_end=monotonic() + 25.0)
    owner = ServingPlanRunOwner(warmup=warmup)
    startup_end = monotonic() + 25.0
    outcome = run_serving_plan_with_approved_counts(
        owner,
        approved_plan_path,
        approved_plan_sha256,
        startup_end=startup_end,
        approval=approval,
        evidence=evidence,
        gateway=gateway,
    )
finally:
    warmup.close()
```

An inadmissible encoder reference in the operator declaration refuses
startup before listening. During handoff, the checked entry re-reads the
approved encoder inputs and checks the live children under the original
`startup_end`. If the fresh inputs differ from the prepared record, the
handoff refuses and the entry can still start a listener with readiness
unavailable. The synthetic changed-manifest test receives HTTP 503 for the
answer request and observes zero counter and Gateway calls. The caller
closes the warmup after preparation failure, refusal, interruption, or return.
If that close is unconfirmed or interrupted, keep the same warmup and call
`close()` again after unwind with exclusive control. After a successful
handoff, the run owner settles the resident encoder through serving supply
release and `warmup.close()` has no encoder left to close.
[Warmup owner](../../src/slaif_raggedized_helper/private_online_serving_encoder_warmup.py) ·
[Checked warm answer tests](../../tests/integration/test_private_online_serving_plan_warm_answer.py)

## Run through the supervised CLI entry

Use [offline inspection](serve-plan-inspection.md) to check the plan file
before any launch. For a supervised run, a trusted local Python caller passes
a `ServingLaunchContext` explicitly to `cli.main`. The installed shell command
on its own lacks this context and refuses a run. There is no ambient
discovery or global registration.

Build the context with the exact `ServingPlanRunOwner`, the independently
approved absolute plan path and SHA-256 pin, the original `startup_end`, and
the typed `ServingPlanCountApproval`, `EvidenceCountRole` and
`GatewayCountRole` described above. Keep one owner for the attempt and call
on the main thread with positive time remaining and at most 30 seconds left
on that original end. After a warmup, bind the owner as shown above and set
the startup end once just before entry. The context can also carry an
already approved `PageInventory`. Each page read still requires its own
authorization and original revision check. See
[approved citation pages](../api.md#provision-approved-citation-pages).

The caller builds the context from its own approvals before using this
function. The argument list uses those approved values.

```python
from slaif_raggedized_helper import cli
from slaif_raggedized_helper.private_online_serve_cli import ServingLaunchContext


def run_approved_plan(context: ServingLaunchContext) -> int:
    return cli.main(
        ["serve", "--run-plan", "--plan", context.path,
         "--plan-sha256", context.expected_sha256],
        serve_context=context,
    )
```

The parser requires the full options once each, with separate values. The
path and pin in the arguments must exactly match the independent context.
The context neither grants document access nor changes the configured
Gateway's generation, routing, quota, or usage accounting. The direct
`run_serving_plan_with_approved_counts` call remains available.

The supervised entry writes one compact JSON line with `schema` equal to 1,
`scope` equal to `plan_run`, and one of these statuses.

| Exit | Status | What the caller observes |
| --- | --- | --- |
| 0 | `clean_stop` | The run returned the clean-stop outcome. Confirm listener retirement separately. |
| 2 | `refused` | The invocation or run was refused. This gives no confirmation about earlier cleanup. |
| 3 | `cleanup_unconfirmed` | The supervising caller must retain the owner for settlement. |

Interruptions propagate to the caller. Keep the owner and any warmup through
return or interruption, and follow the cleanup procedure below after unwind.
The entry neither retries nor reconciles. An ambiguous outcome calls for
explicit settlement with the same owner after quiescence. Keep main-thread
signal dispositions under the launch's control during its stop scope.

The [supervised CLI tests](../../tests/integration/test_private_online_serve_run_cli.py)
exercise the explicit binding, fixed outcomes, and interruption with
synthetic inputs.

## Keep the run owner through cleanup

The launch temporarily owns `SIGINT` and `SIGTERM` in its stop scope. The
handlers latch a cooperative stop for the process to observe at its next stop
check. The checked process observes the latch again after accept and before
assigning a request ID or starting connected handling. A latched stop at that
boundary retires the provisional peer. Work already admitted drains within its
original operation deadline. Stop is cooperative, so a signal after the final
check does not preempt that work. Verify listener retirement separately from
the stopped outcome. Scope exit restores the prior handlers. Keep the main-thread signal
dispositions under the launch's control during that scope. Each owner permits
one startup attempt after preflight delegates to it or the caller invokes
`owner.run` directly. A startup refusal within that attempt spends it. Busy
and repeated owner calls return `REFUSED`, leave any pending supply with the
owner, and provide no confirmation of prior cleanup.

`CLEAN_STOP` confirms serving supply release and that the serving process
returned its stopped outcome. The synthetic ordinary listener close-fault test
observes that outcome with the listener descriptor still open. Observe
retirement of the exact listener or exit of its owning process separately.
The worker operator separately confirms worker settlement and device lease
release before handoff.
[Listener close-fault test](../../tests/integration/test_private_online_serving_process.py) ·
[Worker stop and lease lifecycle](rerank-plan.md#cooperative-stop-in-the-separate-worker-process)

For the original admitted start attempt, `REFUSED` records a refusal with no
pending release. If the run returns `CLEANUP_UNCONFIRMED` or propagates an
interruption, keep the same owner.
After unwind, inspect `pending_supply` if needed. Once the serving operation
and its resources are quiescent, call
`reconcile()` with exclusive control of those resources. A `False` result
leaves release unconfirmed. Keep the owner available for a later explicit
reconciliation. A `True` result confirms release, and a clean repeat performs no
resource work. This lifecycle covers the serving supply. The runner is a
private Python interface and the tests use synthetic inputs.
[Stop scope](../../src/slaif_raggedized_helper/private_online_serving_stop.py) ·
[Supply release](../../src/slaif_raggedized_helper/private_online_serving_supply_release.py) ·
[Lifecycle tests](../../tests/integration/test_private_online_serving_plan_run.py) ·
[Plan journey tests](../../tests/integration/test_private_online_serving_plan_journey.py)

## Rehearse one supervised run

1. Gather the approved inputs and complete the runtime checks above. Use the
   [approved counter example](../../tests/integration/test_private_online_serving_plan_approved_counts.py#L32)
   for the exact `approval`, `evidence` and `gateway` wiring, with independently
   approved values and counters for the run. The example's synthetic counters
   establish wiring. Use the [warm owner setup](#choose-cold-startup-or-prepare-the-encoder)
   as written, including its fresh `startup_end`, main-thread call and
   `finally` cleanup. Keep model access and usage accounting with the
   configured Gateway.
2. Run the owner in a dedicated local process. A separate supervising caller
   retains its exact child-process handle and uses the approved
   `serving_listener` address, `127.0.0.1` and the selected port. Use one
   connection per probe with the [private HTTP framing](../api.md#framing-and-refusals).
   A body-free, unauthenticated `GET /readyz` must return HTTP 200 and the
   exact text `ready` before the query checks proceed. `GET /healthz` gives
   HTTP 200 and `alive` for liveness only. If readiness returns HTTP 503
   with `unavailable`, or no complete response arrives within the caller's
   wait, withhold queries and check the approved inputs and current runtime
   observations. If readiness cannot be confirmed, settle the run.
3. With the approved application bearer, send the same approved question to
   `POST /v1/search` and `POST /v1/answer` as fixed-length UTF-8 JSON, for
   example `{"question":"<approved rehearsal question>"}` with the question
   placeholder replaced. Choose a question with an expected original hit and
   answer. Check search for HTTP 200, `status: "success"`, the selected
   `snapshot_id`, a matching original hit in `hits`, and
   `retrieval_mode: "contextual_hybrid_reranked"` with `degraded: false`.
   Check answer for HTTP 200,
   `status: "answered"`, the same snapshot and a citation for the expected
   original. A later `503 profile-unavailable` means readiness failed at
   query time. Withhold further queries and investigate as for the readiness
   probe. An incomplete answer response leaves completion unconfirmed.
   Check the run and Gateway observations before considering another request.
4. Reopen the citation with a body-free authenticated GET to the returned
   `citations[].source_path`, shaped as
   `/v1/sources/{revision}/spans/{span_id}`. Check HTTP 200, the selected
   `snapshot_id`, matching `document_id` and `revision_id`, and the literal
   original `excerpt` and `source_span` including its anchor. The span's
   `block_id`, `start` and `end` must match the cited coordinates. The
   [checked answer fixture](../../tests/integration/test_private_online_serving_plan_answer.py#L246)
   observes the same path with a separate, authenticated test principal
   lacking access to the original. Its response is HTTP 404 with
   `code: "source-unavailable"`, `message: "resource unavailable"` and
   a server-assigned `request_id`. Use a preapproved denied control for that
   observation.
5. Once the checked listener is serving and the stop scope is armed, the
   supervisor requests a cooperative stop with SIGTERM to that exact child.
   The owner returns after the serving loop observes the stop. Use
   [the owner cleanup procedure above](#keep-the-run-owner-through-cleanup)
   on return or interruption. For interrupted or unconfirmed cleanup, keep
   the same owner in the child and call `reconcile()` after unwind and
   quiescence with exclusive control. A false result leaves the run pending
   for another explicit reconciliation. After confirmed supply release,
   have the dedicated child exit and record exit by joining or waiting on
   its original process handle. The
   [listener close-fault fixture](../../tests/integration/test_private_online_serving_process.py#L1072)
   observes a stopped outcome with the descriptor open. Keep retirement
   unconfirmed until the exact process exit is observed, even after
   `CLEAN_STOP` or successful reconciliation.
6. Record external worker settlement and device release separately. The
   worker operator retains its lifecycle and live lease through any pending
   reconciliation and verifies the physical release conditions before
   closing the lease. The supervisor observes that worker's exact exit
   separately. Device handoff waits for those confirmations under the
   [worker stop procedure](rerank-plan.md#cooperative-stop-in-the-separate-worker-process).
