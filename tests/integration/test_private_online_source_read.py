"""Bounded fresh-authority source span read witnesses (objective 014,
PAR-014-SOURCE-SPAN-READ-A).

The private bounded source span read
(``private_online_source_read.read_source_span``) composes the
reviewed bounded revision/span address lookup with the existing 013
fresh cited-original reopen over one exact operator-supplied active
enriched pin under one already fixed original monotonic end.  The
focused witness reuses the reviewed retained source test setup of
``test_private_citation_source`` directly (the actual staged enriched
worlds over the shared verified blob, the actual retained source
pin, the trusted fixture policy and the reader counting) and adds
only the original excerpt/citation pack path of
``test_private_answer_citation_source`` and the bounded address
registry of ``test_private_online_source_address`` over it: the
exact authorized old address opens only its original retained span -
the literal native block text slice at the retained row's validated
native fragment offsets, bound field-for-field to the exact
validated selector over the actual held snapshot, with the exact
full-size verified read of the declared older revision and one
genuine full fresh sources:read cycle; the denied exact old revision
cannot use a currently allowed same-content newer revision - its
address refuses after its genuine full authorization cycle with no
verified read and no bytes, while the identical-content replacement
opens through the same fresh entry under the same fresh policy from
its own verified released association and address; unknown or
malformed address pairs perform no current policy or source-store
read; an address read against a pin holding a different actual
snapshot, and a genuine retained synthetic registration naming a
different canonical retained catalog, both release no bytes; the
exact end crossing at the 1 ms floor and a wrong configured root
stay payload-free with zero reader effects, a bounded synthetic clock
crossing after a genuine completed opener result refuses the late
success in the adapter itself with no usable bytes, and a
non-Exception interruption propagates by identity through the
adapter.  All synthetic and offline: the owned 127.0.0.1 loopback,
the cached synthetic native fixture and the existing retained
original test setup are the only execution; no canonical, live,
supplied-policy or service resource is touched and no production hook
is added.  Baseline NOT_RUN. DHA NONE.
"""

import dataclasses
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
    _stage,
    cited_world,  # noqa: F401
    v2,
)
from test_private_answer_citation_source import (  # noqa: E402
    _excerpt,
    _released_answer,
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
    private_online_source_address as osa,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_read as psr,
)

REQUEST_ID = "request-014-source-span-read"


def _cycles(n):
    # The genuine full view cycle of one fresh original source
    # authorization: one capture, the authorization's fresh selected
    # reread and the release recheck's reread, one genuine
    # sources:read-only match.
    return {
        "capture": n,
        "read_selection": 2 * n,
        "admit": n,
        "match": n,
        "match_operations": [("sources:read",)] * n,
    }


def _registered(result, count):
    assert type(result) is osa.SourceAddressRegistration
    assert result.kind == osa.KIND_REGISTERED
    assert len(result.bindings) == count
    return result


def _refused(result):
    # One fixed content-free refusal of the bounded source span
    # read: no source bytes and no partial result.
    assert type(result) is psr.SourceSpanRefused
    assert result.kind == psr.KIND_REFUSED
    assert result.reason == psr.REASON_REFUSED
    assert dataclasses.asdict(result) == {
        "kind": psr.KIND_REFUSED, "reason": psr.REASON_REFUSED}
    return result


def test_trusted_released_address_reads_exact_retained_span(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    da, db = w["worlds"]
    reached = _forbidden_session(monkeypatch)
    pre_counts = da["handle"][5].count("/v1/responses")

    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy", versions=("1", "2"),
        documents=_documents(w["worlds"], (0, 1)),
    )
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    try:
        # One actual approved retained excerpt (one genuine full
        # policy cycle), the exact trusted approved pack over it
        # under the established request identity, and the typed
        # answer from the exact validated proposal result.
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        assert counts == _cycles(1)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID)
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        owner = osa.SourceAddressOwner(1)
        binding = _registered(
            osa.register_answer_citations(
                owner, answer, pack, REQUEST_ID, ("E1",)), 1
        ).bindings[0]
        selector = pack._registry.pack.selectors[0]
        assert binding.selector is selector
        assert binding.span_id == citation_registry.span_id(selector)
        assert binding.revision_id == da["revision"].revision_id
        assert binding.snapshot_id == excerpt.snapshot_id
        assert binding.catalog_id == excerpt.catalog_id
        assert counts == _cycles(1)
        # The exact authorized old address: only its original
        # retained span, through the same fresh authority the direct
        # opener carries.
        reads = _read_trace(w, monkeypatch)
        size = len(w["raw"])
        span = psr.read_source_span(
            owner, binding.revision_id, binding.span_id,
            w["store"], w["derived"], str(root_a), owner_a, reader,
            SUPPLIED, end=time.monotonic() + 20.0)
        assert type(span) is pcs.CitedOriginalSpan
        # The composed opener's exact fixed-end protocol, once more:
        # one capture, the authorization's fresh selected reread and
        # the release recheck's reread, one genuine sources:read-only
        # match.
        assert counts == _cycles(2)
        # The one explicit verified original read: the exact-size
        # read of the declared older revision.
        assert [(rid, mb) for rid, mb in reads if mb == size] == [
            (da["revision"].revision_id, size)
        ]
        # The literal original bytes at the multi-codepoint
        # character offsets of the retained row's validated native
        # fragment.
        expected = da["block"].text[selector.start:selector.end]
        expected = expected.encode("utf-8")
        assert any(ord(ch) > 127 for ch in expected.decode("utf-8"))
        assert span.span_bytes == expected
        assert span.span_bytes in w["raw"]
        # The released span binds field-for-field to the same
        # validated selector over the actual held snapshot.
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
        assert span.extraction_id == da["extraction_id"]
        assert (
            span.text_sha256 == _digest(expected)
            and span.scope_sha256 == da["scope_sha256"]
            and span.scope_digest == _policy_scope_digest(da["scope"])
            and span.source_sha256 == _digest(w["raw"])
        )
        assert (
            span.authorization_status,
            span.qualification,
        ) == ("SUPPLIED_POLICY_MATCH_ONLY", "NOT_QUALIFIED")
        # The held pin and the durable evidence are unchanged.
        assert owner_a.state == "ACTIVE"
        assert da["handle"][5].count("/v1/responses") == pre_counts
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_denied_exact_old_revision_cannot_use_allowed_newer(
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
        # revision, registered under the trusted fixture policy.
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID)
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        owner = osa.SourceAddressOwner(1)
        binding = _registered(
            osa.register_answer_citations(
                owner, answer, pack, REQUEST_ID, ("E1",)), 1
        ).bindings[0]
        # Fresh policy permitting only the identical-content
        # replacement: the two revisions share the one verified
        # blob, but the current admission carries only the newer
        # revision/scope pair.
        _, _, new_reader, new_counts = _install_policy_world(
            tmp_path, monkeypatch, "policy-newer-only",
            versions=("1", "2"),
            documents=_documents(w["worlds"], (1,)),
        )
        before = len(reads)
        expected = _after_cycle(new_counts)
        _refused(psr.read_source_span(
            owner, binding.revision_id, binding.span_id,
            w["store"], w["derived"], str(root_a), owner_a,
            new_reader, SUPPLIED, end=time.monotonic() + 20.0))
        # The genuine full authorization cycle of the fresh request
        # ran, but the exact older pair is absent from the current
        # admission: no verified read, no pin effect and no bytes
        # released.
        assert new_counts == expected
        assert reads == reads[:before]
        assert owner_a.state == "ACTIVE"
        # The identical-content replacement opens through the same
        # fresh entry under the same fresh policy, from its own
        # verified released association and its own address.
        excerpt_b = _excerpt(w, root_b, db, final_b, owner_b, new_reader,
                             SUPPLIED, time.monotonic() + 20.0)
        pack_b = ecp.build_evidence_citation_pack(
            (excerpt_b,), excerpt_b.snapshot_id, excerpt_b.catalog_id,
            REQUEST_ID)
        answer_b = _released_answer(pack_b, ("E1",), REQUEST_ID)
        owner_b_addr = osa.SourceAddressOwner(1)
        binding_b = _registered(
            osa.register_answer_citations(
                owner_b_addr, answer_b, pack_b, REQUEST_ID, ("E1",)), 1
        ).bindings[0]
        span = psr.read_source_span(
            owner_b_addr, binding_b.revision_id, binding_b.span_id,
            w["store"], w["derived"], str(root_b), owner_b,
            new_reader, SUPPLIED, end=time.monotonic() + 20.0)
        expected_b = db["block"].text[
            db["fragment"].start:db["fragment"].start + SPAN_CHARS
        ].encode("utf-8")
        assert type(span) is pcs.CitedOriginalSpan
        assert span.span_bytes == expected_b
        assert span.revision_id == db["revision"].revision_id
        assert span.snapshot_id == final_b
        # The fresh reader's exact protocol: the refused read's one
        # authorization reread plus the replacement excerpt and read
        # genuine full cycles (two selected rereads each).
        assert new_counts == {
            "capture": 3,
            "read_selection": 5,
            "admit": 3,
            "match": 3,
            "match_operations": [("sources:read",)] * 3,
        }
    finally:
        assert not reached
        owner_a.close()
        owner_b.close()


def test_unknown_or_malformed_address_has_no_reader_work(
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
    try:
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        assert counts == _cycles(1)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID)
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        owner = osa.SourceAddressOwner(2)
        binding = _registered(
            osa.register_answer_citations(
                owner, answer, pack, REQUEST_ID, ("E1",)), 1
        ).bindings[0]
        reads = _read_trace(w, monkeypatch)
        base = dict(counts)
        # The other revision with the same derived span ID: an
        # unknown well-formed pair.
        _refused(psr.read_source_span(
            owner, db["revision"].revision_id, binding.span_id,
            w["store"], w["derived"], str(root_a), owner_a, reader,
            SUPPLIED, end=time.monotonic() + 20.0))
        # Malformed pair shapes: one stable content-free miss inside
        # the same fixed refusal.
        for revision, span_id in (
            ("sha256:0", binding.span_id),
            ("sha256:" + "0" * 63, binding.span_id),
            (binding.revision_id, "0" * 63),
            (binding.revision_id, "sha256:" + "0" * 64),
        ):
            _refused(psr.read_source_span(
                owner, revision, span_id, w["store"], w["derived"],
                str(root_a), owner_a, reader, SUPPLIED,
                end=time.monotonic() + 20.0))
        # No current policy or source-store read for any of them.
        assert counts == base
        assert reads == []
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_held_snapshot_mismatch_releases_no_bytes(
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
    size = len(w["raw"])
    try:
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID)
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        owner = osa.SourceAddressOwner(1)
        binding = _registered(
            osa.register_answer_citations(
                owner, answer, pack, REQUEST_ID, ("E1",)), 1
        ).bindings[0]
        assert binding.selector.snapshot_id == final_a
        # The same registered address read against the pin holding
        # the other actual snapshot: the selector's held snapshot is
        # not the pin's captured snapshot.
        before = len(reads)
        expected = _after_cycle(counts)
        _refused(psr.read_source_span(
            owner, binding.revision_id, binding.span_id,
            w["store"], w["derived"], str(root_b), owner_b, reader,
            SUPPLIED, end=time.monotonic() + 20.0))
        # The genuine full authorization cycle of the fresh request
        # ran, but the selector's held snapshot is not the pin's
        # captured snapshot: no verified read at the declared size
        # and no bytes released.
        assert counts == expected
        assert not any(mb == size for _, mb in reads[before:])
        assert owner_a.state == "ACTIVE"
        assert owner_b.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        owner_b.close()


def test_retained_catalog_mismatch_releases_no_bytes(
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
    size = len(w["raw"])
    try:
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID)
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        owner = osa.SourceAddressOwner(2)
        binding = _registered(
            osa.register_answer_citations(
                owner, answer, pack, REQUEST_ID, ("E1",)), 1
        ).bindings[0]
        # A genuine retained synthetic registration over the exact
        # same validated span naming a different canonical retained
        # catalog.
        other_catalog = "sha256:" + "f" * 64
        assert other_catalog != binding.catalog_id
        synthetic = dataclasses.replace(excerpt, catalog_id=other_catalog)
        pack_s = ecp.build_evidence_citation_pack(
            (synthetic,), synthetic.snapshot_id, synthetic.catalog_id,
            REQUEST_ID)
        answer_s = _released_answer(pack_s, ("E1",), REQUEST_ID)
        owner_s = osa.SourceAddressOwner(1)
        binding_s = _registered(
            osa.register_answer_citations(
                owner_s, answer_s, pack_s, REQUEST_ID, ("E1",)), 1
        ).bindings[0]
        assert binding_s.catalog_id == other_catalog
        assert binding_s.selector == binding.selector
        before = len(reads)
        expected = _after_cycle(counts)
        _refused(psr.read_source_span(
            owner_s, binding_s.revision_id, binding_s.span_id,
            w["store"], w["derived"], str(root_a), owner_a, reader,
            SUPPLIED, end=time.monotonic() + 20.0))
        # The genuine full cycle and the retained catalog load ran,
        # but the bound catalog identity is not the held snapshot's
        # actual retained catalog: no verified read at the declared
        # size and no bytes released.
        assert counts == expected
        assert not any(mb == size for _, mb in reads[before:])
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_exact_end_crossing_and_typed_refusal_stay_payload_free(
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
    try:
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID)
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        owner = osa.SourceAddressOwner(1)
        binding = _registered(
            osa.register_answer_citations(
                owner, answer, pack, REQUEST_ID, ("E1",)), 1
        ).bindings[0]
        reads = _read_trace(w, monkeypatch)
        base = dict(counts)
        # The 1 ms floor at the first reader call bound: a sub-floor
        # end with every other shape admitted refuses with zero
        # reader effects.
        _refused(psr.read_source_span(
            owner, binding.revision_id, binding.span_id,
            w["store"], w["derived"], str(root_a), owner_a, reader,
            SUPPLIED, end=time.monotonic() + 0.0005))
        # A root different from the held pin's configured root
        # refuses before any phase, with zero reader effects.
        _refused(psr.read_source_span(
            owner, binding.revision_id, binding.span_id,
            w["store"], w["derived"], str(root_a) + "x", owner_a,
            reader, SUPPLIED, end=time.monotonic() + 20.0))
        assert counts == base
        assert reads == []
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_terminal_end_crossing_stays_payload_free(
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
    size = len(w["raw"])
    try:
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        assert counts == _cycles(1)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID)
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        owner = osa.SourceAddressOwner(1)
        binding = _registered(
            osa.register_answer_citations(
                owner, answer, pack, REQUEST_ID, ("E1",)), 1
        ).bindings[0]
        # The trace covers only the adapter's own read.
        reads = _read_trace(w, monkeypatch)
        # The clock advances only after the genuine completed opener
        # result returns, so the adapter's own terminal observation
        # is what crosses the fixed end: the late success releases no
        # usable bytes.
        real_monotonic = time.monotonic
        state = {"clamp": None}

        def clamped_monotonic():
            now = real_monotonic()
            clamp = state["clamp"]
            return max(now, clamp) if clamp is not None else now

        witness_end = real_monotonic() + 20.0
        real_open = pcs.open_cited_original_source

        def open_then_cross(*args, **kwargs):
            # The clock advances only after the genuine completed
            # opener result returns.
            result = real_open(*args, **kwargs)
            state["clamp"] = witness_end
            return result

        monkeypatch.setattr(time, "monotonic", clamped_monotonic)
        monkeypatch.setattr(pcs, "open_cited_original_source",
                            open_then_cross)
        result = psr.read_source_span(
            owner, binding.revision_id, binding.span_id,
            w["store"], w["derived"], str(root_a), owner_a, reader,
            SUPPLIED, end=witness_end)
        _refused(result)
        # The genuine completed opener cycle ran to release (one full
        # cycle over the excerpt's), and the exact declared read
        # happened, but the late success released no usable bytes.
        assert counts == _cycles(2)
        assert [(rid, mb) for rid, mb in reads if mb == size] == [
            (da["revision"].revision_id, size)
        ]
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_non_exception_interruption_propagates_by_identity(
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
            REQUEST_ID)
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        owner = osa.SourceAddressOwner(1)
        binding = _registered(
            osa.register_answer_citations(
                owner, answer, pack, REQUEST_ID, ("E1",)), 1
        ).bindings[0]
        marker = KeyboardInterrupt()

        def interrupt(**kwargs):
            raise marker

        monkeypatch.setattr(reader, "capture", interrupt)
        with pytest.raises(KeyboardInterrupt) as excinfo:
            psr.read_source_span(
                owner, binding.revision_id, binding.span_id,
                w["store"], w["derived"], str(root_a), owner_a,
                reader, SUPPLIED, end=time.monotonic() + 20.0)
        assert excinfo.value is marker
        assert owner_a.state == "ACTIVE"
    finally:
        owner_a.close()
        assert owner_a.state == "CLOSED"
