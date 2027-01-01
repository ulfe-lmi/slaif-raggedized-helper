# Measure a reviewed document job offline

Start with the exact selection and result from
[offline document job review](document-job-review.md). Supply the approved
absolute input path and the independently approved `input_sha256` for its
exact bytes. Supply a separate `review_sha256` for the whole canonical
review line, including its final LF. Select one `job_id` and its
`plan_sha256` from that review. The job ID keeps its `sha256:` prefix.
The three digest arguments are bare lowercase SHA-256 hex strings.

The caller supplies a typed `RaggedizedConfig` for the approved model and
Gateway route, the independently approved runtime scope as a string, and
a separately approved `GatewayTextCountDeclaration` for that same scope.
Use the declaration to bind the approved route identity, deployed
tokenizer policy, template build ID, context capacity and payload cap.
Use fresh approvals and pins when the selection, review, plan, authority,
journal identity, or applicable native PDF pin changes.

## Call from a trusted local integration

Supply a trusted local callback with the signature
`(payload: bytes, end: float) -> int | None`. It receives the exact
serialized Gateway request bytes and the remaining work's absolute
monotonic deadline. The callback applies the approved deployed tokenizer,
template and route render policy, including their input framing and
special tokens. Keep it in-process and bound its active work by the
supplied end. Return the exact positive integer input count or `None`
when the count is unavailable.

```python
from collections.abc import Callable

from slaif_raggedized_helper.config import RaggedizedConfig
from slaif_raggedized_helper.private_document_job_count import (
    DocumentJobCount,
    measure_document_job,
)
from slaif_raggedized_helper.private_online_serving_gateway_budget import (
    GatewayTextCountDeclaration,
    GatewayTextCounterWithEnd,
)


def bind_approved_counter(
    *,
    route_identity: str,
    runtime_scope: str,
    tokenizer_policy: str,
    template_build_id: str,
    context_capacity: int,
    payload_cap_bytes: int,
    local_counter: Callable[[bytes, float], int | None],
) -> GatewayTextCountDeclaration:
    return GatewayTextCountDeclaration(
        route_identity=route_identity,
        runtime_scope=runtime_scope,
        tokenizer_policy=tokenizer_policy,
        template_build_id=template_build_id,
        context_capacity=context_capacity,
        payload_cap_bytes=payload_cap_bytes,
        count_bytes=GatewayTextCounterWithEnd(local_counter),
    )


def measure_selected_job(
    *,
    input_path: str,
    input_sha256: str,
    review_sha256: str,
    job_id: str,
    plan_sha256: str,
    config: RaggedizedConfig,
    expected_runtime_scope: str,
    count_declaration: GatewayTextCountDeclaration,
    end: float,
) -> DocumentJobCount:
    return measure_document_job(
        input_path,
        input_sha256,
        review_sha256=review_sha256,
        job_id=job_id,
        plan_sha256=plan_sha256,
        config=config,
        expected_runtime_scope=expected_runtime_scope,
        count_declaration=count_declaration,
        end=end,
    )
```

Set one finite absolute monotonic `end` with at most 30 seconds remaining
on entry, for example `time.monotonic() + 30.0` immediately before the call.
The deadline is cooperative and shared across reconstruction, preflight,
counting and release. A valid measurement invokes the counter once.
Handle `DocumentJobCountRefused` as a fixed refusal. Interruptions
propagate unchanged. The payload must fit the declared byte cap, and
`input_tokens + output_reserve` must fit both the declared context capacity
and the 32,768-token ceiling.

Keep the result private. It contains `job_id`, `plan_sha256`, `chunk_id`,
`wire_sha256` (the bare SHA-256 of the exact Gateway request bytes),
`input_tokens` and `output_reserve`. Measurement is read-only and stays
in-process. It grants no budget or approval and executes no model.
Use the evidence when seeking separate explicit approval for a later
operation under the [document preparation guide](document-preparation.md).
