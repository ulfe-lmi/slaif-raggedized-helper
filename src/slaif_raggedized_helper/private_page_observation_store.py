"""Private Derived Store retention and authorized reopen of a page observation.

The operator owns explicit retention approval, current original and derived-review
rights, verified producer and scope pins, and the trusted manifest locator. The
operator also owns serialized dispatch for each work key, the writable store and
its close, the legacy publish timeout, and reconciliation after ambiguous
publication. A manifest digest is only a locator. This module does no inference,
replay, promotion or indexing.
"""

from collections.abc import Callable
from copy import deepcopy
import json
from math import isfinite
from time import monotonic

from . import derived_store
from .private_page_observation_record import (
    PageWork,
    decode_observation,
    encode_observation,
    page_work_key,
)
from .private_page_transcription import PageObservation
from .private_policy_capture import _root_path_ok

_FAILURE = "private page observation store refused"
_MEMBER = "transcription"


def publish_observation(
    store: derived_store.Store, work: PageWork, observation: PageObservation,
) -> str:
    """Publish one approved observation using the operator-held writable store."""
    try:
        if (
            type(store) is not derived_store.Store
            or store._existing is not False
            or store._closed is not False
        ):
            raise ValueError
        metadata, member = encode_observation(work, observation)
        return store.publish(metadata, (derived_store.Member(_MEMBER, member),))
    except Exception:
        pass
    raise ValueError(_FAILURE) from None


def read_observation(
    root: str,
    manifest_id: str,
    work: PageWork,
    *,
    authorize: Callable[[PageWork, float], bool],
    end: float,
) -> PageObservation:
    """Verify a pinned record with current original and derived-review authority.

    The trusted, cooperative callback checks the same approved work and receives
    the original absolute end on both calls. The store is opened only after
    authorization and must close cleanly before the final authorization.
    """
    try:
        if (
            not _root_path_ok(root)
            or type(manifest_id) is not str
            or not derived_store.HEX.fullmatch(manifest_id)
            or type(work) is not PageWork
            or not callable(authorize)
            or type(end) is not float
            or not isfinite(end)
            or not 0 < end - monotonic() <= 30
        ):
            raise ValueError
        work_key = page_work_key(work)
        approved_work = deepcopy(work)
        if page_work_key(approved_work) != work_key:
            raise ValueError

        def current_authority() -> bool:
            return (
                monotonic() < end and page_work_key(work) == work_key and monotonic() < end
                and authorize(work, end) is True and monotonic() < end
                and page_work_key(work) == work_key and monotonic() < end
            )

        if not current_authority():
            raise ValueError
        with derived_store.Store._open_existing(root, end=end) as store:
            if not monotonic() < end:
                raise ValueError
            snapshot = store.load(manifest_id)
            if not monotonic() < end or len(snapshot.members) != 1:
                raise ValueError
            member, = snapshot.members
            if member.name != _MEMBER:
                raise ValueError
            metadata = derived_store._encode(json.loads(snapshot.manifest)["metadata"])
            if not monotonic() < end:
                raise ValueError
            observation = decode_observation(approved_work, metadata, member.data)
        if current_authority():
            return observation
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
