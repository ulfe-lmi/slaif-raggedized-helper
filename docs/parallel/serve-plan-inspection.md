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

Invalid inspection arguments, unsuccessful reads or validation, deadline expiry, and
ordinary inspection errors exit 2 with the same fixed JSON line.

```json
{"schema":1,"status":"plan_check_failed","scope":"plan_only"}
```

Help exits 0 with usage text. It lists both entry forms and distinguishes
offline inspection from a trusted supervisor's in-memory launch context.

```text
usage: raggedized serve --check-plan --plan PATH --plan-sha256 HEX
       raggedized serve --run-plan --plan PATH --plan-sha256 HEX
       raggedized serve [-h | --help]

Inspect a pinned serving plan offline (plan only).
Run only under a trusted supervisor with an approved in-memory launch context.
Supply each option once. PATH is absolute and HEX is lowercase SHA-256.
```

An installed shell invocation of `--run-plan` with no context exits 2 and
writes this separate fixed line to standard output.

```json
{"schema":1,"status":"refused","scope":"plan_run"}
```

For a launch with independently approved local Python bindings, see the
[supervised CLI entry](serving-plan-run.md#run-through-the-supervised-cli-entry).
The inspection result covers the plan file only. It supplies neither launch
approval nor proof of runtime readiness.
