"""Checked connection staging for explicitly supervised visual-only requests."""

from contextlib import closing
import json

import pytest

from slaif_raggedized_helper import private_online_serving_connection as conn
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_scan_profile import ScanProfile
from slaif_raggedized_helper.private_visual_dispatch import VisualDispatch
from test_private_online_serving_input import _answer_head
from test_private_page_observation_journey import _provider_response
from test_private_scan_answer_journey import _LINE, _PNG, _QUESTION
from test_private_scan_connection import _exchange, wire
from test_private_scan_owned_journey import (
    _CAP,
    _REQUEST,
    _assert_settled,
    owned_scan,  # noqa: F401 - shared fixture
    scan,  # noqa: F401 - shared fixture
    serving,  # noqa: F401 - shared fixture
)
from test_private_scan_policy_journey import _SUPPLIED
import test_private_scan_serving_journey as serving_fixtures
from test_private_scan_serving_journey import _assert_free


@pytest.fixture(autouse=True)
def search_permission(monkeypatch):
    # The fixture admits search so the checked connection can stage its visual refusal.
    monkeypatch.setattr(serving_fixtures, "_OPERATIONS", ("answer", "search", "sources:read"))


def _unexpected(*args, **kwargs):
    pytest.fail("the visual route reached a native or unapproved collaborator")


def _request(route, owned):
    supplied = b"Bearer " + _SUPPLIED
    if route == "health":
        return wire._health_head(auth=None)
    if route == "readiness":
        return wire._ready_head(auth=None)
    if route == "answer":
        body = json.dumps({
            "question": _QUESTION, "corpus_ids": ["scans"], "product_version": "1",
        }).encode("utf-8")
        return _answer_head(body, auth=supplied) + body
    if route == "search":
        body = b'{"question":"synthetic scan","corpus_ids":["scans"],"limit":2}'
        return wire._raw_head("POST", "/v1/search", (
            (b"Host", b"synthetic-visual"), (b"Authorization", supplied),
            (b"Content-Length", str(len(body)).encode("ascii")),
        )) + body
    revision = owned.serving.chosen.revision.revision_id
    target = owned.citation["image_path"] if route == "image" else f"/v1/sources/{revision}"
    if route == "span":
        target += "/spans/" + "f" * 64
    return wire._raw_head("GET", target, (
        (b"Host", b"synthetic-visual"), (b"Authorization", supplied),
    ))


@pytest.mark.parametrize(("route", "case", "status"), [
    ("health", "native", 200),
    ("readiness", "current", 200),
    ("readiness", "stale", 503),
    ("readiness", "truthy", 503),
    ("readiness", "fault", 503),
    ("readiness", "native", 503),
    ("readiness", "native-holder", 503),
    ("readiness", "dict", 503),
    ("readiness", "inventory", 503),
    ("readiness", "role-root", 503),
    ("readiness", "busy", 503),
    ("readiness", "changed-binding", 503),
    ("search", "native", 503),
    ("metadata", "native", 404),
    ("span", "native", 404),
    ("answer", "current", 200),
    ("answer", "stale", 503),
    ("answer", "late", 503),
    ("answer", "interrupt", None),
    ("image", "current", 200),
    ("image", "stale", 404),
    ("image", "late", 404),
    ("image", "interrupt", None),
])
def test_visual_only_connection(owned_scan, monkeypatch, route, case, status):  # noqa: F811
    owned = owned_scan
    session = owned.serving
    fixture, chosen, end = session.scan, session.chosen, session.end
    checks, posts, staged_images = [], [], []
    interruption = KeyboardInterrupt("synthetic visual current interruption")
    transport = GatewayTransport(fixture.config.route.base_url, timeout_seconds=5.0)

    def observe(request, payload, render_attempt, cutoff):
        assert request.request_id == _REQUEST and request.images == [chosen.work.binding.image_ref]
        assert cutoff <= end
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=_REQUEST,
            backend_fingerprint=fixture.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        assert owner is transport and path == RESPONSES_PATH and deadline <= end
        assert owned.pages.custody.pair is not None and session.pool._active == 1
        posts.append(body)
        return 200, _provider_response(
            json.dumps({"quote": _LINE}), {"input_tokens": 31, "output_tokens": 4},
        )

    def current(cutoff):
        assert cutoff is end
        _assert_settled(owned.pages)
        assert session.pool._active == 0
        checks.append(cutoff)
        if case == "changed-binding":
            object.__setattr__(visual, "revision_bindings", {})
        if case == "interrupt" and len(checks) == 2:
            raise interruption
        if case == "fault":
            raise ValueError("synthetic current observation refusal")
        if case == "truthy":
            return 1
        return case != "stale" and (case != "late" or len(checks) == 1)

    profile = ScanProfile(
        root=owned.roots.derived, pages=fixture.pages,
        inventory=None if case == "inventory" else owned.pages.inventory,
        authorize=lambda pages, question, cutoff: pages == (chosen, session.other),
        allow_image=lambda page, question, cutoff: page == chosen,
        approve_citation=lambda page, question, cutoff: page == chosen,
        model=fixture.model, projector_fingerprint=fixture.projector,
        config=fixture.config, transport=transport,
        budget=GatewayRenderedBudgetRoute(
            256, "synthetic-count-policy", "synthetic-template",
            GatewayRenderedBudgetObserverWithEnd(observe),
        ),
        record_usage=lambda request_id, result, usage, cutoff: True,
    )
    visual = VisualDispatch(
        profile=profile, reader=session.reader, store_roots=owned.roots,
        page_records=owned.pages, revision_bindings=owned.revisions, current=current,
    )
    assert repr(visual) == "VisualDispatch(<redacted>)"
    options = dict(
        scan_profile=visual, reader=session.reader, restrictions=fixture.restrictions,
        store_roots=owned.roots,
        store_root=owned.roots.derived if case == "role-root" else owned.roots.snapshots,
        page_records=owned.pages, slots=session.pool, body_cap_bytes=_CAP, byte_ceiling=_CAP,
        revision_bindings=dict(owned.revisions) if case == "dict" else owned.revisions,
    )
    if case == "native":
        options.update(selection=wire._selection(), snapshot=wire._snapshot_observation())
    if case == "native-holder":
        options["answer_store_custody"] = conn.oss.AnswerStoreCustody()
    monkeypatch.setattr(GatewayTransport, "post_json", post)
    real_stage_image = conn._stage_image

    def stage_image(*args, **kwargs):
        staged = real_stage_image(*args, **kwargs)
        staged_images.append(staged)
        return staged

    monkeypatch.setattr(conn, "_stage_image", stage_image)
    for module, name in (
        (conn, "_checked_plan_is_current"),
        (conn.pss, "project_readiness"),
        (conn.pssr, "_execute_connected_serving_search_operation"),
        (conn.psoa, "execute_online_serving_answer"),
    ):
        monkeypatch.setattr(module, name, _unexpected)

    request = _request(route, owned)
    if case == "interrupt":
        stream, peer = wire._pair()
        with closing(stream), closing(peer):
            peer.sendall(request)
            with pytest.raises(KeyboardInterrupt) as caught:
                wire._call(stream, end, request_id=_REQUEST, **options)
            assert caught.value is interruption and stream.fileno() == -1
            assert wire._read_all(peer) == b""
    else:
        reservation = owned.pages.custody._reservation
        if case == "busy":
            assert reservation.acquire(blocking=False)
        try:
            actual_status, response = _exchange(request, end, _REQUEST, **options)
        finally:
            if case == "busy":
                reservation.release()
        assert actual_status == status
        if route == "health":
            assert response == b"alive"
        elif route == "readiness":
            assert response == (b"ready" if status == 200 else b"unavailable")
        elif status == 503:
            assert json.loads(response)["code"] == "profile-unavailable"
        elif status == 404:
            assert json.loads(response) == {
                "code": "source-unavailable", "message": "resource unavailable",
                "request_id": _REQUEST,
            }
        elif route == "image":
            assert response == _PNG
        else:
            assert json.loads(response) == dict(
                request_id=_REQUEST, evidence_kind="reviewed_scan", status="answered", answer=_LINE,
                citations=[owned.citation],
            )

    if route in ("health", "search", "metadata", "span") or case in (
        "native", "native-holder", "dict", "inventory", "role-root", "busy",
    ):
        assert checks == []
    elif route == "readiness" or case == "stale":
        assert checks == [end]
    else:
        assert checks == [end, end]
    expected_post = route == "answer" and case in ("current", "late", "interrupt")
    assert len(posts) == int(expected_post)
    if route == "image" and case in ("current", "late", "interrupt"):
        image, = staged_images
        assert image.body == _PNG
    else:
        assert staged_images == []
    _assert_settled(owned.pages)
    _assert_free(session.pool, owned.handoff.route_admission)
