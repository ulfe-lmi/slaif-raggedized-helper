"""Bounded private startup store lease evidence (objective 014,
PAR-014-STARTUP-STORE-LEASE-A).

Offline and fully synthetic: every root is a private temporary
directory owned by the test and every byte is generated here; no
real protected path, supplied_bytes, network route, model or
service is touched.  The temporary existing-only startup store
lease is exercised over the real reviewed existing-store pair
owner, the real reviewed startup snapshot and policy observer, the
real resident CPU session over the controlled synthetic worker
fixture and the real selected enriched publication: the owned
synthetic witness prepares the real file-backed selected enriched
snapshot, the existing store namespaces and the file-backed policy
before the measured phase, and the measured resident encoder and
the temporary existing-store pair both run under the same exact
original startup end, with one current policy capture, one
selected snapshot load and one final policy reread, zero query
encoding during observation, the temporary pair closed derived
then original before the matching observation escapes, and the
exact open encoder left available for one ordinary synthetic
encode before the caller's independent release last.  The bounded
controls keep the store owner's fixed refusal, the existing fixed
observation refusal and the first actual interruption identity,
withhold a ready observation across a crossed end or a pending
close, and leave the exact pending owner reachable for the caller
retry.  All synthetic and offline: the owned 127.0.0.1 loopback,
the cached synthetic native fixture and the approved pinned
synthetic CPU setup are the only execution, and the resident
session runs the controlled synthetic worker and loads no model
package or weights.  Baseline NOT_RUN. DHA NONE.
"""

import inspect
import json
import sys
import time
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
from test_enriched_verified_partition_composition import (  # noqa: E402
    _owners,
)
from test_parent_request_seam_composition import (  # noqa: E402
    GRANTS_OK,
    TEMPLATE_ID,
)
from test_owned_enriched_dual_partition_composition import (  # noqa: E402
    dual,  # noqa: F401
)
from test_private_online_serving_encoder import (  # noqa: E402
    _serving_world,
)
from test_private_online_serving_stores import (  # noqa: E402
    DERIV_SUBS,
    ORIG_SUBS,
    build_existing_pair,
    fd_count,
    namespace,
)
from test_private_online_startup_snapshot_policy import (  # noqa: E402
    GENERATION,
    _PAYLOAD,
    _OTHER,
    _SELECTION,
    _digest,
    _render_selection,
    _replace_private,
    _write_pointer,
    _assert_refused,
    _count_encode,
    _count_encoder_checks,
    _count_loads,
    _make_root,
    _spy_reader,
    _spy_startup_observe,
)

from slaif_raggedized_helper import (  # noqa: E402
    derived_store,
    private_online_revision_binding as bindings,
    provenance_records,
    raw_snapshot_selection as rss,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_encoder as enc_owner,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_policy_observation as obs,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_startup_store_lease as lease_mod,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_stores as pair_owner,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_capture as ppc,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_policy_request as ppr,
)
from slaif_raggedized_helper import (  # noqa: E402
    private_online_serving_status as pss,
)
from slaif_raggedized_helper import (  # noqa: E402
    query_embedding as q,
)
from slaif_raggedized_helper.source_admission import (  # noqa: E402
    MAX_ORIGINAL,
    OriginalStore,
)

FIXED = "existing store pair unavailable"
FORBIDDEN = (
    "threading",
    "subprocess",
    "urllib",
    "http.client",
    "requests",
    "signal",
    "socket.socket(",
    "listen(",
    "bind(",
    "accept(",
    "Popen(",
    "fork(",
)


class _Interrupt(BaseException):
    """Test-side non-Exception interrupt sentinel."""


def _spy_existing_opens(monkeypatch, captures):
    # Test-local narrowly delegated spies on the existing-only
    # typed opens: every call records its exact argument form and
    # delegates to the real reviewed open.
    original_calls = []
    derived_calls = []
    real_original_open = OriginalStore._open_existing
    real_derived_open = derived_store.Store._open_existing

    def spy_original(_cls, root, *, end):
        original_calls.append((root, end))
        store = real_original_open(root, end=end)
        captures["original"] = store
        return store

    def spy_derived(_cls, root, *, end):
        derived_calls.append((root, end))
        store = real_derived_open(root, end=end)
        captures["derived"] = store
        return store

    monkeypatch.setattr(OriginalStore, "_open_existing", classmethod(spy_original))
    monkeypatch.setattr(derived_store.Store, "_open_existing", classmethod(spy_derived))
    return original_calls, derived_calls


def _record_closes(monkeypatch, captures, order):
    # Class-level close witnesses on the exact held objects only:
    # fixture and priming closes of other store instances stay
    # unrecorded.
    real_o_close = OriginalStore.close
    real_d_close = derived_store.Store.close

    def recording_o_close(self):
        if self is captures.get("original"):
            order.append("original")
        return real_o_close(self)

    def recording_d_close(self):
        if self is captures.get("derived"):
            order.append("derived")
        return real_d_close(self)

    monkeypatch.setattr(OriginalStore, "close", recording_o_close)
    monkeypatch.setattr(derived_store.Store, "close", recording_d_close)


def _lease(w, pair, encoder, reader, *, generation=1):
    d = w["d"]
    return lease_mod.lease_startup_observation(
        pair,
        w["original_root"],
        w["derived_root"],
        reader,
        w["final_id"],
        generation,
        str(w["root"]),
        encoder,
        owners=_owners(d),
        grants=GRANTS_OK,
        restrictions=None,
        template_id=TEMPLATE_ID,
        policy=v2.POLICY,
        policy_observation=lambda: v2.POLICY,
    )


@pytest.fixture()
def lease_world(dual, tmp_path, monkeypatch):  # noqa: F811
    # The real selected product setup of the retained
    # test_private_online_startup_snapshot_policy plus the owned
    # encoder declaration inputs: one actual final enriched
    # publication bound, before publication, to the actual admitted
    # encoder space, definition, query policy and execution
    # fingerprints of the separately controlled priming resident
    # CPU session over the controlled synthetic worker fixture,
    # selected at generation 1.  The priming session is closed
    # independently before the measured phase.
    d = dual
    w = _serving_world(
        tmp_path,
        monkeypatch,
        tokenizer_path=d["defs"][1].artifact,
        native_runtime=d["runtime"],
    )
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
            final_id=final_id,
            pointer=first.pointer.pointer_bytes,
            staged=staged,
            rowless_id=rev_e.revision_id,
            enc_path=w["enc_path"],
            original_root=str(d["store_root"]),
            derived_root=str(d["derived_root"]),
        )
    finally:
        encoder.close()


# ------------------------------------------------------------- origins/API


def test_module_origin_is_assigned_worktree():
    src = Path(__file__).resolve().parents[2] / "src"
    path = Path(lease_mod.__file__).resolve()
    assert path.is_relative_to(src), \
        "module origin outside assigned worktree"


def test_public_surface_pins_the_bounded_lease_api():
    # The bounded lease contract: the exact entry signature with the
    # existing loader context keyword form, the existing observer
    # composition target, and no new outward vocabulary.
    assert lease_mod.__all__ == ["lease_startup_observation"]
    assert lease_mod.pso is obs
    lease = inspect.signature(lease_mod.lease_startup_observation)
    assert list(lease.parameters) == [
        "pair",
        "original_root",
        "derived_root",
        "reader",
        "expected_snapshot_id",
        "expected_generation",
        "store_root",
        "encoder",
        "owners",
        "grants",
        "restrictions",
        "template_id",
        "policy",
        "runtime",
        "policy_observation",
    ]
    for name in ("pair", "original_root", "derived_root", "reader",
                 "expected_snapshot_id", "expected_generation",
                 "store_root", "encoder"):
        assert (lease.parameters[name].kind
                is inspect.Parameter.POSITIONAL_OR_KEYWORD)
    for name in ("owners", "grants", "restrictions", "template_id",
                 "policy", "runtime", "policy_observation"):
        assert (lease.parameters[name].kind
                is inspect.Parameter.KEYWORD_ONLY)
    assert lease.parameters["runtime"].default is None
    assert lease.parameters["policy_observation"].default is None
    # No new error type and no new owner shape: the outward
    # vocabulary stays the existing pair owner and observer forms.
    assert not hasattr(lease_mod, "StartupStoreLeaseError")
    assert not hasattr(lease_mod, "ExistingStartupLease")


def test_module_performs_no_foreign_machinery():
    # The lease is bounded: no transport, model, header, source or
    # listener machinery enters the module.
    source = inspect.getsource(lease_mod)
    for token in FORBIDDEN:
        assert token not in source, \
            "startup store lease gained " + token + " machinery"


# ------------------------------------------------------------- positive


def test_lease_observes_under_the_same_original_end_and_releases_before_return(
        lease_world, tmp_path, monkeypatch):
    # The owned synthetic witness: the real file-backed selected
    # enriched snapshot, the existing store namespaces and the
    # file-backed policy are prepared before the measured phase;
    # the measured resident encoder and the temporary
    # existing-store pair both use the same exact original startup
    # end; the genuine observer receives the exact encoder and pair
    # handles; one current capture, one selected snapshot load and
    # one final policy reread establish matching readiness with
    # zero query encoding during observation; the source and
    # derived namespaces, the policy and the selected pointer keep
    # their exact prior bytes over the phase; the temporary pair
    # closes derived and original in order before the matching
    # observation escapes; the same encoder remains open and
    # completes one ordinary synthetic encode under a later
    # independent operation end; the caller releases the encoder
    # last.
    w = lease_world
    original_root = w["original_root"]
    derived_root = w["derived_root"]
    policy_root = _make_root(tmp_path / "policy-root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(policy_root))
    state = _spy_reader(reader)
    observed = _spy_startup_observe(monkeypatch)
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)
    # Prime the owner's deferred import before any custody baseline:
    # on Python 3.14 the first existing-only open lazily imports
    # numpy, whose ctypes machinery keeps one process-owned
    # descriptor on the interpreter binary that is not custody work
    # of the store pair.
    prime_o = OriginalStore._open_existing(
        original_root, end=time.monotonic() + 15.0)
    prime_o.close()
    prime_d = derived_store.Store._open_existing(
        derived_root, end=time.monotonic() + 15.0)
    prime_d.close()
    original_before = namespace(original_root, ORIG_SUBS)
    derived_before = namespace(derived_root, DERIV_SUBS)
    enriched_before = tree(w["root"])
    policy_before = (policy_root / "current-policy.json").read_bytes()
    pointer_before = (w["root"] / "current.json").read_bytes()
    captures = {}
    original_calls, derived_calls = _spy_existing_opens(monkeypatch, captures)
    order = []
    _record_closes(monkeypatch, captures, order)
    end = time.monotonic() + 15.0
    owner = enc_owner.ServingResidentEncoder(str(w["enc_path"]), end)
    pre_baseline = fd_count()
    try:
        owner.acquire()
        encoder = owner.encoder
        checked = _count_encoder_checks(monkeypatch, encoder)
        pair = pair_owner.ExistingStorePair(end)
        baseline = fd_count()
        result = _lease(w, pair, encoder, reader)
        # The matching observation escapes only after the in-time
        # clean release, with the exact associated fields.
        assert type(result) is pss.SnapshotObservation
        assert result.snapshot_id == w["final_id"]
        assert result.policy_epoch == GENERATION
        assert result.ready is True
        # The measured encoder and the temporary pair both hold the
        # same exact original startup end, and both genuine
        # existing-only opens received it.
        assert pair.end is end
        assert pair.original._end is end and pair.derived._end is end
        assert encoder._fixed_end is end
        assert original_calls == [(original_root, end)]
        assert derived_calls == [(derived_root, end)]
        # The genuine observer receives the exact pair handles and
        # the exact caller-owned encoder under the same original
        # end, with one capture, one snapshot load and one final
        # policy reread on the one fixed finite budget.
        assert len(observed) == 1
        observed_args, observed_kwargs = observed[0]
        assert observed_args[0] is end
        assert observed_args[1] == w["final_id"]
        assert observed_args[2] == 1
        assert observed_args[3] is captures["original"]
        assert observed_args[4] is captures["derived"]
        assert observed_args[5] == str(w["root"])
        assert observed_args[6] is encoder
        assert set(observed_kwargs) == {"owners", "grants", "restrictions",
                                        "template_id", "policy", "runtime",
                                        "policy_observation"}
        assert len(state["capture"]) == 1 and len(state["read"]) == 1
        for entries in (state["capture"], state["read"]):
            args, kwargs = entries[0]
            assert args == ()
            assert set(kwargs) == {"deadline_ms"}
            deadline = kwargs["deadline_ms"]
            assert type(deadline) is int and not isinstance(deadline, bool)
            assert 1 <= deadline <= ppr._MAX_DEADLINE_MS
        # The observation-time work is the one bounded enriched load
        # and the one bounded startup identity check, with zero
        # query encoding.
        assert loads == [1]
        assert checked == [end]
        assert encoded == []
        # The temporary pair closes derived and original in order,
        # and the namespaces, policy and pointer keep their exact
        # prior bytes over the phase.
        assert order == ["derived", "original"]
        assert namespace(original_root, ORIG_SUBS) == original_before
        assert namespace(derived_root, DERIV_SUBS) == derived_before
        assert tree(w["root"]) == enriched_before
        assert (policy_root / "current-policy.json").read_bytes() == policy_before
        assert (w["root"] / "current.json").read_bytes() == pointer_before
        # The exact store handles have zero owned descriptors after
        # the clean release.
        assert pair.original._owner.fds == set()
        assert pair.original._owner.unknown == set()
        assert pair.derived._owner.fds == set()
        assert pair.derived._owner.unknown == set()
        assert fd_count() == baseline
        # The same encoder remains open and completes one ordinary
        # synthetic encode under a later independent operation end.
        assert encoder._state == "open"
        query = encoder.encode_query(TEXT)
        assert type(query) is q.QueryEmbedding
        assert encoded == [1]
    finally:
        # The caller releases the independent encoder last.
        owner.release()
    assert encoder._state == "closed"
    session = encoder._session
    assert session._state == "closed"
    assert session._tokenizer is None
    assert session._worker is None
    assert session._stage is None
    assert fd_count() == pre_baseline


# ------------------------------------------------------------- boundaries


def test_malformed_or_spent_end_keeps_zero_open_and_zero_observer_work(
        lease_world, tmp_path, monkeypatch):
    # The bounded malformed and spent end controls: the pair owner
    # admits its original finite end within the existing shared
    # ceiling before either typed open, so the fixed content-free
    # refusal keeps zero open and zero observer work, and the
    # claimed owner refuses a repeated acquisition before changing
    # any state.
    w = lease_world
    original_root = w["original_root"]
    derived_root = w["derived_root"]
    policy_root = _make_root(tmp_path / "policy-root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(policy_root))
    state = _spy_reader(reader)
    observed = _spy_startup_observe(monkeypatch)
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)
    original_before = namespace(original_root, ORIG_SUBS)
    derived_before = namespace(derived_root, DERIV_SUBS)
    policy_before = (policy_root / "current-policy.json").read_bytes()
    captures = {}
    original_calls, derived_calls = _spy_existing_opens(monkeypatch, captures)
    baseline = fd_count()
    now = time.monotonic()
    for bad in (now - 5.0, "60", float("inf"), 60, True,
                now + 31.0, now + 121.0):
        pair = pair_owner.ExistingStorePair(bad)
        with pytest.raises(pair_owner.StorePairError, match=FIXED):
            _lease(w, pair, None, reader)
        assert pair.original is None and pair.derived is None
        # The already claimed owner refuses a repeated acquisition
        # before changing any state.
        with pytest.raises(pair_owner.StorePairError, match=FIXED):
            _lease(w, pair, None, reader)
    assert original_calls == [] and derived_calls == [] and captures == {}
    assert state["capture"] == [] and state["read"] == []
    assert observed == [] and loads == [] and encoded == []
    assert namespace(original_root, ORIG_SUBS) == original_before
    assert namespace(derived_root, DERIV_SUBS) == derived_before
    assert (policy_root / "current-policy.json").read_bytes() == policy_before
    assert fd_count() == baseline


def test_typed_observer_refusal_survives_clean_pair_release(
        lease_world, tmp_path, monkeypatch):
    # The typed observer refusal survives the clean pair release:
    # the invalid policy payload refuses at the existing semantic
    # admission, the temporary pair still closes derived and
    # original in order, the exact fixed content-free observation
    # refusal passes through unchanged, and the caller's encoder
    # stays open and available.
    w = lease_world
    root = _make_root(tmp_path / "policy-root", GENERATION, _OTHER)
    reader = ppc.PolicyCaptureReader(str(root))
    state = _spy_reader(reader)
    observed = _spy_startup_observe(monkeypatch)
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)
    captures = {}
    _spy_existing_opens(monkeypatch, captures)
    order = []
    _record_closes(monkeypatch, captures, order)
    end = time.monotonic() + 15.0
    owner = enc_owner.ServingResidentEncoder(str(w["enc_path"]), end)
    pre_baseline = fd_count()
    try:
        owner.acquire()
        encoder = owner.encoder
        pair = pair_owner.ExistingStorePair(end)
        baseline = fd_count()
        result = _lease(w, pair, encoder, reader)
        _assert_refused(result)
        # The refusal passes through unchanged and the work stopped
        # at the semantic admission: no snapshot load, no final
        # reread, no encoding.
        assert len(state["capture"]) == 1 and state["read"] == []
        assert observed == [] and loads == [] and encoded == []
        assert result == obs.PrivatePolicyObservationRefusal(
            obs.KIND_REFUSED, obs.REASON_OBSERVATION)
        # The temporary pair still closed derived and original in
        # order, with zero owned descriptors.
        assert order == ["derived", "original"]
        assert pair.original._closed is True and pair.derived._closed is True
        assert pair.original._owner.fds == set()
        assert pair.derived._owner.fds == set()
        assert fd_count() == baseline
        # The caller's encoder stays open and available for normal
        # use.
        assert encoder._state == "open"
        query = encoder.encode_query(TEXT)
        assert type(query) is q.QueryEmbedding
        assert encoded == [1]
    finally:
        owner.release()
    assert encoder._state == "closed"
    assert fd_count() == pre_baseline


def test_deterministic_end_crossing_across_clean_release_withholds_readiness(
        lease_world, tmp_path, monkeypatch):
    # A deterministic end crossing across the clean release withholds
    # the prospective readiness under the existing fixed observation
    # refusal: the real selected snapshot check and the exact final
    # policy read complete under ordinary timed headroom, the ready
    # observation is constructed, the temporary pair closes cleanly,
    # and the same original end is crossed as the post-cleanup
    # recheck runs, so the constructed readiness is withheld.
    w = lease_world
    policy_root = _make_root(tmp_path / "policy-root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(policy_root))
    state = _spy_reader(reader)
    observed = _spy_startup_observe(monkeypatch)
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)
    captures = {}
    _spy_existing_opens(monkeypatch, captures)
    order = []
    _record_closes(monkeypatch, captures, order)
    real = time.monotonic
    calls = {"armed": False, "fired": False, "constructed": []}

    def controlled():
        if calls["armed"] and not calls["fired"]:
            calls["fired"] = True
            return real() + 31.0
        return real()

    monkeypatch.setattr(time, "monotonic", controlled)
    end = time.monotonic() + 15.0
    real_so = obs.pss.SnapshotObservation

    def counting_factory(*args, **kwargs):
        instance = real_so(*args, **kwargs)
        calls["constructed"].append(instance)
        return instance

    monkeypatch.setattr(obs.pss, "SnapshotObservation", counting_factory)
    owner = enc_owner.ServingResidentEncoder(str(w["enc_path"]), end)
    pre_baseline = fd_count()
    try:
        owner.acquire()
        encoder = owner.encoder
        pair = pair_owner.ExistingStorePair(end)
        baseline = fd_count()
        real_release = pair.release

        def arming_release():
            # The test-owned clock crosses the original end on the
            # next clock observation, the post-cleanup recheck.
            calls["armed"] = True
            return real_release()

        pair.release = arming_release
        result = _lease(w, pair, encoder, reader)
        _assert_refused(result)
        # The ready observation was constructed and only the
        # post-cleanup recheck withholds it.
        assert len(calls["constructed"]) == 1
        constructed = calls["constructed"][0]
        assert constructed.snapshot_id == w["final_id"]
        assert constructed.policy_epoch == GENERATION
        assert constructed.ready is True
        # The clean release ran derived then original, and the
        # full observation work completed under ordinary headroom.
        assert order == ["derived", "original"]
        assert pair.original._closed is True and pair.derived._closed is True
        assert pair.original._owner.fds == set()
        assert pair.derived._owner.fds == set()
        assert len(state["capture"]) == 1 and len(state["read"]) == 1
        assert len(observed) == 1 and loads == [1]
        assert encoded == []
        assert fd_count() == baseline
        assert encoder._state == "open"
    finally:
        owner.release()
    assert encoder._state == "closed"
    assert fd_count() == pre_baseline


def test_pending_derived_close_preserves_the_owner_refusal_and_retry(
        lease_world, tmp_path, monkeypatch):
    # A bounded ordinary pending-close fault preserves the store
    # owner's fixed refusal: the real derived store read guard is
    # held from the observation's result construction, the lease
    # release attempts the independent closure and the fixed
    # content-free refusal escapes with the constructed ready
    # observation withheld, the original store closed, and the
    # exact pending derived owner reachable for the supported
    # caller retry, which the caller performs before releasing the
    # independent encoder last.
    w = lease_world
    policy_root = _make_root(tmp_path / "policy-root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(policy_root))
    state = _spy_reader(reader)
    observed = _spy_startup_observe(monkeypatch)
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)
    captures = {}
    _spy_existing_opens(monkeypatch, captures)
    end = time.monotonic() + 15.0
    real_so = obs.pss.SnapshotObservation
    constructed = []

    def arming_factory(*args, **kwargs):
        instance = real_so(*args, **kwargs)
        constructed.append(instance)
        # Hold the derived store's read guard from result
        # construction, after every observer store work, until the
        # lease release: the real pending close seam.
        assert pair.derived is not None
        assert pair.derived._read_guard.acquire(blocking=False)
        return instance

    monkeypatch.setattr(obs.pss, "SnapshotObservation", arming_factory)
    owner = enc_owner.ServingResidentEncoder(str(w["enc_path"]), end)
    pre_baseline = fd_count()
    try:
        owner.acquire()
        encoder = owner.encoder
        pair = pair_owner.ExistingStorePair(end)
        baseline = fd_count()
        try:
            with pytest.raises(pair_owner.StorePairError, match=FIXED):
                _lease(w, pair, encoder, reader)
        finally:
            pair.derived._read_guard.release()
        # The full observation work completed, and the constructed
        # ready observation is withheld: the store owner's fixed
        # refusal escaped instead.
        assert len(state["capture"]) == 1 and len(state["read"]) == 1
        assert len(observed) == 1 and loads == [1]
        assert encoded == []
        assert len(constructed) == 1
        constructed_obs = constructed[0]
        assert constructed_obs.snapshot_id == w["final_id"]
        assert constructed_obs.policy_epoch == GENERATION
        assert constructed_obs.ready is True
        # The independent closure ran: the original store closed,
        # the exact pending derived owner remains reachable.
        assert pair.original._closed is True
        assert pair.original._owner.fds == set()
        assert pair.derived._closed is False
        assert len(pair.derived._owner.fds) == 5
        assert fd_count() == baseline + 5
        # The supported caller retry releases the known-open state.
        pair.release()
        assert pair.derived._closed is True
        assert pair.derived._owner.fds == set()
        assert pair.derived._owner.unknown == set()
        assert fd_count() == baseline
        # The caller's encoder stays open and available.
        assert encoder._state == "open"
        query = encoder.encode_query(TEXT)
        assert type(query) is q.QueryEmbedding
        assert encoded == [1]
    finally:
        owner.release()
    assert encoder._state == "closed"
    assert fd_count() == pre_baseline


def test_observer_interruption_keeps_its_identity_and_reaches_cleanup(
        lease_world, tmp_path, monkeypatch):
    # A bounded observer interruption retains its actual identity
    # and still reaches cleanup: the non-Exception sentinel raised
    # at the bounded startup encoder check passes through the
    # reviewed observer, the lease release still attempts both held
    # closes in order, and the exact sentinel instance escapes with
    # the caller's encoder untouched; an ordinary cleanup fault
    # under a second interruption keeps the same identity over the
    # fault with the exact pending owner reachable for the retry.
    w = lease_world
    policy_root = _make_root(tmp_path / "policy-root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(policy_root))
    state = _spy_reader(reader)
    observed = _spy_startup_observe(monkeypatch)
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)
    captures = {}
    _spy_existing_opens(monkeypatch, captures)
    order = []
    _record_closes(monkeypatch, captures, order)
    end = time.monotonic() + 15.0
    sentinel = _Interrupt("lease interruption witness")
    owner = enc_owner.ServingResidentEncoder(str(w["enc_path"]), end)
    pre_baseline = fd_count()
    try:
        owner.acquire()
        encoder = owner.encoder

        def interrupting(_op_end, _expected):
            raise sentinel

        monkeypatch.setattr(encoder, "_check_startup_identity",
                            interrupting)
        pair = pair_owner.ExistingStorePair(end)
        baseline = fd_count()
        with pytest.raises(_Interrupt) as excinfo:
            _lease(w, pair, encoder, reader)
        assert excinfo.value is sentinel
        # The cleanup still reached: both held closes attempted in
        # order, the caller's encoder untouched.
        assert order == ["derived", "original"]
        assert pair.original._closed is True and pair.derived._closed is True
        assert pair.original._owner.fds == set()
        assert pair.derived._owner.fds == set()
        assert fd_count() == baseline
        assert len(state["capture"]) == 1 and state["read"] == []
        assert len(observed) == 1 and loads == [1]
        assert encoded == []
        assert encoder._state == "open"
        # An ordinary cleanup fault under a second interruption
        # keeps the interruption identity over the fault.
        order2 = []
        captures2 = {}
        close_faults = []
        real_o_open2 = OriginalStore._open_existing
        real_d_open2 = derived_store.Store._open_existing

        def spy_original2(_cls, root, *, end):
            store = real_o_open2(root, end=end)
            captures2["original"] = store
            return store

        def spy_derived2(_cls, root, *, end):
            store = real_d_open2(root, end=end)
            captures2["derived"] = store
            return store

        monkeypatch.setattr(OriginalStore, "_open_existing",
                            classmethod(spy_original2))
        monkeypatch.setattr(derived_store.Store, "_open_existing",
                            classmethod(spy_derived2))
        real_d_close = derived_store.Store.close

        def recording2_d_close(self):
            if self is captures2.get("derived"):
                order2.append("derived")
            return real_d_close(self)

        def faulting_d_close(self):
            if self is captures2.get("derived") and not close_faults:
                close_faults.append(1)
                raise RuntimeError("synthetic derived close fault")
            return recording2_d_close(self)

        monkeypatch.setattr(derived_store.Store, "close", faulting_d_close)
        end2 = time.monotonic() + 15.0
        pair2 = pair_owner.ExistingStorePair(end2)
        with pytest.raises(_Interrupt) as excinfo2:
            _lease(w, pair2, encoder, reader)
        assert excinfo2.value is sentinel
        assert close_faults == [1]
        # The faulted derived close attempted no close; the original
        # store still closed in reverse order.
        assert order2 == []
        assert pair2.original._closed is True
        assert pair2.original._owner.fds == set()
        assert pair2.derived._closed is False
        assert len(pair2.derived._owner.fds) == 5
        assert fd_count() == baseline + 5
        # The supported caller retry releases the known-open state.
        pair2.release()
        assert order2 == ["derived"]
        assert pair2.derived._closed is True
        assert pair2.derived._owner.fds == set()
        assert fd_count() == baseline
        assert encoder._state == "open"
    finally:
        owner.release()
    assert encoder._state == "closed"
    assert fd_count() == pre_baseline


def test_observer_refusal_precedes_an_ordinary_pending_release_fault(
        lease_world, tmp_path, monkeypatch):
    # The original acquisition and cleanup precedence when phases
    # fail together: the invalid policy refuses at the semantic
    # admission before any store work while the real derived store
    # read guard is held from acquisition, so the ordinary pending
    # release fault meets only the cleanup phase, and the earlier
    # phase's ordinary outcome - the fixed observation refusal -
    # takes precedence over the store owner's release fault, with
    # the exact pending owner left reachable for the caller retry.
    w = lease_world
    root = _make_root(tmp_path / "policy-root", GENERATION, _OTHER)
    reader = ppc.PolicyCaptureReader(str(root))
    state = _spy_reader(reader)
    observed = _spy_startup_observe(monkeypatch)
    encoded = _count_encode(monkeypatch)
    loads = _count_loads(monkeypatch)
    captures = {}
    original_calls = []
    derived_calls = []
    real_original_open = OriginalStore._open_existing
    real_derived_open = derived_store.Store._open_existing

    def spy_original(_cls, root, *, end):
        original_calls.append((root, end))
        store = real_original_open(root, end=end)
        captures["original"] = store
        return store

    def spy_derived(_cls, root, *, end):
        derived_calls.append((root, end))
        store = real_derived_open(root, end=end)
        captures["derived"] = store
        # Hold the derived store's read guard from acquisition: the
        # invalid policy refuses at the semantic admission before
        # any store work, so the held guard only meets the cleanup
        # phase.
        assert store._read_guard.acquire(blocking=False)
        return store

    monkeypatch.setattr(OriginalStore, "_open_existing", classmethod(spy_original))
    monkeypatch.setattr(derived_store.Store, "_open_existing", classmethod(spy_derived))
    end = time.monotonic() + 15.0
    owner = enc_owner.ServingResidentEncoder(str(w["enc_path"]), end)
    pre_baseline = fd_count()
    try:
        owner.acquire()
        encoder = owner.encoder
        pair = pair_owner.ExistingStorePair(end)
        baseline = fd_count()
        try:
            result = _lease(w, pair, encoder, reader)
        finally:
            pair.derived._read_guard.release()
        # The earlier phase's ordinary outcome takes precedence:
        # the fixed observation refusal, not the release fault.
        _assert_refused(result)
        assert result == obs.PrivatePolicyObservationRefusal(
            obs.KIND_REFUSED, obs.REASON_OBSERVATION)
        assert len(state["capture"]) == 1 and state["read"] == []
        assert observed == [] and loads == [] and encoded == []
        assert len(original_calls) == 1 and len(derived_calls) == 1
        # The independent closure ran: the original store closed,
        # the exact pending derived owner remains reachable.
        assert pair.original._closed is True
        assert pair.original._owner.fds == set()
        assert pair.derived._closed is False
        assert len(pair.derived._owner.fds) == 5
        assert fd_count() == baseline + 5
        # The supported caller retry releases the known-open state.
        pair.release()
        assert pair.derived._closed is True
        assert pair.derived._owner.fds == set()
        assert fd_count() == baseline
        assert encoder._state == "open"
    finally:
        owner.release()
    assert encoder._state == "closed"
    assert fd_count() == pre_baseline


# ------------------------------------------------------------- fix boundaries


def test_foreign_pair_is_refused_before_any_pair_method(monkeypatch):
    # A non-nominal pair shape is refused before any of its methods:
    # the exact nominal pair is admitted by type first, so the foreign
    # shape keeps the one fixed content-free observation refusal with
    # zero pair work and zero observer work.
    calls = []

    class Shape:
        end = time.monotonic() + 5.0
        original = None
        derived = None

        def acquire(self, *_args):
            calls.append("acquire")

        def release(self):
            calls.append("release")

    monkeypatch.setattr(
        obs, "observe_startup_snapshot_policy",
        lambda *_args, **_kwargs: None,
    )
    try:
        result = lease_mod.lease_startup_observation(
            Shape(), "fixture-original", "fixture-derived", None,
            "fixture-snapshot", 1, "fixture-root", None,
            owners=None, grants=None, restrictions=None,
            template_id=None, policy=None,
        )
    except pair_owner.StorePairError as failure:
        assert str(failure) == FIXED
    else:
        _assert_refused(result)
    assert calls == []


def test_unexpected_observer_result_is_refused_after_clean_release(
        tmp_path, monkeypatch):
    # A foreign observer outcome over a genuine pair is normalized to
    # the one fixed content-free observation refusal after the owned
    # cleanup: the real existing-only stores are acquired and the pair
    # still closes derived and original, and only the established
    # typed observation or refusal escapes.
    original, _revision, derived, _ident = build_existing_pair(tmp_path)
    end = time.monotonic() + 5.0
    pair = pair_owner.ExistingStorePair(end)
    monkeypatch.setattr(
        obs, "observe_startup_snapshot_policy",
        lambda *_args, **_kwargs: object(),
    )
    result = lease_mod.lease_startup_observation(
        pair, original, derived, None,
        "fixture-snapshot", 1, "fixture-root", None,
        owners=None, grants=None, restrictions=None,
        template_id=None, policy=None,
    )
    assert pair.original is not None and pair.original._closed
    assert pair.derived is not None and pair.derived._closed
    _assert_refused(result)


def test_same_original_end_survives_pair_cleanup(tmp_path, monkeypatch):
    # A bounded end change during cleanup cannot release a readiness:
    # the original end captured before acquisition reaches the genuine
    # observer by identity and is rechecked after the synthetic release
    # changes the pair end, so the constructed readiness is withheld
    # under the existing fixed observation refusal.
    original, _revision, derived, _ident = build_existing_pair(tmp_path)
    end = time.monotonic() + 5.0
    pair = pair_owner.ExistingStorePair(end)
    record = []
    crossed = {"done": False}

    def recorded(*_args, **kwargs):
        record.append(kwargs["end"])
        return pss.SnapshotObservation("fixture", 1, True)

    real_release = pair.release

    def released():
        real_release()
        pair.end = end + 0.5
        crossed["done"] = True

    real_monotonic = time.monotonic
    monkeypatch.setattr(obs, "observe_startup_snapshot_policy", recorded)
    monkeypatch.setattr(pair, "release", released)
    monkeypatch.setattr(
        lease_mod, "time",
        SimpleNamespace(
            monotonic=lambda: end
            if crossed["done"] else real_monotonic(),
        ),
    )
    result = lease_mod.lease_startup_observation(
        pair, original, derived, None,
        "fixture-snapshot", 1, "fixture-root", None,
        owners=None, grants=None, restrictions=None,
        template_id=None, policy=None,
    )
    assert len(record) == 1 and record[0] is end
    assert pair.original is not None and pair.original._closed
    assert pair.derived is not None and pair.derived._closed
    _assert_refused(result)


def test_interruption_preserves_identity_with_cleared_lease_inputs(
        tmp_path, monkeypatch):
    # The first actual observer interruption keeps its identity over
    # the owned cleanup, and the lease frame keeps no trusted input or
    # handle reference when the fault escapes: the genuine pair still
    # closes both stores, the exact sentinel instance propagates, and
    # the lease locals for the pair and the approved roots are cleared
    # on the escaping frame.
    original, _revision, derived, _ident = build_existing_pair(tmp_path)
    end = time.monotonic() + 5.0
    pair = pair_owner.ExistingStorePair(end)
    sentinel = _Interrupt("lease interruption witness")

    def interrupted(*_args, **_kwargs):
        raise sentinel

    monkeypatch.setattr(obs, "observe_startup_snapshot_policy", interrupted)
    with pytest.raises(_Interrupt) as caught:
        lease_mod.lease_startup_observation(
            pair, original, derived, None,
            "fixture-snapshot", 1, "fixture-root", None,
            owners=None, grants=None, restrictions=None,
            template_id=None, policy=None,
        )
    assert caught.value is sentinel
    assert pair.original is not None and pair.original._closed
    assert pair.derived is not None and pair.derived._closed
    traceback = caught.value.__traceback__
    while traceback.tb_frame.f_code.co_name != "lease_startup_observation":
        traceback = traceback.tb_next
        assert traceback is not None
    inputs = traceback.tb_frame.f_locals
    assert inputs["pair"] is inputs["original_root"] is None
    assert inputs["derived_root"] is None


def test_changed_held_end_withholds_an_in_time_ready_result(tmp_path, monkeypatch):
    # A bounded end change during cleanup withholds the readiness
    # even while the final clock is still within the original end:
    # the final release requires the exact original pair end still
    # held as well as an in-time recheck, so the constructed ready
    # observation is withheld under the existing fixed observation
    # refusal while the genuine pair cleanup ran.
    original, _revision, derived, _ident = build_existing_pair(tmp_path)
    end = time.monotonic() + 5.0
    pair = pair_owner.ExistingStorePair(end)
    record = []

    def recorded(*_args, **kwargs):
        record.append(kwargs["end"])
        return pss.SnapshotObservation("fixture", 1, True)

    real_release = pair.release
    observed_release = []

    def released():
        real_release()
        pair.end = end + 0.5
        observed_release.append(1)

    monkeypatch.setattr(obs, "observe_startup_snapshot_policy", recorded)
    monkeypatch.setattr(pair, "release", released)
    monkeypatch.setattr(
        lease_mod, "time", SimpleNamespace(monotonic=lambda: end - 0.5),
    )
    result = lease_mod.lease_startup_observation(
        pair, original, derived, None,
        "fixture-snapshot", 1, "fixture-root", None,
        owners=None, grants=None, restrictions=None,
        template_id=None, policy=None,
    )
    assert len(record) == 1 and record[0] is end
    assert observed_release == [1]
    assert pair.original is not None and pair.original._closed
    assert pair.derived is not None and pair.derived._closed
    _assert_refused(result)


def test_final_clock_interruption_preserves_identity_with_cleared_inputs(
        tmp_path, monkeypatch):
    # An interruption at the final clock observation after the clean
    # release preserves the original interruption identity, reaches
    # with both stores closed, and leaves the lease frame holding no
    # trusted input or handle reference: the captured end reached the
    # genuine observer, the exact sentinel instance propagates, and
    # the lease locals for the pair and the approved roots are
    # cleared on the escaping frame.
    original, _revision, derived, _ident = build_existing_pair(tmp_path)
    end = time.monotonic() + 5.0
    pair = pair_owner.ExistingStorePair(end)
    record = []
    sentinel = _Interrupt("final clock interruption witness")

    def recorded(*_args, **kwargs):
        record.append(kwargs["end"])
        return pss.SnapshotObservation("fixture", 1, True)

    def interrupted():
        assert pair.original is not None and pair.original._closed
        assert pair.derived is not None and pair.derived._closed
        raise sentinel

    monkeypatch.setattr(obs, "observe_startup_snapshot_policy", recorded)
    monkeypatch.setattr(
        lease_mod, "time", SimpleNamespace(monotonic=interrupted),
    )
    with pytest.raises(_Interrupt) as caught:
        lease_mod.lease_startup_observation(
            pair, original, derived, None,
            "fixture-snapshot", 1, "fixture-root", None,
            owners=None, grants=None, restrictions=None,
            template_id=None, policy=None,
        )
    assert caught.value is sentinel
    assert len(record) == 1 and record[0] is end
    traceback = caught.value.__traceback__
    while traceback.tb_frame.f_code.co_name != "lease_startup_observation":
        traceback = traceback.tb_next
        assert traceback is not None
    inputs = traceback.tb_frame.f_locals
    assert inputs["pair"] is inputs["original_root"] is None
    assert inputs["derived_root"] is None


def _source_batch_lease(w, pair, encoder, reader, cap):
    return lease_mod._lease_startup_source_bindings(
        pair, w["original_root"], w["derived_root"], reader, w["final_id"], 1,
        str(w["root"]), encoder, options=lease_mod._StartupSourceBindingOptions(cap),
        owners=_owners(w["d"]), grants=GRANTS_OK, restrictions=None,
        template_id=TEMPLATE_ID, policy=v2.POLICY, policy_observation=lambda: v2.POLICY,
    )


def test_source_batch_lease_verifies_releases_and_confirms_in_order(
    lease_world, tmp_path, monkeypatch,
):
    w = lease_world
    staged = w["staged"]
    core = json.loads(staged.core_bytes)
    entries = json.loads(dict(staged.files)[core["membership_path"]])["entries"]
    revision_ids = tuple(entry["revision_id"] for entry in entries)
    assert tuple(core["sources"]["active_revisions"]) == revision_ids
    assert any(
        entry["revision_id"] == w["rowless_id"] and not entry["ordinals"] for entry in entries
    )
    originals = w["d"]["store"]
    descriptors = {
        revision_id: originals.read_verified(revision_id, max_bytes=MAX_ORIGINAL)[0]
        for revision_id in revision_ids
    }
    total = sum(revision.source.size for revision in descriptors.values())
    expected_caps = []
    remaining = total
    for revision_id, revision in descriptors.items():
        expected_caps.append((revision_id, remaining))
        remaining -= revision.source.size
    root = _make_root(tmp_path / "policy-root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    end = time.monotonic() + 28.0
    pair = pair_owner.ExistingStorePair(end)
    owner = enc_owner.ServingResidentEncoder(str(w["enc_path"]), end)
    events, read_caps, held_ends = [], [], []
    stores_seen = {}
    original_opens, derived_opens = _spy_existing_opens(monkeypatch, stores_seen)
    _record_closes(monkeypatch, stores_seen, events)
    state = _spy_reader(
        reader, capture_action=lambda _: events.append("capture"),
        read_action=lambda _: events.append("policy"),
    )
    real_load = rss._Operation.load
    real_pointer = rss._confirm_selected_enriched_startup_pointer
    real_prepare = bindings._prepare_held_revision_bindings
    real_verified = OriginalStore.read_verified
    real_finish = obs._finish_startup_source_bindings
    encoded = _count_encode(monkeypatch)
    before = tree(w["root"])
    measuring_batch = False

    def load(operation, original, derived, pointer):
        events.append("load")
        held_ends.append(operation.end)
        assert original is pair.original and derived is pair.derived
        return real_load(operation, original, derived, pointer)

    def verified(original, revision_id, *, max_bytes):
        if measuring_batch:
            assert original is pair.original
            read_caps.append((revision_id, max_bytes))
        return real_verified(original, revision_id, max_bytes=max_bytes)

    def prepare(original, view, expected_snapshot_id, expected_generation, **kwargs):
        nonlocal measuring_batch
        events.append("batch")
        held_ends.append(kwargs["end"])
        measuring_batch = True
        try:
            return real_prepare(original, view, expected_snapshot_id, expected_generation, **kwargs)
        finally:
            measuring_batch = False

    def confirm(original_end, snapshot_id, generation, store_root):
        events.append("pointer")
        held_ends.append(original_end)
        assert pair.original._closed and pair.derived._closed
        return real_pointer(original_end, snapshot_id, generation, store_root)

    def finish(*args):
        result = real_finish(*args)
        events.append("constructed")
        return result

    def clock():
        events.append("cutoff")
        return time.monotonic()

    monkeypatch.setattr(rss._Operation, "load", load)
    monkeypatch.setattr(OriginalStore, "read_verified", verified)
    monkeypatch.setattr(bindings, "_prepare_held_revision_bindings", prepare)
    monkeypatch.setattr(rss, "_confirm_selected_enriched_startup_pointer", confirm)
    monkeypatch.setattr(obs, "_finish_startup_source_bindings", finish)
    monkeypatch.setattr(lease_mod, "time", SimpleNamespace(monotonic=clock))
    try:
        owner.acquire()
        checked = _count_encoder_checks(monkeypatch, owner.encoder)
        result = _source_batch_lease(w, pair, owner.encoder, reader, total)
        assert type(result) is obs._StartupSourceBindingResult
        assert result.snapshot == pss.SnapshotObservation(w["final_id"], GENERATION, True)
        assert type(result.revision_bindings) is dict
        assert tuple(result.revision_bindings) == revision_ids
        for revision_id, binding in result.revision_bindings.items():
            revision = descriptors[revision_id]
            assert type(binding) is bindings.RevisionBinding and binding.revision == revision
            assert (binding.scope,) == provenance_records.catalog((revision,))
            assert type(binding).__slots__ == ("revision", "scope")
        assert read_caps == expected_caps
        assert original_opens == [(w["original_root"], end)]
        assert derived_opens == [(w["derived_root"], end)]
        assert len(state["capture"]) == len(state["read"]) == 1
        assert checked == [end] and checked[0] is end and encoded == []
        assert len(held_ends) == 3 and all(observed is end for observed in held_ends)
        assert events == ["capture", "load", "batch", "derived", "original", "cutoff",
                          "pointer", "policy", "constructed", "cutoff"]
        assert tree(w["root"]) == before
        assert pair.original._owner.fds == pair.derived._owner.fds == set()
        assert owner.encoder._state == "open"
    finally:
        owner.release()


@pytest.mark.parametrize(
    "case", ("held-pointer", "released-pointer", "policy", "cutoff", "bad-pointer",
             "last-scope", "exhausted-aggregate"),
)
def test_source_batch_lease_withholds_unusable_stage_or_terminal_result(
    lease_world, tmp_path, monkeypatch, case,
):
    w = lease_world
    root = _make_root(tmp_path / "policy-root", GENERATION, _PAYLOAD)
    reader = ppc.PolicyCaptureReader(str(root))
    state = _spy_reader(reader)
    end = time.monotonic() + 28.0
    owner = enc_owner.ServingResidentEncoder(str(w["enc_path"]), end)
    pair = pair_owner.ExistingStorePair(end)
    real_stage = obs._stage_startup_source_bindings
    real_finish = obs._finish_startup_source_bindings
    real_release = pair.release
    real_pointer = rss._confirm_selected_enriched_startup_pointer
    real_view = rss.observe_selected_enriched_startup_source_view
    stages, confirmations, finished = [], [], []
    loads = _count_loads(monkeypatch)

    def move_pointer():
        wire = (rss._encode(2, w["final_id"]) if case == "bad-pointer"
                else rss._encode_enriched(2, w["final_id"]))
        _write_pointer(w["root"], wire)

    def source_view(*args, **kwargs):
        view = real_view(*args, **kwargs)
        if case != "last-scope":
            return view
        revision_id, digest = view.revisions[-1]
        wrong = ("1" if digest.startswith("0") else "0") + digest[1:]
        return rss.StartupSelectionSourceView(
            view.snapshot_id, view.generation, (*view.revisions[:-1], (revision_id, wrong)),
        )

    def stage(*args, **kwargs):
        result = real_stage(*args, **kwargs)
        stages.append(result)
        if case == "held-pointer":
            move_pointer()
        return result

    def release():
        real_release()
        if case in ("released-pointer", "bad-pointer"):
            move_pointer()
        if case == "policy":
            _replace_private(root / _SELECTION,
                             _render_selection(GENERATION, len(_OTHER), _digest(_OTHER)))

    def confirm(original_end, *args):
        confirmations.append(original_end)
        assert pair.original._closed and pair.derived._closed
        return real_pointer(original_end, *args)

    def finish(*args):
        result = real_finish(*args)
        finished.append(result)
        return result

    def clock():
        return end if case == "cutoff" and finished else time.monotonic()

    monkeypatch.setattr(rss, "observe_selected_enriched_startup_source_view", source_view)
    monkeypatch.setattr(obs, "_stage_startup_source_bindings", stage)
    monkeypatch.setattr(obs, "_finish_startup_source_bindings", finish)
    monkeypatch.setattr(pair, "release", release)
    monkeypatch.setattr(rss, "_confirm_selected_enriched_startup_pointer", confirm)
    monkeypatch.setattr(lease_mod, "time", SimpleNamespace(monotonic=clock))
    try:
        owner.acquire()
        cap = 0 if case == "exhausted-aggregate" else MAX_ORIGINAL
        _assert_refused(_source_batch_lease(w, pair, owner.encoder, reader, cap))
        (prepared,) = stages
        assert pair.original._closed and pair.derived._closed
        assert loads == [1] and len(state["capture"]) == 1
        if case in ("last-scope", "exhausted-aggregate"):
            _assert_refused(prepared)
            assert confirmations == finished == state["read"] == []
            return
        assert type(prepared) is obs._StartupSourceBindingStage
        assert len(prepared.revision_bindings) == 3
        assert confirmations == [end] and confirmations[0] is end
        assert len(state["read"]) == int(case in ("policy", "cutoff"))
        if case == "cutoff":
            assert type(finished[0]) is obs._StartupSourceBindingResult
            assert finished[0].revision_bindings is prepared.revision_bindings
        else:
            _assert_refused(finished[0])
    finally:
        owner.release()


def _light_source_lease(pair, original, derived, options):
    return lease_mod._lease_startup_source_bindings(
        pair, original, derived, None, "fixture-snapshot", 1, None, None,
        options=options, owners=None, grants=None, restrictions=None,
        template_id=None, policy=None,
    )


@pytest.mark.parametrize("cap", (True, -1, 128 * MAX_ORIGINAL + 1, 1.0, None))
def test_source_batch_lease_refuses_invalid_budget_before_acquisition(cap):
    pair = pair_owner.ExistingStorePair(time.monotonic() + 5.0)
    options = lease_mod._StartupSourceBindingOptions(cap)
    _assert_refused(_light_source_lease(pair, None, None, options))
    assert pair._claimed is False and pair.original is pair.derived is None


def test_source_batch_lease_refuses_foreign_and_incomplete_option_before_acquisition():
    pair = pair_owner.ExistingStorePair(time.monotonic() + 5.0)
    for options in (None, SimpleNamespace(aggregate_read_cap=0),
                    object.__new__(lease_mod._StartupSourceBindingOptions)):
        _assert_refused(_light_source_lease(pair, None, None, options))
        assert pair._claimed is False and pair.original is pair.derived is None


def test_source_batch_partial_acquisition_leaves_rollback_to_the_pair(tmp_path, monkeypatch):
    original, _, derived, _ = build_existing_pair(tmp_path)
    pair = pair_owner.ExistingStorePair(time.monotonic() + 10.0)
    captures, closes = {}, []
    _spy_existing_opens(monkeypatch, captures)
    _record_closes(monkeypatch, captures, closes)

    def refused_open(cls, root, *, end):
        raise derived_store.StoreError("bounded startup acquisition refusal")

    def unreached(*args, **kwargs):
        pytest.fail("the separate lease phases must not run after an acquisition refusal")

    monkeypatch.setattr(derived_store.Store, "_open_existing", classmethod(refused_open))
    monkeypatch.setattr(pair, "release", unreached)
    monkeypatch.setattr(obs, "_stage_startup_source_bindings", unreached)
    monkeypatch.setattr(obs, "_finish_startup_source_bindings", unreached)
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        _light_source_lease(pair, original, derived, lease_mod._StartupSourceBindingOptions(0))
    assert closes == ["original"]
    assert pair.original is captures["original"] and pair.original._closed
    assert pair.derived is None


@pytest.mark.parametrize("case", ("known-open", "earlier-refusal", "interruption"))
def test_source_batch_pending_close_keeps_first_outcome_and_caller_retry(
    tmp_path, monkeypatch, case,
):
    original, _, derived, _ = build_existing_pair(tmp_path)
    pair = pair_owner.ExistingStorePair(time.monotonic() + 10.0)
    captures, closes = {}, []
    _spy_existing_opens(monkeypatch, captures)
    _record_closes(monkeypatch, captures, closes)
    interruption = _Interrupt("bounded held-stage interruption")
    refusal = obs._refused()

    def hold_close(*args, **kwargs):
        assert pair.derived._read_guard.acquire(blocking=False)
        if case == "interruption":
            raise interruption
        if case == "earlier-refusal":
            return refusal
        return obs._StartupSourceBindingStage("fixture-snapshot", 1, None, {})

    def no_terminal(*args, **kwargs):
        pytest.fail("terminal observations require a clean pair release")

    monkeypatch.setattr(obs, "_stage_startup_source_bindings", hold_close)
    monkeypatch.setattr(obs, "_finish_startup_source_bindings", no_terminal)
    options = lease_mod._StartupSourceBindingOptions(0)
    try:
        if case == "interruption":
            with pytest.raises(_Interrupt) as caught:
                _light_source_lease(pair, original, derived, options)
            assert caught.value is interruption
            frames = {}
            trace = caught.value.__traceback__
            while trace is not None:
                frames[trace.tb_frame.f_code.co_name] = trace.tb_frame.f_locals
                trace = trace.tb_next
            scoped = (
                "pair", "original_root", "derived_root", "reader", "encoder", "options", "stage",
            )
            inputs = frames["_lease_startup_source_bindings"]
            assert all(inputs[name] is None for name in scoped)
            assert frames["_release_pair"]["pair"] is None
        elif case == "earlier-refusal":
            assert _light_source_lease(pair, original, derived, options) is refusal
        else:
            with pytest.raises(pair_owner.StorePairError, match=FIXED):
                _light_source_lease(pair, original, derived, options)
    finally:
        if pair.derived is not None and pair.derived._read_guard.locked():
            pair.derived._read_guard.release()
    assert closes == ["derived", "original"]
    assert pair.original._closed and pair.original._owner.fds == set()
    assert pair.derived is captures["derived"] and not pair.derived._closed
    assert pair.derived._owner.fds
    pair.release()
    assert pair.derived._closed and pair.derived._owner.fds == pair.derived._owner.unknown == set()


def test_source_batch_numeric_close_uncertainty_remains_owned(tmp_path, monkeypatch):
    original, _, derived, _ = build_existing_pair(tmp_path)
    pair = pair_owner.ExistingStorePair(time.monotonic() + 10.0)
    uncertain = []
    real_close = rss.reader._Owner.close

    def bounded_close(owner, fd):
        real_close(owner, fd)
        if pair.derived is not None and owner is pair.derived._owner and not uncertain:
            # This controlled close completes and reports an uncertain result.
            uncertain.append(fd)
            owner.unknown.add(fd)
            raise OSError("bounded numeric-close observation")

    def staged(*args, **kwargs):
        monkeypatch.setattr(rss.reader._Owner, "close", bounded_close)
        return obs._StartupSourceBindingStage("fixture-snapshot", 1, None, {})

    def no_terminal(*args, **kwargs):
        pytest.fail("an uncertain numeric close must not reach terminal work")

    monkeypatch.setattr(obs, "_stage_startup_source_bindings", staged)
    monkeypatch.setattr(obs, "_finish_startup_source_bindings", no_terminal)
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        _light_source_lease(pair, original, derived, lease_mod._StartupSourceBindingOptions(0))
    fd, = uncertain
    assert pair.original._closed and pair.original._owner.unknown == set()
    assert pair.derived._closed and pair.derived._pending
    assert pair.derived._owner.fds == set() and pair.derived._owner.unknown == {fd}
    with pytest.raises(pair_owner.StorePairError, match=FIXED):
        pair.release()
    assert uncertain == [fd] and pair.derived._owner.unknown == {fd}


@pytest.mark.parametrize("phase", ("before-confirmation", "after-result"))
@pytest.mark.parametrize("failure", ("ordinary", "interruption"))
def test_source_batch_terminal_clock_fault_keeps_the_owned_outcome(
    tmp_path, monkeypatch, phase, failure,
):
    original, _, derived, _ = build_existing_pair(tmp_path)
    end = time.monotonic() + 10.0
    pair = pair_owner.ExistingStorePair(end)
    interruption = _Interrupt("bounded terminal clock interruption")
    finished = []

    def staged(*args, **kwargs):
        return obs._StartupSourceBindingStage("fixture-snapshot", 1, None, {})

    def finish(*args):
        snapshot = pss.SnapshotObservation("fixture", 1, True)
        finished.append(obs._StartupSourceBindingResult(snapshot, {}))
        return finished[-1]

    def clock():
        assert pair.original._closed and pair.derived._closed
        if phase == "before-confirmation" or finished:
            if failure == "ordinary":
                raise OSError("bounded terminal clock fault")
            raise interruption
        return time.monotonic()

    monkeypatch.setattr(obs, "_stage_startup_source_bindings", staged)
    monkeypatch.setattr(obs, "_finish_startup_source_bindings", finish)
    monkeypatch.setattr(lease_mod, "time", SimpleNamespace(monotonic=clock))
    options = lease_mod._StartupSourceBindingOptions(0)
    if failure == "ordinary":
        _assert_refused(_light_source_lease(pair, original, derived, options))
    else:
        with pytest.raises(_Interrupt) as caught:
            _light_source_lease(pair, original, derived, options)
        assert caught.value is interruption
        frame = caught.value.__traceback__
        while frame.tb_frame.f_code.co_name != "_lease_startup_source_bindings":
            frame = frame.tb_next
        scoped = ("pair", "original_root", "derived_root", "reader", "stage", "result", "end")
        assert all(frame.tb_frame.f_locals[name] is None for name in scoped)
    assert len(finished) == int(phase == "after-result")
