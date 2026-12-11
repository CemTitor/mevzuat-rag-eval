"""LLM hakem (Faz 4.4): cevap doğruluğu, faithfulness ve atıf doğruluğu.

Hakem tek çağrıda etiket verir (prompts/judge/vN.yaml), sayıları kod hesaplar:
  - doğruluk  : dogru=1, kismen=0.5, yanlis=0 (beklenen cevap yoksa ölçülmez)
  - faithfulness: bağlamda karşılığı olan iddiaların oranı
  - atıf doğruluğu: atıflı iddialardan kaynağı tarafından gerçekten desteklenenlerin oranı
Hakem modeli cevap modelinden farklı (settings.judge_model). Kod kontrolleri (app/citations.py)
biçimi ölçer (etiket bağlamda mı); hakem içeriği ölçer (etiketin gösterdiği madde iddiayı söylüyor mu).
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Callable

import httpx
import yaml

from app.config import settings

PROMPTS = Path("prompts/judge")
CORRECTNESS = {"dogru": 1.0, "kismen": 0.5, "yanlis": 0.0}
LABELS = set(CORRECTNESS) | {"bilinmiyor"}

Chat = Callable[[list[dict], dict], str]


@dataclass
class Claim:
    text: str
    in_context: bool
    cites: list[int]
    supported: bool | None          # atıf yoksa None


@dataclass
class Verdict:
    correctness: str                # dogru / kismen / yanlis / bilinmiyor / hata
    reason: str
    claims: list[Claim] = field(default_factory=list)
    raw: str = ""

    @property
    def correctness_score(self) -> float | None:
        return CORRECTNESS.get(self.correctness)

    @property
    def faithfulness(self) -> float | None:
        return sum(c.in_context for c in self.claims) / len(self.claims) if self.claims else None

    @property
    def cited_claims(self) -> list[Claim]:
        return [c for c in self.claims if c.cites]

    @property
    def citation_accuracy(self) -> float | None:
        cc = self.cited_claims
        return sum(bool(c.supported) for c in cc) / len(cc) if cc else None

    def unsupported(self) -> list[Claim]:
        return [c for c in self.cited_claims if not c.supported]


@lru_cache(maxsize=4)
def load_prompt(version: str) -> dict:
    return yaml.safe_load((PROMPTS / f"{version}.yaml").read_text(encoding="utf-8"))


def _as_bool(v) -> bool:
    if isinstance(v, str):
        return v.strip().lower() in ("true", "evet", "1")
    return bool(v)


def parse_verdict(raw: str, n_sources: int) -> Verdict:
    """Hakem çıktısını okur. Bozuk JSON 'hata' etiketiyle döner (sessizce puan uydurulmaz).
    Bağlamda olmayan kaynak numarasına yapılan atıf desteklenmiyor sayılır."""
    m = re.search(r"\{.*\}", raw, re.S)
    try:
        d = json.loads(m.group(0) if m else raw)
    except (json.JSONDecodeError, AttributeError):
        return Verdict("hata", "hakem çıktısı JSON değil", raw=raw)
    label = str(d.get("dogruluk", "")).strip().lower().replace("ğ", "g").replace("ş", "s").replace("ı", "i")
    claims = []
    for c in d.get("iddialar") or []:
        if not isinstance(c, dict):
            continue
        cites = []
        for x in c.get("atif") or []:
            try:
                cites.append(int(str(x).upper().lstrip("[K").rstrip("]")))
            except ValueError:
                pass
        valid = bool(cites) and all(1 <= n <= n_sources for n in cites)
        supported = None if not cites else (valid and _as_bool(c.get("atif_destekliyor")))
        claims.append(Claim(str(c.get("iddia", "")), _as_bool(c.get("baglamda")), cites, supported))
    return Verdict(label if label in LABELS else "hata", str(d.get("gerekce", "")), claims, raw)


def ollama_judge_chat(messages: list[dict], options: dict) -> str:
    with httpx.Client(base_url=settings.ollama_url, timeout=600) as client:
        r = client.post("/api/chat", json={"model": settings.judge_model, "messages": messages,
                                            "stream": False, "format": "json", "options": options})
        r.raise_for_status()
        return r.json()["message"]["content"].strip()


def judge(question: str, answer: str, context: str, n_sources: int, hint: str | None = None,
          version: str | None = None, chat: Chat = ollama_judge_chat) -> Verdict:
    """context: cevap modelinin gördüğü bağlam, aynı [K1]-[K5] etiketleriyle (app.answer.format_context)."""
    p = load_prompt(version or settings.judge_prompt)
    messages = [
        {"role": "system", "content": p["system"].strip()},
        {"role": "user", "content": p["user"].format(question=question, hint=hint or "(yok)",
                                                       context=context, answer=answer)},
    ]
    return parse_verdict(chat(messages, p.get("params", {})), n_sources)


def citation_issues(v: Verdict) -> list[tuple[str, str]]:
    """/ask için: kaynağı tarafından desteklenmeyen atıflı iddialar kullanıcıya uyarı olarak."""
    return [("uyarı", f"Hakem: {', '.join(f'[K{n}]' for n in c.cites)} şu iddiayı desteklemiyor: {c.text}")
            for c in v.unsupported()]
