"""Private tokenizer counts for ordered groups of original excerpts."""

import json
import math
import re
import time
from dataclasses import replace
from pathlib import Path

from . import native_tokenizers as native
from .citation_registry import MAX_BLOCK_CHARS, MAX_SELECTORS
from .evidence_pack_budget import EvidenceSequenceCounterWithEnd
from .private_online_serving_plan_counts import EvidenceCountRole

_POLICY = native.Policy()
_PATH_TYPE = type(Path())


def _absolute_path(value):
    return (
        type(value) is _PATH_TYPE and value.is_absolute()
        and b"\0" not in str(value).encode("utf-8")
    )


def _render(sequence, backend_version):
    if type(sequence) is not tuple or not 1 <= len(sequence) <= MAX_SELECTORS:
        raise ValueError
    remaining = MAX_SELECTORS
    chars_left = _POLICY.max_chars
    for group in sequence:
        if type(group) is not tuple or not 1 <= len(group) <= remaining:
            raise ValueError
        remaining -= len(group)
        for excerpt in group:
            if (
                type(excerpt) is not str
                or not 1 <= len(excerpt) <= min(MAX_BLOCK_CHARS, chars_left)
            ):
                raise ValueError
            chars_left -= len(excerpt)
    text = json.dumps(sequence, ensure_ascii=False, separators=(",", ":"))
    if (
        len(text) > _POLICY.max_chars
        or len(text.encode("utf-8", errors="strict")) > _POLICY.max_request_bytes
        or len(native._request_bytes(text, None, "0" * 32, backend_version))
        > _POLICY.max_request_bytes
    ):
        raise ValueError
    return text


def generator_evidence_role(
    definition: native.Definition, runtime: native.Runtime,
) -> EvidenceCountRole:
    """Bind the explicit artifact declaration to an excerpt-only sequence counter."""
    try:
        if type(definition) is not native.Definition or type(runtime) is not native.Runtime:
            raise ValueError
        definition = replace(definition)
        runtime = replace(runtime)
        paths = (definition.artifact, runtime.root, runtime.packages)
        if (
            not all(_absolute_path(path) for path in paths)
            or type(runtime.python) is not str or runtime.python not in ("python3.12", "python3.14")
            or type(definition.backend_version) is not str or definition.backend_version != "0.21.4"
            or type(definition.role) is not str or definition.role != "generator_evidence"
            or type(definition.preprocessing) is not str or definition.preprocessing != "identity"
            or type(definition.sha256) is not str
            or not re.fullmatch(r"[0-9a-f]{64}", definition.sha256)
            or type(definition.model_revision) is not str
            or not 1 <= len(definition.model_revision) <= 256
            or "\0" in definition.model_revision
        ):
            raise ValueError
        definition.model_revision.encode("utf-8")
    except Exception:
        raise ValueError("generator evidence declaration refused") from None

    def count_sequence(sequence, end):
        try:
            if (
                type(end) is not float or not math.isfinite(end)
                or not 0 < end - time.monotonic() <= 30
            ):
                raise ValueError
            text = _render(sequence, definition.backend_version)
            remaining = end - time.monotonic()
            if remaining <= 0:
                raise ValueError
            policy = replace(_POLICY, wall_seconds=min(_POLICY.wall_seconds, remaining))
            result = native.count(definition, runtime, text, policy=policy, end=end)
            tokens = result.count
            if (
                time.monotonic() >= end or type(tokens) is not int
                or not 0 <= tokens <= policy.max_count
            ):
                raise ValueError
            return tokens
        except Exception:
            raise ValueError("generator evidence count refused") from None

    return EvidenceCountRole(
        tokenizer_artifact_sha256=definition.sha256,
        preprocessing_identity="identity",
        grouped_excerpt_policy="json-groups-utf8-special-v1",
        counter=EvidenceSequenceCounterWithEnd(count_sequence),
    )
