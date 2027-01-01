"""Checked connection coverage for the configured scan answer route."""

from contextlib import ExitStack
import json
from time import monotonic

import pytest

from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_serving_stores import (
    AnswerStoreCustody,
    RetainedSpanStoreCustody,
    SearchStoreCustody,
)
from slaif_raggedized_helper.private_scan_profile import ScanProfile
from slaif_raggedized_helper.source_admission import OriginalStore
from test_private_online_serving_input import _answer_head
from test_private_page_observation_journey import _provider_response
from test_private_scan_answer_journey import _LINE, _QUESTION
from test_private_scan_connection import _exchange, wire
from test_private_scan_owned_journey import (
    _CAP,
    _REQUEST,
    _assert_current_then_withdrawn_follow,
    _assert_settled,
    owned_scan,  # noqa: F401 - shared fixture
    scan,  # noqa: F401 - shared fixture
    serving,  # noqa: F401 - shared fixture
)
from test_private_scan_policy_journey import _SUPPLIED
from test_private_scan_serving_journey import _assert_free


@pytest.mark.parametrize(("case", "status", "code"), [
    ("answer", 200, None),
    ("mixed", 500, "route-internal"),
    ("partial", 500, "route-internal"),
    ("uninitialized", 500, "route-internal"),
    ("roots", 500, "route-internal"),
    ("readiness", 503, "profile-unavailable"),
    ("route", 503, "profile-unavailable"),
])
def test_configured_scan_connection(owned_scan, monkeypatch, case, status, code):  # noqa: F811
    owned = owned_scan
    session = owned.serving
    fixture, chosen, end = session.scan, session.chosen, session.end
    monkeypatch.setattr(wire, "EPOCH", 1)
    if case == "route":
        assert wire.ROUTE_ID != fixture.backend
    else:
        monkeypatch.setattr(wire, "ROUTE_ID", fixture.backend)

    transport = GatewayTransport(fixture.config.route.base_url, timeout_seconds=5.0)
    rendered, posts, usage = [], [], []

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
        assert owner is transport and path == RESPONSES_PATH and deadline <= end
        assert rendered == [body]
        assert owned.pages.custody.pair is not None and session.pool._active == 1
        posts.append(body)
        return 200, _provider_response(
            json.dumps({"quote": _LINE}), {"input_tokens": 31, "output_tokens": 4},
        )

    def account(request_id, result, observed, cutoff):
        assert session.pool._active == 0
        usage.append((request_id, result, observed.input_tokens, observed.output_tokens, cutoff))
        return True

    def approve(page, question, cutoff):
        return page == chosen and question == _QUESTION and monotonic() < cutoff <= end

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    profile = ScanProfile(
        root=owned.roots.derived, pages=fixture.pages, inventory=owned.pages.inventory,
        authorize=lambda pages, question, cutoff: (
            pages == (chosen, session.other) and question == _QUESTION
            and monotonic() < cutoff <= end
        ),
        allow_image=approve, approve_citation=approve, model=fixture.model,
        projector_fingerprint=fixture.projector, config=fixture.config, transport=transport,
        budget=GatewayRenderedBudgetRoute(
            256, "synthetic-count-policy", "synthetic-template",
            GatewayRenderedBudgetObserverWithEnd(observe),
        ),
        record_usage=account,
    )
    holders = dict(
        store_custody=SearchStoreCustody(),
        answer_store_custody=AnswerStoreCustody(),
        span_store_custody=RetainedSpanStoreCustody(),
    )
    options = dict(
        **holders, page_records=owned.pages, revision_bindings=owned.revisions,
        reader=session.reader, restrictions=fixture.restrictions, slots=session.pool,
        store_roots=owned.roots, store_root=owned.roots.snapshots, scan_profile=profile,
        expected_snapshot_id=wire.SNAPSHOT_ID, body_cap_bytes=_CAP, byte_ceiling=_CAP,
        selection=wire._selection(), gateway=wire._ready_gateway(), profile=wire._ready_profile(),
        snapshot=None if case == "readiness" else wire._snapshot_observation(),
    )
    if case == "partial":
        options["span_store_custody"] = None
    if case == "uninitialized":
        options["answer_store_custody"] = object.__new__(AnswerStoreCustody)
    if case == "roots":
        options["store_root"] = owned.roots.derived
    body = json.dumps({
        "question": _QUESTION, "corpus_ids": ["scans"], "product_version": "1",
    }).encode("utf-8")
    request = _answer_head(body, auth=b"Bearer " + _SUPPLIED) + body

    with ExitStack() as stack:
        if case == "mixed":
            originals = OriginalStore._open_existing(owned.roots.originals, end=end)
            stack.callback(originals.close)
            options["originals"] = originals
        actual_status, response = _exchange(request, end, _REQUEST, **options)
    assert actual_status == status
    _assert_settled(owned.pages)
    _assert_free(session.pool, owned.handoff.route_admission)
    for holder in holders.values():
        assert holder.pair is None and not holder._reservation.locked()

    if code is None:
        assert json.loads(response) == dict(
            request_id=_REQUEST, evidence_kind="reviewed_scan", status="answered", answer=_LINE,
            citations=[owned.citation],
        )
        assert len(posts) == 1
        assert usage == [(_REQUEST, "answered", 31, 4, end)]
        _assert_current_then_withdrawn_follow(owned, owned.citation["image_path"])
    else:
        assert json.loads(response)["code"] == code
        assert _LINE.encode("utf-8") not in response
        assert rendered == posts == usage == []
