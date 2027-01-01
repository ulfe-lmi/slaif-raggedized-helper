"""Candidate-only command receipts and one retained store-pair lifetime."""

import builtins
from time import monotonic
from types import SimpleNamespace

import pytest

from slaif_raggedized_helper import private_candidate_cli as command
from slaif_raggedized_helper import private_online_serve_cli as serve
from slaif_raggedized_helper import private_online_serving_candidate as candidate
from slaif_raggedized_helper.private_online_serving_stores import (
    ExistingStorePair,
    StorePairError,
    _StorePairCustody,
)

_PATH = "/synthetic-private/plan.json"
_PIN = "a" * 64
_SNAPSHOT = "sha256:" + "b" * 64
_ARGS = [
    "--check-candidate", "--plan", _PATH, "--plan-sha256", _PIN,
    "--snapshot-id", _SNAPSHOT, "--generation", "7",
]


@pytest.fixture(autouse=True)
def isolated_slot(monkeypatch):
    slot = _StorePairCustody()
    monkeypatch.setattr(command, "_CUSTODY", slot)
    return slot


def _receipt(status):
    return f'{{"schema":1,"scope":"candidate_only","status":"{status}"}}\n'


def _output(capsys, status):
    captured = capsys.readouterr()
    assert captured.out == _receipt(status) and captured.err == ""


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded fixture reached an unexpected owner")


@pytest.mark.parametrize("flag", ["--help", "-h"])
def test_standalone_help_has_both_actions(monkeypatch, capsys, flag):
    monkeypatch.setattr(candidate, "check_serving_candidate", _unexpected)
    assert serve.main([flag]) == 0
    captured = capsys.readouterr()
    assert "--check-plan" in captured.out and "--check-candidate" in captured.out
    assert "--snapshot-id sha256:HEX --generation N" in captured.out
    assert captured.err == ""


@pytest.mark.parametrize("args", [
    _ARGS[:-1],
    [*_ARGS, "--check-plan"],
    [*_ARGS, "--check-candidate"],
    _ARGS[:-2] + ["--plan", _PATH],
    ["--check-candidate=true", *_ARGS[1:]],
    _ARGS[:2] + ["relative", *_ARGS[3:]],
    _ARGS[:2] + ["/private/../plan", *_ARGS[3:]],
    _ARGS[:4] + ["A" * 64, *_ARGS[5:]],
    _ARGS[:6] + ["b" * 64, *_ARGS[7:]],
    _ARGS[:-1] + ["0"],
    _ARGS[:-1] + ["07"],
    _ARGS[:-1] + ["+7"],
    _ARGS[:-1] + ["７"],
    _ARGS[:-1] + [str(2**63)],
    _ARGS[:-1] + ["9" * 10000],
])
def test_bad_candidate_input_never_reaches_pair_or_plan(monkeypatch, capsys, args):
    monkeypatch.setattr(candidate, "check_serving_candidate", _unexpected)
    monkeypatch.setattr(command, "ExistingStorePair", _unexpected)
    monkeypatch.setattr(serve, "_plan_options", _unexpected)
    assert serve.main(args) == 2
    _output(capsys, "candidate_check_failed")


@pytest.mark.parametrize("generation", [1, 2**63 - 1])
def test_exact_reordered_check_and_end(monkeypatch, capsys, isolated_slot, generation):
    pairs = []
    end = monotonic() + 15.0

    def check(path, pin, *, candidate_snapshot_id, expected_generation, pair):
        assert (path, pin, candidate_snapshot_id, expected_generation) == (
            _PATH, _PIN, _SNAPSHOT, generation,
        )
        assert type(pair) is ExistingStorePair and pair.end is end
        assert isolated_slot.pair is pair and isolated_slot._reservation.locked()
        pairs.append(pair)
        return True

    monkeypatch.setattr(candidate, "check_serving_candidate", check)
    args = ["--generation", str(generation), *_ARGS[5:7], *_ARGS[1:5], "--check-candidate"]
    assert command.main(args, end=end) == 0
    _output(capsys, "candidate_fits")
    assert len(pairs) == 1 and isolated_slot.pair is None


@pytest.mark.parametrize("result", [False, 1, None, "true"])
def test_only_confirmed_exact_true_succeeds(monkeypatch, capsys, result):
    monkeypatch.setattr(candidate, "check_serving_candidate", lambda *a, **k: result)
    assert serve.main(_ARGS) == 2
    _output(capsys, "candidate_check_failed")


def test_expectation_mismatch_returns_fixed_refusal(monkeypatch, capsys):
    def check(*args, candidate_snapshot_id, expected_generation, pair):
        return candidate_snapshot_id == _SNAPSHOT and expected_generation == 9

    monkeypatch.setattr(candidate, "check_serving_candidate", check)
    assert serve.main(_ARGS) == 2
    _output(capsys, "candidate_check_failed")


def test_expiry_at_final_confirmation_has_no_success(monkeypatch, capsys, isolated_slot):
    start = monotonic()
    end = start + 10.0
    seen = []

    def check(*args, pair, **kwargs):
        seen.append(pair.end)
        return True

    monkeypatch.setattr(candidate, "check_serving_candidate", check)
    samples = iter((start, start, start, end))
    monkeypatch.setattr(command, "monotonic", lambda: next(samples))
    assert command.main(_ARGS, end=end) == 2
    _output(capsys, "candidate_check_failed")
    assert seen == [end] and seen[0] is end and isolated_slot.pair is None


def test_pending_pair_stays_reachable_until_explicit_retry(monkeypatch, capsys, isolated_slot):
    ready, pairs, calls = [False], [], []
    original = SimpleNamespace(_closed=False, _pending=True)

    def close():
        calls.append("close")
        original._closed = ready[0]
        original._pending = not ready[0]

    original.close = close

    def check(*args, pair, **kwargs):
        pairs.append(pair)
        pair.original = original
        return True

    monkeypatch.setattr(candidate, "check_serving_candidate", check)
    assert serve.main(_ARGS) == 3
    _output(capsys, "cleanup_unconfirmed")
    assert isolated_slot.pair is pairs[0] and calls == []
    assert serve.main(_ARGS) == 3
    _output(capsys, "cleanup_unconfirmed")
    assert len(pairs) == 1 and calls == []
    command.retry_candidate_cleanup()
    assert calls == ["close"] and isolated_slot.pair is pairs[0]
    ready[0] = True
    command.retry_candidate_cleanup()
    assert calls == ["close", "close"] and isolated_slot.pair is None
    with pytest.raises(StorePairError):
        command.retry_candidate_cleanup()


def test_reentry_does_not_attach_another_pair(monkeypatch, capsys, isolated_slot):
    pairs = []

    def check(*args, pair, **kwargs):
        pairs.append(pair)
        assert serve.main(_ARGS) == 3
        _output(capsys, "cleanup_unconfirmed")
        with pytest.raises(StorePairError):
            command.retry_candidate_cleanup()
        return True

    monkeypatch.setattr(candidate, "check_serving_candidate", check)
    assert serve.main(_ARGS) == 0
    _output(capsys, "candidate_fits")
    assert len(pairs) == 1 and isolated_slot.pair is None


def test_interruption_preserves_identity_and_settles(monkeypatch, capsys, isolated_slot):
    interruption = KeyboardInterrupt("synthetic candidate interruption")
    pair_seen = []

    def check(*args, pair, **kwargs):
        pair_seen.append(pair)
        raise interruption

    monkeypatch.setattr(candidate, "check_serving_candidate", check)
    with pytest.raises(KeyboardInterrupt) as caught:
        serve.main(_ARGS)
    assert caught.value is interruption and len(pair_seen) == 1
    assert capsys.readouterr().out == ""
    assert isolated_slot.pair is None and not isolated_slot._reservation.locked()


def test_ordinary_fault_does_not_leak_diagnostics(monkeypatch, capsys):
    def check(*args, **kwargs):
        raise OSError("synthetic private diagnostic")

    monkeypatch.setattr(candidate, "check_serving_candidate", check)
    assert serve.main(_ARGS) == 2
    _output(capsys, "candidate_check_failed")


def test_interrupted_pending_check_keeps_pair_for_explicit_release(
    monkeypatch, capsys, isolated_slot,
):
    primary = KeyboardInterrupt("synthetic check interruption")
    retry_interrupt = SystemExit("synthetic release interruption")
    original = SimpleNamespace(_closed=False, _pending=True)
    release_attempts = []

    def close():
        release_attempts.append("close")
        if len(release_attempts) == 1:
            raise retry_interrupt
        original._closed = True
        original._pending = False

    original.close = close

    def check(*args, pair, **kwargs):
        pair.original = original
        raise primary

    monkeypatch.setattr(candidate, "check_serving_candidate", check)
    with pytest.raises(KeyboardInterrupt) as caught:
        serve.main(_ARGS)
    assert caught.value is primary and capsys.readouterr().out == ""
    pair = isolated_slot.pair
    assert pair.original is original and release_attempts == []
    with pytest.raises(SystemExit) as caught_retry:
        command.retry_candidate_cleanup()
    assert caught_retry.value is retry_interrupt and isolated_slot.pair is pair
    assert not isolated_slot._reservation.locked()
    command.retry_candidate_cleanup()
    assert isolated_slot.pair is None and release_attempts == ["close", "close"]


@pytest.mark.parametrize("sample", [None, float("nan"), 7])
def test_invalid_entry_clock_sample_refuses_once(monkeypatch, capsys, sample):
    monkeypatch.setattr(serve, "monotonic", lambda: sample)
    monkeypatch.setattr(candidate, "check_serving_candidate", _unexpected)
    assert serve.main(_ARGS) == 2
    _output(capsys, "candidate_check_failed")


@pytest.mark.parametrize("boundary", ["clock", "import"])
@pytest.mark.parametrize("interrupt", [False, True])
def test_entry_fault_or_interruption_keeps_candidate_boundary(monkeypatch, capsys, boundary,
                                                              interrupt):
    failure = KeyboardInterrupt("synthetic interrupt") if interrupt else OSError("synthetic fault")
    real_import = builtins.__import__

    def sample():
        raise failure

    def importing(name, *args, **kwargs):
        if name == "private_candidate_cli":
            raise failure
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(serve, "_plan_options", _unexpected)
    monkeypatch.setattr(candidate, "check_serving_candidate", _unexpected)
    if boundary == "clock":
        monkeypatch.setattr(serve, "monotonic", sample)
    else:
        monkeypatch.setattr(builtins, "__import__", importing)
    if interrupt:
        with pytest.raises(KeyboardInterrupt) as caught:
            serve.main(_ARGS)
        assert caught.value is failure
        captured = capsys.readouterr()
        assert captured.out == captured.err == ""
    else:
        assert serve.main(_ARGS) == 2
        _output(capsys, "candidate_check_failed")


class _StringSubclass(str):
    pass


@pytest.mark.parametrize(("slot", "value"), [
    (2, object()), (4, b"a" * 64), (6, _StringSubclass(_SNAPSHOT)), (8, 7),
    (8, _StringSubclass("7")),
])
def test_non_exact_string_argument_never_reaches_checker(monkeypatch, capsys, slot, value):
    monkeypatch.setattr(candidate, "check_serving_candidate", _unexpected)
    args = list(_ARGS)
    args[slot] = value
    assert serve.main(args) == 2
    _output(capsys, "candidate_check_failed")
