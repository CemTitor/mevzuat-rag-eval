"""Taslak soruları tek tek gözden geçirip onaylanınca eval/golden.jsonl'a ekler.

  uv run python -m scripts.review_eval            # bekleyen taslakları sırayla göster
  uv run python -m scripts.review_eval --check    # golden + draft etiketlerini chunks.jsonl'a karşı doğrula

Her soru için gerçek madde metni gösterilir. Karar senin:
  a = onayla   e = soruyu yeniden yaz   m = madde etiketini değiştir
  r = reddet   s = atla   q = çık
Onaylanan satır golden.jsonl'a origin="<taslak kökeni>_reviewed" olarak yazılır
(llm_draft -> llm_draft_reviewed, claude_assisted -> claude_assisted_reviewed).
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

DRAFT, GOLDEN, CHUNKS = Path("eval/draft.jsonl"), Path("eval/golden.jsonl"), Path("data/chunks.jsonl")


def load(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def save(p: Path, rows: list[dict]) -> None:
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def article_text(chunks: list[dict], source: str, madde: str, limit: int = 1800) -> str:
    parts = [c for c in chunks if c["source"] == source and c["madde"] == madde and c["occurrence"] == 0]
    text = " ".join(c["text"] for c in sorted(parts, key=lambda c: c["part"]))
    return re.sub(r"\s+", " ", text)[:limit] or "(BU ETİKETLE MADDE BULUNAMADI)"


def check() -> int:
    chunks = load(CHUNKS)
    known = {(c["source"], c["madde"]) for c in chunks}
    bad = 0
    for path in (DRAFT, GOLDEN):
        for r in load(path):
            for e in r["expected"]:
                if (e["source"], e["madde"]) not in known:
                    bad += 1
                    print(f"HATA {path.name}:{r['id']} -> {e} chunks.jsonl'da yok")
    print("tüm etiketler geçerli" if not bad else f"{bad} geçersiz etiket")
    return bad


def review() -> None:
    chunks, draft, golden = load(CHUNKS), load(DRAFT), load(GOLDEN)
    done = {g["id"] for g in golden}
    for r in draft:
        if r["status"] != "pending_review" or r["id"] in done:
            continue
        print("\n" + "=" * 78)
        print(f"{r['id']} [{r['category']}]  SORU: {r['question']}")
        print(f"Etiket: {', '.join(f'{e['source']} {e['madde']}' for e in r['expected']) or '(yok: cevapsız soru)'}")
        print(f"İpucu : {r['answer_hint']}")
        for e in r["expected"]:
            print("-" * 78)
            print(f"[{e['source']} {e['madde']}]")
            print(article_text(chunks, e["source"], e["madde"]))
        while True:
            k = input("\n[a]onayla [e]soruyu düzenle [m]adde değiştir [r]eddet [s]atla [q]çık > ").strip().lower()
            if k == "e":
                r["question"] = input("Yeni soru: ").strip() or r["question"]
            elif k == "m":
                src = r["expected"][0]["source"] if r["expected"] else input("Kaynak (ör. 4734_kamu_ihale_kanunu): ").strip()
                maddeler = input("Yeni madde(ler), virgülle (ör. MADDE 21, MADDE 22): ").strip().upper()
                r["expected"] = [{"source": src, "madde": m.strip()} for m in maddeler.split(",") if m.strip()]
                for e in r["expected"]:
                    print(f"[{e['source']} {e['madde']}]\n{article_text(chunks, e['source'], e['madde'])}")
            elif k == "a":
                golden.append({**r, "origin": f"{r.get('origin', 'llm_draft')}_reviewed", "status": "approved"})
                r["status"] = "approved"
                break
            elif k == "r":
                r["status"] = "rejected"
                break
            elif k == "s":
                break
            elif k == "q":
                save(DRAFT, draft)
                save(GOLDEN, golden)
                return
        save(DRAFT, draft)
        save(GOLDEN, golden)
    print(f"\nBitti. golden.jsonl: {len(golden)} soru")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    if ap.parse_args().check:
        raise SystemExit(1 if check() else 0)
    review()
