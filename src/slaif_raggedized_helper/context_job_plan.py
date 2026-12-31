"""Pure whole-parent request to annotation job-plan translation (010).

The smallest pure translation from the trusted builder-produced
:class:`.context_generation.ParentAnnotationRequest` and its exact
provenance chunk to one usable one-target ``annotation-job-plan-v2``
plan (ARCHITECTURE 8.2, 8.3):

- the v2 data plan stores the admitted tagged instruction digest; the
  derived V1 generation payload binds it in the exact bare form the real
  corrected builder uses, so the nominal parser's derived per-target
  generation digest is the builder's actual value;
- the original fragments are retained in actual order with stable block
  IDs, code-point offsets and exact copied-text digests; a compatible
  repeated block is valid and separators remain represented by the
  canonical target chunk identity;
- the exact serialized parent prefix (the bounded canonical parent
  serialization at its actual byte boundary) and the exact target
  serialization and the parent/target revision binding are checked
  before any plan is emitted;
- the actual model, adapter and model revision, instruction digest,
  finite sampling and output cap are copied from the built request, and
  the explicit trusted template, scoped policy and optional declared
  runtime dependency are explicit caller inputs.  A declared runtime
  dependency is never relabelled as an observation;
- the canonical whole-parent annotation request configuration is
  proven: the builder-derived request ID against the matched
  generation, the JSON-object output shape and no image/schema/cache
  additions (the actual images, json_schema and prompt_cache_key
  fields remain None); the parent size precondition (positive
  configured bytes within the existing per-item bound, exactly the
  nominal first text item's UTF-8 count, and the block tuple length
  within the existing registry cap) closes before the serialization
  reconciliation;
- one target and the first prepare use are favored; an unsupported
  shape within the existing bounds, a mismatching target or template, a
  changed request item or an internally inconsistent dispatch request
  gives one input-free refusal.

:func:`build_job_plan` is the single public plan translation: it returns
the nominal admitted v2 result only after comparing its calculated
generation to the actual exact builder identity, before any job is
opened.

:func:`build_section_job_plan` is the section counterpart on the distinct
durable wire version (v3): it carries the explicit section mode, the
exact stable section-view identity and the original revision/extraction
binding, and it re-derives the exact admitted section serialization from
the view's own records through the shipped serializer (no copied format
code) before any plan is emitted, returning the nominal admitted v3
result only after comparing its calculated generation to the actual
exact section builder identity.  The byte construction stays internal.
This module performs no I/O, makes no adapter call and opens no job.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass

from . import context_navigation as nav
from . import jobs
from . import provenance_records as p
from .context_generation import (
    SECTION_MODE,
    ParentAnnotationRequest,
    SectionAnnotationRequest,
    annotation_reasoning_effort,
    bounded_parent_serialization,
    bounded_section_serialization,
    section_view_fingerprint,
    target_serialization,
)
from .schema import (
    Capability,
    MAX_INPUT_CHARS,
    GeneratorPurpose,
    GeneratorRequest,
    ModelIdentity,
    TextItem,
)

#: Plan purposes admitted by the nominal job parser.
PURPOSES = ("prepare", "evaluate")

#: The registry per-revision/extraction block cap (existing bound).
MAX_PARENT_BLOCKS = 4096

_DIGEST = re.compile(r"sha256:[0-9a-f]{64}\Z")


class JobPlanError(ValueError):
    """Fixed input-free refusal at the annotation job-plan boundary."""


@dataclass(frozen=True, slots=True)
class JobPlan:
    """The admitted one-target plan bytes bound to their exact identities."""

    plan_bytes: bytes
    job_id: str
    generation_fingerprint: str


def _canonical(value: object) -> bytes:
    """The exact canonical plan serialization the nominal job parser reads."""
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).encode("utf-8")


def _text_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _digest(value: object) -> bool:
    return type(value) is str and bool(_DIGEST.fullmatch(value))


def _refuse() -> JobPlanError:
    return JobPlanError("annotation job plan refused")


def build_job_plan(
    request: ParentAnnotationRequest,
    chunk: p.Chunk,
    *,
    template_id: str,
    policy: str,
    runtime: str | None = None,
    purpose: str = "prepare",
) -> JobPlan:
    """Translate one built whole-parent request and its exact target chunk.

    ``template_id``, ``policy`` and the optional declared ``runtime``
    dependency are explicit trusted caller inputs; ``purpose`` favors the
    first prepare use.  Returns the nominal admitted v2 one-target plan
    with the job identity the parser derives from it, only after
    comparing its calculated generation with the actual exact builder
    generation fingerprint; a mismatch or unsupported input yields a
    fixed input-free refusal and no usable plan.
    """
    try:
        plan = _plan_from_request(request, chunk, template_id, policy, runtime, purpose)
        plan_bytes = _canonical(plan)
        spec = jobs.make_spec(plan_bytes)
        (generation_fingerprint,) = jobs.plan_generation_fingerprints(plan)
    except JobPlanError:
        raise
    except Exception:
        raise JobPlanError("annotation job plan refused") from None
    # The actual builder generation fingerprint is the parity oracle.
    if generation_fingerprint != request.generation_fingerprint:
        raise _refuse()
    return JobPlan(plan_bytes, spec.job_id, generation_fingerprint)


def build_section_job_plan(
    request: SectionAnnotationRequest,
    chunk: p.Chunk,
    *,
    template_id: str,
    policy: str,
    runtime: str | None = None,
    purpose: str = "prepare",
) -> JobPlan:
    """Translate one built section request and its exact target chunk.

    ``template_id``, ``policy`` and the optional declared ``runtime``
    dependency are explicit trusted caller inputs; ``purpose`` favors the
    first prepare use.  Returns the nominal admitted v3 one-target plan
    with the job identity the parser derives from it, only after
    comparing its calculated generation with the actual exact section
    builder generation fingerprint; a mismatch or unsupported input
    yields a fixed input-free refusal and no usable plan.
    """
    try:
        plan = _section_plan_from_request(
            request, chunk, template_id, policy, runtime, purpose
        )
        plan_bytes = _canonical(plan)
        spec = jobs.make_section_spec(plan_bytes)
        (generation_fingerprint,) = jobs.section_plan_generation_fingerprints(plan)
    except JobPlanError:
        raise
    except Exception:
        raise JobPlanError("annotation job plan refused") from None
    # The actual section builder generation fingerprint is the parity oracle.
    if generation_fingerprint != request.generation_fingerprint:
        raise _refuse()
    return JobPlan(plan_bytes, spec.job_id, generation_fingerprint)


def _plan_from_request(
    request: object, chunk: object, template_id: object, policy: object,
    runtime: object, purpose: object,
) -> dict:
    if (
        type(request) is not ParentAnnotationRequest
        or type(chunk) is not p.Chunk
        or type(template_id) is not str
        or not 1 <= len(template_id) <= jobs.MAX_IDENTITY
        or not _digest(policy)
        or (runtime is not None and not _digest(runtime))
        or type(purpose) is not str
        or purpose not in PURPOSES
    ):
        raise _refuse()
    parent = request.parent
    generator = request.request
    # Parent/target revision binding and the request shape.
    if (
        parent.revision_id != chunk.revision_id
        or parent.extraction_id != chunk.extraction_id
        or type(generator) is not GeneratorRequest
        or generator.purpose is not GeneratorPurpose.ANNOTATION
        or type(generator.items) is not list
        or len(generator.items) != 2
        or not all(type(item) is TextItem for item in generator.items)
    ):
        raise _refuse()
    # The canonical whole-parent annotation request configuration: the
    # builder-derived request ID proven against the matched generation,
    # the JSON-object output shape, and no image/schema/cache additions
    # (the actual images, json_schema and prompt_cache_key fields stay
    # None, as on the exact whole-parent builder).
    if (
        generator.response_format != "json_object"
        or generator.required_capabilities != frozenset({Capability.JSON_MODE})
        or generator.images is not None
        or generator.json_schema is not None
        or generator.prompt_cache_key is not None
        or generator.request_id
        != "ctx-" + request.generation_fingerprint.removeprefix("sha256:")[:32]
    ):
        raise _refuse()
    # Parent size precondition before the serialization reconciliation:
    # positive configured bytes within the existing per-item bound and
    # exactly the nominal first text item's UTF-8 count; the block tuple
    # length is bounded by the existing registry cap before pure
    # recomputation.
    if (
        type(parent.serialization_bytes) is not int
        or not 1 <= parent.serialization_bytes <= MAX_INPUT_CHARS
        or type(parent.blocks) is not tuple
        or not 1 <= len(parent.blocks) <= MAX_PARENT_BLOCKS
        or parent.serialization_bytes != len(generator.items[0].text.encode("utf-8"))
    ):
        raise _refuse()
    # Exact serialized items: the bounded canonical parent serialization
    # at the view's actual byte boundary, and the exact target
    # serialization.
    try:
        expected_parent, parent_bytes = bounded_parent_serialization(
            parent.revision_id, parent.extraction_id, parent.blocks, parent.serialization_bytes
        )
    except Exception:
        raise _refuse()
    if (
        parent_bytes != parent.serialization_bytes
        or parent.serialization != expected_parent
        or generator.items[0].text != expected_parent
        or generator.items[1].text != target_serialization(chunk)
    ):
        raise _refuse()
    model = generator.model
    if type(model) is not ModelIdentity or Capability.JSON_MODE not in model.declared_capabilities:
        raise _refuse()
    try:
        expected_effort = annotation_reasoning_effort(
            template_id, generator.instructions, model.adapter, whole_parent=True
        )
    except ValueError:
        raise _refuse() from None
    if generator.reasoning_effort != expected_effort or (
        expected_effort is not None and not generator.permits_reasoning_none()
    ):
        raise _refuse()
    if (
        not _digest(chunk.chunk_id)
        or chunk.text_sha256 != _text_sha256(chunk.text)
        or generator.instructions is None
        or not 1 <= len(generator.instructions)
        or generator.temperature is None
    ):
        raise _refuse()
    # Original fragments in actual order with stable block IDs, code-point
    # offsets and exact copied-text digests.  A repeated block is valid;
    # separators stay bound through the canonical target chunk identity.
    fragments = []
    for fragment in chunk.fragments:
        if isinstance(fragment, p.Separator):
            continue
        if not (
            isinstance(fragment, p.SourceFragment)
            and 1 <= len(fragment.block_id) <= jobs.MAX_IDENTITY
            and 0 <= fragment.start < fragment.end <= jobs.MAX_FRAGMENT_END
        ):
            raise _refuse()
        fragments.append(
            {
                "block_id": fragment.block_id,
                "start": fragment.start,
                "end": fragment.end,
                "text_sha256": _text_sha256(fragment.copied_text),
            }
        )
    if not 1 <= len(fragments) <= jobs.MAX_FRAGMENTS:
        raise _refuse()
    return {
        "format": jobs.PLAN_FORMAT,
        "purpose": purpose,
        "parent_view_fingerprint": parent.fingerprint,
        "targets": [
            {
                "chunk_id": chunk.chunk_id,
                "target_text_sha256": _text_sha256(chunk.text),
                "fragments": fragments,
            }
        ],
        "model": model.name,
        "adapter": model.adapter,
        "model_revision": model.revision,
        "template_id": template_id,
        "instruction_sha256": "sha256:" + _text_sha256(generator.instructions),
        "temperature": float(generator.temperature),
        "top_p": None if generator.top_p is None else float(generator.top_p),
        "max_output_tokens": generator.max_output_tokens,
        "policy": policy,
        "runtime": runtime,
    }


def _section_plan_from_request(
    request: object, chunk: object, template_id: object, policy: object,
    runtime: object, purpose: object,
) -> dict:
    if (
        type(request) is not SectionAnnotationRequest
        or type(chunk) is not p.Chunk
        or type(template_id) is not str
        or not 1 <= len(template_id) <= jobs.MAX_IDENTITY
        or not _digest(policy)
        or (runtime is not None and not _digest(runtime))
        or type(purpose) is not str
        or purpose not in PURPOSES
    ):
        raise _refuse()
    section = request.section
    generator = request.request
    # Section/target revision binding and the request shape.
    if (
        section.revision_id != chunk.revision_id
        or section.extraction_id != chunk.extraction_id
        or type(generator) is not GeneratorRequest
        or generator.purpose is not GeneratorPurpose.ANNOTATION
        or type(generator.items) is not list
        or len(generator.items) != 2
        or not all(type(item) is TextItem for item in generator.items)
    ):
        raise _refuse()
    # The canonical section annotation request configuration: the
    # builder-derived request ID proven against the matched generation,
    # the JSON-object output shape, and no image/schema/cache additions
    # (the actual images, json_schema and prompt_cache_key fields stay
    # None, as on the exact section builder).
    if (
        generator.response_format != "json_object"
        or generator.required_capabilities != frozenset({Capability.JSON_MODE})
        or generator.images is not None
        or generator.json_schema is not None
        or generator.prompt_cache_key is not None
        or generator.request_id
        != "ctx-" + request.generation_fingerprint.removeprefix("sha256:")[:32]
    ):
        raise _refuse()
    # Section size precondition before the serialization reconciliation:
    # positive configured bytes within the existing per-item bound and
    # exactly the nominal first text item's UTF-8 count.
    if (
        type(section.serialization_bytes) is not int
        or not 1 <= section.serialization_bytes <= MAX_INPUT_CHARS
        or section.serialization_bytes != len(generator.items[0].text.encode("utf-8"))
    ):
        raise _refuse()
    # Exact serialized items: the admitted section serialization
    # re-derived from the view's own records through the existing bounded
    # serializer at the admitted actual byte size (a changed view record
    # cannot materialize an over-budget prefix before refusal), the view
    # identity proven against the same records, and the exact target
    # serialization.
    try:
        navigation = nav.SectionNavigation(
            revision_id=section.revision_id,
            extraction_id=section.extraction_id,
            scope=section.scope,
            selection=section.selection,
            title=section.title,
            contents=section.contents,
            references=section.references,
            destination_bodies=section.destination_bodies,
            refusals=(),
            work=nav.NavigationWork(0, 0, 0, 0, nav.MAX_REFERENCE_LINKS),
            navigation_fingerprint="sha256:" + "0" * 64,
        )
        expected, expected_bytes = bounded_section_serialization(
            navigation, section.serialization_bytes
        )
        expected_view = section_view_fingerprint(navigation, section.serialization)
    except Exception:
        raise _refuse()
    if (
        expected_bytes != section.serialization_bytes
        or expected != section.serialization
        or expected_view != section.fingerprint
        or generator.items[0].text != expected
        or generator.items[1].text != target_serialization(chunk)
    ):
        raise _refuse()
    model = generator.model
    if type(model) is not ModelIdentity or Capability.JSON_MODE not in model.declared_capabilities:
        raise _refuse()
    try:
        expected_effort = annotation_reasoning_effort(
            template_id, generator.instructions, model.adapter, whole_parent=False
        )
    except ValueError:
        raise _refuse() from None
    if generator.reasoning_effort != expected_effort or (
        expected_effort is not None and not generator.permits_reasoning_none()
    ):
        raise _refuse()
    if (
        not _digest(chunk.chunk_id)
        or chunk.text_sha256 != _text_sha256(chunk.text)
        or generator.instructions is None
        or not 1 <= len(generator.instructions)
        or generator.temperature is None
    ):
        raise _refuse()
    # Original fragments in actual order with stable block IDs, code-point
    # offsets and exact copied-text digests.  A repeated block is valid;
    # separators stay bound through the canonical target chunk identity.
    fragments = []
    for fragment in chunk.fragments:
        if isinstance(fragment, p.Separator):
            continue
        if not (
            isinstance(fragment, p.SourceFragment)
            and 1 <= len(fragment.block_id) <= jobs.MAX_IDENTITY
            and 0 <= fragment.start < fragment.end <= jobs.MAX_FRAGMENT_END
        ):
            raise _refuse()
        fragments.append(
            {
                "block_id": fragment.block_id,
                "start": fragment.start,
                "end": fragment.end,
                "text_sha256": _text_sha256(fragment.copied_text),
            }
        )
    if not 1 <= len(fragments) <= jobs.MAX_FRAGMENTS:
        raise _refuse()
    return {
        "format": jobs.SECTION_PLAN_FORMAT,
        "purpose": purpose,
        "mode": SECTION_MODE,
        "section_view_fingerprint": section.fingerprint,
        "revision_id": section.revision_id,
        "extraction_id": section.extraction_id,
        "targets": [
            {
                "chunk_id": chunk.chunk_id,
                "target_text_sha256": _text_sha256(chunk.text),
                "fragments": fragments,
            }
        ],
        "model": model.name,
        "adapter": model.adapter,
        "model_revision": model.revision,
        "template_id": template_id,
        "instruction_sha256": "sha256:" + _text_sha256(generator.instructions),
        "temperature": float(generator.temperature),
        "top_p": None if generator.top_p is None else float(generator.top_p),
        "max_output_tokens": generator.max_output_tokens,
        "policy": policy,
        "runtime": runtime,
    }
