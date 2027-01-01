"""Answer outcomes from a selected policy with one mixed-partition pair withdrawn."""

import json
from time import monotonic
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from slaif_raggedized_helper import private_online_answer_owner as owner
from slaif_raggedized_helper import private_online_answer_route as route
from slaif_raggedized_helper import private_online_refusal_wire as wire
from slaif_raggedized_helper import private_policy_payload as payloads
from slaif_raggedized_helper.provenance_records import admit_record
from slaif_raggedized_helper.raw_snapshot_query import ScopeUnavailableError
import test_private_online_answer_route as fixture
from test_private_online_answer_route import retained_proof_world, support_world  # noqa: F401


class _ScopeLookalike(ScopeUnavailableError):
    pass


@pytest.mark.parametrize(("resource", "fault", "status"), [
    ("borrowed", None, 503),
    ("raw", None, 503),
    ("owned", None, 503),
    ("borrowed", "subclass", 500),
    ("borrowed", "same-message", 500),
    ("borrowed", "pin-close", 500),
    ("borrowed", "pin-interruption", None),
    ("owned", "pair-close", 500),
    ("owned", "changed-policy", 500),
    ("owned", "changed-binding", 500),
    ("owned", "deadline", 504),
])
def test_answer_partition_unavailability(
    retained_proof_world, tmp_path, monkeypatch, resource, fault, status,  # noqa: F811
):
    (fx, d, reader, plan, annotation, _definition, _runtime,
     policy_root, full_payload, _, entries) = fixture._witness_world(
        retained_proof_world, tmp_path, monkeypatch,
    )
    entry = entries[0]
    assert any(other.revision_id != entry.revision_id and other.partition_id == entry.partition_id
               for other in entries)
    scope = admit_record("Scope", entry.scope_bytes)
    documents = fixture._policy_documents(
        entries, withdraw=(scope.document_id, (entry.revision_id, entry.source_scope_sha256)),
    )
    withdrawn = fixture.encode_policy([fixture.ANSWER_PRINCIPAL], documents)
    receipt = payloads.install_policy_payload(withdrawn, directory=str(policy_root))
    assert receipt.outcome is payloads.PayloadInstallOutcome.INSTALLED
    fixture._publish_selection(policy_root, 2, withdrawn)

    end = monotonic() + 25.0
    admission = fixture._route_admission(fixture._answer_doc(), reader, end)
    fixture._bind_support_authority(monkeypatch, d["owners"], admission)
    pair = route.ess.ExistingStorePair(end) if resource == "owned" else None
    address_owner = fixture.osa.SourceAddressOwner(2)
    interrupt = KeyboardInterrupt("synthetic pin close interruption")
    pins, unavailable, releases = [], [], []
    real_acquire = owner.pin.PinOwner._acquire_admitted_online_route
    real_close = owner.pin.PinOwner.close
    real_release = route.ess.ExistingStorePair.release
    real_query = owner.query_request._execute_admitted_online_query_route

    def acquire(pin, *args, **kwargs):
        result = real_acquire(pin, *args, **kwargs)
        pins.append(pin)
        return result

    def query(*args, **kwargs):
        if fault == "subclass":
            raise _ScopeLookalike("query scope unavailable")
        if fault == "same-message":
            raise ValueError("query scope unavailable")
        try:
            return real_query(*args, **kwargs)
        except ScopeUnavailableError as exc:
            unavailable.append(type(exc))
            raise

    def close(pin):
        result = real_close(pin)
        if pins and pin is pins[0]:
            assert pin.state == "CLOSED" and not pin.op.owner.fds
            if fault == "pin-close":
                raise OSError("synthetic pin close fault")
            if fault == "pin-interruption":
                raise interrupt
        return result

    def release(held):
        result = real_release(held)
        if held is pair:
            releases.append(held)
            assert pins[0].state == "CLOSED"
            if fault == "pair-close":
                raise OSError("synthetic pair close fault")
            if fault == "changed-policy":
                fixture._publish_selection(policy_root, 3, full_payload)
            if fault == "changed-binding":
                object.__setattr__(admission, "request_id", "synthetic-changed")
        return result

    monkeypatch.setattr(owner.pin.PinOwner, "_acquire_admitted_online_route", acquire)
    monkeypatch.setattr(owner.pin.PinOwner, "close", close)
    monkeypatch.setattr(route.ess.ExistingStorePair, "release", release)
    monkeypatch.setattr(owner.query_request, "_execute_admitted_online_query_route", query)
    if fault == "deadline":
        monkeypatch.setattr(route, "time", SimpleNamespace(
            monotonic=lambda: end if releases else monotonic(),
        ))

    boundaries = (
        (type(fx["encoder"]), "_encode_expected_identity_admitted"),
        (owner.evidence_authority, "_prepare_answer_support_scope"),
        (owner.normal_answer, "compose_normal_evidence_answer"),
        (fixture.ar, "project_answer_result"),
        (fixture.paw, "stage_answer_response_wire"),
        (fixture.osa, "register_answer_citations_guarded_at_end"),
    )
    witnesses = []
    for module, name in boundaries:
        witness = Mock(side_effect=AssertionError(name))
        monkeypatch.setattr(module, name, witness)
        witnesses.append(witness)

    # The fixture already owns a ready client. No case reaches rerank.
    client, composition = fx["client"], fx["composition"]
    generator = Mock(side_effect=AssertionError("synthetic generator was reached"))
    dispatch = Mock(side_effect=AssertionError("synthetic reranker was reached"))
    monkeypatch.setattr(client, "rerank", dispatch)
    kwargs = dict(
        end=end, generator=generator, grants=admission.operation.admission.grants,
        composition=composition, plan=plan, annotation_owner=annotation,
        address_owner=address_owner,
    )

    def run():
        if resource == "raw":
            return fixture._run_route(fx, d, reader, **kwargs)
        return fixture._run_route_admitted(fx, d, envelope=admission, store_pair=pair, **kwargs)

    if status is None:
        with pytest.raises(KeyboardInterrupt) as caught:
            run()
        assert caught.value is interrupt
    else:
        code, message = {
            503: ("scope-unavailable", "query scope unavailable"),
            500: ("route-internal", "internal route failure"),
            504: ("deadline-exceeded", "deadline exceeded"),
        }[status]
        value = run()
        assert value == wire.RouteRefusalWire(status, code, message, fixture.REQUEST_ID, None)
        document = wire.render_refusal_document(value, fixture.REQUEST_ID, fixture.BYTE_CEILING)
        assert document.status == status
        assert json.loads(document.body) == dict(
            code=code, message=message, request_id=fixture.REQUEST_ID,
        )

    pin, = pins
    assert pin.state == "CLOSED"
    if pair is not None:
        assert releases == [pair] and pair.original._closed and pair.derived._closed
    assert address_owner.remaining == 2 and address_owner._entries == {}
    assert admission.operation.admission._invalid is (fault == "changed-policy")
    assert unavailable == ([] if fault in {"subclass", "same-message"} else [ScopeUnavailableError])
    for witness in (*witnesses, generator, dispatch):
        witness.assert_not_called()
