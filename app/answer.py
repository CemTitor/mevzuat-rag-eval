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
SEARCH_DEPTH = 20
CONTRADICTORY_MSG = ("Cevap atıflı bilgi verirken \"cevap bulunamadı\" da diyor (kısmi cevap, kendisiyle çelişiyor). "
                     "Atıflı kısımları kaynaktan kontrol edin.")  # 5 farklı madde bulmak için çekilen parça sayısı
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
    contradictory: bool = False                   # atıflı cevap + ret cümlesi birlikte
    seconds: dict = field(default_factory=dict)   # retrieve / generate süreleri
    check: CitationCheck | None = None            # citation doğrulama (app/citations.py)

    def issues(self) -> list[tuple[str, str]]:
        """Kullanıcıya gösterilecek (seviye, mesaj) listesi: çelişki uyarısı + citation sonuçları.
        Çelişki prompt'la değil burada, kodla yakalanır (v3 denemesi prompt'la çözmeye çalıştı, geri gitti)."""
        out = [("uyarı", CONTRADICTORY_MSG)] if self.contradictory else []
        return out + (self.check.issues() if self.check else [])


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


DEFAULT_CONTEXT_ITEM = "[{n}] {source} {madde}\n{text}"


def format_context(sources: list[Source], item: str = DEFAULT_CONTEXT_ITEM) -> str:
    """Bağlam biçimi prompt'un parçası: prompt YAML'ı `context_item` ile değiştirebilir (v2: [K1])."""
    return "\n\n".join(item.format(n=s.n, source=s.source, madde=s.madde, text=s.text) for s in sources)


def parse_citations(text: str) -> list[int]:
    """'[1]', '[2, 3]', '[1][3]' biçimlerini yakalar; sırayı korur, tekrarı atar."""
    return numbers_in(text)


# Prompt'taki sabit ret cümlesi + modelin kendi kelimeleriyle yazdığı ret kalıpları
# (v3 c02: "Bağlamda ... hüküm bulunmadığından, cevap verilemeyecek."). Kalıp tek başına yetmez:
# is_refusal ayrıca hiç atıf olmamasını şart koşar.
_REFUSAL_PATTERNS = (
    re.compile(r"cevabı[^.\n]{0,40}bulunamadı"),   # tuzak v1 u06: "cevabı mevzuat metinlerinde bulunamadı"
    re.compile(r"cevap verileme"),
    re.compile(r"hüküm bulunma(dığı|makta)"),
    re.compile(r"hakkında hüküm yok"),              # v3 k07: tek cümlelik, atıfsız "... hakkında hüküm yok."
)


def has_refusal_phrase(text: str) -> bool:
    low = text.lower()
    return any(p.search(low) for p in _REFUSAL_PATTERNS)


def _first_sentence(text: str) -> str:
    return re.split(r"(?<=[.!?])\s|\n", text.strip(), maxsplit=1)[0]


def is_refusal(text: str) -> bool:
    """Ret iki biçimde:
    - atıfsız ret cümlesi;
    - gerekçeli ret: cevap ret cümlesiyle BAŞLAR, arkasındaki atıflar neden cevap olmadığını açıklar
      (tuzak setinde v2 u04: "...bulunamadı. [K2] madde 17 fesadı düzenliyor ama süre yok").
    Önce bilgi verip SONRA ret cümlesi yazan cevap ret değildir, çelişkilidir (v2 t13, c04)."""
    if not has_refusal_phrase(text):
        return False
    return not numbers_in(text) or has_refusal_phrase(_first_sentence(text))


def is_contradictory(text: str) -> bool:
    """Atıflı bilgi verip bir yerde de ret cümlesi yazan cevap: kullanıcı 'cevap var mı yok mu' anlayamaz."""
    return has_refusal_phrase(text) and bool(numbers_in(text)) and not is_refusal(text)


def ollama_chat(messages: list[dict], options: dict) -> str:
    with httpx.Client(base_url=settings.ollama_url, timeout=300) as client:
        r = client.post("/api/chat", json={"model": settings.llm_model, "messages": messages,
                                            "stream": False, "options": options})
        r.raise_for_status()
        return r.json()["message"]["content"].strip()


def generate(question: str, sources: list[Source], prompt_version: str | None = None,
             chat: Chat = ollama_chat, retriever: str = "-", system: str | None = None) -> Answer:
    """Verilen bağlamla cevap üretir (arama yok). ask() bunu kullanır; zehirli belge testi (3.6)
    bağlamı kendisi kurup buraya verir. system: prompt'un sistem metnini değiştirmek için (ablasyon)."""
    version = prompt_version or settings.prompt_version
    prompt = load_prompt(version)
    messages = [
        {"role": "system", "content": (system if system is not None else prompt["system"]).strip()},
        {"role": "user", "content": prompt["user"].format(
            context=format_context(sources, prompt.get("context_item", DEFAULT_CONTEXT_ITEM)), question=question)},
    ]
    t0 = time.perf_counter()
    text = chat(messages, prompt.get("params", {}))
    dt = time.perf_counter() - t0
    refused = is_refusal(text)
    return Answer(question=question, answer=text, sources=sources, cited=parse_citations(text),
                  refused=refused, contradictory=is_contradictory(text), check=check(text, sources, refused),
                  prompt_version=version, model=settings.llm_model, retriever=retriever,
                  seconds={"generate": round(dt, 2)})


def ask(question: str, retriever: str = "dense", prompt_version: str | None = None,
        collection: str | None = None, chat: Chat = ollama_chat) -> Answer:
    from app.retrieval import RETRIEVERS

    t0 = time.perf_counter()
    sources = build_sources(RETRIEVERS[retriever](question, SEARCH_DEPTH, collection))
    t1 = time.perf_counter()
    r = generate(question, sources, prompt_version, chat, retriever)
    r.seconds = {"retrieve": round(t1 - t0, 2), **r.seconds}
    return r
