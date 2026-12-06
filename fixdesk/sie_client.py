"""SIE (Superlinked Inference Engine) access with a deterministic local fallback.

ShopFloor FixDesk is built on SIE primitives:

- ``encode``  (model ``bge-m3``)      -> embeddings for fix-history matching
- ``score``   (reranker model)       -> reranking candidate past fixes
- ``generate``(guard model)          -> outgoing-message guard check

When ``SIE_API_KEY`` is set (free $20 participant credit from
console.superlinked.com), calls go to SIE Serverless via the official
``sie-sdk``. Without a key the agent still runs end-to-end on a local
TF-IDF implementation of the same primitives, so the workflow, the rule
engine, and the demo are fully testable offline. The active backend is
reported in every output record (``backend`` field) — nothing is hidden.
"""

import math
import os
import re
from collections import Counter

EMBED_MODEL = "bge-m3"
RERANK_MODEL = "bge-reranker-v2-m3"
GUARD_MODEL = "llama-guard-3-8b"

_TOKEN_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)?")


def tokenize(text):
    return _TOKEN_RE.findall(text.lower())


class LocalBackend:
    """TF-IDF implementation of the encode/score primitives."""

    name = "local-fallback (TF-IDF) — set SIE_API_KEY for SIE Serverless"

    def __init__(self, corpus):
        self._idf = {}
        docs = [tokenize(t) for t in corpus]
        n = max(len(docs), 1)
        df = Counter()
        for d in docs:
            df.update(set(d))
        for tok, c in df.items():
            self._idf[tok] = math.log((n + 1) / (c + 0.5)) + 1.0

    def encode(self, texts):
        vectors = []
        for text in texts:
            counts = Counter(tokenize(text))
            vec = {t: (1 + math.log(c)) * self._idf.get(t, 1.0) for t, c in counts.items()}
            norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
            vectors.append({t: v / norm for t, v in vec.items()})
        return vectors

    def score(self, query_text, doc_texts):
        q = self.encode([query_text])[0]
        return [cosine(q, d) for d in self.encode(doc_texts)]


def cosine(a, b):
    if isinstance(a, (list, tuple)):
        a = {i: v for i, v in enumerate(a)}
    if isinstance(b, (list, tuple)):
        b = {i: v for i, v in enumerate(b)}
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b.get(k, 0.0) for k, v in a.items())


class SIEBackend:
    """Live SIE Serverless backend via the official sie-sdk."""

    name = "SIE Serverless (sie-sdk)"

    def __init__(self, api_key):
        from sie_sdk import SIEClient  # imported lazily; only needed live

        self._client = SIEClient(api_key=api_key)

    def encode(self, texts):
        items = [{"text": t} for t in texts]
        result = self._client.encode(EMBED_MODEL, items)
        results = result if isinstance(result, list) else [result]
        vectors = []
        for r in results:
            vec = getattr(r, "dense_embedding", None) or getattr(r, "embedding", None)
            vectors.append(list(vec))
        return vectors

    def score(self, query_text, doc_texts):
        result = self._client.score(
            RERANK_MODEL, {"text": query_text}, [{"text": t} for t in doc_texts]
        )
        scores = getattr(result, "scores", None) or []
        return [float(s) for s in scores]


def get_backend(corpus):
    """Return the live SIE backend when a key is configured, else local."""
    api_key = os.environ.get("SIE_API_KEY")
    if api_key:
        try:
            return SIEBackend(api_key)
        except Exception:
            pass  # fall through to the local backend; mode is reported
    return LocalBackend(corpus)
