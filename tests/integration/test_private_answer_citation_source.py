"""Exact released answer citation reopen witnesses (objective 013,
PAR-013-ANSWER-CITATION-REOPEN-A).

The private answer citation source opener
(``private_citation_source.open_answer_citation_source``) wires one
citation actually released in the server-owned ``EvidenceAnswer`` to
the verified original source opener over the actual held enriched
snapshot: it borrows the exact trusted approved
``EvidenceCitationPack`` and the owner-held retained snapshot,
validates the pack against the established trusted request identity
through its existing request and pack identity validation, and
requires the resolved association and its original evidence record
to belong to the server-owned answer result - the answer's own
released verified citation must carry the same exact association,
the same stored selector object, and bind the same original
evidence object - before any source or current-policy entry.  The
answer and the pack supply no read authority: the existing private
opener owns the distinct fresh ``("sources:read",)`` authorization,
the retained row binding, the held pin revalidation and the same
caller-supplied absolute end, for the validated selector and that
exact approved excerpt's retained chunk and representation
identifiers.

The focused witness reuses the reviewed retained source test setup
of ``test_private_citation_source`` directly (the actual staged
enriched worlds over the shared verified blob, the actual retained
source pin, the trusted fixture policy, the reader counting and the
source-read trace) and adds only the original excerpt/citation pack
path: the deterministic positive case releases one exact retained
non-ASCII span from a verified released association, with the
released bytes the literal native block text slice at the retained
row's validated native fragment offsets and the span bound
field-for-field to the validated selector over the actual held
snapshot; a wrong request over the very same approved excerpt
objects, a different pack, a same-request reconstructed pack over
the exact same excerpt objects, an allocated ID the released
answer does not carry, a detached association, a released
citation list that is a bounded list rather than the exact
bounded tuple and unknown IDs refuse before any source or
current-policy work with zero reader effects and no verified
read; and a fresh
policy permitting only the identical-content replacement revision
refuses reopening the previously returned older revision after its
genuine full authorization cycle, while the replacement itself
remains independently openable through the same entry.  All
synthetic and offline: the owned 127.0.0.1 loopback, the cached
synthetic native fixture and the existing retained original test
setup are the only execution; no canonical, live, supplied-policy
or service resource is touched and no production hook is added.
Baseline NOT_RUN. DHA NONE.
"""

import time
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_private_citation_source import (  # noqa: E402
    DOC_ID,
    SPAN_CHARS,
    SUPPLIED,
    _acquire,
    _after_cycle,
    _digest,
    _documents,
    _forbidden_session,
    _install_policy_world,
    _policy_scope_digest,
    _read_trace,
    _selector,
    _stage,
    _tree,
    cited_world,  # noqa: F401
    v2,
)
from test_raw_snapshot_directory_composition import (  # noqa: E402
    restore_owned_directories,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    citation_registry,
)
from slaif_raggedized_helper import (  # noqa: E402
    evidence_citation_pack as ecp,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_citation_source as pcs,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_evidence_generation as gen,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    source_evidence as se,
)

REQUEST_ID = "request-013-answer-citation"
REQUEST_ID_ALT = "request-013-answer-citation-alt"


def _answer_fixed_refusal(excinfo):
    error = excinfo.value
    assert type(error) is pcs.CitationSourceError
    assert error.args == ("answer citation source refused",)
    assert error.__cause__ is None and error.__context__ is None
    return error


def _refuse(call, counts, expected):
    # One fixed content-free refusal of the answer citation source
    # entry, and the exact reader effects expected (zero reader
    # effects for the pre-source refusals).
    with pytest.raises(pcs.CitationSourceError) as excinfo:
        call()
    _answer_fixed_refusal(excinfo)
    assert counts == expected
    return excinfo


def _excerpt(w, root, d, final, owner, reader, supplied, end, *, start=None,
             end_char=None):
    # The original excerpt/citation pack path: one actual approved
    # retained original excerpt over the actual held enriched
    # snapshot - the retained catalog row of the bound chunk, one
    # fresh private source-read authorization and the trusted original
    # excerpt owner under the same one exact end.
    if start is None:
        start = d["fragment"].start
    if end_char is None:
        end_char = start + SPAN_CHARS
    if start is d["fragment"].start and end_char == start + SPAN_CHARS:
        selector = _selector(d, final)
    else:
        selector = _span_selector(d, final, start, end_char)
    scope_bytes = se._json(d["scope"].model_dump(mode="json"))
    authorization = pcs._authorize_source_read_fixed_end(
        reader, supplied, end=end,
        document=DOC_ID,
        revision=d["revision"].revision_id,
        scope_bytes=scope_bytes,
    )
    source = catalog.load_retained_enriched_catalog(
        owner, w["store"], w["derived"], str(root)
    )
    ordinal, row, chunk = pcs._bind_retained_row(
        source, selector, d["scope_sha256"],
        d["target"].chunk_id, d["wire_rows"][0].representation_id,
    )
    block = d["block"]
    hit = se.OriginalHit(
        ordinal, selector.revision_id, d["scope_sha256"],
        chunk.chunk_id, row.representation_id,
        block.block_id, start, end_char,
    )

    def provider(boundary, admission):
        if boundary == "before_return":
            if not authorization.recheck(deadline_ms=pcs._remaining_ms(end)):
                raise ValueError
        return se.ExcerptAuthority(
            authorization.grants,
            authorization.restrictions,
            authorization.document_id,
            authorization.revision_id,
            d["scope_sha256"],
        )

    return se.expose_retained_original_excerpt(
        w["store"], w["derived"], str(root), owner, hit, provider, end=end
    )


def _span_selector(d, final, start, end_char):
    # The exact reviewed selector construction of the retained source
    # test setup, at an explicit native character span (the whole
    # native fragment span for the pack's second allocation).
    block = d["block"]
    return citation_registry.select_span(
        DOC_ID,
        final,
        d["revision"].revision_id,
        block.block_id,
        d["extraction_id"],
        block.anchor,
        start,
        end_char,
        len(block.text),
        _digest(block.text[start:end_char].encode("utf-8")),
        d["scope"],
    )


def _released_answer(pack, citation_ids, request_id):
    # The fixture constructs the typed answer from the exact validated
    # proposal result: the approved generation consumer already proves
    # that the released EvidenceAnswer carries these exact registry
    # associations, without duplicating the loopback generation test.
    verified = pack.validate_returned(request_id, pack.pack_id,
                                      tuple(citation_ids))
    return gen.EvidenceAnswer("caf\u00e9", verified)


def test_answer_citation_source_positive_exact_retained_span(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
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
    try:
        # The original excerpt/citation pack path: one actual approved
        # retained excerpt, the exact trusted approved pack over it
        # under the established request identity, and the typed answer
        # from the exact validated proposal result.
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        assert excerpt.snapshot_id == final_a
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID
        )
        answer = _released_answer(pack, ("E1",), REQUEST_ID)

        result = pcs.open_answer_citation_source(
            answer, pack, REQUEST_ID, "E1",
            w["store"], w["derived"], str(root_a), owner_a, reader,
            SUPPLIED, end=time.monotonic() + 20.0,
        )
        # The exact fixed-end protocol for both the original excerpt
        # path and the opener's own distinct fresh authorization: two
        # captures, the authorization's fresh selected reread and the
        # release recheck's reread for each, two genuine
        # sources:read-only matches.
        assert counts == {
            "capture": 2,
            "read_selection": 4,
            "admit": 2,
            "match": 2,
            "match_operations": [("sources:read",), ("sources:read",)],
        }
        # Two explicit verified original reads at the exact declared
        # size: the excerpt path's and the opener's, both of the exact
        # revision.
        size = len(w["raw"])
        assert [(rid, mb) for rid, mb in reads if mb == size] == [
            (da["revision"].revision_id, size),
            (da["revision"].revision_id, size),
        ]
        # The literal original bytes at the multi-codepoint character
        # offsets of the retained row's validated native fragment: a
        # verbatim substring of the original file bytes, distinct from
        # the enriched render stored on the same row.
        expected = da["block"].text[excerpt.start:excerpt.end].encode("utf-8")
        assert any(ord(ch) > 127 for ch in expected.decode("utf-8"))
        assert result.span_bytes == expected
        assert result.span_bytes in w["raw"]
        source = catalog.load_retained_enriched_catalog(
            owner_a, w["store"], w["derived"], str(root_a)
        )
        row = source.rows[da["ordinal"]]
        assert row.rendered_bytes != result.span_bytes
        # The released span binds field-for-field to the same
        # validated selector over the actual held snapshot.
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
            excerpt.start,
            excerpt.end,
            len(da["block"].text),
            da["block"].anchor,
        )
        assert result.character_count == excerpt.end - excerpt.start
        assert result.extraction_id == da["extraction_id"]
        assert (
            result.text_sha256 == _digest(expected)
            and result.scope_sha256 == da["scope_sha256"]
            and result.scope_sha256 == _digest(row.scope_bytes)
            and result.scope_digest == _policy_scope_digest(da["scope"])
            and result.source_sha256 == _digest(w["raw"])
        )
        assert (
            result.authorization_status,
            result.qualification,
        ) == ("SUPPLIED_POLICY_MATCH_ONLY", "NOT_QUALIFIED")
        # The released answer carries the exact stored selector object
        # and the exact original evidence object of the approved pack.
        assert answer.citations[0].association.selector is (
            pack._registry.pack.selectors[0]
        )
        assert answer.citations[0].evidence is excerpt
        # The held pin and the durable evidence are unchanged.
        assert owner_a.state == "ACTIVE"
        assert owner_a.check() == held_a
        assert da["handle"][5].count("/v1/responses") == pre_counts
        assert {
            str(w["store"].root): _tree(w["store"].root),
            str(w["derived_root"]): _tree(w["derived_root"]),
        } == pre_trees
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_answer_citation_source_refusals_before_source_work(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    da, db = w["worlds"]
    reached = _forbidden_session(monkeypatch)

    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
    )
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    reads = _read_trace(w, monkeypatch)
    try:
        fragment = da["fragment"]
        # Every construction first (three actual exposures, each one
        # genuine full policy cycle), so the baseline below is final:
        # every refusal must leave the reader and the verified-read
        # trace untouched.
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        # The two-span pack's second allocation: the same retained row,
        # the whole native fragment span.
        excerpt2 = _excerpt(
            w, root_a, da, final_a, owner_a, reader,
            SUPPLIED, time.monotonic() + 20.0,
            start=fragment.start, end_char=fragment.end,
        )
        # A different pack instance over its own original evidence
        # objects.
        excerpt_b = _excerpt(w, root_a, da, final_a, owner_a, reader,
                             SUPPLIED, time.monotonic() + 20.0)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID
        )
        pack2 = ecp.build_evidence_citation_pack(
            (excerpt, excerpt2), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID
        )
        # A wrong request: bound to a different request over the very
        # same approved excerpt objects.
        pack_alt = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID_ALT
        )
        # A different pack: the same established request and
        # content-identical selectors from the different pack instance
        # over its own original evidence objects.
        pack_b = ecp.build_evidence_citation_pack(
            (excerpt_b,), excerpt_b.snapshot_id, excerpt_b.catalog_id,
            REQUEST_ID
        )
        assert pack_b.pack_id == pack.pack_id
        assert pack_b is not pack and excerpt_b is not excerpt
        # A same-request reconstructed pack over the exact same
        # excerpt objects: content-identical, a matching structural
        # association, but a distinct registry stored selector
        # object.
        pack_c = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID
        )
        assert pack_c.pack_id == pack.pack_id
        assert pack_c is not pack
        assert pack_c._registry.pack.selectors[0] is not (
            pack._registry.pack.selectors[0]
        )
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        # A released citation list that is a bounded list, not the
        # exact bounded tuple, containing the actual approved entry.
        answer_list = gen.EvidenceAnswer(
            "caf\u00e9", [answer.citations[0]]
        )
        # A detached association: E2's exact association bound to
        # E1's original evidence record.
        detached = pack2.validate_returned(
            REQUEST_ID, pack2.pack_id, ("E2",)
        )[0]
        answer_detached = gen.EvidenceAnswer(
            "caf\u00e9",
            (ecp.VerifiedCitation(detached.association, excerpt),),
        )

        def call(*, answer_=answer, pack_=pack, request_id=REQUEST_ID,
                 cid="E1"):
            return lambda: pcs.open_answer_citation_source(
                answer_, pack_, request_id, cid,
                w["store"], w["derived"], str(root_a), owner_a, reader,
                SUPPLIED, end=time.monotonic() + 20.0,
            )

        baseline = dict(counts)
        before_reads = len(reads)
        # A wrong request over the very same approved excerpt objects
        # refuses at the established request binding.
        _refuse(call(pack_=pack_alt), counts, baseline)
        # A different pack refuses at the answer membership: the
        # stored selector object and the evidence object differ.
        _refuse(call(pack_=pack_b), counts, baseline)
        # The same-request reconstructed pack over the exact same
        # excerpt objects refuses at the stored selector object
        # binding: the matching structural association is not enough.
        _refuse(call(pack_=pack_c), counts, baseline)
        # An allocated ID the released answer does not carry refuses
        # at the answer membership.
        _refuse(call(pack_=pack2, cid="E2"), counts, baseline)
        # A detached association refuses at the answer membership.
        _refuse(call(answer_=answer_detached, pack_=pack2), counts, baseline)
        # A released citation list that is not the exact bounded
        # tuple, even containing the actual approved entry, refuses
        # before any source or policy work.
        _refuse(call(answer_=answer_list), counts, baseline)
        # Unknown or unallocated IDs refuse at the registry
        # validation.
        for cid in ("E0", "E99", "e1", ""):
            _refuse(call(cid=cid), counts, baseline)
        # A released answer without the exact released citation list
        # refuses before any source or current-policy entry.
        _refuse(
            call(answer_=gen.EvidenceAnswer("caf\u00e9", object())),
            counts,
            baseline,
        )
        # No source or current-policy entry: zero reader effects and
        # no verified read across every refusal.
        assert counts == baseline
        assert reads == reads[:before_reads]
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_answer_citation_source_newer_only_policy_refuses_old_revision(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    da, db = w["worlds"]
    reached = _forbidden_session(monkeypatch)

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
    try:
        # The released citation of the previously returned (older)
        # revision, over the actual retained source pin and the
        # trusted fixture policy.
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID
        )
        answer = _released_answer(pack, ("E1",), REQUEST_ID)

        # Fresh policy permitting only the identical-content
        # replacement: the two revisions share the one verified blob,
        # but the current admission carries only the newer
        # revision/scope pair.
        _, _, new_reader, new_counts = _install_policy_world(
            tmp_path, monkeypatch, "policy-newer-only",
            versions=("1", "2"),
            documents=_documents(w["worlds"], (1,)),
        )
        before = len(reads)
        _refuse(
            lambda: pcs.open_answer_citation_source(
                answer, pack, REQUEST_ID, "E1",
                w["store"], w["derived"], str(root_a), owner_a,
                new_reader, SUPPLIED, end=time.monotonic() + 20.0,
            ),
            new_counts,
            _after_cycle(new_counts),
        )
        # The genuine full authorization cycle of the fresh request
        # ran, but the exact older pair is absent from the current
        # admission: no verified read, no pin effect and no bytes
        # released.
        assert reads == reads[:before]
        assert owner_a.state == "ACTIVE"
        # The identical-content replacement remains independently
        # openable through the same entry under the same fresh policy,
        # from its own verified released association.
        excerpt_b = _excerpt(w, root_b, db, final_b, owner_b, new_reader,
                             SUPPLIED, time.monotonic() + 20.0)
        pack_b = ecp.build_evidence_citation_pack(
            (excerpt_b,), excerpt_b.snapshot_id, excerpt_b.catalog_id,
            REQUEST_ID
        )
        answer_b = _released_answer(pack_b, ("E1",), REQUEST_ID)
        result = pcs.open_answer_citation_source(
            answer_b, pack_b, REQUEST_ID, "E1",
            w["store"], w["derived"], str(root_b), owner_b, new_reader,
            SUPPLIED, end=time.monotonic() + 20.0,
        )
        expected_b = db["block"].text[
            db["fragment"].start:db["fragment"].start + SPAN_CHARS
        ].encode("utf-8")
        assert result.span_bytes == expected_b
        assert result.revision_id == db["revision"].revision_id
        assert result.snapshot_id == final_b
    finally:
        assert not reached
        owner_a.close()
        owner_b.close()


def test_answer_citation_source_non_exception_propagates_by_identity(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    (da,) = w["worlds"][:1]
    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
    )
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    try:
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID
        )
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        marker = KeyboardInterrupt()

        def interrupt(**kwargs):
            raise marker

        monkeypatch.setattr(reader, "capture", interrupt)
        with pytest.raises(KeyboardInterrupt) as excinfo:
            pcs.open_answer_citation_source(
                answer, pack, REQUEST_ID, "E1",
                w["store"], w["derived"], str(root_a), owner_a, reader,
                SUPPLIED, end=time.monotonic() + 20.0,
            )
        assert excinfo.value is marker
        assert owner_a.state == "ACTIVE"
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_answer_citation_source_malformed_shapes_refuse_before_any_phase(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    # One actual staged world and one actual released answer over it:
    # the shape refusals are proven before any phase with every other
    # argument in a valid shape and zero reader effects.
    w = cited_world
    (da,) = w["worlds"][:1]
    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
    )
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    try:
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID
        )
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        baseline = dict(counts)
        now = time.monotonic()

        def raw(**overrides):
            kwargs = dict(
                answer=answer,
                pack=pack,
                request_id=REQUEST_ID,
                citation_id="E1",
                originals=w["store"],
                derived=w["derived"],
                store_root=str(root_a),
                owner=owner_a,
                reader=reader,
                supplied=SUPPLIED,
                end=now + 20.0,
            )
            kwargs.update(overrides)
            return kwargs

        # Bad ends: exact type, finiteness and the remaining budget
        # within the existing whole-request ceiling.
        for end in (20, "20.0", None, True, float("nan"), float("inf"),
                    float("-inf"), now - 1.0, 20.0, now + 30.5):
            _refuse(lambda end=end:
                    pcs.open_answer_citation_source(**raw(end=end)),
                    counts, baseline)
        # Wrong answer, pack, request, citation, store, derived, root,
        # owner, reader or supplied wire token shapes, each with every
        # other argument in a valid shape.
        for override in (
            {"answer": object()},
            {"pack": object()},
            {"request_id": 5},
            {"request_id": None},
            {"citation_id": 5},
            {"citation_id": None},
            {"originals": object()},
            {"derived": object()},
            {"store_root": 5},
            {"owner": object()},
            {"reader": object()},
        ):
            _refuse(lambda override=override:
                    pcs.open_answer_citation_source(**raw(**override)),
                    counts, baseline)
        for supplied in (
            SUPPLIED.decode("ascii"),
            None,
            b"",
            b"x" * (p.MAX_ADMISSION_BYTES + 1),
        ):
            _refuse(lambda supplied=supplied:
                    pcs.open_answer_citation_source(**raw(supplied=supplied)),
                    counts, baseline)
        # Zero reader effects across every shape refusal.
        assert counts == baseline
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"
