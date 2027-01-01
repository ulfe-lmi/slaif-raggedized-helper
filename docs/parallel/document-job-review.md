# Review document jobs offline

Use a build with `raggedized chunk targets` and `raggedized document review`.
Start with an approved original revision and its verified bundle. Use
[chunk targets](../ingestion-operator.md#list-chunk-targets-in-a-verified-bundle)
to find the exact bundle and chunk pairs, following `next_offset` as needed.
Listing provides private IDs. Obtain access approval for the selected pairs
under current grants and restrictions before review.

## Build the selection

Set `ORIGINAL_STORE` and `DERIVED_STORE` to the absolute protected store
paths, `BUNDLE_ID` to the bare bundle digest, and `REVISION_ID` to the
approved revision ID. Set `REVIEW_VALUES` to the absolute path of a protected
JSON object containing these approved values.

- `authority_path` is the absolute approved authority file path and
  `authority_sha256` is its independently supplied bare lowercase SHA-256.
- `model` has exactly `name`, `adapter`, `revision` and
  `declared_capabilities`. Use the approved name, `"gateway-responses"`,
  the approved revision string or `null`, and the approved capability
  string array including `"json_mode"`.
- `sampling` has exactly `temperature` (number), `top_p` (number or
  `null`) and `max_output_tokens` (integer). `output_reserve` is the
  separately selected positive integer reserve.
- `native_page_sha256` is `null` for structured text, or the separately
  approved bare lowercase SHA-256 from
  [chunk verify-pdf](../ingestion-operator.md#verify-a-native-pdf-bundle) for
  the same complete native PDF bundle.
- `targets` is an ordered array of 1–128 objects, each with exactly
  `chunk_id` (the listed ID with its `sha256:` prefix), `journal_root`
  (absolute path), `journal_device` and `journal_inode` (integers). Use the
  provided device and inode pair for each independently provisioned private
  journal. Keep the original, derived and journal roots disjoint.

This example checks the approved targets against one listing page. Set
`CHUNK_OFFSET` if needed. For a selection spanning several pages, check
membership against all relevant pages of the same bundle.

```sh
set -eu
umask 077
REVIEW_DIR=$(mktemp -d)
raggedized chunk targets --original-store "$ORIGINAL_STORE" \
  --derived-store "$DERIVED_STORE" --bundle "$BUNDLE_ID" \
  --offset "${CHUNK_OFFSET:-0}" --limit 128 > "$REVIEW_DIR/targets.json"

python3 -I - "$REVIEW_DIR" "$REVIEW_VALUES" "$ORIGINAL_STORE" \
  "$DERIVED_STORE" "$BUNDLE_ID" "$REVISION_ID" <<'PY'
import json
from pathlib import Path
import sys

directory, values_path, original, derived, bundle, revision = sys.argv[1:]
directory = Path(directory)
listed = json.loads((directory / "targets.json").read_bytes())
values = json.loads(Path(values_path).read_bytes())
assert set(values) == {
    "authority_path", "authority_sha256", "model", "sampling",
    "output_reserve", "native_page_sha256", "targets",
}
assert set(values["model"]) == {"name", "adapter", "revision", "declared_capabilities"}
assert set(values["sampling"]) == {"temperature", "top_p", "max_output_tokens"}
assert listed["bundle_id"] == bundle and listed["revision_id"] == revision
assert 1 <= len(values["targets"]) <= 128
for target in values["targets"]:
    assert set(target) == {"chunk_id", "journal_root", "journal_device", "journal_inode"}
    assert target["chunk_id"] in listed["chunk_ids"]

selection = dict(schema=1, original_root=original, derived_root=derived,
                 bundle_id=bundle, **values)
raw = json.dumps(selection, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                 allow_nan=False).encode("utf-8") + b"\n"
assert len(raw) <= 1024 * 1024
with (directory / "selection.json").open("xb") as output:
    output.write(raw)
PY
```

## Verify the pin and review

Have the exact `selection.json` bytes approved independently. Set
`INPUT_SHA256_PIN` to the absolute path of the separately supplied pin file.
It contains one bare lowercase SHA-256, with an optional final LF. Use the
same private `REVIEW_DIR` from the first step. The input digest binds all
selection paths, identities and configuration.

```sh
set -eu
umask 077
input_sha256=$(python3 -I - "$REVIEW_DIR/selection.json" "$INPUT_SHA256_PIN" <<'PY'
from hashlib import sha256
from pathlib import Path
import re
import sys

raw = Path(sys.argv[1]).read_bytes()
pin = Path(sys.argv[2]).read_bytes()
if not re.fullmatch(rb"[0-9a-f]{64}\n?", pin) or sha256(raw).hexdigest() != pin[:64].decode():
    raise SystemExit("Selection disagrees with the approved pin")
print(pin[:64].decode())
PY
)
(set -C; raggedized document review --input "$REVIEW_DIR/selection.json" \
  --input-sha256 "$input_sha256" > "$REVIEW_DIR/review.json")

python3 -I - "$REVIEW_DIR" "$input_sha256" <<'PY'
from hashlib import sha256
import json
from pathlib import Path
import sys

directory = Path(sys.argv[1])
raw_input = (directory / "selection.json").read_bytes()
assert sha256(raw_input).hexdigest() == sys.argv[2]
selection = json.loads(raw_input)
raw = (directory / "review.json").read_bytes()
review = json.loads(raw)
assert raw == json.dumps(review, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=True, allow_nan=False).encode("ascii") + b"\n"
assert set(review) == {
    "schema", "status", "input_sha256", "bundle_id", "authority_sha256",
    "native_page_sha256", "jobs",
}
assert type(review["schema"]) is int and review["schema"] == 1
assert review["status"] == "reviewed" and review["input_sha256"] == sys.argv[2]
for key in ("bundle_id", "authority_sha256", "native_page_sha256"):
    assert review[key] == selection[key]
for job, target in zip(review["jobs"], selection["targets"], strict=True):
    assert set(job) == {"chunk_id", "job_id", "plan_sha256", "plan",
                        "journal_device", "journal_inode"}
    for key in ("chunk_id", "journal_device", "journal_inode"):
        assert job[key] == target[key]
    assert isinstance(job["job_id"], str) and job["job_id"]
    assert sha256(job["plan"].encode("utf-8")).hexdigest() == job["plan_sha256"]
PY
```

The command takes each option exactly once, in either order. It reads a
UTF-8 selection of at most 1 MiB under one cooperative 30-second monotonic
deadline. Review also caps the total at 8,388,608 plan bytes and 33,554,432
original block characters, counting the parent for each selected row.
Exit 0 returns one compact sorted ASCII JSON line with a final LF.
The jobs are in requested order and each `plan` string contains the exact
UTF-8 plan bytes. Ordinary refusal or malformed input exits 2 with only
`{"schema":1,"status":"review_refused"}` and a final LF. Stop on failure.
There is no automatic retry. `--help` or `-h` alone at either command level
shows offline help.

Keep the selection, listing and review result private. The result contains
plans and identifiers for human review. Review issues no approval, runs
no models and publishes nothing. A subsequent operation needs separate
approval of the exact reviewed job and its authority and journal pins,
plus independent deployed request-count evidence for the configured route.
Follow the [document preparation guide](document-preparation.md) for that
handoff. The generic `contextualize` workflow remains available for its
existing use.
