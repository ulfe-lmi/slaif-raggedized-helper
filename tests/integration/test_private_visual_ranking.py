"""Private in-memory visual page scoring with the pinned lexical backend."""

from time import monotonic
from types import SimpleNamespace

import numpy as np
import pytest

from slaif_raggedized_helper import private_visual_ranking as ranking

_FAILURE = "private visual page ranking refused"


def _rank(query, texts, **kwargs):
    return ranking.rank_page_texts(query, texts, **({"end": monotonic() + 10.0} | kwargs))


def _refused(query, texts, **kwargs):
    with pytest.raises(ValueError) as caught:
        _rank(query, texts, **kwargs)
    assert caught.value.args == (_FAILURE,)
    assert caught.value.__cause__ is caught.value.__context__ is None


def _unexpected(*args, **kwargs):
    pytest.fail("the bounded fixture reached an unexpected scorer operation")


def test_actual_scoring_preserves_page_indices_and_ties():
    standard = "Živjo, tlak: 2.50 bar\nčrpalka P-21"
    texts = ("Nepovezano besedilo", standard, "tlak " * 22, standard)
    first = _rank("TLAK črpalka 2.50", texts)
    assert first == _rank("TLAK črpalka 2.50", texts)
    assert tuple(index for index, _ in first) == (1, 2, 3)
    assert all(type(index) is int and type(score) is float and score > 0
               for index, score in first)
    assert first[0][1] == first[2][1]


@pytest.mark.parametrize(("query", "pages", "expected"), [
    ("črpalka", ("rinçage", "ČRPALKA: P-21", "sestava"), (1,)),
    ("RAVEN", ("37 L/min\nRAVEN", "37 L/minRAVEN"), (0,)),
    ("©", ("Črpalka ©", "Črpalka ®"), (0,)),
    ("2.50", ("2.50 bar", "3.75 bar"), (0,)),
])
def test_existing_analyzer_preserves_technical_and_multilingual_matches(query, pages, expected):
    assert tuple(index for index, _ in _rank(query, pages)) == expected


def test_no_overlap_does_not_index_or_score(monkeypatch):
    monkeypatch.setattr(ranking.raw_lexical_search, "_index", _unexpected)
    monkeypatch.setattr(ranking.raw_lexical_search, "_score", _unexpected)
    assert _rank("absent", ("RAVEN", "črpalka")) == ()


class Substring(str):
    pass


@pytest.mark.parametrize(("query", "texts"), [
    ("", ("text",)), (" \n ", ("text",)), (b"text", ("text",)),
    ("x" * 8193, ("text",)), ("\ud800", ("text",)), (Substring("text"), ("text",)),
    ("x", ()), ("x", ("x",) * 33), ("x", ["x"]), ("x", ("   ",)),
    ("x", (b"x",)), ("x", ("x", "\ud800")), ("x", ("é" * 4225,)),
    ("x", (Substring("x"),)), ("x", ("x" * 8449,)),
])
def test_bounded_inputs_refuse_before_analysis(query, texts, monkeypatch):
    monkeypatch.setattr(ranking.technical_analyzer, "analyze", _unexpected)
    _refused(query, texts)


@pytest.mark.parametrize("end", [120, 100.0, 130.01, float("inf"), float("nan")])
def test_invalid_end_refuses_before_work(end, monkeypatch):
    monkeypatch.setattr(ranking, "monotonic", lambda: 100.0)
    monkeypatch.setattr(ranking.technical_analyzer, "analyze", _unexpected)
    _refused("a", ("a",), end=end)


def test_exact_page_count_and_utf8_limit_are_admitted():
    text = "é " * 2816
    assert len(text.encode()) == 8448
    results = _rank("É", (text,) + ("unrelated",) * 31)
    assert len(results) == 1 and results[0][0] == 0


def test_query_term_limit_with_actual_analyzer(monkeypatch):
    monkeypatch.setattr(ranking.raw_lexical_search, "_index", _unexpected)
    assert _rank("a " * 2048, ("b",)) == ()
    _refused("a " * 2049, ("a",))


@pytest.mark.parametrize("kind", ["terms", "vocabulary"])
def test_aggregate_term_and_vocabulary_limits_precede_index(monkeypatch, kind):
    monkeypatch.setattr(ranking.raw_lexical_search, "_index", _unexpected)
    if kind == "terms":
        one = SimpleNamespace(text="x")
        batches = {"a": (one,) * 100000, "b": (one,) * 100000, "c": (one,)}
        fails = ("a", "b", "c")
        fits = ("a", "b")
    else:
        vocabulary = tuple(SimpleNamespace(text=f"term{n}") for n in range(100000))
        batches = {"a": vocabulary, "b": (SimpleNamespace(text="additional"),)}
        fails = ("a", "b")
        fits = ("a",)

    def analyze(text, policy):
        return SimpleNamespace(terms=batches.get(text, (SimpleNamespace(text="query"),)))

    monkeypatch.setattr(ranking.technical_analyzer, "analyze", analyze)
    assert _rank("query", fits) == ()
    _refused("query", fails)


@pytest.mark.parametrize("scores", [
    [1.0, 0.0], np.array([1.0, 0.0], dtype="float64"),
    np.array([[1.0, 0.0]], dtype="float32"), np.array([1.0], dtype="float32"),
    np.array([1.0, np.nan], dtype="float32"), np.array([np.inf, 0.0], dtype="float32"),
    np.array([0.0, 0.0], dtype="float32"), np.array([-1.0, 0.0], dtype="float32"),
])
def test_bad_backend_scores_refuse_without_content(scores, monkeypatch):
    monkeypatch.setattr(ranking.raw_lexical_search, "_score", lambda *_: scores)
    _refused("needle", ("needle", "unrelated"))


@pytest.mark.parametrize("phase", ["analyze", "index", "score"])
def test_expiry_after_work_withholds_results(monkeypatch, phase):
    end = 101.0
    now = 100.0
    monkeypatch.setattr(ranking, "monotonic", lambda: now)
    module, name = {
        "analyze": (ranking.technical_analyzer, "analyze"),
        "index": (ranking.raw_lexical_search, "_index"),
        "score": (ranking.raw_lexical_search, "_score"),
    }[phase]
    real = getattr(module, name)

    def finish_late(*args):
        nonlocal now
        result = real(*args)
        now = end
        return result

    monkeypatch.setattr(module, name, finish_late)
    _refused("needle", ("needle", "different"), end=end)


@pytest.mark.parametrize("fault_type", [OSError, KeyboardInterrupt, SystemExit])
def test_scorer_fault_has_fixed_refusal_or_keeps_interruption(monkeypatch, fault_type):
    fault = fault_type("synthetic-non-authoritative-marker")

    def fail(*args):
        raise fault

    monkeypatch.setattr(ranking.raw_lexical_search, "_score", fail)
    if fault_type is OSError:
        _refused("needle", ("needle",))
    else:
        with pytest.raises(fault_type) as caught:
            _rank("needle", ("needle",))
        assert caught.value is fault


def test_pinned_backend_version_is_required_before_index(monkeypatch):
    monkeypatch.setattr(ranking, "version", lambda name: "0")
    monkeypatch.setattr(ranking.raw_lexical_search, "_index", _unexpected)
    _refused("needle", ("needle",))
