# Sonuçlar: Her adım neye katkı sağladı?

Her faz sonunda aynı soru setiyle ölçüm yapılır ve buraya bir satır eklenir. Amaç, hangi tekniğin (BM25, RRF, reranker, prompt v2, model değişikliği...) sonucu **ne kadar** değiştirdiğini sayıyla görmek.

## Nasıl çalıştırılır

```bash
uv run python -m scripts.run_eval --name phase1_dense --retriever dense
```

Reranker'lı yöntemler (`dense_rerank`, `hybrid_rerank`) torch gerektirir, ayrı grupla çalıştırılır:

```bash
HF_HUB_OFFLINE=1 uv run --group rerank python -m scripts.run_eval --name phase2_dense_rerank_clean --retriever dense_rerank --collection mevzuat_clean
```

Her çalıştırma `results/<ad>/` altına üç dosya yazar:

| Dosya | İçerik |
|---|---|
| `rapor.md` | Kategori tablosu, 1. sırada olmayan sorular (tamamen üretilir, her çalıştırmada yeniden yazılır) |
| `metrics.json` | Özet sayılar (aşağıdaki tabloya buradan kopyalanır) |
| `per_question.jsonl` | Her sorunun sırası ve ilk 5 sonucu (ayrıntılı inceleme için) |

Varsayılan koleksiyon `.env`'deki `COLLECTION` (şu an `mevzuat_clean`, dipnotsuz). Faz 1'i tekrar etmek için `--collection mevzuat`.

### Cevap kalitesi eval'i

```bash
uv run python -m scripts.run_answers --name phase2_answers_dense_v1                 # 40 soru, ~12 dk
uv run python -m scripts.run_answers --name deneme --only t09,c01,n03              # hızlı deneme
uv run python -m scripts.run_answers --name phase2_traps_dense_v2 --questions eval/traps.jsonl   # uydurma tuzakları, 8 soru
uv run python -m scripts.run_eval --name phase2_hard_dense --questions eval/hard.jsonl            # zor sorular, arama
uv run python -m scripts.run_answers --name phase2_hard_answers_dense_v2 --questions eval/hard.jsonl
```

`results/<ad>/` altına `rapor.md`, `metrics.json`, `answers.jsonl` (her sorunun cevabı, bağlamı, atıfları) yazar.

### LLM hakem (Faz 4.4)

```bash
uv run python -m scripts.run_judge --answers phase4_g100_answers_dense_v2          # 100 soru, ~78 dk
uv run python -m scripts.run_judge --answers phase2_hard_answers_dense_v2 --only h02 # deneme, dosya yazmaz
```

Bir cevap çalıştırmasının (`answers.jsonl`) üstüne koşar; bağlamı aynı arama ayarlarıyla yeniden kurar ve farklıysa `context_mismatch` olarak işaretler. Aynı klasöre `judge.jsonl` (soru başına karar ve iddialar), `judge_metrics.json` ve `judge_rapor.md` (kategori/köken tabloları, yanlış ve kısmi cevaplar, desteklenmeyen atıflar, 10 kararlık elle kontrol listesi) yazar.

### Parçalama karşılaştırması (Faz 4.6, retrieval)

```bash
uv run python -m scripts.ingest --strategy fixed --collection mevzuat_fixed
uv run python -m scripts.ingest --strategy semantic --collection mevzuat_semantic   # cümleleri embed eder, ~2 dk
uv run python -m scripts.run_eval --name phase4_g100_chunk_fixed_dense --retriever dense --collection mevzuat_fixed
```

| 100 soru | R@1 | R@5 | R@10 | MRR |
|---|---|---|---|---|
| dense, madde (mevcut) | 0.740 | 0.925 | 0.965 | 0.841 |
| dense, sabit boyut | 0.755 | 0.955 | 0.980 | 0.846 |
| dense, anlamsal | 0.725 | 0.940 | 0.970 | 0.826 |
| BM25, madde / sabit / anlamsal | 0.50 / 0.60 / 0.56 | 0.80 / 0.84 / 0.83 | 0.87 / 0.90 / 0.88 | 0.64 / 0.72 / 0.68 |
| hibrit, madde / sabit / anlamsal | 0.64 / 0.75 / 0.68 | 0.90 / 0.95 / 0.89 | 0.95 / 0.97 / 0.94 | 0.77 / 0.84 / 0.78 |
| dense + reranker, madde / sabit / anlamsal | 0.82 / 0.85 / 0.83 | 0.985 / 0.985 / 0.96 | 0.99 / 0.99 / 0.97 | 0.90 / 0.92 / 0.89 |

Dense, diğer setler: eski 40 soru R@1 0.84 / 0.73 / 0.69, MRR 0.95 / 0.86 / 0.81; zor set (10) MRR 0.61 / 0.45 / 0.55 (madde / sabit / anlamsal).

- **Kural:** sabit ve anlamsal parça birden çok maddeyi kapsayabilir. Parça bir maddeyle en az 100 karakter (madde daha kısaysa tamamı) örtüşüyorsa o maddeyi kapsar ve her biri için isabet sayılır; parça tek sıra sayılır. Madde parçalarında sonuçlar eskisiyle birebir aynı (sıralar kontrol edildi).
- **Bu kural sabit parçayı kayırıyor:** ilk 5 parça madde stratejisinde 5 madde, sabitte 7.4, anlamsalda 8.2 madde kapsıyor. Sabitin dense isabetlerinin 67/152'si parçanın ilk maddesi dışındaki bir maddeden. Yalnızca ilk madde sayılırsa dense R@5 sabitte 0.78, anlamsalda 0.74. Gerçek değer bu iki uç arasında; hangisine yakın olduğunu cevap tarafı gösterecek (doğru hüküm bağlama girdi mi).
- **Boyut adil tutuldu:** medyan parça 826 (madde) / 795 (sabit) / 856 (anlamsal) karakter; ilk 5 parçanın metni 5033 / 3974 / 5082 karakter. Anlamsal bölme eşiği (75. yüzdelik) recall'a bakmadan, parça boyutu madde stratejisine yakın olsun diye seçildi.
- **Karar:** retrieval sonuçları kazananı belirlemiyor; madde varsayılan kalıyor (kesin `MADDE X` atıfı da ancak onunla mümkün). Generation kısmı hakem v2'den sonra.

### CI regression gate (Faz 4.7)

Her PR'da (ve main'e push'ta) aramayı etkileyen bir dosya değiştiyse (`app/text.py`, `embed.py`, `retrieval.py`, `config.py`, ingest, run_eval, ci_gate, golden set, PDF'ler, bağımlılıklar) GitHub Actions korpusu sıfırdan indeksler, 100 soruyu dense ile koşar ve `scripts/ci_gate.py` ile `eval/ci_baseline.json`'a karşılaştırır.

- **Kural:** Recall@10 referansa göre **1 sorudan fazla** düşerse kırmızı. Çok maddeli sorudaki yarım kayıp yarım soru sayılır.
- **Rapor:** PR'a yorum ve job summary: metrik tablosu, düşen ve yükselen sorular id'leriyle.
- **Karşılaştırılamaz durum:** soru seti hash'i, arama yöntemi ya da koleksiyon referanstakinden farklıysa kapı karşılaştırma yapmadan kırılır ve "referansı güncelle" der.
- **Referans neden CI'ın sonucu:** embedding CI'da CPU'da, geliştirmede GPU'da (Metal) hesaplanıyor. İlk CI sonucu yerel sonuçla aynı çıktı (100 sorudan yalnızca kv05'in sırası 8 → 7), ama referans yine de CI'dan alınır.
- **Kanıt:** [demo PR](https://github.com/CemTitor/turkish-legal-rag-eval/pull/1): parçayı 200 karakterde kesen değişiklik Recall@10'u 0.965 → 0.825 düşürdü (14 soru), kapı kırıldı.

Referansı bilerek güncellemek (soru seti ya da parçalama değiştiyse): workflow'u GitHub'da elle çalıştır (Actions → retrieval-gate → Run workflow, ilgili dalda), sonra

```bash
gh run download <run-id> -n ci_dense -D results/ci_dense
uv run python -m scripts.ci_gate --run ci_dense --write-baseline   # eval/ci_baseline.json
```

ve değişikliğin nedenini commit mesajına yaz.

### Notlar

Notlar çalıştırma başına değil **faz başına** tek dosyada: `results/notlar/phase1.md`, `results/notlar/phase2.md`, ... Faz sonunda o fazın bütün çalıştırmaları için bir kez yazılır.

## Arayüzden görmek

```bash
uv run --group ui streamlit run ui/app.py
```

Sonuçları tablo olarak gezmek, günleri karşılaştırmak, arama denemek ve eval çalıştırmak için. Aynı dosyaları okur, yeni bir veri üretmez. Qdrant ve Ollama kapalıysa sadece Arama sekmesi hata verir, diğer sekmeler çalışır.

## Karşılaştırma tablosu

**Kural:** Satırları sadece **aynı soru setiyle** (aynı hash) karşılaştır. Soru seti değişirse eski yapılandırmalar yeni setle tekrar çalıştırılır ve tablo yeniden kurulur.

### Yeni golden set (Faz 4.0, `eval/golden.jsonl`, 100 soru, hash `7159cb6dd5`)

Sorular internetteki hazır soru-cevap kaynaklarından alındı, sistemi bilen biri tarafından yazılmadı: KVKK için Kişisel Verileri Koruma Kurumu'nun *100 Soruda KVKK* kitapçığı (53 soru, 3'ü iki sorunun birleşimi), 657 için Akdeniz Üniversitesi hizmet içi eğitim testi (37) ve memurlar.net izin listesi (10). Cevaplar kanun metnine göre yeniden yazıldı, her sorunun beklenen maddesi metinle kontrol edildi. Hepsi cevaplı (cevapsız soru yok; ret ölçümü için `golden_v1` ve `traps` duruyor). Aşağıdaki tablolar eski 40 soruluk setle (`golden_v1`, hash `c7866ff604`) **karşılaştırılamaz**.

| Yöntem | R@1 | R@5 | R@10 | MRR | KVKK R@5 (53) | 657 R@5 (47) |
|---|---|---|---|---|---|---|
| `phase4_g100_dense` | 0.74 | 0.93 | 0.97 | 0.84 | 0.90 | 0.96 |
| `phase4_g100_bm25` | 0.50 | 0.80 | 0.87 | 0.64 | 0.75 | 0.85 |
| `phase4_g100_hybrid` | 0.64 | 0.90 | 0.95 | 0.77 | 0.86 | 0.94 |
| `phase4_g100_dense_rerank` | **0.82** | **0.98** | **0.99** | **0.90** | 0.97 | 1.00 |
| `phase4_g100_hybrid_rerank` | **0.82** | 0.97 | 0.98 | 0.89 | 0.95 | 1.00 |

| Cevap (`phase4_g100_answers_dense_v2`, dense + prompt v2) | Sonuç |
|---|---|
| Cevap verdi | 87 / 100 |
| Yanlış ret | 13: model 9 (madde bağlamdaydı), arama 4 |
| Çelişkili (cevap + ret cümlesi) | 6 |
| Citation hatası / uyarısı | 7 / 87, 15 / 87 |
| Beklenen maddeye atıf | 68 / 87 |

- **Sıralama eski setle aynı:** dense > hibrit > BM25; reranker en iyisi. Hibrit yine dense'i geçmedi.
- **BM25'in KVKK'daki zayıflığı kısaltmadan:** soruların çoğu "KVKK" diyor, kanun metninde bu kısaltma hiç geçmiyor. BM25 bu sorularda maddeyi ilk 10'da bile bulamıyor (kv03, kv04, kv23).
- **Hiçbir yöntemin bulamadığı soru:** kv01 "KVKK ne zaman yürürlüğe girdi?" Cevap yürürlük maddesinde (MADDE 32) ve kanunun giriş bilgisinde; ikisi de ilk 10'a girmiyor.
- **Cevapta asıl sorun model reddi:** 9 soruda doğru madde bağlamdaydı ama model "bulunamadı" dedi (ör. "Memur evlenince kaç gün izin alır?", "Kullanılmayan yıllık izin devreder mi?"). Eski sette bu sayı 2/35 idi; 100 soruda 9. Citation hatası da eski setteki 0'dan 7'ye çıktı. Daha büyük ve dışarıdan gelen set, prompt v2'nin zayıflıklarını görünür kıldı.

### Arama kalitesi, eski set (`golden_v1`, 40 soru, cevapsız sorular hariç)

| Faz | Çalıştırma | Ne eklendi | Soru / hash | R@1 | R@5 | MRR | tek_madde R@5 | kelime_kesin R@5 | parafraz R@5 | cok_madde R@5 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `phase1_dense` | Madde bazlı chunk + bge-m3 dense | 40 / `c7866ff604` | 0.81 | 0.97 | 0.93 | 1.00 | 0.88 | 1.00 | 1.00 |
| 2 | `phase2_dense_clean` | + dipnot temizliği (koleksiyon `mevzuat_clean`) | 40 / `c7866ff604` | **0.84** | 0.97 | **0.94** | 1.00 | 0.88 | 1.00 | 1.00 |
| 2 | `phase2_bm25_clean` | Sadece BM25 (karşılaştırma için) | 40 / `c7866ff604` | 0.39 | 0.64 | 0.54 | 0.93 | 0.62 | 0.29 | 0.30 |
| 2 | `phase2_hybrid_clean` | dense + BM25, RRF (k=60) | 40 / `c7866ff604` | 0.56 | 0.81 | 0.70 | 1.00 | 0.88 | 0.57 | 0.50 |
| 2 | `phase2_dense_rerank_clean` | dense top 20 → bge-reranker-v2-m3 | 40 / `c7866ff604` | 0.77 | **1.00** | 0.91 | 1.00 | **1.00** | 1.00 | 1.00 |
| 2 | `phase2_hybrid_rerank_clean` | hibrit top 20 → bge-reranker-v2-m3 | 40 / `c7866ff604` | 0.77 | 0.99 | 0.91 | 1.00 | 1.00 | 1.00 | 0.90 |

### Zor sorular (Faz 2.0, `eval/hard.jsonl`, ayrı set)

10 soru, günlük dil ya da senaryo, kanun terimi yok (ör. "kayınpederi vefat eden memur" ↔ "eşinin babasının ölümü"). Daha önce sorulmamış maddeler. Golden'dan ayrı dosya: golden hash'i değişmedi, bu tablo yukarıdakiyle aynı ölçekte ama **farklı sette**.

| Çalıştırma | Soru / hash | R@1 | R@5 | MRR | Golden R@5 (karşılaştırma) |
|---|---|---|---|---|---|
| `phase2_hard_dense` | 10 / `e366c55158` | **0.45** | 0.70 | **0.61** | 0.97 |
| `phase2_hard_bm25` | 10 / `e366c55158` | 0.10 | 0.20 | 0.16 | 0.64 |
| `phase2_hard_hybrid` | 10 / `e366c55158` | 0.20 | 0.55 | 0.39 | 0.81 |
| `phase2_hard_dense_rerank` | 10 / `e366c55158` | 0.35 | **0.80** | 0.56 | 1.00 |
| `phase2_hard_hybrid_rerank` | 10 / `e366c55158` | 0.35 | **0.80** | 0.56 | 0.99 |

İlk 23 soruluk ölçüm (hash `5ef30cdef9`) `_arsiv/phase1_dense_23soru/` altında duruyor. Soru seti değiştiği için yukarıdaki tabloyla karşılaştırılmaz.

### Faz 2 bulguları (arama)

- **Dipnot temizliği işe yaradı, ama az:** R@1 0.81 → 0.84, MRR 0.93 → 0.94. 951 parça 878'e indi, medyan parça 1062 → 826 karakter. 657'nin metninin %16'sı dipnottu.
- **BM25 tek başına zayıf:** R@5 0.64. Parafraz (0.29) ve çok madde (0.30) sorularında kelime örtüşmesi düşük, beklenen sonuç.
- **Hibrit (RRF) dense'ten kötü çıktı:** R@5 0.97 → 0.81. RRF iki listeye eşit ağırlık verir. Listelerden biri (BM25) çok daha zayıfsa iyi listeyi aşağı çeker. "Hibrit her zaman daha iyidir" varsayımı bu veri setinde tutmadı.
- **k07 hâlâ çözülmedi:** BM25'te M19 1. sırada, çünkü kısa ve sorudaki kurum adını birebir içeriyor. Doğru madde M21 sadece "Kurul" diyor ve uzun olduğu için uzunluk cezası alıyor (BM25 12. sıra).
- **Bilinçli olarak yapılmayan:** RRF ağırlığını ayarlamak. 35 soruda ağırlık ayarlamak test setine göre ayar (overfitting) olur. Sıradaki deneme reranker: soruyu ve parçayı birlikte okuduğu için k07 tipi soruları çözmesi beklenir.
- **Reranker (cross-encoder) iki yönlü etki yaptı:**
  - R@5 0.97 → **1.00**: k07'de doğru madde M21 12. sıradan 5. sıraya çıktı, artık LLM'in göreceği ilk 5'te. kelime_kesin R@5 0.88 → 1.00.
  - Ama R@1 0.84 → 0.77, MRR 0.94 → 0.91. En çok parafraz düştü (R@1 0.86 → 0.57): p01, p06, p07'de doğru madde 1.'den 2.'ye indi. Reranker'ın 1. sıraya koyduğu maddeler komşu maddeler (p01: pazarlık yerine doğrudan temin M22, p07: katılamayacaklar M11 yerine yasak fiiller M58) ya da tanım maddesi (c03: M4).
  - 9 soruda sıra değişti: 3'ü iyileşti (t09, k07, p05), 6'sı kötüleşti, ama hepsi 1 sıra kayma.
  - Hız: dense 40 soruyu ~2 sn'de, reranker'lı ~74 sn'de ölçtü (soru başına ~2 sn ek, MacBook MPS). Ayrıca 2.2 GB model ve torch gerektiriyor.
  - Hibrit + reranker, dense + reranker'a çok yakın (R@5 0.99 / 1.00; cok_madde 0.90 / 1.00): reranker BM25'in zayıf adaylarını büyük ölçüde eliyor, ama hibrit yine bir şey kazandırmıyor.
- **Karar:** Fark 35 soruda 1-2 soruluk, gürültü seviyesinde. Kesin bir kazanç yok. Varsayılan `dense` kalıyor, `dense_rerank` seçenek olarak duruyor. LLM ilk 5'i göreceği için asıl karar cevap üretiminde verilecek: aynı sorularla dense ve dense_rerank'in **cevap doğruluğu** karşılaştırılacak.
- **Faz 2.0, zor sorular: golden skorları iyimsermiş.**
  - Dense R@5 0.97 → **0.70**, R@1 0.84 → 0.45. Golden'daki parafraz soruları tek cümlelik ve kısa; gerçek kullanıcı sorusu gibi senaryo ve günlük dil içerince dense de kaçırıyor.
  - Tamamen kaçan iki soru (ilk 20'de yok): h03 "bütün memurlar anlaşıp işe gitmese" (657 m.26 toplu hareket yasağı; arama izin maddelerini getiriyor) ve h07 "bakanlıktan yeni analiz hazırlamasını isteyebilir miyim" (4982 m.7; soru "bilgi edinme" demiyor, arama 657'ye gidiyor). Sorunun **konusu** kanun diline çevrilmeden bulunamıyor.
  - BM25 burada çöküyor (R@5 0.20): kelime örtüşmesi yok. Hibrit de dense'in altında kalıyor (0.55), golden'daki sonuçla aynı yönde.
  - **Reranker zor sette yardım etti:** R@5 0.70 → 0.80 (h01 7. sıradan 4.'ye). Golden'da ise R@1'i düşürmüştü. Ama 10 soruda bir soru = 0.10; bu tek başına kararı değiştirmeye yetmez. Not: reranker'ın değeri soru zorlaştıkça artıyor olabilir, Faz 4'te daha büyük zor setle bakılacak.
  - Yapılmayan: sorgu genişletme / sorgu yeniden yazma (LLM soruyu kanun diline çevirsin). h03 ve h07 tipi kaçışlar için doğru araç bu olabilir, ama 10 soruya göre ayar olacağı için denenmedi.
- **Varsayılan arama:** `dense` + `mevzuat_clean`.

### Cevap kalitesi (Faz 2'den itibaren)

Kodla ölçülür (`scripts/run_answers.py`). İçerik doğruluğu bu tabloda yok; LLM hakem sonuçları aşağıda (Faz 4.4).

| Faz | Çalıştırma | Arama / model / prompt | Soru / hash | Cevap verdi (35) | Yanlış ret: model / arama | Çelişkili | Citation hatası | Beklenen maddeye atıf | Doğru ret (5) | Ort. üretim |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | `phase2_answers_dense_v1` | dense / qwen2.5:7b / v1 | 40 / `c7866ff604` | 32 | 2 / 1 | 0 | 2 / 32 | 32 / 32 | 5 | 4.4 sn |
| 2 | `phase2_answers_dense_v2` | dense / qwen2.5:7b / **v2** | 40 / `c7866ff604` | 32 | 2 / 1 | **2** | **0 / 32** | 31 / 32 | 5 | 15.9 sn* |
| 2 | `phase2_answers_dense_v3` | dense / qwen2.5:7b / v3 | 40 / `c7866ff604` | 30 | 4 / 1 | 0 | 2 / 30 | 26 / 30 | 5 | 15.2 sn* |

| 2 | `phase2_hard_answers_dense_v2` | dense / qwen2.5:7b / v2 | **zor** 10 / `e366c55158` | 4 / 10 | 3 / 3 | 0 | 0 / 4 | 3 / 4 | – | – |

v2 satırı 2.6'daki ret tanımı düzeltmesinden sonra yeniden puanlandı (33 / 1 / 3 → 32 / 2 / 2, c02; aşağıda).

\* Süreler farklı makine yükünde ölçüldü, karşılaştırılamaz. v1 aynı yükteki ilk çalıştırmasında 16.1 sn idi, yani v2 belirgin şekilde yavaş değil.

### Faz 2 bulguları (cevap)

- **Cevapsız soruların hepsi doğru reddedildi (5/5)**, tuzak sorular dahil (n03 zabıta mühür, n04 nafaka kesintisi).
- **Yanlış ret 3, ama sebepleri farklı:**
  - k07 (arama kaçırdı): doğru madde M21 modele verilen 5 maddede yoktu. Model uydurmak yerine reddetti, bu **doğru davranış**. Sorun aramada.
  - p04, p05 (model kaçırdı): doğru madde bağlamdaydı ama model reddetti. Parafraz sorularda v1 prompt'u fazla temkinli.
- **Citation hatası 2/32:** c01 `[11]`, t12 `[11a]`. İkisi de aynı hata: model madde numarasını (Madde 11) bağlam numarası sanmış. Prompt v2'nin hedefi.
- **Cevap veren 32 sorunun hepsi beklenen maddeye atıf yapıyor.**
- **Prompt v2 (atıf etiketi + ret kuralları):**
  - Hedeflenen hata çözüldü: citation hatası 2 → **0**. c01 ve t12 artık doğru kaynağa atıf yapıyor.
  - Sadece kural yazmak yetmedi. "Madde numarasını köşeli paranteze yazma" kuralı eklenince model bu kez "(Madde 11)" yazıp `[n]`'yi atladı ya da yine `[13]` yazdı. Çözüm yapısaldı: kaynak etiketi `[1]` yerine `[K1]` oldu, harf kaynak numarasını madde numarasından ayırıyor.
  - Yanlış ret (model) 2 → 1: p05 düzeldi, p04 hâlâ reddediliyor. p04 için özel kural yazılmadı (tek soruya göre ayar = overfitting).
  - **Yeni hata türü, çelişkili cevap: 0 → 3** (t13, c02, c04). Model atıflı bir cevap verip bir yerde "cevabı bulunamadı" da yazıyor. Muhtemel sebep v2'nin daha uzun ret kuralı ("benzer kelime yetmez"). Bir prompt değişikliği bir hatayı düzeltirken yenisini doğurdu.
  - k06'da yanlış kaynağa atıf: "Madde 16" diyor ama M16'yı değil M28'i (`[K2]`) gösteriyor. Uyarı olarak yakalandı.
  - Cevapsız 5/5 doğru ret iki sürümde de korundu.
  - **Ölçüm düzeltmesi:** v2 çıktıları, eski "ret" tanımının yanlış olduğunu gösterdi (ret cümlesi geçen her cevap ret sayılıyordu, t13 ve c04 atıflı cevap olduğu halde ret sayıldı). Yeni tanım: ret = ret cümlesi var ve hiç atıf yok; atıf + ret cümlesi = çelişkili. İki çalıştırma da LLM'i tekrar çağırmadan yeniden puanlandı (`--rescore`); v1'in sayıları değişmedi.
- **Prompt v3 (v2 + "ya cevap ya ret" kuralı) geri gitti:**
  - Çelişkili cevap 3 → 0, ama model sorunu başka yere taşıdı: yanlış ret (model) 1 → **4** (t04, p01, c02, p04), citation hatası 0 → 2 (p07, c04'te `[K]` yok, sadece "Madde 11"), beklenen maddeye atıf 32/33 → 26/30.
  - p01'de içerik de bozuldu: v1 ve v2 "evet, pazarlık usulüyle alabilir" derken v3 "hayır, alamaz" dedi (elle bakıldı, içerik doğruluğu henüz otomatik ölçülmüyor).
  - Ders: 7B modelde her yeni kural bir belirtiyi düzeltip başka bir yerde yeni hata doğuruyor. Prompt uzadıkça model kurallar arasında dengeyi kaybediyor.
  - Ölçüm notu: v3 bazen sabit ret cümlesi yerine kendi kelimeleriyle reddetti ("hüküm bulunmadığından cevap verilemeyecek", "... hakkında hüküm yok"). Ret tespiti atıfsız cevapta bu kalıpları da kapsayacak şekilde genişletildi ve üç sürüm de yeniden puanlandı; v1 ve v2'nin sayıları değişmedi.
- **Karar (Faz 2 sonu):** Üç sürüm içinde en iyisi **v2** (citation hatası 0; 2.6 düzeltmesinden sonra cevap ve yanlış ret sayısı v1 ile eşit, uydurma tuzaklarında ikisi de 0). Kalan sorunu (çelişkili cevap) prompt'la değil kodla ele almak daha güvenilir: atıflı cevaptaki ret cümlesini kullanıcıya uyarı olarak göstermek. **Uygulandı:** varsayılan prompt artık v2 (`.env`, `.env.example`, `app/config.py`). Çelişkili cevapta `Answer.issues()` bir uyarı ekliyor; uyarı `scripts/ask.py` ve arayüzde görünüyor (t13'te denendi).
- **Faz 2.0, zor sorularda cevap (v2): 10 sorunun yalnızca 2'si tam doğru.** Elle okundu:
  - Doğru: h04 (aşırı düşük teklif, önce açıklama istenir), h06 (verilerin silinmesini isteme).
  - Kısmen: h05. M59'daki "üç yıla kadar" mahkeme yasağını M58'in idari yasağına bağlıyor, 1-2 yılı söylemiyor.
  - **Yanlış ama kod temiz diyor:** h02 "ailemin fotoğrafları kanuna tabidir" diyor; m.28 istisnası bağlamda 1. sırada. Citation hatası yok, atıf geçerli, içerik ters. **Kodla yapılan kontroller içerik doğruluğunu yakalamıyor**; Faz 4.4 (LLM hakem / faithfulness) bunun için.
  - Arama kaçırdı, ret doğru davranış: h01, h03, h07.
  - Model kaçırdı: h09 ve h10 (doğru madde bağlamda, model reddetti), h08 (m.108 bağlamda, "hayır kalamaz" deyip sonunda ret cümlesi; atıfsız olduğu için ret sayıldı, aslında yanlış cevap).
  - Golden'da 35 sorudan 32'si cevaplanıyordu; zor sette 10'dan 4'ü. Golden tek başına sistemin gerçek performansını olduğundan iyi gösteriyor.
  - **Etiket düzeltmesi (h05):** ilk etiket yalnızca M58'di. Modelin "üç yıl" cevabı uydurma sanılıp metne bakılınca M59'daki mahkeme yasağı görüldü; beklenene M59 eklendi, arama ölçümleri tekrarlandı, cevaplar LLM'siz yeniden puanlandı. Not `eval/hard.jsonl` içinde. Ders: tuzak ve etiketler de hatalı olabilir; "model yanlış" demeden önce metne bakmak gerekiyor.
- **Faz 2.6, uydurma tuzakları (`eval/traps.jsonl`, 8 soru):**
  - Golden'daki 5 cevapsız soru kolaydı: bağlamdaki maddeler konuyla açıkça ilgisizdi (trafik cezası için 657 gelmesi gibi). Asıl risk, kanun diliyle sorulan ama kanunun cevaplamadığı soru. Örnek: "özel sektör işçisinin yıllık izni" sorusuna 657'deki memur izni (20/30 gün) ile cevap vermek, ya da veri ihlali bildirimi için Kurul kararındaki "72 saat"i kanundan sanmak.
  - Her soru metinde doğrulandı (sorulan rakam dört kanunda yok). Her sorunun "uydurma" kalıbı (gün/yıl/saat/TL/yaş) model çalıştırılmadan yazıldı. Golden set ve hash'i değişmedi.

    | Prompt | Ret | Rakamsız cevap | Uydurma |
    |---|---|---|---|
    | v1 | 8 | 0 | **0** |
    | v2 | 8 | 0 | **0** |
    | v3 | 7 | 1 | **0** |

  - **24 cevabın hiçbirinde rakam uydurma yok.** Kalıba ek olarak hepsi elle okundu. v2'nin "daha az temkinli ol" kuralı uydurmaya dönüşmemiş, bu v2'yi varsayılan yapma kararını destekliyor.
  - **Ölçüm düzeltmesi, gerekçeli ret:** v2 çoğu tuzakta önce reddetti, sonra hangi maddenin neden cevap olmadığını atıfla açıkladı ("...bulunamadı. [K2] madde 17 fesadı düzenliyor ama süre yok"). Eski kural "ret cümlesi + atıf = çelişkili" dediği için bu doğru davranış hem "cevap verdi" sayılıyor hem de kullanıcıya yanlış "çelişkili" uyarısı gidiyordu. Yeni kural: cevap ret cümlesiyle **başlıyorsa** ret; önce bilgi verip sonra reddederse çelişkili. Ret kalıbı da araya kelime girmesine izin verecek şekilde genişledi ("cevabı mevzuat metinlerinde bulunamadı", v1 u06).
  - Bu düzeltme golden v2'de bir soruyu değiştirdi: **c02** artık "yanlış ret (model)". Cevap "cevabı bulunamadı" diye başlıyor, oysa KVKK m.13 ve m.14 bağlamda; 30 günlük süre ret cümlesinin arkasında kalıyor. Kullanıcının ilk okuduğu "cevap yok" olduğu için bu sınıflandırma daha dürüst. v1 ve v3 değişmedi.
  - **Kalan zayıflık, aşırı temkin:** u07 ("en kısa sürede", 6698 m.12/5) ve u08 ("maliyet tutarı kadar", 4982 m.10) için kanun rakamsız ama geçerli bir cevap veriyor. Üç sürüm de bunu vermek yerine reddetti. p04 ile aynı eğilim: model kısmi bilgiyi cevap saymıyor. Bunun için kural yazılmadı; v3 deneyi, kural eklemenin 7B modelde başka yeri bozduğunu gösterdi.
  - Gerekçeli retlerde küçük içerik hataları var: v2 u02 "kaynaklar idare mahkemesine başvurma hakkını içermez" diyor, oysa 4982 m.13 idari yargıdan söz ediyor. Ret doğru, gerekçe kısmen yanlış. İçerik doğruluğu Faz 4.4'te.
- **Süre ölçümü makine yüküne bağlı:** aynı yapılandırma ilk çalıştırmada ort. 16.1 sn/soru, Cem'in tekrarında 4.4 sn/soru (toplam 3 dk). Retler ~1 sn (kısa çıktı), uzun liste cevapları 15-18 sn. Süreyi karşılaştırırken aynı koşulda ölçülmeli.
- **Determinizm:** temperature 0 + seed ile bile çıktı, Ollama'nın önbellek durumuna göre küçük farklar gösterebiliyor. Bu çalıştırmanın sayıları, aynı gün yapılan geçici ölçümle birebir aynı çıktı.

### LLM hakem (Faz 4.4): cevap doğruluğu, faithfulness, atıf doğruluğu

Hakem `qwen2.5:14b-instruct`, prompt `prompts/judge/v1.yaml`, temperature 0. Tek çağrıda etiketleri döner (doğru / kısmen / yanlış ve iddia listesi); skorları kod hesaplar:

- **Doğruluk:** cevap `answer_hint` ile karşılaştırılır. doğru = 1, kısmen = 0.5, yanlış = 0. Ret edilen soru hakeme gitmez, 0 sayılır. "Cevaplananda" sütunu retleri dışarıda bırakır.
- **Faithfulness:** cevaptaki iddiaların yüzde kaçı bağlamda var (soru başına, sonra ortalama).
- **Atıf doğruluğu:** `[K]` etiketli iddiaların yüzde kaçında etiketin gösterdiği kaynak iddiayı gerçekten destekliyor (bütün atıflı iddialar tek havuzda, mikro ortalama). Var olmayan bir `[K]`'ye atıf desteklenmiyor sayılır.

| Set | Çalıştırma | Doğru / kısmen / yanlış / ret | Doğruluk | Doğruluk (cevaplananda) | Faithfulness | Atıf doğruluğu | Desteklenmeyen atıf | Süre |
|---|---|---|---|---|---|---|---|---|
| Zor (10) | `phase2_hard_answers_dense_v2` | 2 / 1 / 1 / 6 | 0.25 | 0.62 | 0.75 | 0.88 (7/8) | 1 | 3 dk |
| Golden (100) | `phase4_g100_answers_dense_v2` | 53 / 29 / 4 / 13 (+1 bilinmiyor) | 0.68 | 0.79 | 0.92 | 0.87 (199/228) | 29 | 78 dk |

Köken bazlı (golden):

| Köken | n | Doğru / kısmen / yanlış / ret | Doğruluk (cevaplananda) | Faithfulness | Atıf doğruluğu |
|---|---|---|---|---|---|
| `web_kvkk_100_soru` | 50 | 27 / 15 / 1 / 7 | 0.80 | 0.95 | 0.86 |
| `web_kvkk_100_soru_birlesik` (çok maddeli) | 3 | 1 / 2 / 0 / 0 | 0.67 | 0.62 | 0.55 |
| `web_akdeniz_657_test` | 37 | 23 / 9 / 3 / 1 | 0.79 | 0.89 | 0.94 |
| `web_memurlar_net_izinler` | 10 | 2 / 3 / 0 / 5 | 0.70 | 0.95 | 0.91 |

**Bulgular**
- **h02 yakalandı:** Faz 2'de bütün kod kontrollerinden temiz geçen h02 ("ailemin fotoğrafları kanuna tabidir") hakemden **yanlış**, faithfulness 0, atıf doğruluğu 0 aldı. 4.4'ün asıl amacı buydu.
- **Golden'da 4 yanlış:** kv44 (Kurum'un görevleri sorulmuş, cevap Kurul'un görevlerini sayıyor), dm06 (kooperatif istisnasını tersine çeviriyor), dm18 (aylığın ödendiği yeri ters söylüyor), dm28 ("liyakat" yerine başka ilke). Dördünde de atıf geçerli, yani kod kontrolü temiz.
- **Gizli ret:** dm26'da model "bulunamadı" diyor ama ret kalıbına uymadığı için kod cevap saydı; hakem "bilinmiyor" dedi. Ret tespitinin kaçırdığı bir biçim.
- **Hakem kısmen'e cömert:** elle kontrol listesinde kv05 (cevap konu dışı, 657'deki tazminattan bahsediyor) ve dm46 (beklenen "evet", cevap "hayır") **kısmen** aldı; ikisi de yanlış olmalıydı. 29 kısmen kararın bir kısmı aslında yanlış; doğruluk skoru bu yüzden iyimser okunmalı. Elle kontrolün sonucu `notlar/phase4.md`'de.
- **Faithfulness yüksek, doğruluk daha düşük:** model çoğunlukla bağlamdaki cümleleri aktarıyor (0.92) ama soruyu kaçırabiliyor. Bağlama sadık olmak doğru cevap demek değil.
- **Çok maddeli sorular en zayıf:** atıf doğruluğu 0.55; model birden çok maddeyi birleştirirken etiketleri karıştırıyor.
- **Sınırlar:** hakem cevaplayan modelden büyük ama **aynı aileden** (Qwen2.5); aile içi yanlılık dışlanmadı, önlem olarak 10 karar elle kontrol ediliyor. Hakemin iddia ayırması da modele bağlı (en çok 8 iddia).

### Agent (Faz 3.5, `eval/agent.jsonl`, 8 çok adımlı soru)

Agent bir MCP istemcisi (`mcp/src/agent.ts`): sunucudan araç listesini alır, Qwen'e (Ollama tool calling) verir, modelin çağırdığı araçları MCP üzerinden çalıştırır. Ölçüm kodla: **doğru araç** (kullanılan araçlar kabul edilen kümelerden birini kapsıyor) ve **tam bilgi** (cevap, sorunun her parçası için beklenen bilgiyi içeriyor). Her cevap ayrıca elle okundu.

| Çalıştırma | Sistem prompt'u | Soru / hash | Doğru araç | Tam bilgi | İkisi de | Araç hatası | Argüman onarımı | Ort. süre |
|---|---|---|---|---|---|---|---|---|
| `phase3_agent_v1` | agent-v1 | 8 / `80104828fc` | 7 | 5 | 5 | 1 | 3 | 19.2 sn |
| `phase3_agent_v1_schemahint` | agent-v1 + SQL hatasında şema | 8 / `80104828fc` | 7 | 5 | 5 | 1 | 2 | 16.7 sn |
| `phase3_agent_v2` | **agent-v2** + SQL hatasında şema | 8 / `80104828fc` | **8** | **6** | **6** | 1 | 3 | 14.8 sn |

- **v1'in üç hatası:** a01'de iki araç da doğru sonuç verdi ama son cevapta "70 madde" kayboldu (sentez). a03'te `query_db` hiç çağrılmadı ve kabul yılı **2018 diye uyduruldu** (doğrusu 2016). a04'te SQL hata verdi (`kabul_tarihi` diğer tabloda); model sorguyu düzeltmek yerine aramaya geçti ve **"1127 asıl madde" uydurdu**.
- **İki değişiklik ayrı ayrı ölçüldü:** (1) Sunucu tarafı: SQL "no such column" hatası artık şemayı da gösteriyor. **Tek başına etkisi yok** (5/8): v1 modeli düzeltilmiş sorguyu araç çağrısı yerine düz metin olarak yazıp bıraktı. (2) Prompt agent-v2: soruyu parçalara ayır, sayı/tarihi yalnızca araçtan al, hata alınca aynı aracı düzelterek tekrar çağır, son cevapta her parçayı yanıtla. Kurallar genel, belirli bir soruya göre yazılmadı.
- **v2:** araç seçimi 8/8, a03 düzeldi (yıl artık araçtan, 2016). a04'te model hatadan sonra artık **aynı aracı tekrar çağırıyor**, ama düzeltmesi yanlış: JOIN yerine `ORDER BY ROWID` yazıp "en eski kanun 4734" dedi. Uydurma değil, araçtan gelen sonuca dayanıyor; sorgunun mantığı hatalı. a01'de "70" hâlâ son cevapta yok.
- **Argüman onarımı:** Qwen iki aracı aynı adımda çağırınca argümanı iç içe gönderiyor (`{"kanun madde": {"kanun": "4734", "madde": "21"}}`). Agent zorunlu alanların hepsi iç nesnedeyse onu kullanıyor (`repairArgs`), başka hiçbir durumda argümana dokunmuyor; her onarım kayda geçiyor. 8 soruda 3 kez gerekti. Onarım olmasaydı bu üç çağrı (a01, a03, a06) araç hatası alacaktı; ilk denemede v1 modeli böyle bir hatadan sonra tekrar denemeyip pes etti.
- **Etiket düzeltmesi (a02):** soru "kaç madde mülga" diyor, ilk etiket yalnızca 74'ü (asıl + geçici + ek) kabul ediyordu. Model 49 dedi (yalnızca asıl); soru "asıl" demediği ve araç açıklaması asıl madde filtresini önerdiği için 49 da kabul edildi. Gerekçe `eval/agent.jsonl` içinde. v1 düzeltmeden sonra yeniden çalıştırıldı.
- **Neden burada duruldu:** kalan iki hata (çok parçalı cevabı birleştirme, JOIN gerektiren SQL) 7B modelin sınırı gibi görünüyor. Faz 2'deki v3 deneyi, kural eklemenin başka yerleri bozduğunu gösterdi. Sıradaki doğal deney daha büyük model (Faz 4, model karşılaştırması). 8 soruluk sette bir soru = 12.5 puan; fark gürültüye yakın, ayrı geliştirme seti yok.

## Okuma notları

- **R@5 (Recall@5):** Doğru madde ilk 5 maddede mi? LLM sadece ilk 5'i göreceği için en önemli sayı.
- **MRR:** Doğru madde ne kadar üstte (1. sıra = 1, 2. sıra = 0.5, ...).
- **Kategori sütunları:** Toplam sayı iyileşirken bir kategori kötüleşebilir. Hangi tekniğin hangi soru türüne yaradığını buradan görürüz (ör. BM25'in kelime_kesin'e, dense'in parafraz'a).
- **R@1 tuzağı:** cok_madde sorularında iki madde aynı anda 1. sırada olamaz, R@1 en fazla 0.50 olur. TOPLAM R@1 bu yüzden düşük görünür, karşılaştırmada R@5 ve MRR'a bak.
- **Köken:** 23 soru `llm_draft_reviewed`, 17 soru `claude_assisted_reviewed`. Her rapor iki grubu ayrı gösterir (sızıntı payı).
- Cevapsız 5 soru arama metriğine katılmaz, cevap üretimi gelince "doğru ret" olarak ölçülecek.
