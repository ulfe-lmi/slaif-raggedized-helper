"""Owner-side release guard for one approved evidence citation pack
(PAR-013-PACK-RELEASE-GUARD-A).

The owner-side half of the guarded evidence handoff
(``private_evidence_release.build_release_guard``) captures one active
held enriched pin and its current held value, the catalog identity
already verified by that owner, the exact approved
``EvidenceCitationPack`` object and the owner's absolute operation
end, and returns the ``release_guard(stage, pack)`` callable the
normal evidence owner wires to the existing guarded gateway consumer
before exposure and after completion:

- the happy before-exposure and after-completion observations of all
  contributors: the approved pack's two real excerpts share one
  verified document/revision/scope with agreeing carried authority
  digests, so each stage takes exactly one fresh observation that
  receives the explicit bounded identity of the selected document at
  the boundary, the guard returns exactly True, no protected source
  bytes are opened, and the caller-owned pin stays active on the same
  held value;
- a changed current admission for a contributor after exposure: the
  same document/revision/scope with a changed current allowance no
  longer recomputes the carried authority digest, and a current
  different admitted revision no longer matches the selected document
  identity, each refusing the after-completion release with the pin
  and the read count untouched;
- an expiry during a fresh observation: the observation that crosses
  the owner's absolute end refuses, the end is never reset, and the
  next preflight refuses without a further observation, and an
  expiry during the final held revalidation (the revalidation can
  return at or after the operation end, immediately before the guard
  returns True) refuses with the unspent same end required after
  each pin revalidation;
- a genuine two-contributor-document world: two distinct admitted
  originals over one held snapshot, the observation provider
  selecting the source by the supplied PackReleaseAdmission identity
  rather than invocation order, the two exact
  document/revision/scope keys checked at each stage, and a later
  refusal on the second document through the changed current
  allowance recomputed against the carried authority digest, while
  the existing held revalidation reads stay distinct from the source
  excerpt owner's read;
- the stale owner and the exact pack object binding: an otherwise
  equal pack from a new assembly cannot substitute for the original,
  a tampered held original refuses before any observation and the
  binding is live once the held value revalidates, and every refused
  preflight (a non-supported stage, a different pack object, a spent
  end) never invokes the current observation provider, while a safe
  provider failure and a new arbitrary catalog or a non-callable
  provider refuse at capture with the fixed content-free error.

The focused real retained fixture builds the approved pack through
the reviewed original excerpt and pack paths over the shared
staged-enriched world, counting observations and protecting the
trusted store's read trace; the separately reviewed gateway adapter
behavior and the normal query entry stay intact and untouched.  All
synthetic and offline: the owned 127.0.0.1 loopback and the cached
synthetic native fixture are the only execution, and the guard starts
no worker, loads no model package or weights, observes no new corpus
selection, opens no protected source bytes and grants no query, route
or source-open authority.  Baseline NOT_RUN. DHA NONE.
"""
import hashlib
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_native_tokenizers import make_native  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_retrieval_representation_composition import make_bundle  # noqa: E402
from test_enriched_snapshot_source_rows_composition import (  # noqa: E402
    _complete,
    _forbidden_session,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    canonical_map,
    digest,
    wire,
)
from test_enriched_snapshot_file_builder_composition import econtext  # noqa: E402
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    final_id_of,
    publish,
    select,
)
from test_source_evidence import (  # noqa: E402
    DOC,
    SPAN_CHARS,
    excerpt_world,  # noqa: F401
    GRANTS_DENIED,
    _acquire,
    _authority,
    _exact_read_index,
    _expose,
    _hit,
    _provider,
    _read_trace,
    _stage,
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
    enriched_snapshot_partitions as esp,
)
from slaif_raggedized_helper import (  # noqa: E402
    enriched_snapshot_source_rows as esr,
)
from slaif_raggedized_helper import (  # noqa: E402
    evidence_citation_pack as ecp,
)
from slaif_raggedized_helper import (  # noqa: E402
    ingestion_store,
)
from slaif_raggedized_helper import (  # noqa: E402
    native_tokenizers as nt,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_evidence_release as per,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_file_builder as bfb,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_rows as rrs,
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

REQUEST_ID = "per-013-pack-release-guard-a"

# The second admitted original: a distinct multi-codepoint body over
# the same corpus/version/labels, so the two documents share one
# partition and one held snapshot while staying distinct documents
# with distinct revisions, scopes and bundles.
DOC_Y = (
    "# Otro manual\n\n"
    "R\u00e9sum\u00e9 y caf\u00e9: mundo. \u4e16\u754c\u4f60\u597d. "
    "\u041f\u0440\u0438\u0432\u0435\u0442 \u0441\u0432\u0435\u0442.\n\n"
    + "omega theta sigma tau upsilon. " * 40
    + "\n"
)
SPACE_ID = "a" * 64
DEFINITION_FINGERPRINT = "sha256:" + "c" * 64
EXECUTION_FINGERPRINT = "d" * 64
# The changed current allowance that still allows the bound scope
# (a distinct superset of labels): the pure digest mismatch case for
# the second contributor document.
GRANTS_EXTRA = p.Grants(
    schema_version=1,
    corpora=("ctx",),
    versions=("1",),
    labels=("internal", "extra"),
)


def _observing_provider(states):
    """One counting observation provider: the i-th call serves the
    i-th state (clamped) and records the (boundary, admission) pair it
    received, so the explicit document identity at each boundary is
    independently assertable."""
    calls = []

    def provider(boundary, admission):
        calls.append((boundary, admission))
        return states[min(len(calls) - 1, len(states) - 1)]

    provider.calls = calls
    return provider


def _world(d, tmp_path, monkeypatch, states):
    """The approved pack through the reviewed original excerpt and
    pack paths over the shared staged-enriched world, under one
    deterministic owner clock with one counting observation
    provider."""
    reached = _forbidden_session(monkeypatch)
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    final = _stage(d, root)
    owner = _acquire(d, root, final, [v2.POLICY])
    held = owner.check()
    fragment = d["fragment"]
    # Two real bounded original excerpts over two distinct native
    # spans, supplied in an order different from block order: the
    # tail span first, then the full span - the same selection the
    # reviewed citation pack owner binds.
    ex_tail = _expose(
        d, root, owner, _provider([_authority(d)]),
        _hit(d, fragment.start + 12, fragment.start + 24))
    ex_full = _expose(
        d, root, owner, _provider([_authority(d)]), _hit(d))
    source = catalog.load_retained_enriched_catalog(
        owner, d["store"], d["derived"], str(root))
    pack = ecp.build_evidence_citation_pack(
        (ex_tail, ex_full), final, source.catalog_id, REQUEST_ID)
    clock = [1000.0]

    def now():
        return clock[0]

    end = clock[0] + 30.0
    provider = _observing_provider(states)
    guard = per.build_release_guard(
        pin_owner=owner,
        held_value=held,
        catalog_id=source.catalog_id,
        pack=pack,
        operation_end=end,
        authorization_provider=provider,
        clock=now,
    )
    return dict(
        root=root, final=final, owner=owner, held=held, pack=pack,
        source=source, clock=clock, now=now, end=end, provider=provider,
        guard=guard, reached=reached,
    )


def test_release_guard_observes_all_contributors_before_exposure_and_after_completion(
    excerpt_world, tmp_path, monkeypatch  # noqa: F811
):
    d = excerpt_world
    reads = _read_trace(d, monkeypatch)
    w = _world(d, tmp_path, monkeypatch, [_authority(d)])
    try:
        pre = len(reads)
        assert w["guard"]("before_exposure", w["pack"]) is True
        assert len(w["provider"].calls) == 1
        assert w["guard"]("after_completion", w["pack"]) is True
        assert len(w["provider"].calls) == 2
        # The two approved excerpts share one verified
        # document/revision/scope with agreeing carried authority
        # digests, so each stage takes exactly one fresh observation
        # of all contributors.
        assert [b for b, _ in w["provider"].calls] == [
            "before_exposure", "after_completion"]
        for _boundary, admission in w["provider"].calls:
            # The explicit bounded identity of the selected document
            # at each boundary, plus the held snapshot and core.
            assert (
                admission.snapshot_id, admission.core_sha256
            ) == (w["final"], w["held"].pointer.core_sha256)
            assert (
                admission.document_id, admission.revision_id,
                admission.scope_sha256,
            ) == ("x", d["revision"].revision_id, d["scope_sha256"])
            assert admission.operation == per.RELEASE_OPERATION
        # The guard opens no protected source bytes: no explicit
        # verified original read bounded to the exact declared source
        # size (the cap-bounded held-owner revalidation reads are the
        # existing owner revalidations).
        size = len(d["raw"])
        assert _exact_read_index(reads, pre, size) is None
        # The caller-owned pin lifetime is preserved: the pin stays
        # active on the same held value.
        assert w["owner"].state == "ACTIVE"
        assert w["owner"].check() is w["held"]
        assert not w["reached"]
    finally:
        w["owner"].close()
        assert w["owner"].state == "CLOSED"


def test_changed_current_admission_after_exposure_refuses_release(
    excerpt_world, tmp_path, monkeypatch  # noqa: F811
):
    d = excerpt_world
    reads = _read_trace(d, monkeypatch)
    # Call 1 (before_exposure): the current allowance.  Call 2
    # (after_completion): the same document/revision/scope with a
    # changed current allowance (denied) - the recomputed authority
    # digest no longer matches the carried digest.  Call 3 (again
    # after_completion): a current different admitted revision - the
    # observation identity no longer matches the selected document.
    w = _world(d, tmp_path, monkeypatch, [
        _authority(d),
        _authority(d, grants=GRANTS_DENIED),
        _authority(d, revision_id="sha256:" + "e" * 64),
    ])
    try:
        pre = len(reads)
        assert w["guard"]("before_exposure", w["pack"]) is True
        assert w["guard"]("after_completion", w["pack"]) is False
        assert w["guard"]("after_completion", w["pack"]) is False
        assert len(w["provider"].calls) == 3
        # A refusal releases nothing: no protected read, the pin and
        # the held value untouched.
        size = len(d["raw"])
        assert _exact_read_index(reads, pre, size) is None
        assert w["owner"].state == "ACTIVE"
        assert w["owner"].check() is w["held"]
    finally:
        w["owner"].close()


def test_expiry_during_fresh_observation_refuses_and_end_never_resets(
    excerpt_world, tmp_path, monkeypatch  # noqa: F811
):
    d = excerpt_world
    reads = _read_trace(d, monkeypatch)
    w = _world(d, tmp_path, monkeypatch, [_authority(d)])
    try:
        pre = len(reads)
        # The fresh observation crosses the owner's absolute end
        # while it runs: the end is never reset per observation, so
        # the release refuses.
        expiring_cross = []

        def crossing(boundary, admission):
            expiring_cross.append((boundary, admission))
            w["clock"][0] = w["end"] + 1.0
            return _authority(d)

        crossing.calls = expiring_cross
        guard2 = per.build_release_guard(
            pin_owner=w["owner"], held_value=w["held"],
            catalog_id=w["source"].catalog_id, pack=w["pack"],
            operation_end=w["end"], authorization_provider=crossing,
            clock=w["now"])
        assert guard2("before_exposure", w["pack"]) is False
        assert len(expiring_cross) == 1
        assert w["clock"][0] > w["end"]
        # The end stays spent: the next preflight refuses without a
        # further observation.
        assert guard2("before_exposure", w["pack"]) is False
        assert len(expiring_cross) == 1
        # Expiry during the final held revalidation: the revalidation
        # can return at or after the operation end, immediately
        # before the guard would return True, so the unspent same end
        # required after each pin revalidation refuses the release.
        w["clock"][0] = w["end"] - 10.0
        real_check = w["owner"].check
        revalidations = []

        def final_crossing(*args, **kwargs):
            revalidations.append(len(revalidations))
            if len(revalidations) == 2:
                w["clock"][0] = w["end"] + 1.0
            return real_check(*args, **kwargs)

        monkeypatch.setattr(w["owner"], "check", final_crossing)
        ok_provider = _observing_provider([_authority(d)])
        guard4 = per.build_release_guard(
            pin_owner=w["owner"], held_value=w["held"],
            catalog_id=w["source"].catalog_id, pack=w["pack"],
            operation_end=w["end"], authorization_provider=ok_provider,
            clock=w["now"])
        assert guard4("before_exposure", w["pack"]) is False
        assert len(revalidations) == 2
        # The fresh observation happened, before the final
        # revalidation crossed the end.
        assert len(ok_provider.calls) == 1
        assert w["clock"][0] > w["end"]
        size = len(d["raw"])
        assert _exact_read_index(reads, pre, size) is None
        assert w["owner"].state == "ACTIVE"
        assert w["owner"].check() is w["held"]
    finally:
        w["owner"].close()


def test_stale_owner_and_refused_preflight_never_invoke_provider(
    excerpt_world, tmp_path, monkeypatch  # noqa: F811
):
    d = excerpt_world
    reads = _read_trace(d, monkeypatch)
    w = _world(d, tmp_path, monkeypatch, [_authority(d)])
    try:
        pre = len(reads)
        # One literal supported stage: anything else refuses with
        # zero observations.
        assert w["guard"]("mid_generation", w["pack"]) is False
        assert len(w["provider"].calls) == 0
        # The same exact approved pack object: an otherwise equal
        # pack from a new assembly cannot substitute for the
        # original.
        pack2 = ecp.build_evidence_citation_pack(
            w["pack"].excerpts, w["final"], w["source"].catalog_id,
            REQUEST_ID)
        assert pack2 is not w["pack"]
        assert w["guard"]("before_exposure", pack2) is False
        assert len(w["provider"].calls) == 0
        # The same active held value: a stale owner (the held pin's
        # revalidation no longer returns the captured value) refuses
        # before any observation...
        blob_path = (
            d["store"].root / "blobs" / d["revision"].source.sha256
        )
        good_blob = blob_path.read_bytes()
        half = len(good_blob) // 2
        blob_path.write_bytes(
            good_blob[:half] + bytes(b ^ 0xFF for b in good_blob[half:]))
        assert w["guard"]("before_exposure", w["pack"]) is False
        assert len(w["provider"].calls) == 0
        # ...and the binding is live once the held value
        # revalidates.
        blob_path.write_bytes(good_blob)
        assert w["guard"]("before_exposure", w["pack"]) is True
        assert len(w["provider"].calls) == 1
        # The unspent original end: a spent end refuses at preflight
        # without a further observation.
        w["clock"][0] = w["end"] + 1.0
        assert w["guard"]("after_completion", w["pack"]) is False
        assert len(w["provider"].calls) == 1
        # A safe provider failure returns the boolean refusal with
        # no raw exception material.
        failing = _observing_provider([_authority(d)])

        def raising(boundary, admission):
            failing.calls.append((boundary, admission))
            raise OSError("trusted provider failure")

        raising.calls = failing.calls
        w["clock"][0] = w["end"] - 5.0
        guard3 = per.build_release_guard(
            pin_owner=w["owner"], held_value=w["held"],
            catalog_id=w["source"].catalog_id, pack=w["pack"],
            operation_end=w["end"], authorization_provider=raising,
            clock=w["now"])
        assert guard3("before_exposure", w["pack"]) is False
        assert len(raising.calls) == 1
        # The capture refuses a new arbitrary catalog identity for
        # the original pack and a non-callable provider.
        with pytest.raises(per.PrivateEvidenceReleaseError):
            per.build_release_guard(
                pin_owner=w["owner"], held_value=w["held"],
                catalog_id="sha256:" + "f" * 64, pack=w["pack"],
                operation_end=w["end"] + 60.0,
                authorization_provider=w["provider"], clock=w["now"])
        with pytest.raises(per.PrivateEvidenceReleaseError):
            per.build_release_guard(
                pin_owner=w["owner"], held_value=w["held"],
                catalog_id=w["source"].catalog_id, pack=w["pack"],
                operation_end=w["end"] + 60.0,
                authorization_provider=42, clock=w["now"])
        # No protected source bytes were opened by any guard path:
        # no explicit verified original read bounded to the exact
        # declared source size.
        size = len(d["raw"])
        assert _exact_read_index(reads, pre, size) is None
        assert w["owner"].state == "ACTIVE"
        assert w["owner"].check() is w["held"]
    finally:
        w["owner"].close()


def _dual_source(name, raw, title):
    return dict(
        logical_id=name,
        relative_path=name,
        display_uri="urn:owned-" + name,
        corpus="ctx",
        access_labels=["internal"],
        processing_approved=True,
        redistribution_rights="allowed",
        media_type="text/markdown",
        version="1",
        title=title,
        size=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
    )


@pytest.fixture
def dual_world(tmp_path, server):
    """One actual staged enriched snapshot over two distinct admitted
    originals (documents x and y), one real retained row per document
    in one held snapshot, all under the locked synthetic setup: the
    shared synthetic native session, two real bundles, two real owned
    annotations, two real enriched renders and two admitted rows,
    with the actual retained row ordering and identities observed
    under one temporary caller-owned pin."""
    paths, runtime, make = make_native(tmp_path)
    raw_x = DOC.encode("utf-8")
    raw_y = DOC_Y.encode("utf-8")
    root0 = tmp_path / "root"
    root0.mkdir()
    (root0 / "x").write_bytes(raw_x)
    (root0 / "y").write_bytes(raw_y)
    sources = parse_manifest(
        json.dumps(dict(
            schema_version=1,
            sources=[
                _dual_source("x", raw_x, "Caf\u00e9 Titre"),
                _dual_source("y", raw_y, "Otro Titre"),
            ],
        )).encode()
    ).sources
    store = OriginalStore(tmp_path / "store")
    derived_root = v2._store_root(tmp_path, "derived")
    derived = derived_store.Store(derived_root)
    try:
        defs = (
            make(paths[0], "bge_body"),
            make(paths[0], "bge_representation"),
            make(paths[1], "reranker_pair"),
        )
        revision_x = store.admit(root0, sources[0])
        revision_y = store.admit(root0, sources[1])
        docs = {}
        for name, revision in (("x", revision_x), ("y", revision_y)):
            raw = raw_x if name == "x" else raw_y
            metadata, members, item, result = make_bundle(
                store, revision, defs, runtime)
            # The target is the chunk carrying the richest native
            # source fragment in multi-codepoint text; the fixture
            # refuses loudly if the locked setup stops producing it.
            candidates = [
                (f, c)
                for c in result.chunks
                for f in c.fragments
                if type(f) is p.SourceFragment
                and any(ord(ch) > 127 for ch in f.copied_text)
            ]
            assert candidates
            fragment, target = max(
                candidates,
                key=lambda pair: sum(
                    1 for ch in pair[0].copied_text if ord(ch) > 127),
            )
            assert fragment.end - fragment.start >= SPAN_CHARS
            block = next(
                b for b in item.blocks if b.block_id == fragment.block_id)
            journey = dict(
                store=store,
                rev_a=revision,
                registry=p.Registry(
                    (revision,), (item.dependency,), item.blocks),
                blocks=item.blocks,
                extraction_id=item.dependency.extraction_id,
            )
            handle = _complete(
                journey, target, tmp_path, "ex-" + name, derived, server)
            assert handle[3].status == "RUNNING" \
                and handle[5].count("/v1/responses") == 1
            bundle_id = ingestion_store.publish(
                store, derived, metadata, members)
            bundle = ingestion_store.load(store, derived, bundle_id)
            scope_sha256 = hashlib.sha256(
                se._json(bundle.scope.model_dump(mode="json"))
            ).hexdigest()
            rep = er._owned_enriched_render(
                handle[2],
                handle[1].plan_bytes,
                handle[0],
                original=revision,
                registry=journey["registry"],
                approved_blocks=item.blocks,
                target=target,
                grants=GRANTS_OK,
                restrictions=None,
                template_id=TEMPLATE_ID,
                policy=v2.POLICY,
                store=derived,
                definition=defs[1],
                native_runtime=runtime,
            )
            assert rep.count == nt.count(defs[1], runtime, rep.text)
            docs[name] = dict(
                revision=revision, target=target, fragment=fragment,
                block=block, handle=handle, raw=raw, bundle_id=bundle_id,
                bundle=bundle, scope_sha256=scope_sha256, rep=rep,
            )
        x, y = docs["x"], docs["y"]
        # One partition and one chunk policy identity for the whole
        # held snapshot: the two documents share corpus/version/
        # labels and the locked chunk policy.
        scope_x_dump = x["bundle"].scope.model_dump(mode="json")
        scope_y_dump = y["bundle"].scope.model_dump(mode="json")
        assert (scope_x_dump["corpus"], scope_x_dump["version"],
                scope_x_dump["labels"]) == (
            scope_y_dump["corpus"], scope_y_dump["version"],
            scope_y_dump["labels"],
        ) == ("ctx", "1", ["internal"])
        assert x["target"].policy_id == y["target"].policy_id
        partition = schema.fingerprint(
            dict(
                schema=1,
                corpus=scope_x_dump["corpus"],
                version=scope_x_dump["version"],
                labels=scope_x_dump["labels"],
            )
        )
        # One real batch over the two retained representations, the
        # rows stored in reversed order against the wire ordinals.
        matrix = np.zeros((2, 1024), dtype="<f4")
        matrix[0, 1] = 1.0
        matrix[1, 0] = 1.0
        enc = vector_codec.encode(matrix, bs.POLICY)
        header = dict(
            space_id=SPACE_ID,
            definition_fingerprint=DEFINITION_FINGERPRINT,
            representation_policy_fingerprint=schema.fingerprint(
                dict(
                    kind=esr.ENRICHED_POLICY_KIND,
                    enriched_policy=asdict(rr.EnrichedPolicy()),
                    batch_policy=asdict(rr.BatchPolicy()),
                )
            )[7:],
            chunk_policy_fingerprint=x["target"].policy_id.removeprefix(
                "sha256:"),
            normalization_policy_id=embedding_vectors.POLICY_ID,
        )

        def entry(doc):
            rep = doc["rep"]
            return dict(
                chunk_id=rep.chunk_id,
                revision_id=rep.revision_id,
                extraction_id=rep.extraction_id,
                representation_id=rep.representation_id,
                rendered_sha256=rep.rendered_sha256,
                source_scope_sha256=schema.fingerprint(
                    dict(
                        kind="embedding-source-scope-v1",
                        scope=rep.scope.model_dump(mode="json"),
                    )
                )[7:],
                input_sha256=rep.count.input_sha256,
                token_count=rep.count.count,
                bundle_container_id=doc["bundle_id"],
                bundle_metadata_sha256=digest(doc["bundle"].metadata_json),
            )

        entries = sorted(
            (entry(x), entry(y)),
            key=lambda r: (r["chunk_id"], r["representation_id"]),
        )

        def stored_row(entry):
            return {
                k: entry[k]
                for k in (
                    "chunk_id", "revision_id", "extraction_id",
                    "representation_id", "rendered_sha256",
                    "source_scope_sha256", "input_sha256", "token_count",
                )
            }

        batch_obj = dict(
            schema=1,
            kind="embedding-batch-v1",
            dependencies=dict(
                space_id=SPACE_ID,
                inventory_id="b" * 64,
                definition_fingerprint="c" * 64,
                execution_fingerprint=EXECUTION_FINGERPRINT,
                tokenizer_sha256=defs[1].sha256,
                representation_policy_fingerprint=header[
                    "representation_policy_fingerprint"],
                normalization_policy_id=embedding_vectors.POLICY_ID,
            ),
            rows=[stored_row(entries[1]), stored_row(entries[0])],
            vector_container_sha256=enc.container_sha256,
            vector_payload_sha256=enc.payload_sha256,
            codec_policy_fingerprint=bs.POLICY.fingerprint(),
        )
        batch_metadata = wire(batch_obj)
        batch_id = bs.publish(derived, batch_metadata, enc.container)
        wire_rows = [
            rrs.Row(
                ordinal=i,
                partition_id=partition,
                partition_row=i,
                chunk_id=entry["chunk_id"],
                revision_id=entry["revision_id"],
                extraction_id=entry["extraction_id"],
                representation_id=entry["representation_id"],
                rendered_sha256=entry["rendered_sha256"],
                source_scope_sha256=entry["source_scope_sha256"],
                input_sha256=entry["input_sha256"],
                token_count=entry["token_count"],
                bundle_container_id=entry["bundle_container_id"],
                bundle_metadata_sha256=entry["bundle_metadata_sha256"],
                batch_container_id=batch_id,
                batch_metadata_sha256=digest(batch_metadata),
                batch_row=1 - i,
                execution_fingerprint=EXECUTION_FINGERPRINT,
            )
            for i, entry in enumerate(entries)
        ]
        map_bytes = canonical_map(header, wire_rows)
        rroot = tmp_path / "enriched-root"
        rroot.mkdir(mode=0o700)
        owners = (
            esp.OwnerDeclaration(
                x["target"].chunk_id, x["handle"][2],
                x["handle"][1].plan_bytes, x["handle"][0]),
            esp.OwnerDeclaration(
                y["target"].chunk_id, y["handle"][2],
                y["handle"][1].plan_bytes, y["handle"][0]),
        )
        d0 = dict(store=store, derived=derived)
        staged = bfb.build_enriched(
            store,
            derived,
            map_bytes,
            tuple(sorted((x["bundle_id"], y["bundle_id"]))),
            (),
            econtext(),
            owners=owners,
            grants=GRANTS_OK,
            restrictions=None,
            template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY,
        )
        final = final_id_of(staged.core_bytes)
        published = publish(
            d0, rroot, staged.core_bytes, staged.files, owners=owners)
        assert published.created and published.snapshot_id == final
        select(d0, rroot, final, owners=owners)
        # The actual retained row ordering and identities in the
        # held catalog, observed under one temporary caller-owned pin.
        observation = [v2.POLICY]
        owner = pin.PinOwner()
        owner._acquire_expected_enriched_selected_data(
            store,
            derived,
            str(rroot),
            final,
            1,
            end=time.monotonic() + 30.0,
            owners=owners,
            grants=GRANTS_OK,
            restrictions=None,
            template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            policy_observation=lambda: observation[0],
        )
        try:
            assert owner.state == "ACTIVE"
            held = owner.check(deadline_ms=30000)
            core_sha256 = held.pointer.core_sha256
            assert held.pointer.snapshot_id == final
            held_catalog = catalog.load_retained_enriched_catalog(
                owner, store, derived, str(rroot), deadline_ms=30000)
            row_index = {
                json.loads(r.declaration_bytes)["chunk_id"]: i
                for i, r in enumerate(held_catalog.rows)
            }
            assert len(held_catalog.rows) == 2
            ordinal_x = row_index[x["target"].chunk_id]
            ordinal_y = row_index[y["target"].chunk_id]
            assert ordinal_x != ordinal_y
        finally:
            owner.close()
        yield dict(
            store=store,
            derived=derived,
            derived_root=derived_root,
            root=rroot,
            final=final,
            core_sha256=core_sha256,
            catalog_id=held_catalog.catalog_id,
            revision_x=revision_x,
            revision_y=revision_y,
            target_x=x["target"],
            target_y=y["target"],
            fragment_x=x["fragment"],
            fragment_y=y["fragment"],
            block_x=x["block"],
            block_y=y["block"],
            handle_x=x["handle"],
            handle_y=y["handle"],
            raw_x=raw_x,
            raw_y=raw_y,
            rep_x=x["rep"],
            rep_y=y["rep"],
            scope_sha256_x=x["scope_sha256"],
            scope_sha256_y=y["scope_sha256"],
            ordinal_x=ordinal_x,
            ordinal_y=ordinal_y,
            owners=owners,
        )
    finally:
        derived.close()
        store.close()


def _acquire_owners(d, root, final, observation):
    owner = pin.PinOwner()
    owner._acquire_expected_enriched_selected_data(
        d["store"],
        d["derived"],
        str(root),
        final,
        1,
        end=time.monotonic() + 30.0,
        owners=d["owners"],
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: observation[0],
    )
    return owner


def test_two_contributor_documents_select_by_admission_identity(
    dual_world, tmp_path, monkeypatch  # noqa: F811
):
    d = dual_world
    reached = _forbidden_session(monkeypatch)
    root = d["root"]
    owner = _acquire_owners(d, root, d["final"], [v2.POLICY])
    try:
        held = owner.check()
        reads = _read_trace(d, monkeypatch)
        ok_x = se.ExcerptAuthority(
            GRANTS_OK, None, "x",
            d["revision_x"].revision_id, d["scope_sha256_x"])
        ok_y = se.ExcerptAuthority(
            GRANTS_OK, None, "y",
            d["revision_y"].revision_id, d["scope_sha256_y"])
        # The changed current allowance for the second document that
        # still allows the bound scope: a pure authority digest
        # mismatch, not a reader-allowance refusal.
        extra_y = se.ExcerptAuthority(
            GRANTS_EXTRA, None, "y",
            d["revision_y"].revision_id, d["scope_sha256_y"])
        hit_x = se.OriginalHit(
            d["ordinal_x"], d["revision_x"].revision_id,
            d["scope_sha256_x"], d["target_x"].chunk_id,
            d["rep_x"].representation_id, d["block_x"].block_id,
            d["fragment_x"].start, d["fragment_x"].start + SPAN_CHARS)
        hit_y = se.OriginalHit(
            d["ordinal_y"], d["revision_y"].revision_id,
            d["scope_sha256_y"], d["target_y"].chunk_id,
            d["rep_y"].representation_id, d["block_y"].block_id,
            d["fragment_y"].start, d["fragment_y"].start + SPAN_CHARS)
        ex_x = _expose(d, root, owner, _provider([ok_x]), hit_x)
        ex_y = _expose(d, root, owner, _provider([ok_y]), hit_y)
        # The literal original bytes at the multi-codepoint character
        # offsets: a verbatim substring of each admitted source.
        assert ex_x.excerpt_bytes == d["block_x"].text[
            hit_x.start:hit_x.end].encode("utf-8")
        assert ex_y.excerpt_bytes == d["block_y"].text[
            hit_y.start:hit_y.end].encode("utf-8")
        assert ex_x.authority_sha256 == se._authority_hash(
            GRANTS_OK, None, "x",
            d["revision_x"].revision_id, d["scope_sha256_x"])
        assert ex_y.authority_sha256 == se._authority_hash(
            GRANTS_OK, None, "y",
            d["revision_y"].revision_id, d["scope_sha256_y"])
        source = catalog.load_retained_enriched_catalog(
            owner, d["store"], d["derived"], str(root))
        pack = ecp.build_evidence_citation_pack(
            (ex_x, ex_y), d["final"], source.catalog_id, REQUEST_ID)
        pre = len(reads)
        # The trusted observation provider selects the current source
        # by the supplied PackReleaseAdmission identity, never by
        # invocation order: per-document state, and the second
        # document's third observation carries the changed
        # still-allowing current allowance.
        calls = []
        per_doc = {"x": 0, "y": 0}
        states = {"x": [ok_x], "y": [ok_y, ok_y, extra_y]}

        def provider(boundary, admission):
            document = admission.document_id
            calls.append((boundary, admission))
            index = per_doc[document]
            per_doc[document] = index + 1
            return states[document][min(index, len(states[document]) - 1)]

        clock = [2000.0]

        def now():
            return clock[0]

        end = clock[0] + 30.0
        guard = per.build_release_guard(
            pin_owner=owner,
            held_value=held,
            catalog_id=source.catalog_id,
            pack=pack,
            operation_end=end,
            authorization_provider=provider,
            clock=now,
        )
        # The happy both-stages observations of both contributors:
        # the two distinct verified document/revision/scope keys, in
        # pack order, at each boundary.
        assert guard("before_exposure", pack) is True
        assert len(calls) == 2
        assert guard("after_completion", pack) is True
        assert len(calls) == 4
        assert [b for b, _ in calls] == [
            "before_exposure", "before_exposure",
            "after_completion", "after_completion"]
        assert [a.document_id for _, a in calls] == ["x", "y", "x", "y"]
        for _boundary, admission in calls:
            assert (
                admission.snapshot_id, admission.core_sha256
            ) == (d["final"], d["core_sha256"])
            assert admission.operation == per.RELEASE_OPERATION
            assert (
                admission.document_id, admission.revision_id,
                admission.scope_sha256,
            ) in (
                ("x", d["revision_x"].revision_id,
                 d["scope_sha256_x"]),
                ("y", d["revision_y"].revision_id,
                 d["scope_sha256_y"]),
            )
        # A later refusal on the second document: its third current
        # observation carries the changed still-allowing allowance,
        # recomputed against the carried authority digest, while the
        # first document's observation at that same stage still
        # passes.
        assert guard("after_completion", pack) is False
        assert len(calls) == 6
        assert calls[4][1].document_id == "x"
        assert calls[-1][1].document_id == "y"
        assert (
            calls[-1][1].revision_id, calls[-1][1].scope_sha256,
        ) == (d["revision_y"].revision_id, d["scope_sha256_y"])
        # The refusal releases nothing: no protected read, the pin and
        # the held value untouched, the existing held revalidation
        # reads distinct from the source excerpt owner's read.
        assert _exact_read_index(reads, pre, len(d["raw_x"])) is None
        assert _exact_read_index(reads, pre, len(d["raw_y"])) is None
        assert owner.state == "ACTIVE"
        assert owner.check() is held
        assert not reached
    finally:
        owner.close()
        assert owner.state == "CLOSED"
