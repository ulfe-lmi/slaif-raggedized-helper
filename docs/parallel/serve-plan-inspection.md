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
