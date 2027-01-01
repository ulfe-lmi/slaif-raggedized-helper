"""One attributed receipt on the guarded Gateway page observation path."""

from functools import partial

import pytest

from slaif_raggedized_helper import private_page_transcription as transcription
from slaif_raggedized_helper.schema import CompletionOutcome, UsageMetrics
from test_private_page_observation_journey import (
    _exercise,
    _ID,
    _LINES,
    _USAGE,
    page,  # noqa: F401
)


def _with_receipt(fixture, monkeypatch, callback, *, case, usage=_USAGE):
    monkeypatch.setattr(
        transcription, "observe_page",
        partial(transcription.observe_page, record_result=callback),
    )
    return _exercise(fixture, monkeypatch, case=case, usage=usage)


@pytest.mark.parametrize("usage", [_USAGE, None], ids=["zero-cache-count", "absent-usage"])
def test_attributed_receipt_precedes_parse_and_release(page, monkeypatch, usage):  # noqa: F811
    receipts = []
    parser = transcription.parse_page_transcription

    def record(*receipt):
        receipts.append(receipt)
        witness.events.append(("receipt", receipt[-1], True))
        return True

    def parse(text):
        assert len(receipts) == 1
        return parser(text)

    monkeypatch.setattr(transcription, "parse_page_transcription", parse)
    witness = _with_receipt(page, monkeypatch, record, case="success", usage=usage)
    result = witness.run()
    assert result.transcription.lines == _LINES
    expected = UsageMetrics(input_tokens=31, cache_hit_tokens=0) if usage is not None else None
    assert len(witness.posts) == len(receipts) == 1
    cutoff = witness.posts[0][2]
    assert receipts == [(_ID, CompletionOutcome.TERMINAL, expected, cutoff)]
    assert result.usage == expected
    if expected is not None:
        assert receipts[0][2] is not result.usage
    assert witness.events[-3:] == [
        ("post", cutoff, True), ("receipt", cutoff, True), ("authorize", witness.end, True),
    ]


@pytest.mark.parametrize(("case", "outcome"), [
    ("bad-output", CompletionOutcome.TERMINAL),
    ("withdraw-during-post", CompletionOutcome.TERMINAL),
    ("unknown-completion", CompletionOutcome.UNKNOWN_COMPLETION),
])
def test_attributed_attempt_recorded_even_when_observation_refused(
    page, monkeypatch, case, outcome,  # noqa: F811
):
    receipts = []

    def record(*receipt):
        receipts.append(receipt)
        witness.events.append(("receipt", receipt[-1], True))
        return True

    witness = _with_receipt(page, monkeypatch, record, case=case)
    with pytest.raises(ValueError, match="^private page observation refused$"):
        witness.run()
    assert len(witness.posts) == len(receipts) == 1
    cutoff = witness.posts[0][2]
    usage = None if outcome is CompletionOutcome.UNKNOWN_COMPLETION else UsageMetrics(
        input_tokens=31, cache_hit_tokens=0,
    )
    assert receipts == [(_ID, outcome, usage, cutoff)]
    assert witness.events[-(2 if case == "withdraw-during-post" else 1)] == (
        "receipt", cutoff, True,
    )


@pytest.mark.parametrize(("case", "callback_valid", "posts"), [
    ("withdraw-during-budget", True, 0),
    ("success", False, 0),
    ("unrelated-result", True, 1),
])
def test_unattributed_result_does_not_notify(page, monkeypatch, case, callback_valid, posts):  # noqa: F811
    receipts = []
    if case == "unrelated-result":
        generate = transcription.GatewayGenerator.generate_guarded

        def unrelated(generator, *args, **kwargs):
            result = generate(generator, *args, **kwargs)
            return result.model_copy(update={"request_id": "unrelated-synthetic-request"})

        monkeypatch.setattr(transcription.GatewayGenerator, "generate_guarded", unrelated)

    def record(*receipt):
        receipts.append(receipt)
        return True

    callback = record if callback_valid else object()
    witness = _with_receipt(page, monkeypatch, callback, case=case)
    with pytest.raises(ValueError, match="^private page observation refused$"):
        witness.run()
    assert len(witness.posts) == posts and receipts == []
    if not callback_valid:
        assert witness.events == []


@pytest.mark.parametrize(("reply", "error"), [
    (False, None),
    (1, None),
    (None, OSError("synthetic receipt error")),
    (None, KeyboardInterrupt()),
])
def test_callback_controls_release_without_replay(page, monkeypatch, reply, error):  # noqa: F811
    receipts = []

    def record(*receipt):
        receipts.append(receipt)
        if error is not None:
            raise error
        return reply

    witness = _with_receipt(page, monkeypatch, record, case="success")
    if isinstance(error, KeyboardInterrupt):
        with pytest.raises(KeyboardInterrupt) as caught:
            witness.run()
        assert caught.value is error
    else:
        with pytest.raises(ValueError, match="^private page observation refused$") as caught:
            witness.run()
        assert caught.value.__cause__ is caught.value.__context__ is None
    assert len(witness.posts) == len(receipts) == 1
    assert witness.events[-1] == ("post", witness.posts[0][2], True)
