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
