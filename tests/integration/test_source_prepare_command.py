"""Operator CLI journey using disposable approved originals and private metadata."""

from hashlib import sha256
import json
import subprocess
import sys

import pytest

from slaif_raggedized_helper.provenance_records import catalog
from slaif_raggedized_helper.schema import fingerprint
from slaif_raggedized_helper.source_admission import Revision

_DATA = "synthetic original — Živjo 😀\n".encode()
_DIGEST = sha256(_DATA).hexdigest()


def _invoke(*args, module=False):
    route = (
        ["slaif_raggedized_helper.source_cli"]
        if module else ["slaif_raggedized_helper.cli", "source"]
    )
    return subprocess.run(
        [sys.executable, "-B", "-m", *route, *map(str, args)],
        capture_output=True, timeout=15, check=False,
    )


def _entry(name, **changes):
    return dict(
        logical_id=name, relative_path=name + ".txt", display_uri=f"urn:synthetic:{name}",
        corpus="local", access_labels=[], processing_approved=True,
        redistribution_rights="allowed", media_type="text/plain",
    ) | changes


def _write(path, sources):
    path.write_text(json.dumps({"schema_version": 1, "sources": sources}), encoding="utf-8")


def _success(result):
    assert result.returncode == 0, result.stderr
    assert result.stderr == b""
    return json.loads(result.stdout)


def _refused(result, stage, *, completed=()):
    assert result.returncode == 1 and result.stdout == b""
    assert json.loads(result.stderr) == {
        "status": "failed", "stage": stage, "completed_revisions": list(completed),
        "current_document": "unknown" if stage == "import" else None,
    }


def test_prepare_import_inspect_and_rule(tmp_path):
    root, incoming, manifest, store = (tmp_path / name for name in (
        "approved", "incoming.json", "manifest.json", "store",
    ))
    root.mkdir()
    entries = [
        _entry("public", title="Živjo 😀"),
        _entry("restricted", access_labels=["staff", "review"],
               redistribution_rights="prohibited", authority="fixture"),
    ]
    for entry in entries:
        (root / entry["relative_path"]).write_bytes(_DATA)
    _write(incoming, entries)
    before = incoming.read_bytes()

    args = ("prepare", "--root", root, "--input", incoming)
    prepared = _invoke(*args)
    assert _invoke(*args, module=True).stdout == prepared.stdout
    document = _success(prepared)
    assert set(tmp_path.iterdir()) == {root, incoming}
    assert incoming.read_bytes() == before
    for entry in entries:
        assert (root / entry["relative_path"]).read_bytes() == _DATA
    assert set(document) == {"schema_version", "sources"} and document["schema_version"] == 1
    assert prepared.stdout.count(b"\n") == 1 and prepared.stdout.endswith(b"\n")
    assert _DATA.rstrip() not in prepared.stdout
    assert prepared.stdout[:-1] in {
        json.dumps(document, separators=(",", ":"), ensure_ascii=ascii_only).encode()
        for ascii_only in (True, False)
    }
    expected = [
        dict(entry, access_labels=sorted(entry["access_labels"]), size=len(_DATA), sha256=_DIGEST)
        for entry in entries
    ]
    assert len(document["sources"]) == len(expected)
    for measured, wanted in zip(document["sources"], expected, strict=True):
        assert {key: measured[key] for key in wanted} == wanted

    manifest.write_bytes(prepared.stdout)
    import_args = ("import", "--root", root, "--store", store, "--manifest", manifest)
    first, second = _success(_invoke(*import_args))["revisions"]
    assert first != second
    assert [blob.name for blob in (store / "blobs").iterdir()] == [_DIGEST]
    rules = []
    for revision_id, wanted in zip((first, second), expected, strict=True):
        inspected = _success(_invoke("inspect", "--store", store, "--revision", revision_id))
        revision = Revision.model_validate(inspected["revision"])
        assert revision.revision_id == revision_id and revision.blob == _DIGEST
        source = revision.source.model_dump(mode="json")
        assert {key: source[key] for key in wanted} == wanted
        scope, = catalog((revision,))
        rule = _success(_invoke("rule", "--store", store, "--revision", revision_id))
        assert rule == {
            "status": "complete", "document_id": wanted["logical_id"], "revision_id": revision_id,
            "scope_digest": fingerprint({
                "kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json"),
            }).removeprefix("sha256:"),
        }
        rules.append(rule)
    assert rules[0]["scope_digest"] != rules[1]["scope_digest"]

    # A same-size replacement leaves the measured manifest stale.
    (root / entries[1]["relative_path"]).write_bytes(b"x" * len(_DATA))
    _refused(_invoke(*import_args), "import", completed=(first,))


@pytest.mark.parametrize("case", ["missing", "directory", "symlink"])
def test_prepare_refuses_nonregular_input(tmp_path, case):
    path = tmp_path / "synthetic-private-input"
    if case == "directory":
        path.mkdir()
    elif case == "symlink":
        target = tmp_path / "manifest.json"
        _write(target, [_entry("file")])
        path.symlink_to(target)
    _refused(_invoke("prepare", "--root", tmp_path, "--input", path), "prepare")


@pytest.mark.parametrize("case", [
    "unapproved", "missing-labels", "supplied-size", "supplied-digest",
    "invalid-path", "missing-original", "symlink-original", "invalid-json",
])
def test_prepare_refuses_invalid_manifest_or_original(tmp_path, case):
    first, second = _entry("first"), _entry("second")
    (tmp_path / first["relative_path"]).write_bytes(_DATA)
    second_file = tmp_path / second["relative_path"]
    if case == "symlink-original":
        second_file.symlink_to(first["relative_path"])
    elif case != "missing-original":
        second_file.write_bytes(_DATA)

    if case == "unapproved":
        second["processing_approved"] = False
    elif case == "missing-labels":
        del second["access_labels"]
    elif case == "supplied-size":
        second["size"] = len(_DATA)
    elif case == "supplied-digest":
        second["sha256"] = _DIGEST
    elif case == "invalid-path":
        second["relative_path"] = "../synthetic-private-path"

    path = tmp_path / "manifest.json"
    _write(path, [first, second])
    if case == "invalid-json":
        path.write_bytes(b'{"schema_version":1,"sources":[]}\xff')
    _refused(_invoke("prepare", "--root", tmp_path, "--input", path), "prepare")


def test_prepare_help_uses_existing_source_route():
    result = _invoke("prepare", "--help")
    assert result.returncode == 0 and result.stderr == b""
    assert b"--root ROOT" in result.stdout and b"--input INPUT" in result.stdout
