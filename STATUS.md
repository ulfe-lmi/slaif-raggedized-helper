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

## Traceability

Measured 2027-01-02 at [b0c8b265](https://github.com/ulfe-lmi/slaif-raggedized-helper/commit/b0c8b26591d78d60ea617eb49a1a0c84ed5240c7) after #116. [Guarantees and tests](docs/security-traces.md) · [Data boundaries, limitations and process](docs/data-boundaries.md). Phase 0 changes Markdown only. Human auditability remains unverified.

### Size and behavior baseline

| Tracked Python | Files | Physical lines | Module-level functions | Identical AST groups | Functions in groups |
|---|---:|---:|---:|---:|---:|
| src | 347 | 139,312 | 2,279 | 69 | 186 |
| tests | 752 | 341,097 | 9,832 | 307 | 1,037 |

For each tree separately, enumerate tracked .py files with git ls-files. Count LF bytes plus a nonempty unterminated last line. Group direct module-body FunctionDef and AsyncFunctionDef nodes by ast.dump with include_attributes=False. Count groups of size two or more. Names, docstrings and decorators matter. Comments and global bindings are invisible. Methods and nested functions are excluded. The docs pass leaves these counts unchanged.

A targeted reading sample found **three functions spanning at least 200 lines** in nine modules. Measure end_lineno minus lineno plus one across all function nodes including nested bodies. This is a review aid for this sample only.

| Package module and function | Lines | Question for review |
|---|---:|---|
| private_scan_profile._stage_profile_answer, 195–575 | 381 | Which of 21 nested functions approves literal or layout support, and who holds the store? |
| private_online_answer_owner._execute, 291–618 | 328 | When does dispatch require a fresh policy check? |
| private_citation_source._open_historical_cited_original_source, 593–816 | 224 | Which historical bytes can still be released? |

The other six were private_online_query_authority, private_policy_pin_eligibility, private_evidence_generation, private_online_source_route, raw_snapshot_pin and model_clients/gateway.

[Hosted main run 53170057087](https://github.com/ulfe-lmi/slaif-raggedized-helper/actions/runs/53170057087) took 49m52s from creation to update on January 1 (17:02:01–17:51:53 UTC). Five successful jobs, each with 108 OAP cases. Each installed product wheel on Python 3.12 and 3.14 passed 5,933 unit and 7,933 integration cases. These are baseline results. No new hosted run for the local documentation pass.

One known historical timing-sensitive case in the reviewed window was test_answer_custody_keeps_one_pending_pair_and_the_existing_full_slot_priority in [answer store pair](tests/integration/test_private_online_serving_answer_store_pair.py#L1814). The #115 clock change addressed wall-time sensitivity under contention. No failure observed in the cited run. No repeated identical-environment sample for a flake rate.

### Maintenance tooling checkpoint

[PR #117](https://github.com/ulfe-lmi/slaif-raggedized-helper/pull/117) added 397 lines to one new OAP test file. At [3123bb24](https://github.com/ulfe-lmi/slaif-raggedized-helper/commit/3123bb24d5ea125bb8ed13339fecccdd01b8483d), tests total 753 Python files and 341,494 lines. All module-level function and duplicate counts above are unchanged. The application and product tests were unchanged. This tooling checkpoint is excluded from product trace comparisons.

All five jobs passed on the [implementation](https://github.com/ulfe-lmi/slaif-raggedized-helper/actions/runs/53252396629) (58m43s), [report](https://github.com/ulfe-lmi/slaif-raggedized-helper/actions/runs/53258583363) (58m31s) and [main](https://github.com/ulfe-lmi/slaif-raggedized-helper/actions/runs/53264615536) (68m16s). Each job ran 129 OAP tests. Both product inventories matched the baseline. A local run during edits saw a stale manifest and a disposable pipe fixture timeout. A stable local run passed all 129 cases. The timeout remains an observation without an established rate or cause.

### Fresh reader measurements

Start at README and trace whether reader permission withdrawal stops an indexed source reaching the answer model. Allow 12 minutes. Record first supported answer and confirmation against source and a named test. Each run used a different fresh agent with repository-only access. Times include tool latency.

| UTC on Jan 2 | First answer | Confirmed | Navigation obstacles |
|---|---:|---:|---|
| Baseline 04:50:46–04:51:31 | 29 s | 45 s | 6 |
| Phase 0 guide 04:55:39–04:56:03 | 14 s | 24 s | 0 unresolved |

Baseline obstacles, at baseline line numbers, were competing README routes (91, 96–97), API scoring and citation detours (docs/api.md 61, 133), reopening instead of dispatch (docs/evidence-contract.md 191–205), a later withdrawal test (test_private_online_answer_route.py 1381–1406), an optional check with a distant owner (private_evidence_generation.py 565, 666), and a filename-only withdrawal match (test_private_online_serving_dispatch_withdrawal.py 49). The second reader resolved the optional default via the guide and also checked test_private_evidence_dispatch_authority.py 296–299. Both readers found the same reader-only coverage gap. The 21-second difference is one paired observation across agents. Repeat before attributing the difference to the guide.

### Skeptical review

Use a 60-minute ceiling, a fresh agent and the four guarantees plus storage and tests. Draw five paths using random.Random(116).sample over sorted tracked src Python paths. The fixed panel is raw_snapshot_pin, qualification/analysis, private_online_route_admission, bundle_source_records and source_bound_text_support. Preserve a fixed panel for comparisons and rotate a separate sample in future passes. Record actual elapsed time. These simulations do not represent an hour of human inspection.

The baseline skim took 108 seconds and raised five ranked findings.

1. Dispatch is optional in the generic interface (private_evidence_generation 565, 634–676). The caller requirement is now documented in the [dispatch trace](docs/security-traces.md).
2. Repeated assurances obscure the order of observations (raw_snapshot_pin 804–832, 927–976 and private_online_route_admission 30–69, 232–306).
3. Five imported test modules obscure what the scripted overlap journey verifies (test_private_online_overlap_citation_journey 15–25, 313–427).
4. Distinct failures converge on fixed errors (bundle_source_records 54–167 and source_bound_text_support 82–374). Preserve public refusals and document the internal stages.
5. Missing terminal timing is called invalid in group counts and missing in stages (qualification/analysis 133–186, 204 and tests/unit/test_qualification.py 522–538). Preserve the measured classification.

The second skim took 102 seconds (04:56:58–04:58:40 UTC). It reported five items, including an incomplete STATUS link during editing. The completed document now has the anchor. Four substantive findings remained at sampling time.

| Rank | Location | Disposition |
|---|---|---|
| 1 | test_private_online_serving_published_source_journey 125–146 and test_private_online_answer_route 430–456 | The fixture supplies grants. The citation trace now explains the limit of this proof. |
| 2 | derived_store 609–613 and tests/unit/test_derived_store 387–406, 529–544 | Added evidence of readable manifests and residual staging files after refusal. |
| 3 | raw_snapshot_pin 323–375, 927–963, private_online_route_admission 260–341 and the two fixed-error paths above | The repeated contracts and collapsed internal stages remain difficult to inspect. |
| 4 | qualification/analysis 16–19, 59–66, 231–237 and qualification/contracts 209–214 | Invalid numeric values are rejected before aggregation. The missing-value test comment suggests wider coverage than it supplies. |

Raw counts were **5 → 5**. Grouping changed between reviewers, so the four substantive items do not establish a downward trend. Recheck the two guide corrections before marking them resolved. Track exception lifetime separately from reviewability.

### Architectural review queue

Order by risk to a named guarantee and difficulty of inspecting its evidence. Each row may require several individually gated PRs. Avoid shared code where runtime bindings or exception contracts differ.

| Priority | Evidence and scope | Required separation |
|---|---|---|
| 1 | Authorization before dispatch. M002 showed that a reader-only publication change stops dispatch on an existing admission. Evaluate grants on fresh requests separately. M003 shares [policy reconstruction and grant checks](docs/security-traces.md#which-grants-count-for-an-existing-admission). | Keep module-specific refusal, clocks, operations, pin membership, borrowing, enrichment and recheck lifetimes. Shorten repeated route prose separately. |
| 2 | Reviewed citations. Split private_scan_profile at its existing support checks (452–523). Two pairs of support_matches and final_approval closures obscure review. | Literal and layout proof differ. Borrowed approval uses the open store (547–550). Owned approval follows release (562–569). |
| 3 | Approval documentation. private_scan_selection_profile 37–39 says a slot is pending although private_scan_profile 78 and private_scan_plan 67 declare it. | Preserve class-level presence detection, access failures, callable identity and launch rechecks. Remove a shim only with equivalence evidence. |
| 4 | Durable reads. Exact line comparison with difflib.SequenceMatcher and autojunk=False finds 53 matching lines including whitespace at jobs 1012 and embedding_job_journal 440. | Review the 524,288-byte read cap first. Keep validation, thread ownership, revision conflicts, pending cleanup and interruption precedence local. |
| 5 | Test readability. Exact groups include _render_selection (29), _write_private (28), encode_principal (22) and encode_policy (15 and 6). Start with one fixture family. | Preserve independent framing in test_private_citation_source 205–254 and fixed expected bytes. No production serializers in test builders. |
| 6 | Explain diagnostic stage boundaries and qualification labels in separate changes if still confusing. | No new telemetry, altered errors or changed counts. |

Cross-copy erasure, exception retention, fresh-request grant evaluation and real-hardware evaluation require separate evidence. Never fold a behavior change into this queue. Stop after two successive passes without improvement in both trace time and defect count.


### M001 merged checkpoint and dispatch review

[PR #118](https://github.com/ulfe-lmi/slaif-raggedized-helper/pull/118) changed guides and OAP records only. Size and AST counts match #117. All five jobs passed on the [implementation](https://github.com/ulfe-lmi/slaif-raggedized-helper/actions/runs/53271894327), [report](https://github.com/ulfe-lmi/slaif-raggedized-helper/actions/runs/53278243610) and [main](https://github.com/ulfe-lmi/slaif-raggedized-helper/actions/runs/53286482994). Main took 66m03s with unchanged inventories. No new failure observed.

At fb1c952f the fresh dispatch trace took 13 seconds to first answer and 23 seconds to confirmation (10:46:06–10:46:29 UTC). No dead ends. The reader reconciled the optional generic callback, the provider adapter at private_evidence_answer 87–105 and the older baseline revision in the guide. Reader-only withdrawal was still an inference. Confirmation times were 45 → 24 → 23 seconds.

The fixed-panel skim took 61 seconds. The reviewer could see prior findings in STATUS. Raw counts went 5 → 5 → 7. The completed guide resolved the missing anchor and clarified the two storage and fixture caveats. Different grouping and new findings preclude a claim of overall improvement.

1. Refusal wording at private_online_route_admission 245–255 promises more about retained content than the visible error test proves. Investigate exception retention separately.
2. schema 238–250 leaves attempts ambiguous. Distinguish counts, transport calls and actual deliveries in the dispatch trace.
3. source_admission 539–547, 595–602 can publish a blob before its revision. An inventory limited to revisions can miss original bytes.
4. raw_snapshot_pin 325–372, 927–971 obscures when rechecks surround descriptor replacement.
5. evidence_citation_pack 99–129 uses two identities. See test_evidence_citation_pack 181–205 separately from the grant-injecting journey.
6. The two fixed-error paths still need internal stage descriptions.
7. Qualification missing and invalid timing terminology remains ambiguous.

### M002 reader withdrawal evidence

Using the baseline method on Python 3.14, the 753 tracked Python test files have 341,512 physical lines, 9,832 module-level functions and 307 identical AST groups covering 1,037 functions. The two withdrawal files grew by 18 lines from #118 to 327 dispatch and 489 plan lines. Product source is unchanged.

Both affected files passed all seven cases locally on Python 3.12 and 3.14. The five existing IDs remain. The two new cases change one byte in the answer reader’s version grant while preserving document membership. Both observed a successful pre-exposure check, then dispatch refusal, zero Gateway receipts and no registration. The stable retry delivered once. In an isolated copy where dispatch refusal no longer stopped transport, both new cases failed as expected. First-count observed two attempts instead of one. Retry-count observed two transport calls instead of one.

[These loopback observations](docs/security-traces.md#what-reached-the-loopback-gateway) cover two publication times on the checked text route. Selection bytes changed and invalidated the admission. The counter already saw the prompt. Grant evaluation on a new request, continuous monitoring, recall and real-hardware qualification remain outside this test.

### M002 merged checkpoint

[PR #119](https://github.com/ulfe-lmi/slaif-raggedized-helper/pull/119) passed all five jobs on [implementation](https://github.com/ulfe-lmi/slaif-raggedized-helper/actions/runs/53294364591), [report](https://github.com/ulfe-lmi/slaif-raggedized-helper/actions/runs/53302189355) and [main](https://github.com/ulfe-lmi/slaif-raggedized-helper/actions/runs/53308501533). Main took 77m19s. Each job ran 129 OAP cases. Both product jobs passed 5,933 unit and 7,935 integration cases. Two additions and zero removals matched independent collection. No new failure observed.

At 41eb76c8, the fresh reader found the answer in 12 seconds and confirmed it in 17 (14:10:34–14:10:51 UTC). The guide resolved both the optional callback and attempt-count questions. No dead ends. Confirmation times were 45 → 24 → 23 → 17 seconds. The fixed-panel skim took 60 seconds with STATUS visible. Raw findings were 5 → 5 → 7 → 7. These timings describe agents, not human auditability.

The ranked findings were incomplete original blob inventory (source_admission 523–549, 595–602), refusal lifetime wording (private_online_route_admission 245–255), repeated pin sequencing (raw_snapshot_pin 292–373, 910–1016), stale reader status in the early queue, catalog versus registry IDs (evidence_citation_pack 95–129), fixed-error stage documentation and missing timing terminology. The current queue now distinguishes existing admission withdrawal from fresh-request grant evaluation. Investigate retained exception frames separately.

### M003 policy reconstruction

Using the baseline method on Python 3.14, 348 tracked source files have 139,281 lines, 2,284 module-level functions and 69 identical AST groups covering 186 functions. The 754 Python test files have 341,663 lines, 9,842 module-level functions and 307 groups covering 1,037 functions.

At 41eb76c8 nine identical functions spanned private_online_query_authority 138–255 and private_policy_pin_eligibility 166–293. Five pairs are now one-call wrappers preserving local bindings. Four pairs still handle time, selection and borrowing locally. The AST group count stays level because the wrappers also match. Sharing the five rules removed 31 source lines overall and adds a call frame per wrapper.
