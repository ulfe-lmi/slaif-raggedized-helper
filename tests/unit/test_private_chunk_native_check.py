"""Private PDF agreement at the chunk command boundary."""

import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from slaif_raggedized_helper import chunk_cli, private_chunk_targets as targets
from slaif_raggedized_helper.pdf_extraction import PdfPolicy, PdfRuntime

_BUNDLE = "a" * 64
_PIN = "b" * 64
_RUNTIME = PdfRuntime(Path("/synthetic/runtime"), Path("/synthetic/packages"))
_ARGS = [
    "verify-pdf", "--original-store", "/original", "--derived-store", "/derived",
    "--bundle", _BUNDLE, "--profile", "/synthetic/profile.json",
]


@pytest.fixture
def phases(monkeypatch):
    clock = SimpleNamespace(now=100.0)
    monkeypatch.setattr(targets.time, "monotonic", lambda: clock.now)
    calls = Mock()
    original = SimpleNamespace(close=calls.close_original)
    derived = SimpleNamespace(close=calls.close_derived)
    calls.open_original.return_value = original
    calls.open_derived.return_value = derived
    calls.profile.return_value = SimpleNamespace(pdf_runtime=_RUNTIME)
    calls.pin.return_value = _PIN
    monkeypatch.setattr(targets.ingestion_profile, "load_profile", calls.profile)
    monkeypatch.setattr(targets.OriginalStore, "_open_existing", calls.open_original)
    monkeypatch.setattr(targets.derived_store.Store, "_open_existing", calls.open_derived)
    monkeypatch.setattr(targets.context_bundle_inputs, "native_page_pin", calls.pin)
    monkeypatch.setattr(targets.ingestion_store, "load", calls.unexpected_load)
    return clock, calls


def _output(capsys):
    output = capsys.readouterr()
    assert output.err == ""
    return json.loads(output.out)


def test_native_pin_invocation_and_projection(phases, capsys):
    _, calls = phases
    assert chunk_cli.main(_ARGS) == 0
    assert _output(capsys) == {"bundle_id": _BUNDLE, "native_page_sha256": _PIN}

    assert calls.mock_calls == [
        call.profile("/synthetic/profile.json"),
        call.open_original("/original", end=130.0),
        call.open_derived("/derived", end=130.0),
        call.pin(calls.open_original.return_value, calls.open_derived.return_value,
                 _BUNDLE, _RUNTIME, policy=PdfPolicy()),
        call.close_derived(),
        call.close_original(),
    ]


@pytest.mark.parametrize("extra", [
    ["--original-store", "relative"], ["--derived-store", "/private/../other"],
    ["--bundle", "sha256:" + _BUNDLE], ["--bundle", "A" * 64],
    ["--profile", "relative.json"], ["--profile", "/synthetic/\0profile.json"],
    ["--offset", "0"], ["--prof", "/other.json"], ["--profile"],
])
def test_bad_flags_and_inputs_stop_before_work(phases, capsys, extra):
    _, calls = phases
    assert chunk_cli.main(_ARGS + extra) == 2
    assert _output(capsys) == {"error": "invalid_input"}
    assert calls.mock_calls == []


@pytest.mark.parametrize("missing_runtime", [True, False])
def test_profile_refusals_stop_before_stores(phases, capsys, missing_runtime):
    _, calls = phases
    if missing_runtime:
        calls.profile.return_value = SimpleNamespace(pdf_runtime=None)
    else:
        calls.profile.side_effect = targets.ingestion_profile.ProfileError("synthetic detail")
    assert chunk_cli.main(_ARGS) == 2
    assert _output(capsys) == {"error": "invalid_input"}
    calls.open_original.assert_not_called()


@pytest.mark.parametrize(("phase", "closed"), [
    ("open_original", ()), ("open_derived", ("close_original",)),
    ("pin", ("close_derived", "close_original")),
    ("close_derived", ("close_derived", "close_original")),
    ("close_original", ("close_derived", "close_original")),
])
def test_failures_are_private_and_release_each_owner(phases, capsys, phase, closed):
    _, calls = phases
    getattr(calls, phase).side_effect = OSError("synthetic private detail")
    assert chunk_cli.main(_ARGS) == 1
    assert _output(capsys) == {"error": "ingestion_failed"}
    assert tuple(c[0] for c in calls.mock_calls if c[0].startswith("close_")) == closed


@pytest.mark.parametrize("comparison_interrupted", [False, True])
def test_first_interruption_survives_release(phases, comparison_interrupted):
    _, calls = phases
    first = KeyboardInterrupt("synthetic first interruption")
    later = SystemExit("synthetic later interruption")
    calls.pin.side_effect = first if comparison_interrupted else OSError("synthetic fault")
    calls.close_derived.side_effect = later if comparison_interrupted else first
    with pytest.raises(KeyboardInterrupt) as caught:
        chunk_cli.main(_ARGS)
    assert caught.value is first
    calls.close_derived.assert_called_once_with()
    calls.close_original.assert_called_once_with()


@pytest.mark.parametrize("phase", ["profile", "pin", "close_original"])
def test_profile_comparison_and_release_share_deadline(phases, capsys, phase):
    clock, calls = phases
    action = getattr(calls, phase)

    def expire(*args, **kwargs):
        clock.now = 130.0
        return action.return_value

    action.side_effect = expire
    assert chunk_cli.main(_ARGS) == 1
    assert _output(capsys) == {"error": "ingestion_failed"}
    if phase == "profile":
        calls.open_original.assert_not_called()
        calls.pin.assert_not_called()
    else:
        calls.close_derived.assert_called_once_with()
        calls.close_original.assert_called_once_with()
