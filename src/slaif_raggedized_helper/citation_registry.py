"""Bounded request-local citation short-ID registry over server-owned selectors.

The server owns the exact ordered original-span selectors of one evidence
pack and allocates short request-local citation IDs (``E1``, ``E2``, ...)
deterministically in pack order. A citation ID resolves only inside the
registry that allocated it: the trusted request binding and the exact pack
identity travel with every validation, so allocating the same short string
across two packs is allowed and each string resolves only against its own
validated selectors. Unbound short-ID lookup stays internal; the only
public validation path requires the exact trusted request and pack
identity.

Selectors are immutable server-derived records retaining the held
snapshot, the canonical revision, the bound original source scope, the
extraction owner identity, the original anchor and the finite ordered
offsets of one original span inside the bounded original block. The
canonical revision and snapshot identities use the source-admission
convention (``sha256:`` plus 64 lowercase hex characters). A span offset
outside the recorded block length is refused at record construction. No
caller-supplied path, URL or free-form reference can enter a pack or a
citation proposal: only the exact selector record type is accepted, and
the only source reference the registry exposes is the server-derived path
computed from the validated selector.

A resolved ID supplies the exact source association: the selector (with
its held snapshot and bound scope) plus the server-derived source path.
It supplies no factual support score; ID validity is distinct from
factual support, which remains a separate evaluation obligation.

Opening a source reference (trusted current-policy acquisition plus exact
immutable reopen) and any public transport remain outside this registry;
they are separate dependencies.

Refusals are typed, bounded and content-free: each carries a fixed message
and, for ``SelectorRefused``, a fixed reason vocabulary. No selector
content, path or request material appears in a refusal.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import provenance_records as provenance
from .schema import fingerprint

MAX_SELECTORS = 16
MAX_PROPOSAL = 16
MAX_REQUEST_ID = 128
MAX_DOCUMENT_ID = 256
MAX_BLOCK_ID = 256
MAX_EXTRACTION_ID = 71
MAX_ANCHOR = 512
MAX_BLOCK_CHARS = 200_000

_CANONICAL_ID_RE = re.compile(r'sha256:[0-9a-f]{64}')
_DIGEST_RE = re.compile(r'[0-9a-f]{64}')

SELECTOR_REASONS = (
    'type', 'document', 'snapshot', 'revision', 'block', 'extraction',
    'anchor', 'span', 'digest', 'scope', 'pack', 'request', 'proposal',
)


class CitationRegistryError(ValueError):
    """Content-free refusal of the bounded citation registry."""


class SelectorRefused(CitationRegistryError):
    """A supplied value is not the exact bounded server selector or binding."""

    def __init__(self, reason, index=None):
        if reason not in SELECTOR_REASONS:
            raise CitationRegistryError('citation selector refused')
        super().__init__('citation selector refused')
        self.reason = reason
        self.index = index


class CitationUnknownId(CitationRegistryError):
    """The proposed citation string is not allocated in this pack."""

    def __init__(self):
        super().__init__('unknown citation id')


class CitationRequestMismatch(CitationRegistryError):
    """The returned request identity differs from the trusted request."""

    def __init__(self):
        super().__init__('citation request mismatch')


class CitationPackMismatch(CitationRegistryError):
    """The returned pack identity differs from the exact validated pack."""

    def __init__(self):
        super().__init__('citation pack mismatch')


def _bounded_str(value, low, high, reason):
    if type(value) is not str or not low <= len(value) <= high:
        raise SelectorRefused(reason)
    try:
        value.encode('utf-8', errors='strict')
    except UnicodeEncodeError:
        raise SelectorRefused(reason) from None


def _canonical_id(value, reason):
    if type(value) is not str or _CANONICAL_ID_RE.fullmatch(value) is None:
        raise SelectorRefused(reason)


def _validate_selector(selector):
    _bounded_str(selector.document_id, 1, MAX_DOCUMENT_ID, 'document')
    _canonical_id(selector.snapshot_id, 'snapshot')
    _canonical_id(selector.revision_id, 'revision')
    _bounded_str(selector.block_id, 1, MAX_BLOCK_ID, 'block')
    _bounded_str(selector.extraction_id, 1, MAX_EXTRACTION_ID, 'extraction')
    _bounded_str(selector.anchor, 1, MAX_ANCHOR, 'anchor')
    start, end, length = selector.start, selector.end, selector.block_length
    if (type(start) is not int or type(end) is not int or type(length) is not int
            or not 1 <= length <= MAX_BLOCK_CHARS or not 0 <= start < end <= length):
        raise SelectorRefused('span')
    if type(selector.text_sha256) is not str or _DIGEST_RE.fullmatch(selector.text_sha256) is None:
        raise SelectorRefused('digest')
    if (type(selector.scope) is not provenance.Scope
            or selector.scope.document_id != selector.document_id
            or selector.scope.revision_id != selector.revision_id):
        raise SelectorRefused('scope')


@dataclass(frozen=True, slots=True)
class CitationSpanSelector:
    """One immutable server-owned original span selector.

    ``snapshot_id`` is the held snapshot identity, ``revision_id`` the
    canonical source-admission revision identity, and ``scope`` the bound
    original source scope whose document and revision identities must
    equal the selector's own. ``start``/``end`` are the finite ordered
    offsets of the span inside the original block of exactly
    ``block_length`` characters, as recorded by the server at selection
    time; ``text_sha256`` is the digest of the exact copied span text. The
    record is the only admitted input to a pack.
    """

    document_id: str
    snapshot_id: str
    revision_id: str
    block_id: str
    extraction_id: str
    anchor: str
    start: int
    end: int
    block_length: int
    text_sha256: str
    scope: provenance.Scope

    def __post_init__(self):
        _validate_selector(self)


def select_span(document_id, snapshot_id, revision_id, block_id, extraction_id, anchor,
                start, end, block_length, text_sha256, scope):
    """Construct one bounded server selector; typed refusal otherwise."""
    return CitationSpanSelector(document_id, snapshot_id, revision_id, block_id, extraction_id,
                                anchor, start, end, block_length, text_sha256, scope)


def _selector_identity(selector):
    return {
        'document_id': selector.document_id,
        'snapshot_id': selector.snapshot_id,
        'revision_id': selector.revision_id,
        'block_id': selector.block_id,
        'extraction_id': selector.extraction_id,
        'anchor': selector.anchor,
        'start': selector.start,
        'end': selector.end,
        'block_length': selector.block_length,
        'text_sha256': selector.text_sha256,
        'scope': selector.scope.model_dump(),
    }


@dataclass(frozen=True, slots=True)
class CitationPack:
    """One bounded ordered pack of server selectors with an exact identity.

    The ordered selectors are the pack; the deterministic ``pack_id``
    fingerprint is its exact binding and covers every selector field,
    including the held snapshot and the bound source scope. Reordering or
    replacing an ordered selector changes the identity.
    """

    selectors: tuple
    pack_id: str = field(init=False)

    def __post_init__(self):
        if type(self.selectors) is not tuple or not 1 <= len(self.selectors) <= MAX_SELECTORS:
            raise SelectorRefused('pack')
        for index, item in enumerate(self.selectors):
            if type(item) is not CitationSpanSelector:
                raise SelectorRefused('type', index)
        body = {'version': 1, 'kind': 'citation-pack',
                'selectors': [_selector_identity(s) for s in self.selectors]}
        object.__setattr__(self, 'pack_id', fingerprint(body))


def span_id(selector):
    """The bounded server span identifier of one validated selector."""
    if type(selector) is not CitationSpanSelector:
        raise SelectorRefused('type')
    body = {'version': 1, 'kind': 'citation-span', **_selector_identity(selector)}
    return fingerprint(body).removeprefix('sha256:')


def source_path(selector):
    """The server-owned source reference derived only from the selector."""
    if type(selector) is not CitationSpanSelector:
        raise SelectorRefused('type')
    return f'/v1/sources/{selector.revision_id}/spans/{span_id(selector)}'


@dataclass(frozen=True, slots=True)
class CitationAssociation:
    """A resolved citation: short ID, exact selector, server source path.

    The selector carries the held snapshot and the bound original source
    scope for the dependent source owner. Deliberately no support score or
    entailment field: a known ID supplies source association, not factual
    support.
    """

    short_id: str
    selector: CitationSpanSelector
    source_path: str


class CitationRegistry:
    """Request-local allocation and validation for one exact pack.

    The registry is stateless after construction: allocation is a pure
    deterministic function of the pack order, so it is stable across calls
    and after any number of validations. Short-ID lookup is internal;
    validating proposed returned IDs always requires the exact trusted
    request and pack identity.
    """

    __slots__ = ('_request_id', '_pack')

    def __init__(self, request_id, pack):
        if type(request_id) is not str or not 1 <= len(request_id) <= MAX_REQUEST_ID:
            raise SelectorRefused('request')
        try:
            request_id.encode('utf-8', errors='strict')
        except UnicodeEncodeError:
            raise SelectorRefused('request') from None
        if type(pack) is not CitationPack:
            raise SelectorRefused('pack')
        self._request_id = request_id
        self._pack = pack

    @property
    def request_id(self):
        return self._request_id

    @property
    def pack(self):
        return self._pack

    @property
    def pack_id(self):
        return self._pack.pack_id

    @property
    def selectors(self):
        return self._pack.selectors

    @property
    def short_ids(self):
        """Deterministic ordered allocation: position i (1-based) is ``Ei``."""
        return tuple(f'E{i}' for i in range(1, len(self._pack.selectors) + 1))

    def allocate(self):
        """All associations in exact pack order; allocation is stable."""
        return tuple(
            CitationAssociation(short_id, selector, source_path(selector))
            for short_id, selector in zip(self.short_ids, self._pack.selectors)
        )

    def _resolve(self, short_id):
        """Internal unbound lookup; not a public validation path."""
        if type(short_id) is not str:
            raise CitationUnknownId
        for index, selector in enumerate(self._pack.selectors, 1):
            if f'E{index}' == short_id:
                return CitationAssociation(f'E{index}', selector, source_path(selector))
        raise CitationUnknownId

    def validate_returned(self, request_id, pack_id, citation_ids):
        """Validate proposed returned IDs against the exact validated pack.

        The proposed request binding and pack identity must equal the
        registry's own trusted bindings; each proposed ID must be allocated
        in this pack. An empty proposal is valid: citing nothing is not a
        registry refusal. Returns one association per proposed ID, in
        proposal order.
        """
        if type(request_id) is not str or request_id != self._request_id:
            raise CitationRequestMismatch
        if type(pack_id) is not str or pack_id != self._pack.pack_id:
            raise CitationPackMismatch
        if type(citation_ids) is not tuple or len(citation_ids) > MAX_PROPOSAL:
            raise SelectorRefused('proposal')
        return tuple(self._resolve(short_id) for short_id in citation_ids)
