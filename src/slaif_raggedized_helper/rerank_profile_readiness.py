"""Bounded private reranker profile and readiness adapter.

Works over already loaded trusted config (config.RaggedizedConfig), a
role-matched model manifest (schema.ModelManifest) and observed worker
facts (WorkerObservation) in memory. No connection or resource is
opened by this adapter; the serving layer supplies the qualified
per-profile runtime evidence and the privately observed worker
identity at dispatch, bound to the observation epoch it dispatches.

Selection reports the configured identity separately from readiness:
the named online reranker profile and the resident query profile are
selected explicitly from the existing configuration (default names
rerank-gpu and query-embed-cpu from the shipped example; explicit
trusted selectors name equivalent profiles), and the existing
purpose/device/precision constraints and the exact reranker role are
validated. A missing, different-purpose or malformed selector yields a
bounded unavailable or invalid outcome.

Readiness requires a matching running and warmed worker, matching
model and native tokenizer identities, and applicable actual
qualification observations with an approved model lock, reusing
ModelManifest.evaluate and its role/license/identity checks. Any mock,
missing, failed, unbound or pending qualification remains unready; a
supplied model name, a healthy listener, an RRF-only policy, a CPU
fixture or a generic manifest record is never proof of V100
qualification. The adapter preserves explicit typed distinctions for
configuration (selection), running reachability and verified warmed
status. The tests exercise bounded synthetic state and declarations
only, never actual readiness.

Readiness additionally requires explicit passing live evidence for
both existing RERANK-01 and V100-MEM-01 gates, supplied by the
trusted runtime as explicit named gate facts (the existing
QualificationRecord shape keyed by the existing gate identifiers).
The approved gate pair is bound to one explicitly trusted current
serving scope supplied by the serving runtime independently of the
records under review: the scope carries the selected profile, the
exact code and runtime identities under review, the pinned artifact
and the expected native tokenizer definition fingerprint, and each
named gate record binds to the entire scope through its versioned
canonical serving-scope identity: the gate record's runtime_scope
must equal the identity derived from all five scope fields, so the
same code and runtime labels over a changed pinned artifact or
definition no longer authorize the gate pair. ModelManifest.evaluate
keeps the license, pin and revision checks, so an older runtime or
code under the same selector, or a reused model revision with
different pinned bytes, is distinguished. A generic, missing,
changed, unrelated-scope or mock gate evidence or scope keeps the
ready status unready or refused; a synthetic positive simulating
those declarations is a bounded test transition, not actual
readiness. Binding a tokenizer by revision text alone cannot
establish the exact native definition accepted by the wire, so the
expected full native definition fingerprint stays on the trusted
serving scope side and the worker reports the observed one; the two
must be equal for readiness.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass

from .config import (
    ALLOWED_PROFILE_SHAPE,
    ProfileConfig,
    ProfilePurpose,
    RaggedizedConfig,
)
from .schema import ModelManifest, QualificationRecord

# Default profile names from the shipped example configuration.
DEFAULT_RERANK_PROFILE = 'rerank-gpu'
DEFAULT_QUERY_PROFILE = 'query-embed-cpu'
# The exact reranker role the manifest must carry.
RERANKER_ROLE = 'reranker'
# The existing gate identifiers whose passing live evidence is required.
REQUIRED_GATE_IDS = ('RERANK-01', 'V100-MEM-01')
_SCOPE_IDENTITY_PREFIX = 'serving-scope/v1:'
SELECTION_SELECTED = 'selected'
SELECTION_UNAVAILABLE = 'unavailable'
SELECTION_INVALID = 'invalid'
READINESS_READY = 'ready'
READINESS_UNREADY = 'unready'
_MAX_NAME = 128
_MAX_REVISION = 256
_HEX64 = re.compile(r'[0-9a-f]{64}\Z')
_FINGERPRINT = re.compile(r'sha256:[0-9a-f]{64}\Z')


class ReadinessError(ValueError):
    """Fixed-word content-free refusal; carries no source content."""


@dataclass(frozen=True)
class WorkerObservation:
    """Privately observed worker facts supplied by the serving runtime.

    A bounded declaration, not a connection: ``running`` is running
    reachability and ``warmed`` is the verified warmed status, kept as
    explicit typed distinctions. ``epoch`` binds the observation to
    the dispatch epoch the serving runtime declares.

    ``observed_tokenizer_definition_fingerprint`` is the full native
    definition fingerprint the running worker reports; revision text
    alone cannot establish the exact native definition accepted by the
    wire, so the expected full native definition fingerprint stays on
    the trusted serving scope side and must equal the observed one
    for readiness.
    """

    profile: str
    model_revision: str
    model_artifact_sha256: str | None
    tokenizer_revision: str | None
    observed_tokenizer_definition_fingerprint: str | None
    epoch: int
    running: bool
    warmed: bool


@dataclass(frozen=True)
class TrustedServingScope:
    """The explicitly trusted current serving scope supplied by the
    serving runtime independently of the records under review.

    One scope binds the approved gate pair: the selected profile, the
    exact code and runtime identities under review, the pinned
    artifact and the expected full native tokenizer definition
    fingerprint. An older runtime or code under the same selector, or
    a reused model revision with different pinned bytes, is
    distinguished by these bindings.
    """

    profile: str
    code_identity: str
    runtime_identity: str
    artifact_sha256: str
    tokenizer_definition_fingerprint: str


def _canonical_scope_identity(scope):
    """The versioned canonical serving-scope identity: the SHA-256 of
    the canonical JSON array of the five exact scope fields in fixed
    order, prefixed with the version marker. Each field is an
    escaped JSON string, so no field value can be confused with the
    array structure or with another field."""
    canonical = json.dumps((scope.profile, scope.code_identity,
                            scope.runtime_identity, scope.artifact_sha256,
                            scope.tokenizer_definition_fingerprint),
                           ensure_ascii=True, separators=(',', ':'))
    return (_SCOPE_IDENTITY_PREFIX
            + hashlib.sha256(canonical.encode('utf-8')).hexdigest())


def scope_identity(profile, code_identity, runtime_identity,
                   artifact_sha256, tokenizer_definition_fingerprint):
    """Compute the canonical serving-scope identity from the exact
    scope fields; the fields are validated exactly like a trusted
    scope declaration before the identity is issued."""
    scope = TrustedServingScope(profile, code_identity, runtime_identity,
                                artifact_sha256,
                                tokenizer_definition_fingerprint)
    _validate_scope(scope)
    return _canonical_scope_identity(scope)


@dataclass(frozen=True)
class ProfileIdentity:
    """One selected configured profile: identity only, no readiness
    claim."""

    name: str
    purpose: str
    device: str
    dtype: str


@dataclass(frozen=True)
class SelectionReport:
    """Bounded selection outcome: the configured identity reported
    separately from readiness, or a fixed-word reason."""

    status: str
    rerank: ProfileIdentity | None
    query: ProfileIdentity | None
    reason: str | None


@dataclass(frozen=True)
class ReadinessAssessment:
    """Bounded readiness outcome over the configured identity: fixed
    word reasons, the explicit running/warmed typed distinctions and
    the reused manifest qualification outcome."""

    status: str
    reasons: tuple[str, ...]
    running: bool | None
    warmed: bool | None
    qualification: str
    qualification_issues: tuple[str, ...]


@dataclass(frozen=True)
class ProfileReadinessReport:
    """The full bounded adapter report: configured selection plus the
    readiness assessment when the selection is usable."""

    selection: SelectionReport
    readiness: ReadinessAssessment | None


def _identity(profile: ProfileConfig) -> ProfileIdentity:
    return ProfileIdentity(profile.name, profile.purpose.value,
                           profile.device.value, profile.dtype.value)


def _selector(name):
    if type(name) is not str or not 1 <= len(name) <= _MAX_NAME:
        raise ReadinessError('selector malformed')
    return name


def _select_one(config, name, purpose):
    """Select one named profile and validate the existing
    purpose/device/precision constraints for the required purpose."""
    profile = next((item for item in config.profiles if item.name == name), None)
    if profile is None:
        return None, SELECTION_UNAVAILABLE, 'profile missing'
    if profile.purpose is not purpose:
        return None, SELECTION_INVALID, 'purpose mismatch'
    if (profile.device, profile.dtype) not in ALLOWED_PROFILE_SHAPE[purpose]:
        return None, SELECTION_INVALID, 'shape mismatch'
    return profile, SELECTION_SELECTED, None


def select_profiles(config, rerank_profile=DEFAULT_RERANK_PROFILE,
                    query_profile=DEFAULT_QUERY_PROFILE) -> SelectionReport:
    """Select the named online reranker and resident query profile from
    the existing configuration.

    Pure and bounded: no readiness claim is made; the configured
    identity is reported separately from readiness. A missing profile
    yields the bounded unavailable outcome; a different-purpose or
    malformed selector yields the bounded invalid outcome.
    """
    try:
        if type(config) is not RaggedizedConfig:
            return SelectionReport(SELECTION_INVALID, None, None, 'config malformed')
        rerank_name = _selector(rerank_profile)
        query_name = _selector(query_profile)
    except ReadinessError:
        return SelectionReport(SELECTION_INVALID, None, None, 'selector malformed')
    rerank, rerank_status, rerank_reason = _select_one(
        config, rerank_name, ProfilePurpose.ONLINE_RERANK)
    query, query_status, query_reason = _select_one(
        config, query_name, ProfilePurpose.ONLINE_QUERY_EMBEDDING)
    if rerank_status != SELECTION_SELECTED or query_status != SELECTION_SELECTED:
        combined = (SELECTION_UNAVAILABLE
                    if SELECTION_UNAVAILABLE in (rerank_status, query_status)
                    else SELECTION_INVALID)
        reason = rerank_reason if rerank_status != SELECTION_SELECTED else query_reason
        return SelectionReport(combined, None, None, reason)
    return SelectionReport(SELECTION_SELECTED, _identity(rerank), _identity(query),
                           None)


def _validate_observation(worker):
    """Bound the observation declaration; typed distinction between an
    absent observation and a malformed one."""
    if worker is None:
        return
    if type(worker) is not WorkerObservation:
        raise ReadinessError('observation malformed')
    if (type(worker.profile) is not str
            or not 1 <= len(worker.profile) <= _MAX_NAME):
        raise ReadinessError('observation malformed')
    if (type(worker.model_revision) is not str
            or not 1 <= len(worker.model_revision) <= _MAX_REVISION):
        raise ReadinessError('observation malformed')
    if (worker.model_artifact_sha256 is not None
            and (type(worker.model_artifact_sha256) is not str
                 or _HEX64.fullmatch(worker.model_artifact_sha256) is None)):
        raise ReadinessError('observation malformed')
    if (worker.tokenizer_revision is not None
            and (type(worker.tokenizer_revision) is not str
                 or not 1 <= len(worker.tokenizer_revision) <= _MAX_REVISION)):
        raise ReadinessError('observation malformed')
    fingerprint = worker.observed_tokenizer_definition_fingerprint
    if (fingerprint is not None
            and (type(fingerprint) is not str
                 or _FINGERPRINT.fullmatch(fingerprint) is None)):
        raise ReadinessError('observation malformed')
    if (type(worker.epoch) is not int or type(worker.epoch) is bool
            or worker.epoch < 0):
        raise ReadinessError('observation malformed')
    if type(worker.running) is not bool or type(worker.warmed) is not bool:
        raise ReadinessError('observation malformed')


def _validate_scope(scope):
    """Bound the trusted serving scope declaration; typed distinction
    between an absent scope and a malformed one."""
    if scope is None:
        return
    if type(scope) is not TrustedServingScope:
        raise ReadinessError('serving scope malformed')
    if (type(scope.profile) is not str
            or not 1 <= len(scope.profile) <= _MAX_NAME):
        raise ReadinessError('serving scope malformed')
    for identity in (scope.code_identity, scope.runtime_identity):
        if (type(identity) is not str
                or not 1 <= len(identity) <= _MAX_REVISION):
            raise ReadinessError('serving scope malformed')
    if (type(scope.artifact_sha256) is not str
            or _HEX64.fullmatch(scope.artifact_sha256) is None):
        raise ReadinessError('serving scope malformed')
    if (type(scope.tokenizer_definition_fingerprint) is not str
            or _FINGERPRINT.fullmatch(scope.tokenizer_definition_fingerprint)
            is None):
        raise ReadinessError('serving scope malformed')


def _gate_reasons(scope, gate_evidence, manifest):
    """Bind the explicit named gate facts to the explicitly trusted
    current serving scope and the pinned identity under review; return
    the fixed word reasons."""
    if gate_evidence is not None and type(gate_evidence) is not dict:
        raise ReadinessError('gate evidence malformed')
    if scope is None:
        return [f'{gate_id} gate evidence unbound'
                for gate_id in REQUIRED_GATE_IDS]
    if gate_evidence is None:
        return [f'{gate_id} gate evidence missing'
                for gate_id in REQUIRED_GATE_IDS]
    reasons = []
    for gate_id in REQUIRED_GATE_IDS:
        record = gate_evidence.get(gate_id)
        if record is None:
            reasons.append(f'{gate_id} gate evidence missing')
            continue
        if type(record) is not QualificationRecord:
            reasons.append(f'{gate_id} gate evidence malformed')
            continue
        if record.test_name != gate_id:
            reasons.append(f'{gate_id} gate evidence mismatch')
        if record.mode != 'live':
            reasons.append(f'{gate_id} gate evidence mock')
        if record.status != 'pass':
            reasons.append(f'{gate_id} gate evidence failed')
        if record.model_scope != manifest.lock.revision:
            reasons.append(f'{gate_id} gate evidence unbound')
        if record.runtime_scope != _canonical_scope_identity(scope):
            reasons.append('serving scope identity mismatch')
        if record.code_scope != scope.code_identity:
            reasons.append('serving scope code mismatch')
    return reasons


def assess_readiness(manifest, worker, rerank_profile_name, expected_epoch,
                     gate_evidence, serving_scope):
    """Assess observed readiness over the selected configured identity.

    Requires a matching running and warmed worker, matching model and
    native tokenizer identities, and applicable actual qualification
    observations with an approved model lock. Reuses
    ModelManifest.evaluate and its role/license/identity checks; any
    mock, missing, failed, unbound or pending qualification remains
    unready. The fixed word reasons preserve the explicit typed
    distinctions for running reachability and verified warmed status.

    Additionally requires explicit passing live evidence for both
    existing RERANK-01 and V100-MEM-01 gates, supplied by the trusted
    runtime as explicit named gate facts and bound to the exact
    explicitly trusted current serving scope: the scope carries the
    selected profile, the exact code and runtime identities under
    review, the pinned artifact and the expected full native tokenizer
    definition fingerprint; each gate fact must match its code scope
    and bind to the entire scope through the versioned canonical
    serving-scope identity (the record's runtime_scope equals the
    identity derived from all five scope fields), so the same code and
    runtime labels over a changed artifact or definition no longer
    authorize the pair. ModelManifest.evaluate keeps the license, pin
    and revision checks, so an older runtime or code under the same
    selector, or a reused model revision with different pinned bytes,
    is distinguished. Requires the worker's observed full native
    tokenizer definition fingerprint to equal the scope's, and binds
    the worker to the exact approved model identity. An absent scope
    keeps the ready status unready; a malformed scope takes the
    content-free refusal.
    """
    if type(manifest) is not ModelManifest:
        raise ReadinessError('manifest malformed')
    _validate_observation(worker)
    _validate_scope(serving_scope)
    reasons = []
    qualification, qualification_issues = manifest.evaluate()
    if manifest.lock.role != RERANKER_ROLE:
        reasons.append('manifest role mismatch')
    if worker is None:
        reasons.append('worker not observed')
        running = warmed = None
    else:
        running = worker.running
        warmed = worker.warmed
        if worker.epoch != expected_epoch:
            reasons.append('observation epoch mismatch')
        if worker.profile != rerank_profile_name:
            reasons.append('worker profile mismatch')
        if not worker.running:
            reasons.append('worker not running')
        if not worker.warmed:
            reasons.append('worker not warmed')
        if worker.model_revision != manifest.lock.revision:
            reasons.append('model identity mismatch')
        if worker.model_artifact_sha256 != manifest.lock.artifact_sha256:
            reasons.append('artifact identity mismatch')
        if worker.tokenizer_revision != manifest.lock.tokenizer_revision:
            reasons.append('tokenizer identity mismatch')
        if (serving_scope is not None
                and worker.observed_tokenizer_definition_fingerprint
                != serving_scope.tokenizer_definition_fingerprint):
            reasons.append('tokenizer definition mismatch')
    if qualification != 'qualified':
        reasons.append('qualification unqualified')
    if serving_scope is None:
        reasons.append('serving scope missing')
    else:
        if serving_scope.profile != rerank_profile_name:
            reasons.append('serving scope profile mismatch')
        if serving_scope.artifact_sha256 != manifest.lock.artifact_sha256:
            reasons.append('serving scope artifact mismatch')
    reasons.extend(_gate_reasons(serving_scope, gate_evidence, manifest))
    status = READINESS_READY if not reasons else READINESS_UNREADY
    return ReadinessAssessment(status, tuple(dict.fromkeys(reasons)), running,
                               warmed, qualification,
                               tuple(qualification_issues))


def assess_profile_readiness(config, manifest, worker, *,
                             rerank_profile=DEFAULT_RERANK_PROFILE,
                             query_profile=DEFAULT_QUERY_PROFILE,
                             expected_epoch=0,
                             gate_evidence=None,
                             serving_scope=None):
    """The full bounded adapter report over in-memory trusted inputs.

    Selects the named online reranker and resident query profile
    (configured identity reported separately), then assesses observed
    readiness against the role-matched manifest and the observed
    worker facts bound to the dispatch epoch, the explicitly trusted
    current serving scope and the explicit named gate facts for both
    existing RERANK-01 and V100-MEM-01 gates. The dispatch epoch,
    observation and serving scope checks run before selection, so the
    public adapter covers them even when the selection fails. Pure: no
    connection or resource is opened. Raises the fixed-word
    ReadinessError for a malformed dispatch epoch, observation,
    serving scope, manifest or gate evidence container; the malformed
    config and selector outcomes stay bounded and reported.
    """
    if (type(expected_epoch) is not int or type(expected_epoch) is bool
            or expected_epoch < 0):
        raise ReadinessError('epoch malformed')
    _validate_observation(worker)
    _validate_scope(serving_scope)
    selection = select_profiles(config, rerank_profile, query_profile)
    if selection.status != SELECTION_SELECTED:
        return ProfileReadinessReport(selection, None)
    readiness = assess_readiness(manifest, worker, selection.rerank.name,
                                 expected_epoch, gate_evidence, serving_scope)
    return ProfileReadinessReport(selection, readiness)
