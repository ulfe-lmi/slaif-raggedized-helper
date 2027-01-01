"""The configured scan connection applies its peer check at Gateway dispatch."""

from contextlib import closing
from contextvars import copy_context
import json
import select
import socket
import struct
from time import monotonic

import pytest

from slaif_raggedized_helper import private_dispatch_peer as peer_guard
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
import test_private_online_serving_connection as wire
from test_private_online_serving_input import _answer_head
from test_private_page_observation_journey import _provider_response
import test_private_scan_answer_journey as journey
from test_private_scan_owned_journey import (
    _CAP,
    _REQUEST,
    _assert_settled,
    owned_scan,  # noqa: F401
    scan,  # noqa: F401
    serving,  # noqa: F401
)
from test_private_scan_serving_journey import _assert_free
from test_private_scan_policy_journey import _SUPPLIED


@pytest.mark.parametrize("terminal", [True, False], ids=["terminal-peer", "write-half-close"])
def test_configured_scan_observes_peer_at_dispatch(owned_scan, monkeypatch, terminal):  # noqa: F811
    session = owned_scan.serving
    scan_world = session.scan
    chosen = session.chosen
    monkeypatch.setattr(wire, "EPOCH", 1)
    monkeypatch.setattr(wire, "ROUTE_ID", scan_world.backend)
    transport = GatewayTransport(scan_world.config.route.base_url, timeout_seconds=5.0)
    posts, observed, stages, terminal_events = [], [], [], []
    pairs = []
    deliver = wire.conn.phrd.deliver_staged_http_response

    def observe(request, payload, render_attempt, cutoff):
        context = copy_context()
        observation = peer_guard._current.get()
        pairs.append(owned_scan.pages.custody.pair)
        observed.append((
            context, observation.peer if observation else None,
            observation.request_id if observation else None, request.request_id,
            session.pool._active, monotonic() < cutoff <= session.end,
        ))

        if terminal:
            poller = select.poll()
            poller.register(accepted, 0)
            client.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
            client.close()
            terminal_events.extend(events for _, events in poller.poll(1000))
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=scan_world.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        assert owner is transport and path == RESPONSES_PATH
        assert monotonic() < deadline <= session.end
        posts.append(body)
        return 200, _provider_response(
            json.dumps({"quote": journey._LINE}), {"input_tokens": 31, "output_tokens": 0},
        )

    def stage_delivery(staged, stream, **kwargs):
        stages.append(staged)
        return deliver(staged, stream, **kwargs)

    monkeypatch.setattr(GatewayTransport, "post_json", post)
    monkeypatch.setattr(wire.conn.phrd, "deliver_staged_http_response", stage_delivery)
    budget = GatewayRenderedBudgetRoute(
        256, "synthetic-count-policy", "synthetic-template",
        GatewayRenderedBudgetObserverWithEnd(observe),
    )
    profile = ScanProfile(
        root=owned_scan.roots.derived, pages=scan_world.pages, inventory=owned_scan.pages.inventory,
        authorize=lambda pages, question, _: pages == (chosen, session.other)
        and question == journey._QUESTION,
        allow_image=lambda page, question, _: page == chosen and question == journey._QUESTION,
        approve_citation=lambda page, question, _: page == chosen and question == journey._QUESTION,
        model=scan_world.model, projector_fingerprint=scan_world.projector,
        config=scan_world.config, transport=transport, budget=budget,
        record_usage=lambda *_: True,
    )
    body = json.dumps({
        "question": journey._QUESTION, "corpus_ids": ["scans"], "product_version": "1",
    }).encode("utf-8")
    request = _answer_head(body, auth=b"Bearer " + _SUPPLIED) + body

    holders = dict(
        store_custody=SearchStoreCustody(),
        answer_store_custody=AnswerStoreCustody(),
        span_store_custody=RetainedSpanStoreCustody(),
    )
    with socket.socket() as listener:
        listener.settimeout(2.0)
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        with socket.create_connection(listener.getsockname(), timeout=2.0) as client:
            accepted, _ = listener.accept()
            with closing(accepted):
                client.sendall(request)
                if not terminal:
                    client.shutdown(socket.SHUT_WR)
                result = wire._call(
                    accepted, session.end, _REQUEST, **holders, page_records=owned_scan.pages,
                    store_roots=owned_scan.roots, store_root=owned_scan.roots.snapshots,
                    revision_bindings=owned_scan.revisions, reader=session.reader,
                    restrictions=scan_world.restrictions, slots=session.pool,
                    scan_profile=profile, expected_snapshot_id=wire.SNAPSHOT_ID,
                    body_cap_bytes=_CAP, byte_ceiling=_CAP, selection=wire._selection(),
                    gateway=wire._ready_gateway(), profile=wire._ready_profile(),
                    snapshot=wire._snapshot_observation(),
                )
                assert accepted.fileno() == -1
                if not terminal:
                    with client.makefile("rb") as response:
                        raw = response.read(8193)

    (context, seen_peer, seen_id, request_id, active, within_cutoff), = observed
    assert active == 1 and within_cutoff
    assert seen_peer is accepted and seen_id == request_id == _REQUEST
    assert peer_guard._current.get() is None
    cleared = context.run(peer_guard._current.get)
    assert cleared.peer is None and cleared.request_id is None
    assert session.pool._active == session.pool._answer_active == 0
    assert not (session.pool._live or session.pool._principals)
    (pair,) = pairs
    assert pair.end is session.end and pair.derived is None and pair.original._closed
    _assert_settled(owned_scan.pages)
    _assert_free(session.pool, owned_scan.handoff.route_admission)
    for holder in holders.values():
        assert holder.pair is None and not holder._reservation.locked()
    (staged,) = stages
    answer = json.loads(staged.body)
    if terminal:
        assert any(events & select.POLLERR for events in terminal_events)
        assert posts == []
        assert result.kind == wire.conn.KIND_WITHHELD
        assert answer.get("answer") is None and not answer.get("citations")
    else:
        assert result.kind == wire.conn.KIND_COMPLETE and len(posts) == 1
        assert staged.status == 200 and raw == staged.head + staged.body
        assert answer == {
            "request_id": _REQUEST, "evidence_kind": "reviewed_scan",
            "status": "answered", "answer": journey._LINE, "citations": [owned_scan.citation],
        }
