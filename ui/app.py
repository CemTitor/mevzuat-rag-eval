"""Mevzuat Asistanı arayüzü.

  uv run --group ui streamlit run ui/app.py
  (reranker'lı arama/eval için: uv run --group ui --group rerank streamlit run ui/app.py)

Sekmeler: Soru sor, Arama, Eval sonuçları, Karşılaştırma, Soru seti.
Veriyi results/ ve eval/ altındaki dosyalardan okur; yeni mantık içermez, scripts/ ile aynı
fonksiyonları kullanır.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))  # Streamlit sadece ui/ klasörünü yola ekler; scripts ve app import edilebilsin
os.chdir(ROOT)                 # .env ve data/ yolları göreli, nereden başlatılırsa başlatılsın çalışsın
RESULTS = ROOT / "results"
GOLDEN = ROOT / "eval" / "golden.jsonl"
CHUNKS = ROOT / "data" / "chunks.jsonl"

st.set_page_config(page_title="Mevzuat Asistanı", page_icon="⚖️", layout="wide")


# ---------- veri yükleme ----------

def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def list_runs() -> list[str]:
    """Yalnızca arama (retrieval) çalıştırmaları. Cevap eval'leri (scripts/run_answers.py) farklı
    metrik taşır (recall yok) ve per_question.jsonl yerine answers.jsonl yazar; burada atlanır."""
    return sorted(p.parent.name for p in RESULTS.glob("*/metrics.json")
                  if (p.parent / "per_question.jsonl").exists())


@st.cache_data
def load_run(name: str, mtime: float) -> tuple[dict, list[dict]]:  # mtime: dosya değişince cache düşsün
    d = RESULTS / name
    return json.loads((d / "metrics.json").read_text(encoding="utf-8")), read_jsonl(d / "per_question.jsonl")


def run_mtime(name: str) -> float:
    return (RESULTS / name / "metrics.json").stat().st_mtime


@st.cache_data
def load_chunk_texts() -> dict[tuple[str, str], str]:
    """(kaynak, madde) -> madde metni. Parçalar birleştirilir."""
    out: dict[tuple[str, str], list[tuple[int, str]]] = {}
    for c in read_jsonl(CHUNKS):
        out.setdefault((c["source"], c["madde"]), []).append((c.get("part", 0), c["text"]))
    return {k: "\n".join(t for _, t in sorted(v)) for k, v in out.items()}


def short(source: str, madde: str) -> str:
    return f"{source.split('_')[0]} {madde}"


# ---------- sekme 0: soru sor (cevap üretimi) ----------

def tab_ask() -> None:
    st.subheader("Soru sor")
    st.caption("Arama → ilk 5 madde → Qwen → [n] kaynaklı cevap (`app/answer.py`). Üretim soru başına ~8-20 sn.")
    golden = read_jsonl(GOLDEN)
    examples = ["(kendi sorunu yaz)"] + [f"{g['id']} · {g['category']} · {g['question']}" for g in golden]
    pick = st.selectbox("Hazır senaryo (soru setinden)", examples)
    default = "" if pick == examples[0] else pick.split(" · ", 2)[2]
    with st.form("ask"):
        q = st.text_area("Soru", value=default, height=80,
                         placeholder="Bilgi edinme başvurusu kaç iş günü içinde cevaplanır?")
        c1, c2 = st.columns(2)
        method = c1.selectbox("Arama yöntemi", _retrievers())
        prompts = sorted(p.stem for p in (ROOT / "prompts" / "answer").glob("*.yaml"))
        from app.config import settings
        version = c2.selectbox("Prompt", prompts, index=prompts.index(settings.prompt_version)
                               if settings.prompt_version in prompts else 0)
        go = st.form_submit_button("Sor", type="primary")
    if go and q.strip():
        try:
            from app.answer import ask
            with st.spinner("Aranıyor ve cevap üretiliyor..."):
                st.session_state["last_answer"] = ask(q.strip(), method, version)
        except Exception as e:
            st.error(f"Cevap üretilemedi: {e}\n\nQdrant ve Ollama çalışıyor mu? (`docker compose up -d`, `ollama serve`)")
            return
    r = st.session_state.get("last_answer")
    if r is None:
        return

    g = next((x for x in golden if x["question"] == r.question), None)
    if g is not None:
        exp = ", ".join(short(e["source"], e["madde"]) for e in g["expected"]) or "yok (cevapsız soru: ret beklenir)"
        st.info(f"Soru setinde **{g['id']}** ({g['category']}) · beklenen: {exp}")

    (st.warning if r.refused else st.success)("Model cevap vermeyi reddetti." if r.refused else "Cevap")
    st.markdown(r.answer)
    issues = r.issues()
    for level, msg in issues:
        (st.error if level == "hata" else st.warning)(f"{level.capitalize()}: {msg}")
    if not issues:
        st.caption("Doğrulama: temiz (`app/citations.py`)")
    st.caption(f"`{r.retriever}` · prompt `{r.prompt_version}` · `{r.model}` · "
               f"arama {r.seconds['retrieve']} sn · üretim {r.seconds['generate']} sn")

    st.markdown("**Modele verilen bağlam** (✅ = cevapta atıf yapıldı)")
    exp_keys = {(e["source"], e["madde"]) for e in g["expected"]} if g else set()
    for s in r.sources:
        tags = ("✅ " if s.n in r.cited else "▫️ ") + (" · 🎯 beklenen" if (s.source, s.madde) in exp_keys else "")
        with st.expander(f"[{s.n}] {short(s.source, s.madde)}  {tags}"):
            st.text(s.text)


# ---------- sekme 1: arama ----------

def tab_search() -> None:
    st.subheader("Arama")
    c1, c2, c3 = st.columns([5, 2, 1])
    q = c1.text_input("Soru", placeholder="İhalelerde geçici teminat en az hangi oranda alınır?")
    method = c2.selectbox("Yöntem", _retrievers(), help="dense: varsayılan · *_rerank: torch gerekir, "
                          "ilk açılışta model yüklenir (~10 sn), sonra soru başına ~2 sn")
    k = c3.number_input("k", 1, 20, 5)
    if not q:
        return
    try:
        from app.config import settings
        from app.retrieval import RETRIEVERS
        t0 = time.time()
        with st.spinner("Aranıyor..."):
            if method == "dense":  # dense'te benzerlik skorunu da göster
                from scripts.search import dense_search
                hits = [(h.payload, h.score) for h in dense_search(q, int(k))]
            else:
                hits = [(p, None) for p in RETRIEVERS[method](q, int(k))]
        st.caption(f"`{method}` · koleksiyon `{settings.collection}` · {time.time() - t0:.1f} sn")
    except Exception as e:  # Qdrant/Ollama kapalıysa veya torch yoksa arayüz çökmesin
        st.error(f"Arama başarısız: {e}\n\nQdrant ve Ollama çalışıyor mu? (`docker compose up -d`) "
                 "Reranker için arayüzü `--group rerank` ile başlat.")
        return
    for i, (p, score) in enumerate(hits, 1):
        label = f"{i}. {short(p['source'], p['madde'])}" + (f"  ·  skor {score:.3f}" if score is not None else "")
        with st.expander(label, expanded=i <= 2):
            st.caption(f"{p['source']} · parça {p.get('part', 0)}")
            st.text(p["text"])


# ---------- sekme 2: eval sonuçları ----------

def tab_results() -> None:
    st.subheader("Eval sonuçları")
    runs = list_runs()
    if not runs:
        st.info("Henüz sonuç yok. Aşağıdan bir eval çalıştır.")
    else:
        name = st.selectbox("Çalıştırma", runs, index=len(runs) - 1)
        metrics, rows = load_run(name, run_mtime(name))
        meta, summary = metrics["meta"], metrics["summary"]
        st.caption(f"{meta['date']} · retriever `{meta['retriever']}` · "
                   f"koleksiyon `{meta.get('collection', 'mevzuat')}` · {meta['n_questions']} soru · "
                   f"hash `{meta['golden_hash']}` · {meta['seconds']} s")

        t = summary["TOPLAM"]
        m = st.columns(4)
        m[0].metric("Recall@1", f"{t['recall@1']:.2f}")
        m[1].metric("Recall@5", f"{t['recall@5']:.2f}")
        m[2].metric("Recall@10", f"{t['recall@10']:.2f}")
        m[3].metric("MRR", f"{t['mrr']:.2f}")

        st.markdown("**Kategori bazlı**")
        order = [c for c in summary if c != "TOPLAM"] + ["TOPLAM"]  # TOPLAM her zaman en altta
        st.dataframe(pd.DataFrame(summary).T.loc[order], width="stretch")

        st.markdown("**Soru bazlı**")
        df = pd.DataFrame(rows)
        f1, f2, f3 = st.columns(3)
        cats = f1.multiselect("Kategori", sorted(df["category"].unique()))
        origins = f2.multiselect("Köken", sorted(df["origin"].unique()))
        only_bad = f3.checkbox("Sadece 1. sırada olmayanlar", value=True)
        view = df
        if cats:
            view = view[view["category"].isin(cats)]
        if origins:
            view = view[view["origin"].isin(origins)]
        if only_bad:
            view = view[view.apply(lambda r: r["category"] != "cevapsiz" and
                                   (None in r["ranks"] or max(r["ranks"]) > len(r["expected"])), axis=1)]
        st.caption(f"{len(view)} / {len(df)} soru")
        for _, r in view.iterrows():
            exp = ", ".join(short(e["source"], e["madde"]) for e in r["expected"])
            if r["category"] == "cevapsiz":
                label = f"⚪ {r['id']} · {r['question']}  (cevapsız)"
            else:
                ok = all(x == i + 1 for i, x in enumerate(sorted(x or 99 for x in r["ranks"])))
                label = f"{'🟢' if ok else '🔴'} {r['id']} · {r['question']}  → sıra {r['ranks']}"
            with st.expander(label):
                st.markdown(f"**Kategori:** {r['category']} · **Köken:** {r['origin']}  \n**Beklenen:** {exp}")
                if isinstance(r.get("top5"), list):
                    st.markdown("**İlk 5:** " + " → ".join(short(h["source"], h["madde"]) for h in r["top5"]))
                texts = load_chunk_texts()
                for e in r["expected"]:
                    body = texts.get((e["source"], e["madde"]))
                    if body:
                        with st.popover(f"Beklenen madde: {short(e['source'], e['madde'])}"):
                            st.text(body[:3000])

    st.divider()
    st.markdown("**Yeni eval çalıştır**")
    c1, c2, c3 = st.columns([3, 2, 1])
    new_name = c1.text_input("Ad", placeholder="gun2_bm25")
    retr = c2.selectbox("Retriever", _retrievers())
    from app.config import settings  # Arama sekmesiyle aynı koleksiyon (.env: COLLECTION)
    st.caption(f"Koleksiyon: `{settings.collection}`")
    if c3.button("Çalıştır", disabled=not new_name, width="stretch"):
        with st.spinner("Eval çalışıyor..."):
            p = subprocess.run([sys.executable, "-m", "scripts.run_eval", "--name", new_name, "--retriever", retr,
                                "--collection", settings.collection],
                               cwd=ROOT, capture_output=True, text=True)
        (st.success if p.returncode == 0 else st.error)((p.stdout or p.stderr).strip())
        if p.returncode == 0:
            st.cache_data.clear()
            st.rerun()


def _retrievers() -> list[str]:
    try:
        from scripts.run_eval import RETRIEVERS
        return list(RETRIEVERS)
    except Exception:
        return ["dense"]


# ---------- sekme 3: karşılaştırma ----------

def tab_compare() -> None:
    st.subheader("Karşılaştırma")
    runs = list_runs()
    chosen = st.multiselect("Çalıştırmalar", runs, default=runs)
    if not chosen:
        return
    data = {n: load_run(n, run_mtime(n))[0] for n in chosen}
    hashes = {n: d["meta"]["golden_hash"] for n, d in data.items()}
    if len(set(hashes.values())) > 1:
        st.warning(f"Soru setleri farklı, karşılaştırma yanıltıcı olabilir: {hashes}")

    rows = []
    for n, d in data.items():
        t = d["summary"]["TOPLAM"]
        row = {"Çalıştırma": n, "Retriever": d["meta"]["retriever"], "Soru": d["meta"]["n_questions"],
               "R@1": t["recall@1"], "R@5": t["recall@5"], "MRR": t["mrr"]}
        for c in ("tek_madde", "kelime_kesin", "parafraz", "cok_madde", "zor"):
            row[f"{c} R@5"] = d["summary"].get(c, {}).get("recall@5")
        rows.append(row)
    df = pd.DataFrame(rows).set_index("Çalıştırma")
    metric_cols = [c for c in df.columns if c not in ("Retriever", "Soru")]
    st.dataframe(df.style.apply(_shade, subset=metric_cols)
                 .format({c: _star_best(df[c].max()) for c in metric_cols}, na_rep="–"),
                 width="stretch")
    st.caption("Renk her sütunda ayrı: ★ ve parlak yeşil o sütunun en iyisi (eşitse hepsi), "
               "diğerleri değere göre soluklaşır. Göreli renk: 0.97 ile 1.00 arasındaki küçük fark da belirgin görünebilir.")

    if len(chosen) >= 2:
        st.markdown("**İki çalıştırma arasında farklı sonuç veren sorular**")
        a, b = st.columns(2)
        ra = a.selectbox("A", chosen, index=0)
        rb = b.selectbox("B", chosen, index=len(chosen) - 1)
        qa = {r["id"]: r for r in load_run(ra, run_mtime(ra))[1]}
        qb = {r["id"]: r for r in load_run(rb, run_mtime(rb))[1]}
        diff = []
        for qid in qa.keys() & qb.keys():
            x, y = qa[qid], qb[qid]
            if x["category"] == "cevapsiz" or x["ranks"] == y["ranks"]:
                continue
            diff.append({"id": qid, "soru": x["question"], "kategori": x["category"],
                         f"{ra} sıra": str(x["ranks"]), f"{rb} sıra": str(y["ranks"])})
        if diff:
            st.dataframe(pd.DataFrame(diff).sort_values("id"), width="stretch", hide_index=True)
        else:
            st.success("Sıralamalar aynı.")


def _shade(col: pd.Series) -> list[str]:
    """Sütun içinde göreli renk: en yüksek en koyu yeşil, aşama aşama açılır (matplotlib gerekmez)."""
    lo, hi = col.min(), col.max()
    out = []
    for v in col:
        if pd.isna(v):
            out.append("")
            continue
        if v == hi:  # sütunun en iyisi: dolu parlak yeşil + koyu yazı
            out.append("background-color: rgb(46, 204, 113); color: rgb(10, 30, 15); font-weight: 700")
            continue
        t = 0.0 if hi == lo else (v - lo) / (hi - lo)
        out.append(f"background-color: rgba(34, 160, 90, {0.06 + 0.44 * t:.2f})")
    return out


def _star_best(best: float):
    """Sütunun en iyi değerinin başına ★ koyar (renk görmeyen için de okunur)."""
    return lambda v: f"★ {v:.2f}" if v == best else f"{v:.2f}"


# ---------- sekme 4: soru seti ----------

def _run_label(name: str) -> str:
    """day2_dense_rerank_clean -> dense_rerank (sütun başlığı kısa olsun)."""
    for pre in ("day1_", "day2_", "day3_", "day4_", "day5_"):
        name = name.removeprefix(pre)
    return name.removesuffix("_clean") + (" (dipnotlu)" if name == "dense" else "")


def _fmt_ranks(ranks: list) -> str:
    return ", ".join("–" if x is None else str(x) for x in ranks)


def tab_golden() -> None:
    from scripts.difficulty import CLASSES, difficulty_table, golden_hash, load_runs

    st.subheader("Soru seti")
    rows = read_jsonl(GOLDEN)
    runs = load_runs()
    diff = {d["id"]: d for d in difficulty_table(runs)}

    counts = pd.Series([d["class"] for d in diff.values()]).value_counts()
    legend = sorted(CLASSES.items(), key=lambda kv: kv[1][0])
    cols = st.columns(len(legend))
    for col, (name, (_, icon, desc)) in zip(cols, legend):
        col.metric(f"{icon} {name}", int(counts.get(name, 0)), help=desc)
    with st.expander("Zorluk nasıl hesaplanıyor?"):
        st.markdown(
            f"Her soru, aynı soru setiyle (hash `{golden_hash()}`) koşulmuş **{len(runs)} çalıştırmanın** "
            "hepsindeki sonucuna göre sınıflanır. Bir çalıştırmada soru *bulundu* sayılır: beklenen maddelerin "
            "**hepsi ilk 5'te**. Yöntemler aileye ayrılır: anlam (`dense*`), kelime (`bm25*`), hibrit.\n\n"
            + "\n".join(f"- {icon} **{name}**: {desc}" for name, (_, icon, desc) in legend)
            + "\n\nSınıflar yukarıdan aşağı kontrol edilir: önce *herkes buldu mu* (kolay / sıralama zor), "
            "sonra *bir aile tamamen buldu mu* (anlam / kelime gerekir), sonra *çoğu kaçırdı mı* (zor). "
            "Tablodaki yöntem sütunları beklenen maddenin sırasıdır (– = ilk 20'de yok, 1-5 yeşil).\n\n"
            "Terminalden: `uv run python -m scripts.difficulty`")

    run_cols = {name: _run_label(name) for name in runs}
    df = pd.DataFrame([{
        "zorluk": f"{CLASSES[diff[r['id']]['class']][1]} {diff[r['id']]['class']}",
        "id": r["id"], "kategori": r["category"], "soru": r["question"],
        "beklenen": ", ".join(short(e["source"], e["madde"]) for e in r["expected"]),
        "ilk 5'te": diff[r["id"]]["found"],
        "ort. MRR": diff[r["id"]]["mean_rr"],
        **{label: _fmt_ranks(diff[r["id"]]["ranks"][name]) if name in diff[r["id"]]["ranks"] else ""
           for name, label in run_cols.items()},
        "köken": r.get("origin"), "ipucu": r.get("answer_hint"),
        "_order": CLASSES[diff[r["id"]]["class"]][0],
    } for r in rows]).sort_values(["_order", "ort. MRR", "id"]).drop(columns="_order")

    c1, c2, c3 = st.columns([2, 2, 3])
    classes = c1.multiselect("Zorluk", [f"{icon} {name}" for name, (_, icon, _) in legend])
    cats = c2.multiselect("Kategori ", sorted(df["kategori"].unique()))
    text = c3.text_input("Ara", placeholder="soru veya ipucunda geçen kelime")
    if classes:
        df = df[df["zorluk"].isin(classes)]
    if cats:
        df = df[df["kategori"].isin(cats)]
    if text:
        mask = df["soru"].str.contains(text, case=False, na=False) | df["ipucu"].str.contains(text, case=False, na=False)
        df = df[mask]
    st.caption(f"{len(df)} / {len(rows)} soru · en zordan kolaya sıralı · "
               "düzenleme için `eval/golden.jsonl` (hash değişir, eski çalıştırmalar yeniden koşulmalı)")

    def rank_color(v: str) -> str:
        """Yeşil: hepsi ilk 5'te ve biri 1. sırada · sarı: ilk 5'te ama 1. değil · kırmızı: ilk 5 dışında."""
        if not v:
            return ""
        parts = v.split(", ")
        if "–" in parts or max(int(x) for x in parts) > 5:
            return "background-color: rgba(231, 76, 60, 0.30)"
        if "1" in parts:
            return "background-color: rgba(46, 204, 113, 0.30)"
        return "background-color: rgba(241, 196, 15, 0.25)"

    styled = df.style.map(rank_color, subset=list(run_cols.values())).format({"ort. MRR": lambda v: "" if pd.isna(v) else f"{v:.2f}"})
    st.dataframe(styled, width="stretch", hide_index=True, column_config={
        "soru": st.column_config.TextColumn(width="medium"),
        "ipucu": st.column_config.TextColumn(width="small"),
    })


st.title("⚖️ Mevzuat Asistanı")
t0, t1, t2, t3, t4 = st.tabs(["Soru sor", "Arama", "Eval sonuçları", "Karşılaştırma", "Soru seti"])
with t0:
    tab_ask()
with t1:
    tab_search()
with t2:
    tab_results()
with t3:
    tab_compare()
with t4:
    tab_golden()
