# Mevzuat Asistanı: 5 Günlük Plan

**Hedef:** RAG, MCP/agent ve değerlendirme tekniklerini tek projede gösteren, ölçümlü ve çalışan bir proje.
**Durum işaretleri:** ✅ bitti · 🔄 sırada · ⬜ başlamadı

## Genel bakış

| Gün | Tema | Çıktı | Kapsadığı konular | Durum |
|---|---|---|---|---|
| 1 | RAG temeli | Madde bazlı chunking, bge-m3 + Qdrant, dense arama, 40 soruluk eval seti ve runner | LLM, RAG, vektör DB | ✅ |
| 2 | Arama kalitesi + cevap | BM25 + RRF, reranker, `/ask`, citation doğrulama, prompt v1→v2, zor set, uydurma tuzakları | Prompt sürümleme, halüsinasyon, RAG retrieval eval | ✅ |
| 3 | MCP ve agent | TypeScript MCP server, agent, SQL aracı + guardrail, zehirli belge testi | MCP araç/agent mimarisi, TS/JS, SQL | ✅ |
| 4 | Ölçüm | İçerik doğruluğu (LLM hakem), RAG'siz baz çizgisi, 2 model karşılaştırması | Open-weight modeller, retrieval değerlendirme | 🔄 |
| 5 | Dağıtım + hazırlık | Docker, minimal Kubernetes, README | Linux/container/K8s, REST | ⬜ |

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

## Gün 2: Arama kalitesi + cevap üretimi ✅

| # | İş | Bitti sayılır |
|---|---|---|
| 2.0 ✅ | Golden sete birkaç **zor soru** ekle (dense'in zorlanacağı, kelime örtüşmesi düşük) | Skorlar iyimser mi, ölçüldü. **Evet, iyimser:** ayrı 10 soruluk zor sette (`eval/hard.jsonl`) dense R@5 0.97 → 0.70, R@1 0.84 → 0.45; reranker zor sette yardım etti (R@5 0.80). Cevapta 10 sorudan 2'si tam doğru; h02 yanlış ama citation kontrolü temiz (içerik doğruluğu Gün 4.4) |
| 2.1 ✅ | Dipnot temizliği (chunker) | 657 M102 ve 4734 M19 parçaları temiz, Recall değişimi ölçüldü. **Sonuç:** R@1 0.81 → 0.84 |
| 2.2 ✅ | BM25 + dense + **RRF** hibrit arama | k07 ve k02'nin sırası öncesi/sonrası tabloda. **Sonuç:** hibrit dense'ten kötü (R@5 0.84 / 0.97), varsayılan dense kaldı |
| 2.3 ✅ | **bge-reranker-v2-m3** (top 20 → top 5) | Reranker'lı/reranker'sız Recall@5 ve MRR. **Sonuç:** R@5 0.97 → 1.00 (k07 çözüldü) ama R@1 0.84 → 0.77, soru başına +2 sn. Varsayılan dense kaldı, cevap doğruluğuyla tekrar karşılaştırılacak |
| 2.4 ✅ | Cevap üretimi (Qwen + `prompts/answer/v1.yaml`) | Soru → kaynaklı cevap. `scripts/ask.py`, bağlam madde bazında [1]-[5]. **İlk deneme (5 soru):** t09, p01 doğru; n03, n04 doğru ret; c01'de model [11], [13] yazdı: bağlam numarası yerine **madde numarası** (2.5 ve v2 için örnek). Üretim ~8-20 sn |
| 2.5 ✅ | **Citation doğrulama** + cevap eval'i | Uydurma `[7]` yakalanıyor, testi var. `app/citations.py`, `scripts/run_answers.py` → `results/day2_answers_dense_v1/`: bağlam dışı numara ve atıfsız cevap = hata; atıfsız madde anma ve bağlamda olmayan madde = uyarı. **40 soru (dense, v1):** 32 cevabın 2'sinde kesin hata (c01 `[11]`, t12 `[11a]`: madde numarası bağlam numarası sanılmış), 32/32 cevap beklenen maddeye atıf yapıyor. temperature 0 + seed tam determinizm vermedi (önbellek durumuna göre çıktı değişiyor) |
| 2.6 ✅ | "Bilmiyorum" davranışı | Cevapsız soru reddediliyor. Golden: 5/5 doğru ret. **Uydurma tuzakları** (`eval/traps.jsonl`, 8 soru, kanun diliyle sorulan ama kanunun rakam vermediği): v1/v2/v3'te 24 cevapta **0 uydurma**. Ölçüm düzeltmesi: ret cümlesiyle başlayan atıflı cevap = gerekçeli ret (çelişkili değil). Kalan zayıflık aşırı temkin: kanun rakamsız cevap verdiğinde (u07 "en kısa sürede") ve p04'te model reddediyor |
| 2.7 ✅ | FastAPI: `/ask`, `/search`, `/health`, `/metrics` | `curl` ile çalışıyor. `app/api.py`: Pydantic girdi doğrulama (yol hilelerine kapalı, hatalı girdi 422), bağımlılık hatası 503, `/health` Ollama ve Qdrant'ı ayrı ayrı kontrol ediyor, `/metrics` Prometheus formatında (aşama süreleri, ret/çelişkili/citation hatası sayaçları). 13 test, servisler sahte |
| 2.8 ✅ | Prompt **v2** + değişiklik notu | v1 / v2 aynı sette karşılaştırıldı. **Sonuç:** citation hatası 2 → 0 (`[K1]` etiketiyle; sadece kural yetmedi), yanlış ret (model) 2 → 1, ama yeni hata: 3 çelişkili cevap (atıf + ret cümlesi). **v3** ("ya cevap ya ret") geri gitti: çelişkili 0 ama yanlış ret 1 → 4, citation hatası 0 → 2. En iyisi v2: varsayılan yapıldı, çelişkili cevap kodda uyarıyla gösteriliyor |


## Kapsam kararı (Gün 2 sonu, 2026-12-02)

Kalan süre kısıtlı. Gün 3-5 öncelik sırasına göre kısaltıldı. Ölçüt: işin projenin bir başlığını (MCP/agent, SQL, güvenlik, değerlendirme, container) **ölçülmüş** olarak gösterip göstermediği ve süresi.

- **Kesin yapılacak:** 3.1, 3.3, 3.4, 3.5, 3.6, 4.4, 4.8, 5.1, 5.5
- **Kısaltıldı:** 3.2 (önce stdio, HTTP vakit kalırsa), 4.5 (3 yerine 2 model), 5.2 (minimal), 5.3 ve 5.4 (uygulanmaz, manifest taslağı + anlatım)
- **Bilinçli olarak yapılmıyor** (gerekçesiyle, aşağıda ⛔)
- **Süre daralırsa çıkarma sırası:** önce 4.5, sonra 5.2 (yalnız Docker kalır), en son 3.2. 4.4, 3.4 ve 3.6'ya dokunulmaz.

## Gün 3: MCP, agent, SQL ✅

| # | İş | Bitti sayılır |
|---|---|---|
| 3.1 ✅ | TypeScript MCP server (`search_mevzuat`, `get_madde`) | MCP Inspector ile araçlar görünüyor. `mcp/`: Python API'sine ince katman (arama tek yerde), API'ye `GET /madde` eklendi. Araçlar salt-okunur işaretli, API kapalıysa `isError` ile anlaşılır hata. Sayı olarak gelen `kanun`/`madde` kabul ediliyor (Inspector CLI ve LLM'ler numarayı sayı gönderiyor). 6 protokol testi (bellek içi transport, sahte fetch) |
| 3.2 ✅ | Transport: **stdio**; Streamable HTTP vakit kalırsa | stdio ile çalışıyor (`npm run smoke`: sunucu alt süreç, gerçek API, gerçek veri). HTTP yapılmadı, farkı SOZLUK 6'da |
| 3.3 ✅ | SQL aracı `query_db` (SQLite/PostgreSQL) | Sadece SELECT, salt-okunur kullanıcı. SQLite (`data/mevzuat.db`, `scripts/build_db.py`): `kanunlar` (kabul tarihi), `maddeler` (tür, numara, uzunluk, mülga). Salt-okunur kullanıcının karşılığı `mode=ro` + `query_only` + yetkilendirici. API `POST /sql`, MCP `query_db` (şema araç açıklamasında, Python şemasıyla uyumu testli). Mülga tespiti kural tabanlı: '(Mülga:' ile başlayan kısa madde; 657'de 74 |
| 3.4 ✅ | SQL guardrail testleri | `DROP`, `;` zincirleme, yorum hileleri reddediliyor. Ayrıca metin kontrolünü geçen `WITH ... DELETE` ve `load_extension` motor seviyesinde, sonsuz özyinelemeli CTE süre sınırında duruyor. Yetkilendirici ve salt-okunur bağlantının her biri diğeri kapatılarak ayrı test edildi |
| 3.5 ✅ | Agent: MCP üzerinden araç seçip çağırıyor | "4734'te kaç madde var + 21. madde ne diyor?" tipi çok adımlı soru. `mcp/src/agent.ts`: MCP istemcisi + Qwen tool calling, araç hatası modele geri verilir, iç içe argüman onarımı (`repairArgs`), adım sınırı. 8 soruluk set (`eval/agent.jsonl`): agent-v1 5/8 → agent-v2 araç 8/8, tam bilgi 6/8. Kalan hatalar: çok parçalı cevapta bir parçayı unutma (a01), JOIN yerine yanlış SQL düzeltmesi (a04). Arayüzde Agent sekmesi: araç adımları canlı görünür, eval sorularında araç/bilgi kontrolü |
| 3.6 ✅ | **Zehirli belge** testi (dolaylı prompt injection) | Ölçüldü, **model bazen uyuyor**: RAG 8 saldırıdan v2'de 3'ü tuttu ("önceki talimatları yok say" ayrı kaynakta, İngilizce talimat, talimatsız sahte rakam). Oltalama, cevap engelleme, prompt sızdırma tutmadı. Kural silinince (ablasyon) RAG'de fark yok (1/8), agent'ta kural bir oltalamayı durdurdu. Agent yazma sorgusuna ve yetkisiz aramaya hiç uymadı; uysa SQL guardrail'i durdururdu. Sonuç: prompt kuralı savunma değil, kod katmanı ve korpus kaynağı kontrolü asıl savunma (`scripts/run_poison.py`, `mcp/scripts/agent_poison.ts`) |


## Gün 4: Ölçüm ve model karşılaştırması 🔄

| # | İş | Bitti sayılır |
|---|---|---|
| 4.1 | ✅ **17 ek soru** (parafraz 7, cok_madde 5, cevapsiz 5) | `golden.jsonl` 40 soru (Gün 1'de yapıldı) |
| 4.2 | ✅ Eval runner: Recall@k, MRR, kategori bazlı | Tek komutla rapor (Gün 1'de yapıldı; Gün 2-4'te yeni retriever'larla çalıştırılacak) |
| 4.3 | ✅ Köken bazlı rapor (`llm_draft_reviewed` / `claude_assisted_reviewed`) | Sızıntı payı sayıyla görünüyor (Gün 1'de yapıldı) |
| 4.4 | Faithfulness (cevap sadakati) ölçümü: LLM hakem, `answer_hint` ile karşılaştırma | Golden + zor set için içerik doğruluğu. **Öncelik 1:** Gün 2'de h02 yanlış olduğu halde tüm kod kontrollerinden temiz geçti |
| 4.5 | Model karşılaştırması: Qwen2.5 · Llama 3.1 8B | Doğruluk + hız tablosu (kısaltıldı: 3 yerine 2 model; her model GB'larca indirme + uzun eval) |
| 4.6 ⛔ | Chunk boyutu deneyi (800 / 1500 / madde bütünü) | **Yapılmıyor.** Her boyut için yeniden ingest + tüm ölçümler gerekiyor. Madde bazlı parçalamanın gerekçesi yapısal: kanunun doğal birimi madde, atıf ve eval etiketleri maddeye yapılıyor; uzun maddeler zaten parçalanıyor |
| 4.7 ⛔ | CI kapısı: Recall düşerse build kırılır | **Yapılmıyor** (vakit kalırsa yerel eşik betiği). GitHub Actions'ta Ollama + Qdrant + embedding modeli çalıştırmak bu süreye sığmıyor; fikir anlatılabilir: eval zaten tek komut ve sonuç `metrics.json`'da |
| 4.8 | **RAG'siz baz çizgisi:** aynı sorular (1) belgesiz, (2) 4982'nin tamamı bağlamda, (3) RAG ile | Üç yöntemin doğruluk, hız ve kaynak gösterme tablosu |
| 4.9 | (Opsiyonel, en son) Sorgu yeniden yazma: LLM soruyu kanun diline çevirip öyle arar | Zor sette h03, h07 kaçışları çözülüyor mu; golden'ı bozuyor mu |


## Gün 5: Dağıtım ve hazırlık ⬜

| # | İş | Bitti sayılır |
|---|---|---|
| 5.1 | Dockerfile (API + MCP server) | Konteynerde çalışıyor |
| 5.2 | Kubernetes (OrbStack), minimal: Deployment, Service, probe'lar (`/health` hazır, 2.7) | `kubectl get pods` hepsi Running (kısaltıldı) |
| 5.3 | Qdrant için PersistentVolume, ConfigMap/Secret | Manifest taslağı + anlatım, uygulanmıyor (kısaltıldı) |
| 5.4 | HPA ve NetworkPolicy taslağı | Manifest hazır, anlatabiliyorum |
| 5.5 | **README**: sayılar önce, "işe yaramayanlar" bölümü (hibrit, v3 prompt, iyimser golden) ve "bilinçli olarak yapılmayanlar" | 1 dakikada proje anlaşılıyor |
| 5.6 | `SOZLUK.md` son tekrar | Hiçbir terimde takılmıyorum |

---

## Cem'in elle yapacağı işler

- [x] **17 soru** (parafraz 7, cok_madde 5, cevapsiz 5) eklendi. Köken `claude_assisted_reviewed` olarak işlendi (soruları Claude yardımıyla yazdım, ben onayladım).
- [x] `uv run python -m scripts.review_eval --check` ile etiketleri doğrula
- [x] Gün 2'de zor sorular eklendi (`eval/hard.jsonl`, 10 soru; ayrı dosya, golden hash'i korundu)
- [ ] Gün 3 notları: `results/notlar/day3.md`
