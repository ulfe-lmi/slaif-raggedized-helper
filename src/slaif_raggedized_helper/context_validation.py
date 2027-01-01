"""Bounded source-bound admission of contextualization results.

Pure structural validation at the receiving composition of the
contextualization loop: no execution, no storage, no model calls, no
authorization changes and no dispatch. The validator has no adapter and
performs no gateway call; generation runs once per transport call by the
caller, and this component only inspects the returned result.

Identity convergence. The trusted request builder (010-a
``context_generation.py``, received in-tree) is the sole V1 generation
and parent identity implementation. The receiving validator takes the
same trusted configured :class:`ParentRequestBuilder` used for dispatch
and reuses its public ``build_request`` for a pure pre-admission
reconstruction on the explicit approved block view and target. The full
nominal expected request -- the exact ordered serialized parent and
target items, purpose, output format and effective generation
configuration -- is compared to that authoritative construction, and
the result request ID and the supplied generation/parent identities are
correlated to the same construction. This module defines no second,
conflicting parent or generation digest formula; a trusted declared
template change follows the builder's exact fingerprint. The receiving
compatibility check against the corrected canonical builder runs after
010-b replaces the old builder implementation; no unreconciled or
private 010-b API is imported here.

Section adaptation (order PAR-010-SECTION-REQUEST-A). The same trusted
configured builder is also the sole V1 section view identity
implementation. The receiving validator reuses its public
``build_adapted_request`` for the pure pre-admission reconstruction on
the explicit original, approved block view and target: the full nominal
expected request is compared to that authoritative construction whether
it is the whole-parent request or the section_plus_references request,
and the supplied view/generation identities are correlated to the same
construction (the whole-parent case is the legacy reconstruction itself,
byte-identical). No stale or caller-supplied mode or view becomes
authority: the admitted mode is read from the reconstruction.

The builder's configuration must be the same trusted configuration that
produced the construction: the same registry, grants and restrictions
objects. A mismatched builder configuration is an identity refusal.

Scope is checked against the actual supplied original, registry, grants and
restrictions. Structured-text originals use the adaptive entry. A verified
native PDF must satisfy the same pin and record checks as worker admission
and is reconstructed through ``build_request`` for the whole-parent view.
The recheck performs no extraction or generation.

Request-to-view checks owned by this receiving composition (the builder
owns its own input, binding, scope, window, snapshot and budget gates,
and its fixed refusals are mapped to the fixed reasons below):
  RV1 the builder is the exact trusted type configured with the same
      registry, grants and restrictions objects; the expected purpose is
      ANNOTATION and the result carries the expected request ID;
  RV2 the full nominal expected request equals the authoritative
      reconstruction through the authoritative builder entry (exact ordered
      serialized whole-parent or admitted section_plus_references items,
      purpose, output format and effective generation configuration);
  RV3 the result request ID and the supplied generation/view
      identities are the identities of the same construction (the
      whole-parent view fingerprint or the section view fingerprint);
  RV4 the explicit approved view covers every target source fragment
      (the documented incomplete-parent gap of the parallel 010-b
      correction is enforced at the producer entry there and is closed
      here on the receiving side for the current builder).

Support is admitted from only the explicitly passed approved block view
and the target's own extraction, in addition to the ``Registry`` binding
(``bind_derived`` verifies source revision and scope but not the
extraction or the selected view). A mismatched target or view is refused.
For a reconstructed section_plus_references request the support boundary
is exact: only the original sections actually selected and the
deduplicated referenced fact blocks actually exposed by the
reconstruction may support the context (contents and title guide
navigation; a contents label alone cannot qualify hidden factual
support). A previous outside-section, wrong-version or excluded-original
witness stays refused, while an actually included explicit reference can
be accepted when the normal validator rules pass.

The accepted artifact identity (kind ``context-accepted-output``) is a
separately computed output identity with distinct meaning: it identifies
the admitted context payload and binds its accepted bytes; it is not the
generation or view identity.

Protected-fact checks are the defined conservative string rules below,
applied against the bound target chunk's original text. They cover only
the supported syntax named in each rule; they may over-refuse (for
example a protected fact quoted from another approved block) but never
accept an unsupported substitution. Semantic entailment review remains a
separate gate.

A rejected or held result exposes no accepted artifact and never
modifies the registry, the view, the target chunk or the original text:
the original chunk stays eligible on its existing raw path.

Grounded in Architecture 10.1 (parent-oriented execution: the approved
parent-view identity is part of the generation fingerprint; the target
suffix varies per chunk over the stable parent prefix), 10.3 (validation
and rejection table: declared schema, support in the permitted original
material, budgets, preserved versions, identifiers, numbers, units and
negation, consistent supporting permissions, needs-review held out;
structural consistency, not semantic entailment; rejected chunks stay
eligible for original-only retrieval) and 13.2 (access partitions: an
enriched representation requires the union of the labels required by the
target and every context-support block; the v1 validator rejects
support that crosses the approved document-access boundary and retains
the raw chunk).
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from typing import Literal

from . import provenance_records as p
from .context_generation import (
    ContextualizationError,
    ParentAnnotationRequest,
    ParentRequestBuilder,
    SectionAnnotationRequest,
)
from .context_order_labels import (
    ANNOTATION_INSTRUCTION_V2,
    ANNOTATION_TEMPLATE_ID_V2,
    resolve_support_labels,
)
from .schema import (
    CompletionOutcome,
    GeneratorPurpose,
    GeneratorRequest,
    GeneratorResult,
    ModelIdentity,
    fingerprint,
)
from .source_admission import Revision

MAX_OUTPUT_CHARS = 16_384
MAX_OUTPUT_BYTES = 16_384
MAX_CONTEXT_CHARS = 8_000
MAX_SUPPORTS = 256

# The trusted builder's fixed, input-free refusal strings mapped to this
# receiving composition's fixed reasons (exact in-tree 010-a strings,
# plus the corrected 010-b complete-view string, which is matched by
# name only and imports no 010-b API). An unknown fixed string (a
# future builder refusal) maps conservatively to "view": the explicit
# view is the receiving-side refusal surface.
_BUILDER_REFUSAL_REASONS = {
    "invalid parent request input": "identity",
    "target chunk binding refused": "binding",
    "scope refused": "scope",
    "original revision refused": "identity",
    "original revision mismatch": "scope",
    "target outside parent scope": "view",
    "parent block window out of bounds": "view",
    "invalid parent block": "view",
    "parent block outside revision": "view",
    "parent block not in registry": "view",
    "parent blocks not contiguous": "view",
    "parent view incomplete": "view",
    "parent budget exceeded": "view",
    "target budget exceeded": "view",
    "parent request construction refused": "view",
    "section sequence out of bounds": "view",
    "section sequence incomplete": "view",
    "target spans incompatible sections": "view",
    "target heading path mismatch": "view",
    "reference scan bound exceeded": "view",
    "reference work bound exceeded": "view",
    "section reference unresolved": "view",
    "section view not smaller": "view",
    "section budget exceeded": "view",
    "context request construction refused": "view",
}
# R1: bare numeric tokens; a changed value invents a new numeric token.
_NUMBER = re.compile(r"\b\d+(?:\.\d+)?\b")
# R1b: supported unit vocabulary (case-sensitive). A value attached to a
# supported unit must be a value the original text attached to that unit.
_UNITS = (
    "%", "V", "A", "W", "Hz", "kHz", "MHz", "GHz", "ms", "s", "min", "h",
    "KB", "MB", "GB", "KiB", "MiB", "GiB", "TB", "tokens", "chunks",
    "pages", "seconds",
)
_UNIT_VALUE = {
    unit: re.compile(
        r"(\d+(?:\.\d+)?)"
        + r"\s*"
        + (unit if unit == "%" else re.escape(unit))
        + ("" if unit == "%" else r"\b")
    )
    for unit in _UNITS
}
# R2: dotted or hyphenated identifiers and versions: a prefix of two or
# more characters before the first separator, such as ``AB-17``,
# ``model-x`` or ``v2.4.1``.
_IDENTIFIER = re.compile(r"\b[A-Za-z][A-Za-z0-9_]+(?:[.-][A-Za-z0-9_]+)+\b")
# R3: supported negation forms (matched case-folded); the following word
# is the protected core.
_NEGATION_MARKERS = (
    "not", "no", "never", "without", "cannot", "can't", "isn't", "wasn't",
    "weren't", "doesn't", "didn't", "does not", "did not", "do not", "shall not",
)
# R3: concrete affirmative commitment markers. Together with the negated
# form of the same core in one context, they form a concrete
# contradiction (e.g. "does not retry" alongside "will retry").
_COMMITAL_MARKERS = ("will", "shall")


Status = Literal[
    "accepted", "needs_review", "rejected", "refused",
    "failed", "unknown_completion", "incomplete",
]


@dataclass(frozen=True, slots=True)
class AcceptedContext:
    """An admitted annotation bound to generation, target and support identity."""

    generation_fingerprint: str
    original_view_fingerprint: str
    request_id: str
    model: ModelIdentity
    target_chunk_id: str
    context: str
    support_block_ids: tuple[str, ...]
    enriched_scope: p.Scope


@dataclass(frozen=True, slots=True)
class ContextValidationOutcome:
    status: Status
    accepted: AcceptedContext | None = None
    reason: str | None = None


def _utf8(value: str) -> bytes:
    try:
        return value.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError from None


def _unique_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError
        result[key] = value
    return result


def _reject_constant(_: str) -> object:
    raise ValueError


def _parse_output(data: str) -> dict[str, object]:
    """Admit the exact declared fields with bounded strict JSON.

    Exact key set ``{context, support_block_ids, needs_review}``; no numbers
    anywhere in the payload; distinct known supports; exact field types; the
    payload, the context and every support string must be valid UTF-8; a
    blank context is refused. String length is bounded before encoding.
    """
    if type(data) is not str or not data:
        raise ValueError
    if len(data) > MAX_OUTPUT_CHARS:
        raise ValueError
    raw = _utf8(data)
    if len(raw) > MAX_OUTPUT_BYTES:
        raise ValueError
    try:
        obj = json.loads(
            data,
            object_pairs_hook=_unique_pairs,
            parse_float=_reject_constant,
            parse_int=_reject_constant,
            parse_constant=_reject_constant,
        )
    except (ValueError, UnicodeError, RecursionError):
        raise ValueError from None
    if type(obj) is not dict or set(obj) != {"context", "support_block_ids", "needs_review"}:
        raise ValueError
    context = obj["context"]
    supports = obj["support_block_ids"]
    review = obj["needs_review"]
    if (
        type(context) is not str
        or not 1 <= len(context) <= MAX_CONTEXT_CHARS
        or not context.strip()
    ):
        raise ValueError
    if type(supports) is not list or not 1 <= len(supports) <= MAX_SUPPORTS:
        raise ValueError
    if any(type(item) is not str or not 1 <= len(item) <= 256 for item in supports):
        raise ValueError
    if len(set(supports)) != len(supports):
        raise ValueError
    if type(review) is not bool:
        raise ValueError
    _utf8(context)
    for item in supports:
        _utf8(item)
    return {"context": context, "support_block_ids": tuple(supports), "needs_review": review}


def _unit_pairs(text: str) -> dict[str, set[str]]:
    pairs: dict[str, set[str]] = {}
    for unit, pattern in _UNIT_VALUE.items():
        for match in pattern.finditer(text):
            pairs.setdefault(unit, set()).add(match.group(1))
    return pairs


def _negated_cores(text: str) -> set[tuple[str, str]]:
    cores: set[tuple[str, str]] = set()
    for marker in _NEGATION_MARKERS:
        pattern = r"\b" + re.escape(marker) + r"\s+([A-Za-z][A-Za-z0-9'-]*)\b"
        for match in re.finditer(pattern, text):
            cores.add((marker, match.group(1)))
    return cores


def protected_fact_violation(original_text: str, context_text: str) -> str | None:
    """Return the first violated rule code, or None.

    Codes: 'number' (R1), 'unit' (R1b), 'identifier' (R2), 'negation' (R3).

    R1: every numeric token in the context must occur in the original text.
    R1b: for each supported unit, every value attached to that unit in the
    context must be a value the original attached to the same unit (a kept
    value with a changed unit is refused).
    R2: every dotted/hyphenated identifier token (prefix of two or more
    characters before the first separator, e.g. ``AB-17``, ``model-x``) in
    the context must occur in the original text.
    R3: with consistent case folding of markers and core words, the
    context must not carry a negated core word without the negated form,
    and it must not keep the negated form while also committing to the
    core affirmatively (e.g. ``will retry`` next to ``does not retry``).
    Mere neutral use of the core alongside the negated form is not a
    violation.
    """
    original_numbers = set(_NUMBER.findall(original_text))
    for number in _NUMBER.findall(context_text):
        if number not in original_numbers:
            return "number"
    original_units = _unit_pairs(original_text)
    for unit, values in _unit_pairs(context_text).items():
        allowed = original_units.get(unit, set())
        for value in values:
            if value not in allowed:
                return "unit"
    original_identifiers = set(_IDENTIFIER.findall(original_text))
    for identifier in _IDENTIFIER.findall(context_text):
        if identifier not in original_identifiers:
            return "identifier"
    original_folded = original_text.casefold()
    context_folded = context_text.casefold()
    for marker, core in _negated_cores(original_folded):
        core_pattern = r"\b" + re.escape(core) + r"\b"
        if re.search(core_pattern, context_folded) is None:
            continue
        bigram = r"\b" + re.escape(marker) + r"\s+" + re.escape(core) + r"\b"
        negated_present = re.search(bigram, context_folded) is not None
        if not negated_present:
            return "negation"
        for modal in _COMMITAL_MARKERS:
            commit = r"\b" + re.escape(modal) + r"\s+" + re.escape(core) + r"\b"
            if re.search(commit, context_folded) is not None:
                return "negation"
    return None


def _view_covers_target(approved_blocks: tuple[p.Block, ...], target: p.Chunk) -> bool:
    """Every target source fragment must lie in the explicit approved view.

    The builder's window checks bound, snapshot, order and budget the
    view (in-tree 010-a); this receiving-side guard closes the
    documented incomplete-parent gap for the current builder: a window
    that omits a target source fragment is refused before any support
    is admitted. The corrected 010-b builder enforces the complete
    approved extraction at the producer entry, and this guard remains
    as the receiving-side defense.
    """
    view_ids = {item.block_id for item in approved_blocks}
    for fragment in target.fragments:
        if fragment.kind == "source" and fragment.block_id not in view_ids:
            return False
    return True

def _uses_v2_support_labels(
    builder: ParentRequestBuilder, built: ParentAnnotationRequest | SectionAnnotationRequest
) -> bool:
    """Identify the label protocol from a trusted reconstructed request."""
    request = built.request
    return (
        type(built) is ParentAnnotationRequest
        and builder._template_id == ANNOTATION_TEMPLATE_ID_V2
        and request.instructions == ANNOTATION_INSTRUCTION_V2
        and request.reasoning_effort == "none"
        and request.model.adapter == "gateway-responses"
    )


def validate_result(
    builder: ParentRequestBuilder,
    expected: GeneratorRequest,
    result: GeneratorResult,
    original: Revision,
    registry: p.Registry,
    approved_blocks: tuple[p.Block, ...],
    target: p.Chunk,
    grants: p.Grants,
    restrictions: p.Restrictions | None,
    original_view_fingerprint: str,
    generation_fingerprint: str,
) -> ContextValidationOutcome:
    """Admit one nominal contextualization result against bound originals.

    The trusted configured builder is the sole V1 generation and parent
    identity implementation (module docstring). Its public
    ``build_adapted_request`` performs the pure pre-admission
    reconstruction on the explicit original, approved block view and
    target (the whole-parent construction, or the
    section_plus_references construction after an actual whole-parent
    structural overflow). For a verified native PDF, ``build_request``
    reconstructs the whole-parent request. The full nominal expected
    request and the supplied identities must be the identities of that
    authoritative construction. The outcome is then classified, the
    output bounded and parsed, and target and support bound through the
    registry and the enriched-scope gate with the conservative
    protected-fact rules. Returns a classified outcome; only
    ``accepted`` carries an artifact. Rejected and held results expose no
    accepted annotation and leave the target chunk eligible on its
    existing raw path.
    """
    # RV1 (types): exact trusted types at the boundary.
    if (
        type(builder) is not ParentRequestBuilder
        or type(expected) is not GeneratorRequest
        or type(result) is not GeneratorResult
        or type(original) is not Revision
        or type(registry) is not p.Registry
        or type(approved_blocks) is not tuple
        or type(target) is not p.Chunk
        or type(grants) is not p.Grants
        or (restrictions is not None and type(restrictions) is not p.Restrictions)
    ):
        return ContextValidationOutcome("rejected", None, "identity")
    # RV1 (configuration): the dispatch builder is configured with the
    # same trusted registry, grants and restrictions objects that
    # produced the supplied construction. These are the in-tree 010-a
    # builder's private configuration stores; the getattr guards make a
    # reconfigured or replaced builder refuse as identity instead of
    # raising.
    if not (
        getattr(builder, "_registry", None) is registry
        and getattr(builder, "_grants", None) is grants
        and getattr(builder, "_restrictions", None) is restrictions
    ):
        return ContextValidationOutcome("rejected", None, "identity")
    # RV1 (identity): annotation purpose and result/request identity.
    if (
        expected.purpose is not GeneratorPurpose.ANNOTATION
        or result.request_id != expected.request_id
    ):
        return ContextValidationOutcome("rejected", None, "identity")
    # The native-page handoff selects the same whole-parent path as worker
    # admission. Structured text retains the existing adaptive recheck.
    native_page = (
        builder._native_page is not None or original.source.media_type == "application/pdf"
    )
    if (
        (not native_page and original.source.media_type not in ("text/plain", "text/markdown"))
        or original.source.processing_approved is not True
        or target.revision_id != original.revision_id
    ):
        return ContextValidationOutcome("rejected", None, "scope")
    if native_page and not builder._matches_native_page(original, approved_blocks, target):
        return ContextValidationOutcome("rejected", None, "scope")
    # RV2 preparation: the authoritative reconstruction. The builder owns
    # its own input, binding, scope, window, snapshot and budget gates;
    # its fixed refusals map to the fixed reasons below. The adaptive
    # entry reconstructs the whole-parent construction (byte-identical to
    # the legacy entry) or the section_plus_references construction after
    # an actual whole-parent structural overflow.
    try:
        if native_page:
            reconstructed = builder.build_request(
                target.revision_id, target.extraction_id, approved_blocks, target
            )
        else:
            reconstructed = builder.build_adapted_request(
                original, target.revision_id, target.extraction_id, approved_blocks, target
            )
    except ContextualizationError as exc:
        return ContextValidationOutcome(
            "rejected", None, _BUILDER_REFUSAL_REASONS.get(str(exc), "view")
        )
    # RV2: the full nominal expected request is the construction's
    # request: the exact ordered serialized whole-parent or admitted
    # section_plus_references items, purpose, output format and effective
    # generation configuration.
    if expected != reconstructed.request:
        return ContextValidationOutcome("rejected", None, "identity")
    # RV3: the result and the supplied identities are the construction's.
    if result.request_id != reconstructed.request.request_id:
        return ContextValidationOutcome("rejected", None, "identity")
    # The admitted mode and view are read from the reconstruction; no
    # stale or caller-supplied mode or view becomes authority.
    if isinstance(reconstructed, SectionAnnotationRequest):
        view_fingerprint = reconstructed.section.fingerprint
        exposed_ids = {block.block_id for block in reconstructed.section.selection.selected}
        exposed_ids.update(
            block.block_id for block in reconstructed.section.destination_bodies
        )
    else:
        view_fingerprint = reconstructed.parent.fingerprint
        exposed_ids = {block.block_id for block in approved_blocks}
    if original_view_fingerprint != view_fingerprint:
        return ContextValidationOutcome("rejected", None, "artifact")
    if generation_fingerprint != reconstructed.generation_fingerprint:
        return ContextValidationOutcome("rejected", None, "artifact")
    # RV4: the explicit view covers every target source fragment (the
    # documented incomplete-parent gap is closed on the receiving side).
    if not _view_covers_target(approved_blocks, target):
        return ContextValidationOutcome("rejected", None, "view")
    # A terminal matching result is required before any output parsing.
    if result.outcome is CompletionOutcome.REFUSAL:
        return ContextValidationOutcome("refused", None, "refusal")
    if result.outcome is CompletionOutcome.FAILED:
        return ContextValidationOutcome("failed", None, "failure")
    if result.outcome is CompletionOutcome.UNKNOWN_COMPLETION:
        return ContextValidationOutcome("unknown_completion", None, "unknown")
    if result.outcome is not CompletionOutcome.TERMINAL:
        return ContextValidationOutcome("incomplete", None, "non_terminal")
    if type(result.text) is not str:
        return ContextValidationOutcome("rejected", None, "output")
    try:
        parsed = _parse_output(result.text)
    except ValueError:
        return ContextValidationOutcome("rejected", None, "output")
    # Model-declared review keeps the result out of the accepted index.
    if parsed["needs_review"] is True:
        return ContextValidationOutcome("needs_review", None, "review")
    try:
        registry.bind_chunk(target)
    except p.ProvenanceError:
        return ContextValidationOutcome("rejected", None, "binding")
    # The V2 wire labels name original blocks in this exact approved view.
    # Durable provenance and the remaining checks use original IDs.
    support_ids = parsed["support_block_ids"]
    if _uses_v2_support_labels(builder, reconstructed):
        try:
            support_ids = resolve_support_labels(approved_blocks, support_ids)
        except ValueError:
            return ContextValidationOutcome("rejected", None, "view")
    # Support may draw only from the original sections or referenced fact
    # blocks actually exposed by the admitted view: the complete approved
    # view for a whole-parent reconstruction, or the selected section plus
    # the deduplicated referenced bodies for a section_plus_references
    # reconstruction.  Contents and title guide navigation; a contents
    # label alone cannot qualify hidden factual support.
    for support in support_ids:
        if support not in exposed_ids:
            return ContextValidationOutcome("rejected", None, "view")
    # Accepted output identity: distinct meaning, binds the accepted bytes.
    artifact_id = fingerprint(
        {
            "version": 1,
            "kind": "context-accepted-output",
            "generation_fingerprint": reconstructed.generation_fingerprint,
            "request_id": reconstructed.request.request_id,
            "target_chunk_id": target.chunk_id,
            "context_sha256": hashlib.sha256(parsed["context"].encode("utf-8")).hexdigest(),
        }
    )
    try:
        derived = p.Derived(
            schema_version=1,
            artifact_id=artifact_id,
            origin="context",
            target_revision=target.revision_id,
            support_blocks=support_ids,
            text=parsed["context"],
        )
    except ValueError:
        return ContextValidationOutcome("rejected", None, "binding")
    try:
        enriched = registry.bind_derived(derived)
    except p.ProvenanceError:
        return ContextValidationOutcome("rejected", None, "binding")
    try:
        allowed = p.reader_allows(enriched, grants, restrictions)
    except p.ProvenanceError:
        return ContextValidationOutcome("rejected", None, "scope")
    if not allowed:
        return ContextValidationOutcome("rejected", None, "scope")
    if protected_fact_violation(target.text, parsed["context"]) is not None:
        return ContextValidationOutcome("rejected", None, "facts")
    accepted = AcceptedContext(
        generation_fingerprint=reconstructed.generation_fingerprint,
        original_view_fingerprint=view_fingerprint,
        request_id=expected.request_id,
        model=expected.model,
        target_chunk_id=target.chunk_id,
        context=parsed["context"],
        support_block_ids=support_ids,
        enriched_scope=enriched,
    )
    return ContextValidationOutcome("accepted", accepted, None)
