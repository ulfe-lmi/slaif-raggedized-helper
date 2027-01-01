"""Private in-memory lexical scoring for already approved visual page texts.

The caller supplies literal LF-joined page text and owns scope, provenance,
authorization, sorting and release. This seam returns input ordinals and
positive scores only. It opens no store and builds no persistent index.
"""

from importlib.metadata import version
from math import isfinite
from time import monotonic

from . import raw_lexical_search, technical_analyzer

_FAILURE = "private visual page ranking refused"
_BACKEND = (("bm25s", "0.2.14"), ("numpy", "2.5.4"), ("scipy", "1.18.1"))


def _remaining(end: float) -> float:
    remaining = end - monotonic()
    if not 0 < remaining <= 30:
        raise ValueError
    return remaining


def _terms(text: str, end: float) -> list[str]:
    milliseconds = min(5000, int(_remaining(end) * 1000))
    if milliseconds < 1:
        raise ValueError
    analysis = technical_analyzer.analyze(
        text, technical_analyzer.Policy(deadline_ms=milliseconds),
    )
    _remaining(end)
    return [term.text for term in analysis.terms]


def rank_page_texts(
    query: str, texts: tuple[str, ...], *, end: float,
) -> tuple[tuple[int, float], ...]:
    """Score bounded page texts under one cooperative absolute deadline."""
    try:
        if type(end) is not float or not isfinite(end):
            raise ValueError
        _remaining(end)
        if (
            type(query) is not str or not 1 <= len(query) <= 8192
            or not query.strip() or len(query.encode("utf-8")) > 32768
            or type(texts) is not tuple or not 1 <= len(texts) <= 32
        ):
            raise ValueError
        for text in texts:
            _remaining(end)
            if (
                type(text) is not str or not 1 <= len(text) <= 8448
                or not text.strip() or len(text.encode("utf-8")) > 8448
            ):
                raise ValueError

        query_terms = _terms(query, end)
        if len(query_terms) > 2048:
            raise ValueError
        token_rows = []
        vocabulary = set()
        total_terms = 0
        for text in texts:
            tokens = _terms(text, end)
            total_terms += len(tokens)
            if total_terms > 200000:
                raise ValueError
            vocabulary.update(tokens)
            if len(vocabulary) > 100000:
                raise ValueError
            token_rows.append(tokens)

        query_set = set(query_terms)
        _remaining(end)
        if not query_set.intersection(vocabulary):
            return ()

        for package, expected in _BACKEND:
            _remaining(end)
            if version(package) != expected:
                raise ValueError
        import bm25s
        import numpy as np

        _remaining(end)
        scorer = bm25s.BM25(
            method="lucene", idf_method="lucene", k1=1.5, b=0.75,
            delta=0.5, dtype="float32", int_dtype="int32", backend="numpy",
        )
        if (
            scorer.method, scorer.idf_method, scorer.k1, scorer.b, scorer.delta,
            scorer.dtype, scorer.int_dtype, scorer.backend,
        ) != ("lucene", "lucene", 1.5, 0.75, 0.5, "float32", "int32", "numpy"):
            raise ValueError
        _remaining(end)
        raw_lexical_search._index(scorer, token_rows)
        _remaining(end)
        if scorer.scores["num_docs"] != len(texts):
            raise ValueError
        scores = raw_lexical_search._score(scorer, query_terms)
        _remaining(end)
        if (
            type(scores) is not np.ndarray or scores.dtype != np.dtype("float32")
            or scores.shape != (len(texts),) or not bool(np.isfinite(scores).all())
        ):
            raise ValueError

        matches = []
        for index, tokens in enumerate(token_rows):
            _remaining(end)
            if query_set.intersection(tokens):
                score = float(scores[index])
                if score <= 0:
                    raise ValueError
                matches.append((index, score))
        result = tuple(matches)
        _remaining(end)
        return result
    except Exception:
        pass
    raise ValueError(_FAILURE) from None
