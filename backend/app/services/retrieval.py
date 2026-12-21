"""Lightweight retrieval over the scheme knowledge base (TF-IDF + cosine similarity).

The PPT proposes RAG with embeddings. This module is the dependency-free retrieval layer: it works
offline with no model download. To upgrade to dense embeddings later, keep the same interface
(`SchemeIndex(docs).query(text) -> {code: score}`) and swap the internals for e.g. sentence-transformers
or pgvector.
"""

import math
import re
from collections import Counter

_STOP = {
    "the", "a", "an", "and", "or", "of", "to", "in", "for", "on", "with", "is", "are", "i", "my", "me",
    "we", "our", "am", "be", "have", "has", "need", "want", "that", "this", "it", "at", "as", "by",
    "from", "would", "like", "get", "can", "will", "do",
}


def tokenize(text: str) -> list[str]:
    return [t for t in re.findall(r"\w+", (text or "").lower()) if t not in _STOP and len(t) > 1]


class SchemeIndex:
    def __init__(self, docs: dict[str, str]):
        self.codes = list(docs)
        self._tokens = {c: tokenize(t) for c, t in docs.items()}
        n = max(len(self.codes), 1)
        df: Counter = Counter()
        for toks in self._tokens.values():
            df.update(set(toks))
        self._idf = {t: math.log((1 + n) / (1 + d)) + 1.0 for t, d in df.items()}
        self._vecs = {c: self._vector(toks) for c, toks in self._tokens.items()}

    def _vector(self, tokens: list[str]) -> dict[str, float]:
        tf = Counter(tokens)
        vec = {t: (1 + math.log(c)) * self._idf.get(t, 0.0) for t, c in tf.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    def query(self, text: str) -> dict[str, float]:
        q = self._vector(tokenize(text))
        if not q:
            return {c: 0.0 for c in self.codes}
        return {c: sum(w * self._vecs[c].get(t, 0.0) for t, w in q.items()) for c in self.codes}
