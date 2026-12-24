"""Serving operation slot evidence (014, PAR-014-SERVING-OPERATION-SLOTS-A).

Offline and fully synthetic: every root is a private temporary
directory owned by the test and every byte is generated here; no real
protected path, authentication material, network route, model or
service is touched.  The slot cut is exercised over genuine reviewed
route admissions built by the real body parser, the real typed owner
and the existing trusted current policy reader, so the bound
record's recheck is a genuine current-validity observation; the
test-side wire emitter is an independent re-derivation of the typed
component grammar.  One absolute caller-owned end is witnessed with a
controlled monotone clock where exact phase boundaries are needed,
and the busy actual lock witness stays within one fixed short budget;
no real wall behavior is described as a hard guarantee, and no
timing or hardware qualification result is invented.  Baseline
NOT_RUN. DHA NONE.
"""

import copy
import dataclasses
import hashlib
import inspect
import json
import os
import threading
import time
from pathlib import Path

import pytest

from slaif_raggedized_helper import private_online_operation_admission as pooa
from slaif_raggedized_helper import private_online_request_body as rob
from slaif_raggedized_helper import private_online_route_admission as pra
from slaif_raggedized_helper import private_online_serving_slots as psl
from slaif_raggedized_helper import private_policy_capture as capture
from slaif_raggedized_helper import private_policy_request as ppr

_KIND = "slaif-current-policy-selection-v1"
_SELECTION = "current-policy.json"
_MAGIC = b"slaif-supplied-policy-view-v1\n"
SUPPLIED = b"synthetic-supp-bytes-" + b"a" * 22  # exactly 43
PRINCIPAL_ID = "alpha-1"
VERIFIER = hashlib.sha256(SUPPLIED).digest()
SEARCH_OPERATIONS = ("search", "sources:read")
ANSWER_OPERATIONS = ("answer", "sources:read")
FULL_OPERATIONS = ("answer", "search", "sources:read")
CORPORA = ("corpus-a",)
LABELS = ("label-a",)
DOC_ID = "doc-1"
REVISION_ID = "sha256:" + "0" * 64
SCOPE_DIGEST = "f" * 64
MODES = frozenset({"contextual_hybrid_reranked", "lexical"})
LANGUAGES = frozenset({"sl", "en"})
MAX_RESULT_COUNT = 10
CEILING = 16384
REQUEST_ID = "req-slot-1"
QUESTION = "Kako podaljšam rezervacijo za različico 2?"
SEARCH = rob.OnlineRoute.SEARCH
ANSWER = rob.OnlineRoute.ANSWER
LIMIT, DEADLINE, REFUSED = psl.SLOT_OUTCOME_REASONS


def _digest(data):
    return hashlib.sha256(data).hexdigest()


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


def _make_root(directory, generation, payload):
    directory = Path(directory)
    directory.mkdir(mode=0o700)
    os.chmod(str(directory), 0o700)
    digest = _digest(payload)
    _write_private(directory / _SELECTION,
                   _render_selection(generation, len(payload), digest))
    _write_private(directory / (digest + ".bin"), payload)
    return directory


def _replace_selection(root, generation, payload):
    # Trusted-writer fixture role: publish a new selected record.
    repl = Path(root).parent / ("swap-" + str(generation) + ".json")
    _write_private(repl,
                   _render_selection(generation, len(payload), _digest(payload)))
    os.replace(str(repl), str(Path(root) / _SELECTION))


def _u32(value):
    return value.to_bytes(4, "big")


def _s(text):
    raw = text.encode("utf-8")
    return _u32(len(raw)) + raw


def encode_principal(principal_id, verifier, operations):
    parts = [_s(principal_id), _u32(32) + verifier, _u32(len(operations))]
    for operation in operations:
        parts.append(_s(operation))
    parts.append(_u32(1))
    for values in (CORPORA, (), LABELS):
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


def _payload(operations=SEARCH_OPERATIONS, principal_id=PRINCIPAL_ID,
             verifier=VERIFIER):
    principals = [(principal_id, verifier, operations)]
    documents = [(DOC_ID, [(REVISION_ID, SCOPE_DIGEST)])]
    return encode_policy(principals, documents)


def _reader(root):
    return capture.PolicyCaptureReader(str(root))


def _search_doc():
    return {
        "question": QUESTION,
        "corpus_ids": ["operator-manuals"],
        "product": "reservation-service",
        "product_version": "2",
        "limit": 5,
        "retrieval_mode": "contextual_hybrid_reranked",
    }


def _answer_doc():
    return {
        "question": QUESTION,
        "corpus_ids": ["operator-manuals"],
        "product": "reservation-service",
        "product_version": "2",
        "limit": 5,
        "retrieval_mode": "contextual_hybrid_reranked",
        "history": [
            ["user", "Kako podaljšam rezervacijo?"],
            ["assistant", "V meniju Nastavitve."],
        ],
        "response_language": "sl",
    }


def _raw(doc):
    return json.dumps(doc).encode("utf-8")


def _envelope(raw, request_id=REQUEST_ID, *, route=SEARCH, end, reader,
              supplied_bytes=SUPPLIED, ceiling=CEILING):
    return pra._admit_online_route_request_fixed_end(
        raw,
        request_id,
        route=route,
        end=end,
        reader=reader,
        supplied_bytes=supplied_bytes,
        body_ceiling_bytes=ceiling,
        max_result_count=MAX_RESULT_COUNT,
        supported_retrieval_modes=MODES,
        supported_response_languages=LANGUAGES,
    )


def _admission(tmp_path, name, *, route=SEARCH, principal_id=PRINCIPAL_ID,
               operations=SEARCH_OPERATIONS, end=None):
    payload = _payload(operations=operations, principal_id=principal_id)
    root = _make_root(tmp_path / name, 1, payload)
    reader = _reader(root)
    if end is None:
        end = time.monotonic() + 20.0
    raw = _raw(_search_doc() if route is SEARCH else _answer_doc())
    return reader, root, _envelope(raw, route=route, end=end, reader=reader)


def _concurrent_admissions(pool, envelopes, barrier_size):
    # Bounded deterministic concurrent witness: every caller starts at
    # one barrier and the slot cut decides; the outcome multiset is
    # deterministic regardless of scheduling.
    barrier = threading.Barrier(barrier_size)
    results = [None] * barrier_size
    errors = []

    def worker(index):
        try:
            _reader, _root, envelope = envelopes[index]
            barrier.wait(timeout=30)
            results[index] = psl.admit_serving_operation(envelope, pool)
        except BaseException as exc:  # witness guard, never swallowed below
            errors.append(exc)

    threads = [threading.Thread(target=worker, args=(i,))
               for i in range(barrier_size)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=60)
    assert not any(thread.is_alive() for thread in threads)
    assert errors == []
    return results


# ---------------------------------------------------------------- origins/API


def test_module_origin_is_assigned_worktree():
    # Derived from this test file's resolved physical location
    # (tests/unit/... -> worktree root / src), so a canonical transfer
    # or CI keeps the same fail-closed origin check.
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (psl, pra, rob, pooa, ppr, capture):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), "module origin outside assigned worktree"


def test_public_api_surface():
    assert psl.__all__ == [
        "ANSWER_LIMIT",
        "SLOT_OUTCOME_REASONS",
        "admit_serving_operation",
        "ServingOperationQueue",
        "ServingOperationSlot",
        "ServingOperationSlots",
        "ServingPendingItem",
        "ServingSlotOutcome",
    ]
    parameters = inspect.signature(psl.admit_serving_operation).parameters
    assert list(parameters) == ["admission", "pool"]
    for name in parameters:
        assert parameters[name].kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
    assert [field.name for field in dataclasses.fields(psl.ServingSlotOutcome)] == [
        "kind"]
    assert [field.name for field in dataclasses.fields(psl.ServingPendingItem)] == [
        "request_id", "end"]
    # The profile-constrained answer limit: one, never
    # operator-configured.
    assert psl.ANSWER_LIMIT == 1
    assert psl.SLOT_OUTCOME_REASONS == (
        "serving-slot-limit",
        "serving-slot-deadline-expired",
        "serving-slot-refused",
    )
    # The fixed outcome is a small frozen content-free value.
    with pytest.raises(dataclasses.FrozenInstanceError):
        psl.ServingSlotOutcome(LIMIT).kind = DEADLINE
    # The typed operator configuration refuses a non-finite or
    # non-positive limit.
    for total, per_principal in (
            (0, 1), (1, 0), (-1, 1), (1, True), (1.0, 1), ("1", 1), (1, None)):
        with pytest.raises(ValueError):
            psl.ServingOperationSlots(total, per_principal)
    for limit in (0, -1, True, 1.0, "1", None):
        with pytest.raises(ValueError):
            psl.ServingOperationQueue(limit)


# ------------------------------------------------------------ slot successes


def test_admitted_slot_success_single_recheck_and_redaction(tmp_path, monkeypatch):
    pool = psl.ServingOperationSlots(total=2, per_principal=2)
    reader, _root, envelope = _admission(tmp_path, "root",
                                         end=time.monotonic() + 20.0)
    real_read = reader.read_selection
    counts = {"read_selection": 0}

    def counting_read(*args, **kwargs):
        counts["read_selection"] += 1
        return real_read(*args, **kwargs)

    monkeypatch.setattr(reader, "read_selection", counting_read)
    result = psl.admit_serving_operation(envelope, pool)
    assert type(result) is psl.ServingOperationSlot
    assert repr(result) == "ServingOperationSlot(<redacted>)"
    assert PRINCIPAL_ID not in repr(result)
    # The one genuine recheck under the original budget: no extra
    # policy read or retry at this cut.
    assert counts["read_selection"] == 1
    assert pool._active == 1
    assert pool._principals == {PRINCIPAL_ID: 1}
    assert reader._latched is False
    # The enclosing route still owns the record: the original end is
    # preserved and the record is not latched.
    record = envelope.operation.admission
    assert record._invalid is False
    assert record._end == envelope.end
    result.release()
    assert pool._active == 0 and pool._principals == {}


def test_total_capacity_bounded_concurrent_witness(tmp_path):
    # The finite total is the only binding limit: exactly three owned
    # slots, three fixed content-free limit outcomes.
    pool = psl.ServingOperationSlots(total=3, per_principal=3)
    envelopes = [_admission(tmp_path, "p%d" % i, principal_id="principal-%d" % i)
                 for i in range(6)]
    results = _concurrent_admissions(pool, envelopes, 6)
    tokens = [o for o in results if type(o) is psl.ServingOperationSlot]
    limits = [o for o in results if type(o) is psl.ServingSlotOutcome]
    assert len(tokens) == 3 and len(limits) == 3
    assert all(outcome.kind == LIMIT for outcome in limits)
    assert pool._active == 3 and len(pool._principals) == 3
    for token in tokens:
        token.release()
    assert pool._active == 0 and pool._principals == {}


def test_principal_capacity_bounded_concurrent_witness(tmp_path):
    # The finite per-principal limit binds the same verified
    # principal: exactly one owned slot, two fixed content-free limit
    # outcomes.
    pool = psl.ServingOperationSlots(total=6, per_principal=1)
    envelopes = [_admission(tmp_path, "p%d" % i) for i in range(3)]
    results = _concurrent_admissions(pool, envelopes, 3)
    tokens = [o for o in results if type(o) is psl.ServingOperationSlot]
    limits = [o for o in results if type(o) is psl.ServingSlotOutcome]
    assert len(tokens) == 1 and len(limits) == 2
    assert all(outcome.kind == LIMIT for outcome in limits)
    assert pool._active == 1 and pool._principals == {PRINCIPAL_ID: 1}
    tokens[0].release()
    assert pool._active == 0 and pool._principals == {}


def test_answer_capacity_profile_limit_bounded_concurrent_witness(tmp_path):
    # The profile-constrained answer limit of one binds the answer
    # route even across distinct principals; the search operation is
    # unaffected by the answer limit.
    pool = psl.ServingOperationSlots(total=8, per_principal=8)
    answer_a = _admission(tmp_path, "answer-a", route=ANSWER,
                          principal_id="answer-a", operations=FULL_OPERATIONS)
    answer_b = _admission(tmp_path, "answer-b", route=ANSWER,
                          principal_id="answer-b", operations=FULL_OPERATIONS)
    search = _admission(tmp_path, "search", principal_id="search")
    results = _concurrent_admissions(pool,
                                     [answer_a, answer_b, search], 3)
    assert type(results[2]) is psl.ServingOperationSlot
    answer_outcomes = results[:2]
    assert sum(type(o) is psl.ServingOperationSlot
               for o in answer_outcomes) == 1
    assert sum(type(o) is psl.ServingSlotOutcome and o.kind == LIMIT
               for o in answer_outcomes) == 1
    assert pool._active == 2
    # Release the answer slot: a later independent answer caller
    # acquires the single admitted answer pipeline.
    for outcome in answer_outcomes:
        if type(outcome) is psl.ServingOperationSlot:
            outcome.release()
    assert pool._answer_active == 0
    late_answer = _admission(tmp_path, "answer-c", route=ANSWER,
                             principal_id="answer-c",
                             operations=FULL_OPERATIONS)
    late_token = psl.admit_serving_operation(late_answer[2], pool)
    assert type(late_token) is psl.ServingOperationSlot
    late_token.release()
    assert pool._active == 1
    for outcome in (results[2],):
        if type(outcome) is psl.ServingOperationSlot:
            outcome.release()
    assert pool._active == 0 and pool._principals == {}


# ------------------------------------------------- lifetime and cleanup


def test_release_after_actual_cleanup_clears_empty_principal(tmp_path):
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    _reader, _root, envelope = _admission(tmp_path, "root")
    token = psl.admit_serving_operation(envelope, pool)
    assert type(token) is psl.ServingOperationSlot
    assert pool._active == 1 and pool._principals == {PRINCIPAL_ID: 1}
    # The slot holds the actual owned operation lifetime: no
    # cancellation, slow cleanup or garbage collection makes capacity
    # available before the owner relinquishes it.
    blocked = psl.admit_serving_operation(
        _admission(tmp_path, "blocked", principal_id="principal-other")[2], pool)
    assert type(blocked) is psl.ServingSlotOutcome and blocked.kind == LIMIT
    # Actual cleanup: owned private scratch work, then the one owner
    # close.
    scratch = tmp_path / "cleanup" / "work"
    scratch.parent.mkdir(mode=0o700)
    scratch.write_bytes(b"synthetic-cleanup")
    assert scratch.read_bytes() == b"synthetic-cleanup"
    scratch.unlink()
    token.release()
    assert pool._active == 0
    # The principal's empty accounting entry is cleared.
    assert pool._principals == {}
    # Idempotent: the second close by the same owner is a no-op and
    # frees nothing (no underflow, no double clear).
    token.release()
    assert pool._active == 0 and pool._principals == {}
    # A later admission acquires the freed capacity.
    late_token = psl.admit_serving_operation(
        _admission(tmp_path, "late", principal_id="principal-other")[2], pool)
    assert type(late_token) is psl.ServingOperationSlot
    late_token.release()
    assert pool._active == 0 and pool._principals == {}


def test_cancellation_identity_and_older_owner_cannot_close_later_slot(tmp_path):
    pool = psl.ServingOperationSlots(total=2, per_principal=2)
    _r1, _root1, envelope_old = _admission(
        tmp_path, "old", principal_id="owner-old")
    _r2, _root2, envelope_new = _admission(
        tmp_path, "new", principal_id="owner-new")
    token_old = psl.admit_serving_operation(envelope_old, pool)
    token_new = psl.admit_serving_operation(envelope_new, pool)
    assert type(token_old) is psl.ServingOperationSlot
    assert type(token_new) is psl.ServingOperationSlot
    assert pool._active == 2
    # The cancellation of the older operation: the same owning token
    # is the identity that releases, after actual cleanup, and only
    # the older owner's own slot is relinquished.
    token_old.release()
    assert pool._active == 1
    assert pool._principals == {"owner-new": 1}
    # The older owner cannot close the later slot: the closed owner's
    # second closure is a no-op and never touches the later slot's
    # registration.
    token_old.release()
    assert pool._active == 1
    assert pool._principals == {"owner-new": 1}
    # The later slot is held until its own owner closes it.
    token_new.release()
    assert pool._active == 0 and pool._principals == {}


def test_copied_handle_leaves_live_capacity_intact(tmp_path):
    # The release is bound to the pool's actual live allocated handle
    # identity: a shallow copy of the nominal owner is not that
    # handle, so its closure leaves the real capacity and the
    # per-principal counters intact.
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    _reader, _root, envelope = _admission(tmp_path, "root")
    token = psl.admit_serving_operation(envelope, pool)
    assert type(token) is psl.ServingOperationSlot
    assert pool._active == 1 and pool._principals == {PRINCIPAL_ID: 1}
    copied = copy.copy(token)
    copied.release()
    assert pool._active == 1 and pool._principals == {PRINCIPAL_ID: 1}
    # The actual live handle releases exactly once after actual
    # cleanup, and only once.
    token.release()
    assert pool._active == 0 and pool._principals == {}
    token.release()
    copied.release()
    assert pool._active == 0 and pool._principals == {}
    # A later admission acquires the freed capacity.
    late = psl.admit_serving_operation(
        _admission(tmp_path, "late", principal_id="principal-late")[2], pool)
    assert type(late) is psl.ServingOperationSlot
    late.release()
    assert pool._active == 0 and pool._principals == {}


# ------------------------------------------------------- own-end cuts


def test_spent_end_deadline_before_downstream_work(tmp_path, monkeypatch):
    clock = {"now": time.monotonic()}
    monkeypatch.setattr(time, "monotonic", lambda: clock["now"])
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    reader, _root, envelope = _admission(tmp_path, "root",
                                         end=clock["now"] + 5.0)
    real_read = reader.read_selection
    counts = {"read_selection": 0}

    def counting_read(*args, **kwargs):
        counts["read_selection"] += 1
        return real_read(*args, **kwargs)

    monkeypatch.setattr(reader, "read_selection", counting_read)
    # A spent end: the bounded private outcome before downstream
    # work -- no recheck, no allocation, no capacity.
    clock["now"] = envelope.end + 1.0
    outcome = psl.admit_serving_operation(envelope, pool)
    assert type(outcome) is psl.ServingSlotOutcome
    assert outcome.kind == DEADLINE
    assert counts["read_selection"] == 0
    assert pool._active == 0 and pool._principals == {}


def test_sub_floor_remaining_budget_stays_generic(tmp_path, monkeypatch):
    clock = {"now": time.monotonic()}
    monkeypatch.setattr(time, "monotonic", lambda: clock["now"])
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    _reader, _root, envelope = _admission(tmp_path, "root",
                                          end=clock["now"] + 5.0)
    # A positive duration below the reader's one millisecond floor:
    # the established ambiguous observation refusal, never a definite
    # expiry, since the original end itself has not crossed.
    clock["now"] = envelope.end - 0.0005
    outcome = psl.admit_serving_operation(envelope, pool)
    assert type(outcome) is psl.ServingSlotOutcome
    assert outcome.kind == REFUSED
    assert pool._active == 0 and pool._principals == {}


def test_final_admission_cut_crossing_rolls_back(tmp_path, monkeypatch):
    clock = {"now": time.monotonic()}
    monkeypatch.setattr(time, "monotonic", lambda: clock["now"])
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    _reader, _root, envelope = _admission(tmp_path, "root",
                                          end=clock["now"] + 5.0)
    real_enter = pool._enter

    def enter_then_cross(principal_id, route):
        token = real_enter(principal_id, route)
        clock["now"] = envelope.end + 1.0
        return token

    monkeypatch.setattr(pool, "_enter", enter_then_cross)
    # The original end crossed after the allocation, before the owned
    # slot can escape: no usable slot is delivered and the late
    # allocation is rolled back.
    outcome = psl.admit_serving_operation(envelope, pool)
    assert type(outcome) is psl.ServingSlotOutcome
    assert outcome.kind == DEADLINE
    assert pool._active == 0 and pool._principals == {}


def test_invalid_bound_record_generic_refused(tmp_path, monkeypatch):
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    # An observed changed selection latches the record invalid
    # permanently: the one genuine recheck refuses and the cut
    # releases the generic refused cause, no slot.
    _reader, root, envelope = _admission(tmp_path, "root")
    _replace_selection(root, 2, _payload())
    outcome = psl.admit_serving_operation(envelope, pool)
    assert type(outcome) is psl.ServingSlotOutcome and outcome.kind == REFUSED
    assert envelope.operation.admission._invalid is True
    assert pool._active == 0 and pool._principals == {}
    # A latched record refuses without a further reader call.
    reader, _root, envelope2 = _admission(tmp_path, "root2")
    record = envelope2.operation.admission
    object.__setattr__(record, "_invalid", True)
    real_read = reader.read_selection
    counts = {"read_selection": 0}

    def counting_read(*args, **kwargs):
        counts["read_selection"] += 1
        return real_read(*args, **kwargs)

    monkeypatch.setattr(reader, "read_selection", counting_read)
    outcome2 = psl.admit_serving_operation(envelope2, pool)
    assert type(outcome2) is psl.ServingSlotOutcome and outcome2.kind == REFUSED
    assert counts["read_selection"] == 0
    assert pool._active == 0 and pool._principals == {}


def test_changed_binding_generic_refused(tmp_path):
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    _reader, _root, envelope = _admission(tmp_path, "root")
    record = envelope.operation.admission
    # The exact route: the owner-chosen fixed operation binding must
    # match the trusted route -- a substituted binding refuses.
    wrong_binding = pra.OnlineRouteAdmission(
        request_id=REQUEST_ID,
        route=SEARCH,
        request=envelope.request,
        operation=pooa.OnlineOperationAdmission(record, ANSWER_OPERATIONS),
        end=envelope.end,
    )
    assert psl.admit_serving_operation(wrong_binding, pool).kind == REFUSED
    # The original recorded end: the bound record's recorded end must
    # equal the envelope end.
    wrong_end = pra.OnlineRouteAdmission(
        request_id=REQUEST_ID,
        route=SEARCH,
        request=envelope.request,
        operation=envelope.operation,
        end=envelope.end + 1.0,
    )
    assert psl.admit_serving_operation(wrong_end, pool).kind == REFUSED
    # The exact request shape for the trusted route.
    _reader_a, _root_a, answer_env = _admission(
        tmp_path, "answer", route=ANSWER, principal_id="answer",
        operations=FULL_OPERATIONS)
    wrong_shape = pra.OnlineRouteAdmission(
        request_id=REQUEST_ID,
        route=SEARCH,
        request=answer_env.request,
        operation=envelope.operation,
        end=envelope.end,
    )
    assert psl.admit_serving_operation(wrong_shape, pool).kind == REFUSED
    # The bounded server request identity.
    for bad_id in ("", 5, "x" * 129):
        bad_identity = pra.OnlineRouteAdmission(
            request_id=bad_id,
            route=SEARCH,
            request=envelope.request,
            operation=envelope.operation,
            end=envelope.end,
        )
        assert psl.admit_serving_operation(bad_identity, pool).kind == REFUSED
    # A foreign pool object or envelope refuses before any downstream
    # work.
    assert psl.admit_serving_operation(envelope, object()).kind == REFUSED
    assert psl.admit_serving_operation(object(), pool).kind == REFUSED
    assert pool._active == 0 and pool._principals == {}


def test_finite_overrange_stored_end_stays_generic(tmp_path, monkeypatch):
    clock = {"now": time.monotonic()}
    monkeypatch.setattr(time, "monotonic", lambda: clock["now"])
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    reader, _root, envelope = _admission(tmp_path, "root",
                                         end=clock["now"] + 5.0)
    record = envelope.operation.admission
    real_read = reader.read_selection
    counts = {"read_selection": 0}

    def counting_read(*args, **kwargs):
        counts["read_selection"] += 1
        return real_read(*args, **kwargs)

    monkeypatch.setattr(reader, "read_selection", counting_read)
    # The bounded remaining duration is compared before any numeric
    # conversion: a finite stored end far over the existing
    # whole-request ceiling stays the established ambiguous
    # observation refusal -- no OverflowError escapes, no policy
    # read, no slot.
    for tampered_end in (clock["now"] + 40.0, 1.0e308):
        object.__setattr__(record, "_end", tampered_end)
        tampered = pra.OnlineRouteAdmission(
            request_id=REQUEST_ID,
            route=SEARCH,
            request=envelope.request,
            operation=envelope.operation,
            end=tampered_end,
        )
        outcome = psl.admit_serving_operation(tampered, pool)
        assert type(outcome) is psl.ServingSlotOutcome
        assert outcome.kind == REFUSED
        assert counts["read_selection"] == 0
        assert pool._active == 0 and pool._principals == {}


def test_final_admission_cut_applies_to_full_limit_outcome(tmp_path,
                                                           monkeypatch):
    clock = {"now": time.monotonic()}
    monkeypatch.setattr(time, "monotonic", lambda: clock["now"])
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    _r1, _root1, envelope1 = _admission(tmp_path, "root",
                                        end=clock["now"] + 5.0)
    holder = psl.admit_serving_operation(envelope1, pool)
    assert type(holder) is psl.ServingOperationSlot
    _r2, _root2, envelope2 = _admission(tmp_path, "root2",
                                        end=clock["now"] + 5.0)
    real_enter = pool._enter

    def enter_then_cross(principal_id, route):
        result = real_enter(principal_id, route)
        clock["now"] = envelope2.end + 1.0
        return result

    monkeypatch.setattr(pool, "_enter", enter_then_cross)
    # The strict end applies to the full-limit outcome as well as a
    # usable slot at this cut: a definite observed crossing of the
    # original end at the final admission cut releases no limit
    # outcome, and the first holder's capacity is untouched.
    outcome = psl.admit_serving_operation(envelope2, pool)
    assert type(outcome) is psl.ServingSlotOutcome
    assert outcome.kind == DEADLINE
    assert pool._active == 1 and pool._principals == {PRINCIPAL_ID: 1}
    holder.release()
    assert pool._active == 0 and pool._principals == {}


def test_latched_or_drifted_record_after_bounded_lock_wait(tmp_path,
                                                           monkeypatch):
    # The original admission and the invalid latch are reconfirmed at
    # the owned slot cut after the bounded lock wait, without adding
    # policy observation inside the pool lock: a latched record or a
    # drifted recorded end receives no usable slot, the late
    # allocation is rolled back, and the cut stays the generic
    # refused cause.
    for name, mutate in (
            ("latch", lambda record: object.__setattr__(record,
                                                        "_invalid", True)),
            ("drift", lambda record: object.__setattr__(
                record, "_end", record._end + 1.0)),
    ):
        clock = {"now": time.monotonic()}
        monkeypatch.setattr(time, "monotonic", lambda: clock["now"])
        pool = psl.ServingOperationSlots(total=1, per_principal=1)
        reader, _root, envelope = _admission(
            tmp_path, "root-" + name, end=clock["now"] + 5.0)
        record = envelope.operation.admission
        real_enter = pool._enter

        def enter_then_mutate(principal_id, route, _mutate=mutate):
            token = real_enter(principal_id, route)
            # The enclosing route's own concurrent observation
            # changes the record during the bounded lock wait.
            _mutate(record)
            return token

        monkeypatch.setattr(pool, "_enter", enter_then_mutate)
        real_read = reader.read_selection
        counts = {"read_selection": 0}

        def counting_read(*args, **kwargs):
            counts["read_selection"] += 1
            return real_read(*args, **kwargs)

        monkeypatch.setattr(reader, "read_selection", counting_read)
        outcome = psl.admit_serving_operation(envelope, pool)
        assert type(outcome) is psl.ServingSlotOutcome
        assert outcome.kind == REFUSED
        # No policy observation was added inside the pool lock: the
        # one recheck of the cut is the only reader call.
        assert counts["read_selection"] == 1
        assert pool._active == 0 and pool._principals == {}


def test_swapped_operation_at_lock_boundary_releases_no_slot(tmp_path,
                                                            monkeypatch):
    # The route's captured operation changes to another genuine
    # operation at the lock boundary: the original captured record
    # retains its end and remains valid, and without the
    # live-binding confirmation the candidate still returned a live
    # slot.  The cut retains the exact original route, admitted
    # request reference, operation, policy record, request ID and
    # original end that the genuine observation covered and confirms
    # those live bindings under the pool lock before allocation and
    # before delivering a usable slot, so the swap releases no slot
    # and the late allocation is rolled back.
    pool = psl.ServingOperationSlots(total=2, per_principal=2)
    _reader, _root, envelope = _admission(tmp_path, "root")
    _reader_o, _root_o, other = _admission(
        tmp_path, "other", principal_id="principal-other")
    original_record = envelope.operation.admission
    real_enter = pool._enter

    def enter_then_swap(principal_id, route):
        token = real_enter(principal_id, route)
        object.__setattr__(envelope, "operation", other.operation)
        return token

    monkeypatch.setattr(pool, "_enter", enter_then_swap)
    outcome = psl.admit_serving_operation(envelope, pool)
    assert type(outcome) is psl.ServingSlotOutcome
    assert outcome.kind == REFUSED
    # The original captured record retains its end and remains valid.
    assert original_record._invalid is False
    assert original_record._end == envelope.end
    assert pool._active == 0 and pool._principals == {}
    # The same swap at the lock boundary, before allocation: the
    # live bindings fail under the pool lock before any allocation,
    # no slot is delivered and no capacity is held.
    shared_end = time.monotonic() + 20.0
    pool2 = psl.ServingOperationSlots(total=2, per_principal=2)
    _reader3, _root3, envelope3 = _admission(tmp_path, "root3",
                                             end=shared_end)
    _reader4, _root4, other4 = _admission(tmp_path, "other4",
                                          principal_id="principal-other4",
                                          end=shared_end)
    real_lock = pool2._lock

    class _boundary_lock:
        def acquire(self, *args, **kwargs):
            acquired = real_lock.acquire(*args, **kwargs)
            if acquired:
                # The route's captured operation changes to another
                # genuine operation at the lock boundary.
                object.__setattr__(envelope3, "operation",
                                   other4.operation)
            return acquired

        def release(self, *args, **kwargs):
            return real_lock.release(*args, **kwargs)

    monkeypatch.setattr(pool2, "_lock", _boundary_lock())
    outcome2 = psl.admit_serving_operation(envelope3, pool2)
    assert type(outcome2) is psl.ServingSlotOutcome
    assert outcome2.kind == REFUSED
    assert pool2._active == 0 and pool2._principals == {}


# ------------------------------------------ busy actual lock, real wait


def test_busy_actual_lock_under_different_caller_finite_end(tmp_path):
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    release_event = threading.Event()
    holding = threading.Event()

    def holder():
        # A different caller holding the pool's actual lock.
        pool._lock.acquire()
        holding.set()
        release_event.wait(timeout=10)
        pool._lock.release()

    thread = threading.Thread(target=holder)
    thread.start()
    assert holding.wait(timeout=5)
    # The caller's finite end: the actual slot lock acquisition is
    # bounded by the original end, and the definite observed expiry
    # during the acquisition releases no slot and holds no capacity.
    end = time.monotonic() + 0.4
    _reader, _root, envelope = _admission(tmp_path, "waiter", end=end)
    outcome = psl.admit_serving_operation(envelope, pool)
    release_event.set()
    thread.join(timeout=10)
    assert not thread.is_alive()
    assert type(outcome) is psl.ServingSlotOutcome
    assert outcome.kind == DEADLINE
    assert pool._active == 0 and pool._principals == {}
    # The later independent caller's successful acquisition.
    token = psl.admit_serving_operation(_admission(tmp_path, "later")[2], pool)
    assert type(token) is psl.ServingOperationSlot
    token.release()
    assert pool._active == 0 and pool._principals == {}


# ------------------------------------------------------- pending queue


def test_pending_queue_same_identity_original_end_and_own_limit(tmp_path):
    _reader, _root, envelope = _admission(tmp_path, "root")
    queue = psl.ServingOperationQueue(2)
    # The same request identity and the original end are carried.
    item = queue.enqueue(envelope.request_id, envelope.end)
    assert type(item) is psl.ServingPendingItem
    assert item.request_id == REQUEST_ID
    assert item.end == envelope.end
    assert repr(item) == "ServingPendingItem(<redacted>)"
    assert REQUEST_ID not in repr(item)
    second = queue.enqueue("req-q-2", time.monotonic() + 20.0)
    assert type(second) is psl.ServingPendingItem and len(queue) == 2
    # The queue accounts for its own finite limit, distinct from the
    # slot pool's limits.
    third = queue.enqueue("req-q-3", time.monotonic() + 20.0)
    assert type(third) is psl.ServingSlotOutcome and third.kind == LIMIT
    assert len(queue) == 2
    # The oldest item is carried first, intact.
    assert queue.pop() is item
    assert queue.pop() is second
    assert queue.pop() is None and len(queue) == 0
    # A spent end refuses before any queue work.
    spent = queue.enqueue("req-q-4", time.monotonic() - 1.0)
    assert type(spent) is psl.ServingSlotOutcome and spent.kind == DEADLINE
    # A malformed identity or end refuses.
    assert queue.enqueue("", time.monotonic() + 20.0).kind == REFUSED
    assert queue.enqueue("req-q-5", 20).kind == REFUSED
    assert queue.enqueue("req-q-6", float("nan")).kind == REFUSED
    assert len(queue) == 0


def test_occupied_queue_lock_bounded_by_original_end(tmp_path):
    queue = psl.ServingOperationQueue(1)
    release_event = threading.Event()
    holding = threading.Event()

    def holder():
        # A different caller holding the queue's actual lock.
        queue._lock.acquire()
        holding.set()
        release_event.wait(timeout=10)
        queue._lock.release()

    thread = threading.Thread(target=holder)
    thread.start()
    assert holding.wait(timeout=5)
    # The item's original end bounds the actual enqueue lock: the
    # definite observed expiry during the acquisition publishes no
    # new item and leaves occupancy unchanged.
    end = time.monotonic() + 0.4
    outcome = queue.enqueue("req-occupied", end)
    release_event.set()
    thread.join(timeout=10)
    assert not thread.is_alive()
    assert type(outcome) is psl.ServingSlotOutcome
    assert outcome.kind == DEADLINE
    assert len(queue) == 0
    # The later independent caller with a live end enqueues
    # successfully.
    item = queue.enqueue("req-later", time.monotonic() + 20.0)
    assert type(item) is psl.ServingPendingItem
    assert item.request_id == "req-later"
    assert queue.pop() is item and len(queue) == 0


def test_queue_overrange_finite_end_stays_generic():
    queue = psl.ServingOperationQueue(1)
    # The queue's finite remaining duration is admitted against the
    # existing whole-request ceiling before calculating the actual
    # lock timeout: a finite end far over the ceiling returns the
    # bounded generic refusal, no OverflowError, occupancy unchanged.
    for overrange_end in (time.monotonic() + 40.0, 1.0e308):
        outcome = queue.enqueue("req-overrange", overrange_end)
        assert type(outcome) is psl.ServingSlotOutcome
        assert outcome.kind == REFUSED
        assert len(queue) == 0
    # The definite spent-end result is preserved.
    spent = queue.enqueue("req-spent", time.monotonic() - 1.0)
    assert type(spent) is psl.ServingSlotOutcome and spent.kind == DEADLINE
    assert len(queue) == 0
    # A live end under the ceiling still enqueues and pops intact.
    item = queue.enqueue("req-live", time.monotonic() + 20.0)
    assert type(item) is psl.ServingPendingItem
    assert queue.pop() is item and len(queue) == 0


# ------------------------------------------------------------ redaction


def test_no_content_in_outcomes_or_states(tmp_path):
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    _reader, _root, envelope = _admission(tmp_path, "root")
    token = psl.admit_serving_operation(envelope, pool)
    # No principal, request or question material leaves any owner or
    # outcome in any representation.
    for outcome in (psl.ServingSlotOutcome(LIMIT),
                    psl.ServingSlotOutcome(DEADLINE),
                    psl.ServingSlotOutcome(REFUSED)):
        rendered = repr(outcome)
        assert PRINCIPAL_ID not in rendered
        assert QUESTION not in rendered
        assert REQUEST_ID not in rendered
    assert PRINCIPAL_ID not in repr(token)
    assert PRINCIPAL_ID not in repr(pool)
    assert PRINCIPAL_ID not in repr(envelope)
    queue = psl.ServingOperationQueue(1)
    item = queue.enqueue(REQUEST_ID, envelope.end)
    assert REQUEST_ID not in repr(queue)
    assert REQUEST_ID not in repr(item)
    token.release()
    assert pool._active == 0 and pool._principals == {}
