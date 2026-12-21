# OAP Coding Report — 009-bj

Identifier: 009-bj
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 11
Branch: oap/009-evaluation-baseline
Base branch: main
Implementation head SHA: 27586710bc69bead32078441aa12c52a93575f5e
Report publication commit: SELF

## Work and scope

Exact Root FINAL order 009-bj (AMEND_EXISTING_PR on PR 11, round base
b15535be3df4cd6c129b0a25a69417943be39076 — the 009-bi report head whose
bound prior resolution (SHA-256
ff3cf1aa3ea4c53406d46f6e96b65cf375db818a25419d5efefa47fc8d22fb84, 3,474 B)
recorded ACCEPT_EXACT_RECEIVING_SCOPE_CONTINUATION_ONLY for GitHub run
46237381670 attempt 1: all five required jobs and every expected step
passed, with 1,446 + 2,010 exact ordered units and 1,016 integration
marks on both Products; remote main
5a7b41cc512cf883b5b2cb92d87554b4d24e685b).

GitHub reconciliation before any edit: PR 11 is the unique open non-draft
PR with head branch oap/009-evaluation-baseline at exactly the round base
(headRefOid b15535be3df4cd6c129b0a25a69417943be39076, state OPEN,
mergeable MERGEABLE, base main, no auto-merge request); the remote branch
ref and local HEAD both equaled the round base after fetch. The working
tree carried only the approved control paths: oap/active exactly 7 B
"009-bj" + LF (from "009-bi"), the new untracked order byte-identical to
the strategic workorders copy (SHA-256
ae1c0abee54c57dc6a14393a97e1117b374146bf77025f8e7d9d97856ee32258, 3,266
B), and the five changed governance files byte-identical to the frozen
index. The bound governance index was copied byte-exact to
oap/reviews/009-bj-governance-refresh-index.json (SHA-256
b25595b3cdfba5797ee86a4f88d41a8bc8b5532b3adc34cd29866edf116a214e, 2,361
B) and the prior resolution to
oap/reviews/009-bj-prior-resolution.json (SHA-256
ff3cf1aa3ea4c53406d46f6e96b65cf375db818a25419d5efefa47fc8d22fb84, 3,474
B); both hashes matched their ordered SHA-256 before any mutation.

Three linear single-parent commits: transcript-first four-path commit
2ed68e18584743e99eb87c57d48e5a6d47261a0f (exact order, oap/active 009-bi
to 009-bj, bound index and prior resolution, all byte-verified),
implementation five-path commit
27586710bc69bead32078441aa12c52a93575f5e (only the five indexed
governance paths — the human-supplied law with its synchronized
governance metadata, recorded unchanged from the worktree), and this
report-only child. The exact five-path governance diff, every
base-to-revised identity verified against the frozen index:

- oap/coding-instructions/AGENTS.md, mode 100644, blob
  99c052a554ce540105631fc14c207bb602b60e81 to
  d409fadcd3fc92ae6c9061f633fe87faeda386d1, 7,645 B to 7,956 B (+311),
  SHA-256 ac04e238ca4a6a3b5115faa8dd342d6c14944ca9674988d4e67ea03eeaba0f17.
- oap/strategic-instructions/AGENTS.md, mode 100644, blob
  7c738f14b15b1b18e0a41a7173d8b9e4f46039a5 to
  f4006b0d594a33b078f8df98ecd6de57e8e675a3, 10,923 B to 11,234 B (+311),
  SHA-256 71f5017e71a3a2859ca3aff584679810ac716e859db188bfcafa94beb95a4715.
- oap/governance/CONTEXT-BUDGET.md, mode 100644, blob
  7c61b6e2eaa33a0090fb417507e934cec18ad3b9 to
  07930ca9e44f11f7f38ede37b58cbd22856c45fe, 1,424 B to 1,496 B (+72),
  SHA-256 b3e148dd5febeeb0db803f8073b333becccb96be524d151ba7a2664ae5464842.
- oap/governance/DISTILLATION-MAP.md, mode 100644, blob
  a7bdb89d6521f8be5e3d50abfb04c8788a4e2f2a to
  7b69bda8f2c64cda000bee444741a963a104ac51, 11,741 B to 11,827 B (+86),
  SHA-256 ed096bb5a5f40ef0e914f469b12f15d3545d26d17ef7391d5d90c30707807da1.
- oap/governance/MANIFEST.json, mode 100644, blob
  b150de437a4bd8149243d0906db27a88420c67cf to
  aebb19a765a876c847853e2ce1e1cf8e70f58724, 8,683 B to 8,851 B (+168),
  SHA-256 27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc
  (equal to the order's Governance SHA256).

The law change in both documents is the single ordered wording update of
the 2026-11-26 lane naming rule, whose completed on-disk retirement
clarification adds exactly 311 measured bytes per document and preserves
the product identifiers. The manifest refresh is canonical
two-space-indent JSON re-serialization plus exactly four revised file
hash entries (coding law, strategic law, CONTEXT-BUDGET,
DISTILLATION-MAP); ceilings, read-set, exclusions and schema are
unchanged. CONTEXT-BUDGET records the declared routine total 52,064 to
52,375 UTF-8 bytes under the unchanged 52,500 ceiling and the 311-byte
retirement clarification; DISTILLATION-MAP updates the Strategic S11
mapping row to the refreshed wording.

## Acceptance evidence

1. The exact updated law files, installed strategic-law equality and the
   bounded current wording were preserved and verified against the frozen
   index. Proof: at the implementation head, all five paths' git blobs,
   SHA-256 digests and byte counts equal the index entries exactly (BLOB /
   SHA / BYTES all OK per path, including the base_blob and base_sha256
   bindings at the round base); the installed strategic law
   /home/janezp/codex-supervision/slaif-raggedized-helper/AGENTS.md is
   byte-identical to the revised oap/strategic-instructions/AGENTS.md
   (both SHA-256 71f5017e..., 11,234 B, diff clean); the routine read set
   measures exactly 52,375 UTF-8 bytes inside the existing 52,500 bound
   with unchanged component ceilings (772/2,048; 7,956/12,000;
   19,814/20,000; 4,949/10,000; 1,436 and 17,448 within the aggregate).
2. The routine read set and the actual governance helper and existing OAP
   tests verify the refreshed state. Proof: python3 oap/bin/check_state.py
   --repo-root . exited 0 with state ACTIVE 009-bj, order
   oap/orders/009-bj-governance-refresh.md, activation matching current
   governance, governance manifest SHA-256
   27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc,
   declared context 52,375 B with per-file counts 772 / 7,956 / 19,814 /
   4,949 / 1,436 / 17,448 and UNMEASURED exact model tokens; python3 -m
   unittest discover -s tests/oap ran 92 tests OK in 65.121 s; git
   diff --check was clean.
3. The exact transcript, five revised blobs and report-only SELF
   ancestry hold locally: base
   b15535be3df4cd6c129b0a25a69417943be39076, transcript
   2ed68e18584743e99eb87c57d48e5a6d47261a0f (sole parent the base; scope
   exactly oap/active, the order, and the two review copies),
   implementation 27586710bc69bead32078441aa12c52a93575f5e (sole parent
   the transcript; scope exactly the five indexed governance paths, all
   five revised blobs byte-exact per the index), and this report-only
   child whose sole parent is the implementation head and whose diff is
   exactly this one report path. The remote publication, the exact
   report bytes on the remote head and the first-parent identity are
   verified by oap/bin/verify_report.py after the push (separate
   post-publication receipt). The hosted gate — all five required jobs
   (OAP tests Python 3.12/3.13/3.14, Product tests Python 3.12/3.14) and
   every expected step, with 1,446 + 2,010 ordered units and 1,016
   integrations per Product — is PENDING at publication on the exact
   report head and is recorded for the separate post-publication receipt
   and strategic review; the prior head b15535be already qualified in
   run 46237381670 attempt 1 with all five jobs and required steps.

## Verification

Bounded local checks (synthetic, offline; no network, keys, GPU, model
download or live model request): git fetch origin then remote refs
(origin/main 5a7b41cc512cf883b5b2cb92d87554b4d24e685b,
origin/oap/009-evaluation-baseline b15535be3df4cd6c129b0a25a69417943be39076)
and gh pr view 11 (OPEN, non-draft, MERGEABLE, base main, headRefOid at
the round base). Per-path SHA-256, byte count and git blob verification
of the worktree and of the implementation commit against the frozen index
(all OK, including base_blob/base_sha256 at the round base); the two
review copies verified byte-identical to the strategic workorders
sources. python3 oap/bin/check_state.py --repo-root . exit 0 as in
criterion 2; python3 -m unittest discover -s tests/oap 92 tests OK in
65.121 s; git diff --check clean. Negative evidence as ordered: the
previous manifest (base SHA-256
658fe7f9b00a14d1098fcb1c098a4a8cf79ce883efda0a8e88e26ad590159d90,
byte-exact at the round base) refuses the updated law — its entries
84225fc3f5ab524d0089678287d9b8b504aaaf21952b258b3fee7ca99a775635 (coding
law) and 59e0b3c45c8ed9186a1f7c900e7cdea5b1541dda54650f907b6dd9a90601135b
(strategic law) do not match the updated bytes ac04e238... and
71f5017e... — while the refreshed manifest
27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc passes
actual governance validation with the updated law in place. Mock/live
distinction: every local proof is bounded offline governance-byte
verification and the existing synthetic OAP scaffold suite; the native
test bodies and the 1,446 + 2,010 ordered units plus 1,016 integration
marks execute only in the fresh hosted workflow (Product legs Python
3.12/3.14, OAP legs 3.12/3.13/3.14). This report certifies no future
push, check or merge result; a separate post-publication receipt and the
strategic review record those facts.

## Documentation impact

The context measurement and distillation records travel with the exact
law and manifest: CONTEXT-BUDGET.md (declared total 52,375 B, the 311-byte
retirement clarification) and DISTILLATION-MAP.md (Strategic S11 row)
change with the refreshed MANIFEST.json, all within the ordered five
paths. No product behavior, public command, interface or behavioral
documentation changed: this order is a governance-only refresh and
introduces no product behavior.

## DHA and boundaries

Order 009-bj declares Decision: NONE; no critical entry was appended and
no consequential D1 candidate is reported. Preserved resources: the
strategic home (workorders, audit, parallel, worktrees), all other
worktree/branch state, unrelated working-tree files and the round base.
No merge performed, no auto-merge enabled, no release, tag or deployment;
protected resources, installed hardware, production and baseline remain
outside this order. Baseline NOT_RUN; whole 009 PARTIAL; DHA NONE.

## Limitations and remaining work

The exact report-head CI is PENDING at publication (all five hosted
required jobs and every expected step, ordered 1,446 + 2,010 units and
1,016 integrations per Product), recorded for the separate
post-publication receipt and strategic review. The refreshed manifest and
wording bind future coding rounds' context measurement; they are
governance metadata and not product qualification — product
qualification remains NOT ESTABLISHED BY SCAFFOLD CHECKS and actual
model, hardware and evaluation gates remain separate. No failures,
skips, scope deviations or deviations from the bound bytes occurred in
this round.
