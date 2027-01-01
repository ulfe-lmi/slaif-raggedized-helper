"""Synthetic page observation through the checked Gateway dispatch boundary."""

from base64 import b64encode
from contextlib import closing
from hashlib import sha256
import json
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper.config import GeneratorConfig, RouteCapabilities, RouteConfig
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
    gateway_backend_fingerprint,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport, TransportTimeoutError
from slaif_raggedized_helper.private_online_page_image import OriginalPageImageBinding
from slaif_raggedized_helper.private_online_page_inventory import prepare_stored_page_inventory
from slaif_raggedized_helper.private_page_render_png import validate_rendered_png
from slaif_raggedized_helper.private_page_transcription_output import parse_page_transcription
from slaif_raggedized_helper.private_page_transcription_request import (
    build_page_transcription_request,
)
from slaif_raggedized_helper.schema import Capability, GeneratorPurpose, ModelIdentity, UsageMetrics
from slaif_raggedized_helper.schema import fingerprint
from slaif_raggedized_helper.source_admission import OriginalStore, Source
from test_pdf_extraction_composition import tiny_pdf

# One black RGB pixel with a complete PNG stream.
_PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010802000000907753"
    "de0000000c49444154789c63606060000000040001f61738550000000049454e"
    "44ae426082"
)
_LINES = ("  Vout: 0.050 mV  ", "R₁: 2,20 kΩ", "R₁: 2,20 kΩ", "T: [unreadable] °C")
_USAGE = {"input_tokens": 31, "input_tokens_details": {"cached_tokens": 0}}
_ID = "synthetic-page-observation"
_BASE_URL = "http://page-observation.invalid/v1"
_PROJECTOR = "sha256:" + "a" * 64
_CAPACITY = 256
_RESERVE = 64
_POLICY = "synthetic-visual-count-policy"
_BUILD = "synthetic-response-template"


def _transcription_text():
    return json.dumps({"lines": _LINES, "unreadable": True}, ensure_ascii=False)


def _provider_response(text, usage):
    response = {
        "id": "synthetic-page-response",
        "object": "response",
        "created_at": 123,
        "status": "completed",
        "model": "synthetic-qwen",
        "output": [{
            "id": "synthetic-message",
            "type": "message",
            "status": "completed",
            "role": "assistant",
            "content": [{"type": "output_text", "text": text, "annotations": [], "logprobs": None}],
        }],
    }
    if usage is not None:
        response["usage"] = usage
    return json.dumps(response).encode("utf-8")


@pytest.fixture
def page(tmp_path):
    source_dir = tmp_path / "approved"
    source_dir.mkdir(mode=0o700)
    original = tiny_pdf()
    (source_dir / "page.pdf").write_bytes(original)
    root = tmp_path / "store"
    with closing(OriginalStore(root)) as store:
        revision = store.admit(source_dir, Source(
            logical_id="synthetic-document", relative_path="page.pdf",
            display_uri="page.pdf", corpus="synthetic", version="1", access_labels=("staff",),
            processing_approved=True, redistribution_rights="allowed",
            media_type="application/pdf", size=len(original), sha256=sha256(original).hexdigest(),
        ))
    end = monotonic() + 10.0
    width, height = validate_rendered_png(_PNG, end=end)
    binding = OriginalPageImageBinding(
        source_revision=revision.revision_id, original_sha256=revision.blob,
        page_number=1, width=width, height=height,
        renderer_fingerprint="synthetic-approved-page-profile", png_sha256=sha256(_PNG).hexdigest(),
    )
    inventory = prepare_stored_page_inventory(
        str(root), ((binding, _PNG),), max_pages=1, max_bytes=len(_PNG), end=end,
    )
    record = inventory.lookup(binding.image_ref.image_id)
    assert record.revision == revision and record.png is _PNG and record.binding == binding
    return SimpleNamespace(root=str(root), original=original, inventory=inventory, record=record)


def _verify_original(page, cutoff):
    store = OriginalStore._open_existing(page.root, end=cutoff)
    with closing(store):
        revision, original = store.read_verified(
            page.record.binding.source_revision, max_bytes=2_000_000,
        )
    assert revision == page.record.revision and original == page.original
    assert sha256(original).hexdigest() == page.record.binding.original_sha256


def test_stored_page_and_literal_response_fixture_components(page):
    binding = page.record.binding
    assert page.inventory.lookup(binding.image_ref.image_id) is page.record
    _verify_original(page, monotonic() + 10.0)
    transcription = parse_page_transcription(_transcription_text())
    assert transcription.lines == _LINES and transcription.unreadable is True
    transport = GatewayTransport(_BASE_URL, timeout_seconds=5.0)
    assert transport.base_url == _BASE_URL and transport.endpoint_contract == "v1-responses"


def _exercise(page, monkeypatch, *, case, usage=_USAGE):
    from slaif_raggedized_helper.private_page_transcription import observe_page

    binding, png = page.record.binding, page.record.png
    route = RouteConfig(
        base_url=_BASE_URL, model="synthetic-qwen", timeout_seconds=5,
        capabilities=RouteCapabilities(vision=True, json_mode=True),
    )
    config = GeneratorConfig(
        route=route, context_expected_tokens=_CAPACITY, output_reserve_tokens=_RESERVE,
        deadline_seconds=5.0, max_retries=0,
    )
    transport = GatewayTransport(route.base_url, timeout_seconds=route.timeout_seconds)
    model = ModelIdentity(
        name=route.model, adapter="gateway-responses",
        declared_capabilities=frozenset({Capability.TEXT, Capability.VISION, Capability.JSON_MODE}),
    )
    backend = gateway_backend_fingerprint(route)
    expected_request = build_page_transcription_request(
        binding, request_id=_ID, model=model, max_output_tokens=_RESERVE, deadline_seconds=5.0,
    )
    prompt = expected_request.items[0].text
    events, observations, posts = [], [], []
    selection_current = case != "denied-before-materialization"

    def authorize(candidate, cutoff):
        assert type(candidate) is OriginalPageImageBinding and candidate == binding
        assert type(cutoff) is float
        assert monotonic() < cutoff <= end
        events.append(("authorize", cutoff, selection_current))
        if selection_current:
            assert page.inventory.lookup(candidate.image_ref.image_id) is page.record
            assert page.record.revision.source.redistribution_rights == "allowed"
            _verify_original(page, cutoff)
        return selection_current

    def observe(request, payload, render_attempt, dispatch_end):
        nonlocal selection_current
        assert request.request_id == _ID and request.purpose is GeneratorPurpose.VISUAL
        assert request.model == model and request.images == [binding.image_ref]
        assert request.items == expected_request.items
        assert request.required_capabilities == expected_request.required_capabilities
        assert request.max_output_tokens == _RESERVE
        assert 0.0 < request.deadline_seconds <= config.deadline_seconds
        assert monotonic() < dispatch_end <= end
        # Both material-resolution checks precede the rendered-budget observation.
        assert events.count(("authorize", dispatch_end, True)) >= 2
        expected_body = {
            "model": route.model,
            "input": [{"type": "message", "role": "user", "content": [
                {"type": "input_text", "text": prompt},
                {"type": "input_image", "image_url": (
                    "data:image/png;base64," + b64encode(png).decode("ascii")
                )},
            ]}],
            "max_output_tokens": _RESERVE,
            "store": False,
            "text": {"format": {"type": "json_object"}},
        }
        assert json.loads(payload) == expected_body
        assert payload == json.dumps(
            expected_body, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
        ).encode("utf-8")
        observations.append((payload, dispatch_end))
        events.append(("budget", dispatch_end, True))
        if case == "withdraw-during-budget":
            selection_current = False
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload,
            prompt_tokens=_CAPACITY - _RESERVE + 1 if case == "budget-overflow" else 31,
            request_id=request.request_id,
            backend_fingerprint=backend,
            template_build_id=_BUILD,
            tokenizer_policy=_POLICY,
            context_capacity=_CAPACITY,
            render_attempt=render_attempt,
        )

    def post(self, path, body, *, deadline):
        nonlocal selection_current
        assert self is transport
        observed_body, dispatch_end = observations[-1]
        assert path == RESPONSES_PATH and body == observed_body and deadline == dispatch_end
        assert ("authorize", dispatch_end, True) in events[events.index(
            ("budget", dispatch_end, True),
        ) + 1:]
        posts.append((path, body, deadline))
        events.append(("post", deadline, True))
        if case == "unknown-completion":
            raise TransportTimeoutError("synthetic response unavailable", dispatched=True)
        if case == "withdraw-during-post":
            selection_current = False
        text = '{"lines":["synthetic non-authoritative marker"]}' if case == "bad-output" else (
            _transcription_text()
        )
        return 200, _provider_response(text, usage)

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    budget = GatewayRenderedBudgetRoute(
        context_capacity=_CAPACITY, tokenizer_policy=_POLICY, template_build_id=_BUILD,
        observe=GatewayRenderedBudgetObserverWithEnd(observe),
    )
    end = monotonic() + 10.0

    def run():
        return observe_page(
            binding, png, request_id=_ID, model=model, projector_fingerprint=_PROJECTOR,
            config=config, transport=transport, budget=budget, authorize=authorize, end=end,
        )

    return SimpleNamespace(
        run=run, events=events, observations=observations, posts=posts, end=end,
        model=model, backend=backend, prompt=prompt,
    )


@pytest.mark.parametrize("usage", [_USAGE, None], ids=["nullable-fields", "absent-usage"])
def test_observation_preserves_literals_and_nullable_usage(page, monkeypatch, usage):
    witness = _exercise(page, monkeypatch, case="success", usage=usage)
    result = witness.run()
    assert len(witness.posts) == len(witness.observations) == 1
    assert witness.events[-1] == ("authorize", witness.end, True)
    assert witness.events.index(("post", witness.posts[0][2], True)) < len(witness.events) - 1
    assert result.binding == page.record.binding and result.request_id == _ID
    assert result.model == witness.model and result.projector_fingerprint == _PROJECTOR
    assert result.backend_fingerprint == witness.backend
    assert result.prompt_fingerprint == fingerprint(witness.prompt)
    assert result.transcription.lines == _LINES and result.transcription.unreadable is True
    assert result.usage == (
        UsageMetrics(input_tokens=31, cache_hit_tokens=0) if usage is not None else None
    )
    assert _LINES[0] not in repr(result) and "data:image/png;base64," not in repr(result)


@pytest.mark.parametrize(("case", "budget_calls", "dispatches"), [
    ("denied-before-materialization", 0, 0),
    ("withdraw-during-budget", 1, 0),
    ("budget-overflow", 1, 0),
    ("withdraw-during-post", 1, 1),
    ("bad-output", 1, 1),
    ("unknown-completion", 1, 1),
])
def test_observation_refuses_without_replay(page, monkeypatch, case, budget_calls, dispatches):
    witness = _exercise(page, monkeypatch, case=case)
    with pytest.raises(ValueError, match="^private page observation refused$") as caught:
        witness.run()
    assert caught.value.__cause__ is caught.value.__context__ is None
    assert len(witness.observations) == budget_calls and len(witness.posts) == dispatches
    if case == "denied-before-materialization":
        assert any(
            phase == "authorize" and cutoff <= witness.end and allowed is False
            for phase, cutoff, allowed in witness.events
        )
    elif case == "withdraw-during-budget":
        event = ("budget", witness.observations[0][1], True)
        assert ("authorize", witness.observations[0][1], False) in witness.events[
            witness.events.index(event) + 1:
        ]
    elif case == "withdraw-during-post":
        event = ("post", witness.posts[0][2], True)
        assert ("authorize", witness.end, False) in witness.events[
            witness.events.index(event) + 1:
        ]
