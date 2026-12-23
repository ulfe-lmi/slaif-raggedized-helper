"""Exact cited original reopen witnesses (objective 013,
PAR-013-CITED-ORIGINAL-REOPEN-A).

The private original source opener
(``private_citation_source.open_cited_original_source``) composes the
reviewed 013-a components for one server-owned citation association
over the actual held enriched snapshot and its exact retained
catalog: the exact validated citation registry selector, the fresh
private source-read authorization boundary under one owner-established
absolute end and the retained original excerpt owner (the validated
native fragment, the explicit verified original read and the held pin
revalidation).  The deterministic positive case opens one exact
retained non-ASCII span with its expected anchor from one non-ASCII
original; the released bytes are the literal native block text slice
at the retained row's validated native fragment offsets, never a
substring match over a reopened blob.  The selector binds to the
actual held snapshot, and the server-owned approved retained row
identifiers of the approved original excerpt associated with the
validated selector (the exact chunk and representation identity,
validated at entry in the retained catalog's canonical row identity
form) together with the selector's revision and retained scope
checksum select the one exact retained row - no first-row choice on
revision and scope alone: the architecture deliberately admits
overlapping source chunks, so an already allocated citation may be
contained in more than one retained row of the same original, the
approved identifiers are what select the exact row, and the
published span identity stays independent of retrieval overlap - so
a selector of a different held snapshot, of a wrong approved row
identity, or of a row the held snapshot does not carry, refuses even
when the reconstructed bytes would match, and a direct two-row
same-revision/scope fixture proves the selection rule alongside the
real retained tests.
The permitted newer revision sharing the same verified blob
uses its own actual retained snapshot and remains independently
readable after the older revision record becomes unavailable, while
the exact older selector gives the one fixed content-free refusal at
the held pin revalidation boundary; the same absence holds when only the newer
revision/scope pair is currently admitted, a changed current
selection at release gives no source bytes, a denied reader
refuses before any pin effect, a deterministic boundary witness
completes the fresh policy phase near the original end and proves
no subsequent protected pin or catalog operation starts when fewer
than one full millisecond of the fixed end remains (the per-call
budget never floors the one absolute end, and the clock advances
only after the actual authorized policy phase returns), and a wrong
approved row identity drives the entry itself with no explicit
verified read at the exact declared size and no release.  All
synthetic and offline:
the owned
127.0.0.1 loopback, the cached synthetic native fixture and the
existing retained original test setup are the only execution; no
canonical, live, supplied-policy or service resource is touched and
no production hook is added.  Baseline NOT_RUN. DHA NONE.
"""

import hashlib
import json
import os
import sys
import time
import types
from dataclasses import asdict, replace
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
    citation_registry,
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
    private_citation_source as pcs,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_capture as capture,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_payload as payload_install,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_request as ppr,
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

DOC = (
    "# Caf\u00e9 guide\n\n"
    "Caf\u00e9\u0301 r\u00e9sum\u00e9: na\u00efve caf\u00e9. \u4e16\u754c\u4f60\u597d. "
    "\u041f\u0440\u0438\u0432\u0435\u0442 \u0441\u0432\u0435\u0442.\n\n"
    + "alpha beta gamma delta epsilon. " * 40
    + "\n"
)
SPAN_CHARS = 24
SPACE_ID = "a" * 64
DEFINITION_FINGERPRINT = "sha256:" + "c" * 64
EXECUTION_FINGERPRINT = "d" * 64
DOC_ID = "x"
SNAPSHOT_ID = "sha256:" + "a" * 64
EXTRACTION_ID = p.extraction_id("native text extraction")

_KIND = "slaif-current-policy-selection-v1"
_SELECTION = "current-policy.json"
_MAGIC = b"slaif-supplied-policy-view-v1\n"
SUPPLIED = b"synthetic-supplied-" + b"b" * 24  # exactly 43
PRINCIPAL_ID = "cited-1"
VERIFIER = hashlib.sha256(SUPPLIED).digest()
OPERATIONS_SRC = ("sources:read",)
CORPORA = ("ctx",)
LABELS = ("internal",)


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _u32(value):
    return value.to_bytes(4, "big")


def _s(text):
    return _u32(len(text.encode("utf-8"))) + text.encode("utf-8")


def encode_principal(principal_id, verifier, operations, corpora=(), versions=(), labels=()):
    parts = [_s(principal_id), _u32(32) + verifier, _u32(len(operations))]
    for operation in operations:
        parts.append(_s(operation))
    parts.append(_u32(1))
    for values in (corpora, versions, labels):
        parts.append(_u32(len(values)))
        for value in values:
            parts.append(_s(value))
    return b"".join(parts)


def encode_policy(principals, documents):
    """Independent test-side wire framing per the typed component grammar."""
    parts = [_MAGIC, _u32(1), _u32(len(principals))]
    for principal in principals:
        parts.append(encode_principal(*principal))
    parts.append(_u32(len(documents)))
    for document_id, pairs in documents:
        parts.append(_s(document_id))
        parts.append(_u32(len(pairs)))
        for revision_id, scope_digest in pairs:
            parts.append(_s(revision_id))
            parts.append(_s(scope_digest))
    return b"".join(parts)


def _render_selection(generation, wire_bytes, wire_sha256):
    return json.dumps(
        {
            "generation": generation,
            "kind": _KIND,
            "schema": 1,
            "wire_bytes": wire_bytes,
            "wire_sha256": wire_sha256,
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("ascii")


def _write_private(path, data, mode=0o400):
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, data)
    finally:
        os.close(fd)
    os.chmod(str(path), mode)


def _install_policy(base, name, principals, documents):
    # The real current-policy writer installs the exact admitted wire
    # bytes at their immutable digest name; selection remains a
    # separate trusted-writer publication.
    root = base / name
    root.mkdir(mode=0o700)
    os.chmod(str(root), 0o700)
    payload = encode_policy(principals, documents)
    receipt = payload_install.install_policy_payload(
        payload, directory=str(root), deadline_ms=30000
    )
    assert receipt.outcome is payload_install.PayloadInstallOutcome.INSTALLED
    return root, payload


def _publish_selection(root, generation, payload):
    # Trusted-writer fixture role: publish one new selected record.
    repl = Path(root).parent / ("swap-" + str(generation) + ".json")
    _write_private(repl, _render_selection(generation, len(payload), _digest(payload)))
    os.replace(str(repl), str(Path(root) / _SELECTION))


def _reader(root):
    return capture.PolicyCaptureReader(str(root))


def _counts():
    return {"capture": 0, "read_selection": 0, "admit": 0, "match": 0, "match_operations": []}


def _install_counting(monkeypatch, reader, counts, *, before_second_read=None):
    # Counting wrappers that delegate the real functions at the intended
    # boundaries; the real bound methods are always taken from the class,
    # so reinstalls never wrap a prior wrapper.  No production hook is
    # added.
    real_capture = capture.PolicyCaptureReader.capture.__get__(reader, type(reader))
    real_read_selection = capture.PolicyCaptureReader.read_selection.__get__(reader, type(reader))
    real_admit = ppr.admit_policy_bytes
    real_match = ppr.match_supplied

    def counting_capture(*args, **kwargs):
        counts["capture"] += 1
        return real_capture(*args, **kwargs)

    def counting_read_selection(*args, **kwargs):
        counts["read_selection"] += 1
        if before_second_read is not None and counts["read_selection"] == 2:
            before_second_read()
        return real_read_selection(*args, **kwargs)

    def counting_admit(data):
        counts["admit"] += 1
        return real_admit(data)

    def counting_match(policy, supplied, operations):
        counts["match"] += 1
        counts["match_operations"].append(tuple(operations))
        return real_match(policy, supplied, operations)

    monkeypatch.setattr(reader, "capture", counting_capture)
    monkeypatch.setattr(reader, "read_selection", counting_read_selection)
    monkeypatch.setattr(ppr, "admit_policy_bytes", counting_admit)
    monkeypatch.setattr(ppr, "match_supplied", counting_match)


def _install_policy_world(tmp_path, monkeypatch, name, *, versions, documents,
                          corpora=CORPORA, before_second_read=None):
    principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, tuple(corpora),
                 tuple(versions), LABELS)
    root, payload = _install_policy(tmp_path, name, [principal], documents)
    _publish_selection(root, 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts,
                      before_second_read=before_second_read)
    return root, payload, reader, counts


def _fixed_refusal(excinfo):
    error = excinfo.value
    assert type(error) is pcs.CitationSourceError
    assert error.args == ("cited original source refused",)
    assert error.__cause__ is None and error.__context__ is None
    return error


def _refuse(call, counts, expected):
    # One fixed content-free refusal, and the exact reader effects
    # the actual fixed-end policy path provably ran before the
    # refusing boundary.
    with pytest.raises(pcs.CitationSourceError) as excinfo:
        call()
    _fixed_refusal(excinfo)
    assert counts == expected
    return excinfo


def _after_cycle(counts):
    # The genuine full view cycle of one fresh authorization: one
    # capture, one decode, one genuine match and one fresh selected
    # reread, before any later boundary may refuse.
    out = dict(counts)
    out["capture"] += 1
    out["read_selection"] += 1
    out["admit"] += 1
    out["match"] += 1
    out["match_operations"] = counts["match_operations"] + [("sources:read",)]
    return out


def _source_record(version, title):
    raw = DOC.encode("utf-8")
    return dict(
        logical_id=DOC_ID,
        relative_path=DOC_ID,
        display_uri="urn:owned-x",
        corpus=CORPORA[0],
        access_labels=list(LABELS),
        processing_approved=True,
        redistribution_rights="allowed",
        media_type="text/markdown",
        version=version,
        title=title,
        size=len(raw),
        sha256=_digest(raw),
    )


def _tree(root):
    out = {}
    for path in sorted(Path(root).rglob("*")):
        if path.is_file():
            out[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    return out


def _stage_world(store, derived, rev, defs, runtime, tmp_path, server, name):
    # One actual staged enriched snapshot over one non-ASCII original
    # revision, reusing the existing retained original test setup.
    metadata, members, item, result = make_bundle(store, rev, defs, runtime)
    assert len(result.chunks) >= 1
    # The target is the chunk carrying the richest native source
    # fragment in multi-codepoint text; the fixture refuses loudly if
    # the locked setup stops producing it.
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
    registry = p.Registry((rev,), (item.dependency,), item.blocks)
    handle = _complete(
        dict(
            store=store,
            rev_a=rev,
            registry=registry,
            blocks=item.blocks,
            extraction_id=item.dependency.extraction_id,
        ),
        target,
        tmp_path,
        name,
        derived,
        server,
    )
    assert handle[3].status == "RUNNING" and handle[5].count("/v1/responses") == 1
    bundle_id = ingestion_store.publish(store, derived, metadata, members)
    bundle = ingestion_store.load(store, derived, bundle_id)
    # The canonical source-scope digest of the bundle scope: the exact
    # retained checksum the retained row must carry for the bound chunk.
    scope_sha256 = _digest(se._json(bundle.scope.model_dump(mode="json")))
    scope_dump = bundle.scope.model_dump(mode="json")
    partition = schema.fingerprint(
        dict(
            schema=1,
            corpus=scope_dump["corpus"],
            version=scope_dump["version"],
            labels=scope_dump["labels"],
        )
    )
    rep = er._owned_enriched_render(
        handle[2],
        handle[1].plan_bytes,
        handle[0],
        original=rev,
        registry=registry,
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
    return dict(
        store=store,
        derived=derived,
        revision=rev,
        scope=bundle.scope,
        scope_sha256=scope_sha256,
        extraction_id=item.dependency.extraction_id,
        target=target,
        ordinal=ordinal,
        fragment=fragment,
        block=block,
        handle=handle,
        partition=partition,
        header=header,
        wire_rows=wire_rows,
        map_bytes=canonical_map(header, wire_rows),
        bundle_id=bundle_id,
    )


@pytest.fixture
def cited_world(tmp_path, server):
    """Two actual staged enriched snapshots over one non-ASCII original:
    the older revision and the permitted newer revision over the
    identical bytes sharing one verified blob (the same version, a
    distinct source title, so the locked synthetic staging grants
    cover both), each with its own actual retained snapshot, all
    under the locked synthetic setup."""
    paths, runtime, make = make_native(tmp_path)
    raw = DOC.encode("utf-8")
    root = tmp_path / "root"
    root.mkdir()
    (root / DOC_ID).write_bytes(raw)
    sources = parse_manifest(
        json.dumps(dict(schema_version=1, sources=[
            _source_record("1", "Caf\u00e9 Titre"),
            _source_record("1", "Caf\u00e9 Titre B"),
        ])).encode()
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
        rev1 = store.admit(root, sources[0])
        rev2 = store.admit(root, sources[1])
        # The two revisions share the one verified blob.
        assert (
            rev1.source.sha256 == _digest(raw)
            and rev2.source.sha256 == _digest(raw)
            and rev1.revision_id != rev2.revision_id
        )
        yield dict(
            store=store,
            derived=derived,
            derived_root=derived_root,
            raw=raw,
            worlds=[
                _stage_world(store, derived, rev1, defs, runtime, tmp_path, server, "ex-0"),
                _stage_world(store, derived, rev2, defs, runtime, tmp_path, server, "ex-1"),
            ],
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


def _policy_scope_digest(scope):
    # The existing distinct policy scope fingerprint over the validated
    # Scope mapping.
    return schema.fingerprint(
        {"kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json")}
    )[7:]


def _documents(worlds, indexes):
    return [(DOC_ID, [
        (worlds[i]["revision"].revision_id, _policy_scope_digest(worlds[i]["scope"]))
        for i in indexes
    ])]


def _selector(d, final, *, snapshot_id=None, revision_id=None, scope=None):
    fragment = d["fragment"]
    block = d["block"]
    start = fragment.start
    end = fragment.start + SPAN_CHARS
    span_text = block.text[start:end]
    return citation_registry.select_span(
        DOC_ID,
        snapshot_id if snapshot_id is not None else final,
        revision_id if revision_id is not None else d["revision"].revision_id,
        block.block_id,
        d["extraction_id"],
        block.anchor,
        start,
        end,
        len(block.text),
        _digest(span_text.encode("utf-8")),
        scope if scope is not None else d["scope"],
    )


def _open(world, owner, root, reader, selector, *, supplied=SUPPLIED, end=None,
          chunk_id=None, representation_id=None):
    # The real retained row identifiers of the fixture world whose
    # revision the selector names (the target chunk and the retained
    # row's representation); a wrong approved pair is driven by
    # passing both explicitly.
    if (chunk_id is None) != (representation_id is None):
        raise AssertionError
    if chunk_id is None:
        for d in world["worlds"]:
            if d["revision"].revision_id == selector.revision_id:
                chunk_id = d["target"].chunk_id
                representation_id = d["wire_rows"][0].representation_id
                break
        else:
            raise AssertionError
    if end is None:
        end = time.monotonic() + 20.0
    return pcs.open_cited_original_source(
        world["store"], world["derived"], str(root), owner, reader, supplied,
        selector, end=end,
        chunk_id=chunk_id, representation_id=representation_id,
    )


def _read_trace(world, monkeypatch):
    """One wrapper over the trusted store's verified-read seam that
    records every call as (revision_id, max_bytes)."""
    original_read = world["store"].read_verified
    reads = []

    def wrapper(revision_id, *, max_bytes):
        reads.append((revision_id, max_bytes))
        return original_read(revision_id, max_bytes=max_bytes)

    monkeypatch.setattr(world["store"], "read_verified", wrapper)
    return reads


def test_cited_original_positive_exact_retained_span(cited_world, tmp_path, monkeypatch):
    w = cited_world
    da, db = w["worlds"]
    reached = _forbidden_session(monkeypatch)
    pre_counts = da["handle"][5].count("/v1/responses")
    pre_trees = {
        str(w["store"].root): _tree(w["store"].root),
        str(w["derived_root"]): _tree(w["derived_root"]),
    }

    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
    )
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    held_a = owner_a.check()
    reads = _read_trace(w, monkeypatch)
    selector = _selector(da, final_a)

    result = _open(w, owner_a, root_a, reader, selector)
    # The exact fixed-end protocol: one capture, the authorization's
    # fresh selected reread and the release recheck's reread, one
    # genuine sources:read-only match.
    assert counts == {
        "capture": 1,
        "read_selection": 2,
        "admit": 1,
        "match": 1,
        "match_operations": [("sources:read",)],
    }
    # The one explicit verified original read: the exact-size read of
    # the declared older revision.
    size = len(w["raw"])
    assert [(rid, mb) for rid, mb in reads if mb == size] == [
        (da["revision"].revision_id, size)
    ]
    # The literal original bytes at the multi-codepoint character
    # offsets of the retained row's validated native fragment: a
    # verbatim substring of the original file bytes, distinct from the
    # enriched render stored on the same row.
    expected = da["block"].text[selector.start:selector.end].encode("utf-8")
    assert any(ord(ch) > 127 for ch in expected.decode("utf-8"))
    assert result.span_bytes == expected
    assert result.span_bytes in w["raw"]
    source = catalog.load_retained_enriched_catalog(
        owner_a, w["store"], w["derived"], str(root_a)
    )
    row = source.rows[da["ordinal"]]
    assert row.rendered_bytes != result.span_bytes
    # The released span binds field-for-field to the same validated
    # selector over the actual held snapshot.
    assert (
        result.document_id,
        result.snapshot_id,
        result.revision_id,
        result.block_id,
        result.start,
        result.end,
        result.block_chars,
        result.anchor,
    ) == (
        DOC_ID,
        final_a,
        da["revision"].revision_id,
        da["block"].block_id,
        selector.start,
        selector.end,
        len(da["block"].text),
        da["block"].anchor,
    )
    assert result.character_count == selector.end - selector.start
    assert result.extraction_id == da["extraction_id"]
    assert (
        result.text_sha256
        == _digest(expected)
        and result.scope_sha256 == da["scope_sha256"] == _digest(row.scope_bytes)
        and result.scope_digest == _policy_scope_digest(da["scope"])
        and result.source_sha256 == _digest(w["raw"])
    )
    assert (
        result.authorization_status,
        result.qualification,
    ) == ("SUPPLIED_POLICY_MATCH_ONLY", "NOT_QUALIFIED")
    # The held pin and the durable evidence are unchanged.
    assert owner_a.state == "ACTIVE"
    assert owner_a.check() == held_a
    assert da["handle"][5].count("/v1/responses") == pre_counts
    assert {
        str(w["store"].root): _tree(w["store"].root),
        str(w["derived_root"]): _tree(w["derived_root"]),
    } == pre_trees
    # The 1 ms floor at the first reader call bound: a sub-floor end
    # with every other shape admitted refuses with zero reader effects.
    _refuse(
        lambda: _open(w, owner_a, root_a, reader, selector,
                      end=time.monotonic() + 0.0005),
        counts,
        dict(counts),
    )
    # A root different from the held pin's configured root refuses
    # before any phase, with zero reader effects.
    _refuse(
        lambda: pcs.open_cited_original_source(
            w["store"], w["derived"], str(root_a) + "x", owner_a, reader,
            SUPPLIED, selector, end=time.monotonic() + 20.0,
            chunk_id=da["target"].chunk_id,
            representation_id=da["wire_rows"][0].representation_id,
        ),
        counts,
        dict(counts),
    )
    # The deterministic sub-millisecond boundary witness: the
    # genuine full policy cycle completes near the original end (the
    # clock advances only after the actual authorized policy phase
    # returns, so the witness is not scheduling-sensitive during the
    # phase), and no subsequent protected pin or catalog operation
    # starts when fewer than one full millisecond of the fixed end
    # remains.
    real_monotonic = time.monotonic
    state = {"clamp": None}

    def clamped_monotonic():
        now = real_monotonic()
        clamp = state["clamp"]
        return max(now, clamp) if clamp is not None else now

    monkeypatch.setattr(time, "monotonic", clamped_monotonic)
    witness_end = real_monotonic() + 0.25
    real_authorize = pcs._authorize_source_read_fixed_end

    def phase_then_clamp(*args, **kwargs):
        # The clock advances only after the actual authorized policy
        # phase returns.
        result = real_authorize(*args, **kwargs)
        state["clamp"] = witness_end - 0.0009
        return result

    monkeypatch.setattr(pcs, "_authorize_source_read_fixed_end", phase_then_clamp)
    pin_checks = []
    real_check = owner_a.check

    def witness_check(*args, **kwargs):
        pin_checks.append(1)
        return real_check(*args, **kwargs)

    monkeypatch.setattr(owner_a, "check", witness_check)
    before = len(reads)
    _refuse(
        lambda: _open(w, owner_a, root_a, reader, selector, end=witness_end),
        counts,
        _after_cycle(counts),
    )
    # The fresh policy phase ran to completion (one genuine full
    # cycle), and the protected pin revalidation was never entered.
    assert pin_checks == []
    assert reads == reads[:before]
    state["clamp"] = None
    assert owner_a.state == "ACTIVE"
    assert not reached
    owner_a.close()
    assert owner_a.state == "CLOSED"


def test_cited_original_shared_blob_newer_record_and_old_refusal(
    cited_world, tmp_path, monkeypatch
):
    w = cited_world
    da, db = w["worlds"]
    reached = _forbidden_session(monkeypatch)
    pre_counts = da["handle"][5].count("/v1/responses") + db["handle"][5].count(
        "/v1/responses"
    )

    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    root_b = tmp_path / "enriched-root-b"
    root_b.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    final_b = _stage(db, root_b)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
    )
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    owner_b = _acquire(db, root_b, final_b, [v2.POLICY])
    reads = _read_trace(w, monkeypatch)
    size = len(w["raw"])

    # The two revisions share the one verified blob...
    blob = w["store"].root / "blobs" / _digest(w["raw"])
    assert blob.is_file()
    # ...and the older revision record becomes unavailable.
    record_a = w["store"].root / "revisions" / da["revision"].revision_id.removeprefix(
        "sha256:"
    )
    hidden_a = record_a.parent / (record_a.name + ".hidden")
    os.replace(record_a, hidden_a)
    try:
        # The permitted newer revision, with its own actual retained
        # snapshot, remains independently readable.
        result = _open(w, owner_b, root_b, reader, _selector(db, final_b))
        expected_b = db["block"].text[
            db["fragment"].start:db["fragment"].start + SPAN_CHARS
        ].encode("utf-8")
        # The identical original bytes: the newer retained row
        # reconstructs the exact same span text.
        assert expected_b == da["block"].text[
            da["fragment"].start:da["fragment"].start + SPAN_CHARS
        ].encode("utf-8")
        assert result.span_bytes == expected_b
        assert result.revision_id == db["revision"].revision_id
        assert result.snapshot_id == final_b
        # The exact older selector gives the one fixed refusal at
        # the held pin revalidation boundary: the exact older pair
        # is currently admitted, so the genuine full authorization
        # cycle of the fresh request runs first, and only then does
        # the held snapshot's full reload revalidate the
        # unavailable older revision, even though the shared blob
        # is present.
        before = len(reads)
        _refuse(
            lambda: _open(w, owner_a, root_a, reader, _selector(da, final_a)),
            counts,
            _after_cycle(counts),
        )
        # The unavailable older revision was proven read during the
        # revalidation, and the explicit reopen read at the exact
        # declared size was never reached: no bytes were released.
        assert da["revision"].revision_id in [rid for rid, _ in reads[before:]]
        assert not any(mb == size for _, mb in reads[before:])
        assert owner_a.state == "ACTIVE"
        assert owner_b.state == "ACTIVE"
        # The shared blob and the newer record are unchanged.
        assert blob.is_file() and _digest(blob.read_bytes()) == _digest(w["raw"])
    finally:
        os.replace(hidden_a, record_a)
    assert da["handle"][5].count("/v1/responses") + db["handle"][5].count(
        "/v1/responses"
    ) == pre_counts
    assert not reached
    owner_a.close()
    owner_b.close()


def test_cited_original_admission_release_and_binding_controls(
    cited_world, tmp_path, monkeypatch
):
    w = cited_world
    da, db = w["worlds"]
    reached = _forbidden_session(monkeypatch)
    pre_trees = {
        str(w["store"].root): _tree(w["store"].root),
        str(w["derived_root"]): _tree(w["derived_root"]),
    }
    size = len(w["raw"])

    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    root_b = tmp_path / "enriched-root-b"
    root_b.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    final_b = _stage(db, root_b)
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    owner_b = _acquire(db, root_b, final_b, [v2.POLICY])
    reads = _read_trace(w, monkeypatch)

    # Only the newer revision/scope pair is currently admitted: the
    # exact older selector refuses at the admission boundary (the
    # grants still allow the scope, the document rule does not admit
    # its pair) with no verified read and no pin effect, while the
    # newer record remains readable.
    _, _, old_reader, old_counts = _install_policy_world(
        tmp_path, monkeypatch, "policy-newer-only", versions=("1", "2"),
        documents=_documents(w["worlds"], (1,)),
    )
    before = len(reads)
    # The pair admission is established only by the genuine full view
    # cycle: one capture, one decode, one genuine match and one fresh
    # selected reread run before the exact pair absence refuses at the
    # admission boundary, with no verified read and no pin effect.
    _refuse(
        lambda: _open(w, owner_a, root_a, old_reader, _selector(da, final_a)),
        old_counts,
        _after_cycle(old_counts),
    )
    assert reads == reads[:before]
    assert owner_a.state == "ACTIVE"
    result = _open(w, owner_b, root_b, old_reader, _selector(db, final_b))
    assert result.revision_id == db["revision"].revision_id
    assert result.snapshot_id == final_b

    # A changed current selection at release gives no source bytes:
    # the selection changes before the release recheck's reread, and
    # the recheck under the same one exact end refuses.
    before = len(reads)

    def change_at_release():
        # The changed selection changes the admitted wire (one extra
        # document entry without pairs) while keeping both currently
        # admitted pairs: the release recheck observes the exact
        # captured publication mismatch, and the later controls still
        # authorize over the same changed selection to their intended
        # retained boundaries.
        payload2 = encode_policy(
            [(PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, ("1", "2"),
              LABELS)],
            _documents(w["worlds"], (0, 1)) + [(DOC_ID + "z", [])],
        )
        receipt = payload_install.install_policy_payload(
            payload2, directory=str(root), deadline_ms=30000
        )
        assert receipt.outcome is payload_install.PayloadInstallOutcome.INSTALLED
        _publish_selection(root, 2, payload2)

    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy-both", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
        before_second_read=change_at_release,
    )
    _refuse(lambda: _open(w, owner_a, root_a, reader, _selector(da, final_a)),
            counts,
            {"capture": 1,
             "read_selection": 2,
             "admit": 1,
             "match": 1,
             "match_operations": [("sources:read",)]})
    # The explicit verified read happens before the release refusal:
    # it is proven attempted at the exact declared size, and no bytes
    # are released.
    assert [(rid, mb) for rid, mb in reads[before:] if mb == size] == [
        (da["revision"].revision_id, size)
    ]
    assert owner_a.state == "ACTIVE"

    # A denied reader (the grants no longer cover the scope's corpus)
    # refuses after the full authorization admission and before any
    # pin effect: no verified read.
    before = len(reads)
    _, _, denied_reader, denied_counts = _install_policy_world(
        tmp_path, monkeypatch, "policy-denied", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)), corpora=("other",),
    )
    _refuse(
        lambda: _open(w, owner_a, root_a, denied_reader, _selector(da, final_a)),
        denied_counts,
        _after_cycle(denied_counts),
    )
    assert reads == reads[:before]
    assert owner_a.state == "ACTIVE"

    # A selector of a different held snapshot refuses even when the
    # reconstructed bytes would match: the held snapshot is the pin's
    # captured snapshot, not the selector's claimed one.
    expected_d = _after_cycle(counts)
    _refuse(
        lambda: _open(w, owner_a, root_a, reader,
                      _selector(da, final_a, snapshot_id=final_b)),
        counts,
        expected_d,
    )
    assert owner_a.state == "ACTIVE"

    # A row the held snapshot does not carry (another verified record
    # with the same blob, with its own retained scope, admitted by the
    # current selection) refuses at the retained row boundary of the
    # held snapshot.
    expected_e = _after_cycle(expected_d)
    _refuse(
        lambda: _open(w, owner_a, root_a, reader,
                      _selector(da, final_a,
                                revision_id=db["revision"].revision_id,
                                scope=db["scope"])),
        counts,
        expected_e,
    )
    assert owner_a.state == "ACTIVE"

    # A wrong approved row identity drives the entry itself: the
    # held snapshot's row carries the selector's revision and
    # retained scope checksum, but not the approved chunk and
    # representation identity of the other retained record of the
    # shared blob, so the retained row boundary of the held snapshot
    # refuses with no explicit verified read at the exact declared
    # size and no release; the foreign-snapshot negative above
    # remains the real cross-snapshot control.
    before = len(reads)
    expected_f = _after_cycle(expected_e)
    _refuse(
        lambda: _open(w, owner_a, root_a, reader, _selector(da, final_a),
                      chunk_id=db["target"].chunk_id,
                      representation_id=db["wire_rows"][0].representation_id),
        counts,
        expected_f,
    )
    # The pin and catalog revalidation's own reload reads are
    # expected, but the seam's explicit verified original read at
    # the exact declared size was never reached: no bytes were
    # released.
    assert not any(mb == size for _, mb in reads[before:])
    assert owner_a.state == "ACTIVE"
    # The selection rule directly: two retained rows of the same
    # revision and retained scope checksum, and the second exact
    # approved pair selects the second row - never the first row in
    # catalog order on revision and scope alone.  The real record
    # bytes of both fixture worlds stage the synthetic pair: the
    # held row of the older world, and its twin carrying the newer
    # world's real retained chunk record and representation identity
    # under the same revision and scope checksum.
    source_a = catalog.load_retained_enriched_catalog(
        owner_a, w["store"], w["derived"], str(root_a)
    )
    row_a = source_a.rows[da["ordinal"]]
    source_b = catalog.load_retained_enriched_catalog(
        owner_b, w["store"], w["derived"], str(root_b)
    )
    row_b = source_b.rows[db["ordinal"]]
    declaration_a = json.loads(row_a.declaration_bytes)
    declaration_b = dict(declaration_a)
    declaration_b["ordinal"] = 1
    declaration_b["chunk_id"] = db["target"].chunk_id
    twin_b = replace(
        row_a,
        declaration_bytes=json.dumps(declaration_b, sort_keys=True,
                                     ensure_ascii=False,
                                     separators=(",", ":"),
                                     allow_nan=False).encode("utf-8"),
        chunk_bytes=row_b.chunk_bytes,
        representation_id=db["wire_rows"][0].representation_id,
    )
    pair = types.SimpleNamespace(rows=(row_a, twin_b))
    selector_a = _selector(da, final_a)
    bound_a = pcs._bind_retained_row(
        pair, selector_a, da["scope_sha256"],
        da["target"].chunk_id, da["wire_rows"][0].representation_id,
    )
    assert bound_a[0] == 0 and bound_a[1] is row_a
    assert bound_a[2].chunk_id == da["target"].chunk_id
    bound_b = pcs._bind_retained_row(
        pair, selector_a, da["scope_sha256"],
        db["target"].chunk_id, db["wire_rows"][0].representation_id,
    )
    assert bound_b[0] == 1 and bound_b[1] is twin_b
    assert bound_b[2].chunk_id == db["target"].chunk_id
    with pytest.raises(ValueError):
        pcs._bind_retained_row(
            pair, selector_a, da["scope_sha256"],
            db["target"].chunk_id, da["wire_rows"][0].representation_id,
        )

    # A current selection of a different version cannot satisfy the
    # original selector: the policy admits the exact pair for the
    # different-version scope and the grants still allow it, but the
    # held snapshot carries no row with that retained scope checksum,
    # so the retained row boundary of the held snapshot refuses.
    scope_v9 = p.Scope(
        schema_version=1,
        document_id=DOC_ID,
        revision_id=da["revision"].revision_id,
        corpus=CORPORA[0],
        version="9",
        labels=LABELS,
        processing_approved=True,
        redistribution_rights="allowed",
    )
    _, _, v9_reader, v9_counts = _install_policy_world(
        tmp_path, monkeypatch, "policy-v9", versions=("1", "9"),
        documents=[(DOC_ID, [(da["revision"].revision_id,
                              _policy_scope_digest(scope_v9))])],
    )
    _refuse(
        lambda: _open(w, owner_a, root_a, v9_reader,
                      _selector(da, final_a, scope=scope_v9)),
        v9_counts,
        _after_cycle(v9_counts),
    )
    assert owner_a.state == "ACTIVE"

    assert {
        str(w["store"].root): _tree(w["store"].root),
        str(w["derived_root"]): _tree(w["derived_root"]),
    } == pre_trees
    assert not reached
    owner_a.close()
    owner_b.close()


def test_cited_original_malformed_shapes_refuse_before_any_phase(tmp_path, monkeypatch):
    # Minimal real objects, no staged snapshot: the shape refusals are
    # proven before any phase with zero reader effects.
    store = OriginalStore(tmp_path / "store")
    derived = derived_store.Store(v2._store_root(tmp_path, "derived"))
    _, _, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1",), documents=[]
    )
    owner = pin.PinOwner()
    selector = citation_registry.select_span(
        DOC_ID,
        SNAPSHOT_ID,
        "sha256:" + "b" * 64,
        "block",
        EXTRACTION_ID,
        "anchor",
        3,
        10,
        64,
        "0" * 64,
        p.Scope(
            schema_version=1,
            document_id=DOC_ID,
            revision_id="sha256:" + "b" * 64,
            corpus=CORPORA[0],
            version="1",
            labels=LABELS,
            processing_approved=True,
            redistribution_rights="allowed",
        ),
    )
    try:
        baseline = dict(counts)
        args = dict(derived=derived, store_root="root", owner=owner, reader=reader,
                    supplied=SUPPLIED, selector=selector,
                    chunk_id="sha256:" + "b" * 64,
                    representation_id="c" * 64)
        # Bad ends: exact type, finiteness and the remaining budget
        # within the existing whole-request ceiling.
        now = time.monotonic()
        for end in (20, "20.0", None, True, float("nan"), float("inf"),
                    float("-inf"), now - 1.0, 20.0, now + 30.5):
            _refuse(lambda end=end: pcs.open_cited_original_source(
                store, end=end, **args), counts, baseline)
        # Wrong store, derived, root, owner, reader, selector or
        # supplied wire token shapes, each with every other argument
        # in a valid shape.
        def raw(**overrides):
            kwargs = dict(
                derived=derived,
                store_root="root",
                owner=owner,
                reader=reader,
                supplied=SUPPLIED,
                selector=selector,
                end=now + 20.0,
                chunk_id="sha256:" + "b" * 64,
                representation_id="c" * 64,
            )
            kwargs.update(overrides)
            return kwargs

        _refuse(lambda: pcs.open_cited_original_source(
            object(), **raw()), counts, baseline)
        for override in (
            {"derived": object()},
            {"store_root": 5},
            {"owner": object()},
            {"reader": object()},
            {"selector": object()},
        ):
            _refuse(lambda override=override: pcs.open_cited_original_source(
                store, **raw(**override)), counts, baseline)
        for supplied in (
            SUPPLIED.decode("ascii"),
            None,
            b"",
            b"x" * (p.MAX_ADMISSION_BYTES + 1),
        ):
            _refuse(lambda supplied=supplied: pcs.open_cited_original_source(
                store, **raw(supplied=supplied)), counts, baseline)
        # Wrong approved retained row identifier shapes: the exact
        # canonical row identity form is required at entry.
        for chunk_id in (
            "",
            "b" * 64,
            "sha256" + "b" * 64,
            "sha256:" + "b" * 63,
            "sha256:" + "B" * 64,
            5,
            None,
        ):
            _refuse(lambda chunk_id=chunk_id: pcs.open_cited_original_source(
                store, **raw(chunk_id=chunk_id)), counts, baseline)
        for representation_id in (
            "",
            "c" * 63,
            "c" * 65,
            "sha256:" + "c" * 64,
            5,
            None,
        ):
            _refuse(
                lambda representation_id=representation_id:
                    pcs.open_cited_original_source(
                        store, **raw(representation_id=representation_id)),
                counts,
                baseline,
            )
        # Zero reader effects across every shape refusal.
        assert counts == baseline
        # The per-call budget refuses a spent or sub-millisecond
        # remainder before the protected operation starts: it never
        # floors the one absolute end.
        with pytest.raises(ValueError):
            pcs._remaining_ms(time.monotonic() - 0.001)
        with pytest.raises(ValueError):
            pcs._remaining_ms(time.monotonic() + 0.0004)
        assert 1 <= pcs._remaining_ms(time.monotonic() + 0.002)
    finally:
        derived.close()
        store.close()


def test_cited_original_non_exception_propagates_by_identity(
    cited_world, tmp_path, monkeypatch
):
    w = cited_world
    (da,) = w["worlds"][:1]
    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1",),
        documents=_documents(w["worlds"], (0,)),
    )
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    try:
        marker = KeyboardInterrupt()

        def interrupt(**kwargs):
            raise marker

        monkeypatch.setattr(reader, "capture", interrupt)
        with pytest.raises(KeyboardInterrupt) as excinfo:
            _open(w, owner_a, root_a, reader, _selector(da, final_a))
        assert excinfo.value is marker
        assert owner_a.state == "ACTIVE"
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"
