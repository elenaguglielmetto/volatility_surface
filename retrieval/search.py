"""Keyword search over slide chunks using BM25 (standard library only).

BM25 is the classic keyword-ranking formula used by search engines. A slide
scores higher when it contains the question's words, especially words that
are rare across the lecture (e.g. "bipower" beats "volatility"), and the
score is adjusted so long slides are not favoured just for being long.
"""

import math
import re
from collections import Counter

# Common English words that carry no topic information.
STOPWORDS = set("""
a about after all also an and any are as at be been being between both but by
can could did do does doing during each for from had has have how i if in into
is it its me more most my no not of on once only or other our out over own same
should so some such than that the their them then there these they this those
through to too under until up very was we were what when where which while who
whom why will with would you your use used using tell explain describe mean
""".split())

# LaTeX commands that only control layout; everything else (\sigma, \int, ...)
# is kept as a word so "sigma" in a question can match \sigma in a formula.
LATEX_LAYOUT = set("""
left right frac tfrac dfrac mathrm mathbb mathcal begin end aligned cdot le ge
xrightarrow quad qquad big bigg sqrt text
""".split())

# Abbreviations used in the lecture, expanded in the question so that
# "realized variance" also finds slides that only write RV, and vice versa.
ALIASES = {
    "rv": ["realized"],
    "realized": ["rv"],
    "realised": ["realized", "rv"],
    "qv": ["quadratic"],
    "quadratic": ["qv"],
    "bv": ["bipower"],
    "bipower": ["bv"],
    "intv": ["integrated"],
    "integrated": ["intv"],
    "iv": ["implied"],
    "black": ["bs"],
    "scholes": ["bs"],
    "bs": ["black", "scholes"],
}

# If the best slide contains fewer than half of the question's keywords, we
# warn that the lecture may not answer the question.
WEAK_MATCH_COVERAGE = 0.5


def stem(word):
    """Very light stemming: 'jumps' -> 'jump', 'volatilities' -> 'volatility'."""
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def tokenize(text):
    """Turn text (including LaTeX) into a list of lowercase keyword tokens."""
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    text = text.replace("\\&", "&")
    text = re.sub(r"(\w)&(\w)", r"\1\2", text)  # "B&S" -> "BS"
    text = re.sub(
        r"\\([a-zA-Z]+)",
        lambda m: " " if m.group(1) in LATEX_LAYOUT else f" {m.group(1)} ",
        text,
    )
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [stem(w) for w in words if len(w) > 1 and w not in STOPWORDS]


class BM25Index:
    """An in-memory BM25 index over a list of chunks."""

    def __init__(self, chunks, k1=1.5, b=0.75, title_weight=2):
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self.doc_terms = []
        for chunk in chunks:
            # Repeating the title gives words in the slide title extra weight.
            title = chunk.get("title") or chunk.get("heading") or ""
            tokens = tokenize(title) * title_weight + tokenize(chunk["text"])
            self.doc_terms.append(Counter(tokens))
        self.doc_len = [sum(c.values()) for c in self.doc_terms]
        self.avg_len = sum(self.doc_len) / len(self.doc_len)
        n = len(chunks)
        df = Counter(term for terms in self.doc_terms for term in terms)
        self.idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}

    def score(self, query_terms, i):
        terms, length = self.doc_terms[i], self.doc_len[i]
        total = 0.0
        for term in query_terms:
            tf = terms.get(term, 0)
            if tf:
                norm = tf + self.k1 * (1 - self.b + self.b * length / self.avg_len)
                total += self.idf[term] * tf * (self.k1 + 1) / norm
        return total

    def search(self, question, top_k=3):
        """Return the top_k chunks for a question, best first.

        Each result has:
          score    - BM25 relevance score (higher = more relevant; only
                     comparable between slides for the same question)
          coverage - share of the question's own keywords found on the slide
          matched  - which of those keywords were found
        """
        words = list(dict.fromkeys(tokenize(question)))
        expanded = list(words)
        for w in words:
            expanded += [a for a in ALIASES.get(w, []) if a not in expanded]

        results = []
        for i, chunk in enumerate(self.chunks):
            s = self.score(expanded, i)
            if s <= 0:
                continue
            terms = self.doc_terms[i]
            matched = [w for w in words
                       if w in terms or any(a in terms for a in ALIASES.get(w, []))]
            results.append({
                "chunk": chunk,
                "score": s,
                "coverage": len(matched) / len(words) if words else 0.0,
                "matched": matched,
            })
        results.sort(key=lambda r: r["score"], reverse=True)
        return results[:top_k], words
