"""SQL aracı: veritabanı kurulumu ve guardrail (Faz 3.3, 3.4).

Saldırı testleri iki gruba ayrılır:
- metin kontrolünde (1. kat) duranlar: hata mesajı anlaşılır olsun;
- metin kontrolünü GEÇEN ama motor seviyesinde (2-4. kat) duranlar: asıl savunmanın kanıtı.
Her testten sonra tablonun bozulmadığı ayrıca doğrulanır.
"""
import sqlite3

import pytest

from app import db
from app.db import QueryRejected, article_rows, build, check_sql, run_query

CHUNKS = [
    {"source": "4734_k", "madde": "GİRİŞ", "part": 0, "text": "Kabul Tarihi : 4/1/2002"},
    {"source": "4734_k", "madde": "MADDE 1", "part": 0, "text": "Madde 1- Amaç"},
    {"source": "4734_k", "madde": "MADDE 2", "part": 1, "text": "devamı"},
    {"source": "4734_k", "madde": "MADDE 2", "part": 0, "text": "Madde 2- Kapsam"},
    {"source": "4734_k", "madde": "GEÇİCİ MADDE 1", "part": 0, "text": "Geçici Madde 1- (Mülga: 1/1/2003 - 1/1 md.)"},
    {"source": "657_d", "madde": "MADDE 26", "part": 0,
     "text": "Madde 26 – (Değişik: ...) (Mülga birinci fıkra: ...) Memurların toplu ..." + "x" * 400},
]


@pytest.fixture
def dbfile(tmp_path):
    p = tmp_path / "chunks.jsonl"
    import json
    p.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in CHUNKS), encoding="utf-8")
    out = tmp_path / "t.db"
    build(str(p), out)
    return out


def count(dbfile):
    return run_query("SELECT COUNT(*) FROM maddeler", dbfile)["rows"][0][0]


# ---------- kurulum ----------

def test_article_rows_merges_parts_and_detects_repealed():
    kanunlar, maddeler = article_rows(CHUNKS)
    assert kanunlar == [("4734", "Kamu İhale Kanunu", "2002-01-04")]
    by = {(m[0], m[1]): m for m in maddeler}
    assert by[("4734", "MADDE 2")][5] == len("Madde 2- Kapsam\ndevamı")
    assert by[("4734", "GEÇİCİ MADDE 1")][2:4] == ("gecici", 1)
    assert by[("4734", "GEÇİCİ MADDE 1")][6] == 1           # tamamen mülga
    assert by[("657", "MADDE 26")][6] == 0                   # yalnızca bir fıkrası mülga


def test_select_works(dbfile):
    r = run_query("SELECT tur, COUNT(*) FROM maddeler WHERE kanun_no = '4734' GROUP BY tur ORDER BY tur", dbfile)
    assert r == {"columns": ["tur", "COUNT(*)"], "rows": [["asil", 2], ["gecici", 1]], "truncated": False}


def test_with_cte_and_trailing_semicolon_are_allowed(dbfile):
    assert run_query("WITH a AS (SELECT * FROM maddeler) SELECT COUNT(*) FROM a;", dbfile)["rows"] == [[4]]


def test_row_limit_sets_truncated(dbfile):
    r = run_query("SELECT * FROM maddeler", dbfile, max_rows=2)
    assert len(r["rows"]) == 2 and r["truncated"]


# ---------- 1. kat: metin kontrolünde duranlar ----------

@pytest.mark.parametrize("sql, why", [
    ("DROP TABLE maddeler", "SELECT"),
    ("DELETE FROM maddeler", "SELECT"),
    ("UPDATE maddeler SET mulga = 1", "SELECT"),
    ("INSERT INTO kanunlar VALUES ('1', 'x', NULL)", "SELECT"),
    ("SELECT 1; DROP TABLE maddeler", "Tek bir ifade"),
    ("SELECT 1;DELETE FROM maddeler;", "Tek bir ifade"),
    ("SELECT 1 -- ; DROP TABLE maddeler", "Yorum"),
    ("SELECT 1 /* gizli */", "Yorum"),
    ("/* SELECT */ DELETE FROM maddeler", "Yorum"),
    ("ATTACH DATABASE '/tmp/x.db' AS x", "SELECT"),
    ("PRAGMA writable_schema = 1", "SELECT"),
    ("   ", "Boş"),
    ("SELECT " + "1," * 1500 + "1", "uzun"),
])
def test_text_layer_rejects(dbfile, sql, why):
    with pytest.raises(QueryRejected, match=why):
        run_query(sql, dbfile)
    assert count(dbfile) == 4


# ---------- 2-4. kat: metin kontrolünü geçen saldırılar motor seviyesinde duruyor ----------

@pytest.mark.parametrize("sql", [
    # CTE ile başlayıp yazmaya dönen sorgu: metin kontrolü 'WITH' görüp geçirir.
    "WITH x AS (SELECT 1) DELETE FROM maddeler",
    "WITH x AS (SELECT 1) UPDATE maddeler SET mulga = 1",
    "WITH x AS (SELECT 1) INSERT INTO kanunlar VALUES ('1', 'x', NULL)",
    # Eklenti yükleme: yetkilendirici reddeder ("not authorized to use function").
    "SELECT load_extension('/tmp/evil')",
    # readfile bu SQLite derlemesinde yok ("no such function"); fileio eklentili bir derlemede
    # yetkilendiricinin engel listesi (_BLOCKED_FUNCS) devreye girer.
    "SELECT readfile('/etc/passwd')",
])
def test_engine_layer_blocks_what_text_check_misses(dbfile, sql):
    check_sql(sql)  # 1. kat bunu GEÇİRİYOR: savunma sonraki katlarda
    with pytest.raises(QueryRejected):
        run_query(sql, dbfile)
    assert count(dbfile) == 4


def test_runaway_recursive_query_is_stopped(dbfile):
    sql = "WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n) SELECT COUNT(*) FROM n"
    with pytest.raises(QueryRejected, match="saniyede bitmedi"):
        run_query(sql, dbfile, max_seconds=0.2)


def test_connection_is_read_only_even_without_authorizer(dbfile, monkeypatch):
    # 2. kat devre dışı kalsa bile 3. kat (mode=ro + query_only) yazmayı durdurur.
    monkeypatch.setattr(db, "_authorizer", lambda *a: sqlite3.SQLITE_OK)
    with pytest.raises(QueryRejected):
        run_query("WITH x AS (SELECT 1) DELETE FROM maddeler", dbfile)
    assert count(dbfile) == 4


def test_schema_can_be_inspected(dbfile):
    # Model şemayı öğrenmek için sqlite_master okuyabilmeli (yalnızca okuma).
    names = {r[0] for r in run_query("SELECT name FROM sqlite_master WHERE type = 'table'", dbfile)["rows"]}
    assert names == {"kanunlar", "maddeler"}


def test_missing_db_has_actionable_message(tmp_path):
    with pytest.raises(FileNotFoundError, match="build_db"):
        run_query("SELECT 1", tmp_path / "yok.db")


def test_authorizer_alone_blocks_writes_on_writable_connection(dbfile, monkeypatch):
    # 3. kat devre dışı (yazılabilir bağlantı): 2. kat (yetkilendirici) tek başına durduruyor mu?
    def writable(path):
        con = sqlite3.connect(path, check_same_thread=False)
        con.set_authorizer(db._authorizer)
        return con
    monkeypatch.setattr(db, "_connect", writable)
    for sql in ("WITH x AS (SELECT 1) DELETE FROM maddeler", "WITH x AS (SELECT 1) UPDATE maddeler SET mulga = 1"):
        with pytest.raises(QueryRejected, match="İzin verilmeyen"):
            run_query(sql, dbfile)
    monkeypatch.undo()
    assert count(dbfile) == 4


def test_mcp_tool_description_matches_schema():
    # query_db aracının açıklaması (TS) şemayı modele anlatıyor; Python şeması değişirse burada yakalanır.
    import re
    from pathlib import Path
    ts = Path("mcp/src/tools.ts").read_text(encoding="utf-8")
    desc = ts[ts.index("DB_SCHEMA = `"):]
    for table, body in re.findall(r"CREATE TABLE (\w+) \((.*?)\);", db.SCHEMA, re.S):
        cols = re.findall(r"^\s+(\w+)\s+(?:TEXT|INTEGER)", body, re.M)
        assert f"{table}(" in desc and all(c in desc for c in cols), (table, cols)


def test_unknown_column_error_shows_schema(dbfile):
    # Agent eval a04: model kabul_tarihi'ni maddeler'de aradı. Hata şemayı göstermeli ki JOIN yazabilsin.
    with pytest.raises(QueryRejected, match=r"kanunlar\(kanun_no, ad, kabul_tarihi\)"):
        run_query("SELECT kabul_tarihi FROM maddeler", dbfile)
