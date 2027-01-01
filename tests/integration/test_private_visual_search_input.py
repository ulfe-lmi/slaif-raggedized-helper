"""Reviewed visual search input over genuine synthetic serving admissions."""

from dataclasses import FrozenInstanceError, replace
from hashlib import sha256
import json
from time import monotonic

import pytest

from slaif_raggedized_helper import private_visual_search_input as visual
from slaif_raggedized_helper.private_online_serving_input import read_online_serving_input
from slaif_raggedized_helper.private_policy_capture import PolicyCaptureReader
from slaif_raggedized_helper.private_policy_payload import (
    PayloadInstallOutcome,
    install_policy_payload,
)
from slaif_raggedized_helper.provenance_records import Restrictions, catalog
from slaif_raggedized_helper.schema import fingerprint
import test_private_online_serving_input as wire
import test_private_policy_fixed_end_composition as publications
from test_private_scan_answer_journey import scan  # noqa: F401 - shared fixture

_REQUEST = "synthetic-visual-search"
_QUESTION = "  Where is the RAVEN flow recorded?  "
_SUPPLIED = publications.SUPPLIED
_OTHER = publications.SUPPLIED_OTHER
_OPERATIONS = ("answer", "search", "sources:read")


@pytest.fixture
def publish(tmp_path):
    root = tmp_path / "policy"
    root.mkdir(mode=0o700)

    def install(documents=()):
        payload = publications.encode_policy([
            (principal, sha256(token).digest(), _OPERATIONS, ("other", "scans"),
             ("1", "2"), ("staff",))
            for principal, token in (("reader-a", _SUPPLIED), ("reader-b", _OTHER))
        ], documents)
        receipt = install_policy_payload(payload, directory=str(root), deadline_ms=10000)
        assert receipt.outcome is PayloadInstallOutcome.INSTALLED
        publications._publish_selection(root, 1, payload)
        def republish():
            publications._publish_selection(root, 2, payload)

        return PolicyCaptureReader(str(root)), republish

    return install


def _handoff(reader, end, *, token=_SUPPLIED, route="search", body_from_socket=False, **fields):
    body = json.dumps({"question": _QUESTION, **fields}).encode("utf-8")
    build_head = wire._answer_head if route == "answer" else wire._search_head
    head = build_head(body, auth=b"Bearer " + token)
    owner, peer = wire._pair()
    with owner, peer:
        peer.sendall(head + body)
        return read_online_serving_input(
            owner, end=end, head_bound_bytes=wire.HEAD_BOUND,
            read_bound_bytes=len(head) if body_from_socket else wire.HEAD_BOUND,
            body_ceiling_bytes=wire.CEILING, request_id=_REQUEST, reader=reader,
            max_result_count=60,
            supported_retrieval_modes=frozenset({"hybrid", "reviewed_scan_lexical"}),
            supported_response_languages=frozenset({"en"}),
        )


def _bind(handoff, reader, end, **overrides):
    options = dict(reader=reader, request_id=_REQUEST, restrictions=None, end=end)
    return visual.bind_visual_search(handoff, **(options | overrides))


def _refused(handoff, reader, end, **overrides):
    with pytest.raises(ValueError, match=r"^private visual search input refused$") as caught:
        _bind(handoff, reader, end, **overrides)
    assert caught.value.__cause__ is caught.value.__context__ is None


@pytest.mark.parametrize(("fields", "expected"), [
    ({}, (("scans",), ("1",), 5)),
    ({"corpus_ids": ["scans", "other", "scans"], "product_version": "1",
      "retrieval_mode": "reviewed_scan_lexical", "limit": 1}, (("scans",), ("1",), 1)),
    ({"corpus_ids": ["other"], "product_version": "2", "limit": 32}, ((), (), 32)),
])
def test_genuine_search_binding_narrows_and_preserves_admission(publish, fields, expected):
    reader, _ = publish()
    end = monotonic() + 10.0
    handoff = _handoff(reader, end, **fields)
    trusted = Restrictions(schema_version=1, corpora=("scans",), versions=("1",))
    bound = _bind(handoff, reader, end, restrictions=trusted)
    assert type(bound) is visual.VisualSearchInput and bound.admission is handoff.route_admission
    assert (bound.restrictions.corpora, bound.restrictions.versions, bound.limit) == expected
    assert bound.question == _QUESTION and bound.restrictions is not trusted
    assert repr(bound) == "VisualSearchInput(<redacted>)"
    assert not hasattr(bound, "supplied_form") and not hasattr(bound, "handoff")
    with pytest.raises(FrozenInstanceError):
        bound.question = "changed"


def test_search_body_read_after_the_admitted_head_binds(publish):
    reader, _ = publish()
    end = monotonic() + 10.0
    handoff = _handoff(reader, end, body_from_socket=True)
    assert handoff.envelope.body_length > 0
    assert handoff.consumed_prefix_bytes == 0 and handoff.unconsumed_suffix == b""
    assert _bind(handoff, reader, end).admission is handoff.route_admission


def _scope_rule(revision):
    scope, = catalog((revision,))
    digest = fingerprint({
        "kind": "embedding-source-scope-v1", "scope": scope.model_dump(mode="json"),
    })[7:]
    return scope.document_id, (scope.revision_id, digest)


@pytest.mark.parametrize(
    "case", ["current", "wrong-digest", "wrong-revision", "missing", "narrowed"],
)
def test_only_exact_policy_and_grant_eligible_pages_reach_scoring(scan, publish, case):  # noqa: F811
    first, second, restricted = scan.pages
    doc, pair = _scope_rule(first.revision)
    restricted_doc, restricted_pair = _scope_rule(restricted.revision)
    assert doc == restricted_doc
    if case == "wrong-digest":
        pair = (pair[0], "0" * 64)
    elif case == "wrong-revision":
        pair = ("sha256:" + "0" * 64, pair[1])
    documents = [(doc, sorted([pair, restricted_pair]))] if case != "missing" else []
    reader, _ = publish(documents)
    end = monotonic() + 10.0
    fields = {"corpus_ids": ["other"]} if case == "narrowed" else {"corpus_ids": ["scans"]}
    bound = _bind(_handoff(reader, end, **fields), reader, end)
    selected = visual.eligible_pages(bound, (second, restricted, first))
    if case == "current":
        assert len(selected) == 2 and selected[0] is second and selected[1] is first
    else:
        assert selected == ()


@pytest.mark.parametrize("case", [
    "wrong-route", "foreign-reader", "other-principal", "no-supplied", "wrong-request-id",
    "wrong-operations", "framing", "method", "not-admitted", "end-drift", "expired",
    "over-deadline", "bool-limit", "zero-limit", "over-limit", "product", "mode", "foreign-mode",
])
def test_visual_search_input_refuses_incompatible_handoffs(publish, monkeypatch, case):
    reader, _ = publish()
    end = monotonic() + 10.0
    fields = {
        "over-limit": {"limit": 33},
        "product": {"product": "synthetic-product"},
        "mode": {"retrieval_mode": "hybrid"},
    }.get(case, {})
    handoff = _handoff(
        reader, end, route="answer" if case == "wrong-route" else "search", **fields,
    )
    admission = handoff.route_admission
    if case == "foreign-reader":
        reader = PolicyCaptureReader(reader._root)
    elif case == "other-principal":
        other = _handoff(reader, end, token=_OTHER)
        other_record = other.route_admission.operation.admission
        assert other_record.grants == admission.operation.admission.grants
        handoff = replace(handoff, supplied_form=other.supplied_form)
    elif case == "no-supplied":
        handoff = replace(handoff, supplied_form=None)
    elif case == "wrong-request-id":
        handoff = replace(handoff, route_admission=replace(admission, request_id="other"))
    elif case == "wrong-operations":
        operation = replace(admission.operation, required_operations=("answer", "sources:read"))
        handoff = replace(handoff, route_admission=replace(admission, operation=operation))
    elif case == "framing":
        handoff = replace(handoff, consumed_prefix_bytes=0, unconsumed_suffix=b"synthetic")
    elif case == "method":
        handoff = replace(handoff, envelope=replace(handoff.envelope, method="GET"))
    elif case == "not-admitted":
        handoff = replace(handoff, route_admission=object())
    elif case == "end-drift":
        end += 1.0
    elif case == "expired":
        monkeypatch.setattr(visual, "monotonic", lambda: end)
    elif case == "over-deadline":
        monkeypatch.setattr(visual, "monotonic", lambda: end - 31.0)
    elif case in ("bool-limit", "zero-limit", "foreign-mode"):
        request = replace(admission.request, limit=True if case == "bool-limit" else 0)
        if case == "foreign-mode":
            request = replace(admission.request, retrieval_mode=b"reviewed_scan_lexical")
        handoff = replace(handoff, route_admission=replace(admission, request=request))
    _refused(handoff, reader, end)


@pytest.mark.parametrize("change", ["before", "after-compose", "request", "record", "framing"])
def test_binding_checks_policy_and_admission_across_composition(publish, monkeypatch, change):
    reader, republish = publish()
    end = monotonic() + 10.0
    handoff = _handoff(reader, end)
    admission = handoff.route_admission
    compose = visual.compose_query_restrictions
    applied = []

    def during(*args):
        result = compose(*args)
        applied.append(result)
        if change == "after-compose":
            republish()
        elif change == "request":
            object.__setattr__(admission.request, "limit", 3)
        elif change == "record":
            object.__setattr__(admission.operation.admission, "principal_id", "reader-b")
        else:
            object.__setattr__(handoff, "consumed_prefix_bytes", -1)
        return result

    if change == "before":
        republish()
    monkeypatch.setattr(visual, "compose_query_restrictions", during)
    _refused(handoff, reader, end)
    assert bool(applied) is (change != "before")


def test_interrupted_rematch_propagates_and_clears_input_frame(publish, monkeypatch):
    reader, _ = publish()
    end = monotonic() + 10.0
    handoff = _handoff(reader, end)
    interruption = KeyboardInterrupt("synthetic supplied match interruption")

    def interrupt(*args):
        raise interruption

    monkeypatch.setattr(visual, "match_supplied", interrupt)
    with pytest.raises(KeyboardInterrupt) as caught:
        _bind(handoff, reader, end)
    assert caught.value is interruption
    frame, = [entry.frame for entry in caught.traceback if entry.name == "bind_visual_search"]
    assert frame.f_locals["supplied"] is frame.f_locals["handoff"] is None
