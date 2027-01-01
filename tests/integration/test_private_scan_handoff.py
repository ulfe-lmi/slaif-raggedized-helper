"""Private visual opt-in over a genuine synthetic serving answer handoff."""

from dataclasses import FrozenInstanceError, replace
from hashlib import sha256
import json
from time import monotonic

import pytest

from slaif_raggedized_helper import private_scan_handoff as scan
from slaif_raggedized_helper.private_online_route_admission import OnlineRouteRefused
from slaif_raggedized_helper.private_online_serving_input import (
    read_online_serving_input,
)
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_policy_payload import (
    PayloadInstallOutcome,
    install_policy_payload,
)
from slaif_raggedized_helper.provenance_records import Restrictions
import test_private_online_serving_input as serving
import test_private_policy_fixed_end_composition as publications

_TOKEN = publications.SUPPLIED
_OTHER = publications.SUPPLIED_OTHER
_REQUEST_ID = "scan-handoff-fixture"
_QUESTION = "  Where is the RAVEN flow recorded?  "
_OPERATIONS = ("answer", "sources:read")
_REFUSED = "^private scan handoff refused$"


@pytest.fixture
def publish(tmp_path):
    root = tmp_path / "policy"
    root.mkdir(mode=0o700)

    def install(*, operations=_OPERATIONS):
        raw = publications.encode_policy([
            (principal, sha256(token).digest(), operations, ("a", "b"), ("1", "2"), ("staff",))
            for principal, token in (("reader-a", _TOKEN), ("reader-b", _OTHER))
        ], [])
        receipt = install_policy_payload(raw, directory=str(root), deadline_ms=10000)
        assert receipt.outcome is PayloadInstallOutcome.INSTALLED
        publications._publish_selection(root, 1, raw)
        return PolicyCaptureReader(str(root)), lambda: publications._publish_selection(root, 2, raw)

    return install


def _handoff(reader, end, *, token=_TOKEN, **fields):
    body = json.dumps({"question": _QUESTION, **fields}, ensure_ascii=False).encode("utf-8")
    owner, peer = serving._pair()
    with owner, peer:
        peer.sendall(serving._answer_head(body, auth=b"Bearer " + token) + body)
        return read_online_serving_input(
            owner, end=end, head_bound_bytes=serving.HEAD_BOUND,
            read_bound_bytes=serving.HEAD_BOUND,
            body_ceiling_bytes=serving.CEILING, request_id=_REQUEST_ID, reader=reader,
            max_result_count=10, supported_retrieval_modes=frozenset({"hybrid"}),
            supported_response_languages=frozenset({"en"}),
        )


def _bind(handoff, reader, end, **overrides):
    options = dict(reader=reader, request_id=_REQUEST_ID, restrictions=None, end=end)
    return scan.bind_scan_handoff(handoff, **(options | overrides))


def _refused(handoff, reader, end, **overrides):
    with pytest.raises(ValueError, match=_REFUSED) as caught:
        _bind(handoff, reader, end, **overrides)
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize(("fields", "expected"), [
    ({}, (("b", "c"), ("1",))),
    ({"corpus_ids": ["c", "b", "a", "b"], "product_version": "1"}, (("b",), ("1",))),
    ({"corpus_ids": ["a", "c"], "product_version": "2"}, ((), ())),
])
def test_genuine_handoff_preserves_identity_and_intersects_filters(publish, fields, expected):
    reader, _ = publish()
    end = monotonic() + 10.0
    handoff = _handoff(reader, end, **fields)
    trusted = Restrictions(schema_version=1, corpora=("b", "c"), versions=("1",))
    result = _bind(handoff, reader, end, restrictions=trusted)
    assert type(result) is scan.ScanHandoff and result.admission is handoff.route_admission
    assert result.question == _QUESTION and result.request_id == _REQUEST_ID and result.end is end
    assert result.restrictions is not trusted
    assert (result.restrictions.corpora, result.restrictions.versions) == expected
    assert not hasattr(result, "supplied_form") and not hasattr(result, "handoff")
    assert _QUESTION not in repr(result) and _TOKEN.decode() not in repr(result)
    with pytest.raises(FrozenInstanceError):
        result.question = "changed"


def test_identical_grants_cannot_substitute_reader_or_principal(publish):
    reader, _ = publish()
    end = monotonic() + 10.0
    first = _handoff(reader, end)
    second = _handoff(reader, end, token=_OTHER)
    left = first.route_admission.operation.admission
    right = second.route_admission.operation.admission
    assert left.grants == right.grants and left.principal_id != right.principal_id
    assert _bind(first, reader, end).admission is first.route_admission
    assert _bind(second, reader, end).admission is second.route_admission
    _refused(first, PolicyCaptureReader(reader._root), end)
    _refused(replace(first, supplied_form=_OTHER), reader, end)


@pytest.mark.parametrize("value", [None, b"", b"x" * 43])
def test_absent_or_mismatched_supplied_form_refuses(publish, value):
    reader, _ = publish()
    end = monotonic() + 10.0
    handoff = _handoff(reader, end)
    _refused(replace(handoff, supplied_form=value), reader, end)


@pytest.mark.parametrize("fields", [
    {"product": "scan"}, {"limit": 1}, {"retrieval_mode": "hybrid"},
    {"history": []}, {"history": [["user", "prior question"]]}, {"response_language": "en"},
])
def test_other_valid_answer_options_are_outside_visual_opt_in(publish, fields):
    reader, _ = publish()
    end = monotonic() + 10.0
    _refused(_handoff(reader, end, **fields), reader, end)


def test_wrong_operation_request_id_and_deadline_refuse(publish):
    reader, _ = publish()
    end = monotonic() + 10.0
    handoff = _handoff(reader, end)
    admission = handoff.route_admission
    wrong = replace(admission.operation, required_operations=("search", "sources:read"))
    _refused(replace(handoff, route_admission=replace(admission, operation=wrong)), reader, end)
    _refused(handoff, reader, end, request_id="other-request")
    _refused(handoff, reader, end - 1.0)
    _refused(handoff, reader, float("nan"))


def test_reader_denied_answer_cannot_form_an_admitted_handoff(publish):
    reader, _ = publish(operations=("search", "sources:read"))
    with pytest.raises(OnlineRouteRefused) as caught:
        _handoff(reader, monotonic() + 10.0)
    assert caught.value.reason == "online-operation-denied"


@pytest.mark.parametrize("phase", ["entry", "after-compose"])
def test_selected_policy_change_refuses(publish, monkeypatch, phase):
    reader, change_selection = publish()
    end = monotonic() + 10.0
    handoff = _handoff(reader, end)
    compose = scan.compose_query_restrictions
    composed = []

    def change_after_compose(*args):
        result = compose(*args)
        composed.append(result)
        change_selection()
        return result

    if phase == "entry":
        change_selection()
    else:
        monkeypatch.setattr(scan, "compose_query_restrictions", change_after_compose)
    _refused(handoff, reader, end)
    assert bool(composed) is (phase == "after-compose")


def test_match_interruption_preserves_identity_and_clears_owned_frame(publish, monkeypatch):
    reader, _ = publish()
    end = monotonic() + 10.0
    handoff = _handoff(reader, end)
    interrupted = KeyboardInterrupt()

    def interrupt(*args):
        raise interrupted

    monkeypatch.setattr(scan, "match_supplied", interrupt)
    with pytest.raises(KeyboardInterrupt) as caught:
        _bind(handoff, reader, end)
    assert caught.value is interrupted
    frame, = [entry.frame for entry in caught.traceback if entry.name == "bind_scan_handoff"]
    assert frame.f_locals["supplied_bytes"] is frame.f_locals["handoff"] is None
