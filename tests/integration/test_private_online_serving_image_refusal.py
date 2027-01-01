"""Composed HTTP proof of the text-phase image refusal."""

from contextlib import closing
from unittest.mock import Mock

import pytest

from slaif_raggedized_helper import private_online_serving_policy_observation as observation
from slaif_raggedized_helper.model_clients.gateway import GatewayGenerator

import test_private_online_serving_connection as serving


_UNAVAILABLE_FORM = serving.SUPPLIED[:-1] + b"b"


def _wire(status, document):
    return serving._head_bytes(status, serving.hpr.CONTENT_JSON, len(document)) + document


def _exchange(monkeypatch, head, **dependencies):
    owner, peer = serving._pair()
    try:
        with peer:
            peer.settimeout(1.25)
            peer.sendall(head)
            with monkeypatch.context() as transport:
                closes = serving._counting_close(transport)
                outcome = serving._call(owner, serving._end(), **dependencies)
                assert closes["close"] == 1
                assert owner.fileno() == -1
            assert outcome.kind == serving.conn.KIND_COMPLETE and outcome.reason is None
            with peer.makefile("rb") as response:
                return response.read()
    finally:
        if owner.fileno() != -1:
            owner.close()


@pytest.mark.parametrize(
    "method,image_id,supplied_form,length",
    [
        pytest.param("GET", "img-1", None, None, id="absent-form"),
        pytest.param("GET", "img-1", serving.SUPPLIED, None, id="scoped-form"),
        pytest.param("GET", "img-1", _UNAVAILABLE_FORM, None, id="unavailable-form"),
        pytest.param("GET", "img-2", serving.SUPPLIED, b"0", id="second-id-zero-length"),
        pytest.param("POST", "img-1", serving.SUPPLIED, b"0", id="wrong-method"),
    ],
)
def test_image_refusal_through_connected_http(
    tmp_path, monkeypatch, method, image_id, supplied_form, length,
):
    revision, binding = serving._make_binding(tmp_path)
    revision_id = revision.revision_id
    documents = serving._documents(binding, [(revision_id, serving._scope_digest(binding))])
    root = serving._policy_root(tmp_path, "policy", documents)
    reader = serving.capture.PolicyCaptureReader(str(root))
    slots = serving.sots.ServingOperationSlots(2, 1)
    counter = Mock(name="evidence token count", side_effect=AssertionError("unexpected count"))
    transport = Mock(name="Gateway transport")
    config = serving.cfg.load_config(str(serving.EXAMPLE_CONFIG))
    generator = GatewayGenerator(config.generator, transport=transport)

    with closing(serving.sa.OriginalStore._open_existing(
        str(tmp_path / "store"), end=serving._end(20.0),
    )) as originals:
        dependencies = dict(
            reader=reader, revision_bindings={revision_id: binding},
            originals=originals, slots=slots, count_sequence=counter, generator=generator,
        )
        # The metadata control establishes current source scope using the same supplied form.
        metadata = serving._expected_document(binding, serving.REQUEST_ID)
        assert _exchange(monkeypatch, serving._revision_head(revision_id), **dependencies) == (
            _wire(200, metadata)
        )

        boundaries = (
            (serving.pssr, "_execute_connected_serving_search_operation"),
            (serving.psoa, "execute_online_serving_answer"),
            (serving.psoa, "_execute_online_serving_answer_store_pair"),
            (serving.pssp, "read_online_serving_source_span"),
            (serving.pssp, "read_online_serving_source_span_owned_pair"),
            (serving.sso, "route_online_serving_revision"),
            (serving.ssr, "serve_status_route"),
            (serving.ssr, "serve_connected_status_route"),
            (observation, "observe_current_serving_policy"),
            (reader, "capture"),
            (reader, "read_selection"),
            (serving.sa.OriginalStore, "_verified_original"),
            (serving.sots, "admit_serving_operation"),
            (slots, "_enter"),
            (generator, "_admit_rendered_budget"),
            (generator, "generate_guarded"),
            (generator, "generate"),
        )
        calls = {}
        for owner, name in boundaries:
            calls[name] = Mock(name=name, wraps=getattr(owner, name))
            monkeypatch.setattr(owner, name, calls[name])
        dispatch = Mock(wraps=serving.conn._dispatch)
        monkeypatch.setattr(serving.conn, "_dispatch", dispatch)

        fields = [(b"Host", b"synthetic-014")]
        if supplied_form is not None:
            fields.append((b"Authorization", b"Bearer " + supplied_form))
        if length is not None:
            fields.append((b"Content-Length", length))
        head = serving._raw_head(method, f"/v1/images/{image_id}", fields)
        wire = _exchange(monkeypatch, head, **dependencies)

        if method == "GET":
            document = serving._refusal_document(404, "source-unavailable", "resource unavailable")
            assert wire == _wire(404, document)
            dispatch.assert_called_once()
            handoff = dispatch.call_args.args[0]
            assert handoff.envelope.route is serving.hpe.HTTPRouteKind.IMAGE
            assert handoff.envelope.image_id == image_id
            assert handoff.envelope.body_length is None
            assert handoff.consumed_prefix_bytes == 0
            assert handoff.supplied_form == supplied_form
        else:
            document = serving._refusal_document(400, "method-not-allowed", "request invalid")
            assert wire == _wire(400, document)
            dispatch.assert_not_called()
        assert {name: spy.call_count for name, spy in calls.items() if spy.called} == {}
        counter.assert_not_called()
        assert transport.mock_calls == []
