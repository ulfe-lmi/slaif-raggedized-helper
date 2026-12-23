"""Private guarded gateway consumer for one approved, request-local
evidence citation pack (PAR-013-PACK-GENERATION-CONSUMER-A).

The fixed private entry (``private_evidence_generation.generate_evidence_answer``)
serves the 013 evidence handoff over the reviewed pieces: the approved
request-local citation pack (``evidence_citation_pack``), the actual
reviewed ``GatewayGenerator.generate_guarded`` entry under the owner's
one established absolute monotonic end, and the reviewed request-local
citation registry.  Authenticated requests and the public API are
objective 014.

The positive fixture uses real synthetic original loading (the shared
staged-enriched world, the actual held pin and the real bounded
original excerpt seam, reused unchanged from the reviewed original
excerpt and citation pack suites), the approved pack and the owned
gateway recorder, and independently asserts the exact
question/history/ordered original evidence text and IDs, the
configured output reserve, one observed guarded dispatch, and a
response whose cited reference is the exact original registry record.
The same payload with rendered capacity one unit lower produces zero
POSTs; admission changing before exposure produces zero POSTs with no
guard-after stage; a guard change after the scoped read or model
completion releases no content; a deterministic owner-clock crossing
the end after the after-completion guard and one crossing during the
bounded interpretation step (returned-citation validation) each post
once and release nothing; a malformed terminal output releases no
partial answer, including a valid UTF-8 JSON wire reply whose decoded
answer field is not strictly UTF-8 encodable for delivery (an escaped
lone surrogate, the same fixed typed result refusal); and an unknown
short ID or a model-supplied structured path refuses typed.  All
synthetic and offline: the owned loopback and the cached synthetic
native fixture are the only execution; the consumer starts no worker
and loads no model package or weights.  Baseline NOT_RUN. DHA NONE.
"""
import json
import sys
import time as _time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

from test_gateway_rendered_budget_witness import (  # noqa: E402
    MODEL,
    RESPONSES_PATH,
    SYNTHETIC_BUILD,  # noqa: F401
    POLICY,  # noqa: F401
    _guarded_generator,
    count_units,
    expected_payload,
    gateway_backend_fingerprint,
    loopback_scenario,
    make_config,
    make_observe,
    owner_end,
)
from test_source_evidence import (  # noqa: E402
    excerpt_world,  # noqa: F401
    _acquire,
    _authority,
    _expose,
    _hit,
    _provider,
    _stage,
)

from slaif_raggedized_helper import (  # noqa: E402
    evidence_citation_pack as ecp,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_evidence_generation as pegen,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper.schema import (  # noqa: E402
    GeneratorPurpose,
    GeneratorRequest,
    ModelIdentity,
    TextItem,
)

REQUEST_ID = "peg-013-evidence-consumer-a"
QUESTION = "What does the guide say about startup?"
HISTORY = (("user", "First tell me the general rule."),)
RESERVE = 16
DEADLINE = 30.0
ANSWER_TEXT = "The guide requires care at startup."
ANSWERED_JSON = json.dumps(
    {"status": "answered", "answer": ANSWER_TEXT, "citations": ["E1", "E2"]},
    separators=(",", ":"),
)
INSUFFICIENT_JSON = json.dumps(
    {"status": "insufficient-evidence", "citations": []},
    separators=(",", ":"),
)


def _setup(d, root, tmp_path):
    """The staged world, the held pin, two real seam excerpts in an
    order different from block order, and the approved request-local
    pack over them."""
    final = _stage(d, root)
    observation = [__import__("test_contextualization_owned_reuse").POLICY]
    owner = _acquire(d, root, final, observation)
    assert owner.state == "ACTIVE"
    fragment = d["fragment"]
    hit_tail = _hit(d, start=fragment.start + 12, end=fragment.start + 24)
    hit_full = _hit(d, start=fragment.start, end=fragment.start + 24)
    ex_tail = _expose(d, root, owner, _provider([_authority(d)]), hit_tail)
    ex_full = _expose(d, root, owner, _provider([_authority(d)]), hit_full)
    source = catalog.load_retained_enriched_catalog(
        owner, d["store"], d["derived"], str(root))
    pack = ecp.build_evidence_citation_pack(
        (ex_tail, ex_full), final, source.catalog_id, REQUEST_ID)
    return owner, final, source.catalog_id, ex_tail, ex_full, pack


def _make_guard(refuse_stage=None):
    stages = []

    def guard(stage, pack):
        stages.append((stage, pack))
        return stage != refuse_stage

    guard.stages = stages
    return guard


def _rendered_request(question, history, ex_tail, ex_full):
    """The fixture's independent re-render of the consumer request."""
    tail = ex_tail.excerpt_bytes.decode("utf-8", errors="strict")
    full = ex_full.excerpt_bytes.decode("utf-8", errors="strict")
    evidence = f"Evidence:\n[E1] {tail}\n[E2] {full}"
    items = [TextItem(text=question)]
    items.extend(
        TextItem(text=f"[history:{role}] {text}")
        for role, text in history)
    items.append(TextItem(text=evidence))
    return GeneratorRequest(
        request_id=REQUEST_ID,
        purpose=GeneratorPurpose.ANSWER,
        items=items,
        model=ModelIdentity(name=MODEL),
        max_output_tokens=RESERVE,
        deadline_seconds=DEADLINE,
        instructions=pegen.EVIDENCE_INSTRUCTIONS,
    ), evidence


def _gateway(srv, question, history, ex_tail, ex_full, *, delta=0, clock=None):
    """One owned recorder + guarded generator at the exact-fit rendered
    capacity (plus the stated delta), on the owner's clock when given."""
    config = make_config(srv.url)
    request, _ = _rendered_request(question, history, ex_tail, ex_full)
    expected = expected_payload(request, config)
    units = count_units(expected)
    capacity = units + RESERVE + delta
    fp = gateway_backend_fingerprint(config.route)
    observe, calls, counts = make_observe(capacity, fp)
    generator = _guarded_generator(
        config, observe=observe, capacity=capacity, clock=clock)
    return generator, calls, counts, units, expected


class _SteppingClock:
    """One deterministic owner clock: a fixed now that the fixture can
    advance (the owner's boundary crossing)."""

    def __init__(self, base=None):
        self._now = base if base is not None else _time.monotonic()
        self.samples = 0

    def __call__(self):
        self.samples += 1
        return self._now

    def advance(self, seconds):
        self._now += seconds


class _CrossingRegistry:
    """One transparent fixture interposition on the pack's internal
    registry: every call delegates unchanged, and the shared owner
    clock advances when a non-empty proposal is validated (the
    consumer's bounded interpretation step; the pre-dispatch binding
    passes the empty proposal and never advances)."""

    def __init__(self, inner, clock):
        self._inner = inner
        self._clock = clock
        self.validations = 0

    @property
    def request_id(self):
        return self._inner.request_id

    @property
    def pack_id(self):
        return self._inner.pack_id

    @property
    def short_ids(self):
        return self._inner.short_ids

    def allocate(self):
        return self._inner.allocate()

    def validate_returned(self, request_id, pack_id, citation_ids):
        if citation_ids:
            self.validations += 1
            self._clock.advance(60.0)
        return self._inner.validate_returned(request_id, pack_id,
                                             citation_ids)


def _incomplete_scenario(server):
    """One owned recorder whose terminal response is an unfinished
    generation (top-level status incomplete, no output items)."""

    def scenario(h, r):
        if r.path == RESPONSES_PATH:
            h._send_json(
                200,
                __import__("test_gateway_rendered_budget_witness")
                .completed_json([], status="incomplete"))
        else:
            h._send_json(404, {"error": {"message": "no such path"}})

    return server(scenario)


def test_answered_releases_exact_registry_records_and_single_dispatch(
    excerpt_world, tmp_path, server  # noqa: F811
):
    d = excerpt_world
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    owner, final, cat, ex_tail, ex_full, pack = _setup(d, root, tmp_path)

    guard = _make_guard()
    srv = loopback_scenario(server, answer_text=ANSWERED_JSON)
    generator, calls, counts, units, expected = _gateway(
        srv, QUESTION, HISTORY, ex_tail, ex_full)

    result = pegen.generate_evidence_answer(
        question=QUESTION,
        history=HISTORY,
        pack=pack,
        request_id=REQUEST_ID,
        generator=generator,
        release_guard=guard,
        operation_end=owner_end(30.0),
        output_reserve=RESERVE,
        deadline_seconds=DEADLINE,
    )
    # The released answer and the registry-owned verified citations:
    # each association is the exact original registry record and its
    # evidence the corresponding original record in proposal order.
    assert type(result) is pegen.EvidenceAnswer
    assert result.answer == ANSWER_TEXT
    assert len(result.citations) == 2
    alloc = pack.allocate()
    assert result.citations[0].association == alloc[0]
    assert result.citations[1].association == alloc[1]
    assert [c.association.short_id for c in result.citations] == ["E1", "E2"]
    assert result.citations[0].evidence is ex_tail
    assert result.citations[1].evidence is ex_full
    # One observed guarded dispatch carrying the exact payload.
    assert srv.count(RESPONSES_PATH) == 1
    assert srv.requests[0].body == expected
    doc = json.loads(srv.requests[0].body)
    # The configured output reserve, the fixed server instructions and
    # the exact question, history and ordered original evidence text
    # with the allocated IDs.
    assert doc["max_output_tokens"] == RESERVE
    assert doc["instructions"] == pegen.EVIDENCE_INSTRUCTIONS
    content = doc["input"][0]["content"]
    _, evidence = _rendered_request(QUESTION, HISTORY, ex_tail, ex_full)
    assert [part["text"] for part in content] == [
        QUESTION,
        "[history:user] First tell me the general rule.",
        evidence,
    ]
    # One fresh observation bound to this exact render attempt.
    assert len(calls) == 1
    assert calls[0][0] == expected
    assert counts == [(units, 0)]
    # The trusted guard checked the pack at both fixed stages, in
    # order, with the exact pack.
    assert [(stage, p is pack) for stage, p in guard.stages] == [
        ("before_exposure", True),
        ("after_completion", True),
    ]
    owner.close()
    assert owner.state == "CLOSED"


def test_zero_dispatch_and_no_release_controls(
    excerpt_world, tmp_path, server  # noqa: F811
):
    d = excerpt_world
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    owner, final, cat, ex_tail, ex_full, pack = _setup(d, root, tmp_path)

    # The same payload with rendered capacity one unit lower: the
    # guarded entry observes, refuses the total before dispatch and
    # releases a provider failure with zero POSTs.
    srv = loopback_scenario(server, answer_text=ANSWERED_JSON)
    generator, calls, _, _, _ = _gateway(
        srv, QUESTION, HISTORY, ex_tail, ex_full, delta=-1)
    result = pegen.generate_evidence_answer(
        question=QUESTION,
        history=HISTORY,
        pack=pack,
        request_id=REQUEST_ID,
        generator=generator,
        release_guard=_make_guard(),
        operation_end=owner_end(30.0),
        output_reserve=RESERVE,
        deadline_seconds=DEADLINE,
    )
    assert type(result) is pegen.EvidenceProviderFailure
    assert result.reason == "provider-failed"
    assert srv.count(RESPONSES_PATH) == 0

    # Admission changing before exposure: the guard refuses, no
    # generation starts, zero POSTs and no after-completion stage.
    guard = _make_guard(refuse_stage="before_exposure")
    srv2 = loopback_scenario(server, answer_text=ANSWERED_JSON)
    generator2, calls2, _, _, _ = _gateway(
        srv2, QUESTION, HISTORY, ex_tail, ex_full)
    with pytest.raises(pegen.EvidenceGenerationRefused) as error:
        pegen.generate_evidence_answer(
            question=QUESTION,
            history=HISTORY,
            pack=pack,
            request_id=REQUEST_ID,
            generator=generator2,
            release_guard=guard,
            operation_end=owner_end(30.0),
            output_reserve=RESERVE,
            deadline_seconds=DEADLINE,
        )
    assert error.value.reason == "guard"
    assert srv2.count(RESPONSES_PATH) == 0
    assert calls2 == []
    assert [stage for stage, _ in guard.stages] == ["before_exposure"]

    # A malformed or already spent end refuses before any exposure.
    for bad_end in ("30", 0.0, owner_end(-1.0)):
        with pytest.raises(pegen.EvidenceGenerationRefused) as error:
            pegen.generate_evidence_answer(
                question=QUESTION,
                history=HISTORY,
                pack=pack,
                request_id=REQUEST_ID,
                generator=generator2,
                release_guard=_make_guard(),
                operation_end=bad_end,
                output_reserve=RESERVE,
                deadline_seconds=DEADLINE,
            )
        assert error.value.reason == "end"
    assert srv2.count(RESPONSES_PATH) == 0
    owner.close()
    assert owner.state == "CLOSED"


def test_post_dispatch_outcomes_and_citation_failures(
    excerpt_world, tmp_path, server  # noqa: F811
):
    d = excerpt_world
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    owner, final, cat, ex_tail, ex_full, pack = _setup(d, root, tmp_path)

    def call(*, answer=None, request_id=REQUEST_ID, refuse_stage=None,
             guard=None, clock=None, incomplete=False):
        if incomplete:
            srv = _incomplete_scenario(server)
        else:
            srv = loopback_scenario(server, answer_text=answer)
        generator, calls, _, _, _ = _gateway(
            srv, QUESTION, HISTORY, ex_tail, ex_full, clock=clock)
        if guard is None:
            guard = _make_guard(refuse_stage=refuse_stage)
        if clock is None:
            end = owner_end(30.0)
        else:
            end = clock() + 30.0
        try:
            outcome = pegen.generate_evidence_answer(
                question=QUESTION,
                history=HISTORY,
                pack=pack,
                request_id=request_id,
                generator=generator,
                release_guard=guard,
                operation_end=end,
                output_reserve=RESERVE,
                deadline_seconds=DEADLINE,
                clock=clock,
            )
        except (pegen.EvidenceGenerationRefused,
                pegen.EvidenceCitationFailure) as error:
            outcome = error
        return srv, guard, calls, outcome

    # Admission changing after the scoped read / model completion: the
    # POST happened, but no content is released.
    srv, guard, _, outcome = call(
        answer=ANSWERED_JSON, refuse_stage="after_completion")
    assert srv.count(RESPONSES_PATH) == 1
    assert type(outcome) is pegen.EvidenceGenerationRefused
    assert outcome.reason == "release"
    assert [stage for stage, _ in guard.stages] == [
        "before_exposure", "after_completion"]

    # A guard that returns true after the end does not release an
    # answer: one deterministic owner-clock crossing at the
    # after-completion stage, one POST, no result release.
    clock = _SteppingClock()

    def crossing_guard(stage, pack):
        crossing_guard.stages.append(stage)
        if stage == "after_completion":
            clock.advance(60.0)
        return True

    crossing_guard.stages = []
    srv, guard, _, outcome = call(
        answer=ANSWERED_JSON, guard=crossing_guard, clock=clock)
    assert srv.count(RESPONSES_PATH) == 1
    assert type(outcome) is pegen.EvidenceGenerationRefused
    assert outcome.reason == "end"
    assert crossing_guard.stages == ["before_exposure", "after_completion"]

    # The owner clock crossing the end during the bounded
    # interpretation step (returned-citation validation): one POST,
    # nothing released.  The final owner-end check immediately before
    # releasing the fully interpreted result refuses; the empty
    # pre-dispatch binding proposal never advances the clock.
    clock2 = _SteppingClock()
    inner_registry = pack._registry
    crossing = _CrossingRegistry(inner_registry, clock2)
    object.__setattr__(pack, "_registry", crossing)
    try:
        srv, guard, _, outcome = call(answer=ANSWERED_JSON, clock=clock2)
    finally:
        object.__setattr__(pack, "_registry", inner_registry)
    assert srv.count(RESPONSES_PATH) == 1
    assert type(outcome) is pegen.EvidenceGenerationRefused
    assert outcome.reason == "end"
    assert [stage for stage, _ in guard.stages] == [
        "before_exposure", "after_completion"]
    assert crossing.validations == 1

    # An unfinished generation remains distinct from a provider
    # failure and an end refusal.
    srv, guard, _, outcome = call(answer=ANSWERED_JSON, incomplete=True)
    assert srv.count(RESPONSES_PATH) == 1
    assert type(outcome) is pegen.EvidenceProviderFailure
    assert outcome.reason == "provider-incomplete"
    assert [stage for stage, _ in guard.stages] == [
        "before_exposure", "after_completion"]

    # A malformed terminal output releases no partial answer:
    # truncated JSON, an extra top-level path field, a model-supplied
    # structured citation entry with a path, a duplicate JSON field,
    # an insufficient result with any other citation shape than the
    # exact empty list, an answered result with no approved ID, and a
    # valid UTF-8 JSON wire reply whose decoded answer field is not
    # strictly UTF-8 encodable for delivery (an escaped lone
    # surrogate: the same fixed typed result refusal).
    for bad_output in (
        ANSWERED_JSON[:-1],  # truncated JSON
        json.dumps({"status": "answered", "answer": ANSWER_TEXT,
                    "citations": ["E1"],
                    "path": "/v1/sources/foreign"}),  # extra field
        json.dumps({"status": "answered", "answer": ANSWER_TEXT,
                    "citations": [{"id": "E1",
                                   "path": "/v1/sources/foreign"}]}),
        ('{"status": "answered", "answer": "%s", "citations": '
         '["E1"], "citations": []}' % ANSWER_TEXT),  # duplicate field
        '{"status": "answered", "answer": "ok \\ud800", '
        '"citations": ["E1"]}',  # decoded answer not strictly UTF-8 encodable
        json.dumps({"status": "insufficient-evidence",
                    "citations": ["E1"]}),
        json.dumps({"status": "answered", "answer": ANSWER_TEXT,
                    "citations": []}),
    ):
        _, _, _, outcome = call(answer=bad_output)
        assert type(outcome) is pegen.EvidenceGenerationRefused
        assert outcome.reason == "result"

    # An unknown short ID is a typed returned-citation failure.
    _, _, _, outcome = call(answer=json.dumps(
        {"status": "answered", "answer": ANSWER_TEXT,
         "citations": ["E9"]}, separators=(",", ":")))
    assert type(outcome) is pegen.EvidenceCitationFailure
    assert outcome.reason == "unknown-id"

    # A request identity mismatched to the pack's registry is a typed
    # returned-citation failure proven by the existing exact adapter
    # binding before any guard, rendering or dispatch: no guard calls,
    # zero observations and zero POSTs for the otherwise-valid pack.
    srv, guard, calls, outcome = call(
        answer=ANSWERED_JSON, request_id="peg-013-other-request")
    assert type(outcome) is pegen.EvidenceCitationFailure
    assert outcome.reason == "request-mismatch"
    assert guard.stages == []
    assert calls == []
    assert srv.count(RESPONSES_PATH) == 0

    # The explicit insufficient outcome (the exact empty citation
    # list) is distinct from a provider failure and a citation
    # failure.
    srv, _, _, outcome = call(answer=INSUFFICIENT_JSON)
    assert srv.count(RESPONSES_PATH) == 1
    assert type(outcome) is pegen.EvidenceInsufficient
    assert outcome.reason == "insufficient-evidence"
    owner.close()
    assert owner.state == "CLOSED"
