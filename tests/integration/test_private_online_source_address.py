"""Bounded server-owned source span address registry witnesses
(objective 014, PAR-014-SOURCE-SPAN-ADDRESS-A).

The private bounded handoff
(``private_online_source_address``) registers the released normal
answer's verified citations as exact server-owned source addresses:
one stored address per bounded pair of the selected original revision
and the existing derived span ID, valued by the exact validated
original selector, the associated approved chunk and representation
identifiers and the required immutable retained context of the
approved pack, and reads the exact complete registration back by the
bounded pair.  The focused witness reuses the reviewed retained
source test setup of ``test_private_citation_source`` directly (the
actual staged enriched worlds over the shared verified blob, the
actual retained source pin, the trusted fixture policy and the reader
counting) and adds only the original excerpt/citation pack path of
``test_private_answer_citation_source`` and the bounded address
registry over it: the trusted released citation registers and reads
back the exact complete registration; a different pack, a different
request, a same-request reconstructed stored selector object, an
allocated ID the released answer does not carry, an unknown or
unallocated ID, a detached association, a released citation list that
is not the exact bounded tuple and a malformed bounded citation shape
all refuse before any registration with zero reader effects; an exact
same-binding retry is idempotent and consumes no further slot, a
one-over capacity and a two-new-address batch over one slot refuse
without partial registration, and an address proposed by an
overlapping already approved row - a synthetic owned record over the
exact same validated span - refuses at the established address
without overwriting the exact binding; concurrent observed
registrations and reads over the explicitly constructed runtime
owner produce consistent results, and an unknown or malformed pair
returns one stable content-free miss.  Negative fixtures are
synthetic owned records; the positive records come from the
established citation validation over the actual retained source.
All synthetic and offline: the owned 127.0.0.1 loopback, the cached
synthetic native fixture and the existing retained original test
setup are the only execution; no canonical, live, supplied-policy or
service resource is touched and no production hook is added.
Baseline NOT_RUN. DHA NONE.
"""

import dataclasses
import threading
import time
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_private_citation_source import (  # noqa: E402
    SUPPLIED,
    _acquire,
    _documents,
    _forbidden_session,
    _install_policy_world,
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
    private_evidence_generation as gen,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_address as osa,
)

REQUEST_ID = "request-014-source-span-address"
REQUEST_ID_ALT = "request-014-source-span-address-alt"


def _cycles(n):
    # The genuine full view cycle of one fresh original excerpt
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


def _stage_a(w, tmp_path, monkeypatch):
    # The actual staged enriched world a over the locked synthetic
    # setup, the trusted fixture policy world over both revisions and
    # the actual retained source pin.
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
    return reached, root_a, final_a, root, payload, reader, counts, owner_a


def _stage_b(w, tmp_path, monkeypatch):
    # The actual staged enriched world b (the permitted newer revision
    # over the identical bytes) under its own retained source pin: a
    # different revision, so a different address.
    da, db = w["worlds"]
    root_b = tmp_path / "enriched-root-b"
    root_b.mkdir(mode=0o700)
    final_b = _stage(db, root_b)
    owner_b = _acquire(db, root_b, final_b, [v2.POLICY])
    return root_b, final_b, owner_b


def _registered(result, count):
    assert type(result) is osa.SourceAddressRegistration
    assert result.kind == osa.KIND_REGISTERED
    assert len(result.bindings) == count
    return result


def _refused(result, reason):
    # One fixed content-free refusal of the bounded address
    # registry: no partial registration or replacement.
    assert type(result) is osa.SourceAddressRefused
    assert result.kind == osa.KIND_REFUSED
    assert result.reason == reason
    return result


def _miss(result):
    # One stable content-free miss: the closed kind only.
    assert type(result) is osa.SourceAddressMiss
    assert result.kind == osa.KIND_MISS
    assert dataclasses.asdict(result) == {"kind": osa.KIND_MISS}
    return result


def _const_clock(value):
    # One fixed monotonic reading, well within any positive end.
    def now():
        return value
    return now


def _seq_clock(values):
    # A bounded sequence of monotonic readings: each call returns the
    # next value and clamps to the last once exhausted, so a fixed
    # number of readings is deterministic.
    state = {"i": 0}

    def now():
        i = state["i"]
        state["i"] = min(i + 1, len(values) - 1)
        return values[i]
    return now


def _seq_clock_stop(values):
    # A bounded sequence of monotonic readings that raises the
    # fixed interruption object at the exact reading whose value is
    # that interruption, so the final clock observation itself is
    # interruptible deterministically.
    state = {"i": 0}

    def now():
        i = state["i"]
        state["i"] = min(i + 1, len(values) - 1)
        value = values[i]
        if isinstance(value, BaseException):
            raise value
        return value
    return now


class _faulty_entries(dict):
    # A bounded write fault over a copy of the owner's entry mapping:
    # the prior entries are preserved byte for byte while the exact
    # candidate key faults on its store and every other key stores, so
    # the bounded second-write fault after the first candidate insert
    # is observable and the rollback is measurable.

    def __init__(self, fault_key, initial=()):
        super().__init__(initial)
        self.fault_key = fault_key
        self.faulted = False

    def __setitem__(self, key, value):
        if key == self.fault_key:
            self.faulted = True
            raise RuntimeError("bounded write fault")
        super().__setitem__(key, value)


class _interrupted_entries(dict):
    # A synthetic non-Exception interruption over a copy of the
    # owner's entry mapping: the exact candidate key stores first
    # and then raises the fixed interruption, so the assignment
    # completes just before the interruption and the rollback must
    # remove the key by presence.

    def __init__(self, fault_key, stop, initial=()):
        super().__init__(initial)
        self.fault_key = fault_key
        self.stop = stop

    def __setitem__(self, key, value):
        super().__setitem__(key, value)
        if key == self.fault_key:
            raise self.stop


def test_trusted_released_citation_registers_and_reads_back(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    da, db = w["worlds"]
    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch)
    )
    try:
        # One actual approved retained excerpt (one genuine full
        # policy cycle), the exact trusted approved pack over it under
        # the established request identity, and the typed answer from
        # the exact validated proposal result.
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        assert counts == _cycles(1)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID)
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        selector = pack._registry.pack.selectors[0]
        assert answer.citations[0].association.selector is selector
        owner = osa.SourceAddressOwner(2)
        assert owner.capacity == 2
        assert owner.remaining == 2
        # The trusted released citation: the exact complete
        # registration, keyed only by the selected original revision
        # and the existing derived span ID.
        result = osa.register_answer_citations(
            owner, answer, pack, REQUEST_ID, ("E1",))
        binding = _registered(result, 1).bindings[0]
        assert binding.revision_id == da["revision"].revision_id
        assert binding.span_id == citation_registry.span_id(selector)
        assert binding.selector is selector
        assert binding.chunk_id == excerpt.chunk_id
        assert binding.representation_id == excerpt.representation_id
        assert binding.snapshot_id == excerpt.snapshot_id
        assert binding.catalog_id == excerpt.catalog_id
        assert owner.remaining == 1
        # The registration did no source or current-policy work.
        assert counts == _cycles(1)
        # The exact complete registration by the bounded pair.
        assert osa.read_source_address(
            owner, binding.revision_id, binding.span_id
        ) is binding
        # An unknown well-formed pair: one stable content-free miss.
        _miss(osa.read_source_address(
            owner, db["revision"].revision_id, binding.span_id))
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_join_refusals_different_pack_request_and_mismatched_selector(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    da, db = w["worlds"]
    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch)
    )
    try:
        fragment = da["fragment"]
        # Every construction first (three actual exposures, each one
        # genuine full policy cycle), so the refusal baseline below is
        # final: every refusal must leave the reader untouched.
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        # The two-span pack's second allocation: the same retained
        # row, the whole native fragment span.
        excerpt2 = _excerpt(
            w, root_a, da, final_a, owner_a, reader,
            SUPPLIED, time.monotonic() + 20.0,
            start=fragment.start, end_char=fragment.end,
        )
        # A different pack instance over its own original evidence
        # objects.
        excerpt_b = _excerpt(w, root_a, da, final_a, owner_a, reader,
                             SUPPLIED, time.monotonic() + 20.0)
        assert counts == _cycles(3)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID)
        pack2 = ecp.build_evidence_citation_pack(
            (excerpt, excerpt2), excerpt.snapshot_id,
            excerpt.catalog_id, REQUEST_ID)
        # A wrong request: bound to a different request over the very
        # same approved excerpt objects.
        pack_alt = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID_ALT)
        # A different pack: the same established request and
        # content-identical selectors from the different pack instance
        # over its own original evidence objects.
        pack_b = ecp.build_evidence_citation_pack(
            (excerpt_b,), excerpt_b.snapshot_id, excerpt_b.catalog_id,
            REQUEST_ID)
        assert pack_b.pack_id == pack.pack_id
        assert pack_b is not pack and excerpt_b is not excerpt
        # A same-request reconstructed pack over the exact same
        # excerpt objects: a matching structural association, but a
        # distinct registry stored selector object.
        pack_c = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID)
        assert pack_c.pack_id == pack.pack_id
        assert pack_c is not pack
        assert pack_c._registry.pack.selectors[0] is not (
            pack._registry.pack.selectors[0])
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        # A detached association: E2's exact association bound to
        # E1's original evidence record.
        detached = pack2.validate_returned(
            REQUEST_ID, pack2.pack_id, ("E2",))[0]
        answer_detached = gen.EvidenceAnswer(
            "caf\u00e9",
            (ecp.VerifiedCitation(detached.association, excerpt),),
        )
        # A released citation list that is a bounded list, not the
        # exact bounded tuple, containing the actual approved entry.
        answer_list = gen.EvidenceAnswer("caf\u00e9", [answer.citations[0]])
        owner = osa.SourceAddressOwner(4)
        sel = pack._registry.pack.selectors[0]
        span = citation_registry.span_id(sel)
        rev = da["revision"].revision_id

        def reg(*, answer_=answer, pack_=pack, request_id=REQUEST_ID,
                citation_ids=("E1",)):
            return osa.register_answer_citations(
                owner, answer_, pack_, request_id, citation_ids)

        # A wrong request over the very same approved excerpt objects.
        _refused(reg(pack_=pack_alt), osa.REASON_JOIN)
        # A request the trusted approved pack is not bound to.
        _refused(reg(request_id=REQUEST_ID_ALT), osa.REASON_JOIN)
        # A different pack: the stored selector and evidence objects
        # differ from the released association.
        _refused(reg(pack_=pack_b), osa.REASON_JOIN)
        # The same-request reconstructed pack: the matching structural
        # association is not the exact stored selector object.
        _refused(reg(pack_=pack_c), osa.REASON_JOIN)
        # An allocated ID the released answer does not carry.
        _refused(reg(pack_=pack2, citation_ids=("E2",)), osa.REASON_JOIN)
        # Unknown or unallocated IDs.
        for cid in ("E0", "E99", "e1", ""):
            _refused(reg(citation_ids=(cid,)), osa.REASON_JOIN)
        # A detached association.
        _refused(reg(answer_=answer_detached, pack_=pack2),
                 osa.REASON_JOIN)
        # A released citation list that is not the exact bounded
        # tuple, even containing the actual approved entry.
        _refused(reg(answer_=answer_list), osa.REASON_JOIN)
        # A released answer without the exact released citation tuple.
        _refused(
            reg(answer_=gen.EvidenceAnswer("caf\u00e9", object())),
            osa.REASON_JOIN,
        )
        # A malformed bounded citation shape.
        _refused(reg(citation_ids="E1"), osa.REASON_JOIN)
        _refused(reg(citation_ids=()), osa.REASON_JOIN)
        _refused(reg(citation_ids=("E1", 123)), osa.REASON_JOIN)
        _refused(reg(citation_ids=("E1",) * 17), osa.REASON_JOIN)
        # An owner that is not the explicitly constructed runtime
        # owner.
        _refused(
            osa.register_answer_citations(
                object(), answer, pack, REQUEST_ID, ("E1",)),
            osa.REASON_JOIN,
        )
        # No registration, no source or current-policy work.
        assert owner.remaining == 4
        assert counts == _cycles(3)
        _miss(osa.read_source_address(owner, rev, span))
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_idempotent_retry_and_overlapping_binding_control(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    da, db = w["worlds"]
    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch)
    )
    try:
        fragment = da["fragment"]
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        # The whole native fragment span: a different derived span ID,
        # a different address on the same owner.
        excerpt2 = _excerpt(
            w, root_a, da, final_a, owner_a, reader,
            SUPPLIED, time.monotonic() + 20.0,
            start=fragment.start, end_char=fragment.end,
        )
        assert counts == _cycles(2)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID)
        pack2 = ecp.build_evidence_citation_pack(
            (excerpt2,), excerpt2.snapshot_id, excerpt2.catalog_id,
            REQUEST_ID)
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        answer2 = _released_answer(pack2, ("E1",), REQUEST_ID)
        owner = osa.SourceAddressOwner(1)
        sel = pack._registry.pack.selectors[0]
        span = citation_registry.span_id(sel)
        rev = da["revision"].revision_id
        # The trusted released citation occupies the single slot.
        first = osa.register_answer_citations(
            owner, answer, pack, REQUEST_ID, ("E1",))
        binding = _registered(first, 1).bindings[0]
        assert binding.selector is sel
        assert binding.representation_id == excerpt.representation_id
        assert owner.remaining == 0
        # The exact same binding retry: idempotent, and it consumes no
        # further slot.
        again = osa.register_answer_citations(
            owner, answer, pack, REQUEST_ID, ("E1",))
        again_binding = _registered(again, 1).bindings[0]
        assert again_binding == binding
        assert again_binding.selector is sel
        assert owner.remaining == 0
        # A different real citation on the same owner: the capacity is
        # already spent, and the retry consumed nothing.
        _refused(
            osa.register_answer_citations(
                owner, answer2, pack2, REQUEST_ID, ("E1",)),
            osa.REASON_CAPACITY,
        )
        assert owner.remaining == 0
        # The overlapping binding control: a synthetic owned record
        # over the exact same validated span with a different approved
        # row proposes the same address and cannot overwrite the
        # established exact binding.
        synthetic = dataclasses.replace(
            excerpt, representation_id="f" * 64)
        pack_o = ecp.build_evidence_citation_pack(
            (synthetic,), synthetic.snapshot_id, synthetic.catalog_id,
            REQUEST_ID)
        answer_o = _released_answer(pack_o, ("E1",), REQUEST_ID)
        assert pack_o._registry.pack.selectors[0] == sel
        assert pack_o._registry.pack.selectors[0] is not sel
        _refused(
            osa.register_answer_citations(
                owner, answer_o, pack_o, REQUEST_ID, ("E1",)),
            osa.REASON_CONFLICT,
        )
        # The established exact binding remains, byte for byte.
        read = osa.read_source_address(owner, rev, span)
        assert read is binding
        assert read.representation_id == excerpt.representation_id
        assert counts == _cycles(2)
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_capacity_one_over_and_batch_atomicity(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    da, db = w["worlds"]
    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch)
    )
    root_b, final_b, owner_b = _stage_b(w, tmp_path, monkeypatch)
    try:
        fragment = da["fragment"]
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        excerpt2 = _excerpt(
            w, root_a, da, final_a, owner_a, reader,
            SUPPLIED, time.monotonic() + 20.0,
            start=fragment.start, end_char=fragment.end,
        )
        # The different retained revision: a different address.
        excerpt3 = _excerpt(w, root_b, db, final_b, owner_b, reader,
                            SUPPLIED, time.monotonic() + 20.0)
        assert counts == _cycles(3)
        pack2 = ecp.build_evidence_citation_pack(
            (excerpt, excerpt2), excerpt.snapshot_id,
            excerpt.catalog_id, REQUEST_ID)
        pack3 = ecp.build_evidence_citation_pack(
            (excerpt3,), excerpt3.snapshot_id, excerpt3.catalog_id,
            REQUEST_ID)
        answer2 = _released_answer(pack2, ("E1", "E2"), REQUEST_ID)
        answer3 = _released_answer(pack3, ("E1",), REQUEST_ID)
        sel1 = pack2._registry.pack.selectors[0]
        sel2 = pack2._registry.pack.selectors[1]
        sel3 = pack3._registry.pack.selectors[0]
        rev_a = da["revision"].revision_id
        rev_b = db["revision"].revision_id
        span1 = citation_registry.span_id(sel1)
        span2 = citation_registry.span_id(sel2)
        span3 = citation_registry.span_id(sel3)
        # A batch of two distinct addresses consumes both slots.
        owner2 = osa.SourceAddressOwner(2)
        full = osa.register_answer_citations(
            owner2, answer2, pack2, REQUEST_ID, ("E1", "E2"))
        bindings = _registered(full, 2).bindings
        assert bindings[0].selector is sel1
        assert bindings[1].selector is sel2
        assert owner2.remaining == 0
        # One over: a new address cannot take a spent slot.
        _refused(
            osa.register_answer_citations(
                owner2, answer3, pack3, REQUEST_ID, ("E1",)),
            osa.REASON_CAPACITY,
        )
        # No partial registration of the refused address; the accepted
        # batch remains intact.
        _miss(osa.read_source_address(owner2, rev_b, span3))
        assert osa.read_source_address(
            owner2, rev_a, span1).selector is sel1
        assert osa.read_source_address(
            owner2, rev_a, span2).selector is sel2
        # Batch atomicity: two new addresses against one slot.
        owner3 = osa.SourceAddressOwner(1)
        _refused(
            osa.register_answer_citations(
                owner3, answer2, pack2, REQUEST_ID, ("E1", "E2")),
            osa.REASON_CAPACITY,
        )
        assert owner3.remaining == 1
        _miss(osa.read_source_address(owner3, rev_a, span1))
        _miss(osa.read_source_address(owner3, rev_a, span2))
        assert counts == _cycles(3)
        assert owner_a.state == "ACTIVE"
        assert owner_b.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        owner_b.close()
        assert owner_a.state == "CLOSED"
        assert owner_b.state == "CLOSED"


def test_unknown_malformed_pair_and_concurrent_registration(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    da, db = w["worlds"]
    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch)
    )
    root_b, final_b, owner_b = _stage_b(w, tmp_path, monkeypatch)
    try:
        fragment = da["fragment"]
        fragment_b = db["fragment"]
        # Four actual distinct citations (each one genuine full
        # policy cycle) over the two retained revisions, all exposed
        # sequentially before the concurrent phase: the policy and
        # reader world is the shared setup, and the concurrency is
        # only over the pure in-memory registry.
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        excerpt2 = _excerpt(
            w, root_a, da, final_a, owner_a, reader,
            SUPPLIED, time.monotonic() + 20.0,
            start=fragment.start, end_char=fragment.end,
        )
        excerpt3 = _excerpt(w, root_b, db, final_b, owner_b, reader,
                            SUPPLIED, time.monotonic() + 20.0)
        excerpt4 = _excerpt(
            w, root_b, db, final_b, owner_b, reader,
            SUPPLIED, time.monotonic() + 20.0,
            start=fragment_b.start, end_char=fragment_b.end,
        )
        assert counts == _cycles(4)
        pack_da = ecp.build_evidence_citation_pack(
            (excerpt, excerpt2), excerpt.snapshot_id,
            excerpt.catalog_id, REQUEST_ID)
        pack_db = ecp.build_evidence_citation_pack(
            (excerpt3, excerpt4), excerpt3.snapshot_id,
            excerpt3.catalog_id, REQUEST_ID)
        answer_da = _released_answer(pack_da, ("E1", "E2"), REQUEST_ID)
        answer_db = _released_answer(pack_db, ("E1", "E2"), REQUEST_ID)
        # The synthetic owned record over the exact same validated
        # span as the first citation, with a different approved row.
        synthetic = dataclasses.replace(
            excerpt, representation_id="f" * 64)
        pack_o = ecp.build_evidence_citation_pack(
            (synthetic,), synthetic.snapshot_id, synthetic.catalog_id,
            REQUEST_ID)
        answer_o = _released_answer(pack_o, ("E1",), REQUEST_ID)
        rev_a = da["revision"].revision_id
        rev_b = db["revision"].revision_id
        sel1 = pack_da._registry.pack.selectors[0]
        sel2 = pack_da._registry.pack.selectors[1]
        sel3 = pack_db._registry.pack.selectors[0]
        sel4 = pack_db._registry.pack.selectors[1]
        span1 = citation_registry.span_id(sel1)
        span2 = citation_registry.span_id(sel2)
        span3 = citation_registry.span_id(sel3)
        span4 = citation_registry.span_id(sel4)
        owner = osa.SourceAddressOwner(4)
        # Establish the first address sequentially, so the overlap
        # control below races against the established exact binding.
        first = osa.register_answer_citations(
            owner, answer_da, pack_da, REQUEST_ID, ("E1",))
        established = _registered(first, 1).bindings[0]
        assert established.selector is sel1
        assert established.representation_id == excerpt.representation_id
        assert owner.remaining == 3
        assert osa.read_source_address(
            owner, rev_a, span1) is established
        stop = threading.Event()
        observations = []
        outcomes = []

        def read_loop():
            while not stop.is_set():
                observations.append(
                    osa.read_source_address(owner, rev_a, span1))
                time.sleep(0.0005)

        def gated(fn):
            def run():
                outcomes.append(fn())
            return run

        tasks = [
            lambda: osa.register_answer_citations(
                owner, answer_da, pack_da, REQUEST_ID, ("E2",)),
            lambda: osa.register_answer_citations(
                owner, answer_db, pack_db, REQUEST_ID, ("E1",)),
            lambda: osa.register_answer_citations(
                owner, answer_db, pack_db, REQUEST_ID, ("E2",)),
            lambda: osa.register_answer_citations(
                owner, answer_da, pack_da, REQUEST_ID, ("E1",)),
            lambda: osa.register_answer_citations(
                owner, answer_da, pack_da, REQUEST_ID, ("E1",)),
            lambda: osa.register_answer_citations(
                owner, answer_o, pack_o, REQUEST_ID, ("E1",)),
            lambda: osa.register_answer_citations(
                owner, answer_o, pack_o, REQUEST_ID, ("E1",)),
        ]
        reader_thread = threading.Thread(target=read_loop)
        threads = [threading.Thread(target=gated(t)) for t in tasks]
        reader_thread.start()
        for t in threads:
            t.start()
        # Keep the read window open across the concurrent writes.
        time.sleep(0.02)
        for t in threads:
            t.join()
        stop.set()
        reader_thread.join()
        # Three distinct new addresses plus the two exact same-binding
        # retries register; the two overlapping approved rows conflict
        # at the established address; nothing is refused for capacity.
        assert len(outcomes) == 7
        registrations = [o for o in outcomes
                         if type(o) is osa.SourceAddressRegistration]
        conflicts = [o for o in outcomes
                     if type(o) is osa.SourceAddressRefused]
        assert len(registrations) == 5
        assert len(conflicts) == 2
        assert all(o.reason == osa.REASON_CONFLICT for o in conflicts)
        # Every concurrently observed read is the established exact
        # binding: no torn state, no miss, no replacement.
        assert observations
        assert all(obs is established for obs in observations)
        # The four distinct addresses spend the full capacity.
        assert owner.remaining == 0
        expected = (
            (rev_a, span1, sel1, excerpt.chunk_id,
             excerpt.representation_id, excerpt.snapshot_id,
             excerpt.catalog_id),
            (rev_a, span2, sel2, excerpt2.chunk_id,
             excerpt2.representation_id, excerpt2.snapshot_id,
             excerpt2.catalog_id),
            (rev_b, span3, sel3, excerpt3.chunk_id,
             excerpt3.representation_id, excerpt3.snapshot_id,
             excerpt3.catalog_id),
            (rev_b, span4, sel4, excerpt4.chunk_id,
             excerpt4.representation_id, excerpt4.snapshot_id,
             excerpt4.catalog_id),
        )
        for (rev, span, sel, chunk, rep, snap, cat) in expected:
            read = osa.read_source_address(owner, rev, span)
            assert read.selector is sel
            assert (read.revision_id, read.span_id, read.chunk_id,
                    read.representation_id, read.snapshot_id,
                    read.catalog_id) == (rev, span, chunk, rep,
                                         snap, cat)
        # The overlap control never overwrote the established binding.
        assert osa.read_source_address(
            owner, rev_a, span1) is established
        # No source or current-policy work anywhere in the registry.
        assert counts == _cycles(4)
        # An unknown well-formed pair: a span ID bound to the other
        # revision is well formed but not registered.
        _miss(osa.read_source_address(owner, rev_a, span4))
        _miss(osa.read_source_address(owner, rev_b, span1))
        # A malformed bounded pair: one stable content-free miss.
        _miss(osa.read_source_address(owner, 123, span1))
        _miss(osa.read_source_address(owner, rev_a, 123))
        _miss(osa.read_source_address(owner, rev_a, ""))
        _miss(osa.read_source_address(owner, rev_a, "z" * 64))
        _miss(osa.read_source_address(owner, rev_a, "a" * 63))
        _miss(osa.read_source_address(
            owner, "sha256:" + "9" * 63, span1))
        # A read by a non-owner: one stable content-free miss.
        _miss(osa.read_source_address(object(), rev_a, span1))
        assert owner_a.state == "ACTIVE"
        assert owner_b.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        owner_b.close()
        assert owner_a.state == "CLOSED"
        assert owner_b.state == "CLOSED"


def test_malformed_row_and_detached_context_refuse_before_storage(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    da, db = w["worlds"]
    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch)
    )
    root_b, final_b, owner_b = _stage_b(w, tmp_path, monkeypatch)
    try:
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        assert counts == _cycles(1)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID)
        sel = pack._registry.pack.selectors[0]
        span = citation_registry.span_id(sel)
        rev = da["revision"].revision_id
        owner = osa.SourceAddressOwner(2)
        # A malformed approved row chunk field: the citation pack
        # admits the record, but the registration requires the same
        # exact canonical chunk identity the opener consumes.
        bad_chunk = dataclasses.replace(excerpt, chunk_id="z" * 64)
        pack_chunk = ecp.build_evidence_citation_pack(
            (bad_chunk,), bad_chunk.snapshot_id,
            bad_chunk.catalog_id, REQUEST_ID)
        answer_chunk = _released_answer(pack_chunk, ("E1",), REQUEST_ID)
        _refused(
            osa.register_answer_citations(
                owner, answer_chunk, pack_chunk, REQUEST_ID, ("E1",)),
            osa.REASON_JOIN,
        )
        # A malformed approved row representation field: the same
        # bare hex representation identity the opener consumes.
        bad_rep = dataclasses.replace(
            excerpt, representation_id="sha256:" + "0" * 64)
        pack_rep = ecp.build_evidence_citation_pack(
            (bad_rep,), bad_rep.snapshot_id, bad_rep.catalog_id,
            REQUEST_ID)
        answer_rep = _released_answer(pack_rep, ("E1",), REQUEST_ID)
        _refused(
            osa.register_answer_citations(
                owner, answer_rep, pack_rep, REQUEST_ID, ("E1",)),
            osa.REASON_JOIN,
        )
        # A detached approved pack context: the registry's stored
        # selector names the held snapshot while the approved pack's
        # retained context names the other retained snapshot.
        detached = ecp.EvidenceCitationPack(
            (excerpt,), final_b, excerpt.catalog_id,
            _registry=citation_registry.CitationRegistry(
                REQUEST_ID, citation_registry.CitationPack((sel,))))
        answer_detached = _released_answer(
            detached, ("E1",), REQUEST_ID)
        _refused(
            osa.register_answer_citations(
                owner, answer_detached, detached, REQUEST_ID, ("E1",)),
            osa.REASON_JOIN,
        )
        # A non-canonical retained catalog context of the approved
        # pack.
        bad_catalog = ecp.EvidenceCitationPack(
            (excerpt,), final_a, "not-a-canonical-catalog",
            _registry=citation_registry.CitationRegistry(
                REQUEST_ID, citation_registry.CitationPack((sel,))))
        answer_catalog = _released_answer(
            bad_catalog, ("E1",), REQUEST_ID)
        _refused(
            osa.register_answer_citations(
                owner, answer_catalog, bad_catalog, REQUEST_ID, ("E1",)),
            osa.REASON_JOIN,
        )
        # Every refusal left the capacity unchanged and produced no
        # address, with no source or current-policy work.
        assert owner.remaining == 2
        _miss(osa.read_source_address(owner, rev, span))
        assert counts == _cycles(1)
        assert owner_a.state == "ACTIVE"
        assert owner_b.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        owner_b.close()
        assert owner_a.state == "CLOSED"
        assert owner_b.state == "CLOSED"

def test_fixed_end_genuine_complete_and_exact_retry(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    # Witnesses 1 and 2: a genuine complete registration under one
    # end, and the exact repeated result (idempotent, no further slot).
    w = cited_world
    da, db = w["worlds"]
    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch)
    )
    try:
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        assert counts == _cycles(1)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID)
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        sel = pack._registry.pack.selectors[0]
        span = citation_registry.span_id(sel)
        rev = da["revision"].revision_id
        owner = osa.SourceAddressOwner(2)
        # The original already established absolute monotonic request
        # end under the trusted monotonic clock, with the
        # implementation's monotonic observation controlled in this
        # owned fixture scope within it.
        end = 20.0
        monkeypatch.setattr(osa, "_monotonic", _const_clock(0.0))
        # Witness 1: the genuine complete registration under one end,
        # keyed only by the selected original revision and the
        # existing derived span ID.
        first = osa.register_answer_citations_at_end(
            owner, answer, pack, REQUEST_ID, ("E1",), end)
        binding = _registered(first, 1).bindings[0]
        assert binding.selector is sel
        assert binding.revision_id == rev
        assert binding.span_id == span
        assert binding.chunk_id == excerpt.chunk_id
        assert binding.representation_id == excerpt.representation_id
        assert binding.snapshot_id == excerpt.snapshot_id
        assert binding.catalog_id == excerpt.catalog_id
        assert owner.remaining == 1
        # The registration did no source or current-policy work.
        assert counts == _cycles(1)
        # The exact complete registration reads back by the pair.
        assert osa.read_source_address(owner, rev, span) is binding
        # Witness 2: the exact same binding retry is idempotent and
        # consumes no further slot.
        again = osa.register_answer_citations_at_end(
            owner, answer, pack, REQUEST_ID, ("E1",), end)
        again_binding = _registered(again, 1).bindings[0]
        assert again_binding == binding
        assert again_binding.selector is sel
        assert owner.remaining == 1
        assert counts == _cycles(1)
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"



def test_fixed_end_unchanged_concurrent_entry(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    # Witness 3: an unrelated concurrent registration of an already
    # established entry is unchanged by the fixed-end registration.
    w = cited_world
    da, db = w["worlds"]
    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch)
    )
    root_b, final_b, owner_b = _stage_b(w, tmp_path, monkeypatch)
    try:
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        excerpt3 = _excerpt(w, root_b, db, final_b, owner_b, reader,
                            SUPPLIED, time.monotonic() + 20.0)
        assert counts == _cycles(2)
        pack_a = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID)
        pack_b = ecp.build_evidence_citation_pack(
            (excerpt3,), excerpt3.snapshot_id, excerpt3.catalog_id,
            REQUEST_ID)
        answer_a = _released_answer(pack_a, ("E1",), REQUEST_ID)
        answer_b = _released_answer(pack_b, ("E1",), REQUEST_ID)
        sel_a = pack_a._registry.pack.selectors[0]
        sel_b = pack_b._registry.pack.selectors[0]
        span_a = citation_registry.span_id(sel_a)
        span_b = citation_registry.span_id(sel_b)
        rev_a = da["revision"].revision_id
        rev_b = db["revision"].revision_id
        owner = osa.SourceAddressOwner(4)
        end = 20.0
        monkeypatch.setattr(osa, "_monotonic", _const_clock(0.0))
        # Establish an unrelated retained entry first.
        seeded = osa.register_answer_citations(
            owner, answer_b, pack_b, REQUEST_ID, ("E1",))
        seeded_binding = _registered(seeded, 1).bindings[0]
        assert seeded_binding.selector is sel_b
        assert owner.remaining == 3
        # The fixed-end registration of a distinct address runs
        # concurrently with a plain re-registration of the unrelated
        # established entry.
        outcomes = []

        def fixed_end_task():
            outcomes.append(osa.register_answer_citations_at_end(
                owner, answer_a, pack_a, REQUEST_ID, ("E1",), end))

        def plain_task():
            outcomes.append(osa.register_answer_citations(
                owner, answer_b, pack_b, REQUEST_ID, ("E1",)))

        threads = [
            threading.Thread(target=fixed_end_task),
            threading.Thread(target=plain_task),
        ]
        for t in threads:
            t.start()
        time.sleep(0.005)
        for t in threads:
            t.join()
        assert len(outcomes) == 2
        registrations = [o for o in outcomes
                         if type(o) is osa.SourceAddressRegistration]
        assert len(registrations) == 2
        # The distinct address registered; the unrelated established
        # entry is unchanged.
        assert owner.remaining == 2
        fixed_read = osa.read_source_address(owner, rev_a, span_a)
        assert fixed_read.selector is sel_a
        seeded_read = osa.read_source_address(owner, rev_b, span_b)
        assert seeded_read is seeded_binding
        assert seeded_read.selector is sel_b
        assert counts == _cycles(2)
        assert owner_a.state == "ACTIVE"
        assert owner_b.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        owner_b.close()
        assert owner_a.state == "CLOSED"
        assert owner_b.state == "CLOSED"



def test_fixed_end_deadline_before_locked_batch(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    # Witness 4: the fixed-end path stops waiting for the registry
    # lock at the remaining original end (a lock held beyond the end
    # refuses without waiting past it, and the recheck runs in the
    # locked state before the batch work), and tolerates a valid
    # short wait that finishes before the end.
    w = cited_world
    da, db = w["worlds"]
    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch)
    )
    try:
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        assert counts == _cycles(1)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID)
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        sel = pack._registry.pack.selectors[0]
        span = citation_registry.span_id(sel)
        rev = da["revision"].revision_id
        owner = osa.SourceAddressOwner(2)
        end = 20.0
        # The implementation's monotonic observation, controlled in
        # this owned fixture scope: the original end leaves a small
        # real-time remainder, so the bounded lock wait is short and
        # deterministic.
        monkeypatch.setattr(osa, "_monotonic", _const_clock(end - 0.15))

        def fixed_end_call():
            return osa.register_answer_citations_at_end(
                owner, answer, pack, REQUEST_ID, ("E1",), end)

        # The registry lock is held beyond the remaining original
        # end: the fixed-end path stops waiting at the end and
        # refuses, returning before the lock is released.
        held = threading.Event()
        released = []

        def hold_and_release():
            owner._lock.acquire()
            held.set()
            time.sleep(0.4)
            released.append(time.monotonic())
            owner._lock.release()

        holder = threading.Thread(target=hold_and_release)
        holder.start()
        assert held.wait(timeout=5.0)
        outcome = fixed_end_call()
        returned = time.monotonic()
        holder.join()
        _refused(outcome, osa.REASON_END)
        assert released and returned < released[0]
        # No new entry, no slot consumed, no source or policy work.
        assert owner.remaining == 2
        _miss(osa.read_source_address(owner, rev, span))
        # A valid short wait that finishes before the end: the lock
        # is released within the remainder, so the registration
        # completes.
        held2 = threading.Event()

        def hold_short():
            owner._lock.acquire()
            held2.set()
            time.sleep(0.05)
            owner._lock.release()

        holder2 = threading.Thread(target=hold_short)
        holder2.start()
        assert held2.wait(timeout=5.0)
        outcome = fixed_end_call()
        holder2.join()
        _registered(outcome, 1)
        assert owner.remaining == 1
        assert osa.read_source_address(owner, rev, span) is not None
        assert counts == _cycles(1)
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"



def test_fixed_end_deadline_crossed_at_commit_boundary(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    # Witness 5: the deadline crossed at the bounded final commit
    # boundary - during the result assembly and during the staging
    # of the new entries - refuses with the bounded batch wholly
    # absent, an ordinary bounded write fault refuses with the one
    # fixed generic registry refusal, and a non-Exception
    # interruption - at the second insert or at the final clock
    # observation - propagates by identity after the same cleanup,
    # each with the entire new batch absent and the prior or
    # unrelated bindings identical.
    w = cited_world
    da, db = w["worlds"]
    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch)
    )
    root_b, final_b, owner_b = _stage_b(w, tmp_path, monkeypatch)
    try:
        fragment = da["fragment"]
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        # The whole native fragment span: a second, distinct address
        # on the same revision.
        excerpt2 = _excerpt(
            w, root_a, da, final_a, owner_a, reader,
            SUPPLIED, time.monotonic() + 20.0,
            start=fragment.start, end_char=fragment.end,
        )
        # The different retained revision: an unrelated address.
        excerpt3 = _excerpt(w, root_b, db, final_b, owner_b, reader,
                            SUPPLIED, time.monotonic() + 20.0)
        assert counts == _cycles(3)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID)
        pack2 = ecp.build_evidence_citation_pack(
            (excerpt, excerpt2), excerpt.snapshot_id,
            excerpt.catalog_id, REQUEST_ID)
        pack3 = ecp.build_evidence_citation_pack(
            (excerpt3,), excerpt3.snapshot_id, excerpt3.catalog_id,
            REQUEST_ID)
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        answer2 = _released_answer(pack2, ("E1", "E2"), REQUEST_ID)
        answer3 = _released_answer(pack3, ("E1",), REQUEST_ID)
        sel = pack._registry.pack.selectors[0]
        sel2 = pack2._registry.pack.selectors[1]
        sel3 = pack3._registry.pack.selectors[0]
        span = citation_registry.span_id(sel)
        span2 = citation_registry.span_id(sel2)
        span3 = citation_registry.span_id(sel3)
        rev = da["revision"].revision_id
        rev_b = db["revision"].revision_id
        end = 20.0
        # (a) The deadline crosses during the result assembly: the
        # complete result is assembled before any publish, and the
        # cutoff after the assembly refuses with nothing published.
        owner = osa.SourceAddressOwner(2)
        clock = _seq_clock([0.0, 1.0, 2.0, end + 1.0])
        monkeypatch.setattr(osa, "_monotonic", clock)
        _refused(osa.register_answer_citations_at_end(
            owner, answer, pack, REQUEST_ID, ("E1",), end),
            osa.REASON_END)
        assert owner.remaining == 2
        _miss(osa.read_source_address(owner, rev, span))
        # (b) The deadline crosses during the staging of the new
        # entries: the bounded two-address batch is wholly absent.
        owner_staged = osa.SourceAddressOwner(2)
        clock = _seq_clock([0.0, 1.0, 2.0, 3.0, end + 1.0])
        monkeypatch.setattr(osa, "_monotonic", clock)
        _refused(osa.register_answer_citations_at_end(
            owner_staged, answer2, pack2, REQUEST_ID, ("E1", "E2"),
            end), osa.REASON_END)
        assert owner_staged.remaining == 2
        _miss(osa.read_source_address(owner_staged, rev, span))
        _miss(osa.read_source_address(owner_staged, rev, span2))
        # (c) A bounded ordinary write fault after the first
        # candidate insert: the one fixed generic registry
        # refusal, without the underlying exception, the entire new
        # batch absent, and the prior unrelated binding identical.
        owner_fault = osa.SourceAddressOwner(3)
        monkeypatch.setattr(osa, "_monotonic", _const_clock(0.0))
        seeded = osa.register_answer_citations_at_end(
            owner_fault, answer3, pack3, REQUEST_ID, ("E1",), end)
        seeded_binding = _registered(seeded, 1).bindings[0]
        assert seeded_binding.selector is sel3
        assert owner_fault.remaining == 2
        faulty = _faulty_entries((rev, span2), dict(owner_fault._entries))
        owner_fault._entries = faulty
        refused = osa.register_answer_citations_at_end(
            owner_fault, answer2, pack2, REQUEST_ID,
            ("E1", "E2"), end)
        _refused(refused, osa.REASON_WRITE)
        assert faulty.faulted
        # The entire new batch is absent after the rolled-back first
        # candidate insert, with no slot consumed.
        assert owner_fault.remaining == 2
        _miss(osa.read_source_address(owner_fault, rev, span))
        _miss(osa.read_source_address(owner_fault, rev, span2))
        # The prior unrelated binding is byte for byte identical.
        assert osa.read_source_address(
            owner_fault, rev_b, span3) is seeded_binding
        # (d) A non-Exception interruption after the second
        # candidate insert completed: it propagates by identity
        # after the same cleanup, with both new keys absent and the
        # prior unrelated binding identical.
        stop = KeyboardInterrupt("synthetic interruption")
        interrupted = _interrupted_entries(
            (rev, span2), stop, dict(owner_fault._entries))
        owner_fault._entries = interrupted
        received = None
        try:
            osa.register_answer_citations_at_end(
                owner_fault, answer2, pack2, REQUEST_ID,
                ("E1", "E2"), end)
        except KeyboardInterrupt as error:
            received = error
        assert received is stop
        assert owner_fault.remaining == 2
        _miss(osa.read_source_address(owner_fault, rev, span))
        _miss(osa.read_source_address(owner_fault, rev, span2))
        assert osa.read_source_address(
            owner_fault, rev_b, span3) is seeded_binding
        # (e) A non-Exception interruption at the final clock
        # observation, after every staged insert: it propagates by
        # identity after the same cleanup, with the entire new
        # batch absent and the prior unrelated binding identical.
        stop_final = KeyboardInterrupt("synthetic final observation")
        owner_final = osa.SourceAddressOwner(3)
        seeded_final = osa.register_answer_citations_at_end(
            owner_final, answer3, pack3, REQUEST_ID, ("E1",), end)
        seeded_final_binding = _registered(seeded_final, 1).bindings[0]
        assert seeded_final_binding.selector is sel3
        assert owner_final.remaining == 2
        clock_final = _seq_clock_stop([0.0, 1.0, 2.0, 3.0, stop_final])
        monkeypatch.setattr(osa, "_monotonic", clock_final)
        received_final = None
        try:
            osa.register_answer_citations_at_end(
                owner_final, answer2, pack2, REQUEST_ID,
                ("E1", "E2"), end)
        except KeyboardInterrupt as error:
            received_final = error
        assert received_final is stop_final
        assert owner_final.remaining == 2
        _miss(osa.read_source_address(owner_final, rev, span))
        _miss(osa.read_source_address(owner_final, rev, span2))
        assert osa.read_source_address(
            owner_final, rev_b, span3) is seeded_final_binding
        # The locks are released and the registries are usable: the
        # same bounded batch still registers over a sound mapping.
        monkeypatch.setattr(osa, "_monotonic", _const_clock(0.0))
        owner_fault._entries = {}
        again = osa.register_answer_citations_at_end(
            owner_fault, answer2, pack2, REQUEST_ID, ("E1", "E2"),
            end)
        _registered(again, 2)
        assert owner_fault.remaining == 1
        owner_final._entries = {}
        again_final = osa.register_answer_citations_at_end(
            owner_final, answer2, pack2, REQUEST_ID, ("E1", "E2"),
            end)
        _registered(again_final, 2)
        assert owner_final.remaining == 1
        assert counts == _cycles(3)
        assert owner_a.state == "ACTIVE"
        assert owner_b.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        owner_b.close()
        assert owner_a.state == "CLOSED"
        assert owner_b.state == "CLOSED"



def test_fixed_end_partial_conflicting_or_unmatched_releases_no_address(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    # Witness 6: a partial/conflicting or unmatched proposal releases
    # no new address, while the established exact binding remains and
    # the legacy caller retains its supported subsets.
    w = cited_world
    da, db = w["worlds"]
    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch)
    )
    try:
        fragment = da["fragment"]
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        # The whole native fragment span: a different address.
        excerpt2 = _excerpt(
            w, root_a, da, final_a, owner_a, reader,
            SUPPLIED, time.monotonic() + 20.0,
            start=fragment.start, end_char=fragment.end,
        )
        assert counts == _cycles(2)
        pack = ecp.build_evidence_citation_pack(
            (excerpt,), excerpt.snapshot_id, excerpt.catalog_id,
            REQUEST_ID)
        pack2 = ecp.build_evidence_citation_pack(
            (excerpt, excerpt2), excerpt.snapshot_id,
            excerpt.catalog_id, REQUEST_ID)
        answer = _released_answer(pack, ("E1",), REQUEST_ID)
        # The genuinely released two-citation answer over the
        # two-span pack.
        answer2 = _released_answer(pack2, ("E1", "E2"), REQUEST_ID)
        sel = pack._registry.pack.selectors[0]
        span = citation_registry.span_id(sel)
        rev = da["revision"].revision_id
        end = 20.0
        monkeypatch.setattr(osa, "_monotonic", _const_clock(0.0))
        # A partial proposal: the genuinely released two-citation
        # answer with a strict incomplete proposed tuple releases no
        # new address at the new serving entry.
        owner_partial = osa.SourceAddressOwner(3)
        _refused(osa.register_answer_citations_at_end(
            owner_partial, answer2, pack2, REQUEST_ID, ("E1",),
            end), osa.REASON_JOIN)
        assert owner_partial.remaining == 3
        _miss(osa.read_source_address(owner_partial, rev, span))
        _miss(osa.read_source_address(
            owner_partial, rev,
            citation_registry.span_id(pack2._registry.pack.selectors[1])))
        # The legacy caller retains its supported subsets: the same
        # incomplete tuple registers the one proposed citation.
        legacy = osa.register_answer_citations(
            owner_partial, answer2, pack2, REQUEST_ID, ("E1",))
        _registered(legacy, 1)
        assert owner_partial.remaining == 2
        assert osa.read_source_address(
            owner_partial, rev, span) is not None
        # An unmatched proposal: an ID the released answer does not
        # carry; the join refuses and releases no address.
        owner = osa.SourceAddressOwner(3)
        _refused(osa.register_answer_citations_at_end(
            owner, answer2, pack2, REQUEST_ID, ("E1", "E9"), end),
            osa.REASON_JOIN)
        assert owner.remaining == 3
        # Establish the first address so the overlap control has an
        # existing exact binding to conflict against.
        seeded = osa.register_answer_citations_at_end(
            owner, answer, pack, REQUEST_ID, ("E1",), end)
        binding = _registered(seeded, 1).bindings[0]
        assert binding.selector is sel
        assert owner.remaining == 2
        # A conflicting proposal: a synthetic owned record over the
        # exact same validated span with a different approved row
        # proposes the same address and cannot overwrite the
        # established exact binding.
        synthetic = dataclasses.replace(
            excerpt, representation_id="f" * 64)
        pack_o = ecp.build_evidence_citation_pack(
            (synthetic,), synthetic.snapshot_id, synthetic.catalog_id,
            REQUEST_ID)
        answer_o = _released_answer(pack_o, ("E1",), REQUEST_ID)
        assert pack_o._registry.pack.selectors[0] == sel
        assert pack_o._registry.pack.selectors[0] is not sel
        _refused(osa.register_answer_citations_at_end(
            owner, answer_o, pack_o, REQUEST_ID, ("E1",), end),
            osa.REASON_CONFLICT)
        # No new address from the partial, unmatched or conflicting
        # proposal; the established binding remains and the second
        # citation address was never registered.
        assert owner.remaining == 2
        read = osa.read_source_address(owner, rev, span)
        assert read is binding
        _miss(osa.read_source_address(
            owner, rev,
            citation_registry.span_id(pack2._registry.pack.selectors[1])))
        assert counts == _cycles(2)
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"
