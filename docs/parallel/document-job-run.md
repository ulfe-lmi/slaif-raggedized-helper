# Run one independently approved document job

Start with the exact selection and canonical result from
[offline review](document-job-review.md) and fresh
[offline count evidence](document-job-count.md). This operation selects one
whole-parent text job or one whole-parent job from a pinned native PDF.
Keep the selection, review, count, configuration, approval and receipt
private. An operator must separately approve the run. Review and count
results are evidence for that decision.

## Assemble the private approval

Use a protected UTF-8 JSON file of at most 65,536 bytes, with unique keys
and finite numbers. The object has exactly the following keys.

| Key | Approved value |
| --- | --- |
| `schema` | Integer `1`. |
| `input_sha256` | Digest of the exact approved selection file, matching the command's input pin. |
| `review_sha256` | Digest of the entire exact canonical review line, including its final LF. |
| `job_id`, `plan_sha256` | One approved job from that review, with the `sha256:` job ID and exact plan digest. |
| `config_path`, `config_sha256` | Absolute private configuration path and independently approved digest of its exact bytes. |
| `expected_runtime_scope` | Independently approved runtime scope string for the configured Gateway route. |
| `call_allowance` | Integer `0` for inspection and eligible verified reuse or repair, or `1` for at most one new dispatch. |
| `count` | Fresh, independently approved count record for this exact job and configuration. |

The `count` object has exactly these keys.

| Key | Approved value |
| --- | --- |
| `route_identity` | Existing nominal Gateway identity for the approved configuration. |
| `runtime_scope`, `tokenizer_policy`, `template_build_id` | Scope, tokenizer policy and template build from the approved count declaration. The scope matches `expected_runtime_scope`. |
| `context_capacity`, `payload_cap_bytes` | Positive integer token and byte caps from that declaration. |
| `wire_sha256`, `input_tokens` | Digest of the exact premeasured Gateway request bytes and the positive integer input count for those bytes. |

Use bare lowercase SHA-256 hex for all digest fields and command pins.
Preserve the declared formats of `job_id` and `route_identity`. The
approved count applies only to matching request bytes. The input count
plus the selected output reserve must fit both the declared context
capacity and the 32,768-token ceiling. Obtain fresh evidence and approval
when the selection, configuration, route, template or counting policy
changes. Use the existing protected authority file and provisioned journal
pins from the selection.

## Run and check the receipt

Set `INPUT_PATH` and `APPROVAL_PATH` to the absolute protected file paths.
Set `INPUT_SHA256` and `APPROVAL_SHA256` to the independently supplied pins
for those exact files. Use a build with `raggedized document run`. The
command accepts the four option pairs once each, in either order, and
`-h` or `--help` for offline help. It uses one cooperative 30-second
monotonic deadline from entry. Interruptions propagate.

```sh
set -eu
umask 077
RUN_DIR=$(mktemp -d)
run_status=0
(set -C; raggedized document run --input "$INPUT_PATH" \
  --input-sha256 "$INPUT_SHA256" --approval "$APPROVAL_PATH" \
  --approval-sha256 "$APPROVAL_SHA256" > "$RUN_DIR/receipt.json") || run_status=$?

python3 -I - "$RUN_DIR/receipt.json" "$run_status" \
  "$APPROVAL_PATH" "$APPROVAL_SHA256" "$INPUT_SHA256" <<'PY'
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

receipt_path, exit_status, approval_path, approval_pin, input_pin = sys.argv[1:]
raw = Path(receipt_path).read_bytes()
receipt = json.loads(raw)
assert raw == json.dumps(receipt, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=True, allow_nan=False).encode("ascii") + b"\n"
assert type(receipt["schema"]) is int and receipt["schema"] == 1
status = receipt["status"]
assert int(exit_status) == {"COMPLETE": 0, "RETAINED": 3, "REFUSED": 2, "run_refused": 2}[status]
if status == "run_refused":
    assert set(receipt) == {"schema", "status"}
else:
    assert set(receipt) == {
        "schema", "status", "resume_path", "durable_status", "job_id", "plan_sha256",
        "container_id", "member_sha256", "count_invocations", "adapter_invocations",
        "usage", "boundary", "store_cleanup",
    }
    approval_bytes = Path(approval_path).read_bytes()
    assert sha256(approval_bytes).hexdigest() == approval_pin
    approval = json.loads(approval_bytes)
    assert approval["input_sha256"] == input_pin
    for key in ("job_id", "plan_sha256"):
        assert receipt[key] in (None, approval[key])
    for key in ("count_invocations", "adapter_invocations"):
        assert type(receipt[key]) is int and receipt[key] >= 0
    for key in ("usage", "boundary"):
        assert receipt[key] is None or type(receipt[key]) is dict
    if status == "COMPLETE":
        assert receipt["durable_status"] == "COMPLETE" and receipt["store_cleanup"] == "clean"
        assert receipt["job_id"] == approval["job_id"]
        assert receipt["plan_sha256"] == approval["plan_sha256"]
        assert re.fullmatch(r"sha256:[0-9a-f]{64}", receipt["container_id"])
        assert re.fullmatch(r"[0-9a-f]{64}", receipt["member_sha256"])
    else:
        assert receipt["container_id"] is None and receipt["member_sha256"] is None
print(status)
PY
```

The example keeps the original exit status in `run_status` and the private
receipt in `$RUN_DIR/receipt.json`. The command emits one compact sorted
ASCII JSON line with final LF. Exit 2 with
`{"schema":1,"status":"run_refused"}` is a refusal before the runner.
The runner's receipt uses `COMPLETE` (exit 0), `RETAINED` (exit 3), or
`REFUSED` (exit 2). Only verified `COMPLETE` with clean store release
exposes the container and member digests.

Read `resume_path` together with the invocation and boundary evidence.

- With allowance `0`, `inspect` can report a retained durable state.
  Inspection can have the existing owner journal effects.
- `reuse` reopens a verified result. Eligible `repair` can reconcile
  existing journal state. Both can finish without a new model call.
- `dispatch` identifies the new-attempt path. Separate
  `count_invocations` and `adapter_invocations` from
  `boundary.attempted_model_calls`. Use `pre_dispatch_failures`,
  `known_responses` and `ambiguous_dispatches` to interpret a transport
  attempt. These counters do not establish model execution.

Keep unavailable `usage` and `boundary` values as `null`, including
unavailable counters inside those objects. Check `durable_status` and
`store_cleanup` independently of the exit status. After refusal, retained
state, ambiguous dispatch or interruption, inspect the pinned journal and
use the [document preparation guide](document-preparation.md) for explicit
recovery before seeking approval for any retry. The command performs no
automatic retry. A verified completion supplies one annotation result.
Searchable snapshot publication is a separate operation.
