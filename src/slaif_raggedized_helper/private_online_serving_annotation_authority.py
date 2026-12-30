"""Checked private input for serving's annotation plan authority.

The approved UTF-8 JSON object has exactly six members:

- `schema` is the integer 1.
- `grants` has `schema_version` (integer 1) and the required string arrays
  `corpora`, `versions`, and `labels`.
- `restrictions` is null or an object with `schema_version` (integer 1)
  and optional `corpora` and `versions` string arrays. A missing or null
  array leaves that dimension unrestricted. An empty array narrows it to
  the empty set. A restrictions object remains distinct from top-level null.
- `template_id` is the supported annotation template ID.
- `policy` is a plan digest in the form `sha256:` plus 64 lowercase hex
  characters. `runtime` is null or a digest of the same form.

All objects have unique members. Each scope array has at most 128 entries.
The checked private file is limited to 64 KiB and pinned by an independently
approved bare lowercase SHA-256 digest of its exact bytes. The caller owns
approval. The plan policy digest is separate from the online policy epoch.

The startup caller, including an installed caller, supplies the approved
fields and binds its original absolute monotonic end for startup observations.
Connection dispatch gives search, answer and retained-span operations fresh
observers bound to their own original ends. Each observer checks the same
approved file and returns its annotation policy digest. The checked reader
applies its 30-second remaining-time limit to every read.
"""

from collections.abc import Callable
from dataclasses import dataclass
from hashlib import sha256
import json

from . import context_command_input as commands
from . import private_evaluate_input_file as checked_file
from .context_generation import ANNOTATION_TEMPLATE_ID_V1
from .private_online_serving_owner_inventory import _PLAN_DIGEST
from .private_online_serving_plan import ServingPlanReference
from .provenance_records import Grants, Restrictions
from .qualification.parity_io import _depth_check

__all__ = [
    "ApprovedServingAnnotationAuthority",
    "ServingAnnotationAuthorityRefused",
    "read_approved_serving_annotation_authority",
]

_MAX_BYTES = 64 * 1024
_FIELDS = {"schema", "grants", "restrictions", "template_id", "policy", "runtime"}


class ServingAnnotationAuthorityRefused(ValueError):
    """Fixed refusal of an unavailable or changed annotation authority."""

    def __init__(self) -> None:
        super().__init__("private serving annotation authority refused")


@dataclass(frozen=True, repr=False, slots=True)
class ApprovedServingAnnotationAuthority:
    """Private checked grants, restrictions and annotation plan identities."""

    grants: Grants
    restrictions: Restrictions | None
    template_id: str
    policy: str
    runtime: str | None
    _path: str
    _expected_sha256: str

    def bind(self, end: float) -> Callable[[], str]:
        """Bind a zero-argument policy observation to the caller's original end."""
        return _BoundAnnotationPolicyObservation(self, end)


@dataclass(frozen=True, repr=False, slots=True, eq=False)
class _BoundAnnotationPolicyObservation:
    """Recheck the original annotation approval when called.

    The checked plan's startup binding carries the Gateway and rerank file
    references to the connection boundary for later use there. Operation
    bindings carry only the annotation approval and their own end.
    """

    _approved: ApprovedServingAnnotationAuthority
    _end: float
    _current_references: tuple[ServingPlanReference, ServingPlanReference] | None = None

    def __repr__(self) -> str:
        return "_BoundAnnotationPolicyObservation(<redacted>)"

    def __call__(self) -> str:
        current = read_approved_serving_annotation_authority(
            self._approved._path, self._approved._expected_sha256, self._end,
        )
        if current is None:
            raise ServingAnnotationAuthorityRefused() from None
        return current.policy


def _bind_operation_policy_observation(
    observation: Callable[[], str] | None, end: float,
) -> Callable[[], str] | None:
    """Give the exact approved observer a fresh binding without observing it."""
    if type(observation) is _BoundAnnotationPolicyObservation:
        return _BoundAnnotationPolicyObservation(observation._approved, end)
    return observation


def read_approved_serving_annotation_authority(
    path: str,
    expected_sha256: str,
    end: float,
) -> ApprovedServingAnnotationAuthority | None:
    """Admit one exact approved declaration under the supplied startup end.

    An ordinary refusal returns None. Interruptions propagate unchanged.
    """
    try:
        if type(expected_sha256) is not str or _PLAN_DIGEST.fullmatch(expected_sha256) is None:
            return None
        raw = checked_file._read_checked(path, end, _MAX_BYTES, ServingAnnotationAuthorityRefused)
        if sha256(raw).hexdigest() != expected_sha256:
            return None

        decoded = raw.decode("utf-8", "strict")
        _depth_check(decoded)
        record = json.loads(
            decoded,
            object_pairs_hook=commands._object_pairs,
            parse_int=commands._int_token,
            parse_float=commands._float_token,
            parse_constant=commands._constant_token,
        )
        if (type(record) is not dict or record.keys() != _FIELDS
                or type(record["schema"]) is not int or record["schema"] != 1
                or type(record["template_id"]) is not str
                or record["template_id"] != ANNOTATION_TEMPLATE_ID_V1
                or not commands._digest(record["policy"])
                or (record["runtime"] is not None and not commands._digest(record["runtime"]))):
            return None

        approved = ApprovedServingAnnotationAuthority(
            grants=commands._admit_grants(record["grants"]),
            restrictions=commands._admit_restrictions(record["restrictions"]),
            template_id=record["template_id"],
            policy=record["policy"],
            runtime=record["runtime"],
            _path=path,
            _expected_sha256=expected_sha256,
        )
        commands._check_end(end)
        return approved
    except Exception:
        return None
    finally:
        path = expected_sha256 = raw = decoded = record = approved = None
