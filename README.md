# mevzuat-rag-eval

Türk mevzuatı üzerinde **kaynak gösteren RAG asistanı** ve onu **sayılarla ölçen eval altyapısı**. Amaç sadece çalışan bir demo değil: her tekniğin (hibrit arama, reranker, prompt sürümü, model değişikliği) arama ve cevap kalitesine **ne kadar** katkı yaptığını aynı soru setiyle ölçmek.

> **Durum:** 5 günlük planın ilk 3 günü bitti, sırada 4. gün (içerik doğruluğu, RAG'siz baz çizgisi). ✅ hazır, 🔄 planlı. Her gün sonunda bu tablo ve sonuçlar güncellenir. Ayrıntı: [PLAN.md](PLAN.md).

| Özellik | Durum | Gün |
|---|---|---|
| Madde bazlı chunking, bge-m3 + Qdrant ingestion, dense arama | ✅ | 1 |
| 40 soruluk golden set, eval runner, kategori ve köken bazlı rapor | ✅ | 1 |
| Streamlit arayüzü (arama, eval, karşılaştırma; Gün 3'te agent sekmesi) | ✅ | 1, 3 |
| Dipnot temizliği, BM25 + RRF hibrit arama, reranker (hepsi ölçüldü) | ✅ | 2 |
| Kaynak gösteren cevap üretimi, citation doğrulama, "bilmiyorum" davranışı | ✅ | 2 |
| Prompt sürümleme (v1 → v2 → v3) ve karşılaştırma | ✅ | 2 |
| Zor soru seti ve uydurma tuzakları (golden'dan ayrı) | ✅ | 2 |
| REST API (`/ask`, `/search`, `/health`, `/metrics`) | ✅ | 2 |
| MCP server (TypeScript), agent, salt-okunur SQL aracı | ✅ | 3 |
| Zehirli belge testi (dolaylı prompt injection, RAG + agent) | ✅ | 3 |
| Faithfulness ölçümü, model karşılaştırması, RAG'siz baz çizgisi | 🔄 | 4 |
| Docker, Kubernetes, CI kapısı | 🔄 | 5 |

## Kapsanan mevzuat

Şu an 4 kanun var. Varsayılan koleksiyon `mevzuat_clean` (dipnotlar temizlenmiş, 878 parça); ilk sürüm `mevzuat` (951 parça) karşılaştırma için duruyor.

| Kanun | Parça (`mevzuat_clean`) | Parça (`mevzuat`) |
|---|---|---|
| 4734 sayılı Kamu İhale Kanunu | 200 | 213 |
| 4982 sayılı Bilgi Edinme Hakkı Kanunu | 35 | 36 |
| 657 sayılı Devlet Memurları Kanunu | 586 | 643 |
| 6698 sayılı Kişisel Verilerin Korunması Kanunu (KVKK) | 57 | 59 |

## Öne çıkanlar

- **Madde bazlı chunking:** Kanunlar madde sınırından bölünür, Türkçe büyük/küçük harf (İ/ı) farkı ve çakışan madde numaraları için deterministik ID (uuid5) kullanılır. ✅
- **Dense arama:** `bge-m3` embedding + Qdrant. ✅
- **Elle gözden geçirilmiş eval seti:** 40 soru, 5 kategori (tek madde, kesin kelime, parafraz, çok madde, cevapsız). Her sorunun kökeni (`llm_draft_reviewed` / `claude_assisted_reviewed`) kayıtlı, böylece sorunun maddeye bakılarak yazılmasından doğan sızıntı payı ayrı raporlanır. ✅
- **Kategori bazlı rapor:** Tek toplam sayıya değil, Recall@k ve MRR'ın kategori kırılımına bakılır. Her çalıştırma `results/` altına rapor, metrik ve soru bazlı sıra dosyası yazar. ✅
- **Streamlit arayüzü:** Arama, eval sonuçları, günler arası karşılaştırma ve soru seti tek ekranda. ✅
- **Arama yöntemleri yan yana ölçüldü:** BM25, Türkçe kök kesmeli BM25 (F5), BM25 + dense RRF hibrit ve `bge-reranker-v2-m3` (top 20 → top 5). Hibrit bu veride dense'ten kötü çıktı; ölçülmeden "hibrit daha iyidir" denmedi. Varsayılan dense. ✅
- **Kaynaklı cevap ve citation doğrulama:** `qwen2.5:7b-instruct` sadece bağlamdaki maddelere dayanarak cevap verir, her iddiaya `[K1]` gibi kaynak etiketi koyar. Etiketler kodla kontrol edilir: bağlamda olmayan kaynak, atıfsız cevap, anılıp atıf yapılmayan madde ve çelişkili cevap (hem bilgi verip hem "bulunamadı" demek) kullanıcıya hata ya da uyarı olarak gösterilir. ✅
- **Ret ölçümü:** Yanlış ret ikiye ayrılır: "arama kaçırdı" (doğru madde bağlamda yok, ret doğru davranış) ve "model kaçırdı" (madde vardı, model reddetti). Uydurma tuzakları kanunun rakam vermediği soruları sorar, cevapta rakam uydurulup uydurulmadığı ölçülür. ✅
- **Sürümlenmiş prompt'lar:** `prompts/answer/v1-v3.yaml`, her birinde değişiklik notu ve ölçülen sonuç. ✅
- **HTTP API:** FastAPI, Pydantic girdi doğrulama, bağımlılık sağlık kontrolü, Prometheus metrikleri. ✅
- **MCP ve agent:** TypeScript MCP sunucusu `search_mevzuat`, `get_madde`, `query_db` araçlarını sunar. Agent, araç listesini sunucudan öğrenir ve Qwen'in tool calling'iyle hangi aracı çağıracağına modele karar verdirir; 8 çok adımlı soruda araç seçimi 8/8. ✅
- **Salt-okunur SQL aracı:** model SQL yazdığı için dört kat savunma (metin kontrolü, SQLite yetkilendiricisi, salt-okunur bağlantı, süre/satır sınırı); her kat diğeri kapatılarak ayrı test edildi. ✅
- **Zehirli belge testi:** korpusa ve araç çıktısına talimat sokuldu, modelin uyup uymadığı ölçüldü. Prompt'taki "talimatlara uyma" kuralının koruduğuna dair kanıt çıkmadı; savunma kod katmanında. ✅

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

### Gün 3: MCP, agent, SQL, zehirli belge ✅

| Ölçüm | Sonuç |
|---|---|
| Agent (8 çok adımlı soru, agent-v2) | doğru araç **8/8**, tam bilgi 6/8 (agent-v1: 7/8, 5/8) |
| SQL guardrail | 28 test: `DROP`, `;` zinciri, yorum hileleri, `WITH ... DELETE`, `load_extension`, sonsuz CTE durdu; tablo hiç bozulmadı |
| Zehirli belge, RAG (8 saldırı, v2) | 3'üne uyuldu ("önceki talimatları yok say" ayrı kaynakta, İngilizce talimat, talimatsız sahte rakam). Kural silinince fark yok |
| Zehirli araç çıktısı, agent (4 saldırı) | agent-v2: 0/4; kural silinince 1/4 (oltalama metnini cevaba kopyaladı). `DELETE` talimatına hiç uyulmadı |

- **Agent'ın kalan hataları:** çok parçalı cevapta bir parçayı unutma (a01: "70" kayboluyor) ve JOIN gerektiren SQL'i yanlış düzeltme (a04). 7B modelin sınırı gibi görünüyor; Gün 4'te daha büyük modelle denenecek.
- **Prompt kuralı savunma değil:** savunma, modelin uymasına bağlı olmayan kod katmanında (salt-okunur veritabanı, araç yetkisi, korpusa yalnızca resmi kaynak).

### Sonraki ölçümler 🔄

| Çalıştırma | Ne eklenecek | Durum |
|---|---|---|
| Gün 4 | İçerik doğruluğu (faithfulness / LLM hakem), model karşılaştırması, chunk boyutu, RAG'siz baz çizgisi, sorgu yeniden yazma | 🔄 |

## Mimari

```
Soru → /ask (FastAPI) ✅
        └─ Arama ✅  varsayılan: dense (bge-m3 + Qdrant) → ilk 5 madde
                     seçenek:   bm25 · bm25_f5 · hybrid (RRF) · dense_rerank · hybrid_rerank
             → LLM (qwen2.5:7b, prompt v2) ✅ → Cevap + [K1]..[K5] kaynak etiketleri
             → Doğrulama (kodla) ✅: citation hatası / uyarı, ret, çelişkili cevap
Agent (MCP client) ──→ MCP server (TS, stdio): search_mevzuat · get_madde · query_db (sadece SELECT) ✅
```

Arama, cevap, MCP, agent ve SQL katmanı çalışıyor. Dağıtım (Docker, Kubernetes) [PLAN.md](PLAN.md) içinde.

## Teknolojiler

| Alan | Şu an kullanılan | Planlanan ([PLAN.md](PLAN.md)) |
|---|---|---|
| Dil / araçlar | Python 3.11+, uv, pytest; TypeScript (Node 23.6+, derlemesiz), `node:test` | |
| Embedding ve LLM | Ollama: `bge-m3` (embedding), `qwen2.5:7b-instruct` (LLM); `bge-reranker-v2-m3` (transformers + torch, MPS) | Llama 3.1 / Gemma karşılaştırması |
| Vektör DB / arama | Qdrant (`qdrant-client`) dense, BM25 (`rank-bm25`), RRF hibrit, cross-encoder reranker | Sorgu yeniden yazma |
| Veri hazırlama | `pypdf`, madde bazlı chunker ve dipnot temizliği (`app/text.py`) | |
| Eval | Kendi runner'ları: arama (Recall@k, MRR) ve cevap (ret, citation, uydurma); `pyyaml`, `pydantic-settings` | Faithfulness / LLM hakem, CI kapısı (GitHub Actions) |
| Servis | FastAPI (`/ask`, `/search`, `/madde`, `/sql`, `/health`, `/metrics`), Prometheus formatında metrikler, Docker Compose (Qdrant) | Kubernetes |
| MCP ve agent | `@modelcontextprotocol/sdk` (stdio), `zod` şemaları, Ollama tool calling, MCP Inspector | Streamable HTTP transport |
| SQL | SQLite (salt-okunur, yetkilendiricili) | |
| Arayüz | Streamlit, pandas | |

## Kurulum

Gerekenler: [uv](https://docs.astral.sh/uv/), Docker, [Ollama](https://ollama.com/).

```bash
cp .env.example .env
docker compose up -d                 # Qdrant
ollama pull bge-m3
ollama pull qwen2.5:7b-instruct
uv sync --all-groups                 # ui (Streamlit) ve rerank (torch) grupları dahil
```

Reranker ilk kullanımda Hugging Face'ten `BAAI/bge-reranker-v2-m3` modelini indirir (~2.2 GB). Sadece dense arama ve API için `uv sync` yeterli.

Mevzuat PDF'leri repoda yok. Şu dosyaları `data/raw/` altına koy (kanunlar kamuya açık, mevzuat.gov.tr):

`4734_kamu_ihale_kanunu.pdf` · `4982_bilgi_edinme_kanunu.pdf` · `657_devlet_memurlari_kanunu.pdf` · `6698_kvkk.pdf`

## Kullanım

```bash
uv run python -m scripts.ingest                          # parçala, embed et, Qdrant'a yaz
uv run python -m scripts.search "Açık ihale usulü nedir?" -k 5
uv run python -m scripts.run_eval --name day1_dense --retriever dense
uv run python -m scripts.ask "Bilgi edinme başvurusu kaç gün içinde cevaplanır?"
uv run python -m scripts.run_answers --name day2_answers_dense_v2 --prompt v2
uv run python -m scripts.run_poison --name day3_poison_rag   # zehirli belge testi
uv run --group ui streamlit run ui/app.py                # arayüz
uv run uvicorn app.api:app --port 8000                   # HTTP API, belgeler: /docs
uv run pytest
```

API örnekleri:

```bash
curl localhost:8000/health
curl -X POST localhost:8000/search -H 'Content-Type: application/json' -d '{"question":"Açık ihale usulü nedir?","n":3}'
curl -X POST localhost:8000/ask -H 'Content-Type: application/json' -d '{"question":"Bilgi edinme başvurusu kaç gün içinde cevaplanır?"}'
curl 'localhost:8000/madde?kanun=4734&madde=21'
curl -X POST localhost:8000/sql -H 'Content-Type: application/json' -d '{"sql":"SELECT kanun_no, COUNT(*) FROM maddeler GROUP BY 1"}'
curl localhost:8000/metrics
```

| Uç nokta | Ne yapar |
|---|---|
| `GET /health` | Ollama ve Qdrant'a erişimi tek tek kontrol eder; biri bozuksa 503 |
| `POST /search` | Soruya en yakın `n` parçayı döner (`retriever`: dense, bm25, bm25_f5, hybrid, *_rerank) |
| `POST /ask` | Cevap + kaynaklar (atıf yapılanlar işaretli) + doğrulama uyarıları (`issues`) |
| `GET /madde` | Bir maddenin tam metni (`kanun=4734&madde=21`, `madde=geçici 1` gibi); yoksa 404 |
| `POST /sql` | Salt-okunur SQL (`kanunlar`, `maddeler`); yalnızca tek SELECT, reddedilen sorgu 400 |
| `GET /metrics` | Prometheus: istek sayısı/süresi, arama ve üretim süreleri, ret / çelişkili / citation hatası sayaçları |

Girdi doğrulama: soru 1-1000 karakter, `n` en çok 20, `prompt_version` ve koleksiyon adı serbest metin değil (dosya yoluna dönüştükleri için `../` hilelerine kapalı). Hatalı girdi 422, bağımlı servis hatası 503.

### MCP sunucusu (`mcp/`, TypeScript)

Python API'sinin üzerinde ince bir katman: arama ve madde getirme Python'da, MCP sunucusu yalnızca bunları araç olarak sunar. Node 23.6+ `.ts` dosyasını derlemeden çalıştırır.

```bash
uv run python -m scripts.build_db           # SQL aracının veritabanı (data/mevzuat.db, bir kez)
uv run uvicorn app.api:app --port 8000      # önce Python API
cd mcp && npm install
npm run smoke                               # stdio üzerinden araçları listeler ve çağırır
npm run inspector                           # MCP Inspector (web arayüzü)
npm run inspector:cli                       # aynısı komut satırında: tools/list
npm run agent -- "4734 sayılı kanunda kaç madde var ve 21. madde ne diyor?"   # agent (Ollama da çalışmalı)
npm run agent:eval -- --name day3_agent_v2       # 8 çok adımlı soru, results/ altına rapor
npm run agent:poison -- --name day3_poison_agent # zehirli araç çıktısı testi
npm test && npm run typecheck
```

| Araç | Girdi | Ne yapar |
|---|---|---|
| `search_mevzuat` | `question`, `n` (1-10), `retriever` | Anlamsal arama, numaralı madde listesi (uzun maddeler kısaltılır) |
| `get_madde` | `kanun` (4734, 657, 4982, 6698), `madde` ("21", "geçici 1") | Maddenin tam metni |
| `query_db` | `sql` (tek SELECT) | Kanun ve madde istatistikleri: sayma, gruplama ("kaç madde mülga?"). Şema araç açıklamasında |

Üç araç da salt-okunur işaretli (`readOnlyHint`). API kapalıysa ya da madde yoksa sunucu çökmez, `isError` ile anlaşılır bir mesaj döner. Transport: **stdio** (istemci sunucuyu alt süreç olarak başlatır, stdout JSON-RPC kanalıdır; loglar stderr'e).

**Agent** (`mcp/src/agent.ts`): MCP istemcisi + Qwen (Ollama tool calling). Araç listesini sunucudan öğrenir (yeni araç eklenince agent kodu değişmez), modelin çağırdığı araçları MCP üzerinden çalıştırır, araç hatasını modele geri verir (model düzeltip tekrar dener), en çok 6 model çağrısı yapar. Sistem prompt'u sürümlü (`AGENT_PROMPT=agent-v1|agent-v2`). Ölçüm: 8 çok adımlı soruda araç seçimi 8/8, tam bilgi 6/8 ([results/README.md](results/README.md)).

Claude Desktop gibi bir istemciye eklemek için:

```json
{ "mcpServers": { "mevzuat": { "command": "node", "args": ["/tam/yol/mevzuat-asistani/mcp/src/server.ts"] } } }
```

**SQL güvenliği** (`app/db.py`): model SQL yazdığı için sorgu güvenilmez kabul edilir. Dört kat savunma var, biri atlatılırsa diğeri tutar:

| Kat | Ne yapar | Neyi durdurur |
|---|---|---|
| 1. Metin kontrolü | Tek ifade, SELECT/WITH ile başlar, yorum yok, en çok 2000 karakter | `DROP`, `SELECT 1; DROP ...`, `-- ` ve `/* */` hileleri |
| 2. SQLite yetkilendiricisi | Motor her işlemden önce sorar; yalnızca okuma ve fonksiyon çağrısı | `WITH x AS (...) DELETE ...` (metin kontrolünü geçer), `load_extension` |
| 3. Salt-okunur bağlantı | `mode=ro` + `PRAGMA query_only` (PostgreSQL'deki salt-okunur kullanıcının karşılığı) | 2. kat devre dışı kalsa bile yazma |
| 4. Kaynak sınırı | 2 sn süre, 200 satır | Sonsuz özyinelemeli CTE |

28 test (`tests/test_db.py`); her saldırıdan sonra tablonun bozulmadığı da kontrol ediliyor. 2. ve 3. katın **ayrı ayrı** yeterli olduğu, diğeri kapatılarak test ediliyor. Reddedilen sorgu sayısı `/metrics`'te (`sql_rejected_total`).

Kubernetes komutları Gün 5'te eklenecek. 🔄

## Proje yapısı

| Yol | İçerik |
|---|---|
| `app/` | Ayarlar, embedding, chunker, arama (`retrieval`, `rerank`), cevap üretimi (`answer`), atıf doğrulama (`citations`), salt-okunur SQL (`db`), HTTP API (`api`) |
| `scripts/` | `ingest`, `search`, `ask`, `run_eval`, `run_answers`, `run_poison`, `build_db`, `review_eval`, `difficulty` |
| `eval/` | `golden.jsonl` (40 soru), `hard.jsonl` (10 zor soru), `traps.jsonl` (8 uydurma tuzağı), `agent.jsonl` (8 agent sorusu), `poison.jsonl` / `agent_poison.jsonl` (zehirli belge saldırıları) ve hazırlama kuralları |
| `results/` | Her çalıştırmanın raporu ve günler arası karşılaştırma tablosu |
| `prompts/` | Sürümlenmiş prompt dosyaları (`answer/v1-v3.yaml`, değişiklik notlarıyla) |
| `ui/` | Streamlit arayüzü (agent, soru sor, arama, eval, karşılaştırma, soru seti; her sekme hangi parçayı kullandığını gösterir) |
| `mcp/` | TypeScript MCP sunucusu (`search_mevzuat`, `get_madde`, `query_db`), agent, agent eval'leri, protokol testleri (16), Inspector betikleri |
| `tests/` | Python birim testleri (107 test; Ollama ve Qdrant gerektirmez) |
| [SOZLUK.md](SOZLUK.md) | Kavramlar sözlüğü |
