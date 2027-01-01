"""Bounded trusted answer request route composition witnesses
(objective 014, PAR-014-ANSWER-ROUTE-GUARDED-RELEASE-A).

One private bounded composition
(``private_online_answer_route.
_execute_admitted_online_answer_route``) of the existing typed
body/operation admission
(``private_online_route_admission.
_admit_online_route_request_fixed_end``) and the normal owned answer
(``private_online_answer_owner.
_execute_admitted_online_answer_owner``): the trusted server
supplies the bounded request ID, the exact original absolute end,
the allowed body and result limits, the existing ready serving
resources, the explicitly constructed bounded source address
registry owner and the trusted response byte ceiling, and the route
stages the complete verified response bytes through the existing
strict answer wire
(``private_online_answer_wire.
stage_answer_response_wire``) under the trusted positive transport
byte ceiling, validates the content-free route result before any
receipt or new address is externally observable, confirms the same
live request and policy binding after real staging, and commits the
exact ordered associations encoded in the staged response through
the nominal guarded registry entry
(``private_online_source_address.
register_answer_citations_guarded_at_end``) with its final genuine
authority observation after complete staging while all prospective
new entries stay hidden from readers by the existing registry lock;
for the distinct insufficient result, the complete distinct staged
wire shape is released with no new addresses under the same original
policy and cutoff at the release decision, and every ordinary
failure is projected through the already established shared refusal
mapper: the existing attributable route refusals keep their exact
causes and fixed wire rows, the definite observed expiry keeps the
existing 504, the established typed provider failure keeps its
fixed 502, and an ambiguous policy, owner, staging or registry
refusal uses the existing safe generic route failure without
inferring an authentication, scope or backend cause.  The focused
witnesses reuse the reusable retained proof world and the existing
controlled loopback worker fixture under the genuine answer route
principal: the answered success with the exact response bytes proven
byte-identical against the independent re-derivation and the
complete server-assigned address batch, with the previously
registered exact and unrelated addresses retaining their values;
the two bounded late controls observing the real codec first
returning complete bytes - the policy withdrawal after that staging
and the expiry at the final transaction boundary; the registry write
fault and the non-Exception cancellation, each with the entire new
batch absent and the prior addresses intact; the bounded competing
reader's inability to observe a partial batch; and the distinct
insufficient and ordinary failure outcomes with zero new addresses
and the previously verified finite refusal mappings.  The already admitted factory envelope variant
verifies the matching trusted request identity and the exact original
end before any expensive work over the same retained world: the actual
factory-produced answer admission feeds the already admitted call, which
witnesses zero raw admission inside the call and no additional policy
capture after the accepted handoff, the exact response bytes proven
byte-identical against the independent re-derivation through the
reviewed owner and wire with the complete server-assigned address batch,
the distinct insufficient staged shape with no new addresses, the fixed
provider failure mapping, the changed live nominal binding after the
real codec's staged bytes and the changed live operation record after
the final terminal observation each refusing with the existing safe
generic route failure before any usable return with the original
record not latched, and the wrong or incomplete nominal bindings
(the search route, the mismatched request identity or original end, the
drifted recorded policy end and the missing nominal request or
operation) plus the definite observed expiry and the malformed end each
keeping the existing safe fixed refusal, the existing 504 or the
established generic 500 row without model work.
All synthetic
and offline: the owned loopback session over the controlled
synthetic worker and the cached synthetic fixtures are the only
execution.  Bounded pytest in owned scratch: wall 120 s, CPU 60 s,
address space 1 GiB, one thread.  Baseline NOT_RUN.  DHA NONE.
"""
from contextlib import ExitStack, contextmanager
from dataclasses import replace
import errno
import hashlib
import json
import os
import socket
import threading
import time
from itertools import cycle
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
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
from test_gateway_rendered_budget_witness import (  # noqa: E402
    completed_json,
    message_item,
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
    private_evidence_generation as generation,
    raw_snapshot_query as query,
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


def _controlled_answer_timing(monkeypatch, *,
                              query_samples=(100, 100, 12_999_999),
                              generation_samples=(100, 124_000_099)):
    # The producers sample their normal boundaries. The test clock
    # leaves the original deadline clock in use.
    monkeypatch.setattr(query, "time", SimpleNamespace(
        monotonic=time.monotonic, monotonic_ns=cycle(query_samples).__next__,
    ))
    monkeypatch.setattr(generation, "monotonic_ns", cycle(generation_samples).__next__)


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
        tmp_path, monkeypatch, "policy-answer", ANSWER_PRINCIPAL,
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
    _controlled_answer_timing(monkeypatch)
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


def _failed_server(server):
    # One owned loopback that returns a definite provider-failed
    # completion, exercising the guarded consumer's typed failure.
    def scenario(h, r):
        if r.path == RESPONSES_PATH:
            h._send_json(
                200, completed_json(
                    [message_item("m0", "synthetic failure")],
                    usage={"input_tokens": 5, "output_tokens": 1},
                    status="failed"))
        else:
            h._send_json(404, {"error": {"message": "no such path"}})

    srv = server(scenario)
    config = make_config(srv.url)
    fp = gateway_backend_fingerprint(config.route)
    observe, calls, counts = make_observe(RENDER_CAPACITY, fp)
    generator = _guarded_generator(config, observe=observe,
                                   capacity=RENDER_CAPACITY)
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


def _run_route(fx, d, reader, *, end, generator, grants, composition,
               plan, annotation_owner, address_owner, count=1,
               budget=10000, doc=None, raw=None, body_ceiling=None,
               encoder=None):
    # One trusted answer request route over the fixture serving
    # world; the fixture values supply the stores, root and encoder,
    # and the trusted supplied bytes the admission's exact admitted
    # reader expects.
    if doc is None:
        doc = _answer_doc()
    if raw is None:
        raw = json.dumps(doc).encode("utf-8")
    if body_ceiling is None:
        body_ceiling = len(raw)
    if encoder is None:
        encoder = fx["encoder"]
    return par._execute_admitted_online_answer_route(
        raw, REQUEST_ID,
        route=rob.OnlineRoute.ANSWER,
        end=end,
        reader=reader,
        supplied_bytes=SUPPLIED,
        body_ceiling_bytes=body_ceiling,
        max_result_count=MAX_RESULT_COUNT,
        supported_retrieval_modes=MODES,
        supported_response_languages=LANGUAGES,
        originals=d["store"],
        derived=d["derived"],
        store_root=str(fx["root"]),
        encoder=encoder,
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


def _run_route_admitted(fx, d, *, envelope, end, generator, grants,
                        composition, plan, annotation_owner,
                        address_owner, count=1, budget=10000,
                        store_pair=None, store_custody=None):
    # One trusted answer request route over the fixture serving
    # world, already admitted at the factory: the fixture values
    # supply the stores, root and encoder, and the trusted server
    # request identity and the exact original end are the admitted
    # envelope pair.
    owned = store_pair is not None or store_custody is not None
    return par._execute_admitted_online_answer_route_admitted(
        envelope, REQUEST_ID,
        end=end,
        originals=None if owned else d["store"],
        derived=None if owned else d["derived"],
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
        store_pair=store_pair,
        store_custody=store_custody,
        original_root=str(d["store_root"]) if owned else None,
        derived_root=str(d["derived_root"]) if owned else None,
    )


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


def _expected_timing_document(candidate):
    query_timing = candidate.query_timing
    generation_timing = candidate.generation_timing
    intervals = {
        "retrieval": None if query_timing is None else query_timing.retrieval_ns,
        "reranking": None if query_timing is None else query_timing.reranking_ns,
        "generation": None if generation_timing is None else generation_timing.generation_ns,
    }
    return {
        name: None if elapsed is None else divmod(elapsed, 1_000_000)[0]
        for name, elapsed in intervals.items()
    }


def _expected_answered_bytes(candidate, input_tokens=5, output_tokens=1):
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
        "usage": {
            "source": "gateway" if (input_tokens, output_tokens) != (None, None) else None,
            "input_tokens": input_tokens, "output_tokens": output_tokens,
        },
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


class _faulty_entries(dict):
    # A bounded write fault over a copy of the owner's entry mapping:
    # the prior entries are preserved while the exact candidate key
    # faults on its store, so the bounded write fault is observable
    # and the rollback is measurable.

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


def test_route_answered_releases_bytes_and_complete_batch(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The answered success: the genuine admitted synthetic answer
    # over the existing controlled worker fixture, the exact
    # response bytes proven byte-identical against the independent
    # re-derivation, and the complete server-assigned address batch
    # over the nominal guarded registry entry, with the previously
    # registered exact and unrelated addresses retaining their
    # values.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    # The checked route body: the exact original request fields
    # bound to the factory envelope.
    assert type(admission) is pra.OnlineRouteAdmission
    assert admission.route is rob.OnlineRoute.ANSWER
    assert admission.request_id == REQUEST_ID
    assert admission.end == end
    assert admission.operation.required_operations == ANSWER_OPERATIONS
    request = admission.request
    assert request.question == DOC
    assert request.limit == 5
    assert request.retrieval_mode == "contextual_hybrid_reranked"
    assert request.response_language == "sl"
    assert request.history == (
        ("user", "Kako podaljšam rezervacijo?"),
        ("assistant", "V meniju Nastavitve."),
    )
    record = admission.operation.admission
    assert record.principal_id == "arr-answer"
    assert record._invalid is False
    assert record._end == end
    srv, generator, _calls, _gcounts = _generator(
        server, ANSWERED_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p1-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p1-b", definition, runtime)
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
        assert candidate.kind == ar.KIND_ANSWERED
        assert candidate.request_id == REQUEST_ID
        assert candidate.snapshot_id == fx["final"]
        assert candidate.answer == "synthetic answer"
        assert candidate.stage_kind == ordering.KIND_RERANKED
        assert candidate.degradation_reason is None
        assert len(candidate.citations) == 1
        cit = candidate.citations[0]
        assert cit.short_id == "E1"
        # The exact original row: the admitted retained row's exact
        # native span, verified against the fixture's independent
        # neighbor-byte oracle.
        rev = d["rev_b"].revision_id
        assert cit.revision_id == rev
        assert cit.document_id == "x"
        assert cit.block_id == d["alpha_block"].block_id
        assert cit.start == d["alpha_start"]
        assert cit.end == d["alpha_start"] + 32
        assert (d["alpha_block"].text[cit.start:cit.end].encode("utf-8")
                == fx["oracle"]["neighbor_bytes"][:32])
        assert cit.source_path.startswith(
            f"/v1/sources/{rev}/spans/")
        assert len(cit.source_path.rsplit("/", 1)[-1]) == 64
        assert srv.count(RESPONSES_PATH) == 1
        # The previously registered exact address, through the
        # established ordinary registration, and a genuine unrelated
        # address on the same held original block.
        seeded = osa.register_answer_citations(
            address_owner, handoff.answer.answer, handoff.pack,
            REQUEST_ID,
            tuple(c.short_id for c in candidate.citations))
        assert type(seeded) is osa.SourceAddressRegistration
        sel = _released_selector(handoff)
        span = cr.span_id(sel)
        stored_exact = osa.read_source_address(address_owner, rev, span)
        assert type(stored_exact) is osa.SourceAddressBinding
        assert stored_exact is seeded.bindings[0]
        span_u, binding_u = _unrelated_binding(handoff, d, fx)
        address_owner._entries[(sel.revision_id, span_u)] = binding_u
        assert address_owner.remaining == 2
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        # The route's own original absolute end: a fresh trusted
        # cutoff for the route's factory admission and every route
        # phase, independent of the direct owner run's original end.
        t1 = time.monotonic()
        end_route = t1 + 30.0
        # The route over the exact factory-produced admission and
        # its own original absolute end.
        result = _run_route(
            fx, d, reader, end=end_route, generator=generator,
            grants=stable, composition=composition_b, plan=plan,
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
        # The complete server-assigned address batch: the exact
        # previously registered address and the unrelated address
        # retain their values byte for byte.
        assert (osa.read_source_address(address_owner, rev, span)
                is stored_exact)
        assert (osa.read_source_address(address_owner, sel.revision_id,
                                        span_u)
                is binding_u)
        assert address_owner.remaining == 2
        # The route's own factory admission ran exactly one full
        # admission and its own owned answer the same policy work as
        # the direct owner run, and the route's guarded entry ran
        # exactly one genuine terminal current-policy recheck over
        # the same selected publication, with no capture, decode or
        # match.
        assert counts["read_selection"] == c_owner["read_selection"] + d_rs + 2
        assert counts["capture"] == c_owner["capture"] + d_cap + 1
        assert counts["admit"] == c_owner["admit"] + d_ad + 1
        assert counts["match"] == c_owner["match"] + d_mt + 1
        assert record._invalid is False
        # The route's own real codec exchange completed over the
        # owned loopback.
        assert srv.count(RESPONSES_PATH) == 2
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


def test_route_result_construction_fault_refuses_before_publication(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The scoped construction fault: the genuine admitted synthetic
    # answer stages the complete verified response bytes, and the
    # bounded fault observed by the private result constructor
    # refuses the route with the existing safe generic failure
    # before the nominal guarded registry entry, with the complete
    # new batch absent, the prior address intact and no slot taken.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    # The checked route body: the exact original request fields
    # bound to the factory envelope.
    assert type(admission) is pra.OnlineRouteAdmission
    assert admission.route is rob.OnlineRoute.ANSWER
    assert admission.request_id == REQUEST_ID
    assert admission.end == end
    assert admission.operation.required_operations == ANSWER_OPERATIONS
    request = admission.request
    assert request.question == DOC
    assert request.limit == 5
    assert request.retrieval_mode == "contextual_hybrid_reranked"
    assert request.response_language == "sl"
    assert request.history == (
        ("user", "Kako podaljšam rezervacijo?"),
        ("assistant", "V meniju Nastavitve."),
    )
    record = admission.operation.admission
    assert record.principal_id == "arr-answer"
    assert record._invalid is False
    assert record._end == end
    srv, generator, _calls, _gcounts = _generator(
        server, ANSWERED_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p9-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p9-b", definition, runtime)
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
        assert candidate.kind == ar.KIND_ANSWERED
        assert candidate.request_id == REQUEST_ID
        assert candidate.snapshot_id == fx["final"]
        assert candidate.answer == "synthetic answer"
        assert candidate.stage_kind == ordering.KIND_RERANKED
        assert candidate.degradation_reason is None
        assert len(candidate.citations) == 1
        cit = candidate.citations[0]
        assert cit.short_id == "E1"
        # The exact original row: the admitted retained row's exact
        # native span, verified against the fixture's independent
        # neighbor-byte oracle.
        rev = d["rev_b"].revision_id
        assert cit.revision_id == rev
        assert cit.document_id == "x"
        assert cit.block_id == d["alpha_block"].block_id
        assert cit.start == d["alpha_start"]
        assert cit.end == d["alpha_start"] + 32
        assert (d["alpha_block"].text[cit.start:cit.end].encode("utf-8")
                == fx["oracle"]["neighbor_bytes"][:32])
        assert cit.source_path.startswith(
            f"/v1/sources/{rev}/spans/")
        assert len(cit.source_path.rsplit("/", 1)[-1]) == 64
        assert srv.count(RESPONSES_PATH) == 1
        # One unrelated prior entry. The actual route's candidate
        # is new.
        selector = _released_selector(handoff)
        span_u, binding_u = _unrelated_binding(handoff, d, fx)
        address_owner._entries[(selector.revision_id, span_u)] = binding_u
        prior_entries = dict(address_owner._entries)
        assert address_owner.remaining == 3
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        # The scoped fault: the bounded private result constructor
        # observes one ordinary fault after the complete staged
        # bytes.
        observations = []

        def observe_result_creation(**fields):
            observations.append(
                (fields["request_id"], bool(fields["payload"])))
            raise ValueError("SYN result construction fault")

        monkeypatch.setattr(
            par, "OnlineAnswerRouteResult", observe_result_creation)
        # The route's own original absolute end, independent of the
        # direct owner run's original end.
        t1 = time.monotonic()
        end_route = t1 + 30.0
        refused = _run_route(
            fx, d, reader, end=end_route, generator=generator,
            grants=stable, composition=composition_b, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        # The fault was observed exactly once, over the complete
        # staged bytes, with the trusted server request identity.
        assert observations == [(REQUEST_ID, True)]
        # The existing safe generic route failure, without
        # inferring a more specific cause.
        assert type(refused) is prw.RouteRefusalWire
        assert (refused.status, refused.code, refused.message,
                refused.field) == (
            500, "route-internal", "internal route failure", None)
        assert refused.request_id == REQUEST_ID
        # The refused route ran its own factory admission and its
        # own owned answer the same policy work as the direct owner
        # run, and stopped before the guarded entry: no terminal
        # recheck read.
        assert counts["read_selection"] == c_owner["read_selection"] + d_rs + 1
        assert counts["capture"] == c_owner["capture"] + d_cap + 1
        assert counts["admit"] == c_owner["admit"] + d_ad + 1
        assert counts["match"] == c_owner["match"] + d_mt + 1
        # Nothing published: the complete new batch is absent and
        # the prior address retains its value, with no slot taken.
        assert address_owner._entries == prior_entries
        assert address_owner.remaining == 3
        # The route's own real codec exchange completed over the
        # owned loopback.
        assert srv.count(RESPONSES_PATH) == 2
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


def test_route_staged_association_mismatch_refuses_before_publication(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The scoped actual-codec mismatch control: the genuine admitted
    # synthetic answer stages the complete verified response bytes,
    # and the observed real codec rewrite preserving the request
    # identity and the citation ID while placing a different already
    # registered synthetic source path in that citation refuses the
    # route with the existing safe generic failure before the result
    # construction and the nominal guarded registry entry, with the
    # complete new batch absent, the prior address intact and no
    # slot taken.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    # The checked route body: the exact original request fields
    # bound to the factory envelope.
    assert type(admission) is pra.OnlineRouteAdmission
    assert admission.route is rob.OnlineRoute.ANSWER
    assert admission.request_id == REQUEST_ID
    assert admission.end == end
    assert admission.operation.required_operations == ANSWER_OPERATIONS
    request = admission.request
    assert request.question == DOC
    assert request.limit == 5
    assert request.retrieval_mode == "contextual_hybrid_reranked"
    assert request.response_language == "sl"
    assert request.history == (
        ("user", "Kako podaljšam rezervacijo?"),
        ("assistant", "V meniju Nastavitve."),
    )
    record = admission.operation.admission
    assert record.principal_id == "arr-answer"
    assert record._invalid is False
    assert record._end == end
    srv, generator, _calls, _gcounts = _generator(
        server, ANSWERED_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p10-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p10-b", definition, runtime)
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
        assert candidate.kind == ar.KIND_ANSWERED
        assert candidate.request_id == REQUEST_ID
        assert candidate.snapshot_id == fx["final"]
        assert candidate.answer == "synthetic answer"
        assert candidate.stage_kind == ordering.KIND_RERANKED
        assert candidate.degradation_reason is None
        assert len(candidate.citations) == 1
        cit = candidate.citations[0]
        assert cit.short_id == "E1"
        # The exact original row: the admitted retained row's exact
        # native span, verified against the fixture's independent
        # neighbor-byte oracle.
        rev = d["rev_b"].revision_id
        assert cit.revision_id == rev
        assert cit.document_id == "x"
        assert cit.block_id == d["alpha_block"].block_id
        assert cit.start == d["alpha_start"]
        assert cit.end == d["alpha_start"] + 32
        assert (d["alpha_block"].text[cit.start:cit.end].encode("utf-8")
                == fx["oracle"]["neighbor_bytes"][:32])
        assert cit.source_path.startswith(
            f"/v1/sources/{rev}/spans/")
        assert len(cit.source_path.rsplit("/", 1)[-1]) == 64
        assert srv.count(RESPONSES_PATH) == 1
        # One unrelated prior entry: a genuine second span of the
        # same held original block, already registered under its
        # own exact binding.
        selector = _released_selector(handoff)
        span_u, binding_u = _unrelated_binding(handoff, d, fx)
        address_owner._entries[(selector.revision_id, span_u)] = binding_u
        prior_entries = dict(address_owner._entries)
        assert address_owner.remaining == 3
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        # The scoped control: the real codec stages the genuine
        # complete bytes, and the observed wrapper preserves the
        # request identity and the citation ID while placing a
        # different already registered synthetic source path in
        # that citation.
        alternate = f"/v1/sources/{selector.revision_id}/spans/{span_u}"
        assert alternate != cit.source_path
        real_stage = paw.stage_answer_response_wire
        stage_observations = []

        def observed_stage(candidate, limit):
            staged = real_stage(candidate, limit)
            assert type(staged) is paw.AnswerWireStaged
            document = json.loads(staged.payload)
            original_path = document["citations"][0]["source_path"]
            assert original_path != alternate
            stage_observations.append((original_path, alternate))
            document["citations"][0]["source_path"] = alternate
            payload = json.dumps(
                document, ensure_ascii=False,
                separators=(",", ":")).encode()
            return replace(staged, payload=payload)

        monkeypatch.setattr(paw, "stage_answer_response_wire",
                            observed_stage)
        # The route's own original absolute end, independent of the
        # direct owner run's original end.
        t1 = time.monotonic()
        end_route = t1 + 30.0
        refused = _run_route(
            fx, d, reader, end=end_route, generator=generator,
            grants=stable, composition=composition_b, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        # The real codec staged the genuine complete bytes exactly
        # once, observed by the wrapper before the rewrite.
        assert stage_observations == [(cit.source_path, alternate)]
        # The existing safe generic route failure, without
        # inferring a more specific cause.
        assert type(refused) is prw.RouteRefusalWire
        assert (refused.status, refused.code, refused.message,
                refused.field) == (
            500, "route-internal", "internal route failure", None)
        assert refused.request_id == REQUEST_ID
        # The refused route ran its own factory admission and its
        # own owned answer the same policy work as the direct owner
        # run, and stopped at the staged association binding:
        # before the result construction and the guarded entry,
        # with no terminal recheck read.
        assert counts["read_selection"] == c_owner["read_selection"] + d_rs + 1
        assert counts["capture"] == c_owner["capture"] + d_cap + 1
        assert counts["admit"] == c_owner["admit"] + d_ad + 1
        assert counts["match"] == c_owner["match"] + d_mt + 1
        # Nothing published: the complete new batch is absent and
        # the prior address retains its value, with no slot taken.
        assert address_owner._entries == prior_entries
        assert address_owner.remaining == 3
        # The route's own real codec exchange completed over the
        # owned loopback.
        assert srv.count(RESPONSES_PATH) == 2
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


@pytest.mark.parametrize(("provider_usage", "substitutions"), [
    pytest.param(
        {"input_tokens": 5, "output_tokens": 1},
        (
            ("candidate", b'"input_tokens":5', b'"input_tokens":6'),
            ("changed-input", b'"input_tokens":5', b'"input_tokens":6'),
            ("changed-output", b'"output_tokens":1', b'"output_tokens":2'),
            ("boolean-count", b'"output_tokens":1', b'"output_tokens":true'),
            ("float-count", b'"output_tokens":1', b'"output_tokens":1.0'),
            ("string-count", b'"output_tokens":1', b'"output_tokens":"1"'),
            ("source", b'"source":"gateway"', b'"source":"synthetic"'),
            ("missing-usage-field", b',"output_tokens":1', b''),
            ("extra-usage-field", b'"input_tokens":5', b'"input_tokens":5,"extra":null'),
            ("duplicate-usage-field", b'"output_tokens":1', b'"output_tokens":2,"output_tokens":1'),
            ("changed-snapshot", b'"snapshot_id":"', b'"snapshot_id":"other-'),
            ("changed-request", b'"request_id":"', b'"request_id":"other-'),
            ("timings", b'"generation":123', b'"generation":0'),
            ("timing-bool", b'"retrieval":0', b'"retrieval":false'),
            ("timing-float", b'"reranking":12', b'"reranking":12.0'),
            ("timing-string", b'"generation":123', b'"generation":"123"'),
            ("timing-null", b'"generation":123', b'"generation":null'),
            ("timing-key", b'"generation":123', b'"other":123'),
            ("timing-duplicate", b'"generation":123', b'"generation":1,"generation":123'),
            ("detached-query-timing", b'', b''),
            ("detached-generation-timing", b'', b''),
            ("invalid-original-query", b'', b''),
            ("misbound-original-generation", b'', b''),
            ("extra-document-field", b'"degraded":false', b'"degraded":false,"extra":null'),
            ("duplicate-document-field", b'"status":"answered"',
             b'"status":"insufficient_evidence","status":"answered"'),
            ("duplicate-span-field", b'"block_id":"', b'"block_id":"other","block_id":"'),
        ),
        id="pair",
    ),
    pytest.param({"input_tokens": 0}, (), id="input-zero"),
    pytest.param({"output_tokens": 31}, (), id="output-only"),
    pytest.param(None, (("absent-source", b'"source":null', b'"source":"gateway"'),),
                 id="missing"),
])
def test_route_binds_staged_usage_to_the_released_answer(
        retained_proof_world, tmp_path, monkeypatch, server,  # noqa: F811
        provider_usage, substitutions):
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     _, _, _, _) = _witness_world(retained_proof_world, tmp_path, monkeypatch)
    end = time.monotonic() + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(4)

    def scenario(handler, request):
        assert request.path == RESPONSES_PATH
        handler._send_json(200, completed_json(
            [message_item("m0", ANSWERED_JSON)], usage=provider_usage,
        ))

    srv = server(scenario)
    config = make_config(srv.url)
    observe, _, _ = make_observe(RENDER_CAPACITY, gateway_backend_fingerprint(config.route))
    generator = _guarded_generator(config, observe=observe, capacity=RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(tmp_path, "usage", definition, runtime)
    real_stage = paw.stage_answer_response_wire
    real_register = osa.register_answer_citations_guarded_at_end
    staged_values, registration_ends = [], []
    supplied = provider_usage or {}
    grants = admission.operation.admission.grants

    def owner(_admission, *args, **kwargs):
        assert _admission is admission
        if case == "candidate":
            # The stager sees a valid count detached from the genuine
            # provider observation still held by the released answer.
            usage = replace(handoff.candidate.usage, input_tokens=6)
            return replace(handoff, candidate=replace(handoff.candidate, usage=usage))
        if case == "detached-query-timing":
            timing = replace(handoff.query_timing)
            return replace(handoff, candidate=replace(handoff.candidate, query_timing=timing))
        if case == "detached-generation-timing":
            timing = replace(handoff.answer.answer.generation_timing)
            return replace(handoff, candidate=replace(handoff.candidate, generation_timing=timing))
        if case == "invalid-original-query":
            timing = replace(handoff.query_timing, retrieval_ns=False)
            return replace(handoff, query_timing=timing,
                           candidate=replace(handoff.candidate, query_timing=timing))
        if case == "misbound-original-generation":
            timing = replace(handoff.answer.answer.generation_timing, request_id="other")
            answer = replace(handoff.answer, answer=replace(handoff.answer.answer,
                                                           generation_timing=timing))
            return replace(handoff, answer=answer,
                           candidate=replace(handoff.candidate, generation_timing=timing))
        return handoff

    def stage(candidate, ceiling):
        if case in ("invalid-original-query", "misbound-original-generation"):
            # The fault-injection test returns the genuine wire so the
            # guard itself must check the supplied original observation.
            candidate = handoff.candidate
        staged = real_stage(candidate, ceiling)
        assert type(staged) is paw.AnswerWireStaged
        expected = _expected_answered_bytes(
            candidate, supplied.get("input_tokens"), supplied.get("output_tokens"),
        )
        if case == "candidate":
            expected = expected.replace(before, after)
        assert staged.payload == expected
        if before and case != "candidate":
            assert staged.payload.count(before) == 1
            staged = replace(staged, payload=staged.payload.replace(before, after, 1))
        staged_values.append(staged.payload)
        return staged

    def register(*args):
        registration_ends.append(args[-1])
        return real_register(*args)

    def release():
        return _run_route_admitted(
            fx, d, envelope=admission, end=end, generator=generator,
            grants=grants, composition=composition,
            plan=plan, annotation_owner=annotation_owner, address_owner=address_owner,
        )

    try:
        handoff = _run_owner(
            fx, d, admission, generator=generator, grants=grants, composition=composition,
            plan=plan, annotation_owner=annotation_owner,
        )
        assert handoff.query_timing is handoff.candidate.query_timing
        assert handoff.answer.answer.generation_timing is handoff.candidate.generation_timing
        assert handoff.query_timing.retrieval_ns == 0
        assert handoff.query_timing.reranking_ns == 12_999_899
        assert handoff.answer.answer.generation_timing.generation_ns == 123_999_999
        assert _expected_timing_document(handoff.candidate) == {
            "retrieval": 0, "reranking": 12, "generation": 123,
        }
        selector = _released_selector(handoff)
        prior_span, binding = _unrelated_binding(handoff, d, fx)
        prior = {(selector.revision_id, prior_span): binding}
        address_owner._entries.update(prior)
        # The release tests share the same genuine handoff and original end.
        monkeypatch.setattr(pao, "_execute_admitted_online_answer_owner", owner)
        monkeypatch.setattr(paw, "stage_answer_response_wire", stage)
        monkeypatch.setattr(osa, "register_answer_citations_guarded_at_end", register)
        for i, (case, before, after) in enumerate(substitutions, 1):
            refused = release()
            assert len(staged_values) == i, case
            assert type(refused) is prw.RouteRefusalWire, case
            assert (refused.status, refused.code, refused.request_id) == (
                500, "route-internal", REQUEST_ID,
            ), case
            assert registration_ends == [], case
            assert address_owner._entries == prior and address_owner.remaining == 3, case
        case, before, after = "genuine", b'', b''
        result = release()
    finally:
        client.close()
        transport.close()
    assert srv.count(RESPONSES_PATH) == 1
    assert len(staged_values) == len(substitutions) + 1
    assert type(result) is par.OnlineAnswerRouteResult
    assert result.payload is staged_values[-1] and result.request_id == REQUEST_ID
    assert len(registration_ends) == 1 and registration_ends[0] is end
    assert address_owner.remaining == 2
    assert osa.read_source_address(address_owner, selector.revision_id, prior_span) is binding


def test_route_withdrawn_policy_after_staging_refuses_generically(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The bounded late control: the policy withdrawal after the real
    # codec first returned complete bytes - the observed changed
    # terminal selection refuses at the join through the guarded
    # entry's genuine terminal recheck, latching the nominal bound
    # policy record, with nothing published and no slot.
    stage_state = {"staged": None}
    state = {"fired": False}
    changed_payload_box = {"payload": None}

    def withdrawal_hook():
        if stage_state["staged"] is None or state["fired"]:
            return
        # The real codec first returned complete bytes: the complete
        # answer document is staged before this terminal read.
        staged = stage_state["staged"]
        assert type(staged) is paw.AnswerWireStaged
        document = json.loads(staged.payload)
        assert document["request_id"] == REQUEST_ID
        assert document["status"] == paw.STATUS_ANSWERED
        assert document["answer"] == "synthetic answer"
        assert [c["id"] for c in document["citations"]] == ["E1"]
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
    record = admission.operation.admission
    assert record._invalid is False
    srv, generator, _calls, _gcounts = _generator(
        server, ANSWERED_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p2-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p2-b", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(2)
    try:
        handoff = _run_owner(fx, d, admission, generator=generator,
                             grants=stable, composition=composition,
                             plan=plan,
                             annotation_owner=annotation_owner)
        assert type(handoff) is pao.AnswerOwnerHandoff
        assert srv.count(RESPONSES_PATH) == 1
        sel = _released_selector(handoff)
        span = cr.span_id(sel)
        rev = sel.revision_id
        c_owner = dict(counts)
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        # The route's own original absolute end, independent of the
        # direct owner run's original end.
        t1 = time.monotonic()
        end_route = t1 + 30.0
        with monkeypatch.context() as cm:
            _arm_staging(cm, stage_state)
            wire = _run_route(
                fx, d, reader, end=end_route, generator=generator,
                grants=stable, composition=composition_b, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner)
        # The existing safe generic route failure, without
        # inferring a more specific cause.
        assert type(wire) is prw.RouteRefusalWire
        assert (wire.status, wire.code, wire.message, wire.field) == (
            500, "route-internal", "internal route failure", None)
        assert wire.request_id == REQUEST_ID
        # The withdrawal was observed by the guarded entry's genuine
        # terminal current-policy recheck, after the complete staged
        # bytes.
        assert state["fired"]
        # The route's own factory admission ran exactly one full
        # admission and its own owned answer the same policy work as
        # the direct owner run, and the guarded entry's genuine
        # terminal recheck observed the withdrawal with one
        # selection read and no capture, decode or match.
        assert counts["read_selection"] == c_owner["read_selection"] + d_rs + 2
        assert counts["capture"] == c_owner["capture"] + d_cap + 1
        assert counts["admit"] == c_owner["admit"] + d_ad + 1
        assert counts["match"] == c_owner["match"] + d_mt + 1
        # Observe the direct owner's original end for the two manual
        # rechecks after the live route. Expiry leaves the latch clear
        # and requires no further selection read.
        with monkeypatch.context() as cm:
            cm.setattr(ppr, "time", SimpleNamespace(monotonic=lambda: end))
            assert record.recheck(deadline_ms=1000) is False
            assert record._invalid is False
            assert record.recheck(deadline_ms=1000) is False
        assert record._end == end
        assert counts["read_selection"] == c_owner["read_selection"] + d_rs + 2
        # Nothing published: no new address, no slot.
        assert address_owner.remaining == 2
        assert type(osa.read_source_address(address_owner, rev, span)
                    ) is osa.SourceAddressMiss
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


def test_route_expiry_at_final_transaction_boundary_refuses_with_504(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The bounded late control: the expiry at the final transaction
    # boundary - the real codec first returns complete bytes, the
    # genuine terminal observation runs, and the commit end crosses
    # after the observation, so the batch is wholly absent, the
    # definite deadline cause keeps 504, and the prior unrelated
    # address is unchanged.
    stage_state = {"staged": None}
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _generator(
        server, ANSWERED_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p3-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p3-b", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(4)
    try:
        handoff = _run_owner(fx, d, admission, generator=generator,
                             grants=stable, composition=composition,
                             plan=plan,
                             annotation_owner=annotation_owner)
        assert type(handoff) is pao.AnswerOwnerHandoff
        assert srv.count(RESPONSES_PATH) == 1
        sel = _released_selector(handoff)
        span = cr.span_id(sel)
        rev = sel.revision_id
        span_u, binding_u = _unrelated_binding(handoff, d, fx)
        address_owner._entries[(rev, span_u)] = binding_u
        c_owner = dict(counts)
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        # The route's own original absolute end, with the commit
        # end crossing after the genuine terminal observation, at
        # the final boundary.
        t1 = time.monotonic()
        end_route = t1 + 30.0
        # The registrant enters just inside the window so float rounding
        # at the full 30-second boundary cannot cause an early refusal.
        clock = _seq_clock([t1 + 0.001, t1 + 1.0, t1 + 2.0, t1 + 3.0, t1 + 4.0,
                            end_route + 1.0])
        with monkeypatch.context() as cm:
            _arm_staging(cm, stage_state)
            cm.setattr(osa, "_monotonic", clock)
            wire = _run_route(
                fx, d, reader, end=end_route, generator=generator,
                grants=stable, composition=composition_b, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner)
        # The definite observed expiry keeps the existing 504.
        assert type(wire) is prw.RouteRefusalWire
        assert (wire.status, wire.code, wire.message, wire.field) == (
            504, "deadline-exceeded", "deadline exceeded", None)
        assert wire.request_id == REQUEST_ID
        # The real codec first returned complete bytes.
        staged = stage_state["staged"]
        assert type(staged) is paw.AnswerWireStaged
        document = json.loads(staged.payload)
        assert document["request_id"] == REQUEST_ID
        assert document["status"] == paw.STATUS_ANSWERED
        assert document["answer"] == "synthetic answer"
        # The route's own factory admission ran exactly one full
        # admission and its own owned answer the same policy work as
        # the direct owner run, and the genuine terminal observation
        # ran its one selected reread before the late commit
        # boundary.
        assert counts["read_selection"] == c_owner["read_selection"] + d_rs + 2
        assert counts["capture"] == c_owner["capture"] + d_cap + 1
        assert counts["admit"] == c_owner["admit"] + d_ad + 1
        assert counts["match"] == c_owner["match"] + d_mt + 1
        # The bounded batch is wholly absent, with no slot consumed,
        # and the prior unrelated address is unchanged.
        assert address_owner.remaining == 3
        assert type(osa.read_source_address(address_owner, rev, span)
                    ) is osa.SourceAddressMiss
        assert (osa.read_source_address(address_owner, rev, span_u)
                is binding_u)
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


def test_route_registry_write_fault_refuses_and_keeps_prior(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # A bounded ordinary registry write fault after the genuine
    # terminal observation: the one fixed generic registry refusal,
    # with the entire new batch absent and the prior unrelated
    # address identical.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _generator(
        server, ANSWERED_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p4-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p4-b", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(4)
    try:
        handoff = _run_owner(fx, d, admission, generator=generator,
                             grants=stable, composition=composition,
                             plan=plan,
                             annotation_owner=annotation_owner)
        assert type(handoff) is pao.AnswerOwnerHandoff
        assert srv.count(RESPONSES_PATH) == 1
        sel = _released_selector(handoff)
        span = cr.span_id(sel)
        rev = sel.revision_id
        span_u, binding_u = _unrelated_binding(handoff, d, fx)
        address_owner._entries[(rev, span_u)] = binding_u
        assert address_owner.remaining == 3
        c_owner = dict(counts)
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        # The bounded write fault on the exact candidate key.
        faulty = _faulty_entries((rev, span),
                                 dict(address_owner._entries))
        address_owner._entries = faulty
        # The route's own original absolute end, independent of the
        # direct owner run's original end.
        t1 = time.monotonic()
        end_route = t1 + 30.0
        wire = _run_route(
            fx, d, reader, end=end_route, generator=generator,
            grants=stable, composition=composition_b, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        # The one fixed generic route failure, without the
        # underlying exception.
        assert type(wire) is prw.RouteRefusalWire
        assert (wire.status, wire.code, wire.message, wire.field) == (
            500, "route-internal", "internal route failure", None)
        assert wire.request_id == REQUEST_ID
        assert faulty.faulted
        # The route's own factory admission ran exactly one full
        # admission and its own owned answer the same policy work as
        # the direct owner run, and the genuine terminal observation
        # ran before the fault.
        assert counts["read_selection"] == c_owner["read_selection"] + d_rs + 2
        assert counts["capture"] == c_owner["capture"] + d_cap + 1
        assert counts["admit"] == c_owner["admit"] + d_ad + 1
        assert counts["match"] == c_owner["match"] + d_mt + 1
        # The entire new batch is absent, with no slot consumed, and
        # the prior unrelated address is byte for byte identical.
        assert address_owner.remaining == 3
        assert type(osa.read_source_address(address_owner, rev, span)
                    ) is osa.SourceAddressMiss
        assert (osa.read_source_address(address_owner, rev, span_u)
                is binding_u)
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


def test_route_cancellation_propagates_by_identity(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # A non-Exception cancellation during the staged publication: it
    # propagates by identity after the same cleanup, with the entire
    # new batch absent, the prior unrelated address identical and
    # the registry lock released.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _generator(
        server, ANSWERED_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p5-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p5-b", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(4)
    try:
        handoff = _run_owner(fx, d, admission, generator=generator,
                             grants=stable, composition=composition,
                             plan=plan,
                             annotation_owner=annotation_owner)
        assert type(handoff) is pao.AnswerOwnerHandoff
        assert srv.count(RESPONSES_PATH) == 1
        sel = _released_selector(handoff)
        span = cr.span_id(sel)
        rev = sel.revision_id
        span_u, binding_u = _unrelated_binding(handoff, d, fx)
        address_owner._entries[(rev, span_u)] = binding_u
        assert address_owner.remaining == 3
        c_owner = dict(counts)
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        # The synthetic non-Exception interruption after the exact
        # candidate key stores.
        stop = KeyboardInterrupt("synthetic interruption")
        interrupted = _interrupted_entries(
            (rev, span), stop, dict(address_owner._entries))
        address_owner._entries = interrupted
        received = None
        # The route's own original absolute end, independent of the
        # direct owner run's original end.
        t1 = time.monotonic()
        end_route = t1 + 30.0
        try:
            _run_route(
                fx, d, reader, end=end_route, generator=generator,
                grants=stable, composition=composition_b, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner)
        except KeyboardInterrupt as error:
            received = error
        # The cancellation propagated by identity through the route
        # owner frame's cleanup.
        assert received is stop
        # The route's own factory admission ran exactly one full
        # admission and its own owned answer the same policy work as
        # the direct owner run, and the genuine terminal observation
        # ran before the interruption.
        assert counts["read_selection"] == c_owner["read_selection"] + d_rs + 2
        assert counts["capture"] == c_owner["capture"] + d_cap + 1
        assert counts["admit"] == c_owner["admit"] + d_ad + 1
        assert counts["match"] == c_owner["match"] + d_mt + 1
        # The entire new batch is absent, with no slot consumed, and
        # the prior unrelated address is identical.
        assert address_owner.remaining == 3
        assert type(osa.read_source_address(address_owner, rev, span)
                    ) is osa.SourceAddressMiss
        assert (osa.read_source_address(address_owner, rev, span_u)
                is binding_u)
        # The synthetic vehicle has fired once: the owner's
        # entry mapping is sound again, and the registry lock is
        # released: the same proposal still registers over that
        # sound mapping.
        address_owner._entries = dict(address_owner._entries)
        sound = osa.register_answer_citations(
            address_owner, handoff.answer.answer, handoff.pack,
            REQUEST_ID,
            ("E1",))
        assert type(sound) is osa.SourceAddressRegistration
        assert address_owner.remaining == 2
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


def test_route_competing_reader_full_batch_or_miss(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # A bounded competing reader over the actual guarded registry
    # lock sees the full committed batch or the established miss,
    # never a partial batch, while the genuine terminal recheck read
    # widens the lock-held window.
    stage_state = {"staged": None}

    def widen_hook():
        if stage_state["staged"] is not None:
            time.sleep(0.15)

    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch,
        read_hook=widen_hook)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _generator(
        server, ANSWERED_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p6-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p6-b", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(2)
    try:
        handoff = _run_owner(fx, d, admission, generator=generator,
                             grants=stable, composition=composition,
                             plan=plan,
                             annotation_owner=annotation_owner)
        assert type(handoff) is pao.AnswerOwnerHandoff
        assert srv.count(RESPONSES_PATH) == 1
        sel = _released_selector(handoff)
        span = cr.span_id(sel)
        rev = sel.revision_id
        c_owner = dict(counts)
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        # The route's own original absolute end, independent of the
        # direct owner run's original end.
        t1 = time.monotonic()
        end_route = t1 + 30.0
        outcomes = []
        done = threading.Event()

        def competing_reader():
            # The bounded competing reader: one fixed-end read
            # at a time, bounded by its own fresh original end,
            # over the actual guarded registry lock, paced so
            # the bounded polls stay finite over the route's
            # original end.
            while not done.is_set():
                outcomes.append(osa.read_source_address_at_end(
                    address_owner, rev, span, time.monotonic() + 5.0))
                time.sleep(0.05)

        reader_thread = threading.Thread(target=competing_reader)
        try:
            with monkeypatch.context() as cm:
                _arm_staging(cm, stage_state)
                reader_thread.start()
                time.sleep(0.05)
                result = _run_route(
                    fx, d, reader, end=end_route, generator=generator,
                    grants=stable, composition=composition_b, plan=plan,
                    annotation_owner=annotation_owner,
                    address_owner=address_owner)
                # One full poll interval or more after the route
                # returns, so the paced reader performs at least
                # one bounded read over the committed batch
                # before the done flag retires it.
                time.sleep(0.2)
                done.set()
            reader_thread.join(timeout=30.0)
        finally:
            done.set()
            reader_thread.join(timeout=30.0)
        assert type(result) is par.OnlineAnswerRouteResult
        assert result.status == par.STATUS_SUCCESS
        # The committed batch reads back by the bounded pair.
        stored = osa.read_source_address(address_owner, rev, span)
        assert type(stored) is osa.SourceAddressBinding
        # Every bounded observation is either the established miss
        # or the exact committed binding: the full committed batch or
        # the established miss, never a partial batch.
        kinds = []
        for outcome in outcomes:
            if type(outcome) is osa.SourceAddressMiss:
                kinds.append("miss")
            else:
                assert outcome is stored
                kinds.append("batch")
        assert "miss" in kinds
        assert "batch" in kinds
        # The route's own factory admission ran exactly one full
        # admission and its own owned answer the same policy work as
        # the direct owner run, the guarded commit ran exactly one
        # genuine terminal current-policy recheck, and the competing
        # reader did no policy work.
        assert counts["read_selection"] == c_owner["read_selection"] + d_rs + 2
        assert counts["capture"] == c_owner["capture"] + d_cap + 1
        assert counts["admit"] == c_owner["admit"] + d_ad + 1
        assert counts["match"] == c_owner["match"] + d_mt + 1
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


def test_route_insufficient_releases_distinct_shape_without_addresses(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The distinct insufficient outcome: its complete distinct staged
    # wire shape is released with no new addresses and the same
    # original policy and cutoff at the release decision, with no
    # generation started.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    record = admission.operation.admission
    srv, generator, _calls, _gcounts = _generator(
        server, ANSWERED_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p7-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p7-b", definition, runtime)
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
        assert type(handoff) is ar.InsufficientResultCandidate
        assert handoff.kind == ar.KIND_INSUFFICIENT
        assert handoff.request_id == REQUEST_ID
        assert handoff.snapshot_id == fx["final"]
        assert handoff.reason == packs.INSUFF_EVIDENCE
        assert handoff.citations == ()
        assert srv.count(RESPONSES_PATH) == 0
        assert record._invalid is False
        c_owner = dict(counts)
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        # The route's own original absolute end, independent of the
        # direct owner run's original end.
        t1 = time.monotonic()
        end_route = t1 + 30.0
        result = _run_route(
            fx, d, reader, end=end_route, generator=generator,
            grants=stable, composition=composition_b, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner, budget=1)
        assert type(result) is par.OnlineAnswerRouteResult
        assert result.request_id == REQUEST_ID
        assert result.status == par.STATUS_SUCCESS
        # The complete distinct staged wire shape, proven
        # byte-identical against the independent re-derivation.
        assert result.payload == _expected_insufficient_bytes(handoff)
        assert 1 <= len(result.payload) <= BYTE_CEILING
        # No new address and the same original policy and cutoff at
        # the release decision: the route's own factory admission
        # ran exactly one full admission, its own owned answer the
        # same policy work as the direct owner run, and one genuine
        # terminal recheck over the same selected publication.
        assert counts["read_selection"] == c_owner["read_selection"] + d_rs + 2
        assert counts["capture"] == c_owner["capture"] + d_cap + 1
        assert counts["admit"] == c_owner["admit"] + d_ad + 1
        assert counts["match"] == c_owner["match"] + d_mt + 1
        assert address_owner.remaining == 2
        # No generation started over the route's own run either.
        assert srv.count(RESPONSES_PATH) == 0
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


def test_route_insufficient_route_binding_changed_after_staging_refuses_generically(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The scoped actual-codec insufficient-route control: the genuine
    # owned answer yields the distinct insufficient candidate, the
    # real codec stages the complete distinct wire shape, and the
    # bounded fixture change of only the live route field from
    # ANSWER to SEARCH after that staging refuses the route with the
    # existing safe generic failure before the genuine terminal
    # observation, with no new addresses and no generation started.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    record = admission.operation.admission
    srv, generator, _calls, _gcounts = _generator(
        server, ANSWERED_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p11-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p11-b", definition, runtime)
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
        assert type(handoff) is ar.InsufficientResultCandidate
        assert handoff.kind == ar.KIND_INSUFFICIENT
        assert handoff.request_id == REQUEST_ID
        assert handoff.snapshot_id == fx["final"]
        assert handoff.reason == packs.INSUFF_EVIDENCE
        assert handoff.citations == ()
        assert srv.count(RESPONSES_PATH) == 0
        assert record._invalid is False
        c_owner = dict(counts)
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        # The route's own original absolute end, independent of the
        # direct owner run's original end.
        t1 = time.monotonic()
        end_route = t1 + 30.0
        captured = []
        real_admit = pra._admit_online_route_request_fixed_end
        real_stage = paw.stage_answer_response_wire

        def observe_admission(*args, **kwargs):
            admitted = real_admit(*args, **kwargs)
            captured.append(admitted)
            return admitted

        def observe_stage(candidate, limit):
            staged = real_stage(candidate, limit)
            assert type(staged) is paw.AnswerWireStaged
            assert len(captured) == 1
            assert captured[0].route is rob.OnlineRoute.ANSWER
            assert captured[0].end == end_route
            object.__setattr__(captured[0], "route",
                               rob.OnlineRoute.SEARCH)
            return staged

        monkeypatch.setattr(pra, "_admit_online_route_request_fixed_end",
                            observe_admission)
        monkeypatch.setattr(paw, "stage_answer_response_wire",
                            observe_stage)
        refused = _run_route(
            fx, d, reader, end=end_route, generator=generator,
            grants=stable, composition=composition_b, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner, budget=1)
        # The route's own factory admission ran exactly once, and
        # the live route field was changed after the real codec
        # first returned the complete staged bytes.
        assert len(captured) == 1
        assert captured[0].route is rob.OnlineRoute.SEARCH
        # The existing safe generic route failure, without
        # inferring a more specific cause.
        assert type(refused) is prw.RouteRefusalWire
        assert (refused.status, refused.code, refused.message,
                refused.field) == (
            500, "route-internal", "internal route failure", None)
        assert refused.request_id == REQUEST_ID
        # The refused route ran its own factory admission and its
        # own owned answer the same policy work as the direct owner
        # run, and stopped at the changed live route binding before
        # the genuine terminal observation: no further read.
        assert counts["read_selection"] == c_owner["read_selection"] + d_rs + 1
        assert counts["capture"] == c_owner["capture"] + d_cap + 1
        assert counts["admit"] == c_owner["admit"] + d_ad + 1
        assert counts["match"] == c_owner["match"] + d_mt + 1
        # Nothing published: no new address, no slot.
        assert address_owner.remaining == 2
        # No generation started over the route's own run either.
        assert srv.count(RESPONSES_PATH) == 0
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


def test_route_provider_failure_and_admission_refusals_keep_fixed_mappings(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The ordinary failure over the real exchange keeps its fixed
    # 502, and the bounded admission and owner refusals project
    # their previously verified finite wire values, each with zero
    # new addresses.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _failed_server(server)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p8-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p8-b", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(2)
    try:
        # (a) The ordinary typed provider failure over the real
        # exchange keeps its fixed 502, from its existing bounded
        # outcome, with no further policy work at the route.
        handoff = _run_owner(fx, d, admission, generator=generator,
                             grants=stable, composition=composition,
                             plan=plan,
                             annotation_owner=annotation_owner)
        assert type(handoff) is ar.ProviderFailureCandidate
        assert handoff.kind == ar.KIND_PROVIDER_FAILURE
        assert handoff.request_id == REQUEST_ID
        assert handoff.snapshot_id == fx["final"]
        assert handoff.reason == "provider-failed"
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
        wire = _run_route(
            fx, d, reader, end=end_route, generator=generator,
            grants=stable, composition=composition_b, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        assert type(wire) is prw.RouteRefusalWire
        assert (wire.status, wire.code, wire.message, wire.field) == (
            502, "provider-failure", "downstream service unavailable",
            None)
        assert wire.request_id == REQUEST_ID
        # The route's own factory admission ran exactly one full
        # admission and its own owned answer the same policy work as
        # the direct owner run, with no further route-level policy
        # work over the provider failure outcome.
        assert counts["read_selection"] == c_owner["read_selection"] + d_rs + 1
        assert counts["capture"] == c_owner["capture"] + d_cap + 1
        assert counts["admit"] == c_owner["admit"] + d_ad + 1
        assert counts["match"] == c_owner["match"] + d_mt + 1
        after_a = dict(counts)
        assert address_owner.remaining == 2
        # (b) The bounded admission refusals project their exact
        # wire rows before any downstream work.
        wire = _run_route(
            fx, d, reader, end=end_route, generator=generator,
            grants=stable, composition=composition_b, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner,
            raw=b"x" * 100, body_ceiling=10)
        assert (wire.status, wire.code, wire.message) == (
            413, "body-too-large", "request body too large")
        wire = _run_route(
            fx, d, reader, end=end_route, generator=generator,
            grants=stable, composition=composition_b, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner, raw=b"not-json")
        assert (wire.status, wire.code, wire.message) == (
            400, "body-malformed", "request body invalid")
        wire = _run_route(
            fx, d, reader, end=end_route, generator=generator,
            grants=stable, composition=composition_b, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner,
            doc=_answer_doc(retrieval_mode="dense"))
        assert (wire.status, wire.code, wire.message, wire.field) == (
            422, "request-retrieval-mode", "request field invalid",
            "retrieval_mode")
        wire = _run_route(
            fx, d, reader, end=time.monotonic() - 1.0,
            generator=generator, grants=stable, composition=composition_b,
            plan=plan, annotation_owner=annotation_owner,
            address_owner=address_owner)
        assert (wire.status, wire.code, wire.message) == (
            504, "deadline-exceeded", "deadline exceeded")
        # (b) did no policy work at all before the refusals.
        assert counts == after_a
        # (c) The ambiguous owner refusal over a malformed serving
        # input keeps the bounded generic 500, with zero model work.
        wire = _run_route(
            fx, d, reader, end=end_route, generator=generator,
            grants=stable, composition=composition_b, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner, encoder="fixture")
        assert (wire.status, wire.code, wire.message, wire.field) == (
            500, "route-internal", "internal route failure", None)
        assert wire.request_id == REQUEST_ID
        # (c) ran exactly one full factory admission, refused at the
        # owner before any policy observation.
        assert counts["capture"] == after_a["capture"] + 1
        assert counts["read_selection"] == after_a["read_selection"] + 1
        assert counts["admit"] == after_a["admit"] + 1
        assert counts["match"] == after_a["match"] + 1
        # Every refusal leaves the registry untouched and no model
        # work beyond the two genuine exchanges above.
        assert address_owner.remaining == 2
        assert srv.count(RESPONSES_PATH) == 2
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()

def test_admitted_route_answered_releases_bytes_and_complete_batch(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The already-admitted answered success: the genuine admitted
    # synthetic answer over the existing controlled worker
    # fixture, the actual factory-produced answer admission
    # feeding the already admitted call with the trusted matching
    # server request ID and original end, the exact response bytes
    # proven byte-identical against the independent
    # re-derivation, and the complete server-assigned address
    # batch over the nominal guarded registry entry, with zero
    # raw admission inside the already admitted call and no
    # additional policy capture after the accepted handoff.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _generator(
        server, ANSWERED_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p12-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p12-b", definition, runtime)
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
        assert candidate.kind == ar.KIND_ANSWERED
        assert candidate.request_id == REQUEST_ID
        assert candidate.snapshot_id == fx["final"]
        assert candidate.answer == "synthetic answer"
        assert candidate.stage_kind == ordering.KIND_RERANKED
        assert candidate.degradation_reason is None
        assert len(candidate.citations) == 1
        cit = candidate.citations[0]
        assert cit.short_id == "E1"
        # The exact original row: the admitted retained row's
        # exact native span, verified against the fixture's
        # independent neighbor-byte oracle.
        rev = d["rev_b"].revision_id
        assert cit.revision_id == rev
        assert cit.document_id == "x"
        assert cit.block_id == d["alpha_block"].block_id
        assert cit.start == d["alpha_start"]
        assert cit.end == d["alpha_start"] + 32
        assert (d["alpha_block"].text[cit.start:cit.end].encode("utf-8")
                == fx["oracle"]["neighbor_bytes"][:32])
        assert cit.source_path.startswith(
            f"/v1/sources/{rev}/spans/")
        assert len(cit.source_path.rsplit("/", 1)[-1]) == 64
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
        stored_exact = osa.read_source_address(address_owner, rev, span)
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
        # original absolute end, independent of the direct owner
        # run's original end.
        t1 = time.monotonic()
        end_route = t1 + 30.0
        envelope = _route_admission(_answer_doc(), reader, end_route)
        assert type(envelope) is pra.OnlineRouteAdmission
        assert envelope.route is rob.OnlineRoute.ANSWER
        assert envelope.request_id == REQUEST_ID
        assert envelope.end == end_route
        assert envelope.operation.admission._end == end_route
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
        # the independent re-derivation through the reviewed
        # owner and wire.
        assert result.payload == _expected_answered_bytes(candidate)
        assert 1 <= len(result.payload) <= BYTE_CEILING
        # Zero raw admission inside the already admitted call.
        assert admission_calls == []
        # The complete server-assigned address batch: the exact
        # previously registered address and the unrelated address
        # retain their values byte for byte.
        assert (osa.read_source_address(address_owner, rev, span)
                is stored_exact)
        assert (osa.read_source_address(address_owner,
                                        sel.revision_id, span_u)
                is binding_u)
        assert address_owner.remaining == 2
        # No additional policy capture after the accepted
        # handoff: the already admitted route ran its own owned
        # answer the same policy work as the direct owner run and
        # exactly one genuine terminal current-policy recheck
        # over the same selected publication, with no capture,
        # decode or match.
        assert (counts["read_selection"]
                == c_handoff["read_selection"] + d_rs + 1)
        assert counts["capture"] == c_handoff["capture"] + d_cap
        assert counts["admit"] == c_handoff["admit"] + d_ad
        assert counts["match"] == c_handoff["match"] + d_mt
        assert envelope.operation.admission._invalid is False
        # The route's own real codec exchange completed over the
        # owned loopback.
        assert srv.count(RESPONSES_PATH) == 2
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


def test_admitted_route_insufficient_releases_distinct_shape_without_addresses(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The already-admitted distinct insufficient outcome: the
    # actual factory-produced answer admission feeding the already
    # admitted call, its complete distinct staged wire shape
    # released with no new addresses, no generation started and no
    # additional policy capture after the accepted handoff, with
    # the same original policy and cutoff at the release
    # decision.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _generator(
        server, ANSWERED_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p13-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p13-b", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(2)
    try:
        # The held snapshot has evidence, but the bounded budget
        # is under the admitted source count, so no answer is
        # fabricated and no generation starts.
        handoff = _run_owner(fx, d, admission, generator=generator,
                             grants=stable, composition=composition,
                             plan=plan,
                             annotation_owner=annotation_owner,
                             budget=1)
        c_owner = dict(counts)
        assert type(handoff) is ar.InsufficientResultCandidate
        assert handoff.kind == ar.KIND_INSUFFICIENT
        assert handoff.request_id == REQUEST_ID
        assert handoff.snapshot_id == fx["final"]
        assert handoff.reason == packs.INSUFF_EVIDENCE
        assert handoff.citations == ()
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
        # The complete distinct staged wire shape, proven
        # byte-identical against the independent re-derivation.
        assert result.payload == _expected_insufficient_bytes(handoff)
        assert 1 <= len(result.payload) <= BYTE_CEILING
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
        # No generation started over the route's own run either.
        assert srv.count(RESPONSES_PATH) == 0
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


def test_admitted_route_provider_failure_keeps_fixed_mapping(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The already-admitted ordinary failure over the real
    # exchange keeps its fixed 502 from its existing bounded
    # outcome, with no terminal recheck, zero raw admission inside
    # the already admitted call and zero new addresses.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _failed_server(server)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p14-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p14-b", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(2)
    try:
        # The ordinary typed provider failure over the real
        # exchange.
        handoff = _run_owner(fx, d, admission, generator=generator,
                             grants=stable, composition=composition,
                             plan=plan,
                             annotation_owner=annotation_owner)
        c_owner = dict(counts)
        assert type(handoff) is ar.ProviderFailureCandidate
        assert handoff.kind == ar.KIND_PROVIDER_FAILURE
        assert handoff.request_id == REQUEST_ID
        assert handoff.snapshot_id == fx["final"]
        assert handoff.reason == "provider-failed"
        assert srv.count(RESPONSES_PATH) == 1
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
        wire = _run_route_admitted(
            fx, d, envelope=envelope, end=end_route,
            generator=generator, grants=stable,
            composition=composition_b, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        # The established typed provider failure keeps its fixed
        # 502, mapped only from its existing bounded outcome.
        assert type(wire) is prw.RouteRefusalWire
        assert (wire.status, wire.code, wire.message, wire.field) == (
            502, "provider-failure", "downstream service unavailable",
            None)
        assert wire.request_id == REQUEST_ID
        # Zero raw admission inside the already admitted call, no
        # terminal recheck over the provider failure outcome and
        # no additional policy capture after the accepted
        # handoff.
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


@pytest.mark.parametrize("case", [
    "route", "request-id", "end", "drifted-record-end",
    "request", "operation", "expired-end", "malformed-end",
])
def test_admitted_route_entry_refusals_fail_before_expensive_work(
        retained_proof_world, tmp_path, monkeypatch, server,  # noqa: F811
        case):
    # The wrong or incomplete nominal binding of the already
    # admitted route fails before any expensive work when observed
    # at entry, with established causes and no raw read: the
    # search route, the mismatched request identity or original
    # end, the drifted recorded policy end and the missing nominal
    # request or operation each keep the existing safe fixed 500
    # refusal, the definite observed expiry keeps the existing 504
    # and the malformed end keeps the established generic 500 row
    # - zero raw admission inside the already admitted call, no
    # policy work and no model work.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    record = admission.operation.admission
    srv, generator, _calls, _gcounts = _generator(
        server, ANSWERED_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p15-a", definition, runtime)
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
        if case == "route":
            # The bounded synthetic search-route binding.
            bound = replace(admission, route=rob.OnlineRoute.SEARCH)
            out = _run_route_admitted(
                fx, d, envelope=bound, end=end,
                generator=generator, grants=stable,
                composition=composition, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner)
        elif case == "request-id":
            # The bounded synthetic foreign request identity.
            bound = replace(
                admission, request_id="other-request-identity")
            out = _run_route_admitted(
                fx, d, envelope=bound, end=end,
                generator=generator, grants=stable,
                composition=composition, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner)
        elif case == "end":
            # The bounded synthetic foreign original end.
            bound = replace(admission, end=end + 0.5)
            out = _run_route_admitted(
                fx, d, envelope=bound, end=end,
                generator=generator, grants=stable,
                composition=composition, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner)
        elif case == "drifted-record-end":
            # The bounded synthetic drifted recorded policy end.
            object.__setattr__(record, "_end", end + 0.5)
            try:
                out = _run_route_admitted(
                    fx, d, envelope=admission, end=end,
                    generator=generator, grants=stable,
                    composition=composition, plan=plan,
                    annotation_owner=annotation_owner,
                    address_owner=address_owner)
            finally:
                object.__setattr__(record, "_end", end)
        elif case in {"request", "operation"}:
            # The bounded synthetic missing nominal field.
            object.__delattr__(admission, case)
            out = _run_route_admitted(
                fx, d, envelope=admission, end=end,
                generator=generator, grants=stable,
                composition=composition, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner)
        elif case == "expired-end":
            # The bounded synthetic definite observed expiry.
            out = _run_route_admitted(
                fx, d, envelope=admission,
                end=time.monotonic() - 1.0,
                generator=generator, grants=stable,
                composition=composition, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner)
        else:
            # The bounded synthetic malformed end.
            out = _run_route_admitted(
                fx, d, envelope=admission, end=30,
                generator=generator, grants=stable,
                composition=composition, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner)
        # The existing safe fixed refusal, the existing 504 or
        # the established generic 500 row: zero usable success.
        assert type(out) is not par.OnlineAnswerRouteResult
        if case == "expired-end":
            assert out == prw.RouteRefusalWire(
                504, "deadline-exceeded", "deadline exceeded",
                REQUEST_ID, None)
        else:
            assert out == prw.RouteRefusalWire(
                500, "route-internal", "internal route failure",
                REQUEST_ID, None)
        # Zero raw admission inside the already admitted call, no
        # policy work after the accepted handoff and no model
        # work, with the registry untouched.
        assert admission_calls == []
        assert counts == c_admit
        assert srv.count(RESPONSES_PATH) == 0
        assert address_owner.remaining == 2
    finally:
        client.close()
        transport.close()


@pytest.mark.parametrize("case", ["request", "route"])
def test_admitted_route_binding_changed_after_staging_refuses_generically(
        retained_proof_world, tmp_path, monkeypatch, server,  # noqa: F811
        case):
    # The scoped actual-codec already-admitted live-binding
    # control: the actual factory-produced answer admission feeds
    # the already admitted call over the complete owned answer to
    # the real codec's staged bytes, and the bounded fixture change
    # of only the live nominal answer request or route after that
    # staging refuses the route with the existing safe generic
    # failure before the genuine terminal observation, with no new
    # addresses, zero terminal rechecks, no additional policy
    # capture after the accepted handoff and the complete owned
    # work retained.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _generator(
        server, ANSWERED_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p16-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p16-b", definition, runtime)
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
        assert handoff.candidate.kind == ar.KIND_ANSWERED
        assert handoff.candidate.request_id == REQUEST_ID
        assert srv.count(RESPONSES_PATH) == 1
        # One unrelated prior entry. The actual route's candidate
        # is new.
        selector = _released_selector(handoff)
        span_u, binding_u = _unrelated_binding(handoff, d, fx)
        address_owner._entries[(selector.revision_id, span_u)] = binding_u
        prior_entries = dict(address_owner._entries)
        assert address_owner.remaining == 3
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
        captured = []
        real_stage = paw.stage_answer_response_wire

        def swap_after_stage(candidate, limit):
            # The bounded synthetic live envelope change at the
            # staging seam: the real strict answer wire codec
            # still runs to its existing outcome, then the live
            # nominal answer request or route is replaced on the
            # admitted envelope.
            staged = real_stage(candidate, limit)
            assert type(staged) is paw.AnswerWireStaged
            captured.append(1)
            if case == "request":
                object.__setattr__(
                    envelope, "request",
                    replace(envelope.request, question="SYN replacement"))
            else:
                object.__setattr__(envelope, "route",
                                   rob.OnlineRoute.SEARCH)
            return staged

        monkeypatch.setattr(paw, "stage_answer_response_wire",
                            swap_after_stage)
        refused = _run_route_admitted(
            fx, d, envelope=envelope, end=end_route,
            generator=generator, grants=stable,
            composition=composition_b, plan=plan,
            annotation_owner=annotation_owner,
            address_owner=address_owner)
        # The real codec staged the complete answer document once,
        # and the live nominal field was changed after that
        # staging.
        assert captured == [1]
        # The existing safe generic route failure, without
        # inferring a more specific cause.
        assert type(refused) is prw.RouteRefusalWire
        assert (refused.status, refused.code, refused.message,
                refused.field) == (
            500, "route-internal", "internal route failure", None)
        assert refused.request_id == REQUEST_ID
        # Zero raw admission inside the already admitted call.
        assert admission_calls == []
        # The refused route ran its own owned answer the same
        # policy work as the direct owner run, and stopped at the
        # changed live binding before the genuine terminal
        # observation: no further read, no additional policy
        # capture after the accepted handoff, the record not
        # latched.
        assert counts["read_selection"] == (
            c_handoff["read_selection"] + d_rs)
        assert counts["capture"] == c_handoff["capture"] + d_cap
        assert counts["admit"] == c_handoff["admit"] + d_ad
        assert counts["match"] == c_handoff["match"] + d_mt
        assert envelope.operation.admission._invalid is False
        # Nothing published: the complete new batch is absent and
        # the prior address retains its value, with no slot taken.
        assert address_owner._entries == prior_entries
        assert address_owner.remaining == 3
        # The route's own real codec exchange completed over the
        # owned loopback.
        assert srv.count(RESPONSES_PATH) == 2
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()

def test_admitted_route_terminal_record_change_after_observation_refuses(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The scoped actual-codec already-admitted terminal cut: the
    # real insufficient route runs its final genuine
    # current-authority recheck over the original policy record
    # after the actual strict staging, and the bounded fixture
    # change of only the live operation's recorded policy
    # immediately after that observation, before the final
    # decision, refuses the route with the existing safe generic
    # failure: no usable result, no addresses, exactly the final
    # route cut's one genuine recheck over the original record,
    # and the original record not latched.
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     root, payload, counts, entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    t0 = time.monotonic()
    end = t0 + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    c_admit = dict(counts)
    srv, generator, _calls, _gcounts = _generator(
        server, ANSWERED_JSON, RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p17-a", definition, runtime)
    transport_b, client_b, composition_b = _fresh_rerank(
        tmp_path, "p17-b", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    address_owner = osa.SourceAddressOwner(2)
    try:
        # The bounded budget is under the admitted source count,
        # so no answer is fabricated and no generation starts.
        handoff = _run_owner(fx, d, admission, generator=generator,
                             grants=stable, composition=composition,
                             plan=plan,
                             annotation_owner=annotation_owner,
                             budget=1)
        c_owner = dict(counts)
        assert type(handoff) is ar.InsufficientResultCandidate
        assert handoff.kind == ar.KIND_INSUFFICIENT
        assert handoff.request_id == REQUEST_ID
        assert handoff.snapshot_id == fx["final"]
        assert handoff.reason == packs.INSUFF_EVIDENCE
        assert handoff.citations == ()
        assert srv.count(RESPONSES_PATH) == 0
        d_cap = c_owner["capture"] - c_admit["capture"]
        d_rs = c_owner["read_selection"] - c_admit["read_selection"]
        d_ad = c_owner["admit"] - c_admit["admit"]
        d_mt = c_owner["match"] - c_admit["match"]
        # The accepted handoff's envelope: the actual
        # factory-produced answer admission under the route's own
        # original absolute end, and a second factory admission
        # supplying the distinct recorded policy for the bounded
        # live operation change.
        t1 = time.monotonic()
        end_route = t1 + 30.0
        envelope = _route_admission(_answer_doc(), reader, end_route)
        replacement = _route_admission(
            _answer_doc(), reader, end_route).operation.admission
        record = envelope.operation.admission
        assert replacement is not record
        c_handoff = dict(counts)
        # The staging seam marks the actual strict staging: the
        # only genuine recheck after it is the final route cut's
        # observation, and the bounded fixture change of only the
        # live operation's recorded policy happens immediately
        # after that observation, before the final decision.
        staged = {"done": False}
        real_stage = paw.stage_answer_response_wire

        def stage_and_mark(candidate, limit):
            result = real_stage(candidate, limit)
            assert type(result) is paw.AnswerWireStaged
            staged["done"] = True
            return result

        cut = []
        real_recheck = ppr.PolicyRequestAdmission.recheck

        def observe_final_cut(self, *, deadline_ms):
            # The genuine policy recheck is preserved: every
            # observation runs the real recheck over the original
            # record.
            permitted = real_recheck(self, deadline_ms=deadline_ms)
            assert self is record and permitted is True
            if staged["done"]:
                # The final route cut's observation: exactly one
                # genuine recheck after the actual strict
                # staging, over the original policy record.
                assert not cut
                cut.append(self)
                object.__setattr__(envelope.operation, "admission",
                                   replacement)
            return permitted

        monkeypatch.setattr(paw, "stage_answer_response_wire",
                            stage_and_mark)
        monkeypatch.setattr(ppr.PolicyRequestAdmission, "recheck",
                            observe_final_cut)
        try:
            refused = _run_route_admitted(
                fx, d, envelope=envelope, end=end_route,
                generator=generator, grants=stable,
                composition=composition_b, plan=plan,
                annotation_owner=annotation_owner,
                address_owner=address_owner, budget=1)
        finally:
            object.__setattr__(envelope.operation, "admission",
                               record)
        # The actual strict staging ran once, and the final
        # route cut's one genuine observation over the original
        # record was the only recheck after it.
        assert staged["done"]
        assert cut == [record]
        # The existing safe generic route failure before the
        # usable return, without inferring a more specific cause.
        assert type(refused) is prw.RouteRefusalWire
        assert (refused.status, refused.code, refused.message,
                refused.field) == (
            500, "route-internal", "internal route failure", None)
        assert refused.request_id == REQUEST_ID
        # No additional policy capture after the accepted
        # handoff: the already admitted route ran its own owned
        # answer the same policy work as the direct owner run and
        # stopped at the final decision where the live operation
        # bound the distinct recorded policy, with the final
        # cut's one selection read and no capture, decode or
        # match.
        assert counts["read_selection"] == (
            c_handoff["read_selection"] + d_rs + 1)
        assert counts["capture"] == c_handoff["capture"] + d_cap
        assert counts["admit"] == c_handoff["admit"] + d_ad
        assert counts["match"] == c_handoff["match"] + d_mt
        assert record._invalid is False
        # Nothing published: no address, no slot taken, and the
        # route's own run started no generation.
        assert address_owner.remaining == 2
        assert srv.count(RESPONSES_PATH) == 0
    finally:
        client_b.close()
        transport_b.close()
        client.close()
        transport.close()


@pytest.mark.parametrize(("route", "case", "status"), [
    ("raw", "absent", 503),
    ("raw", "refused", 503),
    ("admitted", "absent", 503),
    ("admitted", "refused", 503),
    ("raw", "expired-connect", 504),
    ("admitted", "expired-after-pin", 504),
    ("admitted", "same-word", 500),
    ("admitted", "short-timeout", 500),
    ("admitted", "send-fault", 500),
    ("raw", "unrelated", 500),
    ("admitted", "pin-close", 500),
    ("admitted", "policy-changed", 500),
    ("admitted", "binding-changed", 500),
    ("pair", "pair-release", 500),
    ("custody", "settled", 503),
    ("custody", "expired-after-settle", 504),
    ("custody", "binding-after-settle", 500),
    ("custody", "pending-pair", 500),
    ("custody", "uncertain-settlement", 500),
    ("custody", "interrupted-close", None),
    ("custody", "primary-interruption", None),
])
def test_answer_route_required_worker_refusal(
        retained_proof_world, tmp_path, monkeypatch, route, case, status):  # noqa: F811
    (fx, d, reader, plan, annotation_owner, definition, runtime,
     policy_root, payload, counts, _entries) = _witness_world(
        retained_proof_world, tmp_path, monkeypatch)
    transport, client, composition = _fresh_rerank(tmp_path, "worker", definition, runtime)
    pin_type = pao.pin.PinOwner
    stores = par.ess
    pins, connects, connect_errors, phases, terminal_reads = [], [], [], [], []
    pending = []
    end = time.monotonic() + 25.0
    envelope = _route_admission(_answer_doc(), reader, end)
    _bind_support_authority(monkeypatch, d["owners"], envelope)
    pair = stores.ExistingStorePair(end) if route == "pair" else None
    custody = stores.AnswerStoreCustody() if route == "custody" else None
    address_owner = osa.SourceAddressOwner(2)
    prior = {("prior-revision", "prior-span"): object()}  # Synthetic non-authoritative marker.
    address_owner._entries.update(prior)
    borrowed_original = os.fstat(d["store"]._fd)
    interruption = KeyboardInterrupt("bounded answer query interruption")
    close_interruption = SystemExit("bounded answer pair close interruption")
    real_acquire = pin_type._acquire_admitted_online_route
    real_close_pin = pin_type.close
    real_connect = socket.socket.connect
    real_send = socket.socket.sendall
    real_recheck = ppr.PolicyRequestAdmission.recheck
    real_settle = stores.AnswerStoreCustody.settle
    real_confirm = stores.AnswerStoreCustody._confirmed_clean

    def acquire_pin(owner, admission, originals, derived, *args, **kwargs):
        opened = real_acquire(owner, admission, originals, derived, *args, **kwargs)
        assert owner.state == "ACTIVE" and owner.op.end is end is admission.end
        assert admission.request_id == REQUEST_ID
        assert owner.originals is originals and owner.derived is derived
        if route != "raw":
            assert admission is envelope
        assert owner.op.owner.fds
        pins.append((owner, admission))
        return opened

    def connect(stream, path):
        if stream.family != socket.AF_UNIX or path != str(client._socket_path):
            return real_connect(stream, path)
        assert pins[0][0].state == "ACTIVE"
        connects.append(stream)
        if case == "same-word":
            raise PermissionError(errno.EACCES, "bounded connect fault")
        if case == "short-timeout":
            assert stream.gettimeout() < end - time.monotonic()
            raise TimeoutError("bounded connect timeout")
        if case == "unrelated":
            raise ValueError("bounded unrelated connect fault")
        try:
            return real_connect(stream, path)
        except OSError as exc:
            connect_errors.append(exc.errno)
            phases.append("connect-refused")
            if case == "primary-interruption":
                raise interruption
            raise

    def send(stream, data):
        if case == "send-fault" and stream in connects:
            raise OSError(errno.ENOENT, "bounded request write fault")
        return real_send(stream, data)

    def close_pin(owner):
        real_close_pin(owner)
        if pins and owner is pins[0][0]:
            assert owner.state == "CLOSED" and not owner.op.owner.fds
            phases.append("pin-closed")
            if case == "pin-close":
                raise OSError("bounded pin closure fault")
            if case == "policy-changed":
                _publish_selection(policy_root, 2, payload)
            if case == "binding-changed":
                object.__setattr__(pins[0][1], "request_id", "changed-id")

    def clock():
        if ((case == "expired-connect" and "connect-refused" in phases)
                or (case == "expired-after-pin" and "pin-closed" in phases)):
            return end
        if case == "expired-after-settle" and "settled" in phases:
            return end + 0.001
        return time.monotonic()

    def recheck(record, *, deadline_ms):
        if "pin-closed" not in phases:
            return real_recheck(record, deadline_ms=deadline_ms)
        assert record is pins[0][1].operation.admission and record._end is end
        assert 1 <= deadline_ms <= 25_000
        terminal_reads.append(counts["read_selection"])
        return real_recheck(record, deadline_ms=deadline_ms)

    def close_store(real_close, name):
        def close(store):
            held = pair if custody is None else custody.pair
            if held is None or store is not getattr(held, name):
                return real_close(store)
            phases.append(name)
            if name == "derived":
                if case in ("pair-release", "pending-pair") and not pending:
                    pending.append(held)
                    with store._read_guard:
                        return real_close(store)
                if case in ("interrupted-close", "primary-interruption"):
                    real_close(store)
                    raise close_interruption
            return real_close(store)

        return close

    def settle(held):
        assert held is custody and phases[-2:] == ["derived", "original"]
        if case == "uncertain-settlement":
            # The reserved observation remains false even when a later retry clears it.
            with monkeypatch.context() as fault:
                fault.setattr(held, "_confirmed_clean", lambda pair: False)
                confirmed = real_settle(held)
            assert confirmed is False and real_confirm(held.pair)
            held.retry_release()
            assert held.pair is None
            return confirmed
        confirmed = real_settle(held)
        phases.append("settled")
        if case == "binding-after-settle":
            object.__setattr__(envelope, "request_id", "changed-id")
        return confirmed

    dispatch = Mock(wraps=client.rerank)
    writes = Mock(wraps=client._send_all)
    downstream = (
        (pao.evidence_authority, "_prepare_answer_support_scope"),
        (pao.normal_answer, "compose_normal_evidence_answer"),
        (ar, "project_answer_result"),
        (paw, "stage_answer_response_wire"),
        (osa, "register_answer_citations_guarded_at_end"),
    )
    with ExitStack() as cleanup:
        cleanup.callback(transport.close)
        cleanup.callback(client.close)
        if case != "send-fault":
            assert transport.close()
        if case == "refused":
            # A bound non-listening Unix socket yields a real refused connect.
            stale = cleanup.enter_context(socket.socket(socket.AF_UNIX, socket.SOCK_STREAM))
            stale.bind(str(client._socket_path))
            cleanup.callback(client._socket_path.unlink)
        monkeypatch.setattr(socket.socket, "connect", connect)
        monkeypatch.setattr(socket.socket, "sendall", send)
        monkeypatch.setattr(pin_type, "_acquire_admitted_online_route", acquire_pin)
        monkeypatch.setattr(pin_type, "close", close_pin)
        monkeypatch.setattr(pao, "time", SimpleNamespace(monotonic=clock))
        monkeypatch.setattr(par, "time", SimpleNamespace(monotonic=clock))
        monkeypatch.setattr(ppr.PolicyRequestAdmission, "recheck", recheck)
        monkeypatch.setattr(stores._OriginalStore, "close",
                            close_store(stores._OriginalStore.close, "original"))
        monkeypatch.setattr(stores._DerivedStore, "close",
                            close_store(stores._DerivedStore.close, "derived"))
        monkeypatch.setattr(stores.AnswerStoreCustody, "settle", settle)
        monkeypatch.setattr(client, "rerank", dispatch)
        monkeypatch.setattr(client, "_send_all", writes)
        forbidden = [Mock(side_effect=AssertionError(name)) for _, name in downstream]
        for (module, name), witness in zip(downstream, forbidden, strict=True):
            monkeypatch.setattr(module, name, witness)
        generator = Mock(side_effect=AssertionError("synthetic generator was reached"))
        args = dict(end=end, generator=generator, grants=envelope.operation.admission.grants,
                    composition=composition, plan=plan, annotation_owner=annotation_owner,
                    address_owner=address_owner)

        def run():
            if route == "raw":
                return _run_route(fx, d, reader, **args)
            return _run_route_admitted(fx, d, envelope=envelope, store_pair=pair,
                                       store_custody=custody, **args)

        if status is None:
            expected = interruption if case == "primary-interruption" else close_interruption
            with pytest.raises(type(expected)) as caught:
                run()
            assert caught.value is expected
        else:
            wire = run()
            code, message = {
                503: ("profile-unavailable", "serving profile unavailable"),
                504: ("deadline-exceeded", "deadline exceeded"),
                500: ("route-internal", "internal route failure"),
            }[status]
            assert wire == prw.RouteRefusalWire(status, code, message, REQUEST_ID, None)
            document = prw.render_refusal_document(wire, REQUEST_ID, BYTE_CEILING)
            assert document.status == status
            assert document.body == json.dumps(
                dict(code=code, message=message, request_id=REQUEST_ID),
                ensure_ascii=False, separators=(",", ":"),
            ).encode("utf-8")

        (pin, admission), = pins
        assert pin.state == "CLOSED" and phases.count("pin-closed") == 1
        call, = dispatch.call_args_list
        request, dispatch_end = call.args
        assert not call.kwargs and dispatch_end is end and request.request_id == REQUEST_ID
        assert request.pairs and all(item.query == DOC for item in request.pairs)
        stream, = connects
        assert stream.fileno() == -1
        if case == "send-fault":
            assert writes.call_count == 1 and not connect_errors
        else:
            writes.assert_not_called()
        if case == "refused":
            assert connect_errors == [errno.ECONNREFUSED]
        if "connect-refused" in phases and case != "refused":
            assert connect_errors == [errno.ENOENT]
        expect_terminal_read = case in (
            "absent", "refused", "policy-changed", "pair-release", "settled",
            "expired-after-settle", "binding-after-settle", "pending-pair",
            "uncertain-settlement", "interrupted-close",
        )
        assert len(terminal_reads) == expect_terminal_read
        if expect_terminal_read:
            assert counts["read_selection"] == terminal_reads[0] + 1
        assert admission.operation.admission._invalid is (case == "policy-changed")
        generator.assert_not_called()
        for witness in forbidden:
            witness.assert_not_called()
        assert address_owner.remaining == 1 and address_owner._entries == prior
        assert os.path.samestat(os.fstat(d["store"]._fd), borrowed_original)
        assert not d["derived"]._closed

        if route in ("pair", "custody"):
            assert phases[:4] == ["connect-refused", "pin-closed", "derived", "original"]
        if custody is not None:
            assert not custody._reservation.locked()
            assert custody.pair is (pending[0] if case == "pending-pair" else None)
        if pending:
            held, = pending
            assert held.original._closed and not held.derived._closed and held.derived._owner.fds
            if custody is not None:
                custody.retry_release()
                assert custody.pair is None
            else:
                held.release()
            assert held.derived._closed and not held.derived._owner.fds
