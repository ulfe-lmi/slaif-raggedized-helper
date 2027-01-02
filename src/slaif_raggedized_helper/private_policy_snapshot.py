"""Reconstruct retained policy and bind grants without observing time or selection.

The exposed records can change independently. Re-admit the entire policy
before using its rules, then compare the detached grants again at each
caller's final observation. Callers supply their own refusal class and
existing collaborators so the same checks apply at both boundaries.
"""


def validated_restrictions(restrictions, raw_lexical_search, refused):
    if restrictions is None:
        return None
    try:
        _grants, snapshot = raw_lexical_search._authority(None, restrictions)
    except Exception:
        raise refused() from None
    return snapshot


def bounded_admission(value, raw_lexical_search, refused):
    try:
        snapshot, _ = raw_lexical_search._authority(value, None)
    except Exception:
        raise refused() from None
    return snapshot


def admitted_principal_grants(policy, principal_id, supplied_policy, refused):
    if type(policy) is not supplied_policy.SuppliedPolicy:
        raise refused()
    for admitted in policy.principals:
        if admitted.principal_id == principal_id:
            return admitted.grants
    raise refused()


def isolated_policy_snapshot(admission, supplied_policy, refused):
    try:
        principals = tuple(
            supplied_policy.PrincipalSpec(
                admitted.principal_id, admitted.verifier, admitted.operations, admitted.grants
            )
            for admitted in admission.policy.principals
        )
        documents = tuple(
            supplied_policy.DocumentRule(admitted.document_id, admitted.admitted)
            for admitted in admission.policy.documents
        )
        snapshot = supplied_policy.admit_policy(principals, documents)
    except Exception:
        raise refused() from None
    if snapshot.policy_id != admission.policy_id:
        raise refused()
    return snapshot


def bound_grants(admission, anchor_snapshot, _bounded_admission, refused):
    candidate = _bounded_admission(admission.grants)
    if candidate is None or candidate != anchor_snapshot:
        raise refused()
    return candidate
