"""Bounded owned store pair late-start composition witness
(objective 014, PAR-014-RETAINED-SPAN-OWNED-STORE-PAIR-A).

Connects the genuine body-free retained-span serving input to the
private owned-pair composition of the existing historical source
route (``private_online_source_route.
read_historical_source_route_owned_pair``) under the original
absolute end: the trusted caller holds the exact empty single-use
``private_online_serving_stores.ExistingStorePair`` owner before
setup, the approved original and derived roots are supplied
separately from the retained publication root, and the route
performs the existing address lookup and the one current
authorization before any store acquisition, acquires exactly one
fresh pair under the same original end and holds the exact same
handles through the historical pin, the catalog, the literal
original read, the reply staging and the terminal policy
observation, with the established pin cleanup preceding the pair
cleanup and the scoped pair released before releasing a usable
result.  The owned synthetic witness releases a test-owned
startup lease - the reviewed startup observation over the actual
resident encoder and the one generation-2 enriched snapshot -
before the late retained-span operation begins after the recorded
startup end, and the bounded controls keep the established fixed
rows: the retained address miss and the currently denied source
stop before any store work, a crossed operation end withholds the
prospective reply bytes, the genuine second-open fault keeps the
known-open state reachable for the supported retry, the
post-staging normal-release fault makes the normal attempt the
one consumer attempt and keeps the exact known-open derived
handle for the supported explicit retry, and a non-Exception
interruption keeps the earliest actual identity while the held
resources still reach the independent cleanup and the owning
route frame clears its newly held observations.
The existing borrowed entry and its published function signature
stay unchanged, and the raw supplied bytes and the held
observations clear from the new owning frames.  All synthetic and
offline: the retained proof world, the real registration path and
the locked synthetic fixtures are the only execution; no
canonical, live, supplied-policy or service resource is touched
and no production hook is added.  Bounded pytest in owned
scratch: wall 120 s, CPU 60 s, address space 1 GiB, one thread.
Baseline NOT_RUN.  DHA NONE.
"""

import dataclasses
import inspect
import json
import os
import socket
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_private_citation_source import (  # noqa: E402
    CORPORA,
    LABELS,
    OPERATIONS_SRC,
    PRINCIPAL_ID,
    SUPPLIED,
    VERIFIER,
    _forbidden_session,
)
from test_private_evidence_retained_fixture import (  # noqa: E402
    retained_proof_world,  # noqa: F401
    support_world,  # noqa: F401
)
from test_private_online_answer_route import (  # noqa: E402
    ANSWERED_JSON,
    RENDER_CAPACITY,
    _answer_doc,
    _bind_support_authority,
    _fresh_rerank,
    _generator,
    _install_policy_world,
    _policy_documents,
    _released_selector,
    _route_admission,
    _run_owner,
    _witness_world,
)
from test_rerank_normal_composition import (  # noqa: E402
    REQUEST_ID as ANSWER_REQUEST_ID,
)

from slaif_raggedized_helper import (  # noqa: E402
    citation_registry as cr,
)
from slaif_raggedized_helper import (  # noqa: E402
    derived_store,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_citation_source as pcs,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_answer_result as ar,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_http_envelope as hpe,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_route_admission as pra,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_input as sio,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_policy_observation as obs,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_source_span as ssin,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_stores as esp,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_status as pss,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_address as osa,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_read as psr,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_route as psor,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_source_wire as ssw,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_source_read as prs,
)
from slaif_raggedized_helper import (  # noqa: E402
    query_embedding as q,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_directory as directory,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_selection as selection,
)
from slaif_raggedized_helper.source_admission import (  # noqa: E402
    AdmissionError,
    OriginalStore,
)

_WORKTREE = Path(__file__).resolve().parents[2]

SPAN_REQUEST_ID = "request-014-owned-store-span"
CEILING = 1048576
HEAD_BOUND = 8192
READ_BOUND = 1024
BODY_CEILING = 4096
AUTH = b"Bearer " + SUPPLIED


# -- shared bounded setup ----------------------------------------------------


def _witness(fx, tmp_path, monkeypatch, server, tag):
    # The one real registration path over the retained proof
    # world, run before any timing begins: the genuine admitted
    # synthetic answer and the bounded registry registration of
    # the released citation.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        fx, tmp_path, monkeypatch)
    t0 = time.monotonic()
    reg_end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, reg_end)
    stable = admission.operation.admission.grants
    _srv, generator, _calls, _gcounts = _generator(
        server, ANSWERED_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, tag, definition, runtime)
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(1)
    handoff = _run_owner(
        fx, d, admission, generator=generator, grants=stable,
        composition=composition, plan=plan,
        annotation_owner=annotation_owner)
    candidate = handoff.candidate
    assert type(candidate) is ar.AnswerResultCandidate
    seeded = osa.register_answer_citations(
        address_owner, handoff.answer.answer, handoff.pack,
        ANSWER_REQUEST_ID,
        tuple(c.short_id for c in candidate.citations))
    assert type(seeded) is osa.SourceAddressRegistration
    assert len(seeded.bindings) == 1
    sel = _released_selector(handoff)
    revision_id = sel.revision_id
    span_id = cr.span_id(sel)
    binding = osa.read_source_address(address_owner, revision_id,
                                      span_id)
    assert type(binding) is osa.SourceAddressBinding
    assert time.monotonic() < reg_end
    return (
        fx, d, reader, root, payload, counts, entries, address_owner,
        transport, client, sel, revision_id, span_id,
    )


def _pair():
    owner, peer = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    return owner, peer


def _span_head(target, auth):
    raw = ("GET " + target + " HTTP/1.1\r\n").encode("ascii")
    raw += b"Host: synthetic-014\r\n"
    if auth is not None:
        raw += b"Authorization: " + auth + b"\r\n"
    return raw + b"\r\n"


def _span_target(revision_id, span_id):
    return "/v1/sources/%s/spans/%s" % (revision_id, span_id)


def _input_call(owner, reader, *, end):
    # The actual accepted input owner over the test-owned
    # connected stream, under the one original absolute end.
    return sio.read_online_serving_input(
        owner,
        end=end,
        head_bound_bytes=HEAD_BOUND,
        read_bound_bytes=READ_BOUND,
        body_ceiling_bytes=BODY_CEILING,
        request_id=SPAN_REQUEST_ID,
        reader=reader,
        max_result_count=2,
        supported_retrieval_modes=frozenset({"hybrid"}),
        supported_response_languages=frozenset({"en"}),
    )


def _direct_handoff(revision_id, span_id, end, **over):
    fields = dict(
        envelope=hpe.AdmittedHTTPEnvelope(
            route=hpe.HTTPRouteKind.RETAINED_SPAN, method="GET",
            revision_id=revision_id, span_id=span_id,
            image_id=None, body_length=None),
        end=end,
        route_admission=None,
        consumed_prefix_bytes=0,
        supplied_form=SUPPLIED,
        unconsumed_suffix=b"",
    )
    fields.update(over)
    return sio.ServingInputHandoff(**fields)


def _op_call(handoff, address_owner, pair, original_root, derived_root,
             store_root, *, end, reader=None, request_id=SPAN_REQUEST_ID,
             byte_ceiling=CEILING, owners=None, grants=None,
             template_id=None, policy=None, policy_observation=None,
             store_custody=None):
    return ssin.read_online_serving_source_span_owned_pair(
        handoff, address_owner, pair, original_root, derived_root,
        store_root, reader,
        request_id=request_id, byte_ceiling=byte_ceiling, end=end,
        owners=owners, grants=grants, restrictions=None,
        template_id=template_id, policy=policy,
        policy_observation=policy_observation, store_custody=store_custody,
    )


def _spy_existing_opens(monkeypatch):
    # Observe every existing-only typed open, delegating to the
    # real open and recording the exact root, end and store.
    opens = []
    real_original_open = OriginalStore._open_existing
    real_derived_open = derived_store.Store._open_existing

    def spy_original(_cls, root, *, end):
        store = real_original_open(root, end=end)
        opens.append(("original", root, end, store))
        return store

    def spy_derived(_cls, root, *, end):
        store = real_derived_open(root, end=end)
        opens.append(("derived", root, end, store))
        return store

    monkeypatch.setattr(OriginalStore, "_open_existing",
                        classmethod(spy_original))
    monkeypatch.setattr(derived_store.Store, "_open_existing",
                        classmethod(spy_derived))
    return opens


def _spy_pin_starts(monkeypatch, seq):
    # Observe each source-only pin start at its real call point,
    # delegating to the real start and recording the exact held
    # store objects.
    starts = []
    real_start = pin.SourceOnlyPinOwner._acquire_admitted_historical_source

    def spying_start(self, admission, originals, derived, store_root,
                     **kwargs):
        # The exact admitted tuple is confirmed before the real
        # pin: the admitted authorization carries the exact
        # source-read-only operation tuple the existing pin check
        # retains.
        assert admission.authorization.operations == (
            prs._SOURCE_READ_OPERATIONS)
        starts.append((originals, derived))
        seq.append(("pin-start", originals, derived))
        return real_start(self, admission, originals, derived,
                          store_root, **kwargs)

    monkeypatch.setattr(pin.SourceOnlyPinOwner,
                        "_acquire_admitted_historical_source",
                        spying_start)
    return starts


def _spy_pin_closes(monkeypatch, seq):
    # Observe each owned pin close at its real completion point,
    # delegating to the real close and recording the actual state
    # around it.
    real_close = pin._Capture.close

    def counting_close(self):
        pre = self.state
        try:
            real_close(self)
        except BaseException:
            seq.append(("pin-close", pre, self.state))
            raise
        seq.append(("pin-close", pre, self.state))

    monkeypatch.setattr(pin._Capture, "close", counting_close)


def _spy_store_closes(monkeypatch, seq):
    # Observe each store close on the held class seam, delegating
    # to the real close and recording the exact close order.
    real_original_close = OriginalStore.close
    real_derived_close = derived_store.Store.close

    def counting_original_close(self):
        try:
            real_original_close(self)
        finally:
            seq.append("original")

    def counting_derived_close(self):
        try:
            real_derived_close(self)
        finally:
            seq.append("derived")

    monkeypatch.setattr(OriginalStore, "close", counting_original_close)
    monkeypatch.setattr(derived_store.Store, "close",
                        counting_derived_close)


def _spy_catalog_loads(monkeypatch):
    # Observe each historical catalog materialization at its real
    # call point, delegating to the real load and recording the
    # exact store objects.
    loads = []
    real_load = catalog._load_historical_source_catalog

    def spying_load(owner, originals, derived, root, deadline_ms):
        loads.append((originals, derived))
        return real_load(owner, originals, derived, root, deadline_ms)

    monkeypatch.setattr(catalog, "_load_historical_source_catalog",
                        spying_load)
    return loads


def _spy_original_reads(monkeypatch):
    # Observe each literal original verification open at its real
    # call point, delegating to the real open and recording the
    # exact store objects.
    reads = []
    real_open = pcs._open_historical_cited_original_source

    def spying_open(originals, derived, store_root, *args):
        reads.append((originals, derived))
        return real_open(originals, derived, store_root, *args)

    monkeypatch.setattr(pcs, "_open_historical_cited_original_source",
                        spying_open)
    return reads


def _spy_rechecks(monkeypatch):
    # Observe each genuine source authorization recheck,
    # delegating to the real recheck and recording the exact
    # observed owner.
    calls = []
    real_recheck = prs.SourceReadAuthorization.recheck

    def observing_recheck(self, *, deadline_ms):
        current = real_recheck(self, deadline_ms=deadline_ms)
        calls.append(self)
        return current

    monkeypatch.setattr(prs.SourceReadAuthorization, "recheck",
                        observing_recheck)
    return calls


def _spy_admissions(monkeypatch):
    # Capture the entry's real fresh admissions without adding any
    # observation, delegating to the real pre-acquisition entry.
    admissions = []
    real_admit = psr.admit_source_span

    def capturing_admit(*args, **kwargs):
        admission = real_admit(*args, **kwargs)
        admissions.append(admission)
        return admission

    monkeypatch.setattr(psr, "admit_source_span", capturing_admit)
    return admissions


def _spy_wire(monkeypatch):
    # Observe the genuine wire staging call, delegating to the
    # real wire and recording the staged value.
    staged = []
    real_wire = ssw.stage_source_span_wire

    def recording_wire(*args, **kwargs):
        out = real_wire(*args, **kwargs)
        staged.append(out)
        return out

    monkeypatch.setattr(ssw, "stage_source_span_wire", recording_wire)
    return staged


def _assert_refused(exc):
    assert type(exc) is pra.OnlineRouteRefused
    assert str(exc) == "online route request refused"
    assert exc.reason == pra._REFUSED
    assert exc.field is None
    assert exc.__cause__ is None
    assert exc.__context__ is None


# -- the fixed vocabulary and API surface ------------------------------------


def test_module_origin_and_public_surface():
    # The lane's product modules at their exact paths in this
    # worktree: the published surface and the borrowed entry's
    # function signature stay unchanged, and the private
    # owned-pair entries carry the exact parameter order.
    assert ssin.__file__ == str(
        _WORKTREE / "src" / "slaif_raggedized_helper"
        / "private_online_serving_source_span.py")
    assert psor.__file__ == str(
        _WORKTREE / "src" / "slaif_raggedized_helper"
        / "private_online_source_route.py")
    assert ssin.__all__ == ("read_online_serving_source_span",)
    assert psor.__all__ == (
        "OnlineSourceRouteResult",
        "STATUS_DEADLINE_EXPIRED",
        "STATUS_ROUTE_FAILED",
        "STATUS_SOURCE_UNAVAILABLE",
        "STATUS_SUCCESS",
        "read_historical_source_route",
    )
    assert list(inspect.signature(
        ssin.read_online_serving_source_span).parameters) == [
            "handoff", "address_owner", "originals", "derived",
            "store_root", "reader", "request_id", "byte_ceiling",
            "end", "owners", "grants", "restrictions", "template_id",
            "policy", "runtime", "policy_observation",
        ]
    assert list(inspect.signature(
        ssin.read_online_serving_source_span_owned_pair).parameters) == [
            "handoff", "address_owner", "store_pair", "original_root",
            "derived_root", "store_root", "reader", "request_id",
            "byte_ceiling", "end", "owners", "grants", "restrictions",
            "template_id", "policy", "runtime", "policy_observation", "store_custody", "page_links",
        ]
    assert list(inspect.signature(
        psor.read_historical_source_route_owned_pair).parameters) == [
            "address_owner", "revision_id", "span_id", "store_pair",
            "original_root", "derived_root", "store_root", "reader",
            "supplied", "request_id", "byte_ceiling", "end", "owners",
            "grants", "restrictions", "template_id", "policy", "runtime",
            "policy_observation", "store_custody", "page_links",
        ]

    for entry in (
        ssin.read_online_serving_source_span_owned_pair,
        psor.read_historical_source_route_owned_pair,
    ):
        parameter = inspect.signature(entry).parameters["page_links"]
        assert parameter.kind is inspect.Parameter.KEYWORD_ONLY
        assert parameter.default is None


# -- the owned synthetic late-start witness ----------------------------------


def test_owned_pair_late_start_releases_exact_retained_span(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    w = retained_proof_world
    reached = _forbidden_session(monkeypatch)
    (
        fx, d, reader, root, payload, counts, entries, address_owner,
        transport, client, sel, revision_id, span_id,
    ) = _witness(w, tmp_path, monkeypatch, server, "rssp-reg")
    orig_root = str(d["store_root"])
    deriv_root = str(d["derived_root"])
    pub_root = str(d["root"])
    try:
        # The same roots supply two distinct pairs, and the
        # startup lease is released before the late retained-span
        # operation begins.
        opens = _spy_existing_opens(monkeypatch)
        encoded = []
        real_guarded = q.ResidentQueryEncoder._encode_guarded

        def counted_guarded(self, *args, **kwargs):
            encoded.append(1)
            return real_guarded(self, *args, **kwargs)

        monkeypatch.setattr(q.ResidentQueryEncoder, "_encode_guarded",
                            counted_guarded)
        startup_loads = []
        real_startup_load = selection.reader.load_enriched_directory

        def counting_startup_load(*args, **kwargs):
            startup_loads.append(1)
            return real_startup_load(*args, **kwargs)

        monkeypatch.setattr(selection.reader, "load_enriched_directory",
                            counting_startup_load)
        startup_end = time.monotonic() + 5.0
        startup_pair = esp.ExistingStorePair(startup_end)
        startup_pair.acquire(orig_root, deriv_root)
        # The reviewed startup observation over the actual resident
        # encoder and the one generation-2 enriched snapshot,
        # through the real configured selection path.
        startup_obs = obs.observe_startup_snapshot_policy(
            reader, fx["final"], 2, startup_pair.original,
            startup_pair.derived, pub_root, fx["encoder"],
            owners=d["owners"], grants=GRANTS_OK, restrictions=None,
            template_id=TEMPLATE_ID, policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY, end=startup_end)
        assert type(startup_obs) is pss.SnapshotObservation
        assert startup_obs.snapshot_id == fx["final"]
        assert startup_obs.policy_epoch == 1
        assert startup_obs.ready is True
        # The observation-time work is the one bounded enriched
        # load and no encoder work of any kind.
        assert startup_loads == [1]
        assert encoded == []
        # The startup pair is released with both native store
        # owners closed before the late operation begins.
        startup_pair.release()
        assert startup_pair.original._closed is True
        assert startup_pair.derived._closed is True
        assert opens == [
            ("original", orig_root, startup_end, startup_pair.original),
            ("derived", deriv_root, startup_end, startup_pair.derived),
        ]
        selection_before = (d["root"] / "current.json").read_bytes()
        policy_before = (root / "current-policy.json").read_bytes()
        # The late-start phase begins after the recorded startup
        # end using a bounded real wait, with a fresh owned finite
        # original deadline within the existing allowance.
        while time.monotonic() < startup_end:
            time.sleep(0.01)
        assert time.monotonic() >= startup_end
        op_end = time.monotonic() + 20.0
        # The source-only operation uses its intended separate
        # synthetic policy record: the same retained documents
        # under the source-read-only principal, preserving the
        # existing pin check that retains the exact
        # source-read-only tuple.
        src_principal = (
            PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, ("1",),
            LABELS)
        (src_root, src_payload, src_reader, src_counts) = (
            _install_policy_world(
                tmp_path, monkeypatch, "policy-owned-span-source",
                src_principal, _policy_documents(entries)))
        # The ordinary synthetic socket input yields the genuine
        # body-free handoff over the registered span.
        owner_sock, peer = _pair()
        owner_sock.settimeout(1.25)
        extra = b"following-bytes-beyond-the-current-request"
        peer.sendall(_span_head(
            _span_target(revision_id, span_id), AUTH) + extra)
        setup = dict(counts)
        src_setup = dict(src_counts)
        src_setup_ops = list(src_counts["match_operations"])
        handoff = _input_call(owner_sock, reader, end=op_end)
        assert handoff.envelope.route is hpe.HTTPRouteKind.RETAINED_SPAN
        assert handoff.envelope.revision_id == revision_id
        assert handoff.envelope.span_id == span_id
        assert handoff.envelope.body_length is None
        assert handoff.end == op_end
        assert handoff.route_admission is None
        assert handoff.consumed_prefix_bytes == 0
        assert handoff.supplied_form == SUPPLIED
        assert handoff.unconsumed_suffix == extra
        # The body-free input phase performs no current policy
        # work in either record.
        assert counts == setup
        assert src_counts == src_setup
        # The focused observation of the one real operation.
        seq = []
        starts = _spy_pin_starts(monkeypatch, seq)
        _spy_pin_closes(monkeypatch, seq)
        _spy_store_closes(monkeypatch, seq)
        catalog_calls = _spy_catalog_loads(monkeypatch)
        orig_reads = _spy_original_reads(monkeypatch)
        rechecks = _spy_rechecks(monkeypatch)
        admissions = _spy_admissions(monkeypatch)
        staged = _spy_wire(monkeypatch)
        full_loads = []
        real_full_load = directory.load_enriched_directory

        def counting_full_load(*args, **kwargs):
            full_loads.append(1)
            return real_full_load(*args, **kwargs)

        monkeypatch.setattr(directory, "load_enriched_directory",
                            counting_full_load)
        recv_calls = []
        real_recv = socket.socket.recv

        def counting_recv(self, *args, **kwargs):
            recv_calls.append(1)
            return real_recv(self, *args, **kwargs)

        monkeypatch.setattr(socket.socket, "recv", counting_recv)
        # The trusted caller holds the exact empty pair before
        # setup, under the operation's own original end.
        pair = esp.ExistingStorePair(op_end)
        result = _op_call(
            handoff, address_owner, pair, orig_root, deriv_root,
            pub_root, end=op_end, reader=src_reader,
            owners=d["owners"], grants=GRANTS_OK,
            template_id=TEMPLATE_ID, policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY)
        entry_seq = list(seq)
        owner_sock.close()
        peer.close()
        # One fresh source-read authorization: the single real
        # fresh admission cycle over the registered address, bound
        # to the exact registered selector, the actual retained
        # snapshot and the one original absolute end.
        assert len(admissions) == 1
        admission = admissions[0]
        assert type(admission) is psr.SourceSpanAdmission
        assert admission.selector is sel
        assert admission.snapshot_id == fx["final"]
        # The admitted authorization carries the exact
        # source-read-only tuple the existing pin check retains.
        assert admission.authorization.operations == (
            prs._SOURCE_READ_OPERATIONS)
        assert admission.authorization._end == op_end
        assert admission.authorization._invalid is False
        # Exactly one fresh pair under the operation end: the same
        # roots, the distinct startup objects, the operation end on
        # both actual handles.
        assert opens == [
            ("original", orig_root, startup_end, startup_pair.original),
            ("derived", deriv_root, startup_end, startup_pair.derived),
            ("original", orig_root, op_end, pair.original),
            ("derived", deriv_root, op_end, pair.derived),
        ]
        assert pair.original is not startup_pair.original
        assert pair.derived is not startup_pair.derived
        assert pair.original._end == op_end
        assert pair.derived._end == op_end
        # The exact same handles are held at the historical pin
        # start, the catalog materialization and the literal
        # original verification.
        assert starts == [(pair.original, pair.derived)]
        assert catalog_calls == [(pair.original, pair.derived)]
        assert orig_reads == [(pair.original, pair.derived)]
        # The released route result: the exact admitted request
        # identity, the fixed safe status and the complete staged
        # bytes of the exact released span.
        assert type(result) is psor.OnlineSourceRouteResult
        assert result.request_id == SPAN_REQUEST_ID
        assert result.status == psor.STATUS_SUCCESS
        assert len(staged) == 1
        assert type(staged[0]) is ssw.SourceSpanWireStaged
        assert staged[0].payload == result.payload
        # The staged bytes are the complete verified original
        # excerpt with its original anchor: the exact public field
        # set of the exact registered original excerpt.
        assert sel.block_id == d["alpha_block"].block_id
        assert sel.start == d["alpha_start"]
        assert sel.end == d["alpha_start"] + 32
        document = json.loads(result.payload)
        expected_excerpt = d["alpha_block"].text[sel.start:sel.end]
        assert document == {
            "request_id": SPAN_REQUEST_ID,
            "snapshot_id": fx["final"],
            "document_id": sel.document_id,
            "revision_id": sel.revision_id,
            "excerpt": expected_excerpt,
            "source_span": {
                "block_id": d["alpha_block"].block_id,
                "start": sel.start,
                "end": sel.end,
                "anchor": d["alpha_block"].anchor,
            },
        }
        # The exact native bytes: the literal excerpt is a verbatim
        # slice of the fixture's independent byte oracle.
        assert expected_excerpt.encode("utf-8") == (
            fx["oracle"]["neighbor_bytes"][:32])
        # The full release profile of the composition over the
        # retained world: the one initial admission cycle, the
        # three bounded genuine rechecks of the source-only pin
        # start, the two held revalidations of the historical
        # catalog entry plus the reborrowed bound authorization
        # confirmation plus the opener's final release observation
        # and the route's one final terminal observation - all
        # selected rereads of the same one sources:read cycle, no
        # new current authorization cycle beyond the shared
        # admission, counted by the operation's own policy record.
        assert src_counts["capture"] == src_setup["capture"] + 1
        assert src_counts["read_selection"] == (
            src_setup["read_selection"] + 9)
        assert src_counts["admit"] == src_setup["admit"] + 1
        assert src_counts["match"] == src_setup["match"] + 1
        assert src_counts["match_operations"] == src_setup_ops + [
            ("sources:read",),
        ]
        # The terminal decision observed the captured original
        # exactly, under the preserved original end.
        assert len(rechecks) == 8
        assert all(c is admission.authorization for c in rechecks)
        assert admission.authorization._invalid is False
        # The two genuine protected full loads of the source-only
        # pin start, and no protected full load for the
        # historical catalog materialization.
        assert full_loads == [1, 1]
        # The actual close before usable release: the owned pin is
        # closed exactly once, at its real completion, and the
        # established pin cleanup precedes the pair cleanup, which
        # closes derived then original under the preserved end.
        assert entry_seq == [
            ("pin-start", pair.original, pair.derived),
            ("pin-close", "ACTIVE", "CLOSED"),
            "derived",
            "original",
        ]
        # The scoped pair is released before the usable result:
        # both real handles closed with no retained descriptor.
        assert pair.original._closed is True
        assert pair.derived._closed is True
        assert pair.original._owner.fds == set()
        assert pair.derived._owner.fds == set()
        # The operation read nothing from the accepted stream, and
        # the remaining buffered bytes still stay with the handoff
        # for the enclosing owner.
        assert recv_calls == []
        assert handoff.unconsumed_suffix == extra
        # No selection or policy publication: the startup snapshot
        # selection and the policy selection stay unchanged, and
        # the store namespaces stay read-only.
        assert (d["root"] / "current.json").read_bytes() == selection_before
        assert (root / "current-policy.json").read_bytes() == policy_before
        assert not reached
    finally:
        client.close()
        transport.close()


# -- the bounded controls over the retained world ----------------------------


def test_owned_pair_miss_denial_and_malformed_stop_before_store_work(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    w = retained_proof_world
    reached = _forbidden_session(monkeypatch)
    (
        fx, d, reader, root, payload, counts, entries, address_owner,
        transport, client, sel, revision_id, span_id,
    ) = _witness(w, tmp_path, monkeypatch, server, "rssp-ctrl")
    orig_root = str(d["store_root"])
    deriv_root = str(d["derived_root"])
    pub_root = str(d["root"])
    try:
        opens = _spy_existing_opens(monkeypatch)
        seq = []
        starts = _spy_pin_starts(monkeypatch, seq)
        catalog_calls = _spy_catalog_loads(monkeypatch)
        orig_reads = _spy_original_reads(monkeypatch)
        rechecks = _spy_rechecks(monkeypatch)
        admissions = _spy_admissions(monkeypatch)
        op_end = time.monotonic() + 20.0
        # The retained address miss: the same bounded revision
        # through the real input owner with a validly shaped but
        # unregistered span ID.
        owner_sock, peer = _pair()
        owner_sock.settimeout(1.25)
        peer.sendall(_span_head(
            _span_target(revision_id, "f" * 64), AUTH))
        miss_handoff = _input_call(owner_sock, reader, end=op_end)
        assert miss_handoff.envelope.span_id == "f" * 64
        assert miss_handoff.supplied_form == SUPPLIED
        miss_pair = esp.ExistingStorePair(op_end)
        miss = _op_call(
            miss_handoff, address_owner, miss_pair, orig_root,
            deriv_root, pub_root, end=op_end, reader=reader,
            owners=d["owners"], grants=GRANTS_OK,
            template_id=TEMPLATE_ID, policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY)
        owner_sock.close()
        peer.close()
        # The lookup miss performs no store work at all: the one
        # attempted admission is itself the fixed refusal, no pair
        # open, no pin acquisition and no original work.
        assert type(miss) is psor.OnlineSourceRouteResult
        assert miss.request_id == SPAN_REQUEST_ID
        assert miss.status == psor.STATUS_SOURCE_UNAVAILABLE
        assert miss.payload == b""
        assert miss_pair.original is None and miss_pair.derived is None
        assert miss_pair._claimed is False
        assert opens == []
        assert starts == []
        assert catalog_calls == []
        assert orig_reads == []
        assert rechecks == []
        assert len(admissions) == 1
        assert type(admissions[0]) is psr.SourceSpanRefused
        # The currently denied source: the registered span under a
        # fresh reader whose policy withdraws the exact admitted
        # pair.
        # The withdrawn exact pair is the retained membership's own
        # admitted revision/scope-digest pair for the registered
        # span, the pair the selected policy's document rule holds.
        denied_pair = next(
            (entry.revision_id, entry.source_scope_sha256)
            for entry in entries
            if entry.revision_id == sel.revision_id
            and entry.scope_bytes == pcs._scope_bytes(sel.scope))
        denied_docs = _policy_documents(
            entries,
            withdraw=(sel.document_id, denied_pair))
        # The currently denied source-only operation keeps its
        # intended separate synthetic policy record: the
        # source-read-only principal with the withdrawn exact
        # pair.
        denied_principal = (
            PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, ("1",),
            LABELS)
        denied_root, denied_payload, denied_reader, denied_counts = (
            _install_policy_world(
                tmp_path, monkeypatch, "policy-owned-span-denied",
                denied_principal, denied_docs))
        owner_sock, peer = _pair()
        owner_sock.settimeout(1.25)
        peer.sendall(_span_head(
            _span_target(revision_id, span_id), AUTH))
        denied_handoff = _input_call(owner_sock, denied_reader,
                                     end=op_end)
        assert denied_handoff.supplied_form == SUPPLIED
        denied_pair = esp.ExistingStorePair(op_end)
        denied = _op_call(
            denied_handoff, address_owner, denied_pair, orig_root,
            deriv_root, pub_root, end=op_end, reader=denied_reader,
            owners=d["owners"], grants=GRANTS_OK,
            template_id=TEMPLATE_ID, policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY)
        owner_sock.close()
        peer.close()
        # The two outcomes share the same existing no-bytes
        # outcome, and the denied admission's effects are bounded
        # by the fresh reader's own counting: one genuine
        # admission cycle, no store work, no pin acquisition.
        assert dataclasses.asdict(miss) == dataclasses.asdict(denied)
        assert denied.request_id == SPAN_REQUEST_ID
        assert denied.status == psor.STATUS_SOURCE_UNAVAILABLE
        assert denied.payload == b""
        assert denied_pair.original is None
        assert denied_pair.derived is None
        assert denied_pair._claimed is False
        assert denied_counts == {
            "capture": 1,
            "read_selection": 1,
            "admit": 1,
            "match": 1,
            "match_operations": [("sources:read",)],
        }
        assert opens == []
        assert starts == []
        assert catalog_calls == []
        assert orig_reads == []
        assert rechecks == []
        assert len(admissions) == 2
        assert type(admissions[1]) is psr.SourceSpanRefused
        # The bounded malformed-input controls stop before source
        # dispatch or store work with the established fixed rows.
        calls = []
        real_route = psor.read_historical_source_route_owned_pair

        def spying_route(*args, **kwargs):
            calls.append(1)
            return real_route(*args, **kwargs)

        monkeypatch.setattr(
            psor, "read_historical_source_route_owned_pair",
            spying_route)
        # A foreign handoff: the established safe fixed refusal
        # before source dispatch, with zero source work.
        with pytest.raises(pra.OnlineRouteRefused) as exc:
            _op_call(
                object(), address_owner, esp.ExistingStorePair(op_end),
                orig_root, deriv_root, pub_root, end=op_end,
                reader=reader, owners=d["owners"], grants=GRANTS_OK,
                template_id=TEMPLATE_ID, policy=v2.POLICY,
                policy_observation=lambda: v2.POLICY)
        _assert_refused(exc.value)
        # A mismatched original end: the established safe fixed
        # refusal before source dispatch.
        with pytest.raises(pra.OnlineRouteRefused) as exc:
            _op_call(
                _direct_handoff(revision_id, span_id, op_end),
                address_owner, esp.ExistingStorePair(op_end),
                orig_root, deriv_root, pub_root, end=op_end + 0.001,
                reader=reader, owners=d["owners"], grants=GRANTS_OK,
                template_id=TEMPLATE_ID, policy=v2.POLICY,
                policy_observation=lambda: v2.POLICY)
        _assert_refused(exc.value)
        assert calls == []
        assert len(admissions) == 2
        # A pair shape that is not the exact empty pair under the
        # operation end - a foreign owner, a claimed owner with
        # attached handles, or an owner under a different end - is
        # the content-free failure before any store work.
        foreign = _op_call(
            _direct_handoff(revision_id, span_id, op_end),
            address_owner, object(), orig_root, deriv_root, pub_root,
            end=op_end, reader=reader, owners=d["owners"],
            grants=GRANTS_OK, template_id=TEMPLATE_ID, policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY)
        assert foreign.status == psor.STATUS_ROUTE_FAILED
        assert foreign.request_id == SPAN_REQUEST_ID
        assert foreign.payload == b""
        busy = esp.ExistingStorePair(op_end)
        busy.acquire(orig_root, deriv_root)
        busy_orig = len(opens)
        try:
            busy_result = _op_call(
                _direct_handoff(revision_id, span_id, op_end),
                address_owner, busy, orig_root, deriv_root, pub_root,
                end=op_end, reader=reader, owners=d["owners"],
                grants=GRANTS_OK, template_id=TEMPLATE_ID,
                policy=v2.POLICY,
                policy_observation=lambda: v2.POLICY)
            assert busy_result.status == psor.STATUS_ROUTE_FAILED
            assert busy_result.request_id == SPAN_REQUEST_ID
            assert busy_result.payload == b""
        finally:
            busy.release()
        assert len(opens) == busy_orig
        other = esp.ExistingStorePair(op_end + 0.25)
        other_result = _op_call(
            _direct_handoff(revision_id, span_id, op_end),
            address_owner, other, orig_root, deriv_root, pub_root,
            end=op_end, reader=reader, owners=d["owners"],
            grants=GRANTS_OK, template_id=TEMPLATE_ID,
            policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY)
        assert other_result.status == psor.STATUS_ROUTE_FAILED
        # The non-positive transport byte ceiling and the malformed
        # request identity keep the content-free failure, with the
        # fixed empty value for the malformed identity.
        ceiling_result = _op_call(
            _direct_handoff(revision_id, span_id, op_end),
            address_owner, esp.ExistingStorePair(op_end), orig_root,
            deriv_root, pub_root, end=op_end, reader=reader,
            owners=d["owners"], grants=GRANTS_OK,
            template_id=TEMPLATE_ID, policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY, byte_ceiling=0)
        assert ceiling_result.status == psor.STATUS_ROUTE_FAILED
        assert ceiling_result.request_id == SPAN_REQUEST_ID
        assert ceiling_result.payload == b""
        identity_result = _op_call(
            _direct_handoff(revision_id, span_id, op_end),
            address_owner, esp.ExistingStorePair(op_end), orig_root,
            deriv_root, pub_root, end=op_end, reader=reader,
            owners=d["owners"], grants=GRANTS_OK,
            template_id=TEMPLATE_ID, policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY, request_id="")
        assert identity_result.status == psor.STATUS_ROUTE_FAILED
        assert identity_result.request_id == ""
        assert identity_result.payload == b""
        # The original end beyond the existing whole-request
        # ceiling keeps the content-free failure.
        over = time.monotonic() + 100000.0
        over_result = _op_call(
            _direct_handoff(revision_id, span_id, over),
            address_owner, esp.ExistingStorePair(over), orig_root,
            deriv_root, pub_root, end=over, reader=reader,
            owners=d["owners"], grants=GRANTS_OK,
            template_id=TEMPLATE_ID, policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY)
        assert over_result.status == psor.STATUS_ROUTE_FAILED
        # No malformed or refused control opened a pair, started a
        # pin or ran a new admission beyond the two refused ones.
        assert len(admissions) == 2
        assert starts == []
        assert catalog_calls == []
        assert orig_reads == []
        assert rechecks == []
        assert not reached
    finally:
        client.close()
        transport.close()


def test_owned_pair_bounded_faults_keep_the_established_rows(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    w = retained_proof_world
    reached = _forbidden_session(monkeypatch)
    (
        fx, d, reader, root, payload, counts, entries, address_owner,
        transport, client, sel, revision_id, span_id,
    ) = _witness(w, tmp_path, monkeypatch, server, "rssp-fault")
    orig_root = str(d["store_root"])
    deriv_root = str(d["derived_root"])
    pub_root = str(d["root"])
    try:
        opens = _spy_existing_opens(monkeypatch)
        starts = _spy_pin_starts(monkeypatch, [])
        admissions = _spy_admissions(monkeypatch)
        # The crossed operation end before any work: the
        # established fixed result carrying the exact admitted
        # request identity, with zero pair opens and zero pin
        # work, and the pair left exactly empty.
        spent = time.monotonic() - 5.0
        spent_pair = esp.ExistingStorePair(spent)
        spent = _op_call(
            _direct_handoff(revision_id, span_id, spent),
            address_owner, spent_pair, orig_root, deriv_root,
            pub_root, end=spent, reader=reader, owners=d["owners"],
            grants=GRANTS_OK, template_id=TEMPLATE_ID,
            policy=v2.POLICY, policy_observation=lambda: v2.POLICY)
        assert spent.status == psor.STATUS_DEADLINE_EXPIRED
        assert spent.request_id == SPAN_REQUEST_ID
        assert spent.payload == b""
        assert spent_pair.original is None
        assert spent_pair.derived is None
        assert spent_pair._claimed is False
        assert opens == []
        assert starts == []
        assert admissions == []
        # The genuine second-open fault: a clean compensating close
        # fault leaves the known-open handle reachable on the
        # caller-held owner for the supported release retry, with
        # the existing safe source row.
        fault_end = time.monotonic() + 20.0
        bad_root = tmp_path / "derived-bare"
        bad_root.mkdir(mode=0o700)
        close_faults = []
        real_close = OriginalStore.close

        def faulting_close(self):
            if not close_faults:
                close_faults.append(1)
                raise AdmissionError("store close refused")
            return real_close(self)

        monkeypatch.setattr(OriginalStore, "close", faulting_close)
        fault_pair = esp.ExistingStorePair(fault_end)
        fault = _op_call(
            _direct_handoff(revision_id, span_id, fault_end),
            address_owner, fault_pair, orig_root, str(bad_root),
            pub_root, end=fault_end, reader=reader,
            owners=d["owners"], grants=GRANTS_OK,
            template_id=TEMPLATE_ID, policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY)
        monkeypatch.setattr(OriginalStore, "close", real_close)
        assert fault.status == psor.STATUS_SOURCE_UNAVAILABLE
        assert fault.request_id == SPAN_REQUEST_ID
        assert fault.payload == b""
        assert close_faults == [1]
        assert fault_pair.derived is None
        assert type(fault_pair.original) is OriginalStore
        # A known-open release state remains reachable: the
        # supported repeat releases the known-open handle.
        assert fault_pair.original._closed is False
        assert len(fault_pair.original._owner.fds) == 3
        fault_pair.release()
        assert fault_pair.original._closed is True
        assert fault_pair.original._owner.fds == set()
        # One admission cycle and one attempted pair, no pin work.
        assert len(admissions) == 1
        assert type(admissions[0]) is psr.SourceSpanAdmission
        assert opens == [
            ("original", orig_root, fault_end, fault_pair.original),
        ]
        assert starts == []
        # The exact post-staging normal-release fault over the
        # genuine operation: the registered span, the real pair
        # under its approved roots, the actual historical pin,
        # the catalog, the literal original read, the reply
        # staging and the terminal policy observation all
        # complete, and the one consumer release attempt faults
        # on the derived close: the fixed source row without
        # bytes, the independently closed original and the exact
        # known-open derived handle kept in the caller-held pair
        # for the supported explicit retry.
        src_principal = (
            PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, ("1",),
            LABELS)
        (src_root, src_payload, src_reader, src_counts) = (
            _install_policy_world(
                tmp_path, monkeypatch,
                "policy-owned-span-source-fault",
                src_principal, _policy_documents(entries)))
        src_setup = dict(src_counts)
        src_setup_ops = list(src_counts["match_operations"])
        close_seq = []
        _spy_store_closes(monkeypatch, close_seq)
        staged = _spy_wire(monkeypatch)
        release_end = time.monotonic() + 20.0
        release_pair = esp.ExistingStorePair(release_end)
        derived_close_faults = []
        real_derived_close = derived_store.Store.close

        def faulting_derived_close(self):
            if not derived_close_faults:
                derived_close_faults.append(1)
                close_seq.append("derived")
                raise derived_store.StoreError("store close refused")
            return real_derived_close(self)

        monkeypatch.setattr(derived_store.Store, "close",
                            faulting_derived_close)
        release_fault = _op_call(
            _direct_handoff(revision_id, span_id, release_end),
            address_owner, release_pair, orig_root, deriv_root,
            pub_root, end=release_end, reader=src_reader,
            owners=d["owners"], grants=GRANTS_OK,
            template_id=TEMPLATE_ID, policy=v2.POLICY,
            policy_observation=lambda: v2.POLICY)
        assert release_fault.status == psor.STATUS_SOURCE_UNAVAILABLE
        assert release_fault.request_id == SPAN_REQUEST_ID
        assert release_fault.payload == b""
        assert derived_close_faults == [1]
        # The normal attempt is the one consumer attempt: reverse
        # order, the derived close faults first and the original
        # close completes independently, no second attempt.
        assert close_seq == ["derived", "original"]
        # The original closed independently with no retained
        # descriptor; the derived close never ran, so the exact
        # known-open handle stays with the caller's pair.
        assert release_pair.original._closed is True
        assert release_pair.original._owner.fds == set()
        assert release_pair.derived._closed is False
        assert len(release_pair.derived._owner.fds) >= 1
        # The genuine operation: the separate synthetic
        # source-only record admits the exact registered span
        # once, the real pin start holds the exact pair, the wire
        # stages the complete span and the terminal observation
        # completes before the one release attempt.
        assert len(admissions) == 2
        assert type(admissions[1]) is psr.SourceSpanAdmission
        assert admissions[1].authorization.operations == (
            prs._SOURCE_READ_OPERATIONS)
        assert len(starts) == 1
        assert starts[0] == (release_pair.original, release_pair.derived)
        assert len(staged) == 1
        assert type(staged[0]) is ssw.SourceSpanWireStaged
        assert len(opens) == 3
        assert src_counts["capture"] == src_setup["capture"] + 1
        assert src_counts["read_selection"] == (
            src_setup["read_selection"] + 9)
        assert src_counts["admit"] == src_setup["admit"] + 1
        assert src_counts["match"] == src_setup["match"] + 1
        assert src_counts["match_operations"] == src_setup_ops + [
            ("sources:read",),
        ]
        # The supported explicit retry: one more reverse-order
        # attempt closes the known-open derived handle and the
        # clean original repeat is a no-op, releasing the pair.
        release_pair.release()
        assert release_pair.original._closed is True
        assert release_pair.derived._closed is True
        assert release_pair.original._owner.fds == set()
        assert release_pair.derived._owner.fds == set()
        assert close_seq == [
            "derived", "original", "derived", "original",
        ]
        monkeypatch.setattr(derived_store.Store, "close",
                            real_derived_close)
        # A non-Exception interruption over the pin start keeps the
        # earliest actual identity and still reaches the
        # independent cleanup: the held pair resources close
        # through the route's own release, with the pin owner left
        # cleanly closed.
        interrupt_end = time.monotonic() + 20.0
        interruption = KeyboardInterrupt()

        def interrupting_pin(self, *args, **kwargs):
            raise interruption

        monkeypatch.setattr(
            pin.SourceOnlyPinOwner,
            "_acquire_admitted_historical_source", interrupting_pin)
        interrupt_pair = esp.ExistingStorePair(interrupt_end)
        with pytest.raises(KeyboardInterrupt) as caught:
            _op_call(
                _direct_handoff(revision_id, span_id, interrupt_end),
                address_owner, interrupt_pair, orig_root, deriv_root,
                pub_root, end=interrupt_end, reader=reader,
                owners=d["owners"], grants=GRANTS_OK,
                template_id=TEMPLATE_ID, policy=v2.POLICY,
                policy_observation=lambda: v2.POLICY)
        assert caught.value is interruption
        # The held resources remain with the caller's exact owner
        # only as released handles: both real stores closed with
        # no retained descriptor, the pin start never completing.
        assert interrupt_pair.original._closed is True
        assert interrupt_pair.derived._closed is True
        assert interrupt_pair.original._owner.fds == set()
        assert interrupt_pair.derived._owner.fds == set()
        # The owning frame cleared its newly held observations on
        # the preserved interruption path: the route frame that
        # survives in the traceback retains neither the admission
        # nor the exact authorization.
        route_frame = None
        tb = caught.value.__traceback__
        while tb is not None:
            if tb.tb_frame.f_code.co_name == (
                    "_read_historical_source_route_owned_pair"):
                route_frame = tb.tb_frame
                break
            tb = tb.tb_next
        assert route_frame is not None
        assert route_frame.f_locals["admission"] is None
        assert route_frame.f_locals["authorization"] is None
        assert len(admissions) == 3
        assert len(opens) == 5
        assert starts == [(release_pair.original, release_pair.derived)]
        assert not reached
    finally:
        client.close()
        transport.close()


def test_retained_span_custody_refuses_incomplete_foreign_and_mixed_forms(monkeypatch):
    end = time.monotonic() + 10.0
    handoff = _direct_handoff("sha256:" + "a" * 64, "b" * 64, end)
    custody = esp.RetainedSpanStoreCustody()
    pair = esp.ExistingStorePair(end)
    partial_custody = object.__new__(esp.RetainedSpanStoreCustody)
    missing_pair_slot = esp.RetainedSpanStoreCustody()
    del missing_pair_slot.pair
    roots = ("/owned-originals", "/owned-derived", "/owned-publication")
    cases = (
        (None, None, roots),
        (None, object(), roots),
        (None, esp.SearchStoreCustody(), roots),
        (None, partial_custody, roots),
        (None, missing_pair_slot, roots),
        (pair, custody, roots),
        (None, custody, ("relative", *roots[1:])),
        (None, custody, (roots[0], None, roots[2])),
        (None, custody, (*roots[:2], "/")),
    )

    def no_source_work(*args, **kwargs):
        pytest.fail("malformed custody reached source admission or reservation")

    monkeypatch.setattr(psor.hiso, "_admit_owned_historical_source", no_source_work)
    monkeypatch.setattr(esp.RetainedSpanStoreCustody, "reserve", no_source_work)
    for given_pair, given_custody, given_roots in cases:
        result = _op_call(
            handoff, None, given_pair, *given_roots, end=end, store_custody=given_custody,
        )
        assert result == psor.OnlineSourceRouteResult(
            SPAN_REQUEST_ID, psor.STATUS_ROUTE_FAILED, b"",
        )
    assert custody.pair is None and not custody._reservation.locked()
    assert not pair._claimed and pair.original is pair.derived is None


@pytest.fixture
def span_custody_world(retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    registered = _witness(retained_proof_world, tmp_path, monkeypatch, server, "span-custody")
    fx, d, reader, _, _, _, entries, address_owner, worker, client, sel, revision_id, span_id = (
        registered
    )
    try:
        source_principal = (PRINCIPAL_ID, VERIFIER, OPERATIONS_SRC, CORPORA, ("1",), LABELS)
        _, _, source_reader, _ = _install_policy_world(
            tmp_path, monkeypatch, "policy-span-custody", source_principal,
            _policy_documents(entries),
        )
        yield SimpleNamespace(
            fx=fx, roots=tuple(str(d[key]) for key in ("store_root", "derived_root", "root")),
            owners=d["owners"], reader=reader, source_reader=source_reader,
            address_owner=address_owner, selector=sel, revision_id=revision_id, span_id=span_id,
            source_principal=source_principal, entries=entries,
        )
    finally:
        client.close()
        worker.close()


def _custody_span(world, custody, *, end=None, handoff=None, span_id=None, reader=None):
    if end is None:
        end = time.monotonic() + 25.0
    if handoff is None:
        handoff = _direct_handoff(world.revision_id, span_id or world.span_id, end)
    return _op_call(
        handoff, world.address_owner, None, *world.roots, end=end,
        reader=world.source_reader if reader is None else reader, owners=world.owners,
        grants=GRANTS_OK, template_id=TEMPLATE_ID, policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY, store_custody=custody,
    )


@pytest.mark.parametrize("crossed", (False, True), ids=("release", "cutoff"))
def test_retained_span_custody_releases_after_actual_authorization_and_settlement(
    span_custody_world, monkeypatch, crossed,
):
    world = span_custody_world
    custody = esp.RetainedSpanStoreCustody()
    end = time.monotonic() + 25.0
    raw_owner, raw_peer = _pair()
    suffix = b"following-bytes"
    with raw_owner, raw_peer:
        raw_owner.settimeout(1.25)
        raw_peer.sendall(_span_head(_span_target(world.revision_id, world.span_id), AUTH) + suffix)
        handoff = _input_call(raw_owner, world.reader, end=end)
    assert handoff.end is end and handoff.unconsumed_suffix == suffix

    phases, pairs, terminal = [], [], []
    opens = _spy_existing_opens(monkeypatch)
    starts = _spy_pin_starts(monkeypatch, phases)
    _spy_pin_closes(monkeypatch, phases)
    _spy_store_closes(monkeypatch, phases)
    staged = _spy_wire(monkeypatch)
    real_admit = psor.hiso._admit_owned_historical_source
    real_terminal = psor.hiso._terminal_historical_source_release
    real_reserve = custody.reserve
    real_attach = custody.attach
    real_settle = custody.settle
    real_clock = time.monotonic

    def admit(*args, **kwargs):
        assert kwargs["end"] is end
        admission, authorization = real_admit(*args, **kwargs)
        assert authorization is admission.authorization
        phases.append("authorization")
        return admission, authorization

    def reserve():
        assert phases == ["authorization"] and opens == []
        real_reserve()
        phases.append("reserve")

    def attach(pair):
        assert phases == ["authorization", "reserve"] and opens == []
        assert type(pair) is esp.ExistingStorePair and pair.end is end
        assert pair.original is pair.derived is None and not pair._claimed
        real_attach(pair)
        pairs.append(pair)
        phases.append("attach")

    def terminal_check(admission, authorization, cutoff):
        assert cutoff is end and authorization is admission.authorization
        assert len(staged) == 1 and not pairs[0].derived._closed
        real_terminal(admission, authorization, cutoff)
        terminal.append(authorization)
        phases.append("terminal")

    def clock():
        if phases[-1:] == ["settled"]:
            phases.append("final-cutoff")
            return end if crossed else real_clock()
        return real_clock()

    def settle():
        assert phases[-3:] == ["terminal", "derived", "original"]
        assert custody.pair is pairs[0]
        confirmed = real_settle()
        assert confirmed is True
        assert custody.pair is None and not custody._reservation.locked()
        phases.append("settled")
        return confirmed

    monkeypatch.setattr(psor.hiso, "_admit_owned_historical_source", admit)
    monkeypatch.setattr(psor.hiso, "_terminal_historical_source_release", terminal_check)
    monkeypatch.setattr(custody, "reserve", reserve)
    monkeypatch.setattr(custody, "attach", attach)
    monkeypatch.setattr(custody, "settle", settle)
    monkeypatch.setattr(psor, "time", SimpleNamespace(monotonic=clock))

    result = _custody_span(world, custody, end=end, handoff=handoff)

    pair, = pairs
    assert opens == [
        ("original", world.roots[0], end, pair.original),
        ("derived", world.roots[1], end, pair.derived),
    ]
    assert opens[0][2] is opens[1][2] is end
    assert starts == [(pair.original, pair.derived)] and len(terminal) == 1
    assert phases == [
        "authorization", "reserve", "attach", ("pin-start", pair.original, pair.derived),
        ("pin-close", "ACTIVE", "CLOSED"), "terminal", "derived", "original", "settled",
        "final-cutoff",
    ]
    assert pair.original._owner.fds == pair.derived._owner.fds == set()
    assert result.request_id == SPAN_REQUEST_ID and handoff.unconsumed_suffix == suffix
    if crossed:
        assert (result.status, result.payload) == (psor.STATUS_DEADLINE_EXPIRED, b"")
    else:
        assert result.status == psor.STATUS_SUCCESS and result.payload == staged[0].payload
        document = json.loads(result.payload)
        assert document["revision_id"] == world.revision_id
        assert document["excerpt"].encode() == world.fx["oracle"]["neighbor_bytes"][:32]


def test_retained_span_custody_pending_pair_keeps_source_order_and_retries(
    span_custody_world, tmp_path, monkeypatch,
):
    world = span_custody_world
    custody = esp.RetainedSpanStoreCustody()
    pair_events, attempts = [], []
    opens = _spy_existing_opens(monkeypatch)
    admissions = _spy_admissions(monkeypatch)
    _spy_store_closes(monkeypatch, attempts)
    staged = _spy_wire(monkeypatch)
    real_reserve = custody.reserve
    real_attach = custody.attach
    real_derived_close = derived_store.Store.close

    def reserve():
        assert type(admissions[-1]) is psr.SourceSpanAdmission
        pair_events.append("reserve")
        real_reserve()

    def attach(pair):
        pair_events.append("attach")
        real_attach(pair)

    def busy_close(store):
        attempts.append("derived-busy")
        raise derived_store.StoreError("bounded close-entry fixture")

    monkeypatch.setattr(custody, "reserve", reserve)
    monkeypatch.setattr(custody, "attach", attach)
    monkeypatch.setattr(derived_store.Store, "close", busy_close)

    result = _custody_span(world, custody)
    pending = custody.pair

    unavailable = psor.OnlineSourceRouteResult(SPAN_REQUEST_ID, psor.STATUS_SOURCE_UNAVAILABLE, b"")
    assert result == unavailable and len(staged) == 1
    assert type(pending) is esp.ExistingStorePair and not custody._reservation.locked()
    assert pending.original._closed and pending.original._owner.fds == set()
    assert not pending.derived._closed and pending.derived._owner.fds
    assert attempts == ["derived-busy", "original"]
    assert pair_events == ["reserve", "attach"] and len(opens) == 2

    assert _custody_span(world, custody) == unavailable
    assert custody.pair is pending and pair_events == ["reserve", "attach", "reserve"]
    assert _custody_span(world, custody, span_id="f" * 64) == unavailable
    assert type(admissions[-1]) is psr.SourceSpanRefused
    withdrawn = next(
        (row.revision_id, row.source_scope_sha256)
        for row in world.entries
        if row.revision_id == world.revision_id
        and row.scope_bytes == pcs._scope_bytes(world.selector.scope)
    )
    _, _, denied_reader, denied_counts = _install_policy_world(
        tmp_path, monkeypatch, "policy-span-custody-denied", world.source_principal,
        _policy_documents(world.entries, withdraw=(world.selector.document_id, withdrawn)),
    )
    assert _custody_span(world, custody, reader=denied_reader) == unavailable
    assert denied_counts["capture"] == denied_counts["admit"] == 1
    assert pair_events == ["reserve", "attach", "reserve"]
    assert len(opens) == 2 and len(staged) == 1 and len(admissions) == 4
    assert attempts == ["derived-busy", "original"]
    assert custody.pair is pending

    monkeypatch.setattr(derived_store.Store, "close", real_derived_close)
    custody.retry_release()
    assert custody.pair is None and not custody._reservation.locked()
    assert pending.derived._closed and pending.derived._owner.fds == set()
    assert attempts == ["derived-busy", "original", "derived", "original"]


def _assert_custody_references_cleared(fault):
    names = {
        "read_online_serving_source_span_owned_pair", "read_historical_source_route_owned_pair",
        "_read_historical_source_route_owned_pair",
    }
    observed = set()
    trace = fault.__traceback__
    while trace is not None:
        frame = trace.tb_frame
        if frame.f_code.co_name in names:
            observed.add(frame.f_code.co_name)
            assert all(frame.f_locals[name] is None for name in (
                "store_custody", "store_pair", "original_root", "derived_root", "store_root",
            ))
        trace = trace.tb_next
    assert observed == names


def test_retained_span_custody_keeps_uncertain_close_and_first_interruption(
    span_custody_world, monkeypatch,
):
    world = span_custody_world
    custody = esp.RetainedSpanStoreCustody()
    fault = KeyboardInterrupt("bounded span pin interruption")
    cleanup_fault = SystemExit("bounded lower close interruption")
    hits = []
    opens = _spy_existing_opens(monkeypatch)
    real_close = os.close
    real_derived_close = derived_store.Store.close

    def interrupting_pin(*args, **kwargs):
        raise fault

    def uncertain_close(store):
        targets = set(store._owner.fds)
        target = min(targets)

        def interrupted(fd):
            if fd == target:
                hits.append(fd)
                real_close(fd)
                raise cleanup_fault
            return real_close(fd)

        with monkeypatch.context() as patch:
            patch.setattr(os, "close", interrupted)
            return real_derived_close(store)

    monkeypatch.setattr(
        pin.SourceOnlyPinOwner, "_acquire_admitted_historical_source", interrupting_pin,
    )
    monkeypatch.setattr(derived_store.Store, "close", uncertain_close)
    with pytest.raises(KeyboardInterrupt) as caught:
        _custody_span(world, custody)

    assert caught.value is fault
    _assert_custody_references_cleared(fault)
    pending = custody.pair
    assert type(pending) is esp.ExistingStorePair and len(hits) == 1
    assert pending.derived._closed and pending.derived._owner.unknown == set(hits)
    assert pending.original._closed and pending.original._owner.fds == set()
    assert pending.derived._owner.fds == set() and not custody._reservation.locked()
    def retry_close(fd):
        assert fd not in hits
        return real_close(fd)

    monkeypatch.setattr(derived_store.Store, "close", real_derived_close)
    with monkeypatch.context() as patch:
        patch.setattr(os, "close", retry_close)
        with pytest.raises(esp.StorePairError):
            custody.retry_release()
    assert custody.pair is pending and pending.derived._owner.unknown == set(hits)
    assert _custody_span(world, custody).status == psor.STATUS_SOURCE_UNAVAILABLE
    assert custody.pair is pending and len(opens) == 2 and len(hits) == 1


def test_retained_span_custody_partial_rollback_and_competing_reservation(
    span_custody_world, monkeypatch,
):
    world = span_custody_world
    custody = esp.RetainedSpanStoreCustody()
    opens = _spy_existing_opens(monkeypatch)
    admissions = _spy_admissions(monkeypatch)
    end = time.monotonic() + 20.0
    real_original_close = OriginalStore.close
    unavailable = psor.OnlineSourceRouteResult(SPAN_REQUEST_ID, psor.STATUS_SOURCE_UNAVAILABLE, b"")

    custody.reserve()
    try:
        assert _custody_span(world, custody, end=end) == unavailable
        assert custody._reservation.locked() and custody.pair is None
        assert len(admissions) == 1 and opens == []
    finally:
        custody.settle()

    def faulting_open(_cls, root, *, end):
        assert root == world.roots[1] and end is cutoff
        raise OSError("bounded second open fixture")

    def busy_original_close(store):
        raise AdmissionError("bounded rollback close fixture")

    cutoff = time.monotonic() + 20.0
    monkeypatch.setattr(derived_store.Store, "_open_existing", classmethod(faulting_open))
    monkeypatch.setattr(OriginalStore, "close", busy_original_close)
    assert _custody_span(world, custody, end=cutoff) == unavailable
    pending = custody.pair
    assert type(pending) is esp.ExistingStorePair and pending.end is cutoff
    assert len(opens) == 1 and opens[0][3] is pending.original
    assert pending.derived is None and not pending.original._closed
    assert pending.original._owner.fds and not custody._reservation.locked()
    monkeypatch.setattr(OriginalStore, "close", real_original_close)
    custody.retry_release()
    assert custody.pair is None and pending.original._closed
    assert pending.original._owner.fds == set() and len(admissions) == 2


def test_retained_span_later_retry_cannot_supply_earlier_settlement_confirmation(
    span_custody_world, monkeypatch,
):
    world = span_custody_world
    custody = esp.RetainedSpanStoreCustody()
    real_confirm = custody._confirmed_clean
    real_settle = custody.settle
    checked = []
    staged = _spy_wire(monkeypatch)

    def confirm(pair):
        assert custody._reservation.locked()
        checked.append(pair)
        if len(checked) == 1:
            raise OSError("bounded settlement observation fault")
        return real_confirm(pair)

    def settle_then_retry():
        confirmed = real_settle()
        retained = custody.pair
        assert type(retained) is esp.ExistingStorePair and checked == [retained]
        assert retained.original._closed and retained.derived._closed
        assert not custody._reservation.locked()
        # The later explicit retry confirms the same pair and clears the slot
        # before the earlier operation sees its own settlement result.
        custody.retry_release()
        assert checked == [retained, retained] and custody.pair is None
        return confirmed

    monkeypatch.setattr(custody, "_confirmed_clean", confirm)
    monkeypatch.setattr(custody, "settle", settle_then_retry)

    result = _custody_span(world, custody)

    assert len(staged) == 1 and len(checked) == 2
    assert result == psor.OnlineSourceRouteResult(
        SPAN_REQUEST_ID, psor.STATUS_SOURCE_UNAVAILABLE, b"",
    )
    assert custody.pair is None and not custody._reservation.locked()
