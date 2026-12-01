"""Cevap üretimi: soru -> arama -> ilk 5 madde -> Qwen -> [n] kaynaklı cevap.

Bağlam MADDE bazında numaralanır: aynı maddenin birden fazla parçası gelirse tek numara altında
birleşir. Böylece [n] her zaman bir (kanun, madde) çiftine karşılık gelir ve eval'deki R@5 ile
LLM'in gördüğü küme aynı olur (ilk 5 farklı madde).
"""
from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Callable

import httpx
import yaml

from app.citations import CitationCheck, check, numbers_in
from app.config import settings

PROMPTS = Path("prompts/answer")
TOP_ARTICLES = 5
SEARCH_DEPTH = 20  # 5 farklı madde bulmak için çekilen parça sayısı
REFUSAL = "Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı."

Chat = Callable[[list[dict], dict], str]


@dataclass
class Source:
    n: int
    source: str
    madde: str
    text: str


@dataclass
class Answer:
    question: str
    answer: str
    sources: list[Source]
    cited: list[int]                  # cevapta geçen [n] numaraları (sırayla, tekrarsız)
    refused: bool
    prompt_version: str
    model: str
    retriever: str
    seconds: dict = field(default_factory=dict)   # retrieve / generate süreleri
    check: CitationCheck | None = None            # citation doğrulama (app/citations.py)


@lru_cache(maxsize=8)
def load_prompt(version: str) -> dict:
    return yaml.safe_load((PROMPTS / f"{version}.yaml").read_text(encoding="utf-8"))


def build_sources(hits: list[dict], k: int = TOP_ARTICLES) -> list[Source]:
    """Parça listesinden ilk k farklı maddeyi çıkarır; aynı maddenin parçaları birleşir."""
    by_key: dict[tuple[str, str], Source] = {}
    for h in hits:
        key = (h["source"], h["madde"])
        if key in by_key:
            by_key[key].text += "\n" + h["text"]
        elif len(by_key) < k:
            by_key[key] = Source(len(by_key) + 1, h["source"], h["madde"], h["text"])
    return list(by_key.values())


def format_context(sources: list[Source]) -> str:
    return "\n\n".join(f"[{s.n}] {s.source} {s.madde}\n{s.text}" for s in sources)


def parse_citations(text: str) -> list[int]:
    """'[1]', '[2, 3]', '[1][3]' biçimlerini yakalar; sırayı korur, tekrarı atar."""
    return numbers_in(text)


def is_refusal(text: str) -> bool:
    return "cevabı bulunamadı" in text.lower()


def ollama_chat(messages: list[dict], options: dict) -> str:
    with httpx.Client(base_url=settings.ollama_url, timeout=300) as client:
        r = client.post("/api/chat", json={"model": settings.llm_model, "messages": messages,
                                            "stream": False, "options": options})
        r.raise_for_status()
        return r.json()["message"]["content"].strip()


def ask(question: str, retriever: str = "dense", prompt_version: str | None = None,
        collection: str | None = None, chat: Chat = ollama_chat) -> Answer:
    from app.retrieval import RETRIEVERS

    version = prompt_version or settings.prompt_version
    prompt = load_prompt(version)

    t0 = time.perf_counter()
    sources = build_sources(RETRIEVERS[retriever](question, SEARCH_DEPTH, collection))
    t1 = time.perf_counter()
    messages = [
        {"role": "system", "content": prompt["system"].strip()},
        {"role": "user", "content": prompt["user"].format(context=format_context(sources), question=question)},
    ]
    text = chat(messages, prompt.get("params", {}))
    t2 = time.perf_counter()

    refused = is_refusal(text)
    return Answer(question=question, answer=text, sources=sources, cited=parse_citations(text),
                  refused=refused, check=check(text, sources, refused), prompt_version=version, model=settings.llm_model,
                  retriever=retriever, seconds={"retrieve": round(t1 - t0, 2), "generate": round(t2 - t1, 2)})
