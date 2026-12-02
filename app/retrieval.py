"""Arama yöntemleri. Hepsi aynı imzayı taşır: (soru, n, koleksiyon) -> payload listesi (sıralı).

- dense  : bge-m3 vektörü ile Qdrant'ta cosine benzerliği (anlam)
- bm25   : anahtar kelime (rank-bm25, Okapi). Kelimeler olduğu gibi.
- bm25_f5: BM25 + kelimeleri ilk 5 harfe kesme (F5 stemming). Türkçe sondan eklemeli:
           "kurulun", "kurulu", "kurulca" -> "kurul"; "başvurusu", "başvurunun" -> "başvu".
           Türkçe bilgi erişiminde bilinen ucuz bir kök bulma yaklaşımı. Sınırı: kısa
           köklerde işe yaramaz ("üyeden" -> "üyede", "üyesi" -> "üyesi" ayrı kalır).
- hybrid : dense + bm25_f5 listelerini RRF ile birleştirir.
- dense_rerank / hybrid_rerank: ilk RERANK_DEPTH adayı cross-encoder ile yeniden sıralar
           (app/rerank.py, torch gerekir: uv run --group rerank ...).
"""
from __future__ import annotations

import json
from functools import lru_cache

from rank_bm25 import BM25Okapi

from app.config import chunks_path_for, settings
from app.text import tokenize, tr_upper

RRF_K = 60       # RRF sabiti (literatürdeki standart değer)
FUSE_DEPTH = 50  # her listeden kaç sonuç birleştirmeye girer
RERANK_DEPTH = 20  # reranker'a kaç aday girer (ölçüm DEPTH'iyle aynı: dense'in bulduğu küme değişmez)


@lru_cache(maxsize=4)
def load_chunks(collection: str) -> list[dict]:
    with open(chunks_path_for(collection), encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def _doc_text(c: dict) -> str:
    # Dense ile aynı metin: kaynak + madde etiketi de aranabilir olsun ("4734 madde 21").
    return f"{c['source']} {c['madde']}\n{c['text']}"


def f5(tokens: list[str]) -> list[str]:
    return [t[:5] for t in tokens]


# ---------- dense ----------

def dense(question: str, n: int, collection: str | None = None) -> list[dict]:
    from qdrant_client import QdrantClient

    from app.embed import embed

    client = QdrantClient(url=settings.qdrant_url)
    hits = client.query_points(collection or settings.collection, query=embed([question])[0], limit=n).points
    return [h.payload for h in hits]


# ---------- BM25 ----------

@lru_cache(maxsize=8)
def _bm25_index(collection: str, stem: bool) -> tuple[BM25Okapi, list[dict]]:
    chunks = load_chunks(collection)
    docs = [tokenize(_doc_text(c)) for c in chunks]
    return BM25Okapi([f5(d) if stem else d for d in docs]), chunks


def _bm25(question: str, n: int, collection: str | None, stem: bool) -> list[dict]:
    index, chunks = _bm25_index(collection or settings.collection, stem)
    q = tokenize(question)
    scores = index.get_scores(f5(q) if stem else q)
    order = sorted(range(len(chunks)), key=lambda i: -scores[i])[:n]
    return [chunks[i] for i in order if scores[i] > 0]


def bm25(question: str, n: int, collection: str | None = None) -> list[dict]:
    return _bm25(question, n, collection, stem=False)


def bm25_f5(question: str, n: int, collection: str | None = None) -> list[dict]:
    return _bm25(question, n, collection, stem=True)


# ---------- RRF ----------

def rrf(ranked_lists: list[list[dict]], k: int = RRF_K) -> list[dict]:
    """Reciprocal Rank Fusion: puan = sum 1/(k + sıra). Skorlar değil sıralar toplanır,
    çünkü BM25 skoru (0-30) ile cosine (0-1) aynı ölçekte değil."""
    score: dict[str, float] = {}
    payload: dict[str, dict] = {}
    for lst in ranked_lists:
        for rank, item in enumerate(lst, 1):
            score[item["id"]] = score.get(item["id"], 0.0) + 1 / (k + rank)
            payload.setdefault(item["id"], item)
    return [payload[i] for i in sorted(score, key=lambda i: -score[i])]


def hybrid(question: str, n: int, collection: str | None = None) -> list[dict]:
    return rrf([dense(question, FUSE_DEPTH, collection), bm25_f5(question, FUSE_DEPTH, collection)])[:n]


# ---------- reranker ----------

def dense_rerank(question: str, n: int, collection: str | None = None) -> list[dict]:
    from app.rerank import rerank

    return rerank(question, dense(question, max(n, RERANK_DEPTH), collection), _doc_text)[:n]


def hybrid_rerank(question: str, n: int, collection: str | None = None) -> list[dict]:
    from app.rerank import rerank

    return rerank(question, hybrid(question, max(n, RERANK_DEPTH), collection), _doc_text)[:n]


# ---------- madde getirme (MCP get_madde) ----------

def normalize_madde(madde: str) -> str:
    """'21', 'madde 21', 'Madde 21' -> 'MADDE 21'; 'geçici 1', 'geçici madde 1' -> 'GEÇİCİ MADDE 1'."""
    m = " ".join(tr_upper(madde).split())
    if m.isdigit():
        return f"MADDE {m}"
    for prefix in ("GEÇİCİ", "EK"):
        if m.startswith(prefix + " ") and "MADDE" not in m:
            return f"{prefix} MADDE {m[len(prefix) + 1:]}"
    return m


def get_article(kanun: str, madde: str, collection: str | None = None) -> list[dict]:
    """Kanun numarası ('4734') ve madde ('21') ile maddenin tam metni. Parçalar birleştirilir.
    Aynı etiket kanunda birden çok kez geçebilir (occurrence): her biri ayrı döner."""
    label = normalize_madde(madde)
    groups: dict[tuple, list[dict]] = {}
    for c in load_chunks(collection or settings.collection):
        if c["source"].split("_")[0] == kanun and c["madde"] == label:
            groups.setdefault((c["source"], c["madde"], c.get("occurrence", 0)), []).append(c)
    return [{"source": src, "madde": m, "occurrence": occ,
             "text": "\n".join(p["text"] for p in sorted(parts, key=lambda p: p["part"]))}
            for (src, m, occ), parts in groups.items()]


RETRIEVERS = {"dense": dense, "bm25": bm25, "bm25_f5": bm25_f5, "hybrid": hybrid,
              "dense_rerank": dense_rerank, "hybrid_rerank": hybrid_rerank}
