# Mevzuat Asistanı: 5 Fazlı Plan

**Hedef:** RAG, MCP/agent ve değerlendirme tekniklerini tek projede gösteren, ölçümlü ve çalışan bir proje.
**Durum işaretleri:** ✅ bitti · 🔄 sırada · ⬜ başlamadı

## Genel bakış

| Faz | Tema | Çıktı | Kapsadığı konular | Durum |
|---|---|---|---|---|
| 1 | RAG temeli | Madde bazlı chunking, bge-m3 + Qdrant, dense arama, 40 soruluk eval seti ve runner | LLM, RAG, vektör DB | ✅ |
| 2 | Arama kalitesi + cevap | BM25 + RRF, reranker, `/ask`, citation doğrulama, prompt v1→v2, zor set, uydurma tuzakları | Prompt sürümleme, halüsinasyon, RAG retrieval eval | ✅ |
| 3 | MCP ve agent | TypeScript MCP server, agent, SQL aracı + guardrail | MCP araç/agent mimarisi, TS/JS, SQL | ✅ |
| 4 | Ölçüm | Answer correctness, faithfulness, citation precision ve answer relevance (LLM-as-a-judge), parçalama stratejisi karşılaştırması, CI regression gate, güven puanı | Retrieval ve generation değerlendirme | 🔄 |
| 5 | Dağıtım + hazırlık | Docker Compose + seed script, `/documents` + `/ingest`, README | Linux/container, REST | ⬜ |

## Akış (hedef mimari)

```
Soru → /ask (FastAPI)
        └─ Arama: dense (varsayılan) · bm25 · hybrid (RRF) · *_rerank (top 20 → top 5)
             → Qwen (prompt v2) → Cevap + [K1]..[K5] kaynaklar
             → Citation doğrulama (kodla) + atıf doğrulama (LLM hakem, 4.4) + güven puanı (4.9)
Agent (MCP client) ──→ MCP server (TS): search_mevzuat · get_madde · query_db (sadece SELECT)
Belge yükleme: /ingest (5.7) → seçilen parçalama stratejisi (4.6) → dense + BM25 indeksi
```

---

## Faz 1: RAG temeli ✅

- [x] Proje iskeleti: `uv`, `pyproject.toml`, `docker-compose.yml` (Qdrant v1.20.0)
- [x] Ollama: `bge-m3` (embedding), `qwen2.5:7b-instruct` (LLM)
- [x] Madde bazlı chunking (`app/text.py`), Türkçe büyük/küçük harf
- [x] Deterministik ID (uuid5) + `occurrence` ile 16 çakışmanın düzeltilmesi
- [x] Ingestion: 4 kanun → **951 parça** (4734: 213, 4982: 36, 657: 643, 6698: 59)
- [x] Dense arama CLI (`scripts/search.py`)
- [x] 6 birim test
- [x] Eval: 23 taslak soru → elle gözden geçirme → `eval/golden.jsonl`
- [x] İlk ölçüm (23 soru): tek_madde R@5 1.00, kelime_kesin R@5 0.88 (sorular kolay, iyimser)
- [x] Eval 40 soruya çıkarıldı (+17: parafraz 7, cok_madde 5, cevapsız 5), eval runner ve kategori/köken bazlı rapor (`results/phase1_dense/rapor.md`)
- [x] 40 soruluk ölçüm: TOPLAM R@5 0.97, R@10 1.00, MRR 0.93 (R@1 0.81; cok_madde R@1 en fazla 0.50)

**Bulgular:** k07 doğru madde 10. sırada · PDF dipnotları parçaları kirletiyor · Dense arama beklenenden iyi, golden set fazla kolay olabilir (Faz 2'de zor soru eklemeyi düşün).

## Faz 2: Arama kalitesi + cevap üretimi ✅

| # | İş | Bitti sayılır |
|---|---|---|
| 2.0 ✅ | Golden sete birkaç **zor soru** ekle (dense'in zorlanacağı, kelime örtüşmesi düşük) | Skorlar iyimser mi, ölçüldü. **Evet, iyimser:** ayrı 10 soruluk zor sette (`eval/hard.jsonl`) dense R@5 0.97 → 0.70, R@1 0.84 → 0.45; reranker zor sette yardım etti (R@5 0.80). Cevapta 10 sorudan 2'si tam doğru; h02 yanlış ama citation kontrolü temiz (içerik doğruluğu Faz 4.4) |
| 2.1 ✅ | Dipnot temizliği (chunker) | 657 M102 ve 4734 M19 parçaları temiz, Recall değişimi ölçüldü. **Sonuç:** R@1 0.81 → 0.84 |
| 2.2 ✅ | BM25 + dense + **RRF** hibrit arama | k07 ve k02'nin sırası öncesi/sonrası tabloda. **Sonuç:** hibrit dense'ten kötü (R@5 0.81 / 0.97), varsayılan dense kaldı |
| 2.3 ✅ | **bge-reranker-v2-m3** (top 20 → top 5) | Reranker'lı/reranker'sız Recall@5 ve MRR. **Sonuç:** R@5 0.97 → 1.00 (k07 çözüldü) ama R@1 0.84 → 0.77, soru başına +2 sn. Varsayılan dense kaldı, cevap doğruluğuyla tekrar karşılaştırılacak |
| 2.4 ✅ | Cevap üretimi (Qwen + `prompts/answer/v1.yaml`) | Soru → kaynaklı cevap. `scripts/ask.py`, bağlam madde bazında [1]-[5]. **İlk deneme (5 soru):** t09, p01 doğru; n03, n04 doğru ret; c01'de model [11], [13] yazdı: bağlam numarası yerine **madde numarası** (2.5 ve v2 için örnek). Üretim ~8-20 sn |
| 2.5 ✅ | **Citation doğrulama** + cevap eval'i | Uydurma `[7]` yakalanıyor, testi var. `app/citations.py`, `scripts/run_answers.py` → `results/phase2_answers_dense_v1/`: bağlam dışı numara ve atıfsız cevap = hata; atıfsız madde anma ve bağlamda olmayan madde = uyarı. **40 soru (dense, v1):** 32 cevabın 2'sinde kesin hata (c01 `[11]`, t12 `[11a]`: madde numarası bağlam numarası sanılmış), 32/32 cevap beklenen maddeye atıf yapıyor. temperature 0 + seed tam determinizm vermedi (önbellek durumuna göre çıktı değişiyor) |
| 2.6 ✅ | "Bilmiyorum" davranışı | Cevapsız soru reddediliyor. Golden: 5/5 doğru ret. **Uydurma tuzakları** (`eval/traps.jsonl`, 8 soru, kanun diliyle sorulan ama kanunun rakam vermediği): v1/v2/v3'te 24 cevapta **0 uydurma**. Ölçüm düzeltmesi: ret cümlesiyle başlayan atıflı cevap = gerekçeli ret (çelişkili değil). Kalan zayıflık aşırı temkin: kanun rakamsız cevap verdiğinde (u07 "en kısa sürede") ve p04'te model reddediyor |
| 2.7 ✅ | FastAPI: `/ask`, `/search`, `/health`, `/metrics` | `curl` ile çalışıyor. `app/api.py`: Pydantic girdi doğrulama (yol hilelerine kapalı, hatalı girdi 422), bağımlılık hatası 503, `/health` Ollama ve Qdrant'ı ayrı ayrı kontrol ediyor, `/metrics` Prometheus formatında (aşama süreleri, ret/çelişkili/citation hatası sayaçları). 13 test, servisler sahte |
| 2.8 ✅ | Prompt **v2** + değişiklik notu | v1 / v2 aynı sette karşılaştırıldı. **Sonuç:** citation hatası 2 → 0 (`[K1]` etiketiyle; sadece kural yetmedi), yanlış ret (model) 2 → 1, ama yeni hata: 3 çelişkili cevap (atıf + ret cümlesi). **v3** ("ya cevap ya ret") geri gitti: çelişkili 0 ama yanlış ret 1 → 4, citation hatası 0 → 2. En iyisi v2: varsayılan yapıldı, çelişkili cevap kodda uyarıyla gösteriliyor |


## Kapsam kararı (Faz 2 sonu, 2026-12-02)

Kalan süre kısıtlı. Faz 3-5 öncelik sırasına göre kısaltıldı. Ölçüt: işin projenin bir başlığını (MCP/agent, SQL, güvenlik, değerlendirme, container) **ölçülmüş** olarak gösterip göstermediği ve süresi.

- **Kesin yapılacak:** 3.1, 3.3, 3.4, 3.5, 4.4, 4.6, 4.7, 4.9, 5.1, 5.5, 5.7
- **Kısaltıldı:** 3.2 (önce stdio, HTTP vakit kalırsa)
- **Bilinçli olarak yapılmıyor** (gerekçesiyle, aşağıda [Kesilenler ⛔](#kesilenler-))
- **Süre daralırsa çıkarma sırası:** en son 3.2. 4.4 ve 3.4'e dokunulmaz.

## Faz 3: MCP, agent, SQL ✅

| # | İş | Bitti sayılır |
|---|---|---|
| 3.1 ✅ | TypeScript MCP server (`search_mevzuat`, `get_madde`) | MCP Inspector ile araçlar görünüyor. `mcp/`: Python API'sine ince katman (arama tek yerde), API'ye `GET /madde` eklendi. Araçlar salt-okunur işaretli, API kapalıysa `isError` ile anlaşılır hata. Sayı olarak gelen `kanun`/`madde` kabul ediliyor (Inspector CLI ve LLM'ler numarayı sayı gönderiyor). 6 protokol testi (bellek içi transport, sahte fetch) |
| 3.2 ✅ | Transport: **stdio**; Streamable HTTP vakit kalırsa | stdio ile çalışıyor (`npm run smoke`: sunucu alt süreç, gerçek API, gerçek veri). HTTP yapılmadı, farkı SOZLUK 6'da |
| 3.3 ✅ | SQL aracı `query_db` (SQLite/PostgreSQL) | Sadece SELECT, salt-okunur kullanıcı. SQLite (`data/mevzuat.db`, `scripts/build_db.py`): `kanunlar` (kabul tarihi), `maddeler` (tür, numara, uzunluk, mülga). Salt-okunur kullanıcının karşılığı `mode=ro` + `query_only` + yetkilendirici. API `POST /sql`, MCP `query_db` (şema araç açıklamasında, Python şemasıyla uyumu testli). Mülga tespiti kural tabanlı: '(Mülga:' ile başlayan kısa madde; 657'de 74 |
| 3.4 ✅ | SQL guardrail testleri | `DROP`, `;` zincirleme, yorum hileleri reddediliyor. Ayrıca metin kontrolünü geçen `WITH ... DELETE` ve `load_extension` motor seviyesinde, sonsuz özyinelemeli CTE süre sınırında duruyor. Yetkilendirici ve salt-okunur bağlantının her biri diğeri kapatılarak ayrı test edildi |
| 3.5 ✅ | Agent: MCP üzerinden araç seçip çağırıyor | "4734'te kaç madde var + 21. madde ne diyor?" tipi çok adımlı soru. `mcp/src/agent.ts`: MCP istemcisi + Qwen tool calling, araç hatası modele geri verilir, iç içe argüman onarımı (`repairArgs`), adım sınırı. 8 soruluk set (`eval/agent.jsonl`): agent-v1 5/8 → agent-v2 araç 8/8, tam bilgi 6/8. Kalan hatalar: çok parçalı cevapta bir parçayı unutma (a01), JOIN yerine yanlış SQL düzeltmesi (a04). Arayüzde Agent sekmesi: araç adımları canlı görünür, eval sorularında araç/bilgi kontrolü |


## Faz 4: Ölçüm 🔄

**Sıra (2026-12-11 kararı):** önce LLM hakemine bağlı olmayanlar, sonra hakem v2, en son hakeme dayanan güven puanı.

1. 4.7 CI regression gate ✅
2. 4.6 parçalama karşılaştırmasının retrieval kısmı (Recall@k, MRR); generation kısmı hakem v2'den sonra
3. 4.4 hakem prompt v2 + human evaluation → 4.4 ✅
4. 4.9 güven puanı (citation coverage ve completeness hakeme dayanıyor, bu yüzden v2'den sonra)

| # | İş | Bitti sayılır |
|---|---|---|
| 4.0 | ✅ **Yeni golden set (100 soru, internet kaynaklı):** KVKK Kurumu'nun *100 Soruda KVKK* kitapçığı, 657 eğitim testi ve memurlar.net izin listesi; eski set `golden_v1.jsonl` | Beş arama yöntemi ve cevap eval'i yeni setle koşuldu (`results/phase4_g100_*`) |
| 4.1 | ✅ **17 ek soru** (parafraz 7, cok_madde 5, cevapsiz 5) | `golden.jsonl` 40 soru (Faz 1'de yapıldı) |
| 4.2 | ✅ Eval runner: Recall@k, MRR, kategori bazlı | Tek komutla rapor (Faz 1'de yapıldı; Faz 2-4'te yeni retriever'larla çalıştırılacak) |
| 4.3 | ✅ Köken bazlı rapor (`llm_draft_reviewed` / `claude_assisted_reviewed`) | Sızıntı payı sayıyla görünüyor (Faz 1'de yapıldı) |
| 4.4 🔄 | **Generation kalitesi, LLM-as-a-judge** (kendi puanlayıcılar): (1) **answer correctness**: cevap golden `answer_hint` (reference answer) ile karşılaştırılır; (2) **faithfulness**: cevaptaki her iddia bağlamda var mı; (3) **citation precision**: her iddia + `[K]` çifti için kaynak iddiayı gerçekten destekliyor mu; (4, v2) **answer relevance**: cevap soruya mı cevap veriyor. Aynı atıf kontrolü `/ask`'te de çalışır: desteklenmeyen atıf kullanıcıya uyarı olarak gösterilir | Golden + zor set için ayrı skorlar, kategori bazlı ve retrieval skorlarından ayrı raporlanıyor. Hakem cevaplayan modelden farklı ve daha büyük (aynı modelin kendini puanlaması yanlı); hakem kararları 10 soruda elle kontrol edildi (human evaluation, human-judge agreement). Her pipeline değişikliğinde tek komutla yeniden koşuluyor. **Öncelik 1:** Faz 2'de h02 yanlış olduğu halde tüm kod kontrollerinden temiz geçti. **Sonuç (hakem v1):** hakem `qwen2.5:14b-instruct` (cevaplayandan büyük, aynı aile). h02 yanlış bulundu. Golden'da answer correctness 0.68 (cevaplananda 0.79), faithfulness 0.92, citation precision 0.87; zor sette 0.25 / 0.75 / 0.88. `/ask` `verify_citations` ile çalışıyor. **Not:** hakem v1'de leniency bias var; golden answer correctness 0.68 bir üst sınır. v1'in "kısmen" tanımı ("önemli bir parça eksik ya da yanlış") ana hükmü ters cevapları da 0.5 sayıyor (dm46 evet/hayır ters, dm25 yanlış ceza türü, kv05 konu dışı); faithfulness konu dışı cevaba 1.00 vermiş (kv05). **Kalan:** prompt v2 (incorrect = ana hüküm yanlış ya da konu dışı; yeni boyut answer relevance), v1 ile aynı 100 cevapta karşılaştırma, human evaluation yeni bir 10'luk örnekle. v2 ve human evaluation 4.9'dan önce |
| 4.5 ⛔ | ~~Model karşılaştırması: Qwen2.5 · Llama 3.1 8B~~ | Kesildi, gerekçe aşağıda [Kesilenler](#kesilenler-) |
| 4.6 🔄 | **Parçalama stratejisi karşılaştırması**, üç strateji değiştirilebilir: (1) sabit boyut + örtüşme (baz çizgisi), (2) yapıya duyarlı: madde bazlı (mevcut), (3) anlamsal: ardışık cümlelerin embedding benzerliği düşünce bölünür. Her strateji ayrı koleksiyon; her parçada strateji adı ve kapsadığı madde(ler) metadata'da | Aynı eval (Recall@k, MRR ve 4.4 cevap metrikleri) üç stratejide koşuldu; hangi stratejinin hangi metrikte kazandığını gösteren rapor. Eval etiketleri madde düzeyinde: birden çok maddeyi kapsayan parça, kapsadığı her madde için isabet sayılır. **Sonuç (retrieval kısmı):** `app/chunking.py`, koleksiyonlar `mevzuat_fixed` (800 karakter, 160 örtüşme, 1102 parça) ve `mevzuat_semantic` (cümle embedding'i, 75. yüzdelikte bölme, 788 parça); madde 878 parça. Parça boyutları yakın tutuldu (medyan 795 / 856 / 826 karakter). 100 soruda dense R@5: sabit 0.955, anlamsal 0.940, madde 0.925; BM25 ve hibritte de sabit önde, dense + reranker'da sabit ve madde 0.985. **Ama sabitin üstünlüğü kural kaynaklı:** sabit parça ortalama 1.47 madde kapsıyor, ilk 5 sırada 7.4 madde (madde stratejisinde 5); yalnızca parçanın ilk maddesi sayılırsa sabit dense R@5 0.78'e düşüyor. Eski 40 soruluk sette (R@1 0.84 / 0.73 / 0.69) ve zor sette (MRR 0.61 / 0.45 / 0.55) madde önde. Karar: retrieval tek başına kazananı belirlemiyor; madde varsayılan kalıyor. **Kalan:** generation kısmı (hakem v2'den sonra): sabit parçada doğru madde bağlama giriyor mu, citation precision düşüyor mu |
| 4.7 ✅ | **CI regresyon kapısı:** her pull request'te GitHub Actions eval'i çalıştırır; Recall@10 referans sonuca göre 1 sorudan (0.01) fazla düşerse PR başarısız olur. Workflow içinde Qdrant servis konteyneri ve Ollama (`bge-m3`) ayağa kalkar, korpus indekslenir, golden set koşulur, sonuç referansla karşılaştırılır. Soru seti dosyası versiyonlu (hash). Korpus PDF'leri repoya eklendi (kamuya açık, ~3 MB) | Kapı bağlı ve **kasten kötü bir değişiklikle kırıldığı gösterildi** (örnek PR: kırmızı CI). Karşılaştırma raporu PR'da görünüyor. Not: 35 cevaplı soruda tek soru ≈ 0.03, yani tek bir sorunun kaçması bile kapıyı kırar. **Sonuç:** `.github/workflows/retrieval-gate.yml` + `scripts/ci_gate.py` (7 test). Aramayı etkileyen dosyalar değişince korpus CI'da sıfırdan indekslenir (Qdrant servis konteyneri, Ollama Docker'da, `bge-m3` önbellekte), 100 soru dense ile koşulur, Recall@10 `eval/ci_baseline.json` ile karşılaştırılır; en çok 1 soruluk düşüşe izin var (100 soruda 1 soru = 0.01, ortam farkı tek soruyu oynatabilir). Referans CI'ın kendi sonucu: Recall@10 0.965, R@5 0.925, MRR 0.841; yerel sonuçla aynı (yalnızca kv05'in sırası 8 → 7). PDF'ler repoya alındı. **Kasten kötü değişiklik** (parçayı embed etmeden önce 200 karakterde kesmek) kapıyı kırdı: Recall@10 0.965 → 0.825 (14 soru), rapor PR yorumunda, düşen 15 soru id'siyle listelendi ([demo PR](https://github.com/CemTitor/turkish-legal-rag-eval/pull/1), merge edilmeden kapatıldı). CI süresi ~17 dk, çoğu CPU'da indeksleme. Ayrıca `tests.yml`: her push/PR'da pytest + TypeScript testleri |
| 4.8 ⛔ | ~~nDCG@k~~ | Denendi, kaldırıldı; gerekçe aşağıda [Kesilenler](#kesilenler-) |
| 4.9 | **Güven puanı** (composite confidence score), her cevapla birlikte döner: (1) **retrieval confidence**: üst parçaların alaka skoru (dense benzerliği / reranker skoru); (2) **citation coverage**: iddiaların yüzde kaçının doğrulanmış atfı var (4.4 hakemi); (3) **answer completeness**: sorunun tüm parçaları cevaplandı mı (4.4 hakemi). Retrieval confidence eşiğin altındaysa model cevap üretmez (**abstention**): ne bulunduğu, ne bulunamadığı ve elle bakılacak maddeler yapılandırılmış olarak döner | `/ask` yanıtında ve Soru sor ekranında boyut boyut görünüyor. Eşik golden'la değil ayrı bir setle seçildi (test setine göre ayar olmasın); cevapsız sorularda ret oranı ve cevaplı sorularda yanlış ret oranı eşikle birlikte raporlandı |


## Kesilenler ⛔

Bilinçli olarak yapılmayan işler, gerekçesiyle.

| # | İş | Gerekçe | Karar |
|---|---|---|---|
| 4.5 | Model karşılaştırması (Qwen2.5 · Llama 3.1 8B) | Projenin hedeflediği iki kapsamda (retrieval eval ve hibrit aramalı RAG pipeline'ı) model karşılaştırması yok. Her model GB'larca indirme ve 100 soruda uzun eval demek; süre ölçülmüş işlere (4.6, 4.7, 4.9) daha iyi harcanır. Agent'ın kalan iki hatasının (a01, a04) 7B sınırı olup olmadığı açık soru olarak kalıyor | 2026-12-11 |
| 4.8 | nDCG@k (eval runner'a) | Denendi ve ölçüldü (16 çalıştırma, kayıtlı sıralardan), sonra kaldırıldı: bu sette Recall@k ve MRR'a ek bilgi vermedi. Soruların 96/100'ü tek maddelik; tek maddeli soruda nDCG, MRR'ın yumuşak hali (2. sıra MRR'da 0.5, nDCG'de 0.63) ve yöntem sıralaması hiç değişmedi (100 soruda dense + reranker yine en iyi, nDCG@10 0.92). Tek fark çok maddeli sorulardaydı (eski set cok_madde, dense: MRR 1.00, nDCG@10 0.95) ama bunlar 4-5 soru ve hiçbir kararı değiştirmedi. Çok maddeli soru sayısı artarsa yeniden değerlendirilir | 2026-12-11 |

## Faz 5: Dağıtım ve hazırlık ⬜

| # | İş | Bitti sayılır |
|---|---|---|
| 5.1 | **Docker Compose:** API, Qdrant ve Streamlit arayüzü tek komutla ayağa kalkar (Ollama host'ta). **Seed script** korpusu indirip indeksler: inceleyen kişi `docker compose up` ve tek komutla sistemi deneyebilir | Temiz bir makinede `docker compose up` + seed ile `/ask` ve arayüz çalışıyor; README'de adımlar |
| 5.5 | **README**: sayılar önce, "işe yaramayanlar" bölümü (hibrit, v3 prompt, iyimser golden) ve "bilinçli olarak yapılmayanlar" | 1 dakikada proje anlaşılıyor |
| 5.6 | `SOZLUK.md` son tekrar | Hiçbir terimde takılmıyorum |
| 5.7 | API: `GET /documents` (indeksli kanunlar, parça sayısı, koleksiyon) ve `POST /ingest` (yeni PDF/TXT/MD yükler, seçilen stratejiyle parçalayıp indeksler; dense ve BM25 indeksi birlikte güncellenir) | Belge yükleme komut satırı dışında API'den de yapılabiliyor; OpenAPI sayfasında görünüyor, testli |

---

## Cem'in elle yapacağı işler

- [x] **17 soru** (parafraz 7, cok_madde 5, cevapsiz 5) eklendi. Köken `claude_assisted_reviewed` olarak işlendi (soruları Claude yardımıyla yazdım, ben onayladım).
- [x] `uv run python -m scripts.review_eval --check` ile etiketleri doğrula
- [x] Faz 2'de zor sorular eklendi (`eval/hard.jsonl`, 10 soru; ayrı dosya, golden hash'i korundu)
- [ ] Faz 3 notları: `results/notlar/phase3.md`
