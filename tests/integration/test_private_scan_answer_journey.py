"""One private exact-line answer from an approved retained synthetic scan."""

from base64 import b64encode
from contextlib import closing
from hashlib import sha256
import json
from time import monotonic
from types import SimpleNamespace

import pytest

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
from slaif_raggedized_helper.private_online_page_image import OriginalPageImageBinding
from slaif_raggedized_helper.private_online_page_inventory import (
    PageInventory,
    prepare_stored_page_inventory,
)
from slaif_raggedized_helper.private_page_observation_record import PageWork, page_work_key
from slaif_raggedized_helper.private_page_observation_store import publish_observation
from slaif_raggedized_helper.private_page_transcription import PageObservation
from slaif_raggedized_helper.private_page_transcription_output import PageTranscription
from slaif_raggedized_helper.private_page_transcription_request import (
    build_page_transcription_request,
)
from slaif_raggedized_helper.private_page_visual_blocks import read_reviewed_page_blocks
from slaif_raggedized_helper.private_visual_lookup import ReviewedPage
from slaif_raggedized_helper.provenance_records import Grants, Restrictions, catalog, reader_allows
from slaif_raggedized_helper.schema import Capability, GeneratorPurpose, ModelIdentity, fingerprint
from slaif_raggedized_helper.source_admission import OriginalStore, Source
import test_private_page_observation_journey as observation_fixture
from test_private_page_observation_reuse import _scope_fingerprint
from test_private_scan_lookup_journey import _scan_pdf

_QUESTION = "What is the RAVEN flow?"
_LINE = "  RAVEN flow 37 L/min  "
_LINES = ((_LINE, "Mark: [unreadable]"), ("IBIS pressure 6 bar",))
_REQUEST_ID = "synthetic-scan-answer"
_PNG = observation_fixture._PNG


@pytest.fixture
def scan(tmp_path):
    original = _scan_pdf()
    approved = tmp_path / "approved"
    approved.mkdir()
    (approved / "scan.pdf").write_bytes(original)
    root = str(tmp_path / "store")
    source = Source(
        logical_id="synthetic-scan-answer", relative_path="scan.pdf", display_uri="scan.pdf",
        corpus="scans", version="1", access_labels=("staff",), processing_approved=True,
        redistribution_rights="allowed", media_type="application/pdf", size=len(original),
        sha256=sha256(original).hexdigest(),
    )
    with closing(OriginalStore(root)) as originals:
        public = originals.admit(approved, source)
        narrow = originals.admit(
            approved, source.model_copy(update={"access_labels": ("review", "staff")}),
        )
    route = RouteConfig(
        base_url=observation_fixture._BASE_URL, model="synthetic-qwen", timeout_seconds=5,
        capabilities=RouteCapabilities(vision=True, json_mode=True),
    )
    config = GeneratorConfig(
        route=route, context_expected_tokens=256, output_reserve_tokens=64,
        deadline_seconds=5.0, max_retries=0,
    )
    model = ModelIdentity(
        name=route.model, adapter="gateway-responses",
        declared_capabilities=frozenset({Capability.TEXT, Capability.VISION, Capability.JSON_MODE}),
    )
    backend = gateway_backend_fingerprint(route)
    projector = observation_fixture._PROJECTOR
    pages = []
    with closing(Store(root)) as derived:
        for revision, number in ((public, 1), (public, 2), (narrow, 1)):
            binding = OriginalPageImageBinding(
                revision.revision_id, revision.blob, number, 1, 1,
                "synthetic-approved-raster", sha256(_PNG).hexdigest(),
            )
            scope, = catalog((revision,))
            work = PageWork(
                binding, model, backend, projector, fingerprint("synthetic-approved-producer"),
                _scope_fingerprint(scope),
            )
            request = build_page_transcription_request(
                binding, model=model, request_id=f"prepare-{number}",
                max_output_tokens=32, deadline_seconds=1.0,
            )
            observed = PageObservation(
                binding, request.request_id, PageTranscription(_LINES[number - 1], number == 1),
                backend, model, projector, fingerprint(request.items[0].text), None,
            )
            pages.append(ReviewedPage(publish_observation(derived, work, observed), work, revision))
    inventory = prepare_stored_page_inventory(
        root, tuple((page.work.binding, _PNG) for page in pages),
        max_pages=len(pages), max_bytes=len(_PNG) * len(pages), end=monotonic() + 10.0,
    )
    return SimpleNamespace(
        root=root, original=original, pages=tuple(pages), inventory=inventory,
        model=model, config=config, backend=backend, projector=projector,
        grants=Grants(schema_version=1, corpora=("scans",), versions=("1",), labels=("staff",)),
        restrictions=Restrictions(schema_version=1, versions=("1",)),
    )


def test_scan_answer_fixture_preconditions(scan):
    chosen, other, excluded = scan.pages
    assert b"/Count 2" in scan.original and b"/Subtype /Image" in scan.original
    assert chosen.revision.revision_id != excluded.revision.revision_id
    assert chosen.revision.blob == excluded.revision.blob
    assert len({page.work.binding.image_ref.image_id for page in scan.pages}) == 3
    assert len({page.manifest_id for page in scan.pages}) == 3
    for page in (chosen, other, excluded):
        binding = page.work.binding
        record = scan.inventory.lookup(binding.image_ref.image_id)
        assert record.binding == binding and record.png == _PNG and record.revision == page.revision
        _, blocks = read_reviewed_page_blocks(
            scan.root, page.manifest_id, page.work, revision=page.revision,
            authorize=lambda work, cutoff: work == page.work, end=monotonic() + 10.0,
        )
        assert tuple(block.text for block in blocks) == _LINES[binding.page_number - 1]


@pytest.mark.parametrize("case", [
    "success", "denied-before-post", "mismatch", "withdraw-after-post",
])
def test_scan_answer_binds_only_an_exact_reviewed_line(scan, monkeypatch, case):
    from slaif_raggedized_helper.private_page_transcription import PageQuote
    from slaif_raggedized_helper.private_scan_answer import ScanLineAnswer, answer_scan_line

    chosen, other, excluded = scan.pages
    eligible = (chosen, other)
    binding = chosen.work.binding
    image_id = binding.image_ref.image_id
    end = monotonic() + 15.0
    transport = GatewayTransport(scan.config.route.base_url, timeout_seconds=5.0)
    events, loads, lookups, rendered, posts = [], [], [], [], []
    review_current = image_allowed = True
    approvals = {(page.manifest_id, page_work_key(page.work)) for page in eligible}

    def verify_original(page, cutoff):
        with closing(OriginalStore._open_existing(scan.root, end=cutoff)) as originals:
            revision, body = originals.read_verified(page.revision.revision_id, max_bytes=4096)
        assert revision == page.revision and body == scan.original
        assert revision.blob == page.work.binding.original_sha256

    def authorize(pages, cutoff):
        assert pages == eligible and type(cutoff) is float and monotonic() < cutoff <= end
        events.append(("review", cutoff, review_current))
        for page in pages:
            scope, = catalog((page.revision,))
            assert reader_allows(scope, scan.grants, scan.restrictions)
            assert page.work.scope_fingerprint == _scope_fingerprint(scope)
            assert (page.manifest_id, page_work_key(page.work)) in approvals
            verify_original(page, cutoff)
        return review_current

    def allow_image(page, cutoff):
        assert page == chosen and type(cutoff) is float and monotonic() < cutoff <= end
        events.append(("image", cutoff, image_allowed))
        verify_original(page, cutoff)
        assert page.work.backend_fingerprint == scan.backend and page.work.model == scan.model
        assert page.work.projector_fingerprint == scan.projector
        return image_allowed

    load = Store.load
    lookup = PageInventory.lookup

    def track_load(store, locator):
        loads.append(locator)
        return load(store, locator)

    def track_lookup(inventory, selected_id):
        assert inventory is scan.inventory and selected_id == image_id
        assert any(phase == "image" and allowed for phase, _, allowed in events)
        lookups.append(selected_id)
        return lookup(inventory, selected_id)

    def observe(request, payload, render_attempt, cutoff):
        nonlocal image_allowed
        assert request.purpose is GeneratorPurpose.ANSWER and request.request_id == _REQUEST_ID
        assert request.images == [binding.image_ref] and request.model == scan.model
        assert monotonic() < cutoff < end and 0 < request.deadline_seconds <= 5.0
        prompt = request.items[0].text
        assert json.dumps(_QUESTION) in prompt
        assert all(line not in prompt for lines in _LINES for line in lines)
        assert json.loads(payload) == {
            "model": scan.model.name, "store": False,
            "max_output_tokens": 64, "text": {"format": {"type": "json_object"}},
            "input": [{"type": "message", "role": "user", "content": [
                {"type": "input_text", "text": prompt},
                {"type": "input_image", "image_url":
                 "data:image/png;base64," + b64encode(_PNG).decode("ascii")},
            ]}],
        }
        rendered.append((payload, cutoff, prompt))
        events.append(("budget", cutoff, True))
        if case == "denied-before-post":
            image_allowed = False
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=scan.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        nonlocal review_current
        assert owner is transport and path == RESPONSES_PATH
        assert (body, deadline) == rendered[0][:2]
        after_budget = events[events.index(("budget", deadline, True)) + 1:]
        assert ("review", deadline, True) in after_budget
        assert ("image", deadline, True) in after_budget
        posts.append(body)
        events.append(("post", deadline, True))
        if case == "withdraw-after-post":
            review_current = False
        line = _LINE.strip() if case == "mismatch" else _LINE
        return 200, observation_fixture._provider_response(
            json.dumps({"quote": line}), {"input_tokens": 31, "output_tokens": 0},
        )

    monkeypatch.setattr(Store, "load", track_load)
    monkeypatch.setattr(PageInventory, "lookup", track_lookup)
    monkeypatch.setattr(GatewayTransport, "post_json", post)
    budget = GatewayRenderedBudgetRoute(
        256, "synthetic-count-policy", "synthetic-template",
        GatewayRenderedBudgetObserverWithEnd(observe),
    )
    options = dict(
        grants=scan.grants, restrictions=scan.restrictions, authorize=authorize,
        inventory=scan.inventory, allow_image=allow_image, request_id=_REQUEST_ID,
        model=scan.model, projector_fingerprint=scan.projector, config=scan.config,
        transport=transport, budget=budget, end=end,
    )
    if case in {"denied-before-post", "withdraw-after-post"}:
        with pytest.raises(ValueError) as caught:
            answer_scan_line(scan.root, scan.pages, _QUESTION, **options)
        assert caught.value.__cause__ is caught.value.__context__ is None
        assert any(phase == ("image" if not image_allowed else "review") and not allowed
                   for phase, _, allowed in events)
    else:
        answer = answer_scan_line(scan.root, scan.pages, _QUESTION, **options)
        if case == "mismatch":
            assert answer is None
        else:
            assert type(answer) is ScanLineAnswer and type(answer.observation) is PageQuote
            assert answer.hit.image_id == image_id and answer.hit.manifest_id == chosen.manifest_id
            assert answer.hit.work_key == page_work_key(chosen.work)
            assert answer.hit.scope == catalog((chosen.revision,))[0]
            assert answer.hit.revision_id == chosen.revision.revision_id
            assert answer.hit.page_number == 1
            assert answer.block in answer.hit.blocks and answer.block.text == _LINE
            assert answer.block.revision_id == chosen.revision.revision_id
            assert answer.block.anchor == "page:1:line:1" and answer.block.page_ref == "page:1"
            assert answer.block.origin == "visual_transcription"
            assert answer.block.uncertainty == (
                "reviewed visual transcription with unreadable material"
            )
            assert answer.observation.binding == binding and answer.observation.quote == _LINE
            assert answer.observation.request_id == _REQUEST_ID
            assert answer.observation.prompt_fingerprint == fingerprint(rendered[0][2])
            assert answer.observation.usage.input_tokens == 31
            assert answer.observation.usage.output_tokens == 0
            assert ("image", end, True) in events and ("review", end, True) in events

    assert len(rendered) == 1 and len(posts) == (0 if case == "denied-before-post" else 1)
    assert loads == [chosen.manifest_id, other.manifest_id]
    assert excluded.manifest_id not in loads and lookups and set(lookups) == {image_id}
