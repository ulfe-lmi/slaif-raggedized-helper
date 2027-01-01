"""Private bounded serving status projection for the two status endpoints
(objective 014).

One pure private projection of trusted serving-owner observations into
the bounded liveness and readiness results of the future normal serving
entry's two status endpoints. The projection performs no probe, model
call, source read, selection change or listener operation: every input
comes from serving owners in memory, and the outward result is
canonical bounded status only.

Liveness represents the responding process only: the liveness result is
always the canonical alive status and takes no serving input, so it
stays independent of an unready serving profile or configuration.

Readiness succeeds only with a current admitted serving configuration
and all of that serving mode's required observations. The in-memory
snapshot, policy and gateway readiness observations are required for
every serving mode and must belong to the same selected configuration
and epoch; a stale observation (a different epoch) or a mismatched
observation (a different selected configuration identity) keeps the
status unavailable with a fixed word reason. The selected route
identity is the canonical gateway backend fingerprint identity, the
``sha256:`` versioned digest shape produced by the gateway backend
fingerprint owner. The declared code, model and runtime scopes follow
the field bounds of the existing typed qualification record, so a
versioned runtime fingerprint and a bounded model revision are scope
values.

An answer-serving readiness claim additionally requires the exact
trusted qualification evidence for that selected route: the pinned
v1-responses dialect on the route evidence and the serving owner's
current trusted GATEWAY-01 qualification record (the canonical typed
qualification record shape) bound to the same selected route and the
selected configuration's declared code, model and runtime scopes. A
mock, configured-unverified, stale (out of scope), unrelated (another
named test) or label-only observation cannot establish readiness.

Modes that require neural reranking additionally require the serving
owner's current epoch-bound observation over the existing nominal
profile-readiness assessment: the reused nominal assessment does not
retain the selected assessment epoch, so a bare
``rerank_profile_readiness.ProfileReadinessReport`` without the owner
wrapper (``ProfileObservation``) is not a current observation and
cannot establish readiness. The selected configuration carries the
currently selected rerank and query profile identities, and the
owner report must bind both exact nominal values and their canonical
roles to that declaration: the rerank slot carries the online rerank
purpose and the query slot the online query embedding purpose, so a
different otherwise valid pair or an unrelated or reversed pair with
the right epoch keeps the status unavailable. The projection binds
the wrapper's epoch to the selected configuration's policy epoch and
a different epoch is stale. The assessment must report its real
state: a ready status label alone is not enough; it must report
running, warmed and the exact qualified word of the reused manifest
qualification vocabulary.

The alternative serving modes rely on the fallback path: a fallback
must be explicitly selected by the admitted configuration and its
allowed serving modes must permit the selected mode, and the fallback
contributes readiness only under its own current qualified scope. For
the answer-serving mode a configured fallback is a contribution under
the same conditions; a fallback observation supplied for an
unconfigured fallback is a mismatch.

One pure nominal association for the startup owner: the nominal route
evidence producer binds the admitted configured gateway route to its
canonical gateway backend fingerprint identity and its configured
pinned dialect, with the qualification absent on the nominal evidence
until trusted qualification evidence is separately supplied. The
producer performs no document parsing, startup resource acquisition,
probe, model call, runtime assumption or route selection; a missing or
foreign route, or a malformed declared shape accepted by bypassing
typed construction, refuses with the fixed word.

One pure private configured selection for the normal online mode:
the nominal selection producer associates the already loaded nominal
operator configuration with its actual configured gateway route, the
exact ready startup snapshot observation, the two explicitly chosen
configured profile names and the independently supplied current
scopes into the nominal ServingStatusSelection of the normal online
mode together with the nominal route evidence, and an absent,
inconsistent or unsupported declaration refuses with the fixed word.

Private reasons are fixed word and content-free. They stay on the
operator-side readiness observation: the outward body and the outcome
representation expose only the canonical bounded status, with the
established unavailable status for an unready serving configuration,
and the operator reasons never enter the outcome representation. Each
outcome kind carries its exact primitive status set: the liveness kind
admits only the alive status and the readiness kind only the ready and
unavailable statuses, and the primitive status type is checked before
any equality test. Identifiers and diagnostic fields never enter the
outward body. The eventual operational qualification is a separate
measured gate.
Baseline NOT_RUN. DHA NONE.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import datetime

from pydantic import ValidationError

from . import rerank_profile_readiness as rpr
from .config import (Device, Dtype, GeneratorConfig,
                     ProfileConfig, ProfilePurpose,
                     RaggedizedConfig, RouteCapabilities,
                     RouteConfig)
from .model_clients.gateway import gateway_backend_fingerprint
from .schema import QualificationRecord

# The fixed serving mode vocabulary: the default full online serving
# mode (the answer-serving mode requiring neural reranking) and the
# explicitly configured labeled alternatives.
SERVING_MODE_ONLINE = "online"
SERVING_MODE_LEXICAL_ONLY = "lexical_only"
SERVING_MODE_RRF_ONLY = "rrf_only"
SERVING_MODES = frozenset({SERVING_MODE_ONLINE, SERVING_MODE_LEXICAL_ONLY,
                           SERVING_MODE_RRF_ONLY})
# The serving modes whose readiness claim requires the exact trusted
# GATEWAY-01 route qualification evidence.
ANSWER_SERVING_MODES = frozenset({SERVING_MODE_ONLINE})
# The serving modes whose readiness claim requires the existing nominal
# profile-readiness assessment to be selected and genuinely ready.
NEURAL_RERANKING_MODES = frozenset({SERVING_MODE_ONLINE})
# The alternative serving modes rely on the fallback path: their
# readiness requires an explicitly selected and permitted fallback.
FALLBACK_REQUIRED_MODES = frozenset({SERVING_MODE_LEXICAL_ONLY,
                                     SERVING_MODE_RRF_ONLY})

# The canonical bounded outward statuses.
LIVENESS_ALIVE = "alive"
READINESS_READY = "ready"
READINESS_UNAVAILABLE = "unavailable"

# The pinned Gateway Responses dialect, the named GATEWAY-01
# qualification test and the reused manifest qualification vocabulary.
GATEWAY_RESPONSES_API = "v1-responses"
GATEWAY_QUALIFICATION_TEST_NAME = "GATEWAY-01"
QUALIFICATION_QUALIFIED = "qualified"
# The canonical profile role purposes, owned by the configuration
# profile purpose vocabulary: the exact role each selected profile
# slot carries.
RERANK_ROLE_PURPOSE = ProfilePurpose.ONLINE_RERANK.value
QUERY_ROLE_PURPOSE = ProfilePurpose.ONLINE_QUERY_EMBEDDING.value
RECORD_MODE_LIVE = "live"
RECORD_MODES = frozenset({"mock", RECORD_MODE_LIVE})
RECORD_STATUS_PASS = "pass"
RECORD_STATUSES = frozenset({"pass", "fail", "not_run", "blocked"})

# The fixed word, content-free private reasons (operator side only).
REASON_SNAPSHOT_ABSENT = "snapshot observation absent"
REASON_SNAPSHOT_UNREADY = "snapshot observation unready"
REASON_SNAPSHOT_MISMATCH = "snapshot identity mismatch"
REASON_SNAPSHOT_STALE = "snapshot observation stale"
REASON_POLICY_ABSENT = "policy observation absent"
REASON_POLICY_UNREADY = "policy observation unready"
REASON_POLICY_STALE = "policy observation stale"
REASON_GATEWAY_ABSENT = "gateway observation absent"
REASON_GATEWAY_UNREADY = "gateway observation unready"
REASON_GATEWAY_MISMATCH = "gateway identity mismatch"
REASON_GATEWAY_STALE = "gateway observation stale"
REASON_ROUTE_EVIDENCE_ABSENT = "route evidence absent"
REASON_ROUTE_EVIDENCE_MISMATCH = "route evidence mismatch"
REASON_ROUTE_API_MISMATCH = "route dialect mismatch"
REASON_ROUTE_QUALIFICATION_ABSENT = "route qualification absent"
REASON_ROUTE_QUALIFICATION_UNRELATED = "route qualification unrelated"
REASON_ROUTE_QUALIFICATION_MOCK = "route qualification mock mode"
REASON_ROUTE_QUALIFICATION_FAILED = "route qualification not passing"
REASON_ROUTE_QUALIFICATION_SCOPE = "route qualification scope mismatch"
REASON_PROFILE_ABSENT = "profile readiness absent"
REASON_PROFILE_UNAVAILABLE = "profile selection unavailable"
REASON_PROFILE_INVALID = "profile selection invalid"
REASON_PROFILE_IDENTITY_ABSENT = "profile identity absent"
REASON_PROFILE_UNBOUND = "profile assessment unbound"
REASON_PROFILE_ROLE_MISMATCH = "profile role mismatch"
REASON_PROFILE_IDENTITY_MISMATCH = "profile identity mismatch"
REASON_PROFILE_STALE = "profile assessment stale"
REASON_PROFILE_UNREADY = "profile readiness unready"
REASON_PROFILE_NOT_RUNNING = "profile readiness not running"
REASON_PROFILE_NOT_WARMED = "profile readiness not warmed"
REASON_PROFILE_UNQUALIFIED = "profile readiness unqualified"
REASON_FALLBACK_NOT_SELECTED = "fallback not selected"
REASON_FALLBACK_ABSENT = "fallback observation absent"
REASON_FALLBACK_NOT_CONFIGURED = "fallback observation mismatch"
REASON_FALLBACK_NAME_MISMATCH = "fallback identity mismatch"
REASON_FALLBACK_UNQUALIFIED = "fallback not qualified"
REASON_FALLBACK_SCOPE_MISMATCH = "fallback scope mismatch"
REASON_FALLBACK_MODE = "fallback mode not allowed"

# The complete fixed reason vocabulary; the outward result never carries
# any reason outside this set, and no raw observation value can enter a
# reason.
FIXED_REASONS = frozenset({
    REASON_SNAPSHOT_ABSENT, REASON_SNAPSHOT_UNREADY, REASON_SNAPSHOT_MISMATCH,
    REASON_SNAPSHOT_STALE, REASON_POLICY_ABSENT, REASON_POLICY_UNREADY,
    REASON_POLICY_STALE, REASON_GATEWAY_ABSENT, REASON_GATEWAY_UNREADY,
    REASON_GATEWAY_MISMATCH, REASON_GATEWAY_STALE,
    REASON_ROUTE_EVIDENCE_ABSENT, REASON_ROUTE_EVIDENCE_MISMATCH,
    REASON_ROUTE_API_MISMATCH, REASON_ROUTE_QUALIFICATION_ABSENT,
    REASON_ROUTE_QUALIFICATION_UNRELATED, REASON_ROUTE_QUALIFICATION_MOCK,
    REASON_ROUTE_QUALIFICATION_FAILED, REASON_ROUTE_QUALIFICATION_SCOPE,
    REASON_PROFILE_ABSENT, REASON_PROFILE_UNAVAILABLE, REASON_PROFILE_INVALID,
    REASON_PROFILE_IDENTITY_ABSENT, REASON_PROFILE_UNBOUND,
    REASON_PROFILE_ROLE_MISMATCH, REASON_PROFILE_IDENTITY_MISMATCH,
    REASON_PROFILE_STALE, REASON_PROFILE_UNREADY,
    REASON_PROFILE_NOT_RUNNING,
    REASON_PROFILE_NOT_WARMED, REASON_PROFILE_UNQUALIFIED,
    REASON_FALLBACK_NOT_SELECTED, REASON_FALLBACK_ABSENT,
    REASON_FALLBACK_NOT_CONFIGURED, REASON_FALLBACK_NAME_MISMATCH,
    REASON_FALLBACK_UNQUALIFIED, REASON_FALLBACK_SCOPE_MISMATCH,
    REASON_FALLBACK_MODE,
})

# The fixed word malformed-input refusals.
ERROR_SELECTION = "serving selection malformed"
ERROR_SNAPSHOT = "snapshot observation malformed"
ERROR_POLICY = "policy observation malformed"
ERROR_GATEWAY = "gateway observation malformed"
ERROR_ROUTE = "gateway route malformed"
ERROR_ROUTE_EVIDENCE = "route evidence malformed"
ERROR_PROFILE = "profile readiness malformed"
ERROR_FALLBACK = "fallback observation malformed"
ERROR_OUTCOME = "status outcome malformed"
ERROR_STATUS = "status token malformed"

# The canonical gateway backend fingerprint identity shape: the
# versioned ``sha256:`` digest of the declared backend identity.
_FINGERPRINT_RE = re.compile(r"sha256:[0-9a-f]{64}\Z")
_TOKEN_RE = re.compile(r"[A-Za-z0-9._-]{1,128}\Z")
_CLAIM_RE = re.compile(r"[A-Za-z0-9._-]{1,64}\Z")


class ServingStatusError(ValueError):
    """Fixed-word content-free refusal; carries no observation content."""


def _fingerprint(value, field):
    if type(value) is not str or _FINGERPRINT_RE.fullmatch(value) is None:
        raise ServingStatusError(field)
    return value


def _token(value, field):
    if type(value) is not str or _TOKEN_RE.fullmatch(value) is None:
        raise ServingStatusError(field)
    return value


def _claim(value, field):
    if type(value) is not str or _CLAIM_RE.fullmatch(value) is None:
        raise ServingStatusError(field)
    return value


def _scope(value, field, max_length):
    # The declared current scopes follow the existing canonical
    # qualification record field bounds: a non-empty string within the
    # bound, no character class restriction (versioned fingerprints and
    # bounded revisions are scope values).
    if type(value) is not str or not value or len(value) > max_length:
        raise ServingStatusError(field)
    return value


def _epoch(value, field):
    if type(value) is not int or type(value) is bool or value < 0:
        raise ServingStatusError(field)
    return value


def _flag(value, field):
    if type(value) is not bool:
        raise ServingStatusError(field)
    return value


def _nullable_flag(value, field):
    if value is not None and type(value) is not bool:
        raise ServingStatusError(field)
    return value


def _validate_selection(selection):
    if type(selection) is not ServingStatusSelection:
        raise ServingStatusError(ERROR_SELECTION)
    # Nominal field types and bounds are checked before any hashing,
    # regex or nested field access, so a malformed nominal field can
    # only ever escape as the fixed refusal.
    if type(selection.serving_mode) is not str or \
            selection.serving_mode not in SERVING_MODES:
        raise ServingStatusError(ERROR_SELECTION)
    _fingerprint(selection.snapshot_id, ERROR_SELECTION)
    _epoch(selection.policy_epoch, ERROR_SELECTION)
    _fingerprint(selection.route_identity, ERROR_SELECTION)
    _scope(selection.code_scope, ERROR_SELECTION, 128)
    _scope(selection.model_scope, ERROR_SELECTION, 256)
    _scope(selection.runtime_scope, ERROR_SELECTION, 256)
    for identity in (selection.rerank_profile, selection.query_profile):
        # The currently selected nominal identities, when declared,
        # must be the exact nominal identity shape with nominal
        # string fields; the declaration is complete or absent.
        if identity is not None:
            if type(identity) is not rpr.ProfileIdentity:
                raise ServingStatusError(ERROR_SELECTION)
            for value in (identity.name, identity.purpose,
                          identity.device, identity.dtype):
                if type(value) is not str or not value:
                    raise ServingStatusError(ERROR_SELECTION)
    if (selection.rerank_profile is None) != (selection.query_profile is None):
        raise ServingStatusError(ERROR_SELECTION)
    modes = selection.fallback_allowed_modes
    # Type and the small collection bound are checked before any truth
    # test, hashing or membership test.
    if type(modes) is not tuple or len(modes) > len(SERVING_MODES):
        raise ServingStatusError(ERROR_SELECTION)
    if selection.fallback_name is None:
        if selection.fallback_scope is not None or len(modes) != 0:
            raise ServingStatusError(ERROR_SELECTION)
    else:
        _token(selection.fallback_name, ERROR_SELECTION)
        if selection.fallback_scope is None:
            raise ServingStatusError(ERROR_SELECTION)
        _token(selection.fallback_scope, ERROR_SELECTION)
        if len(modes) == 0 or any(type(mode) is not str for mode in modes):
            raise ServingStatusError(ERROR_SELECTION)
        if len(set(modes)) != len(modes) or \
                any(mode not in SERVING_MODES for mode in modes):
            raise ServingStatusError(ERROR_SELECTION)


def _validate_snapshot(snapshot):
    if snapshot is None:
        return
    if type(snapshot) is not SnapshotObservation:
        raise ServingStatusError(ERROR_SNAPSHOT)
    _fingerprint(snapshot.snapshot_id, ERROR_SNAPSHOT)
    _epoch(snapshot.policy_epoch, ERROR_SNAPSHOT)
    _flag(snapshot.ready, ERROR_SNAPSHOT)


def _validate_policy(policy):
    if policy is None:
        return
    if type(policy) is not PolicyObservation:
        raise ServingStatusError(ERROR_POLICY)
    _epoch(policy.policy_epoch, ERROR_POLICY)
    _flag(policy.ready, ERROR_POLICY)


_MISSING = object()


def _record_field(record, name):
    # Attribute presence is checked before any use: an incompletely
    # constructed nominal record maps to the fixed content-free
    # refusal before any unsupported attribute is used.
    value = getattr(record, name, _MISSING)
    if value is _MISSING:
        raise ServingStatusError(ERROR_ROUTE_EVIDENCE)
    return value


def _validate_record(record):
    if type(record) is not QualificationRecord:
        raise ServingStatusError(ERROR_ROUTE_EVIDENCE)
    # Nominal field presence, types and the applicable schema
    # invariants are checked before any nested access: the canonical
    # typed record shape is enforced, never a label or a bare string.
    schema_version = _record_field(record, "schema_version")
    if type(schema_version) is not int or \
            type(schema_version) is bool or schema_version != 1:
        raise ServingStatusError(ERROR_ROUTE_EVIDENCE)
    test_name = _record_field(record, "test_name")
    if type(test_name) is not str or not test_name:
        raise ServingStatusError(ERROR_ROUTE_EVIDENCE)
    mode = _record_field(record, "mode")
    if type(mode) is not str or mode not in RECORD_MODES:
        raise ServingStatusError(ERROR_ROUTE_EVIDENCE)
    status = _record_field(record, "status")
    if type(status) is not str or status not in RECORD_STATUSES:
        raise ServingStatusError(ERROR_ROUTE_EVIDENCE)
    for name in ("code_scope", "model_scope", "runtime_scope"):
        scope = _record_field(record, name)
        if type(scope) is not str or not scope:
            raise ServingStatusError(ERROR_ROUTE_EVIDENCE)
    recorded_at = _record_field(record, "recorded_at")
    if type(recorded_at) is not datetime or recorded_at.tzinfo is None:
        raise ServingStatusError(ERROR_ROUTE_EVIDENCE)
    metrics = _record_field(record, "metrics")
    if metrics is not None:
        if type(metrics) is not dict or len(metrics) > 64:
            raise ServingStatusError(ERROR_ROUTE_EVIDENCE)
        for key, value in metrics.items():
            if type(key) is not str or type(value) is not float or \
                    not math.isfinite(value):
                raise ServingStatusError(ERROR_ROUTE_EVIDENCE)


def _validate_route_evidence(evidence):
    if evidence is None:
        return
    if type(evidence) is not RouteEvidence:
        raise ServingStatusError(ERROR_ROUTE_EVIDENCE)
    _fingerprint(evidence.route_identity, ERROR_ROUTE_EVIDENCE)
    _claim(evidence.api, ERROR_ROUTE_EVIDENCE)
    if evidence.qualification is not None:
        _validate_record(evidence.qualification)


def _validate_gateway(gateway):
    if gateway is None:
        return
    if type(gateway) is not GatewayObservation:
        raise ServingStatusError(ERROR_GATEWAY)
    _fingerprint(gateway.route_identity, ERROR_GATEWAY)
    _epoch(gateway.policy_epoch, ERROR_GATEWAY)
    _flag(gateway.ready, ERROR_GATEWAY)
    _validate_route_evidence(gateway.route_evidence)


def _validate_profile(profile):
    if profile is None:
        return
    if type(profile) is ProfileObservation:
        _epoch(profile.epoch, ERROR_PROFILE)
        report = profile.report
    elif type(profile) is rpr.ProfileReadinessReport:
        report = profile
    else:
        raise ServingStatusError(ERROR_PROFILE)
    if type(report) is not rpr.ProfileReadinessReport:
        raise ServingStatusError(ERROR_PROFILE)
    selection = report.selection
    if type(selection) is not rpr.SelectionReport:
        raise ServingStatusError(ERROR_PROFILE)
    if type(selection.status) is not str or \
            selection.status not in (rpr.SELECTION_SELECTED,
                                     rpr.SELECTION_UNAVAILABLE,
                                     rpr.SELECTION_INVALID):
        raise ServingStatusError(ERROR_PROFILE)
    # The selected nominal rerank and query identities, when present,
    # must be the exact nominal identity shape with nominal string
    # fields.
    for identity in (selection.rerank, selection.query):
        if identity is not None:
            if type(identity) is not rpr.ProfileIdentity:
                raise ServingStatusError(ERROR_PROFILE)
            for value in (identity.name, identity.purpose,
                          identity.device, identity.dtype):
                if type(value) is not str or not value:
                    raise ServingStatusError(ERROR_PROFILE)
    readiness = report.readiness
    if readiness is not None:
        if type(readiness) is not rpr.ReadinessAssessment:
            raise ServingStatusError(ERROR_PROFILE)
        if type(readiness.status) is not str or \
                readiness.status not in (rpr.READINESS_READY,
                                         rpr.READINESS_UNREADY):
            raise ServingStatusError(ERROR_PROFILE)
        _nullable_flag(readiness.running, ERROR_PROFILE)
        _nullable_flag(readiness.warmed, ERROR_PROFILE)
        if type(readiness.qualification) is not str:
            raise ServingStatusError(ERROR_PROFILE)


def _validate_fallback(fallback):
    if fallback is None:
        return
    if type(fallback) is not FallbackObservation:
        raise ServingStatusError(ERROR_FALLBACK)
    _token(fallback.name, ERROR_FALLBACK)
    _flag(fallback.qualified, ERROR_FALLBACK)
    if fallback.current_scope is not None:
        _token(fallback.current_scope, ERROR_FALLBACK)
    if fallback.qualified and fallback.current_scope is None:
        raise ServingStatusError(ERROR_FALLBACK)


@dataclass(frozen=True)
class ServingStatusSelection:
    """The current admitted serving configuration, declared by the
    serving owners.

    ``serving_mode`` is the fixed serving mode label, ``snapshot_id``
    the selected in-memory snapshot identity, ``policy_epoch`` the
    selected policy epoch and ``route_identity`` the selected Gateway
    Responses route identity in the canonical gateway backend
    fingerprint shape. The declared ``code_scope``, ``model_scope``
    and ``runtime_scope`` are the current trusted scopes of the
    selected route that the exact GATEWAY-01 qualification evidence
    must bind to. The optional configured fallback names its own
    qualified scope and its allowed serving modes. The optional
    ``rerank_profile`` and ``query_profile`` carry the currently
    selected rerank and query profile identities of the
    answer-serving configuration: both or neither, each in the exact
    nominal identity shape, and the owner report binds to them.
    """

    serving_mode: str
    snapshot_id: str
    policy_epoch: int
    route_identity: str
    code_scope: str
    model_scope: str
    runtime_scope: str
    fallback_name: str | None = None
    fallback_scope: str | None = None
    fallback_allowed_modes: tuple[str, ...] = ()
    rerank_profile: rpr.ProfileIdentity | None = None
    query_profile: rpr.ProfileIdentity | None = None


@dataclass(frozen=True)
class SnapshotObservation:
    """The in-memory snapshot readiness observation: the snapshot
    identity and selected epoch it belongs to, and its readiness."""

    snapshot_id: str
    policy_epoch: int
    ready: bool


@dataclass(frozen=True)
class PolicyObservation:
    """The current policy readiness observation: the selected policy
    epoch it belongs to, and its readiness."""

    policy_epoch: int
    ready: bool


@dataclass(frozen=True)
class RouteEvidence:
    """The trusted Gateway Responses route evidence for the selected
    route: the route identity, the served dialect and the canonical
    typed GATEWAY-01 qualification record (absent when the serving
    owner has no current record). A bare qualification label is not an
    evidence shape."""

    route_identity: str
    api: str
    qualification: QualificationRecord | None = None


@dataclass(frozen=True)
class GatewayObservation:
    """The gateway readiness observation: the route identity and
    selected epoch it belongs to, its readiness, and the optional
    trusted route evidence."""

    route_identity: str
    policy_epoch: int
    ready: bool
    route_evidence: RouteEvidence | None = None


@dataclass(frozen=True)
class FallbackObservation:
    """The configured fallback observation: its name, the scope it is
    currently qualified under (absent when not qualified) and whether
    it is currently qualified."""

    name: str
    current_scope: str | None
    qualified: bool


@dataclass(frozen=True)
class ProfileObservation:
    """The serving owner's wrapper over the nominal profile-readiness
    report.

    The reused nominal assessment does not retain the selected
    assessment epoch; the wrapper carries it at the owner boundary so
    the projection can bind it to the selected configuration's policy
    epoch.
    """

    report: object
    epoch: int


@dataclass(frozen=True, repr=False)
class LivenessOutcome:
    """The bounded liveness result: the canonical alive status only."""

    status: str

    def __repr__(self) -> str:
        # The outward representation admits the canonical bounded
        # status token only; a malformed nominal status stays
        # content-free.
        if type(self.status) is str and self.status in (LIVENESS_ALIVE,):
            return f"LivenessOutcome(status={self.status!r})"
        return "LivenessOutcome(status=<non-admitted>)"


@dataclass(frozen=True, repr=False)
class ReadinessOutcome:
    """The bounded readiness result.

    ``status`` is the canonical bounded outward status; ``reasons`` are
    the operator-side fixed word, content-free private reasons kept on
    the observation for the serving owners. The outward body and the
    outcome representation expose only the status; the reasons never
    enter the representation.
    """

    status: str
    reasons: tuple[str, ...] = ()

    def __repr__(self) -> str:
        # Status-only outward representation; the fixed operator
        # reasons stay private to the serving owners, and a malformed
        # nominal status stays content-free.
        if type(self.status) is str and \
                self.status in (READINESS_READY, READINESS_UNAVAILABLE):
            return f"ReadinessOutcome(status={self.status!r})"
        return "ReadinessOutcome(status=<non-admitted>)"


def nominal_route_evidence(route) -> RouteEvidence:
    """The nominal route evidence for the admitted configured gateway route.

    One pure derivation for the startup composition: the admitted typed
    route is bound to its canonical gateway backend fingerprint identity
    and its configured pinned dialect, and the qualification stays
    absent on the nominal evidence. No document parsing, startup
    resource acquisition, probe, model call, runtime assumption or
    route selection enters the derivation: a missing or foreign route,
    or a malformed declared shape accepted by bypassing typed
    construction, refuses with the fixed word and no route content.
    The canonical RouteConfig URL admission over the declared address
    is part of that malformed-shape check, so an unsupported scheme,
    missing host, unsupported API path, query string or fragment
    refuses identically.
    The fixed refusal is raised after the caught validation scope has
    exited, so it carries no cause, no context and no rejected
    declaration.
    """
    if type(route) is not RouteConfig:
        raise ServingStatusError(ERROR_ROUTE)
    # Nominal field types and bounds are checked before any
    # fingerprinting, so a bypass-constructed route can only ever
    # escape as the fixed refusal.
    model = getattr(route, "model", _MISSING)
    if type(model) is not str or not model or len(model) > 256:
        raise ServingStatusError(ERROR_ROUTE)
    base_url = getattr(route, "base_url", _MISSING)
    if type(base_url) is not str or not base_url or len(base_url) > 1024:
        raise ServingStatusError(ERROR_ROUTE)
    api = getattr(route, "api", _MISSING)
    if type(api) is not str or api != GATEWAY_RESPONSES_API:
        raise ServingStatusError(ERROR_ROUTE)
    timeout = getattr(route, "timeout_seconds", _MISSING)
    if type(timeout) is not float or not math.isfinite(timeout) \
            or timeout <= 0:
        raise ServingStatusError(ERROR_ROUTE)
    capabilities = getattr(route, "capabilities", _MISSING)
    if type(capabilities) is not RouteCapabilities:
        raise ServingStatusError(ERROR_ROUTE)
    for name in ("streaming", "vision", "json_mode",
                 "structured_outputs", "prompt_caching",
                 "stored_responses", "reasoning_none"):
        if type(getattr(capabilities, name, _MISSING)) is not bool:
            raise ServingStatusError(ERROR_ROUTE)
    # The canonical RouteConfig URL admission (scheme, userinfo,
    # query, fragment, hostname and the pinned API path) runs before
    # any fingerprinting, so a bypass-constructed declared address
    # that the real typed route would reject can only ever escape as
    # the fixed refusal, raised after the caught scope has exited so
    # it carries no cause or context.
    try:
        RouteConfig.model_validate(
            {
                "base_url": base_url,
                "model": model,
                "api": api,
                "timeout_seconds": timeout,
                "capabilities": capabilities,
            }
        )
        admitted = True
    except ValidationError:
        admitted = False
    if not admitted:
        raise ServingStatusError(ERROR_ROUTE)
    return RouteEvidence(gateway_backend_fingerprint(route), api)


def configured_online_selection(config, snapshot, rerank_profile,
                                query_profile, *, code_scope,
                                model_scope, runtime_scope):
    """The pure private configured selection for the normal online mode.

    The normal online selection is the single association of the
    existing inputs: the already loaded nominal operator
    configuration with its actual configured gateway route, the exact
    ready startup SnapshotObservation of the reviewed startup owner
    (the exact selected enriched snapshot identity and the observed
    policy epoch), the two explicitly chosen configured profile names
    and the independently supplied current code, model and runtime
    scopes.  The reviewed nominal route derivation binds the
    configured gateway route to its canonical gateway backend
    fingerprint identity and its pinned dialect, with the
    qualification absent on the nominal evidence; the existing
    dual-role profile selector supplies the exact selected rerank
    and query profile identities with their canonical roles; and the
    existing status admission checks every declared field before the
    nominal selection is released.  The derived nominal
    ServingStatusSelection is the normal online mode over the
    observed snapshot identity and policy epoch, the exact configured
    route identity, the selected profile identities and the trusted
    scopes, with no configured fallback; the ordinary gateway-only
    online selection is the nominal selection together with the
    nominal route evidence.

    Pure: no configuration reload, network work, model work, request
    admission or publication mutation.  The fixed refusal is the
    existing fixed word, content-free private status refusal, raised
    after the caught validation scope has exited, so it carries no
    cause, no context and no rejected declaration.

    Safety structure:

    1. the already loaded configuration is re-admitted as the exact
       nominal operator configuration model before any field is
       read, and the nominal generator block, its declared fallback
       and its configured route are observed by attribute: the
       ordinary gateway-only online selection admits no configured
       fallback, so a foreign or partially initialized declaration,
       and any declared fallback, refuse with the fixed word;
    2. the configured gateway route is bound by the reviewed nominal
       route derivation, which keeps its own fixed word for an
       absent, foreign or malformed declared route shape, and the
       nominal evidence carries the exact configured route identity
       and its pinned dialect with the qualification absent;
    3. the exact nominal observation type is admitted before any
       snapshot attribute read, and the consumed observation fields
       are then admitted by the existing canonical field checks
       before the existing status admission re-checks them: an
       absent, foreign, partially initialized or unready observation
       refuses with the fixed word;
    4. the independently supplied current scopes follow the existing
       canonical field bounds, and the two explicitly chosen
       configured profile names are resolved by the existing
       dual-role profile selector: an absent or wrong-purpose
       configured profile, a partially initialized nominal input and
       a repeated configured identity, refuse with the fixed word;
    5. the derived nominal selection is re-admitted by the existing
       status admission before release, so the observed snapshot
       identity and policy epoch, the exact configured route
       identity, the selected profile identities and the trusted
       scopes are the only declared fields of the released nominal
       selection, with the qualification and the fallback absent.
    """
    if type(config) is not RaggedizedConfig:
        raise ServingStatusError(ERROR_SELECTION)
    generator = getattr(config, "generator", _MISSING)
    if generator is _MISSING or type(generator) is not GeneratorConfig:
        raise ServingStatusError(ERROR_SELECTION)
    fallback = getattr(generator, "fallback", _MISSING)
    if fallback is _MISSING or fallback is not None:
        raise ServingStatusError(ERROR_SELECTION)
    # The reviewed nominal route derivation owns the configured
    # route admission, including its own fixed word for an absent,
    # foreign or malformed declared shape.
    evidence = nominal_route_evidence(getattr(generator, "route", _MISSING))
    if snapshot is None:
        raise ServingStatusError(ERROR_SNAPSHOT)
    if type(snapshot) is not SnapshotObservation:
        raise ServingStatusError(ERROR_SNAPSHOT)
    # The consumed observation fields are admitted by the existing
    # canonical field checks before the existing status admission
    # re-checks them, so a partially initialized exact observation
    # can only ever escape as the fixed refusal.
    _fingerprint(getattr(snapshot, "snapshot_id", _MISSING),
                 ERROR_SNAPSHOT)
    _epoch(getattr(snapshot, "policy_epoch", _MISSING), ERROR_SNAPSHOT)
    _flag(getattr(snapshot, "ready", _MISSING), ERROR_SNAPSHOT)
    _validate_snapshot(snapshot)
    if not snapshot.ready:
        raise ServingStatusError(ERROR_SNAPSHOT)
    _scope(code_scope, ERROR_SELECTION, 128)
    _scope(model_scope, ERROR_SELECTION, 256)
    _scope(runtime_scope, ERROR_SELECTION, 256)
    profiles = getattr(config, "profiles", _MISSING)
    if profiles is _MISSING or type(profiles) is not list:
        raise ServingStatusError(ERROR_SELECTION)
    names = []
    for profile in profiles:
        if type(profile) is not ProfileConfig:
            raise ServingStatusError(ERROR_SELECTION)
        # The consumed profile fields are admitted against the
        # typed profile declaration before the existing dual-role
        # selector observes them, so a partially initialized exact
        # profile can only ever escape as the fixed refusal.
        name = getattr(profile, "name", _MISSING)
        if type(name) is not str or not 1 <= len(name) <= 128:
            raise ServingStatusError(ERROR_SELECTION)
        if type(getattr(profile, "purpose", _MISSING)) \
                is not ProfilePurpose:
            raise ServingStatusError(ERROR_SELECTION)
        if type(getattr(profile, "device", _MISSING)) is not Device:
            raise ServingStatusError(ERROR_SELECTION)
        if type(getattr(profile, "dtype", _MISSING)) is not Dtype:
            raise ServingStatusError(ERROR_SELECTION)
        names.append(name)
    # The typed operator configuration requires unique configured
    # names; the bounded selection enforces the same invariant.
    if len(set(names)) != len(names):
        raise ServingStatusError(ERROR_SELECTION)
    # The existing dual-role profile selector resolves the two
    # explicitly chosen configured profile names: its bounded
    # unavailable or invalid outcome keeps the fixed word.
    report = rpr.select_profiles(config, rerank_profile, query_profile)
    if report.status != rpr.SELECTION_SELECTED \
            or report.rerank is None or report.query is None:
        raise ServingStatusError(ERROR_SELECTION)
    selection = ServingStatusSelection(
        SERVING_MODE_ONLINE,
        snapshot.snapshot_id,
        snapshot.policy_epoch,
        evidence.route_identity,
        code_scope,
        model_scope,
        runtime_scope,
        rerank_profile=report.rerank,
        query_profile=report.query,
    )
    # The existing status admission re-checks the derived nominal
    # selection before release.
    _validate_selection(selection)
    return selection, evidence


def project_liveness() -> LivenessOutcome:
    """The responding-process liveness result.

    Liveness represents the responding process only. It takes no
    serving input, so it stays independent of an unready serving
    profile or configuration.
    """
    return LivenessOutcome(LIVENESS_ALIVE)


def project_readiness(selection, *, snapshot=None, policy=None,
                      gateway=None, profile=None,
                      fallback=None) -> ReadinessOutcome:
    """Project the bounded readiness result over the admitted serving
    configuration and the serving owners' observations.

    Pure: no probe, model call, source read, selection change or
    listener operation. Raises the fixed word ServingStatusError for a
    malformed observation; every other bounded condition (absent,
    unready, stale, mismatched, unqualified) keeps the status
    unavailable with its fixed word reason on the operator side.
    """
    _validate_selection(selection)
    _validate_snapshot(snapshot)
    _validate_policy(policy)
    _validate_gateway(gateway)
    _validate_profile(profile)
    _validate_fallback(fallback)
    reasons = []
    if snapshot is None:
        reasons.append(REASON_SNAPSHOT_ABSENT)
    else:
        if snapshot.snapshot_id != selection.snapshot_id:
            reasons.append(REASON_SNAPSHOT_MISMATCH)
        if snapshot.policy_epoch != selection.policy_epoch:
            reasons.append(REASON_SNAPSHOT_STALE)
        if not snapshot.ready:
            reasons.append(REASON_SNAPSHOT_UNREADY)
    if policy is None:
        reasons.append(REASON_POLICY_ABSENT)
    else:
        if policy.policy_epoch != selection.policy_epoch:
            reasons.append(REASON_POLICY_STALE)
        if not policy.ready:
            reasons.append(REASON_POLICY_UNREADY)
    if gateway is None:
        reasons.append(REASON_GATEWAY_ABSENT)
    else:
        if gateway.route_identity != selection.route_identity:
            reasons.append(REASON_GATEWAY_MISMATCH)
        if gateway.policy_epoch != selection.policy_epoch:
            reasons.append(REASON_GATEWAY_STALE)
        if not gateway.ready:
            reasons.append(REASON_GATEWAY_UNREADY)
    if selection.serving_mode in ANSWER_SERVING_MODES:
        evidence = gateway.route_evidence if gateway is not None else None
        if evidence is None:
            reasons.append(REASON_ROUTE_EVIDENCE_ABSENT)
        else:
            if evidence.route_identity != selection.route_identity:
                reasons.append(REASON_ROUTE_EVIDENCE_MISMATCH)
            if evidence.api != GATEWAY_RESPONSES_API:
                reasons.append(REASON_ROUTE_API_MISMATCH)
            record = evidence.qualification
            if record is None:
                reasons.append(REASON_ROUTE_QUALIFICATION_ABSENT)
            else:
                if record.test_name != GATEWAY_QUALIFICATION_TEST_NAME:
                    reasons.append(REASON_ROUTE_QUALIFICATION_UNRELATED)
                if record.mode != RECORD_MODE_LIVE:
                    reasons.append(REASON_ROUTE_QUALIFICATION_MOCK)
                if record.status != RECORD_STATUS_PASS:
                    reasons.append(REASON_ROUTE_QUALIFICATION_FAILED)
                if (record.code_scope != selection.code_scope
                        or record.model_scope != selection.model_scope
                        or record.runtime_scope != selection.runtime_scope):
                    reasons.append(REASON_ROUTE_QUALIFICATION_SCOPE)
    if selection.serving_mode in NEURAL_RERANKING_MODES:
        if profile is None:
            reasons.append(REASON_PROFILE_ABSENT)
        elif type(profile) is not ProfileObservation:
            # The nominal report does not retain the selected epoch:
            # only the owner's current epoch-bound wrapper is a
            # current observation.
            reasons.append(REASON_PROFILE_UNBOUND)
        elif profile.epoch != selection.policy_epoch:
            reasons.append(REASON_PROFILE_STALE)
        else:
            report = profile.report
            if selection.rerank_profile is None or \
                    selection.query_profile is None:
                reasons.append(REASON_PROFILE_IDENTITY_ABSENT)
            elif report.selection.status == rpr.SELECTION_UNAVAILABLE:
                reasons.append(REASON_PROFILE_UNAVAILABLE)
            elif report.selection.status == rpr.SELECTION_INVALID:
                reasons.append(REASON_PROFILE_INVALID)
            elif report.selection.rerank is None or \
                    report.selection.query is None:
                reasons.append(REASON_PROFILE_IDENTITY_ABSENT)
            else:
                rerank = report.selection.rerank
                query = report.selection.query
                if rerank.purpose != RERANK_ROLE_PURPOSE or \
                        query.purpose != QUERY_ROLE_PURPOSE:
                    reasons.append(REASON_PROFILE_ROLE_MISMATCH)
                elif rerank != selection.rerank_profile or \
                        query != selection.query_profile:
                    reasons.append(REASON_PROFILE_IDENTITY_MISMATCH)
                else:
                    readiness = report.readiness
                    if readiness is None or \
                            readiness.status != rpr.READINESS_READY:
                        reasons.append(REASON_PROFILE_UNREADY)
                    else:
                        if readiness.running is not True:
                            reasons.append(REASON_PROFILE_NOT_RUNNING)
                        if readiness.warmed is not True:
                            reasons.append(REASON_PROFILE_NOT_WARMED)
                        if readiness.qualification != QUALIFICATION_QUALIFIED:
                            reasons.append(REASON_PROFILE_UNQUALIFIED)
    if selection.fallback_name is None:
        if selection.serving_mode in FALLBACK_REQUIRED_MODES:
            reasons.append(REASON_FALLBACK_NOT_SELECTED)
        elif fallback is not None:
            reasons.append(REASON_FALLBACK_NOT_CONFIGURED)
    else:
        if fallback is None:
            reasons.append(REASON_FALLBACK_ABSENT)
        else:
            if fallback.name != selection.fallback_name:
                reasons.append(REASON_FALLBACK_NAME_MISMATCH)
            if not fallback.qualified:
                reasons.append(REASON_FALLBACK_UNQUALIFIED)
            elif fallback.current_scope != selection.fallback_scope:
                reasons.append(REASON_FALLBACK_SCOPE_MISMATCH)
            if selection.serving_mode not in selection.fallback_allowed_modes:
                reasons.append(REASON_FALLBACK_MODE)
    status = READINESS_READY if not reasons else READINESS_UNAVAILABLE
    return ReadinessOutcome(status, tuple(dict.fromkeys(reasons)))


def status_body(outcome) -> str:
    """The canonical bounded outward body for one status outcome.

    Each outcome kind carries its exact primitive status set: the
    liveness kind admits only the alive status and the readiness kind
    only the ready and unavailable statuses. The primitive status type
    is checked before any equality test, so only the canonical bounded
    status token can enter the body; identifiers and diagnostic fields
    stay private, and no observation content can leak through the
    representation.
    """
    if type(outcome) is LivenessOutcome:
        allowed = (LIVENESS_ALIVE,)
    elif type(outcome) is ReadinessOutcome:
        allowed = (READINESS_READY, READINESS_UNAVAILABLE)
    else:
        raise ServingStatusError(ERROR_OUTCOME)
    if type(outcome.status) is not str or outcome.status not in allowed:
        raise ServingStatusError(ERROR_STATUS)
    return outcome.status
