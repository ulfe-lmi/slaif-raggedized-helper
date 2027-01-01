"""Bounded search-owner composition from the exact factory-produced
online search route admission over one guarded enriched pin
(objective 014, PAR-014-SEARCH-OWNER-A).

The one private bounded handoff
(``private_online_search_owner._execute_admitted_online_search_owner``)
from the factory-produced search route admission of
``private_online_route_admission._admit_online_route_request_fixed_end``
to the private search result DTO
(``private_online_search_result.SearchResponse``) composes, under the
real already admitted SEARCH envelope, one guarded enriched pin owned
by this owner, the reviewed admitted retained query
(``private_online_query_request._execute_admitted_online_query_route``),
the search-only current evidence authority
(``private_online_evidence_authority.
prepare_online_evidence_authority``), the actual ranked original
groups (``private_ranked_originals.project_ranked_originals``) and the
existing search response projector
(``private_online_search_result.project_search_response``): the
route's exact request ID, question, typed narrowing, selected
operation and original absolute end bind the whole operation, and the
trusted serving owner alone supplies the approved loaded stores and
root, the expected selected pointer identity and generation, the
exact opened resident encoder and prepared bound state, the exact
configured default and ceiling for result count and the established
loader declarations, while the route narrows the hit count only
through its existing typed limit.  The focused witnesses reuse the
reviewed retained source test setup and the genuine synthetic
selected enriched publications of the locked dual pipeline, whose
admitted original sources carry the distinct verified products alpha
and beta and the original source titles the excerpt seam requires,
over the bounded lower-span two-source originals with the exact
current search plus sources:read policy admission over the same
selected publication: the exact truthful authorized original hits in
the executed stage order with the literal original excerpts proven
by the independent oracle over the retained original provenance, the
composed typed narrowing carried as the evidence provider's nominal
restriction, the result limits through the typed limit and the
configured default, the ordinary empty request with no original read,
the configured labeled RRF-only output over the actual eligible
fallback, the withdrawn release publishing the changed selection at
the actual dispatch with the genuine exchange retained on the private
socket and the record latched invalid permanently, the late owned
closure crossing the original deadline before the terminal release
check, the failed acquisition at the first full-load boundary with
one ordinary cleanup failure before the descriptor close leaving
its pending cleanup to the owner's context close and the world
intact, the genuine empty release with the bound record's end
changed to a different finite deadline at the owned close refusing
before the terminal recheck with no extra authority read or
retrieval, and the forged envelope, incoherent operation binding,
standalone source-read binding, bare record, latched record, late or
mismatched end, disagreeing bound request context, count bound,
missing encoder or store and wrong expected pointer or generation
each refusing with zero downstream work, the two wrong pointer
sub-cases refusing at the guarded comparison under the owner's own
context with the idempotent close no-op on the failed start's
closed state; the owned pin is closed exactly once on every exit
path and the genuine synthetic
publications stay intact.  All synthetic and offline: the owned
loopback session over the controlled synthetic worker and the cached
synthetic CPU fixture are the only execution; the resident session
loads no model package or weights.  Bounded pytest in owned scratch:
wall 120 s, CPU 60 s, address space 1 GiB, one thread.
Baseline NOT_RUN.  DHA NONE.
"""
import dataclasses
import hashlib
import json
import os
import time
from dataclasses import asdict
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
import test_rerank_candidate_projection as projection_test  # noqa: E402
import test_rerank_pair_request as pair_test  # noqa: E402
from test_native_tokenizers import make_native  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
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
from test_private_ranked_originals import (  # noqa: E402
    SHORT_A,
    SHORT_C,
)
from test_online_hybrid_product_narrowing import (  # noqa: E402
    _product_ordinal,
    _products,
    _scorer_spies,
    _terms,
)
from test_retrieval_representation_composition import (  # noqa: E402
    make_bundle,
)
from test_enriched_snapshot_source_rows_composition import (  # noqa: E402
    _complete,
)
from test_enriched_verified_partition_composition import (  # noqa: E402
    _owners,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    DEFINITION_FINGERPRINT,
    EXECUTION_FINGERPRINT,
    SPACE_ID,
    canonical_map,
    digest,
    wire,
)
from test_rerank_normal_composition import (  # noqa: E402
    _transport_setup,
    OWNER,
    REQUEST_ID,
)

from slaif_raggedized_helper import (  # noqa: E402
    config,
)
from slaif_raggedized_helper import (  # noqa: E402
    derived_store,
)
from slaif_raggedized_helper import (  # noqa: E402
    embedding_batch_store as bs,
)
from slaif_raggedized_helper import (  # noqa: E402
    embedding_vectors,
)
from slaif_raggedized_helper import (  # noqa: E402
    enriched_retrieval as er,
)
from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_source_rows as esr,
)
from slaif_raggedized_helper import (  # noqa: E402
    ingestion_store,
)
from slaif_raggedized_helper import (  # noqa: E402
    native_tokenizers as nt,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_evidence_authority as poea,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_query_authority as poqa,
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
    private_online_search_owner as poso,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_search_result as sor,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_request as ppr,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_lexical_search as lexical,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_directory as directory,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_rows as rrs,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_selection as selection,
)
from slaif_raggedized_helper import (  # noqa: E402
    retrieval_representation as rr,
)
from slaif_raggedized_helper import (  # noqa: E402
    schema,
)
from slaif_raggedized_helper import (  # noqa: E402
    source_evidence as se,
)
from slaif_raggedized_helper import (  # noqa: E402
    vector_codec,
)
from slaif_raggedized_helper.source_admission import (  # noqa: E402
    OriginalStore,
    parse_manifest,
)

SEARCH_OPERATIONS = ("search", "sources:read")
ANSWER_OPERATIONS = ("answer", "sources:read")
FULL_OPERATIONS = ("answer", "search", "sources:read")
SEARCH_PRINCIPAL = ("so-search", VERIFIER, SEARCH_OPERATIONS,
                    ("ctx",), ("1",), ("internal",))
# The one trusted question text: its tokens intersect both
# retained rows' admitted term vocabularies, so the ordinary
# unfiltered witness builds the real BM25 index over the full
# reader allowance.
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


def _store_two_product_titled(ptmp):
    """The dual fixture's two documents over the bounded lower-span
    originals, whose admitted original sources carry the distinct
    verified products alpha and beta and the original source titles
    the original excerpt seam requires."""
    root = ptmp / "root"
    root.mkdir()
    # Each former blank line is a separate meaningful native list record.
    raw_a = SHORT_A.replace("\n\n", "\n- item\n").encode("utf-8")
    raw_c = SHORT_C.replace("\n\n", "\n- note\n").encode("utf-8")
    (root / "a").write_bytes(raw_a)
    (root / "c").write_bytes(raw_c)

    def source(name, raw, title, product):
        return dict(
            logical_id=name,
            relative_path=name,
            display_uri=f"urn:owned-{name}",
            corpus="ctx",
            access_labels=["internal"],
            processing_approved=True,
            redistribution_rights="allowed",
            media_type="text/markdown",
            product=product,
            version="1",
            size=len(raw),
            sha256=hashlib.sha256(raw).hexdigest(),
            title=title,
        )

    sources = parse_manifest(
        json.dumps(
            dict(schema_version=1,
                 sources=[source("a", raw_a, "Alpha Product", "alpha"),
                          source("c", raw_c, "Sigma Product", "beta")])
        ).encode()
    ).sources
    store = OriginalStore(ptmp / "store")
    return store, [store.admit(root, s) for s in sources]


@pytest.fixture
def short_titled_product(tmp_path, server):
    """The locked dual pipeline over the bounded lower-span
    originals, whose admitted original sources carry the distinct
    verified products alpha and beta and the source titles the
    excerpt seam requires; the row layout, partition and identities
    are the dual fixture's exact ones."""
    # The product pipeline is isolated under its own tmp_path base so
    # both published fixtures can coexist in one test.
    ptmp = tmp_path / "product"
    ptmp.mkdir(mode=0o700)
    paths, runtime, make = make_native(ptmp)
    store, (rev_a, rev_c) = _store_two_product_titled(ptmp)
    derived_root = v2._store_root(ptmp, "derived")
    derived = derived_store.Store(derived_root)
    try:
        defs = (make(paths[0], "bge_body"), make(paths[0], "bge_representation"),
                make(paths[1], "reranker_pair"))
        metadata_a, members_a, item_a, result_a = make_bundle(
            store, rev_a, defs, runtime)
        metadata_c, members_c, item_c, result_c = make_bundle(
            store, rev_c, defs, runtime)
        assert len(result_a.chunks) >= 1 and len(result_c.chunks) >= 1
        journeys = {
            "a": dict(store=store, rev_a=rev_a,
                      registry=p.Registry((rev_a,), (item_a.dependency,),
                                          item_a.blocks),
                      blocks=item_a.blocks,
                      extraction_id=item_a.dependency.extraction_id),
            "c": dict(store=store, rev_a=rev_c,
                      registry=p.Registry((rev_c,), (item_c.dependency,),
                                          item_c.blocks),
                      blocks=item_c.blocks,
                      extraction_id=item_c.dependency.extraction_id),
        }
        t_a, t_c = result_a.chunks[0], result_c.chunks[0]
        assert t_a.policy_id == t_c.policy_id
        h_a = _complete(journeys["a"], t_a, ptmp, "dual-a", derived, server)
        h_c = _complete(journeys["c"], t_c, ptmp, "dual-c", derived, server)
        assert h_a[3].status == "RUNNING" and h_c[3].status == "RUNNING"
        assert h_a[5].count("/v1/responses") == 1
        assert h_c[5].count("/v1/responses") == 1
        bundle_a_id = ingestion_store.publish(store, derived,
                                              metadata_a, members_a)
        bundle_c_id = ingestion_store.publish(store, derived,
                                              metadata_c, members_c)
        bundle_a = ingestion_store.load(store, derived, bundle_a_id)
        bundle_c = ingestion_store.load(store, derived, bundle_c_id)
        # The same partition key (corpus/version/labels) over two
        # different exact document/revision scopes.
        scope_a = bundle_a.scope.model_dump(mode="json")
        scope_c = bundle_c.scope.model_dump(mode="json")
        assert scope_a != scope_c
        assert (scope_c["corpus"], scope_c["version"], scope_c["labels"]) == \
            (scope_a["corpus"], scope_a["version"], scope_a["labels"])
        partition = schema.fingerprint(dict(
            schema=1, corpus=scope_a["corpus"], version=scope_a["version"],
            labels=scope_a["labels"]))
        # The stored-row values from the actual live owner render
        # (synthetic setup; the entry under test starts no worker).
        entries = []
        for handle, target, j, bundle, bundle_id in (
            (h_a, t_a, journeys["a"], bundle_a, bundle_a_id),
            (h_c, t_c, journeys["c"], bundle_c, bundle_c_id)):
            rep = er._owned_enriched_render(
                handle[2], handle[1].plan_bytes, handle[0],
                original=j["rev_a"], registry=j["registry"],
                approved_blocks=j["blocks"], target=target,
                grants=GRANTS_OK, restrictions=None,
                template_id=TEMPLATE_ID, policy=v2.POLICY,
                store=derived, definition=defs[1], native_runtime=runtime)
            assert rep.count == nt.count(defs[1], runtime, rep.text)
            entries.append(dict(
                chunk_id=rep.chunk_id,
                revision_id=rep.revision_id,
                extraction_id=rep.extraction_id,
                representation_id=rep.representation_id,
                rendered_sha256=rep.rendered_sha256,
                source_scope_sha256=schema.fingerprint(dict(
                    kind="embedding-source-scope-v1",
                    scope=rep.scope.model_dump(mode="json")))[7:],
                input_sha256=rep.count.input_sha256,
                token_count=rep.count.count,
                bundle_container_id=bundle_id,
                bundle_metadata_sha256=digest(bundle.metadata_json)))
        # The actual shared row-map ordering over the one partition.
        entries.sort(key=lambda r: (r["chunk_id"], r["representation_id"]))
        r0, r1 = entries
        # Distinct stored vectors; the reversed stored layout keeps the
        # batch positions independent of the wire order (batch row 0
        # holds the wire row at position 1).
        vectors = []
        for i in range(2):
            vector = np.zeros(1024, dtype="<f4")
            vector[i] = 1.0
            vectors.append(vector)
        matrix = np.stack([vectors[1], vectors[0]])
        enc = vector_codec.encode(matrix, bs.POLICY)
        header = dict(
            space_id=SPACE_ID,
            definition_fingerprint=DEFINITION_FINGERPRINT,
            representation_policy_fingerprint=schema.fingerprint(dict(
                kind=esr.ENRICHED_POLICY_KIND,
                enriched_policy=asdict(rr.EnrichedPolicy()),
                batch_policy=asdict(rr.BatchPolicy())))[7:],
            chunk_policy_fingerprint=t_a.policy_id.removeprefix("sha256:"),
            normalization_policy_id=embedding_vectors.POLICY_ID,
        )

        def stored_row(entry):
            # The stored batch row carries exactly the eight common
            # fields; the list position is the stored batch position.
            return {k: entry[k] for k in (
                "chunk_id", "revision_id", "extraction_id",
                "representation_id", "rendered_sha256",
                "source_scope_sha256", "input_sha256", "token_count")}
        batch_obj = dict(
            schema=1, kind="embedding-batch-v1",
            dependencies=dict(
                space_id=SPACE_ID, inventory_id="b" * 64,
                definition_fingerprint="c" * 64,
                execution_fingerprint=EXECUTION_FINGERPRINT,
                tokenizer_sha256=defs[1].sha256,
                representation_policy_fingerprint=header[
                    "representation_policy_fingerprint"],
                normalization_policy_id=embedding_vectors.POLICY_ID),
            rows=[stored_row(r1), stored_row(r0)],
            vector_container_sha256=enc.container_sha256,
            vector_payload_sha256=enc.payload_sha256,
            codec_policy_fingerprint=bs.POLICY.fingerprint())
        batch_metadata = wire(batch_obj)
        batch_id = bs.publish(derived, batch_metadata, enc.container)
        wire_rows = [
            rrs.Row(ordinal=0, partition_id=partition, partition_row=0,
                    chunk_id=r0["chunk_id"], revision_id=r0["revision_id"],
                    extraction_id=r0["extraction_id"],
                    representation_id=r0["representation_id"],
                    rendered_sha256=r0["rendered_sha256"],
                    source_scope_sha256=r0["source_scope_sha256"],
                    input_sha256=r0["input_sha256"],
                    token_count=r0["token_count"],
                    bundle_container_id=r0["bundle_container_id"],
                    bundle_metadata_sha256=r0["bundle_metadata_sha256"],
                    batch_container_id=batch_id,
                    batch_metadata_sha256=digest(batch_metadata),
                    batch_row=1,
                    execution_fingerprint=EXECUTION_FINGERPRINT),
            rrs.Row(ordinal=1, partition_id=partition, partition_row=1,
                    chunk_id=r1["chunk_id"], revision_id=r1["revision_id"],
                    extraction_id=r1["extraction_id"],
                    representation_id=r1["representation_id"],
                    rendered_sha256=r1["rendered_sha256"],
                    source_scope_sha256=r1["source_scope_sha256"],
                    input_sha256=r1["input_sha256"],
                    token_count=r1["token_count"],
                    bundle_container_id=r1["bundle_container_id"],
                    bundle_metadata_sha256=r1["bundle_metadata_sha256"],
                    batch_container_id=batch_id,
                    batch_metadata_sha256=digest(batch_metadata),
                    batch_row=0,
                    execution_fingerprint=EXECUTION_FINGERPRINT),
        ]
        map_bytes = canonical_map(header, wire_rows)
        yield dict(
            store=store, derived=derived,
            derived_root=derived_root, store_root=store.root,
            journeys=journeys, targets=dict(a=t_a, c=t_c),
            handles=dict(a=h_a, c=h_c),
            bundles=dict(a=bundle_a, c=bundle_c),
            partition=partition,
            matrix=matrix, vectors=vectors,
            batch_id=batch_id, batch_metadata=batch_metadata,
            wire_rows=wire_rows, header=header, map_bytes=map_bytes,
            defs=defs, runtime=runtime)
    finally:
        derived.close()
        store.close()


@pytest.fixture
def search_owner_world(short_titled_product, tmp_path, monkeypatch):
    """One genuine final retained enriched publication under its
    generation-1 selection, over the titled short product world; the
    legacy fixture pin is closed before any witness so the guarded
    owner pin never coexists with it, and the retained held data,
    membership entries and loaded catalog stay available for the
    independent oracle."""
    d = short_titled_product
    # The retained publication helper writes the third original under
    # tmp_path/"root", which the product pipeline does not create.
    (tmp_path / "root").mkdir(mode=0o700, exist_ok=True)
    (d, root, encoder, identity, final1, first, owner, held, reached) = (
        projection_test._setup(d, tmp_path, monkeypatch))
    try:
        source = catalog.load_retained_enriched_catalog(
            owner, d["store"], d["derived"], str(root), deadline_ms=30000)
        assert type(source) is catalog.EnrichedCatalog
        assert source.snapshot_id == final1
        assert len(source.rows) == 2
        assert sorted(_products(source).values()) == ["alpha", "beta"]
        # The membership binds the exact admitted pairs of the two
        # enriched product documents and the explicitly selected
        # third original, which carries no enriched row.
        entries = tuple(owner.value.data.membership.entries)
        assert len(entries) == 3
        owner.close()
        assert owner.state == "CLOSED"
    except BaseException:
        if owner.state != "CLOSED":
            owner.close()
        raise
    yield dict(
        d=d, root=root, encoder=encoder, identity=identity,
        final1=final1, first=first, held=held, reached=reached,
        membership_entries=entries, source=source)
    if owner.state != "CLOSED":
        owner.close()
    encoder.close()


def _policy_documents(entries, *, withdraw=None):
    # The held publication's exact admitted membership pairs grouped
    # by the scope document in the selected policy's document rule
    # shape; the optional withdrawal removes one exact pair.
    pairs = {}
    for entry in entries:
        pair = (entry.revision_id, entry.source_scope_sha256)
        document = p.admit_record(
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


def _run(fx, admission, composition, *, default_result_count=4,
         encoder_arg="fixture", originals_arg="fixture",
         composition_arg=None, expected_snapshot_id="fixture",
         expected_generation=1):
    # The one private bounded search-owner composition over the
    # fixture stores, root and encoder; the "fixture" sentinel takes
    # the fixture value for the encoder, stores and pointer identity,
    # while an explicit None is forwarded to the composition as the
    # exact missing input.
    d = fx["d"]
    if composition_arg is None:
        composition_arg = composition
    if originals_arg == "fixture":
        originals_arg = d["store"]
    if expected_snapshot_id == "fixture":
        expected_snapshot_id = fx["final1"]
    encoder = fx["encoder"] if encoder_arg == "fixture" else encoder_arg
    return poso._execute_admitted_online_search_owner(
        admission,
        originals_arg,
        d["derived"],
        str(fx["root"]),
        encoder,
        composition=composition_arg,
        expected_snapshot_id=expected_snapshot_id,
        expected_generation=expected_generation,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
        default_result_count=default_result_count,
        max_result_count=MAX_RESULT_COUNT,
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


def _tracking_evidence(monkeypatch, preps, calls):
    # Record the evidence provider preparations and the exact
    # (stage, source-identity) calls, delegating the real provider.
    real_prepare = poea.prepare_online_evidence_authority

    def tracking(operation, owner, *, restrictions=None):
        provider = real_prepare(operation, owner,
                                restrictions=restrictions)
        preps.append(restrictions)

        def tracked(stage, excerpt_admission, key):
            calls.append((stage, key))
            return provider(stage, excerpt_admission, key)

        return tracked

    monkeypatch.setattr(poea, "prepare_online_evidence_authority",
                        tracking)


def _counting_compose(monkeypatch, calls):
    # Record the exact typed narrowings passed to the reviewed query
    # restriction composition, delegating the real composition.
    real_compose = poqr.compose_query_restrictions

    def counted(record, restrictions, narrowing):
        value = real_compose(record, restrictions, narrowing)
        calls.append(narrowing)
        return value

    monkeypatch.setattr(poqr, "compose_query_restrictions", counted)


def _counted_expose(monkeypatch, exposes):
    real_expose = se.expose_retained_original_excerpt

    def counted(*args, **kwargs):
        value = real_expose(*args, **kwargs)
        exposes.append(1)
        return value

    monkeypatch.setattr(se, "expose_retained_original_excerpt", counted)


def _counting_full_loads(monkeypatch, loads):
    real_load = directory.load_enriched_directory

    def counted(*args, **kwargs):
        loads.append(1)
        return real_load(*args, **kwargs)

    monkeypatch.setattr(directory, "load_enriched_directory", counted)


def _counted_close(monkeypatch, closes):
    real_close = pin.PinOwner.close

    def counted(self):
        closes.append(self.state)
        return real_close(self)

    monkeypatch.setattr(pin.PinOwner, "close", counted)


def _late_close(monkeypatch, closes, end):
    # The owned closure only completes after the original deadline
    # has crossed, so the terminal release check observes a late
    # result; the real closure still runs to its existing outcome.
    real_close = pin.PinOwner.close

    def late(self):
        closes.append(self.state)
        while time.monotonic() < end:
            time.sleep(0.01)
        assert time.monotonic() >= end
        return real_close(self)

    monkeypatch.setattr(pin.PinOwner, "close", late)


def _counted_encode(encoder, encodes, monkeypatch):
    real_encode = encoder._encode_expected_identity_admitted

    def counted_encode(text, expected, admission):
        value = real_encode(text, expected, admission)
        encodes.append(text)
        return value

    def unexpected_plain_encode(_text):
        pytest.fail("admitted query reached the plain encoder")

    monkeypatch.setattr(encoder, "encode_query", unexpected_plain_encode)
    monkeypatch.setattr(encoder, "_encode_expected_identity_admitted", counted_encode)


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


def _source_key(source_row):
    # The explicit source identity the evidence provider receives on
    # every nested call, from the exact retained row scope.
    scope = p.admit_record("Scope", source_row.scope_bytes)
    return (scope.document_id, scope.revision_id,
            hashlib.sha256(source_row.scope_bytes).hexdigest())


def _assert_public_oracle(d, source, hit, doc_key):
    """The independent literal-byte, offset, identity and
    fragment-order oracle over the public search hit: every released
    public span is the exact native block span of the bound chunk,
    and the public excerpt is the concatenated literal native block
    text in original fragment order."""
    product = {"a": "alpha", "c": "beta"}[doc_key]
    row = source.rows[_product_ordinal(source, product)]
    journey = d["journeys"][doc_key]
    chunk = p.admit_record("Chunk", row.chunk_bytes)
    spans = [f for f in chunk.fragments if type(f) is p.SourceFragment]
    assert len(spans) == len(hit.source_spans)
    assert hit.document_id == doc_key
    blocks_by_id = {b.block_id: b for b in journey["blocks"]}
    expected_bytes = bytearray()
    for fragment, span in zip(spans, hit.source_spans):
        block = blocks_by_id[fragment.block_id]
        assert block.origin == "native" and block.kind != "visual"
        assert span.block_id == fragment.block_id
        assert (span.start, span.end) == (fragment.start, fragment.end)
        assert span.anchor == block.anchor
        expected_bytes += block.text[
            fragment.start:fragment.end].encode("utf-8")
    assert bytes(expected_bytes) == hit.excerpt

def test_search_owner_releases_the_truthful_authorized_hits(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The exact factory-produced search route grant runs the whole
    bounded owner: the one guarded pin start under the exact expected
    pointer and generation, the ordinary retained query at the same
    original end, the search-only evidence provider over the full
    reader allowance, the actual ranked original groups in the
    executed stage order and the existing response projector, with
    the literal original excerpts proven by the independent oracle
    and the owned pin closed exactly once."""
    fx = search_owner_world
    d, root, encoder = fx["d"], fx["root"], fx["encoder"]
    source = fx["source"]
    # The held publication's exact admitted products occupy the
    # two stored rows in the canonical row-map order.
    ordinal_a = _product_ordinal(source, "alpha")
    ordinal_c = _product_ordinal(source, "beta")
    assert sorted((ordinal_a, ordinal_c)) == [0, 1]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-search", SEARCH_PRINCIPAL,
        documents)
    end = time.monotonic() + 30.0
    admission = _route_admission(
        _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
    # The exact factory-produced bounded envelope: the trusted
    # server request identity, the search route, the admitted
    # immutable fields, the exact bounded policy operation
    # admission and the original end, preserved with no relative
    # reset.
    assert type(admission) is pra.OnlineRouteAdmission
    assert admission.request_id == REQUEST_ID
    assert admission.route is rob.OnlineRoute.SEARCH
    assert type(admission.request) is por.OnlineSearchRequest
    assert admission.request.question == QUESTION
    assert admission.request.limit == 5
    assert admission.end == end
    operation = admission.operation
    assert operation.required_operations == SEARCH_OPERATIONS
    record = operation.admission
    assert type(record) is ppr.PolicyRequestAdmission
    assert record.principal_id == "so-search"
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
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = pair_test.native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        spies = _scorer_spies(monkeypatch)
        response = _run(fx, admission, composition, default_result_count=4)
        assert type(response) is sor.SearchResponse
        assert (response.kind, response.status) == (
            sor.KIND_RESPONSE, sor.STATUS_SUCCESS)
        assert response.request_id == REQUEST_ID
        assert response.snapshot_id == fx["final1"]
        assert response.retrieval_mode == sor.MODE_RERANKED
        assert response.degraded is False
        assert response.degradation_reason is None
        assert (response.rerank_queue_seconds,
                response.rerank_compute_seconds) == (0.001, 0.002)
        # The full reader allowance: both product rows form the
        # scorer inputs unfiltered, and the typed limit above the
        # two-row stage releases both truthful hits.
        assert encodes == [QUESTION]
        assert spies["matrix"] == [
            [source.rows[0].vector_bytes, source.rows[1].vector_bytes]]
        assert spies["index"] == [
            [_terms(source, 0), _terms(source, 1)]]
        assert boundaries == BOUNDARIES
        assert dispatch_ends == [end]
        assert len(collaborator.starts) == 1
        wire = collaborator.starts[0].wire
        assert [pair.query for pair in wire.pairs] == [QUESTION, QUESTION]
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
        # The executed stage order over the two truthful rows: the
        # fused scores tie (each row ranks first in one modality and
        # second in the other), the canonical ordinal order breaks
        # the tie so the sigma pair is dispatched first, and the
        # deterministic worker score 0.25 times the wire index plus
        # one gives sigma 0.25 and alpha 0.5, so the stage releases
        # alpha first.
        assert len(response.hits) == 2
        hit_a, hit_c = response.hits
        assert hit_a.document_id == "a"
        assert hit_c.document_id == "c"
        assert hit_a.title == "Alpha Product"
        assert hit_c.title == "Sigma Product"
        assert (hit_a.rerank_score, hit_c.rerank_score) == (0.5, 0.25)
        assert hit_a.fused_score == hit_c.fused_score == \
            1.0 / 61 + 1.0 / 62
        # Both modalities ran for both rows: the dense scores tie at
        # the controlled unit-vector alignment, the lexical scores
        # keep alpha's lead, and no modality stays absent.
        assert hit_a.dense_score == hit_c.dense_score > 0
        assert hit_a.lexical_score > hit_c.lexical_score > 0
        # The literal original excerpts proven by the independent
        # oracle over the retained original provenance, in original
        # fragment order.
        _assert_public_oracle(d, source, hit_a, "a")
        _assert_public_oracle(d, source, hit_c, "c")
        n_a = len(hit_a.source_spans)
        n_c = len(hit_c.source_spans)
        assert n_c == n_a and 0 < n_c < 12
        assert n_a == n_c == 5
        for public_hit, key in ((hit_a, "a"), (hit_c, "c")):
            blocks = {block.block_id: block for block in d["journeys"][key]["blocks"]}
            assert all(
                blocks[span.block_id].text[span.start:span.end].strip()
                for span in public_hit.source_spans
            )
            assert sum(blocks[span.block_id].kind == "list"
                       for span in public_hit.source_spans) == 2
        # The search-only evidence provider was prepared once, with
        # no nominal restriction for the full reader allowance, and
        # served the exact per-source sequence in stage order: the
        # baseline read observation, the seam's three observations
        # per admitted excerpt and the release observation for each
        # source, alpha first.
        assert preps == [None]
        key_a = _source_key(source.rows[ordinal_a])
        key_c = _source_key(source.rows[ordinal_c])

        def tri(key):
            return [("before_read", key), ("before_read", key),
                    ("before_return", key)]

        assert evidence_calls == (
            [("before_read", key_a)]
            + [entry for _ in range(n_a) for entry in tri(key_a)]
            + [("before_read", key_c)]
            + [entry for _ in range(n_c) for entry in tri(key_c)]
            + [("before_return", key_a), ("before_return", key_c)])
        assert len(exposes) == n_a + n_c
        # The genuine current policy is reobserved at every guarded
        # boundary: the route cycle, the one guarded pin start
        # (three genuine reobservations), the six kernel boundaries
        # (two genuine rereads each), the tokenizer and CPU forward
        # pre-write observations (one each), the released two-source
        # evidence sequence (two genuine rereads per provider call)
        # and the one terminal release recheck.
        assert counts["read_selection"] == 1 + 3 + 12 + 1 + 1 + \
            2 * len(evidence_calls) + 1
        assert counts["capture"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [SEARCH_OPERATIONS]
        # The genuine guarded full-load sequence: the one guarded
        # pin start (two full loads), the kernel's held
        # revalidations and catalog materialization, and the
        # projection's held revalidations and catalog materialization
        # (one pre-catalog check, two catalog loads, seven per
        # released excerpt, one per released source and the final
        # check), each through the existing exact enriched directory
        # reader.
        assert len(loads) == 2 + 9 + (
            1 + 2 + 7 * len(exposes) + len(response.hits) + 1)
        # The route authority is preserved (not latched) and the
        # world stays intact after the owned closure: a fresh legacy
        # acquisition over the same selected snapshot serves the
        # same retained data.
        assert record._invalid is False
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
        owner2 = pin.PinOwner()
        try:
            held2 = owner2._acquire_expected_enriched_selected_data(
                d["store"], d["derived"], str(root), fx["final1"], 1,
                end=time.monotonic() + 30.0,
                owners=_owners(d), grants=GRANTS_OK,
                restrictions=None, template_id=TEMPLATE_ID,
                policy=v2.POLICY,
                policy_observation=lambda: v2.POLICY)
            assert held2.data == fx["first"].data
        finally:
            owner2.close()
        assert owner2.state == "CLOSED"
    finally:
        client.close()
        transport.close()


def test_narrowed_search_carries_the_composed_restriction(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The present effective typed narrowing is composed exactly as
    the reviewed retained query composes it, into one owned
    restriction snapshot that the search-only evidence provider
    carries as its nominal restriction, while the retained query
    keeps the admitted authority over the released hits."""
    fx = search_owner_world
    d, encoder = fx["d"], fx["encoder"]
    source = fx["source"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-narrowed", SEARCH_PRINCIPAL,
        documents)
    end = time.monotonic() + 30.0
    admission = _route_admission(
        _search_doc(corpus_ids=["ctx"], product_version="1"),
        reader, rob.OnlineRoute.SEARCH, end)
    record = admission.operation.admission
    # The typed request owner admits the narrowing as its own
    # immutable fields.
    assert admission.request.corpus_ids == ("ctx",)
    assert admission.request.product_version == "1"
    # The independent composition of the same effective typed
    # narrowing over the exact policy admission: one owned
    # restriction snapshot holding the selected policy identity and
    # the selected original operation lifetime.
    snapshot = poqr.compose_query_restrictions(
        record, None, poqr.QueryRestrictionNarrowing(("ctx",), ("1",)))
    assert type(snapshot) is poqr.QueryRestrictionSnapshot
    assert snapshot.restrictions == p.Restrictions(
        schema_version=1, corpora=("ctx",), versions=("1",))
    assert snapshot.policy_id == record.policy_id
    assert snapshot.end == end
    # The composed snapshot changes the reader authority: the
    # normalized narrowed-authority hash differs from the
    # unrestricted grants' hash.
    restricted_hash = lexical._authority_hash(
        *lexical._authority(record.grants, snapshot.restrictions))
    unrestricted_hash = lexical._authority_hash(
        *lexical._authority(record.grants, None))
    assert restricted_hash != unrestricted_hash
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    compose_calls = []
    _counting_compose(monkeypatch, compose_calls)
    runtime, definition = pair_test.native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        _scorer_spies(monkeypatch)
        response = _run(fx, admission, composition, default_result_count=4)
        assert type(response) is sor.SearchResponse
        assert (response.kind, response.status) == (
            sor.KIND_RESPONSE, sor.STATUS_SUCCESS)
        assert response.retrieval_mode == sor.MODE_RERANKED
        # The owner and the retained query route each compose the
        # same effective typed narrowing exactly once, and the
        # search-only evidence provider carries the composed
        # snapshot's owned restriction as its nominal restriction.
        narrowing = poqr.QueryRestrictionNarrowing(("ctx",), ("1",))
        assert compose_calls == [narrowing, narrowing]
        assert preps == [snapshot.restrictions]
        assert boundaries == BOUNDARIES
        assert dispatch_ends == [end]
        assert len(collaborator.starts) == 1
        # The narrowed scope still admits both truthful rows: both
        # the corpus filter and the product-version filter match
        # the held publication, so the released stage keeps both
        # hits in the executed stage order.
        assert len(response.hits) == 2
        hit_a, hit_c = response.hits
        assert (hit_a.document_id, hit_c.document_id) == ("a", "c")
        _assert_public_oracle(d, source, hit_a, "a")
        _assert_public_oracle(d, source, hit_c, "c")
        assert encodes == [QUESTION]
        assert record._invalid is False
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()


def test_result_limits_narrow_the_released_stage(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The route's existing typed limit and the configured default
    narrow only the released stage: the kernel, the dispatch and
    the transport run over the same truthful rows, and the released
    hits are the stage prefix at the admitted count."""
    fx = search_owner_world
    d, encoder = fx["d"], fx["encoder"]
    source = fx["source"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-limits", SEARCH_PRINCIPAL,
        documents)
    runtime, definition = pair_test.native_fixture(tmp_path)

    def scenario(doc, *, default_result_count=4, index=0):
        # One genuine admission, run and release under the shared
        # policy world and one fresh bounded transport: the bounded
        # private socket serves one exchange per request identity,
        # so each scenario owns its own socket.
        end = time.monotonic() + 30.0
        admission = _route_admission(
            doc, reader, rob.OnlineRoute.SEARCH, end)
        record = admission.operation.admission
        after_admission = dict(counts)
        boundaries = []
        _tracking_prepare(monkeypatch, boundaries)
        preps, evidence_calls = [], []
        _tracking_evidence(monkeypatch, preps, evidence_calls)
        exposes = []
        _counted_expose(monkeypatch, exposes)
        loads = []
        _counting_full_loads(monkeypatch, loads)
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        private = tmp_path / f"private-{index}"
        private.mkdir(mode=0o700)
        (troot, collaborator, transport, client,
         composition) = _transport_setup(private, definition, runtime)
        dispatch_ends = []
        _recorded_dispatch(client, dispatch_ends)
        try:
            response = _run(fx, admission, composition,
                            default_result_count=default_result_count)
            assert type(response) is sor.SearchResponse
            assert (response.kind, response.status) == (
                sor.KIND_RESPONSE, sor.STATUS_SUCCESS)
            assert response.retrieval_mode == sor.MODE_RERANKED
            assert encodes == [QUESTION]
            assert boundaries == BOUNDARIES
            assert dispatch_ends == [end]
            assert len(collaborator.starts) == 1
            assert preps == [None]
            # The tokenizer and CPU forward each add one pre-write read.
            assert counts["read_selection"] == \
                after_admission["read_selection"] + 3 + 12 + 1 + 1 + \
                2 * len(evidence_calls) + 1
            assert len(loads) == 2 + 9 + (
                1 + 2 + 7 * len(exposes) + len(response.hits) + 1)
            assert record._invalid is False
            return response, evidence_calls, exposes
        finally:
            client.close()
            transport.close()
    # The exact typed limit narrows the released stage to the
    # stage top: one truthful hit with its literal original
    # excerpt.
    response, calls, exposes = scenario(
        _search_doc(limit=1), index=0)
    assert len(response.hits) == 1
    hit_a = response.hits[0]
    assert hit_a.document_id == "a"
    assert hit_a.rerank_score == 0.5
    _assert_public_oracle(d, source, hit_a, "a")
    assert len(calls) == 17
    assert len(exposes) == 5
    # An omitted limit takes the configured default count over the
    # whole two-row stage.
    doc = _search_doc()
    doc.pop("limit")
    response, calls, exposes = scenario(doc, default_result_count=2, index=1)
    assert len(response.hits) == 2
    hit_a, hit_c = response.hits
    assert (hit_a.document_id, hit_c.document_id) == ("a", "c")
    _assert_public_oracle(d, source, hit_a, "a")
    _assert_public_oracle(d, source, hit_c, "c")
    assert len(calls) == 34
    assert len(exposes) == 10
    # The same admitted request under a different configured
    # default: the configured default, not the route, decides the
    # released count.
    response, calls, exposes = scenario(doc, default_result_count=1, index=2)
    assert len(response.hits) == 1
    assert response.hits[0].document_id == "a"
    _assert_public_oracle(d, source, response.hits[0], "a")
    assert len(calls) == 17
    assert len(exposes) == 5


def test_ordinary_empty_request_releases_no_original_read(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The genuine successful empty request returns the existing
    empty search response without an original read: no evidence
    provider preparation, no dispatch effect and no ranked-original
    projection, with the owned pin closed exactly once."""
    fx = search_owner_world
    encoder = fx["encoder"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-empty", SEARCH_PRINCIPAL,
        documents)
    end = time.monotonic() + 30.0
    # The explicit product selection matches no admitted enriched
    # publication: the honest empty outcome.
    admission = _route_admission(
        _search_doc(product="gamma"), reader, rob.OnlineRoute.SEARCH, end)
    after_admission = dict(counts)
    record = admission.operation.admission
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = pair_test.native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        spies = _scorer_spies(monkeypatch)
        response = _run(fx, admission, composition, default_result_count=4)
        assert type(response) is sor.SearchResponse
        assert (response.kind, response.status) == (
            sor.KIND_RESPONSE, sor.STATUS_SUCCESS)
        assert response.request_id == REQUEST_ID
        assert response.snapshot_id == fx["final1"]
        assert response.retrieval_mode == sor.MODE_EMPTY
        assert response.degraded is False
        assert response.degradation_reason is None
        assert (response.rerank_queue_seconds,
                response.rerank_compute_seconds) == (None, None)
        assert response.hits == ()
        # The distinct empty exchange serves no dispatch boundary
        # and starts no scorer or private rerank exchange.
        assert encodes == [QUESTION]
        assert spies["matrix"] == [] and spies["index"] == [] \
            and spies["score"] == []
        assert boundaries == EMPTY_BOUNDARIES
        assert dispatch_ends == []
        assert collaborator.starts == []
        assert transport.results(OWNER) == {}
        assert preps == []
        assert evidence_calls == []
        assert exposes == []
        assert len(loads) == 10
        # The tokenizer and CPU forward each add one pre-write read.
        assert counts["read_selection"] == \
            after_admission["read_selection"] + 14 + 1 + 1
        assert record._invalid is False
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()


def test_configured_rrf_only_fallback_keeps_the_labeled_output(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The actual eligible configured RRF-only fallback over the
    crashed controlled worker keeps the labeled output: the fused
    top hit released without a rerank stage, the fixed degradation
    reason and the absent rerank timings, with no transport
    delivery."""
    fx = search_owner_world
    d, encoder = fx["d"], fx["encoder"]
    source = fx["source"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-rrf", SEARCH_PRINCIPAL,
        documents)
    end = time.monotonic() + 30.0
    admission = _route_admission(
        _search_doc(limit=1), reader, rob.OnlineRoute.SEARCH, end)
    after_admission = dict(counts)
    record = admission.operation.admission
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = pair_test.native_fixture(tmp_path)
    # The configured eligible fallback over the controlled crashed
    # worker: the prepared bound state's own degradation policy.
    policy = config.DegradationPolicy(
        enabled=True, allow=[config.DegradationStep(name="rrf-only")])
    (troot, collaborator, transport, client,
     composition) = _transport_setup(
        tmp_path, definition, runtime, policy=policy,
        collaborator_flags={"worker_crash": True})
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        spies = _scorer_spies(monkeypatch)
        response = _run(fx, admission, composition, default_result_count=4)
        assert type(response) is sor.SearchResponse
        assert (response.kind, response.status) == (
            sor.KIND_RESPONSE, sor.STATUS_SUCCESS)
        assert response.request_id == REQUEST_ID
        assert response.snapshot_id == fx["final1"]
        # The labeled authorized fallback: the fixed degradation
        # reason, no manufactured rerank score or timing, and the
        # fused top hit released by the typed limit.
        assert response.retrieval_mode == sor.MODE_RRF_ONLY
        assert response.degraded is True
        assert response.degradation_reason == "reranker unavailable"
        assert (response.rerank_queue_seconds,
                response.rerank_compute_seconds) == (None, None)
        assert encodes == [QUESTION]
        assert spies["matrix"] == [
            [source.rows[0].vector_bytes, source.rows[1].vector_bytes]]
        assert spies["index"] == [
            [_terms(source, 0), _terms(source, 1)]]
        assert boundaries == BOUNDARIES
        assert dispatch_ends == [end]
        assert len(collaborator.starts) == 1
        # The correlated typed worker refusal: the operation was
        # started on the real private socket and settled
        # unavailable without delivery.
        assert transport.results(OWNER) == {}
        assert len(response.hits) == 1
        hit_c = response.hits[0]
        assert hit_c.document_id == "c"
        assert hit_c.title == "Sigma Product"
        assert hit_c.rerank_score is None
        assert hit_c.fused_score == 1.0 / 61 + 1.0 / 62
        assert hit_c.dense_score == 0.03125
        assert hit_c.lexical_score > 0
        assert len(hit_c.source_spans) == 5
        _assert_public_oracle(d, source, hit_c, "c")
        # The released one-source evidence sequence: the baseline
        # read observation, the seam's three observations per
        # admitted excerpt and the release observation.
        assert preps == [None]
        key_c = _source_key(
            source.rows[_product_ordinal(source, "beta")])

        def tri(key):
            return [("before_read", key), ("before_read", key),
                    ("before_return", key)]

        assert evidence_calls == (
            [("before_read", key_c)]
            + [entry for _ in range(5) for entry in tri(key_c)]
            + [("before_return", key_c)])
        assert len(evidence_calls) == 17
        assert len(exposes) == 5
        # The tokenizer and CPU forward each add one pre-write read.
        assert counts["read_selection"] == \
            after_admission["read_selection"] + 50 + 1 + 1
        assert len(loads) == 2 + 9 + (
            1 + 2 + 7 * len(exposes) + len(response.hits) + 1)
        assert record._invalid is False
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()


def test_withdrawn_release_refuses_with_the_exchange_retained(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """A genuine selection change published at the actual dispatch
    refuses at the kernel's release boundary: the real exchange
    happened and is retained on the private socket, no original is
    released, and the record is latched invalid permanently."""
    fx = search_owner_world
    encoder = fx["encoder"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-withdraw", SEARCH_PRINCIPAL,
        documents)
    end = time.monotonic() + 30.0
    admission = _route_admission(
        _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
    after_admission = dict(counts)
    record = admission.operation.admission
    assert record._invalid is False
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = pair_test.native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    # The changed current selection: the same admitted principal
    # without the catalog's document rules, published by the
    # trusted writer at the actual dispatch and observed by the
    # kernel's release boundary genuine reread.
    changed_payload = encode_policy([SEARCH_PRINCIPAL], [])
    assert changed_payload != payload
    real_start = collaborator.start

    def start_with_change(work):
        # The genuine publication lands at the actual dispatch,
        # before the work is enqueued for the controlled worker.
        _publish_selection(policy_root, 2, changed_payload)
        real_start(work)

    collaborator.start = start_with_change
    _gated_delivery(transport)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        _scorer_spies(monkeypatch)
        with pytest.raises(poso.OnlineSearchOwnerError) as error:
            _run(fx, admission, composition, default_result_count=4)
        assert error.value.args == ("private online search owner refused",)
        assert error.value.__cause__ is None
        assert error.value.__context__ is None
        # The same current policy holds through exposure and
        # dispatch and changes at the release boundary: the actual
        # exchange happened before the release refusal, and no
        # original was released.
        assert encodes == [QUESTION]
        assert boundaries == BOUNDARIES
        assert dispatch_ends == [end]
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
        assert preps == []
        assert evidence_calls == []
        assert exposes == []
        # The guarded pin start, the five served kernel boundaries
        # and the failed release reread account for the selection
        # reads; the genuine guarded full loads stop at the kernel.
        # The tokenizer and CPU forward each add one pre-write read.
        assert counts["read_selection"] == \
            after_admission["read_selection"] + 14 + 1 + 1
        assert len(loads) == 11
        # The failed release observation latches the record
        # invalid permanently, the owned pin is closed exactly
        # once, and the latched record serves no further recheck
        # without a reader call.
        assert record._invalid is True
        assert closes == ["ACTIVE"]
        after_refusal = dict(counts)
        assert record.recheck(deadline_ms=30000) is False
        assert counts == after_refusal
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()


def test_late_owned_closure_refuses_before_the_terminal_release(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The late owned closure crossing the original deadline before
    the terminal release check refuses after the complete owned
    work: the genuine exchange is retained on the private socket,
    the record is not latched, the owned pin is closed exactly
    once, and the world stays intact."""
    fx = search_owner_world
    d, root, encoder = fx["d"], fx["root"], fx["encoder"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-late", SEARCH_PRINCIPAL,
        documents)
    # The wide original end keeps the whole owned work inside the
    # deadline on every box; the controlled closure crosses that
    # exact end before the terminal release check.
    end = time.monotonic() + 30.0
    closes = []
    _late_close(monkeypatch, closes, end)
    admission = _route_admission(
        _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
    after_admission = dict(counts)
    record = admission.operation.admission
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = pair_test.native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        _scorer_spies(monkeypatch)
        with pytest.raises(poso.OnlineSearchOwnerError) as error:
            _run(fx, admission, composition, default_result_count=4)
        assert error.value.args == ("private online search owner refused",)
        assert error.value.__cause__ is None
        assert error.value.__context__ is None
        # The complete owned work ran inside the original end: the
        # genuine exchange is retained on the private socket, both
        # sources released their literal excerpts, and the owned
        # closure completes only after the end has crossed.
        assert encodes == [QUESTION]
        assert boundaries == BOUNDARIES
        assert dispatch_ends == [end]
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
        assert preps == [None]
        assert len(evidence_calls) == 34
        assert len(exposes) == 10
        # The tokenizer and CPU forward each add one pre-write read.
        assert counts["read_selection"] == \
            after_admission["read_selection"] + 83 + 1 + 1
        assert len(loads) == 87
        # The refusal is the crossed original deadline after the
        # owned closure: the route authority is not latched, and
        # the pin closed exactly once in the active state.
        assert record._invalid is False
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
        # The world stays intact: a fresh legacy acquisition over
        # the same selected snapshot serves the same retained data.
        owner2 = pin.PinOwner()
        try:
            held2 = owner2._acquire_expected_enriched_selected_data(
                d["store"], d["derived"], str(root), fx["final1"], 1,
                end=time.monotonic() + 30.0,
                owners=_owners(d), grants=GRANTS_OK,
                restrictions=None, template_id=TEMPLATE_ID,
                policy=v2.POLICY,
                policy_observation=lambda: v2.POLICY)
            assert held2.data == fx["first"].data
        finally:
            owner2.close()
        assert owner2.state == "CLOSED"
    finally:
        client.close()
        transport.close()


def test_acquisition_cleanup_failure_retries_at_the_context_close(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The genuine acquisition failure at the first full-load
    boundary with one ordinary cleanup failure before the
    descriptor close leaves its pending cleanup to the owner's own
    context: the original error is mapped to the fixed
    content-free refusal, the context close retries the cleanup
    successfully, and the world stays intact."""
    fx = search_owner_world
    d, root, encoder = fx["d"], fx["root"], fx["encoder"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-acquire", SEARCH_PRINCIPAL,
        documents)
    end = time.monotonic() + 30.0
    admission = _route_admission(
        _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
    after_admission = dict(counts)
    record = admission.operation.admission
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    _counted_close(monkeypatch, closes)
    loads = []
    real_load = directory.load_enriched_directory

    def flaky_load(*args, **kwargs):
        loads.append(1)
        if len(loads) == 1:
            raise OSError(5, "so-first-full-load-failure")
        return real_load(*args, **kwargs)

    monkeypatch.setattr(directory, "load_enriched_directory",
                        flaky_load)
    cleanup_attempts = []
    real_cleanup = selection._Operation.cleanup

    def flaky_cleanup(self):
        cleanup_attempts.append(1)
        if len(cleanup_attempts) == 1:
            return OSError(5, "so-first-cleanup-failure")
        return real_cleanup(self)

    monkeypatch.setattr(selection._Operation, "cleanup",
                        flaky_cleanup)
    runtime, definition = pair_test.native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        _scorer_spies(monkeypatch)
        with pytest.raises(poso.OnlineSearchOwnerError) as error:
            _run(fx, admission, composition, default_result_count=4)
        assert error.value.args == ("private online search owner refused",)
        assert error.value.__cause__ is None
        assert error.value.__context__ is None
        # The genuine acquisition reached the first full-load
        # boundary and no owned work ran: the original error is
        # mapped as before, with zero encoding, scoring, dispatch,
        # transport, provider or projection work and no latch.
        assert encodes == []
        assert boundaries == []
        assert preps == [] and evidence_calls == []
        assert exposes == []
        assert dispatch_ends == []
        assert collaborator.starts == []
        assert transport.results(OWNER) == {}
        assert record._invalid is False
        # One pending acquisition cleanup followed by the existing
        # context's successful close: the first full load raised
        # before any kernel work, the start's first cleanup attempt
        # returned the ordinary failure before the descriptor
        # close, and the context close retried it in the pending
        # state.
        assert len(loads) == 1
        assert len(cleanup_attempts) == 2
        assert closes == ["CLEANUP_PENDING"]
        # The policy selection was observed only at the guarded
        # start, before the first full load, with no further
        # selection read or retrieval.
        assert counts["read_selection"] == \
            after_admission["read_selection"] + 1
        assert not fx["reached"]
        # The world stays intact: a fresh legacy acquisition over
        # the same selected snapshot serves the same retained data
        # through the real full loads and the real cleanup.
        owner2 = pin.PinOwner()
        try:
            held2 = owner2._acquire_expected_enriched_selected_data(
                d["store"], d["derived"], str(root), fx["final1"], 1,
                end=time.monotonic() + 30.0,
                owners=_owners(d), grants=GRANTS_OK,
                restrictions=None, template_id=TEMPLATE_ID,
                policy=v2.POLICY,
                policy_observation=lambda: v2.POLICY)
            assert held2.data == fx["first"].data
        finally:
            owner2.close()
        assert owner2.state == "CLOSED"
        # The failed first load plus the fresh acquisition's two
        # genuine full loads, and the real cleanup after the
        # retried one.
        assert len(loads) == 3
        assert len(cleanup_attempts) == 3
    finally:
        client.close()
        transport.close()


def test_changed_record_end_at_close_refuses_the_terminal_release(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The genuine empty query stages the response and closes the
    pin; a bounded fault at that close leaving the bound record
    with a different finite deadline refuses at the terminal
    release before the real recheck: the staged response is not
    released, the record is not latched, and no extra authority
    read or retrieval runs after the close."""
    fx = search_owner_world
    encoder = fx["encoder"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-endclose", SEARCH_PRINCIPAL,
        documents)
    end = time.monotonic() + 30.0
    # The explicit product selection matches no admitted enriched
    # publication: the honest empty outcome.
    admission = _route_admission(
        _search_doc(product="gamma"), reader, rob.OnlineRoute.SEARCH, end)
    after_admission = dict(counts)
    record = admission.operation.admission
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    closes = []
    loads = []
    _counting_full_loads(monkeypatch, loads)
    counts_at_close = {}
    real_close = pin.PinOwner.close

    def changed_end_close(self):
        closes.append(self.state)
        counts_at_close.update(counts)
        # The bounded synthetic fault at the owned close: the
        # bound record carries a different finite deadline.
        object.__setattr__(record, "_end", end - 10.0)
        return real_close(self)

    monkeypatch.setattr(pin.PinOwner, "close", changed_end_close)
    runtime, definition = pair_test.native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    try:
        encodes = []
        _counted_encode(encoder, encodes, monkeypatch)
        spies = _scorer_spies(monkeypatch)
        with pytest.raises(poso.OnlineSearchOwnerError) as error:
            _run(fx, admission, composition, default_result_count=4)
        assert error.value.args == ("private online search owner refused",)
        assert error.value.__cause__ is None
        assert error.value.__context__ is None
        # The genuine empty exchange ran completely and staged the
        # distinct empty result: no dispatch effect, no provider,
        # no original read, and the owned close ran in the active
        # state with the real closure.
        assert encodes == [QUESTION]
        assert spies["matrix"] == [] and spies["index"] == [] \
            and spies["score"] == []
        assert boundaries == EMPTY_BOUNDARIES
        assert dispatch_ends == []
        assert collaborator.starts == []
        assert transport.results(OWNER) == {}
        assert preps == []
        assert evidence_calls == []
        assert exposes == []
        assert closes == ["ACTIVE"]
        assert len(loads) == 10
        # The fault left the bound record with a different finite
        # deadline, and the terminal release observed it: the
        # bound-end equality refused before the real recheck, the
        # staged response is not released, no extra authority read
        # or retrieval ran after the close, and the record is not
        # latched.
        assert record._end == end - 10.0
        assert record._invalid is False
        assert counts == counts_at_close
        # The genuine empty run's own selection reads - the guarded
        # pin start's observations and the distinct empty exchange's
        # boundary and release observations - and nothing beyond
        # them: the bound-end mismatch refused before the real
        # terminal recheck, whose own read the successful empty run
        # still performs, so it never ran.
        # The tokenizer and CPU forward each add one pre-write read.
        assert counts["read_selection"] == \
            after_admission["read_selection"] + 13 + 1 + 1
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()


def test_forged_or_invalid_context_refuses_with_zero_downstream_work(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """Every forged or invalid context refuses with the fixed
    content-free refusal and zero downstream work: no policy
    reread, no kernel boundary, no provider preparation, no
    encoding, no scoring, no dispatch, no transport work, no
    original read and no latch, with the harness still serving one
    genuine valid run at the end."""
    fx = search_owner_world
    d, encoder = fx["d"], fx["encoder"]
    source = fx["source"]
    documents = _policy_documents(fx["membership_entries"])
    policy_root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, "policy-forged", SEARCH_PRINCIPAL,
        documents)
    end = time.monotonic() + 30.0
    admission = _route_admission(
        _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
    after_admission = dict(counts)
    operation = admission.operation
    record = operation.admission
    runtime, definition = pair_test.native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    closes = []
    _counted_close(monkeypatch, closes)
    try:
        def _refuse(envelope, *, latched=False, closed=False, **run_kwargs):
            # One forged or invalid context over the shared world,
            # with fresh tracking per sub-case.
            boundaries = []
            _tracking_prepare(monkeypatch, boundaries)
            preps, evidence_calls = [], []
            _tracking_evidence(monkeypatch, preps, evidence_calls)
            exposes = []
            _counted_expose(monkeypatch, exposes)
            loads = []
            _counting_full_loads(monkeypatch, loads)
            encodes = []
            _counted_encode(encoder, encodes, monkeypatch)
            _scorer_spies(monkeypatch)
            closes[:] = []
            with pytest.raises(poso.OnlineSearchOwnerError) as error:
                _run(fx, envelope, composition, **run_kwargs)
            assert error.value.args == (
                "private online search owner refused",)
            assert error.value.__cause__ is None
            assert error.value.__context__ is None
            # Zero downstream work: no policy reread, no kernel
            # boundary, no provider, no encoding, no scoring, no
            # dispatch, no transport work, no original read and no
            # latch.
            assert counts == after_admission
            assert boundaries == []
            assert preps == [] and evidence_calls == []
            assert exposes == []
            assert len(loads) == 0
            assert encodes == []
            assert dispatch_ends == []
            assert collaborator.starts == []
            assert transport.results(OWNER) == {}
            if closed:
                # The guarded pin start refused under the owner's
                # own context: the failed start's cleanup already
                # closed the owner, and the context close is the
                # idempotent no-op on that closed state.
                assert closes == ["CLOSED"]
            else:
                assert len(closes) == 0
            if not latched:
                assert record._invalid is False

        # The admitted route is answer while the envelope is the
        # search route: not the exact search binding.
        _refuse(dataclasses.replace(admission,
                                    route=rob.OnlineRoute.ANSWER))
        # The owner binding drops sources:read: not the exact
        # trusted route operation pair.
        _refuse(dataclasses.replace(
            admission,
            operation=dataclasses.replace(
                operation, required_operations=("search",))))
        # The owner binding is broader than the trusted route pair
        # for the admitted route.
        _refuse(dataclasses.replace(
            admission,
            operation=dataclasses.replace(
                operation, required_operations=FULL_OPERATIONS)))
        # The owner binding is the standalone source-read tuple:
        # the separate source gate, not the search route pair.
        _refuse(dataclasses.replace(
            admission,
            operation=dataclasses.replace(
                operation, required_operations=("sources:read",))))
        # The policy operation admission is missing: a bare legacy
        # record where the exact operation admission is required.
        _refuse(dataclasses.replace(admission, operation=record))
        # The observed invalid latch refuses before any work.
        object.__setattr__(record, "_invalid", True)
        try:
            _refuse(admission, latched=True)
        finally:
            object.__setattr__(record, "_invalid", False)
        # The forged or late end is not the record's own original
        # end, or is past the whole-request ceiling.
        _refuse(dataclasses.replace(admission,
                                    end=time.monotonic() - 1.0))
        _refuse(dataclasses.replace(admission, end=30.0))
        _refuse(dataclasses.replace(admission, end=end + 5.0))
        # The prepared composition carries a request ID different
        # from the trusted route admission's own.
        _refuse(admission, composition_arg=dataclasses.replace(
            composition, request_id="req-so-mismatch"))
        # The forged limit exceeds the admitted count bound.
        _refuse(dataclasses.replace(
            admission,
            request=dataclasses.replace(
                admission.request, limit=MAX_RESULT_COUNT + 1)))
        # The over-ceiling configured default exceeds the admitted
        # count bound.
        _refuse(admission, default_result_count=MAX_RESULT_COUNT + 1)
        # The missing encoder and store refuse before any
        # namespace resource.
        _refuse(admission, encoder_arg=None)
        _refuse(admission, originals_arg=None)
        # The wrong expected pointer identity and generation
        # refuse at the guarded comparison before any load or
        # recheck, under the owner's own context: the failed
        # start's cleanup closes the owner and the context close
        # is the idempotent no-op on that closed state.
        other_pointer = "sha256:" + hashlib.sha256(
            b"so-other-pointer").hexdigest()
        _refuse(admission, expected_snapshot_id=other_pointer,
                closed=True)
        _refuse(admission, expected_generation=2, closed=True)
        # The harness still serves one genuine valid run: the
        # exact typed limit narrows the released stage to the stage
        # top, the owned pin closes exactly once, and the route
        # authority stays preserved.
        end2 = time.monotonic() + 30.0
        admission2 = _route_admission(
            _search_doc(limit=1), reader, rob.OnlineRoute.SEARCH, end2)
        record2 = admission2.operation.admission
        boundaries2 = []
        _tracking_prepare(monkeypatch, boundaries2)
        preps2, calls2 = [], []
        _tracking_evidence(monkeypatch, preps2, calls2)
        encodes2 = []
        _counted_encode(encoder, encodes2, monkeypatch)
        closes[:] = []
        response2 = _run(fx, admission2, composition, default_result_count=4)
        assert type(response2) is sor.SearchResponse
        assert response2.retrieval_mode == sor.MODE_RERANKED
        assert len(response2.hits) == 1
        hit_a = response2.hits[0]
        assert hit_a.document_id == "a"
        assert hit_a.rerank_score == 0.5
        _assert_public_oracle(d, source, hit_a, "a")
        assert encodes2 == [QUESTION]
        assert boundaries2 == BOUNDARIES
        assert dispatch_ends == [end2]
        assert len(collaborator.starts) == 1
        assert preps2 == [None]
        assert calls2
        assert record2._invalid is False
        assert closes == ["ACTIVE"]
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()
