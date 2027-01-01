"""Supervised scan answer and original image follow over owned socket pairs.

The connected entry runs real admission, readiness, slots, scan staging and
delivery. The sole synthetic transport is the final Gateway POST response.
"""

from base64 import b64encode
from contextlib import closing
from inspect import Parameter, signature
import json
from time import monotonic

import pytest

from slaif_raggedized_helper import private_online_serving_answer as native_answer
from slaif_raggedized_helper import private_online_serving_connection as conn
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
from slaif_raggedized_helper.private_online_serving_slots import (
    ServingOperationSlot,
    admit_serving_operation,
)
from slaif_raggedized_helper.schema import GeneratorPurpose, UsageMetrics
from slaif_raggedized_helper.source_admission import OriginalStore
import test_private_online_serving_connection as wire
from test_private_online_serving_input import _answer_head
from test_private_page_observation_journey import _provider_response
import test_private_scan_answer_journey as journey
from test_private_scan_follow_journey import _OTHER_SUPPLIED
from test_private_scan_policy_journey import _SUPPLIED
import test_private_scan_serving_journey as serving_fixtures

scan = serving_fixtures.scan
serving = serving_fixtures.serving
_REQUEST = "synthetic-scan-connection"


def test_scan_connection_opt_in_is_last_and_keyword_only():
    params = signature(conn.serve_online_serving_connection).parameters
    assert tuple(params)[-2:] == ("page_records", "scan_profile")
    assert params["scan_profile"].default is None
    assert params["scan_profile"].kind is Parameter.KEYWORD_ONLY
    assert list(signature(conn._dispatch).parameters)[-1] == "scan_profile"


def _exchange(data, end, request_id, **options):
    owner, peer = wire._pair()
    with closing(peer):
        try:
            peer.sendall(data)
        except BaseException:
            owner.close()
            raise
        result = wire._call(owner, end, request_id=request_id, **options)
        assert owner.fileno() == -1
        assert result == conn.OnlineServingConnectionOutcome(conn.KIND_COMPLETE, None)
        response = wire._read_all(peer)
    head, body = response.split(b"\r\n\r\n", 1)
    assert b"Connection: close" in head
    assert f"Content-Length: {len(body)}".encode("ascii") in head
    for value in (_SUPPLIED, _OTHER_SUPPLIED):
        assert value not in response
    return int(head.split(b" ", 2)[1]), body


@pytest.mark.parametrize(
    "case", ["answer", "readiness", "wrong-route", "narrow", "withdrawn", "full", "owned"],
)
def test_supervised_scan_connection(serving, monkeypatch, case):  # noqa: F811 - shared fixture
    from slaif_raggedized_helper.private_scan_profile import ScanProfile

    scan = serving.scan
    end = serving.end
    chosen = serving.chosen
    binding = chosen.work.binding
    monkeypatch.setattr(wire, "EPOCH", 1)
    if case == "wrong-route":
        assert wire.ROUTE_ID != scan.backend
    else:
        monkeypatch.setattr(wire, "ROUTE_ID", scan.backend)
    records = {
        page.work.binding.image_ref.image_id: scan.inventory.lookup(
            page.work.binding.image_ref.image_id,
        )
        for page in scan.pages
    }
    revisions = {
        revision_id: _prepare_revision_binding_fixed_end(
            scan.root, revision_id, read_cap=4096, end=end,
        )
        for revision_id in {page.revision.revision_id for page in scan.pages}
    }
    transport = GatewayTransport(scan.config.route.base_url, timeout_seconds=5.0)
    posts, rendered, usage_events, native_calls = [], [], [], []
    expected_post = case in ("answer", "withdrawn")
    expected_usage = "answered" if expected_post else "no_hit"

    def authorize(pages, question, cutoff):
        assert expected_post and pages == (chosen, serving.other)
        assert question == journey._QUESTION and monotonic() < cutoff <= end
        for page in pages:
            revision, data = originals.read_verified(page.revision.revision_id, max_bytes=4096)
            assert revision == page.revision and data == scan.original
        return True

    def approve_image_or_citation(page, question, cutoff):
        assert expected_post and page == chosen
        assert question == journey._QUESTION and monotonic() < cutoff <= end
        return True

    def record_usage(request_id, status, usage, cutoff):
        assert request_id == _REQUEST and cutoff == end
        assert status == expected_usage
        usage_events.append(usage)
        if case == "withdrawn":
            serving.select(wire.EPOCH + 1, (serving.narrow_scope,))
        return True

    def observe(request, payload, render_attempt, cutoff):
        assert expected_post and request.purpose is GeneratorPurpose.ANSWER
        assert request.request_id == _REQUEST and request.images == [binding.image_ref]
        assert request.model == scan.model and monotonic() < cutoff <= end
        rendered.append(payload)
        return GatewayRenderedBudgetObservation(
            prompt_bytes=payload, prompt_tokens=31, request_id=request.request_id,
            backend_fingerprint=scan.backend, template_build_id="synthetic-template",
            tokenizer_policy="synthetic-count-policy", context_capacity=256,
            render_attempt=render_attempt,
        )

    def post(owner, path, body, *, deadline):
        assert expected_post and owner is transport and path == RESPONSES_PATH
        assert rendered == [body] and monotonic() < deadline <= end
        posts.append(body)
        return 200, _provider_response(
            json.dumps({"quote": journey._LINE}), {"input_tokens": 31, "output_tokens": 0},
        )

    real_native = native_answer.execute_online_serving_answer

    def track_native(*args, **kwargs):
        native_calls.append(True)
        return real_native(*args, **kwargs)

    monkeypatch.setattr(native_answer, "execute_online_serving_answer", track_native)
    monkeypatch.setattr(GatewayTransport, "post_json", post)
    budget = GatewayRenderedBudgetRoute(
        256, "synthetic-count-policy", "synthetic-template",
        GatewayRenderedBudgetObserverWithEnd(observe),
    )
    scan_profile = ScanProfile(
        root=scan.root, pages=scan.pages, inventory=scan.inventory, authorize=authorize,
        allow_image=approve_image_or_citation, approve_citation=approve_image_or_citation,
        model=scan.model, projector_fingerprint=scan.projector, config=scan.config,
        transport=transport, budget=budget, record_usage=record_usage,
    )
    body = json.dumps({
        "question": journey._QUESTION, "corpus_ids": ["other" if case == "narrow" else "scans"],
        "product_version": "1",
    }).encode("utf-8")
    request = _answer_head(body, auth=b"Bearer " + _SUPPLIED) + body

    with closing(OriginalStore._open_existing(scan.root, end=end)) as originals:
        common = dict(
            originals=originals, page_records=records, revision_bindings=revisions,
            reader=serving.reader, restrictions=scan.restrictions, slots=serving.pool,
            scan_profile=scan_profile, expected_snapshot_id=wire.SNAPSHOT_ID,
            body_cap_bytes=4096, byte_ceiling=4096,
            selection=wire._selection(), gateway=wire._ready_gateway(),
            profile=wire._ready_profile(),
            snapshot=None if case == "readiness" else wire._snapshot_observation(),
        )
        if case == "owned":
            common["answer_store_custody"] = object()
        held = None
        if case == "full":
            handoff = serving.handoff(request_id=_REQUEST)
            held = admit_serving_operation(handoff.route_admission, serving.pool)
            assert type(held) is ServingOperationSlot
        try:
            status, response = _exchange(request, end, _REQUEST, **common)
            if held is not None:
                assert serving.pool._active == 1
        finally:
            if held is not None:
                held.release()

        if case == "answer":
            document = json.loads(response)
            citation, = document["citations"]
            assert document == {
                "request_id": _REQUEST, "evidence_kind": "reviewed_scan",
                "status": "answered", "answer": journey._LINE, "citations": [citation],
            }
            image_path = f"/v1/images/{binding.image_ref.image_id}"
            assert status == 200 and citation["image_path"] == image_path
            assert citation["excerpt"] == journey._LINE
            assert citation["document_revision"] == chosen.revision.revision_id
            assert citation["page_number"] == 1 and citation["origin"] == "visual_transcription"
            assert citation["source_span"]["anchor"] == "page:1:line:1"
            assert citation["source_span"]["start"] == 0
            assert citation["source_span"]["end"] == len(journey._LINE)
            for supplied, expected_status in ((_SUPPLIED, 200), (_OTHER_SUPPLIED, 404)):
                image = wire._raw_head("GET", image_path, (
                    (b"Host", b"synthetic-014"), (b"Authorization", b"Bearer " + supplied),
                ))
                image_status, image_body = _exchange(image, end, "synthetic-image", **common)
                assert image_status == expected_status
                if image_status == 200:
                    assert image_body == journey._PNG
                else:
                    assert json.loads(image_body)["code"] == "source-unavailable"
        elif case == "narrow":
            assert status == 200 and json.loads(response) == {
                "request_id": _REQUEST, "evidence_kind": "reviewed_scan",
                "status": "insufficient_evidence", "answer": None, "citations": [],
            }
        else:
            expected_status, code = {
                "full": (429, "capacity-exhausted"),
                "readiness": (503, "profile-unavailable"),
                "wrong-route": (503, "profile-unavailable"),
                "owned": (500, "route-internal"),
                "withdrawn": (500, "route-internal"),
            }[case]
            assert status == expected_status and json.loads(response)["code"] == code
            assert journey._LINE.encode("utf-8") not in response

        revision, data = originals.read_verified(chosen.revision.revision_id, max_bytes=4096)
        assert revision == chosen.revision and data == scan.original

    handoff = serving.handoff(request_id="synthetic-after-connection")
    serving_fixtures._assert_free(serving.pool, handoff.route_admission)
    assert native_calls == []
    if expected_post:
        assert usage_events == [UsageMetrics(input_tokens=31, output_tokens=0)]
        posted, = posts
        content = json.loads(posted)["input"][0]["content"]
        assert [item["type"] for item in content] == ["input_text", "input_image"]
        assert json.dumps(journey._QUESTION) in content[0]["text"]
        assert all(line not in content[0]["text"] for lines in journey._LINES for line in lines)
        assert content[1]["image_url"] == "data:image/png;base64," + b64encode(
            journey._PNG,
        ).decode("ascii")
        assert all(value not in posted for value in (_SUPPLIED, _OTHER_SUPPLIED))
    else:
        assert posts == rendered == []
        assert usage_events == ([None] if case == "narrow" else [])
