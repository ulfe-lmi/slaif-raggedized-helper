# Offline serving plan inspection

```text
raggedized serve --check-plan --plan PATH --plan-sha256 HEX
raggedized serve --help
```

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

Invalid arguments, unsuccessful reads or validation, deadline expiry, and
ordinary inspection errors exit 2 with the same fixed JSON line.

```json
{"schema":1,"status":"plan_check_failed","scope":"plan_only"}
```

Help exits 0 with usage text. The JSON is limited to the schema, status, and
scope shown above.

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
