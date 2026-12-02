"""API testleri: Ollama ve Qdrant yerine sahte fonksiyonlar (servisler kapalıyken de çalışır)."""
import re

import pytest
from fastapi.testclient import TestClient

import app.api as api
from app.answer import Answer, Source
from app.citations import check

CTX = [Source(1, "4982", "MADDE 11", "on beş iş günü"), Source(2, "4982", "MADDE 13", "itiraz")]


def fake_ask(text, refused=False, contradictory=False):
    def _ask(question, retriever="dense", prompt_version=None, collection=None):
        return Answer(question, text, CTX, [1] if "[K1]" in text else [], refused, prompt_version or "v2",
                      "fake", retriever, contradictory=contradictory, seconds={"retrieve": 0.1, "generate": 0.2},
                      check=check(text, CTX, refused))
    return _ask


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setitem(api.RETRIEVERS, "dense", lambda q, n, c=None: [
        {"source": "4982", "madde": f"MADDE {i}", "text": "t"} for i in range(n)])
    monkeypatch.setattr(api, "ask", fake_ask("On beş iş günü (Madde 11) [K1]."))
    return TestClient(api.app)


def test_search_returns_n_hits(client):
    r = client.post("/search", json={"question": "süre?", "n": 3})
    assert r.status_code == 200 and len(r.json()["hits"]) == 3


def test_ask_returns_answer_sources_and_cited_flags(client):
    body = client.post("/ask", json={"question": "Bilgi edinme süresi?"}).json()
    assert body["answer"].endswith("[K1].") and body["issues"] == [] and not body["refused"]
    assert [(s["n"], s["cited"]) for s in body["sources"]] == [(1, True), (2, False)]


def test_contradictory_answer_has_warning(client, monkeypatch):
    monkeypatch.setattr(api, "ask", fake_ask("x [K1]. Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.",
                                             contradictory=True))
    body = client.post("/ask", json={"question": "q"}).json()
    assert body["contradictory"] and body["issues"][0]["level"] == "uyarı"


@pytest.mark.parametrize("payload", [
    {"question": ""},                                   # boş soru
    {"question": "x" * 1001},                           # çok uzun
    {"question": "q", "retriever": "sql"},              # bilinmeyen yöntem
    {"question": "q", "prompt_version": "../../etc/passwd"},  # yol hilesi
    {"question": "q", "prompt_version": "v99"},
    {"question": "q", "collection": "../secrets"},      # koleksiyon adı dosya yoluna dönüşür
])
def test_invalid_input_is_422(client, payload):
    assert client.post("/ask", json=payload).status_code == 422


def test_search_n_is_bounded(client):
    assert client.post("/search", json={"question": "q", "n": 500}).status_code == 422


def test_upstream_failure_is_503(client, monkeypatch):
    def boom(*a, **k):
        raise ConnectionError("qdrant down")
    monkeypatch.setattr(api, "ask", boom)
    r = client.post("/ask", json={"question": "q"})
    assert r.status_code == 503 and "/health" in r.json()["detail"]


def test_health_reports_each_dependency(client, monkeypatch):
    monkeypatch.setattr(api, "_check", lambda url: "ok" if url.endswith("/api/tags") else "hata: ConnectError")
    r = client.get("/health")
    assert r.status_code == 503 and r.json()["dependencies"] == {"ollama": "ok", "qdrant": "hata: ConnectError"}


def test_metrics_counts_requests_and_outcomes(client):
    client.post("/ask", json={"question": "q"})
    text = client.get("/metrics").text
    assert 'api_requests_total{path="/ask",status="200"}' in text
    assert 'rag_answers_total{outcome="answered"}' in text
    assert "rag_stage_seconds_bucket" in text


def test_madde_returns_full_article_and_404(client, monkeypatch):
    monkeypatch.setattr(api, "get_article", lambda k, m, c=None:
                        [{"source": "4734_x", "madde": "MADDE 21", "occurrence": 0, "text": "pazarlık"}] if m == "21" else [])
    assert client.get("/madde", params={"kanun": "4734", "madde": "21"}).json()[0]["text"] == "pazarlık"
    assert client.get("/madde", params={"kanun": "4734", "madde": "999"}).status_code == 404
    assert client.get("/madde", params={"kanun": "../x", "madde": "21"}).status_code == 422


def test_sql_select_and_rejection_with_metric(client, monkeypatch):
    def fake(sql):
        if not sql.lstrip().upper().startswith("SELECT"):
            raise api.QueryRejected("Yalnızca SELECT")
        return {"columns": ["n"], "rows": [[70]], "truncated": False}
    monkeypatch.setattr(api, "run_query", fake)
    assert client.post("/sql", json={"sql": "SELECT 70"}).json()["rows"] == [[70]]
    r = client.post("/sql", json={"sql": "DROP TABLE maddeler"})
    assert r.status_code == 400 and "SELECT" in r.json()["detail"]
    # Sayaç modül düzeyinde (testler arasında paylaşılıyor): tam değer değil, en az 1 olduğu kontrol edilir.
    m = re.search(r"^sql_rejected_total (\S+)$", client.get("/metrics").text, re.M)
    assert m and float(m.group(1)) >= 1


def test_sql_missing_db_is_503(client, monkeypatch):
    def missing(sql):
        raise FileNotFoundError("data/mevzuat.db yok. Kurmak için: uv run python -m scripts.build_db")
    monkeypatch.setattr(api, "run_query", missing)
    assert client.post("/sql", json={"sql": "SELECT 1"}).status_code == 503
