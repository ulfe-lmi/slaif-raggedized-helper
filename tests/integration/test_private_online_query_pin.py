"""Bounded owned enriched pin start witnesses from the exact
factory-produced online search or answer route admission (objective
014, PAR-014-ONLINE-QUERY-PIN-A).

The one private owned enriched pin start
(``raw_snapshot_pin.PinOwner._acquire_admitted_online_route``),
before normal query work, takes the exact factory-produced online
route admission of
``private_online_route_admission._admit_online_route_request_fixed_end``
over already opened, approved stores: the route binds its own exact
trusted operation pair - the already witnessed search or answer
binding, including sources:read - to the matched current selected
principal under the original absolute end, the operator-owned
profile supplies the configured original and derived stores, the
approved enriched loader context, the selected snapshot identity and
generation, and the request supplies none of those.  The focused
witnesses reuse the reviewed retained source test setup of
``test_private_citation_source`` directly (the actual staged enriched
worlds over the shared verified blob, the trusted fixture policy and
the reader counting) and the exact current search plus sources:read
and answer plus sources:read policy admissions of the real route
entry over the same selected enriched publication: the authorized
route admission starts the owned enriched pin with the exact held
pointer and data under the same absolute end, with real protected
boundary observations and the preserved owner state and cleanup; a
source-only principal, a malformed route authority (its bounded
finite end mismatch and its detached route authority included), a
changed current policy or expected pointer, late completed work and
a bounded first-load failure each release no usable pin, with the
recorded cleanup and pre-load effects.  The pin start performs no
query, model, scoring, reranker or source release; its only
original I/O is the bounded verified original read of the two
protected full loads, exactly the legacy enriched route's read
profile over the same selected snapshot, and the current legacy raw
and enriched pin behavior is unchanged.  All synthetic and offline:
the owned 127.0.0.1 loopback, the cached synthetic native fixture
and the existing retained original test setup are the only
execution; no canonical, live, supplied-policy or service resource
is touched and no production hook is added.  Baseline NOT_RUN.
DHA NONE.
"""

import dataclasses
import json
import os
import time
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_private_citation_source import (  # noqa: E402
    CORPORA,
    DOC_ID,
    LABELS,
    PRINCIPAL_ID,
    SUPPLIED,
    VERIFIER,
    _acquire,
    _counts,
    _documents,
    _forbidden_session,
    _install_policy,
    _owners,
    _publish_selection,
    _reader,
    _read_trace,
    _stage,
    cited_world,  # noqa: F401
    encode_policy,
    v2,
)
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    final_id_of,
    publish,
    readback,
    select,
    tree,
)
from test_enriched_snapshot_file_builder_composition import (  # noqa: E402
    econtext,
)
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_raw_snapshot_directory_composition import (  # noqa: F401
    restore_owned_directories,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    private_online_operation_admission as pooa,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_request as por,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_request_body as rob,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_route_admission as pra,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_capture as capture,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_request as ppr,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_directory as directory,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_file_builder as bfb,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_selection as selection,
)
from slaif_raggedized_helper import (  # noqa: E402
    supplied_policy as sp,
)
from slaif_raggedized_helper import (  # noqa: E402
    supplied_policy_wire as spw,
)

SEARCH_OPERATIONS = ("search", "sources:read")
ANSWER_OPERATIONS = ("answer", "sources:read")
FULL_OPERATIONS = ("answer", "search", "sources:read")
SOURCE_ONLY_OPERATIONS = ("sources:read",)
SEARCH_PRINCIPAL = ("query-pin-search", VERIFIER, SEARCH_OPERATIONS,
                    CORPORA, (), LABELS)
ANSWER_PRINCIPAL = ("query-pin-answer", VERIFIER, FULL_OPERATIONS,
                    CORPORA, (), LABELS)
SOURCE_ONLY_PRINCIPAL = (PRINCIPAL_ID, VERIFIER, SOURCE_ONLY_OPERATIONS,
                         CORPORA, (), LABELS)
REQUEST_ID = "req-query-pin-1"
QUESTION = "Kako podaljšam rezervacijo za različico 2?"
MODES = frozenset({"contextual_hybrid_reranked", "lexical"})
LANGUAGES = frozenset({"sl", "en"})
MAX_RESULT_COUNT = 10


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


def _install_counting(monkeypatch, reader, counts):
    # Counting wrappers over the online operation admission's exact
    # phase seams that delegate the real functions at the intended
    # boundaries; the real bound methods are always taken from the
    # class, so reinstalls never wrap a prior wrapper.  No
    # production hook is added.
    real_capture = capture.PolicyCaptureReader.capture.__get__(reader, type(reader))
    real_read_selection = capture.PolicyCaptureReader.read_selection.__get__(
        reader, type(reader))
    real_admit = spw.admit_policy_bytes
    real_match = sp._match_supplied_observed

    def counting_capture(*args, **kwargs):
        counts["capture"] += 1
        return real_capture(*args, **kwargs)

    def counting_read_selection(*args, **kwargs):
        counts["read_selection"] += 1
        return real_read_selection(*args, **kwargs)

    def counting_admit(data):
        counts["admit"] += 1
        return real_admit(data)

    def counting_match(policy, supplied_bytes, operations):
        counts["match"] += 1
        counts["match_operations"].append(tuple(operations))
        return real_match(policy, supplied_bytes, operations)

    monkeypatch.setattr(reader, "capture", counting_capture)
    monkeypatch.setattr(reader, "read_selection", counting_read_selection)
    monkeypatch.setattr(pooa, "admit_policy_bytes", counting_admit)
    monkeypatch.setattr(pooa, "_match_supplied_observed", counting_match)


def _policy_world(tmp_path, monkeypatch, name, principal, w):
    # One genuine current-policy world: the real current-policy
    # writer installs the exact admitted wire bytes at their
    # immutable digest name, the trusted-writer selection
    # publication names generation one, and the trusted reader with
    # its exact phase counting is returned.
    root, payload = _install_policy(tmp_path, name, [principal],
                                    _documents(w["worlds"], (0, 1)))
    _publish_selection(root, 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    return root, payload, reader, counts


def _world_setup(w, tmp_path, monkeypatch, policy_name, principal):
    # The locked synthetic setup shared by every witness: one actual
    # staged enriched world under its own root, the genuine
    # current-policy world for the admitted principal, and the first
    # owned enriched pin over the same selected snapshot.
    da, db = w["worlds"]
    root_a = tmp_path / "enriched-root-a"
    root_a.mkdir(mode=0o700)
    final_a = _stage(da, root_a)
    root, payload, reader, counts = _policy_world(
        tmp_path, monkeypatch, policy_name, principal, w)
    owner_a = _acquire(da, root_a, final_a, [v2.POLICY])
    return da, db, root_a, final_a, root, payload, reader, counts, owner_a


def _route_admission(doc, reader, route, end):
    # The exact factory-produced private route admission over the
    # real body parser, the real typed owner and the real fixed-end
    # typed online operation admission with the trusted route's
    # exact required operations.
    raw = json.dumps(doc).encode("utf-8")
    return pra._admit_online_route_request_fixed_end(
        raw,
        REQUEST_ID,
        route=route,
        end=end,
        reader=reader,
        supplied_bytes=SUPPLIED,
        body_ceiling_bytes=len(raw),
        max_result_count=MAX_RESULT_COUNT,
        supported_retrieval_modes=MODES,
        supported_response_languages=LANGUAGES,
    )


def _route_start(owner, d, root, route_admission, snapshot_id, generation=1):
    # The one private owned enriched pin start, before normal query
    # work: the operator-owned profile supplies the exact selected
    # identity and generation, the stores and the existing bounded
    # admitted resource configuration; the admission supplies the
    # one original end and the request supplies none of those.
    owner._acquire_admitted_online_route(
        route_admission,
        d["store"],
        d["derived"],
        str(root),
        expected_snapshot_id=snapshot_id,
        expected_generation=generation,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )


def _counting_full_loads(monkeypatch):
    # Count every genuine nested full load through the actual
    # enriched directory reader seam, delegating to the real reader.
    loads = {"full": 0}
    real_load = directory.load_enriched_directory

    def counting_load(*args, **kwargs):
        loads["full"] += 1
        return real_load(*args, **kwargs)

    monkeypatch.setattr(directory, "load_enriched_directory", counting_load)
    return loads


def _legacy_read_profile(da, root_a, final_a, monkeypatch, reads):
    # The reviewed legacy enriched route's bounded verified
    # original reads over the same selected snapshot: the exact
    # profile the new route must match, on the loaded revision
    # only.
    before_x = len(reads)
    owner_x = _acquire(da, root_a, final_a, [v2.POLICY])
    legacy_reads = reads[before_x:]
    assert len(legacy_reads) == 4
    assert all(
        revision_id == da["revision"].revision_id
        for revision_id, _ in legacy_reads
    )
    owner_x.close()
    assert owner_x.state == "CLOSED"
    return legacy_reads


def test_search_route_admission_starts_owned_enriched_pin(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    da, db, root_a, final_a, root, payload, reader, counts, owner_a = _world_setup(
        w, tmp_path, monkeypatch, "policy-search", SEARCH_PRINCIPAL)
    end = time.monotonic() + 20.0
    admission = _route_admission(
        _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
    try:
        # The exact factory-produced bounded envelope: the trusted
        # server request identity, the chosen route, the admitted
        # immutable fields, the exact bounded policy operation
        # admission and the original end, preserved with no
        # relative reset.
        assert type(admission) is pra.OnlineRouteAdmission
        assert admission.request_id == REQUEST_ID
        assert admission.route is rob.OnlineRoute.SEARCH
        assert type(admission.request) is por.OnlineSearchRequest
        assert admission.request.question == QUESTION
        assert admission.end == end
        operation = admission.operation
        assert type(operation) is pooa.OnlineOperationAdmission
        assert operation.required_operations == SEARCH_OPERATIONS
        record = operation.admission
        assert type(record) is ppr.PolicyRequestAdmission
        # The record is bound to the matched current selected
        # principal: its full granted operations are the search
        # world's exact search pair, under the same one end.
        assert record.principal_id == "query-pin-search"
        assert record.operations == SEARCH_OPERATIONS
        assert record._end == end
        assert record._owner_pid == os.getpid()
        assert record._invalid is False
        # One genuine full view cycle of the route entry: one
        # capture, one decode, one genuine match for the exact
        # trusted route pair and one fresh selected reread.
        assert counts == {
            "capture": 1,
            "read_selection": 1,
            "admit": 1,
            "match": 1,
            "match_operations": [SEARCH_OPERATIONS],
        }
        reads = _read_trace(w, monkeypatch)
        legacy_reads = _legacy_read_profile(da, root_a, final_a, monkeypatch, reads)
        loads = _counting_full_loads(monkeypatch)
        # The one private owned enriched pin start from the exact
        # factory-produced route admission, before normal query
        # work.
        owner2 = pin.PinOwner()
        _route_start(owner2, da, root_a, admission, final_a, generation=1)
        # The three bounded genuine reobservations of the same
        # exact legacy record under the unchanged original end -
        # after the locked pointer comparison and before the first
        # full load, before the second full load, and at the final
        # handoff - add selected rereads only: no new current
        # policy cycle.
        assert counts == {
            "capture": 1,
            "read_selection": 4,
            "admit": 1,
            "match": 1,
            "match_operations": [SEARCH_OPERATIONS],
        }
        # The exact held pointer and data, equal to the first
        # owner's held result over the same selected snapshot,
        # under the same absolute end as the admission's own.
        assert owner2.state == "ACTIVE"
        assert owner2.value.pointer.snapshot_id == final_a
        assert owner2.value.pointer.generation == 1
        assert owner2.value.pointer == owner_a.value.pointer
        assert owner2.value.data.snapshot_id == final_a
        assert owner2.value.data == owner_a.value.data
        assert owner2.op.end == end
        assert owner2.op.end == record._end
        # The two genuine protected full loads perform exactly the
        # same bounded verified original reads as the legacy route
        # and no other original I/O: the pin start performs no
        # query, model, scoring, reranker or source release.
        assert loads["full"] == 2
        assert reads == legacy_reads * 2
        # The factory-produced route authority is preserved for the
        # next owner to consume: not latched and still usable under
        # the same one end, by one genuine selected reread only.
        assert record._invalid is False
        assert record.recheck(deadline_ms=30000) is True
        assert counts["read_selection"] == 5
        # The preserved owner state and cleanup: the held
        # revalidation still serves the same validated data, and
        # the close releases the state machine exactly.
        assert owner2.check() == owner2.value
        owner2.close()
        assert owner2.state == "CLOSED"
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_answer_route_admission_starts_owned_enriched_pin(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    da, db, root_a, final_a, root, payload, reader, counts, owner_a = _world_setup(
        w, tmp_path, monkeypatch, "policy-answer", ANSWER_PRINCIPAL)
    end = time.monotonic() + 20.0
    admission = _route_admission(
        _answer_doc(), reader, rob.OnlineRoute.ANSWER, end)
    try:
        # The exact factory-produced bounded envelope for the
        # answer route over the same selected enriched
        # publication.
        assert type(admission) is pra.OnlineRouteAdmission
        assert admission.request_id == REQUEST_ID
        assert admission.route is rob.OnlineRoute.ANSWER
        assert type(admission.request) is por.OnlineAnswerRequest
        assert admission.end == end
        operation = admission.operation
        assert type(operation) is pooa.OnlineOperationAdmission
        assert operation.required_operations == ANSWER_OPERATIONS
        record = operation.admission
        assert type(record) is ppr.PolicyRequestAdmission
        # The record's operations field is the full granted tuple,
        # so the immutable owner binding is what distinguishes the
        # answer route requirement from the answer world's broader
        # grants, at the same end.
        assert record.principal_id == "query-pin-answer"
        assert record.operations == FULL_OPERATIONS
        assert record._end == end
        assert record._owner_pid == os.getpid()
        assert record._invalid is False
        assert counts == {
            "capture": 1,
            "read_selection": 1,
            "admit": 1,
            "match": 1,
            "match_operations": [ANSWER_OPERATIONS],
        }
        reads = _read_trace(w, monkeypatch)
        legacy_reads = _legacy_read_profile(da, root_a, final_a, monkeypatch, reads)
        loads = _counting_full_loads(monkeypatch)
        owner2 = pin.PinOwner()
        _route_start(owner2, da, root_a, admission, final_a, generation=1)
        # The three bounded genuine reobservations of the same
        # exact legacy record under the unchanged original end,
        # with the exact held pointer and data over the same
        # selected snapshot.
        assert counts == {
            "capture": 1,
            "read_selection": 4,
            "admit": 1,
            "match": 1,
            "match_operations": [ANSWER_OPERATIONS],
        }
        assert owner2.state == "ACTIVE"
        assert owner2.value.pointer.snapshot_id == final_a
        assert owner2.value.pointer.generation == 1
        assert owner2.value.pointer == owner_a.value.pointer
        assert owner2.value.data == owner_a.value.data
        assert owner2.op.end == end
        assert owner2.op.end == record._end
        assert loads["full"] == 2
        assert reads == legacy_reads * 2
        assert record._invalid is False
        assert owner2.check() == owner2.value
        owner2.close()
        assert owner2.state == "CLOSED"
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_source_only_principal_releases_no_route_admission_or_pin(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    da, db, root_a, final_a, root, payload, reader, counts, owner_a = _world_setup(
        w, tmp_path, monkeypatch, "policy-src", SOURCE_ONLY_PRINCIPAL)
    reads = _read_trace(w, monkeypatch)
    try:
        # The exact factory-produced route entry refuses the
        # source-only principal before it can yield any usable
        # route admission: one genuine capture and decode, one
        # genuine match for the exact trusted search pair that the
        # principal does not grant and the current selected-policy
        # equality reread that keeps the denial specific - no
        # record and no admission, so no usable pin can be
        # started from it.
        with pytest.raises(pra.OnlineRouteRefused) as excinfo:
            _route_admission(
                _search_doc(), reader, rob.OnlineRoute.SEARCH,
                time.monotonic() + 20.0)
        value = excinfo.value
        assert value.args == ("online route request refused",)
        assert value.reason == pooa._OPERATION_DENIED
        assert value.field is None
        assert value.__cause__ is None and value.__context__ is None
        assert counts == {
            "capture": 1,
            "read_selection": 1,
            "admit": 1,
            "match": 1,
            "match_operations": [SEARCH_OPERATIONS],
        }
        assert reads == []
        # A route authority whose bound granted operations are
        # source-only releases no usable pin at the pin start
        # itself.  A second policy world over the same selected
        # snapshot supplies the exact legacy record; the tampered
        # authority binds the exact trusted search pair to a
        # record whose full granted operations are source-only.
        root_s, payload_s, reader_s, counts_s = _policy_world(
            tmp_path, monkeypatch, "policy-search-2", SEARCH_PRINCIPAL, w)
        admission = _route_admission(
            _search_doc(), reader_s, rob.OnlineRoute.SEARCH,
            time.monotonic() + 20.0)
        assert type(admission) is pra.OnlineRouteAdmission
        record = admission.operation.admission
        assert record.operations == SEARCH_OPERATIONS
        loads = _counting_full_loads(monkeypatch)
        object.__setattr__(record, "operations", SOURCE_ONLY_OPERATIONS)
        owner2 = pin.PinOwner()
        with pytest.raises(pin.PinError):
            _route_start(owner2, da, root_a, admission, final_a, generation=1)
        # The record's detached granted operations are neither
        # bound to the matched principal's admitted operations in
        # the verified selected policy nor a cover of the exact
        # trusted route pair, so the refusal precedes any namespace
        # resource: zero load, zero observation, zero original read,
        # no latch and no usable owner.
        assert loads["full"] == 0
        assert counts_s == {
            "capture": 1,
            "read_selection": 1,
            "admit": 1,
            "match": 1,
            "match_operations": [SEARCH_OPERATIONS],
        }
        assert reads == []
        assert owner2.state == "CLOSED"
        assert owner2.op is None
        assert owner2.value is None
        assert owner2.target is None
        assert record._invalid is False
        # The genuine authority still starts a valid owner: the
        # exact held pointer, the three bounded genuine
        # reobservations and the unchanged original end.
        object.__setattr__(record, "operations", SEARCH_OPERATIONS)
        end = admission.end
        owner3 = pin.PinOwner()
        _route_start(owner3, da, root_a, admission, final_a, generation=1)
        assert owner3.state == "ACTIVE"
        assert owner3.value.pointer == owner_a.value.pointer
        assert counts_s["read_selection"] == 4
        assert owner3.op.end == end
        assert owner3.op.end == record._end
        owner3.close()
        assert owner3.state == "CLOSED"
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_malformed_route_authority_refuses_before_any_pin_setup(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    da, db, root_a, final_a, root, payload, reader, counts, owner_a = _world_setup(
        w, tmp_path, monkeypatch, "policy-search", SEARCH_PRINCIPAL)
    end = time.monotonic() + 20.0
    admission = _route_admission(
        _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
    after_admission = dict(counts)
    loads = _counting_full_loads(monkeypatch)
    reads = _read_trace(w, monkeypatch)
    operation = admission.operation
    record = operation.admission
    try:
        def _refuse(envelope):
            owner = pin.PinOwner()
            with pytest.raises(pin.PinError):
                _route_start(owner, da, root_a, envelope, final_a,
                             generation=1)
            # The exact type, route, request-shape, trusted-pair,
            # creator, principal-operations and end-coherence
            # checks refuse before any namespace resource: zero
            # load, zero observation, zero original read, no
            # latch and no usable owner.
            assert loads["full"] == 0
            assert counts == after_admission
            assert reads == []
            assert owner.state == "CLOSED"
            assert owner.op is None
            assert owner.value is None
            assert owner.target is None
            assert record._invalid is False

        # The admitted route is answer while the owner binding is
        # the search pair: not the exact trusted binding.
        _refuse(dataclasses.replace(admission, route=rob.OnlineRoute.ANSWER))
        # The owner binding drops sources:read: not the exact
        # trusted route operation pair.
        _refuse(dataclasses.replace(
            admission,
            operation=dataclasses.replace(
                operation, required_operations=("search",))))
        # The owner binding is broader than the trusted route pair
        # for the admitted route.
        _refuse(dataclasses.replace(
            admission,
            operation=dataclasses.replace(
                operation, required_operations=FULL_OPERATIONS)))
        # The policy operation admission is missing: a bare legacy
        # record where the exact operation admission is required.
        _refuse(dataclasses.replace(admission, operation=record))
        # The legacy record is missing from the operation
        # admission.
        operation_bad = dataclasses.replace(
            operation, required_operations=SEARCH_OPERATIONS)
        object.__setattr__(operation_bad, "admission", None)
        _refuse(dataclasses.replace(admission, operation=operation_bad))
        # The route admission itself is missing: the bare
        # operation binding is not the factory envelope.
        _refuse(operation)
        # The owned admission end is already elapsed.
        _refuse(dataclasses.replace(admission, end=time.monotonic() - 1.0))
        # The owned admission end is not the exact finite float.
        _refuse(dataclasses.replace(admission, end=20.0))
        # The envelope end is a valid finite future end different
        # from the retained record's own end: the exact coherence
        # between the two is the one original end.
        _refuse(dataclasses.replace(admission, end=end + 5.0))
        # The record's detached granted operations are broader than
        # the matched principal's admitted operations in the
        # verified selected policy: the route pair is still
        # covered, but the detachment is not bound to that
        # principal.
        object.__setattr__(record, "operations", FULL_OPERATIONS)
        try:
            _refuse(admission)
        finally:
            object.__setattr__(record, "operations", SEARCH_OPERATIONS)
        # The genuine authority still starts a valid owner: the
        # exact held pointer, the three bounded genuine
        # reobservations and the unchanged original end.
        owner3 = pin.PinOwner()
        _route_start(owner3, da, root_a, admission, final_a, generation=1)
        assert owner3.state == "ACTIVE"
        assert owner3.value.pointer == owner_a.value.pointer
        assert counts["read_selection"] == after_admission["read_selection"] + 3
        assert owner3.op.end == end
        assert owner3.op.end == record._end
        owner3.close()
        assert owner3.state == "CLOSED"
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_changed_expected_pointer_refuses_before_nested_full_load(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    da, db, root_a, final_a, root, payload, reader, counts, owner_a = _world_setup(
        w, tmp_path, monkeypatch, "policy-search", SEARCH_PRINCIPAL)
    end = time.monotonic() + 20.0
    admission = _route_admission(
        _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
    after_admission = dict(counts)
    try:
        current = readback(da, root_a, owners=_owners(da))
        assert (current.pointer.generation, current.pointer.snapshot_id) == (
            1, final_a)
        # The current selection advances its own generation under
        # the real shared selection lock, after the original route
        # admission and before any pin work.
        advanced = select(
            da, root_a, final_a, current.pointer.pointer_bytes,
            owners=_owners(da))
        assert (advanced.pointer.generation, advanced.pointer.snapshot_id) == (
            2, final_a)
        loads = _counting_full_loads(monkeypatch)
        reads = _read_trace(w, monkeypatch)
        owner2 = pin.PinOwner()
        with pytest.raises(pin.PinError):
            _route_start(owner2, da, root_a, admission, final_a, generation=1)
        # The exact selected-pointer comparison under the shared
        # selection lock refused the changed generation before any
        # nested full load, before the first observation and
        # before any target open: no load, no reread, no original
        # read, no usable owner.
        assert loads["full"] == 0
        assert counts == after_admission
        assert reads == []
        assert owner2.state == "CLOSED"
        assert owner2.value is None
        assert owner2.target is None
        assert owner_a.state == "ACTIVE"
        # A different current snapshot beside the admitted one
        # refuses the same way, with the same zero load effects.
        staged_b = bfb.build_enriched(
            db["store"],
            db["derived"],
            db["map_bytes"],
            (db["bundle_id"],),
            (),
            econtext(),
            owners=_owners(db),
            grants=GRANTS_OK,
            restrictions=None,
            template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY,
        )
        final_b_a = final_id_of(staged_b.core_bytes)
        published_b = publish(
            db, root_a, staged_b.core_bytes, staged_b.files,
            owners=_owners(db))
        assert published_b.created and published_b.snapshot_id == final_b_a
        advanced_b = select(
            db, root_a, final_b_a, advanced.pointer.pointer_bytes,
            owners=_owners(db))
        assert (advanced_b.pointer.generation, advanced_b.pointer.snapshot_id) == (
            3, final_b_a)
        loads["full"] = 0
        reads = _read_trace(w, monkeypatch)
        owner3 = pin.PinOwner()
        with pytest.raises(pin.PinError):
            _route_start(owner3, da, root_a, admission, final_a, generation=1)
        assert loads["full"] == 0
        assert counts == after_admission
        assert reads == []
        assert owner3.state == "CLOSED"
        assert owner3.value is None
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_changed_current_policy_at_owned_recheck_refuses_and_latches_record(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    da, db, root_a, final_a, root, payload, reader, counts, owner_a = _world_setup(
        w, tmp_path, monkeypatch, "policy-search", SEARCH_PRINCIPAL)
    end = time.monotonic() + 20.0
    admission = _route_admission(
        _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
    after_admission = dict(counts)
    record = admission.operation.admission
    try:
        # The current selection changes under the original
        # reader's trusted root after the original route admission
        # and before any pin work: the next generation of the
        # selection record over a different current policy
        # publication, so the captured selection bytes no longer
        # match.
        changed_documents = [(DOC_ID, [(da["revision"].revision_id, "e" * 64)])]
        changed_payload = encode_policy([SEARCH_PRINCIPAL], changed_documents)
        _install_policy(tmp_path, "policy-search-changed", [SEARCH_PRINCIPAL],
                        changed_documents)
        _publish_selection(root, 2, changed_payload)
        loads = _counting_full_loads(monkeypatch)
        reads = _read_trace(w, monkeypatch)
        owner2 = pin.PinOwner()
        with pytest.raises(pin.PinError):
            _route_start(owner2, da, root_a, admission, final_a, generation=1)
        # The genuine shared selection lock and the exact
        # selected-pointer comparison passed - the current pointer
        # is unchanged - and the first bounded genuine
        # reobservation of the same exact legacy record then
        # observed the changed current selection and refused
        # there: one reread only, no nested full load, no original
        # read, no usable owner and no new current policy cycle.
        assert counts == {
            **after_admission,
            "read_selection": after_admission["read_selection"] + 1,
        }
        assert loads["full"] == 0
        assert reads == []
        assert owner2.state == "CLOSED"
        assert owner2.value is None
        # The observed change latched the factory-produced route
        # authority's bound record invalid permanently; a later
        # recheck refuses without any further reader call.
        assert record._invalid is True
        assert record.recheck(deadline_ms=30000) is False
        assert counts == {
            **after_admission,
            "read_selection": after_admission["read_selection"] + 1,
        }
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_late_completed_work_releases_no_active_result(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    da, db, root_a, final_a, root, payload, reader, counts, owner_a = _world_setup(
        w, tmp_path, monkeypatch, "policy-search", SEARCH_PRINCIPAL)
    end = time.monotonic() + 20.0
    admission = _route_admission(
        _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
    record = admission.operation.admission
    reads = _read_trace(w, monkeypatch)
    legacy_reads = _legacy_read_profile(da, root_a, final_a, monkeypatch, reads)
    try:
        loads = _counting_full_loads(monkeypatch)
        # The synthetic clock crosses the fixed end only after the
        # final genuine reobservation has itself completed: the
        # trigger sits inside the real fourth selected reread - the
        # third bounded genuine reobservation of the pin start -
        # and fires only after that real read returns, so the
        # crossing directly observes the completion of the final
        # observation instead of counting clock calls.
        state = {"jumped": False}
        jump_to = end + 0.005
        real_read = capture.PolicyCaptureReader.read_selection.__get__(
            reader, type(reader))

        def triggering_read(*args, **kwargs):
            counts["read_selection"] += 1
            value = real_read(*args, **kwargs)
            if counts["read_selection"] >= 4:
                state["jumped"] = True
            return value

        monkeypatch.setattr(reader, "read_selection", triggering_read)

        real_clock = time.monotonic

        def crossed_clock():
            now = real_clock()
            if state["jumped"]:
                return max(now, jump_to)
            return now

        owner2 = pin.PinOwner()
        with monkeypatch.context() as point:
            point.setattr(time, "monotonic", crossed_clock)
            with pytest.raises(pin.PinError):
                _route_start(owner2, da, root_a, admission, final_a, generation=1)
        # The genuine completed work: both actual full loads and
        # the final reobservation's real selected reread finished,
        # and only then did the clock cross the fixed end - the
        # late usable success was refused at the final handoff
        # observation, with no active result and the working
        # operation's end unchanged.
        assert loads["full"] == 2
        assert state["jumped"]
        # The completed work's protected reads are exactly the
        # legacy route's read profile: both full loads finished
        # their genuine verified reads before the refusal.
        assert reads == legacy_reads * 2
        assert counts == {
            "capture": 1,
            "read_selection": 4,
            "admit": 1,
            "match": 1,
            "match_operations": [SEARCH_OPERATIONS],
        }
        assert owner2.state == "CLOSED"
        # No usable result was released: the state machine is
        # closed, not active, and the held revalidation refuses.
        with pytest.raises(pin.PinError):
            owner2.check()
        assert owner2.op.end == end
        assert owner2.op.end == record._end
        # The late completion latched the bound record; a later
        # recheck refuses without any further reader call.
        assert record._invalid is True
        assert record.recheck(deadline_ms=30000) is False
        assert counts == {
            "capture": 1,
            "read_selection": 4,
            "admit": 1,
            "match": 1,
            "match_operations": [SEARCH_OPERATIONS],
        }
        assert owner_a.state == "ACTIVE"
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"


def test_bounded_first_load_failure_releases_no_usable_pin_and_records_cleanup(
        cited_world, tmp_path, monkeypatch):  # noqa: F811
    w = cited_world
    reached = _forbidden_session(monkeypatch)
    da, db, root_a, final_a, root, payload, reader, counts, owner_a = _world_setup(
        w, tmp_path, monkeypatch, "policy-search", SEARCH_PRINCIPAL)
    end = time.monotonic() + 20.0
    admission = _route_admission(
        _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
    after_admission = dict(counts)
    record = admission.operation.admission
    reads = _read_trace(w, monkeypatch)
    # The legacy profile witness: the world still serves the
    # reviewed legacy enriched route's exact bounded verified
    # original reads over the same selected snapshot before the
    # controlled failure is installed.
    _legacy_read_profile(da, root_a, final_a, monkeypatch, reads)
    try:
        # The controlled full load: any attempt to load any
        # directory through the enriched reader is recorded and
        # refused at the real reader seam.
        loads = []

        def controlled(*args, **kwargs):
            loads.append(kwargs.get("snapshot_id", args[3] if len(args) > 3 else None))
            raise directory.DirectoryError("controlled full load refused")

        monkeypatch.setattr(selection.reader, "load_enriched_directory", controlled)
        pointer_bytes = (root_a / "current.json").read_bytes()
        root_tree = tree(root_a)
        # Only the refused pin's own work is traced from here on:
        # the legacy profile's genuine verified reads are not the
        # pin start's.
        reads = _read_trace(w, monkeypatch)
        owner2 = pin.PinOwner()
        with pytest.raises(pin.PinError):
            _route_start(owner2, da, root_a, admission, final_a, generation=1)
        # The first bounded genuine reobservation of the same
        # exact legacy record ran after the locked pointer
        # comparison (one selected reread only), and then the
        # protected start of the first full load was refused at
        # the real reader seam: one load attempt, no original
        # verified read, no second full load, no target open, no
        # usable owner.
        assert loads == [final_a]
        assert counts == {
            **after_admission,
            "read_selection": after_admission["read_selection"] + 1,
        }
        assert reads == []
        assert owner2.state == "CLOSED"
        assert owner2.value is None
        assert owner2.target is None
        # The refusal did not touch the route authority: not
        # latched and the bound record's one end unchanged.
        assert record._invalid is False
        assert record._end == end
        # The recorded cleanup: the working operation's namespace
        # work left no staged pointer behind, and the selected
        # snapshot and its root stay byte-exact.
        assert not list(root_a.glob(".selection-*"))
        assert (root_a / "current.json").read_bytes() == pointer_bytes
        assert tree(root_a) == root_tree
        # The pre-load world effect stays with the first owner:
        # the held result is unchanged and still active.
        assert owner_a.state == "ACTIVE"
        assert owner_a.value.pointer.snapshot_id == final_a
    finally:
        assert not reached
        owner_a.close()
        assert owner_a.state == "CLOSED"
