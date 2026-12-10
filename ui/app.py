"""Mevzuat Asistanı arayüzü.

  uv run --group ui streamlit run ui/app.py
  (reranker'lı arama/eval için: uv run --group ui --group rerank streamlit run ui/app.py)

Sekmeler: Agent, Soru sor, Arama, Eval sonuçları, Karşılaştırma, Soru seti.
Veriyi results/ ve eval/ altındaki dosyalardan okur; yeni mantık içermez, scripts/ ile aynı
fonksiyonları kullanır.
"""
from __future__ import annotations

import json
import os
import re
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


# ---------- hangi sekme hangi parçayı kullanıyor ----------

# Sistem parçaları (sabit sıra). Her sekmenin başında kullanılanlar renkli, kullanılmayanlar gri ve üstü çizili.
PARTS = {
    "arama": ("Arama", "blue", ":material/search:"),          # Qdrant/BM25 (app/retrieval.py)
    "llm": ("LLM", "violet", ":material/psychology:"),        # Qwen cevap üretimi (Ollama)
    "arac": ("Araç çağrısı (MCP)", "orange", ":material/build:"),  # model aracı kendisi seçer (mcp/)
    "sql": ("SQL", "green", ":material/database:"),           # SQLite istatistik (app/db.py)
}
TAB_PARTS = {
    "Agent": ("arama", "llm", "arac", "sql"),
    "Soru sor": ("arama", "llm"),
    "Arama": ("arama",),
    "Eval sonuçları": ("arama",),
    "Karşılaştırma": (),
    "Soru seti": (),
}


def _uses(tab: str, note: str = "") -> None:
    used = TAB_PARTS[tab]
    badges = [f":{color}-badge[{icon} {label}]" if key in used else f":gray-badge[~~{label}~~]"
              for key, (label, color, icon) in PARTS.items()]
    st.markdown("Kullanılan: " + " ".join(badges) + (f"  \n:small[{note}]" if note else ""))


# ---------- soru seti yardımcıları (Soru sor + Arama) ----------

HARD = ROOT / "eval" / "hard.jsonl"


def _eval_questions() -> list[dict]:
    """Golden + zor set: hazır senaryo listesi ve beklenen madde bilgisi için."""
    return read_jsonl(GOLDEN) + read_jsonl(HARD)


def _pick_question(key: str) -> str:
    qs = _eval_questions()
    options = ["(kendi sorunu yaz)"] + [f"{g['id']} · {g['category']} · {g['question']}" for g in qs]
    pick = st.selectbox("Hazır senaryo (soru setinden)", options, key=key)
    return "" if pick == options[0] else pick.split(" · ", 2)[2]


def _expected(question: str) -> tuple[dict | None, set[tuple[str, str]]]:
    """Soru setteyse: kaydı ve beklenen (kaynak, madde) kümesi. Bilgi kutusunu da çizer."""
    g = next((x for x in _eval_questions() if x["question"] == question.strip()), None)
    if g is None:
        return None, set()
    exp = ", ".join(short(e["source"], e["madde"]) for e in g["expected"]) or "yok (cevapsız soru: ret beklenir)"
    st.info(f"Soru setinde **{g['id']}** ({g['category']}) · beklenen: {exp}")
    return g, {(e["source"], e["madde"]) for e in g["expected"]}


# ---------- sekme 0: soru sor (cevap üretimi) ----------

COMPARE = ("dense", "hybrid")  # karşılaştırma modunda yan yana çalışan iki yöntem


def _show_answer(r, exp_keys: set[tuple[str, str]]) -> None:
    (st.warning if r.refused else st.success)("Model cevap vermeyi reddetti." if r.refused else "Cevap")
    st.markdown(r.answer)
    issues = r.issues()
    for level, msg in issues:
        (st.error if level == "hata" else st.warning)(f"{level.capitalize()}: {msg}")
    if not issues:
        st.caption("Doğrulama: temiz (`app/citations.py`)")
    st.caption(f"`{r.retriever}` · prompt `{r.prompt_version}` · `{r.model}` · "
               f"arama {r.seconds['retrieve']} sn · üretim {r.seconds['generate']} sn")
    if exp_keys:
        found = sum((s.source, s.madde) in exp_keys for s in r.sources)
        st.caption(f"Beklenen maddelerden {found} / {len(exp_keys)} bağlamda")
    st.markdown("**Modele verilen bağlam** (✅ = cevapta atıf yapıldı)")
    for s in r.sources:
        tags = ("✅ " if s.n in r.cited else "▫️ ") + (" · 🎯 beklenen" if (s.source, s.madde) in exp_keys else "")
        with st.expander(f"[{s.n}] {short(s.source, s.madde)}  {tags}"):
            st.text(s.text)


def tab_ask() -> None:
    st.subheader("Soru sor")
    _uses("Soru sor", "Sabit akış: her soruda önce arama, sonra LLM. Model araç seçmez.")
    st.caption("Arama → ilk 5 madde → Qwen → [n] kaynaklı cevap (`app/answer.py`). Üretim soru başına ~8-20 sn.")
    default = _pick_question("ask_pick")
    compare = st.toggle("Dense ve hibrit yan yana", key="ask_compare",
                        help="Aynı soru iki arama yöntemiyle cevaplanır; süre iki katına çıkar.")
    with st.form("ask"):
        q = st.text_area("Soru", value=default, height=80,
                         placeholder="Bilgi edinme başvurusu kaç iş günü içinde cevaplanır?")
        c1, c2 = st.columns(2)
        method = c1.selectbox("Arama yöntemi", _retrievers(), disabled=compare,
                              help="Karşılaştırma açıkken: " + " ve ".join(COMPARE))
        prompts = sorted(p.stem for p in (ROOT / "prompts" / "answer").glob("*.yaml"))
        from app.config import settings
        version = c2.selectbox("Prompt", prompts, index=prompts.index(settings.prompt_version)
                               if settings.prompt_version in prompts else 0)
        go = st.form_submit_button("Sor", type="primary")
    if go and q.strip():
        try:
            from app.answer import ask
            methods = COMPARE if compare else (method,)
            with st.spinner("Aranıyor ve cevap üretiliyor..."):
                st.session_state["last_answers"] = [ask(q.strip(), m, version) for m in methods]
        except Exception as e:
            st.error(f"Cevap üretilemedi: {e}\n\nQdrant ve Ollama çalışıyor mu? (`docker compose up -d`, `ollama serve`)")
            return
    answers = st.session_state.get("last_answers")
    if not answers:
        return

    _, exp_keys = _expected(answers[0].question)
    if len(answers) == 1:
        _show_answer(answers[0], exp_keys)
        return
    for col, r in zip(st.columns(len(answers)), answers):
        with col:
            st.markdown(f"#### `{r.retriever}`")
            _show_answer(r, exp_keys)


# ---------- sekme: agent (MCP + araç kullanımı) ----------

AGENT_SET = ROOT / "eval" / "agent.jsonl"
MCP_DIR = ROOT / "mcp"
TOOL_ICONS = {"query_db": ":material/database:", "get_madde": ":material/article:",
              "search_mevzuat": ":material/search:"}


def _agent_events(question: str):
    """TS agent'ını (mcp/scripts/agent.ts --json) alt süreç olarak çalıştırır, satır satır olay döner.
    Agent mantığı TS tarafında kalır; arayüz yalnızca olayları gösterir (terminalle aynı davranış)."""
    p = subprocess.Popen(["node", "scripts/agent.ts", "--json", question], cwd=MCP_DIR,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    assert p.stdout is not None
    for line in p.stdout:
        if line.strip():
            yield json.loads(line)
    if p.wait() != 0 and p.stderr is not None:
        err = p.stderr.read().strip()
        if err:
            yield {"type": "error", "message": err[-1500:]}


def _show_step(s: dict, state: str = "complete") -> None:
    label = f"{s['tool']}  ·  {'hata' if s['isError'] else 'tamam'}" + ("  ·  argüman onarıldı" if s.get("repaired") else "")
    with st.status(label, type="step", state="error" if s["isError"] else state):
        st.code(s["args"].get("sql") or json.dumps(s["args"], ensure_ascii=False), language="sql" if "sql" in s["args"] else "json")
        st.text(s["result"])


def tab_agent() -> None:
    st.subheader("Agent")
    _uses("Agent", "Model hangi aracı kullanacağına kendisi karar verir; arama ve SQL birer araç.")
    st.caption("Qwen araçları kendisi seçer: `query_db` (SQL istatistik), `get_madde` (madde metni), "
               "`search_mevzuat` (anlamsal arama). Araçlar MCP sunucusundan (`mcp/src/server.ts`) gelir, "
               "o da bu API'yi çağırır. Gerekenler: `uv run uvicorn app.api:app --port 8000`, Ollama, Node.")
    examples = read_jsonl(AGENT_SET)
    options = ["(kendi sorunu yaz)"] + [f"{e['id']} · {e['question']}" for e in examples]
    pick = st.selectbox("Hazır soru (agent eval setinden)", options, key="agent_pick")
    default = "" if pick == options[0] else pick.split(" · ", 1)[1]
    with st.form("agent"):
        q = st.text_area("Soru", value=default, height=80,
                         placeholder="4734 sayılı kanunda kaç madde var ve 21. madde ne diyor?")
        go = st.form_submit_button("Çalıştır", type="primary")

    if go and q.strip():
        result, steps = None, []
        with st.chat_message("assistant", avatar=":material/smart_toy:"):
            with st.status(":shimmer[Araçlar çalışıyor]", type="compact", expanded=True) as box:
                try:
                    for ev in _agent_events(q.strip()):
                        if ev["type"] == "step":
                            steps.append(ev)
                            _show_step(ev)
                        elif ev["type"] == "result":
                            result = ev
                        else:
                            st.error(ev.get("message", "bilinmeyen hata"))
                except FileNotFoundError:
                    st.error("`node` bulunamadı. Node 22+ kurulu ve PATH'te olmalı.")
                box.update(label=f"{len(steps)} araç çağrısı", state="complete" if result else "error",
                           expanded=False)
        st.session_state["agent_last"] = {"question": q.strip(), "result": result, "steps": steps}
        if result is None:
            st.error("Agent sonuç üretmedi. API (8000) ve Ollama çalışıyor mu? `curl localhost:8000/health`")
            return

    last = st.session_state.get("agent_last")
    if not last or not last["result"]:
        return
    r = last["result"]
    if not go:  # önceki çalıştırma: adımları yeniden göster
        with st.chat_message("assistant", avatar=":material/smart_toy:"):
            with st.status(f"{len(r['steps'])} araç çağrısı", type="compact", state="complete"):
                for s in r["steps"]:
                    _show_step(s)
    (st.warning if r["stoppedBy"] == "max_steps" else st.success)(
        "Adım sınırına ulaşıldı." if r["stoppedBy"] == "max_steps" else "Cevap")
    st.markdown(r["answer"])
    st.caption(f"`{r['model']}` · prompt `{r['prompt']}` · {len(r['steps'])} araç · {r['modelCalls']} model çağrısı · "
               f"{r['seconds']} sn · bitiş: {r['stoppedBy']}")
    ex = next((e for e in examples if e["question"] == last["question"]), None)
    if ex:
        used = [s["tool"] for s in r["steps"]]  # agent_eval.ts ile aynı kural
        tools_ok = any(all(t in used for t in combo) for combo in ex["tools_any_of"])
        facts = [(f, bool(re.search(f, r["answer"], re.IGNORECASE))) for f in ex["facts"]]
        st.info(f"Eval setinde **{ex['id']}** · beklenen araçlar: "
                + " veya ".join("+".join(c) for c in ex["tools_any_of"])
                + f" → {'✅' if tools_ok else '❌'} · beklenen bilgiler: "
                + ", ".join(f"`{f}` {'✅' if ok else '❌'}" for f, ok in facts))


# ---------- sekme 1: arama ----------

def tab_search() -> None:
    st.subheader("Arama")
    _uses("Arama", "LLM yok: yalnızca bulunan maddeler.")
    default = _pick_question("search_pick")
    c1, c2, c3 = st.columns([5, 2, 1])
    q = c1.text_input("Soru", value=default, placeholder="İhalelerde geçici teminat en az hangi oranda alınır?")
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

    _, exp_keys = _expected(q)
    if exp_keys:
        ranks = {key: next((i for i, (p, _) in enumerate(hits, 1) if (p["source"], p["madde"]) == key), None)
                 for key in exp_keys}
        st.caption("Beklenen maddelerin sırası: " + " · ".join(
            f"{short(*key)} → {r if r else f'ilk {int(k)} içinde yok'}" for key, r in sorted(ranks.items())))
    for i, (p, score) in enumerate(hits, 1):
        tag = "  ·  🎯 beklenen" if (p["source"], p["madde"]) in exp_keys else ""
        label = f"{i}. {short(p['source'], p['madde'])}" + (f"  ·  skor {score:.3f}" if score is not None else "") + tag
        with st.expander(label, expanded=i <= 2):
            st.caption(f"{p['source']} · parça {p.get('part', 0)}")
            st.text(p["text"])


# ---------- sekme 2: eval sonuçları ----------

def tab_results() -> None:
    st.subheader("Eval sonuçları")
    _uses("Eval sonuçları", "Kayıtlı sonuçları okur; arama yalnızca yeni eval çalıştırınca.")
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

def _question_sets() -> dict[str, str]:
    """İçerik hash'i -> soru dosyası adı (eval/*.jsonl). Çalıştırmalar meta'daki hash ile eşlenir:
    dosya adı değişse de içerik aynıysa aynı set sayılır."""
    import hashlib  # run_eval.py ile aynı: sha256'nın ilk 10 hanesi
    return {hashlib.sha256(p.read_bytes()).hexdigest()[:10]: p.name for p in sorted((ROOT / "eval").glob("*.jsonl"))}


def _compare_table(names: list[str], data: dict[str, dict]) -> None:
    cats = []  # sütun sırası: setteki kategoriler ilk görüldüğü sırayla, cevapsız hariç (recall yok)
    for n in names:
        cats += [c for c in data[n]["summary"] if c not in ("TOPLAM", "cevapsiz", *cats)]
    rows = []
    for n in names:
        d = data[n]
        t = d["summary"]["TOPLAM"]
        row = {"Çalıştırma": n, "Retriever": d["meta"]["retriever"], "Soru": d["meta"]["n_questions"],
               "R@1": t["recall@1"], "R@5": t["recall@5"], "MRR": t["mrr"]}
        if len(cats) > 1:
            for c in cats:
                row[f"{c} R@5"] = d["summary"].get(c, {}).get("recall@5")
        rows.append(row)
    df = pd.DataFrame(rows).set_index("Çalıştırma")
    metric_cols = [c for c in df.columns if c not in ("Retriever", "Soru")]
    st.dataframe(df.style.apply(_shade, subset=metric_cols)
                 .format({c: _star_best(df[c].max()) for c in metric_cols}, na_rep="–"),
                 width="stretch")


def tab_compare() -> None:
    st.subheader("Karşılaştırma")
    _uses("Karşılaştırma", "Model çalışmaz: kayıtlı sonuçlar (results/).")
    runs = list_runs()
    chosen = st.multiselect("Çalıştırmalar", runs, default=runs)
    if not chosen:
        return
    data = {n: load_run(n, run_mtime(n))[0] for n in chosen}
    sets = _question_sets()
    groups: dict[str, list[str]] = {}
    for n in chosen:
        groups.setdefault(data[n]["meta"]["golden_hash"], []).append(n)

    st.caption("Her soru seti ayrı tablo: farklı setlerin skorları birbiriyle karşılaştırılmaz. "
               "Renk her sütunda ayrı: ★ ve parlak yeşil o sütunun en iyisi (eşitse hepsi), "
               "diğerleri değere göre soluklaşır.")
    for h, names in groups.items():
        fname = sets.get(h, "bilinmeyen set (dosya değişmiş)")
        st.markdown(f"**{fname}** · {data[names[0]]['meta']['n_questions']} soru · hash `{h}`")
        _compare_table(names, data)

    st.markdown("**İki çalıştırma arasında farklı sonuç veren sorular**")
    a, b = st.columns(2)
    ra = a.selectbox("A", chosen, index=0)
    same = [n for n in chosen if data[n]["meta"]["golden_hash"] == data[ra]["meta"]["golden_hash"] and n != ra]
    if not same:
        st.info("Bu setle koşulmuş başka çalıştırma seçili değil.")
        return
    rb = b.selectbox("B (aynı soru seti)", same, index=len(same) - 1)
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
    """phase2_dense_rerank_clean -> dense_rerank (sütun başlığı kısa olsun)."""
    for pre in ("phase1_", "phase2_", "phase3_", "phase4_", "phase5_"):
        name = name.removeprefix(pre)
    return name.removesuffix("_clean") + (" (dipnotlu)" if name == "dense" else "")


def _fmt_ranks(ranks: list) -> str:
    return ", ".join("–" if x is None else str(x) for x in ranks)


def tab_golden() -> None:
    from scripts.difficulty import CLASSES, difficulty_table, golden_hash, load_runs

    st.subheader("Soru seti")
    _uses("Soru seti", "Model çalışmaz: eval/golden.jsonl ve kayıtlı sonuçlar.")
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
ta, t0, t1, t2, t3, t4 = st.tabs([":material/smart_toy: Agent", ":material/chat: Soru sor", ":material/search: Arama",
                                  ":material/analytics: Eval sonuçları", ":material/compare_arrows: Karşılaştırma",
                                  ":material/list: Soru seti"])
with ta:
    tab_agent()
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
