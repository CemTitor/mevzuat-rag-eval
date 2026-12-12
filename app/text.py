"""Türkçe metin normalizasyonu ve madde bazlı parçalama (chunking).

Neden madde bazlı? Mevzuatta anlamın birimi "madde"dir. Sabit 500 karakterlik
parçalama bir maddeyi ortadan böler; hem retrieval kalitesi düşer hem de
"Madde 21/b" gibi kesin bir kaynak gösterilemez.
"""
from __future__ import annotations

import re
import uuid
from dataclasses import asdict, dataclass, field

# "MADDE 21 –", "Madde 4-", "EK MADDE 3 –", "GEÇİCİ MADDE 1 –"
_MADDE_RE = re.compile(
    r"^[ \t]*((?:EK|GEÇİCİ|Ek|Geçici)?[ \t]*(?:MADDE|Madde)[ \t]+\d+[A-Za-z/]*)[ \t]*[-–—]",
    re.MULTILINE,
)
_NAMESPACE = uuid.UUID("6f1c2a52-0000-4000-8000-6d657676617a")  # sabit -> idempotent id


def tr_lower(s: str) -> str:
    """Python'un lower()'ı 'I'yı 'i' yapar, 'İ'yı 'i̇' (noktalı) yapar. Türkçe için düzelt."""
    return s.replace("I", "ı").replace("İ", "i").lower()


def tr_upper(s: str) -> str:
    return s.replace("i", "İ").replace("ı", "I").upper()


def tokenize(s: str) -> list[str]:
    """BM25 için basit tokenizer (Türkçe küçük harf + harf/rakam dizileri)."""
    return re.findall(r"\w+", tr_lower(s))


def clean(text: str) -> str:
    text = text.replace("­", "")              # yumuşak tire
    text = re.sub(r"-\n(\w)", r"\1", text)          # satır sonu heceleme
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


# Sayfa altı dipnotu: "162 2/7/2018 tarihli ve 703 sayılı KHK'nin ... değiştirilmiştir."
# pypdf bunları madde metninin arasına karıştırır. Başlangıç: satır başında dipnot no + tarih.
# Bitiş: "-mıştır./-miştir./-muştur./-müştür." ile biten satır (eklenmiştir, değiştirilmiştir...).
_FN_START = re.compile(r"^\s*\d{1,3}\s+\d{1,2}/\d{1,2}/\d{4}\s+tarihli")
_FN_END = re.compile(r"(?:m[ıiuü]şt[ıiuü]r|ed[ıi]lm[ıi]şt[ıi]r)\.[\s\"”’)]*$")
_FN_MAX_LINES = 8  # bitiş bulunamazsa bu kadar satırdan sonra vazgeç (madde metnini silmemek için)


def strip_footnotes(text: str) -> tuple[str, int]:
    """Dipnot bloklarını siler. (temiz metin, silinen dipnot sayısı) döner.

    Muhafazakâr: bitiş satırı _FN_MAX_LINES içinde bulunamazsa blok silinmez.
    """
    lines, out, removed, i = text.split("\n"), [], 0, 0
    while i < len(lines):
        if _FN_START.match(lines[i]):
            end = next((j for j in range(i, min(i + _FN_MAX_LINES, len(lines)))
                        if _FN_END.search(lines[j].strip())), None)
            if end is not None:
                removed += 1
                i = end + 1
                continue
        out.append(lines[i])
        i += 1
    return "\n".join(out), removed


@dataclass
class Chunk:
    id: str
    source: str      # kaynak belge adı (ör. "4734_kamu_ihale_kanunu")
    madde: str       # "MADDE 21" / "GİRİŞ"
    part: int        # uzun maddeler bölünürse parça no
    text: str
    occurrence: int = 0  # aynı etiketin belgede kaçıncı geçişi (0 = asıl kanun maddesi)
    strategy: str = "madde"  # parçalama stratejisi (Faz 4.6): madde | fixed | semantic
    maddeler: list[str] = field(default_factory=list)  # kapsadığı maddeler; boşsa [madde]

    def to_dict(self) -> dict:
        return asdict(self)


def embed_text(c: dict) -> str:
    """Embedding'e ve BM25'e giren metin. Madde stratejisinde etiket öne eklenir ("4734 MADDE 21"
    sorgusu doğru yeri bulsun); bu yapıyı bilmek o stratejinin parçası. Sabit ve anlamsal
    stratejiler madde sınırını bilmez: yalnızca kaynak adı eklenir (madde başlığı metnin içindeyse
    zaten aranabilir)."""
    if c.get("strategy", "madde") == "madde":
        return f"{c['source']} {c['madde']}\n{c['text']}"
    return f"{c['source']}\n{c['text']}"


def covered_maddeler(c: dict) -> list[str]:
    """Parçanın kapsadığı madde etiketleri (eski parça dosyalarında alan yok: [madde])."""
    return c.get("maddeler") or [c["madde"]]


def _split_long(text: str, max_chars: int, overlap: int) -> list[str]:
    if len(text) <= max_chars:
        return [text]
    parts, start = [], 0
    while start < len(text):
        end = min(start + max_chars, len(text))
        if end < len(text):  # cümle/paragraf sınırında kesmeye çalış
            cut = max(text.rfind("\n", start, end), text.rfind(". ", start, end))
            if cut > start + max_chars // 2:
                end = cut + 1
        parts.append(text[start:end].strip())
        if end >= len(text):
            break
        start = end - overlap
    return parts


def prepare(text: str, strip_notes: bool = False) -> str:
    """Ham belge metni → temizlenmiş metin. Bütün parçalama stratejileri aynı metinden başlar."""
    if strip_notes:
        text, _ = strip_footnotes(text)
    return clean(text)


def madde_spans(text: str) -> list[tuple[str, int, int, int]]:
    """Temiz metindeki maddeler: (etiket, occurrence, başlangıç, bitiş). Madde stratejisi parçalar;
    diğer stratejiler parçanın hangi maddeleri kapsadığını bununla bulur (eval etiketleri madde düzeyinde).

    Aynı etiket bir belgede birden çok kez geçebilir: değiştirici kanunların eklediği
    "Geçici Madde 1" numaralandırmayı sıfırdan başlatır. occurrence olmadan id'ler çakışır
    ve Qdrant'ta ikinci madde birinciyi sessizce ezer."""
    matches = list(_MADDE_RE.finditer(text))
    sections: list[tuple[str, int, int]] = []
    if not matches:
        sections.append(("TÜM METİN", 0, len(text)))
    else:
        if matches[0].start() > 0 and text[: matches[0].start()].strip():
            sections.append(("GİRİŞ", 0, matches[0].start()))
        for i, m in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            sections.append((tr_upper(re.sub(r"\s+", " ", m.group(1)).strip()), m.start(), end))
    seen: dict[str, int] = {}
    out = []
    for label, start, end in sections:
        occ = seen.get(label, 0)
        seen[label] = occ + 1
        out.append((label, occ, start, end))
    return out


def chunk_by_madde(text: str, source: str, max_chars: int = 1500, overlap: int = 200,
                   strip_notes: bool = False) -> list[Chunk]:
    text = prepare(text, strip_notes)
    chunks: list[Chunk] = []
    for label, occ, start, end in madde_spans(text):
        body = text[start:end]
        for p, piece in enumerate(_split_long(body.strip(), max_chars, overlap)):
            if not piece:
                continue
            cid = str(uuid.uuid5(_NAMESPACE, f"{source}|{label}|{occ}|{p}"))
            chunks.append(Chunk(id=cid, source=source, madde=label, part=p, text=piece, occurrence=occ))
    return chunks
