"""Fresh inventory checks at the prepared launch's synthetic admission boundaries."""

import importlib.util
import json
from dataclasses import replace
from pathlib import Path

import pytest

from slaif_raggedized_helper import cpu_embedding_backend, embedding_artifacts, embedding_space
from slaif_raggedized_helper import gpu_worker_launch as launch
from slaif_raggedized_helper import gpu_worker_protocol as wire
from test_embedding_artifacts import write_config

_spec = importlib.util.spec_from_file_location(
    "inventory_launch_fixture",
    Path(__file__).resolve().parents[1] / "unit/test_gpu_worker_launch.py"
)
_fixture = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fixture)


@pytest.fixture
def launch_inputs(tmp_path, monkeypatch):
    args, reservation = _fixture._prepared_fixture(tmp_path, monkeypatch)
    try:
        yield args
    finally:
        reservation.close()


def test_each_admission_checks_a_fresh_inventory(launch_inputs, monkeypatch):
    args = launch_inputs
    root = Path(args["artifact_root"])
    expected = embedding_space.admit(
        args["manifest"], root, args["definition"], args["tokenizer"], args["inventory_id"]
    )
    verify = embedding_artifacts.verify_artifacts
    closed_tree = cpu_embedding_backend._closed_tree
    checks = []

    def verify_witness(*args, **kwargs):
        inventory = verify(*args, **kwargs)
        assert not checks or inventory is not checks[-1][0]
        checks.append((inventory, False))
        return inventory

    def tree_witness(path, files):
        inventory, checked = checks[-1]
        assert path == root and files is inventory.files and not checked
        closed_tree(path, files)
        checks[-1] = (inventory, True)

    monkeypatch.setattr(embedding_artifacts, "verify_artifacts", verify_witness)
    monkeypatch.setattr(cpu_embedding_backend, "_closed_tree", tree_witness)
    prepared = launch.prepare(**args)
    try:
        # Preparation includes its initial revalidation before returning.
        assert len(checks) == 2
        prepared.revalidate()
        assert len(checks) == 3
        prepared.launch_arguments()
        assert len(checks) == 4
        assert all(checked and inv.inventory_id == expected.inventory_id for inv, checked in checks)
        assert wire.parse(prepared.startup)["space"] == expected.space_id
    finally:
        prepared.close()


@pytest.mark.parametrize("change", ["same_length_bytes", "unexpected_entry"])
def test_revalidation_refuses_changed_tree(launch_inputs, change):
    args = launch_inputs
    root = Path(args["artifact_root"])
    prepared = launch.prepare(**args)
    try:
        if change == "same_length_bytes":
            path = root / "model.safetensors"
            original = path.read_bytes()
            path.write_bytes(bytes([original[0] ^ 1]) + original[1:])
            assert path.stat().st_size == len(original)
        else:
            (root / "unexpected.txt").write_text("synthetic")
        with pytest.raises(ValueError):
            prepared.revalidate()
        with pytest.raises(launch.LaunchRefused):
            launch.prepare(**args)
    finally:
        prepared.close()


@pytest.mark.parametrize("change", ["inventory", "tokenizer", "definition"])
def test_preparation_refuses_identity_mismatch(launch_inputs, change):
    args = launch_inputs
    if change == "inventory":
        root = Path(args["artifact_root"])
        manifest = json.loads(args["manifest"])
        config = json.loads((root / "config.json").read_bytes())
        write_config(root, manifest, "config", dict(config, test_metadata="synthetic"))
        args["manifest"] = json.dumps(manifest).encode()
        inventory = embedding_artifacts.verify_artifacts(args["manifest"], root)
        assert inventory.inventory_id != args["inventory_id"]
    elif change == "tokenizer":
        args["tokenizer"] = replace(args["tokenizer"], sha256="0" * 64)
    else:
        args["definition"] = args["definition"].model_copy(update={"checkpoint_sha256": "0" * 64})
    with pytest.raises(launch.LaunchRefused):
        launch.prepare(**args)
