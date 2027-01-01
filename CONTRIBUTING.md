# Contributing

Keep each pull request focused on one change. Start with the relevant
[architecture](ARCHITECTURE.md), [security requirements](SECURITY.md) and
[verification contract](TESTING.md). Use a separate branch from current
`main` and an isolated checkout with synthetic data.

## Development environment

Use Git, Python 3.12+ and `uv`. From the repository root, install the locked
development environment and check the console entry point.

```sh
uv sync --locked
uv run raggedized --help
```

Setup may download packages. The following focused checks require no
model, GPU, private documents or running service.

## Focused checks

For documentation, follow any changed links, verify examples against the
current CLI and check whitespace before committing.

```sh
git diff --check
git diff --cached --check
```

For code, lint the product and run tests for the affected behavior.
This small example checks the [quickstart](QUICKSTART.md) configuration
using only the locked environment.

```sh
uv run ruff check src tests/unit tests/integration
uv run pytest tests/unit/test_cli_doctor.py::test_doctor_example_reports_honest_unqualified_issues -q
```

The test passes when `doctor` reports valid configuration and unqualified
models with exit 1. Add coverage for successful and refused inputs when
changing behavior. For worker, PDF, tokenizer and loopback tests, review
the [test backends](INSTALL.md#development-test-backends) and
[CI setup](docs/CI.md) before running a full suite.

## Pull requests

- Explain the problem, scope and impact on operators or API clients.
  Update the [documentation](docs/README.md) and tests alongside behavior.
- Record commands and results. Distinguish failures, skipped checks and
  checks you did not run. Identify simulated components and any remaining
  live qualification needs.
- Explain dependency changes and review pins, licenses and notices.
  Keep private data, access material and diagnostic content out of commits,
  issues and screenshots. Report security issues [privately](SECURITY.md).

Agents follow the [role instructions](AGENTS.md) and [OAP workflow](docs/OAP-RUNBOOK.md).
