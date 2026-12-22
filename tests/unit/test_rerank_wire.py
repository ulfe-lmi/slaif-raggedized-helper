"""Rerank wire carrier: bounded decode, exact binding, refusal controls."""

from __future__ import annotations

import hashlib
import json

import pytest

from slaif_raggedized_helper.rerank_wire import (
    MAX_DEADLINE_SECONDS,
    MAX_RAW_BYTES,
    TERMINAL_REASONS,
    RerankWireError,
    RerankWireExecuted,
    RerankWireRefusal,
    RerankWireRequest,
    check_envelope,
    decode_request,
    decode_response,
)
from slaif_raggedized_helper.schema import (
    RerankRequest,
    RerankResult,
    bind_rerank_scores,
    fingerprint,
)

QUERY = "probe-query-alpha"
PASSAGE = "probe-passage-beta"
QUERY_2 = "second probe query"
PASSAGE_2 = "second probe passage"
PAIR_1 = {"pair_id": "pair-1", "query": QUERY, "passage": PASSAGE}
PAIR_2 = {"pair_id": "pair-2", "query": QUERY_2, "passage": PASSAGE_2}
TEXTS = (QUERY, PASSAGE, QUERY_2, PASSAGE_2)
MODEL_FP = fingerprint({"kind": "synthetic-model", "name": "synthetic-reranker"})
OTHER_MODEL_FP = fingerprint({"kind": "synthetic-model", "name": "other-reranker"})
TOKENIZER_FP = fingerprint({"kind": "synthetic-tokenizer", "revision": "synthetic-revision"})
DEADLINE = 30.0


def request_payload(**overrides):
    payload = {
        "request_id": "req-01",
        "model_fingerprint": MODEL_FP,
        "tokenizer_fingerprint": TOKENIZER_FP,
        "deadline_seconds": DEADLINE,
        "pairs": [dict(PAIR_1), dict(PAIR_2)],
    }
    payload.update(overrides)
    return payload


def raw(payload):
    return json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")


def executed_payload(**overrides):
    payload = {
        "request_id": "req-01",
        "status": "executed",
        "scores": {"pair-1": 0.9, "pair-2": 0.25},
        "model_fingerprint": MODEL_FP,
        "queue_seconds": 0.125,
        "compute_seconds": 0.5,
    }
    payload.update(overrides)
    return payload


def refused_payload(reason="deadline exceeded", **overrides):
    payload = {"request_id": "req-01", "status": "refused", "reason": reason}
    payload.update(overrides)
    return payload


def admitted():
    return decode_request(raw(request_payload()))


# --- success controls -------------------------------------------------------


def test_admitted_request_carries_wire_evidence():
    request = decode_request(raw(request_payload()))
    assert type(request) is RerankWireRequest
    assert request.request_id == "req-01"
    assert request.model_fingerprint == MODEL_FP
    assert request.tokenizer_fingerprint == TOKENIZER_FP
    assert request.deadline_seconds == DEADLINE
    assert request.pair_ids == ("pair-1", "pair-2")
    assert request.pairs[0].query == QUERY
    assert request.pairs[0].passage == PASSAGE
    # Actual text and pair IDs enter the bound request; no score exists on it.
    assert not hasattr(request, "scores")
    # ID-only view reuses the RerankPair identity fields (value digests).
    view = request.id_only()
    assert type(view) is RerankRequest
    assert [pair.pair_id for pair in view.pairs] == ["pair-1", "pair-2"]
    assert view.pairs[0].query_id == hashlib.sha256(QUERY.encode("utf-8")).hexdigest()
    assert view.pairs[0].passage_id == hashlib.sha256(PASSAGE.encode("utf-8")).hexdigest()
    assert view.deadline_seconds == DEADLINE


def test_executed_response_binds_only_the_matching_reply():
    request = admitted()
    response = decode_response(raw(executed_payload()), request)
    assert type(response) is RerankWireExecuted
    assert not isinstance(response, RerankWireRefusal)
    assert response.request_id == "req-01"
    assert response.scores == {"pair-1": 0.9, "pair-2": 0.25}
    assert response.model_fingerprint == MODEL_FP
    assert response.queue_seconds == 0.125
    assert response.compute_seconds == 0.5
    # The existing exact 1:1 binding holds on the same values and signatures.
    bind_rerank_scores(request.id_only(), RerankResult(scores=response.scores))


def test_executed_scores_are_read_only_and_owned():
    request = admitted()
    response = decode_response(raw(executed_payload()), request)
    assert dict(response.scores) == {"pair-1": 0.9, "pair-2": 0.25}
    with pytest.raises(TypeError):
        response.scores["pair-1"] = 0.5  # replace
    with pytest.raises(TypeError):
        response.scores["pair-3"] = 0.1  # add
    with pytest.raises(TypeError):
        del response.scores["pair-1"]
    # The admitted request and a later re-admission share no mapping state.
    other = decode_response(raw(executed_payload()), request)
    with pytest.raises(TypeError):
        other.scores["pair-2"] = 9.9


def test_terminal_refusal_is_distinct_from_scores():
    request = admitted()
    response = decode_response(raw(refused_payload()), request)
    assert type(response) is RerankWireRefusal
    assert not isinstance(response, RerankWireExecuted)
    assert response.request_id == "req-01"
    assert response.reason == "deadline exceeded"
    assert not hasattr(response, "scores")


def test_terminal_refusal_reason_is_a_fixed_content_safe_vocabulary():
    request = admitted()
    assert TERMINAL_REASONS == {
        "reranker unavailable", "model not warmed",
        "deadline exceeded", "pair budget exceeded",
    }
    for reason in sorted(TERMINAL_REASONS):
        response = decode_response(raw(refused_payload(reason=reason)), request)
        assert type(response) is RerankWireRefusal
        assert response.reason == reason
    # Response bytes cannot supply arbitrary content, including actual text.
    with pytest.raises(RerankWireError, match="malformed refusal reason"):
        decode_response(raw(refused_payload(reason="")), request)
    for reason in ("worker unready", f"query: {QUERY}", PASSAGE):
        with pytest.raises(RerankWireError, match="unknown terminal refusal reason"):
            decode_response(raw(refused_payload(reason=reason)), request)


def test_observed_model_identity_mismatch_refuses():
    request = admitted()
    # Matching request ID and exact pair IDs; only the observed model differs.
    with pytest.raises(RerankWireError, match="observed model identity mismatch"):
        decode_response(raw(executed_payload(model_fingerprint=OTHER_MODEL_FP)), request)


def test_admitted_text_must_be_utf8_encodable_after_escapes():
    # The raw bytes are pure ASCII; only the decoded value holds the lone
    # surrogate, so the encodability check must run after JSON unescaping.
    entry = dict(PAIR_1)
    entry["query"] = f"{QUERY}\ud800"
    payload = request_payload(pairs=[entry, dict(PAIR_2)])
    ascii_bytes = json.dumps(payload, ensure_ascii=True, sort_keys=True).encode("ascii")
    with pytest.raises(RerankWireError, match="unencodable UTF-8 text"):
        decode_request(ascii_bytes)
    # Valid escapes round-trip exactly onto the admitted carrier.
    entry = dict(PAIR_1)
    entry["query"] = "caf\u00e9"
    payload = request_payload(pairs=[entry, dict(PAIR_2)])
    ascii_bytes = json.dumps(payload, ensure_ascii=True, sort_keys=True).encode("ascii")
    request = decode_request(ascii_bytes)
    assert request.pairs[0].query == "caf\u00e9"


def test_id_only_parity_fixture_remains_valid():
    # Same values and signatures as the existing ID-only contract fixture.
    request = RerankRequest.model_validate(
        {
            "pairs": [
                {"pair_id": "p1", "query_id": "q", "passage_id": "a"},
                {"pair_id": "p2", "query_id": "q", "passage_id": "b"},
            ],
            "deadline_seconds": 30,
        }
    )
    exact = RerankResult.model_validate({"scores": {"p1": 0.9, "p2": 0.4}})
    bind_rerank_scores(request, exact)  # no raise
    with pytest.raises(Exception, match="missing"):
        bind_rerank_scores(request, RerankResult.model_validate({"scores": {"p1": 0.9}}))
    with pytest.raises(Exception, match="extra"):
        bind_rerank_scores(
            request,
            RerankResult.model_validate({"scores": {"p1": 0.9, "p2": 0.4, "p3": 0.1}}),
        )


# --- request refusal controls ----------------------------------------------


def test_request_duplicate_decoded_key_on_original_bytes():
    payload = (
        b'{"request_id":"req-01","request_id":"req-01",'
        b'"model_fingerprint":"' + MODEL_FP.encode("ascii") + b'","deadline_seconds":30,'
        b'"pairs":[{"pair_id":"pair-1","query":"' + QUERY.encode("utf-8") +
        b'","passage":"' + PASSAGE.encode("utf-8") + b'"}]}'
    )
    with pytest.raises(RerankWireError, match="duplicate decoded key"):
        decode_request(payload)


@pytest.mark.parametrize(
    "payload",
    [
        request_payload(device="gpu0"),
        request_payload(model_path="/models/reranker"),
        request_payload(source_url="https://example.invalid/passage"),
        request_payload(extra="field"),
    ],
)
def test_request_extra_fields_refused(payload):
    with pytest.raises(RerankWireError, match="malformed rerank request"):
        decode_request(raw(payload))


@pytest.mark.parametrize(
    "field", ["request_id", "model_fingerprint", "tokenizer_fingerprint",
              "deadline_seconds", "pairs"]
)
def test_request_missing_field_refused(field):
    payload = request_payload()
    del payload[field]
    with pytest.raises(RerankWireError, match="malformed rerank request"):
        decode_request(raw(payload))


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"request_id": ""}, "malformed request id"),
        ({"request_id": "r" * 129}, "malformed request id"),
        ({"model_fingerprint": "sha256:" + "AB" * 32}, "malformed model definition fingerprint"),
        ({"model_fingerprint": "sha256:" + "a" * 63}, "malformed model definition fingerprint"),
        ({"model_fingerprint": "md5:" + "a" * 64}, "malformed model definition fingerprint"),
        ({"model_fingerprint": MODEL_FP, "tokenizer_fingerprint": "sha256:" + "0" * 32},
         "malformed tokenizer definition fingerprint"),
        ({"deadline_seconds": 0}, "non-positive deadline budget"),
        ({"deadline_seconds": -5}, "non-positive deadline budget"),
        ({"deadline_seconds": "30"}, "malformed deadline budget"),
        ({"deadline_seconds": True}, "boolean is not a deadline budget"),
        ({"deadline_seconds": float("nan")}, "non-standard JSON constant"),
        ({"deadline_seconds": float("inf")}, "non-standard JSON constant"),
        ({"deadline_seconds": 99999999999999999999}, "oversized integer token"),
        ({"deadline_seconds": MAX_DEADLINE_SECONDS + 1},
         "deadline budget exceeds bounded wire limit"),
        ({"pairs": []}, "malformed pair sequence"),
        ({"pairs": [dict(PAIR_1, pair_id=f"p{i}") for i in range(513)]}, "malformed pair sequence"),
        ({"pairs": "nope"}, "malformed pair sequence"),
        ({"pairs": [dict(PAIR_1, passage=None)]}, "malformed passage value"),
        ({"pairs": [dict(PAIR_1, query_id="q")]}, "malformed pair entry"),
        ({"pairs": [dict(PAIR_1), dict(PAIR_1)]}, "duplicate pair id"),
        ({"pairs": [dict(PAIR_1, query=""), dict(PAIR_2)]}, "malformed query value"),
        ({"pairs": [dict(PAIR_1, query="a" * 4097), dict(PAIR_2)]}, "malformed query value"),
        ({"pairs": [dict(PAIR_1, pair_id="")], }, "malformed pair id"),
    ],
)
def test_request_refusal_controls(overrides, message):
    with pytest.raises(RerankWireError, match=message):
        decode_request(raw(request_payload(**overrides)))


def test_request_boundary_lengths_admitted():
    request = decode_request(raw(request_payload(request_id="r" * 128)))
    assert request.request_id == "r" * 128
    request = decode_request(raw(request_payload(deadline_seconds=MAX_DEADLINE_SECONDS)))
    assert request.deadline_seconds == MAX_DEADLINE_SECONDS
    request = decode_request(raw(request_payload(
        pairs=[dict(PAIR_1, query="a" * 4096), dict(PAIR_2)])))
    assert len(request.pairs[0].query) == 4096


def test_request_oversized_finite_token_refused():
    # A literal overflow token (1e400) reaches the float hook, not the
    # constant hook; the bounded decode refuses it before any domain result.
    payload = (
        b'{"request_id":"req-01","model_fingerprint":"' + MODEL_FP.encode("ascii")
        + b'","tokenizer_fingerprint":"' + TOKENIZER_FP.encode("ascii")
        + b'","deadline_seconds":1e400,"pairs":[{"pair_id":"pair-1","query":"'
        + QUERY.encode("utf-8") + b'","passage":"' + PASSAGE.encode("utf-8") + b'"}]}'
    )
    with pytest.raises(RerankWireError, match="non-finite JSON number"):
        decode_request(payload)


def test_request_envelope_and_structure_bounds():
    with pytest.raises(RerankWireError, match="raw byte envelope bound exceeded"):
        check_envelope(b"", max_bytes=1)
    with pytest.raises(RerankWireError, match="raw byte envelope bound exceeded"):
        check_envelope("not-bytes", max_bytes=1)
    with pytest.raises(RerankWireError, match="raw byte envelope bound exceeded"):
        decode_request(b" " * (MAX_RAW_BYTES + 1))
    with pytest.raises(RerankWireError, match="decoded depth limit exceeded"):
        decode_request(b"[" * 9 + b"]" * 9)
    with pytest.raises(RerankWireError, match="malformed rerank request"):
        decode_request(b'{"request_id": "req-01", "pairs": ')
    with pytest.raises(RerankWireError, match="malformed rerank request"):
        decode_request(b'{"request_id": "\xff\xfe"}')


# --- response refusal controls ----------------------------------------------


def test_response_reply_for_another_request_refused():
    request = admitted()
    with pytest.raises(RerankWireError, match="reply for another request"):
        decode_response(raw(executed_payload(request_id="other")), request)
    with pytest.raises(RerankWireError, match="reply for another request"):
        decode_response(raw(refused_payload(request_id="other")), request)


@pytest.mark.parametrize(
    "scores, message",
    [
        ({"pair-1": 0.9}, "scores do not bind exactly to the admitted pair IDs"),
        ({"pair-1": 0.9, "pair-2": 0.25, "pair-3": 0.1},
         "score result exceeds admitted pair count"),
        ({}, "malformed score result"),
        ({"": 0.9, "pair-2": 0.25}, "malformed score key"),
        ({"pair-1": float("nan"), "pair-2": 0.25}, "non-standard JSON constant"),
        ({"pair-1": float("inf"), "pair-2": 0.25}, "non-standard JSON constant"),
        ({"pair-1": True, "pair-2": 0.25}, "boolean is not a score"),
        ({"pair-1": "0.9", "pair-2": 0.25}, "malformed score"),
    ],
)
def test_response_score_binding_controls(scores, message):
    request = admitted()
    with pytest.raises(RerankWireError, match=message):
        decode_response(raw(executed_payload(scores=scores)), request)


def test_response_oversized_finite_token_refused():
    # Same float-hook control on the score field of the reply.
    payload = (
        b'{"request_id":"req-01","status":"executed","scores":'
        b'{"pair-1":1e400,"pair-2":0.25},"model_fingerprint":"'
        + MODEL_FP.encode("ascii") + b'","queue_seconds":0.1,"compute_seconds":0.2}'
    )
    with pytest.raises(RerankWireError, match="non-finite JSON number"):
        decode_response(payload, admitted())


def test_response_duplicate_score_key_on_original_bytes():
    request = admitted()
    payload = (
        b'{"request_id":"req-01","status":"executed","scores":'
        b'{"pair-1":0.9,"pair-1":0.5},"model_fingerprint":"'
        + MODEL_FP.encode("ascii") + b'","queue_seconds":0.1,"compute_seconds":0.2}'
    )
    with pytest.raises(RerankWireError, match="duplicate decoded key"):
        decode_response(payload, request)


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"queue_seconds": True}, "boolean is not a queue timing"),
        ({"queue_seconds": -0.1}, "negative queue timing"),
        ({"compute_seconds": -0.1}, "negative compute timing"),
        ({"reason": "deadline exceeded"}, "malformed rerank response"),
        ({"scores": {}}, "malformed score result"),
    ],
)
def test_response_shape_controls(overrides, message):
    request = admitted()
    with pytest.raises(RerankWireError, match=message):
        decode_response(raw(executed_payload(**overrides)), request)


def test_response_refused_shape_and_structure_controls():
    request = admitted()
    with pytest.raises(RerankWireError, match="malformed rerank response"):
        decode_response(
            raw(refused_payload(scores={"pair-1": 0.9})), request)
    with pytest.raises(RerankWireError, match="unknown execution status"):
        decode_response(
            raw({"request_id": "req-01", "status": "degraded",
                 "reason": "deadline exceeded"}), request)
    with pytest.raises(RerankWireError, match="malformed refusal reason"):
        decode_response(raw(refused_payload(reason="r" * 257)), request)
    with pytest.raises(RerankWireError, match="raw byte envelope bound exceeded"):
        decode_response(b" " * (MAX_RAW_BYTES + 1), request)
    with pytest.raises(RerankWireError, match="malformed rerank response"):
        decode_response(b"[1, 2, 3]", request)


def test_refusal_diagnostics_carry_no_query_or_passage_value():
    request = admitted()
    request_raws = [
        raw(request_payload(request_id="")),
        raw(request_payload(deadline_seconds=True)),
        raw(request_payload(pairs=[dict(PAIR_1), dict(PAIR_1)])),
        raw(request_payload(device="gpu0")),
        b'{"request_id": "\xff"}',
    ]
    for payload in request_raws:
        with pytest.raises(RerankWireError) as excinfo:
            decode_request(payload)
        for text in TEXTS:
            assert text not in str(excinfo.value)
    response_raws = [
        raw(executed_payload(scores={"pair-1": 0.9})),
        raw(executed_payload(request_id="other")),
        raw(executed_payload(model_fingerprint=OTHER_MODEL_FP)),
        raw(refused_payload(reason=f"query: {QUERY}")),
        raw(refused_payload(reason=PASSAGE)),
        raw(refused_payload(reason="worker unready")),
    ]
    for payload in response_raws:
        with pytest.raises(RerankWireError) as excinfo:
            decode_response(payload, request)
        for text in TEXTS:
            assert text not in str(excinfo.value)
