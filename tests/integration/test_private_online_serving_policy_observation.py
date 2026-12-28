"""Bounded current policy observation evidence (objective 014,
PAR-014-SERVING-CURRENT-POLICY-OBSERVATION-A).

Offline and fully synthetic: every root is a private temporary
directory owned by the test and every byte is generated here; no real
protected path, supplied_bytes, network route, model or service is
touched.  The test-side canonical selection emitter and the
test-side wire emitter are independent re-derivations, so the reader
and the parser are never their own oracles.  The bounded observation
is exercised against the real reviewed reader, the real semantic
policy parser and the real readiness projection: the ordinary
synthetic current-policy fixture with a valid existing policy
payload holding through the original end, the changed-selection
fixture advancing the actual current pointer between capture and
final reread, the malformed policy and malformed payload fixtures,
and the boundary controls (spent end, sub-millisecond end, large
finite end, one fixed finite budget, preserved interruption identity
and zero observation release after the cutoff).  The absent and
stale policy observations retain the existing unavailable readiness
result when the other trusted selection inputs are nominal.
Baseline NOT_RUN. DHA NONE.
"""

import dataclasses
import hashlib
import inspect
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import config as cfg
from slaif_raggedized_helper import policy_selection as polsel
from slaif_raggedized_helper import private_online_serving_policy_observation as obs
from slaif_raggedized_helper import private_online_serving_status as pss
from slaif_raggedized_helper import private_policy_capture as ppc
from slaif_raggedized_helper import private_policy_request as ppr
from slaif_raggedized_helper import rerank_profile_readiness as rpr
from slaif_raggedized_helper import supplied_policy_wire as wire
from slaif_raggedized_helper.schema import QualificationRecord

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

SNAPSHOT_ID = "sha256:" + hashlib.sha256(b"synthetic-snapshot-a").hexdigest()
ROUTE_ID = "sha256:" + hashlib.sha256(b"synthetic-route-a").hexdigest()
CODE_SCOPE = "code-synthetic-a"
MODEL_SCOPE = "model-synthetic-a"
RUNTIME_SCOPE = "runtime-synthetic-a"

EXAMPLE_CONFIG = Path(__file__).resolve().parents[2] / "config" / "examples" / "example-config.json"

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
    base = dict(serving_mode=pss.SERVING_MODE_ONLINE, snapshot_id=SNAPSHOT_ID,
                policy_epoch=GENERATION, route_identity=ROUTE_ID,
                code_scope=CODE_SCOPE, model_scope=MODEL_SCOPE,
                runtime_scope=RUNTIME_SCOPE,
                rerank_profile=selected.rerank, query_profile=selected.query)
    base.update(overrides)
    return pss.ServingStatusSelection(**base)


def _snapshot(**overrides):
    base = dict(snapshot_id=SNAPSHOT_ID, policy_epoch=GENERATION, ready=True)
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


def _nominal_facts(epoch=GENERATION):
    # The exact trusted positive synthetic combination carrying the
    # given publication generation on every trusted input: the
    # released policy observation is the only field this lane owns.
    selection = _selection(policy_epoch=epoch)
    facts = dict(snapshot=_snapshot(policy_epoch=epoch),
                 policy=_policy(policy_epoch=epoch),
                 gateway=_gateway(policy_epoch=epoch,
                                  route_evidence=_evidence(qualification=_record())),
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


def _assert_refused(result):
    assert type(result) is obs.PrivatePolicyObservationRefusal
    assert result.kind == obs.KIND_REFUSED
    assert result.reason == obs.REASON_OBSERVATION
    assert (result == obs.PrivatePolicyObservationRefusal(
        obs.KIND_REFUSED, obs.REASON_OBSERVATION))


def _cross(until):
    # Cross the given absolute monotonic moment, bounded by a small
    # poll.
    while time.monotonic() < until + 0.05:
        time.sleep(0.005)


# ------------------------------------------------------------- origins/API


def test_module_origin_is_assigned_worktree():
    src = Path(__file__).resolve().parents[2] / "src"
    for module in (obs, ppc, pss, polsel, wire):
        path = Path(module.__file__).resolve()
        assert path.is_relative_to(src), \
            "module origin outside assigned worktree"


def test_public_api_surface():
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
    signature = inspect.signature(obs.observe_current_serving_policy)
    assert list(signature.parameters) == ["reader", "end"]
    assert (signature.parameters["reader"].kind
            is inspect.Parameter.POSITIONAL_OR_KEYWORD)
    assert (signature.parameters["end"].kind
            is inspect.Parameter.KEYWORD_ONLY)
    value = obs.PrivatePolicyObservationRefusal(obs.KIND_REFUSED,
                                                obs.REASON_OBSERVATION)
    with pytest.raises(dataclasses.FrozenInstanceError):
        value.kind = "other"
    assert not hasattr(value, "__dict__")
    assert repr(value) == ("PrivatePolicyObservationRefusal(kind='refused', "
                           "reason='current policy observation refused')")
    partial = obs.PrivatePolicyObservationRefusal("other", _CANARY)
    assert repr(partial) == ("PrivatePolicyObservationRefusal("
                             "kind=<non-admitted>, reason=<non-admitted>)")
    assert _CANARY not in repr(partial)
    # An actual partial instance - an unset slot on the exact
    # archived source - keeps the outward representation total.
    actual_partial = obs.PrivatePolicyObservationRefusal(obs.KIND_REFUSED,
                                                         obs.REASON_OBSERVATION)
    object.__delattr__(actual_partial, "kind")
    assert repr(actual_partial) == ("PrivatePolicyObservationRefusal("
                                    "kind=<non-admitted>, "
                                    "reason=<non-admitted>)")


def test_module_performs_no_foreign_machinery():
    # The observation is bounded: no transport, model, header, source
    # or listener machinery enters the module.
    source = inspect.getsource(obs)
    for token in ("threading", "subprocess", "urllib", "http.client",
                  "requests", "signal", "socket.socket(", "listen(",
                  "bind(", "accept(", "Popen(", "fork("):
        assert token not in source, \
            "policy observation gained " + token + " machinery"


# ------------------------------------------------------ end and reader admission


def test_spent_or_foreign_end_keeps_the_fixed_refusal_with_zero_reader_work(
        tmp_path):
    # A value equal in content to an admitted primitive but of a
    # foreign exact type, and a spent end, keep the one fixed
    # content-free cause with zero reader work.
    reader = ppc.PolicyCaptureReader(
        str(_make_root(tmp_path / "root", GENERATION, _PAYLOAD)))
    state = _spy_reader(reader)
    for value in (time.monotonic() - 0.001, -1.0, True, 7,
                  float("inf"), float("nan"), None, b"7.0", "7.0"):
        result = obs.observe_current_serving_policy(reader, end=value)
        _assert_refused(result)
    assert state["capture"] == [] and state["read"] == []


def test_sub_millisecond_end_refuses_before_any_reader_work(tmp_path):
    # A remaining duration below the reader's 1 ms minimum refuses
    # before any reader call: the budget is not padded to the
    # minimum.
    reader = ppc.PolicyCaptureReader(
        str(_make_root(tmp_path / "root", GENERATION, _PAYLOAD)))
    state = _spy_reader(reader)
    result = obs.observe_current_serving_policy(
        reader, end=time.monotonic() + 0.0005)
    _assert_refused(result)
    assert state["capture"] == [] and state["read"] == []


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
        result = obs.observe_current_serving_policy(
            reader, end=time.monotonic() + 5.0)
        _assert_refused(result)
    assert calls == []


# ------------------------------------------------------------ nominal witness


def test_nominal_fixture_returns_the_exact_matching_epoch_observation(
        tmp_path, monkeypatch):
    # The ordinary synthetic current-policy fixture with a valid
    # existing policy payload: the selected generation and final
    # selection bytes hold through the original end, the captured
    # wire bytes pass the existing semantic policy parser between
    # capture and final reread, and the precise observation reaches
    # the existing readiness projection with its declared matching
    # epoch.
    root = _make_root(tmp_path / "root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    state = _spy_reader(reader)
    real_admit = wire.admit_policy_bytes
    admits = []

    def counting_admit(data):
        admits.append(len(data))
        return real_admit(data)

    monkeypatch.setattr(wire, "admit_policy_bytes", counting_admit)
    result = obs.observe_current_serving_policy(
        reader, end=time.monotonic() + 5.0)
    assert type(result) is pss.PolicyObservation
    assert result.policy_epoch == GENERATION
    assert result.ready is True
    # Exactly one capture, one semantic admission of the exact
    # captured wire bytes and one final reread, each reader call on
    # the one fixed finite budget of exact whole milliseconds.
    assert len(state["capture"]) == 1 and len(state["read"]) == 1
    assert admits == [len(_PAYLOAD)]
    for entries in (state["capture"], state["read"]):
        args, kwargs = entries[0]
        assert args == ()
        assert set(kwargs) == {"deadline_ms"}
        deadline = kwargs["deadline_ms"]
        assert type(deadline) is int and not isinstance(deadline, bool)
        assert 1 <= deadline <= ppr._MAX_DEADLINE_MS
    # The outward result has the existing status vocabulary and
    # contains no captured policy payload.
    selection, facts = _nominal_facts()
    facts["policy"] = result
    outcome = pss.project_readiness(selection, **facts)
    assert type(outcome) is pss.ReadinessOutcome
    assert outcome.status == pss.READINESS_READY
    assert outcome.reasons == ()
    assert pss.status_body(outcome) == pss.READINESS_READY
    assert _CANARY not in repr(result)
    assert str(root) not in repr(result)


def test_far_end_budget_is_bounded_by_the_reader_cap(tmp_path):
    # One trusted far end keeps the one fixed finite budget: each
    # reader operation is bounded by the reader's accepted deadline
    # cap.
    root = _make_root(tmp_path / "root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    state = _spy_reader(reader)
    result = obs.observe_current_serving_policy(
        reader, end=time.monotonic() + 3600.0)
    assert type(result) is pss.PolicyObservation
    for entries in (state["capture"], state["read"]):
        assert entries[0][1]["deadline_ms"] == ppr._MAX_DEADLINE_MS


def test_large_finite_end_keeps_the_reader_cap_without_overflow(tmp_path):
    # A large finite end applies the finite cap before any
    # overflow-prone conversion: the reader calls keep the accepted
    # deadline cap and the observation releases.
    root = _make_root(tmp_path / "root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    state = _spy_reader(reader)
    result = obs.observe_current_serving_policy(
        reader, end=1.0e308)
    assert type(result) is pss.PolicyObservation
    assert len(state["capture"]) == 1 and len(state["read"]) == 1
    for entries in (state["capture"], state["read"]):
        assert entries[0][1]["deadline_ms"] == ppr._MAX_DEADLINE_MS


# ------------------------------------------------------ changed selection


def test_changed_selection_generation_keeps_the_fixed_refusal(tmp_path):
    # The bounded changed-selection fixture advances the actual
    # current pointer between capture and final reread: the
    # mismatched generation yields the one fixed content-free
    # observation refusal.
    root = _make_root(tmp_path / "root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))

    def advance(captured):
        digest = _digest(_PAYLOAD)
        _replace_private(
            root / _SELECTION,
            _render_selection(GENERATION + 1, len(_PAYLOAD), digest))

    state = _spy_reader(reader, capture_action=advance)
    result = obs.observe_current_serving_policy(
        reader, end=time.monotonic() + 5.0)
    _assert_refused(result)
    assert len(state["capture"]) == 1 and len(state["read"]) == 1
    assert _CANARY not in repr(result)
    assert str(root) not in repr(result)


def test_changed_selection_bytes_keep_the_fixed_refusal(tmp_path):
    # The same publication generation under different exact selection
    # bytes: the pointer advances to another wire digest and the
    # mismatched exact bytes yield the one fixed content-free cause.
    root = _make_root(tmp_path / "root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))

    def advance(captured):
        digest = _digest(_OTHER)
        _replace_private(
            root / _SELECTION,
            _render_selection(GENERATION, len(_OTHER), digest))

    state = _spy_reader(reader, capture_action=advance)
    result = obs.observe_current_serving_policy(
        reader, end=time.monotonic() + 5.0)
    _assert_refused(result)
    assert len(state["capture"]) == 1 and len(state["read"]) == 1
    assert _CANARY not in repr(result)


def test_malformed_policy_record_keeps_the_fixed_refusal_under_the_same_end(
        tmp_path):
    # The pointer advances between capture and final reread to a
    # malformed record: the exact canonical bytes truncated.  The
    # malformed policy fixture refuses under the same original end.
    root = _make_root(tmp_path / "root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    nominal = _render_selection(GENERATION, len(_PAYLOAD), _digest(_PAYLOAD))

    def advance(captured):
        _replace_private(root / _SELECTION, nominal[:-8])

    state = _spy_reader(reader, capture_action=advance)
    result = obs.observe_current_serving_policy(
        reader, end=time.monotonic() + 5.0)
    _assert_refused(result)
    assert len(state["capture"]) == 1 and len(state["read"]) == 1
    assert _CANARY not in repr(result)


def test_malformed_policy_payload_keeps_the_fixed_refusal(tmp_path):
    # The malformed payload fixture retains an otherwise stable
    # selection: the reader's capture holds, but the existing
    # semantic policy parser refuses the captured wire bytes before
    # any final reread.
    root = _make_root(tmp_path / "root", GENERATION, _OTHER)
    reader = ppc.PolicyCaptureReader(str(root))
    state = _spy_reader(reader)
    result = obs.observe_current_serving_policy(
        reader, end=time.monotonic() + 5.0)
    _assert_refused(result)
    assert len(state["capture"]) == 1 and state["read"] == []
    assert _CANARY not in repr(result)


# ------------------------------------------------------------- boundaries


def test_cutoff_crossing_at_the_capture_boundary_refuses_before_the_reread(
        tmp_path):
    # A crossing observed at the capture boundary refuses before any
    # observation release and before the final reread is attempted.
    root = _make_root(tmp_path / "root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    end = time.monotonic() + 0.2
    state = _spy_reader(reader, capture_action=lambda _captured: _cross(end))
    result = obs.observe_current_serving_policy(reader, end=end)
    _assert_refused(result)
    assert len(state["capture"]) == 1 and state["read"] == []


def test_cutoff_crossing_after_the_reread_withholds_the_observation(
        tmp_path):
    # A crossing observed at the reread boundary withholds the
    # observation: zero observation release after the cutoff.
    root = _make_root(tmp_path / "root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    end = time.monotonic() + 0.25
    state = _spy_reader(reader, read_action=lambda _selection: _cross(end))
    result = obs.observe_current_serving_policy(reader, end=end)
    _assert_refused(result)
    assert len(state["capture"]) == 1 and len(state["read"]) == 1


def test_result_construction_cutoff_keeps_zero_release_after_the_cutoff(
        tmp_path, monkeypatch):
    # A crossing observed at the final clock observation, after the
    # result construction, withholds the constructed observation:
    # zero observation release after the cutoff.
    root = _make_root(tmp_path / "root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    end = time.monotonic() + 5.0
    real = time.monotonic
    calls = {"n": 0, "armed": False}

    def arm(_selection):
        # The reader's final reread is complete: from here the owner
        # makes exactly two more clock observations - the reread
        # boundary check and the final release check.
        calls["n"] = 0
        calls["armed"] = True

    def controlled():
        value = real()
        if calls["armed"] and value < end:
            calls["n"] += 1
            if calls["n"] == 2:
                return end + 1.0
        return value

    monkeypatch.setattr(time, "monotonic", controlled)
    state = _spy_reader(reader, read_action=arm)
    result = obs.observe_current_serving_policy(reader, end=end)
    _assert_refused(result)
    assert len(state["capture"]) == 1 and len(state["read"]) == 1


def test_non_exception_interruption_preserves_its_identity(tmp_path):
    # A non-Exception interruption raised by the reader's final
    # reread preserves its original identity across the owner.
    root = _make_root(tmp_path / "root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    interrupt = _Interrupt()
    state = _spy_reader(reader, interrupt_on_read=interrupt)
    with pytest.raises(_Interrupt) as raised:
        obs.observe_current_serving_policy(reader, end=time.monotonic() + 5.0)
    assert raised.value is interrupt
    assert len(state["capture"]) == 1 and len(state["read"]) == 1


# ------------------------------------------------- readiness projection


def test_absent_policy_observation_keeps_the_existing_unavailable_result():
    # The fixture with an absent policy observation retains the
    # existing unavailable readiness result when the other trusted
    # selection inputs are nominal.
    selection, facts = _nominal_facts()
    del facts["policy"]
    outcome = pss.project_readiness(selection, **facts)
    assert outcome.status == pss.READINESS_UNAVAILABLE
    assert pss.REASON_POLICY_ABSENT in outcome.reasons
    assert pss.REASON_POLICY_STALE not in outcome.reasons
    assert pss.REASON_POLICY_UNREADY not in outcome.reasons


def test_stale_policy_observation_keeps_the_existing_unavailable_result():
    selection, facts = _nominal_facts()
    facts["policy"] = pss.PolicyObservation(GENERATION + 1, True)
    outcome = pss.project_readiness(selection, **facts)
    assert outcome.status == pss.READINESS_UNAVAILABLE
    assert set(outcome.reasons) == {pss.REASON_POLICY_STALE}


def test_unready_policy_observation_keeps_the_existing_unavailable_result():
    selection, facts = _nominal_facts()
    facts["policy"] = pss.PolicyObservation(GENERATION, False)
    outcome = pss.project_readiness(selection, **facts)
    assert outcome.status == pss.READINESS_UNAVAILABLE
    assert set(outcome.reasons) == {pss.REASON_POLICY_UNREADY}
