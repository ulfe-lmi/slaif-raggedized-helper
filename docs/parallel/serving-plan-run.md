# Checked private text serving plan

`ServingPlanRunOwner` is the private Python entry for one checked text serving
run. The trusted caller supplies the approved absolute plan path, an
independently approved SHA-256 of the exact plan bytes, and the original
`startup_end`. The end is a finite absolute monotonic time in seconds with
positive time remaining and at most 30 seconds remaining on entry. The caller
also supplies an approved Gateway count declaration and an approved
evidence sequence counter.
[Plan reader](../../src/slaif_raggedized_helper/private_online_serving_plan.py) ·
[Run owner](../../src/slaif_raggedized_helper/private_online_serving_plan_run.py)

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
uses reranked mode and the configured Gateway.
[Operator declaration](../../src/slaif_raggedized_helper/private_online_serving_operator_input.py) ·
[Checked supply](../../src/slaif_raggedized_helper/private_online_serving_plan_supply.py) ·
[Listener configuration](private-serving-listener-api.md) ·
[Supply tests](../../tests/integration/test_private_online_serving_plan_supply.py)

For a checked plan with a startup selection and snapshot, admitted
`GET /readyz`, `POST /v1/search` and `POST /v1/answer` requests recheck current
observations under the same accepted operation end. The check relies on the
runtime and qualifications validated at startup. It checks the pinned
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

The caller needs separate evidence that the counters match the exact serving
generator tokenizer and the rendering used by the approved route, including
the deployed template build and its overhead. Bind `GatewayTextCountDeclaration`
to the route identity, runtime scope, tokenizer policy, template build ID,
approved context capacity and payload byte cap. Checked startup verifies
declaration compatibility and leaves both callbacks dormant. Qualification
must establish parity with the real generator and rendering.

- `EvidenceSequenceCounterWithEnd` wraps a callback with signature
  `count(sequence: tuple[tuple[str, ...], ...], end: float) -> int`.
  The sequence preserves the grouped, ordered original excerpts. The callback
  receives the original absolute monotonic end for the accepted operation and
  returns a nonnegative token count for the evidence budget.
- `GatewayTextCounterWithEnd` wraps the declaration's `count_bytes` callback
  with signature `count(payload: bytes, dispatch_end: float) -> int | None`.
  The callback receives the exact rendered request bytes for each permitted
  dispatch attempt and the clipped absolute monotonic end. It reports the
  measured input count or `None` if unavailable.

Both callbacks must bound their own work by the supplied ends. The checks are
cooperative. The legacy one-argument forms receive only their respective
counting inputs.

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
[Counter tests](../../tests/integration/test_private_online_serving_plan_counters.py)

## Keep the run owner through cleanup

The trusted caller creates and retains the owner before invoking the example
function on the main thread. The function forwards only pre-approved values.

```python
from slaif_raggedized_helper.evidence_pack_budget import EvidenceSequenceCounterWithEnd
from slaif_raggedized_helper.private_online_serving_gateway_budget import (
    GatewayTextCountDeclaration,
)
from slaif_raggedized_helper.private_online_serving_plan_run import (
    ServingPlanRunOwner,
    ServingSupplyLifetimeOutcome,
)


def run_approved_plan(
    owner: ServingPlanRunOwner,
    path: str,
    expected_sha256: str,
    *,
    startup_end: float,
    gateway_count: GatewayTextCountDeclaration,
    count_sequence: EvidenceSequenceCounterWithEnd,
) -> ServingSupplyLifetimeOutcome:
    return owner.run(
        path,
        expected_sha256,
        startup_end=startup_end,
        gateway_count=gateway_count,
        count_sequence=count_sequence,
    )
```

The launch temporarily owns `SIGINT` and `SIGTERM` in its stop scope. The
handlers latch a cooperative stop for the process to observe at its next stop
check. Scope exit restores the prior handlers. Keep the main-thread signal
dispositions under the launch's control during that scope. Each owner permits
one start attempt, including a refused attempt. Busy and repeated calls return
`REFUSED`, leave any pending supply with the owner, and provide no confirmation
of prior cleanup.

`CLEAN_STOP` confirms stop and release. For the original admitted start attempt,
`REFUSED` records a refusal with no pending release. If `run` returns
`CLEANUP_UNCONFIRMED` or propagates an interruption, keep the same owner.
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
