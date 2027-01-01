"""Bounded private serving search operation witnesses (objective 014,
PAR-014-SERVING-SEARCH-INPUT-CONSUMER-A).

One private bounded composition
(``private_online_serving_search.
execute_serving_search_operation``) of the exact accepted serving
input - the exact successful serving request handoff (the reviewed
``private_online_serving_request_handoff.
handoff_accepted_request`` outcome) or the new input owner's exact
accepted serving input handoff (the reviewed
``private_online_serving_input.read_online_serving_input``
outcome), each with its one raw application admission, the reviewed
serving operation slot cut
(``private_online_serving_slots.admit_serving_operation``) and the
already admitted search entry
(``private_online_search_route.
_execute_admitted_online_search_route_admitted``): the input
boundary precedes the slot cut, the original binding is captured
before acquisition, the actual owned slot is held through the
synchronous work and the actual owned cleanup and released exactly
once after cleanup, the actual slot refusal projects through the
existing refusal mapper to the existing 429, 504 and fixed safe
refusal, the final strict clock check after the actual owned cleanup
withholds the successful bytes on an expiry during the cleanup, and
the result is the existing complete private search result or the
existing finite refusal value.  The focused witnesses reuse the
reviewed retained source test setup, the genuine synthetic selected
enriched publications of the locked dual pipeline and the genuine
current search policy world over the same selected publication: the
positive witness on the real admitted envelope over an ordinary
decoded method reaches the actual handoff and slot owners, the
actual admitted search, the retained query and the strict search
wire, recording the original ID, end and admission identity at each
boundary, the capacity during the owned resource cleanup and the
complete original-source search bytes with the matching ID, while
the raw application admission occurs once in the preceding handoff;
the second positive witness on the real synthetic socket fixture of
the installed input owner (the ordinary complete search request
split across reads with the exact body prefix in the same read as
the head terminator and the following bytes beyond the current
request) is passed directly to the owned entry without a fixture
conversion, the genuine typed application admission occurs once in
the input owner's preceding handoff only, the existing query,
retained source and final policy checks return the complete exact
search result under the same end, and the original stream state and
the following bytes remain with the enclosing owner; the bounded
negatives keep the existing fixed safe refusal, the existing 504 or
the existing 429 with zero query work (the foreign handoff, the
answer handoff, the body-free handoff, the mismatched or malformed
trusted request identity, the mismatched or non-primitive original
end, the definite observed expiry and the foreign pool), the
bounded accepted-input negatives keep the established safe refusal
before any slot or query work (the absent or foreign route
admission, the answer route, the mismatched trusted request
identity, the mismatched original end, the invalid prefix metadata,
the non-integer declared body length and the shorter consumed
prefix carrying a retained nonempty suffix), the binding that
drifted across the slot cut or before the usable return keeps the
existing fixed safe refusal without or with the withheld successful
bytes, and the test-controlled interruption and the ordinary
staging failure demonstrate the cleanup order - the exact slot
released exactly once after the owned closure, with the capacity
recovered and the independent slot untouched - while a non-Exception
interruption propagates by identity with the scoped aliases
cleared.  The private connected entry witnesses add the
pre-slot readiness decision over the matching configured online
observations: the one combined readiness projection over the
admitted read's own retained selected policy publication epoch
with no additional policy capture or reread at the boundary
releases the one existing slot admission and the stubbed
admitted search entry with the gate observed before the slot cut,
while the missing readiness, the mismatched expected search
snapshot, the stale admitted policy epoch, the mode outside the
ordinary online mode and the malformed trusted readiness keep the
exact fixed profile-unavailable application response with zero
slot or query work, the malformed accepted body or changed bound
handoff keeps the current input refusal before any readiness
decision, and the definite crossing of the same original end
after the readiness evaluation keeps the owner's definite
deadline projection for every outcome, the nominal
selection carrying a foreign snapshot identity member keeps
the exact fixed profile-unavailable application response
before the expected identity comparison with zero comparison
observations and zero slot or query work, and the non-Exception
interruption of the one readiness projection propagates by
identity with zero later slot or query work while the two
surviving product frames of the bounded gate callback and the
gate body keep no bound observation argument, held record,
outcome or extracted status reference, and the non-Exception
interruption of the bounded cutoff observation after the
projection release of an exact nominal outcome carrying a
synthetic non-authoritative status member keeps the same
bounded frame lifetime with zero later slot or query work.
All synthetic and
offline: the owned loopback session over
the controlled synthetic worker and the cached synthetic CPU fixture
are the only execution; the resident session loads no model package
or weights.  Bounded pytest in owned scratch: wall 120 s, CPU 60 s,
address space 1 GiB, one thread.  Baseline NOT_RUN.  DHA NONE.
"""
import dataclasses
import datetime
import inspect
import json
import socket
import sys
import time
import threading
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_private_citation_source import (  # noqa: E402
    SUPPLIED,
    VERIFIER,
)
from test_private_online_search_owner import (  # noqa: E402
    ANSWER_OPERATIONS,
    BOUNDARIES,
    LANGUAGES,
    MAX_RESULT_COUNT,
    MODES,
    QUESTION,
    SEARCH_OPERATIONS,
    SEARCH_PRINCIPAL,
    _assert_public_oracle,
    _counted_close,
    _counted_encode,
    _counted_expose,
    _counting_full_loads,
    _policy_documents,
    _policy_world,
    _recorded_dispatch,
    _route_admission,
    _search_doc,
    _source_key,
    _tracking_evidence,
    _tracking_prepare,
    search_owner_world,  # noqa: F401
    short_titled_product,  # noqa: F401
)
from test_private_online_search_result import _stage_clock  # noqa: E402
from test_rerank_normal_composition import (  # noqa: E402
    LIMIT,
    MODEL_FP,
    OWNER,
    REQUEST_ID,
    UID,
    _profile_inputs,
    _transport_setup,
)
from test_rerank_local_transport import ControlledCollaborator  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_enriched_verified_partition_composition import (  # noqa: E402
    _owners,
)
from test_rerank_pair_request import (  # noqa: E402
    expected_fingerprint,
    native_fixture,
)
from test_contextualization_owned_reuse import (  # noqa: E402
    POLICY,
)
from test_online_hybrid_product_narrowing import (  # noqa: E402
    _product_ordinal,
    _scorer_spies,
)

from slaif_raggedized_helper import (  # noqa: E402
    private_online_http_envelope as hpe,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_http_response as phr,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_refusal_wire as prw,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_request_body as rob,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_route_admission as pra,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_search_owner as poso,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_search_result as sor,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_search_route as psrt,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_search_wire as psw,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_input as sio,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_request_handoff as hsrf,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_response as srr,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_search as pss,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_slots as psl,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_status as psst,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_query as query,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_local_transport as rlt,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_profile_readiness as rpr,
)
from slaif_raggedized_helper import (  # noqa: E402
    config as cfg,
)
from slaif_raggedized_helper.schema import (  # noqa: E402
    QualificationRecord,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_request as ppr,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)

# The trusted response byte ceiling for the ordinary staged runs: a
# finite positive int far above the complete two-hit document.
BYTE_CEILING = 1_000_000

# The body ceiling for the accepted handoff: a finite positive int
# far above the synthetic search body.
BODY_CEILING = 4096

# The finite head and read bounds for the installed input owner:
# the reviewed head reader's bounded per-receive discipline under
# the supported transport read length range.
HEAD_BOUND = 8192
READ_BOUND = 1024

# The bounded synthetic answer principal of the same reviewed shape
# as the retained search principal.
ANSWER_PRINCIPAL = ("so-answer", VERIFIER, ANSWER_OPERATIONS,
                    ("ctx",), ("1",), ("internal",))

# The exact finite outward field sets in their fixed wire order.
TOP_KEYS = ("request_id", "snapshot_id", "status", "retrieval_mode",
            "degraded", "degradation_reason", "timings_ms", "hits")
HIT_KEYS = ("chunk_id", "document_id", "document_revision", "title",
            "excerpt", "source_spans", "dense_score", "lexical_score",
            "fused_score", "rerank_score")

# The measured genuine recheck counts over the same selected
# publication, asserted by phase: the complete owned work of the
# normal run - the one guarded pin start (three genuine
# reobservations of the exact legacy record), the six kernel
# boundaries (two genuine rereads each), one pre-write recheck
# each at the admitted tokenizer and CPU forward, and the released
# two-source evidence sequence (two genuine rereads per provider
# call) plus the owner's one terminal release recheck - the route's
# one final recheck after the staged bytes are complete, and the
# slot cut's one recheck before the owned work.
RECHECKS_ENCODE_PRE_WRITE = 2
RECHECKS_OWNER_FULL = 3 + 12 + RECHECKS_ENCODE_PRE_WRITE + 2 * 34 + 1
RECHECKS_ROUTE_FULL = RECHECKS_OWNER_FULL + 1
RECHECKS_OPERATION_FULL = RECHECKS_ROUTE_FULL + 1


def _pair():
    owner, peer = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    return owner, peer


def _search_envelope(body_length):
    return hpe.AdmittedHTTPEnvelope(
        route=hpe.HTTPRouteKind.SEARCH,
        method=hpe.ROUTE_METHODS[hpe.HTTPRouteKind.SEARCH],
        revision_id=None,
        span_id=None,
        image_id=None,
        body_length=body_length,
    )


def _answer_envelope(body_length):
    return hpe.AdmittedHTTPEnvelope(
        route=hpe.HTTPRouteKind.ANSWER,
        method=hpe.ROUTE_METHODS[hpe.HTTPRouteKind.ANSWER],
        revision_id=None,
        span_id=None,
        image_id=None,
        body_length=body_length,
    )


def _policy(tmp_path, monkeypatch, fx, name, principal=SEARCH_PRINCIPAL):
    # One genuine current-policy world over the held publication's
    # exact admitted membership pairs.
    documents = _policy_documents(fx["membership_entries"])
    return _policy_world(tmp_path, monkeypatch, name, principal, documents)


def _handoff_search(tmp_path, monkeypatch, fx, name, *, end,
                    request_id=REQUEST_ID, reader=None, counts=None,
                    envelope_for_length=None):
    # The actual accepted search handoff over the genuine policy
    # world: the raw application admission occurs once here, in the
    # preceding handoff, before the slot cut.  The envelope is the
    # direct admitted envelope by default or the supplied builder
    # of the measured body length.
    if reader is None:
        _root, _payload, reader, counts = _policy(
            tmp_path, monkeypatch, fx, name)
    if envelope_for_length is None:
        envelope_for_length = _search_envelope
    body = json.dumps(_search_doc()).encode("utf-8")
    owner, peer = _pair()
    owner.settimeout(1.25)
    peer.sendall(body)
    # The current supplied-input keyword of the reviewed shared
    # accepted-request handoff signature.
    handoff = hsrf.handoff_accepted_request(
        envelope_for_length(len(body)), owner, b"", end=end,
        body_ceiling_bytes=BODY_CEILING, request_id=request_id,
        reader=reader, supplied_bytes=SUPPLIED,
        max_result_count=MAX_RESULT_COUNT,
        supported_retrieval_modes=MODES,
        supported_response_languages=LANGUAGES,
    )
    return handoff, reader, counts, owner, peer


def _peer_run(fn):
    # The bounded synthetic peer sender: the fragments go out in
    # order on the test-owned peer, and a send error stays owned
    # by the test.
    def _run():
        try:
            fn()
        except OSError:
            pass

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()
    return thread


def _input_owner_search(tmp_path, monkeypatch, fx, name, *, end,
                        request_id=REQUEST_ID):
    # The real synthetic socket fixture over the installed input
    # owner: the ordinary complete search request (the request
    # line, the fields and the one empty CRLF terminator, the
    # declared body and the following bytes) is split across
    # reads, the exact body prefix arrives in the same read as the
    # head terminator, and the remaining body and the bytes beyond
    # the current request arrive afterwards.  The genuine typed
    # application admission occurs once, in the input owner's
    # preceding handoff, before the slot cut.  The sender is
    # joined before the return so the following bytes are already
    # delivered to the enclosing owner.
    _root, _payload, reader, counts = _policy(
        tmp_path, monkeypatch, fx, name)
    body = json.dumps(_search_doc()).encode("utf-8")
    owner, peer = _pair()
    owner.settimeout(1.25)
    trailing = b"after-body"
    head = (b"POST /v1/search HTTP/1.1\r\n"
            b"Host: synthetic-014\r\n"
            b"Authorization: Bearer " + SUPPLIED + b"\r\n"
            b"Content-Length: " + str(len(body)).encode("ascii")
            + b"\r\n\r\n")
    cut = 7
    fragments = [
        b"POST /v1/se",
        b"arch HTTP/1.1\r\nHost: synthetic-014\r\nAuthoriz",
        b"ation: Bearer " + SUPPLIED + b"\r\nContent-L",
        b"ength: " + str(len(body)).encode("ascii") + b"\r\n\r\n"
        + body[:cut],
        body[cut:],
        trailing,
    ]
    assert b"".join(fragments) == head + body + trailing

    def _split():
        for fragment in fragments:
            peer.sendall(fragment)
            time.sleep(0.06)

    thread = _peer_run(_split)
    handoff = sio.read_online_serving_input(
        owner, end=end,
        head_bound_bytes=HEAD_BOUND,
        read_bound_bytes=READ_BOUND,
        body_ceiling_bytes=BODY_CEILING,
        request_id=request_id,
        reader=reader,
        max_result_count=MAX_RESULT_COUNT,
        supported_retrieval_modes=MODES,
        supported_response_languages=LANGUAGES,
    )
    thread.join(timeout=5.0)
    assert not thread.is_alive()
    return handoff, reader, counts, owner, peer, body, trailing

def _seams(tmp_path, monkeypatch, fx, pool):
    # The standard evidence seams over the reviewed owner, wire and
    # policy record, with the slot capacity sampled at each genuine
    # recheck and the staging phase marked for the recheck
    # attribution.
    boundaries = []
    _tracking_prepare(monkeypatch, boundaries)
    preps, evidence_calls = [], []
    _tracking_evidence(monkeypatch, preps, evidence_calls)
    exposes = []
    _counted_expose(monkeypatch, exposes)
    loads = []
    _counting_full_loads(monkeypatch, loads)
    runtime, definition = native_fixture(tmp_path)
    (troot, collaborator, transport, client,
     composition) = _transport_setup(tmp_path, definition, runtime)
    dispatch_ends = []
    _recorded_dispatch(client, dispatch_ends)
    recheck_calls = []
    active_samples = []
    phase = {"staged": False}
    real_recheck = ppr.PolicyRequestAdmission.recheck

    def counting_recheck(self, *, deadline_ms):
        recheck_calls.append(
            (id(self), deadline_ms, phase["staged"]))
        active_samples.append(pool._active)
        return real_recheck(self, deadline_ms=deadline_ms)

    monkeypatch.setattr(ppr.PolicyRequestAdmission, "recheck",
                        counting_recheck)
    real_stage = psw.stage_search_response_wire

    def stage_then_mark(response, byte_ceiling):
        staged = real_stage(response, byte_ceiling)
        phase["staged"] = True
        return staged

    monkeypatch.setattr(psw, "stage_search_response_wire",
                        stage_then_mark)
    closes = []
    _counted_close(monkeypatch, closes)
    encodes = []
    _counted_encode(fx["encoder"], encodes, monkeypatch)
    spies = _scorer_spies(monkeypatch)
    return {
        "composition": composition,
        "client": client,
        "transport": transport,
        "collaborator": collaborator,
        "boundaries": boundaries,
        "preps": preps,
        "evidence_calls": evidence_calls,
        "exposes": exposes,
        "loads": loads,
        "dispatch_ends": dispatch_ends,
        "recheck_calls": recheck_calls,
        "active_samples": active_samples,
        "encodes": encodes,
        "closes": closes,
        "spies": spies,
        "runtime": runtime,
        "definition": definition,
    }


def _call(fx, seams, handoff, *, request_id=REQUEST_ID, end, slots,
          byte_ceiling=BYTE_CEILING):
    # One private bounded serving search operation over the fixture
    # serving world; the fixture values supply the stores, root,
    # encoder and pointer identity.
    d = fx["d"]
    return pss.execute_serving_search_operation(
        handoff, request_id, end=end, slots=slots,
        originals=d["store"],
        derived=d["derived"],
        store_root=str(fx["root"]),
        encoder=fx["encoder"],
        composition=seams["composition"],
        expected_snapshot_id=fx["final1"],
        expected_generation=1,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=POLICY,
        policy_observation=lambda: POLICY,
        default_result_count=4,
        max_result_count=MAX_RESULT_COUNT,
        byte_ceiling=byte_ceiling,
    )



# The canonical gateway backend fingerprint of the connected
# readiness witness: the exact nominal shape the reviewed status
# projection admits.
_GATEWAY_ROUTE_ID = "sha256:" + "e" * 64
# The other selected snapshot identity of the mismatched expected
# snapshot witness: a valid fingerprint shape the retained
# selection does not carry.
_OTHER_FINAL = "sha256:" + "d" * 64

_EXAMPLE_CONFIG = (Path(__file__).resolve().parents[2] / "config"
                   / "examples" / "example-config.json")
_SELECTED_PROFILES = None


def _selected_profiles():
    # The existing selector's result over the shipped synthetic
    # example configuration.
    global _SELECTED_PROFILES
    if _SELECTED_PROFILES is None:
        selection = rpr.select_profiles(
            cfg.load_config(str(_EXAMPLE_CONFIG)))
        assert selection.status == rpr.SELECTION_SELECTED
        assert selection.rerank is not None \
            and selection.query is not None
        _SELECTED_PROFILES = selection
    return _SELECTED_PROFILES


def _connected_selection(snapshot_id, policy_epoch, **overrides):
    # The current admitted serving configuration of the connected
    # search witness: the ordinary online mode over the fixture
    # snapshot and policy epoch with the selected profiles.
    selected = _selected_profiles()
    base = dict(serving_mode=psst.SERVING_MODE_ONLINE,
                snapshot_id=snapshot_id, policy_epoch=policy_epoch,
                route_identity=_GATEWAY_ROUTE_ID,
                code_scope="code-synthetic-a",
                model_scope="model-synthetic-a",
                runtime_scope="runtime-synthetic-a",
                rerank_profile=selected.rerank,
                query_profile=selected.query)
    base.update(overrides)
    return psst.ServingStatusSelection(**base)


def _connected_snapshot(snapshot_id, policy_epoch, **overrides):
    base = dict(snapshot_id=snapshot_id, policy_epoch=policy_epoch,
                ready=True)
    base.update(overrides)
    return psst.SnapshotObservation(**base)


def _connected_gateway(policy_epoch):
    # The trusted gateway observation with the live-qualified
    # GATEWAY-01 route evidence bound to the selected scopes.
    return psst.GatewayObservation(
        route_identity=_GATEWAY_ROUTE_ID, policy_epoch=policy_epoch,
        ready=True,
        route_evidence=psst.RouteEvidence(
            _GATEWAY_ROUTE_ID, psst.GATEWAY_RESPONSES_API,
            QualificationRecord(
                test_name=psst.GATEWAY_QUALIFICATION_TEST_NAME,
                recorded_at=datetime.datetime(
                    2026, 1, 2, tzinfo=datetime.timezone.utc),
                code_scope="code-synthetic-a",
                model_scope="model-synthetic-a",
                runtime_scope="runtime-synthetic-a",
                mode=psst.RECORD_MODE_LIVE,
                status=psst.RECORD_STATUS_PASS)))


def _connected_profile(policy_epoch):
    # The serving owner's current epoch-bound profile observation
    # over the fully ready nominal report.
    selected = _selected_profiles()
    selection = rpr.SelectionReport(
        rpr.SELECTION_SELECTED, selected.rerank, selected.query,
        None)
    readiness = rpr.ReadinessAssessment(
        rpr.READINESS_READY, (), True, True, "qualified", ())
    return psst.ProfileObservation(
        rpr.ProfileReadinessReport(selection, readiness),
        policy_epoch)


def _ready_connected_facts(snapshot_id, policy_epoch):
    # The matching configured online observations of the connected
    # search witness: selection, snapshot, gateway, profile and
    # the configured fallback (absent).
    return (_connected_selection(snapshot_id, policy_epoch),
            _connected_snapshot(snapshot_id, policy_epoch),
            _connected_gateway(policy_epoch),
            _connected_profile(policy_epoch),
            None)


def _call_connected(fx, handoff, *, request_id=REQUEST_ID, end, slots,
                    byte_ceiling=BYTE_CEILING, expected_snapshot_id,
                    selection, snapshot, gateway, profile, fallback,
                    composition=None):
    # One private connected serving search operation over the
    # fixture serving world: the fixture values supply the stores,
    # root, encoder and pointer identity, and the trusted
    # readiness observations are supplied by the witness.
    d = fx["d"]
    return pss._execute_connected_serving_search_operation(
        handoff, request_id, end=end, slots=slots,
        originals=d["store"],
        derived=d["derived"],
        store_root=str(fx["root"]),
        encoder=fx["encoder"],
        composition=composition,
        expected_snapshot_id=expected_snapshot_id,
        expected_generation=1,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=POLICY,
        policy_observation=lambda: POLICY,
        default_result_count=4,
        max_result_count=MAX_RESULT_COUNT,
        byte_ceiling=byte_ceiling,
        selection=selection, snapshot=snapshot,
        gateway=gateway, profile=profile, fallback=fallback)

def _hit_from_json(hit):
    # The public hit reconstructed from the staged JSON for the
    # independent literal-byte, offset, identity and fragment-order
    # excerpt oracle.
    return sor.SearchHit(
        chunk_id=hit["chunk_id"],
        document_id=hit["document_id"],
        document_revision=hit["document_revision"],
        title=hit["title"],
        excerpt=hit["excerpt"].encode("utf-8"),
        source_spans=tuple(
            sor.SearchSourceSpan(
                block_id=span["block_id"], start=span["start"],
                end=span["end"], anchor=span["anchor"])
            for span in hit["source_spans"]
        ),
        dense_score=hit["dense_score"],
        lexical_score=hit["lexical_score"],
        fused_score=hit["fused_score"],
        rerank_score=hit["rerank_score"],
    )


def _module_frames(exc_value):
    frames = []
    traceback = exc_value.__traceback__
    while traceback is not None:
        frame = traceback.tb_frame
        if frame.f_globals.get("__name__") == (
            "slaif_raggedized_helper.private_online_serving_search"
        ):
            frames.append(frame)
        traceback = traceback.tb_next
    return frames


def test_public_api_surface():
    """The entry exposes the one reviewed public name over the
    exact reviewed parameter surface, from the scoped product
    module."""
    assert pss.__all__ == ["execute_serving_search_operation"]
    params = list(inspect.signature(
        pss.execute_serving_search_operation).parameters)
    assert params == [
        "handoff", "request_id", "end", "slots", "originals",
        "derived", "store_root", "encoder", "composition",
        "expected_snapshot_id", "expected_generation", "owners",
        "grants", "restrictions", "template_id", "policy",
        "policy_observation", "default_result_count",
        "max_result_count", "byte_ceiling",
    ]
    root = Path(__file__).resolve().parents[2] / "src"
    assert Path(pss.__file__).resolve().relative_to(root) == (
        Path("slaif_raggedized_helper")
        / "private_online_serving_search.py")


def test_serving_search_operation_consumes_the_input_owner_handoff(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The exact accepted serving input from the installed input
    owner (the real synthetic socket fixture over the ordinary
    complete search request, split across reads with the exact
    body prefix in the same read as the head terminator and the
    following bytes beyond the current request) is passed directly
    to the owned search entry without a fixture conversion: the
    genuine typed application admission occurs once in the input
    owner's preceding handoff only, the existing query, retained
    source and final policy checks return the complete exact
    search result under the same end, and the original stream
    state and the following bytes remain with the enclosing
    owner."""
    fx = search_owner_world
    samples = (12_000_000, 12_999_999, 19_999_998) * 2
    stage_samples = _stage_clock(monkeypatch, samples)
    source = fx["source"]
    ordinal_a = _product_ordinal(source, "alpha")
    ordinal_c = _product_ordinal(source, "beta")
    assert sorted((ordinal_a, ordinal_c)) == [0, 1]
    end = time.monotonic() + 30.0
    # The bounded witness that the raw application admission
    # occurs once in the input owner's preceding handoff only and
    # never inside the operation: both the handoff's bound
    # reference and the shared route-admission reference are
    # counted.
    admission_calls = []
    real_admit = pra._admit_online_route_request_fixed_end

    def counting_admit(*args, **kwargs):
        admission_calls.append(1)
        return real_admit(*args, **kwargs)

    monkeypatch.setattr(pra, "_admit_online_route_request_fixed_end",
                        counting_admit)
    monkeypatch.setattr(
        hsrf, "_admit_online_route_request_fixed_end", counting_admit)
    (handoff, _reader, counts, owner, peer,
     body, trailing) = _input_owner_search(
        tmp_path, monkeypatch, fx, "policy-op-joined", end=end)
    # The exact accepted serving input from the new input owner,
    # passed directly to the owned search entry below: the same
    # admitted envelope and the same original end, the seven
    # buffered body bytes of the bounded consumed prefix, nothing
    # beyond the admitted prefix retained in the same read, and
    # the exact converted supplied form carried on the result.
    assert admission_calls == [1]
    assert type(handoff) is sio.ServingInputHandoff
    assert repr(handoff) == "ServingInputHandoff(<redacted>)"
    assert handoff.envelope.route is hpe.HTTPRouteKind.SEARCH
    assert handoff.envelope.method == \
        hpe.ROUTE_METHODS[hpe.HTTPRouteKind.SEARCH]
    assert handoff.envelope.method is not \
        hpe.ROUTE_METHODS[hpe.HTTPRouteKind.SEARCH]
    assert handoff.envelope.body_length == len(body)
    assert handoff.end == end
    assert handoff.consumed_prefix_bytes == 7
    assert handoff.unconsumed_suffix == b""
    assert handoff.supplied_form == SUPPLIED
    admission = handoff.route_admission
    assert type(admission) is pra.OnlineRouteAdmission
    assert admission.request_id == REQUEST_ID
    assert admission.route is rob.OnlineRoute.SEARCH
    assert admission.end == end
    record = admission.operation.admission
    assert type(record) is ppr.PolicyRequestAdmission
    assert record._end == end
    assert record._invalid is False
    assert counts == {
        "capture": 1,
        "read_selection": 1,
        "admit": 1,
        "match": 1,
        "match_operations": [SEARCH_OPERATIONS],
    }
    pool = psl.ServingOperationSlots(total=2, per_principal=1)
    seams = _seams(tmp_path, monkeypatch, fx, pool)
    releases = []
    real_release = psl.ServingOperationSlot.release

    def counting_release(self):
        releases.append(1)
        return real_release(self)

    monkeypatch.setattr(psl.ServingOperationSlot, "release",
                        counting_release)
    try:
        result = _call(
            fx, seams, handoff, request_id=REQUEST_ID, end=end,
            slots=pool)
        # The candidate owns one complete private search result
        # with the correct server request identity and the fixed
        # safe status; the representation stays redacted and the
        # staged bytes stay within the trusted response byte
        # ceiling.
        assert type(result) is psrt.OnlineSearchRouteResult
        assert result.request_id == REQUEST_ID
        assert result.status == psrt.STATUS_SUCCESS
        assert repr(result) == "OnlineSearchRouteResult(<redacted>)"
        assert type(result.payload) is bytes
        assert 1 <= len(result.payload) <= BYTE_CEILING
        # Zero raw admission inside the operation: the input
        # owner's one genuine admission is the only admission
        # work.
        assert admission_calls == [1]
        # The complete staged document: the exact finite outward
        # field set in its fixed wire order.
        document = json.loads(result.payload)
        assert list(document) == list(TOP_KEYS)
        assert document["request_id"] == REQUEST_ID
        assert document["snapshot_id"] == fx["final1"]
        assert document["status"] == "success"
        assert document["retrieval_mode"] == sor.MODE_RERANKED
        assert document["degraded"] is False
        assert document["degradation_reason"] is None
        # The preserved measured worker values from the reviewed
        # DTO as the exact millisecond products.
        assert document["timings_ms"] == {
            "rerank_queue_ms": 1.0,
            "rerank_compute_ms": 2.0,
            "retrieval_ms": 0,
            "reranking_ms": 6,
        }
        assert tuple(document["timings_ms"]) == (
            "rerank_queue_ms", "rerank_compute_ms", "retrieval_ms", "reranking_ms")
        # The exact staged output: the full reader allowance forms
        # the scorer inputs unfiltered, and the typed limit above
        # the two-row stage releases both truthful hits in the
        # executed stage order - the fused scores tie, the
        # canonical ordinal order breaks the tie so the sigma pair
        # is dispatched first, and the deterministic worker score
        # 0.25 times the wire index plus one gives sigma 0.25 and
        # alpha 0.5, so the stage releases alpha first.
        assert seams["encodes"] == [QUESTION]
        assert seams["spies"]["matrix"] == [
            [source.rows[0].vector_bytes,
             source.rows[1].vector_bytes]]
        assert seams["boundaries"] == BOUNDARIES
        assert seams["dispatch_ends"] == [end]
        collaborator = seams["collaborator"]
        assert len(collaborator.starts) == 1
        wire = collaborator.starts[0].wire
        assert [pair.query for pair in wire.pairs] == [QUESTION,
                                                       QUESTION]
        pair_ids = [pair.pair_id for pair in wire.pairs]
        assert seams["transport"].results(OWNER) == {
            REQUEST_ID: {
                "scores": {
                    pair_ids[0]: 0.25,
                    pair_ids[1]: 0.5,
                },
                "queue_seconds": 0.001,
                "compute_seconds": 0.002,
            }}
        hits = document["hits"]
        assert len(hits) == 2
        for hit in hits:
            assert list(hit) == list(HIT_KEYS)
        hit_a, hit_c = hits
        assert hit_a["document_id"] == "a"
        assert hit_c["document_id"] == "c"
        assert hit_a["title"] == "Alpha Product"
        assert hit_c["title"] == "Sigma Product"
        assert (hit_a["rerank_score"], hit_c["rerank_score"]) == (
            0.5, 0.25)
        assert hit_a["fused_score"] == hit_c["fused_score"] == \
            1.0 / 61 + 1.0 / 62
        assert hit_a["dense_score"] == hit_c["dense_score"] > 0
        assert hit_a["lexical_score"] > hit_c["lexical_score"] > 0
        # The literal original excerpts proven by the independent
        # oracle over the retained original provenance, in
        # original fragment order, from the staged bytes
        # themselves.
        _assert_public_oracle(
            fx["d"], source, _hit_from_json(hit_a), "a")
        _assert_public_oracle(
            fx["d"], source, _hit_from_json(hit_c), "c")
        n_a = len(hit_a["source_spans"])
        n_c = len(hit_c["source_spans"])
        assert n_c == n_a and 0 < n_c < 12
        # The search-only evidence provider was prepared once
        # with no nominal restriction for the full reader
        # allowance, and served the exact per-source sequence in
        # stage order, alpha first.
        assert seams["preps"] == [None]
        evidence_calls = seams["evidence_calls"]
        key_a = _source_key(source.rows[ordinal_a])
        key_c = _source_key(source.rows[ordinal_c])

        def tri(key):
            return [("before_read", key), ("before_read", key),
                    ("before_return", key)]

        assert evidence_calls == (
            [("before_read", key_a)]
            + [entry for _ in range(n_a) for entry in tri(key_a)]
            + [("before_read", key_c)]
            + [entry for _ in range(n_c) for entry in tri(key_c)]
            + [("before_return", key_a), ("before_return", key_c)])
        exposes = seams["exposes"]
        assert len(exposes) == n_a + n_c
        # Every genuine recheck of the complete owned work ran
        # with the one original end and admission identity: the
        # slot cut rechecks before its allocation, the complete
        # owned work and the route's one final recheck after the
        # staged bytes all run with the captured slot held, and
        # only the final terminal recheck runs after staging.
        recheck_calls = seams["recheck_calls"]
        assert len(recheck_calls) == RECHECKS_OPERATION_FULL
        assert sum(staged for _record_id, _deadline, staged
                   in recheck_calls) == 1
        assert set(record_id for record_id, _deadline, _staged
                   in recheck_calls) == {id(record)}
        # The captured capacity: zero before the slot cut's own
        # recheck, one through the owned work and cleanup until
        # the exact slot was released once after the cleanup.
        active_samples = seams["active_samples"]
        assert active_samples[0] == 0
        assert all(sample == 1 for sample in active_samples[1:])
        assert pool._active == 0
        assert pool._principals == {}
        assert releases == [1]
        assert counts["read_selection"] == \
            1 + 1 + 3 + 12 + RECHECKS_ENCODE_PRE_WRITE + 2 * len(evidence_calls) + 2
        assert counts["capture"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [SEARCH_OPERATIONS]
        assert record._invalid is False
        assert len(seams["loads"]) == 2 + 9 + (
            1 + 2 + 7 * len(exposes) + len(hits) + 1)
        # The owned pin is closed exactly once and the route
        # authority is preserved (not latched): the record is not
        # latched by the ordinary terminal observation.
        assert seams["closes"] == ["ACTIVE"]
        assert not fx["reached"]
        # The original stream state and the following bytes
        # remain with the enclosing owner: the owner's exact prior
        # socket state is restored and the bytes beyond the
        # current request are still readable by the owner, which
        # owns the close.
        assert owner.gettimeout() == 1.25
        assert owner.recv(len(trailing)) == trailing
        # The independent re-derivation through the reviewed
        # owner and wire over the same intact world releases
        # byte-identical staged bytes: the operation released the
        # complete wire document of the authorized result and
        # nothing beyond it.
        terminal_count = len(recheck_calls)
        (rerun_root, rerun_payload, rerun_reader,
         rerun_counts) = _policy(
            tmp_path, monkeypatch, fx, "policy-op-joined-rerun")
        rerun_end = time.monotonic() + 30.0
        rerun_admission = _route_admission(
            _search_doc(), rerun_reader, rob.OnlineRoute.SEARCH,
            rerun_end)
        rerun_tdir = tmp_path / "private-op-joined-rerun"
        rerun_tdir.mkdir(mode=0o700)
        (troot2, collaborator2, transport2, client2,
         composition2) = _transport_setup(
            rerun_tdir, seams["definition"], seams["runtime"])
        try:
            _scorer_spies(monkeypatch)
            response = poso._execute_admitted_online_search_owner(
                rerun_admission,
                fx["d"]["store"],
                fx["d"]["derived"],
                str(fx["root"]),
                fx["encoder"],
                composition=composition2,
                expected_snapshot_id=fx["final1"],
                expected_generation=1,
                owners=_owners(fx["d"]),
                grants=GRANTS_OK,
                restrictions=None,
                template_id=TEMPLATE_ID,
                policy=POLICY,
                policy_observation=lambda: POLICY,
                default_result_count=4,
                max_result_count=MAX_RESULT_COUNT,
            )
            assert type(response) is sor.SearchResponse
            rerun_staged = psw.stage_search_response_wire(
                response, BYTE_CEILING)
            assert type(rerun_staged) is psw.SearchWireStaged
            assert rerun_staged.payload == result.payload
            assert stage_samples == list(samples)
        finally:
            client2.close()
            transport2.close()
        # The re-derivation's complete owned work ran its own
        # genuine rechecks under the same selected publication
        # and no recheck of the operation escaped.
        assert len(recheck_calls) == \
            terminal_count + RECHECKS_OWNER_FULL
    finally:
        owner.close()
        peer.close()
        seams["client"].close()
        seams["transport"].close()


def test_serving_search_operation_releases_the_exact_staged_output(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The trusted serving owner over the exact successful
    handoff (its real admitted envelope on an ordinary decoded
    method) and the reviewed slot cut releases one complete
    private search result with the correct server request
    identity, the fixed safe status and the exact staged bytes:
    the actual handoff and slot owners, the actual admitted
    search, the retained query and the strict search wire are
    reached, the original ID, end and admission identity are
    recorded at each boundary, the capacity is captured during
    the owned resource cleanup, the complete original-source
    search bytes carry the matching ID, and the raw application
    admission occurs once in the preceding handoff only."""
    fx = search_owner_world
    samples = (12_000_000, 12_999_999, 19_999_998) * 2
    stage_samples = _stage_clock(monkeypatch, samples)
    source = fx["source"]
    ordinal_a = _product_ordinal(source, "alpha")
    ordinal_c = _product_ordinal(source, "beta")
    assert sorted((ordinal_a, ordinal_c)) == [0, 1]
    end = time.monotonic() + 30.0
    # The real admitted envelope over an ordinary decoded method:
    # the same spelling as the route's one admitted method with a
    # separate string identity, exactly as the trusted transport
    # supplies the decoded request-line value.
    decoded_method = b"POST".decode("ascii")
    assert type(decoded_method) is str
    assert decoded_method == \
        hpe.ROUTE_METHODS[hpe.HTTPRouteKind.SEARCH]
    assert decoded_method is not \
        hpe.ROUTE_METHODS[hpe.HTTPRouteKind.SEARCH]

    def _real_envelope(body_length):
        return hpe.admit_http_envelope(
            decoded_method, "/v1/search",
            body_length_declarations=(str(body_length),),
            body_ceiling_bytes=BODY_CEILING)
    # The bounded witness that the raw application admission
    # occurs once in the preceding handoff only and never inside
    # the operation: both the handoff's bound reference and the
    # shared route-admission reference are counted.
    admission_calls = []
    real_admit = pra._admit_online_route_request_fixed_end

    def counting_admit(*args, **kwargs):
        admission_calls.append(1)
        return real_admit(*args, **kwargs)

    monkeypatch.setattr(pra, "_admit_online_route_request_fixed_end",
                        counting_admit)
    monkeypatch.setattr(
        hsrf, "_admit_online_route_request_fixed_end", counting_admit)
    (handoff, _reader, counts, owner,
     peer) = _handoff_search(
        tmp_path, monkeypatch, fx, "policy-op-positive", end=end,
        envelope_for_length=_real_envelope)
    assert admission_calls == [1]
    assert type(handoff) is hsrf.ServingRequestHandoff
    assert handoff.envelope.route is hpe.HTTPRouteKind.SEARCH
    assert handoff.envelope.method == \
        hpe.ROUTE_METHODS[hpe.HTTPRouteKind.SEARCH]
    assert handoff.envelope.method is not \
        hpe.ROUTE_METHODS[hpe.HTTPRouteKind.SEARCH]
    assert handoff.end == end
    assert handoff.consumed_prefix_bytes == 0
    admission = handoff.route_admission
    assert type(admission) is pra.OnlineRouteAdmission
    assert admission.request_id == REQUEST_ID
    assert admission.route is rob.OnlineRoute.SEARCH
    assert admission.end == end
    record = admission.operation.admission
    assert type(record) is ppr.PolicyRequestAdmission
    assert record._end == end
    assert record._invalid is False
    assert counts == {
        "capture": 1,
        "read_selection": 1,
        "admit": 1,
        "match": 1,
        "match_operations": [SEARCH_OPERATIONS],
    }
    pool = psl.ServingOperationSlots(total=2, per_principal=1)
    seams = _seams(tmp_path, monkeypatch, fx, pool)
    releases = []
    real_release = psl.ServingOperationSlot.release

    def counting_release(self):
        releases.append(1)
        return real_release(self)

    monkeypatch.setattr(psl.ServingOperationSlot, "release",
                        counting_release)
    try:
        result = _call(
            fx, seams, handoff, request_id=REQUEST_ID, end=end,
            slots=pool)
        # The candidate owns one complete private search result
        # with the correct server request identity and the fixed
        # safe status; the representation stays redacted and the
        # staged bytes stay within the trusted response byte
        # ceiling.
        assert type(result) is psrt.OnlineSearchRouteResult
        assert result.request_id == REQUEST_ID
        assert result.status == psrt.STATUS_SUCCESS
        assert repr(result) == "OnlineSearchRouteResult(<redacted>)"
        assert type(result.payload) is bytes
        assert 1 <= len(result.payload) <= BYTE_CEILING
        # Zero raw admission inside the operation: the handoff's
        # one genuine admission is the only admission work.
        assert admission_calls == [1]
        # The complete staged document: the exact finite outward
        # field set in its fixed wire order.
        document = json.loads(result.payload)
        assert list(document) == list(TOP_KEYS)
        assert document["request_id"] == REQUEST_ID
        assert document["snapshot_id"] == fx["final1"]
        assert document["status"] == "success"
        assert document["retrieval_mode"] == sor.MODE_RERANKED
        assert document["degraded"] is False
        assert document["degradation_reason"] is None
        # The preserved measured worker values from the reviewed
        # DTO as the exact millisecond products.
        assert document["timings_ms"] == {
            "rerank_queue_ms": 1.0,
            "rerank_compute_ms": 2.0,
            "retrieval_ms": 0,
            "reranking_ms": 6,
        }
        assert tuple(document["timings_ms"]) == (
            "rerank_queue_ms", "rerank_compute_ms", "retrieval_ms", "reranking_ms")
        exact = srr.stage_serving_route_response(
            REQUEST_ID, result, end=end, body_ceiling_bytes=len(result.payload))
        assert type(exact) is phr.HTTPResponseStaged
        assert exact.status == 200 and exact.body is result.payload
        assert f"Content-Length: {len(result.payload)}\r\n".encode() in exact.head
        short = srr.stage_serving_route_response(
            REQUEST_ID, result, end=end, body_ceiling_bytes=len(result.payload) - 1)
        assert short == phr.HTTPResponseStagingRefused(phr.KIND_REFUSED, phr.REASON_CAP)
        # The exact staged output: the full reader allowance forms
        # the scorer inputs unfiltered, and the typed limit above
        # the two-row stage releases both truthful hits in the
        # executed stage order - the fused scores tie, the
        # canonical ordinal order breaks the tie so the sigma pair
        # is dispatched first, and the deterministic worker score
        # 0.25 times the wire index plus one gives sigma 0.25 and
        # alpha 0.5, so the stage releases alpha first.
        assert seams["encodes"] == [QUESTION]
        assert seams["spies"]["matrix"] == [
            [source.rows[0].vector_bytes,
             source.rows[1].vector_bytes]]
        assert seams["boundaries"] == BOUNDARIES
        assert seams["dispatch_ends"] == [end]
        collaborator = seams["collaborator"]
        assert len(collaborator.starts) == 1
        wire = collaborator.starts[0].wire
        assert [pair.query for pair in wire.pairs] == [QUESTION,
                                                       QUESTION]
        pair_ids = [pair.pair_id for pair in wire.pairs]
        assert seams["transport"].results(OWNER) == {
            REQUEST_ID: {
                "scores": {
                    pair_ids[0]: 0.25,
                    pair_ids[1]: 0.5,
                },
                "queue_seconds": 0.001,
                "compute_seconds": 0.002,
            }}
        hits = document["hits"]
        assert len(hits) == 2
        for hit in hits:
            assert list(hit) == list(HIT_KEYS)
        hit_a, hit_c = hits
        assert hit_a["document_id"] == "a"
        assert hit_c["document_id"] == "c"
        assert hit_a["title"] == "Alpha Product"
        assert hit_c["title"] == "Sigma Product"
        assert (hit_a["rerank_score"], hit_c["rerank_score"]) == (
            0.5, 0.25)
        assert hit_a["fused_score"] == hit_c["fused_score"] == \
            1.0 / 61 + 1.0 / 62
        assert hit_a["dense_score"] == hit_c["dense_score"] > 0
        assert hit_a["lexical_score"] > hit_c["lexical_score"] > 0
        # The literal original excerpts proven by the independent
        # oracle over the retained original provenance, in
        # original fragment order, from the staged bytes
        # themselves.
        _assert_public_oracle(
            fx["d"], source, _hit_from_json(hit_a), "a")
        _assert_public_oracle(
            fx["d"], source, _hit_from_json(hit_c), "c")
        n_a = len(hit_a["source_spans"])
        n_c = len(hit_c["source_spans"])
        assert n_c == n_a and 0 < n_c < 12
        # The search-only evidence provider was prepared once
        # with no nominal restriction for the full reader
        # allowance, and served the exact per-source sequence in
        # stage order, alpha first.
        assert seams["preps"] == [None]
        evidence_calls = seams["evidence_calls"]
        key_a = _source_key(source.rows[ordinal_a])
        key_c = _source_key(source.rows[ordinal_c])

        def tri(key):
            return [("before_read", key), ("before_read", key),
                    ("before_return", key)]

        assert evidence_calls == (
            [("before_read", key_a)]
            + [entry for _ in range(n_a) for entry in tri(key_a)]
            + [("before_read", key_c)]
            + [entry for _ in range(n_c) for entry in tri(key_c)]
            + [("before_return", key_a), ("before_return", key_c)])
        exposes = seams["exposes"]
        assert len(exposes) == n_a + n_c
        # Every genuine recheck of the complete owned work ran
        # with the one original end and admission identity: the
        # slot cut rechecks before its allocation, the complete
        # owned work and the route's one final recheck after the
        # staged bytes all run with the captured slot held, and
        # only the final terminal recheck runs after staging.
        recheck_calls = seams["recheck_calls"]
        assert len(recheck_calls) == RECHECKS_OPERATION_FULL
        assert sum(staged for _record_id, _deadline, staged
                   in recheck_calls) == 1
        assert set(record_id for record_id, _deadline, _staged
                   in recheck_calls) == {id(record)}
        # The captured capacity: zero before the slot cut's own
        # recheck, one through the owned work and cleanup until
        # the exact slot was released once after the cleanup.
        active_samples = seams["active_samples"]
        assert active_samples[0] == 0
        assert all(sample == 1 for sample in active_samples[1:])
        assert pool._active == 0
        assert pool._principals == {}
        assert releases == [1]
        assert counts["read_selection"] == \
            1 + 1 + 3 + 12 + RECHECKS_ENCODE_PRE_WRITE + 2 * len(evidence_calls) + 2
        assert counts["capture"] == 1
        assert counts["admit"] == 1
        assert counts["match"] == 1
        assert counts["match_operations"] == [SEARCH_OPERATIONS]
        assert record._invalid is False
        assert len(seams["loads"]) == 2 + 9 + (
            1 + 2 + 7 * len(exposes) + len(hits) + 1)
        # The owned pin is closed exactly once and the route
        # authority is preserved (not latched): the record is not
        # latched by the ordinary terminal observation.
        assert seams["closes"] == ["ACTIVE"]
        assert not fx["reached"]
        # The independent re-derivation through the reviewed
        # owner and wire over the same intact world releases
        # byte-identical staged bytes: the operation released the
        # complete wire document of the authorized result and
        # nothing beyond it.
        terminal_count = len(recheck_calls)
        (rerun_root, rerun_payload, rerun_reader,
         rerun_counts) = _policy(
            tmp_path, monkeypatch, fx, "policy-op-positive-rerun")
        rerun_end = time.monotonic() + 30.0
        rerun_admission = _route_admission(
            _search_doc(), rerun_reader, rob.OnlineRoute.SEARCH,
            rerun_end)
        rerun_tdir = tmp_path / "private-op-rerun"
        rerun_tdir.mkdir(mode=0o700)
        (troot2, collaborator2, transport2, client2,
         composition2) = _transport_setup(
            rerun_tdir, seams["definition"], seams["runtime"])
        try:
            _scorer_spies(monkeypatch)
            response = poso._execute_admitted_online_search_owner(
                rerun_admission,
                fx["d"]["store"],
                fx["d"]["derived"],
                str(fx["root"]),
                fx["encoder"],
                composition=composition2,
                expected_snapshot_id=fx["final1"],
                expected_generation=1,
                owners=_owners(fx["d"]),
                grants=GRANTS_OK,
                restrictions=None,
                template_id=TEMPLATE_ID,
                policy=POLICY,
                policy_observation=lambda: POLICY,
                default_result_count=4,
                max_result_count=MAX_RESULT_COUNT,
            )
            assert type(response) is sor.SearchResponse
            rerun_staged = psw.stage_search_response_wire(
                response, BYTE_CEILING)
            assert type(rerun_staged) is psw.SearchWireStaged
            assert rerun_staged.payload == result.payload
            assert stage_samples == list(samples)
        finally:
            client2.close()
            transport2.close()
        # The re-derivation's complete owned work ran its own
        # genuine rechecks under the same selected publication
        # and no recheck of the operation escaped.
        assert len(recheck_calls) == \
            terminal_count + RECHECKS_OWNER_FULL
    finally:
        owner.close()
        peer.close()
        seams["client"].close()
        seams["transport"].close()


@pytest.mark.parametrize("case", [
    "foreign-handoff", "answer-route", "no-route-admission",
    "wrong-request-id", "malformed-request-id", "mismatched-end",
    "nonprimitive-end", "expired-end", "foreign-pool",
])
def test_serving_search_operation_wrong_or_incomplete_binding_refuses_fixed(
        search_owner_world, tmp_path, monkeypatch,  # noqa: F811
        case):
    """The wrong, incomplete or foreign nominal binding of the
    serving search operation keeps the existing safe fixed
    refusal before any query work: the foreign handoff, the
    answer handoff, the body-free handoff, the mismatched or
    malformed trusted request identity, the mismatched or
    non-primitive original end, the definite observed expiry and
    the foreign pool each keep the one bounded generic 500 row,
    the definite observed expiry the existing 504 and the
    malformed identity the existing refusal to project - zero
    slot work, no pin, no kernel boundary, no encoding, no
    scoring, no dispatch, no transport work and no original read
    anywhere."""
    fx = search_owner_world
    end = time.monotonic() + 30.0
    pool = psl.ServingOperationSlots(total=2, per_principal=1)
    handoff = None
    owner = None
    peer = None
    counts = None
    if case == "foreign-handoff":
        # The bounded synthetic foreign handoff: the genuine
        # factory-produced search admission itself, not the
        # successful serving request handoff.
        _root, _payload, reader, counts = _policy(
            tmp_path, monkeypatch, fx, "policy-op-neg-" + case)
        admission = _route_admission(
            _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
        assert type(admission) is pra.OnlineRouteAdmission
        handoff = admission
    elif case == "answer-route":
        # The bounded synthetic answer handoff: the genuine
        # factory-produced answer admission under the answer
        # route, which the search operation never accepts.
        _root, _payload, reader, _counts = _policy(
            tmp_path, monkeypatch, fx, "policy-op-neg-" + case,
            principal=ANSWER_PRINCIPAL)
        doc = dict(_search_doc())
        doc["history"] = [["user", "hello"]]
        doc["response_language"] = "en"
        raw = json.dumps(doc).encode("utf-8")
        admission = _route_admission(
            doc, reader, rob.OnlineRoute.ANSWER, end)
        assert type(admission) is pra.OnlineRouteAdmission
        assert admission.route is rob.OnlineRoute.ANSWER
        handoff = hsrf.ServingRequestHandoff(
            _answer_envelope(len(raw)), end, admission, 0)
    elif case == "no-route-admission":
        # The bounded synthetic body-free handoff: the exact
        # successful handoff type with no admitted route outcome.
        handoff = hsrf.ServingRequestHandoff(
            _search_envelope(100), end, None, 0)
    else:
        if case == "mismatched-end":
            # A handoff end still under the whole-request
            # ceiling so the mismatch, not the ceiling, fires.
            end = time.monotonic() + 29.0
        (handoff, _reader, counts, owner,
         peer) = _handoff_search(
            tmp_path, monkeypatch, fx, "policy-op-neg-" + case,
            end=end)
    seams = _seams(tmp_path, monkeypatch, fx, pool)
    try:
        baseline = dict(counts) if counts is not None else None
        if case == "wrong-request-id":
            out = _call(
                fx, seams, handoff, request_id="other-request-014",
                end=end, slots=pool)
        elif case == "malformed-request-id":
            out = _call(
                fx, seams, handoff, request_id="x" * 129,
                end=end, slots=pool)
        elif case == "mismatched-end":
            out = _call(
                fx, seams, handoff, request_id=REQUEST_ID,
                end=end + 0.5, slots=pool)
        elif case == "nonprimitive-end":
            out = _call(
                fx, seams, handoff, request_id=REQUEST_ID,
                end=int(handoff.end), slots=pool)
        elif case == "expired-end":
            out = _call(
                fx, seams, handoff, request_id=REQUEST_ID,
                end=time.monotonic() - 1.0, slots=pool)
        elif case == "foreign-pool":
            out = _call(
                fx, seams, handoff, request_id=REQUEST_ID,
                end=end, slots=object())
        else:
            out = _call(
                fx, seams, handoff, request_id=REQUEST_ID,
                end=end, slots=pool)
        # The existing safe fixed refusal, the existing 504 or
        # the existing refusal to project: zero usable success,
        # the fixed wire carrying the exact trusted request
        # identity supplied to the entry by its owner.
        assert type(out) is not psrt.OnlineSearchRouteResult
        if case == "malformed-request-id":
            assert out == prw.RefusalToProject(
                prw.KIND_REFUSED, prw.REASON_REQUEST_ID)
        elif case == "expired-end":
            assert out == prw.RouteRefusalWire(
                504, "deadline-exceeded", "deadline exceeded",
                REQUEST_ID, None)
        elif case == "wrong-request-id":
            assert out == prw.RouteRefusalWire(
                500, "route-internal", "internal route failure",
                "other-request-014", None)
        else:
            assert out == prw.RouteRefusalWire(
                500, "route-internal", "internal route failure",
                REQUEST_ID, None)
        # No slot work, no policy read and no query work anywhere
        # after the admitted handoff.
        if baseline is not None:
            assert counts == baseline
        assert seams["recheck_calls"] == []
        assert seams["preps"] == []
        assert seams["evidence_calls"] == []
        assert seams["encodes"] == []
        assert seams["loads"] == []
        assert seams["dispatch_ends"] == []
        assert seams["collaborator"].starts == []
        assert seams["transport"].results(OWNER) == {}
        assert seams["closes"] == []
        assert pool._active == 0
        assert not fx["reached"]
    finally:
        if owner is not None:
            owner.close()
            peer.close()
        seams["client"].close()
        seams["transport"].close()


def _input_handoff_base(tmp_path, monkeypatch, fx, name, *, end):
    # The bounded synthetic accepted input handoff over the
    # genuine factory-produced search admission: the exact
    # nominal form the input owner returns, with the complete
    # declared body consumed from the prefix and the retained
    # nonempty suffix for the enclosing owner.
    _root, _payload, reader, counts = _policy(
        tmp_path, monkeypatch, fx, name)
    body = json.dumps(_search_doc()).encode("utf-8")
    admission = _route_admission(
        _search_doc(), reader, rob.OnlineRoute.SEARCH, end)
    assert type(admission) is pra.OnlineRouteAdmission
    handoff = sio.ServingInputHandoff(
        _search_envelope(len(body)), end, admission, len(body),
        SUPPLIED, b"after-body")
    return handoff, reader, counts, len(body)


@pytest.mark.parametrize("case", [
    "absent-admission", "foreign-admission", "answer-route",
    "wrong-request-id", "mismatched-end", "negative-prefix",
    "overbody-prefix", "noninteger-prefix", "nonbytes-suffix",
    "float-declared-length", "short-prefix-with-suffix",
])
def test_serving_search_operation_input_owner_handoff_refuses_fixed(
        search_owner_world, tmp_path, monkeypatch,  # noqa: F811
        case):
    """The wrong, incomplete or inconsistent accepted input of
    the serving search operation keeps the established safe
    refusal before any slot or query work: the absent or foreign
    route admission, the answer route, the mismatched trusted
    request identity, the mismatched original end, the invalid
    prefix metadata (the negative or over-body count, the
    non-integer count, the non-bytes retained suffix), the
    non-integer declared body length and the shorter consumed
    prefix carrying a retained nonempty suffix each keep the one
    bounded generic 500 row or the existing refusal to project -
    zero slot work, no pin, no kernel boundary, no encoding, no
    scoring, no dispatch, no transport work and no original read
    anywhere."""
    fx = search_owner_world
    end = time.monotonic() + 30.0
    pool = psl.ServingOperationSlots(total=2, per_principal=1)
    counts = None
    handoff = None
    body_length = None
    if case == "answer-route":
        # The bounded synthetic answer input handoff: the genuine
        # factory-produced answer admission under the answer
        # route, which the search operation never accepts.
        _root, _payload, _reader, counts = _policy(
            tmp_path, monkeypatch, fx, "policy-op-in-neg-" + case,
            principal=ANSWER_PRINCIPAL)
        doc = dict(_search_doc())
        doc["history"] = [["user", "hello"]]
        doc["response_language"] = "en"
        raw = json.dumps(doc).encode("utf-8")
        admission = _route_admission(
            doc, _reader, rob.OnlineRoute.ANSWER, end)
        assert type(admission) is pra.OnlineRouteAdmission
        assert admission.route is rob.OnlineRoute.ANSWER
        handoff = sio.ServingInputHandoff(
            _answer_envelope(len(raw)), end, admission, 0,
            SUPPLIED, b"")
        body_length = len(raw)
    else:
        (handoff, _reader, counts,
         body_length) = _input_handoff_base(
            tmp_path, monkeypatch, fx, "policy-op-in-neg-" + case,
            end=end)
        if case == "absent-admission":
            # The bounded synthetic body-free outcome: the exact
            # accepted input form with no admitted route outcome.
            handoff = dataclasses.replace(
                handoff, route_admission=None)
        elif case == "foreign-admission":
            # A route outcome of a foreign type: no usable
            # admitted route outcome.
            handoff = dataclasses.replace(
                handoff, route_admission=object())
        elif case == "negative-prefix":
            handoff = dataclasses.replace(
                handoff, consumed_prefix_bytes=-1)
        elif case == "overbody-prefix":
            handoff = dataclasses.replace(
                handoff, consumed_prefix_bytes=body_length + 1)
        elif case == "noninteger-prefix":
            handoff = dataclasses.replace(
                handoff, consumed_prefix_bytes=0.0)
        elif case == "nonbytes-suffix":
            handoff = dataclasses.replace(
                handoff, unconsumed_suffix=bytearray(b""))
        elif case == "float-declared-length":
            # The declared body length out of its exact bounded
            # integer shape before any comparison.
            handoff = dataclasses.replace(
                handoff,
                envelope=dataclasses.replace(
                    handoff.envelope,
                    body_length=float(body_length)))
        elif case == "short-prefix-with-suffix":
            # The retained nonempty suffix implies the complete
            # declared body was consumed from the prefix: a
            # shorter prefix with bytes retained is an
            # inconsistent body observation.
            handoff = dataclasses.replace(
                handoff,
                consumed_prefix_bytes=handoff.consumed_prefix_bytes
                - 1)
    seams = _seams(tmp_path, monkeypatch, fx, pool)
    try:
        baseline = dict(counts)
        if case == "wrong-request-id":
            out = _call(
                fx, seams, handoff, request_id="other-request-014",
                end=end, slots=pool)
        elif case == "mismatched-end":
            out = _call(
                fx, seams, handoff, request_id=REQUEST_ID,
                end=end + 0.5, slots=pool)
        else:
            out = _call(
                fx, seams, handoff, request_id=REQUEST_ID, end=end,
                slots=pool)
        # The established safe refusal or the existing refusal to
        # project: zero usable success, the fixed wire carrying
        # the exact trusted request identity supplied to the
        # entry by its owner.
        assert type(out) is not psrt.OnlineSearchRouteResult
        if case == "wrong-request-id":
            assert out == prw.RouteRefusalWire(
                500, "route-internal", "internal route failure",
                "other-request-014", None)
        else:
            assert out == prw.RouteRefusalWire(
                500, "route-internal", "internal route failure",
                REQUEST_ID, None)
        # No slot work, no policy read and no query work anywhere
        # after the admitted handoff: the exact slot was never
        # held and the capacity stayed recovered.
        assert counts == baseline
        assert seams["recheck_calls"] == []
        assert seams["preps"] == []
        assert seams["evidence_calls"] == []
        assert seams["encodes"] == []
        assert seams["loads"] == []
        assert seams["dispatch_ends"] == []
        assert seams["collaborator"].starts == []
        assert seams["transport"].results(OWNER) == {}
        assert seams["closes"] == []
        assert pool._active == 0
        assert not fx["reached"]
    finally:
        seams["client"].close()
        seams["transport"].close()


def test_serving_search_operation_drift_across_the_slot_cut_refuses_fixed(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The live admission binding that changed across the slot
    cut keeps the existing safe fixed refusal without the owned
    search: the genuine handoff and the slot cut's own recheck
    run to completion, the bounded synthetic replacement of the
    admitted typed request by the second genuine factory
    admission's typed request at the slot seam is re-verified
    with the exact captured binding after the owned slot was
    allocated, and the existing safe fixed refusal holds with
    zero query work and the exact slot released once after
    cleanup."""
    fx = search_owner_world
    end = time.monotonic() + 30.0
    (handoff, _reader, _counts, owner,
     peer) = _handoff_search(
        tmp_path, monkeypatch, fx, "policy-op-drift-cut", end=end)
    admission = handoff.route_admission
    record = admission.operation.admission
    # The second genuine factory admission: the foreign typed
    # request the bounded synthetic drift installs across the
    # slot cut.
    _root2, _payload2, reader2, _counts2 = _policy(
        tmp_path, monkeypatch, fx, "policy-op-drift-cut-foreign")
    foreign_admission = _route_admission(
        _search_doc(), reader2, rob.OnlineRoute.SEARCH, end)
    pool = psl.ServingOperationSlots(total=2, per_principal=1)
    seams = _seams(tmp_path, monkeypatch, fx, pool)
    real_admit = psl.admit_serving_operation

    def drifted_admit(route_admission, slot_pool):
        token = real_admit(route_admission, slot_pool)
        if type(token) is psl.ServingOperationSlot:
            object.__setattr__(
                route_admission, "request",
                foreign_admission.request)
        return token

    monkeypatch.setattr(psl, "admit_serving_operation",
                        drifted_admit)
    releases = []
    real_release = psl.ServingOperationSlot.release

    def counting_release(self):
        releases.append(1)
        return real_release(self)

    monkeypatch.setattr(psl.ServingOperationSlot, "release",
                        counting_release)
    try:
        out = _call(
            fx, seams, handoff, request_id=REQUEST_ID, end=end,
            slots=pool)
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            500, "route-internal", "internal route failure",
            REQUEST_ID, None)
        # The slot cut's one genuine recheck ran before its
        # allocation; no recheck of the owned work ran, the
        # exact slot was released once after the cleanup, and the
        # record is not latched by the refused observation.
        recheck_calls = seams["recheck_calls"]
        assert len(recheck_calls) == 1
        assert recheck_calls[0][0] == id(record)
        assert recheck_calls[0][2] is False
        assert seams["active_samples"] == [0]
        assert pool._active == 0
        assert pool._principals == {}
        assert releases == [1]
        assert seams["preps"] == []
        assert seams["evidence_calls"] == []
        assert seams["encodes"] == []
        assert seams["loads"] == []
        assert seams["dispatch_ends"] == []
        assert seams["collaborator"].starts == []
        assert seams["transport"].results(OWNER) == {}
        assert seams["closes"] == []
        assert record._invalid is False
        assert not fx["reached"]
    finally:
        owner.close()
        peer.close()
        seams["client"].close()
        seams["transport"].close()


def test_serving_search_operation_drift_before_the_usable_return_withholds_the_bytes(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The live admission binding that changed before the
    usable return keeps the existing safe fixed refusal with
    the successful bytes withheld: the complete owned work runs
    to the one existing strict staging and the ordinary
    terminal observation, the bounded synthetic replacement of
    the nominal route at the execution seam is re-verified with
    the exact captured binding before the usable return, and the
    existing safe fixed refusal holds with the exact slot
    released once after cleanup."""
    fx = search_owner_world
    end = time.monotonic() + 30.0
    (handoff, _reader, _counts, owner,
     peer) = _handoff_search(
        tmp_path, monkeypatch, fx, "policy-op-drift-return",
        end=end)
    admission = handoff.route_admission
    record = admission.operation.admission
    pool = psl.ServingOperationSlots(total=2, per_principal=1)
    seams = _seams(tmp_path, monkeypatch, fx, pool)
    real_execute = psrt._execute_admitted_online_search_route_admitted

    def drifted_execute(*args, **kwargs):
        out = real_execute(*args, **kwargs)
        object.__setattr__(
            admission, "route", rob.OnlineRoute.ANSWER)
        return out

    monkeypatch.setattr(
        psrt, "_execute_admitted_online_search_route_admitted",
        drifted_execute)
    releases = []
    real_release = psl.ServingOperationSlot.release

    def counting_release(self):
        releases.append(1)
        return real_release(self)

    monkeypatch.setattr(psl.ServingOperationSlot, "release",
                        counting_release)
    try:
        out = _call(
            fx, seams, handoff, request_id=REQUEST_ID, end=end,
            slots=pool)
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            500, "route-internal", "internal route failure",
            REQUEST_ID, None)
        # The complete owned work ran to the one strict staging:
        # every genuine recheck ran with the original admission
        # identity, the terminal recheck is the only one after
        # staging, and the successful bytes stay withheld.
        recheck_calls = seams["recheck_calls"]
        assert len(recheck_calls) == RECHECKS_OPERATION_FULL
        assert sum(staged for _record_id, _deadline, staged
                   in recheck_calls) == 1
        assert set(record_id for record_id, _deadline, _staged
                   in recheck_calls) == {id(record)}
        assert seams["encodes"] == [QUESTION]
        assert seams["preps"] == [None]
        assert seams["evidence_calls"]
        assert seams["dispatch_ends"] == [end]
        assert len(seams["collaborator"].starts) == 1
        assert seams["closes"] == ["ACTIVE"]
        assert pool._active == 0
        assert pool._principals == {}
        assert releases == [1]
        assert record._invalid is False
        assert not fx["reached"]
    finally:
        owner.close()
        peer.close()
        seams["client"].close()
        seams["transport"].close()


def test_serving_search_operation_full_slot_projects_the_existing_429(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The actual slot refusal of a full pool projects through
    the existing refusal mapper to the existing 429: the
    independent occupier holds the one slot of the
    operator-configured pool, the genuine handoff's slot cut
    keeps the existing 429 admission/queue limit with zero
    query work, and the occupier keeps its slot and its
    capacity untouched."""
    fx = search_owner_world
    end = time.monotonic() + 30.0
    (handoff, _reader, _counts, owner,
     peer) = _handoff_search(
        tmp_path, monkeypatch, fx, "policy-op-429-main", end=end)
    main_admission = handoff.route_admission
    main_record = main_admission.operation.admission
    # The independent occupier: the genuine second factory
    # admission of the same principal holding the one slot.
    _root2, _payload2, reader2, _counts2 = _policy(
        tmp_path, monkeypatch, fx, "policy-op-429-occupier")
    occupier_admission = _route_admission(
        _search_doc(), reader2, rob.OnlineRoute.SEARCH, end)
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    seams = _seams(tmp_path, monkeypatch, fx, pool)
    occupier_token = psl.admit_serving_operation(
        occupier_admission, pool)
    assert type(occupier_token) is psl.ServingOperationSlot
    releases = []
    real_release = psl.ServingOperationSlot.release

    def counting_release(self):
        releases.append(1)
        return real_release(self)

    monkeypatch.setattr(psl.ServingOperationSlot, "release",
                        counting_release)
    try:
        out = _call(
            fx, seams, handoff, request_id=REQUEST_ID, end=end,
            slots=pool)
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            429, "capacity-exhausted", "capacity unavailable",
            REQUEST_ID, None)
        # The slot cut's one genuine recheck ran on each bound
        # record before its allocation: the occupier's before its
        # allocation and the main's with the occupier's slot
        # held, and no query work ran on the refused main.
        recheck_calls = seams["recheck_calls"]
        assert len(recheck_calls) == 2
        assert {record_id for record_id, _deadline, _staged
                in recheck_calls} == {
                    id(occupier_admission.operation.admission),
                    id(main_record)}
        assert seams["active_samples"] == [0, 1]
        assert seams["preps"] == []
        assert seams["evidence_calls"] == []
        assert seams["encodes"] == []
        assert seams["loads"] == []
        assert seams["dispatch_ends"] == []
        assert seams["collaborator"].starts == []
        assert seams["transport"].results(OWNER) == {}
        assert seams["closes"] == []
        # The occupier keeps its slot and its capacity
        # untouched; the refused main holds no capacity.
        assert pool._active == 1
        assert occupier_token in pool._live
        assert releases == []
        assert not fx["reached"]
    finally:
        occupier_token.release()
        assert pool._active == 0
        owner.close()
        peer.close()
        seams["client"].close()
        seams["transport"].close()


def test_serving_search_operation_interruption_propagates_by_identity_and_releases_the_slot(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The test-controlled non-Exception interruption of the
    owned work propagates by identity with the cleanup order
    demonstrated: the real staging runs to its exact outcome
    under the held slot, the interruption at the staging seam
    closes the owned pin during the owner's actual owned
    cleanup before the exact slot is released once by this
    entry's own cleanup, the scoped aliases are cleared from
    this entry's own frame, and the independent occupier keeps
    its slot and its capacity untouched."""
    fx = search_owner_world
    end = time.monotonic() + 30.0
    (handoff, _reader, _counts, owner,
     peer) = _handoff_search(
        tmp_path, monkeypatch, fx, "policy-op-interrupt-main",
        end=end)
    admission = handoff.route_admission
    record = admission.operation.admission
    # The independent occupier holds its own slot through the
    # interruption, untouched.
    _root2, _payload2, reader2, _counts2 = _policy(
        tmp_path, monkeypatch, fx, "policy-op-interrupt-occupier")
    occupier_admission = _route_admission(
        _search_doc(), reader2, rob.OnlineRoute.SEARCH, end)
    pool = psl.ServingOperationSlots(total=2, per_principal=2)
    seams = _seams(tmp_path, monkeypatch, fx, pool)
    occupier_token = psl.admit_serving_operation(
        occupier_admission, pool)
    assert type(occupier_token) is psl.ServingOperationSlot
    events = []
    real_close = pin.PinOwner.close

    def event_close(self):
        events.append(("close", self.state))
        return real_close(self)

    monkeypatch.setattr(pin.PinOwner, "close", event_close)
    real_release = psl.ServingOperationSlot.release

    def event_release(self):
        events.append(("release", id(self)))
        return real_release(self)

    monkeypatch.setattr(psl.ServingOperationSlot, "release",
                        event_release)
    main_slots = []
    real_admit = psl.admit_serving_operation

    def recording_admit(route_admission, slot_pool):
        token = real_admit(route_admission, slot_pool)
        if type(token) is psl.ServingOperationSlot:
            main_slots.append(token)
        return token

    monkeypatch.setattr(psl, "admit_serving_operation",
                        recording_admit)
    # The test-controlled non-Exception interruption at the
    # staging seam: the real staging still runs to its exact
    # outcome, then the interruption propagates by identity.
    marker = KeyboardInterrupt()
    real_stage = psw.stage_search_response_wire

    def stage_then_interrupt(response, byte_ceiling):
        real_stage(response, byte_ceiling)
        raise marker

    monkeypatch.setattr(psw, "stage_search_response_wire",
                        stage_then_interrupt)
    try:
        with pytest.raises(KeyboardInterrupt) as excinfo:
            _call(
                fx, seams, handoff, request_id=REQUEST_ID,
                end=end, slots=pool)
        assert excinfo.value is marker
        # The complete owned work ran to the one strict staging
        # under the held slot, and the cleanup order is the
        # owned pin closed during the owner's actual owned
        # cleanup before the exact slot was released once by
        # this entry's own cleanup.
        assert len(main_slots) == 1
        assert events == [
            ("close", "ACTIVE"),
            ("release", id(main_slots[0])),
        ]
        assert seams["closes"] == ["ACTIVE"]
        assert seams["encodes"] == [QUESTION]
        assert seams["preps"] == [None]
        assert seams["dispatch_ends"] == [end]
        assert pool._active == 1
        assert occupier_token in pool._live
        assert record._invalid is False
        # The scoped aliases are cleared from this entry's own
        # frame, which survives in the interruption traceback.
        frames = _module_frames(marker)
        assert frames
        for frame in frames:
            for name in (
                    "handoff", "admission", "slot",
                    "bound_request", "bound_operation",
                    "bound_record", "originals", "encoder"):
                assert frame.f_locals.get(name, None) is None
        assert not fx["reached"]
    finally:
        occupier_token.release()
        owner.close()
        peer.close()
        seams["client"].close()
        seams["transport"].close()


def test_serving_search_operation_ordinary_failure_releases_the_slot_once(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The ordinary staging failure of the complete owned work
    keeps the existing safe fixed refusal with the cleanup
    order demonstrated: the full pool's independent occupier
    holds its slot, the one strict staging refuses the tiny
    trusted byte ceiling after the complete owned work, the
    existing safe generic route failure projects through the
    existing refusal mapper, and the owned pin closes during
    the owner's actual owned cleanup before the exact slot is
    released once by this entry's own cleanup."""
    fx = search_owner_world
    end = time.monotonic() + 30.0
    (handoff, _reader, _counts, owner,
     peer) = _handoff_search(
        tmp_path, monkeypatch, fx, "policy-op-staging-main",
        end=end)
    admission = handoff.route_admission
    record = admission.operation.admission
    _root2, _payload2, reader2, _counts2 = _policy(
        tmp_path, monkeypatch, fx, "policy-op-staging-occupier")
    occupier_admission = _route_admission(
        _search_doc(), reader2, rob.OnlineRoute.SEARCH, end)
    pool = psl.ServingOperationSlots(total=2, per_principal=2)
    seams = _seams(tmp_path, monkeypatch, fx, pool)
    occupier_token = psl.admit_serving_operation(
        occupier_admission, pool)
    assert type(occupier_token) is psl.ServingOperationSlot
    events = []
    real_close = pin.PinOwner.close

    def event_close(self):
        events.append(("close", self.state))
        return real_close(self)

    monkeypatch.setattr(pin.PinOwner, "close", event_close)
    real_release = psl.ServingOperationSlot.release

    def event_release(self):
        events.append(("release", id(self)))
        return real_release(self)

    monkeypatch.setattr(psl.ServingOperationSlot, "release",
                        event_release)
    main_slots = []
    real_admit = psl.admit_serving_operation

    def recording_admit(route_admission, slot_pool):
        token = real_admit(route_admission, slot_pool)
        if type(token) is psl.ServingOperationSlot:
            main_slots.append(token)
        return token

    monkeypatch.setattr(psl, "admit_serving_operation",
                        recording_admit)
    try:
        out = _call(
            fx, seams, handoff, request_id=REQUEST_ID, end=end,
            slots=pool, byte_ceiling=10)
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            500, "route-internal", "internal route failure",
            REQUEST_ID, None)
        # The complete owned work ran to the one strict
        # staging, which refused the tiny ceiling: every
        # genuine recheck ran in the owner's phase - the slot
        # cut's own recheck before its allocation and the
        # complete owned work with the slot held - and the
        # route's final recheck never ran, with zero rechecks
        # after the refused staging.
        recheck_calls = seams["recheck_calls"]
        assert len(recheck_calls) == RECHECKS_OWNER_FULL + 2
        assert sum(staged for _record_id, _deadline, staged
                   in recheck_calls) == 0
        assert set(record_id for record_id, _deadline, _staged
                   in recheck_calls) == {
                    id(record),
                    id(occupier_admission.operation.admission)}
        assert seams["encodes"] == [QUESTION]
        assert seams["preps"] == [None]
        assert seams["dispatch_ends"] == [end]
        # The cleanup order: the owned pin closed during the
        # owner's actual owned cleanup before the exact slot
        # was released once.
        assert len(main_slots) == 1
        assert events == [
            ("close", "ACTIVE"),
            ("release", id(main_slots[0])),
        ]
        assert seams["closes"] == ["ACTIVE"]
        assert pool._active == 1
        assert occupier_token in pool._live
        assert record._invalid is False
        assert not fx["reached"]
    finally:
        occupier_token.release()
        owner.close()
        peer.close()
        seams["client"].close()
        seams["transport"].close()


def test_serving_search_operation_expiry_during_cleanup_withholds_the_bytes(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The final strict clock check after the actual owned
    cleanup treats an expiry during the cleanup as the existing
    504 with the successful bytes withheld: the complete owned
    work runs on the real clock to the released success, the
    test-controlled clock crossing the original end at this
    entry's own final strict check withholds the successful
    bytes with the existing 504, and the exact slot is released
    once after the cleanup with the capacity recovered."""
    fx = search_owner_world
    end = time.monotonic() + 30.0
    (handoff, _reader, _counts, owner,
     peer) = _handoff_search(
        tmp_path, monkeypatch, fx, "policy-op-expiry", end=end)
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    seams = _seams(tmp_path, monkeypatch, fx, pool)
    releases = []
    real_release = psl.ServingOperationSlot.release

    def counting_release(self):
        releases.append(1)
        return real_release(self)

    monkeypatch.setattr(psl.ServingOperationSlot, "release",
                        counting_release)
    # The test-controlled clock over this entry's own strict
    # checks only: the ceiling check, the expiry check and the
    # post-acquisition strict check observe the one original
    # end still ahead, and the final strict check after the
    # actual owned cleanup observes the definite crossing.
    t0 = time.monotonic()
    t1 = end + 0.001

    class FakeClock:
        values = [t0, t0, t0, t1]
        index = 0

        @classmethod
        def monotonic(cls):
            value = cls.values[min(cls.index, len(cls.values) - 1)]
            cls.index += 1
            return value

    monkeypatch.setattr(pss, "time", FakeClock)
    try:
        out = _call(
            fx, seams, handoff, request_id=REQUEST_ID, end=end,
            slots=pool)
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            504, "deadline-exceeded", "deadline exceeded",
            REQUEST_ID, None)
        # The complete owned work ran on the real clock to the
        # released success: every genuine recheck ran with the
        # slot held after the slot cut's pre-allocation recheck,
        # the terminal recheck is the only one after staging,
        # and the exact slot was released once after the
        # cleanup with the capacity recovered.
        recheck_calls = seams["recheck_calls"]
        assert len(recheck_calls) == RECHECKS_OPERATION_FULL
        assert sum(staged for _record_id, _deadline, staged
                   in recheck_calls) == 1
        assert seams["active_samples"][0] == 0
        assert all(sample == 1 for sample
                   in seams["active_samples"][1:])
        assert seams["encodes"] == [QUESTION]
        assert seams["closes"] == ["ACTIVE"]
        assert pool._active == 0
        assert pool._principals == {}
        assert releases == [1]
        assert not fx["reached"]
    finally:
        owner.close()
        peer.close()
        seams["client"].close()
        seams["transport"].close()


def test_connected_serving_search_binds_runtime_for_each_real_worker_request(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    fx = search_owner_world
    _stage_clock(monkeypatch, (1_000_000, 4_999_999, 9_999_998, 20_000_000, 26_999_999, 26_999_999))
    runtime, definition = native_fixture(tmp_path)
    tokenizer_fp = "sha256:" + expected_fingerprint(definition)
    private = tmp_path / "private"
    private.mkdir(mode=0o700)
    holder = {}
    collaborator = ControlledCollaborator(holder)
    transport = rlt.RerankLocalTransport(
        private, UID, collaborator, model_fingerprint=MODEL_FP,
        tokenizer_fingerprint=tokenizer_fp, clock=time.monotonic)
    transport.open()
    holder["transport"] = transport
    client = rlt.RerankLocalClient(
        private, expected_model_fingerprint=MODEL_FP,
        expected_tokenizer_fingerprint=tokenizer_fp, deadline_seconds=15.0)
    try:
        assert transport.warm() is True
        setup_ends = []
        real_readiness = client._readiness_fixed_end

        def observe_warmed(end):
            setup_ends.append(end)
            return real_readiness(end)

        monkeypatch.setattr(client, "_readiness_fixed_end", observe_warmed)
        config, manifest, worker, scope, facts = _profile_inputs(tokenizer_fp)
        startup_end = time.monotonic() + 30.0
        prepared = query._prepare_retained_rerank_runtime(
            client, config, manifest, worker, end=startup_end,
            expected_epoch=worker.epoch, gate_evidence=facts,
            serving_scope=scope, definition=definition, runtime=runtime,
            limit=LIMIT)
        assert type(prepared) is query.RetainedRerankRuntime
        assert prepared.client is client
        assert setup_ends == [startup_end]

        pool = psl.ServingOperationSlots(total=1, per_principal=1)
        phases = []
        bindings = []
        staged = []
        rechecks = []
        dispatch_ends = []
        _recorded_dispatch(client, dispatch_ends)
        real_gate = psst.project_readiness
        real_bind = query._bind_retained_rerank_composition
        real_stage = psw.stage_search_response_wire
        real_recheck = ppr.PolicyRequestAdmission.recheck
        real_release = psl.ServingOperationSlot.release

        def project_readiness(*args, **kwargs):
            phases.append(("readiness", pool._active))
            return real_gate(*args, **kwargs)

        def bind(value, request_id, end):
            phases.append(("bind", pool._active))
            assert value is prepared
            assert len(collaborator.starts) == len(bindings)
            composition = real_bind(value, request_id, end)
            assert type(composition) is query.RetainedRerankComposition
            assert composition.request_id == request_id
            assert composition.client is client
            assert composition.profile is prepared.profile
            assert composition.worker is prepared.worker
            assert setup_ends == [startup_end]
            assert len(collaborator.starts) == len(bindings)
            assert transport.live_operations() == ()
            bindings.append((request_id, end, composition))
            return composition

        def stage(response, byte_ceiling):
            phases.append(("stage", pool._active))
            out = real_stage(response, byte_ceiling)
            staged.append(out)
            return out

        def recheck(record, *, deadline_ms):
            rechecks.append((record, pool._active, len(staged)))
            return real_recheck(record, deadline_ms=deadline_ms)

        def release(slot):
            phases.append(("release", pool._active))
            return real_release(slot)

        monkeypatch.setattr(psst, "project_readiness", project_readiness)
        monkeypatch.setattr(query, "_bind_retained_rerank_composition", bind)
        monkeypatch.setattr(psw, "stage_search_response_wire", stage)
        monkeypatch.setattr(ppr.PolicyRequestAdmission, "recheck", recheck)
        monkeypatch.setattr(psl.ServingOperationSlot, "release", release)

        facts = _ready_connected_facts(fx["final1"], 1)
        selection, snapshot, gateway, profile, fallback = facts
        ends = []
        expected_worker_results = {}
        for index, suffix in enumerate(("a", "b")):
            request_id = REQUEST_ID + "-runtime-" + suffix
            end = time.monotonic() + 30.0
            ends.append(end)
            with monkeypatch.context() as operation_patch:
                handoff, _, counts, owner, peer, _, _ = _input_owner_search(
                    tmp_path, operation_patch, fx, "policy-runtime-" + suffix,
                    end=end, request_id=request_id)
                try:
                    assert type(handoff) is sio.ServingInputHandoff
                    record = handoff.route_admission.operation.admission
                    assert handoff.route_admission.request_id == request_id
                    assert record._end is end
                    previous_rechecks = len(rechecks)
                    result = _call_connected(
                        fx, handoff, request_id=request_id, end=end, slots=pool,
                        composition=prepared, expected_snapshot_id=fx["final1"],
                        selection=selection, snapshot=snapshot,
                        gateway=gateway, profile=profile, fallback=fallback)
                finally:
                    owner.close()
                    peer.close()
            assert type(result) is psrt.OnlineSearchRouteResult
            assert result.request_id == request_id
            assert result.status == psrt.STATUS_SUCCESS
            assert len(bindings) == len(staged) == index + 1
            assert bindings[index][0] == request_id
            assert bindings[index][1] is end
            assert type(staged[index]) is psw.SearchWireStaged
            assert result.payload is staged[index].payload
            document = json.loads(result.payload)
            assert list(document) == list(TOP_KEYS)
            assert document["request_id"] == request_id
            assert document["snapshot_id"] == fx["final1"]
            assert document["status"] == "success"
            assert document["retrieval_mode"] == sor.MODE_RERANKED
            assert document["degraded"] is False
            assert document["degradation_reason"] is None
            assert document["timings_ms"] == {
                "rerank_queue_ms": 1.0, "rerank_compute_ms": 2.0,
                "retrieval_ms": (3, 6)[index], "reranking_ms": (4, 0)[index],
            }
            assert tuple(document["timings_ms"]) == (
                "rerank_queue_ms", "rerank_compute_ms", "retrieval_ms", "reranking_ms")
            assert [(hit["document_id"], hit["rerank_score"])
                    for hit in document["hits"]] == [("a", 0.5), ("c", 0.25)]
            assert len(collaborator.starts) == index + 1
            wire = collaborator.starts[index].wire
            assert wire.request_id == request_id
            assert [pair.query for pair in wire.pairs] == [QUESTION, QUESTION]
            pair_ids = [pair.pair_id for pair in wire.pairs]
            expected_worker_results[request_id] = {
                "scores": dict(zip(pair_ids, (0.25, 0.5), strict=True)),
                "queue_seconds": 0.001,
                "compute_seconds": 0.002,
            }
            assert transport.results(OWNER) == expected_worker_results
            assert transport.live_operations() == ()
            assert phases == [
                ("readiness", 0), ("bind", 1), ("stage", 1), ("release", 1),
            ] * (index + 1)
            operation_rechecks = rechecks[previous_rechecks:]
            assert len(operation_rechecks) == RECHECKS_OPERATION_FULL
            assert all(seen is record for seen, _, _ in operation_rechecks)
            assert [(active, prior_stages)
                    for _, active, prior_stages in operation_rechecks] == (
                [(0, index)]
                + [(1, index)] * (RECHECKS_OPERATION_FULL - 2)
                + [(1, index + 1)])
            assert counts["capture"] == counts["admit"] == counts["match"] == 1
            assert counts["match_operations"] == [SEARCH_OPERATIONS]
            assert pool._active == 0
            assert pool._principals == {}
        assert ends[1] > ends[0]
        assert dispatch_ends == ends
        assert all(observed is end for observed, end in zip(dispatch_ends, ends))
        assert bindings[0][2] is not bindings[1][2]
        assert setup_ends == [startup_end]
        assert not fx["reached"]
    finally:
        client.close()
        transport.close()


@pytest.mark.parametrize("control", [
    "unready", "saturated", "malformed", "cutoff-complete",
    "cutoff-refused", "interrupted",
])
def test_connected_serving_search_runtime_binding_controls(
        search_owner_world, tmp_path, monkeypatch, control):  # noqa: F811
    fx = search_owner_world
    selection, snapshot, gateway, profile, fallback = _ready_connected_facts(
        fx["final1"], 1)
    end = time.monotonic() + 30.0
    handoff, _, _, owner, peer = _handoff_search(
        tmp_path, monkeypatch, fx, "policy-runtime-control", end=end)
    pool = psl.ServingOperationSlots(total=1, per_principal=1)
    occupier = None
    try:
        if control == "unready":
            snapshot = None
        if control == "saturated":
            _, _, reader, _ = _policy(
                tmp_path, monkeypatch, fx, "policy-runtime-occupier")
            other = _route_admission(_search_doc(), reader, rob.OnlineRoute.SEARCH, end)
            occupier = psl.admit_serving_operation(other, pool)
            assert type(occupier) is psl.ServingOperationSlot

        prepared = object.__new__(query.RetainedRerankRuntime)
        interruption = KeyboardInterrupt()
        releases = []
        bind_calls = []
        query_calls = []
        real_release = psl.ServingOperationSlot.release
        real_bind = query._bind_retained_rerank_composition
        crossed = False

        def monotonic():
            return end if crossed else time.monotonic()

        def bind(value, request_id, operation_end):
            nonlocal crossed
            bind_calls.append((value is prepared, request_id, operation_end, pool._active))
            if control == "interrupted":
                raise interruption
            if control in ("cutoff-complete", "cutoff-refused"):
                crossed = True
                if control == "cutoff-complete":
                    return object.__new__(query.RetainedRerankComposition)
            return real_bind(value, request_id, operation_end)

        def release(slot):
            releases.append((slot, pool._active))
            return real_release(slot)

        def observe_query(*args, **kwargs):
            query_calls.append((args, kwargs))
            pytest.fail("the runtime binding control reached the admitted query")

        clock = SimpleNamespace(monotonic=monotonic)
        monkeypatch.setattr(pss, "time", clock)
        monkeypatch.setattr(query, "time", clock)
        monkeypatch.setattr(query, "_bind_retained_rerank_composition", bind)
        monkeypatch.setattr(psl.ServingOperationSlot, "release", release)
        monkeypatch.setattr(
            psrt, "_execute_admitted_online_search_route_admitted", observe_query)

        def execute():
            return _call_connected(
                fx, handoff, end=end, slots=pool, composition=prepared,
                expected_snapshot_id=fx["final1"], selection=selection,
                snapshot=snapshot, gateway=gateway, profile=profile,
                fallback=fallback)

        if control == "interrupted":
            with pytest.raises(KeyboardInterrupt) as caught:
                execute()
            assert caught.value is interruption
            frames = _module_frames(caught.value)
            assert [frame.f_code.co_name for frame in frames] == [
                "_execute_connected_serving_search_operation",
                "_execute_search_operation_body",
            ]
            for frame in frames:
                assert frame.f_locals["composition"] is None
                assert all(value is not prepared for value in frame.f_locals.values())
        else:
            expected = {
                "unready": prw.make_profile_unavailable_refusal(REQUEST_ID),
                "saturated": prw.RouteRefusalWire(
                    429, "capacity-exhausted", "capacity unavailable", REQUEST_ID, None),
                "malformed": prw.RouteRefusalWire(
                    500, "route-internal", "internal route failure", REQUEST_ID, None),
                "cutoff-complete": prw.RouteRefusalWire(
                    504, "deadline-exceeded", "deadline exceeded", REQUEST_ID, None),
                "cutoff-refused": prw.RouteRefusalWire(
                    504, "deadline-exceeded", "deadline exceeded", REQUEST_ID, None),
            }
            assert execute() == expected[control]
        assert query_calls == []
        if control in ("unready", "saturated"):
            assert bind_calls == releases == []
        else:
            assert bind_calls == [(True, REQUEST_ID, end, 1)]
            assert bind_calls[0][2] is end
            assert len(releases) == 1
            assert releases[0][1] == 1
        assert pool._active == (1 if occupier is not None else 0)
        if occupier is None:
            assert pool._principals == {}
        assert not fx["reached"]
    finally:
        owner.close()
        peer.close()
        if occupier is not None:
            occupier.release()


def test_connected_serving_search_ready_gate_precedes_the_slot_cut(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The normal connected path over the real admitted search
    handoff: the matching configured online observations pass the
    combined readiness gate at the owner's pre-slot boundary -
    the one readiness projection over the admitted read's own
    retained selected policy publication epoch with no additional
    policy capture or reread at the boundary - and release the
    one existing slot admission, the stubbed admitted search
    entry and the owned cleanup under the exact original
    deadline, with the gate observed before the slot cut and the
    slot released once after cleanup."""
    fx = search_owner_world
    end = time.monotonic() + 30.0
    (handoff, _reader, counts, owner,
     peer) = _handoff_search(
        tmp_path, monkeypatch, fx, "policy-op-ready-main", end=end)
    admission = handoff.route_admission
    record = admission.operation.admission
    pool = psl.ServingOperationSlots(total=2, per_principal=1)
    seams = _seams(tmp_path, monkeypatch, fx, pool)
    readiness_active = []
    real_readiness = psst.project_readiness

    def counting_readiness(selection, **kwargs):
        readiness_active.append(pool._active)
        return real_readiness(selection, **kwargs)

    monkeypatch.setattr(psst, "project_readiness", counting_readiness)
    result = psrt.OnlineSearchRouteResult(
        REQUEST_ID, psrt.STATUS_SUCCESS, b'{"results":[]}')
    admitted_calls = []

    def stubbed_admitted(admission, request_id, **kwargs):
        admitted_calls.append((admission, request_id, kwargs))
        return result

    monkeypatch.setattr(
        psrt, "_execute_admitted_online_search_route_admitted",
        stubbed_admitted)
    monkeypatch.setattr(
        query, "_bind_retained_rerank_composition",
        lambda *_args: pytest.fail("borrowed composition reached the binder"))
    releases = []
    real_release = psl.ServingOperationSlot.release

    def counting_release(self):
        releases.append(1)
        return real_release(self)

    monkeypatch.setattr(psl.ServingOperationSlot, "release",
                        counting_release)
    try:
        selection, snapshot, gateway, profile, fallback = \
            _ready_connected_facts(fx["final1"], 1)
        out = _call_connected(
            fx, handoff, request_id=REQUEST_ID, end=end, slots=pool,
            expected_snapshot_id=fx["final1"],
            selection=selection, snapshot=snapshot,
            gateway=gateway, profile=profile, fallback=fallback,
            composition=seams["composition"])
        assert out is result
        # The gate runs before the slot cut: the one readiness
        # projection observes the recovered pool, and the slot
        # cut's one genuine recheck runs on the admitted record
        # after the gate, before the allocation.
        assert readiness_active == [0]
        assert len(seams["recheck_calls"]) == 1
        assert seams["recheck_calls"][0][0] == id(record)
        assert seams["recheck_calls"][0][2] is False
        # The admitted search entry receives the very same
        # nominal route admission and identity under the same
        # original end.
        assert len(admitted_calls) == 1
        admitted_adm, admitted_id, admitted_kwargs = admitted_calls[0]
        assert admitted_adm is admission
        assert admitted_id == REQUEST_ID
        assert admitted_kwargs["end"] is end
        assert admitted_kwargs["composition"] is seams["composition"]
        # The owned slot was held once through the stubbed work
        # and released exactly once after the cleanup, with the
        # capacity recovered.
        assert releases == [1]
        assert pool._active == 0
        assert pool._principals == {}
        # No additional policy capture or reread at the
        # readiness boundary: the exact admitted read's own one
        # capture and selected reread plus the slot cut's one
        # recheck remain the only reads.
        assert counts == {
            "capture": 1,
            "read_selection": 2,
            "admit": 1,
            "match": 1,
            "match_operations": [SEARCH_OPERATIONS],
        }
        assert not fx["reached"]
    finally:
        owner.close()
        peer.close()
        seams["client"].close()
        seams["transport"].close()


@pytest.mark.parametrize(
    "control",
    [
        dict(snapshot_absent=True, id="missing-readiness"),
        dict(mismatched=True, id="mismatched-expected-snapshot"),
        dict(policy_epoch=2, id="stale-admitted-policy-epoch"),
        dict(selection_overrides=dict(
            serving_mode=psst.SERVING_MODE_LEXICAL_ONLY),
            id="mode-outside-ordinary-online"),
        dict(snapshot_id="not-a-fingerprint",
             id="malformed-trusted-readiness"),
    ],
)
def test_connected_serving_search_refusals_keep_the_fixed_profile_unavailable_row(
        search_owner_world, tmp_path, monkeypatch,  # noqa: F811
        control):
    """The bounded controls of the normal connected path - the
    missing readiness, the mismatched expected search snapshot,
    the stale admitted policy epoch, the mode outside the ordinary
    online mode and the malformed trusted readiness - keep the
    exact fixed profile-unavailable application response with
    zero slot or query work: the admitted search entry is never
    called, the capacity stays recovered and no additional policy
    capture or reread occurs at the readiness boundary."""
    fx = search_owner_world
    end = time.monotonic() + 30.0
    (handoff, _reader, _counts, owner,
     peer) = _handoff_search(
        tmp_path, monkeypatch, fx, "policy-op-ready-neg", end=end)
    pool = psl.ServingOperationSlots(total=2, per_principal=1)
    seams = _seams(tmp_path, monkeypatch, fx, pool)
    admitted_calls = []

    def stubbed_admitted(admission, request_id, **kwargs):
        admitted_calls.append((admission, request_id, kwargs))
        return psrt.OnlineSearchRouteResult(
            REQUEST_ID, psrt.STATUS_SUCCESS, b'{"results":[]}')

    monkeypatch.setattr(
        psrt, "_execute_admitted_online_search_route_admitted",
        stubbed_admitted)
    try:
        epoch = control.get("policy_epoch", 1)
        selection = _connected_selection(
            fx["final1"], epoch,
            **control.get("selection_overrides", {}))
        if control.get("snapshot_absent"):
            snapshot = None
        else:
            snapshot = _connected_snapshot(
                control.get("snapshot_id", fx["final1"]), epoch)
        gateway = _connected_gateway(epoch)
        profile = _connected_profile(epoch)
        expected = (_OTHER_FINAL
                    if control.get("mismatched") else fx["final1"])
        out = _call_connected(
            fx, handoff, request_id=REQUEST_ID, end=end, slots=pool,
            expected_snapshot_id=expected,
            selection=selection, snapshot=snapshot,
            gateway=gateway, profile=profile, fallback=None)
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            503, "profile-unavailable", "serving profile unavailable",
            REQUEST_ID, None)
        # Zero slot or query work: the gate released the fixed
        # unavailable response before the slot cut.
        assert admitted_calls == []
        assert seams["recheck_calls"] == []
        assert seams["preps"] == []
        assert seams["evidence_calls"] == []
        assert seams["encodes"] == []
        assert seams["loads"] == []
        assert seams["dispatch_ends"] == []
        assert seams["collaborator"].starts == []
        assert seams["transport"].results(OWNER) == {}
        assert seams["closes"] == []
        assert pool._active == 0
        assert pool._principals == {}
        # No additional policy capture or reread at the
        # readiness boundary: the exact admitted read's own one
        # capture and one selected reread remain the only reads.
        assert _counts == {
            "capture": 1,
            "read_selection": 1,
            "admit": 1,
            "match": 1,
            "match_operations": [SEARCH_OPERATIONS],
        }
        assert not fx["reached"]
    finally:
        owner.close()
        peer.close()
        seams["client"].close()
        seams["transport"].close()


@pytest.mark.parametrize(
    "case",
    ["overbody-prefix", "short-prefix-with-suffix"],
)
def test_connected_serving_search_input_refusals_precede_readiness(
        search_owner_world, tmp_path, monkeypatch,  # noqa: F811
        case):
    """The malformed accepted body or changed bound handoff - the
    over-body consumed prefix count and the shorter consumed
    prefix carrying a retained nonempty suffix - keeps the current
    input refusal before any readiness decision, slot or query
    work: the combined readiness projection is never invoked and
    the capacity stays recovered."""
    fx = search_owner_world
    end = time.monotonic() + 30.0
    (handoff, _reader, counts,
     body_length) = _input_handoff_base(
        tmp_path, monkeypatch, fx, "policy-op-ready-in-neg-" + case,
        end=end)
    if case == "overbody-prefix":
        handoff = dataclasses.replace(
            handoff, consumed_prefix_bytes=body_length + 1)
    else:
        handoff = dataclasses.replace(
            handoff,
            consumed_prefix_bytes=handoff.consumed_prefix_bytes - 1)
    pool = psl.ServingOperationSlots(total=2, per_principal=1)
    seams = _seams(tmp_path, monkeypatch, fx, pool)
    readiness_calls = []
    real_readiness = psst.project_readiness

    def counting_readiness(selection, **kwargs):
        readiness_calls.append(1)
        return real_readiness(selection, **kwargs)

    monkeypatch.setattr(psst, "project_readiness", counting_readiness)
    try:
        baseline = dict(counts)
        out = _call_connected(
            fx, handoff, request_id=REQUEST_ID, end=end, slots=pool,
            expected_snapshot_id=fx["final1"],
            selection=_connected_selection(fx["final1"], 1),
            snapshot=_connected_snapshot(fx["final1"], 1),
            gateway=_connected_gateway(1),
            profile=_connected_profile(1), fallback=None)
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            500, "route-internal", "internal route failure",
            REQUEST_ID, None)
        # The input refusal precedes the readiness decision: no
        # projection, no slot work, no policy read after the
        # admitted handoff.
        assert readiness_calls == []
        assert counts == baseline
        assert seams["recheck_calls"] == []
        assert seams["preps"] == []
        assert seams["evidence_calls"] == []
        assert seams["encodes"] == []
        assert seams["loads"] == []
        assert seams["dispatch_ends"] == []
        assert seams["collaborator"].starts == []
        assert seams["transport"].results(OWNER) == {}
        assert seams["closes"] == []
        assert pool._active == 0
        assert not fx["reached"]
    finally:
        seams["client"].close()
        seams["transport"].close()


@pytest.mark.parametrize(
    "status",
    [psst.READINESS_READY, psst.READINESS_UNAVAILABLE],
    ids=["ready-crossing", "unavailable-crossing"],
)
def test_connected_serving_search_crossing_after_projection_keeps_the_owner_deadline_refusal(
        search_owner_world, tmp_path, monkeypatch,  # noqa: F811
        status):
    """The definite crossing of the same original end after the
    readiness evaluation is fully complete keeps the owner's
    definite deadline projection for every outcome - the exact
    ready value and the unavailable value alike: no slot, query or
    admitted-search work after the gate, with the capacity
    recovered."""
    fx = search_owner_world
    end = time.monotonic() + 30.0
    (handoff, _reader, _counts, owner,
     peer) = _handoff_search(
        tmp_path, monkeypatch, fx, "policy-op-ready-cross", end=end)
    pool = psl.ServingOperationSlots(total=2, per_principal=1)
    seams = _seams(tmp_path, monkeypatch, fx, pool)
    admitted_calls = []

    def stubbed_admitted(admission, request_id, **kwargs):
        admitted_calls.append((admission, request_id, kwargs))
        return psrt.OnlineSearchRouteResult(
            REQUEST_ID, psrt.STATUS_SUCCESS, b'{"results":[]}')

    monkeypatch.setattr(
        psrt, "_execute_admitted_online_search_route_admitted",
        stubbed_admitted)
    real_monotonic = time.monotonic
    offset = {"shift": 0.0}

    def fake_monotonic():
        return real_monotonic() + offset["shift"]

    def crossing_projection(*args, **kwargs):
        # The deterministic crossing: the readiness evaluation
        # completes and releases its exact bounded value after
        # the original end has definitely passed.
        offset["shift"] = end - real_monotonic() + 0.25
        return psst.ReadinessOutcome(status)

    monkeypatch.setattr(time, "monotonic", fake_monotonic)
    monkeypatch.setattr(psst, "project_readiness",
                        crossing_projection)
    try:
        out = _call_connected(
            fx, handoff, request_id=REQUEST_ID, end=end, slots=pool,
            expected_snapshot_id=fx["final1"],
            selection=_connected_selection(fx["final1"], 1),
            snapshot=_connected_snapshot(fx["final1"], 1),
            gateway=_connected_gateway(1),
            profile=_connected_profile(1), fallback=None)
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            504, "deadline-exceeded", "deadline exceeded",
            REQUEST_ID, None)
        # The definite crossing keeps the owner's definite
        # deadline projection for every outcome: no slot, query or
        # admitted-search work after the gate.
        assert admitted_calls == []
        assert seams["recheck_calls"] == []
        assert seams["preps"] == []
        assert seams["encodes"] == []
        assert seams["loads"] == []
        assert seams["dispatch_ends"] == []
        assert seams["closes"] == []
        assert pool._active == 0
        assert pool._principals == {}
        assert not fx["reached"]
    finally:
        owner.close()
        peer.close()
        seams["client"].close()
        seams["transport"].close()


def test_connected_serving_search_foreign_snapshot_identity_refused_before_comparison(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The retained selected snapshot identity is admitted as the
    exact built-in string before the comparison against the
    trusted expected search snapshot identity: a nominal selection
    carrying a foreign snapshot identity member keeps the exact
    fixed profile-unavailable application response with zero
    comparison observations and zero slot or query work - the
    admitted search entry is never called, the capacity stays
    recovered and no additional policy capture or reread occurs at
    the readiness boundary."""
    fx = search_owner_world
    end = time.monotonic() + 30.0
    (handoff, _reader, counts, owner,
     peer) = _handoff_search(
        tmp_path, monkeypatch, fx, "policy-op-ready-foreign-id",
        end=end)
    pool = psl.ServingOperationSlots(total=2, per_principal=1)
    seams = _seams(tmp_path, monkeypatch, fx, pool)
    admitted_calls = []

    def stubbed_admitted(admission, request_id, **kwargs):
        admitted_calls.append((admission, request_id, kwargs))
        return psrt.OnlineSearchRouteResult(
            REQUEST_ID, psrt.STATUS_SUCCESS, b'{"results":[]}')

    monkeypatch.setattr(
        psrt, "_execute_admitted_online_search_route_admitted",
        stubbed_admitted)
    slot_calls = []
    real_admit = psl.admit_serving_operation

    def counting_admit(admission, slots):
        slot_calls.append((admission, slots))
        return real_admit(admission, slots)

    monkeypatch.setattr(psl, "admit_serving_operation",
                        counting_admit)
    try:
        observations = []

        class ForeignSnapshotIdentity:
            def __eq__(self, value):
                observations.append("compared")
                return False

        selection = _connected_selection(fx["final1"], 1)
        object.__setattr__(selection, "snapshot_id",
                           ForeignSnapshotIdentity())
        out = _call_connected(
            fx, handoff, request_id=REQUEST_ID, end=end, slots=pool,
            expected_snapshot_id=fx["final1"],
            selection=selection,
            snapshot=_connected_snapshot(fx["final1"], 1),
            gateway=_connected_gateway(1),
            profile=_connected_profile(1), fallback=None)
        assert type(out) is not psrt.OnlineSearchRouteResult
        assert out == prw.RouteRefusalWire(
            503, "profile-unavailable", "serving profile unavailable",
            REQUEST_ID, None)
        # The foreign identity member is never compared: the exact
        # built-in string admission keeps the fixed unavailable
        # response before the expected identity comparison, with
        # zero slot or query work.
        assert observations == []
        assert slot_calls == []
        assert admitted_calls == []
        assert seams["recheck_calls"] == []
        assert seams["preps"] == []
        assert seams["evidence_calls"] == []
        assert seams["encodes"] == []
        assert seams["loads"] == []
        assert seams["dispatch_ends"] == []
        assert seams["collaborator"].starts == []
        assert seams["transport"].results(OWNER) == {}
        assert seams["closes"] == []
        assert pool._active == 0
        assert pool._principals == {}
        # No additional policy capture or reread at the
        # readiness boundary: the exact admitted read's own one
        # capture and one selected reread remain the only reads.
        assert counts == {
            "capture": 1,
            "read_selection": 1,
            "admit": 1,
            "match": 1,
            "match_operations": [SEARCH_OPERATIONS],
        }
        assert not fx["reached"]
    finally:
        owner.close()
        peer.close()
        seams["client"].close()
        seams["transport"].close()


def test_connected_serving_search_readiness_interruption_preserves_identity_and_clears_the_gate(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The non-Exception interruption of the one readiness
    projection propagates by identity with zero later slot or
    query work: the admitted search entry is never called, the
    capacity stays recovered, and the two surviving product
    frames of the bounded gate callback and the gate body keep
    no bound observation argument, held record, outcome or
    extracted status reference on the exit."""
    fx = search_owner_world
    end = time.monotonic() + 30.0
    (handoff, _reader, _counts, owner,
     peer) = _handoff_search(
        tmp_path, monkeypatch, fx, "policy-op-ready-interrupt",
        end=end)
    pool = psl.ServingOperationSlots(total=2, per_principal=1)
    seams = _seams(tmp_path, monkeypatch, fx, pool)
    admitted_calls = []

    def stubbed_admitted(admission, request_id, **kwargs):
        admitted_calls.append((admission, request_id, kwargs))
        return psrt.OnlineSearchRouteResult(
            REQUEST_ID, psrt.STATUS_SUCCESS, b'{"results":[]}')

    monkeypatch.setattr(
        psrt, "_execute_admitted_online_search_route_admitted",
        stubbed_admitted)
    slot_calls = []
    real_admit = psl.admit_serving_operation

    def counting_admit(admission, slots):
        slot_calls.append((admission, slots))
        return real_admit(admission, slots)

    monkeypatch.setattr(psl, "admit_serving_operation",
                        counting_admit)
    primary = KeyboardInterrupt(
        "synthetic readiness interruption")

    def interrupted_projection(*args, **kwargs):
        raise primary

    monkeypatch.setattr(psst, "project_readiness",
                        interrupted_projection)
    try:
        with pytest.raises(KeyboardInterrupt) as caught:
            _call_connected(
                fx, handoff, request_id=REQUEST_ID, end=end,
                slots=pool, expected_snapshot_id=fx["final1"],
                selection=_connected_selection(fx["final1"], 1),
                snapshot=_connected_snapshot(fx["final1"], 1),
                gateway=_connected_gateway(1),
                profile=_connected_profile(1), fallback=None)
        assert caught.value is primary
        # Zero slot or query work after the interrupted gate: the
        # slot cut never runs and the admitted search entry is
        # never called.
        assert slot_calls == []
        assert admitted_calls == []
        assert seams["recheck_calls"] == []
        assert seams["preps"] == []
        assert seams["evidence_calls"] == []
        assert seams["encodes"] == []
        assert seams["loads"] == []
        assert seams["dispatch_ends"] == []
        assert seams["closes"] == []
        assert pool._active == 0
        assert pool._principals == {}
        # The bounded gate callback's own frame and the gate
        # body's own frame both survive in the interruption
        # traceback with every bound observation argument, held
        # record, outcome and extracted status reference cleared
        # on the exit.
        gate_frames = [
            frame for frame in _module_frames(primary)
            if frame.f_code.co_name in (
                "gate", "_connected_search_readiness_gate"
            )
        ]
        assert len(gate_frames) == 2
        for frame in gate_frames:
            for name in (
                    "record", "selection_record", "outcome",
                    "status", "selection", "snapshot",
                    "gateway", "profile", "fallback"):
                assert frame.f_locals.get(name, None) is None
        assert not fx["reached"]
    finally:
        owner.close()
        peer.close()
        seams["client"].close()
        seams["transport"].close()


def test_connected_serving_search_late_cutoff_interruption_clears_the_extracted_status(
        search_owner_world, tmp_path, monkeypatch):  # noqa: F811
    """The non-Exception interruption of the bounded cutoff
    observation after the one readiness projection has released
    an exact nominal outcome carrying a synthetic
    non-authoritative status member propagates by identity with
    zero later slot or query work: the admitted search entry is
    never called, the capacity stays recovered, and the two
    surviving product frames of the bounded gate callback and
    the gate body keep no bound observation argument, held
    record, outcome or extracted status reference on the exit."""
    fx = search_owner_world
    end = time.monotonic() + 30.0
    (handoff, _reader, _counts, owner,
     peer) = _handoff_search(
        tmp_path, monkeypatch, fx, "policy-op-ready-late-cutoff",
        end=end)
    pool = psl.ServingOperationSlots(total=2, per_principal=1)
    seams = _seams(tmp_path, monkeypatch, fx, pool)
    admitted_calls = []

    def stubbed_admitted(admission, request_id, **kwargs):
        admitted_calls.append((admission, request_id, kwargs))
        return psrt.OnlineSearchRouteResult(
            REQUEST_ID, psrt.STATUS_SUCCESS, b'{"results":[]}')

    monkeypatch.setattr(
        psrt, "_execute_admitted_online_search_route_admitted",
        stubbed_admitted)
    slot_calls = []
    real_admit = psl.admit_serving_operation

    def counting_admit(admission, slots):
        slot_calls.append((admission, slots))
        return real_admit(admission, slots)

    monkeypatch.setattr(psl, "admit_serving_operation",
                        counting_admit)
    primary = KeyboardInterrupt(
        "synthetic cutoff observation interruption")
    marker = object()
    returned = []

    def observes_incomplete_status(selection, **kwargs):
        outcome = psst.ReadinessOutcome(psst.READINESS_READY)
        object.__setattr__(outcome, "status", marker)
        returned.append(True)
        return outcome

    real_monotonic = time.monotonic

    def cutoff_monotonic():
        # The deterministic late interruption: the first cutoff
        # observation after the projection release reports the
        # synthetic interruption.
        if returned:
            returned.clear()
            raise primary
        return real_monotonic()

    monkeypatch.setattr(psst, "project_readiness",
                        observes_incomplete_status)
    monkeypatch.setattr(pss, "time",
                        SimpleNamespace(monotonic=cutoff_monotonic))
    try:
        with pytest.raises(KeyboardInterrupt) as caught:
            _call_connected(
                fx, handoff, request_id=REQUEST_ID, end=end,
                slots=pool, expected_snapshot_id=fx["final1"],
                selection=_connected_selection(fx["final1"], 1),
                snapshot=_connected_snapshot(fx["final1"], 1),
                gateway=_connected_gateway(1),
                profile=_connected_profile(1), fallback=None)
        assert caught.value is primary
        # Zero slot or query work after the interrupted cutoff
        # observation: the slot cut never runs and the admitted
        # search entry is never called.
        assert slot_calls == []
        assert admitted_calls == []
        assert seams["recheck_calls"] == []
        assert seams["preps"] == []
        assert seams["evidence_calls"] == []
        assert seams["encodes"] == []
        assert seams["loads"] == []
        assert seams["dispatch_ends"] == []
        assert seams["closes"] == []
        assert pool._active == 0
        assert pool._principals == {}
        # The bounded gate callback's own frame and the gate
        # body's own frame both survive in the interruption
        # traceback with every bound observation argument, held
        # record, outcome and extracted status reference cleared
        # on the exit.
        gate_frames = [
            frame for frame in _module_frames(primary)
            if frame.f_code.co_name in (
                "gate", "_connected_search_readiness_gate"
            )
        ]
        assert len(gate_frames) == 2
        for frame in gate_frames:
            for name in (
                    "record", "selection_record", "outcome",
                    "status", "selection", "snapshot",
                    "gateway", "profile", "fallback"):
                assert frame.f_locals.get(name, None) is None
        assert not fx["reached"]
    finally:
        owner.close()
        peer.close()
        seams["client"].close()
        seams["transport"].close()
