"""Composed synthetic witness for the normal retained evidence answer
release path (PAR-013-GUARDED-ANSWER-FIXTURE-A).

One focused witness joins the independently reviewed
``private_evidence_release.build_release_guard`` with the actual
``private_evidence_generation.generate_evidence_answer`` and the real
``GatewayGenerator.generate_guarded`` entry on their exact trusted
inputs, over the guard donor's real two distinct retained original
documents (the reviewed ``dual_world`` fixture reused unchanged), the
approved citation pack owner and the existing owned loopback gateway
fixture:

- the focused witness holds one real active enriched pin and its
  verified catalog, creates the exact request-local pack over two
  approved original excerpts (one per contributor document), and uses
  one monotonic end for the bound generation request and the actual
  release guard; a genuine local gateway interaction observes only the
  expected ordered original evidence and produces a validated existing
  answer mapped through its exact short citation IDs, with the guard
  checking both contributors by the explicit received source identity
  at exposure and completion and the exact-size protected source read
  never performed by the guard;
- an otherwise identical request bound to a different shared request
  identity refuses typed before any guard call and any POST;
- a pre-exposure refusal on the second contributor (a changed current
  allowance at its first observation) starts no generation: zero POSTs
  and no after-completion stage;
- a successful peer response followed by a fresh second-contributor
  refusal at the after-completion guard releases neither answer nor
  citations, with the pin and the held value untouched.

The literal expected UTF-8 evidence bytes are kept independent of the
product render (the released original record bytes at the exact
character spans), and the real guard provider observations are
asserted at every boundary.  The separate full-render fit and
one-under conditions stay with the existing rendered budget test.  All
synthetic and offline: the owned 127.0.0.1 loopback and the cached
synthetic native fixture are the only execution; the witness starts no
worker, loads no model package or weights, qualifies no installed
model, tokenizer, runtime, public API or representative baseline, and
proves the end-to-end software transition between these two already
reviewed boundaries under a real retained fixture and current
observations.  Baseline NOT_RUN. DHA NONE.
"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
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
from test_parent_request_seam_composition import GRANTS_OK  # noqa: E402
from test_private_evidence_release import (  # noqa: E402
    dual_world,  # noqa: F401
    _acquire_owners,
)
from test_source_evidence import (  # noqa: E402
    GRANTS_DENIED,
    SPAN_CHARS,
    _exact_read_index,
    _provider,
    _read_trace,
)

from slaif_raggedized_helper import (  # noqa: E402
    evidence_citation_pack as ecp,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_evidence_generation as pegen,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_evidence_release as per,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_catalog as catalog,
)
from slaif_raggedized_helper import (  # noqa: E402
    source_evidence as se,
)
from slaif_raggedized_helper.schema import (  # noqa: E402
    GeneratorPurpose,
    GeneratorRequest,
    ModelIdentity,
    TextItem,
)

REQUEST_ID = "pega-013-guarded-answer-fixture-a"
QUESTION = "What do the two guides say at startup?"
HISTORY = (("user", "First tell me the general rule."),)
RESERVE = 16
DEADLINE = 30.0
ANSWER_TEXT = "Both guides require care at startup."
ANSWERED_JSON = json.dumps(
    {"status": "answered", "answer": ANSWER_TEXT, "citations": ["E1", "E2"]},
    separators=(",", ":"),
)


def _authority_for(d, name):
    revision = d["revision_" + name]
    return se.ExcerptAuthority(
        GRANTS_OK, None, name, revision.revision_id,
        d["scope_sha256_" + name])


def _setup(d):
    """The held pin, two real seam excerpts (one per contributor
    document) and the approved request-local pack over them, over the
    guard donor's real two distinct retained original documents."""
    root = d["root"]
    owner = _acquire_owners(d, root, d["final"], [v2.POLICY])
    assert owner.state == "ACTIVE"
    held = owner.check()
    excerpts = []
    for name in ("x", "y"):
        fragment = d["fragment_" + name]
        hit = se.OriginalHit(
            d["ordinal_" + name], d["revision_" + name].revision_id,
            d["scope_sha256_" + name], d["target_" + name].chunk_id,
            d["rep_" + name].representation_id,
            d["block_" + name].block_id,
            fragment.start, fragment.start + SPAN_CHARS)
        excerpts.append(_expose_doc(d, name, root, owner, hit))
    ex_x, ex_y = excerpts
    source = catalog.load_retained_enriched_catalog(
        owner, d["store"], d["derived"], str(root))
    pack = ecp.build_evidence_citation_pack(
        (ex_x, ex_y), d["final"], source.catalog_id, REQUEST_ID)
    return owner, held, source, ex_x, ex_y, pack


def _expose_doc(d, name, root, owner, hit):
    return se.expose_retained_original_excerpt(
        d["store"],
        d["derived"],
        str(root),
        owner,
        hit,
        _provider([_authority_for(d, name)]),
        end=owner_end(30.0),
    )


def _identity_provider(states):
    """The trusted observation provider selecting the current source
    by the supplied PackReleaseAdmission identity, never by invocation
    order: per-document state, counted."""
    calls = []
    counters = {}

    def provider(boundary, admission):
        document = admission.document_id
        calls.append((boundary, admission))
        index = counters.get(document, 0)
        counters[document] = index + 1
        return states[document][min(index, len(states[document]) - 1)]

    return provider, calls


def _rendered_request(ex_x, ex_y):
    """The fixture's independent re-render of the consumer request:
    the literal released original record bytes at the exact spans,
    independent of the product render."""
    tx = ex_x.excerpt_bytes.decode("utf-8", errors="strict")
    ty = ex_y.excerpt_bytes.decode("utf-8", errors="strict")
    evidence = (
        "Evidence:\n"
        f"[E1] version {json.dumps(ex_x.scope.version, ensure_ascii=True)} {tx}\n"
        f"[E2] version {json.dumps(ex_y.scope.version, ensure_ascii=True)} {ty}"
    )
    items = [TextItem(text=QUESTION)]
    items.extend(
        TextItem(text=f"[history:{role}] {text}")
        for role, text in HISTORY)
    items.append(TextItem(text=evidence))
    return GeneratorRequest(
        request_id=REQUEST_ID,
        purpose=GeneratorPurpose.ANSWER,
        items=items,
        model=ModelIdentity(name=MODEL),
        max_output_tokens=RESERVE,
        deadline_seconds=DEADLINE,
        # The fixed non-empty HISTORY of this fixture selects the
        # admitted follow-up trusted instruction bytes.
        instructions=pegen.EVIDENCE_INSTRUCTIONS_FOLLOWUP,
    ), evidence


def _gateway(srv, ex_x, ex_y):
    """One owned recorder + guarded generator at the exact-fit rendered
    capacity, over the independent literal render."""
    config = make_config(srv.url)
    request, _ = _rendered_request(ex_x, ex_y)
    expected = expected_payload(request, config)
    units = count_units(expected)
    capacity = units + RESERVE
    fp = gateway_backend_fingerprint(config.route)
    observe, calls, counts = make_observe(capacity, fp)
    generator = _guarded_generator(config, observe=observe,
                                   capacity=capacity)
    return generator, calls, counts, expected


def test_guarded_answer_release_path_over_one_held_pack(
    dual_world, monkeypatch, server  # noqa: F811
):
    d = dual_world
    reads = _read_trace(d, monkeypatch)
    owner, held, source, ex_x, ex_y, pack = _setup(d)
    try:
        # The literal expected UTF-8 evidence bytes, independently of
        # the product render: a verbatim substring of each admitted
        # source at the exact multi-codepoint character spans.
        assert ex_x.excerpt_bytes == d["block_x"].text[
            d["fragment_x"].start:d["fragment_x"].start + SPAN_CHARS
        ].encode("utf-8")
        assert ex_y.excerpt_bytes == d["block_y"].text[
            d["fragment_y"].start:d["fragment_y"].start + SPAN_CHARS
        ].encode("utf-8")
        pre = len(reads)
        # One monotonic end for the bound generation request and the
        # actual release guard.
        end = owner_end(60.0)
        ok_x = _authority_for(d, "x")
        ok_y = _authority_for(d, "y")
        denied_y = se.ExcerptAuthority(
            GRANTS_DENIED, None, "y",
            d["revision_y"].revision_id, d["scope_sha256_y"])

        # Phase 1: the genuine local gateway interaction over the
        # exact held pack: the guard checks both contributors by the
        # explicit received source identity at exposure and completion,
        # and the answer releases through the exact short citation IDs.
        provider, calls = _identity_provider(
            {"x": [ok_x], "y": [ok_y]})
        guard = per.build_release_guard(
            pin_owner=owner,
            held_value=held,
            catalog_id=source.catalog_id,
            pack=pack,
            operation_end=end,
            authorization_provider=provider,
        )
        srv = loopback_scenario(server, answer_text=ANSWERED_JSON)
        generator, dispatch, counts, expected = _gateway(srv, ex_x, ex_y)
        result = pegen.generate_evidence_answer(
            question=QUESTION,
            history=HISTORY,
            pack=pack,
            request_id=REQUEST_ID,
            generator=generator,
            release_guard=guard,
            operation_end=end,
            output_reserve=RESERVE,
            deadline_seconds=DEADLINE,
        )
        assert type(result) is pegen.EvidenceAnswer
        assert result.answer == ANSWER_TEXT
        alloc = pack.allocate()
        assert [c.association.short_id for c in result.citations
                ] == ["E1", "E2"]
        assert result.citations[0].association == alloc[0]
        assert result.citations[1].association == alloc[1]
        assert result.citations[0].evidence is ex_x
        assert result.citations[1].evidence is ex_y
        # One observed guarded dispatch carrying the exact expected
        # payload byte-for-byte.
        assert srv.count(RESPONSES_PATH) == 1
        assert srv.requests[0].body == expected
        assert len(dispatch) == 1
        assert counts == [(count_units(expected), 0)]
        # The guard checked both contributors by the explicit received
        # source identity at exposure and completion, in pack order.
        assert [(b, a.document_id) for b, a in calls] == [
            ("before_exposure", "x"), ("before_exposure", "y"),
            ("after_completion", "x"), ("after_completion", "y")]
        for _boundary, admission in calls:
            assert (
                admission.snapshot_id, admission.core_sha256
            ) == (d["final"], d["core_sha256"])
            assert admission.operation == per.RELEASE_OPERATION
            assert (
                admission.document_id, admission.revision_id,
                admission.scope_sha256,
            ) in (
                ("x", d["revision_x"].revision_id,
                 d["scope_sha256_x"]),
                ("y", d["revision_y"].revision_id,
                 d["scope_sha256_y"]),
            )
        # Phase 2: the exact request identity: an otherwise identical
        # request bound to a different shared request identity refuses
        # typed before any guard call and any POST.
        provider2, calls2 = _identity_provider(
            {"x": [ok_x], "y": [ok_y]})
        guard2 = per.build_release_guard(
            pin_owner=owner,
            held_value=held,
            catalog_id=source.catalog_id,
            pack=pack,
            operation_end=end,
            authorization_provider=provider2,
        )
        srv2 = loopback_scenario(server, answer_text=ANSWERED_JSON)
        generator2, dispatch2, _, _ = _gateway(srv2, ex_x, ex_y)
        with pytest.raises(pegen.EvidenceCitationFailure) as error:
            pegen.generate_evidence_answer(
                question=QUESTION,
                history=HISTORY,
                pack=pack,
                request_id=REQUEST_ID + "-x",
                generator=generator2,
                release_guard=guard2,
                operation_end=end,
                output_reserve=RESERVE,
                deadline_seconds=DEADLINE,
            )
        assert error.value.reason == "request-mismatch"
        assert calls2 == []
        assert dispatch2 == []
        assert srv2.count(RESPONSES_PATH) == 0
        # Phase 3: pre-exposure refusal on the second contributor:
        # the changed current allowance at its first observation
        # starts no generation - zero POSTs, no after-completion stage.
        provider3, calls3 = _identity_provider(
            {"x": [ok_x], "y": [denied_y]})
        guard3 = per.build_release_guard(
            pin_owner=owner,
            held_value=held,
            catalog_id=source.catalog_id,
            pack=pack,
            operation_end=end,
            authorization_provider=provider3,
        )
        srv3 = loopback_scenario(server, answer_text=ANSWERED_JSON)
        generator3, dispatch3, _, _ = _gateway(srv3, ex_x, ex_y)
        with pytest.raises(pegen.EvidenceGenerationRefused) as error:
            pegen.generate_evidence_answer(
                question=QUESTION,
                history=HISTORY,
                pack=pack,
                request_id=REQUEST_ID,
                generator=generator3,
                release_guard=guard3,
                operation_end=end,
                output_reserve=RESERVE,
                deadline_seconds=DEADLINE,
            )
        assert error.value.reason == "guard"
        assert [(b, a.document_id) for b, a in calls3] == [
            ("before_exposure", "x"), ("before_exposure", "y")]
        assert dispatch3 == []
        assert srv3.count(RESPONSES_PATH) == 0
        # Phase 4: a successful peer response followed by a fresh
        # second-contributor refusal at the after-completion guard
        # releases neither answer nor citations.
        provider4, calls4 = _identity_provider(
            {"x": [ok_x], "y": [ok_y, denied_y]})
        guard4 = per.build_release_guard(
            pin_owner=owner,
            held_value=held,
            catalog_id=source.catalog_id,
            pack=pack,
            operation_end=end,
            authorization_provider=provider4,
        )
        srv4 = loopback_scenario(server, answer_text=ANSWERED_JSON)
        generator4, dispatch4, _, _ = _gateway(srv4, ex_x, ex_y)
        with pytest.raises(pegen.EvidenceGenerationRefused) as error:
            pegen.generate_evidence_answer(
                question=QUESTION,
                history=HISTORY,
                pack=pack,
                request_id=REQUEST_ID,
                generator=generator4,
                release_guard=guard4,
                operation_end=end,
                output_reserve=RESERVE,
                deadline_seconds=DEADLINE,
            )
        assert error.value.reason == "release"
        assert [(b, a.document_id) for b, a in calls4] == [
            ("before_exposure", "x"), ("before_exposure", "y"),
            ("after_completion", "x"), ("after_completion", "y")]
        # The successful peer response happened; nothing was released.
        assert srv4.count(RESPONSES_PATH) == 1
        assert len(dispatch4) == 1
        # The guard opened no protected source bytes on any path: no
        # explicit verified original read bounded to the exact
        # declared source size of either contributor.
        assert _exact_read_index(reads, pre, len(d["raw_x"])) is None
        assert _exact_read_index(reads, pre, len(d["raw_y"])) is None
        # The caller-owned pin lifetime is preserved: the pin stays
        # active on the same held value after every phase.
        assert owner.state == "ACTIVE"
        assert owner.check() is held
    finally:
        owner.close()
        assert owner.state == "CLOSED"
