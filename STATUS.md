# Project status

**Development in progress.** The current focus is private text serving
and reviewed visual serving (objective 014). This summary describes the
software covered by these guides.
[Readiness](docs/READINESS.md) defines the evidence needed for later stages.

## Available for evaluation

| Area | What to inspect |
| --- | --- |
| Local setup | The [quickstart](QUICKSTART.md) checks configuration and lists qualification prerequisites offline. |
| Document preparation | [Private Python interfaces](docs/parallel/document-preparation.md) connect approved originals, native text or fully native PDF pages, annotation, enriched batches and startup inventory. |
| Retrieval and answers | The [loopback API](docs/api.md) supports authenticated search, answer outcomes and retained source views. The checked text mode is `contextual_hybrid_reranked`. |
| Citation review | [Text and PDF examples](docs/parallel/text-demo.md) reopen original excerpts. Optional [page discovery](docs/api.md#follow-a-citation-to-an-approved-page) needs an approved inventory and a separate authorized read. |
| Serving checks | Shell [plan inspection](docs/parallel/serve-plan-inspection.md) and [count comparisons](docs/parallel/count-reference.md) are offline. The [Python launcher](docs/parallel/serving-plan-run.md) owns the run. The [supervised CLI entry](docs/parallel/serving-plan-run.md#run-through-the-supervised-cli-entry) requires an approved launch context from a trusted Python caller. |
| Reviewed visuals | The private [visual listener](docs/parallel/visual-serving.md) can return a [reviewed scan answer](docs/parallel/reviewed-scan-answers.md). The supervisor can opt into `reviewed_scan_lexical` for [lexical search over reviewed pages](docs/parallel/visual-serving.md#reviewed-visual-search-contract). |
| Office conversion | [Approved Office conversion](docs/parallel/external-tool-requirements.md#convert-one-reviewed-file-with-the-installed-command) stages a provisional PDF for private review before separate ingestion approval. |

## Evidence still needed

- **Live qualification.** Synthetic tests, dependency imports and toy runs
  leave actual Gateway behavior, model parity, latency, memory and shared
  GPU capacity unqualified. See the [qualification protocol](docs/benchmarks/qualification-protocol.md).
- **Quality.** Citation checks establish a link to retained evidence.
  Factual support, bilingual quality and retrieval improvements need
  [held-out evaluation](docs/evaluation.md). No baseline result is claimed here.
- **Visual coverage.** Native PDF examples exercise text extraction.
  Reviewed scans require explicitly approved pages. Scan answer quality,
  visual search relevance and Office conversion fidelity still need
  evaluation.
- **Release.** License and source rights review, independent coverage review
  and applicable [human decisions](CRITICAL.md) remain separate requirements.

## Earlier records

The [status archive through 009-av](docs/history/status-through-009-av.md)
preserves the earlier file verbatim. Its dates, open work and “current”
labels describe those rounds. For later work see the [implementation reports](oap/reports/)
and [requirement coverage](oap/COMPLETENESS.md).
