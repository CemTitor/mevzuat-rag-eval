# Mevzuat Asistanı: 5 Günlük Plan

**Hedef:** İş ilanındaki her maddeyi gösterebileceğim, ölçümlü ve çalışan bir proje.
**Durum işaretleri:** ✅ bitti · 🔄 sırada · ⬜ başlamadı

## Genel bakış

| Gün | Tema | Çıktı | İlandaki karşılığı | Durum |
|---|---|---|---|---|
| 1 | RAG temeli | Madde bazlı chunking, bge-m3 + Qdrant, dense arama, 40 soruluk eval seti ve runner | LLM, RAG, vektör DB | ✅ |
| 2 | Arama kalitesi + cevap | BM25 + RRF, reranker, `/ask`, citation doğrulama, prompt v1→v2 | Prompt sürümleme, halüsinasyon, RAG retrieval eval | 🔄 |
| 3 | MCP ve agent | TypeScript MCP server, agent, SQL aracı + guardrail | MCP araç/agent mimarisi, TS/JS, SQL | ⬜ |
| 4 | Ölçüm | Eval runner, kategori bazlı rapor, model karşılaştırması | Open-weight modeller, retrieval değerlendirme | ⬜ |
| 5 | Dağıtım + hazırlık | Docker, Kubernetes, README, mülakat provası | Linux/container/K8s, REST | ⬜ |

## Akış (hedef mimari)

```
Soru → /ask (FastAPI)
        ├─ BM25 ─┐
        └─ Dense ┴→ RRF → top 20 → Reranker → top 5 → Qwen (prompt v2) → Cevap + [n] kaynaklar
                                                                │
                                                     Citation doğrulama (kodla)
Agent (MCP client) ──→ MCP server (TS): search_mevzuat · get_madde · query_db (sadece SELECT)
```

---

## Gün 1: RAG temeli ✅

- [x] Proje iskeleti: `uv`, `pyproject.toml`, `docker-compose.yml` (Qdrant v1.20.0)
- [x] Ollama: `bge-m3` (embedding), `qwen2.5:7b-instruct` (LLM)
- [x] Madde bazlı chunking (`app/text.py`), Türkçe büyük/küçük harf
- [x] Deterministik ID (uuid5) + `occurrence` ile 16 çakışmanın düzeltilmesi
- [x] Ingestion: 4 kanun → **951 parça** (4734: 213, 4982: 36, 657: 643, 6698: 59)
- [x] Dense arama CLI (`scripts/search.py`)
- [x] 6 birim test
- [x] Eval: 23 taslak soru → elle gözden geçirme → `eval/golden.jsonl`
- [x] İlk ölçüm (23 soru): tek_madde R@5 1.00, kelime_kesin R@5 0.88 (sorular kolay, iyimser)
- [x] Eval 40 soruya çıkarıldı (+17: parafraz 7, cok_madde 5, cevapsız 5), eval runner ve kategori/köken bazlı rapor (`results/day1_dense/rapor.md`)
- [x] 40 soruluk ölçüm: TOPLAM R@5 0.97, R@10 1.00, MRR 0.93 (R@1 0.81; cok_madde R@1 en fazla 0.50)

**Bulgular:** k07 doğru madde 10. sırada · PDF dipnotları parçaları kirletiyor · Dense arama beklenenden iyi, golden set fazla kolay olabilir (Gün 2'de zor soru eklemeyi düşün).

## Gün 2: Arama kalitesi + cevap üretimi 🔄

| # | İş | Bitti sayılır |
|---|---|---|
| 2.0 | Golden sete birkaç **zor soru** ekle (dense'in zorlanacağı, kelime örtüşmesi düşük) | Skorlar iyimser mi, ölçüldü |
| 2.1 | Dipnot temizliği (chunker) | 657 M102 ve 4734 M19 parçaları temiz, Recall değişimi ölçüldü |
| 2.2 | BM25 + dense + **RRF** hibrit arama | k07 ve k02'nin sırası öncesi/sonrası tabloda |
| 2.3 | **bge-reranker-v2-m3** (top 20 → top 5) | Reranker'lı/reranker'sız Recall@5 ve MRR |
| 2.4 | Cevap üretimi (Qwen + `prompts/answer/v1.yaml`) | Soru → kaynaklı cevap |
| 2.5 | **Citation doğrulama** | Uydurma `[7]` yakalanıyor, testi var |
| 2.6 | "Bilmiyorum" davranışı | Cevapsız soru reddediliyor |
| 2.7 | FastAPI: `/ask`, `/search`, `/health`, `/metrics` | `curl` ile çalışıyor |
| 2.8 | Prompt **v2** + değişiklik notu | v1 / v2 aynı sette karşılaştırıldı |

**Mülakat cümlesi:** "Dense aramanın kesin ifadelerde zayıf kaldığını ölçtüm (k07 10. sıra), BM25 + RRF ve reranker ekleyip sırayı şu sayıya çıkardım."

## Gün 3: MCP, agent, SQL ⬜

| # | İş | Bitti sayılır |
|---|---|---|
| 3.1 | TypeScript MCP server (`search_mevzuat`, `get_madde`) | MCP Inspector ile araçlar görünüyor |
| 3.2 | Transport: **stdio** ve **Streamable HTTP** | İkisiyle de çalışıyor, farkı anlatabiliyorum |
| 3.3 | SQL aracı `query_db` (SQLite/PostgreSQL) | Sadece SELECT, salt-okunur kullanıcı |
| 3.4 | SQL guardrail testleri | `DROP`, `;` zincirleme, yorum hileleri reddediliyor |
| 3.5 | Agent: MCP üzerinden araç seçip çağırıyor | "4734'te kaç madde var + 21. madde ne diyor?" tipi çok adımlı soru |
| 3.6 | **Zehirli belge** testi (dolaylı prompt injection) | Sahte belgeye uyulmadığı ölçüldü |

**Mülakat cümlesi:** "Araçları MCP ile sundum, SQL aracını hem kodla hem DB yetkisiyle iki katlı kısıtladım."

## Gün 4: Ölçüm ve model karşılaştırması ⬜

| # | İş | Bitti sayılır |
|---|---|---|
| 4.1 | ✅ **17 ek soru** (parafraz 7, cok_madde 5, cevapsiz 5) | `golden.jsonl` 40 soru (Gün 1'de yapıldı) |
| 4.2 | ✅ Eval runner: Recall@k, MRR, kategori bazlı | Tek komutla rapor (Gün 1'de yapıldı; Gün 2-4'te yeni retriever'larla çalıştırılacak) |
| 4.3 | ✅ Köken bazlı rapor (`llm_draft_reviewed` / `claude_assisted_reviewed`) | Sızıntı payı sayıyla görünüyor (Gün 1'de yapıldı) |
| 4.4 | Faithfulness (cevap sadakati) ölçümü | Prompt v1 / v2 tablosu |
| 4.5 | Model karşılaştırması: Qwen2.5 · Llama 3.1 · Gemma | Doğruluk + hız tablosu |
| 4.6 | Chunk boyutu deneyi (800 / 1500 / madde bütünü) | Seçimin sayısal gerekçesi |
| 4.7 | CI kapısı: Recall düşerse build kırılır | GitHub Actions veya yerel betik |
| 4.8 | **RAG'siz baz çizgisi:** aynı sorular (1) belgesiz, (2) 4982'nin tamamı bağlamda, (3) RAG ile | Üç yöntemin doğruluk, hız ve kaynak gösterme tablosu |

**Mülakat cümlesi:** "Tek toplam sayıya değil kategori bazlı sayılara bakıyorum, kararlarımı bu tabloyla verdim."
**"RAG şart mı?" sorusu için:** "Ben de merak ettim, RAG'siz üç yöntemi ölçtüm, sonuç şu tablo."

## Gün 5: Dağıtım ve hazırlık ⬜

| # | İş | Bitti sayılır |
|---|---|---|
| 5.1 | Dockerfile (API + MCP server) | Konteynerde çalışıyor |
| 5.2 | Kubernetes (kind veya OrbStack): Deployment, Service, probe'lar, limitler | `kubectl get pods` hepsi Running |
| 5.3 | Qdrant için PersistentVolume, ConfigMap/Secret | Pod silinince veri duruyor |
| 5.4 | HPA ve NetworkPolicy taslağı | Manifest hazır, anlatabiliyorum |
| 5.5 | **README**: sayılar önce, "işe yaramayanlar" bölümü | 1 dakikada proje anlaşılıyor |
| 5.6 | `SOZLUK.md` son tekrar | Hiçbir terimde takılmıyorum |
| 5.7 | **Mülakat provası** (10 soru, sesli) | Cevaplar 1-2 dakikada bitiyor |

---

## İlan maddesi → projede nerede?

| İlan şartı | Projede karşılığı | Gün |
|---|---|---|
| LLM, RAG, prompt mühendisliği | `app/`, `prompts/` | 1-2 |
| Vektör veritabanı | Qdrant, HNSW, cosine | 1 |
| Prompt sürümleme | `prompts/answer/v1.yaml`, v2 | 2 |
| Halüsinasyon yönetimi | Citation doğrulama, "bilmiyorum", faithfulness | 2, 4 |
| Open-weight modeller | Qwen2.5, Llama, Gemma (Ollama) | 4 |
| MCP ile araç/agent mimarisi | TS MCP server + agent | 3 |
| Python + sunucu tarafı TS/JS | FastAPI + MCP server (TS) | 2-3 |
| Linux, konteyner, Kubernetes | Docker, K8s manifestleri | 5 |
| REST API entegrasyonu | `/ask`, `/search` | 2 |
| SQL / saklı yordam (tercihen) | `query_db` aracı + guardrail | 3 |
| RAG retrieval değerlendirme (tercihen) | Eval runner, Recall/MRR | 4 |

## Cem'in elle yapacağı işler

- [x] **17 soru** (parafraz 7, cok_madde 5, cevapsiz 5) eklendi. Köken `claude_assisted_reviewed` olarak işlendi (soruları Claude yardımıyla yazdım, ben onayladım).
- [x] `uv run python -m scripts.review_eval --check` ile etiketleri doğrula
- [ ] Gün 2'de golden sete birkaç zor soru ekle (mevzuata bakarak, kelime örtüşmesi az olan)
- [ ] Gün 5'te mülakat provasını sesli yap

## Mülakat öncesi kontrol listesi

- [ ] Projeyi 2 dakikada anlatabiliyorum (problem → mimari → ölçüm → sonuç)
- [ ] "Neden bu chunk boyutu / embedding / LLM?" cevabım sayıya dayanıyor
- [ ] Başarısız olan bir şeyi ve nasıl düzelttiğimi anlatabiliyorum (deterministik ID bug'ı, k07)
- [ ] Veri kurum dışına çıkmayacak mimariyi çizebiliyorum
- [ ] stdio ile HTTP MCP farkını, Ollama ile vLLM farkını söyleyebiliyorum
