"""HTTP API (Faz 2.7): /ask, /search, /madde, /sql, /health, /metrics.
/madde (Faz 3.1, MCP get_madde) ve /sql (Faz 3.3, MCP query_db, yalnızca SELECT: app/db.py).

Çalıştırma:  uv run uvicorn app.api:app --port 8000
Belgeler:    http://localhost:8000/docs (FastAPI'nin otomatik OpenAPI sayfası)

Tasarım notları:
- Uç noktalar `def` (async değil): arama ve LLM çağrıları senkron httpx/qdrant kullanıyor;
  FastAPI bunları thread havuzunda çalıştırır, olay döngüsü bloklanmaz.
- Girdi doğrulama Pydantic ile: soru uzunluğu sınırlı, arama yöntemi ve prompt sürümü
  bilinen değerler listesinden. Prompt sürümü ve koleksiyon adı dosya yoluna dönüştüğü için
  serbest metin kabul edilmez ("../.." gibi yol hilelerine kapalı).
- Bağımlılık (Ollama, Qdrant) hatası 503 döner; kullanıcı hatası 422.
- /metrics Prometheus formatında: istek sayısı/süresi, arama ve üretim süreleri,
  ret / çelişkili / citation hatası sayaçları.
"""
from __future__ import annotations

import time
from typing import Literal

import httpx
from fastapi import FastAPI, HTTPException, Query, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, CollectorRegistry, Counter, Histogram, generate_latest
from pydantic import BaseModel, Field, field_validator

from app.answer import DEFAULT_CONTEXT_ITEM, PROMPTS, ask, format_context, load_prompt
from app.config import settings
from app.db import QueryRejected, run_query
from app.judge import citation_issues, judge
from app.retrieval import RETRIEVERS, get_article

Retriever = Literal["dense", "bm25", "hybrid", "dense_rerank", "hybrid_rerank"]
assert set(Retriever.__args__) == set(RETRIEVERS), "Retriever listesi RETRIEVERS ile aynı olmalı"

MAX_QUESTION = 1000
MAX_N = 20
# Koleksiyon adı BM25 için dosya yoluna dönüşür (data/chunks_<ad>.jsonl): yalnızca güvenli karakterler.
COLLECTION_PATTERN = r"^[a-z0-9_]{1,40}$"


def available_prompts() -> list[str]:
    return sorted(p.stem for p in PROMPTS.glob("*.yaml"))


# ---------- metrikler ----------

REGISTRY = CollectorRegistry()
REQUESTS = Counter("api_requests_total", "HTTP istekleri", ["path", "status"], registry=REGISTRY)
LATENCY = Histogram("api_request_seconds", "İstek süresi (sn)", ["path"], registry=REGISTRY,
                    buckets=(0.1, 0.5, 1, 2, 5, 10, 20, 40, 80))
STAGE = Histogram("rag_stage_seconds", "RAG aşama süresi (sn)", ["stage"], registry=REGISTRY,
                  buckets=(0.1, 0.5, 1, 2, 5, 10, 20, 40, 80))
SQL_REJECTED = Counter("sql_rejected_total", "Güvenlik kontrolünde reddedilen SQL sorguları", registry=REGISTRY)
OUTCOME = Counter("rag_answers_total", "Cevap sonuçları", ["outcome"], registry=REGISTRY)


# ---------- şemalar ----------

class SearchRequest(BaseModel):
    question: str = Field(min_length=1, max_length=MAX_QUESTION)
    n: int = Field(5, ge=1, le=MAX_N)
    retriever: Retriever = "dense"
    collection: str | None = Field(None, pattern=COLLECTION_PATTERN)


class Hit(BaseModel):
    source: str
    madde: str
    text: str


class SearchResponse(BaseModel):
    retriever: str
    hits: list[Hit]
    seconds: float


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=MAX_QUESTION)
    retriever: Retriever = "dense"
    prompt_version: str | None = None
    collection: str | None = Field(None, pattern=COLLECTION_PATTERN)
    # Faz 4.4: hakem modeli atıfları içerikçe de kontrol eder (cevap başına bir hakem çağrısı, yavaşlatır)
    verify_citations: bool = False

    @field_validator("prompt_version")
    @classmethod
    def known_prompt(cls, v: str | None) -> str | None:
        if v is not None and v not in available_prompts():
            raise ValueError(f"bilinmeyen prompt sürümü; seçenekler: {available_prompts()}")
        return v


class SourceOut(BaseModel):
    n: int
    source: str
    madde: str
    cited: bool


class Issue(BaseModel):
    level: str     # "hata" | "uyarı"
    message: str


class AskResponse(BaseModel):
    answer: str
    refused: bool
    contradictory: bool
    sources: list[SourceOut]
    issues: list[Issue]
    prompt_version: str
    model: str
    retriever: str
    seconds: dict


# ---------- uygulama ----------

app = FastAPI(title="Mevzuat Asistanı", version="0.2",
              description="4734, 657, 4982 ve 6698 sayılı kanunlar üzerinde kaynak gösteren soru-cevap.")


@app.middleware("http")
async def count_requests(request: Request, call_next):
    t0 = time.perf_counter()
    response = await call_next(request)
    path = request.url.path if request.url.path in {"/ask", "/search", "/madde", "/sql", "/health", "/metrics"} else "other"
    REQUESTS.labels(path, str(response.status_code)).inc()
    LATENCY.labels(path).observe(time.perf_counter() - t0)
    return response


def _upstream_error(e: Exception) -> HTTPException:
    return HTTPException(503, f"Bağımlı servis hatası ({type(e).__name__}). Ollama ve Qdrant çalışıyor mu? /health")


@app.post("/search", response_model=SearchResponse)
def search(req: SearchRequest) -> SearchResponse:
    t0 = time.perf_counter()
    try:
        hits = RETRIEVERS[req.retriever](req.question, req.n, req.collection)
    except Exception as e:  # Qdrant / Ollama erişilemez, model eksik vb.
        raise _upstream_error(e) from e
    dt = time.perf_counter() - t0
    STAGE.labels("retrieve").observe(dt)
    return SearchResponse(retriever=req.retriever, seconds=round(dt, 2),
                          hits=[Hit(source=h["source"], madde=h["madde"], text=h["text"]) for h in hits])


@app.post("/ask", response_model=AskResponse)
def ask_endpoint(req: AskRequest) -> AskResponse:
    try:
        r = ask(req.question, retriever=req.retriever, prompt_version=req.prompt_version, collection=req.collection)
    except Exception as e:
        raise _upstream_error(e) from e
    STAGE.labels("retrieve").observe(r.seconds.get("retrieve", 0))
    STAGE.labels("generate").observe(r.seconds.get("generate", 0))
    OUTCOME.labels("refused" if r.refused else "answered").inc()
    if r.contradictory:
        OUTCOME.labels("contradictory").inc()
    if r.check and not r.check.ok:
        OUTCOME.labels("citation_error").inc()
    issues = r.issues()
    if req.verify_citations and not r.refused:
        t = time.perf_counter()
        try:
            item = load_prompt(r.prompt_version).get("context_item", DEFAULT_CONTEXT_ITEM)
            v = judge(req.question, r.answer, format_context(r.sources, item), len(r.sources))
        except Exception as e:
            raise _upstream_error(e) from e
        r.seconds["judge"] = round(time.perf_counter() - t, 2)
        STAGE.labels("judge").observe(r.seconds["judge"])
        found = citation_issues(v)
        if found:
            OUTCOME.labels("unsupported_citation").inc()
        issues += found
    return AskResponse(
        answer=r.answer, refused=r.refused, contradictory=r.contradictory,
        sources=[SourceOut(n=s.n, source=s.source, madde=s.madde, cited=s.n in r.cited) for s in r.sources],
        issues=[Issue(level=lvl, message=msg) for lvl, msg in issues],
        prompt_version=r.prompt_version, model=r.model, retriever=r.retriever, seconds=r.seconds)


def _check(url: str) -> str:
    try:
        httpx.get(url, timeout=3).raise_for_status()
        return "ok"
    except Exception as e:
        return f"hata: {type(e).__name__}"


class Article(BaseModel):
    source: str
    madde: str
    occurrence: int
    text: str


@app.get("/madde", response_model=list[Article])
def madde(kanun: str = Query(pattern=r"^\d{3,4}$", description="Kanun numarası, ör. 4734"),
          madde: str = Query(min_length=1, max_length=30, description="ör. 21, 'geçici 1', 'ek madde 9'"),
          collection: str | None = Query(None, pattern=COLLECTION_PATTERN)) -> list[Article]:
    """Bir maddenin tam metni (parçaları birleştirilmiş). Bulunamazsa 404."""
    found = get_article(kanun, madde, collection)
    if not found:
        raise HTTPException(404, f"{kanun} sayılı kanunda '{madde}' bulunamadı")
    return [Article(**a) for a in found]


class SqlRequest(BaseModel):
    sql: str = Field(min_length=1, max_length=2000)


class SqlResponse(BaseModel):
    columns: list[str]
    rows: list[list]
    truncated: bool


@app.post("/sql", response_model=SqlResponse)
def sql(req: SqlRequest) -> SqlResponse:
    """Salt-okunur SQL (kanunlar, maddeler). Reddedilen sorgu 400, veritabanı yoksa 503.
    Ret sayısı /metrics'te (sql_rejected_total): bir agent'ın ne sıklıkla yasak sorgu denediği izlenir."""
    try:
        return SqlResponse(**run_query(req.sql))
    except QueryRejected as e:
        SQL_REJECTED.inc()
        raise HTTPException(400, str(e)) from e
    except FileNotFoundError as e:
        raise HTTPException(503, str(e)) from e


@app.get("/health")
def health(response: Response) -> dict:
    """Ollama ve Qdrant'a erişim + kullanılan koleksiyonun varlığı. Biri bozuksa 503."""
    deps = {
        "ollama": _check(f"{settings.ollama_url}/api/tags"),
        "qdrant": _check(f"{settings.qdrant_url}/collections/{settings.collection}"),
    }
    ok = all(v == "ok" for v in deps.values())
    response.status_code = 200 if ok else 503
    return {"status": "ok" if ok else "degraded", "dependencies": deps,
            "collection": settings.collection, "llm_model": settings.llm_model,
            "prompt_version": settings.prompt_version}


@app.get("/metrics")
def metrics() -> Response:
    return Response(generate_latest(REGISTRY), media_type=CONTENT_TYPE_LATEST)
