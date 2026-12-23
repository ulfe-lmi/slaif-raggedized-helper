"""Bounded original excerpt admission over the exact retained enriched
pin (PAR-013-ORIGINAL-EXCERPTS-A).

The fixed private seam (``source_evidence.expose_retained_original_excerpt``)
serves one already selected admitted hit - one retained catalog row and
one native block span in character offsets, carrying the expected
immutable revision, scope digest and retained chunk/representation
identity - through one actual held enriched pin and its exact retained
catalog, with the trusted owner's current-authorization observation and
one caller-established fixed monotonic end:

- one genuine deterministic positive over one actual final enriched
  publication from the actual staged builder output of one non-ASCII
  original: the actual generation-1 selection is acquired under its
  expected identity, the released excerpt bytes are the literal native
  block text slice at the multi-codepoint character offsets (a verbatim
  substring of the original file bytes, distinct from the enriched
  render stored on the same row), and the exact document, revision,
  block, span, version, title, anchor, retained catalog identity,
  original extraction identity, actual block character length and bound
  immutable provenance Scope agree under the fixed boundary sequence
  before_read, before_read and before_return;
- a changed current allowance at the release observation (denied, and
  changed-but-still-allowing through a distinct authority) refuses
  content-free after the explicit verified original read: the read is
  proven to have happened exactly once between the second before_read
  observation and the release observation;
- the held pin's full revalidation refuses before any authorization
  observation: a same-sized different revision behind the declared
  concrete revision, and an unavailable original, each with the
  explicit verified read proven never reached;
- the current per-document admission refuses before the read: a changed
  allowance at the second observation, and a scope-allowed observation
  carrying a current different admitted revision or scope digest, each
  with the read proven not to have happened;
- a mismatched scope refuses: a span escaping every source fragment of
  the bound chunk, and an ordinal beyond the retained rows;
- the fixed boundary: a closed owner, a non-owner caller, wrong stores,
  a wrong root and malformed fixed ends all refuse content-free before
  any read.

All synthetic and offline: the owned 127.0.0.1 loopback and the cached
synthetic native fixture are the only execution; the entry under test
starts no worker and loads no model package or weights.  Baseline
NOT_RUN. DHA NONE.
"""

import hashlib
import json
import os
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
from test_raw_snapshot_directory_composition import (  # noqa: F401, E402
    restore_owned_directories,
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
    ingestion_store,
)
from slaif_raggedized_helper import (  # noqa: E402
    native_tokenizers as nt,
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

SPACE_ID = "a" * 64
DEFINITION_FINGERPRINT = "sha256:" + "c" * 64
EXECUTION_FINGERPRINT = "d" * 64
DOC = (
    "# Caf\u00e9 guide\n\n"
    "Caf\u00e9\u0301 r\u00e9sum\u00e9: na\u00efve caf\u00e9. \u4e16\u754c\u4f60\u597d. "
    "\u041f\u0440\u0438\u0432\u0435\u0442 \u0441\u0432\u0435\u0442.\n\n"
    + "alpha beta gamma delta epsilon. " * 40
    + "\n"
)
SPAN_CHARS = 24
GRANTS_DENIED = p.Grants(
    schema_version=1,
    corpora=("other",),
    versions=("1",),
    labels=("internal",),
)


def _tree(root):
    out = {}
    for path in sorted(Path(root).rglob("*")):
        if path.is_file():
            out[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    return out


@pytest.fixture
def excerpt_world(tmp_path, server):
    """One actual staged enriched snapshot over one non-ASCII original:
    the shared synthetic native session, the real bundle, one real
    owned annotation, the real enriched render and the admitted row,
    all under the locked synthetic setup."""
    paths, runtime, make = make_native(tmp_path)
    raw = DOC.encode("utf-8")
    root = tmp_path / "root"
    root.mkdir()
    (root / "x").write_bytes(raw)
    source = dict(
        logical_id="x",
        relative_path="x",
        display_uri="urn:owned-x",
        corpus="ctx",
        access_labels=["internal"],
        processing_approved=True,
        redistribution_rights="allowed",
        media_type="text/markdown",
        version="1",
        title="Caf\u00e9 Titre",
        size=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
    )
    sources = parse_manifest(
        json.dumps(dict(schema_version=1, sources=[source])).encode()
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
        revision = store.admit(root, sources[0])
        metadata, members, item, result = make_bundle(store, revision, defs, runtime)
        assert len(result.chunks) >= 1
        # The target is the chunk carrying the richest native source
        # fragment in multi-codepoint text; the fixture refuses loudly
        # if the locked setup stops producing it.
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
            key=lambda pair: sum(1 for ch in pair[0].copied_text if ord(ch) > 127),
        )
        ordinal = result.chunks.index(target)
        assert fragment.end - fragment.start >= SPAN_CHARS
        block = next(b for b in item.blocks if b.block_id == fragment.block_id)
        journey = dict(
            store=store,
            rev_a=revision,
            registry=p.Registry((revision,), (item.dependency,), item.blocks),
            blocks=item.blocks,
            extraction_id=item.dependency.extraction_id,
        )
        handle = _complete(journey, target, tmp_path, "ex-a", derived, server)
        assert handle[3].status == "RUNNING" and handle[5].count("/v1/responses") == 1
        bundle_id = ingestion_store.publish(store, derived, metadata, members)
        bundle = ingestion_store.load(store, derived, bundle_id)
        scope = bundle.scope.model_dump(mode="json")
        # The canonical source-scope digest of the bundle scope: the
        # exact bytes the retained row must carry for the bound chunk.
        scope_sha256 = hashlib.sha256(
            se._json(bundle.scope.model_dump(mode="json"))
        ).hexdigest()
        partition = schema.fingerprint(
            dict(
                schema=1,
                corpus=scope["corpus"],
                version=scope["version"],
                labels=scope["labels"],
            )
        )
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
        # The distinct enriched render is different from the original
        # stored block text on the same row.
        assert rep.text != block.text
        matrix = np.zeros((1, 1024), dtype="<f4")
        matrix[0, 0] = 1.0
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
            chunk_policy_fingerprint=target.policy_id.removeprefix("sha256:"),
            normalization_policy_id=embedding_vectors.POLICY_ID,
        )
        scope_sha = schema.fingerprint(
            dict(kind="embedding-source-scope-v1", scope=rep.scope.model_dump(mode="json"))
        )[7:]
        batch_obj = dict(
            schema=1,
            kind="embedding-batch-v1",
            dependencies=dict(
                space_id=SPACE_ID,
                inventory_id="b" * 64,
                definition_fingerprint="c" * 64,
                execution_fingerprint=EXECUTION_FINGERPRINT,
                tokenizer_sha256=defs[1].sha256,
                representation_policy_fingerprint=header["representation_policy_fingerprint"],
                normalization_policy_id=embedding_vectors.POLICY_ID,
            ),
            rows=[
                dict(
                    chunk_id=rep.chunk_id,
                    revision_id=rep.revision_id,
                    extraction_id=rep.extraction_id,
                    representation_id=rep.representation_id,
                    rendered_sha256=rep.rendered_sha256,
                    source_scope_sha256=scope_sha,
                    input_sha256=rep.count.input_sha256,
                    token_count=rep.count.count,
                )
            ],
            vector_container_sha256=enc.container_sha256,
            vector_payload_sha256=enc.payload_sha256,
            codec_policy_fingerprint=bs.POLICY.fingerprint(),
        )
        batch_metadata = wire(batch_obj)
        batch_id = bs.publish(derived, batch_metadata, enc.container)
        wire_rows = [
            rrs.Row(
                ordinal=ordinal,
                partition_id=partition,
                partition_row=0,
                chunk_id=rep.chunk_id,
                revision_id=rep.revision_id,
                extraction_id=rep.extraction_id,
                representation_id=rep.representation_id,
                rendered_sha256=rep.rendered_sha256,
                source_scope_sha256=scope_sha,
                input_sha256=rep.count.input_sha256,
                token_count=rep.count.count,
                bundle_container_id=bundle_id,
                bundle_metadata_sha256=digest(bundle.metadata_json),
                batch_container_id=batch_id,
                batch_metadata_sha256=digest(batch_metadata),
                batch_row=0,
                execution_fingerprint=EXECUTION_FINGERPRINT,
            )
        ]
        yield dict(
            store=store,
            derived=derived,
            derived_root=derived_root,
            revision=revision,
            target=target,
            ordinal=ordinal,
            fragment=fragment,
            block=block,
            handle=handle,
            raw=raw,
            partition=partition,
            header=header,
            wire_rows=wire_rows,
            map_bytes=canonical_map(header, wire_rows),
            bundle_id=bundle_id,
            scope_sha256=scope_sha256,
        )
    finally:
        derived.close()
        store.close()


def _owners(d):
    handle = d["handle"]
    return (
        esp.OwnerDeclaration(d["target"].chunk_id, handle[2], handle[1].plan_bytes, handle[0]),
    )


def _stage(d, root):
    staged = bfb.build_enriched(
        d["store"],
        d["derived"],
        d["map_bytes"],
        (d["bundle_id"],),
        (),
        econtext(),
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )
    final = final_id_of(staged.core_bytes)
    published = publish(d, root, staged.core_bytes, staged.files, owners=_owners(d))
    assert published.created and published.snapshot_id == final
    select(d, root, final, owners=_owners(d))
    return final


def _acquire(d, root, final, observation):
    owner = pin.PinOwner()
    owner._acquire_expected_enriched_selected_data(
        d["store"],
        d["derived"],
        str(root),
        final,
        1,
        end=time.monotonic() + 30.0,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: observation[0],
    )
    return owner


def _authority(d, grants=GRANTS_OK, restrictions=None, revision_id=None, scope_sha256=None):
    return se.ExcerptAuthority(
        grants,
        restrictions,
        "x",
        d["revision"].revision_id if revision_id is None else revision_id,
        d["scope_sha256"] if scope_sha256 is None else scope_sha256,
    )


def _provider(state, reads=None):
    boundaries = []
    marks = [] if reads is not None else None

    def provider(boundary, admission):
        boundaries.append(boundary)
        if marks is not None:
            marks.append(len(reads))
        return state[min(len(boundaries) - 1, len(state) - 1)]

    provider.boundaries = boundaries
    provider.marks = marks
    return provider


def _hit(d, start=None, end=None):
    return se.OriginalHit(
        d["ordinal"],
        d["revision"].revision_id,
        d["scope_sha256"],
        d["target"].chunk_id,
        d["wire_rows"][0].representation_id,
        d["block"].block_id,
        d["fragment"].start if start is None else start,
        d["fragment"].start + SPAN_CHARS if end is None else end,
    )


def _expose(d, root, owner, provider, hit):
    return se.expose_retained_original_excerpt(
        d["store"],
        d["derived"],
        str(root),
        owner,
        hit,
        provider,
        end=time.monotonic() + 30.0,
    )


def _read_trace(d, monkeypatch):
    """One wrapper over the trusted store's verified-read seam that
    records every call as (revision_id, max_bytes).  The retained
    materialization's internal revalidation reads are bounded to the
    structural policy cap, while the seam's explicit verified original
    read is bounded to the exact declared source size, so the exact-size
    read alone identifies the protected seam read."""
    original_read = d["store"].read_verified
    reads = []

    def wrapper(revision_id, *, max_bytes):
        reads.append((revision_id, max_bytes))
        return original_read(revision_id, max_bytes=max_bytes)

    monkeypatch.setattr(d["store"], "read_verified", wrapper)
    return reads


def _exact_read_index(reads, start, size):
    for i in range(start, len(reads)):
        if reads[i][1] == size:
            return i
    return None


def test_retained_excerpt_releases_the_literal_original_bytes(
    excerpt_world, tmp_path, monkeypatch
):  # noqa: F811
    d = excerpt_world
    reached = _forbidden_session(monkeypatch)
    pre_counts = d["handle"][5].count("/v1/responses")
    pre_trees = {str(d["store"].root): _tree(d["store"].root)}

    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    final = _stage(d, root)
    observation = [v2.POLICY]
    owner = _acquire(d, root, final, observation)
    held = owner.check()
    assert owner.state == "ACTIVE"

    reads = _read_trace(d, monkeypatch)
    provider = _provider([_authority(d)], reads)
    hit = _hit(d)
    result = _expose(d, root, owner, provider, hit)
    # The fixed boundary sequence: the initial allowance, the same
    # current allowance after the retained materialization and the
    # fresh release observation, all under one fixed end.
    assert provider.boundaries == ["before_read", "before_read", "before_return"]
    # The exact one explicit verified original read: the one read
    # bounded to the exact declared source size, of the declared
    # revision, positioned after the second before_read observation
    # and before the release observation.
    size = len(d["raw"])
    assert [
        (rid, mb) for rid, mb in reads if mb == size
    ] == [(d["revision"].revision_id, size)]
    assert provider.marks[1] < _exact_read_index(reads, 0, size) < provider.marks[2]
    # The exact retained catalog identity and row.
    source = catalog.load_retained_enriched_catalog(
        owner, d["store"], d["derived"], str(root)
    )
    row = source.rows[d["ordinal"]]
    # The literal original bytes at the multi-codepoint character
    # offsets: a verbatim substring of the original file bytes, distinct
    # from the enriched render stored on the same row.
    expected_text = d["block"].text[hit.start : hit.end]
    assert any(ord(ch) > 127 for ch in expected_text)
    assert result.excerpt_bytes == expected_text.encode("utf-8")
    assert result.excerpt_bytes in d["raw"]
    assert row.rendered_bytes != result.excerpt_bytes
    assert row.rendered_bytes.decode("utf-8") != d["block"].text
    # The character offsets are not byte offsets: the same-width
    # byte-range slice at the span's own byte position is different
    # content, while the character slice is the exact original text.
    block_bytes = d["block"].text.encode("utf-8")
    byte_offset = block_bytes.index(result.excerpt_bytes)
    naive = block_bytes[
        byte_offset : byte_offset + (hit.end - hit.start)
    ].decode("utf-8", "ignore")
    assert len(result.excerpt_bytes) > hit.end - hit.start
    assert naive != expected_text
    # The exact document, revision, block, span, version, title and
    # anchor needed by downstream assembly.
    assert (
        result.document_id,
        result.revision_id,
        result.block_id,
        result.start,
        result.end,
        result.version,
        result.title,
        result.anchor,
    ) == (
        "x",
        d["revision"].revision_id,
        d["block"].block_id,
        hit.start,
        hit.end,
        "1",
        "Caf\u00e9 Titre",
        d["block"].anchor,
    )
    # The original extraction identity, the actual block character
    # length and the bound immutable provenance Scope already verified.
    assert result.extraction_id == d["target"].extraction_id
    assert result.block_chars == len(d["block"].text)
    assert type(result.scope) is p.Scope
    assert result.scope == p.admit_record("Scope", row.scope_bytes)
    assert (result.snapshot_id, result.catalog_id) == (final, source.catalog_id)
    assert (result.chunk_id, result.representation_id) == (
        d["wire_rows"][0].chunk_id,
        d["wire_rows"][0].representation_id,
    )
    assert result.scope_sha256 == d["scope_sha256"] == hashlib.sha256(
        row.scope_bytes
    ).hexdigest()
    assert result.block_text_sha256 == d["block"].text_sha256
    assert result.source_sha256 == d["revision"].source.sha256
    assert result.excerpt_sha256 == hashlib.sha256(result.excerpt_bytes).hexdigest()
    # The released evidence is bound to the first observed authority.
    assert result.authority_sha256 == se._authority_hash(
        GRANTS_OK, None, "x", d["revision"].revision_id, d["scope_sha256"]
    )
    assert (
        result.authorization_status,
        result.qualification,
    ) == ("SUPPLIED_SCOPE_CHECKS_ONLY", "NOT_QUALIFIED")
    # The held pin and the durable evidence are unchanged.
    assert owner.state == "ACTIVE"
    assert owner.check() == held
    assert d["handle"][5].count("/v1/responses") == pre_counts
    assert {str(d["store"].root): _tree(d["store"].root)} == pre_trees
    owner.close()
    assert owner.state == "CLOSED"
    assert not reached


def test_excerpt_release_refusals(excerpt_world, tmp_path, monkeypatch):  # noqa: F811
    d = excerpt_world
    reached = _forbidden_session(monkeypatch)
    pre_counts = d["handle"][5].count("/v1/responses")
    pre_trees = {
        str(d["store"].root): _tree(d["store"].root),
        str(d["derived_root"]): _tree(d["derived_root"]),
    }

    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    final = _stage(d, root)
    observation = [v2.POLICY]
    owner = _acquire(d, root, final, observation)
    held = owner.check()
    blob_path = d["store"].root / "blobs" / d["revision"].source.sha256
    good_blob = blob_path.read_bytes()
    hit = _hit(d)
    reads = _read_trace(d, monkeypatch)
    size = len(d["raw"])

    # The held pin's full revalidation refuses before any
    # authorization observation: a same-sized different revision
    # behind the declared concrete revision...
    half = len(good_blob) // 2
    tampered = good_blob[:half] + bytes(b ^ 0xFF for b in good_blob[half:])
    assert len(tampered) == len(good_blob) and tampered != good_blob
    blob_path.write_bytes(tampered)
    before = len(reads)
    swapped = _provider([_authority(d)], reads)
    with pytest.raises(se.SourceEvidenceError):
        _expose(d, root, owner, swapped, hit)
    assert swapped.boundaries == []
    assert _exact_read_index(reads, before, size) is None
    assert owner.state == "ACTIVE"
    blob_path.write_bytes(good_blob)
    # ...and an unavailable original, each with the explicit verified
    # read never reached.
    moved = blob_path.parent / (blob_path.name + ".hidden")
    os.replace(blob_path, moved)
    before = len(reads)
    missing = _provider([_authority(d)], reads)
    with pytest.raises(se.SourceEvidenceError):
        _expose(d, root, owner, missing, hit)
    assert missing.boundaries == []
    assert _exact_read_index(reads, before, size) is None
    assert owner.state == "ACTIVE"
    os.replace(moved, blob_path)

    # A changed current allowance at the release observation refuses
    # after the explicit verified read: the exact-size read of the
    # declared revision lands between the second before_read
    # observation and the release observation.  A denied release
    # observation...
    before = len(reads)
    denied = _provider(
        [_authority(d), _authority(d), _authority(d, grants=GRANTS_DENIED)],
        reads,
    )
    with pytest.raises(se.SourceEvidenceError):
        _expose(d, root, owner, denied, hit)
    assert denied.boundaries == ["before_read", "before_read", "before_return"]
    assert denied.marks[1] < _exact_read_index(reads, before, size) < denied.marks[2]
    # ...and a changed-but-still-allowing distinct authority.
    before = len(reads)
    restricted = p.Restrictions(schema_version=1, corpora=("ctx",), versions=("1",))
    changed = _provider(
        [_authority(d), _authority(d), _authority(d, restrictions=restricted)],
        reads,
    )
    with pytest.raises(se.SourceEvidenceError):
        _expose(d, root, owner, changed, hit)
    assert changed.boundaries == ["before_read", "before_read", "before_return"]
    assert changed.marks[1] < _exact_read_index(reads, before, size) < changed.marks[2]

    # A changed current allowance at the second observation refuses
    # before the explicit read.
    before = len(reads)
    early = _provider([_authority(d), _authority(d, grants=GRANTS_DENIED)], reads)
    with pytest.raises(se.SourceEvidenceError):
        _expose(d, root, owner, early, hit)
    assert early.boundaries == ["before_read", "before_read"]
    assert _exact_read_index(reads, before, size) is None

    # A scope-allowed observation carrying a current different admitted
    # revision or scope digest refuses before the explicit read.
    before = len(reads)
    other_revision = _provider(
        [
            _authority(d, revision_id="sha256:" + "f" * 64),
            _authority(d, revision_id="sha256:" + "f" * 64),
        ],
        reads,
    )
    with pytest.raises(se.SourceEvidenceError):
        _expose(d, root, owner, other_revision, hit)
    assert other_revision.boundaries == ["before_read", "before_read"]
    assert _exact_read_index(reads, before, size) is None
    before = len(reads)
    other_scope = _provider(
        [_authority(d, scope_sha256="0" * 64),
         _authority(d, scope_sha256="0" * 64)],
        reads,
    )
    with pytest.raises(se.SourceEvidenceError):
        _expose(d, root, owner, other_scope, hit)
    assert other_scope.boundaries == ["before_read", "before_read"]
    assert _exact_read_index(reads, before, size) is None

    # A mismatched scope refuses: a span escaping every source fragment
    # of the bound chunk, and an ordinal beyond the retained rows, each
    # before the explicit read.
    before = len(reads)
    escape = _hit(d, start=d["fragment"].end - 5, end=d["fragment"].end + 10)
    escape_provider = _provider([_authority(d)], reads)
    with pytest.raises(se.SourceEvidenceError):
        _expose(d, root, owner, escape_provider, escape)
    assert _exact_read_index(reads, before, size) is None
    before = len(reads)
    beyond = se.OriginalHit(
        d["ordinal"] + 1,
        d["revision"].revision_id,
        d["scope_sha256"],
        d["target"].chunk_id,
        d["wire_rows"][0].representation_id,
        d["block"].block_id,
        d["fragment"].start,
        d["fragment"].end,
    )
    beyond_provider = _provider([_authority(d)], reads)
    with pytest.raises(se.SourceEvidenceError):
        _expose(d, root, owner, beyond_provider, beyond)
    assert _exact_read_index(reads, before, size) is None

    assert owner.state == "ACTIVE"
    assert owner.check() == held
    assert d["handle"][5].count("/v1/responses") == pre_counts
    assert {
        str(d["store"].root): _tree(d["store"].root),
        str(d["derived_root"]): _tree(d["derived_root"]),
    } == pre_trees
    owner.close()
    assert owner.state == "CLOSED"
    assert not reached


def test_excerpt_boundary_refusals(excerpt_world, tmp_path, monkeypatch):  # noqa: F811
    d = excerpt_world
    reached = _forbidden_session(monkeypatch)

    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    final = _stage(d, root)
    observation = [v2.POLICY]
    owner = _acquire(d, root, final, observation)
    provider = _provider([_authority(d)])
    hit = _hit(d)
    args = (d["store"], d["derived"], str(root), owner, hit, provider)
    reads = _read_trace(d, monkeypatch)

    # A non-owner caller and wrong store types.
    with pytest.raises(se.SourceEvidenceError):
        se.expose_retained_original_excerpt(
            *args[:3], object(), hit, provider, end=time.monotonic() + 30.0
        )
    with pytest.raises(se.SourceEvidenceError):
        se.expose_retained_original_excerpt(
            d["derived"], d["derived"], str(root), owner, hit, provider,
            end=time.monotonic() + 30.0,
        )
    # A wrong root, a non-hit and a non-callable observation.
    with pytest.raises(se.SourceEvidenceError):
        se.expose_retained_original_excerpt(
            d["store"], d["derived"], str(root) + "x", owner, hit, provider,
            end=time.monotonic() + 30.0,
        )
    with pytest.raises(se.SourceEvidenceError):
        se.expose_retained_original_excerpt(
            d["store"], d["derived"], str(root), owner, "x", provider,
            end=time.monotonic() + 30.0,
        )
    with pytest.raises(se.SourceEvidenceError):
        se.expose_retained_original_excerpt(
            d["store"], d["derived"], str(root), owner, hit, None,
            end=time.monotonic() + 30.0,
        )
    # A malformed fixed monotonic end: not a finite float, already in
    # the past, or farther out than the fixed bound.
    for bad in (0, "120000", float("inf"), time.monotonic() - 1.0,
                time.monotonic() + 125.0):
        with pytest.raises(se.SourceEvidenceError):
            se.expose_retained_original_excerpt(*args, end=bad)
    # An empty span and a negative offset.
    for span in (
        (d["fragment"].start, d["fragment"].start),
        (-1, d["fragment"].start + 2),
    ):
        with pytest.raises(se.SourceEvidenceError):
            _expose(d, root, owner, _provider([_authority(d)]), _hit(d, *span))
    # A closed owner.
    owner.close()
    assert owner.state == "CLOSED"
    with pytest.raises(se.SourceEvidenceError):
        se.expose_retained_original_excerpt(*args, end=time.monotonic() + 30.0)
    # No boundary refusal reaches a verified original read.
    assert reads == []
    assert not reached
