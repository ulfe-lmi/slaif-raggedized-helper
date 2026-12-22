# Contextual retrieval benchmark note (PAR-011 matched evaluation)

Status: LOCAL CANDIDATE evidence note (objective 011, lane
PAR-011-MATCHED-SOFTWARE-EVALUATION-A; fixture evidence produced by
lanes PAR-011-MATCHED-EVALUATION-FIXTURE-A and
PAR-011-MATCHED-HELD-RESOURCES-A). Representative baseline NOT_RUN.
DHA NONE. Every value below is synthetic fixture evidence from
bounded deterministic runs; no representative quality or production
readiness claim is made.

## Scope and exact receipts

This note binds the qualified fixed two-case paired held-out fixture
(`tests/integration/test_contextual_comparison_run.py`) to its two
directly measured metric receipts:

- Direct structural run receipt (fixture lane, implementation
  `50cc120904faa7c9bc6e3766dadd91836613ba17`):
  `audit/contextualization-order-preparation/Root-011-matched-evaluation-fixture-metrics-50cc1209.json`,
  SHA256
  `d82bba206265ca6d86e6feeea053c491f570cc51a0fb13c2504d0d2c9e6ec83a`
- Normal paired entry receipt (this lane, byte-identical to the
  suite's `normal paired metric receipt` line):
  `audit/contextualization-order-preparation/Root-011-matched-exact-composition-metrics-c15c3d88.json`,
  SHA256
  `34145748cfcda37a73a330676fb879c145255b3152d50dee64b4c4fbf71e31a6`

The suite emits exactly those canonical-JSON receipts; the values in
this note are copied verbatim from them.

## Fixture shape and provenance

One owned dual fixture of synthetic originals (the only corpus) is
physically finalized on two separate immutable directories through
the qualified actual raw and enriched build paths, with the common
original projection:

- raw snapshot
  `sha256:5bc5c455f69b8dd9781cb95ed141f8aebd5f5e7817b791fbdff3ac6b2307caa7`
- enriched snapshot
  `sha256:cf55c67036856345e3e0f0ec649dff3c3c9f7f73cd8a5f12f92cf013fe295ee2`

Both physical representations reproduce the indexed resident preview
artifacts byte-exactly (resident query payload
`sha256:6979a427e0b4e69ba0042dce051b1c12312fe88fb0af183a47541c4b5803f744`)
and carry distinct snapshot, catalog, manifest and representation
policy identities over exactly agreeing verified revision,
dependency, block, chunk, source and scope bytes, each derived
independently from the actual original store. The actual tokenizer
(the admitted artifact hash) and the resident query execution
identities (space, definition, policy and execution fingerprints) are
bound into both physical manifests. Each physical representation
stores its own embedding batch; the batch identities resolve against
each family's own held evidence and are not compared across the
families.

The fixed held-out case sequence (declared before ranking, two cases
over the fixed cohort `("m1", "m2")`):

- `m1` answerable: the approved gold span is the first source
  fragment of the actual original chunk indexed in both families, on
  the first synthetic document, at grade 3; the gold chunk is
  `sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5`.
  The span is bound through `text_evaluation_gold_binding.bind` on
  the exact shared originals (one atom, one bundle,
  ORIGINALS_REVALIDATED_AT_BIND_TIME) and re-derived independently
  from the actual original store.
- `m2` explicitly unanswerable: no requirements, empty gold.

Fixed declarations: effective scope corpora `["ctx"]`, versions
`["1"]`, labels `["internal"]`; cutoffs `(1, 2)`; search k `2`;
budget wall 120 s, CPU 60 s, address 1 GiB, one thread.

## Directly measured metrics (verbatim from the direct receipt)

One admitted synthetic CPU query payload per case is consumed by
both fixed genuine raw and enriched rankers:

- The constant synthetic dense vectors tie by construction:
  `0.03125` on every dense hit in both variants and both cases.
- Identical fused orders in both variants and both cases.
- The recorded raw-versus-enriched lexical deltas, preserved
  verbatim: `1.3725687265396118` against `1.3730915784835815` and
  `0.6862843632698059` against `0.6865457892417908`.
- Per case: `m1` defined, with recall `1.0`, MRR `1.0` and nDCG `1.0`
  at both cutoffs in both variants; `m2` undefined in both variants
  (UNDEFINED_EMPTY_POSITIVE_GOLD, with the separate empty-gold
  denominator).
- Aggregate counts per variant and cutoff: 2 total cases, 1 defined
  and 1 undefined.
- The bounded independent oracle re-derives the same hit positions,
  per-case denominators and aggregate values from the observed
  inputs; the raw and enriched results are never forced equal.

## Normal paired entry (measured)

The same held resources, canonical dataset bytes and original
source-backed gold run once through the normal private pinned paired
entry (`contextual_comparison._pinned_pair_comparison`) with the
fixed current policy: dense k, lexical k, partition cap and k all
`2`, cutoffs `(1, 2, 20, 60)`, one bounded 90 s monotonic deadline.
Neither direct ranks nor supplied scores are inputs. The entry
revalidates both held expected-generation pins, loads both family
catalogs, verifies the common source identity and the row-by-row
original scope binding, re-admits the dataset and re-binds the gold,
and serves each case under the admitted effective scope (per-case
authority `sha256:0e23b918927133f909372f7362e07a9ccbcdae2a3b6a8b10ac256c601723be85`,
not the broader outer grant).

Exact bindings from the normal receipt:

- synthetic case sequence: cohort `("m1", "m2")`, split `held_out`
  (namespace `slaif.matched-evaluation.fixture-a`, synthetic,
  STRUCTURAL_ONLY); dataset
  `sha256:bdac6a81f2c4939da9e914cdec2610431adfbae0c31ec38edde3faf372a229ba`,
  split
  `sha256:ca5dade6dd19c724b1ef41108d1ef77d15e1003f5e3092c2e6d83ebe4f6dea71`
- common source
  `sha256:15391ea3d3c15c332c5617439ef04dc27203b3743b8bdb48463f2fa6235b9c15`,
  gold binding
  `sha256:c31d82ef58378cbb67975bd0bed283d778011f7997c64f3680a364c008fbf0da`,
  paired result
  `sha256:a604cee826daf5de3fff35bd7d26ef8933bc8f1e1c7d2bc6596896699f33c411`,
  policy epoch 64 sevens
- raw catalog `sha256:1160fa31037cf19d82c3371811a7a18e68f69772e8af4c3c61ebdea41f4da299`;
  enriched catalog
  `sha256:6b07d407fe298998a39bf55c115a8391d95fdf132d15f7f36672936a76a4eedd`;
  query execution
  `3b5c1051a69f64668f4a5a58c63bbe77247650e05a98ca0aac291e5fb44387ca`

Ranked row evidence: in both families and both cases the fused order
is the gold chunk
`sha256:71ef5c6631a94bd42d31df0a966e17f338afab0b3b20b27c7775e18d410ea2a5`
at rank 1 and
`sha256:b6170b0c9c23ca5a806433c4fa640f2c3e8b65d614f0a48c8d174091bcca41a0`
at rank 2 (two actual ranked rows per case; the constant synthetic
dense vectors tie by construction).

| normal paired metric | raw | enriched |
|---|---|---|
| recall @1 | 1.0 | 1.0 |
| recall @2 | 1.0 | 1.0 |
| recall @20 | 1.0 | 1.0 |
| recall @60 | 1.0 | 1.0 |
| MRR | 1.0 | 1.0 |
| nDCG @1 | 1.0 | 1.0 |
| nDCG @2 | 1.0 | 1.0 |
| nDCG @20 | 1.0 | 1.0 |
| nDCG @60 | 1.0 | 1.0 |

Per variant and cutoff: 2 total cases, 1 defined and 1 undefined
(`m2` UNDEFINED_EMPTY_POSITIVE_GOLD, with the separate empty-gold
denominator verified against the positive denominator). The bounded
independent oracle re-derives the same per-case denominators and
per-k values; the paired family difference is exactly zero, field by
field, on this fixture. The two-case crossed-family refusal witness
(the raw owner on the enriched slot) refuses with the fixed
content-free boundary before any policy call, with both held owners
still ACTIVE.

## Differences from the direct structural run

The direct run calls the fixed rankers directly under the outer
grant; the normal run dispatches through the private pinned paired
entry over the held expected-generation owners, which adds the pin
revalidations, the common source identity and row-by-row scope
checks, the case-scope admission and authority (the admitted
effective scope, not the outer grant), the gold re-binding and
grounding before dispatch, the crossed-family boundary and the
paired result identity. The fixed ranker policy (dense/lexical/cap/k
all `2`) and the ranked fused order are unchanged, so the per-k
values at cutoffs 1 and 2 equal the direct receipt's; the extended
cutoffs 20 and 60 report over the same two actual ranked rows. The
raw-versus-enriched lexical deltas recorded in the direct run are
preserved verbatim there and are not part of the paired entry's
scored inputs.

## Governed promotion and rollback (Architecture 11.5)

Per Architecture 11.5 (index compatibility), promotion of either
physical representation to readiness is refused when the snapshot's
encoder definition, query policy, analyzer, schema or row mapping is
incompatible with the loaded implementation; a mixed-generation
lexical file and dense matrix cannot be combined merely because both
load successfully, and every file belongs to the same validated
snapshot manifest. Promotion therefore follows the governed
publication transaction (BUILDING to VALIDATING to READY to ACTIVE
under the locked atomic pointer replacement with the monotonically
advancing publication generation), and rollback is only the
qualified rollback from RETAINED back to ACTIVE after the expected
previous pointer generation is verified. This synthetic fixture and
its measured values do not by themselves promote either
representation.

## Reproduction

Usable from an ordinary checkout of this branch: bind the checkout
root and its Python executable, and supply the approved fixture
environment (the five `SLAIF_*` bindings below) for the reader's
machine (the required bindings are checked below); no single
worktree path or machine absolute path is assumed:

```bash
: "${OAP_REPO:?bind the checkout root}"
: "${OAP_PYTHON:?bind the checkout Python executable}"
: "${SLAIF_NATIVE_TEST_ROOT:?bind the approved native test root}"
: "${SLAIF_NATIVE_TEST_PYTHON:?bind the approved native test Python}"
: "${SLAIF_NATIVE_TEST_PACKAGES:?bind the approved native test packages}"
: "${SLAIF_CPU_V2_TEST_ROOT:?bind the approved CPU v2 test root}"
: "${SLAIF_CPU_V2_TEST_PACKAGES:?bind the approved CPU v2 test packages}"
cd "$OAP_REPO"
B=$(mktemp -d /tmp/oap-softeval-basetemp.XXXXXX); chmod 700 "$B"
env PYTHONPATH="$OAP_REPO/src" \
    TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=1 \
    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
    SLAIF_NATIVE_TEST_ROOT="$SLAIF_NATIVE_TEST_ROOT" \
    SLAIF_NATIVE_TEST_PYTHON="$SLAIF_NATIVE_TEST_PYTHON" \
    SLAIF_NATIVE_TEST_PACKAGES="$SLAIF_NATIVE_TEST_PACKAGES" \
    SLAIF_CPU_V2_TEST_ROOT="$SLAIF_CPU_V2_TEST_ROOT" \
    SLAIF_CPU_V2_TEST_PACKAGES="$SLAIF_CPU_V2_TEST_PACKAGES" \
timeout -k 5 120 prlimit --cpu=60 --as=1073741824 -- \
  "$OAP_PYTHON" -B -m pytest \
  tests/integration/test_contextual_comparison_run.py \
  -o addopts= -p no:cacheprovider -q -s --basetemp="$B"
```

The example keeps the enforced single thread through the environment
(OMP_NUM_THREADS=1, OPENBLAS_NUM_THREADS=1, MKL_NUM_THREADS=1,
TOKENIZERS_PARALLELISM=false) without assuming a CPU number. The
suite runs the one combined fixture test (the direct structural
run, the held resource assertions, the crossed-family refusal and
the normal paired entry) in the bounded box: 1/1, with the
deterministic identity line, the two canonical-JSON metric receipts
and the phases line. Scoped Ruff check and the Git diff check run
alongside it.
