"""Bounded named evaluation resource setup evidence; no source, native, model or network.

Fully default-collected and offline.  The valid route drives the genuine
fixed-end policy admission (the real reader, decoder, matcher and
trusted-file supplied reference read) and the real existing-only
OriginalStore and derived Store opens through delegating witnesses that
invoke the real private functions unchanged and record call order,
arguments and results, so neither adapter nor store open is its own
oracle; it proves the policy-before-store phase order under the
identical original end, the genuine nominal admission oracled by the
independent test-side wire derivation, the exact existing-only stores,
the namespace-metadata-only read set with zero mutation, the non-
disclosing owner that accepts no raw supplied value and emits none,
and the explicit close with truthful clean state, the clean repeat
teardown contract and the context-manager release.  The refusal route
is a bounded fixed list: invalid and late ends and the gated nominal
records before any reader or filesystem work, the actual ordinary
policy refusals (the real missing supplied reference, the real
fullscan mismatch and the malformed selection) each producing zero
store work, the real second store open refusal closing the first store
and the first store open refusal leaving zero second work, the late
real phases (after the genuine policy admission, after the real first
store open and after the real second store open) each giving zero
later work and full descriptor closure, the late setup with a close
entry interruption keeping the exact interruption identity over the
ordinary late refusal, releasing the first store really, and leaving
the still-open derived store known-open and reachable through the
owner the caller already holds for a supported eventual known release
through the store's existing close contract, the bounded repeat
setup refusing the claimed single-use owner before it changes the
owner or invokes its teardown with the exact first pair still held
and active, the actual first
interruption identity from the real phase seams with independent
release of every acquired store, and the owned pending teardown: a
real uncertain close
keeps the truthful pending state, the admission release bookkeeping,
the module pending list and the repeat teardown contract with no
descriptor touched twice, including the context-manager first-
interruption priority.  The sentinels are monkeypatched attributes of
the real private modules (auto-restored): no fake modules, no
``sys.modules`` pollution.
"""

import dataclasses
import os
import time
from pathlib import Path

import pytest

import test_private_evaluate_declaration as decl_fixture
import test_private_evaluate_plan as plan_fixture
import test_private_evaluation_preflight as preflight_fixture
import test_private_policy_request as ppr_fixture
from slaif_raggedized_helper import derived_store as derived_store_module
from slaif_raggedized_helper import private_evaluate_credential as credential_adapter
from slaif_raggedized_helper import private_evaluate_declaration as decl
from slaif_raggedized_helper import private_evaluate_plan as loader
from slaif_raggedized_helper import private_evaluate_resources as resources
from slaif_raggedized_helper import private_policy_capture as capture
from slaif_raggedized_helper import private_policy_request as ppr
from slaif_raggedized_helper import raw_snapshot_directory as raw_ds
from slaif_raggedized_helper import source_admission as source_module

_MESSAGE = "private named evaluation resource setup refused"
_PLAN_ID = "evaluation-plan"
_SNAPSHOT_ID = "sha256:" + "3" * 64
_SELECTION = "current-policy.json"

_RETAINED_TYPES = (
    bytes,
    loader.NamedInput,
    loader.PlanConcordance,
    decl.NamedDeclaration,
    capture.PolicyCaptureReader,
    ppr.PolicyRequestAdmission,
    source_module.OriginalStore,
    derived_store_module.Store,
    resources._NamedResourceOwner,
    resources.NamedResourceSetupError,
)

# The real private phase functions, captured once at import before any
# monkeypatching: every witness reinstall delegates to these reals, so
# a reinstalled witness never wraps a previous witness or an armed
# test seam.
_REAL_ADAPTER = credential_adapter._evaluate_credential_file_fixed_end
_REAL_ORIGINAL = source_module.OriginalStore._open_existing
_REAL_DERIVED = derived_store_module.Store._open_existing


def _retained_refs(error):
    # Independent retained-frame assertion: no retained frame of the
    # module may still hold an owned transient input, provisional
    # record or replaced ordinary exception after a failure.  Type
    # observation only; no value is compared or recorded.
    found = []
    tb = error.__traceback__
    while tb is not None:
        frame = tb.tb_frame
        module_path = "src/slaif_raggedized_helper/private_evaluate_resources.py"
        if frame.f_code.co_filename.endswith(module_path):
            for name, value in frame.f_locals.items():
                if type(value) in _RETAINED_TYPES:
                    found.append((frame.f_code.co_name, name))
        tb = tb.tb_next
    return found


def _store_root(root, name, children):
    # One existing-only store layout: the private root with its exact
    # namespace children; metadata only, no content.
    store = os.path.join(root, name)
    paths = [store]
    for child in children:
        component = (child,) if type(child) is str else tuple(child)
        paths.append(os.path.join(store, *component))
    for path in paths:
        os.makedirs(path, 0o700)
    return store


def _build(tmp_path, *, supplied=None, policy_payload=None):
    # One isolated owned fixture: the 0700 root with the leaves, the
    # genuine policy root, the distinct supplied leaf and the two
    # existing-only store layouts.
    root = str(tmp_path / "root")
    os.makedirs(root, 0o700)
    files = os.path.join(root, "files")
    os.makedirs(files, 0o700)
    policy = os.path.join(root, "policy")
    payload = ppr_fixture._payload() if policy_payload is None else policy_payload
    ppr_fixture._make_root(policy, 1, payload)
    supplied_path = os.path.join(files, "supplied.bin")
    supplied_bytes = ppr_fixture.CREDENTIAL if supplied is None else supplied
    ppr_fixture._write_private(supplied_path, supplied_bytes)
    originals = _store_root(root, "originals", ("blobs", "revisions"))
    derived = _store_root(
        root,
        "derived",
        (
            "derived",
            ("derived", "v1"),
            ("derived", "v1", "objects"),
            ("derived", "v1", "manifests"),
        ),
    )
    declaration = os.path.join(files, "declaration.json")
    plan_path = os.path.join(files, "plan.json")
    dataset_path = os.path.join(files, "dataset.json")
    paths = decl_fixture._paths(
        plan=plan_path,
        dataset=dataset_path,
        originals=originals,
        derived=derived,
        policy=policy,
        supplied=supplied_path,
    )
    with open(declaration, "wb") as handle:
        handle.write(decl_fixture._raw(decl_fixture._obj(paths=paths)))
    os.chmod(declaration, 0o400)
    with open(plan_path, "wb") as handle:
        handle.write(plan_fixture._plan_raw())
    os.chmod(plan_path, 0o400)
    with open(dataset_path, "wb") as handle:
        handle.write(b"synthetic-dataset-payload-" * 8)
    os.chmod(dataset_path, 0o400)
    return {
        "root": root,
        "declaration": declaration,
        "policy": policy,
        "supplied": supplied_path,
        "originals": originals,
        "derived": derived,
    }


def _restore_policy(policy, payload):
    # Trusted-writer fixture role: republish the selected record and
    # the payload bytes for the given policy bytes.
    policy_dir = Path(policy)
    for name in policy_dir.iterdir():
        name.unlink()
    ppr_fixture._write_private(
        str(policy_dir / _SELECTION),
        ppr_fixture._render_selection(1, len(payload), ppr_fixture._digest(payload)),
    )
    ppr_fixture._write_private(
        str(policy_dir / (ppr_fixture._digest(payload) + ".bin")), payload
    )


def _install_witnesses(monkeypatch, calls):
    # Delegating witnesses over the real adapter and store opens: they
    # invoke the real private functions unchanged and record the
    # phase label, the exact arguments and the real result, so a
    # witnessed refusal still leaves its call recorded.
    def adapter_witness(reader, reference, *, end):
        calls.append(("policy", reader, reference, end, None))
        result = _REAL_ADAPTER(reader, reference, end=end)
        calls[-1] = (calls[-1][0], calls[-1][1], calls[-1][2], calls[-1][3], result)
        return result

    def original_witness(cls, root, *, end):
        calls.append(("original", root, end, None))
        result = _REAL_ORIGINAL(root, end=end)
        calls[-1] = (calls[-1][0], calls[-1][1], calls[-1][2], result)
        return result

    def derived_witness(cls, root, *, end):
        calls.append(("derived", root, end, None))
        result = _REAL_DERIVED(root, end=end)
        calls[-1] = (calls[-1][0], calls[-1][1], calls[-1][2], result)
        return result

    monkeypatch.setattr(credential_adapter, "_evaluate_credential_file_fixed_end", adapter_witness)
    monkeypatch.setattr(
        source_module.OriginalStore, "_open_existing", classmethod(original_witness)
    )
    monkeypatch.setattr(derived_store_module.Store, "_open_existing", classmethod(derived_witness))


def _install_open_spy(monkeypatch, events):
    real_open = os.open

    def spying_open(name, flags, *args, **kwargs):
        events.append((str(name), flags))
        return real_open(name, flags, *args, **kwargs)

    monkeypatch.setattr(os, "open", spying_open)
    return spying_open


def _fds_under(*roots):
    # The open descriptors whose targets name one of the store roots or
    # a path beneath it; the enumeration's own directory fd targets
    # /proc/self/fd and is not custody work.
    found = []
    for name in os.listdir("/proc/self/fd"):
        try:
            target = os.readlink("/proc/self/fd/" + name)
        except OSError:
            continue
        for root in roots:
            if target == root or target.startswith(root + os.sep):
                found.append((name, target))
    return found


def _fixed_refusal(attempt):
    with pytest.raises(resources.NamedResourceSetupError) as excinfo:
        attempt()
    exc = excinfo.value
    assert str(exc) == _MESSAGE
    assert exc.args == (_MESSAGE,)
    assert exc.__cause__ is None and exc.__context__ is None
    return exc


def test_valid_named_resource_setup_proves_real_policy_and_existing_stores(tmp_path, monkeypatch):
    # The bounded forbidden execution seams normalize any touch of the
    # later scope (pin, source, encoder, cohort, publication) to an
    # escaping sentinel, so a successful setup proves the boundary.
    preflight_fixture.no_execution_boundaries(monkeypatch)

    fixture = _build(tmp_path)
    calls = []
    _install_witnesses(monkeypatch, calls)
    open_events = []
    _install_open_spy(monkeypatch, open_events)
    mkdirs = []
    fsyncs = []
    real_mkdir = os.mkdir
    real_fsync = os.fsync

    def count_mkdir(*args, **kwargs):
        mkdirs.append(1)
        return real_mkdir(*args, **kwargs)

    def count_fsync(fd):
        fsyncs.append(fd)
        return real_fsync(fd)

    monkeypatch.setattr(os, "mkdir", count_mkdir)
    monkeypatch.setattr(os, "fsync", count_fsync)

    end = time.monotonic() + 10.0
    named_input = loader.load(fixture["declaration"], _PLAN_ID, _SNAPSHOT_ID, end)
    open_events.clear()
    held = resources.new_owner(end)
    owner = resources.setup(held, named_input, named_input.concordance)
    # The same owner is returned on success: the caller already holds
    # the exact owner through the operation.
    assert owner is held

    # The phase order: the exact genuine policy admission precedes
    # opening either store, and every phase runs under the identical
    # original end.
    assert [item[0] for item in calls] == ["policy", "original", "derived"]
    assert calls[0][3] is end and calls[1][2] is end and calls[2][2] is end
    # The genuine reader over the trusted policy root and the distinct
    # supplied reference; the real store opens over the declared roots.
    assert type(calls[0][1]) is capture.PolicyCaptureReader
    assert calls[0][1]._root == fixture["policy"]
    assert calls[0][2] == fixture["supplied"]
    assert calls[1][1] == fixture["originals"]
    assert calls[2][1] == fixture["derived"]

    # The genuine nominal policy admission, oracled by the independent
    # test-side wire derivation.
    expected_policy = ppr_fixture._expected_policy()
    payload = ppr_fixture._payload()
    admission = owner._admission
    assert type(admission) is ppr.PolicyRequestAdmission
    assert admission is calls[0][4]
    assert admission.principal_id == ppr_fixture.PRINCIPAL_ID
    assert admission.policy_id == expected_policy.policy_id
    assert admission.authorization_status == "SUPPLIED_POLICY_MATCH_ONLY"
    assert admission.operations == ppr_fixture.OPERATIONS
    assert admission.grants.corpora == ppr_fixture.CORPORA
    assert admission.grants.labels == ppr_fixture.LABELS
    assert admission.selection.generation == 1
    assert admission.selection.wire_bytes == len(payload)
    assert admission.selection.wire_sha256 == ppr_fixture._digest(payload)
    assert admission.selection.selection_bytes == ppr_fixture._render_selection(
        1, len(payload), ppr_fixture._digest(payload)
    )
    assert admission.policy.policy_id == expected_policy.policy_id
    assert admission._end is end
    assert admission._owner_pid == os.getpid()

    # The exact existing-only stores, unmutated by setup.
    assert type(owner._original) is source_module.OriginalStore
    assert owner._original is calls[1][3]
    assert owner._original._existing is True
    assert owner._original._pid == os.getpid()
    assert owner._original._closed is False and owner._original._pending is False
    assert type(owner._derived) is derived_store_module.Store
    assert owner._derived is calls[2][3]
    assert owner._derived._existing is True
    assert owner._derived._pid == os.getpid()
    assert owner._derived._closed is False and owner._derived._pending is False
    assert owner._end is end

    # The setup reads only the existing policy inputs and store
    # namespace metadata through the approved helpers: zero mutation,
    # and the exact file-open set is the policy selection, the policy
    # payload and the distinct supplied leaf.
    assert mkdirs == [] and fsyncs == []
    file_names = {name for name, flags in open_events if not flags & os.O_DIRECTORY}
    assert file_names == {_SELECTION, ppr_fixture._digest(payload) + ".bin", "supplied.bin"}

    # The narrow private owner accepts no raw supplied value from its
    # caller and emits none.
    assert repr(owner) == "NamedResourceOwner(<redacted>)"
    for value in (ppr_fixture.CREDENTIAL, fixture["policy"], fixture["supplied"], _PLAN_ID):
        rendered = value.decode("ascii") if type(value) is bytes else value
        assert rendered not in repr(owner)
    for field in dataclasses.fields(admission):
        field_value = getattr(admission, field.name)
        assert not (
            type(field_value) is bytes and ppr_fixture.CREDENTIAL in field_value
        )
    for value in (owner._admission, owner._original, owner._derived, owner._end):
        assert type(value) is not bytes
    assert owner._original_state is None and owner._derived_state is None
    # The setup operation claimed the owner before initial
    # acquisition: it is single-use from successful setup onward.
    assert owner._closed is True

    # The whole operation finished strictly under the one shared
    # original cutoff.
    assert time.monotonic() < end

    # The explicit close releases both stores through their existing
    # ownership contracts and releases the admission on the clean pass.
    owner.close()
    assert owner._original_state == "clean" and owner._derived_state == "clean"
    assert owner._closed is True
    assert owner._admission is None
    assert owner._original._closed is True and owner._original._pending is False
    assert owner._original._owner.fds == set() and owner._original._owner.unknown == set()
    assert owner._derived._closed is True and owner._derived._pending is False
    assert owner._derived._owner.fds == set() and owner._derived._owner.unknown == set()
    assert _fds_under(fixture["originals"], fixture["derived"]) == []
    # A repeat teardown honors the clean repeat contract: no descriptor
    # is touched twice and no failure is reported.
    owner.close()
    assert owner._original_state == "clean" and owner._derived_state == "clean"
    assert owner._admission is None

    # The context-manager contract over a second genuine setup.
    second_held = resources.new_owner(time.monotonic() + 10.0)
    with resources.setup(second_held, named_input, named_input.concordance) as managed:
        assert managed is second_held
    assert managed._original_state == "clean" and managed._derived_state == "clean"
    assert managed._admission is None
    assert _fds_under(fixture["originals"], fixture["derived"]) == []


def test_bounded_refusal_proves_zero_later_work_and_identity(tmp_path, monkeypatch):
    preflight_fixture.no_execution_boundaries(monkeypatch)

    fixture = _build(tmp_path)
    calls = []
    _install_witnesses(monkeypatch, calls)
    open_events = []
    open_spy = _install_open_spy(monkeypatch, open_events)

    end = time.monotonic() + 10.0
    named_input = loader.load(fixture["declaration"], _PLAN_ID, _SNAPSHOT_ID, end)
    concordance = named_input.concordance
    payload = ppr_fixture._payload()

    def attempt(**overrides):
        args = {
            "owner": resources.new_owner(time.monotonic() + 10.0),
            "named_input": named_input,
            "concordance": concordance,
        }
        args.update(overrides)
        return resources.setup(**args)

    def no_store_work():
        assert [item[0] for item in calls] == ["policy"] or calls == []
        assert _fds_under(fixture["originals"], fixture["derived"]) == []

    # --- the actual nominal records and the original end are gated
    # before setup: invalid ends and wrong record bindings leave zero
    # reader and filesystem work.
    # The finite-float window-invalid ends are admitted by the empty
    # owner and gated at setup entry, before any reader or filesystem
    # work.
    for bad_end in (
        10.0,
        time.monotonic() - 1.0,
        time.monotonic() + 30.5,
        time.monotonic() + 0.0001,
    ):
        calls.clear()
        open_events.clear()
        held = resources.new_owner(bad_end)
        exc = _fixed_refusal(lambda: resources.setup(held, named_input, concordance))
        assert calls == [] and open_events == []
        assert _retained_refs(exc) == []
    # The non-finite and non-float ends are gated when the caller
    # creates the empty owner.
    for bad_end in (1, float("inf"), float("nan")):
        calls.clear()
        open_events.clear()
        exc = _fixed_refusal(lambda: resources.new_owner(bad_end))
        assert calls == [] and open_events == []
        assert _retained_refs(exc) == []
    calls.clear()
    open_events.clear()
    exc = _fixed_refusal(lambda: attempt(named_input=concordance))
    assert calls == [] and open_events == []
    assert _retained_refs(exc) == []
    fake_concordance = dataclasses.replace(concordance, plan_wire=b"\x00")
    calls.clear()
    open_events.clear()
    exc = _fixed_refusal(lambda: attempt(concordance=fake_concordance))
    assert calls == [] and open_events == []
    assert _retained_refs(exc) == []

    # --- the actual ordinary policy refusal produces zero store work.
    # (1) the real missing supplied reference.
    os.unlink(fixture["supplied"])
    calls.clear()
    open_events.clear()
    exc = _fixed_refusal(attempt)
    no_store_work()
    assert _retained_refs(exc) == []
    ppr_fixture._write_private(fixture["supplied"], ppr_fixture.CREDENTIAL)

    # (2) the real fullscan supplied-policy mismatch under an
    # independent verifier.
    _restore_policy(fixture["policy"], ppr_fixture._payload(verifier=b"\x00" * 32))
    calls.clear()
    open_events.clear()
    exc = _fixed_refusal(attempt)
    no_store_work()
    assert _retained_refs(exc) == []

    # (3) the malformed selection record.
    ppr_fixture._restore_selection(fixture["policy"], b"garbage-selection")
    calls.clear()
    open_events.clear()
    exc = _fixed_refusal(attempt)
    no_store_work()
    assert _retained_refs(exc) == []
    _restore_policy(fixture["policy"], payload)

    # --- the real second store open refusal closes the first store.
    derived_v1 = os.path.join(fixture["derived"], "derived", "v1")
    for child in ("objects", "manifests"):
        os.rmdir(os.path.join(derived_v1, child))
    os.rmdir(derived_v1)
    os.rmdir(os.path.join(fixture["derived"], "derived"))
    calls.clear()
    open_events.clear()
    exc = _fixed_refusal(attempt)
    assert [item[0] for item in calls] == ["policy", "original", "derived"]
    # The derived open was attempted and genuinely refused (no result),
    # while the first store had really been acquired.
    assert calls[-1][3] is None
    assert type(calls[1][3]) is source_module.OriginalStore
    assert _fds_under(fixture["originals"], fixture["derived"]) == []
    assert _retained_refs(exc) == []
    for path in (
        os.path.join(fixture["derived"], "derived"),
        derived_v1,
        os.path.join(derived_v1, "objects"),
        os.path.join(derived_v1, "manifests"),
    ):
        os.makedirs(path, 0o700)

    # --- the real first store open refusal leaves zero second work.
    os.chmod(fixture["originals"], 0o755)
    calls.clear()
    open_events.clear()
    exc = _fixed_refusal(attempt)
    assert [item[0] for item in calls] == ["policy", "original"]
    # The original open was attempted and genuinely refused (no result),
    # and the derived store was never reached.
    assert calls[-1][3] is None
    assert _fds_under(fixture["originals"], fixture["derived"]) == []
    assert _retained_refs(exc) == []
    os.chmod(fixture["originals"], 0o700)

    # --- a late real phase gives zero later work: the controlled clock
    # arms the genuine phase return so the identical original end now
    # observes actual late work before the next work.
    real_monotonic = time.monotonic

    class _Clock:
        advance = 0.0

        def monotonic(self):
            return real_monotonic() + self.advance

    clock = _Clock()
    monkeypatch.setattr(time, "monotonic", clock.monotonic)

    def arming_adapter():
        current = credential_adapter._evaluate_credential_file_fixed_end

        def armed(reader, reference, *, end):
            result = current(reader, reference, end=end)
            clock.advance = 11.0
            return result

        return armed

    def arming_store(cls_name):
        current = getattr(
            source_module.OriginalStore if cls_name == "original" else derived_store_module.Store,
            "_open_existing",
        )

        def armed(cls, root, *, end):
            result = current(root, end=end)
            clock.advance = 11.0
            return result

        return classmethod(armed)

    # late after the actual policy phase: zero store opens
    clock.advance = 0.0
    calls.clear()
    open_events.clear()
    monkeypatch.setattr(
        credential_adapter, "_evaluate_credential_file_fixed_end", arming_adapter()
    )
    exc = _fixed_refusal(attempt)
    assert [item[0] for item in calls] == ["policy"]
    no_store_work()
    assert _retained_refs(exc) == []
    _install_witnesses(monkeypatch, calls)

    # late after the real first store open: zero second work, the first
    # store really closed
    clock.advance = 0.0
    calls.clear()
    open_events.clear()
    monkeypatch.setattr(source_module.OriginalStore, "_open_existing", arming_store("original"))
    exc = _fixed_refusal(attempt)
    assert [item[0] for item in calls] == ["policy", "original"]
    assert _fds_under(fixture["originals"], fixture["derived"]) == []
    assert _retained_refs(exc) == []
    _install_witnesses(monkeypatch, calls)

    # late after the real second store open, before the usable owner:
    # both stores really closed
    clock.advance = 0.0
    calls.clear()
    open_events.clear()
    monkeypatch.setattr(derived_store_module.Store, "_open_existing", arming_store("derived"))
    exc = _fixed_refusal(attempt)
    assert [item[0] for item in calls] == ["policy", "original", "derived"]
    assert _fds_under(fixture["originals"], fixture["derived"]) == []
    assert _retained_refs(exc) == []
    _install_witnesses(monkeypatch, calls)

    # late after the real second store open, with the close entry
    # interrupted: the exact interruption identity propagates over
    # the ordinary late refusal, the first store is really released,
    # and the still-open derived store is released through the owner
    # the caller already holds: a supported eventual known release
    # through the existing store contracts.
    clock.advance = 0.0
    calls.clear()
    open_events.clear()
    close_fault = type("CloseEntryInterruption", (BaseException,), {})()

    def close_entry_fault(_self):
        raise close_fault

    real_store_close = derived_store_module.Store.close
    monkeypatch.setattr(derived_store_module.Store, "close", close_entry_fault)
    monkeypatch.setattr(derived_store_module.Store, "_open_existing", arming_store("derived"))
    held = resources.new_owner(time.monotonic() + 10.0)
    with pytest.raises(BaseException) as excinfo:
        resources.setup(held, named_input, concordance)
    assert excinfo.value is close_fault
    assert [item[0] for item in calls] == ["policy", "original", "derived"]
    # Both genuine owners were acquired; the first store is really
    # released, the derived store is still known-open, and the caller
    # already holds the exact owner through the failure.
    assert held._original is not None and held._original._closed is True
    assert not held._original._owner.fds
    assert held._derived is not None and held._derived._closed is False
    assert held._derived._owner.fds
    assert _fds_under(fixture["originals"]) == []
    assert _fds_under(fixture["derived"])
    # The still-open derived store is released through the owner the
    # caller already holds: a supported eventual known release
    # through the existing store contracts.
    held_derived = held._derived
    monkeypatch.setattr(derived_store_module.Store, "close", real_store_close)
    held.close()
    assert held_derived._closed is True and held_derived._pending is False
    assert held._derived_state == "clean" and held._original_state == "clean"
    assert held._admission is None
    assert not held_derived._owner.fds
    assert _fds_under(fixture["originals"], fixture["derived"]) == []
    assert _retained_refs(close_fault) == []
    _install_witnesses(monkeypatch, calls)
    monkeypatch.setattr(time, "monotonic", real_monotonic)

    # --- bounded repeat setup: the claimed owner is single-use, and
    # a second setup is refused before it changes the owner or
    # invokes its teardown.
    calls.clear()
    open_events.clear()
    repeat_held = resources.new_owner(time.monotonic() + 10.0)
    repeat_owner = resources.setup(repeat_held, named_input, concordance)
    assert repeat_owner is repeat_held
    assert [item[0] for item in calls] == ["policy", "original", "derived"]
    first_original = repeat_owner._original
    first_derived = repeat_owner._derived
    assert first_original._closed is False and first_original._owner.fds
    assert first_derived._closed is False and first_derived._owner.fds
    calls.clear()
    open_events.clear()
    exc = _fixed_refusal(lambda: resources.setup(repeat_held, named_input, concordance))
    # Exactly two genuine initial opens: the second setup refused
    # before it changed the owner or invoked its teardown, and the
    # exact first pair is still held and active.
    assert calls == [] and open_events == []
    assert repeat_owner._original is first_original
    assert first_original._closed is False and first_original._owner.fds
    assert repeat_owner._derived is first_derived
    assert first_derived._closed is False and first_derived._owner.fds
    assert _retained_refs(exc) == []
    # One supported eventual close of the held pair.
    repeat_owner.close()
    assert first_original._closed is True and not first_original._owner.fds
    assert first_derived._closed is True and not first_derived._owner.fds
    assert repeat_owner._admission is None
    assert _fds_under(fixture["originals"], fixture["derived"]) == []

    # --- owned interruption: the actual first interruption identity
    # keeps its identity, with independent release of every acquired
    # store and zero later work.
    sentinel = type("Interruption", (BaseException,), {})()

    # (1) at the first phase seam, before any store work.
    def interrupt_root(name, flags, *args, **kwargs):
        if name == "/":
            raise sentinel
        return open_spy(name, flags, *args, **kwargs)

    monkeypatch.setattr(os, "open", interrupt_root)
    calls.clear()
    open_events.clear()
    with pytest.raises(BaseException) as excinfo:
        attempt()
    assert excinfo.value is sentinel
    # The interruption struck inside the real policy phase: the
    # genuine reader was constructed and the real adapter entered,
    # so the policy attempt is recorded with no result and no
    # store was ever opened.
    assert [item[0] for item in calls] == ["policy"]
    assert calls[0][4] is None
    assert _fds_under(fixture["originals"], fixture["derived"]) == []
    assert _retained_refs(sentinel) == []
    monkeypatch.setattr(os, "open", open_spy)

    # (2) during the real second store open, after the first store is
    # acquired: the identity propagates and both stores are released.
    def interrupt_manifests(name, flags, *args, **kwargs):
        if name == "manifests" and flags & os.O_DIRECTORY:
            raise sentinel
        return open_spy(name, flags, *args, **kwargs)

    monkeypatch.setattr(os, "open", interrupt_manifests)
    calls.clear()
    open_events.clear()
    with pytest.raises(BaseException) as excinfo:
        attempt()
    assert excinfo.value is sentinel
    assert [item[0] for item in calls] == ["policy", "original", "derived"]
    assert _fds_under(fixture["originals"], fixture["derived"]) == []
    assert _retained_refs(sentinel) == []
    monkeypatch.setattr(os, "open", open_spy)

    # --- the owned pending teardown preserves the agreed semantics.
    # A real uncertain close: the first descriptor close of the derived
    # store truly closes and then faults, so the store's own contract
    # reports pending.
    flaky = {"armed": False, "owner": None}
    real_owner_close = raw_ds._Owner.close

    def flaky_close(self, fd):
        if flaky["armed"] and self is flaky["owner"]:
            flaky["armed"] = False
            self.fds.remove(fd)
            self.unknown.add(fd)
            os.close(fd)
            if self not in raw_ds._pending:
                raw_ds._pending.append(self)
            raise OSError("injected close fault")
        return real_owner_close(self, fd)

    def arm_flaky_derived(owner):
        flaky["armed"] = True
        flaky["owner"] = owner._derived._owner
        monkeypatch.setattr(raw_ds._Owner, "close", flaky_close)

    closes = []
    real_os_close = os.close

    def counting_close(fd, *args, **kwargs):
        closes.append(fd)
        return real_os_close(fd, *args, **kwargs)

    monkeypatch.setattr(os, "close", counting_close)

    # (1) the first teardown: independent attempts, truthful pending
    # state, the earliest ordinary close failure by identity and the
    # retained release bookkeeping.
    calls.clear()
    owner = resources.setup(
        resources.new_owner(time.monotonic() + 10.0), named_input, concordance
    )
    assert owner._derived is calls[-1][3] and owner._original is calls[-2][3]
    arm_flaky_derived(owner)
    closes.clear()
    derived_fds = set(owner._derived._owner.fds)
    original_fds = set(owner._original._owner.fds)
    held_fds = derived_fds | original_fds
    # Both stores hold their distinct descriptor sets.
    assert derived_fds and original_fds and not (derived_fds & original_fds)
    pending_error = None
    try:
        owner.close()
    except Exception as error:
        pending_error = error
    assert type(pending_error) is derived_store_module.StoreError
    assert str(pending_error) == "store close pending"
    assert owner._derived_state == "pending"
    assert owner._original_state == "clean"
    assert owner._closed is True
    assert owner._admission is not None
    assert owner._derived._pending is True and owner._derived._closed is True
    assert owner._original._closed is True and owner._original._pending is False
    assert owner._derived._owner in raw_ds._pending
    assert _fds_under(fixture["originals"], fixture["derived"]) == []
    # Every acquired descriptor is closed exactly once across the two
    # independent attempts: the flaky first derived descriptor and the
    # remaining derived descriptors, and every original descriptor.
    assert sorted(closes) == sorted(held_fds)

    # (2) the repeat teardown re-enters each store's existing repeat
    # contract: the pending repeat re-reports pending by a fresh
    # identity and no descriptor is touched twice.
    closes.clear()
    with pytest.raises(derived_store_module.StoreError) as excinfo:
        owner.close()
    assert str(excinfo.value) == "store close pending"
    assert excinfo.value is not pending_error
    assert owner._derived_state == "pending" and owner._original_state == "clean"
    assert owner._admission is not None
    assert closes == []

    # (3) the context manager under an ordinary body fault: the body
    # keeps its identity over the ordinary close fault.
    calls.clear()
    with pytest.raises(ValueError) as excinfo:
        with resources.setup(
            resources.new_owner(time.monotonic() + 10.0), named_input, concordance
        ) as managed:
            arm_flaky_derived(managed)
            raise ValueError("body fault")
    assert str(excinfo.value) == "body fault"
    assert managed._derived_state == "pending" and managed._original_state == "clean"
    assert _fds_under(fixture["originals"], fixture["derived"]) == []

    # (4) a non-ordinary close fault during the first teardown keeps
    # its identity over the ordinary setup-free refusal boundary.
    calls.clear()
    interrupt = type("CloseInterruption", (BaseException,), {})()
    flaky_close_inner = flaky_close

    def interrupting_close(self, fd):
        if flaky["armed"] and self is flaky["owner"]:
            flaky["armed"] = False
            self.fds.remove(fd)
            self.unknown.add(fd)
            os.close(fd)
            raise interrupt
        return flaky_close_inner(self, fd)

    owner2 = resources.setup(
        resources.new_owner(time.monotonic() + 10.0), named_input, concordance
    )
    flaky["armed"] = True
    flaky["owner"] = owner2._derived._owner
    monkeypatch.setattr(raw_ds._Owner, "close", interrupting_close)
    with pytest.raises(BaseException) as excinfo:
        owner2.close()
    assert excinfo.value is interrupt
    assert owner2._derived_state == "pending" and owner2._original_state == "clean"
    assert _fds_under(fixture["originals"], fixture["derived"]) == []

    monkeypatch.setattr(raw_ds._Owner, "close", real_owner_close)
    monkeypatch.setattr(os, "close", real_os_close)
    for owner_ in (owner, owner2, managed):
        if owner_._derived._owner in raw_ds._pending:
            raw_ds._pending.remove(owner_._derived._owner)
