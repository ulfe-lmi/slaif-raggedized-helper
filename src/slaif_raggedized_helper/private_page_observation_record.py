"""Private wire record for retaining one provisional page observation.

The operator owns serialized dispatch, verified producer and scope pins,
current source and retention rights, and the trusted manifest locator. The
producer pin covers the checkpoint/build, quantization, template and
preprocessing, output limit and decoding policy. The scope pin covers the
canonical verified source scope, including rights at preparation. This codec
only matches those supplied facts. It does not authenticate them, verify
transcription fidelity, authorize reads, or produce native evidence.
"""

from dataclasses import asdict, dataclass, replace
import json
import re
from typing import TYPE_CHECKING

from .private_online_page_image import OriginalPageImageBinding
from .private_page_transcription import PageObservation
from .private_page_transcription_output import PageTranscription, parse_page_transcription
from .private_page_transcription_request import (
    _LAYOUT_FORMAT,
    _LITERAL_FORMAT,
    build_page_transcription_request,
)
from .schema import Capability, ModelIdentity, UsageMetrics, fingerprint

if TYPE_CHECKING:
    from .private_page_layout import PageLayout

_VERSION = "private-page-observation-v1"
_PARSER = "literal-page-transcription-v1"
_LAYOUT_PARSER = "reviewable-page-layout-v1"
_FAILURE = "private page observation record refused"
_DIGEST = re.compile(r"sha256:[0-9a-f]{64}")
_MAX_METADATA_BYTES = 8192
_MAX_MEMBER_BYTES = 65_536


@dataclass(frozen=True, slots=True, repr=False)
class PageWork:
    binding: OriginalPageImageBinding
    model: ModelIdentity
    backend_fingerprint: str
    projector_fingerprint: str
    producer_fingerprint: str
    scope_fingerprint: str
    observation_format: str = _LITERAL_FORMAT


def _canonical(value: object) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False,
    ).encode("utf-8")


def _checked_model(model: ModelIdentity) -> ModelIdentity:
    if type(model) is not ModelIdentity:
        raise ValueError
    fields = vars(model).copy()
    if fields.keys() != ModelIdentity.model_fields.keys():
        raise ValueError
    capabilities = fields["declared_capabilities"]
    if (
        type(fields["name"]) is not str
        or any(fields[key] is not None and type(fields[key]) is not str
               for key in ("adapter", "revision"))
        or fields["adapter"] not in (None, "gateway-responses")
        or type(capabilities) is not frozenset
        or len(capabilities) > len(Capability)
        or any(type(capability) is not Capability for capability in capabilities)
    ):
        raise ValueError
    return ModelIdentity.model_validate(fields, strict=True)


def _checked_work(work: PageWork) -> tuple[dict, str, ModelIdentity, OriginalPageImageBinding]:
    if type(work) is not PageWork or type(work.binding) is not OriginalPageImageBinding:
        raise ValueError
    pins = {
        "backend_fingerprint": work.backend_fingerprint,
        "projector_fingerprint": work.projector_fingerprint,
        "producer_fingerprint": work.producer_fingerprint,
        "scope_fingerprint": work.scope_fingerprint,
    }
    if any(type(pin) is not str or not _DIGEST.fullmatch(pin) for pin in pins.values()):
        raise ValueError
    binding = replace(work.binding)
    model = _checked_model(work.model)
    # These placeholders only extract the current fixed prompt from the builder.
    observation_format = work.observation_format
    request = build_page_transcription_request(
        binding, request_id="record", model=model, max_output_tokens=1, deadline_seconds=1.0,
        observation_format=observation_format,
    )
    model_fields = vars(model) | {
        "declared_capabilities": sorted(cap.value for cap in model.declared_capabilities),
    }
    prompt = fingerprint(request.items[0].text)
    payload = {
        "version": _VERSION,
        "parser": _LAYOUT_PARSER if observation_format == _LAYOUT_FORMAT else _PARSER,
        "binding": asdict(binding),
        "model": model_fields,
        "prompt_fingerprint": prompt,
        **pins,
    }
    # Check UTF-8 before hashing, including model fields carried in metadata.
    _canonical(payload)
    return payload, prompt, model, binding


def page_work_key(work: PageWork) -> str:
    """Identify pinned page work independently of the request or consuming job."""
    try:
        payload, _, _, _ = _checked_work(work)
        return fingerprint(payload)
    except Exception:
        pass
    raise ValueError(_FAILURE) from None


def _check_request_id(request_id: str) -> None:
    if type(request_id) is not str or not 1 <= len(request_id) <= 128 or not request_id.strip():
        raise ValueError
    request_id.encode("utf-8")


def _usage(fields: dict) -> UsageMetrics:
    if (
        type(fields) is not dict
        or fields.keys() != UsageMetrics.model_fields.keys()
        # The Derived Store's metadata limits integers to 430 bits.
        or any(value is not None and (type(value) is not int or value.bit_length() > 430)
               for value in fields.values())
    ):
        raise ValueError
    return UsageMetrics.model_validate(fields, strict=True)


def _metadata(payload: dict, prompt: str, request_id: str, usage: UsageMetrics | None) -> bytes:
    data = _canonical({
        "version": _VERSION,
        "work": payload,
        "work_key": fingerprint(payload),
        "request_id": request_id,
        "usage": None if usage is None else vars(usage),
        "prompt_fingerprint": prompt,
    })
    if len(data) > _MAX_METADATA_BYTES:
        raise ValueError
    return data


def _member(transcription: "PageTranscription | PageLayout", parser: str) -> bytes:
    if parser == _LAYOUT_PARSER:
        from .private_page_layout import PageLayout, encode_page_layout

        if type(transcription) is not PageLayout:
            raise ValueError
        return encode_page_layout(transcription)

    if (
        type(transcription) is not PageTranscription
        or type(transcription.lines) is not tuple
        or len(transcription.lines) > 256
        or any(type(line) is not str or len(line) > 1024 for line in transcription.lines)
        or type(transcription.unreadable) is not bool
    ):
        raise ValueError
    # Apply the existing parser's content and aggregate bounds before JSON emission.
    if sum(len(line.encode("utf-8")) for line in transcription.lines) > 8192:
        raise ValueError
    return _canonical({"lines": transcription.lines, "unreadable": transcription.unreadable})


def _parse_member(member: bytes, parser: str) -> "PageTranscription | PageLayout":
    text = member.decode("utf-8")
    if parser == _LAYOUT_PARSER:
        from .private_page_layout import parse_page_layout

        return parse_page_layout(text)
    return parse_page_transcription(text)


def encode_observation(work: PageWork, observation: PageObservation) -> tuple[bytes, bytes]:
    """Encode a checked observation and its provenance as canonical UTF-8 JSON."""
    try:
        payload, prompt, model, binding = _checked_work(work)
        if (
            type(observation) is not PageObservation
            or type(observation.binding) is not OriginalPageImageBinding
            or replace(observation.binding) != binding
            or _checked_model(observation.model) != model
            or type(observation.backend_fingerprint) is not str
            or observation.backend_fingerprint != payload["backend_fingerprint"]
            or type(observation.projector_fingerprint) is not str
            or observation.projector_fingerprint != payload["projector_fingerprint"]
            or type(observation.prompt_fingerprint) is not str
            or observation.prompt_fingerprint != prompt
        ):
            raise ValueError
        request_id = observation.request_id
        _check_request_id(request_id)
        usage = observation.usage
        if usage is not None:
            if type(usage) is not UsageMetrics:
                raise ValueError
            usage = _usage(vars(usage).copy())
        transcription = observation.transcription
        parser = payload["parser"]
        member = _member(transcription, parser)
        if (
            not 0 < len(member) <= _MAX_MEMBER_BYTES
            or _parse_member(member, parser) != transcription
        ):
            raise ValueError
        return _metadata(payload, prompt, request_id, usage), member
    except Exception:
        pass
    raise ValueError(_FAILURE) from None


def decode_observation(work: PageWork, metadata: bytes, member: bytes) -> PageObservation:
    """Match the trusted work and recover only a strictly canonical observation."""
    try:
        if (
            type(metadata) is not bytes or not 0 < len(metadata) <= _MAX_METADATA_BYTES
            or type(member) is not bytes or not 0 < len(member) <= _MAX_MEMBER_BYTES
        ):
            raise ValueError
        payload, prompt, model, binding = _checked_work(work)
        record = json.loads(metadata.decode("utf-8"))
        request_id = record["request_id"]
        _check_request_id(request_id)
        usage = None if record["usage"] is None else _usage(record["usage"])
        # Exact byte equality also rejects duplicate keys, extra fields and coercions.
        if metadata != _metadata(payload, prompt, request_id, usage):
            raise ValueError
        parser = payload["parser"]
        transcription = _parse_member(member, parser)
        if member != _member(transcription, parser):
            raise ValueError
        return PageObservation(
            binding, request_id, transcription, payload["backend_fingerprint"], model,
            payload["projector_fingerprint"], prompt, usage,
        )
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
