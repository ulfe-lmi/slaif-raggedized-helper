"""Bounded guarded answer-serving address registration witnesses
(objective 014, PAR-014-GUARDED-ANSWER-ADDRESS-COMMIT-A and
PAR-014-GUARDED-ADDRESS-LIVE-IDENTITY-A).

The guarded serving entry
(``private_online_source_address.register_answer_citations_guarded_at_end``)
commits the exact complete address batch for an already validated
answer and approved pack over the existing approved answer to
citation pack join and the bounded registry transaction: it carries
the original exact server request identity, the admitted answer
route request, its exact bounded policy operation admission and the
nominal bound policy record, and the same original absolute end
already held by the enclosing serving owner, and checks the exact
live binding to those original references before any registry wait.
The focused witness reuses the reviewed retained source test setup
of ``test_private_citation_source`` directly - the actual staged
enriched worlds over the shared verified blob, the actual retained
source pin and the trusted fixture policy - under a genuine answer
route principal, adds the original excerpt/citation pack path of
``test_private_answer_citation_source`` and the exact factory
produced private route admission of the trusted ANSWER route over
the same trusted reader, and verifies: success for the complete
matching ordered addresses with the exact idempotent retry, refusal
for an incomplete or detached proposal and for a broken live
binding, including the live request identity in an equal-valued
string-subtype shape, a changed terminal selection, an expired
lookup or commit end, and an identity drift after the genuine
terminal observation;
bounded fault and interruption controls show the rollback with the
prior addresses unchanged; and a bounded competing reader sees the
full committed batch or the established miss through the actual
guarded registry lock.  All synthetic and offline: the owned
127.0.0.1 loopback, the cached synthetic native fixture and the
existing retained original test setup are the only execution; no
canonical, live, supplied-policy or service resource is touched and
no production hook is added.  Baseline NOT_RUN. DHA NONE.
"""

import dataclasses
import json
import threading
import time
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_private_citation_source import (  # noqa: E402
    CORPORA,
    LABELS,
    PRINCIPAL_ID,
    SUPPLIED,
    VERIFIER,
    _acquire,
    _counts,
    _documents,
    _forbidden_session,
    _install_policy,
    _publish_selection,
    _reader,
    _stage as stage_world,
    cited_world,  # noqa: F401
    encode_policy,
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
    private_online_operation_admission as pooa,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_request_body as rob,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_route_admission as pra,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_address as osa,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_capture as capture,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_request as ppr,
)
from slaif_raggedized_helper import (  # noqa: E402
    supplied_policy as sp,
)
from slaif_raggedized_helper import (  # noqa: E402
    supplied_policy_wire as spw,
)

REQUEST_ID = "request-014-guarded-answer-address"
REQUEST_ID_ALT = "request-014-guarded-answer-address-alt"
# The trusted route's exact required operations and the broader
# full granted tuple of the answer route principal: the immutable
# owner binding carries the route requirement, so the record's
# operations field stays the full granted tuple.
ANSWER_OPERATIONS = ("answer", "sources:read")
FULL_OPERATIONS = ("answer", "search", "sources:read")
MODES = frozenset({"contextual_hybrid_reranked", "lexical"})
LANGUAGES = frozenset({"sl", "en"})
MAX_RESULT_COUNT = 10
QUESTION = "Which document talks about the cafe guide?"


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


def _install_answer_world(tmp_path, monkeypatch, name, *, documents,
                          reads=()):
    # One genuine current-policy world under the answer route
    # principal: the real current-policy writer installs the exact
    # admitted wire bytes at their immutable digest name, the
    # trusted-writer selection publication names generation one, and
    # the trusted reader with its exact phase counting and the
    # per-read hooks is returned.  No production hook is added.
    principal = (PRINCIPAL_ID, VERIFIER, FULL_OPERATIONS,
                 tuple(CORPORA), ("1", "2"), tuple(LABELS))
    root, payload = _install_policy(tmp_path, name, [principal], documents)
    _publish_selection(root, 1, payload)
    reader = _reader(root)
    counts = _counts()
    real_capture = capture.PolicyCaptureReader.capture.__get__(
        reader, type(reader))
    real_read_selection = capture.PolicyCaptureReader.read_selection.__get__(
        reader, type(reader))
    real_admit = spw.admit_policy_bytes
    real_match = sp._match_supplied_observed
    # The legacy fixed-end source-read authorization of the excerpt
    # path decodes and matches through the private policy request
    # module's own seams; both seam sets delegate the real functions.
    real_legacy_admit = ppr.admit_policy_bytes
    real_legacy_match = ppr.match_supplied
    state = {"i": 0}

    def counting_capture(*args, **kwargs):
        counts["capture"] += 1
        return real_capture(*args, **kwargs)

    def counting_read_selection(*args, **kwargs):
        index = state["i"]
        state["i"] = index + 1
        counts["read_selection"] += 1
        if index < len(reads) and reads[index] is not None:
            reads[index]()
        return real_read_selection(*args, **kwargs)

    def counting_admit(data):
        counts["admit"] += 1
        return real_admit(data)

    def counting_legacy_admit(data):
        counts["admit"] += 1
        return real_legacy_admit(data)

    def counting_match(policy, supplied, operations):
        counts["match"] += 1
        counts["match_operations"].append(tuple(operations))
        return real_match(policy, supplied, operations)

    def counting_legacy_match(policy, supplied, operations):
        counts["match"] += 1
        counts["match_operations"].append(tuple(operations))
        return real_legacy_match(policy, supplied, operations)

    monkeypatch.setattr(reader, "capture", counting_capture)
    monkeypatch.setattr(reader, "read_selection", counting_read_selection)
    monkeypatch.setattr(pooa, "admit_policy_bytes", counting_admit)
    monkeypatch.setattr(pooa, "_match_supplied_observed", counting_match)
    monkeypatch.setattr(ppr, "admit_policy_bytes", counting_legacy_admit)
    monkeypatch.setattr(ppr, "match_supplied", counting_legacy_match)
    return root, payload, reader, counts


def _stage_a(w, tmp_path, monkeypatch, reads=()):
    # The actual staged enriched world a over the locked synthetic
    # setup, the trusted fixture policy world under the answer route
    # principal over both revisions and the actual retained source
    # pin.
    da, db = w["worlds"]
    reached = _forbidden_session(monkeypatch)
    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = stage_world(da, root_a)
    root, payload, reader, counts = _install_answer_world(
        tmp_path, monkeypatch, "policy-answer",
        documents=_documents(w["worlds"], (0, 1)),
        reads=reads,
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
    final_b = stage_world(db, root_b)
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


def _answer_doc():
    # The admitted answer request body: the trusted question, the
    # bounded result count, the established retrieval mode, one
    # bounded history pair list and the explicit response language.
    return {
        "question": QUESTION,
        "limit": 5,
        "retrieval_mode": "contextual_hybrid_reranked",
        "history": [
            ["user", "How do I extend a reservation?"],
            ["assistant", "In the Settings menu."],
        ],
        "response_language": "sl",
    }


def _route_admission(reader, end, request_id=REQUEST_ID):
    # The exact factory produced private route admission over the
    # real body parser, the real typed owner and the real fixed-end
    # typed online operation admission with the trusted route's
    # exact required operations.
    raw = json.dumps(_answer_doc()).encode("utf-8")
    return pra._admit_online_route_request_fixed_end(
        raw,
        request_id,
        route=rob.OnlineRoute.ANSWER,
        end=end,
        reader=reader,
        supplied_bytes=SUPPLIED,
        body_ceiling_bytes=len(raw),
        max_result_count=MAX_RESULT_COUNT,
        supported_retrieval_modes=MODES,
        supported_response_languages=LANGUAGES,
    )


def test_guarded_genuine_complete_and_exact_retry(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    # Witness 1: the genuine complete registration of the complete
    # matching ordered addresses under one end, with the exact
    # idempotent retry, over the genuine answer route admission and
    # its nominal bound policy record.
    w = cited_world
    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch)
    )
    try:
        da, db = w["worlds"]
        fragment = da["fragment"]
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        excerpt2 = _excerpt(
            w, root_a, da, final_a, owner_a, reader,
            SUPPLIED, time.monotonic() + 20.0,
            start=fragment.start, end_char=fragment.end,
        )
        assert counts == _cycles(2)
        pack2 = ecp.build_evidence_citation_pack(
            (excerpt, excerpt2), excerpt.snapshot_id,
            excerpt.catalog_id, REQUEST_ID)
        answer2 = _released_answer(pack2, ("E1", "E2"), REQUEST_ID)
        sel = pack2._registry.pack.selectors[0]
        sel2 = pack2._registry.pack.selectors[1]
        span = citation_registry.span_id(sel)
        span2 = citation_registry.span_id(sel2)
        rev = da["revision"].revision_id
        # The original already established absolute monotonic
        # request end under the trusted monotonic clock, with the
        # implementation's monotonic observation controlled in this
        # owned fixture scope within it.
        t0 = time.monotonic()
        end = t0 + 10.0
        admission = _route_admission(reader, end)
        assert type(admission) is pra.OnlineRouteAdmission
        assert admission.route is rob.OnlineRoute.ANSWER
        assert admission.end == end
        assert admission.request_id == REQUEST_ID
        operation = admission.operation
        record = operation.admission
        assert operation.required_operations == ANSWER_OPERATIONS
        assert record.operations == FULL_OPERATIONS
        assert record._end == end
        assert counts == {
            "capture": 3,
            "read_selection": 5,
            "admit": 3,
            "match": 3,
            "match_operations": [
                ("sources:read",), ("sources:read",),
                ("answer", "sources:read"),
            ],
        }
        owner = osa.SourceAddressOwner(2)
        monkeypatch.setattr(osa, "_monotonic", _const_clock(t0))
        # The genuine complete registration of the complete matching
        # ordered addresses, keyed only by the selected original
        # revision and the existing derived span ID.
        first = osa.register_answer_citations_guarded_at_end(
            owner, answer2, pack2, REQUEST_ID, admission, operation,
            record, ("E1", "E2"), end)
        bindings = _registered(first, 2).bindings
        assert bindings[0].selector is sel
        assert bindings[0].revision_id == rev
        assert bindings[0].span_id == span
        assert bindings[0].chunk_id == excerpt.chunk_id
        assert bindings[0].representation_id == excerpt.representation_id
        assert bindings[0].snapshot_id == excerpt.snapshot_id
        assert bindings[0].catalog_id == excerpt.catalog_id
        assert bindings[1].selector is sel2
        assert bindings[1].revision_id == rev
        assert bindings[1].span_id == span2
        assert bindings[1].chunk_id == excerpt2.chunk_id
        assert bindings[1].representation_id == excerpt2.representation_id
        assert owner.remaining == 0
        # The guarded commit ran exactly one genuine terminal
        # current-policy recheck: one more selected reread, and no
        # capture, decode or match.
        assert counts == {
            "capture": 3,
            "read_selection": 6,
            "admit": 3,
            "match": 3,
            "match_operations": [
                ("sources:read",), ("sources:read",),
                ("answer", "sources:read"),
            ],
        }
        # The exact complete registration reads back by the pair.
        assert osa.read_source_address(owner, rev, span) is bindings[0]
        assert osa.read_source_address(owner, rev, span2) is bindings[1]
        # The exact same complete proposal retry is idempotent,
        # consumes no further slot and repeats the genuine terminal
        # recheck.
        again = osa.register_answer_citations_guarded_at_end(
            owner, answer2, pack2, REQUEST_ID, admission, operation,
            record, ("E1", "E2"), end)
        again_bindings = _registered(again, 2).bindings
        assert again_bindings[0] == bindings[0]
        assert again_bindings[0].selector is sel
        assert again_bindings[1] == bindings[1]
        assert again_bindings[1].selector is sel2
        assert owner.remaining == 0
        assert counts["read_selection"] == 7
        assert counts["capture"] == 3
        assert counts["match"] == 3
        assert record._invalid is False
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_guarded_refusals_incomplete_detached_and_broken_binding(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    # Witness 2: refusal for an incomplete or detached proposal and
    # for a broken live binding to the original references - each
    # before any registry wait, with the reader untouched and no
    # address and no slot effect.
    w = cited_world
    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch)
    )
    try:
        da, db = w["worlds"]
        fragment = da["fragment"]
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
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
        answer2 = _released_answer(pack2, ("E1", "E2"), REQUEST_ID)
        # A detached association: E2's exact association bound to
        # E1's original evidence record.
        detached = pack2.validate_returned(
            REQUEST_ID, pack2.pack_id, ("E2",))[0]
        answer_detached = gen.EvidenceAnswer(
            "caf\u00e9",
            (ecp.VerifiedCitation(detached.association, excerpt),),
        )
        sel = pack._registry.pack.selectors[0]
        span = citation_registry.span_id(sel)
        rev = da["revision"].revision_id
        t0 = time.monotonic()
        end = t0 + 10.0
        admission = _route_admission(reader, end)
        operation = admission.operation
        record = operation.admission
        # A distinct genuine admission under a different trusted
        # request identity: the drift and swap targets.
        admission2 = _route_admission(reader, end, REQUEST_ID_ALT)
        baseline = {
            "capture": 4,
            "read_selection": 6,
            "admit": 4,
            "match": 4,
            "match_operations": [
                ("sources:read",), ("sources:read",),
                ("answer", "sources:read"),
                ("answer", "sources:read"),
            ],
        }
        assert counts == baseline
        owner = osa.SourceAddressOwner(4)
        monkeypatch.setattr(osa, "_monotonic", _const_clock(t0))

        def guarded(*, owner_=owner, answer_=answer, pack_=pack,
                    request_id=REQUEST_ID, route=admission,
                    operation_=operation, policy_=record,
                    citation_ids=("E1",), end_=end):
            return osa.register_answer_citations_guarded_at_end(
                owner_, answer_, pack_, request_id, route, operation_,
                policy_, citation_ids, end_)

        # An incomplete or detached proposal.
        # A strict incomplete proposed tuple over the genuinely
        # released two-citation answer.
        _refused(guarded(answer_=answer2, pack_=pack2,
                         citation_ids=("E1",)),
                 osa.REASON_JOIN)
        # An ID the released answer does not carry.
        _refused(guarded(answer_=answer2, pack_=pack2,
                         citation_ids=("E1", "E9")),
                 osa.REASON_JOIN)
        # A detached association.
        _refused(guarded(answer_=answer_detached, pack_=pack2,
                         citation_ids=("E2",)),
                 osa.REASON_JOIN)
        # A broken live binding to the original references.
        # A search-labeled route over the same live objects.
        _refused(guarded(
            route=dataclasses.replace(
                admission, route=rob.OnlineRoute.SEARCH)),
            osa.REASON_JOIN)
        # The distinct admission's operation bound to the live
        # route admission.
        _refused(guarded(operation_=admission2.operation,
                         policy_=admission2.operation.admission),
                 osa.REASON_JOIN)
        # The distinct admission's policy record bound to the live
        # operation.
        _refused(guarded(policy_=admission2.operation.admission),
                 osa.REASON_JOIN)
        # A request identity the live route admission does not carry.
        _refused(guarded(request_id=REQUEST_ID_ALT), osa.REASON_JOIN)
        # An empty request identity.
        _refused(guarded(request_id=""), osa.REASON_JOIN)
        # The live route's server request identity as an
        # equal-valued string subtype: the exact primitive shape
        # admitted before the comparison with the originally
        # captured identity refuses at the join.
        class _SubRequestID(str):
            pass

        _refused(guarded(route=dataclasses.replace(
            admission, request_id=_SubRequestID(REQUEST_ID))),
            osa.REASON_JOIN)
        # An end the live route admission does not hold.
        _refused(guarded(end_=end + 1.0), osa.REASON_JOIN)
        # A wrong reference type.
        _refused(guarded(route=admission.operation), osa.REASON_JOIN)
        _refused(guarded(operation_=None), osa.REASON_JOIN)
        _refused(guarded(policy_=None), osa.REASON_JOIN)
        # A spent, over-long or non-float end refuses at the end
        # before any binding work.
        _refused(guarded(end_=t0 - 1.0), osa.REASON_END)
        _refused(guarded(end_=t0 + 31.0), osa.REASON_END)
        _refused(guarded(end_=5), osa.REASON_END)
        # An owner that is not the explicitly constructed runtime
        # owner.
        _refused(
            osa.register_answer_citations_guarded_at_end(
                object(), answer, pack, REQUEST_ID, admission,
                operation, record, ("E1",), end),
            osa.REASON_JOIN,
        )
        # No registration, no source or current-policy work.
        assert owner.remaining == 4
        assert counts == baseline
        _miss(osa.read_source_address(owner, rev, span))
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_guarded_changed_terminal_selection(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    # Witness 3: a changed terminal selection observed by the
    # genuine terminal current-policy recheck refuses at the join,
    # latches the nominal bound policy record invalid, and publishes
    # nothing.
    w = cited_world
    da, db = w["worlds"]
    # The changed selected publication: the same admitted principal
    # with a different operation set, a different wire digest.
    changed_principal = (PRINCIPAL_ID, VERIFIER, ("sources:read",),
                         tuple(CORPORA), ("1", "2"), tuple(LABELS))
    changed_payload = encode_policy(
        [changed_principal], _documents((da, db), (0, 1)))
    state = {"published": False}

    def change_selection():
        if not state["published"]:
            state["published"] = True
            _publish_selection(root, 2, changed_payload)

    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch,
                 reads=[None, None, None, None, None, change_selection])
    )
    assert changed_payload != payload
    try:
        fragment = da["fragment"]
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        excerpt2 = _excerpt(
            w, root_a, da, final_a, owner_a, reader,
            SUPPLIED, time.monotonic() + 20.0,
            start=fragment.start, end_char=fragment.end,
        )
        assert counts == _cycles(2)
        pack2 = ecp.build_evidence_citation_pack(
            (excerpt, excerpt2), excerpt.snapshot_id,
            excerpt.catalog_id, REQUEST_ID)
        answer2 = _released_answer(pack2, ("E1", "E2"), REQUEST_ID)
        sel = pack2._registry.pack.selectors[0]
        span = citation_registry.span_id(sel)
        rev = da["revision"].revision_id
        t0 = time.monotonic()
        end = t0 + 10.0
        admission = _route_admission(reader, end)
        operation = admission.operation
        record = operation.admission
        baseline = {
            "capture": 3,
            "read_selection": 5,
            "admit": 3,
            "match": 3,
            "match_operations": [
                ("sources:read",), ("sources:read",),
                ("answer", "sources:read"),
            ],
        }
        assert counts == baseline
        owner = osa.SourceAddressOwner(2)
        monkeypatch.setattr(osa, "_monotonic", _const_clock(t0))
        _refused(osa.register_answer_citations_guarded_at_end(
            owner, answer2, pack2, REQUEST_ID, admission, operation,
            record, ("E1", "E2"), end),
            osa.REASON_JOIN)
        # The genuine terminal observation ran its one selected
        # reread, and it observed the changed selection.
        assert state["published"]
        assert counts["read_selection"] == 6
        assert counts["capture"] == 3
        assert counts["match"] == 3
        # The latched nominal bound policy record refuses the next
        # recheck without a further reader call, even under a fresh
        # per-check deadline.
        assert record._invalid is True
        assert record.recheck(deadline_ms=1000) is False
        assert counts["read_selection"] == 6
        # Nothing published, no slot.
        assert owner.remaining == 2
        _miss(osa.read_source_address(owner, rev, span))
        _miss(osa.read_source_address(
            owner, rev,
            citation_registry.span_id(
                pack2._registry.pack.selectors[1])))
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_guarded_expired_lookup_and_commit_end(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    # Witness 4: the guarded path stops waiting for the registry
    # lock at the remaining original end (the expired lookup end),
    # and a commit end crossed after the genuine terminal
    # observation refuses with the bounded batch wholly absent and
    # the prior address unchanged.
    w = cited_world
    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch)
    )
    root_b, final_b, owner_b = _stage_b(w, tmp_path, monkeypatch)
    try:
        da, db = w["worlds"]
        fragment = da["fragment"]
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        excerpt2 = _excerpt(
            w, root_a, da, final_a, owner_a, reader,
            SUPPLIED, time.monotonic() + 20.0,
            start=fragment.start, end_char=fragment.end,
        )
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
        sel = pack2._registry.pack.selectors[0]
        sel2 = pack2._registry.pack.selectors[1]
        sel3 = pack3._registry.pack.selectors[0]
        span = citation_registry.span_id(sel)
        span2 = citation_registry.span_id(sel2)
        span3 = citation_registry.span_id(sel3)
        rev = da["revision"].revision_id
        rev_b = db["revision"].revision_id
        t0 = time.monotonic()
        end = t0 + 10.0
        admission = _route_admission(reader, end)
        operation = admission.operation
        record = operation.admission
        baseline = {
            "capture": 4,
            "read_selection": 7,
            "admit": 4,
            "match": 4,
            "match_operations": [
                ("sources:read",), ("sources:read",), ("sources:read",),
                ("answer", "sources:read"),
            ],
        }
        assert counts == baseline
        # (a) The registry lock is held beyond the remaining
        # original end: the guarded path stops waiting at the end
        # and refuses with the request-end refusal, before the
        # batch work and without any terminal observation.
        owner_lookup = osa.SourceAddressOwner(2)
        monkeypatch.setattr(osa, "_monotonic", _const_clock(end - 0.15))

        def guarded_call():
            return osa.register_answer_citations_guarded_at_end(
                owner_lookup, answer2, pack2, REQUEST_ID, admission,
                operation, record, ("E1", "E2"), end)

        held = threading.Event()
        released = []

        def hold_and_release():
            owner_lookup._lock.acquire()
            held.set()
            time.sleep(0.4)
            released.append(time.monotonic())
            owner_lookup._lock.release()

        holder = threading.Thread(target=hold_and_release)
        holder.start()
        assert held.wait(timeout=5.0)
        outcome = guarded_call()
        returned = time.monotonic()
        holder.join()
        _refused(outcome, osa.REASON_END)
        assert released and returned < released[0]
        # No new entry, no slot consumed, no terminal observation.
        assert owner_lookup.remaining == 2
        _miss(osa.read_source_address(owner_lookup, rev, span))
        assert counts == baseline
        # (b) The commit end crosses after the genuine terminal
        # observation: the bounded two-address batch is wholly
        # absent and the prior unrelated address is unchanged.
        owner_commit = osa.SourceAddressOwner(3)
        monkeypatch.setattr(osa, "_monotonic", _const_clock(t0))
        seeded = osa.register_answer_citations(
            owner_commit, answer3, pack3, REQUEST_ID, ("E1",))
        seeded_binding = _registered(seeded, 1).bindings[0]
        assert seeded_binding.selector is sel3
        assert owner_commit.remaining == 2
        clock = _seq_clock(
            [t0, t0 + 1.0, t0 + 2.0, t0 + 3.0, t0 + 4.0, end + 1.0])
        monkeypatch.setattr(osa, "_monotonic", clock)
        _refused(osa.register_answer_citations_guarded_at_end(
            owner_commit, answer2, pack2, REQUEST_ID, admission,
            operation, record, ("E1", "E2"), end),
            osa.REASON_END)
        # The genuine terminal observation ran its one selected
        # reread before the late commit boundary.
        assert counts["read_selection"] == baseline["read_selection"] + 1
        assert counts["capture"] == baseline["capture"]
        assert counts["match"] == baseline["match"]
        assert owner_commit.remaining == 2
        _miss(osa.read_source_address(owner_commit, rev, span))
        _miss(osa.read_source_address(owner_commit, rev, span2))
        # The prior unrelated binding is byte for byte identical.
        assert osa.read_source_address(
            owner_commit, rev_b, span3) is seeded_binding
        assert owner_a.state == "ACTIVE"
        assert owner_b.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        owner_b.close()
        assert owner_a.state == "CLOSED"
        assert owner_b.state == "CLOSED"


def test_guarded_identity_drift_after_terminal_observation(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    # Witness 5: an identity drift of the live references observed
    # after the genuine terminal observation refuses at the join,
    # with nothing published, the nominal record unharmed and the
    # registry lock released.
    w = cited_world
    # The late-bound drift hook: it fires on the guarded commit's
    # genuine terminal recheck read (the fifth selected reread) and
    # swaps the live route admission's operation to the distinct
    # admission's, after that observation's real read is delegated.
    hook_state = {"hook": None}

    def fire_hook():
        if hook_state["hook"] is not None:
            hook_state["hook"]()

    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch,
                 reads=[None, None, None, None, fire_hook])
    )
    try:
        da, db = w["worlds"]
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
        t0 = time.monotonic()
        end = t0 + 10.0
        admission = _route_admission(reader, end)
        operation = admission.operation
        record = operation.admission
        # A distinct genuine admission under a different trusted
        # request identity: the drift target.
        admission2 = _route_admission(reader, end, REQUEST_ID_ALT)
        hook_state["hook"] = lambda: object.__setattr__(
            admission, "operation", admission2.operation)
        owner = osa.SourceAddressOwner(2)
        monkeypatch.setattr(osa, "_monotonic", _const_clock(t0))
        _refused(osa.register_answer_citations_guarded_at_end(
            owner, answer, pack, REQUEST_ID, admission, operation,
            record, ("E1",), end),
            osa.REASON_JOIN)
        # The drift landed on the live route admission after the
        # genuine terminal observation, and the live reference
        # check read it.
        assert admission.operation is admission2.operation
        assert admission.operation is not operation
        # The genuine terminal observation ran its one selected
        # reread and saw the unchanged selection: the nominal bound
        # policy record is unharmed.
        baseline = {
            "capture": 3,
            "read_selection": 4,
            "admit": 3,
            "match": 3,
            "match_operations": [
                ("sources:read",),
                ("answer", "sources:read"),
                ("answer", "sources:read"),
            ],
        }
        assert counts == dict(
            baseline, read_selection=baseline["read_selection"] + 1)
        assert record._invalid is False
        # Nothing published, no slot, and the registry lock is
        # released: the same proposal still registers over a sound
        # live binding.
        assert owner.remaining == 2
        _miss(osa.read_source_address(owner, rev, span))
        sound = osa.register_answer_citations(
            owner, answer, pack, REQUEST_ID, ("E1",))
        _registered(sound, 1)
        assert owner.remaining == 1
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_guarded_bounded_fault_and_interruption_rollback(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    # Witness 6: after the genuine terminal observation, a bounded
    # ordinary write fault refuses with the one fixed generic
    # registry refusal, and a non-Exception interruption - at the
    # second insert or at the final clock observation - propagates
    # by identity after the same cleanup, each with the entire new
    # batch absent and the prior unrelated address identical.
    w = cited_world
    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch)
    )
    root_b, final_b, owner_b = _stage_b(w, tmp_path, monkeypatch)
    try:
        da, db = w["worlds"]
        fragment = da["fragment"]
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        excerpt2 = _excerpt(
            w, root_a, da, final_a, owner_a, reader,
            SUPPLIED, time.monotonic() + 20.0,
            start=fragment.start, end_char=fragment.end,
        )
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
        sel = pack2._registry.pack.selectors[0]
        sel2 = pack2._registry.pack.selectors[1]
        sel3 = pack3._registry.pack.selectors[0]
        span = citation_registry.span_id(sel)
        span2 = citation_registry.span_id(sel2)
        span3 = citation_registry.span_id(sel3)
        rev = da["revision"].revision_id
        rev_b = db["revision"].revision_id
        t0 = time.monotonic()
        end = t0 + 10.0
        admission = _route_admission(reader, end)
        operation = admission.operation
        record = operation.admission
        baseline = {
            "capture": 4,
            "read_selection": 7,
            "admit": 4,
            "match": 4,
            "match_operations": [
                ("sources:read",), ("sources:read",), ("sources:read",),
                ("answer", "sources:read"),
            ],
        }
        assert counts == baseline
        # (a) A bounded ordinary write fault after the first
        # candidate insert, after the genuine terminal observation:
        # the one fixed generic registry refusal, without the
        # underlying exception, the entire new batch absent, and the
        # prior unrelated binding identical.
        owner_fault = osa.SourceAddressOwner(3)
        monkeypatch.setattr(osa, "_monotonic", _const_clock(t0))
        seeded = osa.register_answer_citations(
            owner_fault, answer3, pack3, REQUEST_ID, ("E1",))
        seeded_binding = _registered(seeded, 1).bindings[0]
        assert seeded_binding.selector is sel3
        assert owner_fault.remaining == 2
        faulty = _faulty_entries((rev, span2), dict(owner_fault._entries))
        owner_fault._entries = faulty
        refused = osa.register_answer_citations_guarded_at_end(
            owner_fault, answer2, pack2, REQUEST_ID, admission,
            operation, record, ("E1", "E2"), end)
        _refused(refused, osa.REASON_WRITE)
        assert faulty.faulted
        # The genuine terminal observation ran before the fault.
        assert counts["read_selection"] == baseline["read_selection"] + 1
        # The entire new batch is absent after the rolled-back first
        # candidate insert, with no slot consumed.
        assert owner_fault.remaining == 2
        _miss(osa.read_source_address(owner_fault, rev, span))
        _miss(osa.read_source_address(owner_fault, rev, span2))
        # The prior unrelated binding is byte for byte identical.
        assert osa.read_source_address(
            owner_fault, rev_b, span3) is seeded_binding
        # (b) A non-Exception interruption after the second
        # candidate insert completed: it propagates by identity
        # after the same cleanup, with both new keys absent and the
        # prior unrelated binding identical.
        stop = KeyboardInterrupt("synthetic interruption")
        interrupted = _interrupted_entries(
            (rev, span2), stop, dict(owner_fault._entries))
        owner_fault._entries = interrupted
        received = None
        try:
            osa.register_answer_citations_guarded_at_end(
                owner_fault, answer2, pack2, REQUEST_ID, admission,
                operation, record, ("E1", "E2"), end)
        except KeyboardInterrupt as error:
            received = error
        assert received is stop
        assert counts["read_selection"] == baseline["read_selection"] + 2
        assert owner_fault.remaining == 2
        _miss(osa.read_source_address(owner_fault, rev, span))
        _miss(osa.read_source_address(owner_fault, rev, span2))
        assert osa.read_source_address(
            owner_fault, rev_b, span3) is seeded_binding
        # (c) A non-Exception interruption at the final clock
        # observation, after every staged insert: it propagates by
        # identity after the same cleanup, with the entire new batch
        # absent and the prior unrelated binding identical.
        stop_final = KeyboardInterrupt("synthetic final observation")
        owner_final = osa.SourceAddressOwner(3)
        seeded_final = osa.register_answer_citations(
            owner_final, answer3, pack3, REQUEST_ID, ("E1",))
        seeded_final_binding = _registered(seeded_final, 1).bindings[0]
        assert seeded_final_binding.selector is sel3
        assert owner_final.remaining == 2
        clock_final = _seq_clock_stop(
            [t0, t0 + 1.0, t0 + 2.0, t0 + 3.0, t0 + 4.0, t0 + 5.0,
             stop_final])
        monkeypatch.setattr(osa, "_monotonic", clock_final)
        received_final = None
        try:
            osa.register_answer_citations_guarded_at_end(
                owner_final, answer2, pack2, REQUEST_ID, admission,
                operation, record, ("E1", "E2"), end)
        except KeyboardInterrupt as error:
            received_final = error
        assert received_final is stop_final
        assert counts["read_selection"] == baseline["read_selection"] + 3
        assert owner_final.remaining == 2
        _miss(osa.read_source_address(owner_final, rev, span))
        _miss(osa.read_source_address(owner_final, rev, span2))
        assert osa.read_source_address(
            owner_final, rev_b, span3) is seeded_final_binding
        # The locks are released and the registries are usable: the
        # same guarded batch still registers over a sound mapping
        # and a sound live binding.
        monkeypatch.setattr(osa, "_monotonic", _const_clock(t0))
        owner_fault._entries = {}
        again = osa.register_answer_citations_guarded_at_end(
            owner_fault, answer2, pack2, REQUEST_ID, admission,
            operation, record, ("E1", "E2"), end)
        _registered(again, 2)
        assert owner_fault.remaining == 1
        assert owner_a.state == "ACTIVE"
        assert owner_b.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        owner_b.close()
        assert owner_a.state == "CLOSED"
        assert owner_b.state == "CLOSED"


def test_guarded_competing_reader_full_batch_or_miss(
    cited_world, tmp_path, monkeypatch):  # noqa: F811
    # Witness 7: a bounded competing reader sees the full committed
    # batch or the established miss through the actual guarded
    # registry lock, never a partial batch.
    w = cited_world
    # The genuine terminal recheck read widens the guarded commit's
    # lock-held window, so the competing reader's bounded reads both
    # precede the publication and wait on the guarded registry lock
    # during it.
    def widen():
        time.sleep(0.15)

    (reached, root_a, final_a, root, payload, reader, counts, owner_a) = (
        _stage_a(w, tmp_path, monkeypatch,
                 reads=[None, None, None, None, None, widen])
    )
    try:
        da, db = w["worlds"]
        fragment = da["fragment"]
        excerpt = _excerpt(w, root_a, da, final_a, owner_a, reader,
                           SUPPLIED, time.monotonic() + 20.0)
        excerpt2 = _excerpt(
            w, root_a, da, final_a, owner_a, reader,
            SUPPLIED, time.monotonic() + 20.0,
            start=fragment.start, end_char=fragment.end,
        )
        assert counts == _cycles(2)
        pack2 = ecp.build_evidence_citation_pack(
            (excerpt, excerpt2), excerpt.snapshot_id,
            excerpt.catalog_id, REQUEST_ID)
        answer2 = _released_answer(pack2, ("E1", "E2"), REQUEST_ID)
        sel = pack2._registry.pack.selectors[0]
        sel2 = pack2._registry.pack.selectors[1]
        span = citation_registry.span_id(sel)
        span2 = citation_registry.span_id(sel2)
        rev = da["revision"].revision_id
        t0 = time.monotonic()
        end = t0 + 10.0
        admission = _route_admission(reader, end)
        operation = admission.operation
        record = operation.admission
        baseline = {
            "capture": 3,
            "read_selection": 5,
            "admit": 3,
            "match": 3,
            "match_operations": [
                ("sources:read",), ("sources:read",),
                ("answer", "sources:read"),
            ],
        }
        assert counts == baseline
        owner = osa.SourceAddressOwner(2)
        outcomes = []
        done = threading.Event()

        def competing_reader():
            # The bounded competing reader: the fixed-end read,
            # bounded by its own remaining original end, over the
            # actual guarded registry lock.
            while not done.is_set():
                outcomes.append(osa.read_source_address_at_end(
                    owner, rev, span, time.monotonic() + 5.0))

        reader_thread = threading.Thread(target=competing_reader)
        commit_result = []

        def guarded_commit_result():
            commit_result.append(
                osa.register_answer_citations_guarded_at_end(
                    owner, answer2, pack2, REQUEST_ID, admission,
                    operation, record, ("E1", "E2"), end))

        commit_thread = threading.Thread(target=guarded_commit_result)
        reader_thread.start()
        time.sleep(0.05)
        commit_thread.start()
        commit_thread.join(timeout=30.0)
        time.sleep(0.05)
        done.set()
        reader_thread.join(timeout=30.0)
        assert len(commit_result) == 1
        # The guarded commit registered the exact complete batch.
        bindings = _registered(commit_result[0], 2).bindings
        # Every bounded observation is either the established miss
        # or the exact committed binding of the first address: the
        # full committed batch or the established miss, never a
        # partial batch.
        kinds = []
        for outcome in outcomes:
            if type(outcome) is osa.SourceAddressMiss:
                kinds.append("miss")
            elif type(outcome) is osa.SourceAddressBinding:
                assert outcome is bindings[0]
                kinds.append("batch")
            else:
                assert False, "unexpected competing reader outcome"
        assert "miss" in kinds
        assert "batch" in kinds
        # The full committed batch reads back by the bounded pair.
        assert osa.read_source_address(owner, rev, span) is bindings[0]
        assert osa.read_source_address(owner, rev, span2) is bindings[1]
        # The guarded commit ran exactly one genuine terminal
        # current-policy recheck, and the competing reader did no
        # policy work.
        assert counts["read_selection"] == baseline["read_selection"] + 1
        assert counts["capture"] == baseline["capture"]
        assert counts["match"] == baseline["match"]
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"
