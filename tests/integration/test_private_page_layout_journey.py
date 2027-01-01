"""Opt-in layout through real page preparation, retention and review."""

from base64 import b64encode
from dataclasses import replace
from hashlib import sha256
import json
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_page_preparation as preparation
from slaif_raggedized_helper.config import GeneratorConfig, RouteCapabilities, RouteConfig
from slaif_raggedized_helper.derived_store import Store
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
    gateway_backend_fingerprint,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_page_attempt import claim_page
from slaif_raggedized_helper.private_page_observation_record import PageWork, page_work_key
from slaif_raggedized_helper.private_page_observation_store import (
    publish_observation,
    read_observation,
)
from slaif_raggedized_helper.private_page_transcription_output import PageTranscription
from slaif_raggedized_helper.private_page_transcription_request import (
    build_page_transcription_request,
)
from slaif_raggedized_helper.private_page_visual_blocks import read_reviewed_page_blocks
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.schema import (
    Capability,
    CompletionOutcome,
    GeneratorPurpose,
    ModelIdentity,
    UsageMetrics,
    fingerprint,
)
from test_private_page_observation_journey import (
    _PROJECTOR,
    _provider_response,
    _verify_original,
    page,  # noqa: F401
)
from test_private_page_observation_reuse import _scope_fingerprint

_FIRST = "a" * 32
_LATER = "b" * 32
_USAGE = UsageMetrics(input_tokens=31, output_tokens=4)
_LINES = ("Flow (L/min)", "Station", "Rate", "North", "37", "South", "84", "PUMP", "A", "B")
_LAYOUT = {
    "lines": _LINES, "unreadable": False,
    "tables": [{"title": 1, "headers": [2, 3], "rows": [[4, 5], [6, 7]]}],
    "arrows": [[8, 9], [8, 10]],
}
_PROMPT_SHA256 = "5d7829c477b4ec908d5f6de92f8fe5cb0e32de4d449d25b3dd4d32239eb6c5f7"


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


@pytest.fixture
def layout_journey(page, server, tmp_path):  # noqa: F811
    from slaif_raggedized_helper.private_page_layout import LAYOUT_PROMPT

    assert sha256(LAYOUT_PROMPT.encode("utf-8")).hexdigest() == _PROMPT_SHA256
    state = SimpleNamespace(response=_LAYOUT, review_allowed=True, phases=[], counted=[])

    def serve(handler, _record):
        raw = _provider_response(_canonical(state.response).decode(),
                                 {"input_tokens": 31, "output_tokens": 4})
        handler.send_response(200)
        handler.send_header("Content-Type", "application/json")
        handler.send_header("Content-Length", str(len(raw)))
        handler.end_headers()
        handler.wfile.write(raw)

    peer = server(serve)
    route = RouteConfig(
        base_url=peer.url + "/v1", model="synthetic-qwen", timeout_seconds=5,
        capabilities=RouteCapabilities(vision=True, json_mode=True),
    )
    config = GeneratorConfig(
        route=route, context_expected_tokens=256, output_reserve_tokens=64,
        deadline_seconds=5.0, max_retries=0,
    )
    transport = GatewayTransport(route.base_url, timeout_seconds=route.timeout_seconds)
    model = ModelIdentity(
        name=route.model, adapter="gateway-responses",
        declared_capabilities=frozenset({Capability.TEXT, Capability.VISION, Capability.JSON_MODE}),
    )
    revision = page.record.revision
    scope, = catalog((revision,))
    literal = PageWork(
        binding=page.record.binding, model=model,
        backend_fingerprint=gateway_backend_fingerprint(route),
        projector_fingerprint=_PROJECTOR, producer_fingerprint=fingerprint("synthetic-layout"),
        scope_fingerprint=_scope_fingerprint(scope),
    )
    work = replace(literal, observation_format="layout-v1")
    attempt_root = tmp_path / "attempts"
    attempt_root.mkdir(mode=0o700)
    end = monotonic() + 15.0

    def review(candidate, cutoff):
        assert candidate in (work, literal) and monotonic() < cutoff <= end
        assert revision.source.processing_approved is True
        assert revision.source.redistribution_rights == "allowed"
        assert page.inventory.lookup(candidate.binding.image_ref.image_id) is page.record
        _verify_original(page, cutoff)
        return state.review_allowed

    def authorize(candidate, phase, cutoff):
        assert candidate is work
        state.phases.append(phase)
        return review(candidate, cutoff)

    request = build_page_transcription_request(
        work.binding, model=model, request_id=_FIRST, max_output_tokens=64,
        deadline_seconds=5.0, observation_format="layout-v1",
    )
    assert request.items[0].text == LAYOUT_PROMPT
    expected_wire = {
        "model": model.name,
        "input": [{"type": "message", "role": "user", "content": [
            {"type": "input_text", "text": LAYOUT_PROMPT},
            {"type": "input_image", "image_url": (
                "data:image/png;base64," + b64encode(page.record.png).decode("ascii")
            )},
        ]}],
        "max_output_tokens": 64,
        "store": False,
        "text": {"format": {"type": "json_object"}},
    }

    def observe(candidate, payload, render_attempt, cutoff):
        assert candidate.request_id == _FIRST and candidate.purpose is GeneratorPurpose.VISUAL
        assert candidate.model == model and candidate.images == [work.binding.image_ref]
        assert candidate.items == request.items
        assert candidate.required_capabilities == request.required_capabilities
        assert candidate.max_output_tokens == 64 and candidate.response_format == "json_object"
        assert monotonic() < cutoff <= end
        assert payload == json.dumps(
            expected_wire, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
        ).encode("utf-8")
        state.counted.append(payload)
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=candidate.request_id,
            backend_fingerprint=work.backend_fingerprint, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-page-count", context_capacity=256,
            render_attempt=render_attempt,
        )

    options = dict(
        work=work, png=page.record.png, attempt_root=str(attempt_root), derived_root=page.root,
        request_id=_FIRST, config=config, transport=transport,
        budget=GatewayRenderedBudgetRoute(
            256, "synthetic-page-count", "synthetic-template",
            GatewayRenderedBudgetObserverWithEnd(observe),
        ),
        authorize=authorize, end=end,
    )
    return state, peer, options, literal, review


def _attempt(options):
    return claim_page(
        options["attempt_root"], page_work_key(options["work"]), _LATER, end=options["end"],
    )


def test_reviewed_layout_retention_reuse_and_format_boundaries(page, layout_journey):  # noqa: F811
    from slaif_raggedized_helper.private_page_layout import PageLayout, PageTable

    state, peer, options, literal, review = layout_journey
    work, end = options["work"], options["end"]
    retained = preparation.prepare_page(**options)
    assert retained == preparation.PreparedPage(
        "retained", page_work_key(work), _FIRST, retained.manifest_id, _USAGE,
    )
    assert page_work_key(literal) != retained.work_key
    assert literal.observation_format == "literal-v1"
    assert state.phases[0] == "retain" and "infer" in state.phases
    assert state.phases[-3:] == ["retain", "reopen", "reopen"]
    attempt = _attempt(options)
    assert not attempt.created and attempt.request_id == _FIRST
    assert attempt.outcome is CompletionOutcome.TERMINAL and attempt.usage == _USAGE
    assert attempt.manifest_id == retained.manifest_id

    observation = read_observation(page.root, retained.manifest_id, work, authorize=review, end=end)
    layout = observation.transcription
    assert type(layout) is PageLayout
    assert (layout.lines, layout.unreadable) == (_LINES, False)
    table, = layout.tables
    assert type(table) is PageTable
    assert (table.title, table.headers, table.rows) == (1, (2, 3), ((4, 5), (6, 7)))
    assert layout.arrows == ((8, 9), (8, 10))
    assert observation.usage == _USAGE

    state.review_allowed = False
    with pytest.raises(ValueError, match="^private reviewed page blocks refused$"):
        read_reviewed_page_blocks(
            page.root, retained.manifest_id, work, revision=page.record.revision,
            authorize=review, end=end,
        )
    state.review_allowed = True
    dependency, blocks = read_reviewed_page_blocks(
        page.root, retained.manifest_id, work, revision=page.record.revision,
        authorize=review, end=end,
    )
    assert tuple(block.text for block in blocks) == _LINES
    for index, block in enumerate(blocks):
        assert block.anchor == f"page:1:line:{index + 1}" and block.order == index
        assert block.kind == "visual" and block.origin == "visual_transcription"
        assert block.extraction_id == dependency.extraction_id
        assert block.revision_id == page.record.revision.revision_id

    state.phases.clear()
    reused = preparation.prepare_page(**(options | {"request_id": _LATER}))
    assert reused == replace(retained, status="reused")
    assert state.phases == ["retain", "reopen", "reopen"]

    # Build the legacy comparison offline and swap only the members. The checked
    # metadata for each work stays intact, so the member format must be verified.
    legacy_request = build_page_transcription_request(
        literal.binding, model=literal.model, request_id=_FIRST,
        max_output_tokens=64, deadline_seconds=5.0,
    )
    legacy = replace(
        observation, transcription=PageTranscription(_LINES, False),
        prompt_fingerprint=fingerprint(legacy_request.items[0].text),
    )
    assert legacy.prompt_fingerprint != observation.prompt_fingerprint
    with Store(page.root) as store:
        legacy_id = publish_observation(store, literal, legacy)
        layout_snapshot = store.load(retained.manifest_id)
        legacy_snapshot = store.load(legacy_id)
        layout_member, = layout_snapshot.members
        legacy_member, = legacy_snapshot.members
        assert layout_member.data == _canonical(_LAYOUT)
        swapped = (
            (literal, store.publish(
                _canonical(json.loads(legacy_snapshot.manifest)["metadata"]), (layout_member,),
            )),
            (work, store.publish(
                _canonical(json.loads(layout_snapshot.manifest)["metadata"]), (legacy_member,),
            )),
        )
    assert read_observation(page.root, legacy_id, literal, authorize=review, end=end) == legacy
    for candidate, locator in swapped:
        with pytest.raises(ValueError, match="^private page observation store refused$"):
            read_observation(page.root, locator, candidate, authorize=review, end=end)
    assert peer.paths == [RESPONSES_PATH]
    assert state.counted == [peer.requests[0].body]


@pytest.mark.parametrize("kind", ["invalid-reference", "literal-envelope"])
def test_layout_bad_result_keeps_terminal_usage_without_replay(layout_journey, kind):
    state, peer, options, _, _ = layout_journey
    if kind == "invalid-reference":
        state.response = _LAYOUT | {"arrows": [[8, 11]]}
    else:
        state.response = {"lines": _LINES, "unreadable": False}
    with pytest.raises(ValueError, match="^private page preparation refused$"):
        preparation.prepare_page(**options)
    attempt = _attempt(options)
    assert not attempt.created and attempt.request_id == _FIRST
    assert attempt.outcome is CompletionOutcome.TERMINAL and attempt.usage == _USAGE
    assert attempt.manifest_id is None
    state.response = _LAYOUT
    with pytest.raises(ValueError, match="^private page preparation refused$"):
        preparation.prepare_page(**(options | {"request_id": _LATER}))
    assert _attempt(options) == attempt
    assert peer.paths == [RESPONSES_PATH]
    assert state.counted == [peer.requests[0].body]
