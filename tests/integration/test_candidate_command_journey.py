"""Check an unselected mixed candidate through the installed console."""

import json
from pathlib import Path
import shutil
import subprocess

import pytest

from test_mixed_candidate_check import (
    _retained_bytes,
    app_data,
    candidate_inputs,
    declaration,
    mixed_corpus,
    pdf_stores,
    restore_owned_directories,
)

__all__ = [
    "app_data", "candidate_inputs", "declaration", "mixed_corpus", "pdf_stores",
    "restore_owned_directories",
]


def _serve(*args):
    command = shutil.which("raggedized")
    assert command is not None, "run with the supported installed console on PATH"
    return subprocess.run(
        [command, "serve", *args], capture_output=True, timeout=35, check=False,
    )


def _assert_status(result, code, status):
    wire = json.dumps(
        {"schema": 1, "scope": "candidate_only", "status": status},
        ensure_ascii=True, separators=(",", ":"), sort_keys=True,
    ).encode("ascii") + b"\n"
    assert (result.returncode, result.stdout, result.stderr) == (code, wire, b"")


def _tree_state(roots):
    entries = {}
    for root in roots:
        for path in (root, *root.rglob("*")):
            info = path.lstat()
            entries[path] = (info.st_ino, info.st_mode, info.st_mtime_ns)
    return entries, _retained_bytes(roots)


def test_installed_detached_candidate_checks_exact_mixed_coverage(candidate_inputs, tmp_path):
    fixture = candidate_inputs
    assert not fixture.pointer.exists()
    before = _tree_state((tmp_path, *fixture.roots))
    original_path, approved_pin = fixture.plans["pdf-first"]
    plan = json.loads(Path(original_path).read_bytes())
    for name in ("rerank", "gateway_current", "rerank_current"):
        assert not Path(plan[name]["path"]).exists()

    for name, fits in (
        ("pdf-first", True), ("text-first", True), ("pdf-only", False),
        ("text-only", False), ("native-drift", False),
    ):
        path, digest = fixture.plans[name]
        result = _serve(
            "--generation", "1", "--check-candidate", "--plan-sha256", digest,
            "--snapshot-id", fixture.candidate, "--plan", path,
        )
        _assert_status(
            result, 0 if fits else 2, "candidate_fits" if fits else "candidate_check_failed",
        )
        assert not fixture.pointer.exists()
        assert _tree_state((tmp_path, *fixture.roots)) == before

    wrong_pin = ("0" if approved_pin[0] != "0" else "1") + approved_pin[1:]
    for digest, expected_generation in ((wrong_pin, "1"), (approved_pin, "2")):
        result = _serve(
            "--check-candidate", "--plan", original_path, "--plan-sha256", digest,
            "--snapshot-id", fixture.candidate, "--generation", expected_generation,
        )
        _assert_status(result, 2, "candidate_check_failed")
        assert not fixture.pointer.exists()
        assert _tree_state((tmp_path, *fixture.roots)) == before


@pytest.mark.parametrize("flag", ["--help", "-h"])
def test_installed_standalone_help_has_both_inspections(flag):
    result = _serve(flag)
    assert (result.returncode, result.stderr) == (0, b"")
    assert b"raggedized serve --check-plan --plan PATH --plan-sha256 HEX" in result.stdout
    assert b"--check-candidate" in result.stdout
    assert b"--snapshot-id" in result.stdout and b"--generation" in result.stdout
