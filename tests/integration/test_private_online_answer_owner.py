"""Focused bounded answer-owner composition witnesses (objective 014).

Seven separate bounded integration witnesses over the reviewed private
bounded answer owner (``private_online_answer_owner._execute_admitted_online_answer_owner``)
under the real already admitted ANSWER envelope, on the reusable
retained proof world (``test_private_evidence_retained_fixture.retained_proof_world``):
the one guarded enriched pin start owned by the owner over the exact
selected pointer and generation, the reviewed admitted retained query
at the same original end, the reviewed answer-support preparation for
the same provider scope and the genuine normal retained evidence
answer over the held snapshot, projected together by the existing
answer result projector and, for the answered case, released in the
private answer handoff holding the exact validated answer and the
approved exact pack under the live verified admission.  The exact
factory envelope, the request's question, typed history, bounded
response language and typed narrowing bind the whole operation, and
only the trusted serving declarations supply the stores, encoder,
rerank composition, evidence budgets and the verified loopback
gateway consumer.

Each witness is one heavy test node, run as its own bounded group:
the narrowed supported answer with the real pack and ordered citation
bytes, the actual request language/history and the exact source
linkage, the distinct insufficient outcome with no generation
started, the typed provider failure over the real exchange, the
refusal whose original end is observed crossed at the final cut only
after the genuine owned closure, the refusal whose live operation
carries another genuinely admitted same-request and same-end
operation's admission at the terminal cut, the refusal whose
original end is observed crossed during the complete handoff staging
after the real gateway call, and the fixed content-free refusal
of a malformed serving input with zero downstream work.  The legacy
fixture pin is closed before every witness so the guarded owner pin
never coexists with it, and the owned pin closes exactly once on
every witness.  All synthetic and offline: the owned 127.0.0.1
loopback and the cached synthetic native fixture are the only
execution.  Baseline NOT_RUN.  DHA NONE.
"""
import json
import time
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_private_citation_source import (  # noqa: E402
    SUPPLIED,
    VERIFIER,
    _counts,
    _install_policy,
    _publish_selection,
    _reader,
)
from test_private_online_query_pin import (  # noqa: E402
    _install_counting,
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
    retained_proof_world,  # noqa: F401
    REASON_EXPANSION,
    support_world,  # noqa: F401
)

from slaif_raggedized_helper import (  # noqa: E402
    evidence_original_support as eos,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_evidence_answer as normal_answer,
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
    private_online_request_body as rob,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_route_admission as pra,
)
from slaif_raggedized_helper import (  # noqa: E402
    provenance_records as p,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_pin as pin,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_result_ordering as ordering,
)

ANSWER_OPERATIONS = ("answer", "sources:read")
FULL_OPERATIONS = ("answer", "search", "sources:read")
ANSWER_PRINCIPAL = ("aoo-answer", VERIFIER, FULL_OPERATIONS,
                    ("ctx",), ("1",), ("internal",))
DOC = "na\u00efve"
MODES = frozenset({"contextual_hybrid_reranked", "lexical"})
LANGUAGES = frozenset({"sl", "en"})
MAX_RESULT_COUNT = 10
RENDER_CAPACITY = 1024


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


def _policy_world(tmp_path, monkeypatch, name, principal, documents):
    # One genuine current-policy world: the real current-policy writer
    # installs the exact admitted wire bytes at their immutable digest
    # name, the trusted-writer selection publication names generation
    # one, and the trusted reader with its exact phase counting is
    # returned.
    root, payload = _install_policy(tmp_path, name, [principal], documents)
    _publish_selection(root, 1, payload)
    reader = _reader(root)
    counts = _counts()
    _install_counting(monkeypatch, reader, counts)
    return root, payload, reader, counts


def _answer_doc(question=DOC, **overrides):
    # The admitted answer request: the world's exact question, the
    # typed conversational history and the explicit bounded supported
    # response language, over the configured contextual-hybrid mode.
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


def _counted_close(monkeypatch, closes):
    real_close = pin.PinOwner.close

    def counted(self):
        closes.append(self.state)
        return real_close(self)

    monkeypatch.setattr(pin.PinOwner, "close", counted)


def _late_observation(monkeypatch, closes, end):
    # The owned closure completes for real under the ordinary
    # original end; only after that genuine close does the owner's
    # one local deadline observation cross the original end at the
    # final cut - a bounded one-shot owner-local clock jump that
    # restores the real clock on its first call - so the genuine
    # gateway completion precedes the observed expiry.
    real_close = pin.PinOwner.close
    real_monotonic = time.monotonic

    def jumped():
        setattr(time, "monotonic", real_monotonic)
        return end + 0.001

    def late(self):
        closes.append(self.state)
        result = real_close(self)
        setattr(time, "monotonic", jumped)
        return result

    monkeypatch.setattr(pin.PinOwner, "close", late)


def _character_count(sequence):
    # The trusted count operation: the strict UTF-8 character count of
    # the complete exact ordered candidate evidence sequence.
    return sum(len(text) for group in sequence for text in group)


def _generator(server, answer_text, capacity):
    # One owned recorder + guarded generator at the supplied rendered
    # capacity, over the owned loopback scenario.
    srv = loopback_scenario(server, answer_text=answer_text)
    config = make_config(srv.url)
    fp = gateway_backend_fingerprint(config.route)
    observe, calls, counts = make_observe(capacity, fp)
    generator = _guarded_generator(config, observe=observe, capacity=capacity)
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


def _run(fx, admission, *, count=1, budget=10000, generator,
         grants=GRANTS_OK, encoder_arg=None, composition=None,
         support_plan=None, annotation_owner=None):
    # The one private bounded answer-owner composition over the fixture
    # stores, root and encoder; an omitted encoder takes the fixture
    # value, while an explicit sentinel is forwarded as the exact
    # malformed input.  An omitted composition takes the fixture's
    # prepared bound state, while a witness's fresh bound state is
    # carried through unchanged.
    # Omitted support inputs take the fixture's prepared values.
    d = fx["world"]
    encoder = fx["encoder"] if encoder_arg is None else encoder_arg
    comp = fx["composition"] if composition is None else composition
    plan = fx["plan"] if support_plan is None else support_plan
    owner_decl = (fx["annotation_owner"]
                  if annotation_owner is None else annotation_owner)
    return pao._execute_admitted_online_answer_owner(
        admission,
        d["store"],
        d["derived"],
        str(fx["root"]),
        encoder,
        composition=comp,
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
        annotation_owner=owner_decl,
    )


def _fresh_rerank(tmp_path, name, definition, runtime):
    # One fresh separately scoped fixed trusted setup for one witness:
    # the owned private socket, the warmed bound client and the
    # prepared bound state at the exact trusted route request ID.
    # The owner's single retained-query dispatch is admitted by this
    # client alone, so each dispatching witness takes its own.
    root = tmp_path / name
    root.mkdir(mode=0o700)
    (_troot, _collaborator, transport, client, composition) = (
        _transport_setup(root, definition, runtime))
    return transport, client, composition


def _bind_support_authority(monkeypatch, owners, admission):
    # The reviewed answer-support preparation releases the witness's
    # admission's one stable checked grants object at every stage, and
    # the guarded pin start's verified partition load re-proves every
    # retained owner under that same checked reference, so the trusted
    # request-owned contextual builders must all carry the admission's
    # stable checked value for this witness (the restrictions stay
    # absent on both sides, and no other builder reference changes).
    stable = admission.operation.admission.grants
    for declaration in owners:
        monkeypatch.setattr(declaration.builder, "_grants", stable)


def _witness_world(retained_proof_world, tmp_path, monkeypatch):  # noqa: F811
    # The held publication's exact admitted membership, captured
    # before the legacy fixture pin is released so the guarded owner
    # pin never coexists with the witness's own acquisition, plus one
    # genuine current-policy world for the witness's fresh owned
    # acquisition and the exact support unit over the fixture's b3
    # contributor - the extended contributor row, whose own accepted
    # support reference anchors the coherent unit with the bound
    # distant neighbor and its retained link, and whose row's
    # verified complete contextualization owner is the support
    # authority.
    fx = retained_proof_world
    d = fx["world"]
    entries = tuple(fx["owner"].value.data.membership.entries)
    fx["owner"].close()
    assert fx["owner"].state == "CLOSED"
    documents = _policy_documents(entries)
    _policy_root, _payload, reader, _counts = _policy_world(
        tmp_path, monkeypatch, "policy-answer", ANSWER_PRINCIPAL,
        documents)
    plan = eos.SupportPlan(
        support=d["support_b3"],
        neighbors=(d["chunk_b0"],),
        links=(d["link_b3"],),
        expansion_reason=REASON_EXPANSION,
    )
    annotation_owner = d["owners_by_name"]["b3"]
    definition = fx["composition"].definition
    runtime = fx["composition"].runtime
    return fx, d, reader, plan, annotation_owner, definition, runtime


ANSWERED_JSON = json.dumps(
    {"status": "answered", "answer": "synthetic answer",
     "citations": ["E1"]})


def test_answered_narrowed_supported_answer(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The narrowed supported answer with the real pack and ordered
    # citation bytes, the actual request language/history and the
    # exact source linkage; the private answer handoff holds the
    # projected candidate with the exact validated answer and the
    # approved exact pack under the live verified admission, the
    # guarded pin closes exactly once and the witness's fresh scoped
    # rerank setup is closed.
    fx, d, reader, plan, annotation_owner, definition, runtime = (
        _witness_world(retained_proof_world, tmp_path, monkeypatch))
    top_document = "x"
    top_block = d["alpha_block"].block_id
    end = time.monotonic() + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    assert type(admission) is pra.OnlineRouteAdmission
    assert admission.route is rob.OnlineRoute.ANSWER
    assert admission.request_id == REQUEST_ID
    assert admission.end == end
    assert admission.operation.required_operations == ANSWER_OPERATIONS
    record = admission.operation.admission
    assert record.principal_id == "aoo-answer"
    assert record.operations == FULL_OPERATIONS
    assert record._invalid is False
    srv, generator, _calls, _gcounts = _generator(server, ANSWERED_JSON,
                                                   RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p1", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    closes = []
    try:
        with monkeypatch.context() as cm:
            _counted_close(cm, closes)
            handoff = _run(fx, admission, generator=generator,
                           grants=stable,
                           composition=composition,
                           support_plan=plan,
                           annotation_owner=annotation_owner)
    finally:
        client.close()
        transport.close()
    assert closes == ["ACTIVE"]
    assert type(handoff) is pao.AnswerOwnerHandoff
    candidate = handoff.candidate
    assert type(candidate) is ar.AnswerResultCandidate
    assert candidate.kind == ar.KIND_ANSWERED
    assert candidate.request_id == REQUEST_ID
    assert candidate.snapshot_id == fx["final"]
    assert candidate.answer == "synthetic answer"
    assert candidate.stage_kind == ordering.KIND_RERANKED
    assert candidate.degradation_reason is None
    assert srv.count(RESPONSES_PATH) == 1
    # The exact validated answer and the approved exact pack are
    # held together with the candidate for the later bounded
    # server-owned address transaction.
    answer = handoff.answer
    assert type(answer) is normal_answer.NormalEvidenceAnswer
    assert answer.request_id == REQUEST_ID
    assert answer.snapshot_id == fx["final"]
    assert answer.admitted_total >= 1
    assert handoff.pack is answer.pack
    assert handoff.pack.snapshot_id == fx["final"]
    # The live already admitted envelope is verified through the
    # terminal check: the same admission, operation and record
    # objects, still un-latched under the original end.
    assert handoff.route_admission is admission
    assert handoff.operation is admission.operation
    assert handoff.record is record
    assert handoff.record._invalid is False
    assert handoff.record._end == end
    assert handoff.route_admission.end == end
    assert [c.short_id for c in candidate.citations] == ["E1"]
    cit = candidate.citations[0]
    assert cit.document_id == top_document
    assert cit.revision_id == d["rev_b"].revision_id
    assert cit.block_id == top_block
    # The server-derived source reference: bound to the exact admitted
    # revision and carrying the deterministic 64-hex span fingerprint.
    assert cit.source_path.startswith(
        f"/v1/sources/{d['rev_b'].revision_id}/spans/")
    assert len(cit.source_path.rsplit("/", 1)[-1]) == 64
    # The ordered citation bytes over the independent block text: the
    # exact first native span of the admitted alpha region, verified
    # against the fixture's independent neighbor-byte oracle.
    assert cit.start == d["alpha_start"]
    assert cit.end == d["alpha_start"] + 32
    assert (d["alpha_block"].text[cit.start:cit.end].encode("utf-8")
            == fx["oracle"]["neighbor_bytes"][:32])
    # The genuine terminal current policy still matches: the bound
    # record is not latched and the world stays intact.
    assert record._invalid is False


def test_answered_insufficient_withholds_generation(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The distinct insufficient outcome: the held snapshot has
    # evidence, but the bounded budget is under the admitted source
    # count, so no answer is fabricated and no generation starts.
    fx, d, reader, plan, annotation_owner, definition, runtime = (
        _witness_world(retained_proof_world, tmp_path, monkeypatch))
    end = time.monotonic() + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    srv, generator, _calls, _gc = _generator(server, ANSWERED_JSON,
                                             RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p2", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    try:
        candidate = _run(fx, admission, budget=1, generator=generator,
                         grants=stable,
                         composition=composition,
                         support_plan=plan,
                         annotation_owner=annotation_owner)
    finally:
        client.close()
        transport.close()
    assert type(candidate) is ar.InsufficientResultCandidate
    assert candidate.kind == ar.KIND_INSUFFICIENT
    assert candidate.request_id == REQUEST_ID
    assert candidate.snapshot_id == fx["final"]
    assert candidate.reason == packs.INSUFF_EVIDENCE
    assert candidate.citations == ()
    assert srv.count(RESPONSES_PATH) == 0


def test_answered_provider_failure_is_typed(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # The typed provider failure over the real exchange: the actual
    # provider establishes the fixed content-safe reason and the
    # guarded consumer releases no answer.
    fx, d, reader, plan, annotation_owner, definition, runtime = (
        _witness_world(retained_proof_world, tmp_path, monkeypatch))
    end = time.monotonic() + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    srv, generator, _calls, _gc = _failed_server(server)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p3", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    try:
        candidate = _run(fx, admission, generator=generator,
                         grants=stable,
                         composition=composition,
                         support_plan=plan,
                         annotation_owner=annotation_owner)
    finally:
        client.close()
        transport.close()
    assert type(candidate) is ar.ProviderFailureCandidate
    assert candidate.kind == ar.KIND_PROVIDER_FAILURE
    assert candidate.request_id == REQUEST_ID
    assert candidate.snapshot_id == fx["final"]
    assert candidate.reason == "provider-failed"
    assert srv.count(RESPONSES_PATH) == 1


def test_answered_end_crossed_at_final_cut_refuses(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # Refusal whose original end is observed crossed at the final
    # cut: the complete owned work - including the real gateway
    # exchange - completes under the ordinary original end and the
    # owned pin closes exactly once for real, and only after that
    # genuine close does the owner's one local deadline observation
    # cross the original end, so the genuine completion precedes the
    # observed expiry; the staged candidate is withheld, the route
    # authority is not latched and no partial value is released.
    fx, d, reader, plan, annotation_owner, definition, runtime = (
        _witness_world(retained_proof_world, tmp_path, monkeypatch))
    end = time.monotonic() + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    record = admission.operation.admission
    srv, generator, _calls, _gc = _generator(server, ANSWERED_JSON,
                                             RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p4", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    closes = []
    try:
        with monkeypatch.context() as cm:
            _late_observation(cm, closes, end)
            with pytest.raises(pao.OnlineAnswerOwnerError) as error:
                _run(fx, admission, generator=generator,
                     grants=stable,
                     composition=composition,
                     support_plan=plan,
                     annotation_owner=annotation_owner)
    finally:
        client.close()
        transport.close()
    assert error.value.args == ("private online answer owner refused",)
    assert error.value.__cause__ is None
    assert error.value.__context__ is None
    assert closes == ["ACTIVE"]
    assert srv.count(RESPONSES_PATH) == 1
    # The route authority is not latched and keeps the original end:
    # the terminal recheck was withheld by the observed expiry.
    assert record._invalid is False
    assert record._end == end


def test_answered_malformed_encoder_refuses_without_work(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # A malformed serving input refuses with zero downstream work:
    # the fixed content-free refusal before any namespace, policy,
    # provider or kernel work, and no released partial value.
    fx, d, reader, _plan, _owner, _definition, _runtime = (
        _witness_world(retained_proof_world, tmp_path, monkeypatch))
    end = time.monotonic() + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    srv, generator, _calls, _gc = _generator(server, ANSWERED_JSON,
                                             RENDER_CAPACITY)
    with pytest.raises(pao.OnlineAnswerOwnerError) as error:
        _run(fx, admission, generator=generator, encoder_arg="fixture")
    assert error.value.args == ("private online answer owner refused",)
    assert error.value.__cause__ is None
    assert error.value.__context__ is None
    assert srv.count(RESPONSES_PATH) == 0


def test_answered_other_operation_at_terminal_cut_refuses(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # Refusal whose live operation carries another genuinely admitted
    # same-request and same-end operation's admission at the
    # terminal cut: the complete owned work - including the real
    # gateway exchange - completes under the ordinary original end
    # and the owned pin closes exactly once for real, and only that
    # genuine close leaves the live operation carrying the other
    # operation's admission, so the envelope check before the
    # terminal observation refuses: the staged candidate is
    # withheld, the record is not latched and the terminal recheck
    # never runs.
    fx, d, reader, plan, annotation_owner, definition, runtime = (
        _witness_world(retained_proof_world, tmp_path, monkeypatch))
    end = time.monotonic() + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    record = admission.operation.admission
    operation = admission.operation
    # The second genuine factory admission: the same request and
    # the same original end, with its own legacy record.
    other_admission = _route_admission(_answer_doc(), reader, end)
    other_record = other_admission.operation.admission
    assert other_record is not record
    assert other_admission.request_id == REQUEST_ID
    assert other_admission.end == end
    assert other_record._end == end
    assert other_record._invalid is False
    srv, generator, _calls, _gc = _generator(server, ANSWERED_JSON,
                                             RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p5", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    closes = []
    real_close = pin.PinOwner.close

    def swapped_close(self):
        closes.append(self.state)
        result = real_close(self)
        # The bounded synthetic fault at the owned close: the live
        # operation carries the other operation's admission.
        object.__setattr__(operation, "admission", other_record)
        return result

    try:
        with monkeypatch.context() as cm:
            cm.setattr(pin.PinOwner, "close", swapped_close)
            with pytest.raises(pao.OnlineAnswerOwnerError) as error:
                _run(fx, admission, generator=generator,
                     grants=stable,
                     composition=composition,
                     support_plan=plan,
                     annotation_owner=annotation_owner)
    finally:
        client.close()
        transport.close()
    assert error.value.args == ("private online answer owner refused",)
    assert error.value.__cause__ is None
    assert error.value.__context__ is None
    assert closes == ["ACTIVE"]
    # The real exchange completed under the ordinary end, and the
    # live operation observed at the terminal cut carries the other
    # genuinely admitted operation's admission: the envelope check
    # before the terminal observation refused, the record is not
    # latched and keeps the original end.
    assert srv.count(RESPONSES_PATH) == 1
    assert operation.admission is other_record
    assert record._invalid is False
    assert record._end == end


def test_answered_expiry_during_handoff_staging_refuses(
        retained_proof_world, tmp_path, monkeypatch, server):  # noqa: F811
    # Refusal whose original end is observed crossed during the
    # complete handoff staging after the real gateway call: the
    # real clock runs everywhere until the genuine answer
    # composition returns the validated answer over the held
    # snapshot, and only after that genuine composition does the
    # owner-local clock jump once, crossing the original end at the
    # staging boundary before the candidate completes into the
    # private answer handoff: the real gateway exchange completed,
    # the owned pin closes exactly once for real, the staged
    # candidate is withheld and the record is not latched.
    fx, d, reader, plan, annotation_owner, definition, runtime = (
        _witness_world(retained_proof_world, tmp_path, monkeypatch))
    end = time.monotonic() + 30.0
    admission = _route_admission(_answer_doc(), reader, end)
    record = admission.operation.admission
    srv, generator, calls, _gc = _generator(server, ANSWERED_JSON,
                                            RENDER_CAPACITY)
    transport, client, composition = _fresh_rerank(
        tmp_path, "p6", definition, runtime)
    stable = admission.operation.admission.grants
    _bind_support_authority(monkeypatch, d["owners"], admission)
    closes = []
    real_close = pin.PinOwner.close
    real_monotonic = time.monotonic
    staged_flag = {}

    def counted(self):
        closes.append(self.state)
        return real_close(self)

    def jumped():
        if staged_flag.get("staged", False):
            setattr(time, "monotonic", real_monotonic)
            return end + 0.001
        return real_monotonic()

    real_compose = normal_answer.compose_normal_evidence_answer

    def flagged_compose(*args, **kwargs):
        result = real_compose(*args, **kwargs)
        staged_flag["staged"] = True
        return result

    try:
        with monkeypatch.context() as cm:
            cm.setattr(time, "monotonic", jumped)
            cm.setattr(normal_answer, "compose_normal_evidence_answer",
                       flagged_compose)
            cm.setattr(pin.PinOwner, "close", counted)
            with pytest.raises(pao.OnlineAnswerOwnerError) as error:
                _run(fx, admission, generator=generator,
                     grants=stable,
                     composition=composition,
                     support_plan=plan,
                     annotation_owner=annotation_owner)
    finally:
        client.close()
        transport.close()
    assert error.value.args == ("private online answer owner refused",)
    assert error.value.__cause__ is None
    assert error.value.__context__ is None
    # The real gateway exchange completed before the observed
    # expiry: one genuine observed completion over the real
    # exchange, and the owned pin closed exactly once for real.
    assert len(calls) == 1
    assert srv.count(RESPONSES_PATH) == 1
    assert closes == ["ACTIVE"]
    # The staging boundary refused before the handoff release: the
    # record is not latched and keeps the original end.
    assert record._invalid is False
    assert record._end == end
