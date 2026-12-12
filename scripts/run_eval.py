"""Golden set üzerinde arama kalitesini ölçer ve results/<ad>/ altına rapor yazar.

  uv run python -m scripts.run_eval --name phase1_dense --retriever dense
  uv run python -m scripts.run_eval --name phase2_hard_dense --questions eval/hard.jsonl   (zor sorular, Faz 2.0)

Çıktılar:
  results/<ad>/metrics.json        özet sayılar (karşılaştırma tablosu için)
  results/<ad>/per_question.jsonl  her sorunun sırası ve ilk 5 sonucu
  results/<ad>/rapor.md            okunabilir rapor + senin notların için boş bölüm

Ölçüm kuralları:
  - Bir soru "bulundu" sayılır: beklenen (kaynak, madde) ilk k parçanın içindeyse.
  - Sıra madde bazındadır: aynı maddenin ikinci parçası sırayı ilerletmez.
  - Birden çok maddeyi kapsayan parça (sabit/anlamsal parçalama, Faz 4.6) kapsadığı her madde için
    isabettir ve tek bir sıra sayılır: modele giden bağlam parça parça, ilk k parça = ilk k sıra.
    Madde parçalarında bu, eski madde sıralamasıyla aynı sonucu verir.
  - cok_madde: Recall@k = beklenen maddelerin kaçta kaçı ilk k'da.
  - cevapsiz: arama metriği yoktur (doğru davranış reddetmek); cevap üretimi gelince ölçülür.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from collections import defaultdict
from datetime import date
from pathlib import Path

GOLDEN = Path("eval/golden.jsonl")
RESULTS = Path("results")
KS = (1, 3, 5, 10)
DEPTH = 20  # her sorguda kaç parça çekilir


# ---------- retriever'lar: her faz yenisi eklenir, eskiler silinmez ----------

from app.config import settings  # noqa: E402
from app.retrieval import RETRIEVERS  # noqa: E402  (dense, bm25, hybrid, ...)
from app.text import covered_maddeler  # noqa: E402


# ---------- metrikler (saf fonksiyonlar, test edilir) ----------

def article_ranking(hits: list[dict]) -> list[frozenset[tuple[str, str]]]:
    """Parça listesini sıra birimlerine çevirir: her birim, parçanın kapsadığı ve daha önce görülmemiş
    (kaynak, madde) kümesi. Yeni madde getirmeyen parça (aynı maddenin ikinci parçası) sırayı ilerletmez."""
    seen: set[tuple[str, str]] = set()
    out = []
    for h in hits:
        new = frozenset((h["source"], m) for m in covered_maddeler(h)) - seen
        if new:
            seen |= new
            out.append(new)
    return out


def score_question(expected: list[dict], ranking: list[frozenset[tuple[str, str]]]) -> dict:
    exp = [(e["source"], e["madde"]) for e in expected]
    ranks = [next((i + 1 for i, unit in enumerate(ranking) if e in unit), None) for e in exp]
    found = [r for r in ranks if r is not None]
    first = min(found) if found else None
    return {
        "ranks": ranks,
        "first_rank": first,
        "rr": 1 / first if first else 0.0,
        **{f"recall@{k}": sum(1 for r in found if r <= k) / len(exp) for k in KS},
    }


def summarize(rows: list[dict], key: str = "category") -> dict:
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        if r["category"] != "cevapsiz":
            groups[r[key]].append(r)
            groups["TOPLAM"].append(r)
    out = {}
    for cat, rs in groups.items():
        out[cat] = {"n": len(rs), "mrr": round(sum(r["rr"] for r in rs) / len(rs), 3)}
        for k in KS:
            out[cat][f"recall@{k}"] = round(sum(r[f"recall@{k}"] for r in rs) / len(rs), 3)
    return out


# ---------- rapor ----------

def render_report(meta: dict, summary: dict, rows: list[dict]) -> str:
    cats = [c for c in ("tek_madde", "kelime_kesin", "parafraz", "cok_madde", "zor") if c in summary] + ["TOPLAM"]
    L = [
        f"# Rapor: {meta['name']}",
        "",
        f"- **Tarih:** {meta['date']}",
        f"- **Retriever:** `{meta['retriever']}`  |  **Koleksiyon:** `{meta.get('collection', 'mevzuat')}`",
        f"- **Soru seti:** {meta['n_questions']} soru (hash `{meta['golden_hash']}`)",
        f"- **Köken dağılımı:** {', '.join(f'{k}: {v}' for k, v in meta['origins'].items())}",
        f"- **Süre:** {meta['seconds']} s",
        "",
        "## Arama kalitesi (kategori bazlı)",
        "",
        "| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |",
        "|---|---|---|---|---|---|---|",
    ]
    for c in cats:
        s = summary[c]
        name = f"**{c}**" if c == "TOPLAM" else c
        L.append(f"| {name} | {s['n']} | {s['recall@1']:.2f} | {s['recall@3']:.2f} | "
                 f"{s['recall@5']:.2f} | {s['recall@10']:.2f} | {s['mrr']:.2f} |")
    if meta["n_unanswerable"]:
        L += ["", f"Cevapsız {meta['n_unanswerable']} soru arama metriğine katılmadı "
                  "(doğru davranış reddetmek, cevap üretimi gelince ölçülecek)."]

    by_origin = summarize(rows, key="origin")
    L += ["", "## Köken bazlı (sızıntı payı)", "",
          "Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.", "",
          "| Köken | n | Recall@1 | Recall@5 | MRR |", "|---|---|---|---|---|"]
    for o, s in by_origin.items():
        if o != "TOPLAM":
            L.append(f"| {o} | {s['n']} | {s['recall@1']:.2f} | {s['recall@5']:.2f} | {s['mrr']:.2f} |")

    if "cok_madde" in summary:
        L += ["", "Not: cok_madde'de iki madde aynı anda 1. sırada olamaz, bu yüzden Recall@1 en fazla 0.50 olur "
                  "ve TOPLAM Recall@1'i aşağı çeker. Fazlar arası karşılaştırmada Recall@5 ve MRR'a bak."]

    # İdeal sıralama: n beklenen madde ilk n sırayı kaplar. Bundan sapanlar listelenir.
    def worst(r):
        return 99 if None in r["ranks"] else max(r["ranks"])
    weak = [r for r in rows if r["category"] != "cevapsiz" and worst(r) > len(r["expected"])]
    L += ["", "## İdeal sırada gelmeyen sorular", "",
          "Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları "
          "kaplamıyorsa burada listelenir.", ""]
    if weak:
        L += ["| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |", "|---|---|---|---|---|---|"]
        for r in sorted(weak, key=lambda r: -worst(r)):
            exp = ", ".join(f"{e['source'].split('_')[0]} {e['madde']}" for e in r["expected"])
            rank = ", ".join(str(x) if x else f">{DEPTH}" for x in r["ranks"])
            top = r["top5"][0]
            L.append(f"| {r['id']} | {r['category']} | {r['question']} | {exp} | {rank} | "
                     f"{top['source'].split('_')[0]} {top['madde']} |")
    else:
        L.append("Hepsi 1. sırada.")

    L += [
        "",
        "Cevap kalitesi ayrı ölçülür: `scripts/run_answers.py` (results/<ad>_answers/).",
        "",
        f"Notlar faz dosyasında: `results/notlar/{meta['name'].split('_')[0]}.md`",
        "",
    ]
    return "\n".join(L)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True, help="ör. phase1_dense")
    ap.add_argument("--retriever", choices=RETRIEVERS, default="dense")
    ap.add_argument("--collection", default=settings.collection,
                    help="varsayılan .env'deki COLLECTION (mevzuat_clean). Faz 1'i tekrar etmek için: mevzuat")
    ap.add_argument("--questions", default=str(GOLDEN), help="soru dosyası (ör. eval/hard.jsonl)")
    a = ap.parse_args()

    raw = Path(a.questions).read_bytes()
    golden = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
    retrieve = RETRIEVERS[a.retriever]

    t0, rows = time.time(), []
    for q in golden:
        row = {k: q[k] for k in ("id", "category", "question", "expected", "origin")}
        if q["category"] != "cevapsiz":
            hits = retrieve(q["question"], DEPTH, a.collection)
            row.update(score_question(q["expected"], article_ranking(hits)))
            row["top5"] = [{"source": h["source"], "madde": h["madde"]} for h in hits[:5]]
        rows.append(row)

    origins: dict[str, int] = defaultdict(int)
    for q in golden:
        origins[q["origin"]] += 1
    meta = {
        "name": a.name, "date": date.today().isoformat(), "retriever": a.retriever, "collection": a.collection,
        "questions": a.questions, "n_questions": len(golden), "golden_hash": hashlib.sha256(raw).hexdigest()[:10],
        "origins": dict(origins), "n_unanswerable": sum(q["category"] == "cevapsiz" for q in golden),
        "seconds": round(time.time() - t0, 1),
    }
    summary = summarize(rows)

    out = RESULTS / a.name
    out.mkdir(parents=True, exist_ok=True)
    metrics = {"meta": meta, "summary": summary, "by_origin": summarize(rows, key="origin")}
    (out / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2),
                                      encoding="utf-8")
    (out / "per_question.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                                            encoding="utf-8")
    # rapor tamamen üretilmiş içerik: notlar results/notlar/phaseN.md'de, üzerine yazmak güvenli
    (out / "rapor.md").write_text(render_report(meta, summary, rows), encoding="utf-8")

    t = summary["TOPLAM"]
    print(f"{a.name}: R@1={t['recall@1']:.2f} R@5={t['recall@5']:.2f} MRR={t['mrr']:.2f} "
          f"({meta['n_questions']} soru, hash {meta['golden_hash']}) -> {out}/")


if __name__ == "__main__":
    main()
