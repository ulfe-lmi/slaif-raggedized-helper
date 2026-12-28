"""Private serving gateway route binding evidence (objective 014,
PAR-014-SERVING-GATEWAY-BINDING-A).

Offline and fully synthetic: the one typed gateway route is generated
here in memory over the pinned v1-responses dialect; no protected
path, supplied_bytes, network route, model or service is touched, and
the producer under test performs no document parsing, startup resource
acquisition, probe, model call, runtime assumption or route selection.
The nominal route evidence is traced field-for-field to the admitted
route's declared model, endpoint, timeout, capability snapshot and
supported dialect through the canonical gateway backend fingerprint,
and it composes with the genuine readiness projection to witness the
fixed route qualification absent result when every other readiness
input passes. The bounded refusals cover a missing or foreign route,
any malformed declared shape accepted by bypassing typed
construction, including a declared address the canonical RouteConfig
URL admission rejects (unsupported scheme, missing host, unsupported
API path, query string, fragment, userinfo), and a changed route
whose evidence cannot match the original route's evidence, each with
the fixed word, no payload, and no cause or context. Existing
legitimately constructed
qualification evidence and all readiness refusal conditions keep
their current behavior.
Baseline NOT_RUN. DHA NONE.
"""

import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import private_online_serving_status as pss
from slaif_raggedized_helper import rerank_profile_readiness as rpr
from slaif_raggedized_helper.model_clients.gateway import gateway_backend_fingerprint
from slaif_raggedized_helper.schema import QualificationRecord

SNAPSHOT_ID = "sha256:" + hashlib.sha256(b"synthetic-gateway-snapshot-a").hexdigest()
CODE_SCOPE = "code-gateway-synthetic-a"
MODEL_SCOPE = "model-gateway-synthetic-a"
RUNTIME_SCOPE = "runtime-gateway-synthetic-a"
EPOCH = 7
CANARY = "canary-gw"
CANARY_HEX = "7e2c" + "00" * 31  # 66 hex chars, wrong sha256 length, must never echo
BASE_URL = "http://127.0.0.1:8138/v1"
BASE_URL_B = "http://127.0.0.1:8139/v1"
MODEL = "synthetic-gateway-model-a"
TIMEOUT = 30.5
_FINGERPRINT_RE = re.compile(r"sha256:[0-9a-f]{64}\Z")

EXAMPLE_CONFIG = Path(__file__).resolve().parents[2] / "config" / "examples" / "example-config.json"

_SELECTED_PROFILES = None


def _selected_profiles():
    # The existing selector's result over the shipped synthetic
    # example configuration: the positive fixture's exact nominal
    # selected rerank and query identities with their canonical roles.
    global _SELECTED_PROFILES
    if _SELECTED_PROFILES is None:
        selection = rpr.select_profiles(cfg.load_config(str(EXAMPLE_CONFIG)))
        assert selection.status == rpr.SELECTION_SELECTED
        assert selection.rerank is not None and selection.query is not None
        _SELECTED_PROFILES = selection
    return _SELECTED_PROFILES


def _capabilities(**overrides):
    base = dict(streaming=True, vision=False, json_mode=False,
                structured_outputs=True, prompt_caching=False,
                stored_responses=False)
    base.update(overrides)
    return cfg.RouteCapabilities(**base)


def _route(**overrides):
    base = dict(base_url=BASE_URL, model=MODEL, timeout_seconds=TIMEOUT,
                capabilities=_capabilities())
    base.update(overrides)
    return cfg.RouteConfig(**base)


def _fingerprint(route):
    return gateway_backend_fingerprint(route)


def _selection(route, **overrides):
    selected = _selected_profiles()
    base = dict(serving_mode=pss.SERVING_MODE_ONLINE, snapshot_id=SNAPSHOT_ID,
                policy_epoch=EPOCH, route_identity=_fingerprint(route),
                code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
                runtime_scope=RUNTIME_SCOPE,
                rerank_profile=selected.rerank, query_profile=selected.query)
    base.update(overrides)
    return pss.ServingStatusSelection(**base)


def _facts(route, evidence):
    # Every readiness input except the route qualification passes:
    # the current snapshot, policy and gateway observations on the
    # selected epoch and route, and the owner's current epoch-bound
    # profile observation over the nominal ready report.
    selected = _selected_profiles()
    return dict(
        snapshot=pss.SnapshotObservation(SNAPSHOT_ID, EPOCH, True),
        policy=pss.PolicyObservation(EPOCH, True),
        gateway=pss.GatewayObservation(_fingerprint(route), EPOCH, True,
                                       evidence),
        profile=pss.ProfileObservation(
            rpr.ProfileReadinessReport(
                rpr.SelectionReport(rpr.SELECTION_SELECTED,
                                    selected.rerank, selected.query,
                                    None),
                rpr.ReadinessAssessment(rpr.READINESS_READY, (), True,
                                        True, "qualified", ())),
            EPOCH),
    )


def _record(**overrides):
    base = dict(test_name=pss.GATEWAY_QUALIFICATION_TEST_NAME,
                recorded_at=datetime(2026, 12, 27, tzinfo=timezone.utc),
                code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
                runtime_scope=RUNTIME_SCOPE, mode="live", status="pass")
    base.update(overrides)
    return QualificationRecord(**base)


# ------------------------------------------------- nominal producer


def test_nominal_route_evidence_traces_the_configured_route():
    route = _route()
    evidence = pss.nominal_route_evidence(route)
    assert type(evidence) is pss.RouteEvidence
    # The identity is the canonical gateway backend fingerprint of the
    # admitted configured route, in the admitted route identity shape.
    assert evidence.route_identity == _fingerprint(route)
    assert _FINGERPRINT_RE.fullmatch(evidence.route_identity) is not None
    # The dialect is the route's configured supported dialect, pinned.
    assert evidence.api == pss.GATEWAY_RESPONSES_API == route.api
    # The qualification is absent on the nominal evidence.
    assert evidence.qualification is None
    # The identity traces to the exact declared model, endpoint,
    # timeout and capability snapshot: a change of any one of them
    # changes the fingerprint, so only the admitted route's values
    # produce the returned identity.
    for other in (_route(model=MODEL + "-b"), _route(base_url=BASE_URL_B),
                  _route(timeout_seconds=TIMEOUT + 0.5),
                  _route(capabilities=_capabilities(streaming=False))):
        assert pss.nominal_route_evidence(other).route_identity \
            != evidence.route_identity
        assert _fingerprint(other) != _fingerprint(route)


def test_nominal_evidence_composes_to_route_qualification_absent():
    route = _route()
    evidence = pss.nominal_route_evidence(route)
    selection = _selection(route)
    outcome = pss.project_readiness(selection, **_facts(route, evidence))
    assert type(outcome) is pss.ReadinessOutcome
    assert outcome.status == pss.READINESS_UNAVAILABLE
    # Every other readiness input passes: the one fixed reason is the
    # absent route qualification on the nominal evidence.
    assert outcome.reasons == (pss.REASON_ROUTE_QUALIFICATION_ABSENT,)
    # The same composition with existing legitimately constructed
    # qualification evidence bound to the route and scopes establishes
    # readiness: the absence is the only withheld input.
    qualified = pss.RouteEvidence(evidence.route_identity, evidence.api,
                                  _record())
    outcome = pss.project_readiness(selection, **_facts(route, qualified))
    assert outcome == pss.ReadinessOutcome(pss.READINESS_READY, ())
    assert pss.status_body(outcome) == "ready"


def test_changed_route_cannot_match_the_original_route_evidence():
    route = _route()
    evidence = pss.nominal_route_evidence(route)
    for other in (_route(model=MODEL + "-b"), _route(base_url=BASE_URL_B),
                  _route(timeout_seconds=TIMEOUT + 0.5),
                  _route(capabilities=_capabilities(vision=True))):
        other_evidence = pss.nominal_route_evidence(other)
        assert other_evidence.route_identity != evidence.route_identity
        # A changed route's evidence under the original selection is
        # mismatched route evidence, never an established binding.
        selection = _selection(route)
        outcome = pss.project_readiness(selection,
                                        **_facts(route, other_evidence))
        assert outcome.status == pss.READINESS_UNAVAILABLE
        assert pss.REASON_ROUTE_EVIDENCE_MISMATCH in outcome.reasons


# ------------------------------------------------------------ refusals


def test_missing_or_foreign_route_refusals_are_content_free():
    # Absent (None) is the missing route; a foreign shape is anything
    # other than the admitted typed route, including one with the same
    # declared field names.
    foreign = SimpleNamespace(model=MODEL, base_url=BASE_URL,
                              timeout_seconds=TIMEOUT,
                              capabilities=_capabilities())
    for bad in (None, "synthetic-route", {"model": CANARY}, foreign,
                _capabilities(), object()):
        with pytest.raises(pss.ServingStatusError) as excinfo:
            pss.nominal_route_evidence(bad)
        assert str(excinfo.value) == pss.ERROR_ROUTE
        assert CANARY not in str(excinfo.value)
        assert CANARY_HEX not in str(excinfo.value)
        assert excinfo.value.__cause__ is None
        assert excinfo.value.__context__ is None


def test_bypass_constructed_malformed_route_refusals_are_content_free():
    # Nominal field types and bounds, and the canonical RouteConfig
    # URL admission over the declared address, are checked before any
    # fingerprinting: a bypass-constructed route with a wrong declared
    # shape refuses with the fixed word and no route content.
    for bad in (
        cfg.RouteConfig.model_construct(),
        cfg.RouteConfig.model_construct(base_url=BASE_URL),
        cfg.RouteConfig.model_construct(base_url="", model=MODEL,
                                        timeout_seconds=TIMEOUT,
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url="x" * 1025, model=MODEL,
                                        timeout_seconds=TIMEOUT,
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url=4, model=MODEL,
                                        timeout_seconds=TIMEOUT,
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url="ftp://127.0.0.1:8138/v1",
                                        model=MODEL,
                                        timeout_seconds=TIMEOUT,
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url="http:///v1",
                                        model=MODEL,
                                        timeout_seconds=TIMEOUT,
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url="http://127.0.0.1:8138/v2",
                                        model=MODEL,
                                        timeout_seconds=TIMEOUT,
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url=BASE_URL + "?token=x",
                                        model=MODEL,
                                        timeout_seconds=TIMEOUT,
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url=BASE_URL + "#x",
                                        model=MODEL,
                                        timeout_seconds=TIMEOUT,
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url="http://user:pw@127.0.0.1:8138/v1",
                                        model=MODEL,
                                        timeout_seconds=TIMEOUT,
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url=BASE_URL, model="",
                                        timeout_seconds=TIMEOUT,
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url=BASE_URL,
                                        model="x" * 257,
                                        timeout_seconds=TIMEOUT,
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url=BASE_URL, model=9,
                                        timeout_seconds=TIMEOUT,
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url=BASE_URL, model=MODEL,
                                        api="v1 chat",
                                        timeout_seconds=TIMEOUT,
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url=BASE_URL, model=MODEL,
                                        api=9,
                                        timeout_seconds=TIMEOUT,
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url=BASE_URL, model=MODEL,
                                        timeout_seconds=0,
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url=BASE_URL, model=MODEL,
                                        timeout_seconds=-TIMEOUT,
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url=BASE_URL, model=MODEL,
                                        timeout_seconds=float("nan"),
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url=BASE_URL, model=MODEL,
                                        timeout_seconds=True,
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url=BASE_URL, model=MODEL,
                                        timeout_seconds="30",
                                        capabilities=_capabilities()),
        cfg.RouteConfig.model_construct(base_url=BASE_URL, model=MODEL,
                                        timeout_seconds=TIMEOUT,
                                        capabilities=None),
        cfg.RouteConfig.model_construct(base_url=BASE_URL, model=MODEL,
                                        timeout_seconds=TIMEOUT,
                                        capabilities={"streaming": True}),
        cfg.RouteConfig.model_construct(
            base_url=BASE_URL, model=MODEL, timeout_seconds=TIMEOUT,
            capabilities=cfg.RouteCapabilities.model_construct(
                streaming="yes", vision=False, json_mode=False,
                structured_outputs=True, prompt_caching=False,
                stored_responses=False)),
    ):
        with pytest.raises(pss.ServingStatusError) as excinfo:
            pss.nominal_route_evidence(bad)
        assert str(excinfo.value) == pss.ERROR_ROUTE
        assert CANARY not in str(excinfo.value)
        assert CANARY_HEX not in str(excinfo.value)
        assert excinfo.value.__cause__ is None
        assert excinfo.value.__context__ is None


def test_typed_route_changes_are_not_refusals():
    # A changed but valid admitted route is a different binding, not a
    # malformed shape: the producer returns its own nominal evidence.
    other = _route(model=MODEL + "-b", base_url=BASE_URL_B,
                   timeout_seconds=TIMEOUT + 0.5,
                   capabilities=_capabilities(streaming=False))
    evidence = pss.nominal_route_evidence(other)
    assert type(evidence) is pss.RouteEvidence
    assert evidence.route_identity == _fingerprint(other)
    assert evidence.api == pss.GATEWAY_RESPONSES_API
    assert evidence.qualification is None
