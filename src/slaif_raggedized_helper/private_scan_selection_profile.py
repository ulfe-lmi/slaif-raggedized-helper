"""Bind a prepared scan profile to the operator's independent visual selection."""

from dataclasses import replace
from math import isfinite
from time import monotonic

from .private_scan_profile import ScanProfile
from .private_scan_selection import ScanSelection, _hold_scan_selection

_FAILURE = "private selected scan profile refused"


def _live(end: float) -> bool:
    return type(end) is float and isfinite(end) and 0 < end - monotonic() <= 30


def _hold_layout_review(owner):
    """Pin one approval's review across ownership transfers."""
    if not hasattr(type(owner), "layout_review"):
        # Literal-only owners on the pre-layout base have no review field.
        return lambda candidate: not hasattr(type(candidate), "layout_review")

    from .private_scan_profile import _pin_layout_review

    review_matches = _pin_layout_review(owner.layout_review)

    def matches(candidate):
        return review_matches(owner.layout_review) and review_matches(candidate.layout_review)

    return matches


def guard_selected_profile(
    profile: ScanProfile, selection: ScanSelection, *, end: float,
) -> ScanProfile:
    """Recheck the full visual roster under each operation's original end.

    The independent pin and generation are captured at setup. Eligibility and
    accounting remain with the prepared profile's callbacks. A completed result
    is accounted before checking whether the independent review still permits
    release. The opt-in layout callbacks are checked on both sides of each
    decision. This guard supplies no reader authority or native membership.
    """
    try:
        if type(profile) is not ScanProfile or type(selection) is not ScanSelection:
            raise ValueError
        review = getattr(profile, "layout_review", None)
        original_review_matches = _hold_layout_review(profile)
        pages, inventory = profile.pages, profile.inventory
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

        def profile_matches() -> bool:
            return (
                profile.pages is pages and guarded.pages is pages
                and profile.inventory is inventory and guarded.inventory is inventory
                and observer_matches()
                and original_review_matches(profile) and guarded_review_matches(guarded)
            )

        def current(cutoff: float) -> bool:
            return (
                _live(cutoff) and profile_matches()
                and held_current(cutoff) is True and profile_matches() and _live(cutoff)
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

        review_options = {}
        if review is not None:
            from .private_scan_serving import LayoutReview, _pin_choices
            from .private_visual_lookup import _pin_reviewed_pages

            def guard_layout(callback, *, group):
                def decide(page, question, value, cutoff):
                    try:
                        page_matches = _pin_reviewed_pages((page,))
                        choices = value if group else (value,)
                        if type(question) is not str or type(choices) is not tuple:
                            raise ValueError
                        choices_match = _pin_choices(choices)
                        if (
                            current(cutoff) and page_matches() and choices_match()
                            and page in pages
                        ):
                            accepted = callback(page, question, value, cutoff)
                            if current(cutoff) and page_matches() and choices_match():
                                return accepted is True
                    except Exception:
                        pass
                    raise ValueError(_FAILURE) from None

                return decide

            review_options["layout_review"] = LayoutReview(
                guard_layout(review.approve_choices, group=True),
                guard_layout(review.approve_answer, group=False),
            )

        guarded = replace(
            profile,
            authorize=guard(profile.authorize),
            allow_image=guard(profile.allow_image),
            approve_citation=guard(profile.approve_citation),
            record_usage=record_usage,
            record_result=record_result,
            **review_options,
        )
        guarded_review_matches = _hold_layout_review(guarded)
        if current(end):
            return guarded
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
