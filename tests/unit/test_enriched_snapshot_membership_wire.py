"""Pure structural controls for the private enriched source-membership wire.

Controlled structural evidence on synthesized admitted-shape declarations:
no store, no owner lookup, no file access, no worker launch, no publication,
no catalog, no current-pointer operation, no network, no hardware claim and
no subjective relevance. The enriched family admits the distinct kind
slaif-enriched-source-membership-v1 - exactly the enriched manifest
source-membership descriptor - through the shared bounded declaration
machinery, carrying exactly one ordered value-only owner reference per
admitted row ordinal (the existing SHA-based annotation job ID, the exact
plan digest and the accepted member digest). The full row-map digest and the
matched row ordinal bind each reference to the exact chunk/representation
row; no absolute or relative journal location is accepted from the wire and
no stored annotation is granted authority here. The actual owner resolves
each reference during later source verification. The frozen raw membership,
manifest and row-map tests keep the raw format, entry and matcher behavior
byte-stable.
"""
import copy
import dataclasses
import hashlib
import json
import os
from dataclasses import FrozenInstanceError

import pytest

from slaif_raggedized_helper import raw_snapshot_membership as m
from slaif_raggedized_helper import raw_snapshot_rows as rows
from slaif_raggedized_helper import schema
from test_raw_snapshot_manifest import record
from test_raw_snapshot_rows import h, mapping, row

RAW_MAP = "slaif-raw-row-map-v1"
ENRICHED_MAP = "slaif-enriched-row-map-v1"
RAW_MEMBERSHIP = "slaif-raw-source-membership-v1"
ENRICHED_MEMBERSHIP = "slaif-enriched-source-membership-v1"
CHUNK = "a" * 64


def H(n):
    return f"{n:064x}"


def source(n):
    revision = "sha256:" + H(n)
    scope = dict(
        schema_version=1,
        document_id="doc" + str(n),
        revision_id=revision,
        corpus="c" + str(n),
        version="v",
        labels=["a"],
        processing_approved=True,
        redistribution_rights="unknown",
    )
    scope_hash = schema.fingerprint(dict(kind="embedding-source-scope-v1", scope=scope))[7:]
    partition = schema.fingerprint(
        dict(schema=1, corpus="c" + str(n), version="v", labels=["a"])
    )
    return dict(
        revision_id=revision,
        extraction_id="sha256:" + H(n + 1),
        bundle_container_id=H(n + 2),
        bundle_metadata_sha256=H(n + 3),
        scope=scope,
        source_scope_sha256=scope_hash,
        partition_id=partition,
    )


SA, SB = source(30), source(40)


def pick(s):
    return {
        k: s[k]
        for k in (
            "revision_id",
            "extraction_id",
            "bundle_container_id",
            "bundle_metadata_sha256",
            "source_scope_sha256",
            "partition_id",
        )
    }


def fixture_rows():
    result = []
    for i, (s, part, batch) in enumerate(((SA, 1, 55), (SA, 1, 55), (SB, 2, 59))):
        r = row(i, part=part, batch=batch)
        if i == 2:
            r["partition_row"] = 0
        r.update(pick(s))
        result.append(r)
    return result


def rowmap_for(kind):
    value = dict(mapping(fixture_rows()))
    value["kind"] = kind
    return value


def entry_for(s, ordinals):
    return dict(
        revision_id=s["revision_id"],
        extraction_id=s["extraction_id"],
        bundle_container_id=s["bundle_container_id"],
        bundle_metadata_sha256=s["bundle_metadata_sha256"],
        chunk_policy_fingerprint=CHUNK,
        source_scope_sha256=s["source_scope_sha256"],
        partition_id=s["partition_id"],
        scope=copy.deepcopy(s["scope"]),
        ordinals=ordinals,
    )


def references_for(base=100):
    return [
        {
            "ordinal": i,
            "job_id": "sha256:" + H(base + 3 * i),
            "plan_sha256": H(base + 3 * i + 1),
            "member_sha256": H(base + 3 * i + 2),
        }
        for i in range(3)
    ]


def membership_for(kind, map_bytes, references=None):
    obj = dict(
        schema=1,
        kind=kind,
        row_map_sha256=hashlib.sha256(map_bytes).hexdigest(),
        row_count=3,
        entries=[entry_for(SA, [0, 1]), entry_for(SB, [2])],
        withdrawn_revisions=[],
    )
    if references is not None:
        obj["owner_references"] = references
    return obj


def core_for_family(rowmap_obj, membership_bytes, family):
    value = record()
    data = enc(rowmap_obj)
    if family == "enriched":
        parsed = rows._parse_enriched(data)
        value["kind"] = "slaif-enriched-snapshot-core-v1"
        value["representation"] = "enriched"
        row_map_schema = ENRICHED_MAP
        membership_schema = ENRICHED_MEMBERSHIP
        lexical_schema = "slaif-enriched-lexical-terms-v1"
    else:
        parsed = rows.parse(data)
        row_map_schema = RAW_MAP
        membership_schema = RAW_MEMBERSHIP
        lexical_schema = "slaif-raw-lexical-terms-v1"
    value["row_count"] = len(rowmap_obj["rows"])
    value["files"][0].update(
        schema=row_map_schema, bytes=len(data), sha256=hashlib.sha256(data).hexdigest()
    )
    value["files"][1].update(
        schema=membership_schema,
        bytes=len(membership_bytes),
        sha256=hashlib.sha256(membership_bytes).hexdigest(),
    )
    value["sources"]["active_revisions"] = [SA["revision_id"], SB["revision_id"]]
    value["embedding"]["corpus_execution_fingerprints"] = sorted(
        {r["execution_fingerprint"] for r in rowmap_obj["rows"]}
    )
    for i, (part, digest) in enumerate(parsed.partition_hashes):
        dense, terms = "z/%d/dense" % i, "z/%d/terms" % i
        value["files"].extend(
            [
                dict(
                    path=dense,
                    role="dense",
                    schema="slaif-normalized-fp32le-d1024-npy-v1",
                    bytes=4,
                    sha256=h(1),
                ),
                dict(path=terms, role="lexical_terms", schema=lexical_schema, bytes=4, sha256=h(2)),
            ]
        )
        value["partitions"].append(
            dict(
                partition_id=part,
                row_count=sum(r["partition_id"] == part for r in rowmap_obj["rows"]),
                row_map_sha256=digest,
                dense_path=dense,
                lexical_path=terms,
            )
        )
    value["validation"] = dict(state="passed", validator_fingerprint=h(3))
    return enc(value)


def enc(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode()


def fixture():
    emap = rowmap_for(ENRICHED_MAP)
    rmap = rowmap_for(RAW_MAP)
    emb = enc(membership_for(ENRICHED_MEMBERSHIP, enc(emap), references_for()))
    rmb = enc(membership_for(RAW_MEMBERSHIP, enc(rmap)))
    return dict(
        emap=emap,
        rmap=rmap,
        emb=emb,
        rmb=rmb,
        ecore=core_for_family(emap, emb, "enriched"),
        rcore=core_for_family(rmap, rmb, "raw"),
    )


def test_multi_source_positive():
    f = fixture()
    result = m._bind_enriched(f["ecore"], enc(f["emap"]), f["emb"])
    assert type(result) is m.EnrichedMembership
    assert result.membership_bytes == f["emb"]
    assert result.sha256 == hashlib.sha256(f["emb"]).hexdigest()
    assert result.row_count == 3
    assert [tuple(e.ordinals) for e in result.entries] == [(0, 1), (2,)]
    assert result.withdrawn_revisions == ()
    # Exactly one ordered value-only reference per admitted row ordinal, with
    # distinct job, plan and member declarations per row.
    assert len(result.references) == 3
    assert all(type(r) is m.OwnerReference for r in result.references)
    assert [r.ordinal for r in result.references] == [0, 1, 2]
    assert len({r.job_id for r in result.references}) == 3
    assert len({r.plan_sha256 for r in result.references}) == 3
    assert len({r.member_sha256 for r in result.references}) == 3
    # The full row-map digest and the matched ordinal bind each reference to
    # the exact chunk/representation row; no reference is an orphan and no
    # row is unreferenced.
    parsed = rows._parse_enriched(enc(f["emap"]))
    assert result.row_map_sha256 == hashlib.sha256(enc(f["emap"])).hexdigest()
    assert {r.ordinal for r in result.references} == {r.ordinal for r in parsed.rows}
    for ref in result.references:
        bound = parsed.rows[ref.ordinal]
        assert bound.ordinal == ref.ordinal
        assert (bound.chunk_id, bound.representation_id) is not None
    with pytest.raises(FrozenInstanceError):
        result.references[0].ordinal = 1


def test_raw_parse_and_bind_parity():
    f = fixture()
    raw = m.bind(f["rcore"], enc(f["rmap"]), f["rmb"])
    enriched = m._bind_enriched(f["ecore"], enc(f["emap"]), f["emb"])
    assert type(raw) is m.Membership and type(raw) is not type(enriched)
    # The shared bounded declaration machinery parses the identical entry
    # declarations for both families.
    assert raw.entries == enriched.entries
    assert m.parse(f["rmb"]).entries == m._parse_enriched(f["emb"]).entries
    assert (raw.row_count, raw.row_map_sha256, raw.withdrawn_revisions) == (
        enriched.row_count,
        hashlib.sha256(enc(f["rmap"])).hexdigest(),
        enriched.withdrawn_revisions,
    )
    assert raw.membership_bytes == f["rmb"]


def test_cross_family_kind_and_descriptor_refusals():
    f = fixture()
    with pytest.raises(m.MembershipError):
        m.parse(f["emb"])
    with pytest.raises(m.MembershipError):
        m._parse_enriched(f["rmb"])
    with pytest.raises(m.MembershipError):
        m._bind_enriched(f["rcore"], enc(f["rmap"]), f["rmb"])
    with pytest.raises(m.MembershipError):
        m._bind_enriched(f["ecore"], enc(f["rmap"]), f["emb"])
    # Descriptor cross-family refusal: the core must declare the exact family
    # schema for the membership file it binds.
    value = json.loads(f["ecore"])
    value["files"][1]["schema"] = RAW_MEMBERSHIP
    with pytest.raises(m.MembershipError):
        m._bind_enriched(enc(value), enc(f["emap"]), f["emb"])
    value = json.loads(f["rcore"])
    value["files"][1]["schema"] = ENRICHED_MEMBERSHIP
    with pytest.raises(m.MembershipError):
        m.bind(enc(value), enc(f["rmap"]), f["rmb"])


def test_mismatched_source_scope_and_row_map():
    f = fixture()
    obj = membership_for(ENRICHED_MEMBERSHIP, enc(f["emap"]), references_for())
    obj["entries"][0]["scope"]["labels"] = ["b"]
    with pytest.raises(m.MembershipError):
        m._parse_enriched(enc(obj))
    # Rows whose declared source scope differs from the entry scope: the
    # shared _rows_match check refuses on the fresh declarations (both rows
    # of the source move together, keeping the row map internally exact).
    rs = fixture_rows()
    rs[0]["source_scope_sha256"] = "f" * 64
    rs[1]["source_scope_sha256"] = "f" * 64
    emap = dict(mapping(rs))
    emap["kind"] = ENRICHED_MAP
    obj = membership_for(ENRICHED_MEMBERSHIP, enc(emap), references_for())
    with pytest.raises(m.MembershipError):
        m._bind_enriched(core_for_family(emap, enc(obj), "enriched"), enc(emap), enc(obj))
    # A mismatched full row-map digest is refused by the binder.
    obj = membership_for(ENRICHED_MEMBERSHIP, enc(f["emap"]), references_for())
    obj["row_map_sha256"] = "f" * 64
    with pytest.raises(m.MembershipError):
        m._bind_enriched(
            core_for_family(f["emap"], enc(obj), "enriched"), enc(f["emap"]), enc(obj)
        )
    # A different row map: the exact file descriptor identity refuses.
    rs = fixture_rows()
    rs[0]["rendered_sha256"] = "e" * 64
    emap = dict(mapping(rs))
    emap["kind"] = ENRICHED_MAP
    with pytest.raises(m.MembershipError):
        m._bind_enriched(f["ecore"], enc(emap), f["emb"])


@pytest.mark.parametrize(
    "references",
    [
        [dict(references_for()[0]), dict(references_for()[0]), references_for()[2]],
        references_for()[:2],
        references_for() + [references_for()[2]],
        references_for()[:2] + [dict(references_for()[2], ordinal=4096)],
        [references_for()[1], references_for()[0], references_for()[2]],
    ],
)
def test_duplicate_or_missing_ordinal(references):
    f = fixture()
    obj = membership_for(ENRICHED_MEMBERSHIP, enc(f["emap"]), references)
    with pytest.raises(m.MembershipError):
        m._parse_enriched(enc(obj))
    # Shared entry-level ordinal coverage stays a refusal as well.
    obj = membership_for(ENRICHED_MEMBERSHIP, enc(f["emap"]), references_for())
    obj["entries"][0]["ordinals"] = [0, 0, 1]
    obj["entries"][1]["ordinals"] = []
    with pytest.raises(m.MembershipError):
        m._parse_enriched(enc(obj))


@pytest.mark.parametrize(
    "change",
    [
        lambda r: r.update(job_id="x" * 71),
        lambda r: r.update(job_id="sha256:" + "z" * 64),
        lambda r: r.update(job_id="/var/lib/annotation/job"),
        lambda r: r.update(job_id="relative/journal/path"),
        lambda r: r.update(plan_sha256="z" * 64),
        lambda r: r.update(member_sha256="a" * 63),
        lambda r: r.update(path="annotation_job_journals/x"),
    ],
)
def test_malformed_evidence_reference(change):
    f = fixture()
    refs = references_for()
    change(refs[0])
    obj = membership_for(ENRICHED_MEMBERSHIP, enc(f["emap"]), refs)
    with pytest.raises(m.MembershipError):
        m._parse_enriched(enc(obj))


def test_reference_cardinality_bounded(monkeypatch):
    # The bounded cardinality check fires before any reference carrier is
    # allocated: extra or missing references construct nothing.
    calls = []
    original = m.OwnerReference.__init__

    def spy(self, *args):
        calls.append(1)
        original(self, *args)

    monkeypatch.setattr(m.OwnerReference, "__init__", spy)
    f = fixture()
    extra = membership_for(
        ENRICHED_MEMBERSHIP, enc(f["emap"]), references_for() + [references_for()[0]]
    )
    missing = membership_for(ENRICHED_MEMBERSHIP, enc(f["emap"]), references_for()[:2])
    with pytest.raises(m.MembershipError):
        m._parse_enriched(enc(extra))
    with pytest.raises(m.MembershipError):
        m._parse_enriched(enc(missing))
    assert calls == []
    # The declared exact case still constructs one carrier per ordinal.
    m._parse_enriched(f["emb"])
    assert calls == [1, 1, 1]


def test_value_only_no_authority():
    # The reference and membership carriers carry only the declared values:
    # no journal location, no path and no stored annotation authority.
    assert [f.name for f in dataclasses.fields(m.OwnerReference)] == [
        "ordinal",
        "job_id",
        "plan_sha256",
        "member_sha256",
    ]
    assert [f.name for f in dataclasses.fields(m.EnrichedMembership)] == [
        "membership_bytes",
        "sha256",
        "row_map_sha256",
        "row_count",
        "entries",
        "references",
        "withdrawn_revisions",
    ]
    f = fixture()
    result = m._bind_enriched(f["ecore"], enc(f["emap"]), f["emb"])
    assert all(r.job_id.startswith("sha256:") and "/" not in r.job_id for r in result.references)


def test_no_store_or_file_access(monkeypatch):
    f = fixture()

    def stop(*args, **kwargs):
        raise AssertionError("no store or file access in the binder")

    monkeypatch.setattr(m.ingestion_store, "load", stop)
    monkeypatch.setattr(os, "open", stop)
    monkeypatch.setattr(os, "mkdir", stop)
    result = m._bind_enriched(f["ecore"], enc(f["emap"]), f["emb"])
    assert result.row_count == 3


def test_wire_and_limit_refusals():
    f = fixture()
    obj = membership_for(ENRICHED_MEMBERSHIP, enc(f["emap"]), references_for())
    data = enc(obj)
    for bad in (data + b"\n", b'{"schema":1,"schema":1}', b"{}", b" " * (8 * 1048576 + 1)):
        with pytest.raises(m.MembershipError):
            m._parse_enriched(bad)
    obj = membership_for(ENRICHED_MEMBERSHIP, enc(f["emap"]), references_for())
    obj["row_count"] = 4097
    with pytest.raises(m.MembershipError):
        m._parse_enriched(enc(obj))
    obj = membership_for(ENRICHED_MEMBERSHIP, enc(f["emap"]), references_for())
    obj["withdrawn_revisions"] = ["sha256:" + f"{n:064x}" for n in range(1025)]
    with pytest.raises(m.MembershipError):
        m._parse_enriched(enc(obj))
