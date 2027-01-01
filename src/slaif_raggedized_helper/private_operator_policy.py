"""Private export of admitted policy declarations to a trusted operator."""

from collections.abc import Callable
import hashlib

from . import supplied_policy

_ERROR = "policy stream failed"


def stream_policy(
    principals: tuple[supplied_policy.PrincipalSpec, ...],
    documents: tuple[supplied_policy.DocumentRule, ...],
    write: Callable[[bytes], int],
) -> str:
    """Stream canonical chunks to a trusted sink and return the policy ID.

    The sink receives policy material and must protect it. Each call accepts
    one immutable chunk and acknowledges its exact length as a built-in int.
    Acknowledgment is the sink's assertion, independent of durable storage.
    The external owner must discard any partial or unsuccessful output,
    including output from an interrupted call. Writes are never retried.
    """
    try:
        policy = supplied_policy.admit_policy(principals, documents)
        principal_rows = tuple(
            (item.principal_id, item.verifier, item.operations, item.grants)
            for item in policy.principals
        )
        document_rows = tuple(
            (item.document_id, item.admitted) for item in policy.documents
        )
        digest = hashlib.sha256()
        total = 0
        for chunk in supplied_policy._framed_payload(principal_rows, document_rows):
            total += len(chunk)
            if total > supplied_policy._MAX_MATERIAL_BYTES:
                break
            digest.update(chunk)
            written = write(chunk)
            if type(written) is not int or written != len(chunk):
                break
        else:
            if "sha256:" + digest.hexdigest() == policy.policy_id:
                return policy.policy_id
    except Exception:
        pass

    # Raise outside the handler to avoid retaining the caught exception.
    raise supplied_policy.PolicyError(_ERROR)
