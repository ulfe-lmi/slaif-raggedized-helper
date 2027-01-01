"""One reviewed scan answer and owned image follow across separate store roots."""

from base64 import b64encode
import json
from pathlib import Path
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper.config import ServingStoreRootsConfig
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_revision_binding import (
    _prepare_revision_binding_fixed_end,
)
from slaif_raggedized_helper.private_online_serving_pages import ServingPages
from slaif_raggedized_helper.private_online_serving_stores import (
    ExistingStorePair,
    PageStoreCustody,
)
from slaif_raggedized_helper.private_page_visual_blocks import read_reviewed_page_blocks
from slaif_raggedized_helper.private_scan_profile import ScanProfile
from slaif_raggedized_helper.schema import UsageMetrics
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_online_serving_connection import _raw_head
from test_private_page_observation_journey import _provider_response
from test_private_scan_answer_journey import _LINE, _PNG, _QUESTION
from test_private_scan_connection import _exchange
from test_private_scan_policy_journey import _SUPPLIED
from test_private_scan_serving_journey import _assert_free, scan, serving  # noqa: F401

_REQUEST = "synthetic-owned-scan"
_CAP = 4096


@pytest.fixture
def owned_scan(serving, tmp_path):  # noqa: F811
    originals = Path(serving.scan.root)
    derived = tmp_path / "reviews"
    snapshots = tmp_path / "snapshots"
    for path in (derived, snapshots):
        path.mkdir(mode=0o700)
    # The shared fixture has already closed both stores. Move its actual derived
    # subtree, preserving the reviewed manifests, objects and original identities.
    (originals / "derived").rename(derived / "derived")
    assert {path.name for path in originals.iterdir()} == {"blobs", "revisions"}
    assert tuple(path.name for path in derived.iterdir()) == ("derived",)
    roots = ServingStoreRootsConfig(
        originals=str(originals), derived=str(derived), snapshots=str(snapshots),
    )
    handoff = serving.handoff(request_id=_REQUEST, corpus_ids=["scans"], product_version="1")
    revisions = {
        revision_id: _prepare_revision_binding_fixed_end(
            roots.originals, revision_id, read_cap=_CAP, end=serving.end,
        )
        for revision_id in {page.revision.revision_id for page in serving.scan.pages}
    }
    chosen = serving.chosen
    _, blocks = read_reviewed_page_blocks(
        roots.derived, chosen.manifest_id, chosen.work, revision=chosen.revision,
        authorize=lambda work, cutoff: work is chosen.work and cutoff == serving.end,
        end=serving.end,
    )
    block, = (block for block in blocks if block.text == _LINE)
    scope = serving.scope
    image_path = f"/v1/images/{chosen.work.binding.image_ref.image_id}"
    citation = dict(
        request_id=_REQUEST, document_id=scope.document_id, document_revision=scope.revision_id,
        product_version=scope.version, page_number=1, image_path=image_path, excerpt=_LINE,
        origin=block.origin, uncertainty=block.uncertainty,
        source_span=dict(block_id=block.block_id, anchor="page:1:line:1", start=0, end=len(_LINE)),
    )
    return SimpleNamespace(
        serving=serving, roots=roots, handoff=handoff, revisions=revisions,
        pages=ServingPages(serving.scan.inventory, PageStoreCustody()), citation=citation,
    )


def _assert_settled(pages):
    assert pages.custody.pair is None and not pages.custody._reservation.locked()


def _follow(owned, path, *, request_id, end):
    raw = _raw_head("GET", path, (
        (b"Host", b"synthetic-owned-scan"), (b"Authorization", b"Bearer " + _SUPPLIED),
    ))
    response = _exchange(
        raw, end, request_id, reader=owned.serving.reader,
        restrictions=owned.serving.scan.restrictions, store_root=owned.roots.snapshots,
        store_roots=owned.roots, page_records=owned.pages, revision_bindings=owned.revisions,
        body_cap_bytes=_CAP, byte_ceiling=_CAP,
    )
    _assert_settled(owned.pages)
    return response


def _assert_current_then_withdrawn_follow(owned, path):
    session = owned.serving
    end = max(monotonic() + 20.0, session.end + 1.0)
    assert _follow(owned, path, request_id="synthetic-owned-follow", end=end) == (200, _PNG)
    session.select(2, (session.narrow_scope,))
    status, body = _follow(
        owned, path, request_id="synthetic-owned-withdrawn", end=max(monotonic() + 20.0, end + 1.0),
    )
    assert status == 404 and json.loads(body)["code"] == "source-unavailable"
    assert _PNG not in body


def test_owned_scan_fixture_and_current_image_follow(owned_scan):
    owned = owned_scan
    assert owned.handoff.route_admission.request.question == _QUESTION
    assert owned.handoff.end == owned.serving.end
    assert owned.pages.inventory is owned.serving.scan.inventory
    _assert_free(owned.serving.pool, owned.handoff.route_admission)
    _assert_current_then_withdrawn_follow(owned, owned.citation["image_path"])


def test_owned_scan_answer_and_image_follow(owned_scan, monkeypatch):
    from slaif_raggedized_helper.private_scan_profile import stage_owned_profile_answer

    owned = owned_scan
    session = owned.serving
    fixture, chosen, end = session.scan, session.chosen, session.end
    transport = GatewayTransport(fixture.config.route.base_url, timeout_seconds=5.0)
    posts, rendered, accounted, held_stores = [], [], [], []

    def authorize(pages, question, cutoff):
        return (
            pages == (chosen, session.other) and question == _QUESTION
            and monotonic() < cutoff <= end
        )

    def allow_image(page, question, cutoff):
        return page == chosen and question == _QUESTION and monotonic() < cutoff <= end

    def approve_citation(page, question, cutoff):
        assert allow_image(page, question, cutoff) and len(posts) == 1
        pair = owned.pages.custody.pair
        assert type(pair) is ExistingStorePair and pair.end == end and pair.derived is None
        original = pair.original
        assert type(original) is OriginalStore and str(original.root) == owned.roots.originals
        assert owned.pages.custody._reservation.locked() and session.pool._active == 1
        assert original.read_verified(chosen.revision.revision_id, max_bytes=_CAP) == (
            chosen.revision, fixture.original,
        )
        held_stores.append(original)
        return True

    def observe(request, payload, render_attempt, cutoff):
        assert request.request_id == _REQUEST and request.images == [chosen.work.binding.image_ref]
        assert monotonic() < cutoff <= end
        rendered.append(payload)
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=_REQUEST,
            backend_fingerprint=fixture.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        assert owner is transport and path == RESPONSES_PATH and monotonic() < deadline <= end
        posts.append(body)
        return 200, _provider_response(
            json.dumps({"quote": _LINE}), {"input_tokens": 31, "output_tokens": 4},
        )

    def usage(request_id, status, observed, cutoff):
        assert session.pool._active == 0
        accounted.append((request_id, status, observed, cutoff))
        return True

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    profile = ScanProfile(
        root=owned.roots.derived, pages=fixture.pages, inventory=owned.pages.inventory,
        authorize=authorize, allow_image=allow_image, approve_citation=approve_citation,
        model=fixture.model, projector_fingerprint=fixture.projector, config=fixture.config,
        transport=transport, budget=GatewayRenderedBudgetRoute(
            256, "synthetic-count-policy", "synthetic-template",
            GatewayRenderedBudgetObserverWithEnd(observe),
        ),
        record_usage=usage,
    )
    staged = stage_owned_profile_answer(
        owned.handoff, scan_profile=profile, reader=session.reader, request_id=_REQUEST,
        restrictions=fixture.restrictions, end=end, pool=session.pool, store_roots=owned.roots,
        store_root=owned.roots.snapshots, page_records=owned.pages,
        revision_bindings=owned.revisions, byte_ceiling=_CAP, body_cap_bytes=_CAP,
    )
    assert staged.status == 200 and json.loads(staged.body) == dict(
        request_id=_REQUEST, evidence_kind="reviewed_scan", status="answered", answer=_LINE,
        citations=[owned.citation],
    )
    assert held_stores and all(store is held_stores[0] and store._closed for store in held_stores)
    _assert_settled(owned.pages)
    _assert_free(session.pool, owned.handoff.route_admission)
    body, = posts
    assert rendered == [body]
    content = json.loads(body)["input"][0]["content"]
    assert [item["type"] for item in content] == ["input_text", "input_image"]
    assert content[1]["image_url"] == "data:image/png;base64," + b64encode(_PNG).decode("ascii")
    assert _SUPPLIED not in body
    assert accounted == [
        (_REQUEST, "answered", UsageMetrics(input_tokens=31, output_tokens=4), end),
    ]
    image_path = json.loads(staged.body)["citations"][0]["image_path"]
    _assert_current_then_withdrawn_follow(owned, image_path)
