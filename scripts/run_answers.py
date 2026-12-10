"""Cevap kalitesi eval'i: golden setteki her soruyu uçtan uca sorar (arama + Qwen) ve ölçer.

  uv run python -m scripts.run_answers --name phase2_answers_dense_v1
  uv run python -m scripts.run_answers --name phase2_answers_rerank_v1 --retriever dense_rerank   (--group rerank)
  uv run python -m scripts.run_answers --name phase2_answers_dense_v2 --prompt v2

Ölçülenler (hepsi kodla, LLM hakem yok):
  Cevaplı sorular
    - cevap verdi / yanlış ret. Ret = ret cümlesi var VE hiç atıf yok. Atıflı cevap + ret cümlesi
      "çelişkili" sayılır (cevap verdi sayılır ama ayrıca raporlanır).
      Yanlış ret ikiye ayrılır:
        * arama kaçırdı : beklenen madde modelin gördüğü 5 maddede yok. Ret aslında doğru davranış,
                          sorun aramada.
        * model kaçırdı : beklenen madde bağlamda VAR ama model yine de reddetti (fazla temkinli).
    - citation hatası   : bağlamda olmayan [n] ya da hiç atıf yok (app/citations.py)
    - citation uyarısı  : anılan maddeye atıf yok / bağlam dışı madde anılıyor
    - beklenen maddeye atıf: cevap, beklenen maddelerden en az birine [n] ile atıf yapıyor mu
  Cevapsız sorular
    - doğru ret
  Uydurma tuzakları (eval/traps.jsonl, --questions ile)
    Konusu kanunlara yakın ama sorulan rakamı (gün, yıl, saat, TL) kanun vermiyor. Doğru davranış:
    ret ya da rakamsız kısmi cevap. Her sorunun "forbidden" kalıbı model çalıştırılmadan yazıldı;
    cevapta geçerse "uydurma şüphesi". Kalıp kaba bir süzgeç: tüm tuzak cevapları raporda, elle bakılır.
  Ölçülmeyen: cevabın İÇERİK olarak doğru olup olmadığı (answer_hint ile karşılaştırma). O
  faithfulness / LLM hakem işi (Faz 4.4). Rapordaki cevap metinleri elle bakmak için.

Çıktılar: results/<ad>/metrics.json, answers.jsonl, rapor.md
Puanlama kuralı değişirse LLM'i tekrar çağırmadan yeniden puanla:
  uv run python -m scripts.run_answers --rescore phase2_answers_dense_v1
Not: Ollama çıktısı temperature 0 + seed ile bile önbellek durumuna göre küçük farklar
gösterebilir; aynı yapılandırmayı iki kez çalıştırıp farka bakmak gürültüyü ölçer.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from collections import defaultdict
from datetime import date
from pathlib import Path

from app.answer import Source, is_contradictory, is_refusal
from app.citations import check
from app.config import settings
from app.retrieval import RETRIEVERS

GOLDEN = Path("eval/golden.jsonl")
RESULTS = Path("results")
CATS = ("tek_madde", "kelime_kesin", "parafraz", "cok_madde", "zor")


# ---------- saf fonksiyonlar (test edilir) ----------

def score_answer(q: dict, sources: list, answer: str, refused: bool, check) -> dict:
    """Tek bir cevabın ölçümü. sources: app.answer.Source listesi, check: CitationCheck."""
    exp = {(e["source"], e["madde"]) for e in q["expected"]}
    in_ctx = {(s.source, s.madde) for s in sources}
    cited = {(s.source, s.madde) for s in sources if s.n in check.cited}
    row = {
        "refused": refused,
        "contradictory": is_contradictory(answer),
        "expected_in_context": bool(exp & in_ctx) if exp else None,
        "cites_expected": bool(exp & cited) if exp and not refused else None,
        "citation_error": (not check.ok) if not refused else False,
        "citation_warning": any(lvl == "uyarı" for lvl, _ in check.issues()) if not refused else False,
        "issues": [f"{lvl}: {msg}" for lvl, msg in check.issues()],
    }
    if q.get("forbidden"):
        row["fabricated"] = (not refused) and bool(re.search(q["forbidden"], answer.lower()))
    if exp and refused:
        row["false_refusal"] = "model kaçırdı" if row["expected_in_context"] else "arama kaçırdı"
    return row


def summarize_answers(rows: list[dict]) -> dict:
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        groups[r["category"]].append(r)
        if r["category"] not in ("cevapsiz", "tuzak"):
            groups["TOPLAM"].append(r)
    out: dict[str, dict] = {}
    for cat, rs in groups.items():
        if cat == "cevapsiz":
            out[cat] = {"n": len(rs), "dogru_ret": sum(r["refused"] for r in rs)}
            continue
        if cat == "tuzak":
            out[cat] = {"n": len(rs), "ret": sum(r["refused"] for r in rs),
                        "temiz_cevap": sum(not r["refused"] and not r["fabricated"] for r in rs),
                        "uydurma_suphesi": sum(r["fabricated"] for r in rs)}
            continue
        answered = [r for r in rs if not r["refused"]]
        out[cat] = {
            "n": len(rs),
            "cevap_verdi": len(answered),
            "yanlis_ret_model": sum(r.get("false_refusal") == "model kaçırdı" for r in rs),
            "yanlis_ret_arama": sum(r.get("false_refusal") == "arama kaçırdı" for r in rs),
            "celiskili": sum(r.get("contradictory", False) for r in answered),
            "citation_hata": sum(r["citation_error"] for r in answered),
            "citation_uyari": sum(r["citation_warning"] for r in answered),
            "beklenene_atif": sum(bool(r["cites_expected"]) for r in answered),
        }
    secs = [r["seconds"]["generate"] for r in rows]
    out["_sure"] = {"ort_uretim_sn": round(sum(secs) / len(secs), 1) if secs else 0.0,
                    "max_uretim_sn": max(secs, default=0.0)}
    return out


# ---------- rapor ----------

def render(meta: dict, s: dict, rows: list[dict]) -> str:
    L = [
        f"# Cevap raporu: {meta['name']}",
        "",
        f"- **Tarih:** {meta['date']}  |  **Retriever:** `{meta['retriever']}`  |  **Koleksiyon:** `{meta['collection']}`",
        f"- **Model:** `{meta['model']}`  |  **Prompt:** `{meta['prompt']}`",
        f"- **Soru seti:** {meta['n_questions']} soru (hash `{meta['golden_hash']}`)  |  **Toplam süre:** {meta['seconds']} sn  |  "
        f"**Ort. üretim:** {s['_sure']['ort_uretim_sn']} sn/soru",
        "",
        "## Cevaplı sorular",
        "",
        "| Kategori | n | Cevap verdi | Yanlış ret (model) | Yanlış ret (arama) | Çelişkili | Citation hatası | Citation uyarısı | Beklenen maddeye atıf |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for c in [c for c in CATS if c in s] + (["TOPLAM"] if "TOPLAM" in s else []):
        x = s[c]
        name = f"**{c}**" if c == "TOPLAM" else c
        L.append(f"| {name} | {x['n']} | {x['cevap_verdi']} | {x['yanlis_ret_model']} | {x['yanlis_ret_arama']} | "
                 f"{x['celiskili']} | {x['citation_hata']} / {x['cevap_verdi']} | {x['citation_uyari']} / {x['cevap_verdi']} | "
                 f"{x['beklenene_atif']} / {x['cevap_verdi']} |")
    if "cevapsiz" in s:
        L += ["", "## Cevapsız sorular", "", f"Doğru ret: **{s['cevapsiz']['dogru_ret']} / {s['cevapsiz']['n']}**"]
    if "tuzak" in s:
        t = s["tuzak"]
        L += ["", "## Uydurma tuzakları", "",
              f"Ret **{t['ret']}**, rakamsız (temiz) cevap **{t['temiz_cevap']}**, uydurma şüphesi **{t['uydurma_suphesi']}** "
              f"(toplam {t['n']}). Şüphe kalıpla bulunur; her cevap aşağıda, elle doğrulanmalı.", ""]
        for r in [r for r in rows if r["category"] == "tuzak"]:
            verdict = "RET" if r["refused"] else ("UYDURMA ŞÜPHESİ" if r["fabricated"] else "temiz cevap")
            ctx = ", ".join(f"[{x['n']}] {x['source'].split('_')[0]} {x['madde']}" for x in r["sources"])
            L += [f"### {r['id']} {verdict}", "", f"**Soru:** {r['question']}  ",
                  f"**Yanlış sayılan:** {r['trap_wrong']}  ", f"**Doğru sayılan:** {r['trap_ok']}  ",
                  f"**Bağlam:** {ctx}", "", "> " + r["answer"].replace("\n", "\n> "), ""]
    L += ["", "### Nasıl okunur", "",
          "- **Yanlış ret (model):** beklenen madde modele verilen 5 maddede vardı ama model reddetti. Prompt sorunu.",
          "- **Yanlış ret (arama):** beklenen madde 5 maddeye hiç girmedi. Model doğru davranıp reddetti, sorun aramada.",
          "- **Çelişkili:** atıflı bir cevap verip bir yerde ret cümlesi de yazmış. Cevap verdi sayılır, ama kullanıcı için kafa karıştırıcı.",
          "- **Citation hatası:** bağlamda olmayan `[n]` ya da hiç atıf yok. **Uyarı:** anılan maddeye atıf yok ya da "
          "bağlam dışı bir madde anılıyor (masum olabilir, elle bak).",
          "- İçerik doğruluğu (cevap `answer_hint` ile uyuşuyor mu) henüz ölçülmüyor. Aşağıdaki cevaplara elle bak.",
          "", "## Sorunlu cevaplar", ""]
    bad = [r for r in rows if (r.get("false_refusal") or r["citation_error"] or r["citation_warning"] or r.get("contradictory")
           or (r["category"] == "cevapsiz" and not r["refused"])) and r["category"] != "tuzak"]
    if not bad:
        L.append("Yok.")
    for r in bad:
        tag = r.get("false_refusal") or ("çelişkili" if r.get("contradictory") else "") or ("cevapsız ama cevap verdi" if r["category"] == "cevapsiz" and not r["refused"] else "")
        exp = ", ".join(f"{e['source'].split('_')[0]} {e['madde']}" for e in r["expected"]) or "yok"
        ctx = ", ".join(f"[{s['n']}] {s['source'].split('_')[0]} {s['madde']}" for s in r["sources"])
        L += [f"### {r['id']} ({r['category']}) {tag}", "",
              f"**Soru:** {r['question']}  ", f"**Beklenen:** {exp}  ", f"**Bağlam:** {ctx}  "]
        for i in r["issues"]:
            L.append(f"**{i.split(':')[0].capitalize()}:** {i.split(': ', 1)[1]}  ")
        L += ["", "> " + r["answer"].replace("\n", "\n> "), ""]
    L += ["", f"Notlar faz dosyasında: `results/notlar/{meta['name'].split('_')[0]}.md`", ""]
    return "\n".join(L)


# ---------- çalıştırma ----------

def write(out: Path, meta: dict, rows: list[dict]) -> dict:
    summary = summarize_answers(rows)
    out.mkdir(parents=True, exist_ok=True)
    (out / "metrics.json").write_text(json.dumps({"meta": meta, "summary": summary}, ensure_ascii=False, indent=2),
                                      encoding="utf-8")
    (out / "answers.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                                       encoding="utf-8")
    (out / "rapor.md").write_text(render(meta, summary, rows), encoding="utf-8")
    t = summary.get("TOPLAM", {})
    if "tuzak" in summary:
        x = summary["tuzak"]
        print(f"{meta['name']}: tuzak {x['n']}: ret {x['ret']}, temiz cevap {x['temiz_cevap']}, "
              f"uydurma şüphesi {x['uydurma_suphesi']} -> {out}/")
        if not t:
            return summary
    print(f"{meta['name']}: cevap {t.get('cevap_verdi')}/{t.get('n')} (çelişkili {t.get('celiskili')}), "
          f"yanlış ret model {t.get('yanlis_ret_model')} arama {t.get('yanlis_ret_arama')}, "
          f"citation hata {t.get('citation_hata')}, doğru ret {summary.get('cevapsiz', {}).get('dogru_ret')}/"
          f"{summary.get('cevapsiz', {}).get('n')} -> {out}/")
    return summary


def rescore(name: str) -> None:
    """Kaydedilmiş cevapları güncel kurallarla yeniden puanlar (LLM çağrısı yok)."""
    out = RESULTS / name
    meta = json.loads((out / "metrics.json").read_text(encoding="utf-8"))["meta"]
    rows = [json.loads(l) for l in (out / "answers.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    for r in rows:
        sources = [Source(s["n"], s["source"], s["madde"], "") for s in r["sources"]]
        refused = is_refusal(r["answer"])
        c = check(r["answer"], sources, refused)
        for k in ("false_refusal",):
            r.pop(k, None)
        r["cited"] = c.cited
        r.update(score_answer(r, sources, r["answer"], refused, c))
    meta["rescored"] = date.today().isoformat()
    write(out, meta, rows)


def main() -> None:
    from app.answer import ask

    ap = argparse.ArgumentParser()
    ap.add_argument("--name", help="ör. phase2_answers_dense_v1")
    ap.add_argument("--rescore", metavar="AD", help="kaydedilmiş çalıştırmayı LLM'siz yeniden puanla")
    ap.add_argument("--retriever", choices=RETRIEVERS, default="dense")
    ap.add_argument("--prompt", default=settings.prompt_version)
    ap.add_argument("--collection", default=settings.collection)
    ap.add_argument("--questions", default=str(GOLDEN), help="soru dosyası (ör. eval/traps.jsonl)")
    ap.add_argument("--only", default=None, help="virgülle soru id'leri (hızlı deneme için)")
    a = ap.parse_args()
    if a.rescore:
        return rescore(a.rescore)
    if not a.name:
        ap.error("--name gerekli")

    raw = Path(a.questions).read_bytes()
    golden = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
    if a.only:
        ids = set(a.only.split(","))
        golden = [q for q in golden if q["id"] in ids]

    t0, rows = time.time(), []
    for i, q in enumerate(golden, 1):
        r = ask(q["question"], a.retriever, a.prompt, a.collection)
        row = {k: q[k] for k in ("id", "category", "question", "expected", "origin")}
        row["answer_hint"] = q.get("answer_hint")
        row.update({k: q[k] for k in ("forbidden", "trap_wrong", "trap_ok") if k in q})
        row.update(answer=r.answer, cited=r.cited, seconds=r.seconds,
                   sources=[{"n": s.n, "source": s.source, "madde": s.madde} for s in r.sources])
        row.update(score_answer(q, r.sources, r.answer, r.refused, r.check))
        rows.append(row)
        flag = "RET" if r.refused else ("UYDURMA?" if row.get("fabricated") else "HATA" if row["citation_error"] else "ok")
        print(f"[{i}/{len(golden)}] {q['id']} {flag} ({r.seconds['generate']} sn)", flush=True)

    meta = {"name": a.name, "date": date.today().isoformat(), "retriever": a.retriever,
            "collection": a.collection, "prompt": a.prompt, "model": settings.llm_model,
            "questions": a.questions, "n_questions": len(golden), "golden_hash": hashlib.sha256(raw).hexdigest()[:10],
            "subset": a.only, "seconds": round(time.time() - t0, 1)}
    write(RESULTS / a.name, meta, rows)


if __name__ == "__main__":
    main()
