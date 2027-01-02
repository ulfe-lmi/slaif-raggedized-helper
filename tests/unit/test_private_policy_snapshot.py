"""Characterize both consumers at their existing in-memory policy boundaries."""

import hashlib
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from slaif_raggedized_helper import (
    policy_selection,
    private_online_query_authority as query,
    private_policy_pin_eligibility as pin,
    supplied_policy,
    supplied_policy_wire,
)
from slaif_raggedized_helper.provenance_records import Grants, Restrictions
from test_supplied_policy_wire import encode_policy


@pytest.fixture(params=[query, pin], ids=["query", "pin"])
def consumer(request):
    return request.param


@pytest.fixture
def view():
    # Only the fields consumed by the private helpers. Public entries require
    # a factory admission and are covered separately with actual readers.
    wire = encode_policy(
        [
            ("alpha", bytes(32), ("search",), (), (), ()),
            ("beta", b"b" * 32, ("sources:read",), ("č",), ("š",), ("ž",)),
        ],
        [("doc", ())],
    )
    policy = supplied_policy_wire.admit_policy_bytes(wire)
    return SimpleNamespace(
        policy=policy,
        policy_id="sha256:" + hashlib.sha256(wire).hexdigest(),
        grants=policy.principals[1].grants.model_copy(),
    )


def test_fresh_policy_and_principal(consumer, view):
    first = consumer._isolated_policy_snapshot(view)
    second = consumer._isolated_policy_snapshot(view)
    assert first == second == view.policy
    assert first is not second and first is not view.policy
    assert first.documents[0] is not view.policy.documents[0]
    grants = consumer._admitted_principal_grants(first, "beta")
    assert grants is first.principals[1].grants
    assert grants is not second.principals[1].grants
    assert grants is not view.policy.principals[1].grants
    assert (grants.corpora, grants.versions, grants.labels) == (("č",), ("š",), ("ž",))
    anchor = consumer._bounded_admission(grants)
    bound = consumer._bound_grants(view, anchor)
    assert bound == anchor == grants
    assert anchor is not grants and bound is not anchor and bound is not view.grants


def test_reconstruction_checks_actual_identity(consumer, view):
    original = consumer._isolated_policy_snapshot(view)
    # The exposed value changes while both recorded identities stay fixed.
    object.__setattr__(view.policy.principals[1].grants, "versions", ("other",))
    assert view.policy.policy_id == original.policy_id == view.policy_id
    assert original.principals[1].grants.versions == ("š",)
    with pytest.raises(consumer._Refused) as caught:
        consumer._isolated_policy_snapshot(view)
    assert type(caught.value) is consumer._Refused
    assert not caught.value.__suppress_context__


def test_reconstruction_failure_precedes_identity_comparison(consumer, view):
    view.policy = None
    del view.policy_id
    with pytest.raises(consumer._Refused) as caught:
        consumer._isolated_policy_snapshot(view)
    assert caught.value.__cause__ is None and caught.value.__suppress_context__
    assert isinstance(caught.value.__context__, AttributeError)
    view.policy = supplied_policy.admit_policy((), ())
    with pytest.raises(AttributeError):
        consumer._isolated_policy_snapshot(view)


def test_exact_policy_and_principal_required(consumer, view):
    class Derived(supplied_policy.SuppliedPolicy):
        pass

    derived = object.__new__(Derived)
    object.__setattr__(derived, "principals", view.policy.principals)
    with pytest.raises(consumer._Refused):
        consumer._admitted_principal_grants(derived, "beta")
    with pytest.raises(consumer._Refused):
        consumer._admitted_principal_grants(view.policy, "absent")


def test_exact_authority_types_and_empty_restrictions(consumer, view):
    class OtherGrants(Grants):
        pass

    class OtherRestrictions(Restrictions):
        pass

    empty = Restrictions(schema_version=1)
    assert consumer._validated_restrictions(None) is None
    result = consumer._validated_restrictions(empty)
    assert result == empty and result is not empty
    for check, value in (
        (consumer._validated_restrictions, OtherRestrictions(schema_version=1)),
        (consumer._bounded_admission, OtherGrants(**view.grants.model_dump())),
        (consumer._bounded_admission, empty),
        (consumer._validated_restrictions, view.grants),
    ):
        with pytest.raises(consumer._Refused) as caught:
            check(value)
        assert type(caught.value) is consumer._Refused
        assert caught.value.__cause__ is None and caught.value.__suppress_context__
        assert isinstance(caught.value.__context__, ValueError)


def test_detached_grants_revalidated_each_time(consumer, view, monkeypatch):
    check = Mock(wraps=consumer._bounded_admission)
    monkeypatch.setattr(consumer, "_bounded_admission", check)
    anchor = view.policy.principals[1].grants
    bound = consumer._bound_grants(view, anchor)
    check.assert_called_once_with(view.grants)
    object.__setattr__(view.grants, "labels", ())
    assert bound.labels == anchor.labels == ("ž",)
    with pytest.raises(consumer._Refused):
        consumer._bound_grants(view, anchor)
    view.grants = None
    with pytest.raises(consumer._Refused):
        consumer._bound_grants(view, None)
    assert check.call_count == 3


@pytest.mark.parametrize("generation", [b'NaN', b'1,"generation":1'])
def test_invalid_selection_wire(generation):
    wire = (
        b'{"generation":1,"kind":"slaif-current-policy-selection-v1","schema":1,'
        b'"wire_bytes":42,"wire_sha256":"' + b"0" * 64 + b'"}'
    )
    assert policy_selection.parse_policy_selection(wire).generation == 1
    with pytest.raises(policy_selection.PolicySelectionError):
        policy_selection.parse_policy_selection(wire.replace(b":1,", b":" + generation + b",", 1))


def test_refusal_classes_belong_to_distinct_consumers():
    assert query._Refused is not pin._Refused
    assert query._Refused.__module__ == query.__name__
    assert pin._Refused.__module__ == pin.__name__
