"""Bounded retained query composition from the exact factory-produced
online search or answer route admission over the active borrowed
enriched pin (objective 014, PAR-014-RETAINED-REQUEST-QUERY-A).

The one private bounded composition
(``private_online_query_request._execute_admitted_online_query_route``)
between the factory-produced route admission of
``private_online_route_admission._admit_online_route_request_fixed_end``
and the existing bounded fixed-end retained query entry
(``raw_snapshot_query._search_retained_rerank_data_fixed_end``) runs
the actual retained search for the already admitted trusted online
search or answer request under the caller's active borrowed enriched
pin: the admitted request's exact trusted route operation pair, its
typed question, its effective corpus and product-version narrowing
composed into one owned restriction snapshot through the reviewed
query restriction composition, the reviewed current query provider
prepared from the exact policy admission, the narrowed scope and the
held source, and the optional exact product carried unchanged into
the reviewed private product hybrid path drive the one retained
query at the admission's own original absolute monotonic end.  The
request limits and retrieval controls are derived from the trusted
serving profile's prepared bound state; the request supplies no
collaborator, grants, store, model identity, worker transport or
replacement end, and the composition closes no owner and performs no
source release.  The focused witnesses reuse the reviewed retained
source test setup and the genuine synthetic selected enriched
publications of the locked dual pipeline with the exact current
search plus sources:read and answer plus sources:read policy
admissions over the same selected publication: the full reader
allowance and the same original end on the trusted dispatch and the
private socket exchange, the composed typed narrowing as the ranking
authority's restriction, the actual answer route query with the
internal search observations, the exact product over the reviewed
private product hybrid path, the honest empty outcome for an
explicit empty product selection, the shared mixed partition
withdrawal before scoring, the changed current policy at the release
boundary with the retained exchange and the permanent latch, and the
malformed envelope, latched record and borrowed-owner refusals with
zero downstream work; the caller's borrowed pin and the ordinary
no-product path stay preserved.  All synthetic and offline: the
owned loopback session over the controlled synthetic worker and the
cached synthetic CPU fixture are the only execution; the resident
session loads no model package or weights.  Bounded pytest in owned
scratch: wall 120s, CPU 60s, address space 1 GiB, one thread.
Baseline NOT_RUN.  DHA NONE.
"""
import dataclasses
import hashlib
import json
import os
import time
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_rerank_candidate_projection as projection_test  # noqa: E402
import test_rerank_pair_request as pair_test  # noqa: E402
from test_online_hybrid_product_narrowing import (  # noqa: E402
    _product_ordinal,
    _products,
    _scorer_spies,
    _terms,
    dual_product,  # noqa: F401
)
from test_private_citation_source import (  # noqa: E402
    SUPPLIED,
    VERIFIER,
    _counts,
    _install_policy,
    _publish_selection,
    _reader,
    encode_policy,
)
from test_private_online_query_pin import (  # noqa: E402
    _install_counting,
)
from test_rerank_normal_composition import (  # noqa: E402
    _transport_setup,
    MODEL_FP,
    OWNER,
    REQUEST_ID,
)

from slaif_raggedized_helper import (  # noqa: E402
    private_online_operation_admission as pooa,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_query_authority as poqa,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_query_request as porq,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_query_restrictions as poqr,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_request as por,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_request_body as rob,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_route_admission as pra,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_pin_eligibility as pppe,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_request as ppr,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as records,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_lexical_search as lexical,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_query as q,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_result_ordering as ordering,
)

SEARCH_OPERATIONS = ("search", "sources:read")
ANSWER_OPERATIONS = ("answer", "sources:read")
FULL_OPERATIONS = ("answer", "search", "sources:read")
SEARCH_PRINCIPAL = ("rrq-search", VERIFIER, SEARCH_OPERATIONS,
                    ("ctx",), ("1",), ("internal",))
ANSWER_PRINCIPAL = ("rrq-answer", VERIFIER, FULL_OPERATIONS,
                    ("ctx",), ("1",), ("internal",))
# The one trusted question text: its tokens intersect both
# retained rows' admitted term vocabularies, so the ordinary
# unfiltered witness builds the real BM25 index over the full
# reader allowance and the alpha row's subset stays indexed
# under the exact product selection.
QUESTION = "Which document talks about the hello world heading?"
MODES = frozenset({"contextual_hybrid_reranked", "lexical"})
LANGUAGES = frozenset({"sl", "en"})
MAX_RESULT_COUNT = 10
BOUNDARIES = [
    "before_encode",
    "before_encode",
    "before_retrieval",
    "before_pair_exposure",
    "before_dispatch",
    "before_return",
]
# The boundary sequence of the distinct empty exchange: no actual
# dispatch effect starts, so no dispatch boundary is served; the
# release observation still closes the sequence.
EMPTY_BOUNDARIES = [
    "before_encode",
    "before_encode",
    "before_retrieval",
    "before_pair_exposure",
    "before_return",
]


def _search_doc(**overrides):
    # The admitted search request carries no narrowing or product by
    # default: the effective corpus and product-version narrowing and
    # the optional exact product are supplied only by the witness
    # that needs them, each through the typed request owner's own
    # bounds.
    doc = {
        "question": QUESTION,
        "limit": 5,
        "retrieval_mode": "contextual_hybrid_reranked",
    }
    doc.update(overrides)
    return doc


def _answer_doc(**overrides):
    doc = _search_doc()
    doc["history"] = [
        ["user", "Kako podaljšam rezervacijo?"],
        ["assistant", "V meniju Nastavitve."],
    ]
    doc["response_language"] = "sl"
    doc.update(overrides)
    return doc


def _retained_fixture(d, tmp_path, monkeypatch):
    # The mixed-product dual pipeline keeps its store under
    # tmp_path/"product"; the retained publication helper writes the
    # third original under tmp_path/"root", the dual fixture's own
    # root, which the product pipeline does not create.
    (tmp_path / "root").mkdir(mode=0o700, exist_ok=True)
    (d, root, encoder, identity, final1, first, owner, held, reached) = (
        projection_test._setup(d, tmp_path, monkeypatch))
    source = catalog.load_retained_enriched_catalog(
        owner, d["store"], d["derived"], str(root), deadline_ms=30000)
    assert type(source) is catalog.EnrichedCatalog
    assert source.snapshot_id == final1
    assert len(source.rows) == 2
    assert sorted(_products(source).values()) == ["alpha", "beta"]
    return dict(d=d, root=root, encoder=encoder, identity=identity,
                final1=final1, first=first, owner=owner, held=held,
                reached=reached, source=source)


def _policy_documents(owner, *, withdraw=None):
    # The held publication's exact admitted membership pairs grouped
    # by the scope document in the selected policy's document rule
    # shape; the optional withdrawal removes one exact pair.
    pairs = {}
    for entry in owner.value.data.membership.entries:
        pair = (entry.revision_id, entry.source_scope_sha256)
        document = records.admit_record(
            "Scope", entry.scope_bytes).document_id
        if withdraw == (document, pair):
            continue
        pairs.setdefault(document, []).append(pair)
    return [(document, tuple(rule)) for document, rule
            in sorted(pairs.items())]


def _policy_world(tmp_path, monkeypatch, name, principal, documents):
    # One genuine current-policy world: the real current-policy
    # writer installs the exact admitted wire bytes at their
    # immutable digest name, the trusted-writer selection
    # publication names generation one, and the trusted reader with
    # its exact phase counting is returned.
    root, payload = _install_policy(tmp_path, name, [principal], documents)
    _publish_selection(root, 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    return root, payload, reader, counts


def _route_admission(doc, reader, route, end):
    # The exact factory-produced private route admission over the
    # real body parser, the real typed owner and the real fixed-end
    # typed online operation admission with the trusted route's
    # exact required operations.
    raw = json.dumps(doc).encode("utf-8")
    return pra._admit_online_route_request_fixed_end(
        raw,
        REQUEST_ID,
        route=route,
        end=end,
        reader=reader,
        supplied_bytes=SUPPLIED,
        body_ceiling_bytes=len(raw),
        max_result_count=MAX_RESULT_COUNT,
        supported_retrieval_modes=MODES,
        supported_response_languages=LANGUAGES,
    )


def _tracking_prepare(monkeypatch, boundaries):
    # Record the exact kernel boundary labels through the reviewed
    # query provider preparation, delegating the real preparation.
    real_prepare = poqa.prepare_online_query_authority

    def tracking(admission, owner, *, question, restrictions=None):
        provider = real_prepare(admission, owner, question=question,
                                restrictions=restrictions)

        def tracked(boundary, admission):
            boundaries.append(boundary)
            return provider(boundary, admission)

        return tracked

    monkeypatch.setattr(poqa, "prepare_online_query_authority", tracking)


def _counted_encode(encoder, encodes, monkeypatch, *, expected_binding=None):
    real_encode = encoder._encode_expected_identity_admitted

    def counted_encode(text, expected, admission):
        if expected_binding is not None:
            record, end, identity = expected_binding
            assert admission is record
            assert admission._end is end
            assert expected == tuple(
                identity[field] for field in ("space", "definition", "policy", "execution")
            )
        value = real_encode(text, expected, admission)
        encodes.append(text)
        return value

    def unexpected_plain_encode(_text):
        pytest.fail("admitted query reached the plain encoder")

    monkeypatch.setattr(encoder, "encode_query", unexpected_plain_encode)
    monkeypatch.setattr(encoder, "_encode_expected_identity_admitted", counted_encode)


def _observe_guarded_child_reads(encoder, counts, record, monkeypatch):
    observations = []
    session = encoder._session

    def observe(child, method, phase):
        guarded = getattr(type(child), method)

        def observed(current, value, admission, end):
            assert current is child and admission is record
            before = counts["read_selection"]
            result = guarded(current, value, admission, end)
            observations.append((phase, counts["read_selection"] - before))
            return result

        monkeypatch.setattr(type(child), method, observed)

    observe(session._tokenizer, "_encode_guarded", "tokenizer pre-write")
    observe(session._worker, "_forward_guarded", "CPU forward pre-write")
    return observations


def _recorded_dispatch(client, dispatch_ends):
    # The instance-level trusted dispatch seam records the exact
    # operation end, delegating the real bounded client exchange.
    real_rerank = client.rerank

    def recorded(request, operation_end):
        dispatch_ends.append(operation_end)
        return real_rerank(request, operation_end)

    client.rerank = recorded


def _gated_delivery(transport):
    # Bounded fixture-local condition on the real transport
    # state: the exact started operation must be acknowledged
    # running before the controlled worker delivery, or a fast
    # delivery would land on the unacknowledged start and be
    # refused as busy.  A short elapsed monotonic wait with a
    # cooperative yield covers a bounded delayed acknowledgement;
    # a terminal or unexpected state fails immediately.
    real_submit = transport.submit_result

    def submit_after_running(operation, *args):
        deadline = time.monotonic() + 2.0
        while True:
            state = transport.state(operation)
            if state == "running":
                break
            if state not in ("pending", "starting"):
                raise AssertionError(
                    "started operation in terminal or unexpected "
                    "state before worker delivery; transport state: %r"
                    % (state,))
            if time.monotonic() >= deadline:
                raise AssertionError(
                    "started operation not acknowledged running "
                    "before worker delivery; transport state: %r"
                    % (state,))
            time.sleep(0.01)
        return real_submit(operation, *args)

    transport.submit_result = submit_after_running


_MISSING = object()


def _run(fx, admission, composition, *, owner_arg=_MISSING,
         encoder_arg=_MISSING, originals_arg=_MISSING):
    # The one private bounded retained query composition over the
    # borrowed fixture pin, encoder and stores; an omitted argument
    # takes the fixture value, while an explicit None is forwarded
    # to the composition as the exact missing input.
    if owner_arg is _MISSING:
        owner_arg = fx["owner"]
    if encoder_arg is _MISSING:
        encoder_arg = fx["encoder"]
    if originals_arg is _MISSING:
        originals_arg = fx["d"]["store"]
    return porq._execute_admitted_online_query_route(
        admission,
        owner_arg,
        originals_arg,
        fx["d"]["derived"],
        str(fx["root"]),
        encoder_arg,
        composition=composition,
    )


def test_search_route_grant_runs_the_ordinary_retained_query(
        dual_product, tmp_path, monkeypatch):  # noqa: F811
    """The exact factory-produced search route grant runs the
    ordinary retained search at the same original end: the full
    reader allowance, the real reviewed provider at every kernel
    boundary, the same end on the trusted dispatch and the private
    socket exchange, with the held pin intact and the record
    preserved."""
    fx = _retained_fixture(dual_product, tmp_path, monkeypatch)
    _d, _root, encoder = fx["d"], fx["root"], fx["encoder"]
    owner, held, reached, source = (
        fx["owner"], fx["held"], fx["reached"], fx["source"])
    try:
        documents = _policy_documents(owner)
        reader = None
        policy_root, payload, reader, counts = _policy_world(
            tmp_path, monkeypatch, "policy-search", SEARCH_PRINCIPAL,
            documents)
        end = time.monotonic() + 30.0
        admission = _route_admission(
            _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
        # The exact factory-produced bounded envelope: the
        # trusted server request identity, the chosen route, the
        # admitted immutable fields, the exact bounded policy
        # operation admission and the original end, preserved
        # with no relative reset.
        assert type(admission) is pra.OnlineRouteAdmission
        assert admission.request_id == REQUEST_ID
        assert admission.route is rob.OnlineRoute.SEARCH
        assert type(admission.request) is por.OnlineSearchRequest
        assert admission.request.question == QUESTION
        assert admission.end == end
        operation = admission.operation
        assert type(operation) is pooa.OnlineOperationAdmission
        assert operation.required_operations == SEARCH_OPERATIONS
        record = operation.admission
        assert type(record) is ppr.PolicyRequestAdmission
        # The record is bound to the matched current selected
        # principal under the same one end.
        assert record.principal_id == "rrq-search"
        assert record.operations == SEARCH_OPERATIONS
        assert record._end == end
        assert record._owner_pid == os.getpid()
        assert record._invalid is False
        assert counts == {
            "capture": 1,
            "read_selection": 1,
            "admit": 1,
            "match": 1,
            "match_operations": [SEARCH_OPERATIONS],
        }
        boundaries = []
        _tracking_prepare(monkeypatch, boundaries)
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        dispatch_ends = []
        _recorded_dispatch(client, dispatch_ends)
        try:
            encodes = []
            _counted_encode(
                encoder, encodes, monkeypatch, expected_binding=(record, end, fx["identity"])
            )
            child_reads = _observe_guarded_child_reads(encoder, counts, record, monkeypatch)
            spies = _scorer_spies(monkeypatch)
            result = _run(fx, admission, composition)
            assert type(result) is q.RetainedRerankCompositionResult
            # The real reviewed provider serves the full kernel
            # boundary sequence, and the one original end is
            # carried unchanged to the trusted dispatch.
            assert boundaries == BOUNDARIES
            assert dispatch_ends == [end]
            query = result.query
            # The selected catalog identity is witnessed from the
            # already held source, and the ranking authority is
            # the exact admitted principal grant without any
            # restriction.
            assert query.snapshot_id == fx["final1"]
            assert query.hybrid.snapshot_id == fx["final1"]
            assert query.hybrid.catalog_id == source.catalog_id
            assert query.question_sha256 == hashlib.sha256(
                QUESTION.encode("utf-8")).hexdigest()
            grants_norm, _ = lexical._authority(record.grants, None)
            assert query.authority_sha256 == lexical._authority_hash(
                grants_norm, None)
            assert query.policy_epoch == record.policy_id[7:]
            assert encodes == [QUESTION]
            # The full reader allowance: both product rows form
            # the scorer inputs unfiltered.
            assert spies["matrix"] == [
                [source.rows[0].vector_bytes, source.rows[1].vector_bytes]]
            assert spies["index"] == [
                [_terms(source, 0), _terms(source, 1)]]
            h = query.hybrid
            kernel_hits = h.fusion.hits
            assert len(kernel_hits) == 2
            assert {hit.ordinal for hit in kernel_hits} == {0, 1}
            # The bounded stage result over the real private
            # socket: both rows are exposed as the native
            # candidate pairs under the one original end.
            assert type(result.stage) is ordering.OrderedRerankResult
            stage = result.stage
            assert stage.kind == ordering.KIND_RERANKED
            assert stage.model_fingerprint == MODEL_FP
            assert (stage.queue_seconds, stage.compute_seconds) == (
                0.001, 0.002)
            assert [(row.hit, row.rerank_score) for row in stage.hits] == [
                (kernel_hits[1], 0.5),
                (kernel_hits[0], 0.25),
            ]
            assert len(collaborator.starts) == 1
            wire = collaborator.starts[0].wire
            assert [pair.query for pair in wire.pairs] == [
                QUESTION, QUESTION]
            for index, pair in enumerate(wire.pairs):
                assert pair.passage.encode("utf-8") == source.rows[
                    kernel_hits[index].ordinal].rendered_bytes
            pair_ids = [pair.pair_id for pair in wire.pairs]
            assert transport.results(OWNER) == {
                REQUEST_ID: {
                    "scores": {
                        pair_ids[0]: 0.25,
                        pair_ids[1]: 0.5,
                    },
                    "queue_seconds": 0.001,
                    "compute_seconds": 0.002,
                }}
            # The genuine current policy is reobserved at every
            # kernel boundary: one selection reread per
            # observation, over the six kernel boundaries, on top
            # of the route entry's own cycle, plus one pre-write
            # read at each of the tokenizer and CPU forward.
            assert child_reads == [("tokenizer pre-write", 1), ("CPU forward pre-write", 1)]
            assert counts == {
                "capture": 1,
                "read_selection": 13 + 1 + 1,
                "admit": 1,
                "match": 1,
                "match_operations": [SEARCH_OPERATIONS],
            }
            # The route authority is preserved (not latched,
            # still usable) and the held pin stays intact through
            # the private effects.
            assert record._invalid is False
            assert owner.state == "ACTIVE"
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_narrowed_retained_search_composes_the_typed_restrictions(
        dual_product, tmp_path, monkeypatch):  # noqa: F811
    """The typed corpus and product-version narrowing of the admitted
    request is composed into one owned restriction snapshot and is the
    ranking authority's restriction over the same held catalog: the
    same rows stay eligible under the narrowed allowance, the query
    identity carries the composed restriction and the exchange runs at
    the same original end."""
    fx = _retained_fixture(dual_product, tmp_path, monkeypatch)
    _d, _root, encoder = fx["d"], fx["root"], fx["encoder"]
    owner, held, reached, source = (
        fx["owner"], fx["held"], fx["reached"], fx["source"])
    try:
        documents = _policy_documents(owner)
        policy_root, payload, reader, counts = _policy_world(
            tmp_path, monkeypatch, "policy-search", SEARCH_PRINCIPAL,
            documents)
        end = time.monotonic() + 30.0
        admission = _route_admission(
            _search_doc(corpus_ids=["ctx"], product_version="1"),
            reader, rob.OnlineRoute.SEARCH, end)
        record = admission.operation.admission
        assert admission.request.corpus_ids == ("ctx",)
        assert admission.request.product_version == "1"
        # The reviewed restriction composition over the exact
        # policy admission and the effective typed narrowing:
        # one owned snapshot, the same selected policy identity
        # and the same original end.
        narrowing = poqr.QueryRestrictionNarrowing(("ctx",), ("1",))
        snapshot = poqr.compose_query_restrictions(
            record, None, narrowing)
        assert type(snapshot) is poqr.QueryRestrictionSnapshot
        assert snapshot.restrictions == records.Restrictions(
            schema_version=1, corpora=("ctx",), versions=("1",))
        assert snapshot.policy_id == record.policy_id
        assert snapshot.end == end
        boundaries = []
        _tracking_prepare(monkeypatch, boundaries)
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        dispatch_ends = []
        _recorded_dispatch(client, dispatch_ends)
        try:
            encodes = []
            _counted_encode(encoder, encodes, monkeypatch)
            spies = _scorer_spies(monkeypatch)
            result = _run(fx, admission, composition)
            assert type(result) is q.RetainedRerankCompositionResult
            assert boundaries == BOUNDARIES
            assert dispatch_ends == [end]
            query = result.query
            assert query.snapshot_id == fx["final1"]
            assert query.hybrid.catalog_id == source.catalog_id
            # The composed restriction is the ranking
            # authority's restriction: a distinct query identity
            # from the ordinary no-narrowing run, over the same
            # eligible rows.
            grants_norm, restrictions_norm = lexical._authority(
                record.grants,
                records.Restrictions(
                    schema_version=1, corpora=("ctx",), versions=("1",)))
            assert query.authority_sha256 == lexical._authority_hash(
                grants_norm, restrictions_norm)
            assert query.authority_sha256 != lexical._authority_hash(
                grants_norm, None)
            assert encodes == [QUESTION]
            assert spies["matrix"] == [
                [source.rows[0].vector_bytes, source.rows[1].vector_bytes]]
            assert spies["index"] == [
                [_terms(source, 0), _terms(source, 1)]]
            h = query.hybrid
            kernel_hits = h.fusion.hits
            assert len(kernel_hits) == 2
            assert {hit.ordinal for hit in kernel_hits} == {0, 1}
            assert type(result.stage) is ordering.OrderedRerankResult
            stage = result.stage
            assert stage.kind == ordering.KIND_RERANKED
            assert [(row.hit, row.rerank_score) for row in stage.hits] == [
                (kernel_hits[1], 0.5),
                (kernel_hits[0], 0.25),
            ]
            assert len(collaborator.starts) == 1
            wire = collaborator.starts[0].wire
            pair_ids = [pair.pair_id for pair in wire.pairs]
            assert transport.results(OWNER) == {
                REQUEST_ID: {
                    "scores": {
                        pair_ids[0]: 0.25,
                        pair_ids[1]: 0.5,
                    },
                    "queue_seconds": 0.001,
                    "compute_seconds": 0.002,
                }}
            assert record._invalid is False
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_answer_route_grant_runs_the_actual_retained_query(
        dual_product, tmp_path, monkeypatch):  # noqa: F811
    """The exact factory-produced answer route grant - whose answer
    world's principal carries the broader full granted tuple, so the
    immutable owner binding is what distinguishes the route
    requirement - runs the actual retained query with the internal
    search observations at the same original end."""
    fx = _retained_fixture(dual_product, tmp_path, monkeypatch)
    _d, _root, encoder = fx["d"], fx["root"], fx["encoder"]
    owner, held, reached, source = (
        fx["owner"], fx["held"], fx["reached"], fx["source"])
    try:
        documents = _policy_documents(owner)
        policy_root, payload, reader, counts = _policy_world(
            tmp_path, monkeypatch, "policy-answer", ANSWER_PRINCIPAL,
            documents)
        end = time.monotonic() + 30.0
        admission = _route_admission(
            _answer_doc(), reader, rob.OnlineRoute.ANSWER, end)
        # The exact factory-produced bounded envelope for the
        # answer route over the same selected retained
        # publication: the record's operations field is the full
        # granted tuple, so the immutable owner binding is the
        # answer route requirement, at the same end.
        assert type(admission) is pra.OnlineRouteAdmission
        assert admission.route is rob.OnlineRoute.ANSWER
        assert type(admission.request) is por.OnlineAnswerRequest
        assert admission.end == end
        operation = admission.operation
        assert operation.required_operations == ANSWER_OPERATIONS
        record = operation.admission
        assert record.principal_id == "rrq-answer"
        assert record.operations == FULL_OPERATIONS
        assert record._end == end
        assert record._owner_pid == os.getpid()
        assert record._invalid is False
        assert counts == {
            "capture": 1,
            "read_selection": 1,
            "admit": 1,
            "match": 1,
            "match_operations": [ANSWER_OPERATIONS],
        }
        boundaries = []
        _tracking_prepare(monkeypatch, boundaries)
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        dispatch_ends = []
        _recorded_dispatch(client, dispatch_ends)
        try:
            encodes = []
            _counted_encode(
                encoder, encodes, monkeypatch, expected_binding=(record, end, fx["identity"])
            )
            spies = _scorer_spies(monkeypatch)
            result = _run(fx, admission, composition)
            # The genuine answer-only route runs the actual
            # retained query: the full kernel boundary sequence
            # under the internal search observation, the full
            # reader allowance, the trusted dispatch at the same
            # end and the private socket exchange.
            assert type(result) is q.RetainedRerankCompositionResult
            assert boundaries == BOUNDARIES
            assert dispatch_ends == [end]
            query = result.query
            assert query.snapshot_id == fx["final1"]
            assert query.hybrid.catalog_id == source.catalog_id
            assert query.question_sha256 == hashlib.sha256(
                QUESTION.encode("utf-8")).hexdigest()
            grants_norm, _ = lexical._authority(record.grants, None)
            assert query.authority_sha256 == lexical._authority_hash(
                grants_norm, None)
            assert query.policy_epoch == record.policy_id[7:]
            assert encodes == [QUESTION]
            assert spies["matrix"] == [
                [source.rows[0].vector_bytes, source.rows[1].vector_bytes]]
            h = query.hybrid
            kernel_hits = h.fusion.hits
            assert len(kernel_hits) == 2
            assert {hit.ordinal for hit in kernel_hits} == {0, 1}
            assert type(result.stage) is ordering.OrderedRerankResult
            stage = result.stage
            assert stage.kind == ordering.KIND_RERANKED
            assert stage.model_fingerprint == MODEL_FP
            assert [(row.hit, row.rerank_score) for row in stage.hits] == [
                (kernel_hits[1], 0.5),
                (kernel_hits[0], 0.25),
            ]
            assert len(collaborator.starts) == 1
            wire = collaborator.starts[0].wire
            pair_ids = [pair.pair_id for pair in wire.pairs]
            assert transport.results(OWNER) == {
                REQUEST_ID: {
                    "scores": {
                        pair_ids[0]: 0.25,
                        pair_ids[1]: 0.5,
                    },
                    "queue_seconds": 0.001,
                    "compute_seconds": 0.002,
                }}
            assert record._invalid is False
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_product_selection_reuses_the_reviewed_product_path(
        dual_product, tmp_path, monkeypatch):  # noqa: F811
    """The admitted request's exact product selects the reviewed
    private product hybrid path over the same held catalog: the
    competing other product stays out of both scorer inputs and the
    native candidate pairs, and the exchange runs at the same
    original end."""
    fx = _retained_fixture(dual_product, tmp_path, monkeypatch)
    _d, _root, encoder = fx["d"], fx["root"], fx["encoder"]
    owner, held, reached, source = (
        fx["owner"], fx["held"], fx["reached"], fx["source"])
    try:
        documents = _policy_documents(owner)
        policy_root, payload, reader, counts = _policy_world(
            tmp_path, monkeypatch, "policy-search", SEARCH_PRINCIPAL,
            documents)
        end = time.monotonic() + 30.0
        admission = _route_admission(
            _search_doc(product="alpha"), reader, rob.OnlineRoute.SEARCH,
            end)
        record = admission.operation.admission
        assert admission.request.product == "alpha"
        assert admission.request.corpus_ids is None
        assert admission.request.product_version is None
        boundaries = []
        _tracking_prepare(monkeypatch, boundaries)
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        dispatch_ends = []
        _recorded_dispatch(client, dispatch_ends)
        try:
            encodes = []
            _counted_encode(
                encoder, encodes, monkeypatch, expected_binding=(record, end, fx["identity"])
            )
            spies = _scorer_spies(monkeypatch)
            result = _run(fx, admission, composition)
            assert type(result) is q.RetainedRerankCompositionResult
            assert boundaries == BOUNDARIES
            assert dispatch_ends == [end]
            query = result.query
            assert query.snapshot_id == fx["final1"]
            assert query.hybrid.catalog_id == source.catalog_id
            # Only the selected row: the competing product never
            # enters the dense matrix or the BM25 index.
            sel = _product_ordinal(source, "alpha")
            assert spies["matrix"] == [[source.rows[sel].vector_bytes]]
            assert spies["index"] == [[_terms(source, sel)]]
            assert len(spies["score"]) == 1
            h = query.hybrid
            assert [hit.ordinal for hit in h.dense.hits] == [sel]
            assert [hit.ordinal for hit in h.lexical.hits] == [sel]
            hits = h.fusion.hits
            assert len(hits) == 1
            assert hits[0].ordinal == sel
            assert hits[0].scope_bytes == source.rows[sel].scope_bytes
            assert hits[0].original_chunk_bytes == source.rows[
                sel].chunk_bytes
            # The bounded stage result: only the selected
            # product's row is exposed as the native candidate
            # pair.
            assert type(result.stage) is ordering.OrderedRerankResult
            stage = result.stage
            assert stage.kind == ordering.KIND_RERANKED
            assert [(row.hit.ordinal, row.rerank_score)
                    for row in stage.hits] == [(sel, 0.25)]
            assert len(collaborator.starts) == 1
            wire = collaborator.starts[0].wire
            assert [pair.query for pair in wire.pairs] == [QUESTION]
            assert wire.pairs[0].passage.encode("utf-8") == source.rows[
                sel].rendered_bytes
            assert transport.results(OWNER) == {
                REQUEST_ID: {
                    "scores": {wire.pairs[0].pair_id: 0.25},
                    "queue_seconds": 0.001,
                    "compute_seconds": 0.002,
                }}
            assert encodes == [QUESTION]
            assert record._invalid is False
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_explicit_empty_product_selection_keeps_the_empty_outcome(
        dual_product, tmp_path, monkeypatch):  # noqa: F811
    """An explicit empty product selection keeps the existing honest
    empty outcome and starts neither scorer nor the private rerank
    exchange, with the full kernel boundary sequence still served by
    the real reviewed provider at the same original end."""
    fx = _retained_fixture(dual_product, tmp_path, monkeypatch)
    _d, _root, encoder = fx["d"], fx["root"], fx["encoder"]
    owner, held, reached, source = (
        fx["owner"], fx["held"], fx["reached"], fx["source"])
    try:
        documents = _policy_documents(owner)
        policy_root, payload, reader, counts = _policy_world(
            tmp_path, monkeypatch, "policy-search", SEARCH_PRINCIPAL,
            documents)
        end = time.monotonic() + 30.0
        admission = _route_admission(
            _search_doc(product="gamma"), reader, rob.OnlineRoute.SEARCH,
            end)
        record = admission.operation.admission
        boundaries = []
        _tracking_prepare(monkeypatch, boundaries)
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        dispatch_ends = []
        _recorded_dispatch(client, dispatch_ends)
        try:
            encodes = []
            _counted_encode(encoder, encodes, monkeypatch)
            spies = _scorer_spies(monkeypatch)
            result = _run(fx, admission, composition)
            assert type(result) is q.RetainedRerankCompositionResult
            # The distinct empty interaction: the stage result is
            # absent and the one original end is still carried
            # across the empty exchange's boundary sequence: no
            # private rerank exchange starts, so no dispatch
            # boundary is served.
            assert result.stage is None
            assert boundaries == EMPTY_BOUNDARIES
            assert dispatch_ends == []
            # No scoring at all: no dense matrix, no BM25 index
            # or scorer; the query is still encoded once.
            assert encodes == [QUESTION]
            assert spies["matrix"] == [] and spies["index"] == []
            assert spies["score"] == []
            h = result.query.hybrid
            assert h.fusion.hits == ()
            assert (h.dense.eligible, h.dense.selected,
                    h.dense.returned) == (0, 0, 0)
            assert h.dense.allowed_partition_counts == ()
            assert (h.lexical.eligible, h.lexical.matching,
                    h.lexical.selected, h.lexical.returned) == (0, 0, 0, 0)
            assert h.lexical.partitions == ()
            fr = h.fusion
            assert (fr.dense_input_rows, fr.lexical_input_rows,
                    fr.unique_candidates, fr.overlap_candidates,
                    fr.returned) == (0, 0, 0, 0, 0)
            assert not fr.global_cap_applied
            assert (fr.dense_status, fr.lexical_status,
                    fr.degraded) == ("COMPLETE", "COMPLETE", False)
            assert h.catalog_id == source.catalog_id
            # The private rerank exchange never started.
            assert collaborator.starts == []
            assert transport.live_operations() == ()
            assert transport.results(OWNER) == {}
            assert record._invalid is False
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_current_selected_mixed_partition_withdrawal_refuses_before_scoring(
        dual_product, tmp_path, monkeypatch):  # noqa: F811
    """The current selected policy's withdrawal of the retained
    partition's admitted pair makes the shared mixed partition
    unavailable: the conservative decision refuses before scoring,
    the selected policy is unchanged (nothing latches) and no
    downstream work runs."""
    fx = _retained_fixture(dual_product, tmp_path, monkeypatch)
    d, _root, encoder = fx["d"], fx["root"], fx["encoder"]
    owner, held, reached, source = (
        fx["owner"], fx["held"], fx["reached"], fx["source"])
    try:
        # Both product rows share the one retained partition, and the
        # held publication's membership binds the exact admitted
        # pairs the genuine selected policy must admit.
        for row in source.rows:
            assert json.loads(
                row.declaration_bytes)["partition_id"] == d["partition"]
        entries = owner.value.data.membership.entries
        assert entries
        withdrawn_doc = records.admit_record(
            "Scope", entries[0].scope_bytes).document_id
        withdrawn_pair = (entries[0].revision_id, entries[0].source_scope_sha256)
        documents = _policy_documents(owner,
                                      withdraw=(withdrawn_doc, withdrawn_pair))
        policy_root, payload, reader, counts = _policy_world(
            tmp_path, monkeypatch, "policy-withdrawn", SEARCH_PRINCIPAL,
            documents)
        end = time.monotonic() + 30.0
        admission = _route_admission(
            _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
        record = admission.operation.admission
        assert record._invalid is False
        boundaries = []
        _tracking_prepare(monkeypatch, boundaries)
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            encodes = []
            _counted_encode(encoder, encodes, monkeypatch)
            spies = _scorer_spies(monkeypatch)
            with pytest.raises(q.ScopeUnavailableError) as error:
                _run(fx, admission, composition)
            assert str(error.value) == "query scope unavailable"
            assert error.value.__cause__ is None
            assert error.value.__context__ is None
            # The conservative decision precedes scoring: the
            # first policy boundary is observed, no encoding, no
            # matrix, no index, no dispatch and no socket
            # activity.
            assert boundaries == ["before_encode"]
            assert encodes == []
            assert spies["matrix"] == [] and spies["index"] == []
            assert spies["score"] == []
            assert collaborator.starts == []
            assert transport.results(OWNER) == {}
            # The current selected policy is unchanged: the
            # genuine rereads succeed and the record is not
            # latched.
            assert counts["read_selection"] == 3
            assert record._invalid is False
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_policy_change_before_release_refuses_after_the_exchange(
        dual_product, tmp_path, monkeypatch):  # noqa: F811
    """A changed current policy at the release boundary - published
    at the actual dispatch - refuses before release with the
    fail-closed behavior: the actual exchange happened and is
    retained on the private socket, the release observation's genuine
    reread detects the change and latches the record invalid
    permanently, and the held pin stays intact."""
    fx = _retained_fixture(dual_product, tmp_path, monkeypatch)
    _d, _root, encoder = fx["d"], fx["root"], fx["encoder"]
    owner, held, reached, _source = (
        fx["owner"], fx["held"], fx["reached"], fx["source"])
    try:
        documents = _policy_documents(owner)
        policy_root, payload, reader, counts = _policy_world(
            tmp_path, monkeypatch, "policy-search", SEARCH_PRINCIPAL,
            documents)
        end = time.monotonic() + 30.0
        admission = _route_admission(
            _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
        record = admission.operation.admission
        assert record._invalid is False
        boundaries = []
        _tracking_prepare(monkeypatch, boundaries)
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        dispatch_ends = []
        _recorded_dispatch(client, dispatch_ends)
        # The changed current selection: the same admitted
        # principal without the catalog's document rules,
        # published by the trusted writer at the actual dispatch
        # and observed by the release boundary's genuine reread.
        changed_payload = encode_policy([SEARCH_PRINCIPAL], [])
        assert changed_payload != payload
        real_start = collaborator.start

        def start_with_change(work):
            # The genuine publication lands at the actual
            # dispatch, before the work is enqueued for the
            # controlled worker.
            _publish_selection(policy_root, 2, changed_payload)
            real_start(work)

        collaborator.start = start_with_change
        _gated_delivery(transport)
        try:
            encodes = []
            _counted_encode(encoder, encodes, monkeypatch)
            _spies = _scorer_spies(monkeypatch)
            with pytest.raises(q.PinnedQueryError) as error:
                _run(fx, admission, composition)
            assert str(error.value) == "pinned query refused"
            assert error.value.__cause__ is None
            assert error.value.__context__ is None
            # The same current policy holds through exposure and
            # dispatch and changes at the release boundary: the
            # actual exchange happened before the release
            # refusal.
            assert boundaries == BOUNDARIES
            assert dispatch_ends == [end]
            assert encodes == [QUESTION]
            assert len(collaborator.starts) == 1
            wire = collaborator.starts[0].wire
            pair_ids = [pair.pair_id for pair in wire.pairs]
            assert transport.results(OWNER) == {
                REQUEST_ID: {
                    "scores": {
                        pair_ids[0]: 0.25,
                        pair_ids[1]: 0.5,
                    },
                    "queue_seconds": 0.001,
                    "compute_seconds": 0.002,
                }}
            # The release observation's genuine reread detects
            # the changed selection and latches the record
            # invalid permanently; the full five prior boundary
            # observations plus the route cycle and the failed
            # release reread account for 12 reads, with one additional
            # pre-write read each at the tokenizer and CPU forward.
            assert counts["read_selection"] == 12 + 1 + 1
            assert record._invalid is True
            assert owner.state == "ACTIVE"
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_bounded_delayed_acknowledgement_reaches_the_completed_exchange(
        dual_product, tmp_path, monkeypatch):  # noqa: F811
    """A bounded delayed start acknowledgement - the exact operation
    held in STARTING across the controlled worker's enqueue - still
    reaches the genuine completed socket exchange and the final
    revocation latch: the delivery gate waits on the real transport
    state with a short elapsed monotonic wait and a cooperative
    yield, the actual exchange is retained on the private socket,
    and the release observation's genuine reread refuses the
    changed selection and latches the record invalid permanently,
    with the held pin intact."""
    fx = _retained_fixture(dual_product, tmp_path, monkeypatch)
    _d, _root, encoder = fx["d"], fx["root"], fx["encoder"]
    owner, held, reached, _source = (
        fx["owner"], fx["held"], fx["reached"], fx["source"])
    try:
        documents = _policy_documents(owner)
        policy_root, payload, reader, counts = _policy_world(
            tmp_path, monkeypatch, "policy-search", SEARCH_PRINCIPAL,
            documents)
        end = time.monotonic() + 30.0
        admission = _route_admission(
            _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
        record = admission.operation.admission
        assert record._invalid is False
        boundaries = []
        _tracking_prepare(monkeypatch, boundaries)
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        dispatch_ends = []
        _recorded_dispatch(client, dispatch_ends)
        # The changed current selection: the same admitted
        # principal without the catalog's document rules,
        # published by the trusted writer at the actual dispatch
        # and observed by the release boundary's genuine reread.
        changed_payload = encode_policy([SEARCH_PRINCIPAL], [])
        assert changed_payload != payload
        real_start = collaborator.start

        def start_delayed_ack(work):
            # The genuine publication lands at the actual
            # dispatch, before the work is enqueued for the
            # controlled worker; the ownership component
            # acknowledges the start only after the start effect
            # returns, so the bounded delay below holds the exact
            # operation in STARTING across the worker's enqueue.
            _publish_selection(policy_root, 2, changed_payload)
            real_start(work)
            time.sleep(0.1)

        collaborator.start = start_delayed_ack
        _gated_delivery(transport)
        try:
            encodes = []
            _counted_encode(encoder, encodes, monkeypatch)
            _spies = _scorer_spies(monkeypatch)
            with pytest.raises(q.PinnedQueryError) as error:
                _run(fx, admission, composition)
            assert str(error.value) == "pinned query refused"
            assert error.value.__cause__ is None
            assert error.value.__context__ is None
            # The delayed acknowledgement still lets the worker
            # delivery land on the acknowledged running state: the
            # actual exchange happened before the release refusal.
            assert boundaries == BOUNDARIES
            assert dispatch_ends == [end]
            assert encodes == [QUESTION]
            assert len(collaborator.starts) == 1
            wire = collaborator.starts[0].wire
            pair_ids = [pair.pair_id for pair in wire.pairs]
            assert transport.results(OWNER) == {
                REQUEST_ID: {
                    "scores": {
                        pair_ids[0]: 0.25,
                        pair_ids[1]: 0.5,
                    },
                    "queue_seconds": 0.001,
                    "compute_seconds": 0.002,
                }}
            # The release observation's genuine reread detects
            # the changed selection and latches the record
            # invalid permanently; the full five prior boundary
            # observations plus the route cycle and the failed
            # release reread account for 12 reads, with one additional
            # pre-write read each at the tokenizer and CPU forward.
            assert counts["read_selection"] == 12 + 1 + 1
            assert record._invalid is True
            assert owner.state == "ACTIVE"
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_invalid_context_refuses_with_zero_downstream_work(
        dual_product, tmp_path, monkeypatch):  # noqa: F811
    """A malformed route authority, a disagreeing bound request
    context, an incoherent operation envelope, a latched record, a
    closed or foreign borrowed pin, a non-open encoder or a
    non-store original each refuse with the fixed content-free
    refusal and zero downstream work: no policy reread beyond the
    route cycle, no encoding, no scoring, no dispatch and no socket
    activity, with the caller's borrowed pin untouched."""
    fx = _retained_fixture(dual_product, tmp_path, monkeypatch)
    _d, _root, encoder = fx["d"], fx["root"], fx["encoder"]
    owner, held, reached, _source = (
        fx["owner"], fx["held"], fx["reached"], fx["source"])
    try:
        documents = _policy_documents(owner)
        policy_root, payload, reader, counts = _policy_world(
            tmp_path, monkeypatch, "policy-search", SEARCH_PRINCIPAL,
            documents)
        end = time.monotonic() + 30.0
        admission = _route_admission(
            _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
        record = admission.operation.admission
        after_admission = dict(counts)
        boundaries = []
        _tracking_prepare(monkeypatch, boundaries)
        runtime, definition = pair_test.native_fixture(tmp_path)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(tmp_path, definition, runtime)
        try:
            encodes = []
            _counted_encode(encoder, encodes, monkeypatch)
            spies = _scorer_spies(monkeypatch)
            re_admissions = []
            real_isolated = pppe._isolated_policy_snapshot

            def counted_isolated(admission):
                re_admissions.append(admission)
                return real_isolated(admission)

            monkeypatch.setattr(
                pppe, "_isolated_policy_snapshot", counted_isolated)

            def _refuse(envelope, owner_arg=None, encoder_arg=None,
                        originals_arg=None, composition_arg=None):
                with pytest.raises(q.PinnedQueryError) as excinfo:
                    _run(fx, envelope,
                         composition if composition_arg is None
                         else composition_arg,
                         owner_arg=owner_arg, encoder_arg=encoder_arg,
                         originals_arg=originals_arg)
                value = excinfo.value
                assert value.args == ("pinned query refused",)
                assert value.__cause__ is None
                assert value.__context__ is None
                # The refusal precedes any policy re-admission,
                # any provider work and any query effect: zero
                # policy re-admissions, zero rereads beyond the
                # route cycle, zero encoding, zero scoring, zero
                # dispatch, zero socket activity and the
                # borrowed pin untouched.
                assert re_admissions == []
                assert counts == after_admission
                assert boundaries == []
                assert encodes == []
                assert spies["matrix"] == [] and spies["index"] == []
                assert spies["score"] == []
                assert collaborator.starts == []
                assert transport.results(OWNER) == {}
                assert owner.check() == held

            operation = admission.operation
            # The admitted route is answer while the owner
            # binding and the exact search request shape do not
            # agree with the envelope.
            _refuse(dataclasses.replace(admission,
                                        route=rob.OnlineRoute.ANSWER))
            # The owner binding drops sources:read: not the exact
            # trusted route operation pair.
            _refuse(dataclasses.replace(
                admission,
                operation=dataclasses.replace(
                    operation, required_operations=("search",))))
            # The owner binding is broader than the trusted route
            # pair for the admitted route.
            _refuse(dataclasses.replace(
                admission,
                operation=dataclasses.replace(
                    operation, required_operations=FULL_OPERATIONS)))
            # The policy operation admission is missing: a bare
            # legacy record where the exact operation admission is
            # required.
            _refuse(dataclasses.replace(admission, operation=record))
            # The legacy record is missing from the operation
            # admission.
            operation_bad = dataclasses.replace(
                operation, required_operations=SEARCH_OPERATIONS)
            object.__setattr__(operation_bad, "admission", None)
            _refuse(dataclasses.replace(admission, operation=operation_bad))
            # The route admission itself is missing: the bare
            # operation binding is not the factory envelope.
            _refuse(operation)
            # The owned admission end is already elapsed.
            _refuse(dataclasses.replace(
                admission, end=time.monotonic() - 1.0))
            # The owned admission end is not the exact finite
            # float.
            _refuse(dataclasses.replace(admission, end=30.0))
            # The envelope end is a valid finite future end
            # different from the retained record's own end.
            _refuse(dataclasses.replace(admission, end=end + 5.0))
            # The bound request context disagrees: the prepared
            # composition carries an exact request ID different
            # from the trusted route admission's own.
            _refuse(admission, composition_arg=dataclasses.replace(
                composition, request_id="req-rrq-mismatch"))
            # The operation envelope is answer-shaped while the
            # genuine policy admission is search-only: the fixed
            # route pair is not covered by the matched principal's
            # admitted operations in the verified selected policy.
            answer_request = por.OnlineAnswerRequest(
                route=rob.OnlineRoute.ANSWER,
                question=admission.request.question,
                corpus_ids=admission.request.corpus_ids,
                product=admission.request.product,
                product_version=admission.request.product_version,
                limit=admission.request.limit,
                retrieval_mode=admission.request.retrieval_mode,
                history=(("user", "Kako podaljšam rezervacijo?"),),
                response_language="sl",
            )
            _refuse(dataclasses.replace(
                admission,
                route=rob.OnlineRoute.ANSWER,
                request=answer_request,
                operation=dataclasses.replace(
                    operation, required_operations=ANSWER_OPERATIONS)))
            # The retained record is latched invalid.
            object.__setattr__(record, "_invalid", True)
            try:
                _refuse(admission)
            finally:
                object.__setattr__(record, "_invalid", False)
            # The borrowed pin is not an active owner.
            dormant = pin.PinOwner()
            dormant.close()
            assert dormant.state == "CLOSED"
            _refuse(admission, owner_arg=dormant)
            # The borrowed pin is missing.
            _refuse(admission, owner_arg=None)
            # The resident encoder is not open.
            _refuse(admission, encoder_arg=None)
            # The original store is not the exact opened store.
            _refuse(admission, originals_arg=None)
            # The genuine authority still runs a valid retained
            # query: the full kernel boundary sequence, the
            # trusted dispatch at the same end and the private
            # socket exchange.
            result = _run(fx, admission, composition)
            assert type(result) is q.RetainedRerankCompositionResult
            assert boundaries == BOUNDARIES
            assert len(re_admissions) == 1
            assert result.query.snapshot_id == fx["final1"]
            assert type(result.stage) is ordering.OrderedRerankResult
            assert record._invalid is False
            assert owner.check() == held
        finally:
            client.close()
            transport.close()
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached
    finally:
        if owner.state != "CLOSED":
            owner.close()
        encoder.close()


def test_retained_kernel_refuses_malformed_or_mismatched_policy_admission(
    dual_product, tmp_path, monkeypatch,  # noqa: F811
):
    fx = _retained_fixture(dual_product, tmp_path, monkeypatch)
    owner, encoder = fx["owner"], fx["encoder"]
    try:
        _, _, reader, counts = _policy_world(
            tmp_path, monkeypatch, "policy-search", SEARCH_PRINCIPAL, _policy_documents(owner)
        )
        end = time.monotonic() + 30.0
        route = _route_admission(_search_doc(), reader, rob.OnlineRoute.SEARCH, end)
        record = route.operation.admission
        observed = dict(counts)

        def unexpected(*_args, **_kwargs):
            pytest.fail("invalid admission reached a retained query collaborator")

        monkeypatch.setattr(encoder, "encode_query", unexpected)
        monkeypatch.setattr(encoder, "_encode_expected_identity_admitted", unexpected)
        with monkeypatch.context() as patch:
            patch.setattr(type(owner), "check", unexpected)
            patch.setattr(q, "_normal_rerank_controls", unexpected)
            for candidate, candidate_end, state in (
                (None, end, {}),
                (object(), end, {}),
                (record, end - 1.0, {}),
                (record, end, {"_owner_pid": -1}),
                (record, end, {"_invalid": True}),
            ):
                originals = {field: getattr(record, field) for field in state}
                for field, value in state.items():
                    object.__setattr__(record, field, value)
                try:
                    with pytest.raises(q.PinnedQueryError, match="^pinned query refused$"):
                        q._search_retained_rerank_data_fixed_end(
                            fx["d"]["store"], fx["d"]["derived"], str(fx["root"]),
                            owner, encoder, QUESTION, unexpected, end=candidate_end,
                            composition=None, policy_admission=candidate,
                        )
                finally:
                    for field, value in originals.items():
                        object.__setattr__(record, field, value)
        assert counts == observed
        assert owner.check() == fx["held"]
        assert encoder._state == "open"
    finally:
        owner.close()
        encoder.close()


def test_retained_request_short_end_reaches_both_guarded_children(
    dual_product, tmp_path, monkeypatch,  # noqa: F811
):
    fx = _retained_fixture(dual_product, tmp_path, monkeypatch)
    owner, encoder = fx["owner"], fx["encoder"]
    try:
        _, _, reader, _ = _policy_world(
            tmp_path, monkeypatch, "policy-search", SEARCH_PRINCIPAL, _policy_documents(owner)
        )
        runtime, definition = pair_test.native_fixture(tmp_path)
        _, collaborator, transport, client, composition = _transport_setup(
            tmp_path, definition, runtime
        )
        try:
            session = encoder._session
            tokenizer, worker = session._tokenizer, session._worker
            encode = type(tokenizer)._encode_guarded
            forward = type(worker)._forward_guarded
            children = []

            def unexpected_plain(*_args):
                pytest.fail("admitted query reached an ordinary encoder")

            def observe_tokenizer(child, text, admission, op_end):
                assert child is tokenizer
                assert admission is record and op_end is end
                children.append("tokenizer")
                return encode(child, text, admission, op_end)

            def observe_forward(child, sequences, admission, op_end):
                assert child is worker
                assert admission is record and op_end is end
                children.append("forward")
                remaining = end - time.monotonic()
                assert 0 < remaining < 5
                time.sleep(remaining)
                return forward(child, sequences, admission, op_end)

            monkeypatch.setattr(encoder, "encode_query", unexpected_plain)
            monkeypatch.setattr(type(tokenizer), "_encode_guarded", observe_tokenizer)
            monkeypatch.setattr(type(worker), "_forward_guarded", observe_forward)
            spies = _scorer_spies(monkeypatch)
            end = time.monotonic() + 5.0
            route = _route_admission(_search_doc(), reader, rob.OnlineRoute.SEARCH, end)
            record = route.operation.admission
            with pytest.raises(q.PinnedQueryError, match="^pinned query refused$"):
                _run(fx, route, composition)
            assert children == ["tokenizer", "forward"]
            assert spies["matrix"] == spies["index"] == spies["score"] == []
            assert collaborator.starts == []
            assert transport.results(OWNER) == {}
            assert owner.check() == fx["held"]
            assert record._end is end and record._invalid is False
        finally:
            client.close()
            transport.close()
    finally:
        owner.close()
        encoder.close()
