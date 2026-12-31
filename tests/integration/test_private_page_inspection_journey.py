"""One provisional page from the Original Store through the local Gateway and back."""

from base64 import b64encode
from dataclasses import fields, replace
from hashlib import sha256
import json
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_page_render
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
from slaif_raggedized_helper.private_page_attempt import PageAttempt, claim_page
from slaif_raggedized_helper.private_page_layout import PageLayout, PageTable
from slaif_raggedized_helper.private_page_observation_record import PageWork, page_work_key
from slaif_raggedized_helper.private_page_observation_store import read_observation
from slaif_raggedized_helper.private_page_preparation import PreparedPage
from slaif_raggedized_helper.private_page_transcription import PageObservation
from slaif_raggedized_helper.private_page_transcription_output import PageTranscription
from slaif_raggedized_helper.private_page_transcription_request import (
    build_page_transcription_request,
)
from slaif_raggedized_helper.private_scan_restart import ApprovedScanProducer
from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.schema import (
    Capability,
    CompletionOutcome,
    GeneratorPurpose,
    ModelIdentity,
    UsageMetrics,
    fingerprint,
)
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_page_observation_journey import _provider_response
from test_private_stored_citation_render import _PNG, _RUNTIME, _TOOL
from test_private_stored_citation_render import stored as _stored

stored = _stored
_FIRST = "a" * 32
_LATER = "b" * 32
_PAGE = 2
_LINES = ("Pretok (L/min)", "Postaja", "Cilj", "ORION", "42", "PUMP", "A", "B")
_TABLE = PageTable(1, (2, 3), ((4, 5),))
_ARROWS = ((6, 7), (6, 8))
_REFUSED = "^private page inspection refused$"
_USAGE = UsageMetrics(input_tokens=31, output_tokens=0)


@pytest.fixture
def inspection_api():
    from slaif_raggedized_helper.private_page_inspection import (
        PageInspection,
        prepare_page_inspection,
    )

    return PageInspection, prepare_page_inspection


@pytest.fixture
def make_world(stored, tmp_path, server, monkeypatch):  # noqa: F811
    originals_root, revisions, pdf = stored
    revision = revisions["allowed"]
    derived_root = tmp_path / "derived"
    derived_root.mkdir(mode=0o700)
    with Store(derived_root):
        pass
    attempts = tmp_path / "attempts"
    attempts.mkdir(mode=0o700)

    def start(fmt, usage):
        body = {"lines": _LINES, "unreadable": False}
        if fmt == "layout-v1":
            body.update(tables=[{"title": 1, "headers": [2, 3], "rows": [[4, 5]]}], arrows=_ARROWS)
        state = SimpleNamespace(
            end=monotonic() + 20.0, text=json.dumps(body, ensure_ascii=False),
            source_allowed=True, inspection_answers=[], events=[], counted=[],
        )

        def serve(handler, _record):
            raw = _provider_response(state.text, None if usage is None else {
                "input_tokens": usage.input_tokens, "output_tokens": usage.output_tokens,
            })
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
        model = ModelIdentity(
            name=route.model, adapter="gateway-responses",
            declared_capabilities=frozenset({
                Capability.TEXT, Capability.VISION, Capability.JSON_MODE,
            }),
        )
        producer = ApprovedScanProducer(
            model=model, backend_fingerprint=gateway_backend_fingerprint(route),
            projector_fingerprint=fingerprint("synthetic-inspection-projector"),
            producer_fingerprint=fingerprint("synthetic-inspection-producer"),
            observation_format=fmt,
        )

        real_read = OriginalStore.read_verified

        def read(store, revision_id, *, max_bytes):
            state.events.append(("read-original", revision_id, store._end))
            return real_read(store, revision_id, max_bytes=max_bytes)

        def render_process(body, number, *, tool_sha256, end):
            state.events.append(("render", body, number, tool_sha256, end))
            return _PNG

        monkeypatch.setattr(OriginalStore, "read_verified", read)
        monkeypatch.setattr(
            private_page_render.private_page_render_process, "render_page_bytes", render_process,
        )

        def authorize_source(revision_id, number, cutoff):
            state.events.append(("source", revision_id, number, cutoff))
            return state.source_allowed

        def authorize(work, phase, cutoff):
            state.events.append(("phase", work, phase, cutoff))
            return True

        def authorize_inspection(work, manifest, cutoff):
            # Capture the durable accounting witness before any translated refusal.
            result_path = attempts / f"{page_work_key(work)[7:]}.result.json"
            result = json.loads(result_path.read_bytes()) if result_path.is_file() else None
            state.events.append(("inspect", work, manifest, cutoff, result))
            return state.inspection_answers.pop(0) if state.inspection_answers else True

        def observe(request, payload, render_attempt, cutoff):
            state.counted.append((request, payload, render_attempt, cutoff))
            return GatewayRenderedBudgetObservation(
                prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
                backend_fingerprint=producer.backend_fingerprint,
                template_build_id="synthetic-inspection-template",
                tokenizer_policy="synthetic-inspection-tokens", context_capacity=256,
                render_attempt=render_attempt,
            )

        options = dict(
            derived_root=str(derived_root), attempt_root=str(attempts), tool_sha256=_TOOL,
            runtime_sha256=_RUNTIME, producer=producer, request_id=_FIRST,
            config=GeneratorConfig(
                route=route, context_expected_tokens=256, output_reserve_tokens=64,
                deadline_seconds=5.0, max_retries=0,
            ),
            transport=GatewayTransport(route.base_url, timeout_seconds=route.timeout_seconds),
            budget=GatewayRenderedBudgetRoute(
                256, "synthetic-inspection-tokens", "synthetic-inspection-template",
                GatewayRenderedBudgetObserverWithEnd(observe),
            ),
            authorize_source=authorize_source, authorize=authorize,
            authorize_inspection=authorize_inspection,
        )

        def run(prepare, request_id=_FIRST):
            return prepare(
                originals_root, revision.revision_id, _PAGE,
                **(options | {"request_id": request_id, "end": state.end}),
            )

        return SimpleNamespace(
            run=run, state=state, peer=peer, options=options, attempts=attempts, revision=revision,
            pdf=pdf, producer=producer, usage=usage, fmt=fmt,
        )

    return start


def _check_boundaries(world, events, *, infer):
    end = world.state.end
    source = [event for event in events if event[0] == "source"]
    roles = [event for event in events if event[0] == "phase"]
    inspected = [event for event in events if event[0] == "inspect"]
    assert events[0][0] == "source"
    final_source = max(index for index, event in enumerate(events) if event[0] == "source")
    assert final_source > max(index for index, event in enumerate(events) if event[0] == "inspect")
    assert all(event[0] == "read-original" for event in events[final_source + 1:])
    assert source[0][-1] is end and source[-1][-1] is end
    for _, revision_id, number, cutoff in source:
        assert (revision_id, number) == (world.revision.revision_id, _PAGE)
        assert type(cutoff) is float and 0 < cutoff <= end
    assert any(event[0] == "read-original" for event in events)
    renders = [event for event in events if event[0] == "render"]
    assert renders == [("render", world.pdf, _PAGE, _TOOL, end)]
    assert renders[0][-1] is end
    assert any(event[0] == "read-original" for event in events[:events.index(renders[0])])
    assert {event[2] for event in roles} == ({"retain", "reopen", "infer"} if infer else {
        "retain", "reopen",
    })
    for _, work, phase, cutoff in roles:
        assert work.binding.source_revision == world.revision.revision_id
        assert work.observation_format == world.fmt
        assert type(cutoff) is float and 0 < cutoff <= end
        if phase != "infer":
            assert cutoff is end
    assert len(inspected) >= 2
    for _, work, manifest, cutoff, record in inspected:
        assert cutoff is end and len(manifest) == 64
        assert record["key"] == page_work_key(work)
        assert record["request_id"] == _FIRST and record["outcome"] == "terminal"
        if world.usage is None:
            assert record["usage"] is None
        else:
            assert record["usage"]["input_tokens"] == world.usage.input_tokens
            assert record["usage"]["output_tokens"] == world.usage.output_tokens
    return inspected


def _check_result(record_type, world, result, status):
    assert type(result) is record_type
    assert tuple(field.name for field in fields(result)) == (
        "revision", "work", "png", "receipt", "observation",
    )
    assert not hasattr(result, "__dict__")
    assert _LINES[0] not in repr(result) and result.receipt.manifest_id not in repr(result)
    assert result.revision == world.revision and result.png == _PNG
    binding = result.work.binding
    assert binding.source_revision == world.revision.revision_id
    assert binding.original_sha256 == world.revision.blob == sha256(world.pdf).hexdigest()
    assert binding.png_sha256 == sha256(result.png).hexdigest()
    assert (binding.page_number, binding.width, binding.height) == (_PAGE, 2, 1)
    assert binding.renderer_fingerprint == fingerprint({
        "kind": "stored-citation-page-render", "version": 1,
        "tool": "poppler-pdftoppm", "tool_sha256": _TOOL, "runtime_sha256": _RUNTIME,
        "dpi": 72, "page_mode": "single-full-page", "output": "png-rgb8-noninterlaced",
    })
    scope, = catalog((world.revision,))
    assert result.work == PageWork(
        binding, world.producer.model, world.producer.backend_fingerprint,
        world.producer.projector_fingerprint, world.producer.producer_fingerprint,
        fingerprint({"kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json")}),
        world.fmt,
    )
    work_key = page_work_key(result.work)
    manifest = result.receipt.manifest_id
    assert result.receipt == PreparedPage(status, work_key, _FIRST, manifest, world.usage)
    expected_transcription = (
        PageLayout(_LINES, False, (_TABLE,), _ARROWS) if world.fmt == "layout-v1"
        else PageTranscription(_LINES, False)
    )
    request = build_page_transcription_request(
        binding, request_id=_FIRST, model=world.producer.model, max_output_tokens=64,
        deadline_seconds=5.0, observation_format=world.fmt,
    )
    assert result.observation == PageObservation(
        binding, _FIRST, expected_transcription, world.producer.backend_fingerprint,
        world.producer.model, world.producer.projector_fingerprint,
        fingerprint(request.items[0].text), world.usage,
    )
    reopened = read_observation(
        world.options["derived_root"], manifest, result.work,
        authorize=lambda work, cutoff: work == result.work and cutoff is world.state.end,
        end=world.state.end,
    )
    assert reopened == result.observation
    assert claim_page(world.options["attempt_root"], work_key, _LATER, end=world.state.end) == (
        PageAttempt(False, _FIRST, CompletionOutcome.TERMINAL, world.usage, manifest)
    )
    counted, payload, _, cutoff = world.state.counted[0]
    assert counted.request_id == _FIRST and counted.purpose is GeneratorPurpose.VISUAL
    assert counted.model == world.producer.model and counted.images == [binding.image_ref]
    assert counted.items == request.items and 0 < cutoff <= world.state.end
    post, = world.peer.requests
    assert post.path == RESPONSES_PATH and post.body == payload
    assert json.loads(post.body) == {
        "model": world.producer.model.name, "max_output_tokens": 64, "store": False,
        "text": {"format": {"type": "json_object"}},
        "input": [{"type": "message", "role": "user", "content": [
            {"type": "input_text", "text": request.items[0].text},
            {"type": "input_image",
             "image_url": "data:image/png;base64," + b64encode(_PNG).decode()},
        ]}],
    }


@pytest.mark.parametrize(("fmt", "usage"), [("literal-v1", _USAGE), ("layout-v1", None)])
def test_retains_then_reuses_exact_provisional_page(inspection_api, make_world, fmt, usage):
    record_type, prepare = inspection_api
    world = make_world(fmt, usage)
    retained = world.run(prepare)
    inspected = _check_boundaries(world, world.state.events, infer=True)
    assert {event[2] for event in inspected} == {retained.receipt.manifest_id}
    _check_result(record_type, world, retained, "retained")
    world.state.events.clear()
    world.state.end = monotonic() + 20.0
    reused = world.run(prepare, _LATER)
    inspected = _check_boundaries(world, world.state.events, infer=False)
    assert {event[2] for event in inspected} == {retained.receipt.manifest_id}
    assert reused == replace(retained, receipt=replace(retained.receipt, status="reused"))
    _check_result(record_type, world, reused, "reused")
    assert len(world.state.counted) == 1 and len(world.peer.requests) == 1


def _refused(world, prepare, request_id=_FIRST):
    with pytest.raises(ValueError, match=_REFUSED) as caught:
        world.run(prepare, request_id)
    assert type(caught.value) is ValueError
    assert caught.value.__cause__ is caught.value.__context__ is None


def test_withdrawn_inspection_retains_accounted_result_without_replay(inspection_api, make_world):
    record_type, prepare = inspection_api
    world = make_world("layout-v1", _USAGE)
    world.state.inspection_answers = [True, False]
    _refused(world, prepare)
    inspected = [event for event in world.state.events if event[0] == "inspect"]
    assert len(inspected) == 2 and world.state.inspection_answers == []
    _, work, manifest, cutoff, receipt = inspected[-1]
    assert inspected[0][1:] == inspected[1][1:]
    assert cutoff is world.state.end and receipt["request_id"] == _FIRST
    assert claim_page(
        world.options["attempt_root"], page_work_key(work), _LATER, end=world.state.end,
    ) == PageAttempt(False, _FIRST, CompletionOutcome.TERMINAL, _USAGE, manifest)
    assert len(world.state.counted) == len(world.peer.requests) == 1

    world.state.events.clear()
    world.state.end = monotonic() + 20.0
    reopened = world.run(prepare, _LATER)
    _check_boundaries(world, world.state.events, infer=False)
    _check_result(record_type, world, reopened, "reused")
    assert reopened.receipt.manifest_id == manifest
    assert len(world.state.counted) == len(world.peer.requests) == 1


def test_denied_original_stops_before_read_render_and_dispatch(inspection_api, make_world):
    _, prepare = inspection_api
    world = make_world("literal-v1", _USAGE)
    world.state.source_allowed = 1
    _refused(world, prepare)
    assert world.state.events == [("source", world.revision.revision_id, _PAGE, world.state.end)]
    assert world.state.counted == [] and world.peer.requests == []
    assert list(world.attempts.iterdir()) == []


def test_accounted_unresolved_attempt_has_no_inspection_or_second_dispatch(inspection_api,
                                                                        make_world):
    _, prepare = inspection_api
    world = make_world("layout-v1", _USAGE)
    world.state.text = '{"lines":false}'
    _refused(world, prepare)
    assert len(world.state.counted) == len(world.peer.requests) == 1
    result_file, = world.attempts.glob("*.result.json")
    result = json.loads(result_file.read_bytes())
    assert result["request_id"] == _FIRST and result["outcome"] == "terminal"
    assert result["usage"]["output_tokens"] == 0
    assert list(world.attempts.glob("*.manifest.json")) == []
    assert not any(event[0] == "inspect" for event in world.state.events)

    world.state.events.clear()
    world.state.end = monotonic() + 20.0
    _refused(world, prepare, _LATER)
    assert len(world.state.counted) == len(world.peer.requests) == 1
    assert list(world.attempts.glob("*.result.json")) == [result_file]
    assert not any(event[0] == "inspect" for event in world.state.events)
