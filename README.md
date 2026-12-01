# mevzuat-rag-eval

Türk mevzuatı üzerinde **kaynak gösteren RAG asistanı** ve onu **sayılarla ölçen eval altyapısı**. Amaç sadece çalışan bir demo değil: her tekniğin (hibrit arama, reranker, prompt sürümü, model değişikliği) arama ve cevap kalitesine **ne kadar** katkı yaptığını aynı soru setiyle ölçmek.

> **Durum:** 5 günlük planın 1. günü bitti, 2. gün devam ediyor. ✅ hazır, 🔄 planlı. Her gün sonunda bu tablo ve sonuçlar güncellenir. Ayrıntı: [PLAN.md](PLAN.md).

| Özellik | Durum | Gün |
|---|---|---|
| Madde bazlı chunking, bge-m3 + Qdrant ingestion, dense arama | ✅ | 1 |
| 40 soruluk golden set, eval runner, kategori ve köken bazlı rapor | ✅ | 1 |
| Streamlit arayüzü (arama, eval, karşılaştırma) | ✅ | 1 |
| BM25 + RRF hibrit arama, reranker | 🔄 | 2 |
| Kaynak gösteren cevap üretimi, citation doğrulama, "bilmiyorum" davranışı | 🔄 | 2 |
| Prompt sürümleme (v1 → v2) ve karşılaştırma | 🔄 | 2 |
| REST API (`/ask`, `/search`, `/health`, `/metrics`) | 🔄 | 2 |
| MCP server (TypeScript), agent, salt-okunur SQL aracı | 🔄 | 3 |
| Faithfulness ölçümü, model karşılaştırması, RAG'siz baz çizgisi | 🔄 | 4 |
| Docker, Kubernetes, CI kapısı | 🔄 | 5 |

## Kapsanan mevzuat

Şu an 4 kanun var (toplam 951 parça):

| Kanun | Parça |
|---|---|
| 4734 sayılı Kamu İhale Kanunu | 213 |
| 4982 sayılı Bilgi Edinme Hakkı Kanunu | 36 |
| 657 sayılı Devlet Memurları Kanunu | 643 |
| 6698 sayılı Kişisel Verilerin Korunması Kanunu (KVKK) | 59 |

## Öne çıkanlar

- **Madde bazlı chunking:** Kanunlar madde sınırından bölünür, Türkçe büyük/küçük harf (İ/ı) farkı ve çakışan madde numaraları için deterministik ID (uuid5) kullanılır. ✅
- **Dense arama:** `bge-m3` embedding + Qdrant. ✅
- **Elle gözden geçirilmiş eval seti:** 40 soru, 5 kategori (tek madde, kesin kelime, parafraz, çok madde, cevapsız). Her sorunun kökeni (`llm_draft_reviewed` / `claude_assisted_reviewed`) kayıtlı, böylece sorunun maddeye bakılarak yazılmasından doğan sızıntı payı ayrı raporlanır. ✅
- **Kategori bazlı rapor:** Tek toplam sayıya değil, Recall@k ve MRR'ın kategori kırılımına bakılır. Her çalıştırma `results/` altına rapor, metrik ve soru bazlı sıra dosyası yazar. ✅
- **Streamlit arayüzü:** Arama, eval sonuçları, günler arası karşılaştırma ve soru seti tek ekranda. ✅
- **Hibrit arama ve reranker:** BM25 + RRF, ardından `bge-reranker-v2-m3` (top 20 → top 5). 🔄
- **Kaynaklı cevap ve citation doğrulama:** Cevaptaki her `[n]` atfı kodla kontrol edilir, uydurma kaynak yakalanır. 🔄
- **MCP ve agent:** `search_mevzuat`, `get_madde`, `query_db` araçları. 🔄

## Sonuçlar

Her gün aynı soru setiyle ölçülür. Satırlar yalnızca aynı soru setiyle (aynı hash) karşılaştırılır.

### Gün 1: dense arama (`bge-m3`), 35 cevaplanabilir soru ✅

| Kategori | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| tek_madde | 15 | 0.93 | 1.00 | 0.97 |
| kelime_kesin | 8 | 0.75 | 0.88 | 0.82 |
| parafraz | 7 | 0.86 | 1.00 | 0.93 |
| cok_madde | 5 | 0.50 | 1.00 | 1.00 |
| **Toplam** | 35 | 0.81 | 0.97 | 0.93 |

LLM bağlama yalnızca ilk 5 maddeyi göreceği için en önemli sayı Recall@5. Tek gerçek kayıp `k07` ("Kurul kaç üyeden oluşur?"): doğru madde 10. sırada, yani ilk 5'in dışında. Dense arama kesin ifadelerde zayıf kalıyor. Ayrıntılı analiz: [results/day1_dense/rapor.md](results/day1_dense/rapor.md).

### Gün 2: arama yöntemleri, cevap üretimi, zor sorular ✅

| Ölçüm | Sonuç |
|---|---|
| Arama (golden, R@5) | dense **0.97**, BM25 0.64, BM25-F5 0.71, hibrit (RRF) 0.84, dense + reranker 1.00 (ama R@1 0.84 → 0.77) |
| Arama (**zor sorular**, R@5) | dense **0.70**, dense + reranker 0.80, hibrit 0.60, BM25 0.20 |
| Cevap, prompt v2 (golden) | 35 cevaplı sorudan 32 cevap, citation hatası **0**, yanlış ret 2 (model) + 1 (arama) |
| Cevapsız sorular | 5/5 doğru ret |
| Uydurma tuzakları (8 soru × 3 prompt) | **0** rakam uydurma |
| Cevap (zor sorular, v2) | 10 sorudan 2'si tam doğru, 1 kısmen; 3'ünde arama kaçırdı |

- **Golden skorları iyimser çıktı.** Gerçek kullanıcı dili (senaryo, günlük kelimeler) R@5'i 0.97'den 0.70'e indiriyor.
- **Kodla yapılan kontroller (citation, ret) içerik hatasını yakalamıyor:** zor sette yanlış bir cevap tüm kontrollerden temiz geçti. İçerik doğruluğu Gün 4'te ölçülecek.
- Prompt v2 varsayılan; v3 denendi ve geri gitti (kural eklemek 7B modelde başka yeri bozdu).

Ayrıntılar ve tüm tablolar: [results/README.md](results/README.md).

### Sonraki ölçümler 🔄

| Çalıştırma | Ne eklenecek | Durum |
|---|---|---|
| Gün 3 | MCP araçları, agent, SQL guardrail, zehirli belge testi | 🔄 |
| Gün 4 | İçerik doğruluğu (faithfulness / LLM hakem), model karşılaştırması, chunk boyutu, RAG'siz baz çizgisi, sorgu yeniden yazma | 🔄 |

## Mimari

```
Soru → /ask (FastAPI)                                              🔄
        ├─ BM25 ─┐                                                 🔄
        └─ Dense ┴→ RRF → top 20 → Reranker → top 5 → LLM (prompt v2) → Cevap + [n] kaynaklar
         ✅ dense   🔄     🔄        🔄                  🔄
                                                                │
                                                     Citation doğrulama (kodla)  🔄
Agent (MCP client) ──→ MCP server (TS): search_mevzuat · get_madde · query_db (sadece SELECT)  🔄
```

Şu an çalışanlar: chunking, ingestion, dense arama ve eval. Geri kalanı [PLAN.md](PLAN.md) içinde gün gün işaretli.

## Teknolojiler

| Alan | Şu an kullanılan | Planlanan ([PLAN.md](PLAN.md)) |
|---|---|---|
| Dil / araçlar | Python 3.11+, uv, pytest | TypeScript (MCP server) |
| Embedding ve LLM | Ollama: `bge-m3` (embedding), `qwen2.5:7b-instruct` (LLM) | `bge-reranker-v2-m3`, Llama 3.1 / Gemma karşılaştırması |
| Vektör DB / arama | Qdrant (`qdrant-client`), dense arama | BM25 (`rank-bm25`) + RRF hibrit arama |
| Veri hazırlama | `pypdf`, madde bazlı chunker (`app/text.py`) | Dipnot temizliği |
| Eval | Kendi runner'ı (Recall@k, MRR), `pyyaml`, `pydantic-settings` | Faithfulness ölçümü, CI kapısı (GitHub Actions) |
| Servis | Docker Compose (Qdrant) | FastAPI (`/ask`, `/search`), Prometheus metrikleri, MCP + agent, SQL aracı, Kubernetes |
| Arayüz | Streamlit, pandas | |

## Kurulum

Gerekenler: [uv](https://docs.astral.sh/uv/), Docker, [Ollama](https://ollama.com/).

```bash
cp .env.example .env
docker compose up -d                 # Qdrant
ollama pull bge-m3
ollama pull qwen2.5:7b-instruct
uv sync
```

Mevzuat PDF'leri repoda yok. Şu dosyaları `data/raw/` altına koy (kanunlar kamuya açık, mevzuat.gov.tr):

`4734_kamu_ihale_kanunu.pdf` · `4982_bilgi_edinme_kanunu.pdf` · `657_devlet_memurlari_kanunu.pdf` · `6698_kvkk.pdf`

## Kullanım

```bash
uv run python -m scripts.ingest                          # parçala, embed et, Qdrant'a yaz
uv run python -m scripts.search "Açık ihale usulü nedir?" -k 5
uv run python -m scripts.run_eval --name day1_dense --retriever dense
uv run python -m scripts.ask "Bilgi edinme başvurusu kaç gün içinde cevaplanır?"
uv run python -m scripts.run_answers --name day2_answers_dense_v2 --prompt v2
uv run --group ui streamlit run ui/app.py                # arayüz
uv run uvicorn app.api:app --port 8000                   # HTTP API, belgeler: /docs
uv run pytest
```

API örnekleri:

```bash
curl localhost:8000/health
curl -X POST localhost:8000/search -H 'Content-Type: application/json' -d '{"question":"Açık ihale usulü nedir?","n":3}'
curl -X POST localhost:8000/ask -H 'Content-Type: application/json' -d '{"question":"Bilgi edinme başvurusu kaç gün içinde cevaplanır?"}'
curl localhost:8000/metrics
```

| Uç nokta | Ne yapar |
|---|---|
| `GET /health` | Ollama ve Qdrant'a erişimi tek tek kontrol eder; biri bozuksa 503 |
| `POST /search` | Soruya en yakın `n` parçayı döner (`retriever`: dense, bm25, bm25_f5, hybrid, *_rerank) |
| `POST /ask` | Cevap + kaynaklar (atıf yapılanlar işaretli) + doğrulama uyarıları (`issues`) |
| `GET /metrics` | Prometheus: istek sayısı/süresi, arama ve üretim süreleri, ret / çelişkili / citation hatası sayaçları |

Girdi doğrulama: soru 1-1000 karakter, `n` en çok 20, `prompt_version` ve koleksiyon adı serbest metin değil (dosya yoluna dönüştükleri için `../` hilelerine kapalı). Hatalı girdi 422, bağımlı servis hatası 503.

MCP server ve Kubernetes komutları ilgili günler bitince buraya eklenecek. 🔄

## Proje yapısı

| Yol | İçerik |
|---|---|
| `app/` | Ayarlar, embedding, chunker, arama (`retrieval`, `rerank`), cevap üretimi (`answer`), atıf doğrulama (`citations`), HTTP API (`api`) |
| `scripts/` | `ingest`, `search`, `ask`, `run_eval`, `run_answers`, `review_eval`, `difficulty` |
| `eval/` | `golden.jsonl` (40 soru) ve hazırlama kuralları |
| `results/` | Her çalıştırmanın raporu ve günler arası karşılaştırma tablosu |
| `prompts/` | Sürümlenmiş prompt dosyaları |
| `ui/` | Streamlit arayüzü |
| `tests/` | Birim testleri |
| [SOZLUK.md](SOZLUK.md) | Kavramlar sözlüğü |
