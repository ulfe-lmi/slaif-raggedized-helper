"""Bounded trusted local command input for the first whole-parent command.

The 010 contextualize command input slice (ARCHITECTURE 8.2-8.4, 20.2,
21.1): the shipped named-file reader, the strict versioned declaration
discipline of the named evaluate owners, the shipped v2 whole-parent
plan and JobSpec admission and the existing provenance record admission
are composed into one bounded trusted local declaration and exact plan
loading for the first whole-parent contextualize command.  This slice
is independent of the installed command wiring: no CLI, no route, no
store, no journal, no transport, no generator and no policy writer is
opened here, and the declaration is trusted operator input that confers
no service authority or source rights on its own.

Declaration.  ``load_command_input`` reads one explicitly selected
trusted declaration with the shipped named-file reader
(``private_evaluate_input_file.read``) under the caller's one original
exact finite float monotonic end, and admits a bounded versioned strict
JSON shape: the exact top-level field set, the exact int schema 1, the
actual next command inputs only - the gateway/direct mode and the
config path, the pinned original, bundle, output and journal
locations, the actual stored bundle identity (the bare container
selector that the verified bundle loader consumes), the plan's
parent-view fingerprint, the target identity, the one prepared plan
file, the supplied typed grants and restrictions (the existing
provenance admission with its current semantics), the current
policy/runtime declarations and the explicit zero-or-one adapter
allowance plus the one-to-sixteen transport allowance - and nothing
else.
Duplicate decoded keys, malformed fields, a prefixed parent-view
identifier substituted for the bare stored bundle identity,
nonstandard constants, float tokens, invalid declared paths (the
existing bounded absolute reference grammar) and invalid declared
budgets refuse, all before the plan read.  The existing
reader and provenance admission retain their current semantics
unchanged.

Plan.  The same caller end reads the declaration's one prepared plan
file once through the same named-file reader.  The shipped v2
whole-parent plan and JobSpec admission (``jobs.make_spec``) admits
the exact plan bytes, and the initial whole-parent entry then requires
the actual caller's expected job identity, the plan's one exact target
(matching the declared target identity), the prepare purpose and the
matching declared current policy and runtime (the declared
parent-view fingerprint is the plan's parent view; the stored bundle
identity is the separate container namespace, not the plan view).  A wrong job, a wrong target, a
non-prepare purpose, a mismatched scope declaration, a mismatched
current declaration, a multi-target plan or a v3 plan refuses at this
entry.  The real bundle and the owning worker later authenticate the
actual source, scope and exact constructed request before any journal
or model activity.

Boundaries.  The returned ``CommandInput`` is one closed immutable
typed record holding the pre-admitted command inputs with the original
absolute end still binding the scope, and the actual admitted raw plan
bytes preserved for the owning worker.  The identical original end is
observed after every actual phase and before the usable return; there
is no implicit deadline reset or startup.  Every ordinary refusal,
including an invalid or late end, normalizes to the one fixed
content-free ``CommandInputError`` with explicit cause and context
suppression: no raw payload, key, path, hash, identifier or traceback
context escapes and no partial result is returned.  The actual first
non-ordinary interruption (the ``BaseException`` subclasses, including
the test sentinels) keeps its identity unchanged, preserving the
reader's established boundaries, and the failure paths release the
loader-owned transient inputs from the retained frames.
Section entry.  ``load_section_command_input`` is the separate explicit
section command input admission alongside the established whole-parent
entry: the same bounded named-file reader under the caller's one
original exact finite float monotonic end, a bounded versioned strict
JSON schema 2 declaration that carries the exact construction
``section_plus_references`` and the plan's section-view fingerprint
(the distinct prefixed section-view namespace; the bare stored bundle
selector stays the separate container namespace), the shipped v3
section plan and JobSpec admission (``jobs.make_section_spec``), and
the initial section entry checks: the actual caller's expected job
identity, the plan's one exact target (matching the declared target
identity), the prepare purpose and the matching declared current
policy and runtime.  The two entries admit their own strict wire
versions with no fallback across construction versions: a schema 1
declaration or a v2 plan refuses at the section entry, and a schema 2
declaration or a v3 plan refuses at the whole-parent entry; no parent
view field is used for section identity.  The two entries share the
strict declaration admission, the nominal field admission, the
entry checks and the original-end read lifecycle through
entry-selected exact validators, spec parsers, plan parsers and
result records, with no request-driven fallback.  The v3 grammar and
JobSpec bind the revision, extraction and explicit section mode into
the job identity.  The returned ``SectionCommandInput`` is one closed
immutable typed record holding the exact admitted raw v3 plan bytes,
the exact job and the original end, suitable for consumption by the
separate v3 builder or command; actual reconstruction and current
ownership remain the verified bundle and owning worker's
responsibility.
"""

import json
import math
import re
import time
from dataclasses import dataclass

from . import jobs
from . import private_evaluate_input_file as input_file
from . import provenance_records as p
from .private_policy_capture import _root_path_ok
from .qualification.parity_io import _depth_check

__all__ = (
    "CommandInput",
    "CommandInputError",
    "SectionCommandInput",
    "load_command_input",
    "load_section_command_input",
)

_MESSAGE = "contextualize command input refused"

_SCHEMA = 1
_SECTION_SCHEMA = 2
_MODES = frozenset(("gateway", "direct"))
_SECTION_CONSTRUCTION = "section_plus_references"
_SECTION_TOP_KEYS = frozenset((
    "schema", "mode", "construction", "config", "paths", "bundle",
    "section_view_fingerprint", "target", "grants", "restrictions",
    "policy", "runtime", "adapter_allowance", "transport_allowance",
))
#: The actual stored bundle identity: the bare 64-character lowercase
#: hex container selector, exactly as the verified bundle loader and
#: the derived container store admit it.  A prefixed parent-view
#: identifier is a different namespace and does not identify the
#: container.
_BUNDLE_ID = re.compile(r"[0-9a-f]{64}\Z")
_PATH_KEYS = frozenset(("original", "bundle", "output", "journal", "plan"))
#: The fixed v1 bounded transport allowance for the first
#: whole-parent command (declared operator budget, not runtime
#: authority): one to sixteen, because the selected client requires
#: max_dispatches > 0; the adapter allowance stays independently
#: zero-or-one for no-call inspect/reuse.
_MAX_TRANSPORT_ALLOWANCE = 16
_MIN_TRANSPORT_ALLOWANCE = 1
_MAX_RAW = 65536
_MAX_INT_DIGITS = 16
#: The caller's one original monotonic end must keep positive remaining
#: time at most 30 seconds, exactly as the named reader admits.
_MAX_REMAINING = 30.0

_TOP_KEYS = frozenset((
    "schema", "mode", "config", "paths", "bundle",
    "parent_view_fingerprint", "target", "grants", "restrictions",
    "policy", "runtime", "adapter_allowance", "transport_allowance",
))


class CommandInputError(ValueError):
    """Content-free refusal of the whole-parent command input loading."""

    __slots__ = ()

    def __init__(self):
        super().__init__(_MESSAGE)


@dataclass(frozen=True, repr=False, slots=True)
class _CommandDeclaration:
    """One admitted minimal strict contextualize declaration (private)."""

    mode: str
    config: str
    original: str
    bundle: str
    output: str
    journal: str
    plan_path: str
    bundle_id: str
    parent_view_fingerprint: str
    target_identity: str
    grants: "p.Grants"
    restrictions: "p.Restrictions | None"
    policy: str
    runtime: "str | None"
    adapter_allowance: int
    transport_allowance: int


@dataclass(frozen=True, repr=False, slots=True)
class _SectionCommandDeclaration:
    """One admitted schema 2 explicit section declaration (private)."""

    mode: str
    config: str
    original: str
    bundle: str
    output: str
    journal: str
    plan_path: str
    bundle_id: str
    section_view_fingerprint: str
    target_identity: str
    grants: "p.Grants"
    restrictions: "p.Restrictions | None"
    policy: str
    runtime: "str | None"
    adapter_allowance: int
    transport_allowance: int


@dataclass(frozen=True, repr=False, slots=True)
class CommandInput:
    """One closed immutable typed pre-admitted whole-parent command input.

    ``repr=False`` keeps every path, digest and identifier out of the
    record repr, and slots close the record's own field inventory.
    ``mode``, ``config`` and the four pinned locations are bounded
    references without a verified file or ownership claim;
    ``bundle_id`` is the actual stored bundle identity, the bare
    64-character lowercase hex container selector that the verified
    bundle loader consumes, and ``parent_view_fingerprint`` is the
    plan's parent view fingerprint, the separate prefixed namespace
    matched against the admitted plan; ``target_identity`` is the
    one exact target chunk identity, matched against the plan;
    ``grants`` and ``restrictions`` are the
    exact existing nominal provenance records; ``policy`` and
    ``runtime`` are the declared current declarations, matched against
    the bound plan; ``adapter_allowance`` is the explicit zero-or-one
    adapter allowance and ``transport_allowance`` the one-to-sixteen
    transport allowance.  ``plan_bytes`` is the actual admitted raw plan bytes
    preserved for the owning worker, ``job_id`` the admitted job
    identity, and ``end`` the original absolute monotonic end that
    still binds the scope.  No service authority or source rights are
    conferred by this record.
    """

    mode: str
    config: str
    original: str
    bundle: str
    output: str
    journal: str
    plan_path: str
    bundle_id: str
    parent_view_fingerprint: str
    target_identity: str
    grants: "p.Grants"
    restrictions: "p.Restrictions | None"
    policy: str
    runtime: "str | None"
    adapter_allowance: int
    transport_allowance: int
    plan_bytes: bytes
    job_id: str
    end: float


@dataclass(frozen=True, repr=False, slots=True)
class SectionCommandInput:
    """One closed immutable typed pre-admitted section command input.

    The schema 2 section counterpart of ``CommandInput``: the same
    bounded references without a verified file or ownership claim,
    where ``bundle_id`` is the actual stored bundle identity, the bare
    64-character lowercase hex container selector, kept separate from
    the prefixed ``section_view_fingerprint`` that the v3 section plan
    binds as its declared section view; ``target_identity`` is the one
    exact target chunk identity matched against the plan; ``grants``
    and ``restrictions`` are the exact existing nominal provenance
    records; ``policy`` and ``runtime`` are the declared current
    declarations, matched against the bound plan; ``adapter_allowance``
    is the explicit zero-or-one adapter allowance and
    ``transport_allowance`` the one-to-sixteen transport allowance.
    ``plan_bytes`` is the actual admitted raw v3 plan bytes preserved
    for the separate v3 builder or command, ``job_id`` the admitted
    job identity, and ``end`` the original absolute monotonic end that
    still binds the scope.  No service authority or source rights are
    conferred by this record.
    """

    mode: str
    config: str
    original: str
    bundle: str
    output: str
    journal: str
    plan_path: str
    bundle_id: str
    section_view_fingerprint: str
    target_identity: str
    grants: "p.Grants"
    restrictions: "p.Restrictions | None"
    policy: str
    runtime: "str | None"
    adapter_allowance: int
    transport_allowance: int
    plan_bytes: bytes
    job_id: str
    end: float


def _int_token(token):
    """Bound the exact integer token before conversion."""
    digits = token[1:] if token[:1] == "-" else token
    if len(digits) > _MAX_INT_DIGITS:
        raise ValueError
    return int(token)


def _float_token(token):
    """No float token belongs to the declared subset."""
    raise ValueError


def _constant_token(name):
    """No nonstandard constant belongs to the declared subset."""
    raise ValueError


def _object_pairs(pairs):
    """Build a JSON object while refusing duplicate decoded keys."""
    seen = set()
    result = {}
    for key, value in pairs:
        if key in seen:
            raise ValueError
        seen.add(key)
        result[key] = value
    return result


def _digest(value):
    return type(value) is str and jobs._DIGEST.fullmatch(value) is not None


def _admit_grants(value):
    """The existing provenance admission for the supplied grants."""
    if type(value) is not dict:
        raise ValueError
    try:
        return p.admit_record("Grants", value)
    except p.ProvenanceError:
        raise ValueError from None


def _admit_restrictions(value):
    """The existing provenance admission for the supplied restrictions."""
    if value is None:
        return None
    if type(value) is not dict:
        raise ValueError
    try:
        return p.admit_record("Restrictions", value)
    except p.ProvenanceError:
        raise ValueError from None


def _validate_declared_common(root, view_key):
    """Shared nominal field admission over the exact admitted declaration.

    The entry-selected exact key set, schema and (for the section
    entry) construction are applied by the entry validators; the
    shared admission is the gateway/direct mode and config path, the
    pinned original/bundle/output/journal locations, the actual
    stored bundle identity (the bare container selector), the entry
    view fingerprint (the declared view for the admitted plan), the
    target identity, the supplied typed grants and restrictions, the
    current policy/runtime declarations and the explicit zero-or-one
    adapter allowance plus the one-to-sixteen transport allowance.
    """
    mode = root["mode"]
    if type(mode) is not str or mode not in _MODES:
        raise ValueError
    if not _root_path_ok(root["config"]):
        raise ValueError
    paths = root["paths"]
    if type(paths) is not dict or frozenset(paths) != _PATH_KEYS:
        raise ValueError
    for key in _PATH_KEYS:
        if not _root_path_ok(paths[key]):
            raise ValueError
    if type(root["bundle"]) is not str or _BUNDLE_ID.fullmatch(root["bundle"]) is None:
        raise ValueError
    for key in (view_key, "target", "policy"):
        if not _digest(root[key]):
            raise ValueError
    runtime = root["runtime"]
    if runtime is not None and not _digest(runtime):
        raise ValueError
    grants = _admit_grants(root["grants"])
    restrictions = _admit_restrictions(root["restrictions"])
    adapter_allowance = root["adapter_allowance"]
    if type(adapter_allowance) is not int or adapter_allowance not in (0, 1):
        raise ValueError
    transport_allowance = root["transport_allowance"]
    if (
        type(transport_allowance) is not int
        or not _MIN_TRANSPORT_ALLOWANCE
        <= transport_allowance
        <= _MAX_TRANSPORT_ALLOWANCE
    ):
        raise ValueError
    return (
        mode,
        root["config"],
        paths["original"],
        paths["bundle"],
        paths["output"],
        paths["journal"],
        paths["plan"],
        root["bundle"],
        root[view_key],
        root["target"],
        grants,
        restrictions,
        root["policy"],
        runtime,
        adapter_allowance,
        transport_allowance,
    )


def _validate_declaration(root):
    """Apply the exact minimal strict contextualize declaration schema.

    Only the actual next command inputs: the gateway/direct mode and
    config path, the pinned original/bundle/output/journal locations,
    the actual stored bundle identity (the bare container selector),
    the plan's parent-view fingerprint, the target identity, the one
    prepared plan file, the supplied typed grants and restrictions,
    the current policy/runtime declarations and the explicit
    zero-or-one adapter allowance plus the one-to-sixteen transport
    allowance.
    """
    if type(root) is not dict or frozenset(root) != _TOP_KEYS:
        raise ValueError
    if type(root["schema"]) is not int or root["schema"] != _SCHEMA:
        raise ValueError
    return _CommandDeclaration(
        *_validate_declared_common(root, "parent_view_fingerprint")
    )


def _validate_section_declaration(root):
    """Apply the exact schema 2 explicit section declaration schema.

    The exact schema 2 and the exact construction
    ``section_plus_references`` select the explicit section
    construction; a schema 1 declaration, any other construction, an
    extra or missing key, or a parent view field in place of the
    section view all refuse.  The shared nominal field admission then
    applies over the identical declared fields with the entry view
    key ``section_view_fingerprint`` (the prefixed section-view
    namespace, never a parent view field).
    """
    if type(root) is not dict or frozenset(root) != _SECTION_TOP_KEYS:
        raise ValueError
    if type(root["schema"]) is not int or root["schema"] != _SECTION_SCHEMA:
        raise ValueError
    if root["construction"] != _SECTION_CONSTRUCTION:
        raise ValueError
    return _SectionCommandDeclaration(
        *_validate_declared_common(root, "section_view_fingerprint")
    )


def _admit_declared_bytes(raw, validate_declaration):
    """Pure strict admission of the exact declaration bytes.

    The bounded byte envelope, the strict UTF-8 decode, the existing
    quote-aware depth check, the strict JSON decoder with the exact
    pre-conversion bounded hooks (duplicate-decoded-key rejection,
    bounded integer tokens, no float tokens, no nonstandard constants)
    and the entry-selected exact declaration schema all hold inside
    the one fixed refusal boundary; ``BaseException`` subclasses
    propagate unchanged.  The entry points select the exact validator
    by parameter; there is no request-driven fallback between
    construction versions.
    """
    declaration = None
    try:
        if type(raw) is not bytes or not 1 <= len(raw) <= _MAX_RAW:
            raise ValueError
        text = raw.decode("utf-8")
        _depth_check(text)
        root = json.loads(
            text,
            object_pairs_hook=_object_pairs,
            parse_int=_int_token,
            parse_float=_float_token,
            parse_constant=_constant_token,
        )
        declaration = validate_declaration(root)
        return declaration
    except Exception:
        declaration = None
        raise CommandInputError() from None


def _check_end(end):
    """One cooperative observation of the original monotonic end.

    The caller's one exact finite float original monotonic end must
    keep positive remaining time at most 30 seconds; invalid and late
    values refuse with the one fixed ordinary refusal and no parser
    cause.  The end is never extended or reset.
    """
    if type(end) is not float or not math.isfinite(end):
        raise CommandInputError() from None
    remaining = end - time.monotonic()
    if not 0.0 < remaining <= _MAX_REMAINING:
        raise CommandInputError() from None


def _admit_plan_entry(
    spec,
    plan_raw,
    expected_job_id,
    *,
    view_ref,
    target_identity,
    policy,
    runtime,
    plan_parse,
):
    """The shared initial entry checks over the admitted plan.

    The actual caller's expected job identity, the plan's one exact
    target matching the declared target identity, the prepare
    purpose, the declared view fingerprint matching the plan's
    declared view (for the whole-parent entry the plan's parent
    view; for the section entry the distinct prefixed section view -
    the stored bundle identity stays the separate container
    namespace and is not checked against the plan here), and the
    matching declared current policy and runtime.  The entry point
    selects the exact shipped plan re-admission (the v2 whole-parent
    or the v3 section grammar); a wrong job, target, purpose or scope
    declaration refuses; the real bundle and the owning worker later
    authenticate the actual source, scope and exact constructed
    request before any journal or model activity.
    """
    if spec.purpose != "prepare":
        raise CommandInputError() from None
    if spec.job_id != expected_job_id:
        raise CommandInputError() from None
    # The shipped plan admission returns the exact validated plan
    # object for the target and view fields (the entry's spec parser
    # already ran it over the same bytes; this is the same pure
    # admission).
    try:
        plan = plan_parse(plan_raw)
    except Exception:
        raise CommandInputError() from None
    targets = plan["targets"]
    if len(targets) != 1:
        raise CommandInputError() from None
    if targets[0]["chunk_id"] != target_identity:
        raise CommandInputError() from None
    if spec.inputs[0].ref != view_ref:
        raise CommandInputError() from None
    if spec.configuration.policy != policy:
        raise CommandInputError() from None
    if spec.configuration.runtime != runtime:
        raise CommandInputError() from None
    return plan


def _command_input_result(declaration, plan_raw, spec, end):
    """The closed immutable whole-parent result record."""
    return CommandInput(
        declaration.mode,
        declaration.config,
        declaration.original,
        declaration.bundle,
        declaration.output,
        declaration.journal,
        declaration.plan_path,
        declaration.bundle_id,
        declaration.parent_view_fingerprint,
        declaration.target_identity,
        declaration.grants,
        declaration.restrictions,
        declaration.policy,
        declaration.runtime,
        declaration.adapter_allowance,
        declaration.transport_allowance,
        plan_raw,
        spec.job_id,
        end,
    )


def _section_command_input_result(declaration, plan_raw, spec, end):
    """The closed immutable section result record."""
    return SectionCommandInput(
        declaration.mode,
        declaration.config,
        declaration.original,
        declaration.bundle,
        declaration.output,
        declaration.journal,
        declaration.plan_path,
        declaration.bundle_id,
        declaration.section_view_fingerprint,
        declaration.target_identity,
        declaration.grants,
        declaration.restrictions,
        declaration.policy,
        declaration.runtime,
        declaration.adapter_allowance,
        declaration.transport_allowance,
        plan_raw,
        spec.job_id,
        end,
    )


def _load_command_input_common(
    declaration_path,
    expected_job_id,
    end,
    *,
    validate_declaration,
    spec_parse,
    plan_parse,
    view_field,
    build_result,
):
    """The shared bounded trusted command input loading lifecycle.

    The operator-selected declaration path, the actual caller's
    expected job identity and the one original exact finite float
    monotonic end are validated before any file work.  The genuine
    bounded named-file reader acquires the declaration and, once and
    only on the successful path, the declaration's one prepared plan
    file under the identical original end; the strict declaration
    admission happens exactly once and supplies the plan path, the
    entry-selected shipped plan and JobSpec admission admits the
    exact plan bytes, and the initial entry checks match the expected
    job, the one exact target, the prepare purpose, the declared view
    and the declared current declarations.  The entry-selected exact
    validator, spec parser, plan parser, view field and result record
    are fixed by the entry point; there is no request-driven fallback
    between construction versions.  The identical original end is
    observed after every actual phase and before the usable return,
    with no implicit deadline reset or startup.  No store, journal,
    transport, generator or policy writer is opened here.  Every
    ordinary refusal normalizes to the one fixed content-free
    refusal with explicit cause and context suppression; the actual
    first non-ordinary interruption keeps its identity unchanged; the
    failure paths release the loader-owned transient inputs from the
    retained frames.
    """
    if type(declaration_path) is not str:
        raise CommandInputError() from None
    if not _digest(expected_job_id):
        raise CommandInputError() from None
    declaration_raw = None
    declaration = None
    plan_raw = None
    spec = None
    result = None
    try:
        # The first actual clock observation runs inside the fixed
        # named refusal boundary, before any file work.
        _check_end(end)
        # Phase 1: the genuine bounded declaration read under the
        # identical original end; the same end is observed after the
        # actual bounded and release-complete read, before the actual
        # declaration parser work.
        try:
            declaration_raw = input_file.read("declaration", declaration_path, end)
        except Exception:
            raise CommandInputError() from None
        _check_end(end)
        declaration = _admit_declared_bytes(declaration_raw, validate_declaration)
        # The identical original end is observed after the actual
        # declaration parse, before the plan reader invocation, so an
        # invalid declaration leaves zero plan file observations.
        _check_end(end)
        # Phase 2: the genuine bounded plan read (the declaration's one
        # prepared plan file), exactly once on the successful path.
        try:
            plan_raw = input_file.read("plan", declaration.plan_path, end)
        except Exception:
            raise CommandInputError() from None
        _check_end(end)
        # Phase 3: the entry-selected shipped plan and JobSpec
        # admission, and the initial entry checks.
        try:
            spec = spec_parse(plan_raw)
        except jobs.JobError:
            raise CommandInputError() from None
        _check_end(end)
        _admit_plan_entry(
            spec,
            plan_raw,
            expected_job_id,
            view_ref=getattr(declaration, view_field),
            target_identity=declaration.target_identity,
            policy=declaration.policy,
            runtime=declaration.runtime,
            plan_parse=plan_parse,
        )
        result = build_result(declaration, plan_raw, spec, end)
        _check_end(end)
        return result
    except BaseException:
        # Release the loader-owned transient inputs from this retained
        # frame before propagation (ordinary and actual interruption
        # arms alike).
        declaration_raw = None
        declaration = None
        plan_raw = None
        spec = None
        result = None
        raise


def load_command_input(declaration_path, expected_job_id, end):
    """Load the bounded trusted whole-parent command input.

    The operator-selected declaration path, the actual caller's
    expected job identity and the one original exact finite float
    monotonic end are validated before any file work.  The genuine
    bounded named-file reader acquires the declaration and, once and
    only on the successful path, the declaration's one prepared plan
    file under the identical original end; the strict declaration
    admission happens exactly once and supplies the plan path, the
    shipped v2 whole-parent plan and JobSpec admission admits the
    exact plan bytes, and the initial whole-parent entry checks match
    the expected job, the one exact target, the prepare purpose and
    the declared current declarations.  The identical original end is
    observed after every actual phase and before the usable return,
    with no implicit deadline reset or startup.  No store, journal,
    transport, generator or policy writer is opened here.  Every
    ordinary refusal normalizes to the one fixed content-free
    refusal with explicit cause and context suppression; the actual
    first non-ordinary interruption keeps its identity unchanged; the
    failure paths release the loader-owned transient inputs from the
    retained frames.
    """

    return _load_command_input_common(
        declaration_path,
        expected_job_id,
        end,
        validate_declaration=_validate_declaration,
        spec_parse=jobs.make_spec,
        plan_parse=jobs._plan,
        view_field="parent_view_fingerprint",
        build_result=_command_input_result,
    )


def load_section_command_input(declaration_path, expected_job_id, end):
    """Load the bounded trusted explicit section command input.

    The operator-selected schema 2 section declaration path, the
    actual caller's expected job identity and the one original exact
    finite float monotonic end are validated before any file work.
    The genuine bounded named-file reader acquires the declaration
    and, once and only on the successful path, the declaration's one
    prepared plan file under the identical original end; the strict
    schema 2 section declaration admission happens exactly once and
    supplies the plan path, the shipped v3 section plan and JobSpec
    admission admits the exact plan bytes, and the initial section
    entry checks match the expected job, the one exact target, the
    prepare purpose and the declared current declarations.  A schema
    1 declaration, any other construction or a v2 plan refuses here
    with no fallback across construction versions.  The identical
    original end is observed after every actual phase and before the
    usable return, with no implicit deadline reset or startup.  No
    store, journal, transport, generator or policy writer is opened
    here.  Every ordinary refusal normalizes to the one fixed
    content-free refusal with explicit cause and context suppression;
    the actual first non-ordinary interruption keeps its identity
    unchanged; the failure paths release the loader-owned transient
    inputs from the retained frames.
    """

    return _load_command_input_common(
        declaration_path,
        expected_job_id,
        end,
        validate_declaration=_validate_section_declaration,
        spec_parse=jobs.make_section_spec,
        plan_parse=jobs._section_plan,
        view_field="section_view_fingerprint",
        build_result=_section_command_input_result,
    )
