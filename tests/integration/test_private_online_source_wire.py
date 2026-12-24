"""Bounded staging witnesses of the released original span wire
(objective 014, PAR-014-SOURCE-SPAN-WIRE-A).

The one private bounded handoff
(``private_online_source_wire.stage_source_span_wire``) stages one
complete strict UTF-8 JSON document of the released cited original
span under the trusted response byte ceiling and the bounded
server request identity, projecting the exact immutable snapshot,
the original document and revision, the literal original excerpt
and the exact native block range and anchor as the complete
document, keeping the internal scope digests, hashes, store
metadata and policy state private and returning the existing fixed
content-free refusal for an invalid or over-ceiling value: the
focused witnesses reuse the reviewed retained source test setup of
``test_private_citation_source`` and the registered admitted
address path of ``test_private_online_source_span_pin`` directly
and stage the genuine released span over a genuine held enriched
snapshot, checking its exact revision, bytes and native anchor
against the retained original data, cover the strict UTF-8 round
trip with the exact Unicode excerpt and offset semantics, the exact
ceiling and one byte below it, an invalid nominal field and request
identity, and the bounded preflight refusal with no payload.
All synthetic and offline: no representative measurement, deployed
service, GPU, precision or installed-service qualification is
established.  Baseline NOT_RUN. DHA NONE.
"""

import dataclasses
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_private_citation_source import (  # noqa: E402
    DOC_ID,
    _forbidden_session,
    cited_world,  # noqa: F401
)
from test_private_online_source_span_pin import (  # noqa: E402
    _admitted_setup,
)
from test_raw_snapshot_directory_composition import (  # noqa: F401
    restore_owned_directories,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    citation_registry as cr,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_citation_source as pcs,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_read as psr,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_wire as ssw,
)

_WORKTREE = Path(__file__).resolve().parents[2]


def _refused(result):
    # The existing fixed content-free refusal of the bounded source
    # span read: no staged bytes, no partial result and no input
    # value, key, path or excerpt content.
    assert type(result) is psr.SourceSpanRefused
    assert result.kind == psr.KIND_REFUSED
    assert result.reason == psr.REASON_REFUSED
    assert dataclasses.asdict(result) == {
        "kind": psr.KIND_REFUSED,
        "reason": psr.REASON_REFUSED,
    }


def _span_values():
    # One nominal released span: a multi-code-point literal excerpt
    # with the exact verified native offset arithmetic.
    return {
        "span_bytes": "caf\u00e9 \u2014 original".encode("utf-8"),
        "character_count": 15,
        "document_id": "doc-1",
        "snapshot_id": "sha256:" + "a" * 64,
        "revision_id": "sha256:" + "b" * 64,
        "block_id": "blk-1",
        "start": 2,
        "end": 17,
        "block_chars": 40,
        "anchor": "anchor-1",
        "extraction_id": "ex-1",
        "text_sha256": "t" * 64,
        "scope_sha256": "s" * 64,
        "scope_digest": "sha256:" + "c" * 64,
        "source_sha256": "o" * 64,
        "authorization_status": "AUTHORIZED",
    }


def _span(**overrides):
    values = _span_values()
    values.update(overrides)
    return pcs.CitedOriginalSpan(**values)


def test_module_origin_and_public_surface():
    # This lane's product module at its exact path in this
    # worktree, with the closed public surface and the staged
    # result shape.
    assert ssw.__file__ == str(
        _WORKTREE / "src" / "slaif_raggedized_helper"
        / "private_online_source_wire.py")
    assert ssw.__all__ == (
        "SourceSpanWireStaged", "stage_source_span_wire")
    assert ssw.KIND_STAGED == "STAGED"
    assert dataclasses.is_dataclass(ssw.SourceSpanWireStaged)
    assert [f.name for f in dataclasses.fields(ssw.SourceSpanWireStaged)] \
        == ["kind", "payload"]
    staged = ssw.SourceSpanWireStaged(ssw.KIND_STAGED, b"{}")
    with pytest.raises(dataclasses.FrozenInstanceError):
        staged.kind = "X"
    # The fixed structural floors of the explicit public document
    # shape.
    assert ssw._TOP_FLOOR > 0
    assert ssw._SPAN_FLOOR > 0


def test_genuine_held_span_stages_the_exact_public_document(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    selector = pack._registry.pack.selectors[0]
    try:
        held_a = owner_a.check()
        span = psr.read_source_span_held(
            admission, w["store"], w["derived"], str(root_a), owner_a)
        # The released span against the retained original data: the
        # exact revision, the literal excerpt bytes, the native
        # block range and the exact anchor.
        expected = da["block"].text[selector.start:selector.end].encode(
            "utf-8")
        assert span.span_bytes == expected
        assert span.span_bytes in w["raw"]
        assert (
            span.document_id,
            span.snapshot_id,
            span.revision_id,
            span.block_id,
            span.start,
            span.end,
            span.block_chars,
            span.anchor,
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
        assert span.character_count == selector.end - selector.start
        # The staged document: the approved public fields only,
        # with the exact retained values.
        request_id = "wire-span-1"
        staged = ssw.stage_source_span_wire(span, request_id, 1048576)
        assert type(staged) is ssw.SourceSpanWireStaged
        assert staged.kind == ssw.KIND_STAGED
        document = json.loads(staged.payload.decode("utf-8"))
        assert set(document) == {
            "request_id", "snapshot_id", "document_id", "revision_id",
            "excerpt", "source_span",
        }
        assert set(document["source_span"]) == {
            "block_id", "start", "end", "anchor",
        }
        assert document["request_id"] == request_id
        assert document["snapshot_id"] == final_a
        assert document["document_id"] == DOC_ID
        assert document["revision_id"] == da["revision"].revision_id
        assert document["excerpt"] == span.span_bytes.decode("utf-8")
        assert document["source_span"] == {
            "block_id": da["block"].block_id,
            "start": selector.start,
            "end": selector.end,
            "anchor": da["block"].anchor,
        }
        # The strict UTF-8 round trip preserves the exact Unicode
        # excerpt and offset semantics: the multi-code-point
        # excerpt counts characters, not bytes, and the staged
        # document re-encodes to the exact original bytes.
        text = span.span_bytes.decode("utf-8")
        assert len(text) == span.character_count
        assert len(text) < len(span.span_bytes)
        assert document["excerpt"].encode("utf-8") == span.span_bytes
        assert document["excerpt"].encode("utf-8") in w["raw"]
        # The pin ownership and the held state are preserved.
        assert owner_a.state == "ACTIVE"
        assert owner_a.check() == held_a
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_genuine_held_span_ceiling_is_exact_and_precise(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    (
        da, db, root_a, final_a, root, payload, reader, counts, owner_a,
        excerpt, pack, owner, binding, reads, admission,
    ) = _admitted_setup(w, tmp_path, monkeypatch)
    try:
        held_a = owner_a.check()
        span = psr.read_source_span_held(
            admission, w["store"], w["derived"], str(root_a), owner_a)
        staged = ssw.stage_source_span_wire(span, "wire-span-2", 1048576)
        assert type(staged) is ssw.SourceSpanWireStaged
        ceiling = len(staged.payload)
        # The precise byte-ceiling behavior: the ceiling-sized
        # document stages and one less byte refuses.
        exact = ssw.stage_source_span_wire(span, "wire-span-2", ceiling)
        assert type(exact) is ssw.SourceSpanWireStaged
        assert exact.payload == staged.payload
        _refused(ssw.stage_source_span_wire(span, "wire-span-2", ceiling - 1))
        # The trusted positive transport byte ceiling is an int of
        # at least one; anything else refuses.
        for bad in (0, -1, True, 1.5, "1024", None):
            _refused(ssw.stage_source_span_wire(span, "wire-span-2", bad))
        assert owner_a.state == "ACTIVE"
        assert owner_a.check() == held_a
        assert not reached
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_invalid_nominal_fields_and_request_identity_refuse_fixed():
    # The released span shape, the canonical identities, the bounded
    # strings, the native offset arithmetic, the exact character
    # count and the bounded server request identity are each
    # re-admitted before any decoding work, and every malformed
    # shape returns the one fixed content-free refusal.
    assert type(
        ssw.stage_source_span_wire(_span(), "req-1", 4096)) \
        is ssw.SourceSpanWireStaged
    for bad in ("", "r" * 129, "r" * 513, 7, None, "r\ud800q"):
        _refused(ssw.stage_source_span_wire(_span(), bad, 4096))
    for bad_span in (
        object(),
        {"span_bytes": b"x"},
        (b"x",),
        psr.SourceSpanRefused(psr.KIND_REFUSED, psr.REASON_REFUSED),
    ):
        _refused(ssw.stage_source_span_wire(bad_span, "req-1", 4096))
    for field in ("snapshot_id", "revision_id"):
        for bad in ("", "sha256:" + "a" * 63, "sha256:" + "A" * 64,
                    "sha256 " + "a" * 64, 7):
            _refused(ssw.stage_source_span_wire(
                _span(**{field: bad}), "req-1", 4096))
    for field, limit in (
            ("document_id", cr.MAX_DOCUMENT_ID),
            ("block_id", cr.MAX_BLOCK_ID),
            ("anchor", cr.MAX_ANCHOR)):
        for bad in ("", "d" * (limit + 1), 7):
            _refused(ssw.stage_source_span_wire(
                _span(**{field: bad}), "req-1", 4096))
    for bad in (True, False, "2", -1, 17, 18, 2.0, None):
        _refused(ssw.stage_source_span_wire(_span(start=bad), "req-1",
                                            4096))
    for bad in (True, False, "17", -1, 0, 2, 16, 18.0, None):
        _refused(ssw.stage_source_span_wire(_span(end=bad), "req-1",
                                            4096))
    for bad in (0, 16, True, cr.MAX_BLOCK_CHARS + 1, "40", None):
        _refused(ssw.stage_source_span_wire(
            _span(block_chars=bad), "req-1", 4096))
    for bad in (14, 16, 0, -1, True, "15", None):
        _refused(ssw.stage_source_span_wire(
            _span(character_count=bad), "req-1", 4096))
    for bad in (b"", "x", b"short", None, [120]):
        _refused(ssw.stage_source_span_wire(
            _span(span_bytes=bad), "req-1", 4096))


def test_invalid_utf8_and_over_count_excerpt_refuse_fixed():
    # The raw excerpt bytes receive their exact strict UTF-8
    # admission against the verified character count only after the
    # preflight, and every decode failure or count mismatch returns
    # the one fixed content-free refusal.
    for bad in (b"\xff\xfe", b"\xff", b"\x80\x80", b"\xc3\x28"):
        _refused(ssw.stage_source_span_wire(
            _span(span_bytes=bad, character_count=2), "req-1", 4096))
    _refused(ssw.stage_source_span_wire(
        _span(span_bytes=b"\xff\xfe", character_count=1), "req-1",
        4096))
    # Strictly decodable UTF-8 with the wrong character count.
    _refused(ssw.stage_source_span_wire(
        _span(span_bytes="caf\u00e9".encode("utf-8"), character_count=5),
        "req-1", 4096))


def test_preflight_refuses_below_the_structural_lower_bound():
    # A ceiling below the finite structural lower bound refuses
    # before any span byte is decoded: the same fixed content-free
    # value, with no payload at all.
    _refused(ssw.stage_source_span_wire(_span(), "req-1", 1))
    _refused(ssw.stage_source_span_wire(_span(), "req-1", 64))
    wide = _span(
        document_id="d" * cr.MAX_DOCUMENT_ID,
        block_id="b" * cr.MAX_BLOCK_ID,
        anchor="a" * cr.MAX_ANCHOR,
        span_bytes=b"w" * 500,
        character_count=500,
        start=0,
        end=500,
        block_chars=600,
    )
    staged = ssw.stage_source_span_wire(wide, "req-1", 1048576)
    assert type(staged) is ssw.SourceSpanWireStaged
    _refused(ssw.stage_source_span_wire(
        wide, "req-1", len(staged.payload) - 1))


def test_internal_span_fields_stay_private_to_the_document():
    # The internal scope digests, hashes, store metadata and policy
    # state of the released span never reach the staged document.
    markers = {
        "extraction_id": "MARK-EXTRACTION-77",
        "text_sha256": "MARK-TEXT-88",
        "scope_sha256": "MARK-SCOPE-99",
        "scope_digest": "MARK-SCOPE-DIGEST-44",
        "source_sha256": "MARK-SOURCE-11",
        "authorization_status": "MARK-AUTH-22",
        "qualification": "MARK-QUAL-33",
    }
    staged = ssw.stage_source_span_wire(_span(**markers), "req-1", 4096)
    assert type(staged) is ssw.SourceSpanWireStaged
    document = staged.payload.decode("utf-8")
    for value in markers.values():
        assert value not in document
