"""The accepted scan connection applies its peer check at Gateway dispatch."""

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
from slaif_raggedized_helper.private_scan_profile import ScanProfile
from slaif_raggedized_helper.source_admission import OriginalStore
import test_private_online_serving_connection as wire
from test_private_online_serving_input import _answer_head
from test_private_page_observation_journey import _provider_response
import test_private_scan_answer_journey as journey
from test_private_scan_loopback import _borrowed_records, scan, serving  # noqa: F401
from test_private_scan_policy_journey import _SUPPLIED


@pytest.mark.parametrize("terminal", [True, False], ids=["terminal-peer", "write-half-close"])
def test_scan_profile_observes_peer_at_dispatch(serving, monkeypatch, terminal):  # noqa: F811
    scan_world = serving.scan
    chosen = serving.chosen
    binding = chosen.work.binding
    records, revisions = _borrowed_records(scan_world, serving.end)
    monkeypatch.setattr(wire, "EPOCH", 1)
    monkeypatch.setattr(wire, "ROUTE_ID", scan_world.backend)
    transport = GatewayTransport(scan_world.config.route.base_url, timeout_seconds=5.0)
    posts, observed, stages, terminal_events = [], [], [], []
    deliver = wire.conn.phrd.deliver_staged_http_response

    def observe(request, payload, render_attempt, cutoff):
        context = copy_context()
        observation = peer_guard._current.get()
        observed.append((
            context, observation.peer if observation else None,
            observation.request_id if observation else None, request.request_id,
            serving.pool._active, monotonic() < cutoff <= serving.end,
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
        assert monotonic() < deadline <= serving.end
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
        root=scan_world.root, pages=scan_world.pages, inventory=scan_world.inventory,
        authorize=lambda pages, question, _: pages == (chosen, serving.other)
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

    with (socket.socket() as listener,
          closing(OriginalStore._open_existing(scan_world.root, end=serving.end)) as originals):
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
                    accepted, serving.end, originals=originals, page_records=records,
                    revision_bindings=revisions, reader=serving.reader,
                    restrictions=scan_world.restrictions, slots=serving.pool,
                    scan_profile=profile, expected_snapshot_id=wire.SNAPSHOT_ID,
                    body_cap_bytes=4096, byte_ceiling=4096, selection=wire._selection(),
                    gateway=wire._ready_gateway(), profile=wire._ready_profile(),
                    snapshot=wire._snapshot_observation(),
                )
                assert accepted.fileno() == -1
                if not terminal:
                    with client.makefile("rb") as response:
                        raw = response.read(8193)

    (context, seen_peer, seen_id, request_id, active, within_cutoff), = observed
    assert active == 1 and within_cutoff
    assert seen_peer is accepted and seen_id == request_id == wire.REQUEST_ID
    assert peer_guard._current.get() is None
    cleared = context.run(peer_guard._current.get)
    assert cleared.peer is None and cleared.request_id is None
    assert serving.pool._active == serving.pool._answer_active == 0
    assert not (serving.pool._live or serving.pool._principals)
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
        (citation,) = answer["citations"]
        assert answer == {
            "request_id": request_id, "evidence_kind": "reviewed_scan",
            "status": "answered", "answer": journey._LINE, "citations": [citation],
        }
        assert citation["request_id"] == request_id
        assert citation["document_revision"] == chosen.revision.revision_id
        assert citation["excerpt"] == journey._LINE and citation["page_number"] == 1
        assert citation["source_span"]["anchor"] == "page:1:line:1"
        assert citation["image_path"] == f"/v1/images/{binding.image_ref.image_id}"
