# Continuous integration

The [CI workflow](../.github/workflows/oap.yml) runs on pull requests
targeting `main`, pushes to `main` and manual dispatch, without path filters.
For a quick local check, start with [Contributing](../CONTRIBUTING.md#focused-checks).

| Job | Python | Timeout per job | Coverage |
| --- | --- | --- | --- |
| OAP tests | 3.12, 3.13, 3.14 | 10 minutes | Scaffold tests and repository governance |
| Product tests | 3.12, 3.14 | 180 minutes | Worker fixtures, lint, unit and integration suites, OAP checks and CLI |

Both matrices disable fail-fast. The concurrency group
`ci-<workflow>-<ref>` cancels superseded runs. Each job uses GitHub-hosted
`ubuntu-latest`, read-only `contents` permission and checkout with
`persist-credentials: false`. No project secrets are required. The workflow
pins [actions/checkout v7.0.1](https://github.com/actions/checkout/tree/3d3c42e5aac5ba805825da76410c181273ba90b1)
and [actions/setup-python v7.1.0](https://github.com/actions/setup-python/tree/6d4fd22b20465ccc0f7354476588e8df7c9ca0e0)
by full commit SHA.

## OAP checks

Each scaffold job checks for Git and `ssh-keygen` before the signature
tests. The suite uses deterministic synthetic fixtures, including simulated
remote and terminal interactions. It works in clean and active checkouts
without product dependencies or running services.

```sh
python3 -m compileall -q oap tests
python3 -m unittest discover -s tests/oap -v
python3 oap/bin/check_state.py --repo-root .
```

## Product setup

Provisioning uses network access. Each disposable runner selects its matrix
Python in `.python-version`, installs `uv==0.12.5` and runs
`uv sync --locked --no-progress`. Keep the committed development default
when running [local checks](README.md#development-checks).

Both product matrix legs also provision a standalone Linux x86-64 CPython
3.12 worker runtime. They install Bubblewrap, verify `/usr/bin/prlimit`, exercise user,
PID, network, IPC and UTS namespaces, and ensure the `/usr/lib64` bind
target exists. The native worker also uses `/usr/bin/timeout`.

The [setup helpers](../tests/support/) build fresh private fixtures from
hash-pinned packages. The workflow records literal paths in `GITHUB_ENV`.

| Fixture | Bindings | Purpose |
| --- | --- | --- |
| PDF | `PDF_TEST_RUNTIME`, `PDF_TEST_PACKAGES` | Isolated native PDF extraction |
| Tokenizer | `SLAIF_NATIVE_TEST_ROOT`, `SLAIF_NATIVE_TEST_PYTHON`, `SLAIF_NATIVE_TEST_PACKAGES` | Tokenizers 0.21.4 engine |
| Legacy CPU | `SLAIF_CPU_WORKER_TEST_ROOT`, `SLAIF_CPU_WORKER_TEST_PACKAGES` | Six wheels and 22 metadata-only distributions |
| CPU-v2 | `SLAIF_CPU_V2_TEST_ROOT`, `SLAIF_CPU_V2_TEST_PACKAGES` | Six wheels and 32 metadata-only distributions |
| GPU | `SLAIF_GPU_TEST_ROOT`, `SLAIF_GPU_TEST_PACKAGES` | Six wheels and 51 metadata-only distributions |

Missing required prerequisites fail setup. The synthetic worker fixtures
exercise package and process contracts without model weights, CUDA or
neural inference. Follow the workflow for exact paths and ordering before
attempting the [serving demos](parallel/text-demo.md).

## Product checks

1. Run `uv run ruff check src tests/unit tests/integration` and
   `python -m compileall -q oap tests`. Product lint excludes the OAP scaffold.
2. Run the [unit supervisor](../oap/bin/ci_unit_diagnostics.py) with
   `OPENBLAS_NUM_THREADS=1` and
   `PYTHONUNBUFFERED=1 /usr/bin/time -v python3 oap/bin/ci_unit_diagnostics.py`.
   It invokes `.venv/bin/pytest` directly for two sequential groups of
   [ordered unit files](../oap/bin/ci_unit_partition.py). Group B starts
   at `test_owned_gpu_worker.py`. The groups share a **180-second** dispatch
   and observation budget. An unsuccessful or unverified group A stops
   group B. Empty pytest collection exits 5.
3. Run [supervised integration](#supervised-integration). Owned loopback tests exercise
   [Gateway and native HTTP/SSE adapters](generator-contract.md), repeated
   probes and [finite qualification trials](benchmarks/qualification-protocol.md)
   with strict specs, shared transport budgets and deterministic mock data.
   See [TESTING.md](../TESTING.md) T06–T08 for the original coverage.
4. Repeat the OAP suite and governance check, then run
   `uv run raggedized --help` and
   `uv run raggedized doctor --config config/examples/example-config.json`.
   CI requires **exit 1** from doctor and checks JSON for `status: issues`,
   `config: valid`, `readiness: not_ready` and `MODEL_UNQUALIFIED`.

### Supervised integration

The hosted step uses the [integration supervisor](../tests/support/ci_integration.py)
and its [pytest worker](../tests/support/ci_integration_worker.py). It runs
the same cache-bound invocation shown under [Local parity](#local-parity).

The supervisor collects the full suite first. Two concurrent workers then
independently collect that suite and each runs one whole-file group.
Distinct file paths are sorted lexicographically. Files at even zero-based
indices go to group `0` and files at odd indices go to group `1`. Both
groups preserve the original collection order. A selected item must pass
setup, call and teardown exactly once in order. Collection errors, skips,
expected failures and unexpected passes fail the check. The supervisor
matches both full ordered inventories to the collector and both ordered,
nonempty passed lists to their assigned groups. Together the groups must
cover the canonical collection exactly once.

The product job's **180-minute** hosted allowance includes setup and all
checks. Successful integration requires collection, execution, verification
and scratch cleanup within the supervisor's **5,400-second** monotonic
limit. Failure handling can continue past that deadline. It allows a
one-second group stop window followed by up to two seconds for final
settlement, with a diagnostic if settlement fails. Workers inherit the
installed environment and prepared fixture bindings. Each worker has a
private `HOME`, `XDG_CACHE_HOME`, temporary directory, pytest base and
receipt path. For this invocation, inherited `UV_CACHE_DIR` points to the
prepared uv artifact cache used by the offline wheel cases. The worker
disables pytest's cache provider and the supervisor disables bytecode
writes. Unset `PYTEST_ADDOPTS`, `PYTEST_PLUGINS` and
`PYTEST_DISABLE_PLUGIN_AUTOLOAD`. Nonempty values fail before launch.

Receipts are private regular UTF-8 JSON files, limited to **128 MiB each**.
The parent validates unique keys, role and both ID lists. It retains
original node IDs in full and settles its owned worker groups on failure.
Diagnostics display at most **4 KiB of log input per role** as escaped
tails. After verification and cleanup, stdout gives three lines of the
form `ci-integration-v1 role=ROLE count=N sha256=HEX` in order
`collect`, `0`, `1`. The collector reports the full inventory. Each group
reports its verified passed list. Each digest hashes the ordered UTF-8
IDs with an LF after each ID. The final line is
`ci-integration-v1 status=OK`.

#### Local parity

Use a checkout with both scripts and the matching workflow. From the
repository root, use the locked environment and the isolated fixture setup
above. Run the integration step in a shell that stops on errors.

```sh
set -e
uv_cache_dir=$(uv cache dir)
test -d "$uv_cache_dir"
UV_CACHE_DIR="$uv_cache_dir" uv run python -B tests/support/ci_integration.py
```

The [local suite commands](README.md#development-checks) run pytest directly
for focused checks. A direct invocation omits CI grouping, resource
observation and cleanup verification. Use hosted results for the exact
composed revision to assess the hosted job.

## Results and gates

Use the repository Actions tab, `gh run list` or `gh pr checks`. Check the
exact revision. An implementation report records observed results, and
strategy separately checks the final report commit. Missing, skipped,
pending or cancelled checks do not establish success. CI leaves live
Gateway, model and hardware qualification **NOT RUN**. See the
[verification contract](../TESTING.md) T03–T04 and [readiness gates](READINESS.md).

Historically, objective 000-a introduced scaffold CI. Objective 002-a
added a 30-minute foundation job with a single `uv run pytest tests/unit -q`
invocation. Objectives 003 and 004 added transport, probe and trial coverage.
