"""data/raw altındaki PDF/TXT mevzuat dosyalarını parçalar, embed eder, Qdrant'a yazar.

Kullanım:  uv run python -m scripts.ingest            (tümü)
           uv run python -m scripts.ingest --dry-run  (sadece parçala, istatistik göster)
Varsayılan: dipnotlar silinir, koleksiyon .env'deki COLLECTION (mevzuat_clean).
Faz 1'i (dipnotlu) yeniden üretmek için:
           uv run python -m scripts.ingest --collection mevzuat --keep-footnotes

Idempotent: chunk id'leri (kaynak|madde|parça) üzerinden deterministik, tekrar
çalıştırmak kopya oluşturmaz, var olanı günceller.
"""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

from pypdf import PdfReader

from app.config import chunks_path_for, settings
from app.text import Chunk, chunk_by_madde

RAW = Path("data/raw")


def read_document(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    return path.read_text(encoding="utf-8")


def build_chunks(strip_notes: bool = False) -> list[Chunk]:
    files = sorted(p for p in RAW.glob("*") if p.suffix.lower() in {".pdf", ".txt", ".md"})
    if not files:
        raise SystemExit(f"{RAW}/ boş. mevzuat.gov.tr'den PDF indirip buraya koy.")
    chunks: list[Chunk] = []
    for f in files:
        doc_chunks = chunk_by_madde(read_document(f), source=f.stem, strip_notes=strip_notes)
        print(f"  {f.name}: {len(doc_chunks)} parça")
        chunks.extend(doc_chunks)
    return chunks


def upsert(chunks: list[Chunk], collection: str) -> None:
    from qdrant_client import QdrantClient
    from qdrant_client.models import Distance, PointStruct, VectorParams

    from app.embed import embed

    client = QdrantClient(url=settings.qdrant_url)
    if not client.collection_exists(collection):
        client.create_collection(
            collection,
            vectors_config=VectorParams(size=settings.embed_dim, distance=Distance.COSINE),
        )
    # Kaynak + madde ön eki embedding'e girer: "4734 MADDE 21" sorgusu doğru yeri bulsun.
    # DEMO (Faz 4.7): parçayı embed etmeden önce 200 karakterde kes. Kasten kötü değişiklik;
    # retrieval regression gate'in bunu yakaladığını göstermek için. Merge edilmez.
    vectors = embed([f"{c.source} {c.madde}\n{c.text[:200]}" for c in chunks])
    client.upsert(
        collection,
        points=[PointStruct(id=c.id, vector=v, payload=c.to_dict()) for c, v in zip(chunks, vectors)],
    )
    print(f"Qdrant '{collection}': {client.count(collection).count} nokta")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--collection", default=settings.collection)
    ap.add_argument("--keep-footnotes", action="store_true", help="dipnotları silme (Faz 1 davranışı)")
    args = ap.parse_args()

    chunks = build_chunks(strip_notes=not args.keep_footnotes)
    lens = [len(c.text) for c in chunks]
    print(f"Toplam {len(chunks)} parça | karakter medyan={statistics.median(lens):.0f} max={max(lens)}")

    # BM25 indeksi ve eval için aynı parçaları diske yaz (iki indeks aynı id'leri paylaşır).
    path = Path(chunks_path_for(args.collection))
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        for c in chunks:
            fh.write(json.dumps(c.to_dict(), ensure_ascii=False) + "\n")

    if not args.dry_run:
        upsert(chunks, args.collection)


if __name__ == "__main__":
    main()
