# OAP Coding Report — 014-h

Identifier: 014-h
Result: COMPLETE
Repository: ulfe-lmi/slaif-raggedized-helper
PR number: 16
Branch: oap/014-authenticated-answer-api
Base branch: main
Round base commit: b8bd595bfa533a808ed5766ab6c3b094d9b7bf60
Transcript commit: 2e90242e74808c50885e8fc1e77cec01f8f104fe
Implementation head SHA: 73b4668f9c92e89adec9624a916875120130a20e
Report publication commit: SELF

## Work and scope

Order 014-h (FINAL, PR mode AMEND_EXISTING_PR, unique open PR 16) received
the exact reviewed request and response boundaries listed by the order on
the same 014 PR: the online route refusal wire, the online retained
request query, the online search response wire and the online answer
address fixed end. Each indexed donor retains its stated prerequisite and
product-only scope. Public transport, normal answer ownership, historical
reopen and installed model/gateway qualification are outside this
receiving scope per the order's non-goals.

This conversation is the resumed canonical round: the original exact
014-h control was consumed before wake (the original verified control
receipts `STRATEGIC_HOME/.oap-state/control-send-014-h.json`, state
ATTEMPTED_BEFORE_SEND, 2026-12-23T20:17:26.595911+00:00, and
`STRATEGIC_HOME/.oap-state/control-consumed-014-h.json`, state
CONSUMED_BEFORE_WAKE, 2026-12-23T20:17:26.670925+00:00). The existing
installed client, model, profile and auth settings were preserved, the
existing response reader (the sole 014-h strategic signal-wait wrapper)
was preserved and control was not replayed; no canonical OAP FIFO reader
was opened in this round.

GitHub was reconciled in the canonical checkout before any mutation:
`git ls-remote origin refs/heads/main` =
`1c7b2e9befa17a2fb8aee8997f46dddc03910139` (the order's exact accepted
main); `gh pr list --state open` = the single open PR 16; `gh pr view 16
--json number,state,headRefName,headRefOid,baseRefName,autoMergeRequest`
= OPEN, base main, head ref `oap/014-authenticated-answer-api` at
`b8bd595bfa533a808ed5766ab6c3b094d9b7bf60` (the exact prior 014-g report
head, the round base), no auto-merge request. The prior report was
verified there before any Git write: the 014-g report bytes at the round
base carry SHA-256 74a5fcb7325ce6d09c5059749e1dd9c637815573d3bbada2b999f78216f298a7
(25,016 B). The canonical working tree carried only the pending
transcript bytes (modified `oap/active` with the exact `014-h\n` pointer,
untracked order file byte-equal to the supervision workorder copy) before
the transcript commit, with the receiving index and prior disposition
staged from the supervision workorders. The supervision workorder copies
were verified against the order's exact digests before use: receiving
index (SHA-256
b2e0b4b05f3044f0ebb02d9ce27955d3017eefab6ce44891728696c68929e671) and
the prior interim disposition (SHA-256
da5b54b730d4539d8c5abaeb43bd0cc8941ebfe3dbe916e8381014c4e84cd52f, 834
bytes); the order's Architecture SHA-256
4b41905396a3838269fd6cf372614cd23cb2c3b6a37be09f29ed752803c0983a
equals ARCHITECTURE.md and Governance SHA-256
27bde59cd3618a8bb82d979da1b2abedfd172c62dc3ae219dc5972e38c0b61bc equals
oap/governance/MANIFEST.json. All four donors' approved local resolutions
(each decision
QUALIFIED_EXACT_014_LOCAL_CANDIDATE_FOR_COMPOSITION) and
response-consumed receipts were re-verified byte- and digest-exact
against the receiving index entries, and the index's exact receiving
proof record (decision QUALIFIED_EXACT_014_RECEIVING_TREE over product
tree 76a9efe747951d849256f610c8401be5a12cc12c, 338 tests,
required_skips 0, SHA-256
a4e75e01a36da8f66d4e75065bb6c880598cf8787072017a54b6618f9b543051) was
re-verified against its indexed digest.

Commits on branch `oap/014-authenticated-answer-api` (unique PR 16, base
main):

- Transcript `2e90242e74808c50885e8fc1e77cec01f8f104fe`, sole child of
  the prior report head b8bd595bfa533a808ed5766ab6c3b094d9b7bf60,
  changing exactly the strategic transcript: `oap/active`
  (`014-h\n`), `oap/orders/014-h-reviewed-online-
  request-and-response-boundaries.md` (the FINAL order, byte-equal to the
  supervision copy, SHA-256
  a271ecb5659e35dd7cbd29573698b34970102d17a76b60368bf5a30d5598604d),
  `oap/reviews/014-h-online-receiving-index.json` (SHA-256
  b2e0b4b05f3044f0ebb02d9ce27955d3017eefab6ce44891728696c68929e671) and
  `oap/reviews/014-g-receiving-resolution.json` (SHA-256
  da5b54b730d4539d8c5abaeb43bd0cc8941ebfe3dbe916e8381014c4e84cd52f, 834
  bytes), each byte-equal to the supervision workorder copies.
- Implementation `73b4668f9c92e89adec9624a916875120130a20e`, sole child
  of the transcript, changing exactly the 8 indexed product paths. The
  complete implementation tree equals the verified product-only tree
  `76a9efe747951d849256f610c8401be5a12cc12c` modulo exactly the four
  transcript paths, and `git diff --check` from the round base to the
  implementation is clean.

The four received boundaries, each independently reviewed and locally
qualified with the approved local resolution, report and
response-consumed receipt indexed per donor:

1. online-route-refusal-wire (lane PAR-014-ROUTE-REFUSAL-WIRE-A,
   implementation dc7b83007241651740f2130223fe8952e87dca5f, report commit
   633930832a8d2b444208a98ee826f78c327584dc): one private bounded
   projection of the existing owned typed online route, source span and
   provider failure outcomes into the wire refusal value of the fixed
   external error contract (ARCH 13.3 and 16.1-16.4). The trusted request
   owner supplies the exact validated request ID, and
   `private_online_refusal_wire.project_route_refusal` emits one finite
   HTTP status from the fixed eight-status vocabulary {400, 403, 404,
   413, 422, 500, 502, 504}, one stable code and one fixed safe message,
   optionally carrying the exact allowlisted typed validation field: the
   parser's definite request-body ceiling stays 413 before any model
   work, the malformed body causes stay 400, the typed caller-field shape
   causes stay 422 with the exact allowlisted field their cause
   establishes, the policy owner's concrete operation denial stays 403
   without disclosing private resource existence, the definite deadline
   expiry against the one original end stays 504, the exact source span
   refusal stays the private-resource 404 and the established typed
   provider failure stays 502 only from its existing bounded outcome; the
   other ordinary route failures (the one generic policy refusal and the
   trusted configured-input failure) emit the bounded generic 500 result.
   Every outcome that is not an attributable owned failure emits the one
   fixed content-free refusal to project: the explicit
   insufficient-evidence outcome stays a distinct success and is never
   projected as a failure, the route success envelope releases no wire
   value, and a foreign, ambiguous or unbounded value releases nothing.
   The nominal owned outcome is re-admitted field for field before any
   comparison or lookup, so a changed, inconsistent or malformed typed
   value releases no private value and no ordinary exception; the 422
   wire carries a field only when the exact allowlisted field matches its
   established reason. No raw exception text, private source identity,
   caller field name or backend detail enters the wire value, and the
   request ID is bounded exactly as the trusted owners bound it; this
   slice introduces no 401 attribution, no queue management, no
   successful-route response bodies and no external exposure;
   `tests/unit/test_private_online_refusal_wire.py` (new) witnesses the
   fixed status and field vocabulary over genuine owned route outcomes
   (the body-ceiling 413 row, the malformed body 400 rows, the typed
   shape 422 rows with and without the exact field, the concrete
   operation denial 403, the generic policy refusal, the trusted config
   failure, the deadline expiry 504, the bounded generic 500, the
   request-identity cause, the success-envelope refusal, the source span
   refusal, the provider failure rows, the insufficient-stays-success
   row, the bounded request identity, the foreign and ambiguous outcome
   refusals, the nominal field refusals, the content-free wire and the
   field-only-for-typed-shape rows).
2. online-retained-request-query (lane PAR-014-RETAINED-REQUEST-QUERY-A,
   implementation 68d52e18734a0d915e7abf803a3e176e66447d3b, report commit
   fd42ea2541367df42fc15dbe96bcfbca616fa287): one private composition
   between the factory-produced route admission
   (`private_online_route_admission.OnlineRouteAdmission`) and the
   existing bounded fixed-end retained query entry
   (`raw_snapshot_query._search_retained_rerank_data_fixed_end`) for the
   already admitted trusted online search or answer request over the
   active borrowed enriched pin owned by the caller.
   `private_online_query_request._execute_admitted_online_query_route`
   takes the exact trusted route operation pair, the typed corpus and
   product-version narrowing composed into one owned restriction snapshot
   through the reviewed query restriction composition (an omitted
   narrowing retains the existing permission semantics and introduces no
   restriction), the reviewed current query provider prepared from the
   exact policy admission, the narrowed scope and the held source, and
   the exact strict UTF-8 optional product carried unchanged into the
   reviewed private product hybrid path when present. The request limits
   and retrieval controls are derived from the trusted serving profile's
   prepared bound state (the fixed trusted setup's profile readiness
   report, warmed observation, native identity block, bound client and
   approved dispatch), whose request data selects or supplies no
   collaborator: the request cannot supply a collaborator, grants, store,
   model identity, worker transport or a replacement absolute end, and
   the one original absolute monotonic end is the admission's own,
   carried unchanged across the existing fixed-end retained query and its
   bound rerank result. The envelope coherence completes before any work
   (the exact factory envelope with the exact typed request shape bound
   to its route, the exact bounded policy operation admission holding the
   exact legacy request admission record created in this process and not
   latched invalid, the active borrowed enriched pin, the exact opened
   resident encoder and stores, and the trusted route request ID bound to
   the prepared rerank composition's exact request ID), the record's
   detached granted operations are bound to the matched principal's
   admitted operations in the verified selected policy as the last
   pre-provider step with the same original end re-checked after that
   re-admission, and the one retained query runs under the existing
   conservative affected-partition check while the caller retains pin
   ownership for its next original-evidence boundary (no source release,
   no owner closed). The retained entry's typed scope-unavailable outcome
   stays distinct; every other ordinary failure is the retained entry's
   fixed content-free refusal carrying no caught cause or context;
   `tests/integration/test_private_online_retained_request_query.py`
   (new, fully synthetic over real original-source and controlled worker
   fixtures) witnesses the search-route grant running the ordinary
   retained query with the retained request identity, the narrowed
   retained search composing the typed restrictions, the answer-route
   grant running the actual retained query, the product selection reusing
   the reviewed product path, the explicit empty product selection
   keeping the honest empty outcome, the current selected mixed-partition
   withdrawal refusing before scoring, the real policy revocation at
   release refusing after the exchange, the bounded delayed
   acknowledgement reaching the completed exchange, and the invalid
   context refusing with zero downstream work.
3. online-search-response-wire (lane PAR-014-SEARCH-RESPONSE-WIRE-A,
   implementation 55a16dfde2bc030e6e0bfb576677bd7db4b2a967, report commit
   edec9517b8e41ddd135766156a5d3b7606e2301b): the bounded outward staging
   of the Architecture 16.2 public search response JSON over the reviewed
   private search response projection. `private_online_search_wire.py`
   (new) consumes the already validated outward `SearchResponse` - the
   trusted server request identity, the retained snapshot identity, the
   successful status, the fixed retrieval-mode label, the authorized
   fixed degradation reason and the bounded observed rerank worker
   timings over the ordered public hits - and stages one finite outward
   JSON document of the explicit 16.2 field set, or one fixed
   content-free refusal. The retrieval mode, the degraded flag and the
   authorized degradation reason keep their exact stage contract at the
   top level, and the two actual observed rerank queue and compute values
   are grouped in the bounded `timings_ms` object under the separate
   names `rerank_queue_ms` and `rerank_compute_ms`, each the exact
   millisecond product of the reported seconds observation (an
   unavailable observation carries no measured value, null). The staged
   bytes are the strict UTF-8 encoding of the compact JSON text: original
   excerpts serialize as strict UTF-8 text with the exact code points,
   the hits and their source anchors stay ordered, every present score
   keeps its exact measured value including a genuine zero and an absent
   score is null; the distinct empty successful interaction keeps the
   successful no-hit shape and the authorized RRF-only stage keeps its
   fixed labeled mode with its authorized fixed reason and no rerank
   score or worker observations. The trusted positive transport byte
   ceiling is an `int` of at least one received explicitly; the DTO is
   re-admitted field for field with exact types and without any encoding
   work; the aggregate lower bound is the first check after that nominal
   shape admission (the fixed count floors reject an overlarge hit tuple
   and nested span tuple before any exhaustive type or field work, and
   the cumulative floor over the top-level, hit and span structure and
   the raw byte and text sizes, including the final result and each final
   element, is checked before any text is encoded or excerpt decoded);
   the admitted text fields then receive their exact strict UTF-8
   admission and the standard compact `json` encoding (compact
   separators, strict UTF-8 text, no ASCII escaping, NaN and Infinity
   disabled) materializes the admitted document with the complete
   encoded response within the ceiling. Every failure before the staged
   bytes is one fixed content-free typed refusal - a malformed DTO, an
   unsupported stage, invalid UTF-8, a detached source field, a non-
   finite score or an encoding failure never releases response bytes, and
   no input value, key, path, hash, excerpt or traceback context
   escapes; the staging is transport-neutral and read-only, owning no
   transport, socket, worker, pin, policy observation, source read,
   ranking or score re-derivation and mutating no returned evidence;
   `tests/integration/test_private_online_search_result.py` (over the
   verified preimage blob dc39829ed3b3c29ea7066d0d0ff9b4bd8ad3de07,
   fully synthetic over real original-source and controlled worker
   fixtures) witnesses the executed stage projecting the 16.2 public
   response, the titled world releasing the reversed top hit, the
   authorized RRF-only projection keeping the fixed mode without rerank
   values, the no-hit shape and explicit safe outcomes, the executed
   stage wire staging the 16.2 public JSON, the wire staging the strict
   UTF-8 code points, spans and scores, the wire authorized RRF-only and
   empty response JSON, the wire byte ceiling being exact and precise,
   and the malformed DTO refusals being fixed and safe.
4. online-answer-address-fixed-end (lane PAR-014-ANSWER-ADDRESS-FIXED-
   END-A, implementation a846ba7593ec9aaa8a48bd1d8b0faf06ff9d3917,
   report commit 7930c47201d79f90e04fcb99ea8e1e8434ddbd31): the bounded
   server-owned source span address registry over the released normal
   answer's verified citations, using the existing atomic owner.
   `private_online_source_address.py` (over the verified preimage blob
   300ec81a22a666958837e2410f3bdab5522638a5) reuses the reviewed exact
   successful answer to citation pack join
   (`private_citation_source._resolve_answer_citation_source`) and
   validated selector for each released citation and stores one exact
   server-owned registration per address in the explicitly constructed
   `SourceAddressOwner` (finite positive caller-supplied capacity, no
   process global state, disks or retention policy in this slice): the
   stored address key comes only from the selected original revision and
   the existing derived span ID (`citation_registry.span_id` of the
   validated selector), and the stored value is only the exact validated
   original selector, the associated approved chunk and representation
   identifiers and the required immutable retained context (the approved
   pack's retained snapshot and catalog identities). Before storage the
   registration requires the same exact canonical retained row and pack
   context identities the existing private source opener consumes (the
   sha256 chunk identity and the bare hex representation identity of the
   approved excerpt row, the canonical retained snapshot and catalog
   context of the approved pack, and the selector's held snapshot equal
   to that context), so a malformed row field or a detached pack context
   gives the fixed join refusal with no address and no slot effect; the
   return value merely locates that binding for the later
   fresh-authority source owner, and no source bytes, policy reader, live
   store, captured policy, caller-supplied selector, pin attachment or
   HTTP work enters this slice. Repeating an exact registration is
   idempotent and consumes no further slots, a conflict at an existing
   address - including an address proposed by an overlapping already
   approved row, which cannot overwrite the established exact binding -
   and insufficient capacity for a batch result in bounded refusals
   without partial registration or replacement, concurrent observed
   transactions produce consistent results, and an unknown or malformed
   pair returns one stable content-free miss; the fixed-end entry
   `register_answer_citations_at_end` retains the original end, so the
   deadline checked before the locked batch, the deadline crossed at the
   commit boundary, and the partial, conflicting or unmatched batch each
   release no address. The existing private source reopening stays
   unchanged; `tests/integration/test_private_online_source_address.py`
   (over the verified preimage blob 1752d87a516974c4fc0034d5cef9c1cb8b99f2a4,
   fully synthetic over real original-source and controlled worker
   fixtures) witnesses the trusted released citation registering and
   reading back, the join refusals for a different pack, request and
   mismatched selector, the idempotent retry and overlapping binding
   control, the capacity-one over and batch atomicity, the unknown
   malformed pair and concurrent registration, the malformed row and
   detached context refusing before storage, the fixed-end genuine
   complete and exact retry, the fixed-end unchanged concurrent entry,
   the fixed-end deadline before the locked batch, the fixed-end deadline
   crossed at the commit boundary, and the fixed-end partial,
   conflicting or unmatched batch releasing no address before the
   original end.

Role in the remaining composed evidence work: these four boundaries are
the bounded trusted inputs the composed online answer route consumes
next - the refusal projector mapping the owned route failure outcomes to
the fixed non-disclosing wire vocabulary, the retained request query
running the admitted trusted search or answer request as the one
retained query over the caller's borrowed pin under the one original
absolute end, the search wire staging the validated 16.2 response as
bounded strict UTF-8 JSON with truthful stage observations, and the
source address registry providing the later fresh-authority source route
the server-owned address-to-citation bindings retained under the
original end. The normal online route, public transport and operational
qualification remain separately dependent work per the order, and the
operator evidence contract accompanies the normal composed proof.

Exact postimages staged at the implementation head (path | bytes |
SHA-256 | source):

| src/slaif_raggedized_helper/private_online_refusal_wire.py | 11496 | f2e4f2e9602dedfd9deb91e425f40ff8136100c3ff131babc51f448152362058 | donor blob 30da37f7 (63393083) |
| tests/unit/test_private_online_refusal_wire.py | 30367 | 492451fb8a3a7ced6e219e019227d40ba38a8d224f6d7ffd47d2b4f2514cc3de | donor blob 539a80e2 (63393083) |
| src/slaif_raggedized_helper/private_online_query_request.py | 14767 | ae81b2e5d669f2286c159d49e30780527d367a31c2279ba3004fdb77b36af876 | donor blob 063ccbe7 (fd42ea25) |
| tests/integration/test_private_online_retained_request_query.py | 59776 | e9d0b91dcfe19220244ab914faa434edfc4b44ea5b95e316b939c4d7d9dd201f | donor blob 822d34ae (fd42ea25) |
| src/slaif_raggedized_helper/private_online_search_wire.py | 20740 | 4a0f6fc5dbb8fd3f954d57c1f34e7cc953e38882fce4148b41055afb39a4f6a0 | donor blob 6bc25e7e (edec9517) |
| tests/integration/test_private_online_search_result.py | 55433 | d9d35bca8d7057e6696cbf536e61234e4aafb831d99cca0bd9bec679a495bf14 | donor blob 4e1ada5d (edec9517), preimage dc39829e |
| src/slaif_raggedized_helper/private_online_source_address.py | 22039 | c575a42a9e844ce3b7d360dd37b91ff22c4e2dc578e86a6fde36232bc8442142 | donor blob 8c767de8 (7930c472), preimage 300ec81a |
| tests/integration/test_private_online_source_address.py | 59241 | 67543de2dbfe88142cbbf4d011efc1a04d7efe032ccf1f02b7c63ca36322e9fd | donor blob e49f51fc (7930c472), preimage 1752d87a |

## Acceptance evidence

1. Reconcile and transcript. GitHub reconciliation as recorded in Work
   and scope; the original consumed 014-h control receipt confirmed
   present with state CONSUMED_BEFORE_WAKE (the original send receipt
   state ATTEMPTED_BEFORE_SEND); the canonical starting state held only
   the order, active pointer, receiving index and prior disposition
   pending. The transcript commit
   2e90242e74808c50885e8fc1e77cec01f8f104fe is the sole child of the
   prior report head b8bd595bfa533a808ed5766ab6c3b094d9b7bf60 and
   changes exactly the four transcript paths with the byte-equal
   strategic bytes (verified by `git diff --name-only` against the base
   and by byte-comparing each staged blob to the supervision workorder
   copies).
2. Staged donor blobs. All 8 postimages are byte/blob-exact against the
   receiving index (bytes and SHA-256); every blob is additionally
   blob-equal to its approved donor report commit and to the verified
   product-only tree 76a9efe747951d849256f610c8401be5a12cc12c; the three
   preimages equal the base blobs exactly (test_private_online_search_
   result.py = dc39829ed3b3c29ea7066d0d0ff9b4bd8ad3de07,
   private_online_source_address.py =
   300ec81a22a666958837e2410f3bdab5522638a5,
   test_private_online_source_address.py =
   1752d87a516974c4fc0034d5cef9c1cb8b99f2a4) and the five remaining
   paths were absent at the base. `git diff --name-only`
   transcript-to-implementation is exactly the 8 object paths; the
   implementation tree differs from the verified product-only tree by
   exactly the four transcript paths; `git diff --check` base-to-
   implementation is clean; all 8 regular source modes are 100644; the
   staged child has the transcript as its sole parent, so no donor
   ancestry was introduced.
3. Bounded receiving proof. The exact bounded receiving proof
   (`/dev/shm/oap-014h-proof-receiving.py` over the receiving index,
   scratch /dev/shm/rr.ZmC15Wsv) exited 0 with decision
   QUALIFIED_EXACT_014_RECEIVING_TREE, 338 tests over 14 files,
   required_skips 0, and no skipped/xfailed/xpassed/failed line in the
   log. Every group ran under wall 120 s, CPU 60 s and AS 1 GiB on a
   pinned core over disposable local synthetic fixtures in a private
   short-lived Unix-socket scratch. The required observations are
   recorded: the retained request identity and real policy revocation at
   release (test_private_online_retained_request_query.py, 9 witnesses),
   the bounded strict JSON response and refusal shapes
   (test_private_online_search_result.py, 10 witnesses, including the
   strict UTF-8 code-point staging, the exact and precise byte ceiling
   and the fixed safe malformed-DTO refusals; test_private_online_
   refusal_wire.py, 40 witnesses, the fixed status and field vocabulary
   over genuine owned outcomes) and the atomic registration before the
   original end (test_private_online_source_address.py, 11 witnesses,
   including the batch atomicity, the deadline before the locked batch,
   the deadline crossed at the commit boundary and the partial,
   conflicting or unmatched batch releasing no address). Every indexed
   scope and the affected ordinary callers are included; the search
   owner is not indexed in this round, so the guarded real search
   witness condition is not triggered. Per-file literal evidence (file:
   passed count): tests/integration/test_online_retained_product_query.
   py: 8 (regression, the retained product query over the reviewed
   product hybrid path); tests/integration/test_private_answer_citation_
   source.py: 5 (regression, the released answer to citation pack join
   the address registry reuses); tests/integration/test_private_evidence_
   retained_fixture.py: 1 (regression, the retained evidence fixture);
   tests/integration/test_private_online_query_authority.py: 25
   (regression, the trusted retained query authority);
   tests/integration/test_private_online_retained_request_query.py: 9
   (the admitted retained query: the search and answer route grants over
   the ordinary retained query, the typed restriction composition, the
   product path reuse, the honest empty outcome, the mixed-partition
   withdrawal refusal, the real policy revocation at release, the
   bounded delayed acknowledgement and the invalid context refusal);
   tests/integration/test_private_online_search_result.py: 10 (the 16.2
   response projection and its bounded strict UTF-8 JSON wire staging
   with the truthful stage observations and the fixed safe refusals);
   tests/integration/test_private_online_source_address.py: 11 (the
   server-owned address registry: the trusted register and read-back,
   the join refusals, the idempotent retry and overlapping binding
   control, the capacity and batch atomicity, the concurrent
   transactions and the fixed-end entries retaining the original end);
   tests/integration/test_private_ranked_originals.py: 10 (regression,
   the ranked originals the search projection consumes);
   tests/integration/test_rerank_normal_composition.py: 13 (regression,
   the normal retained rerank composition); tests/unit/test_private_
   online_operation_admission.py: 43 (regression, the trusted online
   operation admission the refusal wire projects);
   tests/unit/test_private_online_refusal_wire.py: 40 (the fixed
   non-disclosing wire vocabulary over the owned route, source span and
   provider failure outcomes, the content-free refusal-to-project rows
   and the re-admitted nominal fields); tests/unit/test_private_online_
   request_body.py: 23 (regression, the bounded request body parser
   whose causes the refusal wire maps); tests/unit/test_private_online_
   route_admission.py: 72 (regression, the factory-produced route
   admission the retained query consumes); tests/unit/test_private_
   policy_selection.py: 68 (regression). Proof log:
   /dev/shm/rr.ZmC15Wsv/receiving-proof.log, 10336 bytes, SHA-256
   1b3f8f0e61dfecb2bcd333391c8b4da67ac20f6b794679dd6c6c33126c0f152d;
   the per-file counts reproduce the index's exact receiving proof
   record (338 total). Baseline NOT_RUN; DHA NONE.

4. Publication. This immutable SELF report is committed as the
   implementation's sole report-only child (path
   oap/reports/014-h-reviewed-online-request-and-response-boundaries.md,
   changing only that path), the same PR branch is pushed with no other
   ref, and the exact remote report bytes, report-only diff, first-parent
   identity and remote head are verified with the transfer verifier
   `--report` run and the remote checks recorded in Verification, before
   the original response is sent once.

## Verification

- Reconciliation: `git ls-remote origin refs/heads/main` ->
  1c7b2e9befa17a2fb8aee8997f46dddc03910139; `gh pr list --state open` ->
  only PR 16; `gh pr view 16 --json number,state,headRefName,headRefOid,
  baseRefName,autoMergeRequest` -> OPEN,
  oap/014-authenticated-answer-api,
  b8bd595bfa533a808ed5766ab6c3b094d9b7bf60, main, no auto-merge request.
- Transfer verifier (pre-report):
  `python3 -B /dev/shm/oap-014-verify-continuation-transfer.py
  <supervision>/workorders/014-h-online-receiving-index.json
  <supervision>/workorders/014-h-reviewed-online-request-and-response-
  boundaries.md 2e90242e74808c50885e8fc1e77cec01f8f104fe
  73b4668f9c92e89adec9624a916875120130a20e`
  exited 0 with output: identifier 014-h, base
  b8bd595bfa533a808ed5766ab6c3b094d9b7bf60, transcript
  2e90242e74808c50885e8fc1e77cec01f8f104fe, implementation
  73b4668f9c92e89adec9624a916875120130a20e, objects 8, product tree
  76a9efe747951d849256f610c8401be5a12cc12c.
- Bounded receiving proof:
  `python3 -B /dev/shm/oap-014h-proof-receiving.py
  <supervision>/workorders/014-h-online-receiving-index.json
  /dev/shm/rr.ZmC15Wsv/receiving-proof.json` exited 0; JSON decision
  QUALIFIED_EXACT_014_RECEIVING_TREE, total 338, required_skips 0,
  baseline NOT_RUN, dha NONE.

- Push: `git push origin HEAD:refs/heads/oap/014-authenticated-answer-api`
  moved the remote branch from b8bd595bfa533a808ed5766ab6c3b094d9b7bf60
  to the implementation head; `git ls-remote origin
  refs/heads/oap/014-authenticated-answer-api` = the implementation head
  before the report commit.
- Post-publication (recorded after the report commit): the transfer
  verifier repeated with `--report <report sha>` exits 0 (report-only
  path oap/reports/014-h-reviewed-online-request-and-response-
  boundaries.md, topology declaration verified); `git ls-remote origin
  refs/heads/oap/014-authenticated-answer-api` and `gh pr view 16` show
  the remote branch and PR head at this report commit; the remote report
  bytes and the report-only diff were re-verified after the push.
- Mock/live distinction: every local proof in this report used bounded
  disposable synthetic fixtures with no network, keys, GPU or model
  download and no live model requests. Hosted CI at the 014-h head had
  not been observed in this conversation; this report certifies no future
  push or check outcome at the report head. The 014-h head must pass
  every required hosted job, which the strategy verifies on publication.

## Documentation impact

No documentation file is in the order's allowed paths, so no behavioral
documentation changed in this round. The received boundary contracts are
self-documented in the received module docstrings and recorded in this
report; the operator evidence contract accompanies the normal composed
proof.

## DHA and boundaries

Order DHA: Decision NONE; no critical append was performed. Preserved
resources: installed services, running models, protected files and the
real corpus (disposable local synthetic resources only; scratch confined
to /dev/shm/rr.ZmC15Wsv). The existing installed client, model, profile
and auth settings were preserved. Baseline NOT_RUN. No release, tag or
deployment. No merge was performed; PR 16 remains open for strategic
review. The existing response reader was preserved and control was not
replayed.

## Limitations and remaining work

- Required hosted jobs on the 014-h head: verification belongs to the
  strategy on publication; this report cannot certify its own push or
  checks.
- Public transport, normal answer ownership, historical reopen and
  installed model/gateway qualification remain separately dependent work
  per the order's non-goals; the private components carry only their
  evidenced software behavior.
- The known runtime qualification boundary is preserved: no live model
  requests, large downloads or sensitive corpus access occurred in this
  round.
