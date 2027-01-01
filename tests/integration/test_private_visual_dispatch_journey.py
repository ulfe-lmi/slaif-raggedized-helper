"""Explicit visual-only serving over the existing supervised loopback process.

The image-only PDF and retained reviewed pages come from the owned scan
fixture. PNGs, review approval, Gateway readiness and the provider reply
are synthetic. This test supplies the in-process mode directly.
"""

from concurrent.futures import Future
from hashlib import sha256
import json
from queue import Queue
from threading import Event, Thread
from time import monotonic

import pytest

from slaif_raggedized_helper import private_online_listener as listener
from slaif_raggedized_helper import private_online_serving_process as process
from slaif_raggedized_helper.model_clients.gateway import (
    RESPONSES_PATH,
    GatewayRenderedBudgetObservation,
    GatewayRenderedBudgetObserverWithEnd,
    GatewayRenderedBudgetRoute,
)
from slaif_raggedized_helper.model_clients.transport import GatewayTransport
from slaif_raggedized_helper.private_online_page_inventory import prepare_stored_page_inventory
from slaif_raggedized_helper.private_online_serving_pages import ServingPages
from slaif_raggedized_helper.private_policy_request import _call_deadline_ms
from slaif_raggedized_helper.private_scan_profile import ScanProfile
from slaif_raggedized_helper.private_scan_roster import check_scan_roster, scan_roster_bytes
from slaif_raggedized_helper.private_scan_roster_sources import verify_scan_sources
from slaif_raggedized_helper.private_visual_dispatch import VisualDispatch
from test_private_citation_source import _write_private
from test_private_page_observation_journey import _provider_response
from test_private_scan_answer_journey import _LINE, _PNG, _QUESTION
from test_private_scan_loopback import _exchange, wire
from test_private_scan_owned_journey import (
    _CAP,
    _assert_settled,
    owned_scan,  # noqa: F401
    scan,  # noqa: F401
    serving,  # noqa: F401
)
from test_private_scan_policy_journey import _SUPPLIED
import test_private_scan_serving_journey as fixtures


@pytest.fixture
def visual_owned(request, monkeypatch):
    # Admit search at the existing request boundary so its refusal exercises visual dispatch.
    monkeypatch.setattr(fixtures, "_OPERATIONS", ("answer", "search", "sources:read"))
    return request.getfixturevalue("owned_scan")


def test_supervised_visual_dispatch_journey(visual_owned, tmp_path, monkeypatch):
    owned = visual_owned
    session = owned.serving
    scan_world, end = session.scan, session.end
    pages = (session.chosen, session.other)
    revision = pages[0].revision
    assert pages[1].revision == revision
    # The roster journey separately proves no_native_chunks for this same fixture.
    directory = tmp_path / "roster"
    directory.mkdir(mode=0o700)
    path = directory / "selected.json"
    raw = scan_roster_bytes(pages, generation=1, end=end)
    _write_private(path, raw)
    pin = sha256(raw).hexdigest()

    def pinned(cutoff):
        return check_scan_roster(str(path), pin, pages, generation=1, end=cutoff)

    assert pinned(end)
    bindings = verify_scan_sources(
        pages, originals_root=owned.roots.originals, derived_root=owned.roots.derived,
        aggregate_read_cap=revision.source.size,
        authorize_review=lambda page, cutoff: page in pages and cutoff is end,
        end=end,
    )
    assert bindings == {revision.revision_id: owned.revisions[revision.revision_id]}
    inventory = prepare_stored_page_inventory(
        owned.roots.originals, tuple((page.work.binding, _PNG) for page in pages),
        max_pages=2, max_bytes=2 * len(_PNG), end=end,
    )
    page_records = ServingPages(inventory, owned.pages.custody)
    approved_policy = session.reader.read_selection()
    gateway_consent = True

    def current(cutoff):
        return (
            gateway_consent is True and pinned(cutoff)
            and session.reader.read_selection(deadline_ms=_call_deadline_ms(cutoff))
            == approved_policy and monotonic() < cutoff
        )

    transport = GatewayTransport(scan_world.config.route.base_url, timeout_seconds=5.0)
    rendered, posts = [], []

    def observe(request, payload, render_attempt, cutoff):
        assert request.images == [pages[0].work.binding.image_ref]
        assert monotonic() < cutoff
        rendered.append(payload)
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=scan_world.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        assert owner is transport and path == RESPONSES_PATH and monotonic() < deadline
        posts.append(body)
        return 200, _provider_response(
            json.dumps({"quote": _LINE}), {"input_tokens": 31, "output_tokens": 4},
        )

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    profile = ScanProfile(
        root=owned.roots.derived, pages=pages, inventory=inventory,
        authorize=lambda eligible, question, _: eligible == pages and question == _QUESTION,
        allow_image=lambda page, question, _: page == pages[0] and question == _QUESTION,
        approve_citation=lambda page, question, _: page == pages[0] and question == _QUESTION,
        model=scan_world.model, projector_fingerprint=scan_world.projector,
        config=scan_world.config, transport=transport,
        budget=GatewayRenderedBudgetRoute(
            256, "synthetic-count-policy", "synthetic-template",
            GatewayRenderedBudgetObserverWithEnd(observe),
        ),
        record_usage=lambda *_: True,
    )
    mode = VisualDispatch(
        profile=profile, reader=session.reader, store_roots=owned.roots,
        page_records=page_records, revision_bindings=bindings, current=current,
    )
    deps = wire._deps(dict(
        reader=session.reader, store_roots=owned.roots, store_root=owned.roots.snapshots,
        page_records=page_records, revision_bindings=bindings, scan_profile=mode,
        restrictions=scan_world.restrictions, slots=session.pool,
        body_cap_bytes=_CAP, byte_ceiling=_CAP,
    ))
    bound, finished, stop = Queue(maxsize=1), Future(), Event()
    bootstrap = listener.bootstrap_private_listener

    def capture_listener(*args):
        sock = bootstrap(*args)
        bound.put_nowait(sock)
        return sock

    monkeypatch.setattr(listener, "bootstrap_private_listener", capture_listener)

    def serve():
        try:
            finished.set_result(process.serve_private_serving_process(
                "127.0.0.1", 0, 4, accept_wait_seconds=0.1, operation_duration_seconds=4.0,
                stop_requested=stop.is_set, **deps,
            ))
        except BaseException as error:
            finished.set_exception(error)

    worker = Thread(target=serve, daemon=True)
    worker.start()
    sock = None
    try:
        sock = bound.get(timeout=5.0)
        address = sock.getsockname()
        public = [(b"Host", b"synthetic-visual-dispatch")]
        protected = [*public, (b"Authorization", b"Bearer " + _SUPPLIED)]
        body = json.dumps({
            "question": _QUESTION, "corpus_ids": ["scans"], "product_version": "1",
        }).encode("utf-8")

        def get(target, headers=public):
            return _exchange(address, wire._raw_head("GET", target, headers))

        def query(target):
            headers = [*protected, (b"Content-Length", str(len(body)).encode("ascii"))]
            return _exchange(address, wire._raw_head("POST", target, headers) + body)

        def refused(reply, status, code):
            actual, payload = reply
            assert actual == status and json.loads(payload)["code"] == code
            assert _PNG not in payload and _LINE.encode() not in payload

        assert get("/healthz") == (200, b"alive")
        assert get("/readyz") == (200, b"ready")
        assert query("/v1/search")[0] == 503
        revision_path = f"/v1/sources/{revision.revision_id}"
        refused(get(revision_path, protected), 404, "source-unavailable")
        refused(get(f"{revision_path}/spans/{'a' * 64}", protected), 404, "source-unavailable")
        assert rendered == posts == []
        gateway_consent = False
        assert get("/readyz") == (503, b"unavailable")
        refused(query("/v1/answer"), 503, "profile-unavailable")
        assert rendered == posts == []
        gateway_consent = True

        status, payload = query("/v1/answer")
        assert status == 200
        answer = json.loads(payload)
        request_id = answer["request_id"]
        citation = dict(owned.citation, request_id=request_id)
        assert answer == {
            "request_id": request_id, "evidence_kind": "reviewed_scan",
            "status": "answered", "answer": _LINE, "citations": [citation],
        }
        assert get(citation["image_path"], protected) == (200, _PNG)
        assert len(posts) == 1 and rendered == posts

        session.select(2, (session.narrow_scope,))
        refused(get(citation["image_path"], protected), 404, "source-unavailable")
        assert get("/readyz") == (503, b"unavailable")
        refused(query("/v1/answer"), 503, "profile-unavailable")
        # Refresh synthetic epoch consent while the reader remains withdrawn.
        approved_policy = session.reader.read_selection()
        assert get("/readyz") == (200, b"ready")
        refused(get(citation["image_path"], protected), 404, "source-unavailable")

        session.select(3, (session.scope,))
        approved_policy = session.reader.read_selection()
        assert get(citation["image_path"], protected) == (200, _PNG)
        replacement = directory / "replacement.json"
        _write_private(replacement, scan_roster_bytes(pages, generation=2, end=end))
        replacement.replace(path)
        refused(get(citation["image_path"], protected), 404, "source-unavailable")
        assert get("/readyz") == (503, b"unavailable")
        refused(query("/v1/answer"), 503, "profile-unavailable")
        assert get("/healthz") == (200, b"alive")
        assert len(posts) == 1 and rendered == posts
    finally:
        stop.set()
        worker.join(timeout=5.0)
        if worker.is_alive() and sock is not None:
            sock.close()
            worker.join(timeout=5.0)
        assert not worker.is_alive()

    assert finished.result(timeout=0) == process.PrivateServingProcessOutcome(
        process.KIND_STOPPED, None,
    )
    assert sock.fileno() == -1
    assert session.pool._active == session.pool._answer_active == 0
    assert not (session.pool._live or session.pool._principals)
    _assert_settled(page_records)
