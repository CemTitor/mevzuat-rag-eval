import httpx

from app.config import settings


def embed(texts: list[str], batch_size: int = 16) -> list[list[float]]:
    """Ollama /api/embed ile toplu embedding (bge-m3, normalize edilmiş vektörler)."""
    out: list[list[float]] = []
    with httpx.Client(base_url=settings.ollama_url, timeout=120) as client:
        for i in range(0, len(texts), batch_size):
            r = client.post("/api/embed", json={"model": settings.embed_model, "input": texts[i: i + batch_size]})
            r.raise_for_status()
            out.extend(r.json()["embeddings"])
    return out
