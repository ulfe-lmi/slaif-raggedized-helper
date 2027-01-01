# Check serving count references offline

Before approved plan startup, the trusted caller supplies the independent
approval and the two declared counter roles described in the
[checked serving plan guide](serving-plan-run.md#approve-the-counting-and-time-bounds).
Prepare expected counts independently of the callbacks under test. Use
verified token traces or renders for the exact ordered groups of original
excerpts and, separately, for the exact final Gateway request bytes. Include
representative Unicode, ordering, template overhead, and budget boundaries.

```python
from time import monotonic

from slaif_raggedized_helper.private_online_count_reference import (
    CountReferenceOutcome,
    EvidenceCountExample,
    GatewayCountExample,
    verify_count_reference,
)


def check_before_startup(
    approval, evidence, gateway, grouped_excerpts, evidence_tokens, wire_bytes, wire_tokens,
):
    outcome = verify_count_reference(
        approval=approval,
        evidence=evidence,
        gateway=gateway,
        end=monotonic() + 10.0,
        evidence_examples=(
            EvidenceCountExample(sequence=grouped_excerpts, expected_count=evidence_tokens),
        ),
        gateway_examples=(
            GatewayCountExample(payload=wire_bytes, expected_count=wire_tokens),
        ),
    )
    return outcome is CountReferenceOutcome.AGREEMENT
```

On `AGREEMENT`, both roles matched every supplied count. With separate
qualification and approval in hand, call `run_serving_plan_with_approved_counts`
using the same approved roles and a fresh startup end. On `REFUSED`, withhold
startup and review the approval, examples, deadline, and callback observations.
The refusal also covers malformed or oversized examples, a missing or
different count, and ordinary callback errors.

Supply one to eight cases per role. Each evidence case holds up to 16
excerpts in nonempty groups, with at most 200,000 characters per excerpt,
64 excerpts total, and 256 KiB of UTF-8 across all evidence cases. Each
nonempty request respects the approved payload cap (at most 1 MiB), with
2 MiB of request bytes total. Expected counts are nonnegative integers,
with a Gateway maximum of 2,147,483,647. Both callbacks receive the same
absolute monotonic end, with positive time remaining of at most 30 seconds
at entry, and must bound their own work cooperatively.

Include cases where counts grow past the applicable serving budget. An
over-budget count can agree with the reference. Serving separately applies
the evidence budget and checks final input tokens plus output reserve
against approved context capacity. Agreement covers only the supplied
examples. Keep independent proof of the exact route and runtime scope,
tokenizer artifact, preprocessing (including special tokens), and deployed
template identity. The offline check compares declared identities and
counts without contacting the Gateway.

## Count original excerpts locally

To opt in to a local generator evidence budget, construct the evidence role
from the approved generator tokenizer artifact and its pinned SHA-256. Pass
the artifact as an absolute `pathlib.Path`. Supply the qualified model revision
and a trusted
[`Runtime`](../../src/slaif_raggedized_helper/native_tokenizers.py) for the
isolated one-shot `tokenizers` 0.21.4 backend.

```python
from slaif_raggedized_helper.native_tokenizers import Definition
from slaif_raggedized_helper.private_generator_evidence import generator_evidence_role


def local_evidence_role(artifact, artifact_sha256, model_revision, runtime):
    return generator_evidence_role(
        Definition(
            artifact=artifact,
            sha256=artifact_sha256,
            backend_version="0.21.4",
            role="generator_evidence",
            model_revision=model_revision,
            preprocessing="identity",
        ),
        runtime,
    )
```

Pass the returned role as `evidence` to `check_before_startup` above,
along with the independently approved Gateway count role and reference
examples. Qualify the exact generator artifact, preprocessing, and deployment
scope independently. Both roles must use the same generator tokenizer pin.
Use the approved generator artifact for this role. A BGE or reranker artifact
is outside that approval.

The deadline-aware evidence counter uses preprocessing identity `identity`
and grouped excerpt policy `json-groups-utf8-special-v1`. It preserves group,
excerpt, and character order by rendering the whole proposed sequence as
nested JSON arrays. The rendering uses `ensure_ascii=False`, compact comma
and colon separators, strict UTF-8, and no trailing newline. Each proposal
gets one tokenizer call with special tokens enabled and with padding and
truncation disabled. The count covers the whole proposal in that call.

The [evidence pack selector](../../src/slaif_raggedized_helper/evidence_pack_budget.py)
bounds its input and passes the original absolute monotonic end to the
counter. The one-shot backend allows up to 100,000 characters in the
rendered text and up to 200,000 bytes for the escaped worker request.
It caps the artifact at 32,000,000 bytes and the count at 200,000 tokens.
Allow at most five seconds or the remaining operation time, whichever is
shorter. The reference-case limits above also apply when exercising the role
through `check_before_startup`.

The callback raises `ValueError` with a fixed, content-free diagnostic on
malformed or oversized input, expired deadlines, artifact mismatches, and
other ordinary failures. In the reference check, `verify_count_reference`
returns `REFUSED` for these callback failures. Withhold approval on refusal.

Use the evidence count to admit original excerpts into the evidence pack.
The approved Gateway role takes the final request bytes and measures their
corresponding rendered model input. Transport JSON tokens are outside that
measurement. Serving uses the model input count plus output reserve to
check context capacity. The local role touches only the grouped excerpts.
Gateway rendering, quota, and dispatch stay in the existing request flow.
