"""Private, borrowed pinned query composition; not an authentication boundary."""

from dataclasses import asdict, dataclass, field
import hashlib
import json
import math
import os
import re
import time

from . import derived_store, provenance_records as records, query_embedding
from . import raw_dense_search as dense, raw_hybrid_search as hybrid
from . import raw_lexical_search as lexical, raw_snapshot_manifest as manifest
from . import raw_snapshot_pin as pin, raw_snapshot_publication as publication
from . import raw_snapshot_files as files, raw_snapshot_selection as selection
from . import raw_snapshot_catalog as catalog
from . import rerank_candidate_projection as projection
from . import native_tokenizers as native
from . import private_policy_request
from . import rerank_pair_admission as admission
from . import rerank_local_transport as rlt
from . import rerank_pair_request as rpr
from . import rerank_profile_readiness as rro
from . import rerank_result_ordering as ordering
from . import rerank_wire as rw
from .config import DegradationPolicy, RaggedizedConfig
from .schema import ModelManifest
from .source_admission import OriginalStore
from .private_online_request import MAX_PRODUCT_CHARS


_NO_POLICY_ADMISSION = object()
_MAX_QUERY_DURATION_NS = 120_000_000_000


class PinnedQueryError(ValueError):
    """Content-free refusal of the entire query."""


class ScopeUnavailableError(PinnedQueryError):
    """An affected readable scope cannot be queried."""


class _RetainedRerankWorkerUnavailable(PinnedQueryError):
    """Fixed-end scoring observed local connect unavailability or a changed listener."""

    def __init__(self):
        super().__init__("pinned query refused")


class _Unavailable(Exception):
    pass


@dataclass(frozen=True, slots=True)
class QueryAdmission:
    snapshot_id: str
    core_sha256: str
    question_sha256: str
    operation: str = "search"


@dataclass(frozen=True, slots=True)
class QueryAuthority:
    epoch: str
    grants: records.Grants
    restrictions: records.Restrictions | None
    unavailable_partitions: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class PinnedQueryResult:
    snapshot_id: str
    generation: int
    pointer_bytes: bytes
    question_sha256: str
    query_payload_sha256: str
    query_execution_fingerprint: str
    authority_sha256: str
    policy_epoch: str
    hybrid: hybrid.HybridResult
    execution_origin: str = "SUPPLIED_UNVERIFIED"
    authorization_status: str = "SUPPLIED_POLICY_PROVIDER_ONLY"
    qualification: str = "NOT_QUALIFIED"


@dataclass(frozen=True, slots=True)
class RetainedEnrichedProjection:
    query: PinnedQueryResult
    projection: projection.RerankCandidateProjection


@dataclass(frozen=True, slots=True)
class RetainedRerankControls:
    """Trusted rerank collaborators for one private retained query.  The
    dispatch effect is supplied by the trusted internal composition;
    request data selects or supplies no collaborator."""

    definition: native.Definition
    runtime: native.Runtime
    limit: int
    request_id: str
    model_fingerprint: str
    dispatch: object
    policy: DegradationPolicy | None = None


@dataclass(frozen=True, slots=True)
class RetainedQueryTiming:
    """Same-process durations for one retained request and snapshot.

    Retrieval covers the retained kernel through candidate projection.
    Reranking starts at that boundary, covering native pair preparation
    and the nonempty worker exchange through the validated result join.
    An empty or RRF-only stage has no reranking duration. Worker-reported
    metrics stay on the stage result; final release checks follow both
    timed periods.
    """

    request_id: str
    snapshot_id: str
    retrieval_ns: int
    reranking_ns: int | None

    def is_valid_for(self, request_id: str, snapshot_id: str) -> bool:
        """Check exact identity and the shared whole-query duration bound."""
        return (
            type(self.request_id) is type(request_id) is str
            and 1 <= len(self.request_id) <= 128
            and self.request_id == request_id
            and type(snapshot_id) is str
            and _hex(self.snapshot_id, "sha256:")
            and self.snapshot_id == snapshot_id
            and type(self.retrieval_ns) is int
            and 0 <= self.retrieval_ns <= _MAX_QUERY_DURATION_NS
            and (
                self.reranking_ns is None
                or (
                    type(self.reranking_ns) is int
                    and 0 <= self.reranking_ns <= _MAX_QUERY_DURATION_NS - self.retrieval_ns
                )
            )
        )


@dataclass(frozen=True, slots=True)
class RetainedRerankResult:
    """The preserved ordinary result, the private projection, the
    strict pair request or the distinct empty interaction, the typed
    wire response and the ordered per-request result, both absent for
    the empty interaction."""

    query: PinnedQueryResult
    projection: projection.RerankCandidateProjection
    pair_request: rpr.SourceOwnedPairRequest | rpr.EmptySourceOwnedPairRequest
    response: rw.RerankWireExecuted | rw.RerankWireRefusal | None
    ordered: ordering.OrderedRerankResult | ordering.RrfOnlyResult | None
    query_timing: RetainedQueryTiming | None = field(
        default=None, repr=False, compare=False, hash=False,
    )


@dataclass(frozen=True, slots=True)
class RetainedRerankRuntime:
    """The validated retained rerank runtime facts prepared once under
    the trusted startup end.

    The existing profile readiness report over the verified selected
    manifest artifact, the actual bounded warmed observation taken on
    the bound private local client by its fixed-end readiness method,
    and the wire identity block tied to the exact native tokenizer
    definition.  No request identity is held here: each accepted
    request binds its own trusted server request identity and original
    end through the private binding operation, which performs zero
    socket or model work."""

    definition: native.Definition
    runtime: native.Runtime
    limit: int
    model_fingerprint: str
    artifact_sha256: str
    client: rlt.RerankLocalClient
    profile: rro.ProfileReadinessReport
    worker: rlt.RerankReadiness
    policy: DegradationPolicy | None = None


@dataclass(frozen=True, slots=True)
class RetainedRerankComposition:
    """The fixed bound state of the normal path for one private
    retained query.

    Prepared by the fixed trusted setup: the existing profile
    readiness report (the selected rerank profile over the qualified
    warmed worker bound to the exact serving scope and both named
    gate facts), the actual bounded warmed observation taken on the
    bound private local client, and the wire identity block tied to
    the verified selected manifest artifact (the consistent sha256
    representation) and the exact native tokenizer definition.  The
    bound client performs both the setup observation and the
    subsequent dispatch; the approved dispatch is the actual bounded
    client exchange under the one absolute query end supplied by the
    guarded kernel.  Request data supplies no collaborator."""

    definition: native.Definition
    runtime: native.Runtime
    limit: int
    request_id: str
    model_fingerprint: str
    artifact_sha256: str
    client: rlt.RerankLocalClient
    profile: rro.ProfileReadinessReport
    worker: rlt.RerankReadiness
    policy: DegradationPolicy | None = None


@dataclass(frozen=True, slots=True)
class RetainedRerankCompositionResult:
    """The normal caller surface: the ordered retrieval evidence and
    the bounded stage result - the labeled RERANKED per-request result
    with the observed worker identity and the observed timings, the
    distinct labeled RRF-only admitted prefix with the fixed reason,
    or the absent stage for the distinct empty interaction.  The
    private projection, the wire request and the rendered pair material
    stay internal."""

    query: PinnedQueryResult
    stage: ordering.OrderedRerankResult | ordering.RrfOnlyResult | None
    query_timing: RetainedQueryTiming | None = field(
        default=None, repr=False, compare=False, hash=False,
    )


def _monotonic_elapsed_ns(start: int, end: int) -> int | None:
    if type(start) is int and type(end) is int and 0 <= start <= end:
        return end - start
    return None


def _check(value):
    if not value:
        raise ValueError


def _hex(value, prefix=""):
    return (
        type(value) is str and re.fullmatch(re.escape(prefix) + r"[0-9a-f]{64}", value) is not None
    )


def _strict_utf8(value):
    try:
        value.encode("utf-8", "strict")
    except UnicodeEncodeError:
        return False
    return True


def _check_product(product):
    """The exact strict UTF-8 product bound established by the typed
    request owner: the admitted product is a nonempty str within the
    retained metadata narrowing's 256 character bound (the request
    owner's MAX_PRODUCT_CHARS) that is strictly UTF-8 encodable; an
    omitted product stays None.  The refusal is content-free and
    retains no original exception."""
    _check(product is None or (
        type(product) is str
        and 1 <= len(product) <= MAX_PRODUCT_CHARS
        and _strict_utf8(product)))


def search_pinned_data(
    originals,
    derived,
    store_root,
    pin_owner,
    encoder,
    text,
    authorization_provider,
    *,
    dense_k=60,
    lexical_k=60,
    partition_cap=60,
    k=60,
    deadline_ms=120000,
    trace=False,
):
    """Borrow active owners for one query; caller retains exclusive lifetime ownership."""
    try:
        return _search(
            originals,
            derived,
            store_root,
            pin_owner,
            encoder,
            text,
            authorization_provider,
            dense_k,
            lexical_k,
            partition_cap,
            k,
            deadline_ms,
            trace,
        )
    except _Unavailable:
        raise ScopeUnavailableError("query scope unavailable") from None
    except Exception:
        raise PinnedQueryError("pinned query refused") from None


def _search(
    originals, derived, root, owner, encoder, text, provider, dk, lk, cap, k, deadline_ms, trace
):
    _check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
    end = time.monotonic() + deadline_ms / 1000

    def remaining():
        ms = math.floor((end - time.monotonic()) * 1000)
        _check(ms > 0)
        return ms

    _check(type(originals) is OriginalStore and type(derived) is derived_store.Store)
    publication._path_check(root)
    _check(len(root[1:].split("/")) <= 64)
    _check(
        type(owner) is pin.PinOwner
        and owner.state == "ACTIVE"
        and owner.op.path == root
        and owner.originals is originals
        and owner.derived is derived
    )
    _check(type(encoder) is query_embedding.ResidentQueryEncoder and encoder._state == "open")
    _check(callable(provider) and type(trace) is bool)
    _check(all(type(v) is int and 1 <= v <= 60 for v in (dk, lk, cap, k)))
    query_embedding._query(text)
    question_sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    remaining()
    captured = owner.check(deadline_ms=remaining())
    remaining()
    _check(type(captured) is pin.PinData)
    pointer, data = captured.pointer, captured.data
    _check(type(pointer) is selection.Pointer and type(data) is files.BoundSnapshotData)
    parsed = manifest.parse(data.core_bytes)
    remaining()
    _check(
        parsed.snapshot_id == data.snapshot_id == pointer.snapshot_id
        and hashlib.sha256(data.core_bytes).hexdigest() == pointer.core_sha256
    )
    embedding = json.loads(data.core_bytes)["embedding"]
    admission = QueryAdmission(pointer.snapshot_id, pointer.core_sha256, question_sha)
    entries = data.membership.entries
    partitions = {entry.partition_id for entry in entries}

    def policy(boundary):
        remaining()
        value = provider(boundary, admission)
        remaining()
        _check(type(value) is QueryAuthority and _hex(value.epoch))
        grants, restrictions = lexical._authority(value.grants, value.restrictions)
        _check(grants is not None)
        unavailable = value.unavailable_partitions
        _check(type(unavailable) is tuple and len(unavailable) <= 128)
        _check(all(_hex(item, "sha256:") for item in unavailable))
        _check(tuple(sorted(set(unavailable))) == unavailable and set(unavailable) <= partitions)
        authority_hash = lexical._authority_hash(grants, restrictions)
        remaining()
        return value.epoch, grants, restrictions, unavailable, authority_hash

    def check_pin():
        remaining()
        _check(owner.check(deadline_ms=remaining()) == captured)
        remaining()

    first = policy("before_encode")
    for entry in entries:
        remaining()
        if entry.partition_id in first[3]:
            scope = records.admit_record("Scope", entry.scope_bytes)
            if records.reader_allows(scope, first[1], first[2]):
                raise _Unavailable()
    check_pin()
    remaining()
    encoded = encoder.encode_query(text)
    remaining()
    _check(
        type(encoded) is query_embedding.QueryEmbedding
        and type(encoded.payload) is bytes
        and len(encoded.payload) == 4096
        and _hex(encoded.payload_sha256)
        and hashlib.sha256(encoded.payload).hexdigest() == encoded.payload_sha256
        and _hex(encoded.space_id)
        and _hex(encoded.definition_fingerprint, "sha256:")
        and _hex(encoded.query_policy_id)
        and _hex(encoded.execution_fingerprint, "sha256:")
    )
    execution = encoded.execution_fingerprint[7:]
    _check(
        (encoded.space_id, encoded.definition_fingerprint, encoded.query_policy_id, execution)
        == (
            embedding["space_id"],
            embedding["definition_fingerprint"],
            embedding["query_policy_fingerprint"],
            embedding["query_execution_fingerprint"],
        )
    )

    def same_policy(boundary):
        fresh = policy(boundary)
        _check((fresh[0], fresh[3], fresh[4]) == (first[0], first[3], first[4]))

    same_policy("before_retrieval")
    check_pin()
    result = hybrid.search(
        originals,
        derived,
        root,
        pointer.snapshot_id,
        text,
        encoded.payload,
        query_space_id=encoded.space_id,
        query_definition_fingerprint=encoded.definition_fingerprint,
        query_policy_id=encoded.query_policy_id,
        query_execution_fingerprint=execution,
        grants=first[1],
        restrictions=first[2],
        dense_k=dk,
        lexical_k=lk,
        partition_cap=cap,
        k=k,
        deadline_ms=remaining(),
        trace=trace,
    )
    remaining()
    _check(
        type(result) is hybrid.HybridResult
        and (
            result.snapshot_id,
            result.query_text_sha256,
            result.query_payload_sha256,
            result.authority_sha256,
            result.query_origin,
            result.qualification,
        )
        == (
            pointer.snapshot_id,
            question_sha,
            encoded.payload_sha256,
            first[4],
            "SUPPLIED_UNVERIFIED",
            "NOT_QUALIFIED",
        )
    )
    for part, cls in ((result.dense, dense.DenseTrace), (result.lexical, lexical.LexicalTrace)):
        t = part.trace
        if trace:
            _check(
                type(t) is cls
                and (t.input_origin, t.qualification, t.authorization_status, t.execution_status)
                == (
                    "SUPPLIED_UNVERIFIED",
                    "NOT_QUALIFIED",
                    "SUPPLIED_SCOPE_CHECKS_ONLY",
                    "NOT_ATTESTED",
                )
            )
        else:
            _check(t is None)
    check_pin()
    same_policy("before_return")
    output = PinnedQueryResult(
        pointer.snapshot_id,
        pointer.generation,
        pointer.pointer_bytes,
        question_sha,
        encoded.payload_sha256,
        execution,
        first[4],
        first[0],
        result,
    )
    remaining()
    return output


def search_retained_enriched_data(
    originals,
    derived,
    store_root,
    pin_owner,
    encoder,
    text,
    authorization_provider,
    *,
    dense_k=60,
    lexical_k=60,
    partition_cap=60,
    k=60,
    deadline_ms=120000,
):
    """Fixed private retained enriched query; borrows one active held
    enriched pin and the exact opened resident CPU encoder.  The caller
    retains exclusive lifetime ownership; this grants no query authority."""
    try:
        return _search_retained_enriched(
            originals,
            derived,
            store_root,
            pin_owner,
            encoder,
            text,
            authorization_provider,
            dense_k,
            lexical_k,
            partition_cap,
            k,
            deadline_ms,
        )
    except _Unavailable:
        raise ScopeUnavailableError("query scope unavailable") from None
    except Exception:
        raise PinnedQueryError("pinned query refused") from None


def search_retained_enriched_projection_data(
    originals,
    derived,
    store_root,
    pin_owner,
    encoder,
    text,
    authorization_provider,
    *,
    dense_k=60,
    lexical_k=60,
    partition_cap=60,
    k=60,
    deadline_ms=120000,
    pair_cap=projection.DEFAULT_PAIR_CAP,
):
    """Fixed private retained enriched query with the bounded rerank
    candidate projection; borrows one active held enriched pin and the
    exact opened resident CPU encoder.  The caller retains exclusive
    lifetime ownership; this grants no query authority."""
    try:
        result, projection_value = _search_retained_enriched(
            originals,
            derived,
            store_root,
            pin_owner,
            encoder,
            text,
            authorization_provider,
            dense_k,
            lexical_k,
            partition_cap,
            k,
            deadline_ms,
            project=True,
            pair_cap=pair_cap,
        )
        return RetainedEnrichedProjection(result, projection_value)
    except _Unavailable:
        raise ScopeUnavailableError("query scope unavailable") from None
    except Exception:
        raise PinnedQueryError("pinned query refused") from None


def _search_retained_rerank_data(
    originals,
    derived,
    store_root,
    pin_owner,
    encoder,
    text,
    authorization_provider,
    *,
    dense_k=60,
    lexical_k=60,
    partition_cap=60,
    k=60,
    deadline_ms=120000,
    pair_cap=projection.DEFAULT_PAIR_CAP,
    controls,
    end=None,
    product=None,
    policy_admission=_NO_POLICY_ADMISSION,
):
    """Fixed private retained query with the bounded rerank kernel; the
    same held pin, selected original candidate prefix and current
    authorization as the fixed retained-query flow, with the private
    projection, the strict source-owned pair request, the typed wire
    response and the ordered per-request result.  The trusted controls
    supply the native tokenizer identity, the protected expected model
    identity, the request identity and the private dispatch effect;
    request data supplies no collaborator.  The typed owner's optional
    exact product, admitted earlier through the exact strict UTF-8
    product bound established by the typed request owner, is carried
    unchanged through the same owned end into the reviewed private
    product hybrid path over the same held catalog when present; a
    failed product composition refuses and cannot select the
    unfiltered path, and an omitted product preserves the existing
    normal call shape, the established unfiltered query identity and
    the shared lifecycle.  The one absolute query end is carried
    through the native pair admission and the rerank request; the full
    held pin and the same current policy revalidate
    before the native pair exposure, immediately before the actual
    nonempty dispatch effect and after the last full pin revalidation
    before the detached result is released; the strict response
    validation and result ordering complete before that release check.
    An empty result has no pair or rerank effect.  The caller retains
    exclusive lifetime ownership; this grants no query authority."""
    try:
        _check(type(controls) is RetainedRerankControls)
        _check(callable(controls.dispatch))
        _check(controls.policy is None or type(controls.policy) is DegradationPolicy)
        return _search_retained_enriched(
            originals,
            derived,
            store_root,
            pin_owner,
            encoder,
            text,
            authorization_provider,
            dense_k,
            lexical_k,
            partition_cap,
            k,
            deadline_ms,
            project=True,
            pair_cap=pair_cap,
            rerank=controls,
            end=end,
            product=product,
            policy_admission=policy_admission,
        )
    except _RetainedRerankWorkerUnavailable:
        raise
    except _Unavailable:
        raise ScopeUnavailableError("query scope unavailable") from None
    except Exception:
        raise PinnedQueryError("pinned query refused") from None


def _search_retained_rerank_data_fixed_end(
    originals,
    derived,
    store_root,
    pin_owner,
    encoder,
    text,
    authorization_provider,
    *,
    end,
    dense_k=60,
    lexical_k=60,
    partition_cap=60,
    k=60,
    pair_cap=projection.DEFAULT_PAIR_CAP,
    composition,
    product=None,
    policy_admission=_NO_POLICY_ADMISSION,
):
    """Bounded internal caller-owned absolute end for the existing
    normal retained rerank query: the caller pre-establishes the exact
    absolute monotonic end before any pin/read/model work, and the
    exact finite float end and the remaining budget within the
    existing whole-request ceiling are admitted before the bound-state
    validation and any kernel observation, so an expired or malformed
    end starts no work.  The typed owner's optional exact product is
    admitted here, before the bound-state validation and any policy,
    model or catalog work, through the exact strict UTF-8 product
    bound established by the typed request owner, and is carried
    unchanged with the same exact end into the reviewed private
    product hybrid path over the same held catalog when present; a
    failed product composition refuses and cannot select the
    unfiltered path, and an omitted product preserves the existing
    normal call shape, the established unfiltered query identity and
    the shared lifecycle.  The same exact end is carried unchanged
    through the real current policy observations, the retained
    catalog, the CPU query encoding, the native pair admission, the
    rerank transport and the final release, with no relative reset:
    the model stages may narrow their own sub-budget, and a late
    usable result cannot extend the enclosing request or release a
    detached success. An online policy admission is checked against
    that end and carried into the resident encoder with the identity
    from the held core. The same nominal pin, observed policy, staged
    candidate and returned query contract are retained, and the
    current relative entry keeps its supported bounds and behavior.
    The fixed-end, product and bound-state input admission completes
    before the delegation; the shared entry's existing typed result
    or refusal is preserved, including the typed local worker connect
    outcome from the bound dispatch.  The caller
    retains exclusive lifetime ownership; this grants no
    query authority."""
    try:
        if type(end) is not float or not math.isfinite(end):
            raise ValueError
        if not 0.0 < end - time.monotonic() <= 120000 / 1000.0:
            raise ValueError
        _check_retained_policy_admission(policy_admission, end)
        _check_product(product)
        controls = _normal_rerank_controls(composition, observe_worker_unavailable=True)
    except Exception:
        raise PinnedQueryError("pinned query refused") from None
    result = _search_retained_rerank_data(
        originals,
        derived,
        store_root,
        pin_owner,
        encoder,
        text,
        authorization_provider,
        dense_k=dense_k,
        lexical_k=lexical_k,
        partition_cap=partition_cap,
        k=k,
        pair_cap=pair_cap,
        controls=controls,
        end=end,
        product=product,
        policy_admission=policy_admission,
    )
    return RetainedRerankCompositionResult(result.query, result.ordered, result.query_timing)


def prepare_retained_rerank_composition(
    client,
    config,
    manifest,
    worker,
    *,
    expected_epoch,
    gate_evidence,
    serving_scope,
    definition,
    runtime,
    limit,
    request_id,
    rerank_profile=rro.DEFAULT_RERANK_PROFILE,
    query_profile=rro.DEFAULT_QUERY_PROFILE,
    policy=None,
):
    """The separately scoped fixed trusted setup for the normal
    retained rerank path.

    Runs the existing profile readiness assessment over the manifest,
    the exact serving scope, the current epoch, the trusted worker
    observation and both named gate facts; only over a selected
    profile and a ready assessment does it take the actual bounded
    warmed observation on the same fixed client.  The wire model
    fingerprint is the consistent sha256 representation of the
    verified selected manifest artifact, and the wire tokenizer
    fingerprint is bound to that verified serving scope and the
    actual native definition.  The returned bound state carries the
    fixed client for the subsequent dispatch; the query itself keeps
    zero per-query socket activity for empty retrieval."""
    try:
        return _prepare_retained_rerank_composition(
            client, config, manifest, worker, expected_epoch,
            gate_evidence, serving_scope, definition, runtime, limit,
            request_id, rerank_profile, query_profile, policy,
        )
    except Exception:
        raise PinnedQueryError("pinned query refused") from None


def _check_retained_rerank_request_identity(request_id):
    """The established request-identity bound shared by the direct
    preparation and the private per-request binding: the exact
    nonempty string within the 128 character bound; a missing or
    malformed identity refuses."""
    _check(type(request_id) is str and 1 <= len(request_id) <= 128)


def _validate_retained_rerank_trusted_inputs(
    client, config, manifest, worker, expected_epoch, gate_evidence,
    serving_scope, definition, runtime, limit, policy,
    rerank_profile, query_profile,
):
    """The shared trusted-input qualification over the inputs common
    to the existing direct preparation and the once-only startup
    preparation.

    The exact trusted-input types and the prepared-runtime limit under
    the same exact positive integer rule, then the existing enabled
    profile contract over the trusted inputs: a profile that requires
    reranking stays unready without a qualified warmed worker.  The
    qualified report is returned for the shared warmed observation and
    wire identity binding."""
    _check(type(client) is rlt.RerankLocalClient)
    _check(type(config) is RaggedizedConfig)
    _check(type(manifest) is ModelManifest)
    _check(type(expected_epoch) is int and type(expected_epoch) is not bool
           and expected_epoch >= 0)
    _check(type(gate_evidence) is dict)
    _check(type(definition) is native.Definition)
    _check(type(runtime) is native.Runtime)
    _check(type(limit) is int and type(limit) is not bool and limit >= 1)
    _check(policy is None or type(policy) is DegradationPolicy)
    report = rro.assess_profile_readiness(
        config, manifest, worker, rerank_profile=rerank_profile,
        query_profile=query_profile, expected_epoch=expected_epoch,
        gate_evidence=gate_evidence, serving_scope=serving_scope,
    )
    _check(type(report) is rro.ProfileReadinessReport)
    _check(
        report.selection.status == rro.SELECTION_SELECTED
        and report.selection.rerank is not None
        and report.readiness is not None
        and report.readiness.status == rro.READINESS_READY
    )
    return report


def _bind_retained_rerank_identity(
    worker_observation, manifest, serving_scope, definition
):
    """The shared warmed-observation and wire identity binding over a
    qualified profile readiness report.

    The actual bounded warmed observation, the wire model fingerprint
    as the consistent sha256 representation of the verified selected
    manifest artifact, and the wire tokenizer fingerprint bound to
    the verified serving scope and the actual native definition.
    Returns the verified model fingerprint and artifact sha256."""
    _check(type(worker_observation) is rlt.RerankReadiness)
    _check(worker_observation.status == "warmed")
    artifact_sha256 = manifest.lock.artifact_sha256
    _check(_hex(artifact_sha256))
    model_fingerprint = "sha256:" + artifact_sha256
    _check(worker_observation.model_fingerprint == model_fingerprint)
    _check(type(serving_scope) is rro.TrustedServingScope)
    tokenizer_fingerprint = "sha256:" + admission.definition_fingerprint(definition)
    _check(serving_scope.tokenizer_definition_fingerprint == tokenizer_fingerprint)
    _check(worker_observation.tokenizer_fingerprint == tokenizer_fingerprint)
    return model_fingerprint, artifact_sha256


def _prepare_retained_rerank_composition(
    client, config, manifest, worker, expected_epoch, gate_evidence,
    serving_scope, definition, runtime, limit, request_id,
    rerank_profile, query_profile, policy,
):
    _check_retained_rerank_request_identity(request_id)
    report = _validate_retained_rerank_trusted_inputs(
        client, config, manifest, worker, expected_epoch, gate_evidence,
        serving_scope, definition, runtime, limit, policy,
        rerank_profile, query_profile)
    # The actual bounded warmed observation on the same fixed client
    # that performs the subsequent dispatch.
    worker_observation = client.readiness()
    model_fingerprint, artifact_sha256 = _bind_retained_rerank_identity(
        worker_observation, manifest, serving_scope, definition)
    return RetainedRerankComposition(
        definition, runtime, limit, request_id, model_fingerprint,
        artifact_sha256, client, report, worker_observation, policy,
    )


def _check_retained_rerank_end(end):
    """The bounded finite float end under the same whole-request
    ceiling as the existing fixed-end query entry: the exact finite
    float end with remaining budget strictly within the ceiling; a
    malformed or spent end refuses."""
    if type(end) is not float or not math.isfinite(end):
        raise ValueError
    if not 0.0 < end - time.monotonic() <= 120000 / 1000.0:
        raise ValueError


def _prepare_retained_rerank_runtime(
    client, config, manifest, worker, *, end, expected_epoch,
    gate_evidence, serving_scope, definition, runtime, limit,
    rerank_profile=rro.DEFAULT_RERANK_PROFILE,
    query_profile=rro.DEFAULT_QUERY_PROFILE,
    policy=None,
):
    """The private once-only runtime preparation for the normal
    retained rerank path under the trusted startup end.

    The startup end is admitted before any work - the same bounded
    finite float end and whole-request ceiling as the existing
    fixed-end query entry, so a malformed or spent startup end starts
    no work.  The shared profile and worker qualification rules run
    over the trusted inputs unchanged; only over a selected profile
    and a ready assessment does the same actual bounded local client
    take the warmed observation once, through its fixed-end readiness
    method under that one startup end, and the shared wire identity
    binding ties to the verified selected manifest artifact (the
    consistent sha256 representation) and the exact native tokenizer
    definition as in the existing direct preparation.  The original
    startup end is kept through the release of the complete prepared
    runtime: the same bounded end check runs again after the identity
    observation and the complete construction, so a late crossed end
    withholds the prepared runtime.  The returned runtime facts carry
    no request identity; the private binding operation supplies the
    per-request identity with zero socket or model work.  The
    established content-free refusal is retained."""
    try:
        _check_retained_rerank_end(end)
        report = _validate_retained_rerank_trusted_inputs(
            client, config, manifest, worker, expected_epoch,
            gate_evidence, serving_scope, definition, runtime,
            limit, policy, rerank_profile, query_profile)
        # The actual bounded warmed observation on the same fixed
        # client, taken once through its fixed-end readiness method
        # under the one trusted startup end.
        worker_observation = client._readiness_fixed_end(end)
        model_fingerprint, artifact_sha256 = _bind_retained_rerank_identity(
            worker_observation, manifest, serving_scope, definition)
        runtime_facts = RetainedRerankRuntime(
            definition, runtime, limit, model_fingerprint, artifact_sha256,
            client, report, worker_observation, policy)
        # The original startup end is kept through the release of the
        # complete prepared runtime: a late crossed end withholds it.
        _check_retained_rerank_end(end)
        return runtime_facts
    except Exception:
        raise PinnedQueryError("pinned query refused") from None


def _check_retained_rerank_bound_facts(
    definition, runtime, limit, client, profile, worker, policy,
    artifact_sha256, model_fingerprint,
):
    """The shared prepared-runtime field validation of the private
    per-request binding and the existing composition consumer.

    The same bound-state facts: the exact native definition and
    runtime, the prepared-runtime limit under the same exact positive
    integer rule used during preparation, the bound client, the
    selected rerank profile over a qualified warmed worker, the
    warmed socket observation bound to the verified selected manifest
    artifact (the consistent sha256 representation) and the exact
    native tokenizer definition."""
    _check(type(definition) is native.Definition)
    _check(type(runtime) is native.Runtime)
    _check(type(limit) is int and type(limit) is not bool and limit >= 1)
    _check(type(client) is rlt.RerankLocalClient)
    _check(type(profile) is rro.ProfileReadinessReport)
    _check(type(worker) is rlt.RerankReadiness)
    _check(policy is None or type(policy) is DegradationPolicy)
    _check(_hex(artifact_sha256))
    _check(model_fingerprint == "sha256:" + artifact_sha256)
    selection = profile.selection
    _check(
        selection.status == rro.SELECTION_SELECTED
        and selection.rerank is not None
        and profile.readiness is not None
        and profile.readiness.status == rro.READINESS_READY
    )
    _check(worker.status == "warmed")
    _check(worker.model_fingerprint == model_fingerprint)
    _check(
        worker.tokenizer_fingerprint
        == "sha256:" + admission.definition_fingerprint(definition)
    )


def _bind_retained_rerank_composition(runtime_value, request_id, end):
    """The private per-request operation binding over the validated
    retained rerank runtime facts.

    Admits the nominal prepared runtime under the shared
    prepared-runtime field validation - the bound client, the
    selected rerank profile over a qualified warmed worker, the
    warmed observation bound to the verified selected manifest
    artifact and the exact native tokenizer definition, and the
    prepared-runtime limit under the same exact positive integer rule
    used during preparation - the trusted server request identity
    under the established request-identity bound, and the original
    operation end under the same bounded finite float end and
    whole-request ceiling as the existing fixed-end query entry, then
    yields the existing nominal per-request composition with only the
    per-request identity bound.  The original operation end is kept
    through the release of the complete per-request binding: the same
    bounded end check runs again after the complete construction, so
    a late crossed end withholds the binding.  The admission performs
    zero socket or model work and no setup observation is repeated by
    per-request binding; a malformed or spent end, a malformed
    request identity, a foreign runtime result or an unavailable or
    inconsistent qualified fact retains the established content-free
    refusal, and the refusal never alters the prepared runtime facts
    or the startup ownership."""
    try:
        _check(type(runtime_value) is RetainedRerankRuntime)
        _check_retained_rerank_request_identity(request_id)
        _check_retained_rerank_end(end)
        _check_retained_rerank_bound_facts(
            runtime_value.definition, runtime_value.runtime,
            runtime_value.limit, runtime_value.client,
            runtime_value.profile, runtime_value.worker,
            runtime_value.policy, runtime_value.artifact_sha256,
            runtime_value.model_fingerprint)
        composition = RetainedRerankComposition(
            runtime_value.definition,
            runtime_value.runtime,
            runtime_value.limit,
            request_id,
            runtime_value.model_fingerprint,
            runtime_value.artifact_sha256,
            runtime_value.client,
            runtime_value.profile,
            runtime_value.worker,
            runtime_value.policy,
        )
        # The original operation end is kept through the release of
        # the complete per-request binding: a late crossed end
        # withholds it.
        _check_retained_rerank_end(end)
        return composition
    except Exception:
        raise PinnedQueryError("pinned query refused") from None


def search_retained_rerank_data(
    originals,
    derived,
    store_root,
    pin_owner,
    encoder,
    text,
    authorization_provider,
    *,
    dense_k=60,
    lexical_k=60,
    partition_cap=60,
    k=60,
    deadline_ms=120000,
    pair_cap=projection.DEFAULT_PAIR_CAP,
    composition,
):
    """Fixed normal retained rerank path: the guarded retained query
    kernel composed with the bound private worker exchange.  The
    prepared bound state - the existing profile readiness report over
    the verified selected manifest artifact, the warmed socket
    observation on the bound client, and the wire identity block tied
    to the exact native tokenizer definition - is revalidated before
    the kernel's final pre-dispatch held-pin and current-policy
    observations, and the approved dispatch callback performs the
    actual bounded client exchange with the supplied absolute query
    end.  The empty result preserves the established empty outcome
    without any per-query private socket activity.  The caller surface
    carries the ordered retrieval evidence, the bounded stage result
    and the private timing observation. The private projection, the
    wire request and the rendered pair material stay in the kernel.
    The caller retains exclusive lifetime ownership; this grants no
    query authority."""
    try:
        controls = _normal_rerank_controls(composition)
    except Exception:
        raise PinnedQueryError("pinned query refused") from None
    result = _search_retained_rerank_data(
        originals,
        derived,
        store_root,
        pin_owner,
        encoder,
        text,
        authorization_provider,
        dense_k=dense_k,
        lexical_k=lexical_k,
        partition_cap=partition_cap,
        k=k,
        deadline_ms=deadline_ms,
        pair_cap=pair_cap,
        controls=controls,
    )
    return RetainedRerankCompositionResult(result.query, result.ordered, result.query_timing)


def _normal_rerank_controls(composition, *, observe_worker_unavailable=False):
    """Validate the prepared bound state before any kernel
    observation over the shared prepared-runtime field validation:
    the selected rerank profile over a qualified warmed worker, the
    warmed socket observation bound to the verified selected manifest
    artifact and the exact native tokenizer definition, the
    prepared-runtime limit under the same exact positive integer rule
    and the bound client.  The readiness binding completes before the
    kernel's final pre-dispatch held-pin and current-policy
    observations; a profile that requires reranking stays unready
    without a qualified warmed worker."""
    _check(type(composition) is RetainedRerankComposition)
    _check_retained_rerank_bound_facts(
        composition.definition, composition.runtime, composition.limit,
        composition.client, composition.profile, composition.worker,
        composition.policy, composition.artifact_sha256,
        composition.model_fingerprint)

    def dispatch(request, operation_end):
        # The actual bounded client exchange under the one absolute
        # query end supplied by the guarded kernel.
        try:
            return composition.client.rerank(request, operation_end)
        except (rlt._RerankWorkerConnectUnavailable, rlt._RerankWorkerListenerChanged):
            if not observe_worker_unavailable:
                raise
        raise _RetainedRerankWorkerUnavailable()

    return RetainedRerankControls(
        composition.definition,
        composition.runtime,
        composition.limit,
        composition.request_id,
        composition.model_fingerprint,
        dispatch,
        composition.policy,
    )


def _check_retained_policy_admission(record, end):
    if record is _NO_POLICY_ADMISSION:
        return
    _check(
        type(record) is private_policy_request.PolicyRequestAdmission
        and type(record._end) is float
        and record._end == end
        and record._owner_pid == os.getpid()
        and record._invalid is False
        and time.monotonic() < end
    )


def _search_retained_enriched(
    originals, derived, root, owner, encoder, text, provider, dk, lk, cap, k, deadline_ms,
    *, project=False, pair_cap=None, rerank=None, end=None, product=None,
    policy_admission=_NO_POLICY_ADMISSION,
):
    if end is None:
        _check(type(deadline_ms) is int and 1 <= deadline_ms <= 120000)
        end = time.monotonic() + deadline_ms / 1000
    else:
        # The exact caller-owned absolute monotonic end admitted by
        # the bounded fixed-end entry before any pin/read/model work:
        # used unchanged from here on, with no relative reset.
        _check(type(end) is float and math.isfinite(end))

    _check_retained_policy_admission(policy_admission, end)
    retrieval_started_ns = time.monotonic_ns() if rerank is not None else None

    def remaining():
        ms = math.floor((end - time.monotonic()) * 1000)
        _check(ms > 0)
        return ms

    # The fixed retained enriched boundary: the distinct enriched pin
    # family over the exact stores and configured root, and the exact
    # opened resident encoder; no value supplies a parser, ranker or
    # owner.
    _check(type(originals) is OriginalStore and type(derived) is derived_store.Store)
    publication._path_check(root)
    _check(len(root[1:].split("/")) <= 64)
    _check(
        type(owner) is pin.PinOwner
        and owner.state == "ACTIVE"
        and owner.op.kind == selection._ENRICHED_KIND
        and owner.op.path == root
        and owner.originals is originals
        and owner.derived is derived
    )
    _check(type(encoder) is query_embedding.ResidentQueryEncoder and encoder._state == "open")
    _check(callable(provider))
    _check(all(type(v) is int and 1 <= v <= 60 for v in (dk, lk, cap, k)))
    _check(type(project) is bool)
    if project:
        _check(type(pair_cap) is int and 1 <= pair_cap <= projection.MAX_PAIR_CAP)
    if rerank is not None:
        _check(project and type(pair_cap) is int
               and 1 <= pair_cap <= projection.MAX_PAIR_CAP)
    # The typed owner's optional exact product is admitted here,
    # before any policy, model or catalog work, through the exact
    # strict UTF-8 product bound established by the typed request
    # owner; when present it selects the reviewed private product
    # hybrid path over the same held catalog below, and a failed
    # product composition refuses - it cannot select the unfiltered
    # path.
    _check_product(product)
    query_embedding._query(text)
    question_sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    remaining()
    captured = owner.check(deadline_ms=remaining())
    remaining()
    _check(type(captured) is pin.PinData)
    pointer, data = captured.pointer, captured.data
    _check(type(pointer) is selection.Pointer and type(data) is files.BoundEnrichedSnapshotData)
    parsed = manifest._parse_enriched(data.core_bytes)
    remaining()
    _check(
        parsed.snapshot_id == data.snapshot_id == pointer.snapshot_id
        and hashlib.sha256(data.core_bytes).hexdigest() == pointer.core_sha256
    )
    embedding = json.loads(data.core_bytes)["embedding"]
    admission = QueryAdmission(pointer.snapshot_id, pointer.core_sha256, question_sha)
    entries = data.membership.entries
    partitions = {entry.partition_id for entry in entries}

    def policy(boundary):
        remaining()
        value = provider(boundary, admission)
        remaining()
        _check(type(value) is QueryAuthority and _hex(value.epoch))
        grants, restrictions = lexical._authority(value.grants, value.restrictions)
        _check(grants is not None)
        unavailable = value.unavailable_partitions
        _check(type(unavailable) is tuple and len(unavailable) <= 128)
        _check(all(_hex(item, "sha256:") for item in unavailable))
        _check(tuple(sorted(set(unavailable))) == unavailable and set(unavailable) <= partitions)
        authority_hash = lexical._authority_hash(grants, restrictions)
        remaining()
        return value.epoch, grants, restrictions, unavailable, authority_hash

    def check_pin():
        remaining()
        _check(owner.check(deadline_ms=remaining()) == captured)
        remaining()

    def same_policy(boundary):
        fresh = policy(boundary)
        _check((fresh[0], fresh[3], fresh[4]) == (first[0], first[3], first[4]))

    first = policy("before_encode")
    for entry in entries:
        remaining()
        if entry.partition_id in first[3]:
            scope = records.admit_record("Scope", entry.scope_bytes)
            if records.reader_allows(scope, first[1], first[2]):
                raise _Unavailable()
    check_pin()
    # Materialize the exact admitted catalog from the held data through
    # the qualified fixed retained catalog entry; that catalog is the
    # sole ranker input.
    source = catalog.load_retained_enriched_catalog(
        owner, originals, derived, root, deadline_ms=remaining()
    )
    remaining()
    _check(
        type(source) is catalog.EnrichedCatalog
        and source.snapshot_id == pointer.snapshot_id
        and source.core_bytes == data.core_bytes
        and source.row_map_bytes == data.row_map.map_bytes
        and source.membership_bytes == data.membership.membership_bytes
    )
    # The retained materialization and the full held revalidation can
    # run long: the held pin revalidates first, and the same current
    # query authorization revalidates after it at the actual encoder
    # boundary, before the encoder is started.
    check_pin()
    same_policy("before_encode")
    expected_identity = (
        embedding["space_id"],
        embedding["definition_fingerprint"],
        embedding["query_policy_fingerprint"],
        embedding["query_execution_fingerprint"],
    )
    if policy_admission is _NO_POLICY_ADMISSION:
        encoded = encoder.encode_query(text)
    else:
        _check_retained_policy_admission(policy_admission, end)
        encoded = encoder._encode_expected_identity_admitted(
            text, expected_identity, policy_admission
        )
    remaining()
    _check(
        type(encoded) is query_embedding.QueryEmbedding
        and type(encoded.payload) is bytes
        and len(encoded.payload) == 4096
        and _hex(encoded.payload_sha256)
        and hashlib.sha256(encoded.payload).hexdigest() == encoded.payload_sha256
        and _hex(encoded.space_id)
        and _hex(encoded.definition_fingerprint, "sha256:")
        and _hex(encoded.query_policy_id)
        and _hex(encoded.execution_fingerprint, "sha256:")
    )
    execution = encoded.execution_fingerprint[7:]
    _check(
        (encoded.space_id, encoded.definition_fingerprint, encoded.query_policy_id, execution)
        == expected_identity
    )

    check_pin()
    same_policy("before_retrieval")
    # The shared validated ranking arguments: the same query
    # identity block, grants, restrictions, caps and remaining
    # budget for both hybrid dispatches; the two dispatches differ
    # only where the product and catalog binding require it.
    ranking = dict(
        text=text,
        query_payload=encoded.payload,
        query_space_id=encoded.space_id,
        query_definition_fingerprint=encoded.definition_fingerprint,
        query_policy_id=encoded.query_policy_id,
        query_execution_fingerprint=execution,
        grants=first[1],
        restrictions=first[2],
        dense_k=dk,
        lexical_k=lk,
        partition_cap=cap,
        k=k,
        deadline_ms=remaining(),
    )
    if product is None:
        result = hybrid.search_enriched(source, **ranking)
    else:
        # The reviewed private product hybrid path over the same
        # held catalog: the exact validated product narrows the
        # candidate set before either engine, and a failed product
        # composition refuses here - it cannot select the unfiltered
        # path.
        result = hybrid._search_enriched_product(
            source, source.catalog_id, product, **ranking)
    remaining()
    _check(
        type(result) is hybrid.HybridResult
        and (
            result.snapshot_id,
            result.catalog_id,
            result.query_text_sha256,
            result.query_payload_sha256,
            result.authority_sha256,
            result.query_origin,
            result.qualification,
        )
        == (
            pointer.snapshot_id,
            source.catalog_id,
            question_sha,
            encoded.payload_sha256,
            first[4],
            "SUPPLIED_UNVERIFIED",
            "NOT_QUALIFIED",
        )
        and result.dense.catalog_id == result.lexical.catalog_id == source.catalog_id
    )
    # Every fused citation is the exact ordered row of the
    # just-materialized catalog, carrying its retained original
    # source and scope bytes.
    for hit in result.fusion.hits:
        _check(0 <= hit.ordinal < len(source.rows))
        row = source.rows[hit.ordinal]
        declaration = json.loads(row.declaration_bytes)
        _check(
            (
                declaration["ordinal"],
                declaration["partition_id"],
                declaration["chunk_id"],
                declaration["revision_id"],
                declaration["representation_id"],
            )
            == (hit.ordinal, hit.partition_id, hit.chunk_id, hit.revision_id, hit.representation_id)
            and hit.scope_bytes == row.scope_bytes
            and hit.original_chunk_bytes == row.chunk_bytes
        )
    projection_value = None
    if project:
        projection_value = _project_retained_candidates(
            text, question_sha, pointer, data, source, result, first, pair_cap
        )
    if rerank is not None:
        projected_ns = time.monotonic_ns()
        reranking_ns = None
        # The full held pin revalidates and the same current policy
        # revalidates before the native pair exposure; the one
        # absolute query end is carried through the native admission
        # and the rerank request, and a shorter stage cutoff can only
        # reduce it.
        check_pin()
        same_policy("before_pair_exposure")
        deadline = end - time.monotonic()
        _check(deadline > 0)
        request_value = rpr.build_source_owned_pair_request(
            projection_value,
            rerank.definition,
            rerank.runtime,
            rerank.limit,
            rerank.request_id,
            rerank.model_fingerprint,
            deadline,
            operation_end=end,
        )
        if type(request_value) is rpr.SourceOwnedPairRequest:
            # The full held pin revalidates and the same current
            # policy revalidates immediately before the actual
            # nonempty dispatch effect, under the same end.
            check_pin()
            same_policy("before_dispatch")
            response = rerank.dispatch(request_value.request, end)
            # The strict response validation and result ordering
            # complete before the final full pin/current-policy
            # release check; the absent values are reserved for the
            # distinct empty interaction.
            prefix = tuple(result.fusion.hits[:pair_cap])
            association = tuple(
                (item.pair_id, prefix[position])
                for position, item in enumerate(request_value.associations)
            )
            ordered = ordering.join_reranked_results(
                prefix, association, request_value.request, response,
                rerank.policy,
            )
            if type(ordered) is ordering.OrderedRerankResult:
                reranking_ns = _monotonic_elapsed_ns(projected_ns, time.monotonic_ns())
        else:
            # The distinct empty interaction: no dispatch effect and
            # no ordered result.
            response = None
            ordered = None
        query_timing = None
        retrieval_ns = _monotonic_elapsed_ns(retrieval_started_ns, projected_ns)
        if retrieval_ns is not None and (
            type(ordered) is not ordering.OrderedRerankResult or reranking_ns is not None
        ):
            timing = RetainedQueryTiming(
                rerank.request_id, pointer.snapshot_id, retrieval_ns, reranking_ns
            )
            if timing.is_valid_for(rerank.request_id, pointer.snapshot_id):
                query_timing = timing
        # The exact held data revalidates before the detached result
        # is released; the fresh release policy is observed after the
        # last full pin revalidation and after the synthetic ordered
        # result, when present, has been formed.
        check_pin()
        same_policy("before_return")
        output = PinnedQueryResult(
            pointer.snapshot_id,
            pointer.generation,
            pointer.pointer_bytes,
            question_sha,
            encoded.payload_sha256,
            execution,
            first[4],
            first[0],
            result,
        )
        remaining()
        return RetainedRerankResult(
            output, projection_value, request_value, response, ordered, query_timing
        )
    # The exact held data revalidates before the detached result is
    # released; with the projection, before the detached result and the
    # private projection are released; the fresh release policy is
    # observed after that last full pin revalidation.
    check_pin()
    same_policy("before_return")
    output = PinnedQueryResult(
        pointer.snapshot_id,
        pointer.generation,
        pointer.pointer_bytes,
        question_sha,
        encoded.payload_sha256,
        execution,
        first[4],
        first[0],
        result,
    )
    remaining()
    return (output, projection_value) if project else output


def _project_retained_candidates(
    text, question_sha, pointer, data, source, result, first, pair_cap
):
    # The held bound rows are the correspondence authority for the
    # projected candidates: every materialized catalog row must be the
    # exact canonical bytes of the held bound row, so a detached DTO or
    # a recalculated catalog digest alone cannot pass the control.
    held_by_ordinal = {}
    for part in data.partitions:
        for declaration, bound in zip(part.rows, part.bound_rows):
            _check(declaration.ordinal not in held_by_ordinal)
            held_by_ordinal[declaration.ordinal] = bound
    candidates = []
    for hit in result.fusion.hits[:pair_cap]:
        _check(hit.ordinal in held_by_ordinal)
        row = source.rows[hit.ordinal]
        bound = held_by_ordinal[hit.ordinal]
        _check(
            row.declaration_bytes == catalog._json(asdict(bound.declaration))
            and row.chunk_bytes == bound.chunk_bytes
            and row.source_bytes == bound.source_bytes
            and row.scope_bytes == bound.scope_bytes
            and row.rendered_bytes == bound.rendered_text.encode("utf-8")
            and row.representation_id == bound.declaration.representation_id
            and (hit.ordinal, hit.partition_id, hit.chunk_id, hit.revision_id,
                 hit.representation_id)
            == (bound.declaration.ordinal, bound.declaration.partition_id,
                bound.declaration.chunk_id, bound.declaration.revision_id,
                bound.declaration.representation_id)
            and hit.scope_bytes == bound.scope_bytes
            and hit.original_chunk_bytes == bound.chunk_bytes
        )
        candidates.append(projection.RerankCandidate(
            hit.ordinal, hit.partition_id, hit.chunk_id, hit.revision_id,
            hit.representation_id, hit.dense_rank, hit.lexical_rank,
            hit.rank, hit.score, row.rendered_bytes, row.chunk_bytes,
            row.source_bytes, row.scope_bytes,
        ))
    _check(result.query_id == result.fusion.query_id)
    return projection.assemble(
        text, question_sha, pointer.snapshot_id, pointer.generation,
        source.catalog_id, result.query_id, first[0], first[4],
        tuple(candidates), pair_cap,
    )
