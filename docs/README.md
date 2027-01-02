# SLAIF Raggedized Helper documentation

Start with the [project overview](../README.md), [quickstart](../QUICKSTART.md)
or [installation guide](../INSTALL.md). Check [project status](../STATUS.md)
for the current software boundary before interpreting earlier reports.

[Trace permission withdrawal before model dispatch, deletion limits and citation provenance](security-traces.md)

## Readers and client developers

- [Text and PDF walkthroughs](parallel/text-demo.md) — compare the answer
  with the literal excerpt returned by the local service.
- [Private HTTP routes](api.md#routes) — distinguish liveness from readiness
  and check required access for each operation.
- [Search and answer requests](api.md#search-and-answer-requests) and
  [outcomes](api.md#search-results-and-terminal-answers) — handle filters,
  clarification, insufficient evidence and missing usage.
- [Evidence contract](evidence-contract.md) and [approved page links](api.md#follow-a-citation-to-an-approved-page)
  — check citations against the original revision.
- [Reviewed scan answers](parallel/reviewed-scan-answers.md) explains how
  to inspect the reviewed line and its citation.
- [Visual serving](parallel/visual-serving.md) covers the supervised
  loopback listener and [opt-in lexical search](parallel/visual-serving.md#reviewed-visual-search-contract).

## Corpus operators

| Step | Guide |
| --- | --- |
| Approve and import local originals | [Source CLI](parallel/source-cli-api.md) · [Data model](data-model.md) |
| Extract blocks and build chunks | [Ingestion operator](ingestion-operator.md) · [Adapters and budgets](ingestion.md) · [External tools and Office checks](parallel/external-tool-requirements.md) |
| Prepare a serving batch | [Document preparation](parallel/document-preparation.md) · [Contextualization](contextualization.md) |
| Review index construction | [Embedding scope](embedding-software-boundary.md) · [Raw hybrid retrieval](retrieval.md) · [Contextual retrieval](benchmarks/contextual-retrieval.md) |
| Set document access | [Operator access guide](operator-access.md) |
| Check a plan and its counters | [Offline inspection](parallel/serve-plan-inspection.md) · [Count references](parallel/count-reference.md) |
| Start the private process | [Approved plan run](parallel/serving-plan-run.md) · [Operator prerequisites](api.md#operator-prerequisites-and-runtime-limits) · [Reranker](reranker.md) |

## Command reference

Use `uv run raggedized --help` or `uv run raggedized --version` from the
checkout. Replace uppercase placeholders with approved values. The table
shows required arguments. Use each command’s `--help` for options. The
[CLI entry point](../src/slaif_raggedized_helper/cli.py) delegates source,
chunk, Office conversion, parity and serving to separate parsers.
The standard shell entry supports offline serving inspection and refuses
a run. For a supervised run, a trusted Python caller replaces
`--check-plan` with `--run-plan` and supplies an approved
`ServingLaunchContext` through `cli.main(..., serve_context=...)`.

| After `raggedized` | Scope |
| --- | --- |
| `doctor --config FILE` | [Configuration and manifests](foundation.md), JSON output, exit 0 for OK, 1 for issues or 2 for usage. No inference, downloads or network. |
| `source import --root ROOT --store STORE --manifest FILE` | [Admit local originals](parallel/source-admission-api.md). |
| `source inspect --store STORE --revision REVISION` | Verify a stored revision. |
| `source prepare --root ROOT --input FILE` | [Prepare an approved manifest](parallel/source-cli-api.md#prepare-an-approved-source-manifest) by measuring size and SHA-256 for the named files. |
| `source rule --store STORE --revision REVISION` | [Read a document rule](parallel/source-cli-api.md#read-a-document-rule) for a verified revision in an existing private store at an absolute path. |
| `chunk --original-store ORIGINAL --derived-store DERIVED --revision REVISION --adapter ADAPTER --profile FILE` | Prepare a private bundle using `structured_text` or `pdf_extraction`. |
| `chunk inspect --original-store ORIGINAL --derived-store DERIVED --bundle ID` | Inspect a published bundle. |
| `chunk targets --original-store ORIGINAL --derived-store DERIVED --bundle ID` | [List chunk IDs](ingestion-operator.md#list-chunk-targets-in-a-verified-bundle) from a verified bundle. |
| `chunk verify-pdf --original-store ORIGINAL --derived-store DERIVED --bundle ID --profile FILE` | [Verify a native PDF bundle](ingestion-operator.md#verify-a-native-pdf-bundle) using the reviewed ingestion profile. |
| `office convert --input FILE --format FORMAT --source-sha256 HEX --launcher-sha256 HEX --binary-sha256 HEX --output PDF --approved` | [Convert an approved DOCX, PPTX or XLSX file](parallel/external-tool-requirements.md#convert-one-reviewed-file-with-the-installed-command) to a provisional PDF at a new path for review. |
| `contextualize --resume --declaration FILE --job ID --deadline-seconds SECONDS` | Reconcile one declared job. The default is `whole_parent`. Select the alternative with `--construction section_plus_references`. |
| `evaluate --declaration FILE --plan ID --snapshot DIGEST` | Run one named [evaluation](evaluation.md) against the expected snapshot. |
| `serve --check-plan --plan PATH --plan-sha256 HEX` | Inspect only the pinned plan file. |
| `serve --run-plan --plan PATH --plan-sha256 HEX` | [Run an approved plan under supervision](parallel/serving-plan-run.md#run-through-the-supervised-cli-entry) with the absolute plan path, its pin and the approved in-memory launch context. |
| `parity embedding --input FILE --output RESULT` | [Analyze supplied vectors](parallel/parity-cli-and-gates.md) offline. |
| `parity rerank --input FILE --output RESULT` | Analyze supplied reranker scores offline. |
| `resource diagnose` | Opt into bounded own-process observations. |
| `probe --config FILE --mode MODE --deadline-seconds SECONDS --max-dispatches COUNT --max-output-tokens-total TOKENS` | Explicit repeated-parent [generator probe](generator-contract.md) in `gateway` or `direct` mode. |
| `qualification gates` | Inspect qualification prerequisites. |
| `qualification plan --config FILE --spec SPEC` | Validate a trial specification offline. |
| `qualification run --config FILE --spec SPEC` | Explicitly execute one [finite trial](benchmarks/qualification-protocol.md). |

### Local source admission

Replace the uppercase placeholders and digest with approved local values.

```text
uv run raggedized source import --root ROOT --store STORE --manifest MANIFEST.json
uv run raggedized source inspect --store STORE --revision sha256:...
```

A version 1 manifest admits up to 128 approved files with explicit labels,
processing approval and separate redistribution rights. The private store
keeps immutable revisions. Inspection verifies a stored revision without
printing original bytes. Neither operation needs network or model access.
Exit 0 means complete and 1 indicates a typed failure.

### Qualification and telemetry

```text
uv run raggedized qualification gates
uv run raggedized qualification plan --config CONFIG.json --spec SPEC.json
uv run raggedized resource diagnose --duration-seconds 1 --samples 4
```

The first two commands project section 23.2 prerequisites and validate one
strict trial spec respectively. Both leave execution at `NOT_RUN` with no
model, HTTP or telemetry activity. The third explicitly samples the local
process. See [qualification testing](benchmarks/qualification-testing.md).

Import, help and doctor never dispatch a probe. Live probes and trials
require approved destinations and budgets. They use the configured Gateway
or an explicitly permitted private offline diagnostic destination. The
probe bounds access resolution, deadline, dispatches and output tokens.
For a deterministic owned mock trial, `qualification run` supports
`--synthetic`. See the [protocol](benchmarks/qualification-protocol.md)
for required inputs, budget accounting, quantiles and evidence classes.

| Exit | Probe and trial interpretation |
| --- | --- |
| 0 | Execution completed. Qualification is a separate decision. |
| 1 | Execution did not run or is incomplete. |
| 2 | Usage, configuration or admission failure before dispatch. |
| 3 | Evidence export failed after work returned. Use the actual spent-attempt ledger, which may show zero dispatches. The probe retains full evidence on stdout. |

## Development checks

See [Contributing](../CONTRIBUTING.md) for a focused test requiring only the locked environment.

With the [product test backends](../INSTALL.md#development-test-backends)
prepared, the product suites run with

```sh
uv run pytest tests/unit -q
uv run pytest tests/integration -q
```

The integration suite includes owned loopback HTTP/SSE, probe and trial
composition with synthetic inputs. [CI](CI.md) runs locked product tests,
lint and OAP checks on Python 3.12 and 3.14. The [workflow](../.github/workflows/oap.yml)
also runs scaffold checks on 3.12, 3.13 and 3.14. See the [verification contract](../TESTING.md)
for proof boundaries. CI supplies no live Gateway, model or hardware qualification.

Scaffold checks require Python 3 and standard POSIX tools. They start no
agents, model services, product jobs or orchestration objective.

```sh
python3 -m unittest discover -s tests/oap -v
python3 oap/bin/check_state.py --repo-root .
```

## Design, review and history

- [Architecture](../ARCHITECTURE.md) · [Source precedence](../SOURCE-MAP.md) ·
  [Original plan](../PLAN.md) · [Binding update](sources/IMPLEMENTATION-UPDATE-2026-11-01.md)
- [Work program](../oap/strategic-instructions/INITIAL-ROADMAP.md) ·
  [Requirement coverage](../oap/COMPLETENESS.md) · [Readiness](READINESS.md)
- [Security](../SECURITY.md) · [Decision policy](DECISION-POLICY.md) ·
  [Deferred human adjudication](../CRITICAL.md)
- [OAP runbook](OAP-RUNBOOK.md) · [Agent setup](AGENT-ROLE-SETUP.md) ·
  [Recovery](../oap/RECOVERY.md)
- [Implementation notes for objectives 002–008](history/implementation-notes.md) ·
  [Status archive through 009-av](history/status-through-009-av.md) ·
  [Component contracts](parallel/)

The [SLAIF logo](assets/slaif-logo.svg) comes from
`docs/assets/slaif-logo.svg` in `ulfe-lmi/slaif-asset-reservation`
at `622d4c21b8d4d43bcbda7f70f731c7dbfd64727a`. The only change removes four
trailing spaces from the blank fourth line.
