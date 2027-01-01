"""Bounded follow-up clarification route witnesses
(objective 014, PAR-014-BOUNDED-FOLLOWUP-CLARIFICATION-A).

One private bounded follow-up with an unresolved referent over the
existing admitted answer route
(``private_online_answer_route.
_execute_admitted_online_answer_route_admitted``): the current
ordinary retained search and one guarded semantic call over the
existing controlled worker fixture, and the strict finite model
disclosure - the exact bounded JSON object with the
``clarification-required`` status and the exact empty citation
list - projected to the finite outward ``clarification_required``
result over the existing common answer response fields, the null
answer, the empty citation list and the single fixed limitation
``unresolved_referent`` with no model-provided text, released
under the same held snapshot and original end with no new
addresses and no additional retrieval or generation round.  The
focused witnesses reuse the reusable retained proof world and the
existing controlled loopback worker fixture under the genuine
answer route principal: the clarification success with the
complete bounded response bytes proven byte-identical against the
independent re-derivation, with one fulfilled POST, one semantic
call and zero address writes; the foreign or incomplete
disclosure, the extra field, the nonempty citations, the stale
request identity, the policy change after the real staging and
the final clock cut, each keeping the existing finite refusal or
the relevant expired outcome with no address or partial bytes
released; the history-less ordinary request, where the
clarification disclosure cannot change the existing ordinary
response contract and the gateway observes the original trusted
instruction bytes including the original insufficient fallback
text; and the synthetic fixtures preserving the exact answered,
insufficient and pre-generation insufficient handling.  The
negative staged-output witnesses check the complete fixed
no-answer document values - an unexpected field, a changed
snapshot, a crossed status, a synthetic non-authoritative
limitation and a repeated field over the clarification and the
ordinary insufficient staging - before any usable response.  All
synthetic and
offline: the owned loopback session over the controlled synthetic
worker and the cached synthetic fixtures are the only execution.
Bounded pytest in owned scratch: wall 120 s, CPU 60 s, address
space 1 GiB, one thread.  Baseline NOT_RUN.  DHA NONE.
"""
from contextlib import contextmanager
from dataclasses import replace
import hashlib
import json
import time
from pathlib import Path
import sys

import pytest  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_private_online_answer_route import (  # noqa: E402
    _controlled_answer_timing,
    _expected_timing_document,
)
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,  # noqa: F401
    TEMPLATE_ID,
)
from test_private_citation_source import (  # noqa: E402
    SUPPLIED,
    VERIFIER,
    _counts,
    _install_policy,
    _publish_selection,
    _reader,
    encode_policy,
)
from test_private_evidence_guarded_answer_fixture import (  # noqa: E402
    DEADLINE,
    RESPONSES_PATH,
    _guarded_generator,
    gateway_backend_fingerprint,
    loopback_scenario,
    make_config,
    make_observe,
)
from test_rerank_normal_composition import (  # noqa: E402
    REQUEST_ID,
    _transport_setup,
)
from test_private_evidence_retained_fixture import (  # noqa: E402
    REASON_EXPANSION,
    retained_proof_world,  # noqa: F401
)
from test_evidence_original_support import (  # noqa: E402
    support_world,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    citation_registry as cr,
)
from slaif_raggedized_helper import (  # noqa: E402
    context_worker as cw,
)
from slaif_raggedized_helper import (  # noqa: E402
    evidence_original_support as eos,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_evidence_generation as pegen,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_evidence_pack as packs,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_answer_owner as pao,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_answer_result as ar,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_answer_route as par,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_answer_wire as paw,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_operation_admission as pooa,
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
    private_online_search_result as sres,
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
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_result_ordering as ordering,
)
from slaif_raggedized_helper import (  # noqa: E402
    supplied_policy as sp,
)
from slaif_raggedized_helper import (  # noqa: E402
    supplied_policy_wire as spw,
)

# The trusted route's exact required operations and the broader full
# granted tuple of the answer route principal.
ANSWER_OPERATIONS = ("answer", "sources:read")
FULL_OPERATIONS = ("answer", "search", "sources:read")
ANSWER_PRINCIPAL = ("arr-answer", VERIFIER, FULL_OPERATIONS,
                    ("ctx",), ("1",), ("internal",))
DOC = "na\u00efve"
MODES = frozenset({"contextual_hybrid_reranked", "lexical"})
LANGUAGES = frozenset({"sl", "en"})
MAX_RESULT_COUNT = 10
RENDER_CAPACITY = 1024

# The trusted response byte ceiling for the ordinary staged runs.
BYTE_CEILING = 1_000_000

ANSWERED_JSON = json.dumps(
    {"status": "answered", "answer": "synthetic answer",
     "citations": ["E1"]})
CLARIFICATION_JSON = json.dumps(
    {"status": "clarification-required", "citations": []},
    separators=(",", ":"))
INSUFFICIENT_JSON = json.dumps(
    {"status": "insufficient-evidence", "citations": []},
    separators=(",", ":"))

# The original trusted instruction tail: the original insufficient
# fallback text, preserved as a strict prefix of the current fixed
# trusted instructions.
ORIGINAL_INSUFFICIENT_FALLBACK = (
    'or {"status": "insufficient-evidence", "citations": [] } '
    "when the supplied evidence is insufficient.")


def _policy_documents(entries, *, withdraw=None):
    # The held publication's exact admitted membership pairs grouped
    # by the scope document in the selected policy's document rule
    # shape; the optional withdrawal removes one exact pair.
    pairs = {}
    for entry in entries:
        pair = (entry.revision_id, entry.source_scope_sha256)
        document = p.admit_record("Scope", entry.scope_bytes).document_id
        if withdraw == (document, pair):
            continue
        pairs.setdefault(document, []).append(pair)
    return [(document, tuple(rule)) for document, rule
            in sorted(pairs.items())]


def _install_policy_world(tmp_path, monkeypatch, name, principal,
                          documents, *, read_hook=None):
    # One genuine current-policy world under the answer route
    # principal: the real current-policy writer installs the exact
    # admitted wire bytes at their immutable digest name, the
    # trusted-writer selection publication names generation one, and
    # the trusted reader with its exact phase counting and the
    # optional bounded per-read hook is returned.  No production
    # hook is added.
    root, payload = _install_policy(tmp_path, name, [principal],
                                    documents)
    _publish_selection(root, 1, payload)
    reader = _reader(root)
    counts = _counts()
    real_capture = capture.PolicyCaptureReader.capture.__get__(
        reader, type(reader))
    real_read_selection = (
        capture.PolicyCaptureReader.read_selection.__get__(
            reader, type(reader)))
    real_admit = spw.admit_policy_bytes
    real_match = sp._match_supplied_observed
    real_legacy_admit = ppr.admit_policy_bytes
    real_legacy_match = ppr.match_supplied

    def counting_capture(*args, **kwargs):
        counts["capture"] += 1
        return real_capture(*args, **kwargs)

    def counting_read_selection(*args, **kwargs):
        counts["read_selection"] += 1
        if read_hook is not None:
            read_hook()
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


def _answer_doc(question=DOC, **overrides):
    # The admitted answer request body: the world's exact question,
    # the bounded result count, the executed retrieval mode, the
    # typed conversational history and the explicit bounded supported
    # response language.
    doc = {
        "question": question,
        "limit": 5,
        "retrieval_mode": "contextual_hybrid_reranked",
        "history": [
            ["user", "Kako podaljšam rezervacijo?"],
            ["assistant", "V meniju Nastavitve."],
        ],
        "response_language": "sl",
    }
    doc.update(overrides)
    return doc


def _route_admission(doc, reader, end):
    # The exact factory-produced private route admission over the
    # real body parser, the real typed owner and the real fixed-end
    # typed online operation admission with the trusted route's exact
    # required operations.
    raw = json.dumps(doc).encode("utf-8")
    return pra._admit_online_route_request_fixed_end(
        raw,
        REQUEST_ID,
        route=rob.OnlineRoute.ANSWER,
        end=end,
        reader=reader,
        supplied_bytes=SUPPLIED,
        body_ceiling_bytes=len(raw),
        max_result_count=MAX_RESULT_COUNT,
        supported_retrieval_modes=MODES,
        supported_response_languages=LANGUAGES,
    )


def _witness_world(retained_proof_world, tmp_path, monkeypatch,  # noqa: F811
                   *, read_hook=None):
    # The held publication's exact admitted membership, captured
    # before the legacy fixture pin is released so the guarded owner
    # pin never coexists with the witness's own acquisition, plus one
    # genuine current-policy world for the witness's fresh owned
    # acquisition and the exact support unit over the fixture's b3
    # contributor.
    fx = retained_proof_world
    d = fx["world"]
    entries = tuple(fx["owner"].value.data.membership.entries)
    fx["owner"].close()
    assert fx["owner"].state == "CLOSED"
    documents = _policy_documents(entries)
    root, payload, reader, counts = _install_policy_world(
        tmp_path, monkeypatch, "policy-followup", ANSWER_PRINCIPAL,
        documents, read_hook=read_hook)
    plan = eos.SupportPlan(
        support=d["support_b3"],
        neighbors=(d["chunk_b0"],),
        links=(d["link_b3"],),
        expansion_reason=REASON_EXPANSION,
    )
    annotation_owner = d["owners_by_name"]["b3"]
    definition = fx["composition"].definition
    runtime = fx["composition"].runtime
    return (fx, d, reader, plan, annotation_owner, definition,
            runtime, root, payload, counts, entries)


def _character_count(sequence):
    # The trusted count operation: the strict UTF-8 character count
    # of the complete exact ordered candidate evidence sequence.
    return sum(len(text) for group in sequence for text in group)


def _generator(server, answer_text, capacity):
    # One owned recorder + guarded generator at the supplied rendered
    # capacity, over the owned loopback scenario.
    srv = loopback_scenario(server, answer_text=answer_text)
    config = make_config(srv.url)
    fp = gateway_backend_fingerprint(config.route)
    observe, calls, counts = make_observe(capacity, fp)
    generator = _guarded_generator(config, observe=observe,
                                   capacity=capacity)
    return srv, generator, calls, counts


def _fresh_rerank(tmp_path, name, definition, runtime):
    # One fresh separately scoped fixed trusted setup for one
    # witness: the owned private socket, the warmed bound client and
    # the prepared bound state at the exact trusted route request
    # ID.  The owner's single retained-query dispatch is admitted by
    # this client alone, so each dispatching witness takes its own.
    root = tmp_path / name
    root.mkdir(mode=0o700)
    (_troot, _collaborator, transport, client, composition) = (
        _transport_setup(root, definition, runtime))
    return transport, client, composition


def _bind_support_authority(monkeypatch, owners, admission):
    # The guarded pin start and every held revalidation re-prove the
    # retained rows under the witness admission's one stable checked
    # grants reference, so the trusted request-owned contextual
    # builders all carry that stable value (the restrictions stay
    # absent on both sides, and no other builder reference changes).
    # The route's own factory admission carries its own checked
    # grants object, and its one owned source handoff completes under
    # that scope's exact checked value, so the handoff entry re-binds
    # the exact builder to the supplied checked value across the
    # handoff's live context and restores the stable value on exit.
    stable = admission.operation.admission.grants
    real_handoff = cw._owned_source_handoff_complete

    @contextmanager
    def handoff_rebind(journal_root, plan_bytes, builder, **kwargs):
        saved = builder._grants
        builder._grants = kwargs["grants"]
        try:
            with real_handoff(journal_root, plan_bytes, builder, **kwargs) as owned:
                yield owned
        finally:
            builder._grants = saved
    monkeypatch.setattr(cw, "_owned_source_handoff_complete",
                        handoff_rebind)
    for declaration in owners:
        monkeypatch.setattr(declaration.builder, "_grants", stable)


def _run_owner(fx, d, admission, *, generator, grants, composition,
               plan, annotation_owner, count=1, budget=10000):
    # The one private bounded answer-owner composition over the
    # fixture stores, root and encoder.
    return pao._execute_admitted_online_answer_owner(
        admission,
        d["store"],
        d["derived"],
        str(fx["root"]),
        fx["encoder"],
        composition=composition,
        expected_snapshot_id=fx["final"],
        expected_generation=2,
        owners=d["owners"],
        grants=grants,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
        count=count,
        budget=budget,
        count_sequence=_character_count,
        generator=generator,
        output_reserve=16,
        deadline_seconds=DEADLINE,
        support_plan=plan,
        annotation_owner=annotation_owner,
    )


def _run_route_admitted(fx, d, *, envelope, end, generator, grants,
                        composition, plan, annotation_owner,
                        address_owner, count=1, budget=10000):
    # One trusted answer request route over the fixture serving
    # world, already admitted at the factory: the fixture values
    # supply the stores, root and encoder, and the trusted server
    # request identity and the exact original end are the admitted
    # envelope pair.
    return par._execute_admitted_online_answer_route_admitted(
        envelope, REQUEST_ID,
        end=end,
        originals=d["store"],
        derived=d["derived"],
        store_root=str(fx["root"]),
        encoder=fx["encoder"],
        composition=composition,
        expected_snapshot_id=fx["final"],
        expected_generation=2,
        owners=d["owners"],
        grants=grants,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
        count=count,
        budget=budget,
        count_sequence=_character_count,
        generator=generator,
        output_reserve=16,
        deadline_seconds=DEADLINE,
        support_plan=plan,
        annotation_owner=annotation_owner,
        address_owner=address_owner,
        byte_ceiling=BYTE_CEILING,
    )


def _run_route_admitted_snapshot(fx, d, *, envelope, end,
                                 expected_snapshot_id, generator,
                                 grants, composition, plan,
                                 annotation_owner, address_owner,
                                 count=1, budget=10000):
    # One trusted answer request route over the fixture serving
    # world, already admitted at the factory, with the bounded
    # synthetic expected snapshot identity in place of the held one.
    return par._execute_admitted_online_answer_route_admitted(
        envelope, REQUEST_ID,
        end=end,
        originals=d["store"],
        derived=d["derived"],
        store_root=str(fx["root"]),
        encoder=fx["encoder"],
        composition=composition,
        expected_snapshot_id=expected_snapshot_id,
        expected_generation=2,
        owners=d["owners"],
        grants=grants,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
        count=count,
        budget=budget,
        count_sequence=_character_count,
        generator=generator,
        output_reserve=16,
        deadline_seconds=DEADLINE,
        support_plan=plan,
        annotation_owner=annotation_owner,
        address_owner=address_owner,
        byte_ceiling=BYTE_CEILING,
    )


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


def _arm_staging(monkeypatch, stage_state):
    # The bounded staging seam: the real strict answer wire codec is
    # unchanged, and its complete staged result is recorded for the
    # witness's late controls before any later policy read.
    real_stage = paw.stage_answer_response_wire

    def staged(*args, **kwargs):
        result = real_stage(*args, **kwargs)
        stage_state["staged"] = result
        return result

    monkeypatch.setattr(paw, "stage_answer_response_wire", staged)


def _expected_answered_bytes(candidate):
    # The independent re-derivation of the complete strict UTF-8 JSON
    # document of the explicit 16.3 field set over the reviewed
    # owner's projected candidate.
    citations = [
        {
            "id": citation.short_id,
            "document_id": citation.document_id,
            "document_revision": citation.revision_id,
            "title": citation.title,
            "product_version": citation.version,
            "source_spans": [{
                "block_id": citation.block_id,
                "start": citation.start,
                "end": citation.end,
            }],
            "source_path": citation.source_path,
        }
        for citation in candidate.citations
    ]
    document = {
        "request_id": candidate.request_id,
        "snapshot_id": candidate.snapshot_id,
        "status": paw.STATUS_ANSWERED,
        "answer": candidate.answer,
        "citations": citations,
        "retrieval_mode": sres.MODE_RERANKED
        if candidate.stage_kind == ordering.KIND_RERANKED
        else sres.MODE_RRF_ONLY,
        "degraded": candidate.stage_kind == ordering.KIND_RRF_ONLY,
        "limitations": (
            [candidate.degradation_reason]
            if candidate.degradation_reason is not None else []
        ),
        "usage": {"source": "gateway", "input_tokens": 5,
                  "output_tokens": 1},
        "timings_ms": _expected_timing_document(candidate),
    }
    return json.dumps(document, ensure_ascii=False,
                      separators=(",", ":")).encode("utf-8")


def _expected_insufficient_bytes(candidate):
    # The independent re-derivation of the distinct successful
    # no-answer shape of the explicit 16.3 field set.
    document = {
        "request_id": candidate.request_id,
        "snapshot_id": candidate.snapshot_id,
        "status": paw.STATUS_INSUFFICIENT,
        "answer": None,
        "citations": [],
        "retrieval_mode": None,
        "degraded": None,
        "limitations": (
            [candidate.reason] if candidate.reason is not None else []
        ),
        "usage": {"source": None, "input_tokens": None,
                  "output_tokens": None},
        "timings_ms": {"retrieval": None, "reranking": None,
                       "generation": None},
    }
    return json.dumps(document, ensure_ascii=False,
                      separators=(",", ":")).encode("utf-8")


def _expected_clarification_bytes(candidate):
    # The independent re-derivation of the bounded
    # clarification-required no-answer shape of the explicit 16.3
    # field set, with the single fixed limitation and no
    # model-provided text.
    document = {
        "request_id": candidate.request_id,
        "snapshot_id": candidate.snapshot_id,
        "status": paw.STATUS_CLARIFICATION,
        "answer": None,
        "citations": [],
        "retrieval_mode": None,
        "degraded": None,
        "limitations": (
            [candidate.reason] if candidate.reason is not None else []
        ),
        "usage": {"source": None, "input_tokens": None,
                  "output_tokens": None},
        "timings_ms": {"retrieval": None, "reranking": None,
                       "generation": None},
    }
    return json.dumps(document, ensure_ascii=False,
                      separators=(",", ":")).encode("utf-8")


def _released_selector(handoff):
    # The exact validated original selector of the released citation,
    # taken from the approved exact pack.
    return handoff.pack._registry.pack.selectors[0]


def _unrelated_binding(handoff, d, fx):
    # A genuine second span of the same held original block, shifted
    # one full released span forward: a distinct address unrelated to
    # the released citation, with its exact stored binding.
    sel = _released_selector(handoff)
    text = d["alpha_block"].text
    start, end = sel.start + 32, sel.end + 32
    assert 0 <= start < end <= sel.block_length
    sel_u = cr.select_span(
        sel.document_id, sel.snapshot_id, sel.revision_id,
        sel.block_id, sel.extraction_id, sel.anchor,
        start, end, sel.block_length,
        hashlib.sha256(text[start:end].encode("utf-8")).hexdigest(),
        sel.scope)
    span_u = cr.span_id(sel_u)
    assert span_u != cr.span_id(sel)
    binding_u = osa.SourceAddressBinding(
        sel.revision_id, span_u, sel_u,
        d["chunk_b0"].chunk_id,
        fx["rows"]["b0"]["representation_id"],
        fx["final"], fx["catalog_id"])
    return span_u, binding_u


def test_followup_clarification_releases_complete_bounded_bytes(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The admitted follow-up with the strict finite disclosure: the
    # current ordinary retained search and one guarded semantic call
    # over the existing controlled worker fixture, the outward
    # clarification result under the same held snapshot and original
    # end, and the complete bounded response bytes proven
    # byte-identical against the independent re-derivation through
    # the existing admitted answer entry, with zero address writes
    # and no additional policy capture after the accepted handoff.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    assert type(admission) is pra.OnlineRouteAdmission
    assert admission.operation.required_operations == ANSWER_OPERATIONS
    assert admission.request.history == (
        ("user", "Kako podaljšam rezervacijo?"),
        ("assistant", "V meniju Nastavitve."),
    )
    srv, generator, calls, _gcounts = _generator(
        server, CLARIFICATION_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p20-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p20-b", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(2)
    try:
        # The strict finite disclosure over the retained search:
        # one fulfilled POST, one semantic call and the bounded
        # clarification candidate under the held snapshot.
        handoff = _run_owner(fx, d, admission, generator=generator,
                             grants=stable, composition=composition,
                             plan=plan,
                             annotation_owner=annotation_owner)
        c_owner = dict(counts)
        assert type(handoff) is ar.InsufficientResultCandidate
        assert handoff.kind == ar.KIND_INSUFFICIENT
        assert handoff.request_id == REQUEST_ID
        assert handoff.snapshot_id == fx["final"]
        assert handoff.reason == ar.CLARIFICATION_LIMITATION
        assert handoff.citations == ()
        assert srv.count(RESPONSES_PATH) == 1
        assert len(calls) == 1
        # The admitted follow-up path sends the fixed trusted
        # follow-up instructions: the original bytes as an exact
        # strict prefix plus the one clarification disclosure.
        gateway_document = json.loads(srv.requests[-1].body)
        assert gateway_document["instructions"] == (
            pegen.EVIDENCE_INSTRUCTIONS_FOLLOWUP)
        assert gateway_document["instructions"].startswith(
            pegen.EVIDENCE_INSTRUCTIONS)
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        # The accepted handoff's envelope: the actual
        # factory-produced answer admission under the route's own
        # original absolute end.
        t1 = time.monotonic()
        end_route = t1 + 30.0
        envelope = _route_admission(_answer_doc(), reader, end_route)
        c_handoff = dict(counts)
        # The bounded witness that no raw admission occurs inside
        # the already admitted call.
        admission_calls = []
        real_admit = pra._admit_online_route_request_fixed_end

        def counting_admit(*args, **kwargs):
            admission_calls.append(1)
            return real_admit(*args, **kwargs)

        monkeypatch.setattr(
            pra, "_admit_online_route_request_fixed_end",
            counting_admit)
        # The already-admitted route over the exact
        # factory-produced answer envelope and its own original
        # absolute end.
        result = _run_route_admitted(
            fx, d, envelope=envelope, end=end_route,
            generator=generator, grants=stable,
            composition=composition_b, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        assert type(result) is par.OnlineAnswerRouteResult
        assert result.request_id == REQUEST_ID
        assert result.status == par.STATUS_SUCCESS
        # The complete bounded clarification bytes, proven
        # byte-identical against the independent re-derivation of
        # the finite 16.3 shape: the null answer, the empty
        # citations and the single fixed limitation.
        expected = ar.InsufficientResultCandidate(
            ar.KIND_INSUFFICIENT, REQUEST_ID, fx["final"],
            ar.CLARIFICATION_LIMITATION)
        assert result.payload == _expected_clarification_bytes(expected)
        assert 1 <= len(result.payload) <= BYTE_CEILING
        document = json.loads(result.payload)
        assert document["status"] == paw.STATUS_CLARIFICATION
        assert document["answer"] is None
        assert document["citations"] == []
        assert document["limitations"] == [ar.CLARIFICATION_LIMITATION]
        # One semantic call and one fulfilled POST per run over the
        # owned loopback.
        assert len(calls) == 2
        assert srv.count(RESPONSES_PATH) == 2
        # Zero raw admission inside the already admitted call, no
        # new address and the same original policy and cutoff at
        # the release decision: the already admitted route ran its
        # own owned answer the same policy work as the direct
        # owner run and one genuine terminal recheck over the same
        # selected publication, with no additional policy capture
        # after the accepted handoff.
        assert admission_calls == []
        assert (counts["read_selection"]
                == c_handoff["read_selection"] + d_rs + 1)
        assert counts["capture"] == c_handoff["capture"] + d_cap
        assert counts["admit"] == c_handoff["admit"] + d_ad
        assert counts["match"] == c_handoff["match"] + d_mt
        assert address_owner.remaining == 2
        assert envelope.operation.admission._invalid is False
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


@pytest.mark.parametrize("case", [
    "foreign-status", "missing-citations", "extra-field",
    "nonempty-citations", "truncated",
])
def test_followup_disclosure_shape_violations_refuse(
        retained_proof_world, tmp_path, monkeypatch, server,  # noqa: F811
        case):
    # The bounded disclosure shape violations: a foreign or
    # incomplete disclosure, an extra field or nonempty citations
    # each keeps the existing finite refusal with no terminal
    # recheck and no address or partial bytes released, the full
    # disclosure shape established only through the fixed trusted
    # instructions and strict decoding.
    text = {
        "foreign-status": json.dumps(
            {"status": "clarification-unknown", "citations": []},
            separators=(",", ":")),
        "missing-citations": json.dumps(
            {"status": "clarification-required"},
            separators=(",", ":")),
        "extra-field": json.dumps(
            {"status": "clarification-required", "citations": [],
             "note": "synthetic"},
            separators=(",", ":")),
        "nonempty-citations": json.dumps(
            {"status": "clarification-required", "citations": ["E1"]},
            separators=(",", ":")),
        "truncated": CLARIFICATION_JSON[:-1],
    }[case]
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _generator(
        server, text, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p21-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p21-b", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(2)
    try:
        # The malformed or incomplete disclosure refuses at the
        # owner with the fixed result outcome, before any candidate
        # is projected.
        with pytest.raises(pao.OnlineAnswerOwnerError):
            _run_owner(fx, d, admission, generator=generator,
                       grants=stable, composition=composition,
                       plan=plan,
                       annotation_owner=annotation_owner)
        c_owner = dict(counts)
        assert srv.count(RESPONSES_PATH) == 1
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        t1 = time.monotonic()
        end_route = t1 + 30.0
        envelope = _route_admission(_answer_doc(), reader, end_route)
        c_handoff = dict(counts)
        # The bounded witness that no raw admission occurs inside
        # the already admitted call.
        admission_calls = []
        real_admit = pra._admit_online_route_request_fixed_end

        def counting_admit(*args, **kwargs):
            admission_calls.append(1)
            return real_admit(*args, **kwargs)

        monkeypatch.setattr(
            pra, "_admit_online_route_request_fixed_end",
            counting_admit)
        wire = _run_route_admitted(
            fx, d, envelope=envelope, end=end_route,
            generator=generator, grants=stable,
            composition=composition_b, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        # The existing safe generic route failure, without
        # inferring a more specific cause.
        assert type(wire) is prw.RouteRefusalWire
        assert wire == prw.RouteRefusalWire(
            500, "route-internal", "internal route failure",
            REQUEST_ID, None)
        # The already admitted call ran its own owned answer the
        # same policy work as the direct owner run, with no
        # terminal recheck, no address and no partial bytes
        # released.
        assert admission_calls == []
        assert counts["read_selection"] == (
            c_handoff["read_selection"] + d_rs)
        assert counts["capture"] == c_handoff["capture"] + d_cap
        assert counts["admit"] == c_handoff["admit"] + d_ad
        assert counts["match"] == c_handoff["match"] + d_mt
        assert address_owner.remaining == 2
        assert srv.count(RESPONSES_PATH) == 2
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


def test_followup_no_history_keeps_ordinary_contract(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The ordinary request with no admitted history: the
    # clarification disclosure cannot change the existing ordinary
    # response contract - the strict decoding refuses the follow-up
    # shape on the history-less request with the existing generic
    # route failure over the original trusted instruction bytes,
    # while the ordinary insufficient disclosure keeps its existing
    # complete no-answer result.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(history=()), reader, end)
    assert admission.request.history == ()
    transport, client, composition = _fresh_rerank(
        tmp_path, "p22-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p22-b", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(2)
    try:
        # The clarification disclosure on the history-less ordinary
        # request: the existing generic route failure, with the
        # gateway observing the original trusted instruction bytes.
        srv_c, generator_c, _calls_c, _gcounts_c = _generator(
            server, CLARIFICATION_JSON, RENDER_CAPACITY)
        t1 = time.monotonic()
        end_route = t1 + 30.0
        envelope_c = _route_admission(_answer_doc(history=()),
                                      reader, end_route)
        wire = _run_route_admitted(
            fx, d, envelope=envelope_c, end=end_route,
            generator=generator_c, grants=stable,
            composition=composition, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        assert type(wire) is prw.RouteRefusalWire
        assert wire == prw.RouteRefusalWire(
            500, "route-internal", "internal route failure",
            REQUEST_ID, None)
        assert srv_c.count(RESPONSES_PATH) == 1
        # The observed gateway body carries the original trusted
        # instruction bytes, including the original insufficient
        # fallback text.
        document = json.loads(srv_c.requests[-1].body)
        assert document["instructions"] == pegen.EVIDENCE_INSTRUCTIONS
        assert ORIGINAL_INSUFFICIENT_FALLBACK in document["instructions"]
        # The ordinary insufficient disclosure on the same
        # history-less request keeps the existing complete
        # no-answer result.
        srv_i, generator_i, _calls_i, _gcounts_i = _generator(
            server, INSUFFICIENT_JSON, RENDER_CAPACITY)
        t2 = time.monotonic()
        end_route_i = t2 + 30.0
        envelope_i = _route_admission(_answer_doc(history=()),
                                      reader, end_route_i)
        result = _run_route_admitted(
            fx, d, envelope=envelope_i, end=end_route_i,
            generator=generator_i, grants=stable,
            composition=composition_b, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        assert type(result) is par.OnlineAnswerRouteResult
        assert result.request_id == REQUEST_ID
        assert result.status == par.STATUS_SUCCESS
        expected = ar.InsufficientResultCandidate(
            ar.KIND_INSUFFICIENT, REQUEST_ID, fx["final"],
            "insufficient-evidence")
        assert result.payload == _expected_insufficient_bytes(expected)
        assert address_owner.remaining == 2
        assert srv_i.count(RESPONSES_PATH) == 1
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


def test_followup_stale_request_identity_refuses_before_expensive_work(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The bounded synthetic foreign request identity of the already
    # admitted route fails before any expensive work, with no raw
    # admission, no policy work, no model work and the registry
    # untouched.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _generator(
        server, CLARIFICATION_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p23-a", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(2)
    # The bounded witness that no raw admission occurs inside the
    # already admitted call.
    admission_calls = []
    real_admit = pra._admit_online_route_request_fixed_end

    def counting_admit(*args, **kwargs):
        admission_calls.append(1)
        return real_admit(*args, **kwargs)

    monkeypatch.setattr(pra, "_admit_online_route_request_fixed_end",
                        counting_admit)
    try:
        # The bounded synthetic foreign request identity.
        bound = replace(admission, request_id="other-request-identity")
        out = _run_route_admitted(
            fx, d, envelope=bound, end=end,
            generator=generator, grants=stable,
            composition=composition, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        assert out == prw.RouteRefusalWire(
            500, "route-internal", "internal route failure",
            REQUEST_ID, None)
        assert admission_calls == []
        assert counts == c_admit
        assert srv.count(RESPONSES_PATH) == 0
        assert address_owner.remaining == 2
    finally:
        client.close()
        transport.close()


def test_followup_policy_change_after_staging_refuses_generically(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The bounded late control: the policy withdrawal after the real
    # codec first returned the complete clarification bytes - the
    # observed changed terminal selection refuses through the
    # guarded entry's genuine terminal recheck, with nothing
    # published and no address.
    stage_state = {"staged": None}
    state = {"fired": False}
    changed_payload_box = {"payload": None}

    def withdrawal_hook():
        if stage_state["staged"] is None or state["fired"]:
            return
        # The real codec first returned complete bytes: the complete
        # clarification document is staged before this terminal read.
        staged = stage_state["staged"]
        assert type(staged) is paw.AnswerWireStaged
        document = json.loads(staged.payload)
        assert document["request_id"] == REQUEST_ID
        assert document["status"] == paw.STATUS_CLARIFICATION
        assert document["answer"] is None
        assert document["citations"] == []
        assert document["limitations"] == [ar.CLARIFICATION_LIMITATION]
        state["fired"] = True
        _publish_selection(changed_payload_box["root"], 2,
                           changed_payload_box["payload"])

    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch,
        read_hook=withdrawal_hook)
    # The changed selected publication: the same admitted principal
    # with one exact admitted membership pair withdrawn, a different
    # wire digest.
    first = entries[0]
    withdraw_document = p.admit_record(
        "Scope", first.scope_bytes).document_id
    withdraw = (withdraw_document,
                (first.revision_id, first.source_scope_sha256))
    changed_documents = _policy_documents(entries, withdraw=withdraw)
    changed_payload = encode_policy([ANSWER_PRINCIPAL], changed_documents)
    assert changed_payload != payload
    changed_payload_box.update(root=root, payload=changed_payload)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _generator(
        server, CLARIFICATION_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p25-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p25-b", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(2)
    try:
        handoff = _run_owner(fx, d, admission, generator=generator,
                             grants=stable, composition=composition,
                             plan=plan,
                             annotation_owner=annotation_owner)
        assert type(handoff) is ar.InsufficientResultCandidate
        assert handoff.reason == ar.CLARIFICATION_LIMITATION
        assert srv.count(RESPONSES_PATH) == 1
        c_owner = dict(counts)
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        # The route's own original absolute end, independent of the
        # direct owner run's original end.
        t1 = time.monotonic()
        end_route = t1 + 30.0
        envelope = _route_admission(_answer_doc(), reader, end_route)
        c_handoff = dict(counts)
        with monkeypatch.context() as cm:
            _arm_staging(cm, stage_state)
            wire = _run_route_admitted(
                fx, d, envelope=envelope, end=end_route,
                generator=generator, grants=stable,
                composition=composition_b, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner)
        # The existing safe generic route failure, without
        # inferring a more specific cause.
        assert type(wire) is prw.RouteRefusalWire
        assert wire == prw.RouteRefusalWire(
            500, "route-internal", "internal route failure",
            REQUEST_ID, None)
        # The withdrawal was observed by the guarded entry's genuine
        # terminal current-policy recheck, after the complete staged
        # clarification bytes.
        assert state["fired"]
        staged = stage_state["staged"]
        document = json.loads(staged.payload)
        assert document["request_id"] == REQUEST_ID
        assert document["status"] == paw.STATUS_CLARIFICATION
        # The route's own owned answer ran the same policy work as
        # the direct owner run, and the guarded entry's genuine
        # terminal recheck observed the withdrawal with one
        # selection read and no capture, decode or match.
        assert counts["read_selection"] == (
            c_handoff["read_selection"] + d_rs + 1)
        assert counts["capture"] == c_handoff["capture"] + d_cap
        assert counts["admit"] == c_handoff["admit"] + d_ad
        assert counts["match"] == c_handoff["match"] + d_mt
        assert address_owner.remaining == 2
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


def test_followup_final_clock_cut_refuses_with_504(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The bounded late control: the expiry at the final transaction
    # boundary of the distinct clarification result - the real
    # codec first returns the complete bytes, the terminal top check
    # observes the original clock, and the remaining sample crosses
    # after the observation, so the definite deadline cause keeps
    # 504 without the terminal read and nothing is published.
    stage_state = {"staged": None}
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _generator(
        server, CLARIFICATION_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p26-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p26-b", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(2)
    try:
        handoff = _run_owner(fx, d, admission, generator=generator,
                             grants=stable, composition=composition,
                             plan=plan,
                             annotation_owner=annotation_owner)
        assert type(handoff) is ar.InsufficientResultCandidate
        assert handoff.reason == ar.CLARIFICATION_LIMITATION
        assert srv.count(RESPONSES_PATH) == 1
        c_owner = dict(counts)
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        # The route's own original absolute end, with the remaining
        # sample crossing after the terminal top check, at the final
        # boundary.
        t1 = time.monotonic()
        end_route = t1 + 30.0
        envelope = _route_admission(_answer_doc(), reader, end_route)
        c_handoff = dict(counts)
        real_stage = paw.stage_answer_response_wire

        def staged_crossing(*args, **kwargs):
            result = real_stage(*args, **kwargs)
            stage_state["staged"] = result
            # The terminal reads after the complete staging: the top
            # check observes the original clock, then the remaining
            # sample crosses the original end.
            cm.setattr(
                time, "monotonic",
                _seq_clock([t1, end_route + 1.0]))
            return result

        with monkeypatch.context() as cm:
            monkeypatch.setattr(
                paw, "stage_answer_response_wire", staged_crossing)
            wire = _run_route_admitted(
                fx, d, envelope=envelope, end=end_route,
                generator=generator, grants=stable,
                composition=composition_b, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner)
        # The definite observed expiry keeps the existing 504,
        # without the terminal read.
        assert type(wire) is prw.RouteRefusalWire
        assert wire == prw.RouteRefusalWire(
            504, "deadline-exceeded", "deadline exceeded",
            REQUEST_ID, None)
        # The real codec first returned the complete clarification
        # bytes.
        staged = stage_state["staged"]
        assert type(staged) is paw.AnswerWireStaged
        document = json.loads(staged.payload)
        assert document["request_id"] == REQUEST_ID
        assert document["status"] == paw.STATUS_CLARIFICATION
        # The route's own owned answer ran the same policy work as
        # the direct owner run, with no terminal read.
        assert counts["read_selection"] == (
            c_handoff["read_selection"] + d_rs)
        assert counts["capture"] == c_handoff["capture"] + d_cap
        assert counts["admit"] == c_handoff["admit"] + d_ad
        assert counts["match"] == c_handoff["match"] + d_mt
        assert address_owner.remaining == 2
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


@pytest.mark.parametrize("case", [
    "unexpected-field", "changed-snapshot", "insufficient-bytes",
    "clarification-bytes", "synthetic-limitation",
    "repeated-field-clarification", "repeated-field-insufficient",
])
def test_followup_staged_output_faults_withhold_release(
        retained_proof_world, tmp_path, monkeypatch, server,  # noqa: F811
        case):
    # The negative staged-output witnesses: an unexpected field, a
    # changed snapshot, a crossed status against the candidate's own
    # distinct no-answer status or a synthetic non-authoritative
    # limitation each withholds release before any usable response,
    # and a repeated document field over the clarification and the
    # ordinary insufficient staging each withholds release before
    # any usable response, with the complete fixed no-answer
    # document values - exactly one occurrence of each field -
    # validated at the terminal cut and the existing insufficient
    # result contract preserved.
    updates = {
        "unexpected-field": {"model_note": "synthetic"},
        "changed-snapshot": {"snapshot_id": "sha256:" + "e" * 64},
        "insufficient-bytes": {
            "status": paw.STATUS_CLARIFICATION,
            "limitations": [ar.CLARIFICATION_LIMITATION],
        },
        "clarification-bytes": {
            "status": paw.STATUS_INSUFFICIENT,
            "limitations": ["insufficient-evidence"],
        },
        "synthetic-limitation": {
            "limitations": ["synthetic non-authoritative marker"],
        },
    }.get(case)
    budget = (1 if case in ("insufficient-bytes",
                            "repeated-field-insufficient")
              else 10000)
    expected_status = (paw.STATUS_CLARIFICATION
                       if budget != 1 else paw.STATUS_INSUFFICIENT)
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _generator(
        server, CLARIFICATION_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p27-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p27-b", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(2)
    try:
        handoff = _run_owner(fx, d, admission, generator=generator,
                             grants=stable, composition=composition,
                             plan=plan,
                             annotation_owner=annotation_owner,
                             budget=budget)
        c_owner = dict(counts)
        assert type(handoff) is ar.InsufficientResultCandidate
        if budget == 1:
            # The pre-generation insufficient pack returns before
            # the gateway.
            assert handoff.reason == packs.INSUFF_EVIDENCE
            assert srv.count(RESPONSES_PATH) == 0
        else:
            assert handoff.reason == ar.CLARIFICATION_LIMITATION
            assert srv.count(RESPONSES_PATH) == 1
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        t1 = time.monotonic()
        end_route = t1 + 30.0
        envelope = _route_admission(_answer_doc(), reader, end_route)
        c_handoff = dict(counts)
        stage_state = {"staged": None}
        real_stage = paw.stage_answer_response_wire

        def _repeated_snapshot_payload(document):
            # The complete document with the snapshot field
            # occurring twice: the terminal cut admits exactly one
            # occurrence of each field and withholds release.
            items = list(document.items())
            index = next(i for i, (k, _v) in enumerate(items)
                         if k == "snapshot_id")
            items.insert(index + 1, items[index])
            return b"{" + b",".join(
                json.dumps(k, ensure_ascii=False).encode("ascii")
                + b":" + json.dumps(v, ensure_ascii=False,
                                    separators=(",", ":")).encode(
                    "utf-8")
                for k, v in items) + b"}"

        def staged_replaced(*args, **kwargs):
            result = real_stage(*args, **kwargs)
            document = json.loads(result.payload)
            if updates is None:
                replaced_payload = _repeated_snapshot_payload(document)
            else:
                document.update(updates)
                replaced_payload = json.dumps(
                    document, ensure_ascii=False,
                    separators=(",", ":")).encode("utf-8")
            replaced = paw.AnswerWireStaged(
                paw.KIND_STAGED, replaced_payload)
            stage_state["staged"] = replaced
            return replaced

        with monkeypatch.context() as cm:
            cm.setattr(paw, "stage_answer_response_wire",
                       staged_replaced)
            wire = _run_route_admitted(
                fx, d, envelope=envelope, end=end_route,
                generator=generator, grants=stable,
                composition=composition_b, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner,
                budget=budget)
        # The existing safe generic route failure, without
        # inferring a more specific cause.
        assert type(wire) is prw.RouteRefusalWire
        assert wire == prw.RouteRefusalWire(
            500, "route-internal", "internal route failure",
            REQUEST_ID, None)
        # The changed complete document was staged and withheld
        # before the terminal read.
        staged = stage_state["staged"]
        assert type(staged) is paw.AnswerWireStaged
        if updates is None:
            # The repeated snapshot field is present in the
            # withheld staged bytes.
            assert staged.payload.count(b'"snapshot_id"') == 2
        document = json.loads(staged.payload)
        assert document["status"] == (updates or {}).get(
            "status", expected_status)
        # No usable result, no terminal recheck and no address.
        assert counts["read_selection"] == (
            c_handoff["read_selection"] + d_rs)
        assert counts["capture"] == c_handoff["capture"] + d_cap
        assert counts["admit"] == c_handoff["admit"] + d_ad
        assert counts["match"] == c_handoff["match"] + d_mt
        assert address_owner.remaining == 2
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


def test_followup_changed_snapshot_at_entry_refuses_before_policy_work(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The bounded synthetic foreign expected snapshot of the already
    # admitted route fails before the first genuine policy recheck,
    # with no raw admission, no policy work, no model work and the
    # registry untouched.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _generator(
        server, CLARIFICATION_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p28-a", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(2)
    # The bounded witness that no raw admission occurs inside the
    # already admitted call.
    admission_calls = []
    real_admit = pra._admit_online_route_request_fixed_end

    def counting_admit(*args, **kwargs):
        admission_calls.append(1)
        return real_admit(*args, **kwargs)

    monkeypatch.setattr(pra, "_admit_online_route_request_fixed_end",
                        counting_admit)
    try:
        out = _run_route_admitted_snapshot(
            fx, d, envelope=admission, end=end,
            expected_snapshot_id="sha256:" + "0" * 64,
            generator=generator, grants=stable,
            composition=composition, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        assert out == prw.RouteRefusalWire(
            500, "route-internal", "internal route failure",
            REQUEST_ID, None)
        assert admission_calls == []
        assert counts == c_admit
        assert srv.count(RESPONSES_PATH) == 0
        assert address_owner.remaining == 2
    finally:
        client.close()
        transport.close()


def test_followup_answered_companion_releases_complete_batch(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The synthetic fixtures preserve exact answered handling: the
    # genuine admitted synthetic answer over the existing controlled
    # worker fixture, the exact response bytes proven byte-identical
    # against the independent re-derivation, and the complete
    # server-assigned address batch over the nominal guarded registry
    # entry, with zero raw admission inside the already admitted
    # call and no additional policy capture after the accepted
    # handoff.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    _controlled_answer_timing(monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _generator(
        server, ANSWERED_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p29-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p29-b", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(4)
    try:
        # The genuine admitted synthetic answer over the existing
        # controlled worker fixture, checked before any
        # registration.
        handoff = _run_owner(fx, d, admission, generator=generator,
                             grants=stable, composition=composition,
                             plan=plan,
                             annotation_owner=annotation_owner)
        c_owner = dict(counts)
        assert type(handoff) is pao.AnswerOwnerHandoff
        candidate = handoff.candidate
        assert type(candidate) is ar.AnswerResultCandidate
        assert candidate.request_id == REQUEST_ID
        assert candidate.snapshot_id == fx["final"]
        assert candidate.answer == "synthetic answer"
        assert len(candidate.citations) == 1
        assert srv.count(RESPONSES_PATH) == 1
        # The previously registered exact address, through the
        # established ordinary registration, and a genuine
        # unrelated address on the same held original block.
        seeded = osa.register_answer_citations(
            address_owner, handoff.answer.answer, handoff.pack,
            REQUEST_ID,
            tuple(c.short_id for c in candidate.citations))
        assert type(seeded) is osa.SourceAddressRegistration
        sel = _released_selector(handoff)
        span = cr.span_id(sel)
        stored_exact = osa.read_source_address(
            address_owner, sel.revision_id, span)
        assert type(stored_exact) is osa.SourceAddressBinding
        assert stored_exact is seeded.bindings[0]
        span_u, binding_u = _unrelated_binding(handoff, d, fx)
        address_owner._entries[(sel.revision_id, span_u)] = binding_u
        assert address_owner.remaining == 2
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        # The accepted handoff's envelope: the actual
        # factory-produced answer admission under the route's own
        # original absolute end.
        t1 = time.monotonic()
        end_route = t1 + 30.0
        envelope = _route_admission(_answer_doc(), reader, end_route)
        c_handoff = dict(counts)
        # The bounded witness that no raw admission occurs inside
        # the already admitted call.
        admission_calls = []
        real_admit = pra._admit_online_route_request_fixed_end

        def counting_admit(*args, **kwargs):
            admission_calls.append(1)
            return real_admit(*args, **kwargs)

        monkeypatch.setattr(
            pra, "_admit_online_route_request_fixed_end",
            counting_admit)
        # The already-admitted route over the exact
        # factory-produced answer envelope and its own original
        # absolute end.
        result = _run_route_admitted(
            fx, d, envelope=envelope, end=end_route,
            generator=generator, grants=stable,
            composition=composition_b, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        assert type(result) is par.OnlineAnswerRouteResult
        assert result.request_id == REQUEST_ID
        assert result.status == par.STATUS_SUCCESS
        # The exact response bytes, proven byte-identical against
        # the independent re-derivation through the reviewed owner
        # and wire.
        assert result.payload == _expected_answered_bytes(candidate)
        assert 1 <= len(result.payload) <= BYTE_CEILING
        # Zero raw admission inside the already admitted call.
        assert admission_calls == []
        # The complete server-assigned address batch: the exact
        # previously registered address and the unrelated address
        # retain their values byte for byte.
        assert (osa.read_source_address(
            address_owner, sel.revision_id, span) is stored_exact)
        assert (osa.read_source_address(
            address_owner, sel.revision_id, span_u) is binding_u)
        assert address_owner.remaining == 2
        # No additional policy capture after the accepted handoff:
        # the already admitted route ran its own owned answer the
        # same policy work as the direct owner run and exactly one
        # genuine terminal current-policy recheck over the same
        # selected publication, with no capture, decode or match.
        assert (counts["read_selection"]
                == c_handoff["read_selection"] + d_rs + 1)
        assert counts["capture"] == c_handoff["capture"] + d_cap
        assert counts["admit"] == c_handoff["admit"] + d_ad
        assert counts["match"] == c_handoff["match"] + d_mt
        assert envelope.operation.admission._invalid is False
        assert srv.count(RESPONSES_PATH) == 2
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


def test_followup_pre_generation_insufficient_stays_before_gateway(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The pre-generation insufficient pack continues to return
    # before the gateway: the bounded budget under the admitted
    # source count fabricates no answer and starts no generation, so
    # the clarification disclosure text is never supplied and the
    # existing complete no-answer result is released with no new
    # addresses.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _generator(
        server, CLARIFICATION_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p30-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p30-b", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(2)
    try:
        # The held snapshot has evidence, but the bounded budget is
        # under the admitted source count, so no answer is
        # fabricated and no generation starts.
        handoff = _run_owner(fx, d, admission, generator=generator,
                             grants=stable, composition=composition,
                             plan=plan,
                             annotation_owner=annotation_owner,
                             budget=1)
        c_owner = dict(counts)
        assert type(handoff) is ar.InsufficientResultCandidate
        assert handoff.request_id == REQUEST_ID
        assert handoff.snapshot_id == fx["final"]
        assert handoff.reason == packs.INSUFF_EVIDENCE
        assert srv.count(RESPONSES_PATH) == 0
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        # The accepted handoff's envelope: the actual
        # factory-produced answer admission under the route's own
        # original absolute end.
        t1 = time.monotonic()
        end_route = t1 + 30.0
        envelope = _route_admission(_answer_doc(), reader, end_route)
        c_handoff = dict(counts)
        # The bounded witness that no raw admission occurs inside
        # the already admitted call.
        admission_calls = []
        real_admit = pra._admit_online_route_request_fixed_end

        def counting_admit(*args, **kwargs):
            admission_calls.append(1)
            return real_admit(*args, **kwargs)

        monkeypatch.setattr(
            pra, "_admit_online_route_request_fixed_end",
            counting_admit)
        # The already-admitted route over the exact
        # factory-produced answer envelope and its own original
        # absolute end.
        result = _run_route_admitted(
            fx, d, envelope=envelope, end=end_route,
            generator=generator, grants=stable,
            composition=composition_b, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner, budget=1)
        assert type(result) is par.OnlineAnswerRouteResult
        assert result.request_id == REQUEST_ID
        assert result.status == par.STATUS_SUCCESS
        expected = ar.InsufficientResultCandidate(
            ar.KIND_INSUFFICIENT, REQUEST_ID, fx["final"],
            packs.INSUFF_EVIDENCE)
        assert result.payload == _expected_insufficient_bytes(expected)
        # Zero raw admission inside the already admitted call, no
        # new address and the same original policy and cutoff at
        # the release decision, with no generation started over the
        # route's own run either.
        assert admission_calls == []
        assert (counts["read_selection"]
                == c_handoff["read_selection"] + d_rs + 1)
        assert counts["capture"] == c_handoff["capture"] + d_cap
        assert counts["admit"] == c_handoff["admit"] + d_ad
        assert counts["match"] == c_handoff["match"] + d_mt
        assert address_owner.remaining == 2
        assert srv.count(RESPONSES_PATH) == 0
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()
