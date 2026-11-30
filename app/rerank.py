"""Cross-encoder reranker: bge-reranker-v2-m3.

Embedding (bi-encoder) soruyu ve parçayı AYRI ayrı vektöre çevirir, sonra benzerliğe bakar.
Reranker (cross-encoder) soru + parçayı TEK girdi olarak birlikte okur ve bir alaka puanı verir.
Daha isabetli ama her aday için modeli yeniden çalıştırır, bu yüzden sadece ilk N adaya uygulanır.

Kurulum (torch + transformers ayrı grupta, temel kurulumu şişirmesin):
  uv run --group rerank python -m scripts.run_eval --name X --retriever dense_rerank
"""
from __future__ import annotations

from functools import lru_cache
from typing import Callable

MODEL = "BAAI/bge-reranker-v2-m3"
MAX_LEN = 512   # soru + parça toplam token sınırı (fazlası kesilir)
BATCH = 8

Scorer = Callable[[str, list[str]], list[float]]


@lru_cache(maxsize=1)
def _load():
    try:
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
    except ImportError as e:  # pragma: no cover
        raise RuntimeError("Reranker için: uv run --group rerank ...") from e
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL).to(device).eval()
    return torch, tok, model, device


def model_scores(question: str, docs: list[str]) -> list[float]:
    torch, tok, model, device = _load()
    out: list[float] = []
    with torch.no_grad():
        for i in range(0, len(docs), BATCH):
            pairs = [[question, d] for d in docs[i:i + BATCH]]
            enc = tok(pairs, padding=True, truncation=True, max_length=MAX_LEN, return_tensors="pt").to(device)
            out += model(**enc).logits.view(-1).float().cpu().tolist()
    return out


def rerank(question: str, items: list[dict], text: Callable[[dict], str],
           scorer: Scorer = model_scores) -> list[dict]:
    """Adayları reranker puanına göre yeniden sıralar. Eşit puanda ilk sıra korunur."""
    if not items:
        return []
    scores = scorer(question, [text(it) for it in items])
    order = sorted(range(len(items)), key=lambda i: (-scores[i], i))
    return [items[i] for i in order]
