"""Private source measurement against disposable originals."""

from hashlib import sha256
import json
import os

import pytest

from slaif_raggedized_helper import private_source_measurement as measurement
from slaif_raggedized_helper.source_admission import AdmissionError, OriginalStore, parse_manifest

_REFUSED = "^source preparation failed$"


def _entry(path="first.txt", **changes):
    return {
        "logical_id": "first", "relative_path": path, "display_uri": "urn:fixture",
        "corpus": "synthetic", "access_labels": ["shared", "engineering"],
        "processing_approved": True, "redistribution_rights": "unknown", "media_type": "text/plain",
    } | changes


def _wire(*entries):
    return json.dumps({"schema_version": 1, "sources": entries}, ensure_ascii=False).encode("utf-8")


def _refused(root, data):
    with pytest.raises(AdmissionError, match=_REFUSED) as caught:
        measurement.prepare_manifest(str(root), data)
    assert caught.value.__cause__ is caught.value.__context__ is None


def test_prepared_manifest_imports_unicode_and_equal_bytes_independently(tmp_path):
    root = tmp_path / "approved"
    root.mkdir()
    contents = "  Pretok črpalke · 流量  ".encode()
    for name in ("črpalka.txt", "流量.txt"):
        (root / name).write_bytes(contents)
    first = _entry("črpalka.txt", title="Črpalka", product=None)
    second = _entry("流量.txt", logical_id="second", display_uri="urn:流量", access_labels=[],
                    redistribution_rights="prohibited", authority="synthetic author")
    data = measurement.prepare_manifest(str(root), _wire(first, second))
    assert type(data) is bytes and not data.endswith(b"\n")
    assert contents not in data and "流量".encode() in data
    measured = {"size": len(contents), "sha256": sha256(contents).hexdigest()}
    assert json.loads(data) == {
        "schema_version": 1,
        "sources": [
            first | {"access_labels": ["engineering", "shared"]} | measured,
            second | measured,
        ],
    }
    manifest = parse_manifest(data + b"\n")
    assert {path.name for path in root.iterdir()} == {"črpalka.txt", "流量.txt"}
    store = OriginalStore(tmp_path / "imported")
    try:
        revisions = tuple(store.admit(root, source) for source in manifest.sources)
    finally:
        store.close()
    assert revisions[0].blob == revisions[1].blob == measured["sha256"]
    assert revisions[0].revision_id != revisions[1].revision_id
    assert revisions[0].source.access_labels == ("engineering", "shared")
    assert revisions[1].source.access_labels == ()


@pytest.mark.parametrize("changes", [
    {"processing_approved": False}, {"processing_approved": 1}, {"access_labels": None},
    {"access_labels": ["same", "same"]}, {"redistribution_rights": "assumed"},
    {"size": None}, {"sha256": "0" * 64}, {"size": 0, "sha256": "0" * 64},
    {"media_type": "text/html"}, {"relative_path": "../outside"}, {"relative_path": "a//b"},
    {"relative_path": "/absolute"}, {"relative_path": "./relative"}, {"relative_path": "a\x00b"},
    {"title": "\ud800"}, {"unexpected": True},
])
def test_bad_later_entry_is_refused_before_any_open(tmp_path, monkeypatch, changes):
    def unexpected_open(*args, **kwargs):
        pytest.fail("the invalid manifest fixture reached a file open")

    data = json.dumps({"schema_version": 1, "sources": [_entry(), _entry() | changes]}).encode()
    monkeypatch.setattr(measurement.os, "open", unexpected_open)
    _refused(tmp_path, data)


@pytest.mark.parametrize("field", ["access_labels", "processing_approved", "redistribution_rights"])
def test_missing_required_metadata_is_refused(tmp_path, monkeypatch, field):
    later = _entry()
    del later[field]

    def unexpected_open(*args, **kwargs):
        pytest.fail("the incomplete manifest fixture reached a file open")

    monkeypatch.setattr(measurement.os, "open", unexpected_open)
    _refused(tmp_path, _wire(_entry(), later))


@pytest.mark.parametrize("data", [
    b'{"schema_version":1,"schema_version":1,"sources":[]}',
    b'{"schema_version":1,"sources":[{"logical_id":"first","logical_id":"second"}]}',
    b'{"schema_version":true,"sources":[]}',
    b'{"schema_version":1,"sources":[NaN]}',
    b'{"schema_version":1,"sources":[]}',
    b'{"schema_version":1,"sources":{} }',
    b" " * (measurement.MAX_MANIFEST + 1),
])
def test_invalid_manifest_shape_is_refused(tmp_path, data):
    _refused(tmp_path, data)


def test_symlink_and_nonregular_sources_are_refused(tmp_path):
    root = tmp_path / "approved"
    root.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "first.txt").write_bytes(b"synthetic")
    (root / "link.txt").symlink_to(outside / "first.txt")
    (root / "nested").symlink_to(outside, target_is_directory=True)
    (root / "directory").mkdir()
    os.mkfifo(root / "pipe")
    for path in ("link.txt", "nested/first.txt", "directory", "pipe"):
        _refused(root, _wire(_entry(path)))
    alias = tmp_path / "alias"
    alias.symlink_to(outside, target_is_directory=True)
    for path in (str(alias), str(alias) + "/", str(alias) + "/."):
        _refused(path, _wire(_entry()))


def test_partial_reads_are_hashed_and_finish_at_captured_size(tmp_path, monkeypatch):
    (tmp_path / "first.txt").write_bytes(b"abcdefg")
    read = os.read
    lengths = []

    def partial(fd, size):
        lengths.append(size)
        return read(fd, min(size, 2))

    monkeypatch.setattr(measurement.os, "read", partial)
    source, = parse_manifest(measurement.prepare_manifest(str(tmp_path), _wire(_entry()))).sources
    assert source.size == 7 and source.sha256 == sha256(b"abcdefg").hexdigest()
    assert lengths == [8, 6, 4, 2, 1]


@pytest.mark.parametrize("change", ["growth", "shrink", "replacement", "directory", "root"])
def test_changes_during_read_are_refused(tmp_path, monkeypatch, change):
    root = tmp_path / "approved"
    nested = root / "nested"
    nested.mkdir(parents=True)
    source = nested / "first.txt"
    source.write_bytes(b"abcdefg")
    read = os.read
    observed = []

    def changing(fd, size):
        observed.append(size)
        if len(observed) == 1:
            if change == "growth":
                source.write_bytes(b"abcdefghijk")
            elif change == "shrink":
                source.write_bytes(b"abc")
            elif change == "replacement":
                source.rename(nested / "old.txt")
                source.write_bytes(b"abcdefg")
            elif change == "directory":
                nested.rename(root / "old")
                nested.mkdir()
                source.write_bytes(b"abcdefg")
            else:
                root.rename(tmp_path / "old")
                nested.mkdir(parents=True)
                source.write_bytes(b"abcdefg")
        return read(fd, size)

    monkeypatch.setattr(measurement.os, "read", changing)
    _refused(root, _wire(_entry("nested/first.txt")))
    assert observed and observed[0] == 8
    if change == "growth":
        assert observed == [8]


def test_original_and_manifest_bounds_include_exact_limits(tmp_path, monkeypatch):
    source = tmp_path / "first.txt"
    source.write_bytes(b"abcd")
    wire = _wire(_entry())
    monkeypatch.setattr(measurement, "MAX_ORIGINAL", 4)
    output = measurement.prepare_manifest(str(tmp_path), wire)
    monkeypatch.setattr(measurement, "MAX_MANIFEST", len(output) + 1)
    assert measurement.prepare_manifest(str(tmp_path), wire) == output
    monkeypatch.setattr(measurement, "MAX_MANIFEST", len(output))
    _refused(tmp_path, wire)
    monkeypatch.setattr(measurement, "MAX_MANIFEST", len(output) + 1)
    source.write_bytes(b"abcde")
    _refused(tmp_path, wire)
    source.write_bytes(b"")
    empty, = parse_manifest(measurement.prepare_manifest(str(tmp_path), wire)).sources
    assert empty.size == 0 and empty.sha256 == sha256(b"").hexdigest()


def test_eventual_ascii_revision_record_must_fit(tmp_path):
    (tmp_path / "first.txt").write_bytes(b"synthetic")
    labels = [str(index) + "🔍" * 250 for index in range(8)]
    _refused(tmp_path, _wire(_entry(access_labels=labels)))


def test_read_interruption_propagates_by_identity_and_closes_descriptors(tmp_path, monkeypatch):
    (tmp_path / "nested").mkdir()
    (tmp_path / "nested" / "first.txt").write_bytes(b"synthetic")
    opened = []
    real_open = os.open
    real_dup = os.dup
    interruption = KeyboardInterrupt("synthetic read interruption")

    def instrument(operation):
        def track(*args, **kwargs):
            fd = operation(*args, **kwargs)
            opened.append(fd)
            return fd
        return track

    def interrupt(*args):
        raise interruption

    monkeypatch.setattr(measurement.os, "open", instrument(real_open))
    monkeypatch.setattr(measurement.os, "dup", instrument(real_dup))
    monkeypatch.setattr(measurement.os, "read", interrupt)
    with pytest.raises(KeyboardInterrupt) as caught:
        measurement.prepare_manifest(str(tmp_path), _wire(_entry("nested/first.txt")))
    assert caught.value is interruption and len(opened) == 4
    for fd in opened:
        with pytest.raises(OSError):
            os.fstat(fd)
