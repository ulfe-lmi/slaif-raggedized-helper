"""Private bounded serving status projection evidence (objective 014,
PAR-014-SERVING-STATUS-PROJECTION-A).

Offline and fully synthetic: every selection, observation, profile
report, qualification record and reason is generated here in memory;
no protected path, supplied_bytes, network route, model or service is
touched, and the module under test performs no probe, model call,
source read, selection change or listener operation. The one positive
selected profile pair is derived in memory from the existing selector
over the shipped synthetic example configuration; every other value is
generated here.  The bounded
liveness and readiness branches are exercised directly: the
responding-process liveness, the exact trusted positive synthetic
combinations for every serving mode with exact scope-bound GATEWAY-01
qualification evidence, the canonical gateway backend fingerprint as
an admitted route identity, and the malformed, unavailable, absent,
stale and mismatched observations, with the fixed word content-free
private reasons and the canonical bounded outward status witnessed
field-for-field.  Each malformed observation is asserted to refuse
with its fixed word and without payload, and the outward body and the
outcome representation are asserted to keep identifiers, diagnostic
fields and the operator reasons private.  Baseline NOT_RUN. DHA NONE.
"""

import dataclasses
import hashlib
import inspect
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import private_online_serving_status as pss
from slaif_raggedized_helper import rerank_profile_readiness as rpr
from slaif_raggedized_helper.model_clients.gateway import gateway_backend_fingerprint
from slaif_raggedized_helper.schema import QualificationRecord, fingerprint

SNAPSHOT_ID = "sha256:" + hashlib.sha256(b"synthetic-snapshot-a").hexdigest()
SNAPSHOT_ID_B = "sha256:" + hashlib.sha256(b"synthetic-snapshot-b").hexdigest()
ROUTE_ID = "sha256:" + hashlib.sha256(b"synthetic-route-a").hexdigest()
ROUTE_ID_B = "sha256:" + hashlib.sha256(b"synthetic-route-b").hexdigest()
CANARY_ROUTE = "sha256:" + hashlib.sha256(b"canary-7f3a").hexdigest()
CODE_SCOPE = "code-synthetic-a"
MODEL_SCOPE = "model-synthetic-a"
RUNTIME_SCOPE = "runtime-synthetic-a"
CODE_SCOPE_B = "code-synthetic-b"
MODEL_SCOPE_B = "model-synthetic-b"
RUNTIME_SCOPE_B = "runtime-synthetic-b"
FALLBACK_NAME = "fallback-synthetic-a"
FALLBACK_NAME_B = "fallback-synthetic-b"
FALLBACK_SCOPE = "scope-synthetic-a"
FALLBACK_SCOPE_B = "scope-synthetic-b"
EPOCH = 3
EPOCH_B = 4
CANARY = "canary-7f3a"
CANARY_HEX = "7f3a" + "00" * 31  # 66 hex chars, wrong sha256 length, must never echo

EXAMPLE_CONFIG = Path(__file__).resolve().parents[2] / "config" / "examples" / "example-config.json"

_SELECTED_PROFILES = None


def _selected_profiles():
    # The existing selector's result over the shipped synthetic
    # example configuration: the one positive fixture's exact nominal
    # selected rerank and query identities with their canonical
    # roles.
    global _SELECTED_PROFILES
    if _SELECTED_PROFILES is None:
        selection = rpr.select_profiles(cfg.load_config(str(EXAMPLE_CONFIG)))
        assert selection.status == rpr.SELECTION_SELECTED
        assert selection.rerank is not None and selection.query is not None
        _SELECTED_PROFILES = selection
    return _SELECTED_PROFILES


def _selection(**overrides):
    # The current admitted serving configuration carries the currently
    # selected rerank and query profile identities.
    selected = _selected_profiles()
    base = dict(serving_mode=pss.SERVING_MODE_ONLINE, snapshot_id=SNAPSHOT_ID,
                policy_epoch=EPOCH, route_identity=ROUTE_ID,
                code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
                runtime_scope=RUNTIME_SCOPE,
                rerank_profile=selected.rerank, query_profile=selected.query)
    base.update(overrides)
    return pss.ServingStatusSelection(**base)


def _snapshot(**overrides):
    base = dict(snapshot_id=SNAPSHOT_ID, policy_epoch=EPOCH, ready=True)
    base.update(overrides)
    return pss.SnapshotObservation(**base)


def _policy(**overrides):
    base = dict(policy_epoch=EPOCH, ready=True)
    base.update(overrides)
    return pss.PolicyObservation(**base)


def _record(**overrides):
    base = dict(test_name=pss.GATEWAY_QUALIFICATION_TEST_NAME,
                recorded_at=datetime(2026, 12, 24, tzinfo=timezone.utc),
                code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
                runtime_scope=RUNTIME_SCOPE, mode="live", status="pass")
    base.update(overrides)
    return QualificationRecord(**base)


def _evidence(**overrides):
    base = dict(route_identity=ROUTE_ID, api=pss.GATEWAY_RESPONSES_API,
                qualification=None)
    base.update(overrides)
    return pss.RouteEvidence(**base)


def _gateway(**overrides):
    base = dict(route_identity=ROUTE_ID, policy_epoch=EPOCH, ready=True,
                route_evidence=_evidence())
    base.update(overrides)
    return pss.GatewayObservation(**base)


_UNSET = object()


def _bound_profile(epoch=EPOCH, **overrides):
    # The serving owner's current epoch-bound observation over the
    # nominal report: the only profile observation shape that can
    # establish online readiness.
    return pss.ProfileObservation(_profile(**overrides), epoch)


def _profile(selection_status=rpr.SELECTION_SELECTED,
             readiness_status=rpr.READINESS_READY, readiness=_UNSET,
             rerank=_UNSET, query=_UNSET):
    # The nominal report's default configured identity pair is the
    # canonical selected pair with its canonical roles.
    selected = _selected_profiles()
    rerank_identity = selected.rerank if rerank is _UNSET else rerank
    query_identity = selected.query if query is _UNSET else query
    selection = rpr.SelectionReport(selection_status, rerank_identity,
                                    query_identity, None)
    if readiness is _UNSET and selection_status == rpr.SELECTION_SELECTED:
        readiness = rpr.ReadinessAssessment(readiness_status, (), True, True,
                                            "qualified", ())
    return rpr.ProfileReadinessReport(selection, readiness)


def _fallback(**overrides):
    base = dict(name=FALLBACK_NAME, current_scope=FALLBACK_SCOPE,
                qualified=True)
    base.update(overrides)
    return pss.FallbackObservation(**base)


def _facts(**selection_overrides):
    selection = _selection(**selection_overrides)
    facts = dict(snapshot=_snapshot(), policy=_policy(), gateway=_gateway(),
                 profile=_profile())
    if selection.fallback_name is not None:
        facts["fallback"] = _fallback()
    return selection, facts


def _ready_online(**selection_overrides):
    # The plain serving-owner facts: the profile rides on a bare
    # nominal report (not a current observation) and no scope-bound
    # GATEWAY-01 qualification record rides on the route evidence, so
    # the answer-serving claim is not established.
    return _facts(**selection_overrides)


def _ready_online_qualified(**selection_overrides):
    # The exact trusted positive synthetic combination: the serving
    # owner's current trusted GATEWAY-01 qualification evidence bound
    # to the same selected route and declared scopes, and the serving
    # owner's current epoch-bound profile observation bound to the
    # declared selected identities.
    selection, facts = _facts(**selection_overrides)
    facts["gateway"] = _gateway(route_evidence=_evidence(qualification=_record()))
    facts["profile"] = _bound_profile(selection.policy_epoch)
    return selection, facts


def _unavailable(kwargs, *reasons, selection=None):
    outcome = pss.project_readiness(selection or _selection(), **kwargs)
    assert outcome.status == pss.READINESS_UNAVAILABLE
    assert set(outcome.reasons) >= set(reasons)
    assert all(reason in pss.FIXED_REASONS for reason in outcome.reasons)
    return outcome


# ------------------------------------------------------------- origins/API


def test_module_origin_is_assigned_worktree():
    # Derived from this test file's resolved physical location
    # (tests/unit/... -> worktree root / src), so a canonical transfer or
    # CI keeps the same fail-closed origin check.
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (pss, rpr):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), "module origin outside assigned worktree"


def test_public_api_surface():
    assert [field.name for field in dataclasses.fields(pss.ServingStatusSelection)
            ] == ["serving_mode", "snapshot_id", "policy_epoch", "route_identity",
                  "code_scope", "model_scope", "runtime_scope",
                  "fallback_name", "fallback_scope", "fallback_allowed_modes",
                  "rerank_profile", "query_profile"]
    assert [field.name for field in dataclasses.fields(pss.SnapshotObservation)
            ] == ["snapshot_id", "policy_epoch", "ready"]
    assert [field.name for field in dataclasses.fields(pss.PolicyObservation)
            ] == ["policy_epoch", "ready"]
    assert [field.name for field in dataclasses.fields(pss.RouteEvidence)
            ] == ["route_identity", "api", "qualification"]
    assert [field.name for field in dataclasses.fields(pss.GatewayObservation)
            ] == ["route_identity", "policy_epoch", "ready", "route_evidence"]
    assert [field.name for field in dataclasses.fields(pss.FallbackObservation)
            ] == ["name", "current_scope", "qualified"]
    assert [field.name for field in dataclasses.fields(pss.ProfileObservation)
            ] == ["report", "epoch"]
    assert [field.name for field in dataclasses.fields(pss.LivenessOutcome)
            ] == ["status"]
    assert [field.name for field in dataclasses.fields(pss.ReadinessOutcome)
            ] == ["status", "reasons"]
    assert pss.SERVING_MODES == frozenset({pss.SERVING_MODE_ONLINE,
                                           pss.SERVING_MODE_LEXICAL_ONLY,
                                           pss.SERVING_MODE_RRF_ONLY})
    assert pss.ANSWER_SERVING_MODES == frozenset({pss.SERVING_MODE_ONLINE})
    assert pss.NEURAL_RERANKING_MODES == frozenset({pss.SERVING_MODE_ONLINE})
    assert pss.FALLBACK_REQUIRED_MODES == frozenset({pss.SERVING_MODE_LEXICAL_ONLY,
                                                     pss.SERVING_MODE_RRF_ONLY})
    assert pss.LIVENESS_ALIVE == "alive"
    assert pss.READINESS_READY == "ready"
    assert pss.READINESS_UNAVAILABLE == "unavailable"
    assert pss.GATEWAY_RESPONSES_API == "v1-responses"
    assert pss.GATEWAY_QUALIFICATION_TEST_NAME == "GATEWAY-01"
    assert pss.QUALIFICATION_QUALIFIED == "qualified"
    assert pss.RERANK_ROLE_PURPOSE == "online_rerank"
    assert pss.QUERY_ROLE_PURPOSE == "online_query_embedding"
    assert pss.RECORD_MODES == frozenset({"mock", "live"})
    assert pss.RECORD_STATUSES == frozenset({"pass", "fail", "not_run", "blocked"})
    assert len(pss.FIXED_REASONS) == 38
    for reason in pss.FIXED_REASONS:
        assert type(reason) is str and reason and CANARY not in reason
    parameters = inspect.signature(pss.project_readiness).parameters
    assert list(parameters) == ["selection", "snapshot", "policy", "gateway",
                                "profile", "fallback"]
    assert parameters["selection"].kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
    for name in ("snapshot", "policy", "gateway", "profile", "fallback"):
        assert parameters[name].kind is inspect.Parameter.KEYWORD_ONLY
    assert list(inspect.signature(pss.project_liveness).parameters) == []
    # The projection is pure: no probe, model call, source read,
    # selection change or listener operation machinery.
    source = inspect.getsource(pss)
    for token in ("socket", "subprocess", "urllib", "http", "requests",
                  "threading", "signal"):
        assert token not in source, "projection gained " + token + " machinery"
    value = pss.ServingStatusSelection("online", SNAPSHOT_ID, EPOCH, ROUTE_ID,
                                       CODE_SCOPE, MODEL_SCOPE, RUNTIME_SCOPE)
    with pytest.raises(dataclasses.FrozenInstanceError):
        value.serving_mode = "lexical_only"
    assert isinstance(pss.ServingStatusError("x"), ValueError)
    # The outward representation is status-only, even when the operator
    # reasons ride on the same bounded outcome.
    outcome = pss.ReadinessOutcome(pss.READINESS_UNAVAILABLE,
                                   (pss.REASON_SNAPSHOT_ABSENT,))
    assert pss.REASON_SNAPSHOT_ABSENT in outcome.reasons
    assert repr(outcome) == "ReadinessOutcome(status='unavailable')"
    assert repr(pss.LivenessOutcome("alive")) == "LivenessOutcome(status='alive')"


# ---------------------------------------------------------------- liveness


def test_liveness_is_always_alive_and_input_free():
    for _ in range(3):
        outcome = pss.project_liveness()
        assert outcome == pss.LivenessOutcome(pss.LIVENESS_ALIVE)
        assert pss.status_body(outcome) == "alive"


def test_liveness_stays_independent_of_unready_serving_profile():
    # The liveness result takes no serving input, so an unready serving
    # profile or configuration cannot move it.
    selection, kwargs = _ready_online_qualified()
    kwargs["profile"] = _profile(readiness_status=rpr.READINESS_UNREADY)
    readiness = pss.project_readiness(selection, **kwargs)
    assert readiness.status == pss.READINESS_UNAVAILABLE
    assert pss.project_liveness().status == pss.LIVENESS_ALIVE
    assert pss.project_liveness() == pss.project_liveness()


# --------------------------------------------- canonical route identity


def test_canonical_gateway_fingerprint_is_an_admitted_route_identity():
    # The actual gateway backend fingerprint identity is the admitted
    # selected route identity shape: the bounded projection accepts it
    # and a scope-bound GATEWAY-01 record on that route establishes the
    # answer-serving claim.
    route = SimpleNamespace(
        model="fixture-model",
        base_url="http://127.0.0.1:1",
        timeout_seconds=1,
        capabilities=SimpleNamespace(model_dump=lambda: {"text": True}),
    )
    fingerprint = gateway_backend_fingerprint(route)
    selection, facts = _ready_online(route_identity=fingerprint)
    facts["gateway"] = _gateway(route_identity=fingerprint,
                                route_evidence=_evidence(route_identity=fingerprint,
                                                         qualification=_record()))
    facts["profile"] = _bound_profile(selection.policy_epoch)
    outcome = pss.project_readiness(selection, **facts)
    assert type(outcome) is pss.ReadinessOutcome
    assert outcome == pss.ReadinessOutcome(pss.READINESS_READY, ())
    # The same route without a scope-bound record is not established.
    selection, facts = _ready_online(route_identity=fingerprint)
    facts["gateway"] = _gateway(route_identity=fingerprint,
                                route_evidence=_evidence(route_identity=fingerprint))
    outcome = pss.project_readiness(selection, **facts)
    assert outcome.status == pss.READINESS_UNAVAILABLE
    assert pss.REASON_ROUTE_QUALIFICATION_ABSENT in outcome.reasons


# ------------------------------------------------- exact trusted positives


def test_exact_trusted_positive_online_ready():
    selection, kwargs = _ready_online_qualified()
    outcome = pss.project_readiness(selection, **kwargs)
    assert outcome == pss.ReadinessOutcome(pss.READINESS_READY, ())
    assert pss.status_body(outcome) == "ready"


@pytest.mark.parametrize("mode", [pss.SERVING_MODE_LEXICAL_ONLY,
                                  pss.SERVING_MODE_RRF_ONLY])
def test_exact_trusted_positive_labeled_modes_ready_with_qualified_fallback(mode):
    # The labeled alternatives rely on the fallback path: an explicitly
    # selected and permitted fallback under its own current qualified
    # scope. They need no profile-readiness assessment and no route
    # qualification record.
    selection = _selection(serving_mode=mode, fallback_name=FALLBACK_NAME,
                           fallback_scope=FALLBACK_SCOPE,
                           fallback_allowed_modes=(mode,))
    facts = dict(snapshot=_snapshot(), policy=_policy(),
                 gateway=_gateway(route_evidence=None), profile=None,
                 fallback=_fallback())
    assert pss.project_readiness(selection, **facts) \
        == pss.ReadinessOutcome(pss.READINESS_READY, ())
    # Even a fully scope-bound record on the gateway observation is not
    # required for the labeled modes.
    facts["gateway"] = _gateway(route_evidence=_evidence(qualification=_record()))
    assert pss.project_readiness(selection, **facts) \
        == pss.ReadinessOutcome(pss.READINESS_READY, ())


def test_exact_trusted_positive_online_ready_with_configured_fallback():
    selection, kwargs = _ready_online_qualified(
        fallback_name=FALLBACK_NAME, fallback_scope=FALLBACK_SCOPE,
        fallback_allowed_modes=(pss.SERVING_MODE_ONLINE,
                                pss.SERVING_MODE_LEXICAL_ONLY))
    outcome = pss.project_readiness(selection, **kwargs)
    assert outcome == pss.ReadinessOutcome(pss.READINESS_READY, ())


def test_configured_fallback_under_its_own_qualified_scope_and_mode():
    # The fallback contributes readiness only under its own current
    # qualified scope and its allowed serving mode.
    selection = _selection(fallback_name=FALLBACK_NAME,
                           fallback_scope=FALLBACK_SCOPE,
                           fallback_allowed_modes=(pss.SERVING_MODE_ONLINE,))
    kwargs = dict(snapshot=_snapshot(), policy=_policy(),
                  gateway=_gateway(route_evidence=_evidence(qualification=_record())),
                  profile=_bound_profile())
    kwargs["fallback"] = _fallback()
    assert pss.project_readiness(selection, **kwargs) \
        == pss.ReadinessOutcome(pss.READINESS_READY, ())
    # Its own scope, not the selected configuration's scope.
    kwargs["fallback"] = _fallback(current_scope=FALLBACK_SCOPE_B)
    _unavailable(kwargs, pss.REASON_FALLBACK_SCOPE_MISMATCH, selection=selection)
    # Its own qualification, not the selected configuration's.
    kwargs["fallback"] = _fallback(qualified=False)
    _unavailable(kwargs, pss.REASON_FALLBACK_UNQUALIFIED, selection=selection)
    # Its allowed serving mode: the selected mode must be allowed.
    selection = _selection(fallback_name=FALLBACK_NAME,
                           fallback_scope=FALLBACK_SCOPE,
                           fallback_allowed_modes=(pss.SERVING_MODE_LEXICAL_ONLY,))
    kwargs["fallback"] = _fallback()
    _unavailable(kwargs, pss.REASON_FALLBACK_MODE, selection=selection)


# ----------------------------------------------- fallback requirement set


@pytest.mark.parametrize("mode", [pss.SERVING_MODE_LEXICAL_ONLY,
                                  pss.SERVING_MODE_RRF_ONLY])
def test_alternative_mode_without_selected_fallback_keeps_unavailable(mode):
    # An alternative serving mode relies on the fallback path: without
    # an explicitly selected fallback the configuration is not ready.
    selection, facts = _ready_online(serving_mode=mode)
    facts["profile"] = None
    outcome = pss.project_readiness(selection, **facts)
    assert outcome.status == pss.READINESS_UNAVAILABLE
    assert pss.REASON_FALLBACK_NOT_SELECTED in outcome.reasons


def test_fallback_observed_for_unconfigured_selection_keeps_unavailable():
    kwargs = dict(snapshot=_snapshot(), policy=_policy(),
                  gateway=_gateway(route_evidence=_evidence(qualification=_record())),
                  profile=_bound_profile(), fallback=_fallback())
    assert _unavailable(kwargs, pss.REASON_FALLBACK_NOT_CONFIGURED) \
        .reasons == (pss.REASON_FALLBACK_NOT_CONFIGURED,)


def test_absent_fallback_for_configured_selection_keeps_unavailable():
    selection = _selection(fallback_name=FALLBACK_NAME,
                           fallback_scope=FALLBACK_SCOPE,
                           fallback_allowed_modes=(pss.SERVING_MODE_ONLINE,))
    outcome = pss.project_readiness(
        selection, snapshot=_snapshot(), policy=_policy(),
        gateway=_gateway(route_evidence=_evidence(qualification=_record())),
        profile=_bound_profile())
    assert outcome.status == pss.READINESS_UNAVAILABLE
    assert outcome.reasons == (pss.REASON_FALLBACK_ABSENT,)


def test_fallback_name_mismatch_keeps_unavailable():
    selection = _selection(fallback_name=FALLBACK_NAME,
                           fallback_scope=FALLBACK_SCOPE,
                           fallback_allowed_modes=(pss.SERVING_MODE_ONLINE,))
    kwargs = dict(snapshot=_snapshot(), policy=_policy(), gateway=_gateway(),
                  profile=_profile(), fallback=_fallback(name=FALLBACK_NAME_B))
    outcome = pss.project_readiness(selection, **kwargs)
    assert pss.REASON_FALLBACK_NAME_MISMATCH in outcome.reasons
    assert outcome.status == pss.READINESS_UNAVAILABLE


# ------------------------------------------------------------ absence set


def test_absent_snapshot_keeps_unavailable():
    _unavailable(dict(policy=_policy(), gateway=_gateway(), profile=_profile()),
                 pss.REASON_SNAPSHOT_ABSENT)


def test_absent_policy_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(), gateway=_gateway(), profile=_profile()),
                 pss.REASON_POLICY_ABSENT)


def test_absent_gateway_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(), profile=_profile()),
                 pss.REASON_GATEWAY_ABSENT)


def test_absent_profile_for_answer_serving_keeps_unavailable():
    kwargs = dict(snapshot=_snapshot(), policy=_policy(),
                  gateway=_gateway(route_evidence=_evidence(qualification=_record())))
    outcome = _unavailable(kwargs, pss.REASON_PROFILE_ABSENT)
    assert outcome.reasons == (pss.REASON_PROFILE_ABSENT,)


# ---------------------------------------------------------- unready set


def test_unready_snapshot_keeps_unavailable():
    kwargs = dict(snapshot=_snapshot(ready=False), policy=_policy(),
                  gateway=_gateway(route_evidence=_evidence(qualification=_record())),
                  profile=_bound_profile())
    assert _unavailable(kwargs, pss.REASON_SNAPSHOT_UNREADY) \
        .reasons == (pss.REASON_SNAPSHOT_UNREADY,)


def test_unready_policy_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(ready=False),
                      gateway=_gateway(), profile=_profile()),
                 pss.REASON_POLICY_UNREADY)


def test_unready_gateway_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(),
                      gateway=_gateway(ready=False), profile=_profile()),
                 pss.REASON_GATEWAY_UNREADY)


def test_profile_selection_unavailable_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(), gateway=_gateway(),
                      profile=_bound_profile(
                          selection_status=rpr.SELECTION_UNAVAILABLE,
                          readiness=None)),
                 pss.REASON_PROFILE_UNAVAILABLE)


def test_profile_selection_invalid_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(), gateway=_gateway(),
                      profile=_bound_profile(
                          selection_status=rpr.SELECTION_INVALID,
                          readiness=None)),
                 pss.REASON_PROFILE_INVALID)


def test_profile_readiness_unready_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(), gateway=_gateway(),
                      profile=_bound_profile(
                          readiness_status=rpr.READINESS_UNREADY)),
                 pss.REASON_PROFILE_UNREADY)


def test_profile_readiness_absent_after_selected_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(), gateway=_gateway(),
                      profile=_bound_profile(readiness=None)),
                 pss.REASON_PROFILE_UNREADY)


def test_profile_not_running_under_ready_label_keeps_unavailable():
    # A ready status label alone is not the real state: the assessment
    # must report running, warmed and qualified.
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(), gateway=_gateway(),
                      profile=pss.ProfileObservation(
                          rpr.ProfileReadinessReport(
                              _profile().selection,
                              rpr.ReadinessAssessment(rpr.READINESS_READY, (), False,
                                                      True, "qualified", ())),
                          EPOCH)),
                 pss.REASON_PROFILE_NOT_RUNNING)


def test_profile_not_warmed_under_ready_label_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(), gateway=_gateway(),
                      profile=pss.ProfileObservation(
                          rpr.ProfileReadinessReport(
                              _profile().selection,
                              rpr.ReadinessAssessment(rpr.READINESS_READY, (), True,
                                                      False, "qualified", ())),
                          EPOCH)),
                 pss.REASON_PROFILE_NOT_WARMED)


def test_profile_unqualified_under_ready_label_keeps_unavailable():
    # The control shape: nominal ready label over inactive, unqualified
    # fields.
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(), gateway=_gateway(),
                      profile=pss.ProfileObservation(
                          rpr.ProfileReadinessReport(
                              _profile().selection,
                              rpr.ReadinessAssessment(rpr.READINESS_READY, (), False,
                                                      False, "unqualified", ())),
                          EPOCH)),
                 pss.REASON_PROFILE_NOT_RUNNING, pss.REASON_PROFILE_UNQUALIFIED)


# ------------------------------------------------------------- stale set


def test_stale_snapshot_epoch_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(policy_epoch=EPOCH_B), policy=_policy(),
                      gateway=_gateway(), profile=_profile()),
                 pss.REASON_SNAPSHOT_STALE)


def test_stale_policy_epoch_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(policy_epoch=EPOCH_B),
                      gateway=_gateway(), profile=_profile()),
                 pss.REASON_POLICY_STALE)


def test_stale_gateway_epoch_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(),
                      gateway=_gateway(policy_epoch=EPOCH_B), profile=_profile()),
                 pss.REASON_GATEWAY_STALE)


# --------------------------------------------------------- mismatch set


def test_mismatched_snapshot_identity_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(snapshot_id=SNAPSHOT_ID_B),
                      policy=_policy(), gateway=_gateway(), profile=_profile()),
                 pss.REASON_SNAPSHOT_MISMATCH)


def test_mismatched_gateway_route_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(),
                      gateway=_gateway(route_identity=ROUTE_ID_B),
                      profile=_profile()),
                 pss.REASON_GATEWAY_MISMATCH)


def test_route_evidence_absent_for_answer_serving_keeps_unavailable():
    kwargs = dict(snapshot=_snapshot(), policy=_policy(),
                  gateway=_gateway(route_evidence=None), profile=_profile())
    _unavailable(kwargs, pss.REASON_ROUTE_EVIDENCE_ABSENT)


def test_route_evidence_route_mismatch_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(),
                      gateway=_gateway(route_evidence=_evidence(route_identity=ROUTE_ID_B)),
                      profile=_profile()),
                 pss.REASON_ROUTE_EVIDENCE_MISMATCH)


def test_route_evidence_dialect_mismatch_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(),
                      gateway=_gateway(route_evidence=_evidence(api="v1-chat")),
                      profile=_profile()),
                 pss.REASON_ROUTE_API_MISMATCH)


def test_qualification_label_alone_does_not_make_ready():
    # The plain facts carry no qualification record on the route
    # evidence: a bare label is not an evidence shape.
    selection, kwargs = _ready_online()
    outcome = pss.project_readiness(selection, **kwargs)
    assert outcome.status == pss.READINESS_UNAVAILABLE
    assert pss.REASON_ROUTE_QUALIFICATION_ABSENT in outcome.reasons


def test_route_qualification_absent_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(),
                      gateway=_gateway(route_evidence=_evidence()),
                      profile=_profile()),
                 pss.REASON_ROUTE_QUALIFICATION_ABSENT)


def test_route_qualification_unrelated_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(),
                      gateway=_gateway(route_evidence=_evidence(
                          qualification=_record(test_name="GATEWAY-02"))),
                      profile=_profile()),
                 pss.REASON_ROUTE_QUALIFICATION_UNRELATED)


def test_route_qualification_mock_keeps_unavailable():
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(),
                      gateway=_gateway(route_evidence=_evidence(
                          qualification=_record(mode="mock"))),
                      profile=_profile()),
                 pss.REASON_ROUTE_QUALIFICATION_MOCK)


@pytest.mark.parametrize("status", ["fail", "not_run", "blocked"])
def test_route_qualification_not_passing_keeps_unavailable(status):
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(),
                      gateway=_gateway(route_evidence=_evidence(
                          qualification=_record(status=status))),
                      profile=_profile()),
                 pss.REASON_ROUTE_QUALIFICATION_FAILED)


@pytest.mark.parametrize("scope", [
    ("code_scope", CODE_SCOPE_B),
    ("model_scope", MODEL_SCOPE_B),
    ("runtime_scope", RUNTIME_SCOPE_B),
])
def test_route_qualification_scope_mismatch_keeps_unavailable(scope):
    _unavailable(dict(snapshot=_snapshot(), policy=_policy(),
                      gateway=_gateway(route_evidence=_evidence(
                          qualification=_record(**dict([scope])))),
                      profile=_profile()),
                 pss.REASON_ROUTE_QUALIFICATION_SCOPE)


# ---------------------------------------------------- accumulation control


def test_multiple_bounded_conditions_accumulate_fixed_word_reasons():
    # One broken serving configuration accumulates every bounded
    # condition, each as its fixed word, in owner order, without
    # duplication.
    selection = _selection(fallback_name=FALLBACK_NAME,
                           fallback_scope=FALLBACK_SCOPE,
                           fallback_allowed_modes=(pss.SERVING_MODE_LEXICAL_ONLY,))
    outcome = pss.project_readiness(
        selection, snapshot=_snapshot(snapshot_id=SNAPSHOT_ID_B,
                                      policy_epoch=EPOCH_B, ready=False),
        policy=_policy(policy_epoch=EPOCH_B, ready=False),
        gateway=_gateway(route_identity=ROUTE_ID_B, policy_epoch=EPOCH_B,
                         ready=False,
                         route_evidence=_evidence(route_identity=ROUTE_ID_B,
                                                  api="v1-chat",
                                                  qualification=_record())),
        profile=_bound_profile(selection_status=rpr.SELECTION_UNAVAILABLE,
                               readiness=None),
        fallback=_fallback(name=FALLBACK_NAME_B, qualified=False))
    assert outcome.status == pss.READINESS_UNAVAILABLE
    assert len(outcome.reasons) == len(set(outcome.reasons))
    assert outcome.reasons == (
        pss.REASON_SNAPSHOT_MISMATCH, pss.REASON_SNAPSHOT_STALE,
        pss.REASON_SNAPSHOT_UNREADY, pss.REASON_POLICY_STALE,
        pss.REASON_POLICY_UNREADY, pss.REASON_GATEWAY_MISMATCH,
        pss.REASON_GATEWAY_STALE, pss.REASON_GATEWAY_UNREADY,
        pss.REASON_ROUTE_EVIDENCE_MISMATCH, pss.REASON_ROUTE_API_MISMATCH,
        pss.REASON_PROFILE_UNAVAILABLE, pss.REASON_FALLBACK_NAME_MISMATCH,
        pss.REASON_FALLBACK_UNQUALIFIED, pss.REASON_FALLBACK_MODE)
    assert len(outcome.reasons) == 14
    assert all(reason in pss.FIXED_REASONS for reason in outcome.reasons)


# ---------------------------------------------------------- malformed set


def test_selection_malformed_refusals_are_content_free():
    class NominalIdentity:
        def __eq__(self, value):
            raise AssertionError("foreign equality was called")

    selected = _selected_profiles()
    for bad in (None, "online", {"serving_mode": CANARY},
                _selection(serving_mode="weird"), _selection(serving_mode=[]),
                _selection(snapshot_id=4),
                _selection(snapshot_id="sha256:" + "z" * 64),
                _selection(snapshot_id="sha256:" + CANARY_HEX),
                _selection(snapshot_id=SNAPSHOT_ID.upper()),
                _selection(policy_epoch=-1), _selection(policy_epoch=True),
                _selection(policy_epoch=2.5),
                _selection(route_identity="route-synthetic-a"),
                _selection(route_identity=4),
                _selection(code_scope=""), _selection(code_scope=4),
                _selection(code_scope="c" * 129),
                _selection(model_scope="m" * 257),
                _selection(runtime_scope="r" * 257),
                _selection(runtime_scope=()),
                _selection(fallback_scope=FALLBACK_SCOPE),
                _selection(fallback_name=FALLBACK_NAME),
                _selection(fallback_name=FALLBACK_NAME,
                           fallback_scope=FALLBACK_SCOPE,
                           fallback_allowed_modes=()),
                _selection(fallback_name=FALLBACK_NAME,
                           fallback_scope=FALLBACK_SCOPE,
                           fallback_allowed_modes=("online", "online")),
                _selection(fallback_name=FALLBACK_NAME,
                           fallback_scope=FALLBACK_SCOPE,
                           fallback_allowed_modes=([pss.SERVING_MODE_ONLINE],)),
                _selection(fallback_name=FALLBACK_NAME,
                           fallback_scope=FALLBACK_SCOPE,
                           fallback_allowed_modes=("weird",)),
                _selection(rerank_profile="synthetic"),
                _selection(rerank_profile={"name": CANARY}),
                _selection(rerank_profile=NominalIdentity(),
                           query_profile=NominalIdentity()),
                _selection(rerank_profile=rpr.ProfileIdentity("a", "", "c", "d")),
                _selection(rerank_profile=selected.rerank, query_profile=None),
                _selection(query_profile=selected.query, rerank_profile=None)):
        with pytest.raises(pss.ServingStatusError) as excinfo:
            pss.project_readiness(bad)
        assert str(excinfo.value) == pss.ERROR_SELECTION
        assert CANARY not in str(excinfo.value)


def test_snapshot_malformed_refusals_are_content_free():
    # Absent (None) is a bounded condition, not malformed; wrong
    # shape is refused with the fixed word.
    for bad in ("synthetic", {"snapshot_id": CANARY},
                _snapshot(snapshot_id="not-a-snapshot"),
                _snapshot(snapshot_id=4),
                _snapshot(policy_epoch=-1),
                _snapshot(ready="yes"), _snapshot(ready=1)):
        with pytest.raises(pss.ServingStatusError) as excinfo:
            pss.project_readiness(_selection(), snapshot=bad)
        assert str(excinfo.value) == pss.ERROR_SNAPSHOT
        assert CANARY not in str(excinfo.value)


def test_policy_malformed_refusals_are_content_free():
    for bad in ("synthetic", {"policy_epoch": CANARY},
                _policy(policy_epoch=2.0), _policy(ready="no")):
        with pytest.raises(pss.ServingStatusError) as excinfo:
            pss.project_readiness(_selection(), policy=bad)
        assert str(excinfo.value) == pss.ERROR_POLICY
        assert CANARY not in str(excinfo.value)


def test_gateway_malformed_refusals_are_content_free():
    for bad in ("synthetic", {"route_identity": CANARY},
                _gateway(route_identity=""), _gateway(route_identity=4),
                _gateway(policy_epoch=-1),
                _gateway(ready="up")):
        with pytest.raises(pss.ServingStatusError) as excinfo:
            pss.project_readiness(_selection(), gateway=bad)
        assert str(excinfo.value) == pss.ERROR_GATEWAY
        assert CANARY not in str(excinfo.value)


def test_route_evidence_malformed_refusals_are_content_free():
    for bad in ("synthetic", {"api": CANARY},
                _evidence(route_identity="route synthetic a"),
                _evidence(route_identity=4),
                _evidence(api="v1 responses"),
                _evidence(qualification="qualified"),
                _evidence(qualification={"status": "pass"})):
        with pytest.raises(pss.ServingStatusError) as excinfo:
            pss.project_readiness(_selection(),
                                  gateway=_gateway(route_evidence=bad))
        assert str(excinfo.value) == pss.ERROR_ROUTE_EVIDENCE
        assert CANARY not in str(excinfo.value)


def test_route_qualification_record_malformed_refusals_are_content_free():
    # Nominal field types are checked before nested access: a
    # bypass-constructed record with wrong field types refuses with
    # the fixed word.
    for bad in (
        QualificationRecord.model_construct(),
        QualificationRecord.model_construct(test_name="GATEWAY-01"),
        QualificationRecord.model_construct(
            test_name="GATEWAY-01", recorded_at="now", code_scope=CODE_SCOPE,
            model_scope=MODEL_SCOPE, runtime_scope=RUNTIME_SCOPE,
            mode="live", status="pass"),
        QualificationRecord.model_construct(
            test_name="GATEWAY-01",
            recorded_at=datetime(2026, 12, 24, tzinfo=timezone.utc),
            code_scope=4, model_scope=MODEL_SCOPE, runtime_scope=RUNTIME_SCOPE,
            mode="live", status="pass"),
        QualificationRecord.model_construct(
            test_name="GATEWAY-01",
            recorded_at=datetime(2026, 12, 24, tzinfo=timezone.utc),
            code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
            runtime_scope=RUNTIME_SCOPE, mode=99, status="pass"),
        QualificationRecord.model_construct(
            test_name="GATEWAY-01",
            recorded_at=datetime(2026, 12, 24, tzinfo=timezone.utc),
            code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
            runtime_scope=RUNTIME_SCOPE, mode="live", status="passed"),
    ):
        with pytest.raises(pss.ServingStatusError) as excinfo:
            pss.project_readiness(
                _selection(),
                gateway=_gateway(route_evidence=_evidence(qualification=bad)))
        assert str(excinfo.value) == pss.ERROR_ROUTE_EVIDENCE


def test_profile_malformed_refusals_are_content_free():
    for bad in ("synthetic", {"selection": CANARY},
                rpr.SelectionReport(rpr.SELECTION_SELECTED, None, None, None),
                rpr.ReadinessAssessment("ready", (), True, True, "qualified", ())):
        with pytest.raises(pss.ServingStatusError) as excinfo:
            pss.project_readiness(_selection(), profile=bad)
        assert str(excinfo.value) == pss.ERROR_PROFILE
        assert CANARY not in str(excinfo.value)
    nominal = rpr.ProfileReadinessReport(
        rpr.SelectionReport(4, None, None, None), None)
    with pytest.raises(pss.ServingStatusError) as excinfo:
        pss.project_readiness(_selection(), profile=nominal)
    assert str(excinfo.value) == pss.ERROR_PROFILE
    nominal = rpr.ProfileReadinessReport(
        _profile().selection,
        rpr.ReadinessAssessment(rpr.READINESS_READY, (), "yes", True, "qualified", ()))
    with pytest.raises(pss.ServingStatusError) as excinfo:
        pss.project_readiness(_selection(), profile=nominal)
    assert str(excinfo.value) == pss.ERROR_PROFILE


def test_fallback_malformed_refusals_are_content_free():
    for bad in ("synthetic", {"name": CANARY},
                _fallback(name=""), _fallback(qualified="yes"),
                _fallback(qualified=True, current_scope=None)):
        with pytest.raises(pss.ServingStatusError) as excinfo:
            pss.project_readiness(_selection(), fallback=bad)
        assert str(excinfo.value) == pss.ERROR_FALLBACK
        assert CANARY not in str(excinfo.value)


def test_observations_must_be_checked_even_when_unused():
    # A malformed profile is refused even for a labeled mode that never
    # needs it: shape control precedes mode control.
    with pytest.raises(pss.ServingStatusError) as excinfo:
        pss.project_readiness(_selection(serving_mode=pss.SERVING_MODE_LEXICAL_ONLY,
                                         fallback_name=FALLBACK_NAME,
                                         fallback_scope=FALLBACK_SCOPE,
                                         fallback_allowed_modes=(
                                             pss.SERVING_MODE_LEXICAL_ONLY,)),
                              snapshot=_snapshot(), policy=_policy(),
                              gateway=_gateway(route_evidence=None),
                              fallback=_fallback(),
                              profile="synthetic")
    assert str(excinfo.value) == pss.ERROR_PROFILE
    with pytest.raises(pss.ServingStatusError) as excinfo:
        pss.project_readiness(_selection(serving_mode=pss.SERVING_MODE_RRF_ONLY,
                                         fallback_name=FALLBACK_NAME,
                                         fallback_scope=FALLBACK_SCOPE,
                                         fallback_allowed_modes=(
                                             pss.SERVING_MODE_RRF_ONLY,)),
                              snapshot=_snapshot(), policy=_policy(),
                              gateway=_gateway(route_evidence=None),
                              profile=None,
                              fallback="synthetic")
    assert str(excinfo.value) == pss.ERROR_FALLBACK


# ----------------------------------------------- schema scope and record


def test_schema_scope_accepts_versioned_fingerprint_and_model_revision():
    # The declared scopes follow the existing typed qualification
    # record field bounds: a bounded model revision with path, pin and
    # revision markers, and a versioned runtime fingerprint, are scope
    # values, not malformed.
    selection = _selection(model_scope="synthetic/model@pinned:revision",
                           runtime_scope=fingerprint({"fixture": "current-runtime"}))
    outcome = pss.project_readiness(
        selection, snapshot=_snapshot(), policy=_policy(),
        gateway=_gateway(route_evidence=_evidence(
            qualification=_record(model_scope="synthetic/model@pinned:revision",
                                  runtime_scope=fingerprint(
                                      {"fixture": "current-runtime"})))),
        profile=_bound_profile())
    assert outcome == pss.ReadinessOutcome(pss.READINESS_READY, ())


def test_naive_recorded_at_does_not_establish_a_typed_qualification():
    # An aware time is a schema invariant of the typed record: a naive
    # recorded_at bypassed construction refuses with the fixed word.
    naive = QualificationRecord.model_construct(
        test_name=pss.GATEWAY_QUALIFICATION_TEST_NAME,
        recorded_at=datetime(2026, 12, 24),
        code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
        runtime_scope=RUNTIME_SCOPE, mode="live", status="pass")
    with pytest.raises(pss.ServingStatusError) as excinfo:
        pss.project_readiness(
            _selection(),
            gateway=_gateway(route_evidence=_evidence(qualification=naive)))
    assert str(excinfo.value) == pss.ERROR_ROUTE_EVIDENCE


def test_record_revision_and_metric_invariants_refuse():
    bad = QualificationRecord.model_construct(
        schema_version=2, test_name=pss.GATEWAY_QUALIFICATION_TEST_NAME,
        recorded_at=datetime(2026, 12, 24, tzinfo=timezone.utc),
        code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
        runtime_scope=RUNTIME_SCOPE, mode="live", status="pass")
    with pytest.raises(pss.ServingStatusError) as excinfo:
        pss.project_readiness(
            _selection(),
            gateway=_gateway(route_evidence=_evidence(qualification=bad)))
    assert str(excinfo.value) == pss.ERROR_ROUTE_EVIDENCE
    bad = QualificationRecord.model_construct(
        test_name=pss.GATEWAY_QUALIFICATION_TEST_NAME,
        recorded_at=datetime(2026, 12, 24, tzinfo=timezone.utc),
        code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
        runtime_scope=RUNTIME_SCOPE, mode="live", status="pass",
        metrics={"recall": float("inf")})
    with pytest.raises(pss.ServingStatusError) as excinfo:
        pss.project_readiness(
            _selection(),
            gateway=_gateway(route_evidence=_evidence(qualification=bad)))
    assert str(excinfo.value) == pss.ERROR_ROUTE_EVIDENCE


# --------------------------------------------- profile selection state


def test_selected_assessment_without_configured_identities_is_unavailable():
    # The nominal selection must retain the exact selected rerank and
    # query identities; a selected report with both configured
    # identities absent is not ready.
    base = _profile()
    selection, facts = _ready_online_qualified()
    facts["profile"] = pss.ProfileObservation(
        rpr.ProfileReadinessReport(
            rpr.SelectionReport(rpr.SELECTION_SELECTED, None, None, None),
            base.readiness),
        selection.policy_epoch)
    _unavailable(facts, pss.REASON_PROFILE_IDENTITY_ABSENT, selection=selection)


def test_current_profile_observation_epoch_is_ready():
    # The owner wrapper carries the selected assessment epoch: the same
    # selected policy epoch stays ready.
    selection, facts = _ready_online_qualified()
    facts["profile"] = pss.ProfileObservation(_profile(), selection.policy_epoch)
    assert pss.project_readiness(selection, **facts) \
        == pss.ReadinessOutcome(pss.READINESS_READY, ())


def test_stale_profile_observation_epoch_keeps_unavailable():
    selection, facts = _ready_online_qualified()
    facts["profile"] = pss.ProfileObservation(_profile(), EPOCH_B)
    _unavailable(facts, pss.REASON_PROFILE_STALE, selection=selection)


# ----------------------------------- epoch-bound profile requirement


def test_bare_profile_report_cannot_establish_current_readiness():
    # The nominal report does not retain the selected epoch: without
    # the owner wrapper it is not a current observation.
    selection, facts = _ready_online_qualified()
    facts["profile"] = _profile()
    _unavailable(facts, pss.REASON_PROFILE_UNBOUND, selection=selection)


def test_unrelated_reversed_profile_roles_cannot_establish_current_readiness():
    # The canonical roles are bound to the slots: an unrelated or
    # reversed pair with the right epoch is not the selected
    # configuration.
    selected = _selected_profiles()
    selection, facts = _ready_online_qualified()
    facts["profile"] = pss.ProfileObservation(
        rpr.ProfileReadinessReport(
            rpr.SelectionReport(rpr.SELECTION_SELECTED, selected.query,
                                selected.rerank, None),
            rpr.ReadinessAssessment(rpr.READINESS_READY, (), True, True,
                                    "qualified", ())),
        selection.policy_epoch)
    _unavailable(facts, pss.REASON_PROFILE_ROLE_MISMATCH, selection=selection)


def test_different_valid_same_epoch_profile_pair_keeps_unavailable():
    # A different otherwise valid pair with the right roles and the
    # right epoch is not the declared selected pair.
    selection, facts = _ready_online_qualified()
    other = (rpr.ProfileIdentity("rerank-synthetic-b", pss.RERANK_ROLE_PURPOSE,
                                 "gpu", "fp16"),
             rpr.ProfileIdentity("query-synthetic-b",
                                 pss.QUERY_ROLE_PURPOSE, "cpu", "fp32"))
    facts["profile"] = pss.ProfileObservation(
        rpr.ProfileReadinessReport(
            rpr.SelectionReport(rpr.SELECTION_SELECTED, other[0], other[1], None),
            rpr.ReadinessAssessment(rpr.READINESS_READY, (), True, True,
                                    "qualified", ())),
        selection.policy_epoch)
    _unavailable(facts, pss.REASON_PROFILE_IDENTITY_MISMATCH, selection=selection)


def test_declared_noncanonical_role_purpose_keeps_unavailable():
    # The roles bind to the canonical vocabulary, not to the declared
    # values: a declaration with a non-canonical purpose keeps the
    # status unavailable even when the report matches it.
    declared = (rpr.ProfileIdentity("rerank-gpu", "reranking", "gpu", "fp16"),
                rpr.ProfileIdentity("query-embed-cpu", "query_encoding",
                                    "cpu", "fp32"))
    selection, facts = _ready_online_qualified(
        rerank_profile=declared[0], query_profile=declared[1])
    facts["profile"] = pss.ProfileObservation(
        rpr.ProfileReadinessReport(
            rpr.SelectionReport(rpr.SELECTION_SELECTED, declared[0],
                                declared[1], None),
            rpr.ReadinessAssessment(rpr.READINESS_READY, (), True, True,
                                    "qualified", ())),
        selection.policy_epoch)
    _unavailable(facts, pss.REASON_PROFILE_ROLE_MISMATCH, selection=selection)


def test_online_ready_requires_declared_selected_identities():
    # The answer-serving configuration carries the currently selected
    # identities: without them the claim is not established.
    selection, facts = _ready_online_qualified(
        rerank_profile=None, query_profile=None)
    _unavailable(facts, pss.REASON_PROFILE_IDENTITY_ABSENT, selection=selection)


def test_selected_profile_identities_bind_the_owner_report():
    # The one positive fixture: the existing selector's result over
    # the shipped synthetic example configuration, carried by the
    # selected configuration and bound to the owner report.
    selection, facts = _ready_online_qualified()
    selected = _selected_profiles()
    assert selection.rerank_profile == selected.rerank
    assert selection.query_profile == selected.query
    assert pss.project_readiness(selection, **facts) \
        == pss.ReadinessOutcome(pss.READINESS_READY, ())


# ------------------------------------------------- representation control


def test_status_body_is_the_canonical_bounded_status_only():
    selection, kwargs = _ready_online_qualified()
    assert pss.status_body(pss.project_liveness()) == "alive"
    ready = pss.project_readiness(selection, **kwargs)
    assert pss.status_body(ready) == "ready"
    kwargs["snapshot"] = _snapshot(ready=False)
    unavailable = pss.project_readiness(selection, **kwargs)
    assert pss.status_body(unavailable) == "unavailable"
    # No identifier, diagnostic field or reason enters the body.
    body = pss.status_body(unavailable)
    for private in (SNAPSHOT_ID, ROUTE_ID, CODE_SCOPE, FALLBACK_NAME,
                    pss.REASON_SNAPSHOT_UNREADY):
        assert private not in body
    assert set(pss.status_body(outcome) for outcome in
               (pss.LivenessOutcome("alive"), ready, unavailable)) \
        == {"alive", "ready", "unavailable"}


@pytest.mark.parametrize("bad", [
    pss.LivenessOutcome("ready"),
    pss.LivenessOutcome("unavailable"),
    pss.ReadinessOutcome("alive"),
])
def test_outward_body_rejects_kind_mismatch(bad):
    # Each outcome kind carries its exact primitive status set.
    with pytest.raises(pss.ServingStatusError) as excinfo:
        pss.status_body(bad)
    assert str(excinfo.value) == pss.ERROR_STATUS


def test_status_body_checks_primitive_before_equality():
    class NominalField:
        def __eq__(self, value):
            raise AssertionError("foreign equality was called")

    with pytest.raises(pss.ServingStatusError) as excinfo:
        pss.status_body(pss.ReadinessOutcome(NominalField()))
    assert str(excinfo.value) == pss.ERROR_STATUS
    with pytest.raises(pss.ServingStatusError) as excinfo:
        pss.status_body(pss.LivenessOutcome(NominalField()))
    assert str(excinfo.value) == pss.ERROR_STATUS


def test_selection_fallback_modes_check_primitive_before_truth_test():
    class NominalField:
        def __bool__(self):
            raise AssertionError("foreign truth test was called")

    with pytest.raises(pss.ServingStatusError) as excinfo:
        pss.project_readiness(_selection(fallback_allowed_modes=NominalField()))
    assert str(excinfo.value) == pss.ERROR_SELECTION


def test_status_body_refuses_foreign_outcomes():
    with pytest.raises(pss.ServingStatusError) as excinfo:
        pss.status_body("alive")
    assert str(excinfo.value) == pss.ERROR_OUTCOME
    with pytest.raises(pss.ServingStatusError) as excinfo:
        pss.status_body(pss.LivenessOutcome("bogus"))
    assert str(excinfo.value) == pss.ERROR_STATUS
    with pytest.raises(pss.ServingStatusError) as excinfo:
        pss.status_body(pss.ReadinessOutcome("maybe", ()))
    assert str(excinfo.value) == pss.ERROR_STATUS


def test_non_admitted_status_representation_is_content_free():
    marker = "synthetic-private-marker"
    for outcome in (pss.LivenessOutcome(marker),
                    pss.ReadinessOutcome(marker, (pss.REASON_SNAPSHOT_ABSENT,))):
        assert marker not in repr(outcome)
    assert repr(pss.LivenessOutcome(marker)) \
        == "LivenessOutcome(status=<non-admitted>)"
    assert repr(pss.ReadinessOutcome(marker)) \
        == "ReadinessOutcome(status=<non-admitted>)"
    # Admitted tokens still render status-only.
    assert repr(pss.LivenessOutcome(pss.LIVENESS_ALIVE)) \
        == "LivenessOutcome(status='alive')"
    assert repr(pss.ReadinessOutcome(pss.READINESS_READY)) \
        == "ReadinessOutcome(status='ready')"


def test_incomplete_nominal_record_has_fixed_content_free_refusal():
    # Missing fields are refused before any unsupported attribute is
    # used.
    for bad in (
        QualificationRecord.model_construct(test_name="GATEWAY-01"),
        QualificationRecord.model_construct(),
        QualificationRecord.model_construct(
            schema_version=1, test_name="GATEWAY-01",
            recorded_at=datetime(2026, 12, 24, tzinfo=timezone.utc)),
    ):
        with pytest.raises(pss.ServingStatusError) as excinfo:
            pss.project_readiness(
                _selection(),
                gateway=_gateway(route_evidence=_evidence(qualification=bad)))
        assert str(excinfo.value) == pss.ERROR_ROUTE_EVIDENCE


def test_outward_readiness_representation_keeps_operator_reasons_private():
    # The fixed operator reasons stay on the operator-side observation;
    # they never enter the outcome representation.
    outcome = pss.project_readiness(_selection())
    assert pss.REASON_SNAPSHOT_ABSENT in outcome.reasons
    assert pss.REASON_SNAPSHOT_ABSENT not in repr(outcome)
    assert repr(outcome) == "ReadinessOutcome(status='unavailable')"


def test_outward_representation_keeps_identifiers_and_diagnostics_private():
    # Canary identifiers that satisfy the canonical shapes but mismatch
    # the selected configuration must never echo into reasons or the
    # body or the representation.
    selection = _selection(route_identity=ROUTE_ID)
    outcome = pss.project_readiness(
        selection, snapshot=_snapshot(),
        policy=_policy(),
        gateway=_gateway(route_identity=CANARY_ROUTE,
                         route_evidence=_evidence(route_identity=CANARY_ROUTE)))
    assert outcome.status == pss.READINESS_UNAVAILABLE
    assert pss.REASON_GATEWAY_MISMATCH in outcome.reasons
    assert pss.REASON_ROUTE_EVIDENCE_MISMATCH in outcome.reasons
    assert pss.REASON_ROUTE_QUALIFICATION_ABSENT in outcome.reasons
    rendered = pss.status_body(outcome) + "\x00" + repr(outcome) \
        + "\x00" + "\x00".join(outcome.reasons)
    assert CANARY not in rendered
    assert CANARY_HEX not in rendered
    assert hashlib.sha256(b"canary-7f3a").hexdigest() not in rendered
    assert all(reason in pss.FIXED_REASONS for reason in outcome.reasons)
