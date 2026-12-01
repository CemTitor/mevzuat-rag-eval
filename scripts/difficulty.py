"""Soru zorluğu: her soru, aynı soru setiyle koşulmuş TÜM çalıştırmalardaki sonucuna göre sınıflanır.

Bir çalıştırmada soru "bulundu" sayılır: beklenen maddelerin hepsi ilk 5'te (Recall@5 = 1).
Yöntemler aileye ayrılır: anlam (dense*), kelime (bm25*), hibrit (hybrid*).

Sınıflar (sırayla kontrol edilir, ilk uyan kazanır):
  kolay          : her yöntem buluyor, çoğunda 1. sırada
  sıralama zor   : her yöntem ilk 5'te buluyor ama çoğunda 1. sırada değil (R@1/MRR'ı düşürür)
  anlam gerekir  : bütün anlam (dense) yöntemleri buluyor, bazı diğerleri kaçırıyor
                   (kelime örtüşmesi düşük; BM25'in zayıf kaldığı tip)
  kelime gerekir : bütün kelime (BM25) yöntemleri buluyor, bazı diğerleri kaçırıyor
  zor            : yöntemlerin yarısından fazlası kaçırıyor
  karışık        : yukarıdakilerin hiçbiri (yöntemden yönteme değişiyor, belirgin bir desen yok)

  uv run python -m scripts.difficulty        # tabloyu terminale basar
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

GOLDEN = Path("eval/golden.jsonl")
RESULTS = Path("results")

CLASSES = {  # ad -> (sıra, simge, açıklama)
    "zor": (0, "🔴", "Yöntemlerin çoğu ilk 5'te bulamıyor"),
    "karışık": (1, "🟠", "Yönteme göre değişiyor, belirgin desen yok"),
    "kelime gerekir": (2, "🟣", "Sadece kelime (BM25) yöntemleri güvenilir buluyor"),
    "anlam gerekir": (3, "🔵", "Anlam (dense) yöntemleri buluyor, kelime yöntemleri kaçırıyor"),
    "sıralama zor": (4, "🟡", "Hepsi ilk 5'te buluyor ama nadiren 1. sırada"),
    "kolay": (5, "🟢", "Her yöntem buluyor, çoğunlukla 1. sırada"),
    "cevapsız": (6, "⚪", "Cevabı mevzuatta yok, arama metriğine girmez"),
}


def family(retriever: str) -> str:
    if retriever.startswith("dense"):
        return "anlam"
    if retriever.startswith("bm25"):
        return "kelime"
    return "hibrit"


def classify(results: list[dict]) -> str:
    """results: her çalıştırma için {"retriever", "recall@5", "first_rank"}."""
    if not results:
        return "cevapsız"
    found = [r["recall@5"] == 1 for r in results]
    n = len(results)
    if all(found):
        top1 = sum(r["first_rank"] == 1 for r in results)
        return "kolay" if top1 * 2 >= n else "sıralama zor"
    by_fam = lambda fam: [f for f, r in zip(found, results) if family(r["retriever"]) == fam]
    sem, kw = by_fam("anlam"), by_fam("kelime")
    if sem and all(sem):
        return "anlam gerekir"
    if kw and all(kw):
        return "kelime gerekir"
    if sum(found) * 2 < n:
        return "zor"
    return "karışık"


def golden_hash() -> str:
    return hashlib.sha256(GOLDEN.read_bytes()).hexdigest()[:10]


def load_runs(hash_: str | None = None) -> dict[str, dict]:
    """Aynı soru setiyle (hash) koşulmuş çalıştırmalar: ad -> {"retriever", "rows": {id: satır}}.
    _arsiv gibi alt klasörler alınmaz (glob tek seviye). Cevap eval'leri (per_question.jsonl yok) atlanır."""
    hash_ = hash_ or golden_hash()
    runs = {}
    for m in sorted(RESULTS.glob("*/metrics.json")):
        if not (m.parent / "per_question.jsonl").exists():
            continue
        meta = json.loads(m.read_text(encoding="utf-8"))["meta"]
        if meta["golden_hash"] != hash_:
            continue
        rows = [json.loads(l) for l in (m.parent / "per_question.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        runs[meta["name"]] = {"retriever": meta["retriever"], "rows": {r["id"]: r for r in rows}}
    return runs


def difficulty_table(runs: dict[str, dict] | None = None) -> list[dict]:
    """Her soru için sınıf + yöntem başına sıra. Sıra: ilk beklenen maddenin sırası;
    cok_madde'de ikinci madde ilk 5 dışındaysa 'eksik' olarak işaretlenir."""
    runs = runs if runs is not None else load_runs()
    golden = [json.loads(l) for l in GOLDEN.read_text(encoding="utf-8").splitlines() if l.strip()]
    out = []
    for q in golden:
        per_run, ranks = [], {}
        for name, run in runs.items():
            r = run["rows"].get(q["id"])
            if r is None or "ranks" not in r:
                continue
            per_run.append({"retriever": run["retriever"], "recall@5": r["recall@5"], "first_rank": r["first_rank"]})
            ranks[name] = r["ranks"]
        cls = classify(per_run)
        found = sum(x["recall@5"] == 1 for x in per_run)
        out.append({
            "id": q["id"], "category": q["category"], "question": q["question"], "class": cls,
            "found": f"{found}/{len(per_run)}" if per_run else "",
            "mean_rr": round(sum(run["rows"][q["id"]]["rr"] for run in runs.values() if "rr" in run["rows"].get(q["id"], {}))
                             / len(per_run), 2) if per_run else None,
            "ranks": ranks,
        })
    return out


if __name__ == "__main__":
    runs = load_runs()
    print(f"{len(runs)} çalıştırma (hash {golden_hash()}): {', '.join(runs)}\n")
    for row in sorted(difficulty_table(runs), key=lambda r: (CLASSES[r["class"]][0], r["id"])):
        icon = CLASSES[row["class"]][1]
        print(f"{icon} {row['class']:<15} {row['id']}  ilk5 {row['found']:<4} MRR {row['mean_rr'] or '-':<5} {row['question'][:60]}")
