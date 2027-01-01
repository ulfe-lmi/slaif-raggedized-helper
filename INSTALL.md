# Installation

## Local development and evaluation

Use Python 3.12 or later and `uv`. The [development default](.python-version)
is Python 3.14. Product CI covers 3.12 and 3.14. From a checkout run

```sh
uv sync --locked
uv run raggedized --version
uv run raggedized --help
```

The [package](pyproject.toml) installs a console entry point in the project
environment. The [lockfile](uv.lock) pins its dependencies. Use a dedicated
checkout and environment, since syncing reconciles the environment to the
lock. Repeat the sync after updating your checkout. The commands exit on
completion and start no persistent service.

The [quickstart](QUICKSTART.md) checks the installation using placeholder
model manifests. The example Gateway host is deliberately invalid. Keep
real configuration, access material, private stores and plans outside Git.

## Development test backends

Choose the smallest setup for your task. The [CI workflow](.github/workflows/oap.yml)
contains the exact preparation commands and environment bindings. Use its
Linux isolation prerequisites and private test directories for worker tests.

| Task | Additional setup |
| --- | --- |
| Inspect CLI help, gates or example configuration | None after sync |
| Run the text demo | Native tokenizer and CPU-v2 and reranker test fixtures per the [demo guide](docs/parallel/text-demo.md) |
| Run the PDF cases | Also provision the isolated PDF backend and its runtime and package paths |
| Run full product suites | Follow all product setup steps in [CI](docs/CI.md), including the worker fixtures, before the [test commands](docs/README.md#development-checks) |
| Qualify Office conversion | Follow the [system setup and verification guide](docs/parallel/external-tool-requirements.md#office-import-profile). DOCX requires Writer, PPTX Impress and XLSX system-wide LibreOffice Calc. Check each format separately. |

The fixtures exercise software behavior with synthetic inputs. They do
not provision a serving model or establish permission to use a corpus.

## Private serving prerequisites

1. Prepare approved originals and derived stores under operator control.
   Preserve revision metadata and access labels. See the [source contract](docs/parallel/source-admission-api.md)
   and [document preparation guide](docs/parallel/document-preparation.md).
2. Select an immutable snapshot, current access policy, compatible CPU
   encoder, separately managed reranker and approved Gateway route. Review
   the [runtime constraints](docs/RUNTIME-CONSTRAINTS.md) and [security requirements](SECURITY.md).
3. Inspect the plan offline using the approved absolute path and an
   independently approved lowercase SHA-256 digest of its exact bytes.

```text
raggedized serve --check-plan --plan PATH --plan-sha256 HEX
```

A successful [inspection](docs/parallel/serve-plan-inspection.md) reports
`plan_checked` with scope `plan_only`. It validates references as fields
without opening their targets or binding a socket.

For the private loopback service, the [checked Python entry point](docs/parallel/serving-plan-run.md)
requires approved token counters and a startup deadline. Keep the same run
owner through shutdown and cleanup. Page inventory is optional and absent
by default. See the [API contract](docs/api.md) for readiness and access.
Live qualification and production deployment remain subject to the
[readiness criteria](docs/READINESS.md).
