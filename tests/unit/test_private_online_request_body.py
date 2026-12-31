"""Bounded transport-neutral decoding of the online request body (014).

Witnesses the exact pre-decode byte ceiling (one byte over never parsed),
strict UTF-8 including a valid multibyte boundary, the single-object and
duplicate-key shape rules, the per-route supported top-level field names
(including the optional retrieval_mode on search and answer) and the
authority-bearing field refusal. The bounded reasons are content-free and
carry no original exception: even a synthetic marker in a field name or
value never leaks into a refusal. The admitted candidate carries the raw
parsed values only for later typed admission.
"""

from __future__ import annotations

import pytest

from slaif_raggedized_helper import private_online_request_body as rob

SEARCH = rob.OnlineRoute.SEARCH
ANSWER = rob.OnlineRoute.ANSWER
SAFE_MESSAGE = "online request body refused"


def _admit(body, *, route, ceiling):
    return rob.admit_online_request_body(body, route=route, body_ceiling_bytes=ceiling)


def _refuse(body, *, route, ceiling):
    with pytest.raises(rob.OnlineRequestRefused) as exc:
        rob.admit_online_request_body(body, route=route, body_ceiling_bytes=ceiling)
    assert str(exc.value) == SAFE_MESSAGE  # content-free outward value
    return exc.value


def test_exact_ceiling_and_one_byte_over_before_parse():
    body = b'{"question": "q"}'
    exact = len(body)
    admitted = _admit(body, route=SEARCH, ceiling=exact)  # exact ceiling admits
    assert admitted.body_bytes == exact
    exc = _refuse(body + b"x", route=SEARCH, ceiling=exact)  # one byte over
    assert exc.reason == "body-too-large"


def test_oversized_body_enters_no_decoder():
    # Over the ceiling AND invalid strict UTF-8 (a lead byte with no
    # continuation): if decoded it would be utf-8, so body-too-large proves
    # the ceiling was applied before the decoder.
    body = b'{"question": "\xc3"' + b"x" * 40
    exc = _refuse(body, route=SEARCH, ceiling=40)
    assert exc.reason == "body-too-large"


def test_valid_multibyte_utf8_admits():
    body = '{"question": "d\u00e9j\u00e0"}'.encode("utf-8")
    admitted = _admit(body, route=SEARCH, ceiling=len(body))
    assert admitted.payload["question"] == "d\u00e9j\u00e0"


def test_truncated_multibyte_refuses_utf8():
    body = b'{"question": "\xc3"}'  # lead byte, continuation missing
    exc = _refuse(body, route=SEARCH, ceiling=64)
    assert exc.reason == "utf-8"


def test_duplicate_top_level_key_refused():
    exc = _refuse(b'{"question": "a", "question": "b"}', route=SEARCH, ceiling=64)
    assert exc.reason == "duplicate-key"


def test_nested_duplicate_key_refused():
    exc = _refuse(b'{"question": {"a": 1, "a": 2}}', route=SEARCH, ceiling=64)
    assert exc.reason == "duplicate-key"


@pytest.mark.parametrize(
    ("body", "reason"),
    [
        (b"[1, 2]", "not-object"),
        (b"123", "not-object"),
        (b"null", "not-object"),
        (b'"just a string"', "not-object"),
        (b"{bad", "malformed"),
        (b"NaN", "malformed"),
        (b"Infinity", "malformed"),
    ],
)
def test_invalid_top_level_shapes(body, reason):
    exc = _refuse(body, route=SEARCH, ceiling=64)
    assert exc.reason == reason


def test_refusal_retains_no_exception_context():
    # Decode and parse refusals must carry no original exception chain, so
    # no raw byte, position, repeated key or parser detail is retained.
    for body, reason in (
        (b'{"question": "\xc3"}', "utf-8"),
        (b"{bad", "malformed"),
        (b"NaN", "malformed"),
        (b'{"a": 1, "a": 2}', "duplicate-key"),
    ):
        exc = _refuse(body, route=SEARCH, ceiling=64)
        assert exc.reason == reason
        assert exc.__cause__ is None
        assert exc.__context__ is None


def test_empty_object_admits_no_fields():
    admitted = _admit(b"{}", route=SEARCH, ceiling=2)
    assert admitted.payload == {}


def test_route_specific_field_names():
    history = b'{"question": "q", "history": []}'
    assert _admit(history, route=ANSWER, ceiling=64).payload["history"] == []
    assert _refuse(history, route=SEARCH, ceiling=64).reason == "unknown-field"
    lang = b'{"question": "q", "response_language": "sl"}'
    assert _admit(lang, route=ANSWER, ceiling=64).payload["response_language"] == "sl"
    assert _refuse(lang, route=SEARCH, ceiling=64).reason == "unknown-field"
    limit = b'{"question": "q", "limit": 10}'
    assert _admit(limit, route=SEARCH, ceiling=64).payload["limit"] == 10


def test_retrieval_mode_admitted_on_both_routes():
    body = b'{"question": "q", "retrieval_mode": "contextual_hybrid_reranked"}'
    assert _admit(body, route=SEARCH, ceiling=128).payload["retrieval_mode"] == (
        "contextual_hybrid_reranked"
    )
    assert _admit(body, route=ANSWER, ceiling=128).payload["retrieval_mode"] == (
        "contextual_hybrid_reranked"
    )


def test_unknown_field_refused():
    exc = _refuse(b'{"question": "q", "surprise": 1}', route=SEARCH, ceiling=64)
    assert exc.reason == "unknown-field"


def test_authority_bearing_field_refused():
    for field in ("system_prompt", "source_paths", "access_labels",
                  "generator_destination"):
        body = ('{"question": "q", "%s": "x"}' % field).encode("utf-8")
        exc = _refuse(body, route=ANSWER, ceiling=128)
        assert exc.reason == "authority-field"


def test_refusal_never_reports_raw_content_or_label():
    marker = "MARKER-DO-NOT-LEAK-7f3a9c"
    value_body = ('{"question": "%s", "extra": "%s"}' % (marker, marker)).encode()
    exc = _refuse(value_body, route=SEARCH, ceiling=512)
    assert exc.reason == "unknown-field"
    assert marker.encode("utf-8") not in str(exc).encode("utf-8")
    label_body = ('{"question": "ok", "%s": 1}' % marker).encode()
    exc = _refuse(label_body, route=SEARCH, ceiling=512)
    assert exc.reason == "unknown-field"
    assert marker.encode("utf-8") not in str(exc).encode("utf-8")


def test_untrusted_route_and_ceiling_refused():
    assert _refuse(b"{}", route="search", ceiling=8).reason == "route"
    assert _refuse(b"{}", route=SEARCH, ceiling=0).reason == "ceiling"
    assert _refuse(b"{}", route=SEARCH, ceiling=-1).reason == "ceiling"
    assert _refuse(b"{}", route=SEARCH, ceiling=1.0).reason == "ceiling"
    assert _refuse(b"{}", route=SEARCH, ceiling=True).reason == "ceiling"


def test_non_bytes_raw_refused():
    assert _refuse(b"{}".decode(), route=SEARCH, ceiling=8).reason == "raw"
    assert _refuse(bytearray(b"{}"), route=SEARCH, ceiling=8).reason == "raw"


def test_admitted_candidate_carries_raw_values():
    body = b'{"question": "q", "corpus_ids": ["c"], "limit": 5}'
    admitted = _admit(body, route=SEARCH, ceiling=len(body))
    assert admitted.route is SEARCH
    assert admitted.body_bytes == len(body)
    assert admitted.payload == {
        "question": "q",
        "corpus_ids": ["c"],
        "limit": 5,
    }
