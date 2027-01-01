"""Checked synthetic launch plans and the existing owners of their references."""

from dataclasses import FrozenInstanceError, asdict
from hashlib import sha256
import json
import time
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_evaluate_input_file as checked_file
from slaif_raggedized_helper import private_online_serving_plan as serving_plan
from slaif_raggedized_helper import private_online_serving_rerank_current_file as rerank_current

from test_private_evaluate_input_file import _assert_serving_release, _observe_serving_read

_CAP = 64 * 1024
_REFERENCES = ("batch", "annotation", "rerank", "gateway_current", "rerank_current")


@pytest.fixture
def plan_input(tmp_path):
    parent = tmp_path / "approved-plan"
    parent.mkdir(mode=0o700)
    row = {
        "schema": 1,
        "declaration_path": str(parent / 'declaration-{["β"]}.json'),
        "config_path": str(parent / "app.toml"),
        "count": 60,
        "budget": 32_767,
        "output_reserve": 1,
        "deadline_ms": 30_000,
    }
    for index, name in enumerate(_REFERENCES):
        row[name] = {"path": str(parent / f"{name}.json"), "sha256": str(index) * 64}
    return parent / "launch.json", row


def _wire(row):
    return json.dumps(row, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _write(path, raw, mode=0o600):
    path.write_bytes(raw)
    path.chmod(mode)
    return sha256(raw).hexdigest()


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded fixture reached an unrelated or later stage")


@pytest.mark.parametrize("size", ["ordinary", "exact-cap"])
def test_checked_plan_returns_complete_private_record(plan_input, monkeypatch, size):
    path, row = plan_input
    raw = _wire(row)
    if size == "exact-cap":
        raw = raw.ljust(_CAP, b" ")
    digest = _write(path, raw, mode=0o400 if size == "exact-cap" else 0o600)
    end = time.monotonic() + 10.0
    decode = serving_plan._decode

    with monkeypatch.context() as track:
        observed = _observe_serving_read(track)

        def after_cleanup(data):
            _assert_serving_release(observed, end, leaf_opens=1)
            assert data == raw
            return decode(data)

        track.setattr(serving_plan, "_decode", after_cleanup)
        result = serving_plan.read_approved_serving_plan(str(path), digest, end)

    assert type(result) is serving_plan.ApprovedServingPlan
    assert asdict(result) == row
    assert observed.reads == [(len(raw), len(raw)), (1, 0)]
    assert repr(result) == "ApprovedServingPlan(<redacted>)"
    assert repr(result.batch) == "ServingPlanReference(<redacted>)"
    with pytest.raises(FrozenInstanceError):
        result.count = 1
    with pytest.raises(FrozenInstanceError):
        result.batch.path = "/synthetic/replacement"


def test_existing_reference_reader_refuses_changed_bytes(plan_input, monkeypatch):
    path, row = plan_input
    reference_path = path.with_name("rerank_current.json")
    reference_bytes = b'{"schema":1,"worker":null,"gate_evidence":{}}'
    pin = _write(reference_path, reference_bytes)
    row["rerank_current"]["sha256"] = pin
    digest = _write(path, _wire(row))
    end = time.monotonic() + 10.0

    with monkeypatch.context() as track:
        observed = _observe_serving_read(track)
        result = serving_plan.read_approved_serving_plan(str(path), digest, end)
        _assert_serving_release(observed, end, leaf_opens=1)

    reference = result.rerank_current
    assert reference.path == str(reference_path) and reference.sha256 == pin
    read_current = rerank_current.read_approved_serving_rerank_current
    evidence = read_current(reference.path, reference.sha256, end)
    assert type(evidence) is rerank_current.ServingRerankCurrentEvidence
    assert evidence.worker is None and not evidence.gate_evidence

    changed_pin = _write(reference_path, reference_bytes + b"\n")
    assert serving_plan.read_approved_serving_plan(str(path), digest, end) == result
    assert read_current(reference.path, reference.sha256, end) is None
    changed = read_current(reference.path, changed_pin, end)
    assert type(changed) is type(evidence)
    assert changed.worker is None and not changed.gate_evidence


@pytest.mark.parametrize("case", ["missing", "empty", "over-cap", "mode", "linked", "digest"])
def test_checked_leaf_refuses_before_decoding(plan_input, monkeypatch, case):
    path, row = plan_input
    raw = _wire(row)
    digest = sha256(raw).hexdigest()
    if case == "linked":
        target = path.with_name("target.json")
        _write(target, raw)
        path.symlink_to(target)
    elif case != "missing":
        content = {"empty": b"", "over-cap": raw.ljust(_CAP + 1, b" ")}.get(case, raw)
        digest = _write(path, content, mode=0o644 if case == "mode" else 0o600)
    if case == "digest":
        digest = sha256(raw + b" ").hexdigest()

    with monkeypatch.context() as track:
        observed = _observe_serving_read(track)
        track.setattr(serving_plan, "_decode", _unexpected)
        end = time.monotonic() + 10.0
        assert serving_plan.read_approved_serving_plan(str(path), digest, end) is None
        _assert_serving_release(observed, end, leaf_opens=int(case == "digest"))


@pytest.mark.parametrize("pin", [None, b"a" * 64, "A" * 64, "sha256:" + "a" * 64,
                                 "a" * 63, "a" * 64 + "\n", "g" * 64])
def test_bad_plan_pin_refuses_before_filesystem(plan_input, monkeypatch, pin):
    path, row = plan_input
    _write(path, _wire(row))
    monkeypatch.setattr(checked_file, "_read_checked", _unexpected)
    assert serving_plan.read_approved_serving_plan(str(path), pin, time.monotonic() + 10.0) is None


@pytest.mark.parametrize("case", ["path", "spent", "too-far", "wrong-type", "nonfinite"])
def test_unusable_checked_admission_has_no_opens(plan_input, monkeypatch, case):
    path, row = plan_input
    digest = _write(path, _wire(row))
    now = time.monotonic()
    path_value = "relative.json" if case == "path" else str(path)
    end = {"spent": now - 1.0, "too-far": now + 31.0, "wrong-type": int(now) + 10,
           "nonfinite": float("nan")}.get(case, now + 10.0)

    with monkeypatch.context() as track:
        observed = _observe_serving_read(track)
        assert serving_plan.read_approved_serving_plan(path_value, digest, end) is None
        assert not observed.opens
        _assert_serving_release(observed, end, leaf_opens=0)


@pytest.mark.parametrize("value", [
    "relative", "/", "/x//y", "/x/./y", "/x/../y", "/x/", "/x/\x00y", "/x/\u0085y",
    "/" + "β" * 128, "/x" * 65, "/" + "/".join(["a" * 100] * 41), 7,
])
def test_bad_serving_path_refuses_in_both_roles(plan_input, value):
    path, row = plan_input
    end = time.monotonic() + 10.0
    for target, key in [(row, "config_path"), (row["batch"], "path")]:
        original = target[key]
        target[key] = value
        digest = _write(path, _wire(row))
        assert serving_plan.read_approved_serving_plan(str(path), digest, end) is None
        target[key] = original


@pytest.mark.parametrize("field,value", [
    ("schema", True), ("schema", 2), ("schema", "1"), ("schema", 1.0),
    ("count", False), ("count", 0), ("count", 61), ("count", 10**120),
    ("budget", 0), ("budget", -1), ("budget", 32_768), ("budget", 32_769),
    ("output_reserve", True), ("output_reserve", 0), ("output_reserve", 2),
    ("deadline_ms", 0), ("deadline_ms", 30_001), ("deadline_ms", 1.0),
    ("deadline_ms", float("nan")), ("deadline_ms", float("inf")),
])
def test_exact_integer_and_combined_limits(plan_input, field, value):
    path, row = plan_input
    row[field] = value
    digest = _write(path, _wire(row))
    assert serving_plan.read_approved_serving_plan(
        str(path), digest, time.monotonic() + 10.0,
    ) is None


def test_positive_minima_are_admitted(plan_input):
    path, row = plan_input
    row.update(count=1, budget=1, output_reserve=1, deadline_ms=1)
    digest = _write(path, _wire(row))
    result = serving_plan.read_approved_serving_plan(str(path), digest, time.monotonic() + 10.0)
    assert asdict(result) == row


@pytest.mark.parametrize("case", [
    "array", "missing", "extra", "reference-list", "incomplete-reference",
    "extra-reference-member", "embedded-reference", "uppercase-pin", "prefixed-pin", "pin-type",
    "duplicate-top", "duplicate-reference", "deep", "surrogate", "invalid-utf8", "trailing-record",
])
def test_closed_wire_has_only_content_free_absence(plan_input, caplog, capsys, case):
    path, row = plan_input
    if case == "missing":
        del row["annotation"]
    elif case == "extra":
        row["synthetic-extra"] = "synthetic non-authoritative marker"
    elif case == "reference-list":
        row["rerank"] = [row["rerank"]]
    elif case == "incomplete-reference":
        del row["batch"]["sha256"]
    elif case == "extra-reference-member":
        row["annotation"]["inline"] = "synthetic non-authoritative marker"
    elif case == "embedded-reference":
        row["gateway_current"]["path"] = {"path": "/synthetic/nested"}
    elif case == "uppercase-pin":
        row["batch"]["sha256"] = "A" * 64
    elif case == "prefixed-pin":
        row["batch"]["sha256"] = "sha256:" + "a" * 64
    elif case == "pin-type":
        row["batch"]["sha256"] = 1
    raw = _wire(row)
    if case == "array":
        raw = b"[" + raw + b"]"
    elif case == "duplicate-top":
        raw = raw[:-1] + rb',"\u0073chema":1}'
    elif case == "duplicate-reference":
        raw = raw.replace(b'"batch":{', rb'"batch":{"\u0070ath":"/synthetic/other",')
    elif case == "deep":
        raw = raw[:-1] + b',"synthetic":' + b"[" * 1000 + b"0" + b"]" * 1000 + b"}"
    elif case == "surrogate":
        raw = raw.replace(_wire(row["config_path"]), rb'"/synthetic/\ud800"', 1)
    elif case == "invalid-utf8":
        raw = raw.replace(b'"config_path":', b'"\xffconfig_path":')
    elif case == "trailing-record":
        raw += b"{}"

    digest = _write(path, raw)
    assert serving_plan.read_approved_serving_plan(
        str(path), digest, time.monotonic() + 10.0,
    ) is None
    assert capsys.readouterr() == ("", "")
    assert not caplog.records


def test_cleanup_crossing_original_end_refuses_before_validation(plan_input, monkeypatch):
    path, row = plan_input
    digest = _write(path, _wire(row))
    end = time.monotonic() + 10.0

    with monkeypatch.context() as track:
        observed = _observe_serving_read(track)

        def checked_clock():
            if observed.leaves and len(observed.closes) == len(observed.opens):
                return end
            return time.monotonic()

        track.setattr(checked_file, "time", SimpleNamespace(monotonic=checked_clock))
        track.setattr(serving_plan, "_decode", _unexpected)
        assert serving_plan.read_approved_serving_plan(str(path), digest, end) is None
        _assert_serving_release(observed, end, leaf_opens=1)


@pytest.mark.parametrize("case", ["crossing", "clock-fault", "interruption"])
def test_terminal_validation_keeps_the_original_end_and_release(
    plan_input, monkeypatch, case,
):
    path, row = plan_input
    digest = _write(path, _wire(row))
    end = time.monotonic() + 10.0
    real_decode = serving_plan._decode
    admitted = []
    fault = KeyboardInterrupt("synthetic validation interruption")

    with monkeypatch.context() as track:
        observed = _observe_serving_read(track)

        def decode(raw):
            _assert_serving_release(observed, end, leaf_opens=1)
            admitted.append(real_decode(raw))
            return admitted[-1]

        def validation_clock():
            assert len(admitted) == 1
            if case == "clock-fault":
                raise OSError("synthetic clock detail")
            if case == "interruption":
                raise fault
            return end + 0.001

        track.setattr(serving_plan, "_decode", decode)
        track.setattr(serving_plan, "monotonic", validation_clock)
        if case == "interruption":
            with pytest.raises(KeyboardInterrupt) as caught:
                serving_plan.read_approved_serving_plan(str(path), digest, end)
            assert caught.value is fault
        else:
            assert serving_plan.read_approved_serving_plan(str(path), digest, end) is None
        assert len(admitted) == 1 and asdict(admitted[0]) == row


def test_checked_read_interruption_keeps_identity_after_cleanup(plan_input, monkeypatch):
    path, row = plan_input
    digest = _write(path, _wire(row))
    end = time.monotonic() + 10.0
    fault = KeyboardInterrupt("synthetic checked read interruption")

    with monkeypatch.context() as track:
        observed = _observe_serving_read(track)

        def interrupted_read(fd, size, seen_end):
            assert fd in observed.leaves and size == len(_wire(row))
            assert seen_end is end
            raise fault

        track.setattr(checked_file, "_bounded_read", interrupted_read)
        track.setattr(serving_plan, "_decode", _unexpected)
        with pytest.raises(KeyboardInterrupt) as caught:
            serving_plan.read_approved_serving_plan(str(path), digest, end)
        assert caught.value is fault
        _assert_serving_release(observed, end, leaf_opens=1)
