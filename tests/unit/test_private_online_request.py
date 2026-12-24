"""Bounded typed search and answer request admission (014).

Witnesses valid search and answer requests parsed by the actual body
helper through the retained question and history ceilings, the
configured positive result bound, the closed narrowing and supported
filter shapes, the ordered bounded conversational history, and the
distinction between omitted and supplied supported choices. The
bounded reasons are content-free: a fixed safe message, only allowed
field names, no raw value and no original exception chain.
"""

from __future__ import annotations

import dataclasses
import json

import pytest

from slaif_raggedized_helper import private_online_request as por
from slaif_raggedized_helper import private_online_request_body as rob

SEARCH = rob.OnlineRoute.SEARCH
ANSWER = rob.OnlineRoute.ANSWER
SAFE_MESSAGE = "online request shape refused"
MODES = frozenset({"contextual_hybrid_reranked", "lexical"})
LANGUAGES = frozenset({"sl", "en"})


def _admit(doc, *, route, **configured):
    raw = json.dumps(doc).encode("utf-8")
    body = rob.admit_online_request_body(
        raw, route=route, body_ceiling_bytes=len(raw))
    return por.admit_online_request(
        body,
        max_result_count=configured.pop("max_result_count", 10),
        supported_retrieval_modes=configured.pop(
            "supported_retrieval_modes", MODES),
        supported_response_languages=configured.pop(
            "supported_response_languages", LANGUAGES),
        **configured)


def _refuse(doc, *, route, **configured):
    raw = json.dumps(doc).encode("utf-8")
    body = rob.admit_online_request_body(
        raw, route=route, body_ceiling_bytes=len(raw))
    with pytest.raises(por.OnlineRequestShapeRefused) as exc:
        por.admit_online_request(
            body,
            max_result_count=configured.pop("max_result_count", 10),
            supported_retrieval_modes=configured.pop(
                "supported_retrieval_modes", MODES),
            supported_response_languages=configured.pop(
                "supported_response_languages", LANGUAGES),
            **configured)
    value = exc.value
    assert str(value) == SAFE_MESSAGE  # content-free outward value
    assert value.reason in por.REQUEST_SHAPE_REASONS
    assert value.field is None or value.field in por.FIELD_NAMES
    assert value.__cause__ is None and value.__context__ is None
    return value


def test_valid_search_request_parsed_by_body_helper():
    doc = {
        "question": "Kako podaljšam rezervacijo za različico 2?",
        "corpus_ids": ["operator-manuals"],
        "product": "reservation-service",
        "product_version": "2",
        "limit": 5,
        "retrieval_mode": "contextual_hybrid_reranked",
    }
    request = _admit(doc, route=SEARCH)
    assert type(request) is por.OnlineSearchRequest
    assert request.route is SEARCH
    assert request.question == doc["question"]  # preserved unchanged
    assert request.corpus_ids == ("operator-manuals",)
    assert request.product == "reservation-service"
    assert request.product_version == "2"
    assert request.limit == 5
    assert request.retrieval_mode == "contextual_hybrid_reranked"
    with pytest.raises(dataclasses.FrozenInstanceError):
        request.question = "changed"


def test_valid_answer_request_parsed_by_body_helper():
    doc = {
        "question": "answer me",
        "limit": 10,
        "retrieval_mode": "lexical",
        "history": [
            ["user", "first question"],
            ["assistant", "first answer"],
            ["user", "follow up"],
        ],
        "response_language": "sl",
    }
    request = _admit(doc, route=ANSWER)
    assert type(request) is por.OnlineAnswerRequest
    assert request.route is ANSWER
    assert request.question == "answer me"
    assert request.limit == 10
    assert request.retrieval_mode == "lexical"
    assert request.history == (
        ("user", "first question"),
        ("assistant", "first answer"),
        ("user", "follow up"),
    )
    assert request.response_language == "sl"
    with pytest.raises(dataclasses.FrozenInstanceError):
        request.response_language = "en"


def test_history_order_preserved_at_exact_item_ceiling():
    doc = {"question": "q",
           "history": [["user" if i % 2 == 0 else "assistant", f"t{i}"]
                       for i in range(32)]}
    request = _admit(doc, route=ANSWER)
    assert request.history == tuple(
        (item[0], item[1]) for item in doc["history"])


def test_omitted_optionals_stay_none():
    request = _admit({"question": "q"}, route=SEARCH)
    assert (request.corpus_ids, request.product, request.product_version,
            request.limit, request.retrieval_mode) == (None,) * 5


def test_omitted_language_is_the_typed_default():
    omitted = _admit({"question": "q"}, route=ANSWER)
    supplied = _admit({"question": "q", "response_language": "en"},
                      route=ANSWER)
    assert omitted.response_language is None  # question-language default
    assert supplied.response_language == "en"


@pytest.mark.parametrize("question", [None, "", "   ", 5, ["q"]])
def test_missing_blank_or_invalid_question_refused(question):
    exc = _refuse({"question": question}, route=SEARCH)
    assert (exc.reason, exc.field) == ("question", "question")


def test_oversized_question_refused():
    exc = _refuse({"question": "a" * 8193}, route=SEARCH)
    assert (exc.reason, exc.field) == ("question", "question")


def test_question_at_exact_multibyte_boundaries_admits():
    # 8192 code points and exactly 32768 UTF-8 bytes admit.
    four_byte = "\U0001F600" * 8192
    assert len(four_byte.encode("utf-8")) == 32768
    request = _admit({"question": four_byte}, route=SEARCH)
    assert request.question == four_byte
    # One more code point refuses at the character boundary.
    exc = _refuse({"question": four_byte + "a"}, route=SEARCH)
    assert (exc.reason, exc.field) == ("question", "question")


@pytest.mark.parametrize("limit", [True, False, 0, 11, 2.0, "5", None,
                                   [-1, 3]])
def test_false_or_out_of_range_counts_refused(limit):
    exc = _refuse({"question": "q", "limit": limit}, route=SEARCH)
    assert (exc.reason, exc.field) == ("limit", "limit")


def test_limit_at_exact_configured_bound_admits():
    request = _admit({"question": "q", "limit": 10}, route=SEARCH)
    assert request.limit == 10


@pytest.mark.parametrize("value", ["ids", 7, {}, ["a", None],
                                  ["", "b"], ["a" * 200_001], []])
def test_invalid_corpus_ids_refused(value):
    exc = _refuse({"question": "q", "corpus_ids": value}, route=SEARCH)
    assert (exc.reason, exc.field) == ("corpus_ids", "corpus_ids")


def test_corpus_ids_at_exact_item_bound_admits():
    ids = [f"id-{i}" for i in range(64)]
    request = _admit({"question": "q", "corpus_ids": ids}, route=SEARCH)
    assert request.corpus_ids == tuple(ids)


def test_corpus_ids_one_over_item_bound_refused():
    exc = _refuse({"question": "q",
                   "corpus_ids": [f"id-{i}" for i in range(65)]},
                  route=SEARCH)
    assert (exc.reason, exc.field) == ("corpus_ids", "corpus_ids")


@pytest.mark.parametrize("field, value", [
    ("product", 3),
    ("product", ""),
    ("product", ["p"]),
    ("product_version", None),
    ("product_version", "v" * 200_001),
])
def test_invalid_narrowing_filters_refused(field, value):
    exc = _refuse({"question": "q", field: value}, route=SEARCH)
    assert (exc.reason, exc.field) == (field, field)


@pytest.mark.parametrize("mode", ["dense", 4, None, ["lexical"], ""])
def test_unsupported_or_invalid_retrieval_mode_refused(mode):
    exc = _refuse({"question": "q", "retrieval_mode": mode}, route=SEARCH)
    assert (exc.reason, exc.field) == ("retrieval_mode", "retrieval_mode")


@pytest.mark.parametrize("item", [
    ["system", "h"],
    ["user", ""],
    ["user", 9],
    ["user", "h", "x"],
    ["user"],
    "user",
    ["user", "h" * 200_001],
])
def test_unsupported_role_or_invalid_history_item_refused(item):
    exc = _refuse({"question": "q", "history": [item]}, route=ANSWER)
    assert (exc.reason, exc.field) == ("history", "history")


def test_history_one_over_item_ceiling_refused():
    exc = _refuse({"question": "q",
                   "history": [["user", f"t{i}"] for i in range(33)]},
                  route=ANSWER)
    assert (exc.reason, exc.field) == ("history", "history")


@pytest.mark.parametrize("history", ["h", {"role": "user"}, 7])
def test_history_container_shape_refused(history):
    exc = _refuse({"question": "q", "history": history}, route=ANSWER)
    assert (exc.reason, exc.field) == ("history", "history")


@pytest.mark.parametrize("language", ["de", 1, None, ["sl"], ""])
def test_unsupported_or_invalid_response_language_refused(language):
    exc = _refuse({"question": "q", "response_language": language},
                  route=ANSWER)
    assert (exc.reason, exc.field) == ("response_language",
                                       "response_language")


def test_search_route_payload_cannot_carry_answer_fields():
    # The trusted body parser already refuses answer-only labels on
    # search, so the typed layer receives only the fixed search schema.
    raw = b'{"question": "q", "history": [["user", "h"]]}'
    with pytest.raises(rob.OnlineRequestRefused) as exc:
        rob.admit_online_request_body(raw, route=SEARCH,
                                      body_ceiling_bytes=len(raw))
    assert exc.value.reason == "unknown-field"


def test_non_admitted_body_refused():
    with pytest.raises(por.OnlineRequestShapeRefused) as exc:
        por.admit_online_request(
            {"question": "q"}, max_result_count=10,
            supported_retrieval_modes=MODES,
            supported_response_languages=LANGUAGES)
    assert (exc.value.reason, exc.value.field) == ("body", None)


def _payload_value(payload, path):
    value = payload
    for step in path:
        value = value[step]
    return value


@pytest.mark.parametrize("raw, route, reason, path", [
    (b'{"question": "a\\ud800b"}', SEARCH, "question", ("question",)),
    (b'{"question": "q", "product": "p\\ud800"}',
     SEARCH, "product", ("product",)),
    (b'{"question": "q", "corpus_ids": ["c\\ud800"]}',
     SEARCH, "corpus_ids", ("corpus_ids", 0)),
    (b'{"question": "q", "history": [["user", "h\\ud800"]]}',
     ANSWER, "history", ("history", 0, 1)),
])
def test_non_utf8_encodable_admitted_text_refused_at_exact_path(
        raw, route, reason, path):
    # The wire is strict UTF-8 and the reviewed body parser admits the
    # escaped non-scalar code unit; the typed entry refuses it.
    body = rob.admit_online_request_body(
        raw, route=route, body_ceiling_bytes=len(raw))
    text = _payload_value(body.payload, path)
    assert any(0xD800 <= ord(c) <= 0xDFFF for c in text)
    with pytest.raises(por.OnlineRequestShapeRefused) as exc:
        por.admit_online_request(
            body, max_result_count=10, supported_retrieval_modes=MODES,
            supported_response_languages=LANGUAGES)
    value = exc.value
    assert (value.reason, value.field) == (reason, reason)
    assert value.__cause__ is None and value.__context__ is None
    assert str(value) == SAFE_MESSAGE


def test_post_parser_payload_mutation_refused():
    raw = b'{"question": "q"}'
    body = rob.admit_online_request_body(
        raw, route=SEARCH, body_ceiling_bytes=len(raw))
    body.payload["history"] = [["user", "h"]]  # outside the search schema
    with pytest.raises(por.OnlineRequestShapeRefused) as exc:
        por.admit_online_request(
            body, max_result_count=10, supported_retrieval_modes=MODES,
            supported_response_languages=LANGUAGES)
    assert (exc.value.reason, exc.value.field) == ("body", None)


def test_hand_built_non_dict_payload_refused():
    body = rob.AdmittedOnlineRequestBody(
        route=SEARCH, body_bytes=1, payload=7)
    with pytest.raises(por.OnlineRequestShapeRefused) as exc:
        por.admit_online_request(
            body, max_result_count=10, supported_retrieval_modes=MODES,
            supported_response_languages=LANGUAGES)
    assert (exc.value.reason, exc.value.field) == ("body", None)
@pytest.mark.parametrize("configured", [
    {"max_result_count": 0},
    {"max_result_count": True},
    {"max_result_count": "10"},
    {"supported_retrieval_modes": {"lexical"}},
    {"supported_retrieval_modes": frozenset({7})},
    {"supported_response_languages": frozenset()},
])
def test_configured_inputs_closed(configured):
    raw = b'{"question": "q"}'
    body = rob.admit_online_request_body(
        raw, route=SEARCH, body_ceiling_bytes=len(raw))
    with pytest.raises(por.OnlineRequestShapeRefused) as exc:
        por.admit_online_request(
            body,
            max_result_count=configured.get("max_result_count", 10),
            supported_retrieval_modes=configured.get(
                "supported_retrieval_modes", MODES),
            supported_response_languages=configured.get(
                "supported_response_languages", frozenset({"sl"})))
    assert (exc.value.reason, exc.value.field) == ("config", None)


def test_configured_result_count_at_exact_retained_ceiling_admits():
    # The trusted configured maximum result count admits exactly at
    # the retained query ceiling of 60.
    request = _admit({"question": "q", "limit": 60}, route=SEARCH,
                     max_result_count=60)
    assert type(request.limit) is int
    assert request.limit == 60


def test_configured_result_count_one_over_retained_ceiling_refused():
    exc = _refuse({"question": "q"}, route=SEARCH, max_result_count=61)
    assert (exc.reason, exc.field) == ("config", None)


def test_configured_result_limit_remains_effective_at_ceiling():
    # The per-request limit stays bounded by the configured bound even
    # when that bound sits at the retained ceiling.
    admitted = _admit({"question": "q", "limit": 59}, route=SEARCH,
                      max_result_count=60)
    assert admitted.limit == 59
    exc = _refuse({"question": "q", "limit": 61}, route=SEARCH,
                  max_result_count=60)
    assert (exc.reason, exc.field) == ("limit", "limit")


def test_configured_response_language_at_exact_guarded_bound_admits():
    # The guarded answer's bound is 128 code points of strict UTF-8:
    # the exact multibyte label admits and preserves the typed shape.
    label = "\u00e9" * 128
    request = _admit({"question": "q", "response_language": label},
                     route=ANSWER,
                     supported_response_languages=frozenset({label}))
    assert type(request.response_language) is str
    assert request.response_language == label


def test_configured_response_language_one_over_guarded_bound_refused():
    exc = _refuse({"question": "q"}, route=ANSWER,
                  supported_response_languages=frozenset({"\u00e9" * 129}))
    assert (exc.reason, exc.field) == ("config", None)


def test_configured_response_language_non_utf8_refused():
    # A label within the character bound but not strictly UTF-8
    # encodable is refused by the configured bound.
    exc = _refuse({"question": "q"}, route=ANSWER,
                  supported_response_languages=frozenset(
                      {"l" * 127 + "\ud800"}))
    assert (exc.reason, exc.field) == ("config", None)


def test_product_at_exact_retained_narrowing_bound_admits():
    product = "p" * 256
    request = _admit({"question": "q", "product": product}, route=SEARCH)
    assert request.product == product


def test_product_one_over_retained_narrowing_bound_refused():
    exc = _refuse({"question": "q", "product": "p" * 257}, route=SEARCH)
    assert (exc.reason, exc.field) == ("product", "product")


def test_product_version_at_exact_retained_restriction_bound_admits():
    # The version filter singleton uses the retained policy
    # restriction consumer's exact total character bound as one value.
    request = _admit({"question": "q", "product_version": "v" * 65_536},
                     route=SEARCH)
    assert request.product_version == "v" * 65_536


def test_product_version_one_over_retained_restriction_bound_refused():
    exc = _refuse({"question": "q", "product_version": "v" * 65_537},
                  route=SEARCH)
    assert (exc.reason, exc.field) == ("product_version", "product_version")


def test_corpus_ids_total_at_exact_retained_restriction_bound_admits():
    # The corpus list uses the sum of its validated original strings
    # across multiple items.
    corpus = ["a" * 32_768, "b" * 32_768]
    request = _admit({"question": "q", "corpus_ids": corpus}, route=SEARCH)
    assert request.corpus_ids == ("a" * 32_768, "b" * 32_768)


def test_corpus_ids_total_one_over_retained_restriction_bound_refused():
    exc = _refuse({"question": "q",
                   "corpus_ids": ["a" * 32_768, "b" * 32_769]},
                  route=SEARCH)
    assert (exc.reason, exc.field) == ("corpus_ids", "corpus_ids")


def test_filter_total_bound_counts_characters_not_utf8_bytes():
    # The retained total is in code points, independent of UTF-8 byte
    # length: exactly 65536 two-byte characters admit and one over
    # refuses at the existing typed field boundary.
    label = "\u00e9" * 65_536
    request = _admit({"question": "q", "product_version": label},
                     route=SEARCH)
    assert request.product_version == label
    exc = _refuse({"question": "q",
                   "product_version": "\u00e9" * 65_537},
                  route=SEARCH)
    assert (exc.reason, exc.field) == ("product_version", "product_version")


def test_refusal_carries_no_raw_value_or_parser_detail():
    marker = "MARKER-NEVER-LEAKS-42"
    # Each document is refused at the shown field while its raw values
    # carry the synthetic marker.
    docs = [
        ({"question": "a" * 8193 + marker}, SEARCH, "question"),
        ({"question": "q", "corpus_ids": marker}, SEARCH, "corpus_ids"),
        ({"question": "q", "history": [["system", marker]]},
         ANSWER, "history"),
        ({"question": "q", "response_language": marker},
         ANSWER, "response_language"),
    ]
    for doc, route, reason in docs:
        exc = _refuse(doc, route=route)
        assert exc.reason == reason
        outward = str(exc) + repr(exc.reason) + repr(exc.field)
        assert marker not in outward


def test_admitted_values_select_nothing_outside_the_request():
    # The admitted request is inert data: every field is an exact
    # bounded value with no collaborator, store or generator hook.
    request = _admit({"question": "q", "corpus_ids": ["a"],
                      "product": "p", "product_version": "v",
                      "limit": 1, "retrieval_mode": "lexical"},
                     route=SEARCH)
    assert [field.name for field in dataclasses.fields(request)] == [
        "route", "question", "corpus_ids", "product", "product_version",
        "limit", "retrieval_mode"]
