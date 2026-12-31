"""Bounded private serving configured selection evidence
(objective 014, PAR-014-SERVING-CONFIGURED-SELECTION-A).

Offline and fully synthetic: every root is a private temporary
directory owned by the test and every byte is generated here; no real
protected path, supplied_bytes, network route, model or service is
touched.  The test-side canonical selection emitter and the test-side
wire emitter are independent re-derivations, so the reader and the
parser are never their own oracles.  The bounded configured selection
is exercised against the real policy-bound selected enriched startup
observation over the real reviewed capture reader, the real semantic
policy parser, the real selected enriched observation and the real
resident CPU session over the controlled synthetic worker fixture,
together with a typed operator configuration carrying an explicit
synthetic gateway route: the returned nominal selection and route
evidence carry the exact declared and observed fields, the readiness
projection keeps its bounded unavailable result when the
authoritative gateway and worker evidence is absent, and the bounded
controls (an absent or malformed configured route, an absent or
wrong-purpose configured profile, an incompatible fallback
declaration, an absent or unready startup observation, malformed or
missing scope fields and a partially initialized nominal input) each
keep the existing fixed content-free private status refusal with no
underlying diagnostic.  All synthetic and offline: the owned
127.0.0.1 loopback, the cached synthetic native fixture and the
approved pinned synthetic CPU setup are the only execution, and the
resident session runs the controlled synthetic worker and loads no
model package or weights.  Baseline NOT_RUN. DHA NONE.
"""

import dataclasses
import hashlib
import inspect
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "unit"))

import test_contextualization_owned_reuse as v2  # noqa: E402
from test_enriched_snapshot_file_builder_composition import (  # noqa: E402
    _ids,
    _third_original,
)
from test_enriched_snapshot_query_composition import (  # noqa: E402
    TEXT,
    _bound_builder,
    _session,
)
from test_enriched_snapshot_selection_composition import (  # noqa: E402
    final_id_of,
    publish,
    select,
    tree,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: F401
    dual,
)
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_enriched_verified_partition_composition import (  # noqa: E402
    _owners,
)

from slaif_raggedized_helper import (  # noqa: E402
    config as cfg,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_policy_observation as obs,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_status as pss,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_capture as ppc,
)
from slaif_raggedized_helper import (  # noqa: E402
    query_embedding as q,
)
from slaif_raggedized_helper import (  # noqa: E402
    raw_snapshot_selection as selection,
)
from slaif_raggedized_helper import (  # noqa: E402
    rerank_profile_readiness as rpr,
)
from slaif_raggedized_helper.model_clients.gateway import (  # noqa: E402
    gateway_backend_fingerprint,
)
from slaif_raggedized_helper.schema import QualificationRecord  # noqa: E402

# The policy capture wire of the ordinary positive fixture: one
# principal and one document rule over the exact framed grammar.
_KIND = "slaif-current-policy-selection-v1"
_SELECTION = "current-policy.json"
_MAGIC = b"slaif-supplied-policy-view-v1\n"
SUPPLIED = b"synthetic-supp-bytes-" + b"a" * 22  # exactly 43
PRINCIPAL_ID = "alpha-1"
VERIFIER = hashlib.sha256(SUPPLIED).digest()
OPERATIONS = ("search", "sources:read")
CORPORA = ("corpus-a",)
LABELS = ("label-a",)
DOC_ID = "doc-1"
REVISION_ID = "sha256:" + "0" * 64
SCOPE_DIGEST = "f" * 64
GENERATION = 7
SNAPSHOT_ID = "sha256:" + hashlib.sha256(
    b"synthetic-configured-snapshot-a").hexdigest()

# The explicit synthetic gateway route and the independently supplied
# current scopes of the positive fixture.
BASE_URL = "http://127.0.0.1:8140/v1"
MODEL = "synthetic-configured-model-a"
TIMEOUT = 30.5
CODE_SCOPE = "code-configured-synthetic-a"
MODEL_SCOPE = "model-configured-synthetic-a"
RUNTIME_SCOPE = "runtime-configured-synthetic-a"
RERANK_NAME = "configured-rerank-gpu"
QUERY_NAME = "configured-query-cpu"
FALLBACK_NAME = "configured-fallback-a"
CANARY = "canary-cs"
_FINGERPRINT_RE = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _render_selection(generation, wire_bytes, wire_sha256):
    return json.dumps(
        {
            "generation": generation,
            "kind": _KIND,
            "schema": 1,
            "wire_bytes": wire_bytes,
            "wire_sha256": wire_sha256,
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("ascii")


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _write_private(path, data, mode=0o400):
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.write(fd, data)
    finally:
        os.close(fd)
    os.chmod(str(path), mode)


def _make_root(directory, generation, payload):
    directory = Path(directory)
    directory.mkdir(mode=0o700)
    os.chmod(str(directory), 0o700)
    _write_private(directory / _SELECTION,
                   _render_selection(generation, len(payload),
                                     _digest(payload)))
    _write_private(directory / (_digest(payload) + ".bin"), payload)
    return directory


def _u32(value):
    return value.to_bytes(4, "big")


def _s(text):
    raw = text.encode("utf-8")
    return _u32(len(raw)) + raw


def encode_principal(principal_id, verifier, operations, corpora=(),
                     versions=(), labels=()):
    parts = [_s(principal_id), _u32(32) + verifier, _u32(len(operations))]
    for operation in operations:
        parts.append(_s(operation))
    parts.append(_u32(1))
    for values in (corpora, versions, labels):
        parts.append(_u32(len(values)))
        for value in values:
            parts.append(_s(value))
    return b"".join(parts)


def encode_policy(principals, documents):
    # Independent test-side wire framing per the typed component
    # grammar.
    parts = [_MAGIC, _u32(1), _u32(len(principals))]
    for principal in principals:
        parts.append(encode_principal(*principal))
    parts.append(_u32(len(documents)))
    for document_id, pairs in documents:
        parts.append(_s(document_id))
        parts.append(_u32(len(pairs)))
        for revision_id, scope_digest in pairs:
            parts.append(_s(revision_id))
            parts.append(_s(scope_digest))
    return b"".join(parts)


def _payload():
    principals = [(PRINCIPAL_ID, VERIFIER, OPERATIONS, CORPORA, (), LABELS)]
    documents = [(DOC_ID, [(REVISION_ID, SCOPE_DIGEST)])]
    return encode_policy(principals, documents)


_PAYLOAD = _payload()


def _capabilities(**overrides):
    base = dict(streaming=False, vision=False, json_mode=False,
                structured_outputs=False, prompt_caching=False,
                stored_responses=False)
    base.update(overrides)
    return cfg.RouteCapabilities(**base)


def _route(**overrides):
    base = dict(base_url=BASE_URL, model=MODEL, timeout_seconds=TIMEOUT,
                capabilities=_capabilities())
    base.update(overrides)
    return cfg.RouteConfig(**base)


def _profile(name, purpose, device, dtype):
    return cfg.ProfileConfig(name=name, purpose=purpose, device=device,
                             dtype=dtype)


def _default_profiles():
    return [
        _profile(RERANK_NAME, cfg.ProfilePurpose.ONLINE_RERANK,
                 cfg.Device.GPU, cfg.Dtype.FP16),
        _profile(QUERY_NAME, cfg.ProfilePurpose.ONLINE_QUERY_EMBEDDING,
                 cfg.Device.CPU, cfg.Dtype.FP32),
    ]


def _config(route, profiles, fallback=None):
    # The already loaded nominal operator configuration: the exact
    # typed top-level model with its actual configured gateway route
    # and the declared profile set.
    generator = dict(
        route=route,
        context_expected_tokens=32768,
        output_reserve_tokens=1536,
        deadline_seconds=120.0,
        max_inflight=1,
    )
    if fallback is not None:
        generator["fallback"] = fallback
        generator["degradation"] = cfg.DegradationPolicy(
            enabled=True, allow=[cfg.DegradationStep(name=fallback)])
    return cfg.RaggedizedConfig(
        schema_version=1,
        generator=cfg.GeneratorConfig(**generator),
        profiles=list(profiles),
    )


def _bypass_config(route, profiles=None, fallback=None):
    # A partially initialized nominal input: the exact typed classes
    # with only the declared attributes, accepted by bypassing typed
    # construction.
    return cfg.RaggedizedConfig.model_construct(
        generator=cfg.GeneratorConfig.model_construct(
            route=route, fallback=fallback),
        profiles=list(profiles) if profiles is not None else None)


def _snapshot(snapshot_id=SNAPSHOT_ID, epoch=GENERATION, ready=True,
              **overrides):
    base = dict(snapshot_id=snapshot_id, policy_epoch=epoch, ready=ready)
    base.update(overrides)
    return pss.SnapshotObservation(**base)


def _record(**overrides):
    base = dict(test_name=pss.GATEWAY_QUALIFICATION_TEST_NAME,
                recorded_at=datetime(2026, 12, 27, tzinfo=timezone.utc),
                code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
                runtime_scope=RUNTIME_SCOPE, mode="live", status="pass")
    base.update(overrides)
    return QualificationRecord(**base)


def _count_encode(monkeypatch):
    # One class-level guard over the shared guarded encode: every
    # resident encode path reaches it, so a non-empty trace is
    # actual observation-time encoding work.
    encoded = []
    real_guarded = q.ResidentQueryEncoder._encode_guarded

    def counted_guarded(self, *args, **kwargs):
        encoded.append(1)
        return real_guarded(self, *args, **kwargs)

    monkeypatch.setattr(q.ResidentQueryEncoder, "_encode_guarded",
                        counted_guarded)
    return encoded


def _count_loads(monkeypatch):
    loads = []
    real_load = selection.reader.load_enriched_directory

    def counting_load(*args, **kwargs):
        loads.append(1)
        return real_load(*args, **kwargs)

    monkeypatch.setattr(selection.reader, "load_enriched_directory",
                        counting_load)
    return loads


def _refused(word, *args, **kwargs):
    # The existing fixed content-free private status refusal: the
    # fixed word, no payload, and no underlying diagnostic.
    with pytest.raises(pss.ServingStatusError) as excinfo:
        pss.configured_online_selection(*args, **kwargs)
    error = excinfo.value
    assert type(error) is pss.ServingStatusError
    assert str(error) == word
    assert CANARY not in str(error)
    assert error.__cause__ is None
    assert error.__context__ is None
    return error


@pytest.fixture()
def configured_online_world(dual, tmp_path, monkeypatch):  # noqa: F811
    # The real selected product setup: one actual final enriched
    # publication bound, before publication, to the actual admitted
    # encoder space, definition, query policy and execution
    # fingerprints of the separately controlled resident CPU session
    # over the controlled synthetic worker fixture, selected at
    # generation 1.
    d = dual
    rev_e, bundle_e_id = _third_original(d, tmp_path)
    root = tmp_path / "enriched-root"
    root.mkdir(mode=0o700)
    encoder, identity = _session(d, tmp_path, monkeypatch)
    try:
        staged = _bound_builder(d, _ids(d, bundle_e_id), identity)
        final_id = final_id_of(staged.core_bytes)
        published = publish(d, root, staged.core_bytes, staged.files)
        assert published.created and published.snapshot_id == final_id
        first = select(d, root, final_id)
        assert first.pointer.generation == 1
        yield dict(
            d=d,
            root=root,
            encoder=encoder,
            identity=identity,
            final_id=final_id,
            pointer=first.pointer.pointer_bytes,
        )
    finally:
        encoder.close()


def _observe_startup(w, reader, end):
    d = w["d"]
    return obs.observe_startup_snapshot_policy(
        reader,
        w["final_id"],
        1,
        d["store"],
        d["derived"],
        str(w["root"]),
        w["encoder"],
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
        end=end,
    )


# ------------------------------------------------------------- origins/API


def test_module_origin_is_assigned_worktree():
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (cfg, obs, ppc, pss, q, selection, rpr):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), \
            "module origin outside assigned worktree"


def test_configured_selection_keeps_the_existing_owner_contract():
    # The new association is added under its own fixed parameter form
    # over the existing nominal types, and it adds no outward
    # vocabulary of its own.
    sig = inspect.signature(pss.configured_online_selection)
    assert list(sig.parameters) == [
        "config", "snapshot", "rerank_profile", "query_profile",
        "code_scope", "model_scope", "runtime_scope"]
    for name in ("config", "snapshot", "rerank_profile", "query_profile"):
        assert sig.parameters[name].kind \
            is inspect.Parameter.POSITIONAL_OR_KEYWORD
    for name in ("code_scope", "model_scope", "runtime_scope"):
        assert sig.parameters[name].kind is inspect.Parameter.KEYWORD_ONLY
    # The fixed word refusal vocabulary is the existing one: the new
    # association refuses with the existing fixed words only.
    error_words = sorted(name for name in dir(pss)
                         if name.startswith("ERROR_"))
    assert error_words == [
        "ERROR_FALLBACK", "ERROR_GATEWAY", "ERROR_OUTCOME", "ERROR_POLICY",
        "ERROR_PROFILE", "ERROR_ROUTE", "ERROR_ROUTE_EVIDENCE",
        "ERROR_SELECTION", "ERROR_SNAPSHOT", "ERROR_STATUS"]
    assert [field.name
            for field in dataclasses.fields(pss.ServingStatusSelection)] == [
        "serving_mode", "snapshot_id", "policy_epoch", "route_identity",
        "code_scope", "model_scope", "runtime_scope", "fallback_name",
        "fallback_scope", "fallback_allowed_modes", "rerank_profile",
        "query_profile"]
    assert [field.name
            for field in dataclasses.fields(pss.RouteEvidence)] == [
        "route_identity", "api", "qualification"]
    assert [field.name
            for field in dataclasses.fields(pss.SnapshotObservation)] == [
        "snapshot_id", "policy_epoch", "ready"]


def test_module_performs_no_foreign_machinery():
    # The selection is bounded: no transport, model, header, source
    # or listener machinery enters the module.
    source = inspect.getsource(pss)
    for token in ("threading", "subprocess", "urllib", "http.client",
                  "requests", "signal", "socket.socket(", "listen(",
                  "bind(", "accept(", "Popen(", "fork("):
        assert token not in source, \
            "status owner gained " + token + " machinery"


# --------------------------------------------------------------- positive


def test_configured_selection_associates_the_exact_declared_and_observed_fields(
        configured_online_world, tmp_path, monkeypatch):
    # The positive synthetic fixture: a real policy-bound selected
    # enriched startup observation composed with a typed operator
    # configuration carrying an explicit synthetic gateway route.
    # The existing gateway and profile derivations supply the actual
    # configured identities, the returned nominal selection and route
    # evidence carry the exact declared and observed fields, the
    # readiness projection keeps its bounded unavailable result when
    # the authoritative gateway and worker evidence is absent, and no
    # configuration reload, network work, model work, request
    # admission or publication mutation occurs.
    w = configured_online_world
    root = _make_root(tmp_path / "policy-root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    loads = _count_loads(monkeypatch)
    encoded = _count_encode(monkeypatch)
    end = time.monotonic() + 30.0
    snapshot = _observe_startup(w, reader, end)
    assert type(snapshot) is pss.SnapshotObservation
    assert snapshot.snapshot_id == w["final_id"]
    assert snapshot.policy_epoch == GENERATION
    assert snapshot.ready is True
    # The observation-time work is the one bounded enriched load and
    # no encoder work of any kind.
    assert loads == [1]
    assert encoded == []
    before = tree(w["root"])
    route = _route()
    config = _config(route, _default_profiles())
    selection, evidence = pss.configured_online_selection(
        config, snapshot, RERANK_NAME, QUERY_NAME,
        code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
        runtime_scope=RUNTIME_SCOPE)
    # The selection association itself performs no load and no
    # encoder work of any kind.
    assert loads == [1]
    assert encoded == []
    assert type(selection) is pss.ServingStatusSelection
    assert type(evidence) is pss.RouteEvidence
    # The normal online mode over the observed snapshot identity and
    # policy epoch ...
    assert selection.serving_mode == pss.SERVING_MODE_ONLINE
    assert selection.snapshot_id == w["final_id"] == snapshot.snapshot_id
    assert selection.policy_epoch == GENERATION == snapshot.policy_epoch
    # ... the exact configured route identity ...
    assert selection.route_identity == gateway_backend_fingerprint(route)
    assert _FINGERPRINT_RE.fullmatch(selection.route_identity) is not None
    # ... the selected rerank and query profile identities ...
    assert selection.rerank_profile == rpr.ProfileIdentity(
        RERANK_NAME, pss.RERANK_ROLE_PURPOSE, "gpu", "fp16")
    assert selection.query_profile == rpr.ProfileIdentity(
        QUERY_NAME, pss.QUERY_ROLE_PURPOSE, "cpu", "fp32")
    # ... and the trusted scopes, with the fallback absent.
    assert selection.code_scope == CODE_SCOPE
    assert selection.model_scope == MODEL_SCOPE
    assert selection.runtime_scope == RUNTIME_SCOPE
    assert selection.fallback_name is None
    assert selection.fallback_scope is None
    assert selection.fallback_allowed_modes == ()
    # The nominal route evidence carries the exact configured route
    # identity and its pinned dialect with the qualification absent.
    assert evidence.route_identity == selection.route_identity
    assert evidence.api == pss.GATEWAY_RESPONSES_API == route.api
    assert evidence.qualification is None
    # The existing derivations supply the actual configured
    # identities: the reviewed nominal route derivation and the
    # existing dual-role profile selector agree with the association.
    assert evidence == pss.nominal_route_evidence(route)
    derived = rpr.select_profiles(config, RERANK_NAME, QUERY_NAME)
    assert derived.status == rpr.SELECTION_SELECTED
    assert (derived.rerank, derived.query) == \
        (selection.rerank_profile, selection.query_profile)
    # The readiness projection keeps its bounded unavailable result
    # when the authoritative gateway and worker evidence is absent.
    outcome = pss.project_readiness(selection)
    assert type(outcome) is pss.ReadinessOutcome
    assert outcome.status == pss.READINESS_UNAVAILABLE
    assert outcome.reasons == (
        pss.REASON_SNAPSHOT_ABSENT, pss.REASON_POLICY_ABSENT,
        pss.REASON_GATEWAY_ABSENT, pss.REASON_ROUTE_EVIDENCE_ABSENT,
        pss.REASON_PROFILE_ABSENT)
    assert pss.status_body(outcome) == pss.READINESS_UNAVAILABLE
    # The same derived association composes to the existing
    # readiness projection with the authoritative trusted evidence
    # bound to its exact fields.
    outcome = pss.project_readiness(
        selection,
        snapshot=snapshot,
        policy=pss.PolicyObservation(GENERATION, True),
        gateway=pss.GatewayObservation(
            selection.route_identity, GENERATION, True,
            pss.RouteEvidence(selection.route_identity,
                              pss.GATEWAY_RESPONSES_API, _record())),
        profile=pss.ProfileObservation(
            rpr.ProfileReadinessReport(
                rpr.SelectionReport(rpr.SELECTION_SELECTED,
                                    selection.rerank_profile,
                                    selection.query_profile, None),
                rpr.ReadinessAssessment(rpr.READINESS_READY, (), True,
                                        True, "qualified", ())),
            GENERATION))
    assert outcome == pss.ReadinessOutcome(pss.READINESS_READY, ())
    assert pss.status_body(outcome) == pss.READINESS_READY
    # The pointer bytes and the private root stay unchanged, and the
    # borrowed caller-owned encoder stays available for normal use.
    assert (w["root"] / "current.json").read_bytes() == w["pointer"]
    assert tree(w["root"]) == before
    query = w["encoder"].encode_query(TEXT)
    assert type(query) is q.QueryEmbedding
    assert encoded == [1]
    # No observation or configuration content enters the outward
    # bounded result.
    assert CANARY not in repr(selection) and CANARY not in repr(evidence)
    assert str(root) not in repr(selection)


# -------------------------------------------------------- bounded controls


def _light_config(route, profiles=None, fallback=None):
    return _config(route, _default_profiles() if profiles is None
                   else profiles, fallback)


def _light_bypass(route, profiles=None, fallback=None):
    return _bypass_config(route, _default_profiles() if profiles is None
                          else profiles, fallback)


@pytest.mark.parametrize(
    ("config", "word"),
    [
        # Absent configured route.
        (_light_config(None), pss.ERROR_ROUTE),
        # Foreign route shape with the same declared field names.
        (_light_bypass(SimpleNamespace(
            model=MODEL, base_url=BASE_URL, timeout_seconds=TIMEOUT,
            capabilities=_capabilities())), pss.ERROR_ROUTE),
        # Partially initialized route.
        (_light_bypass(cfg.RouteConfig.model_construct()), pss.ERROR_ROUTE),
        (_light_bypass(cfg.RouteConfig.model_construct(base_url=BASE_URL)),
         pss.ERROR_ROUTE),
        # A declared address the canonical RouteConfig URL admission
        # rejects, accepted by bypassing typed construction.
        (_light_bypass(cfg.RouteConfig.model_construct(
            base_url=BASE_URL + "?q=1", model=MODEL,
            timeout_seconds=TIMEOUT, capabilities=_capabilities())),
         pss.ERROR_ROUTE),
        (_light_bypass(cfg.RouteConfig.model_construct(
            base_url="ftp://127.0.0.1:8140/v1", model=MODEL,
            timeout_seconds=TIMEOUT, capabilities=_capabilities())),
         pss.ERROR_ROUTE),
        # A declared dialect other than the pinned one.
        (_light_bypass(cfg.RouteConfig.model_construct(
            base_url=BASE_URL, model=MODEL, api="v1-chat",
            timeout_seconds=TIMEOUT, capabilities=_capabilities())),
         pss.ERROR_ROUTE),
    ],
    ids=["absent-route", "foreign-route", "partial-route-0",
         "partial-route-1", "route-query-string", "route-foreign-scheme",
         "route-foreign-dialect"],
)
def test_absent_or_malformed_configured_route_refused(config, word):
    _refused(word, config, _snapshot(), RERANK_NAME, QUERY_NAME,
             code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
             runtime_scope=RUNTIME_SCOPE)


@pytest.mark.parametrize(
    ("profiles", "rerank", "query", "word"),
    [
        # Absent configured profiles.
        ([_default_profiles()[1]], RERANK_NAME, QUERY_NAME,
         pss.ERROR_SELECTION),
        ([_default_profiles()[0]], RERANK_NAME, QUERY_NAME,
         pss.ERROR_SELECTION),
        # A wrong-purpose configured profile in the rerank slot.
        (_default_profiles(), QUERY_NAME, QUERY_NAME, pss.ERROR_SELECTION),
        # A foreign (non-string) configured profile name.
        (_default_profiles(), 123, QUERY_NAME, pss.ERROR_SELECTION),
    ],
    ids=["absent-rerank", "absent-query", "wrong-purpose", "foreign-name"],
)
def test_absent_or_wrong_purpose_configured_profile_refused(
        profiles, rerank, query, word):
    config = _light_config(_route(), profiles)
    _refused(word, config, _snapshot(), rerank, query,
             code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
             runtime_scope=RUNTIME_SCOPE)


def test_incompatible_fallback_declaration_refused():
    # The ordinary gateway-only online selection admits no configured
    # fallback: the explicitly declared fallback keeps the fixed word.
    config = _light_config(_route(), fallback=FALLBACK_NAME)
    assert config.generator.fallback == FALLBACK_NAME
    _refused(pss.ERROR_SELECTION, config, _snapshot(), RERANK_NAME,
             QUERY_NAME, code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
             runtime_scope=RUNTIME_SCOPE)


@pytest.mark.parametrize(
    ("snapshot", "word"),
    [
        # Absent startup observation.
        (None, pss.ERROR_SNAPSHOT),
        # Unready startup observation.
        (_snapshot(ready=False), pss.ERROR_SNAPSHOT),
        # Foreign observation shape with the same declared fields.
        (SimpleNamespace(snapshot_id=SNAPSHOT_ID, policy_epoch=GENERATION,
                         ready=True), pss.ERROR_SNAPSHOT),
        # Malformed declared observation shape.
        (_snapshot(snapshot_id="raw-identity"), pss.ERROR_SNAPSHOT),
    ],
    ids=["absent-snapshot", "unready-snapshot", "foreign-snapshot",
         "malformed-snapshot"],
)
def test_absent_or_unready_startup_observation_refused(snapshot, word):
    config = _light_config(_route())
    _refused(word, config, snapshot, RERANK_NAME, QUERY_NAME,
             code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
             runtime_scope=RUNTIME_SCOPE)


class _RecordingObservation:
    # A foreign observation shape with the same declared field
    # names: every property access is recorded and raises the
    # synthetic marker, so any snapshot attribute read before the
    # exact nominal type admission is witnessed.

    def __init__(self):
        self.accesses = []

    def _marker(self, field):
        self.accesses.append(field)
        raise AssertionError("snapshot property read: " + field)

    @property
    def snapshot_id(self):
        return self._marker("snapshot_id")

    @property
    def policy_epoch(self):
        return self._marker("policy_epoch")

    @property
    def ready(self):
        return self._marker("ready")


def test_foreign_startup_observation_admitted_without_property_read():
    # The exact nominal observation type is admitted before every
    # snapshot attribute read: the foreign shape with the same
    # declared field names records no property call and keeps the
    # existing fixed refusal.
    foreign = _RecordingObservation()
    _refused(pss.ERROR_SNAPSHOT, _light_config(_route()), foreign,
             RERANK_NAME, QUERY_NAME, code_scope=CODE_SCOPE,
             model_scope=MODEL_SCOPE, runtime_scope=RUNTIME_SCOPE)
    assert foreign.accesses == []


def _partial_snapshot(missing):
    # A partially initialized nominal observation: the exact typed
    # class with the declared field absent.
    partial = object.__new__(pss.SnapshotObservation)
    fields = {"snapshot_id": SNAPSHOT_ID, "policy_epoch": GENERATION,
              "ready": True}
    for name, value in fields.items():
        if name != missing:
            object.__setattr__(partial, name, value)
    return partial


@pytest.mark.parametrize(
    "missing",
    ["snapshot_id", "policy_epoch", "ready"],
)
def test_partially_initialized_snapshot_observation_refused(missing):
    config = _light_config(_route())
    _refused(pss.ERROR_SNAPSHOT, config, _partial_snapshot(missing),
             RERANK_NAME, QUERY_NAME, code_scope=CODE_SCOPE,
             model_scope=MODEL_SCOPE, runtime_scope=RUNTIME_SCOPE)


@pytest.mark.parametrize(
    ("code", "model", "runtime"),
    [
        (None, MODEL_SCOPE, RUNTIME_SCOPE),
        ("", MODEL_SCOPE, RUNTIME_SCOPE),
        ("x" * 129, MODEL_SCOPE, RUNTIME_SCOPE),
        (30, MODEL_SCOPE, RUNTIME_SCOPE),
        (CODE_SCOPE, None, RUNTIME_SCOPE),
        (CODE_SCOPE, "x" * 257, RUNTIME_SCOPE),
        (CODE_SCOPE, MODEL_SCOPE, None),
        (CODE_SCOPE, MODEL_SCOPE, "x" * 257),
        (CODE_SCOPE, MODEL_SCOPE, True),
    ],
    ids=["code-missing", "code-empty", "code-overbound", "code-nonstr",
         "model-missing", "model-overbound", "runtime-missing",
         "runtime-overbound", "runtime-nonstr"],
)
def test_malformed_or_missing_scope_fields_refused(code, model, runtime):
    config = _light_config(_route())
    _refused(pss.ERROR_SELECTION, config, _snapshot(), RERANK_NAME,
             QUERY_NAME, code_scope=code, model_scope=model,
             runtime_scope=runtime)


@pytest.mark.parametrize(
    "config",
    [
        # A partially initialized nominal configuration: the exact
        # typed classes with no declared attributes.
        cfg.RaggedizedConfig.model_construct(),
        # The nominal generator and route declared, but the nominal
        # profile set missing.
        _bypass_config(_route(), profiles=None),
        # A foreign generator block with the same declared field
        # names, accepted by bypassing typed construction.
        cfg.RaggedizedConfig.model_construct(
            generator=SimpleNamespace(route=_route(), fallback=None),
            profiles=_default_profiles()),
        # A profile entry that is not the exact typed profile model.
        _bypass_config(_route(), profiles=["not-a-profile"]),
    ],
    ids=["uninitialized-config", "missing-profiles", "foreign-generator",
         "foreign-profile-entry"],
)
def test_partially_initialized_nominal_input_refused(config):
    _refused(pss.ERROR_SELECTION, config, _snapshot(), RERANK_NAME,
             QUERY_NAME, code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
             runtime_scope=RUNTIME_SCOPE)


def _partial_profile(missing):
    # A partially initialized nominal profile: the exact typed class
    # with the declared field absent, accepted by bypassing typed
    # construction.
    fields = {"name": RERANK_NAME,
              "purpose": cfg.ProfilePurpose.ONLINE_RERANK,
              "device": cfg.Device.GPU, "dtype": cfg.Dtype.FP16}
    declared = {name: value for name, value in fields.items()
                if name != missing}
    return cfg.ProfileConfig.model_construct(**declared)


@pytest.mark.parametrize(
    "missing",
    ["name", "purpose", "dtype"],
)
def test_partially_initialized_configured_profile_refused(missing):
    config = _bypass_config(
        _route(),
        profiles=[_partial_profile(missing),
                  _profile(QUERY_NAME,
                           cfg.ProfilePurpose.ONLINE_QUERY_EMBEDDING,
                           cfg.Device.CPU, cfg.Dtype.FP32)])
    _refused(pss.ERROR_SELECTION, config, _snapshot(), RERANK_NAME,
             QUERY_NAME, code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
             runtime_scope=RUNTIME_SCOPE)


def test_repeated_configured_profile_identity_refused():
    # The typed operator configuration requires unique configured
    # names: the same repeated identity, admitted by bypassing typed
    # construction, keeps the fixed word instead of releasing a
    # selection.
    repeated = _profile(RERANK_NAME, cfg.ProfilePurpose.ONLINE_RERANK,
                        cfg.Device.GPU, cfg.Dtype.FP16)
    config = _bypass_config(
        _route(),
        profiles=[repeated, repeated,
                  _profile(QUERY_NAME,
                           cfg.ProfilePurpose.ONLINE_QUERY_EMBEDDING,
                           cfg.Device.CPU, cfg.Dtype.FP32)])
    _refused(pss.ERROR_SELECTION, config, _snapshot(), RERANK_NAME,
             QUERY_NAME, code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
             runtime_scope=RUNTIME_SCOPE)
