"""Hızlı deneme: uv run python -m scripts.search "soru" [-k 5]"""
import argparse

from qdrant_client import QdrantClient

from app.config import settings
from app.embed import embed


def dense_search(question: str, k: int = 5):
    client = QdrantClient(url=settings.qdrant_url)
    return client.query_points(settings.collection, query=embed([question])[0], limit=k).points


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("-k", type=int, default=5)
    a = ap.parse_args()
    for i, h in enumerate(dense_search(a.question, a.k), 1):
        p = h.payload
        print(f"{i}. [{h.score:.3f}] {p['source']} {p['madde']}  | {p['text'][:90].replace(chr(10), ' ')}")
