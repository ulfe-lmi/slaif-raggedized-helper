from dataclasses import replace
import json

import pytest

from slaif_raggedized_helper import private_page_transcription_request
from slaif_raggedized_helper.private_online_page_image import OriginalPageImageBinding
from slaif_raggedized_helper.private_page_transcription import PageObservation
from slaif_raggedized_helper.private_page_observation_record import (
    PageWork,
    decode_observation,
    encode_observation,
    page_work_key,
)
from slaif_raggedized_helper.private_page_transcription_output import PageTranscription
from slaif_raggedized_helper.private_page_transcription_request import (
    build_page_transcription_request,
)
from slaif_raggedized_helper.schema import Capability, ModelIdentity, UsageMetrics, fingerprint

REFUSED = "^private page observation record refused$"


def pin(char):
    return "sha256:" + char * 64


@pytest.fixture
def pair():
    binding = OriginalPageImageBinding(pin("a"), "b" * 64, 1, 200, 400, "synthetic", "c" * 64)
    model = ModelIdentity(
        name="synthetic", adapter="gateway-responses", revision="test-v1",
        declared_capabilities=frozenset({Capability.VISION, Capability.TEXT, Capability.JSON_MODE}),
    )
    work = PageWork(binding, model, pin("d"), pin("e"), pin("f"), pin("1"))
    request = build_page_transcription_request(
        binding, model=model, request_id="synthetic-1", max_output_tokens=16, deadline_seconds=1.0,
    )
    observation = PageObservation(
        binding, request.request_id, PageTranscription(("  Café  ", "label 2"), False),
        work.backend_fingerprint, model, work.projector_fingerprint,
        fingerprint(request.items[0].text), None,
    )
    return work, observation


@pytest.mark.parametrize(
    ("lines", "unreadable"),
    [(("  Café  ", "label 2"), False), ((), True), (("[unreadable]", "2"), True), (("2",), True)],
)
@pytest.mark.parametrize(
    "usage", [None, UsageMetrics(), UsageMetrics(input_tokens=0, output_tokens=3)],
)
def test_round_trip_literal_lines_and_usage(pair, lines, unreadable, usage):
    work, observation = pair
    observation = replace(
        observation, transcription=PageTranscription(lines, unreadable), usage=usage,
    )
    metadata, member = encode_observation(work, observation)
    assert json.loads(member) == {"lines": list(lines), "unreadable": unreadable}
    if lines and "Café" in lines[0]:
        assert "Café".encode() in member
    assert decode_observation(work, metadata, member) == observation


def test_request_identity_does_not_change_work_key(pair):
    work, observation = pair
    metadata, member = encode_observation(work, observation)
    next_observation = replace(observation, request_id="synthetic-2")
    next_metadata, next_member = encode_observation(work, next_observation)
    assert next_member == member
    assert json.loads(metadata)["work_key"] == page_work_key(work)
    assert json.loads(next_metadata)["work_key"] == page_work_key(work)
    assert json.loads(metadata)["request_id"] != json.loads(next_metadata)["request_id"]


def test_current_prompt_changes_key_and_refuses_prior_observation(pair, monkeypatch):
    work, observation = pair
    old_key = page_work_key(work)
    encoded = encode_observation(work, observation)
    monkeypatch.setattr(private_page_transcription_request, "_INSTRUCTIONS", "Synthetic new prompt")
    assert page_work_key(work) != old_key
    with pytest.raises(ValueError, match=REFUSED):
        encode_observation(work, observation)
    with pytest.raises(ValueError, match=REFUSED):
        decode_observation(work, *encoded)


@pytest.mark.parametrize("field", [
    "backend_fingerprint", "projector_fingerprint", "producer_fingerprint", "scope_fingerprint",
])
def test_each_external_pin_changes_the_work_key(pair, field):
    work, observation = pair
    changed = replace(work, **{field: pin("2")})
    assert page_work_key(changed) != page_work_key(work)
    with pytest.raises(ValueError, match=REFUSED):
        decode_observation(changed, *encode_observation(work, observation))


@pytest.mark.parametrize(("field", "value"), [
    ("source_revision", pin("2")), ("original_sha256", "2" * 64), ("page_number", 2),
    ("width", 201), ("height", 401), ("renderer_fingerprint", "another"), ("png_sha256", "2" * 64),
])
def test_each_binding_field_changes_the_work_key(pair, field, value):
    work, _ = pair
    changed = replace(work, binding=replace(work.binding, **{field: value}))
    assert page_work_key(changed) != page_work_key(work)


@pytest.mark.parametrize(("field", "value"), [
    ("name", "another"), ("adapter", None), ("revision", None),
    ("declared_capabilities", frozenset(Capability)),
])
def test_each_model_field_changes_the_work_key(pair, field, value):
    work, _ = pair
    changed = replace(work, model=work.model.model_copy(update={field: value}))
    assert page_work_key(changed) != page_work_key(work)


@pytest.mark.parametrize("changes", [
    {"name": 1}, {"adapter": b"x"}, {"revision": "\ud800"},
    {"declared_capabilities": frozenset({"vision"})},
    {"declared_capabilities": [Capability.TEXT]}, {"unexpected": True},
])
def test_unchecked_model_fields_are_refused(pair, changes):
    work, observation = pair
    model = work.model.model_copy(update=changes)
    with pytest.raises(ValueError, match=REFUSED):
        page_work_key(replace(work, model=model))
    with pytest.raises(ValueError, match=REFUSED):
        encode_observation(work, replace(observation, model=model))


def test_matching_model_with_incompatible_adapter_is_refused(pair):
    work, observation = pair
    model = ModelIdentity(name=work.model.name, adapter="synthetic-other-route",
                          declared_capabilities=work.model.declared_capabilities)
    work = replace(work, model=model)
    observation = replace(observation, model=model)
    with pytest.raises(ValueError, match=REFUSED):
        page_work_key(work)
    with pytest.raises(ValueError, match=REFUSED):
        encode_observation(work, observation)


def test_unchecked_binding_is_refused(pair):
    work, observation = pair
    unchecked = replace(work.binding)
    object.__setattr__(unchecked, "page_number", True)
    with pytest.raises(ValueError, match=REFUSED):
        page_work_key(replace(work, binding=unchecked))
    with pytest.raises(ValueError, match=REFUSED):
        encode_observation(work, replace(observation, binding=unchecked))


@pytest.mark.parametrize(("field", "value"), [
    ("backend_fingerprint", pin("2")), ("projector_fingerprint", pin("2")),
    ("prompt_fingerprint", pin("2")), ("request_id", " "), ("request_id", "x" * 129),
    ("usage", UsageMetrics.model_construct(input_tokens=True)),
    ("usage", UsageMetrics.model_construct(input_tokens=-1)),
    ("usage", UsageMetrics.model_construct(input_tokens=1 << 430)),
    ("transcription", PageTranscription([], True)),
    ("transcription", PageTranscription((), 1)),
    ("transcription", PageTranscription((), False)),
    ("transcription", PageTranscription(("[unreadable]",), False)),
    ("transcription", PageTranscription(("a" * 1025,), False)),
    ("transcription", PageTranscription(("a" * 1024,) * 9, False)),
    ("transcription", PageTranscription(("bad\nline",), False)),
])
def test_invalid_observation_has_fixed_error(pair, field, value):
    work, observation = pair
    with pytest.raises(ValueError, match=REFUSED) as caught:
        encode_observation(work, replace(observation, **{field: value}))
    assert caught.value.__context__ is None


@pytest.mark.parametrize("metadata_change", [
    lambda data: data + b"\n",
    lambda data: b'{"version":"extra",' + data[1:],
    lambda data: b'{"extra":true,' + data[1:],
    lambda data: data.replace(b'"page_number":1', b'"page_number":true'),
    lambda data: data.replace(b'"usage":null', b'"usage":{"input_tokens":true}'),
    lambda data: data.replace(b'"usage":null', b'"usage":{"input_tokens":0}'),
    lambda data: data.replace(b'"prompt_fingerprint":"sha256:', b'"prompt_fingerprint":"sha257:'),
    lambda data: b" " * 8193,
])
def test_metadata_must_match_canonical_record(pair, metadata_change):
    work, observation = pair
    metadata, member = encode_observation(work, observation)
    with pytest.raises(ValueError, match=REFUSED) as caught:
        decode_observation(work, metadata_change(metadata), member)
    assert caught.value.__context__ is None


@pytest.mark.parametrize("member", [
    b'{"unreadable":false,"lines":["label"]}', b'{"lines":["label"],"unreadable": false}',
    b'{"lines":[],"lines":["label"],"unreadable":false}',
    b'{"lines":[],"unreadable":true,"extra":null}', b'{"lines":[],"unreadable":false}',
    b'{"lines":["\\u0041"],"unreadable":false}', b'{"lines":["\xff"],"unreadable":false}',
    b" " * 65537,
])
def test_member_must_be_canonical_parser_output(pair, member):
    work, observation = pair
    metadata, _ = encode_observation(work, observation)
    with pytest.raises(ValueError, match=REFUSED):
        decode_observation(work, metadata, member)
