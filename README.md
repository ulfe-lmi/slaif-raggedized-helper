<div align="center">
  <a href="https://www.slaif.si">
    <img src="docs/assets/slaif-logo.svg" width="300" alt="SLAIF">
  </a>
</div>

# SLAIF Raggedized Helper

<div align="center">

[![CI](https://github.com/ulfe-lmi/slaif-raggedized-helper/actions/workflows/oap.yml/badge.svg?branch=main)](https://github.com/ulfe-lmi/slaif-raggedized-helper/actions/workflows/oap.yml)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

**A local documentation assistant for English and Slovenian, with citations you can open and check.**

</div>

When a procedure changes between releases, you need to know which manual
supports an answer. Raggedized Helper searches the document versions you
can read, asks Qwen through SLAIF API Gateway, and links the answer to
the exact passage in the retained original. You can also search directly
and inspect the sources yourself.

[Trace permission withdrawal before model dispatch, deletion limits and citation provenance](docs/security-traces.md)

## Get started

- **[Quickstart](QUICKSTART.md)** — check the bundled configuration without a
  model or GPU, then follow a scripted answer back to its source in the
  [local demo](docs/parallel/text-demo.md).
- **[Installation](INSTALL.md)** — set up the Python package, choose the
  development fixtures you need, and review prerequisites for private serving.

## How it works

```mermaid
flowchart LR
    O[Approved originals] --> C[Extract and chunk]
    C --> I[Build immutable snapshot]
    I --> S[Search permitted partitions]
    Q[Question and reader scope] --> S
    S --> R[Rerank passages]
    R --> E[Fit original evidence]
    E --> G[SLAIF API Gateway]
    G --> A[Check citations]
    A --> V[Answer and source links]
```

Offline preparation preserves exact source spans. Generated context helps
index a passage, while citations always refer to original material. Online,
the service checks access before scoring or sending passages to a model.
It combines keyword and vector matches, reranks candidates and fits evidence
to the answer budget. Opening a citation checks current access again.

The Gateway handles model routing, quota and usage accounting. A Gateway
failure never switches online generation to a direct model connection.

## What you can do

| Task | Available interface |
| --- | --- |
| Search by question | `POST /v1/search` returns ranked hits within the reader’s authorized scope. |
| Ask for an answer | `POST /v1/answer` returns a cited answer, a request for clarification or an insufficient-evidence result. |
| Verify a citation | Follow its `source_path` for the literal excerpt. An optional `image_path` opens an independently authorized page when provisioned. |
| Prepare documents | Import approved local files, inspect immutable revisions, build native text or PDF chunks and resume named annotation jobs. |
| Evaluate a change | Run a named evaluation against a pinned snapshot or inspect qualification requirements offline. |

See the [private API contract](docs/api.md) for authentication, request
fields, limits and failure responses.

## Project status

**In development.** The private HTTP interface runs on loopback through a
checked Python launcher. The shell can inspect a plan offline. A run
through `serve --run-plan` requires a trusted Python supervisor.
The demos simulate the Gateway, encoder and reranker. The native PDF
examples cover text extraction, and citation page access requires explicit
provisioning. A private visual listener supports reviewed scan answers and
opt-in lexical search over reviewed pages. Approved Office conversion
produces a provisional PDF for review.

The hardware target pairs CPU query embedding and search with Qwen Q6
at 32,768 tokens and an FP16 reranker sharing a V100. Long-context
preprocessing and exclusive GPU bulk embedding use separate offline modes.
Live model and hardware qualification, held-out quality, license review
and deployment approval remain separate [readiness gates](docs/READINESS.md).

## Task navigation

| If you want to… | Start here |
| --- | --- |
| Trace an answer to a manual | [Text and PDF demos](docs/parallel/text-demo.md) · [Evidence contract](docs/evidence-contract.md) |
| Prepare a corpus | [Source import](docs/parallel/source-cli-api.md) · [Document preparation](docs/parallel/document-preparation.md) · [Office prerequisites](docs/parallel/external-tool-requirements.md#office-import-profile) · [Convert Office files](docs/parallel/external-tool-requirements.md#convert-one-reviewed-file-with-the-installed-command) |
| Integrate a private client | [HTTP API](docs/api.md) · [Serving plan](docs/parallel/serving-plan-run.md) |
| Work with reviewed scans | [Review a scan answer](docs/parallel/reviewed-scan-answers.md) · [Serve a visual roster](docs/parallel/visual-serving.md) |
| Assess retrieval or model behavior | [Evaluation](docs/evaluation.md) · [Qualification protocol](docs/benchmarks/qualification-protocol.md) |
| Review the design and progress | [Architecture](ARCHITECTURE.md) · [Project status](STATUS.md) |
| Find a command or component | [Documentation index](docs/README.md) |

## Developers

Start with [Contributing](CONTRIBUTING.md) for focused checks and pull request guidance.

From the repository root with Python 3.12+ and `uv` installed, inspect the CLI.

```sh
uv sync --locked
uv run raggedized --help
uv run raggedized qualification gates
```

See [TESTING.md](TESTING.md) and [CI setup](docs/CI.md) for the isolated
test backends and verification commands. Report security issues privately
as described in [SECURITY.md](SECURITY.md). Keep private documents, queries,
answers and access material out of public reports.

## License and project

[Apache License 2.0](LICENSE). Retain the license and
[third-party notices](THIRD_PARTY_NOTICES). Models and source documents
require their own rights review.

[Slovenian AI Factory (SLAIF)](https://www.slaif.si) ·
[Development workflow](docs/OAP-RUNBOOK.md)
