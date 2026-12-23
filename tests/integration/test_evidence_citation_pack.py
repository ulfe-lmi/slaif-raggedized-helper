"""Bounded adapter from original evidence excerpts to the request-local
citation registry (PAR-013-CITATION-PACK-OWNER-A).

The pure composition seam (``evidence_citation_pack.
build_evidence_citation_pack``) binds the original excerpt owner's
ordered approved evidence excerpts - the real ``OriginalExcerpt``
records released by the actual bounded original excerpt seam over the
exact retained enriched pin - to the exact request-local citation
registry, with an independently literal non-ASCII text/span oracle:

- ordered short-ID allocation over the real bounded original excerpt
  seam: two real excerpts supplied in an order different from block
  order allocate E1/E2 in the selected order, the exact original
  UTF-8 bytes and the ordered immutable evidence records are
  preserved through allocation, and each selector binds the exact
  original scope, revision and block/anchor, the native span offsets,
  the actual block character length and the excerpt digest from the
  same records, under the adapter pack identity that binds the exact
  retained catalog and snapshot together with the ordered registry
  selector identity;
- the one normal returned-citation validation: the exact trusted
  request and the exact adapter pack identity, the expected source
  association after validation with its corresponding original
  evidence record, and cross-request and cross-pack refusal on the
  adapter entry, including an otherwise equal selector sequence from
  a different catalog;
- fixed typed refusal for mixed snapshot/custody, a detached scope
  checksum, a character-span or strict-UTF-8 mismatch, a detached
  digest, unknown or mismatched returned IDs, and too many or missing
  excerpts.

The shared staged-enriched world, the actual held pin and the
controlled non-ASCII original are reused unchanged from the reviewed
original excerpt suite; all synthetic and offline: the owned loopback
and the cached synthetic native fixture are the only execution, and
the adapter starts no worker and loads no model package or weights.
Original support expansion, grounded-answer evaluation, model
dispatch, current-policy acquisition and public source opening stay
outside this initial adapter.  Baseline NOT_RUN. DHA NONE.
"""
import dataclasses
import hashlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_source_evidence import (  # noqa: E402
    excerpt_world,  # noqa: F401
    _acquire,
    _authority,
    _expose,
    _hit,
    _provider,
    _stage,
)
from test_enriched_snapshot_source_rows_composition import (  # noqa: E402
    _forbidden_session,
)

from slaif_raggedized_helper import (  # noqa: E402
    citation_registry as cr,
)
from slaif_raggedized_helper import (  # noqa: E402
    evidence_citation_pack as ecp,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)

REQUEST_ID = "ecp-013-citation-pack-a"


def test_ordered_allocation_preserves_selection_and_exact_binding(
    excerpt_world, tmp_path, monkeypatch  # noqa: F811
):
    d = excerpt_world
    reached = _forbidden_session(monkeypatch)
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    final = _stage(d, root)
    observation = [v2.POLICY]
    owner = _acquire(d, root, final, observation)
    held = owner.check()
    assert owner.state == "ACTIVE"
    try:
        fragment, block = d["fragment"], d["block"]
        # Two real bounded original excerpts over two distinct native
        # spans, supplied in an order different from block order: the
        # tail span first, then the full span.
        hit_tail = _hit(d, fragment.start + 12, fragment.start + 24)
        hit_full = _hit(d, fragment.start, fragment.start + 24)
        ex_tail = _expose(
            d, root, owner, _provider([_authority(d)]), hit_tail)
        ex_full = _expose(
            d, root, owner, _provider([_authority(d)]), hit_full)
        # The independently literal non-ASCII text/span oracle.
        oracle_tail = block.text[hit_tail.start : hit_tail.end]
        oracle_full = block.text[hit_full.start : hit_full.end]
        assert any(ord(ch) > 127 for ch in oracle_full)
        assert ex_tail.excerpt_bytes == oracle_tail.encode("utf-8")
        assert ex_full.excerpt_bytes == oracle_full.encode("utf-8")
        assert ex_full.excerpt_bytes in d["raw"]
        source = catalog.load_retained_enriched_catalog(
            owner, d["store"], d["derived"], str(root))
        pack = ecp.build_evidence_citation_pack(
            (ex_tail, ex_full), final, source.catalog_id, REQUEST_ID)
        # The single retained snapshot and catalog custody binding.
        assert (pack.snapshot_id, pack.catalog_id) == (final, source.catalog_id)
        # The exact original UTF-8 bytes and the selected order are
        # preserved through allocation: the same ordered immutable
        # evidence records, E1 first supplied, E2 second.
        assert pack.excerpts == (ex_tail, ex_full)
        assert pack.excerpts[0] is ex_tail
        assert pack.excerpts[1] is ex_full
        # The independently literal selector oracle from the same
        # records, and the exposed ordered allocation in exact pack
        # order.
        expected_tail = cr.select_span(
            ex_tail.document_id, ex_tail.snapshot_id, ex_tail.revision_id,
            ex_tail.block_id, ex_tail.extraction_id, ex_tail.anchor,
            ex_tail.start, ex_tail.end, ex_tail.block_chars,
            ex_tail.excerpt_sha256, ex_tail.scope)
        expected_full = cr.select_span(
            ex_full.document_id, ex_full.snapshot_id, ex_full.revision_id,
            ex_full.block_id, ex_full.extraction_id, ex_full.anchor,
            ex_full.start, ex_full.end, ex_full.block_chars,
            ex_full.excerpt_sha256, ex_full.scope)
        expected_registry_pack_id = cr.CitationPack(
            (expected_tail, expected_full)).pack_id
        alloc = pack.allocate()
        assert [a.short_id for a in alloc] == ["E1", "E2"]
        sel_tail, sel_full = alloc[0].selector, alloc[1].selector
        assert sel_tail == expected_tail
        assert sel_full == expected_full
        # The registry association binds the exact snapshot, verified
        # document/revision, structural source scope, extraction,
        # anchor, block character length, native span offsets and
        # excerpt digest from the same records.
        for sel, ex in ((sel_tail, ex_tail), (sel_full, ex_full)):
            assert (
                sel.document_id,
                sel.snapshot_id,
                sel.revision_id,
                sel.block_id,
                sel.extraction_id,
                sel.anchor,
            ) == (
                "x",
                final,
                d["revision"].revision_id,
                block.block_id,
                d["target"].extraction_id,
                block.anchor,
            )
            assert (sel.start, sel.end, sel.block_length) == (
                ex.start,
                ex.end,
                len(block.text),
            )
            assert (
                sel.text_sha256
                == hashlib.sha256(ex.excerpt_bytes).hexdigest()
                == ex.excerpt_sha256
            )
            assert sel.scope is ex.scope
            assert sel.scope.document_id == "x"
            assert sel.scope.revision_id == d["revision"].revision_id
        assert sel_tail.text_sha256 != sel_full.text_sha256
        # The server-derived source reference.
        assert alloc[0].source_path == (
            f"/v1/sources/{d['revision'].revision_id}"
            f"/spans/{cr.span_id(sel_tail)}"
        )
        # The adapter pack identity binds the exact retained catalog
        # and snapshot together with the ordered registry selector
        # identity - distinct from the registry's own identity.
        assert pack.pack_id != expected_registry_pack_id
        assert pack.pack_id.startswith("sha256:")
        # An otherwise equal selector sequence from a different
        # catalog has the same ordered registry selector identity but
        # a distinct binding, and must not validate against the
        # current pack.
        foreign_cat = "sha256:" + "f" * 64
        ex_foreign_tail = dataclasses.replace(ex_tail, catalog_id=foreign_cat)
        ex_foreign_full = dataclasses.replace(ex_full, catalog_id=foreign_cat)
        pack_foreign = ecp.build_evidence_citation_pack(
            (ex_foreign_tail, ex_foreign_full), final, foreign_cat, REQUEST_ID)
        foreign_alloc = pack_foreign.allocate()
        assert cr.CitationPack(
            (foreign_alloc[0].selector, foreign_alloc[1].selector)
        ).pack_id == expected_registry_pack_id
        assert pack_foreign.pack_id != pack.pack_id
        with pytest.raises(cr.CitationPackMismatch):
            pack.validate_returned(
                REQUEST_ID, pack_foreign.pack_id, ("E1",))
        # The one normal returned-citation validation: the exact
        # trusted request and the exact adapter pack identity; the
        # expected source association is returned in proposal order
        # with its corresponding original evidence record.
        verified = pack.validate_returned(
            REQUEST_ID, pack.pack_id, ("E2", "E1"))
        assert [v.association.short_id for v in verified] == ["E2", "E1"]
        assert verified[0].association.selector == expected_full
        assert verified[1].association.selector == expected_tail
        assert verified[0].association.source_path == cr.source_path(sel_full)
        assert verified[0].evidence is ex_full
        assert verified[1].evidence is ex_tail
        assert owner.check() == held
    finally:
        owner.close()
        assert owner.state == "CLOSED"
        assert not reached


def test_mixed_custody_and_detached_digest_refuse(
    excerpt_world, tmp_path, monkeypatch  # noqa: F811
):
    d = excerpt_world
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    final = _stage(d, root)
    observation = [v2.POLICY]
    owner = _acquire(d, root, final, observation)
    assert owner.state == "ACTIVE"
    try:
        block = d["block"]
        hit = _hit(d)
        ex = _expose(d, root, owner, _provider([_authority(d)]), hit)
        source = catalog.load_retained_enriched_catalog(
            owner, d["store"], d["derived"], str(root))
        snap, cat = final, source.catalog_id
        oracle = block.text[hit.start : hit.end]
        assert (
            ex.excerpt_bytes == oracle.encode("utf-8")
            and ex.excerpt_sha256 == hashlib.sha256(oracle.encode("utf-8")).hexdigest()
        )
        # The exact single-snapshot single-catalog pack is admitted
        # with its ordered allocation through the public entry.
        pack = ecp.build_evidence_citation_pack((ex,), snap, cat, REQUEST_ID)
        assert [a.short_id for a in pack.allocate()] == ["E1"]

        def refused(excerpts, snapshot_id=snap, catalog_id=cat, request_id=REQUEST_ID):
            with pytest.raises(ecp.PackCompositionRefused) as error:
                ecp.build_evidence_citation_pack(
                    excerpts, snapshot_id, catalog_id, request_id)
            return error.value.reason

        # Too many or missing excerpts, and a non-tuple.
        assert refused(tuple([ex] * (cr.MAX_SELECTORS + 1))) == "excerpts"
        assert refused(()) == "excerpts"
        assert refused([ex]) == "excerpts"
        # A non-excerpt record.
        assert refused((object(),)) == "record"
        # Mixed snapshot custody in one pack.
        foreign_snap = "sha256:" + "e" * 64
        assert refused(
            (ex, dataclasses.replace(ex, snapshot_id=foreign_snap))
        ) == "snapshot"
        # Mixed catalog custody in one pack.
        foreign_cat = "sha256:" + "f" * 64
        assert refused(
            (ex, dataclasses.replace(ex, catalog_id=foreign_cat))
        ) == "catalog"
        # Noncanonical caller identities.
        assert refused((ex,), "not-canonical", cat) == "snapshot"
        assert refused((ex,), snap, "not-canonical") == "catalog"
        # A retained raw scope checksum detached from the bound Scope.
        assert refused(
            (dataclasses.replace(ex, scope_sha256="0" * 64),)) == "scope"
        # Excerpt bytes that are not strict UTF-8 at the exact native
        # character span length.
        assert refused(
            (dataclasses.replace(ex, excerpt_bytes=b"abc"),)) == "span"
        assert refused(
            (dataclasses.replace(ex, excerpt_bytes=b"\xff\xfe"),
             )) == "span"
        assert refused((dataclasses.replace(ex, excerpt_bytes=b""),)) == "span"
        # A digest detached from the exact original UTF-8 bytes.
        assert refused(
            (dataclasses.replace(ex, excerpt_sha256="0" * 64),)) == "digest"
        # Wrong scope or offset field types stay the registry's fixed
        # typed refusals (admitted before the scope checksum and span
        # arithmetic).
        with pytest.raises(cr.SelectorRefused) as error:
            ecp.build_evidence_citation_pack(
                (dataclasses.replace(ex, scope=object()),),
                snap, cat, REQUEST_ID)
        assert error.value.reason == "scope"
        with pytest.raises(cr.SelectorRefused) as error:
            ecp.build_evidence_citation_pack(
                (dataclasses.replace(ex, start="zero"),),
                snap, cat, REQUEST_ID)
        assert error.value.reason == "span"
        # An overlength byte carrier beyond the admitted character
        # span.
        assert refused(
            (dataclasses.replace(
                ex,
                excerpt_bytes=b"a" * (4 * (ex.end - ex.start) + 1),
            ),)) == "span"
        # The request identity bounds.
        assert refused((ex,), request_id="") == "request"
        assert refused((ex,), request_id="r" * (cr.MAX_REQUEST_ID + 1)) == "request"
        assert owner.check() == owner.check()
    finally:
        owner.close()
        assert owner.state == "CLOSED"


def test_returned_id_validation_and_private_association(
    excerpt_world, tmp_path, monkeypatch  # noqa: F811
):
    d = excerpt_world
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    final = _stage(d, root)
    observation = [v2.POLICY]
    owner = _acquire(d, root, final, observation)
    assert owner.state == "ACTIVE"
    try:
        hit = _hit(d)
        ex = _expose(d, root, owner, _provider([_authority(d)]), hit)
        source = catalog.load_retained_enriched_catalog(
            owner, d["store"], d["derived"], str(root))
        pack = ecp.build_evidence_citation_pack(
            (ex,), final, source.catalog_id, REQUEST_ID)
        alloc = pack.allocate()
        assert [a.short_id for a in alloc] == ["E1"]
        selector = alloc[0].selector
        expected_selector = cr.select_span(
            ex.document_id, ex.snapshot_id, ex.revision_id,
            ex.block_id, ex.extraction_id, ex.anchor,
            ex.start, ex.end, ex.block_chars,
            ex.excerpt_sha256, ex.scope)
        assert selector == expected_selector
        # The expected source association after validation, with its
        # corresponding original evidence record.
        verified = pack.validate_returned(
            REQUEST_ID, pack.pack_id, ("E1",))
        assert len(verified) == 1
        assert verified[0].association.short_id == "E1"
        assert verified[0].association.selector is selector
        assert (
            verified[0].association.source_path
            == f"/v1/sources/{d['revision'].revision_id}/spans/{cr.span_id(selector)}"
        )
        assert verified[0].evidence is ex
        # Unknown returned IDs.
        for unknown in (("E0",), ("E2",), ("E1", 5)):
            with pytest.raises(cr.CitationUnknownId):
                pack.validate_returned(REQUEST_ID, pack.pack_id, unknown)
        # Cross-request and cross-pack refusal on the adapter entry.
        with pytest.raises(cr.CitationRequestMismatch):
            pack.validate_returned("ecp-other-request", pack.pack_id, ("E1",))
        with pytest.raises(cr.CitationPackMismatch):
            pack.validate_returned(REQUEST_ID, "sha256:" + "0" * 64, ("E1",))
        # An otherwise equal selector sequence from a different catalog
        # has a distinct binding and must not validate against the
        # current pack.
        foreign_cat = "sha256:" + "f" * 64
        pack_foreign = ecp.build_evidence_citation_pack(
            (dataclasses.replace(ex, catalog_id=foreign_cat),),
            final, foreign_cat, REQUEST_ID)
        assert cr.CitationPack((pack_foreign.allocate()[0].selector,)).pack_id == \
            cr.CitationPack((selector,)).pack_id
        assert pack_foreign.pack_id != pack.pack_id
        with pytest.raises(cr.CitationPackMismatch):
            pack.validate_returned(REQUEST_ID, pack_foreign.pack_id, ("E1",))
        # An empty proposal stays valid: citing nothing is not a
        # registry refusal.
        assert pack.validate_returned(REQUEST_ID, pack.pack_id, ()) == ()
    finally:
        owner.close()
        assert owner.state == "CLOSED"
