"""Bounded private startup snapshot and policy observation evidence
(objective 014, PAR-014-SERVING-STARTUP-SNAPSHOT-POLICY-A).

Offline and fully synthetic: every root is a private temporary
directory owned by the test and every byte is generated here; no real
protected path, supplied_bytes, network route, model or service is
touched.  The test-side canonical selection emitter and the
test-side wire emitter are independent re-derivations, so the reader
and the parser are never their own oracles.  The bounded startup
observation is exercised against the real reviewed capture reader,
the real semantic policy parser, the real selected enriched
observation, the real resident CPU session over the controlled
synthetic worker fixture and the real readiness projection: the
ordinary synthetic fixture with a valid existing policy payload
holding through the original end over the actual final enriched
publication selected at generation 1, the changed-policy fixtures
advancing the actual current pointer between capture and final
reread, the invalid policy payload fixture, the changed and
incompatible selected snapshot fixtures, the spent and malformed end
controls, and the final clock crossing.  Each bounded control keeps
the owner's one fixed content-free observation refusal, leaves the
borrowed encoder and the private root untouched, and releases no
observation after the cutoff.  All synthetic and offline: the owned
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
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_enriched_verified_partition_composition import (  # noqa: E402
    _owners,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    dual,  # noqa: F401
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
    private_policy_request as ppr,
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
from slaif_raggedized_helper import (  # noqa: E402
    supplied_policy_wire as wire,
)
from slaif_raggedized_helper.schema import QualificationRecord  # noqa: E402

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
_OTHER = b"slaif-other-policy-wire-" * 4  # 104 opaque bytes, invalid wire
_CANARY = PRINCIPAL_ID
GENERATION = 7
OTHER_ID = "sha256:" + "f" * 64

ROUTE_ID = "sha256:" + hashlib.sha256(b"synthetic-route-a").hexdigest()
CODE_SCOPE = "code-synthetic-a"
MODEL_SCOPE = "model-synthetic-a"
RUNTIME_SCOPE = "runtime-synthetic-a"

EXAMPLE_CONFIG = (Path(__file__).resolve().parents[2] / "config" / "examples"
                  / "example-config.json")

_SELECTED_PROFILES = None


class _Interrupt(BaseException):
    """Test-side non-Exception interrupt sentinel."""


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


def _replace_private(path, data):
    # Advance the real current pointer in place: the trusted
    # publisher's overwrite of the same regular file: the write
    # permission is taken and returned around the overwrite, no link
    # swap.
    os.chmod(str(path), 0o600)
    fd = os.open(str(path), os.O_WRONLY | os.O_TRUNC, 0o600)
    try:
        os.write(fd, data)
    finally:
        os.close(fd)
    os.chmod(str(path), 0o400)


def _make_root(directory, generation, payload, *, selection_bytes=None,
               payload_name=None, payload_content=None, write_payload=True):
    directory = Path(directory)
    directory.mkdir(mode=0o700)
    os.chmod(str(directory), 0o700)
    digest = _digest(payload)
    if selection_bytes is None:
        selection_bytes = _render_selection(generation, len(payload), digest)
    _write_private(directory / _SELECTION, selection_bytes)
    if write_payload:
        _write_private(
            directory / (payload_name or digest + ".bin"),
            payload if payload_content is None else payload_content,
        )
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
    # The valid existing policy payload of the ordinary positive
    # fixture: one principal and one document rule over the exact
    # framed grammar.
    principals = [(PRINCIPAL_ID, VERIFIER, OPERATIONS, CORPORA, (), LABELS)]
    documents = [(DOC_ID, [(REVISION_ID, SCOPE_DIGEST)])]
    return encode_policy(principals, documents)


_PAYLOAD = _payload()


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
    selected = _selected_profiles()
    base = dict(serving_mode=pss.SERVING_MODE_ONLINE, snapshot_id=OTHER_ID,
                policy_epoch=GENERATION, route_identity=ROUTE_ID,
                code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
                runtime_scope=RUNTIME_SCOPE,
                rerank_profile=selected.rerank, query_profile=selected.query)
    base.update(overrides)
    return pss.ServingStatusSelection(**base)


def _snapshot(**overrides):
    base = dict(snapshot_id=OTHER_ID, policy_epoch=GENERATION, ready=True)
    base.update(overrides)
    return pss.SnapshotObservation(**base)


def _policy(**overrides):
    base = dict(policy_epoch=GENERATION, ready=True)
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
    base = dict(route_identity=ROUTE_ID, policy_epoch=GENERATION, ready=True,
                route_evidence=_evidence())
    base.update(overrides)
    return pss.GatewayObservation(**base)


_UNSET = object()


def _bound_profile(epoch=GENERATION, **overrides):
    # The serving owner's current epoch-bound observation over the
    # nominal report: the only profile observation shape that can
    # establish online readiness.
    return pss.ProfileObservation(_profile(**overrides), epoch)


def _profile(selection_status=rpr.SELECTION_SELECTED,
             readiness_status=rpr.READINESS_READY, readiness=_UNSET):
    # The nominal report's default configured identity pair is the
    # canonical selected pair with its canonical roles.
    selected = _selected_profiles()
    selection = rpr.SelectionReport(selection_status, selected.rerank,
                                    selected.query, None)
    if readiness is _UNSET and selection_status == rpr.SELECTION_SELECTED:
        readiness = rpr.ReadinessAssessment(readiness_status, (), True,
                                            True, "qualified", ())
    return rpr.ProfileReadinessReport(selection, readiness)


def _nominal_facts(snapshot_id, epoch=GENERATION):
    # The exact trusted positive synthetic combination carrying the
    # given selected snapshot identity and publication generation on
    # every trusted input: the released startup observation is the
    # only field this lane owns.
    selection = _selection(snapshot_id=snapshot_id, policy_epoch=epoch)
    facts = dict(snapshot=_snapshot(snapshot_id=snapshot_id,
                                    policy_epoch=epoch),
                 policy=_policy(policy_epoch=epoch),
                 gateway=_gateway(policy_epoch=epoch,
                                  route_evidence=_evidence(
                                      qualification=_record())),
                 profile=_bound_profile(epoch))
    return selection, facts


def _spy_reader(reader, *, capture_action=None, read_action=None,
                interrupt_on_read=None):
    # Test-local narrowly delegated spies on the real reader
    # operations: every call records its exact argument form, runs an
    # optional bounded fixture action, and otherwise delegates to the
    # real reviewed operation.
    state = {"capture": [], "read": []}
    real_capture = reader.capture
    real_read = reader.read_selection

    def spy_capture(*args, **kwargs):
        state["capture"].append((args, kwargs))
        result = real_capture(*args, **kwargs)
        if capture_action is not None:
            capture_action(result)
        return result

    def spy_read(*args, **kwargs):
        state["read"].append((args, kwargs))
        if interrupt_on_read is not None:
            raise interrupt_on_read
        result = real_read(*args, **kwargs)
        if read_action is not None:
            read_action(result)
        return result

    reader.capture = spy_capture
    reader.read_selection = spy_read
    return state


def _spy_startup_observe(monkeypatch):
    # Records the exact argument form of the reviewed selected
    # enriched observation and delegates to the real reviewed entry.
    calls = []
    real_observe = selection.observe_selected_enriched_startup

    def spying(*args, **kwargs):
        calls.append((args, kwargs))
        return real_observe(*args, **kwargs)

    monkeypatch.setattr(selection, "observe_selected_enriched_startup",
                        spying)
    return calls


def _assert_refused(result):
    assert type(result) is obs.PrivatePolicyObservationRefusal
    assert result.kind == obs.KIND_REFUSED
    assert result.reason == obs.REASON_OBSERVATION
    assert (result == obs.PrivatePolicyObservationRefusal(
        obs.KIND_REFUSED, obs.REASON_OBSERVATION))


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


def _count_encoder_checks(monkeypatch, encoder):
    # Instance-level guard over the bounded startup encoder check:
    # every recorded end is the exact end the observation handed to
    # the check.
    checked = []
    real_check = encoder._check_startup_identity

    def counting_check(op_end, expected):
        checked.append(op_end)
        return real_check(op_end, expected)

    monkeypatch.setattr(encoder, "_check_startup_identity", counting_check)
    return checked


def _write_pointer(root, pointer_bytes):
    path = root / "current.json"
    if os.path.exists(str(path)):
        os.chmod(str(path), 0o600)
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, pointer_bytes)
        os.fchmod(fd, 0o400)
    finally:
        os.close(fd)


def _observe(w, reader, end, snapshot_id=None, generation=1):
    d = w["d"]
    return obs.observe_startup_snapshot_policy(
        reader,
        snapshot_id if snapshot_id is not None else w["final_id"],
        generation,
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


@pytest.fixture()
def startup_selected_world(dual, tmp_path, monkeypatch):  # noqa: F811
    # The real selected product setup of the retained
    # test_private_online_startup_snapshot_identity: one actual final
    # enriched publication bound, before publication, to the actual
    # admitted encoder space, definition, query policy and execution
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


# ------------------------------------------------------------- origins/API


def test_module_origin_is_assigned_worktree():
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (obs, ppc, pss, q, selection, wire):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), \
            "module origin outside assigned worktree"


def test_public_surface_keeps_the_existing_owner_contract():
    # The existing owner contract stays byte-exact: the fixed closed
    # vocabulary, the existing entry signature and the existing
    # refusal representation, with the startup entry added under its
    # own fixed parameter form and no new outward vocabulary.
    assert obs.__all__ == [
        "OBSERVATION_OUTCOME_KINDS",
        "OBSERVATION_REFUSAL_REASONS",
        "KIND_REFUSED",
        "REASON_OBSERVATION",
        "PrivatePolicyObservationRefusal",
        "observe_current_serving_policy",
    ]
    assert obs.OBSERVATION_OUTCOME_KINDS == frozenset({obs.KIND_REFUSED})
    assert obs.OBSERVATION_REFUSAL_REASONS == frozenset({obs.REASON_OBSERVATION})
    current = inspect.signature(obs.observe_current_serving_policy)
    assert list(current.parameters) == ["reader", "end"]
    assert (current.parameters["reader"].kind
            is inspect.Parameter.POSITIONAL_OR_KEYWORD)
    assert current.parameters["end"].kind is inspect.Parameter.KEYWORD_ONLY
    startup = inspect.signature(obs.observe_startup_snapshot_policy)
    assert list(startup.parameters) == [
        "reader",
        "expected_snapshot_id",
        "expected_generation",
        "originals",
        "derived",
        "store_root",
        "encoder",
        "owners",
        "grants",
        "restrictions",
        "template_id",
        "policy",
        "runtime",
        "policy_observation",
        "end",
    ]
    for name in ("owners", "grants", "restrictions", "template_id",
                 "policy", "runtime", "policy_observation", "end"):
        assert (startup.parameters[name].kind
                is inspect.Parameter.KEYWORD_ONLY)
    assert startup.parameters["runtime"].default is None
    assert startup.parameters["policy_observation"].default is None
    value = obs.PrivatePolicyObservationRefusal(obs.KIND_REFUSED,
                                                obs.REASON_OBSERVATION)
    assert repr(value) == ("PrivatePolicyObservationRefusal(kind='refused', "
                           "reason='current policy observation refused')")


def test_module_performs_no_foreign_machinery():
    # The observation is bounded: no transport, model, header, source
    # or listener machinery enters the module.
    source = inspect.getsource(obs)
    for token in ("threading", "subprocess", "urllib", "http.client",
                  "requests", "signal", "socket.socket(", "listen(",
                  "bind(", "accept(", "Popen(", "fork("):
        assert token not in source, \
            "policy observation gained " + token + " machinery"


# ------------------------------------------------------------- nominal


def test_startup_fixture_associates_the_exact_snapshot_and_observed_epoch(
        startup_selected_world, tmp_path, monkeypatch):
    # The positive synthetic fixture: the real selected enriched
    # publication with the actual open resident encoder session and
    # the real selected policy capture holding through the original
    # end: the existing readiness projection sees the exact snapshot
    # and observed policy generation, the original observation end is
    # preserved across the two policy boundaries and the selected
    # snapshot check, and no encoding, query dispatch, model work or
    # publication mutation occurs.
    w = startup_selected_world
    root = _make_root(tmp_path / "policy-root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    state = _spy_reader(reader)
    observed = _spy_startup_observe(monkeypatch)
    real_admit = wire.admit_policy_bytes
    admits = []

    def counting_admit(data):
        admits.append(len(data))
        return real_admit(data)

    monkeypatch.setattr(wire, "admit_policy_bytes", counting_admit)
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)
    checked = _count_encoder_checks(monkeypatch, w["encoder"])
    before = tree(w["root"])
    end = time.monotonic() + 30.0
    result = _observe(w, reader, end)
    assert type(result) is pss.SnapshotObservation
    assert result.snapshot_id == w["final_id"]
    assert result.policy_epoch == GENERATION
    assert result.ready is True
    # The associated output is limited to the existing internal
    # snapshot identity, the observed epoch and the readiness field.
    assert [field.name for field in dataclasses.fields(result)] == [
        "snapshot_id", "policy_epoch", "ready"]
    # One trusted absolute observation end spans the work: the
    # reviewed selected enriched observation receives the same
    # original end, and each reader call runs on the one fixed finite
    # budget of exact whole milliseconds.
    assert len(observed) == 1
    observed_args, observed_kwargs = observed[0]
    assert observed_args[0] is end
    assert observed_args[1] == w["final_id"]
    assert observed_args[2] == 1
    assert set(observed_kwargs) == {"owners", "grants", "restrictions",
                                    "template_id", "policy", "runtime",
                                    "policy_observation"}
    assert len(state["capture"]) == 1 and len(state["read"]) == 1
    assert admits == [len(_PAYLOAD)]
    for entries in (state["capture"], state["read"]):
        args, kwargs = entries[0]
        assert args == ()
        assert set(kwargs) == {"deadline_ms"}
        deadline = kwargs["deadline_ms"]
        assert type(deadline) is int and not isinstance(deadline, bool)
        assert 1 <= deadline <= ppr._MAX_DEADLINE_MS
    # The observation-time work is the one bounded enriched load and
    # no encoder work of any kind, under the same original end.
    assert loads == [1]
    assert checked == [end]
    assert encoded == []
    # The pointer bytes and the private root stay unchanged, and the
    # borrowed caller-owned encoder stays available for normal use.
    assert (w["root"] / "current.json").read_bytes() == w["pointer"]
    assert tree(w["root"]) == before
    query = w["encoder"].encode_query(TEXT)
    assert type(query) is q.QueryEmbedding
    assert encoded == [1]
    # The exact startup observation reaches the existing readiness
    # projection with its declared matching identity and epoch.
    selection_status, facts = _nominal_facts(w["final_id"])
    facts["snapshot"] = result
    outcome = pss.project_readiness(selection_status, **facts)
    assert type(outcome) is pss.ReadinessOutcome
    assert outcome.status == pss.READINESS_READY
    assert outcome.reasons == ()
    assert pss.status_body(outcome) == pss.READINESS_READY
    # The outward result contains no captured policy payload or root.
    assert _CANARY not in repr(result)
    assert str(root) not in repr(result)
    assert str(w["root"]) not in repr(result)


# -------------------------------------------------------- policy controls


def test_invalid_policy_bytes_keep_the_fixed_refusal(
        startup_selected_world, tmp_path, monkeypatch):
    # The invalid policy payload fixture retains an otherwise stable
    # selection: the reader's capture holds, but the existing semantic
    # policy parser refuses the captured wire bytes before the
    # selected snapshot check and before any final reread.
    w = startup_selected_world
    root = _make_root(tmp_path / "policy-root", GENERATION, _OTHER)
    reader = ppc.PolicyCaptureReader(str(root))
    state = _spy_reader(reader)
    observed = _spy_startup_observe(monkeypatch)
    loads = _count_loads(monkeypatch)
    result = _observe(w, reader, time.monotonic() + 30.0)
    _assert_refused(result)
    assert len(state["capture"]) == 1 and state["read"] == []
    assert observed == []
    assert loads == []
    assert _CANARY not in repr(result)


def test_advanced_policy_generation_keeps_the_fixed_refusal(
        startup_selected_world, tmp_path, monkeypatch):
    # The bounded changed-policy fixture advances the actual current
    # pointer between capture and final reread: the mismatched
    # generation yields the one fixed content-free observation
    # refusal, after the selected snapshot check has run.
    w = startup_selected_world
    root = _make_root(tmp_path / "policy-root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))

    def advance(_captured):
        _replace_private(
            root / _SELECTION,
            _render_selection(GENERATION + 1, len(_PAYLOAD),
                              _digest(_PAYLOAD)))

    state = _spy_reader(reader, capture_action=advance)
    loads = _count_loads(monkeypatch)
    result = _observe(w, reader, time.monotonic() + 30.0)
    _assert_refused(result)
    assert len(state["capture"]) == 1 and len(state["read"]) == 1
    assert loads == [1]
    assert _CANARY not in repr(result)


def test_changed_selection_bytes_with_repeated_generation_keep_the_fixed_refusal(
        startup_selected_world, tmp_path, monkeypatch):
    # The same publication generation under different exact selection
    # bytes in the synthetic replacement: the mismatched exact bytes
    # yield the one fixed content-free cause, after the selected
    # snapshot check has run.
    w = startup_selected_world
    root = _make_root(tmp_path / "policy-root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))

    def advance(_captured):
        _replace_private(
            root / _SELECTION,
            _render_selection(GENERATION, len(_OTHER), _digest(_OTHER)))

    state = _spy_reader(reader, capture_action=advance)
    loads = _count_loads(monkeypatch)
    result = _observe(w, reader, time.monotonic() + 30.0)
    _assert_refused(result)
    assert len(state["capture"]) == 1 and len(state["read"]) == 1
    assert loads == [1]
    assert _CANARY not in repr(result)


# ----------------------------------------------------- snapshot controls


@pytest.mark.parametrize("case", ["changed-snapshot", "incompatible-generation"])
def test_changed_or_incompatible_selected_snapshot_keeps_the_fixed_refusal(
        startup_selected_world, tmp_path, monkeypatch, case):
    # The changed selected snapshot identity and the incompatible
    # selected snapshot generation refuse at the existing expectation
    # comparison before any load and any encoder check and before the
    # final policy reread, with the actual selection preserved.
    w = startup_selected_world
    root = _make_root(tmp_path / "policy-root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    if case == "changed-snapshot":
        written = selection._encode_enriched(1, OTHER_ID)
    else:
        written = selection._encode_enriched(2, w["final_id"])
    _write_pointer(w["root"], written)
    state = _spy_reader(reader)
    observed = _spy_startup_observe(monkeypatch)
    loads = _count_loads(monkeypatch)
    checked = _count_encoder_checks(monkeypatch, w["encoder"])
    result = _observe(w, reader, time.monotonic() + 30.0)
    _assert_refused(result)
    assert len(state["capture"]) == 1 and state["read"] == []
    assert len(observed) == 1
    assert loads == []
    assert checked == []
    assert (w["root"] / "current.json").read_bytes() == written
    assert _CANARY not in repr(result)


# ------------------------------------------------------------- boundaries


@pytest.mark.parametrize(
    "end",
    [None, True, b"x", 30, "1.0", float("nan"), float("inf"),
     "spent", "sub-millisecond"],
    ids=("none", "bool", "bytes", "int", "str", "nan", "inf",
         "spent", "sub-millisecond"),
)
def test_spent_or_malformed_end_keeps_the_fixed_refusal_with_zero_work(
        tmp_path, end):
    # The exact finite float original observation end is required
    # before any work: the foreign, spent and sub-millisecond ends all
    # keep the one fixed content-free cause with zero reader work.
    root = _make_root(tmp_path / "policy-root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    state = _spy_reader(reader)
    if end == "spent":
        end = time.monotonic() - 1.0
    elif end == "sub-millisecond":
        end = time.monotonic() + 0.0005
    result = obs.observe_startup_snapshot_policy(
        reader, OTHER_ID, 1, None, None, "/unused-root", None,
        owners=(), grants=None, restrictions=None, template_id=None,
        policy=None, end=end)
    _assert_refused(result)
    assert state["capture"] == [] and state["read"] == []
    assert _CANARY not in repr(result)


def test_foreign_reader_keeps_the_fixed_refusal_before_any_operation():
    # A foreign object of the right-looking shape keeps the one fixed
    # content-free cause before any operation: the reader is bound by
    # exact type.
    calls = []

    class _Foreign:
        def capture(self, **kwargs):
            calls.append("capture")

        def read_selection(self, **kwargs):
            calls.append("read")

    for reader in (_Foreign(),
                   SimpleNamespace(capture=None, read_selection=None)):
        result = obs.observe_startup_snapshot_policy(
            reader, OTHER_ID, 1, None, None, "/unused-root", None,
            owners=(), grants=None, restrictions=None, template_id=None,
            policy=None, end=time.monotonic() + 5.0)
        _assert_refused(result)
    assert calls == []


def test_cutoff_crossing_after_the_reread_withholds_the_startup_observation(
        startup_selected_world, tmp_path, monkeypatch):
    # A crossing observed at the reread boundary withholds the
    # observation before any result construction: zero observation
    # release after the cutoff. The real selected snapshot check and
    # the exact final policy read complete under ordinary timed
    # headroom, and the test-controlled owner clock crosses the
    # original end as the final read returns.
    w = startup_selected_world
    root = _make_root(tmp_path / "policy-root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    end = time.monotonic() + 5.0
    real = time.monotonic
    calls = {"armed": False, "fired": False, "constructed": []}

    def controlled():
        if calls["armed"] and not calls["fired"]:
            calls["fired"] = True
            return end + 1.0
        return real()

    monkeypatch.setattr(time, "monotonic", controlled)
    real_snapshot_observation = obs.pss.SnapshotObservation

    def counting_factory(*args, **kwargs):
        calls["constructed"].append(1)
        return real_snapshot_observation(*args, **kwargs)

    monkeypatch.setattr(obs.pss, "SnapshotObservation", counting_factory)
    observed = _spy_startup_observe(monkeypatch)

    def arm(_selection):
        # The exact final policy read has returned: the test-owned
        # clock crosses the original end on the next clock
        # observation, the reread boundary check.
        calls["armed"] = True

    state = _spy_reader(reader, read_action=arm)
    result = _observe(w, reader, end)
    _assert_refused(result)
    assert len(state["capture"]) == 1 and len(state["read"]) == 1
    assert len(observed) == 1
    assert calls["constructed"] == []


def test_result_construction_cutoff_keeps_zero_release_after_the_cutoff(
        startup_selected_world, tmp_path, monkeypatch):
    # A crossing observed at the final clock observation - the one
    # that follows the result construction - withholds the
    # constructed observation: zero observation release after the
    # cutoff. The real selected snapshot check and the exact final
    # policy read complete under ordinary timed headroom, and the
    # crossing is owned by the construction of the existing
    # SnapshotObservation, so the result-construction ordering is
    # directly exercised.
    w = startup_selected_world
    root = _make_root(tmp_path / "policy-root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    end = time.monotonic() + 5.0
    real = time.monotonic
    calls = {"armed": False, "fired": False, "constructed": []}

    def controlled():
        if calls["armed"] and not calls["fired"]:
            calls["fired"] = True
            return end + 1.0
        return real()

    monkeypatch.setattr(time, "monotonic", controlled)
    real_snapshot_observation = obs.pss.SnapshotObservation

    def constructing_factory(*args, **kwargs):
        instance = real_snapshot_observation(*args, **kwargs)
        calls["constructed"].append(instance)
        # The result construction is complete: the test-owned clock
        # crosses the original end on the next clock observation,
        # the final release check that follows construction.
        calls["armed"] = True
        return instance

    monkeypatch.setattr(obs.pss, "SnapshotObservation", constructing_factory)
    state = _spy_reader(reader)
    result = _observe(w, reader, end)
    _assert_refused(result)
    assert len(state["capture"]) == 1 and len(state["read"]) == 1
    # The constructed observation exists with the exact associated
    # fields, and only the post-construction check withholds it.
    assert len(calls["constructed"]) == 1
    constructed = calls["constructed"][0]
    assert constructed.snapshot_id == w["final_id"]
    assert constructed.policy_epoch == GENERATION
    assert constructed.ready is True


def test_non_exception_interruption_at_the_final_reread_preserves_its_identity(
        startup_selected_world, tmp_path, monkeypatch):
    # A non-Exception interruption raised by the reader's final
    # reread preserves its original identity across the owner, after
    # the selected snapshot check has run.
    w = startup_selected_world
    root = _make_root(tmp_path / "policy-root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    interrupt = _Interrupt()
    state = _spy_reader(reader, interrupt_on_read=interrupt)
    loads = _count_loads(monkeypatch)
    with pytest.raises(_Interrupt) as raised:
        _observe(w, reader, time.monotonic() + 30.0)
    assert raised.value is interrupt
    assert len(state["capture"]) == 1 and len(state["read"]) == 1
    assert loads == [1]


def test_non_exception_interruption_at_the_selected_snapshot_check_preserves_its_identity(
        startup_selected_world, tmp_path, monkeypatch):
    # A non-Exception interruption raised at the bounded startup
    # encoder check passes through with its identity preserved across
    # the reviewed selected enriched observation and the owner, with
    # no final policy reread.
    w = startup_selected_world
    root = _make_root(tmp_path / "policy-root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    interrupt = _Interrupt()

    def interrupting(_op_end, _expected):
        raise interrupt

    monkeypatch.setattr(w["encoder"], "_check_startup_identity",
                        interrupting)
    state = _spy_reader(reader)
    with pytest.raises(_Interrupt) as raised:
        _observe(w, reader, time.monotonic() + 30.0)
    assert raised.value is interrupt
    assert len(state["capture"]) == 1 and state["read"] == []
