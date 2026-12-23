"""Focused fixtures for the bounded request-local citation short-ID registry.

Synthetic, offline, deterministic: no store, no transport, no policy
acquisition, no model or hardware. Proves the two packs that both allocate
E1, in-pack exact revision/span resolution, unknown IDs, mismatched request
or pack, replacement of an ordered selector, supplied paths and
out-of-range references, the bounded selector records and the typed
refusal shape, the canonical revision/snapshot and bound scope identities,
and that a known ID supplies source association rather than a factual
support score.
"""
from __future__ import annotations

import dataclasses

import pytest
from pydantic import ValidationError

from slaif_raggedized_helper import citation_registry as cr
from slaif_raggedized_helper import provenance_records as provenance

REQUEST = "req-citation-0001"
REQUEST_B = "req-citation-0002"


def rev(tag):
    return "sha256:" + (tag * 32)[:64]


def snap(tag="0f"):
    return rev(tag)


def scope_for(document="doc-0001", revision=None, tag="ab", corpus="corpus-pub",
              labels=("public",), rights="allowed"):
    return provenance.Scope(
        schema_version=1,
        document_id=document,
        revision_id=revision if revision is not None else rev(tag),
        corpus=corpus,
        version=None,
        labels=labels,
        processing_approved=True,
        redistribution_rights=rights,
    )


_UNSET = object()


def sel(document="doc-0001", revision=None, snapshot=None, block="blk-0001",
        extraction="ext-0001", anchor="sec:3.2", start=10, end=24, block_length=120,
        digest=None, scope=_UNSET, corpus="corpus-pub", labels=("public",),
        rights="allowed", tag="ab"):
    revision_value = revision if revision is not None else rev(tag)
    if scope is _UNSET:
        try:
            scope = scope_for(document=document, revision=revision_value,
                              corpus=corpus, labels=labels, rights=rights)
        except ValidationError:
            # The overridden identity is outside the scope's own bounds; a
            # valid reference scope suffices because the selector's own
            # document and revision gates run before the scope check.
            scope = scope_for(corpus=corpus, labels=labels, rights=rights, tag=tag)
    return cr.select_span(
        document,
        snapshot if snapshot is not None else snap(),
        revision_value,
        block,
        extraction,
        anchor,
        start,
        end,
        block_length,
        digest if digest is not None else "cd" * 32,
        scope,
    )


def pack(*selectors):
    return cr.CitationPack(tuple(selectors))


def registry(pack_obj, request_id=REQUEST):
    return cr.CitationRegistry(request_id, pack_obj)


def fields(value):
    return [f.name for f in dataclasses.fields(value)]


# -- deterministic ordered allocation and stability -------------------------

def test_deterministic_ordered_allocation_and_stability():
    a, b, c = sel(tag="aa"), sel(tag="bb"), sel(tag="cc")
    p = pack(a, b, c)
    r = registry(p)
    assert r.short_ids == ("E1", "E2", "E3")
    allocated = r.allocate()
    assert [item.short_id for item in allocated] == ["E1", "E2", "E3"]
    assert [item.selector for item in allocated] == [a, b, c]
    # Allocation is a pure function of the pack: stable across calls and
    # after validations, on a rebuilt equal pack and on a fresh registry.
    r.validate_returned(REQUEST, p.pack_id, ("E2",))
    assert r.allocate() == allocated
    assert registry(pack(a, b, c)).short_ids == ("E1", "E2", "E3")
    assert pack(a, b, c).pack_id == p.pack_id
    assert r.request_id == REQUEST and r.pack is p and r.selectors == (a, b, c)
    # Unbound lookup stays internal: no public resolve path exists.
    assert not hasattr(r, "resolve")


# -- two packs both allocate E1 ---------------------------------------------

def test_two_packs_both_allocate_e1_and_resolve_locally():
    a1, a2 = sel(document="doc-alpha", tag="aa"), sel(document="doc-alpha", tag="ab")
    b1, b2 = sel(document="doc-beta", tag="ba"), sel(document="doc-beta", tag="bb")
    pa, pb = pack(a1, a2), pack(b1, b2)
    ra, rb = registry(pa, REQUEST), registry(pb, REQUEST_B)
    # The same short string is allocated by both packs; each resolves only
    # in its own exact pack for its own trusted request.
    assert ra.short_ids == rb.short_ids == ("E1", "E2")
    assert pa.pack_id != pb.pack_id
    got_a = ra.validate_returned(REQUEST, pa.pack_id, ("E1",))[0]
    got_b = rb.validate_returned(REQUEST_B, pb.pack_id, ("E1",))[0]
    assert got_a.selector is a1 and got_b.selector is b1
    assert got_a.selector.document_id == "doc-alpha"
    assert got_b.selector.document_id == "doc-beta"
    # Cross-pack use of the string refuses: wrong request first, then the
    # wrong pack identity (E1 of the other pack is not this E1).
    with pytest.raises(cr.CitationRequestMismatch):
        ra.validate_returned(REQUEST_B, pb.pack_id, ("E1",))
    with pytest.raises(cr.CitationPackMismatch):
        ra.validate_returned(REQUEST, pb.pack_id, ("E1",))
    assert [item.selector for item in rb.validate_returned(REQUEST_B, pb.pack_id, ("E2",))] == [b2]


# -- in-pack exact revision/span resolution ---------------------------------

def test_in_pack_exact_revision_span_resolution():
    s1 = sel(document="doc-0001", revision=rev("aa"), block="blk-0001",
             anchor="sec:1.1", start=0, end=8, block_length=40, tag="aa")
    s2 = sel(document="doc-0001", revision=rev("bb"), block="blk-0002",
             anchor="sec:2.4", start=31, end=57, block_length=64, tag="bb")
    r = registry(pack(s1, s2))
    got1, got2 = r.allocate()
    for got, source in ((got1, s1), (got2, s2)):
        assert got.selector is source
        assert got.selector.document_id == source.document_id
        assert got.selector.snapshot_id == source.snapshot_id
        assert got.selector.revision_id == source.revision_id
        assert got.selector.block_id == source.block_id
        assert got.selector.extraction_id == source.extraction_id
        assert got.selector.anchor == source.anchor
        assert (got.selector.start, got.selector.end, got.selector.block_length) == (
            source.start, source.end, source.block_length)
        assert got.selector.text_sha256 == source.text_sha256
        assert got.selector.scope is source.scope
    # Same document, different revisions and spans stay distinct records
    # with distinct server-derived paths in the exact 16.3 shape.
    assert s1.revision_id != s2.revision_id
    assert got1.source_path.startswith(f"/v1/sources/{s1.revision_id}/spans/")
    assert got2.source_path.startswith(f"/v1/sources/{s2.revision_id}/spans/")
    assert got1.source_path == f"/v1/sources/{s1.revision_id}/spans/{cr.span_id(s1)}"
    assert got1.source_path != got2.source_path
    assert got1.source_path == cr.source_path(s1)


# -- unknown IDs --------------------------------------------------------------

def test_unknown_and_malformed_citation_ids_refused():
    p = pack(sel(tag="aa"), sel(tag="bb"), sel(tag="cc"))
    r = registry(p)
    for bad in ("E4", "E99", "F1", "e1", "E0", "E01", "", "E1 ", " E1", "E1\n",
                "E-1", "/etc/passwd", "http://example.org/src"):
        with pytest.raises(cr.CitationUnknownId):
            r.validate_returned(REQUEST, p.pack_id, (bad,))
    for bad in (None, b"E1", 1, 1.0, ["E1"]):
        with pytest.raises(cr.CitationUnknownId):
            r.validate_returned(REQUEST, p.pack_id, (bad,))


# -- mismatched request or pack ----------------------------------------------

def test_mismatched_request_or_pack_refused():
    p = pack(sel(tag="aa"), sel(tag="bb"))
    other = pack(sel(tag="dd"), sel(tag="ee"))
    r = registry(p)
    with pytest.raises(cr.CitationRequestMismatch):
        r.validate_returned("req-citation-9999", p.pack_id, ("E1",))
    for bad_request in (None, b"req-citation-0001", 7):
        with pytest.raises(cr.CitationRequestMismatch):
            r.validate_returned(bad_request, p.pack_id, ("E1",))
    with pytest.raises(cr.CitationPackMismatch):
        r.validate_returned(REQUEST, other.pack_id, ("E1",))
    with pytest.raises(cr.CitationPackMismatch):
        r.validate_returned(REQUEST, "sha256:" + "0" * 64, ("E1",))
    for bad_pack in (None, b"pack", 3):
        with pytest.raises(cr.CitationPackMismatch):
            r.validate_returned(REQUEST, bad_pack, ("E1",))
    # Both bindings wrong: the request binding is checked first.
    with pytest.raises(cr.CitationRequestMismatch):
        r.validate_returned("req-citation-9999", other.pack_id, ("E1",))


# -- replacement of an ordered selector ---------------------------------------

def test_replaced_ordered_selector_changes_the_pack_binding():
    s1, s2, s3 = sel(tag="aa"), sel(tag="bb"), sel(tag="cc")
    base = pack(s1, s2, s3)
    replaced = pack(s1, sel(tag="bb", block="blk-9999"), s3)
    reordered = pack(s2, s1, s3)
    assert base.pack_id != replaced.pack_id
    assert base.pack_id != reordered.pack_id
    assert replaced.pack_id != reordered.pack_id
    r = registry(base)
    with pytest.raises(cr.CitationPackMismatch):
        r.validate_returned(REQUEST, replaced.pack_id, ("E2",))
    with pytest.raises(cr.CitationPackMismatch):
        r.validate_returned(REQUEST, reordered.pack_id, ("E1",))
    # The exact validated pack still serves, in proposal order.
    got = r.validate_returned(REQUEST, base.pack_id, ("E3", "E1"))
    assert [item.selector for item in got] == [s3, s1]
    assert [item.short_id for item in got] == ["E3", "E1"]


# -- canonical revision, held snapshot and bound scope -------------------------

def test_noncanonical_revision_refused_and_valid_revision_paths_served():
    base = dict(document="doc-0001", block="blk-0001")
    for bad in ("rev-0001", "sha256:" + "A" * 64, "sha256:" + "a" * 63,
                "sha256gg" + "a" * 64, "sha256:" + "a" * 64 + "b", "sha256:"):
        with pytest.raises(cr.SelectorRefused) as error:
            sel(revision=bad, **base)
        assert error.value.reason == "revision"
        assert str(error.value) == "citation selector refused"
    ok = sel(revision=rev("aa"), **base)
    assert ok.revision_id == rev("aa")
    assert cr.source_path(ok).startswith(f"/v1/sources/{rev('aa')}/spans/")


def test_changed_snapshot_or_scope_changes_the_binding_and_is_retained():
    base = sel(tag="aa")
    changed_snapshot = sel(tag="aa", snapshot=snap("77"))
    changed_scope = sel(tag="aa", labels=("public", "internal"))
    changed_corpus = sel(tag="aa", corpus="corpus-other")
    for other in (changed_snapshot, changed_scope, changed_corpus):
        assert pack(base).pack_id != pack(other).pack_id
        assert cr.span_id(base) != cr.span_id(other)
    # Each returned association retains the held snapshot and the bound
    # original source scope together with the document, revision and span.
    r = registry(pack(base, changed_scope))
    got = r.validate_returned(REQUEST, r.pack_id, ("E1", "E2"))
    assert got[0].selector.snapshot_id == base.snapshot_id
    assert got[0].selector.scope is base.scope
    assert got[1].selector.scope is changed_scope.scope
    assert got[1].selector.scope.labels == ("public", "internal")
    assert got[1].selector.scope.document_id == "doc-0001"
    assert got[1].selector.scope.revision_id == base.revision_id
    # Noncanonical snapshot identities are refused the same way.
    with pytest.raises(cr.SelectorRefused) as error:
        sel(snapshot="snap-1")
    assert error.value.reason == "snapshot"


def test_bound_scope_identity_must_match_the_selector():
    other_doc_scope = scope_for(document="doc-9999", tag="aa")
    with pytest.raises(cr.SelectorRefused) as error:
        sel(tag="aa", scope=other_doc_scope)
    assert error.value.reason == "scope"
    other_rev_scope = scope_for(document="doc-0001", tag="bb")
    with pytest.raises(cr.SelectorRefused) as error:
        sel(tag="aa", scope=other_rev_scope)
    assert error.value.reason == "scope"
    for bad_scope in (None, "scope", {"schema_version": 1}, ("public",)):
        with pytest.raises(cr.SelectorRefused) as error:
            sel(tag="aa", scope=bad_scope)
        assert error.value.reason == "scope"


# -- supplied paths and out-of-range references --------------------------------

def test_out_of_range_span_references_refused_at_the_record():
    bad_spans = (
        dict(start=10, end=121, block_length=120),  # end past the block
        dict(start=10, end=10, block_length=120),   # empty span
        dict(start=40, end=10, block_length=120),   # inverted span
        dict(start=-1, end=10, block_length=120),   # negative start
        dict(start=0, end=10, block_length=0),      # no block bound
        dict(start=0, end=10, block_length=200_001),  # block beyond the bound
        dict(start=0, end=200_001, block_length=200_001),
        dict(start=0.0, end=10, block_length=120),  # float offsets
        dict(start=True, end=10, block_length=120),  # bool is not an offset
        dict(start=10, end="24", block_length=120),
    )
    for override in bad_spans:
        with pytest.raises(cr.SelectorRefused) as error:
            sel(**override)
        assert error.value.reason == "span"
        assert str(error.value) == "citation selector refused"
    # Boundary values are admitted.
    edge = sel(start=0, end=120, block_length=120)
    assert (edge.start, edge.end, edge.block_length) == (0, 120, 120)
    edge_big = sel(start=0, end=200_000, block_length=200_000)
    assert edge_big.end == 200_000
    # The record itself is the gate: direct construction bypasses no check.
    with pytest.raises(cr.SelectorRefused):
        cr.CitationSpanSelector("d", snap("aa"), rev("aa"), "b", "e", "a", 5, 15, 10,
                                "cd" * 32, scope_for(tag="aa"))


def test_supplied_paths_cannot_enter_a_pack_or_a_proposal():
    base = sel(tag="aa")
    for supplied in ("/etc/passwd", "http://example.org/src", "C:\\docs\\a.pdf",
                     "/v1/sources/rev/spans/abc"):
        with pytest.raises(cr.SelectorRefused) as error:
            pack(base, supplied)
        assert error.value.reason == "type"
        assert error.value.index == 1
        # A path-like string as a citation is not an allocated short ID.
        r = registry(pack(base))
        with pytest.raises(cr.CitationUnknownId):
            r.validate_returned(REQUEST, r.pack_id, (supplied,))
    # Non-selector records are refused with their exact position.
    with pytest.raises(cr.SelectorRefused) as error:
        pack(base, sel(tag="bb"), None)
    assert (error.value.reason, error.value.index) == ("type", 2)


# -- bounded selector records and the typed refusal shape ----------------------

def test_selector_field_bounds_and_digest_shape():
    for override in (
        dict(document="x" * 257), dict(block="x" * 257), dict(extraction="x" * 72),
        dict(anchor="x" * 513), dict(document=""), dict(block=""), dict(extraction=""),
        dict(anchor=""), dict(document=None), dict(block=12),
        dict(digest="CD" * 32), dict(digest="cd" * 31 + "e"), dict(digest="cd" * 31),
        dict(digest="gg" * 32),
    ):
        with pytest.raises(cr.SelectorRefused):
            sel(**override)
    ok = sel(document="x" * 256, block="x" * 256, extraction="x" * 71, anchor="x" * 512)
    assert ok.document_id == "x" * 256 and ok.anchor == "x" * 512
    # A missing digest is refused by the record itself (the factory default
    # in the helper never applies here).
    with pytest.raises(cr.SelectorRefused) as error:
        cr.CitationSpanSelector("doc-0001", snap("aa"), rev("aa"), "blk-0001", "ext-0001",
                                "sec:3.2", 10, 24, 120, None, scope_for(tag="aa"))
    assert error.value.reason == "digest"


def test_pack_and_registry_bounds_and_typed_shape():
    with pytest.raises(cr.SelectorRefused) as error:
        pack()
    assert error.value.reason == "pack"
    with pytest.raises(cr.SelectorRefused) as error:
        pack(*[sel(tag=f"{i:02x}{i:02x}") for i in range(17)])
    assert error.value.reason == "pack"
    with pytest.raises(cr.SelectorRefused) as error:
        cr.CitationPack([sel(tag="aa")])
    assert error.value.reason == "pack"
    assert len(pack(*[sel(tag=f"{i:02x}{i:02x}") for i in range(16)]).selectors) == 16
    # The registry binding bounds.
    p = pack(sel(tag="aa"))
    for bad_request in ("", "x" * 129, None, 5):
        with pytest.raises(cr.SelectorRefused) as error:
            cr.CitationRegistry(bad_request, p)
        assert error.value.reason == "request"
    assert cr.CitationRegistry("x" * 128, p).request_id == "x" * 128
    with pytest.raises(cr.SelectorRefused) as error:
        cr.CitationRegistry(REQUEST, p.selectors)
    assert error.value.reason == "pack"
    # Fixed refusal messages: distinct bad inputs share one exact message.
    with pytest.raises(cr.SelectorRefused) as e1:
        sel(document="")
    with pytest.raises(cr.SelectorRefused) as e2:
        sel(anchor="x" * 513)
    assert str(e1.value) == str(e2.value) == "citation selector refused"
    assert e1.value.reason != e2.value.reason
    r = registry(p)
    with pytest.raises(cr.CitationUnknownId) as e3:
        r.validate_returned(REQUEST, p.pack_id, ("nope",))
    assert str(e3.value) == "unknown citation id"
    with pytest.raises(cr.CitationRequestMismatch) as e4:
        r.validate_returned("other", p.pack_id, ())
    assert str(e4.value) == "citation request mismatch"
    with pytest.raises(cr.CitationPackMismatch) as e5:
        r.validate_returned(REQUEST, "sha256:" + "f" * 64, ())
    assert str(e5.value) == "citation pack mismatch"
    # Refusals never carry the supplied content.
    assert "x" * 513 not in str(e2.value)


def test_selector_records_are_frozen_and_exact():
    s = sel(tag="aa")
    with pytest.raises(dataclasses.FrozenInstanceError):
        s.document_id = "doc-other"
    assert fields(s) == ["document_id", "snapshot_id", "revision_id", "block_id",
                         "extraction_id", "anchor", "start", "end", "block_length",
                         "text_sha256", "scope"]
    p = pack(s)
    with pytest.raises(dataclasses.FrozenInstanceError):
        p.selectors = ()
    assert fields(p) == ["selectors", "pack_id"]
    assert p.pack_id.startswith("sha256:") and len(p.pack_id) == 71


# -- known ID supplies association, not factual support -------------------------

def test_known_id_supplies_association_not_support():
    s = sel(tag="aa")
    assoc = registry(pack(s)).allocate()[0]
    assert fields(assoc) == ["short_id", "selector", "source_path"]
    for absent in ("support_score", "score", "evidence_score", "entailment", "support"):
        assert not hasattr(assoc, absent)
    for absent in ("support_score", "score", "support"):
        assert not hasattr(cr, absent)
    assert type(assoc.selector) is cr.CitationSpanSelector
    assert assoc.source_path == cr.source_path(s)
    assert assoc.selector.scope is s.scope
    assert assoc.selector.snapshot_id == s.snapshot_id


# -- proposal bounds ----------------------------------------------------------------

def test_validate_returned_proposal_bounds():
    p = pack(sel(tag="aa"), sel(tag="bb"))
    r = registry(p)
    assert r.validate_returned(REQUEST, p.pack_id, ()) == ()
    with pytest.raises(cr.SelectorRefused) as error:
        r.validate_returned(REQUEST, p.pack_id, ["E1"])
    assert error.value.reason == "proposal"
    with pytest.raises(cr.SelectorRefused) as error:
        r.validate_returned(REQUEST, p.pack_id, tuple("E1" for _ in range(17)))
    assert error.value.reason == "proposal"
    got = r.validate_returned(REQUEST, p.pack_id, ("E1", "E1", "E2"))
    assert [item.short_id for item in got] == ["E1", "E1", "E2"]
    assert [item.selector for item in got] == [p.selectors[0], p.selectors[0], p.selectors[1]]


# -- duplicate selectors keep positional allocation ---------------------------------

def test_duplicate_selectors_keep_positional_allocation():
    s = sel(tag="aa")
    p = pack(s, s)
    r = registry(p)
    assert r.short_ids == ("E1", "E2")
    got = r.allocate()
    assert got[0].selector is s and got[1].selector is s
    assert pack(s, s).pack_id == p.pack_id
