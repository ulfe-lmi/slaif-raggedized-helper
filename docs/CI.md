# CI — OAP scaffold plus product foundation job

Objective 000-a established the OAP scaffold coverage; objective 002-a adds a minimal
separate product job. The product job is not hardware or model verification: it runs the
locked lightweight environment, the real product tests (synthetic fixtures only) and the
OAP scaffold checks from a clean checkout. Hardware/model evidence gates remain absent
until their ordered implementation (see TESTING.md T03/T04).

## Definition

- File: `.github/workflows/oap.yml`; workflow name: `CI`.
- Runner: `ubuntu-latest` (GitHub-hosted only; no self-hosted runners, no secrets).
- Permissions: `contents: read` only; checkout runs with `persist-credentials: false`.
- Actions pinned by immutable commit SHA (tags verified by strategy with gh):
  - actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 (v7.0.1)
  - actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 (v7.1.0)
- Triggers: pull_request targeting main, push to main, workflow_dispatch. No path filters.
- Concurrency group `ci-<workflow>-<ref>` with cancel-in-progress for obsolete runs.
- Job `OAP tests (Python <version>)` per Python 3.12, 3.13, 3.14 (fail-fast false),
  10-minute per-job timeout.
- Job `Product tests (Python <version>)` per Python 3.12, 3.14 (fail-fast false),
  90-minute per-job timeout, including setup and all test steps.

## Steps per job

1. Check required local tools with `command -v` (git, ssh-keygen) so the DHA signature
   tests cannot silently skip; ssh-keygen behavior itself is exercised by the suite.
2. Python syntax check: `python -m compileall -q oap tests`.
3. OAP test suite: `python -m unittest discover -s tests/oap -v`.
4. Governance check: `python oap/bin/check_state.py --repo-root "$GITHUB_WORKSPACE"`.

No product requirements are installed; tests use synthetic fixtures only (no keys, network
services, GPU, tmux or model downloads). The fixture transcript is seeded deterministically,
so the suite passes from an active checkout as well as a clean clone.

## Product job steps

1. Check out with `persist-credentials: false`, select the matrix Python, install
   `uv==0.12.5` and create the lightweight environment with `uv sync --locked --no-progress`.
2. Provision the required isolated PDF and native tokenizer backends and synthetic
   CPU, CPU-v2 and GPU worker fixtures. The [workflow](../.github/workflows/oap.yml)
   specifies the isolation smoke, standalone CPython 3.12 worker, hash-verified
   assets and environment bindings. The locked lightweight environment requires
   these fixtures for the product tests. See [TESTING.md](../TESTING.md) for the fixture
   contracts. Missing or incompatible fixture setup fails the job.
3. Run product Ruff and the Python syntax check.
4. Run unit diagnostics with `OPENBLAS_NUM_THREADS=1` and
   `PYTHONUNBUFFERED=1 /usr/bin/time -v python3 oap/bin/ci_unit_diagnostics.py`.
   The [diagnostics supervisor](../oap/bin/ci_unit_diagnostics.py) preserves the
   installed pytest command's status, including exit 5 for empty discovery, and
   runs both unit partition groups.
5. Resolve and verify the prepared uv artifact cache, then run the integration
   supervisor with `UV_CACHE_DIR` set for that invocation as shown under Local parity.
6. Run the OAP test suite and governance check, then offline console help and the
   doctor example. The doctor step checks exit 1, `config: valid`,
   `readiness: not_ready` and the `MODEL_UNQUALIFIED` issue.

### Supervised integration trial

A collector subprocess runs first. Both execution subprocesses then perform full
pytest discovery and select disjoint files by parity of the zero-based index in the
sorted file paths. Each group preserves the original item order. The worker checks
that each selected case completes its setup, call and teardown in order, and refuses
skips, expected failures and unexpected passes. The supervisor compares both full
ordered inventories with the collector's and each passed list with its assigned
group. These comparisons require an exact disjoint union of the original collection.

One 5,400-second monotonic limit covers collection and execution within the
90-minute product job. Each subprocess receives a fresh private `HOME`,
`XDG_CACHE_HOME` and temporary space and inherits the prepared fixture bindings.
The invocation-specific `UV_CACHE_DIR` keeps the prepared uv artifact cache
visible to the offline wheel builds within that isolation. The supervisor refuses nonempty
`PYTEST_ADDOPTS`, `PYTEST_PLUGINS` and `PYTEST_DISABLE_PLUGIN_AUTOLOAD`. Receipts
are limited to 128 MiB apiece and failure diagnostics include up to 4 KiB of log
tail per role. Only after verification does stdout contain three
`ci-integration-v1` frames in role order `collect`, `0`, `1`. Each gives a
count and SHA-256 of the UTF-8 node IDs with an LF after each ID. The final line
is `ci-integration-v1 status=OK`.

A full hosted rehearsal of the combined trial remains required.

## Local parity

Use a checkout containing both reviewed integration scripts, with the locked
environment and required isolated fixtures provisioned as in the
[workflow](../.github/workflows/oap.yml). From the repository root, with the
pytest overrides above unset, run the following in a shell that stops on errors
(CI uses Bash with `-e`):

```sh
python3 -m unittest discover -s tests/oap -v
python3 oap/bin/check_state.py --repo-root .
uv sync --locked --no-progress
uv run ruff check src tests/unit tests/integration
OPENBLAS_NUM_THREADS=1 PYTHONUNBUFFERED=1 /usr/bin/time -v python3 oap/bin/ci_unit_diagnostics.py
uv_cache_dir=$(uv cache dir)
test -d "$uv_cache_dir"
UV_CACHE_DIR="$uv_cache_dir" uv run python -B tests/support/ci_integration.py
uv run raggedized doctor --config config/examples/example-config.json
```

## Results and gates

Runs appear in the repository Actions tab (`gh run list`, `gh pr checks`). A green
implementation-head run is recorded in the round report; strategy separately observes the
final report-head run, so the report never certifies its own future checks. Zero passing
checks never means product verification has passed. The product job proves the foundation
package, its tests and the OAP checks install and run from a locked clean checkout; it does
not prove live model, hardware or gateway readiness. The integration suite includes
the objective 003-b transport and Gateway cases, 003-c/d protocol validation,
003-e native direct adapter, 003-h/i/j bounded probe composition and 004-a finite
qualification trial composition. These use owned loopback fixtures and synthetic
inputs. See T06–T08 in [TESTING.md](../TESTING.md), the
[generator contract](generator-contract.md) and the
[qualification protocol](benchmarks/qualification-protocol.md). Real target,
hardware and model qualification remains NOT RUN or pending.
