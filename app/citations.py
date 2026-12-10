"""Citation doğrulama: modelin [n] atıflarını KODLA kontrol eder (LLM'e sormadan).

Yakalanan hatalar:
  - invalid      : bağlamda olmayan numara. Ör. bağlam [1]-[5] iken [11] (model madde numarasını
                   bağlam numarası sanmış, c01). Kesin hata.
  - no_citation  : cevap var (ret değil) ama hiç [n] yok. Kaynaksız iddia.
  - mismatch     : cevap "Madde 12" diyor, Madde 12 bağlamda [5] olarak var, ama cevabın hiçbir
                   yerinde [5] yok. Atıf eksik ya da yanlış maddeye gidiyor. Uyarı.
                   (Cümle bazında bakmak liste biçimli cevaplarda yanlış alarm verdi: "Madde 22'de
                   sayılmıştır:" başlığı ve altındaki "a) ... [1]" maddeleri. Cevap bazına alındı.)
  - foreign      : cevap bağlamda hiç olmayan bir maddeden söz ediyor ("Madde 40"). Model
                   bağlam dışından bilgi getirmiş olabilir. Uyarı (madde metni başka maddeye
                   atıf yapıyorsa masum da olabilir).

Bu kontrol "atıf DOĞRU maddeye mi gidiyor"u biçimsel olarak ölçer. "Atıf yapılan madde iddiayı
gerçekten destekliyor mu" (faithfulness) ayrı bir ölçümdür (Faz 4.4).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

# "[1]", "[2, 3]", bent harfli "[1a]" (-> 1) ve prompt v2'nin "[K1]", "[K1, K3]" biçimi (-> 1, 3)
_CITE = re.compile(r"\[((?:K\s*)?\d+[a-zçğıöşü]?(?:\s*,\s*(?:K\s*)?\d+[a-zçğıöşü]?)*)\]", re.IGNORECASE)
# "Madde 12", "MADDE 21", "md. 7", "12. madde", "21 inci madde", "13'üncü maddeye"
_MENTION = re.compile(
    r"\b(?:madde|md\.?)\s*(\d+)\b|\b(\d+)\s*(?:\.|['’]?\s*[ıiuü]nc[ıiuü])?\s*madde",
    re.IGNORECASE,
)
_PLAIN_MADDE = re.compile(r"^MADDE\s+(\d+)$")   # GEÇİCİ/EK maddeler sayı eşleştirmesine girmez


def numbers_in(text: str) -> list[int]:
    out: list[int] = []
    for group in _CITE.findall(text):
        for part in group.split(","):
            n = int(re.match(r"\s*(?:K\s*)?(\d+)", part, re.IGNORECASE).group(1))
            if n not in out:
                out.append(n)
    return out


def madde_mentions(text: str) -> list[int]:
    out: list[int] = []
    for a, b in _MENTION.findall(text):
        n = int(a or b)
        if n not in out:
            out.append(n)
    return out


@dataclass
class CitationCheck:
    cited: list[int]
    invalid: list[int] = field(default_factory=list)
    no_citation: bool = False
    mismatch: list[str] = field(default_factory=list)   # "Madde 12 var ama [5] atfı yok"
    foreign: list[int] = field(default_factory=list)    # bağlamda olmayan madde numaraları

    @property
    def ok(self) -> bool:
        """Kesin hata yok (uyarılar sayılmaz)."""
        return not self.invalid and not self.no_citation

    def issues(self) -> list[tuple[str, str]]:
        """(seviye, mesaj) listesi. seviye: 'hata' veya 'uyarı'."""
        out = []
        if self.invalid:
            out.append(("hata", f"Bağlamda olmayan atıf: {self.invalid}"))
        if self.no_citation:
            out.append(("hata", "Cevapta hiç [n] atfı yok"))
        for m in self.mismatch:
            out.append(("uyarı", m))
        if self.foreign:
            out.append(("uyarı", f"Bağlamda olmayan maddeden söz ediliyor: {', '.join(f'Madde {n}' for n in self.foreign)}"))
        return out


def check(answer: str, sources: list, refused: bool) -> CitationCheck:
    """sources: n ve madde alanı olan nesneler (app.answer.Source)."""
    known = {s.n for s in sources}
    by_number: dict[int, int] = {}   # madde numarası -> bağlam numarası
    for s in sources:
        m = _PLAIN_MADDE.match(s.madde.strip().upper())
        if m:
            by_number.setdefault(int(m.group(1)), s.n)

    cited = numbers_in(answer)
    res = CitationCheck(cited=cited, invalid=[n for n in cited if n not in known])
    if refused:
        return res
    res.no_citation = not cited

    cited_set = set(cited)
    for num in madde_mentions(_CITE.sub(" ", answer)):
        if num in by_number:
            n = by_number[num]
            if n not in cited_set:
                res.mismatch.append(f"Cevap Madde {num}'den söz ediyor ama [{n}] atfı yok")
        else:
            res.foreign.append(num)
    return res
