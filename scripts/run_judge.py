"""LLM hakem eval'i (Faz 4.4): kaydedilmiş bir cevap çalıştırmasını hakeme puanlatır.

  uv run python -m scripts.run_judge --answers phase4_g100_answers_dense_v2
  uv run python -m scripts.run_judge --answers phase2_hard_answers_dense_v2
  uv run python -m scripts.run_judge --answers phase4_g100_answers_dense_v2 --only kv01,dm07   (hızlı deneme)

Cevap modeli yeniden çalışmaz. Modelin gördüğü bağlam, aynı arama yeniden koşularak kurulur (arama
deterministik); kaydedilen kaynak listesiyle eşleşmeyen soru raporda işaretlenir.

Ölçülenler (app/judge.py): cevap doğruluğu (dogru/kismen/yanlis), faithfulness (bağlamda karşılığı
olan iddia oranı), atıf doğruluğu (atıflı iddialardan kaynağınca desteklenenlerin oranı).
Reddedilen cevaplar hakeme gitmez: doğrulukta "ret" sayılır (cevaplı setlerde 0 puan).

Çıktılar results/<answers>/ altına: judge.jsonl, judge_metrics.json, judge_rapor.md
(rapordaki "Elle kontrol" bölümü: 10 rastgele karar, hakemin güvenilirliğini elle ölçmek için).
"""
from __future__ import annotations

import argparse
import json
import random
import time
from collections import defaultdict
from datetime import date
from pathlib import Path

from app.answer import DEFAULT_CONTEXT_ITEM, SEARCH_DEPTH, build_sources, format_context, load_prompt
from app.config import settings
from app.judge import Verdict, judge

RESULTS = Path("results")
HAND_CHECK = 10


# ---------- saf fonksiyonlar (test edilir) ----------

def judged_row(row: dict, v: Verdict | None) -> dict:
    """Bir cevabın hakem sonucu. v None ise cevap reddedilmiştir."""
    if v is None:
        return {"verdict": "ret", "score": 0.0 if row.get("expected") else None,
                "faithfulness": None, "citation_accuracy": None, "claims": [], "unsupported": 0}
    return {"verdict": v.correctness, "reason": v.reason, "score": v.correctness_score,
            "faithfulness": v.faithfulness, "citation_accuracy": v.citation_accuracy,
            "claims": [c.__dict__ for c in v.claims], "unsupported": len(v.unsupported())}


def summarize(rows: list[dict], key: str) -> dict:
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        groups[r[key]].append(r)
        groups["TOPLAM"].append(r)
    out = {}
    for g, rs in groups.items():
        scored = [r for r in rs if r["score"] is not None]
        answered = [r for r in scored if r["verdict"] != "ret"]
        faith = [r["faithfulness"] for r in rs if r["faithfulness"] is not None]
        cited = [c for r in rs for c in r["claims"] if c["cites"]]
        out[g] = {
            "n": len(rs),
            "dogru": sum(r["verdict"] == "dogru" for r in rs),
            "kismen": sum(r["verdict"] == "kismen" for r in rs),
            "yanlis": sum(r["verdict"] == "yanlis" for r in rs),
            "ret": sum(r["verdict"] == "ret" for r in rs),
            "hata": sum(r["verdict"] == "hata" for r in rs),
            # tüm cevaplı sorular üzerinden (ret = 0) ve yalnızca cevap verilenler üzerinden
            "dogruluk": round(sum(r["score"] for r in scored) / len(scored), 3) if scored else None,
            "dogruluk_cevaplananda": round(sum(r["score"] for r in answered) / len(answered), 3) if answered else None,
            "faithfulness": round(sum(faith) / len(faith), 3) if faith else None,
            # mikro ortalama: tüm atıflı iddialar tek havuzda
            "atif_dogrulugu": round(sum(bool(c["supported"]) for c in cited) / len(cited), 3) if cited else None,
            "desteklenmeyen_atif": sum(not c["supported"] for c in cited),
        }
    return out


# ---------- çıktı ----------

def _fmt(x) -> str:
    return "–" if x is None else f"{x:.2f}"


def report(meta: dict, rows: list[dict], by_cat: dict, by_origin: dict) -> str:
    L = [f"# Hakem raporu: {meta['answers']}", "",
         f"- **Tarih:** {meta['date']}  |  **Hakem:** `{meta['judge_model']}` (prompt `{meta['judge_prompt']}`)  |  "
         f"**Cevap modeli:** `{meta['answer_model']}` (prompt `{meta['answer_prompt']}`, `{meta['retriever']}`)",
         f"- **Soru seti:** {meta['n']} soru (hash `{meta['golden_hash']}`)  |  **Süre:** {meta['seconds']} sn  |  "
         f"**Bağlamı eşleşmeyen:** {meta['context_mismatch'] or 'yok'}", ""]
    head = ("| {} | n | Doğru | Kısmen | Yanlış | Ret | Doğruluk (hepsi) | Doğruluk (cevaplanan) | "
            "Faithfulness | Atıf doğruluğu | Desteklenmeyen atıf |")
    for title, table in (("Kategori", by_cat), ("Köken", by_origin)):
        L += [head.format(title), "|---|---|---|---|---|---|---|---|---|---|---|"]
        for g, s in sorted(table.items(), key=lambda kv: kv[0] == "TOPLAM"):
            name = f"**{g}**" if g == "TOPLAM" else g
            L.append(f"| {name} | {s['n']} | {s['dogru']} | {s['kismen']} | {s['yanlis']} | {s['ret']} | "
                     f"{_fmt(s['dogruluk'])} | {_fmt(s['dogruluk_cevaplananda'])} | {_fmt(s['faithfulness'])} | "
                     f"{_fmt(s['atif_dogrulugu'])} | {s['desteklenmeyen_atif']} |")
        L.append("")
    L += ["### Nasıl okunur", "",
          "- **Doğruluk (hepsi):** dogru=1, kismen=0.5, yanlis ve ret=0; cevaplı soruların ortalaması. "
          "**Cevaplanan:** yalnızca ret olmayanlar.",
          "- **Faithfulness:** cevaptaki iddiaların bağlamda karşılığı olan oranı (cevap başına, sonra ortalama).",
          "- **Atıf doğruluğu:** `[K]` etiketli iddiaların, etiketin gösterdiği madde tarafından gerçekten "
          "desteklenen oranı (tüm atıflı iddialar tek havuzda).",
          "- Hakem de bir model; kararları aşağıdaki örnekle elle kontrol edilir.", "",
          "## Yanlış ve kısmen doğru cevaplar", ""]
    for r in rows:
        if r["verdict"] in ("yanlis", "kismen", "hata"):
            L += [f"### {r['id']} ({r['verdict']})", "", f"**Soru:** {r['question']}  ",
                  f"**Beklenen:** {r.get('answer_hint')}  ", f"**Hakem:** {r.get('reason', '')}", "",
                  "> " + r["answer"].replace("\n", "\n> "), ""]
    L += ["## Desteklenmeyen atıflar", ""]
    for r in rows:
        for c in r["claims"]:
            if c["cites"] and not c["supported"]:
                L.append(f"- **{r['id']}** {', '.join(f'[K{n}]' for n in c['cites'])}: {c['text']}")
    L += ["", f"## Elle kontrol ({HAND_CHECK} rastgele karar, seed 42)", "",
          "Her satırda hakemin kararına katılıp katılmadığını işaretle: `[x]` katılıyorum, `[ ]` katılmıyorum (nedenini yaz).", ""]
    pool = [r for r in rows if r["verdict"] != "ret"]
    for r in random.Random(42).sample(pool, min(HAND_CHECK, len(pool))):
        L += [f"- [ ] **{r['id']}** hakem: **{r['verdict']}**, faithfulness {_fmt(r['faithfulness'])}, "
              f"atıf {_fmt(r['citation_accuracy'])}. Soru: {r['question']} / Beklenen: {r.get('answer_hint')}",
              f"  - Cevap: {r['answer'][:400].replace(chr(10), ' ')}", f"  - Hakem gerekçesi: {r.get('reason', '')}"]
    return "\n".join(L) + "\n"


def main() -> None:
    from app.retrieval import RETRIEVERS

    ap = argparse.ArgumentParser()
    ap.add_argument("--answers", required=True, help="results/ altındaki cevap çalıştırması, ör. phase4_g100_answers_dense_v2")
    ap.add_argument("--only", default=None, help="virgülle soru id'leri (hızlı deneme; dosyalar yazılmaz)")
    a = ap.parse_args()

    run = RESULTS / a.answers
    meta_in = json.loads((run / "metrics.json").read_text(encoding="utf-8"))["meta"]
    rows_in = [json.loads(l) for l in (run / "answers.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    if a.only:
        rows_in = [r for r in rows_in if r["id"] in set(a.only.split(","))]
    item = load_prompt(meta_in["prompt"]).get("context_item", DEFAULT_CONTEXT_ITEM)
    retrieve = RETRIEVERS[meta_in["retriever"]]

    t0, rows, mismatch = time.time(), [], []
    for i, r in enumerate(rows_in, 1):
        sources = build_sources(retrieve(r["question"], SEARCH_DEPTH, meta_in["collection"]))
        if [(s.source, s.madde) for s in sources] != [(s["source"], s["madde"]) for s in r["sources"]]:
            mismatch.append(r["id"])
        v = None if r["refused"] else judge(r["question"], r["answer"], format_context(sources, item),
                                            len(sources), r.get("answer_hint"))
        out = {k: r[k] for k in ("id", "category", "origin", "question", "answer_hint", "answer", "expected")}
        out.update(judged_row(r, v))
        rows.append(out)
        print(f"[{i}/{len(rows_in)}] {r['id']} {out['verdict']} faith={_fmt(out['faithfulness'])} "
              f"atıf={_fmt(out['citation_accuracy'])}", flush=True)

    by_cat, by_origin = summarize(rows, "category"), summarize(rows, "origin")
    meta = {"answers": a.answers, "date": date.today().isoformat(), "judge_model": settings.judge_model,
            "judge_prompt": settings.judge_prompt, "answer_model": meta_in["model"], "answer_prompt": meta_in["prompt"],
            "retriever": meta_in["retriever"], "n": len(rows), "golden_hash": meta_in["golden_hash"],
            "context_mismatch": mismatch, "seconds": round(time.time() - t0, 1)}
    t = by_cat["TOPLAM"]
    print(f"{a.answers}: doğruluk {_fmt(t['dogruluk'])} (cevaplananda {_fmt(t['dogruluk_cevaplananda'])}), "
          f"faithfulness {_fmt(t['faithfulness'])}, atıf doğruluğu {_fmt(t['atif_dogrulugu'])}")
    if a.only:
        return
    with open(run / "judge.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (run / "judge_metrics.json").write_text(json.dumps(
        {"meta": meta, "summary": by_cat, "by_origin": by_origin}, ensure_ascii=False, indent=2), encoding="utf-8")
    (run / "judge_rapor.md").write_text(report(meta, rows, by_cat, by_origin), encoding="utf-8")
    print(f"-> {run}/judge_rapor.md")


if __name__ == "__main__":
    main()
