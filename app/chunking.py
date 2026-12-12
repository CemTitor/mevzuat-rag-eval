"""Parçalama stratejileri (Faz 4.6). Üçü de aynı temiz metinden başlar (app/text.prepare).

- madde    : yapıya duyarlı; madde sınırından böler, uzun maddeyi 1500 karakterde (app/text.chunk_by_madde).
- fixed    : sabit boyut + örtüşme; madde sınırını bilmez (baz çizgisi). 800 karakter, 160 örtüşme:
             madde parçalarının medyanı 826 karakter, bağlama giren metin miktarı karşılaştırılabilir olsun.
- semantic : anlamsal; cümleleri embed eder, ardışık iki cümlenin benzerliği belgedeki en düşük
             %25'e düşünce böler. Madde sınırını bilmez. Parça 200-1500 karakter arasında tutulur
             (kısa grup bir sonrakine eklendiği için en uzunu ~1650 olabilir).

Sabit ve anlamsal parçalar birden çok maddeyi kapsayabilir. Eval etiketleri madde düzeyinde olduğu için
her parçanın kapsadığı maddeler `maddeler` alanına yazılır: parça bir maddeyle en az MIN_OVERLAP
karakter (madde daha kısaysa tamamı) örtüşüyorsa o maddeyi kapsar.
"""
from __future__ import annotations

import math
import re
import uuid
from typing import Callable

from app.text import Chunk, chunk_by_madde, madde_spans, prepare

STRATEGIES = ("madde", "fixed", "semantic")
FIXED_SIZE, FIXED_OVERLAP = 800, 160
SEM_PERCENTILE = 75            # bu yüzdelik dilimin üstündeki cümle arası uzaklıkta bölünür
# 75, parça boyutuna göre seçildi (recall'a bakılmadan): medyan 855 karakter, madde (826) ve sabit (795)
# parçalarla karşılaştırılabilir. 90'da medyan 1269'du; büyük parça recall@k'yı haksız yere yükseltir.
SEM_MIN, SEM_MAX = 200, 1500
MIN_OVERLAP = 100
_NAMESPACE = uuid.UUID("6f1c2a52-0000-4000-8000-6d657676617a")

Embedder = Callable[[list[str]], list[list[float]]]


def covered(spans: list[tuple[str, int, int, int]], start: int, end: int) -> list[str]:
    """[start, end) aralığının kapsadığı madde etiketleri (metindeki sırayla, tekrarsız)."""
    out: list[str] = []
    for label, _, s, e in spans:
        overlap = min(end, e) - max(start, s)
        if overlap > 0 and overlap >= min(MIN_OVERLAP, e - s) and label not in out:
            out.append(label)
    return out


def _make(source: str, strategy: str, i: int, text: str, start: int, end: int, spans) -> Chunk:
    maddeler = covered(spans, start, end) or ["GİRİŞ"]
    cid = str(uuid.uuid5(_NAMESPACE, f"{source}|{strategy}|{i}"))
    return Chunk(id=cid, source=source, madde=maddeler[0], part=i, text=text[start:end].strip(),
                 strategy=strategy, maddeler=maddeler)


# ---------- sabit boyut ----------

def fixed_windows(text: str, size: int = FIXED_SIZE, overlap: int = FIXED_OVERLAP) -> list[tuple[int, int]]:
    """Sabit pencereler. Kelimeyi ortadan bölmemek için bitiş son 50 karakterdeki boşluğa çekilir."""
    out, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            ws = text.rfind(" ", end - 50, end)
            nl = text.rfind("\n", end - 50, end)
            if max(ws, nl) > start:
                end = max(ws, nl)
        out.append((start, end))
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return out


def chunk_fixed(raw: str, source: str, strip_notes: bool = True) -> list[Chunk]:
    text = prepare(raw, strip_notes)
    spans = madde_spans(text)
    return [_make(source, "fixed", i, text, s, e, spans) for i, (s, e) in enumerate(fixed_windows(text))]


# ---------- anlamsal ----------

_SENT_END = re.compile(r"(?<=[.;:!?])\s+")


def _cap(s: int, e: int, text: str, max_chars: int) -> list[tuple[int, int]]:
    """Noktalama olmadan çok uzun süren "cümleyi" (liste, tablo) satır sonlarından max_chars altına böler."""
    out = []
    while e - s > max_chars:
        cut = text.rfind("\n", s + max_chars // 2, s + max_chars)
        if cut <= s:
            cut = text.rfind(" ", s + max_chars // 2, s + max_chars)
        if cut <= s:
            cut = s + max_chars
        out.append((s, cut))
        s = cut + 1
    out.append((s, e))
    return out


def sentences(text: str, min_chars: int = 40, max_chars: int = SEM_MAX) -> list[tuple[int, int]]:
    """Cümle aralıkları. Çok kısa parçalar ("a)", "Madde 5 –") bir sonrakine eklenir; max_chars'tan
    uzun olanlar satır sonlarından bölünür."""
    spans, start = [], 0
    for m in _SENT_END.finditer(text):
        spans.extend(_cap(start, m.start(), text, max_chars))
        start = m.end()
    if start < len(text):
        spans.extend(_cap(start, len(text), text, max_chars))
    merged: list[list[int]] = []
    carry = None
    for s, e in spans:
        if carry is not None:
            s = carry
            carry = None
        if e - s < min_chars:
            carry = s
            continue
        merged.append([s, e])
    if carry is not None:
        if merged:
            merged[-1][1] = len(text)
        else:
            merged.append([carry, len(text)])
    return [(s, e) for s, e in merged]


def _cos(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def semantic_groups(sents: list[tuple[int, int]], vectors: list[list[float]],
                    percentile: int = SEM_PERCENTILE, min_chars: int = SEM_MIN,
                    max_chars: int = SEM_MAX) -> list[tuple[int, int]]:
    """Cümleleri gruplar. Saf fonksiyon (vektörler dışarıdan), test edilir.
    1. Ardışık cümle uzaklığı (1 - cosine) belgedeki `percentile` diliminin üstündeyse orada böl.
    2. max_chars'ı aşacak grup en yakın cümle sınırında bölünür.
    3. min_chars'tan kısa grup bir sonrakine eklenir."""
    if not sents:
        return []
    dist = [1 - _cos(vectors[i], vectors[i + 1]) for i in range(len(sents) - 1)]
    thr = sorted(dist)[min(len(dist) - 1, int(len(dist) * percentile / 100))] if dist else 1.0
    groups: list[list[int]] = []
    cur = [sents[0][0], sents[0][1]]
    for i in range(1, len(sents)):
        s, e = sents[i]
        if dist[i - 1] > thr or e - cur[0] > max_chars:
            groups.append(cur)
            cur = [s, e]
        else:
            cur[1] = e
    groups.append(cur)
    out: list[list[int]] = []
    for g in groups:
        if out and out[-1][1] - out[-1][0] < min_chars:
            out[-1][1] = g[1]
        else:
            out.append(g)
    if len(out) > 1 and out[-1][1] - out[-1][0] < min_chars:
        out[-2][1] = out.pop()[1]
    return [(s, e) for s, e in out]


def chunk_semantic(raw: str, source: str, embedder: Embedder, strip_notes: bool = True) -> list[Chunk]:
    text = prepare(raw, strip_notes)
    spans = madde_spans(text)
    sents = sentences(text)
    vectors = embedder([text[s:e] for s, e in sents])
    return [_make(source, "semantic", i, text, s, e, spans)
            for i, (s, e) in enumerate(semantic_groups(sents, vectors))]


def chunk(raw: str, source: str, strategy: str, embedder: Embedder | None = None,
          strip_notes: bool = True) -> list[Chunk]:
    if strategy == "madde":
        return chunk_by_madde(raw, source, strip_notes=strip_notes)
    if strategy == "fixed":
        return chunk_fixed(raw, source, strip_notes)
    if strategy == "semantic":
        if embedder is None:
            raise ValueError("semantic stratejisi cümle embedding'i ister (embedder)")
        return chunk_semantic(raw, source, embedder, strip_notes)
    raise ValueError(f"bilinmeyen strateji: {strategy}; seçenekler: {STRATEGIES}")
