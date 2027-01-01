"""Bind a prepared scan profile to the operator's independent visual selection."""

from dataclasses import replace
from math import isfinite
from time import monotonic

from .private_scan_profile import ScanProfile
from .private_scan_selection import ScanSelection, _hold_scan_selection

_FAILURE = "private selected scan profile refused"


def _live(end: float) -> bool:
    return type(end) is float and isfinite(end) and 0 < end - monotonic() <= 30


def guard_selected_profile(
    profile: ScanProfile, selection: ScanSelection, *, end: float,
) -> ScanProfile:
    """Recheck the full visual roster under each operation's original end.

    The independent pin and generation are captured at setup. Eligibility and
    accounting remain with the prepared profile's callbacks. A completed result
    is accounted before checking whether the independent review still permits
    release. This guard supplies no reader authority or native membership.
    """
    try:
        if type(profile) is not ScanProfile or type(selection) is not ScanSelection:
            raise ValueError
        pages = profile.pages
        pinned = replace(selection)
        account = profile.record_usage
        record_result = profile.record_result
        if record_result is not None and not callable(record_result):
            raise ValueError
        if not all(map(callable, (
            profile.authorize, profile.allow_image, profile.approve_citation, account,
        ))):
            raise ValueError

        if not _live(end):
            raise ValueError
        held_current = _hold_scan_selection(pinned, pages, end=end)

        def observer_matches() -> bool:
            return (profile.record_result is record_result
                    and guarded.record_result is record_result)

        def current(cutoff: float) -> bool:
            return (
                _live(cutoff)
                and guarded.pages is pages and observer_matches()
                and held_current(cutoff) is True
                and guarded.pages is pages and observer_matches()
                and _live(cutoff)
            )

        def guard(callback):
            def decide(value, question, cutoff):
                try:
                    if current(cutoff):
                        accepted = callback(value, question, cutoff)
                        return current(cutoff) and accepted is True
                except Exception:
                    pass
                return False

            return decide

        def record_usage(request_id, status, usage, cutoff):
            try:
                accepted = account(request_id, status, usage, cutoff)
                return current(cutoff) and accepted is True
            except Exception:
                return False

        guarded = replace(
            profile,
            authorize=guard(profile.authorize),
            allow_image=guard(profile.allow_image),
            approve_citation=guard(profile.approve_citation),
            record_usage=record_usage,
            record_result=record_result,
        )
        if current(end):
            return guarded
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
