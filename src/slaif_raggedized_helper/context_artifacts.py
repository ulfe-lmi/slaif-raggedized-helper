"""Bounded canonical payload codec for the accepted contextualization record.

One small versioned canonical UTF-8 payload for the nominal
``AcceptedContext`` produced by the exact result validator: it preserves
the generation and original-view fingerprints, the request ID, the model
identity, the target, the exact accepted text, the ordered original
support IDs and the entire enriched scope.  The model and the scope reuse
the existing nominal schemas and their bounds.

The codec is a nominal data boundary: ``encode_accepted`` accepts exactly
the nominal ``context_validation.AcceptedContext`` record (whose model is
the nominal ``schema.ModelIdentity`` and whose enriched scope is the
nominal ``provenance_records.Scope``) and proves its field types and
bounds; ``decode_accepted`` proves the bounded data shape and the original
identity fields (versioned format, digests, bounded strings, ordered
distinct supports, schema-valid model and scope) and reconstructs those
exact nominal records.  Any other object -- a structural stand-in with the
same fields, a dict, a partially constructed record missing top-level
fields -- is refused with a plain ValueError, the exact type guard
preceding any dynamic field read; nested key sets are checked before any
indexing.
Declared capabilities are serialized in one stable ordered unique form
(sorted lexicographically by capability value), so the durable bytes never
depend on frozenset iteration order or the process hash seed.

Canonical form: UTF-8 JSON with sorted keys and compact separators.
Decoding also refuses any representation that cannot re-encode to the
exact same bytes, so noncanonical bytes never round-trip.  Malformed,
oversized, duplicate-key, wrong-type or noncanonical data is refused with
a plain ValueError; nothing is defaulted, dropped or reordered.

Durable envelope bound.  The cap below is distinct from the validator's
exact response limit (``cv.MAX_OUTPUT_BYTES`` bounds the generator
response only; a valid 16207-byte response may carry an admitted record
whose canonical payload exceeds it).  It is derived from the admitted
field maxima, counting every admitted string at at most 6 bytes per
character plus 2 quotes (JSON escapes control characters as ``\\uXXXX``;
CJK needs at most 4 per character).  The per-component maxima are loose
bounds; the bound is set strictly above the exact measured worst case
(547379 bytes: control characters at every bound, 256 distinct supports,
64 distinct labels, all five capabilities):
  <= 923      fixed JSON structure (all keys, colons, braces, brackets,
              commas, the three quoted 71-char digests, the format
              literal, ``true`` and the schema-version digit)
  48002      context: 8000 chars
  1538       request_id: 256 chars
  393985     256 supports x 256 chars + 255 commas + brackets
  5050       model: name/adapter/revision 3 x 256 chars, five
             14-char capabilities + 4 commas
  103606     scope: document/corpus/version 3 x 256 chars, 71-char
             revision, 64 labels x 256 chars + 63 commas, ``true``,
             rights and the schema-version digit
  ACCEPTED_BYTES = 552700
The validator's own response limits are untouched.

A successful decode is not authorization: the caller remains responsible
for fresh serving authorization and source revalidation, exactly as for a
typed record read from a durable journal.
"""

from __future__ import annotations

import json
import re

from . import context_validation as cv
from . import provenance_records as p
from .schema import Capability, ModelIdentity

ACCEPTED_FORMAT = "context-accepted-output-v1"
# Distinct finite durable envelope bound (module docstring). The validator's
# exact response limit cv.MAX_OUTPUT_BYTES applies to the generator
# response only and must not truncate a legitimate admitted record.
ACCEPTED_BYTES = 552_700
_MAX_IDENTIFIER = 256
_MAX_REVISION = 71
_MAX_LABEL = 256
_CAPABILITY_VALUES = frozenset(item.value for item in Capability)

_DIGEST = re.compile(r"sha256:[0-9a-f]{64}\Z")
_KEYS = {
    "format",
    "generation_fingerprint",
    "original_view_fingerprint",
    "request_id",
    "model",
    "target_chunk_id",
    "context",
    "support_block_ids",
    "enriched_scope",
}
_MODEL_KEYS = {"name", "adapter", "revision", "declared_capabilities"}
_SCOPE_KEYS = {
    "schema_version",
    "document_id",
    "revision_id",
    "corpus",
    "version",
    "labels",
    "processing_approved",
    "redistribution_rights",
}
_RIGHTS = ("allowed", "prohibited", "unknown")
_MISSING = object()


def _digest(value: object) -> bool:
    return type(value) is str and _DIGEST.fullmatch(value) is not None


def _identifier(value: object) -> bool:
    return type(value) is str and 1 <= len(value) <= _MAX_IDENTIFIER


def _unique_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError
        result[key] = value
    return result


def _reject_constant(_: str) -> object:
    raise ValueError


def _canonical(obj: dict[str, object]) -> bytes:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode(
        "utf-8"
    )


def _model_dump(model: object) -> dict[str, object] | None:
    """The exact admitted model shape, stably ordered; None when refused."""
    if type(model) is not ModelIdentity:
        return None
    try:
        obj = model.model_dump(mode="json")
    except Exception:
        return None
    if type(obj) is not dict or set(obj) != _MODEL_KEYS:
        return None
    name = obj["name"]
    adapter = obj["adapter"]
    revision = obj["revision"]
    caps = obj["declared_capabilities"]
    if (
        not _identifier(name)
        or (adapter is not None and not _identifier(adapter))
        or (revision is not None and not _identifier(revision))
        or type(caps) is not list
        or any(type(item) is not str or item not in _CAPABILITY_VALUES for item in caps)
        or len(set(caps)) != len(caps)
    ):
        return None
    return {
        "name": name,
        "adapter": adapter,
        "revision": revision,
        "declared_capabilities": sorted(caps),
    }


def _scope_dump(scope: object) -> dict[str, object] | None:
    """The exact admitted scope shape within the durable bounds; else None."""
    if type(scope) is not p.Scope:
        return None
    try:
        obj = scope.model_dump(mode="json")
    except Exception:
        return None
    if (
        type(obj) is not dict
        or set(obj) != _SCOPE_KEYS
        or type(obj["schema_version"]) is not int
        or obj["schema_version"] != 1
        or not _identifier(obj["document_id"])
        or not (type(obj["revision_id"]) is str and 1 <= len(obj["revision_id"]) <= _MAX_REVISION)
        or not _identifier(obj["corpus"])
        or (obj["version"] is not None and not _identifier(obj["version"]))
        or type(obj["labels"]) is not list
        or not 0 <= len(obj["labels"]) <= 64
        or any(type(item) is not str or not 1 <= len(item) <= _MAX_LABEL for item in obj["labels"])
        or obj["processing_approved"] is not True
        or obj["redistribution_rights"] not in _RIGHTS
    ):
        return None
    return {
        "schema_version": 1,
        "document_id": obj["document_id"],
        "revision_id": obj["revision_id"],
        "corpus": obj["corpus"],
        "version": obj["version"],
        "labels": list(obj["labels"]),
        "processing_approved": True,
        "redistribution_rights": obj["redistribution_rights"],
    }


def _field(accepted: object, name: str) -> object:
    """One admitted field of the nominal record; missing maps to refusal."""
    value = getattr(accepted, name, _MISSING)
    if value is _MISSING:
        raise ValueError
    return value


def _payload_of(accepted: object) -> dict[str, object]:
    """The exact eight-field shape of the nominal record, bounded."""
    if type(accepted) is not cv.AcceptedContext:
        raise ValueError
    fields = {
        name: _field(accepted, name)
        for name in (
            "generation_fingerprint",
            "original_view_fingerprint",
            "request_id",
            "model",
            "target_chunk_id",
            "context",
            "support_block_ids",
            "enriched_scope",
        )
    }
    if type(fields["model"]) is not ModelIdentity or type(fields["enriched_scope"]) is not p.Scope:
        raise ValueError
    context = fields["context"]
    supports = fields["support_block_ids"]
    if (
        not _digest(fields["generation_fingerprint"])
        or not _digest(fields["original_view_fingerprint"])
        or not _identifier(fields["request_id"])
        or not _digest(fields["target_chunk_id"])
        or type(context) is not str
        or not 1 <= len(context) <= cv.MAX_CONTEXT_CHARS
        or not context.strip()
        or type(supports) is not tuple
        or not 1 <= len(supports) <= cv.MAX_SUPPORTS
        or not all(_identifier(item) for item in supports)
        or len(set(supports)) != len(supports)
    ):
        raise ValueError
    model = _model_dump(fields["model"])
    scope = _scope_dump(fields["enriched_scope"])
    if model is None or scope is None:
        raise ValueError
    return {
        "format": ACCEPTED_FORMAT,
        "generation_fingerprint": fields["generation_fingerprint"],
        "original_view_fingerprint": fields["original_view_fingerprint"],
        "request_id": fields["request_id"],
        "model": model,
        "target_chunk_id": fields["target_chunk_id"],
        "context": context,
        "support_block_ids": list(supports),
        "enriched_scope": scope,
    }


def encode_accepted(accepted: cv.AcceptedContext) -> bytes:
    """Encode the nominal admitted record as the versioned canonical payload.

    Only the nominal ``AcceptedContext`` (nominal ``ModelIdentity`` and
    nominal ``Scope``) encodes; any other object is refused with a plain
    ValueError.  Proves the field types and bounds, serializes declared
    capabilities in the stable ordered unique form and enforces the
    separate durable envelope bound; the returned bytes are the exact
    immutable member for the durable job and never depend on frozenset
    iteration order or the process hash seed.
    """
    payload = _payload_of(accepted)
    data = _canonical(payload)
    if not 1 <= len(data) <= ACCEPTED_BYTES:
        raise ValueError
    return data


def decode_accepted(data: bytes) -> cv.AcceptedContext:
    """Decode and prove the bounded data shape of the canonical payload.

    Reconstructs the nominal ``AcceptedContext``, ``ModelIdentity`` and
    ``Scope``.  Malformed, oversized, duplicate-key, wrong-type or
    noncanonical data is refused with a plain ValueError, as is any
    representation that cannot re-encode to exactly these bytes.  A
    successful decode proves shape and identity fields only; fresh
    authorization and source revalidation stay with the caller.
    """
    if type(data) is not bytes or not 1 <= len(data) <= ACCEPTED_BYTES:
        raise ValueError
    try:
        obj = json.loads(
            data.decode("utf-8"),
            object_pairs_hook=_unique_pairs,
            parse_constant=_reject_constant,
        )
    except (ValueError, UnicodeError, RecursionError):
        raise ValueError from None
    if (
        type(obj) is not dict
        or set(obj) != _KEYS
        or obj["format"] != ACCEPTED_FORMAT
        or not _digest(obj["generation_fingerprint"])
        or not _digest(obj["original_view_fingerprint"])
        or not _identifier(obj["request_id"])
        or not _digest(obj["target_chunk_id"])
        or type(obj["context"]) is not str
        or not 1 <= len(obj["context"]) <= cv.MAX_CONTEXT_CHARS
        or not obj["context"].strip()
        or type(obj["support_block_ids"]) is not list
        or not 1 <= len(obj["support_block_ids"]) <= cv.MAX_SUPPORTS
        or not all(_identifier(item) for item in obj["support_block_ids"])
        or len(set(obj["support_block_ids"])) != len(obj["support_block_ids"])
    ):
        raise ValueError
    model_obj = obj["model"]
    scope_obj = obj["enriched_scope"]
    model_keys_ok = type(model_obj) is dict and set(model_obj) == _MODEL_KEYS
    scope_keys_ok = type(scope_obj) is dict and set(scope_obj) == _SCOPE_KEYS
    model_caps = model_obj["declared_capabilities"] if model_keys_ok else None
    scope_labels = scope_obj["labels"] if scope_keys_ok else None
    if (
        not model_keys_ok
        or type(model_caps) is not list
        or any(type(item) is not str or item not in _CAPABILITY_VALUES for item in model_caps)
        or len(set(model_caps)) != len(model_caps)
        or not scope_keys_ok
        or type(scope_labels) is not list
        or not 0 <= len(scope_labels) <= 64
        or any(type(item) is not str or not 1 <= len(item) <= _MAX_LABEL for item in scope_labels)
    ):
        raise ValueError
    try:
        model = ModelIdentity(
            name=model_obj["name"],
            adapter=model_obj["adapter"],
            revision=model_obj["revision"],
            declared_capabilities=frozenset(model_obj["declared_capabilities"]),
        )
        scope = p.Scope(
            schema_version=scope_obj["schema_version"],
            document_id=scope_obj["document_id"],
            revision_id=scope_obj["revision_id"],
            corpus=scope_obj["corpus"],
            version=scope_obj["version"],
            labels=tuple(scope_obj["labels"]),
            processing_approved=scope_obj["processing_approved"],
            redistribution_rights=scope_obj["redistribution_rights"],
        )
        accepted = cv.AcceptedContext(
            generation_fingerprint=obj["generation_fingerprint"],
            original_view_fingerprint=obj["original_view_fingerprint"],
            request_id=obj["request_id"],
            model=model,
            target_chunk_id=obj["target_chunk_id"],
            context=obj["context"],
            support_block_ids=tuple(obj["support_block_ids"]),
            enriched_scope=scope,
        )
    except ValueError:
        raise ValueError from None
    if _canonical(_payload_of(accepted)) != data:
        # Exact re-encode: noncanonical bytes or any representation the
        # admitted value cannot reproduce (including an unsorted capability
        # order) is refused.
        raise ValueError
    return accepted
