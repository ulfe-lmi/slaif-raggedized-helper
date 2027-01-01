# Private reranker assembly plan

Trusted Python callers can use
`slaif_raggedized_helper.private_rerank_plan.assemble_private_rerank_plan`
for one cold assembly with a caller-held `RerankOwnedWorker`. The caller
chooses an explicitly approved local plan path and obtains its SHA-256 pin
through a separate trusted channel. The pin covers the exact file bytes,
including JSON whitespace and any final newline. The caller also obtains
the expected full pair definition fingerprint independently of the plan
authoring step and supplies it in the pinned plan. A pin authenticates the
bytes only to the extent that the caller trusts the source of the expected
digest. Operator authorization, artifact licenses and model and hardware
qualification are separate caller obligations.
The nominal model lock carries unknown license status.

## Offline input inspection

Before requesting a mode change, use the same CPython 3.12 interpreter
and package search path intended for the worker. With the application
installed, run:

```sh
python -m slaif_raggedized_helper.private_rerank_cli --check-plan --plan PATH --plan-sha256 HEX
```

Supply the absolute plan path and its independently obtained 64-digit
lowercase hexadecimal SHA-256 pin. Each option appears once, in any
order, with its value as a separate argument where required. Standalone
`-h` and `--help` print usage and exit 0. An inspection writes one compact
JSON line with `schema` 1 and `scope` `inputs_only`. The status is
`inputs_checked` with exit 0 or `inputs_unavailable` with exit 2. Ordinary
refusals contain only that fixed outcome. The command uses one cooperative
five-second monotonic deadline for the inspection import and the check.
An inspection that returns at or after the deadline yields
`inputs_unavailable`.

Keep the application wheel in its own package root on that interpreter's
search path, separate from the locked GPU framework package root. The
native tokenizer package root must also be separate from the framework
root. This command checks the inputs before any mode request. Service
readiness and device approval require separate checks.

Trusted Python callers can use
`slaif_raggedized_helper.private_rerank_plan.inspect_private_rerank_plan(path,
plan_sha256=trusted_plan_sha256, end=original_end)` to check the approved plan
and local prerequisites. It returns `RerankPlanInspection.INPUTS_CHECKED`
(`inputs checked`) or `RerankPlanInspection.INPUTS_UNAVAILABLE`
(`inputs unavailable`). Both results contain only the fixed status.
Interruptions propagated by the underlying checks keep their identity.
The caller supplies a finite absolute monotonic float end, with at most
30 seconds remaining when the common checked plan reader begins. Time
checks around the bounded file and metadata work are cooperative.

Inspection shares the pinned read, version 1 decode, model lock, native
definition, runtime description and full pair fingerprint check with cold
assembly. It requires the caller's framework interpreter to be CPython
3.12 and uses the bundled GPU lock in an installed layout or the fixed
GPU lock in a recognized source layout. It checks the lock digest and the
exact 57 registry names and versions at the package root located by the
installed Torch distribution metadata. An application distribution
co-installed at that root adds metadata outside the permitted inventory.
The native check requires disjoint native and framework package roots,
the declared native Python and tokenizer entry files, the existing
isolation prerequisite files and the pinned native tokenizer artifact
digest. It uses the native argument builder for its filesystem checks.

Coverage ends at the checked plan, metadata inventory and native file
prerequisites. Inspection leaves Torch and Transformers unloaded and
performs no classifier file reads, native execution, warmup, GPU or socket
work. Successful inspection establishes neither package or ABI
qualification nor that isolation can start. Classifier weights, device
identity and physical assignment, lease and mode approval, service
readiness and qualification remain separate operator responsibilities.
The operator retains custody of the plan and pin and keeps approved
paths and inventories stable. Both inspection entry points are private.

## Version 1 format

The plan is one UTF-8 JSON object, without a BOM, no larger than 16,384
bytes. Every listed field is required. The reader refuses duplicate decoded
keys, unknown fields, missing fields, and values of the wrong JSON type.
JSON booleans are distinct from integers. Role and backend are fixed to
`reranker` for the model lock and `reranker_pair` with `0.21.4` for the pair
tokenizer.

| Field | Required value |
| --- | --- |
| `schema_version` | Integer `1`. |
| `classifier_directory` | Absolute local path to the exact classifier directory. |
| `classifier_name` | String `BAAI/bge-reranker-v2-m3`. |
| `classifier_revision` | String of 40 lowercase hexadecimal digits. |
| `classifier_artifact_sha256` | String of 64 lowercase hexadecimal digits for `model.safetensors`. |
| `classifier_config_sha256` | String of 64 lowercase hexadecimal digits for `config.json`. |
| `tokenizer_revision` | String identical to `classifier_revision`. |
| `tokenizer_artifact` | Absolute local path to the separate native tokenizer artifact. |
| `tokenizer_artifact_sha256` | String of 64 lowercase hexadecimal digits for that artifact. |
| `tokenizer_preprocessing` | Nonblank string of 1–256 Unicode code points, excluding control characters and surrogates. Its exact text participates in the fingerprint. |
| `expected_tokenizer_fingerprint` | String `sha256:` followed by 64 lowercase hexadecimal digits from the independently expected full pair definition. |
| `native_runtime_root` | Absolute local path to the native tokenizer Python runtime root. |
| `native_packages_root` | Absolute local path to the native tokenizer package root, separate from the classifier framework package tree. |
| `native_python` | String `python3.12` or `python3.14` under the runtime root's `bin` directory. |
| `device_uuid` | String in the full lowercase-hex `GPU-8-4-4-4-12` UUID form. |
| `private_socket_root` | Absolute local path to the private worker socket directory. |
| `authorized_uid` | Integer from 0 through 4,294,967,295. |
| `pair_limit` | Integer from 1 through 1,280, including special tokens. The caller selects an independently qualified limit. |
| `batch_ceiling` | Integer `1`, `2`, `4` or `8`. The caller selects an independently qualified ceiling. |
| `warm_query` | Nonblank UTF-8 string for the operator's synthetic warmup query, bounded by the plan byte cap. |
| `warm_passage` | Nonblank UTF-8 string for the operator's synthetic warmup passage, bounded by the plan byte cap. |

The five plan paths and the plan file argument use absolute UTF-8 strings
with 1–64 nonempty components, at most 255 bytes per component and at most
4,096 bytes overall. Empty, dot and dot-dot components, control characters,
backslashes and colons are refused. The existing checked reader requires an
owner-controlled mode-`0700` parent and a single-link regular file owned by
the matching real and effective UID with mode `0400` or `0600`. It includes
ancestor and linked-identity checks. The existing owned worker applies its
own checks to the configured assets, runtime, socket root and live device
binding. The caller keeps all approved paths and local inventories stable
through use.

The adapter compares the pin over raw bytes before decoding. It checks the
expected full pair fingerprint using the existing canonical pair identity,
which binds the artifact digest, backend version, role, model revision,
preprocessing, pair mode, and serialization behavior including special
tokens and the absence of truncation and padding. The adapter forwards both
synthetic warmup texts unchanged. The operator prequalifies the complete
pair, including special tokens, with the exact native definition and runtime
so it fills `pair_limit` exactly. The later warmup checks the complete width
before any model forward. A short or over-limit pair leaves the worker
unready. Cold assembly performs no token count and the adapter supplies no
padding or generated warmup text.

## Caller lifecycle

```python
from slaif_raggedized_helper.private_rerank_owned_worker import RerankOwnedWorker
from slaif_raggedized_helper.private_rerank_plan import assemble_private_rerank_plan

owner = RerankOwnedWorker()
worker = assemble_private_rerank_plan(
    approved_plan_path,
    plan_sha256=trusted_plan_sha256,  # 64 lowercase hexadecimal digits
    owner=owner,
    lease=held_device_lease,
    end=original_startup_end,
)
```

The caller supplies the same live physical-device lease and finite absolute
monotonic float deadline throughout. The checked reader admits at most 30
seconds remaining. The adapter checks the original end at each major
boundary, delegates assembly once to the supplied owner, and checks the end
again before releasing the cold borrow. The worker's startup stays with
the existing serving lifecycle. The plan carries no approval, lease
acquisition, worker launch, signal handling or readiness observation.

An ordinary refusal raises `RerankPlanError` with the fixed message
`private reranker plan refused`. Interruptions propagated by the underlying
boundaries keep their identity. A failure at the final end can leave a cold
worker in the owner. Keep the same owner and live lease through every
outcome. Use the existing owner recovery and cleanup methods. After a serving
loop, use `drain_and_cleanup` on its consumer thread with the existing
quiescence and delivery obligations. Retain the owner and lease until
settlement succeeds and the caller confirms the separate process and physical
release conditions.

### Running an approved plan

The private `RerankPlanProcess` is the caller-held owner for one checked
assembly and serving attempt. Keep the instance and its borrowed lease
before calling `run` and through every outcome, including an interruption.

```python
from slaif_raggedized_helper.private_rerank_plan_process import RerankPlanProcess

lifecycle = RerankPlanProcess()
outcome = lifecycle.run(
    approved_plan_path,
    plan_sha256=trusted_plan_sha256,
    lease=held_device_lease,
    end=original_startup_end,
    wait_seconds=0.04,
    stop_requested=trusted_stop_requested,
)
```

The wait accepts built-in numbers from 0.01 to 0.25 seconds inclusive.
The trusted, prompt observer must return a literal boolean. Setup refusal
or a stop observed before assembly leaves startup dormant and consumes the
one run. The same observer and wait then pass to the existing serving loop.
The original absolute startup end must still be valid after assembly.
The checked reader allows up to 30 seconds remaining. After startup, each
admitted request keeps its own deadline. A stop during a turn is observed
after that turn.

Once assembly is attempted, the owner tries one drain and cleanup step on
the calling thread when assembly or serving returns or unwinds. The same
wait bounds one handoff wait. Physical confirmation and close have their
own synchronous costs. The fixed outcomes are:

- `stopped` means a stop was observed and settlement is confirmed, or
  startup remained dormant because of that stop.
- `startup unavailable` and `runtime unavailable` identify the phase that
  failed with no outstanding settlement. A repeated run on a settled
  owner also returns `startup unavailable` without starting anything.
- `settlement unconfirmed` leaves the caller responsible for the original
  resources. Overlapping runs are refused with this outcome.

A failed assembly may already hold a placement, resident or cold worker.
An interruption from startup or serving propagates as the original object
even if cleanup also fails. An independent cleanup interruption propagates
with settlement still pending.

After serving exits, coordinate with clients for earlier acknowledged work
and replies and stop initiating new exchanges. Keep the original consuming
thread, lifecycle and live device lease while settlement is pending.
Call `lifecycle.reconcile()` explicitly on that same thread after allowing
earlier acknowledgements or deliveries to settle, or after restoring the
conditions for physical completion or close. Each call makes at most one
drain step on the original owner. A false result requires continued
custody, and a true result confirms settlement. Concurrent and
different-thread calls make no drain step. Keep other actions on the
borrow quiescent and account for outstanding work before deciding the
process and device can be released. After confirmed settlement, verify
process shutdown and physical device conditions, including any remaining
allocator memory or external references, before the caller releases the
lease.

### Cooperative stop in the separate worker process

Run the plan on the worker process's main thread. The caller acquires the
approved device lease and keeps it live while the lifecycle borrows it.
Pass the stop callback from `serving_stop_scope` directly to the plan
process. The scope temporarily owns the worker's SIGINT and SIGTERM
dispositions and restores the previous dispositions on exit.

```python
from slaif_raggedized_helper.private_online_serving_stop import serving_stop_scope
from slaif_raggedized_helper.private_rerank_plan_process import RerankPlanProcess

lifecycle = RerankPlanProcess()
with serving_stop_scope() as stop_requested:
    outcome = lifecycle.run(
        approved_plan_path,
        plan_sha256=trusted_plan_sha256,
        lease=held_device_lease,
        end=original_startup_end,
        wait_seconds=0.04,
        stop_requested=stop_requested,
    )
```

Once the owned worker is armed and ready, the supervisor can request a
cooperative stop with SIGTERM to that worker PID. The callback reports the
latched stop at a serving-loop check. A turn already in progress keeps its
request deadline and can finish with its scored reply. The worker withdraws
admission when the loop ends. Its listener can remain available while an
earlier delivery is outstanding.

If the outcome is `settlement unconfirmed`, keep the lifecycle and live
lease. Quiesce other users of the borrow and coordinate earlier replies
with their clients. Once the outstanding work or close condition allows
another attempt, call `lifecycle.reconcile()` on the same main thread that
ran `lifecycle.run()`. Each call attempts one settlement step. Continue
holding the lease if it returns false or is interrupted. Settlement can
also be reconciled on the same thread while the stop scope is still
active, so its dispositions stay installed through the drain.

After confirmed settlement, check that the listener, worker threads and
outstanding exchanges have been accounted for. The caller verifies the
applicable physical-device release conditions before calling
`held_device_lease.close()`. The supervisor observes the worker's exit
separately.

The synthetic plan stop tests exercise both a quiet worker and a SIGTERM
during an acknowledged scoring turn. The admitted-turn test holds the
scored reply through the first settlement attempt, observes rejection of
later work, and verifies delivery and reconciliation on the original
consumer. Both cases verify disposition restoration, caller lease release
and clean child exit. They use a disposable lease, an existing local
native tokenizer fixture, and a recording device. The result covers the
software stop and lease lifecycle. Real hardware release and deployment
qualification require their own evidence.
