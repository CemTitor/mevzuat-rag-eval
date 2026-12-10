"""Salt-okunur SQL aracı (Faz 3.3): kanun ve madde istatistikleri için SQLite.

Neden SQL? "4734'te kaç madde var", "hangi kanunda en çok mülga madde var" gibi sorular
anlamsal aramayla cevaplanmaz; sayma, gruplama, sıralama ister. Agent bunun için query_db'yi seçer.

Veritabanı chunk dosyasından üretilir (scripts/build_db.py), git'e girmez.

Güvenlik: model SQL yazdığı için SQL girdisi güvenilmez kabul edilir. Dört kat savunma, her biri
tek başına yeterli olmaya çalışır (biri atlatılırsa diğeri tutar):
  1. Metin kontrolü (check_sql): tek ifade, SELECT/WITH ile başlar, yorum yok, uzunluk sınırı.
     Kaba ama hızlı; anlaşılır hata mesajı verir.
  2. SQLite yetkilendiricisi (set_authorizer): motor her işlemi (okuma, yazma, ATTACH, PRAGMA...)
     yapmadan önce sorar; yalnızca SELECT, tablo okuma ve fonksiyon çağrısına izin verilir.
     Metin hilesi ne olursa olsun yazma motor seviyesinde reddedilir.
  3. Salt-okunur bağlantı (mode=ro) + PRAGMA query_only. PostgreSQL'deki "yalnızca SELECT
     yetkili kullanıcı"nın SQLite karşılığı.
  4. Kaynak sınırı: süre (progress handler) ve satır sayısı. Sonsuz özyinelemeli CTE gibi
     sorgular diski bozmaz ama sunucuyu kilitler.
"""
from __future__ import annotations

import json
import re
import sqlite3
import time
from collections import defaultdict
from pathlib import Path

DB_PATH = Path("data/mevzuat.db")
MAX_SQL = 2000
MAX_ROWS = 200
MAX_SECONDS = 2.0

KANUN_ADLARI = {
    "4734": "Kamu İhale Kanunu",
    "657": "Devlet Memurları Kanunu",
    "4982": "Bilgi Edinme Hakkı Kanunu",
    "6698": "Kişisel Verilerin Korunması Kanunu",
}

SCHEMA = """\
CREATE TABLE kanunlar (
    kanun_no     TEXT PRIMARY KEY,   -- '4734', '657', '4982', '6698'
    ad           TEXT NOT NULL,
    kabul_tarihi TEXT                -- ISO: 2002-01-04
);
CREATE TABLE maddeler (
    kanun_no  TEXT NOT NULL REFERENCES kanunlar(kanun_no),
    madde     TEXT NOT NULL,     -- etiket: 'MADDE 21', 'GEÇİCİ MADDE 4', 'EK MADDE 9'
    tur       TEXT NOT NULL,     -- 'asil' | 'gecici' | 'ek'
    numara    INTEGER NOT NULL,  -- 21
    gecis     INTEGER NOT NULL,  -- aynı etiket kanunda birden çok geçiyorsa 0, 1, 2...
    karakter  INTEGER NOT NULL,  -- metin uzunluğu
    mulga     INTEGER NOT NULL   -- 1: madde tamamen yürürlükten kaldırılmış
);"""


# ---------- veritabanını kurma ----------

_LABEL = re.compile(r"^(?:(GEÇİCİ|EK) )?MADDE (\d+)$")
# Madde tamamen mülga: başlıktan hemen sonra "(Mülga:" ve kısa metin. "(Mülga birinci fıkra" kısmi.
_MULGA = re.compile(r"^\s*(?:Ek |Geçici )?Madde\s+\d+\s*[–-]\s*\(\s*Mülga\s*:", re.IGNORECASE)
MULGA_MAX_CHARS = 300


def _iso(tr_date: str) -> str:
    d, m, y = tr_date.split("/")
    return f"{y}-{int(m):02d}-{int(d):02d}"


def article_rows(chunks: list[dict]) -> tuple[list[tuple], list[tuple]]:
    """Chunk listesinden (kanunlar, maddeler) satırları. Saf fonksiyon, test edilir."""
    kanunlar, parts = {}, defaultdict(list)
    for c in chunks:
        no = c["source"].split("_")[0]
        if c["madde"] == "GİRİŞ":
            m = re.search(r"Kabul Tarihi\s*:\s*([\d/]+)", c["text"])
            kanunlar[no] = (no, KANUN_ADLARI.get(no, c["source"]), _iso(m.group(1)) if m else None)
            continue
        if _LABEL.match(c["madde"]):
            parts[(no, c["madde"], c.get("occurrence", 0))].append(c)
    maddeler = []
    for (no, label, occ), ps in parts.items():
        text = "\n".join(p["text"] for p in sorted(ps, key=lambda p: p["part"]))
        tur, num = _LABEL.match(label).groups()
        mulga = int(bool(_MULGA.match(text)) and len(text) <= MULGA_MAX_CHARS)
        maddeler.append((no, label, {"GEÇİCİ": "gecici", "EK": "ek"}.get(tur, "asil"), int(num), occ, len(text), mulga))
    return sorted(kanunlar.values()), sorted(maddeler)


def build(chunks_path: str, db_path: Path = DB_PATH) -> tuple[int, int]:
    with open(chunks_path, encoding="utf-8") as fh:
        chunks = [json.loads(line) for line in fh if line.strip()]
    kanunlar, maddeler = article_rows(chunks)
    db_path.unlink(missing_ok=True)
    con = sqlite3.connect(db_path)
    with con:
        con.executescript(SCHEMA)
        con.executemany("INSERT INTO kanunlar VALUES (?, ?, ?)", kanunlar)
        con.executemany("INSERT INTO maddeler VALUES (?, ?, ?, ?, ?, ?, ?)", maddeler)
    con.close()
    return len(kanunlar), len(maddeler)


# ---------- güvenli sorgu ----------

def compact_schema() -> str:
    """'kanunlar(kanun_no, ad, kabul_tarihi)' biçiminde kısa şema (hata mesajları için)."""
    return "\n".join(f"{t}({', '.join(re.findall(r'^\s+(\w+)\s+(?:TEXT|INTEGER)', body, re.M))})"
                     for t, body in re.findall(r"CREATE TABLE (\w+) \((.*?)\);", SCHEMA, re.S))


class QueryRejected(ValueError):
    """Sorgu güvenlik kontrolünden geçmedi (kullanıcı/model hatası, 4xx)."""


_START = re.compile(r"^\s*(SELECT|WITH)\b", re.IGNORECASE)


def check_sql(sql: str) -> str:
    """1. kat: metin kontrolü. Temizlenmiş sorguyu döner ya da QueryRejected fırlatır."""
    s = sql.strip()
    if not s:
        raise QueryRejected("Boş sorgu.")
    if len(s) > MAX_SQL:
        raise QueryRejected(f"Sorgu çok uzun (en çok {MAX_SQL} karakter).")
    if "--" in s or "/*" in s:
        raise QueryRejected("Yorum (-- veya /*) kabul edilmez.")
    s = s.rstrip(";").rstrip()
    if ";" in s:
        raise QueryRejected("Tek bir ifade çalıştırılabilir (';' ile zincirleme yok).")
    if not _START.match(s):
        raise QueryRejected("Yalnızca SELECT (veya WITH ... SELECT) sorguları çalıştırılabilir.")
    return s


_ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE}
_BLOCKED_FUNCS = {"load_extension", "readfile", "writefile", "edit", "fts3_tokenizer"}


def _authorizer(action: int, arg1, arg2, db_name, trigger) -> int:
    """2. kat: SQLite her işlemden önce burayı çağırır. Okuma dışı her şey SQLITE_DENY."""
    if action not in _ALLOWED:
        return sqlite3.SQLITE_DENY
    if action == sqlite3.SQLITE_FUNCTION and (arg2 or "").lower() in _BLOCKED_FUNCS:
        return sqlite3.SQLITE_DENY
    return sqlite3.SQLITE_OK


def _connect(db_path: Path) -> sqlite3.Connection:
    if not db_path.exists():
        raise FileNotFoundError(f"{db_path} yok. Kurmak için: uv run python -m scripts.build_db")
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, check_same_thread=False)  # 3. kat
    con.execute("PRAGMA query_only = ON")
    con.set_authorizer(_authorizer)
    return con


def run_query(sql: str, db_path: Path = DB_PATH, max_rows: int = MAX_ROWS,
              max_seconds: float = MAX_SECONDS) -> dict:
    s = check_sql(sql)
    con = _connect(db_path)
    deadline = time.monotonic() + max_seconds
    con.set_progress_handler(lambda: int(time.monotonic() > deadline), 1000)  # 4. kat
    try:
        cur = con.execute(s)
        rows = cur.fetchmany(max_rows + 1)
    except sqlite3.DatabaseError as e:
        msg = str(e)
        if "interrupted" in msg:
            raise QueryRejected(f"Sorgu {max_seconds} saniyede bitmedi, durduruldu.") from e
        if "not authorized" in msg or "prohibited" in msg or "readonly" in msg:
            raise QueryRejected(f"İzin verilmeyen işlem: {msg}") from e
        if "no such column" in msg or "no such table" in msg:
            # Model sütunun hangi tabloda olduğunu bilmiyor olabilir: şemayı hatanın içinde göster.
            raise QueryRejected(f"SQL hatası: {msg}. Şema:\n{compact_schema()}") from e
        raise QueryRejected(f"SQL hatası: {msg}") from e
    finally:
        con.close()
    return {"columns": [d[0] for d in cur.description or []],
            "rows": [list(r) for r in rows[:max_rows]],
            "truncated": len(rows) > max_rows}
