"""Synthetic forwarding across the private listener and accepted turn."""

import inspect
import sys
from time import monotonic

import pytest

from slaif_raggedized_helper import private_online_listener as listener
from slaif_raggedized_helper import private_online_serving_connection as connection
from slaif_raggedized_helper import private_online_serving_process as process
from slaif_raggedized_helper import private_online_serving_turn as turn
import test_private_online_serving_process as process_fixture
import test_private_online_serving_turn as turn_fixture


class _Borrowed:
    def __init__(self):
        self.closes = 0

    def close(self):
        self.closes += 1


@pytest.mark.parametrize("entry, count", [
    (process.serve_private_serving_process, 54),
    (turn.serve_private_serving_turn, 51),
])
def test_scan_profile_is_final_optional_keyword(entry, count):
    parameters = inspect.signature(entry).parameters
    names = list(parameters)
    if entry is turn.serve_private_serving_turn:
        # The turn appends one keyword after the original 51 parameters.
        assert len(parameters) == 52
        assert names[-1] == "stop_at_handoff"
        assert parameters["stop_at_handoff"].kind is inspect.Parameter.KEYWORD_ONLY
        assert parameters["stop_at_handoff"].default is None
        names = names[:-1]
    assert len(names) == count
    assert names[-4:] == [
        "answer_store_custody", "span_store_custody", "page_records", "scan_profile",
    ]
    assert parameters["scan_profile"].kind is inspect.Parameter.KEYWORD_ONLY
    assert parameters["scan_profile"].default is None


@pytest.mark.parametrize("opt_in", ["omitted", "none", "present"])
def test_profile_identity_and_omission_at_both_boundaries(monkeypatch, opt_in):
    profile = _Borrowed() if opt_in == "present" else None
    options = {} if opt_in == "omitted" else {"scan_profile": profile}
    owned_listener, peer, originals, page_records = (_Borrowed() for _ in range(4))
    process_frames, turn_frames, accept_ends = [], [], []

    def accept(owner, cutoff):
        assert owner is owned_listener and monotonic() < cutoff
        accept_ends.append(cutoff)
        return listener.PrivatePeerAcceptResult(listener.PEER_ACCEPTED, peer)

    real_turn = turn.serve_private_serving_turn

    def forward(owner, **kwargs):
        process_frames.append(sys._getframe(1))
        assert owner is owned_listener and kwargs["page_records"] is page_records
        assert kwargs["originals"] is originals
        assert ("scan_profile" in kwargs) is (profile is not None)
        assert kwargs.get("scan_profile") is profile
        return real_turn(owner, **kwargs)

    def serve(accepted, **kwargs):
        turn_frames.append(sys._getframe(1))
        assert accepted is peer and kwargs["page_records"] is page_records
        assert kwargs["originals"] is originals
        assert ("scan_profile" in kwargs) is (profile is not None)
        assert kwargs.get("scan_profile") is profile
        assert kwargs["end"] > accept_ends[0]
        peer.close()
        return connection.OnlineServingConnectionOutcome(connection.KIND_COMPLETE, None)

    monkeypatch.setattr(listener, "bootstrap_private_listener", lambda *args: owned_listener)
    monkeypatch.setattr(listener, "accept_private_peer", accept)
    monkeypatch.setattr(turn, "serve_private_serving_turn", forward)
    monkeypatch.setattr(connection, "serve_online_serving_connection", serve)
    outcome = process_fixture._process(
        "127.0.0.1", 0, 4, 1.0, 5.0, lambda: bool(turn_frames),
        originals=originals, page_records=page_records, **options,
    )
    assert outcome == process.PrivateServingProcessOutcome(process.KIND_STOPPED, None)
    assert len(process_frames) == len(turn_frames) == len(accept_ends) == 1
    assert all(frame.f_locals["scan_profile"] is None for frame in process_frames + turn_frames)
    assert owned_listener.closes == peer.closes == 1
    assert originals.closes == page_records.closes == 0
    if profile is not None:
        assert profile.closes == 0


@pytest.mark.parametrize("phase", [
    "timeout", "accept-interrupt", "setup-interrupt", "stream-interrupt",
])
def test_turn_clears_profile_on_timeout_and_interruptions(monkeypatch, phase):
    profile, borrowed_listener, peer = (_Borrowed() for _ in range(3))
    frames = []
    interrupted = KeyboardInterrupt()

    def accept(*args):
        frames.append(sys._getframe(1))
        if phase == "accept-interrupt":
            raise interrupted
        if phase == "timeout":
            return listener.PrivatePeerAcceptResult(listener.PEER_ACCEPT_TIMEOUT, None)
        return listener.PrivatePeerAcceptResult(listener.PEER_ACCEPTED, peer)

    def fail_setup():
        raise interrupted

    def fail_stream(accepted, *, scan_profile, **kwargs):
        assert scan_profile is profile and accepted is peer
        peer.close()
        raise interrupted

    monkeypatch.setattr(listener, "accept_private_peer", accept)
    if phase == "setup-interrupt":
        monkeypatch.setattr(turn.uuid, "uuid4", fail_setup)
    if phase == "stream-interrupt":
        monkeypatch.setattr(connection, "serve_online_serving_connection", fail_stream)

    if phase == "timeout":
        result = turn_fixture._turn(borrowed_listener, monotonic() + 1.0, 5.0, scan_profile=profile)
        assert result == turn.PrivateServingTurnOutcome(
            turn.KIND_REFUSED, turn.REASON_NO_PEER, None,
        )
    else:
        with pytest.raises(KeyboardInterrupt) as caught:
            turn_fixture._turn(borrowed_listener, monotonic() + 1.0, 5.0, scan_profile=profile)
        assert caught.value is interrupted
    frame, = frames
    assert frame.f_locals["scan_profile"] is None
    assert borrowed_listener.closes == profile.closes == 0
    assert peer.closes == int(phase in ("setup-interrupt", "stream-interrupt"))


@pytest.mark.parametrize("phase", [
    "bootstrap-refused", "bootstrap-interrupt", "stop", "stop-interrupt",
])
def test_process_clears_profile_on_setup_and_stop(monkeypatch, phase):
    profile, owned_listener = _Borrowed(), _Borrowed()
    interrupted = KeyboardInterrupt()
    frames = []

    def bootstrap(*args):
        frames.append(sys._getframe(1))
        if phase == "bootstrap-refused":
            raise listener.ListenerBootstrapError("synthetic setup refusal")
        if phase == "bootstrap-interrupt":
            raise interrupted
        return owned_listener

    def stop():
        if phase == "stop-interrupt":
            raise interrupted
        return True

    monkeypatch.setattr(listener, "bootstrap_private_listener", bootstrap)
    if phase.endswith("interrupt"):
        with pytest.raises(KeyboardInterrupt) as caught:
            process_fixture._process("127.0.0.1", 0, 4, 1.0, 5.0, stop, scan_profile=profile)
        assert caught.value is interrupted
    else:
        result = process_fixture._process("127.0.0.1", 0, 4, 1.0, 5.0, stop, scan_profile=profile)
        expected = (
            process.PrivateServingProcessOutcome(process.KIND_STOPPED, None) if phase == "stop"
            else process.PrivateServingProcessOutcome(process.KIND_REFUSED, process.REASON_STARTUP)
        )
        assert result == expected
    frame, = frames
    assert frame.f_locals["scan_profile"] is None
    assert owned_listener.closes == int(phase.startswith("stop"))
    assert profile.closes == 0
