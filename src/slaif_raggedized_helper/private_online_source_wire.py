"""Bounded outward staging of the released original span JSON over
the verified cited original span (Architecture 16.2 stage contract).

One private bounded handoff between the reviewed held source span
reader (``private_online_source_read``) and the later transport
owner: it consumes the already released ``CitedOriginalSpan`` of
the verified source opener and the trusted server request
identity, and stages one complete strict UTF-8 JSON document of
the explicit public field set - the request identity, the exact
immutable snapshot, the original document and revision, the literal
original excerpt and the exact native block range and anchor - or
one existing fixed content-free refusal.  The staged bytes are the
strict UTF-8 encoding of the compact JSON text: the original
excerpt serializes as strict UTF-8 text with the exact code points,
the native offsets keep their exact verified values and the
approved public fields are the complete document, so the internal
scope digests, hashes, store metadata and policy state of the
released span stay private to the enclosing owners.

Safety structure:

1. the trusted positive transport byte ceiling is an ``int`` of at
   least one, received explicitly, and the bounded server request
   identity is a strict UTF-8 string of at least one and at most
   the registry request limit;
2. the released span is re-admitted field for field with exact
   types and without any encoding work: the exact
   ``CitedOriginalSpan`` shape, the canonical snapshot and revision
   identities, the bounded document, block and anchor strings, the
   native offset arithmetic (``start`` before ``end`` within the
   block) and the exact character count of the literal excerpt
   bytes;
3. the byte ceiling guards the pre-encoding work: the aggregate
   lower bound over the fixed top-level and span structure and the
   raw field sizes, including the raw excerpt bytes and the exact
   non-negative offsets, is checked before any span byte is decoded
   or the document rendered, so a large nominal offset refuses
   without any unbounded integer-to-string conversion;
4. the admitted excerpt then receives its exact strict UTF-8
   admission against the verified character count, and the standard
   compact ``json`` encoding (compact separators, strict UTF-8
   text, no ASCII escaping, NaN and Infinity disabled)
   materializes the admitted document, with any ordinary encoding
   error yielding one fixed content-free refusal and the complete
   encoded document within the ceiling.

This scope stages bytes after the verified source opener:
authentication, source admission, pin ownership and terminal usable
delivery remain the responsibility of the enclosing owners.  All
synthetic and offline.  Baseline NOT_RUN. DHA NONE.
"""

import json
import re
from dataclasses import dataclass

from . import citation_registry as cr
from . import private_citation_source as pcs
from . import private_online_source_read as psr

__all__ = ("SourceSpanWireStaged", "stage_source_span_wire")

KIND_STAGED = "STAGED"

_CANONICAL_ID_RE = re.compile(r"sha256:[0-9a-f]{64}")
_IMAGE_ID_RE = re.compile(r"[0-9a-f]{64}")
_JSON_ENCODER = json.JSONEncoder(
    ensure_ascii=False, separators=(",", ":"), allow_nan=False,
)

_TOP_KEYS = ("request_id", "snapshot_id", "document_id", "revision_id",
             "excerpt", "source_span")
_SPAN_KEYS = ("block_id", "start", "end", "anchor")


def _object_floor(keys):
    """The exact structural byte size of one JSON object holding
    ``keys`` with the smallest possible values: the quotes and
    colons of the fixed key names, the separators and the braces."""
    return 2 + sum(len(key) + 3 for key in keys) + (len(keys) - 1)


_TOP_FLOOR = _object_floor(_TOP_KEYS)
_SPAN_FLOOR = _object_floor(_SPAN_KEYS)


@dataclass(frozen=True, slots=True)
class SourceSpanWireStaged:
    """One staged outward byte value: the strict UTF-8 JSON document
    of the released span, complete and within the trusted transport
    byte ceiling."""

    kind: str
    payload: bytes


def _refused():
    # The existing fixed content-free refusal of the bounded source
    # span read: no staged bytes and no input value, key, path or
    # excerpt content.
    return psr.SourceSpanRefused(psr.KIND_REFUSED, psr.REASON_REFUSED)


def _bounded_str(value, limit):
    # The bounded strict UTF-8 string admission of the current
    # source identity validators, without any exception flow.
    if type(value) is not str or not 1 <= len(value) <= limit:
        return False
    try:
        value.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        return False
    return True


def _int_digits_lb(value):
    """A lower bound on the decimal digit count of a non-negative
    int from its bit length, without converting the integer: the
    fraction 0.30102 lies strictly below log10(2), so the bound
    never exceeds the true digit count."""
    if value < 10:
        return 1
    return (value.bit_length() - 1) * 30102 // 100000 + 1


def _nominal_size(value):
    """A lower bound on the encoded size of one nominal value,
    computable without materializing it: each integer contributes
    its bracketed decimal digit count and each string its quote
    pair plus at least one byte per character, and a malformed
    nominal value contributes nothing here, which the detailed
    admission rejects its shape for."""
    if type(value) is int:
        if value < 0:
            return _int_digits_lb(-value) + 1
        return _int_digits_lb(value)
    if type(value) is str:
        return 2 + len(value)
    return 0


def _admit(span, request_id):
    # The field-for-field exact-type re-admission of the released
    # span and the bounded server request identity, before any
    # decoding or encoding work.
    if not _bounded_str(request_id, cr.MAX_REQUEST_ID):
        return False
    if type(span) is not pcs.CitedOriginalSpan:
        return False
    snapshot_id = span.snapshot_id
    if type(snapshot_id) is not str \
            or _CANONICAL_ID_RE.fullmatch(snapshot_id) is None:
        return False
    revision_id = span.revision_id
    if type(revision_id) is not str \
            or _CANONICAL_ID_RE.fullmatch(revision_id) is None:
        return False
    if not _bounded_str(span.document_id, cr.MAX_DOCUMENT_ID):
        return False
    if not _bounded_str(span.block_id, cr.MAX_BLOCK_ID):
        return False
    if not _bounded_str(span.anchor, cr.MAX_ANCHOR):
        return False
    start = span.start
    end = span.end
    if type(start) is not int or type(end) is not int:
        return False
    if not 0 <= start < end:
        return False
    block_chars = span.block_chars
    if type(block_chars) is not int \
            or not 1 <= block_chars <= cr.MAX_BLOCK_CHARS:
        return False
    if end > block_chars:
        return False
    character_count = span.character_count
    if type(character_count) is not int:
        return False
    if character_count != end - start:
        return False
    span_bytes = span.span_bytes
    if type(span_bytes) is not bytes or not span_bytes:
        return False
    if len(span_bytes) < character_count:
        return False
    return True


def _preflight(span, request_id, byte_ceiling):
    # The finite structural lower bound, proven before any span
    # byte is decoded or rendered: the fixed object floors plus the
    # bounded sizes of the admitted fields, the raw excerpt bytes
    # and the exact non-negative native offsets.
    size = (
        _TOP_FLOOR + _SPAN_FLOOR
        + (2 + len(request_id))
        + (2 + len(span.snapshot_id))
        + (2 + len(span.document_id))
        + (2 + len(span.revision_id))
        + (2 + len(span.span_bytes))
        + _nominal_size(span.start)
        + _nominal_size(span.end)
        + (2 + len(span.block_id))
        + (2 + len(span.anchor))
    )
    return size <= byte_ceiling


def stage_source_span_wire(span, request_id, byte_ceiling, *, image_id=None):
    """Stage the outward JSON document of the released original span
    within the trusted positive transport byte ceiling, or return
    the one existing fixed content-free refusal with no staged
    bytes.

    ``span`` is the already released verified cited original span
    of the bounded source span read, ``request_id`` the trusted
    bounded server request identity received explicitly and
    ``byte_ceiling`` the trusted positive transport byte ceiling
    received explicitly.  Returns the staged
    :class:`SourceSpanWireStaged` - one finite byte value, the
    complete strict UTF-8 JSON document of the explicit public field
    set: the request identity, the exact immutable snapshot, the
    original document and revision, the literal original excerpt as
    strict UTF-8 text with the exact code points and the exact
    native block range and anchor - or the existing fixed
    :class:`psr.SourceSpanRefused` for a malformed nominal span, an
    invalid request identity, a non-decodable or over-count excerpt,
    an encoding failure or a document that cannot stay within the
    ceiling, all before any span bytes are released.

    A trusted caller may supply a plain lowercase hexadecimal
    ``image_id`` after verifying the page association and current
    read rights. A valid ID adds the top-level ``image_path`` when it
    fits the ceiling. An absent ID or a link that does not fit
    leaves the original span bytes unchanged. A malformed ID
    returns the fixed refusal.
    """
    if type(byte_ceiling) is not int or byte_ceiling < 1:
        return _refused()
    if image_id is not None and (
        type(image_id) is not str or _IMAGE_ID_RE.fullmatch(image_id) is None
    ):
        return _refused()
    if not _admit(span, request_id):
        return _refused()
    if not _preflight(span, request_id, byte_ceiling):
        return _refused()
    # The admitted excerpt receives its exact strict UTF-8
    # admission only now, against the verified character count.
    try:
        excerpt = span.span_bytes.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        return _refused()
    if len(excerpt) != span.character_count:
        return _refused()
    payload = {
        "request_id": request_id,
        "snapshot_id": span.snapshot_id,
        "document_id": span.document_id,
        "revision_id": span.revision_id,
        "excerpt": excerpt,
        "source_span": {
            "block_id": span.block_id,
            "start": span.start,
            "end": span.end,
            "anchor": span.anchor,
        },
    }
    try:
        # Measure the exact UTF-8 bytes before joining, so the optional
        # field can be added without assembling a second full payload.
        parts = [part.encode("utf-8") for part in _JSON_ENCODER.iterencode(payload)]
    except (TypeError, ValueError):
        return _refused()
    size = sum(map(len, parts))
    if size > byte_ceiling:
        return _refused()
    if image_id is not None:
        field = f',"image_path":"/v1/images/{image_id}"'.encode("ascii")
        if size + len(field) <= byte_ceiling:
            # Slice out the final brace without copying the last fragment.
            tail = memoryview(parts.pop())
            parts.extend((tail[:-1], field, b"}"))
    return SourceSpanWireStaged(KIND_STAGED, b"".join(parts))
