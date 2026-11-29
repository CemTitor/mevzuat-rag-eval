"""Hızlı deneme: uv run python -m scripts.search "soru" [-k 5] [--mode hybrid] [--collection mevzuat_clean]"""
import argparse

from app.retrieval import RETRIEVERS, dense


def dense_search(question: str, k: int = 5, collection: str | None = None) -> list:
    """Geriye uyumluluk (ui/app.py): skorlu Qdrant noktaları döner."""
    from qdrant_client import QdrantClient

    from app.config import settings
    from app.embed import embed

    client = QdrantClient(url=settings.qdrant_url)
    return client.query_points(collection or settings.collection, query=embed([question])[0], limit=k).points


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("-k", type=int, default=5)
    ap.add_argument("--mode", choices=RETRIEVERS, default="dense")
    ap.add_argument("--collection", default=None)
    a = ap.parse_args()
    if a.mode == "dense":
        for i, h in enumerate(dense_search(a.question, a.k, a.collection), 1):
            p = h.payload
            print(f"{i}. [{h.score:.3f}] {p['source']} {p['madde']}  | {p['text'][:90].replace(chr(10), ' ')}")
    else:
        for i, p in enumerate(RETRIEVERS[a.mode](a.question, a.k, a.collection), 1):
            print(f"{i}. {p['source']} {p['madde']}  | {p['text'][:90].replace(chr(10), ' ')}")
