"""Private candidate preflight checks with disposable files and stores."""

from dataclasses import replace
from pathlib import Path
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_online_serving_candidate as candidate
from slaif_raggedized_helper import raw_snapshot_selection as selection
from slaif_raggedized_helper.private_online_serving_owner_inventory import ServingOwnerInventory
from slaif_raggedized_helper.private_online_serving_stores import ExistingStorePair
from test_private_online_serving_annotation_authority import _approved_file, _document
from test_private_online_serving_operator_supply import (  # noqa: F401
    app_data,
    checked_supply,
    declaration,
    dual,
    lease_world,
)
from test_private_online_serving_plan import _wire, _write
from test_private_online_serving_stores import build_existing_pair

_SNAPSHOT = "sha256:" + "a" * 64


def _unexpected(*args, **kwargs):
    pytest.fail("the candidate check reached an unrelated operation")


def _plan(tmp_path, paths, batch_pin):
    path, pin = _approved_file(tmp_path, _wire(_document()))
    absent = {"path": str(tmp_path / "unneeded.json"), "sha256": "1" * 64}
    row = {
        "schema": 1,
        "declaration_path": str(paths[0]),
        "config_path": str(paths[1]),
        "batch": {"path": str(paths[2]), "sha256": batch_pin},
        "annotation": {"path": path, "sha256": pin},
        "rerank": absent,
        "gateway_current": absent,
        "rerank_current": absent,
        "count": 2,
        "budget": 496,
        "output_reserve": 16,
        "deadline_ms": 23_125,
    }
    plan = tmp_path / "plan.json"
    return str(plan), _write(plan, _wire(row)), Path(path)


def _check(plan, pin, pair, snapshot=_SNAPSHOT, generation=1):
    return candidate.check_serving_candidate(
        plan, pin, candidate_snapshot_id=snapshot, expected_generation=generation, pair=pair,
    )


@pytest.mark.parametrize("fits", [True, False], ids=["final-candidate", "inventory-cap"])
def test_checked_candidate_respects_real_inventory_and_detached_loader(
    checked_supply, lease_world, tmp_path, monkeypatch, fits,  # noqa: F811
):
    fixture = checked_supply
    plan, pin, _ = _plan(tmp_path, fixture.paths, fixture.digest)
    pointer = lease_world["root"] / "current.json"
    pointer.unlink()
    monkeypatch.setattr(selection._Operation, "pointer", _unexpected)
    pair = ExistingStorePair(time.monotonic() + 20.0)
    if not fits:
        inventory = candidate.launch.job_inputs.inventory
        monkeypatch.setattr(inventory, "_MAX_BLOCK_CHARS", 1)
        monkeypatch.setattr(ExistingStorePair, "acquire", _unexpected)
    assert _check(plan, pin, pair, snapshot=fixture.snapshot_id) is fits
    if fits:
        assert pair.original._closed and pair.derived._closed
    else:
        assert pair._claimed is False and pair.original is pair.derived is None
    assert not pointer.exists()
    assert not (tmp_path / "unneeded.json").exists()


@pytest.fixture
def scenario(tmp_path, monkeypatch):
    original_root, _, derived_root, _ = build_existing_pair(tmp_path)
    plan, pin, approval = _plan(tmp_path, [tmp_path / name for name in ("decl", "app", "batch")],
                                "2" * 64)
    end = time.monotonic() + 20.0
    pair = ExistingStorePair(end)
    roots = SimpleNamespace(
        originals=original_root, derived=derived_root, snapshots=str(tmp_path / "snapshots"),
    )
    operator_input = SimpleNamespace(expected_snapshot_id=_SNAPSHOT, expected_generation=1)
    inventory = ServingOwnerInventory(_SNAPSHOT, 1, end, (object(),))
    application = SimpleNamespace(
        declaration=operator_input, startup_end=end, roots=roots,
        config=SimpleNamespace(serving_store_roots=roots),
    )
    calls = []
    state = SimpleNamespace(
        plan=plan, pin=pin, approval=approval, pair=pair, end=end, roots=roots,
        inventory=inventory, declaration=operator_input, calls=calls,
        validation="passed", load_hook=lambda: None, release_hook=lambda: None,
    )

    def prepare(*paths, startup_end, **scope):
        calls.append(("prepare", paths, startup_end))
        return candidate.launch.PreparedPrivateServingLaunch(
            SimpleNamespace(prepared=application), state.inventory, **scope,
        )

    def load(originals, derived, root, snapshot_id, **options):
        calls.append(("load", originals, derived, root, snapshot_id, options))
        options["policy_observation"]()
        state.load_hook()
        core = _wire({"validation": {
            "state": state.validation,
            "validator_fingerprint": selection.publication.ENRICHED_VERIFICATION_FINGERPRINT,
        }})
        return SimpleNamespace(core_bytes=core)

    real_release = ExistingStorePair.release

    def release(owner):
        calls.append(("release", owner, owner.original, owner.derived))
        state.release_hook()
        real_release(owner)

    real_authority = candidate.annotation_authority.read_approved_serving_annotation_authority

    def read_authority(path, pin, end):
        calls.append(("authority", end, getattr(pair.original, "_closed", None)))
        return real_authority(path, pin, end)

    monkeypatch.setattr(candidate.launch, "prepare_private_serving_launch", prepare)
    monkeypatch.setattr(selection.reader, "load_enriched_directory", load)
    monkeypatch.setattr(ExistingStorePair, "release", release)
    monkeypatch.setattr(
        candidate.annotation_authority, "read_approved_serving_annotation_authority",
        read_authority,
    )
    monkeypatch.setattr(selection._Operation, "pointer", _unexpected)
    state.check = lambda **kwargs: _check(plan, pin, pair, **kwargs)
    state.release = lambda: real_release(pair)
    return state


def test_candidate_reobserves_authority_after_releasing_exact_pair(scenario):
    assert scenario.check() is True
    initial, preparation, load, observed, released, final = scenario.calls
    assert initial == ("authority", scenario.end, None)
    assert preparation[0] == "prepare" and preparation[2] is scenario.end
    assert load[:5] == ("load", scenario.pair.original, scenario.pair.derived,
                        scenario.roots.snapshots, _SNAPSHOT)
    assert load[5]["owners"] is scenario.inventory.owners
    assert observed == ("authority", scenario.end, False)
    assert released == ("release", scenario.pair, scenario.pair.original, scenario.pair.derived)
    assert final == ("authority", scenario.end, True)
    assert all(call[1] is scenario.end for call in (initial, observed, final))
    assert scenario.pair.original._closed and scenario.pair.derived._closed


@pytest.mark.parametrize("case", [
    "snapshot-type", "snapshot-shape", "generation-type", "generation-range", "plan-pin",
    "authority-pin", "inventory-id", "inventory-generation", "inventory-end",
    "declaration-id", "declaration-generation", "expired", "too-wide",
    "foreign", "claimed", "attached",
])
def test_bad_candidate_input_never_claims_or_releases_pair(scenario, monkeypatch, case):
    pair, plan, pin, snapshot, generation = scenario.pair, scenario.plan, scenario.pin, _SNAPSHOT, 1
    if case == "snapshot-type":
        snapshot = None
    elif case == "snapshot-shape":
        snapshot = "invalid"
    elif case == "generation-type":
        generation = True
    elif case == "generation-range":
        generation = 2**63
    elif case == "plan-pin":
        pin = "f" * 64
    elif case == "authority-pin":
        scenario.approval.write_bytes(b"{}")
    elif case == "inventory-id":
        scenario.inventory = replace(scenario.inventory, snapshot_id="sha256:" + "b" * 64)
    elif case == "inventory-generation":
        scenario.inventory = replace(scenario.inventory, generation=2)
    elif case == "inventory-end":
        scenario.inventory = replace(scenario.inventory, end=scenario.end + 1.0)
    elif case == "declaration-id":
        scenario.declaration.expected_snapshot_id = "sha256:" + "b" * 64
    elif case == "declaration-generation":
        scenario.declaration.expected_generation = 2
    elif case == "expired":
        pair.end = time.monotonic() - 1.0
    elif case == "too-wide":
        pair.end = time.monotonic() + 31.0
    elif case == "foreign":
        pair = object()
    elif case == "claimed":
        pair._claimed = True
    else:
        pair.original = object()
    expected = vars(pair).copy() if type(pair) is ExistingStorePair else None
    monkeypatch.setattr(ExistingStorePair, "acquire", _unexpected)
    assert _check(plan, pin, pair, snapshot, generation) is False
    if expected is not None:
        assert vars(pair) == expected
    assert not any(call[0] in {"load", "release"} for call in scenario.calls)


@pytest.mark.parametrize(
    "case", ["nonfinal", "end", "expired", "handle", "roots", "late-authority"],
)
def test_candidate_withholds_result_after_load_and_settles_owners(scenario, monkeypatch, case):
    if case == "nonfinal":
        scenario.validation = "unproven"
    elif case == "end":
        scenario.load_hook = lambda: setattr(scenario.pair, "end", scenario.end + 1.0)
    elif case == "expired":
        scenario.load_hook = lambda: monkeypatch.setattr(
            time, "monotonic", lambda: scenario.end,
        )
    elif case == "handle":
        scenario.load_hook = lambda: setattr(scenario.pair, "derived", None)
    elif case == "roots":
        scenario.load_hook = lambda: setattr(scenario.roots, "snapshots", "/different")
    else:
        scenario.release_hook = lambda: scenario.approval.write_bytes(b"{}")
    assert scenario.check() is False
    loads = [call for call in scenario.calls if call[0] == "load"]
    releases = [call for call in scenario.calls if call[0] == "release"]
    (_, original, derived, *_), = loads
    assert releases == [("release", scenario.pair, original, derived)]
    assert scenario.pair.original is original and scenario.pair.derived is derived
    assert original._closed and derived._closed
    authority_calls = [call for call in scenario.calls if call[0] == "authority"]
    assert len(authority_calls) == (3 if case == "late-authority" else 2)


@pytest.mark.parametrize("case", ["acquire", "acquire-interrupt", "close", "close-interrupt",
                                  "first-interrupt"])
def test_candidate_faults_keep_pair_and_first_interruption(scenario, monkeypatch, case):
    primary = KeyboardInterrupt("synthetic candidate interruption")
    secondary = SystemExit("synthetic cleanup interruption")

    def fail(fault):
        def run(*_args, **_kwargs):
            raise fault
        return run

    if case.startswith("acquire"):
        fault = primary if case == "acquire-interrupt" else OSError("synthetic acquire failure")
        monkeypatch.setattr(candidate.Store, "_open_existing", fail(fault))
    else:
        if case == "first-interrupt":
            scenario.load_hook = fail(primary)
        cleanup = OSError("synthetic close failure") if case == "close" else secondary
        real_close = candidate.Store.close
        monkeypatch.setattr(candidate.Store, "close", fail(cleanup))

    try:
        if "interrupt" in case:
            with pytest.raises(BaseException) as caught:
                scenario.check()
            assert caught.value is (secondary if case == "close-interrupt" else primary)
        else:
            assert scenario.check() is False

        assert scenario.pair._claimed is True
        assert scenario.pair.original._closed
        if case.startswith("acquire"):
            assert scenario.pair.derived is None
            assert not any(call[0] in {"load", "release"} for call in scenario.calls)
        else:
            assert scenario.pair.derived._closed is False
            releases = [call for call in scenario.calls if call[0] == "release"]
            (_, owner, original, derived), = releases
            assert owner is scenario.pair
            assert owner.original is original and owner.derived is derived
    finally:
        if not case.startswith("acquire"):
            monkeypatch.setattr(candidate.Store, "close", real_close)
        scenario.release()
