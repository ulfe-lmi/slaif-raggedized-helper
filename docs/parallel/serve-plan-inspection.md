# Offline serving plan inspection

```text
raggedized serve --check-plan --plan PATH --plan-sha256 HEX
raggedized serve --help
```

## Check the plan file

Supply `--check-plan`, `--plan PATH`, and `--plan-sha256 HEX` once each, in
any order. Use the full option names and separate each option from its value.
`PATH` is the approved absolute path to the plan file. `HEX` is the
independently approved 64-character lowercase SHA-256 digest of the exact
plan bytes. `-h` and `--help` work as standalone options.

Inspection uses a single five-second cooperative monotonic budget and the
checked plan reader. The reader verifies the plan bytes against the digest
and validates the closed plan format. References inside the plan are
validated as fields and can point to absent files. The command's scope is
limited to the plan file.

A successful check exits 0 and writes one compact JSON line to standard output.

```json
{"schema":1,"status":"plan_checked","scope":"plan_only"}
```

Invalid inspection arguments, unsuccessful reads or validation, deadline expiry, and
ordinary inspection errors exit 2 with the same fixed JSON line.

```json
{"schema":1,"status":"plan_check_failed","scope":"plan_only"}
```

Help exits 0. Use this command reference for a build with epoch inspection.

| Action | Invocation |
| --- | --- |
| Plan-only inspection | `raggedized serve --check-plan --plan PATH --plan-sha256 HEX` |
| Detached candidate check | `raggedized serve --check-candidate --plan PATH --plan-sha256 HEX --snapshot-id sha256:HEX --generation N` |
| Policy epoch comparison | `raggedized serve --check-epochs --plan PATH --plan-sha256 HEX` |
| Supervised run | `raggedized serve --run-plan --plan PATH --plan-sha256 HEX` |
| Help | `raggedized serve -h` or `raggedized serve --help` |

An installed shell invocation of `--run-plan` with no context exits 2 and
writes this separate fixed line to standard output.

```json
{"schema":1,"status":"refused","scope":"plan_run"}
```

For a launch with independently approved local Python bindings, see the
[supervised CLI entry](serving-plan-run.md#run-through-the-supervised-cli-entry).
The inspection result covers the plan file only. It supplies neither launch
approval nor proof of runtime readiness.

## Compare the selected policy epoch

Use this optional, separate offline action in a build that includes epoch
inspection.

```text
raggedized serve --check-epochs --plan PATH --plan-sha256 HEX
```

As with plan inspection, supply the full action and both options exactly
once, in any order, with separate values. Use only one action per invocation.
A mixture of `--check-epochs`, `--check-plan`, or `--run-plan` is refused.
Plain `--check-plan` still checks the plan file and treats its references as
fields.

The trusted operator supplies the independently approved absolute plan path
and lowercase SHA-256 pin for its exact bytes. Approve the plan's
`declaration_path` and that declaration's `policy_root` independently. The
plan pin binds the declaration path. Approval of the declaration remains an
operator responsibility. The operator also approves the two observation
files and the pins recorded under `gateway_current` and `rerank_current`.

| Input | Checked file requirements |
| --- | --- |
| Plan, operator declaration, Gateway observation and reranker observation | Use their approved absolute paths. Each is a singly linked regular file owned by the caller, with compatible real and effective UIDs, mode `0400` or `0600`, and an owned `0700` parent. Checked reads reject symlinks. The size caps are 64 KiB for the plan, 16 KiB for the declaration, 16 KiB for the Gateway observation and 32 KiB for the reranker observation. The plan and both observations must match their exact pins. |
| Policy selection | Use the trusted private `0700` policy root and its caller-owned, singly linked, regular `current-policy.json` in mode `0400`. The selection reader checks the canonical pointer record within 512 bytes and rejects symlinks. |

One original five-second cooperative monotonic end bounds the checked reads
and final comparison. The check reads the pinned plan, the checked operator
declaration, the policy pointer and the two pinned current observations. The
Gateway's `policy_epoch` and the non-null reranker worker's `epoch` must both
equal the selected policy generation. Before reporting agreement, the
reader confirms that the exact same policy selection is still current. The
check leaves the policy payload, configuration, model, batch and stores
unopened. It performs no socket, network, startup, readiness or inference
work.

Agreement writes one compact JSON line to standard output and exits 0.

```json
{"schema":1,"status":"epochs_match","scope":"policy_epochs"}
```

Refusal of the epoch check, including a failed read, missing worker,
mismatch, changed selection or expired end, writes one compact JSON line and
exits 2.

```json
{"schema":1,"status":"epochs_check_failed","scope":"policy_epochs"}
```

In a synthetic rehearsal, policy selection advanced to generation 2 while
both pinned role observations were still at epoch 1. The subsequent serving
probe returned HTTP 503. For this example, fresh Gateway `policy_epoch: 2`
and worker `epoch: 2` agree with policy generation 2. The operator
declaration can still have snapshot `expected_generation: 1`. Snapshot
generation belongs to the separate snapshot lifecycle and is outside this
comparison.

When the selected policy changes, re-observe the Gateway and reranker
through their approved operator procedures. Independently approve the new
observation bytes and their digests, then approve and pin the updated plan
that references them. Preserve the observed epochs in the evidence. The
check leaves the input files untouched. Even unavailable observations with
matching epochs can agree. Continue to verify payloads,
readiness and permissions through their separate checks before use.

## Check a detached serving candidate

Use a build with the installed candidate action to check whether a pinned
plan and its approved job coverage fit an existing detached snapshot.
Keep the plan, declaration, config, job batch and annotation authority
under operator custody, and supply their existing approved store inputs.
Both the recorded member coverage and native-page pins must agree with
the candidate. The check can run without the unrelated current Gateway
or reranker observations.

Set the variables to independently approved values for the same candidate.

```sh
raggedized serve --check-candidate --plan "$APPROVED_PLAN" \
  --plan-sha256 "$APPROVED_PLAN_SHA256" --snapshot-id "$CANDIDATE_SNAPSHOT_ID" \
  --generation "$EXPECTED_GENERATION"
```

Use exactly one action and each option once as separate words, in any
order. The plan path follows the checked absolute path grammar. The plan
digest is 64 lowercase hexadecimal characters. The snapshot ID is
`sha256:` followed by 64 lowercase hexadecimal characters. The expected
generation is canonical ASCII decimal from 1 through 9223372036854775807,
without a sign or leading zero. Standalone `serve --help` and `serve -h`
show usage.

The command uses one absolute monotonic deadline of at most 30 seconds
through final confirmation. It makes no writes and checks the named
candidate independently of any current selection. Fit establishes only
that the detached inputs agree. Readiness and authorization require their
own checks.

The command emits one compact, sorted ASCII JSON line with integer
`schema` 1, `scope` set to `candidate_only`, and one of these statuses.

| Status | Exit | Meaning |
| --- | --- | --- |
| `candidate_fits` | 0 | The check returned exact `True` and confirmed timely, clean completion. |
| `candidate_check_failed` | 2 | Arguments or the fit check were refused. |
| `cleanup_unconfirmed` | 3 | Cleanup could not be confirmed. Treat the outcome as pending. |

Keep protected inputs and any operational details private. Investigate a
failure against the exact approved plan, candidate pins and owner records.
For unconfirmed cleanup in a retained Python process, call
`private_candidate_cli.retry_candidate_cleanup()` in that same process
when it is quiescent. This attempts only pending cleanup. It does not
rerun the fit check or turn a pending result into approval. After an
interruption or when the original process is unavailable, reconcile
resource custody manually before invoking a new check. The command does
not retry automatically.
