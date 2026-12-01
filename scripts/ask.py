"""Soru sor, kaynaklı cevap al:

  uv run python -m scripts.ask "Bilgi edinme başvurusu kaç günde cevaplanır?"
  uv run python -m scripts.ask "..." --retriever dense_rerank --prompt v1 --show-context
"""
import argparse

from app.answer import ask
from app.retrieval import RETRIEVERS

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("--retriever", choices=RETRIEVERS, default="dense")
    ap.add_argument("--prompt", default=None, help="prompts/answer/<sürüm>.yaml (varsayılan .env)")
    ap.add_argument("--collection", default=None)
    ap.add_argument("--show-context", action="store_true", help="LLM'e giden madde metinlerini de yaz")
    a = ap.parse_args()

    r = ask(a.question, a.retriever, a.prompt, a.collection)
    print(r.answer, "\n")
    print("Kaynaklar:")
    for s in r.sources:
        mark = "*" if s.n in r.cited else " "
        print(f" {mark}[{s.n}] {s.source} {s.madde}")
        if a.show_context:
            print("     " + s.text[:400].replace("\n", " ") + "\n")
    print(f"\n* = cevapta atıf yapılan · ret: {r.refused} · prompt {r.prompt_version} · {r.model} · "
          f"{r.retriever} · arama {r.seconds['retrieve']} sn, üretim {r.seconds['generate']} sn")
    issues = r.check.issues()
    print("Citation doğrulama: " + ("temiz" if not issues else ""))
    for level, msg in issues:
        print(f"  {level.upper()}: {msg}")
