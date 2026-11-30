# Sonuçlar: Her adım neye katkı sağladı?

Her gün sonunda aynı soru setiyle ölçüm yapılır ve buraya bir satır eklenir. Amaç, hangi tekniğin (BM25, RRF, reranker, prompt v2, model değişikliği...) sonucu **ne kadar** değiştirdiğini sayıyla görmek.

## Nasıl çalıştırılır

```bash
uv run python -m scripts.run_eval --name day1_dense --retriever dense
```

Reranker'lı yöntemler (`dense_rerank`, `hybrid_rerank`) torch gerektirir, ayrı grupla çalıştırılır:

```bash
HF_HUB_OFFLINE=1 uv run --group rerank python -m scripts.run_eval --name day2_dense_rerank_clean --retriever dense_rerank --collection mevzuat_clean
```

Her çalıştırma `results/<ad>/` altına üç dosya yazar:

| Dosya | İçerik |
|---|---|
| `rapor.md` | Kategori tablosu, 1. sırada olmayan sorular, **senin notların** |
| `metrics.json` | Özet sayılar (aşağıdaki tabloya buradan kopyalanır) |
| `per_question.jsonl` | Her sorunun sırası ve ilk 5 sonucu (ayrıntılı inceleme için) |

`rapor.md` zaten varsa üzerine yazılmaz, notların korunur ve yeni çıktı `rapor.yeni.md` olur.

## Arayüzden görmek

```bash
uv run --group ui streamlit run ui/app.py
```

Sonuçları tablo olarak gezmek, günleri karşılaştırmak, arama denemek ve eval çalıştırmak için. Aynı dosyaları okur, yeni bir veri üretmez. Qdrant ve Ollama kapalıysa sadece Arama sekmesi hata verir, diğer sekmeler çalışır.

## Karşılaştırma tablosu

**Kural:** Satırları sadece **aynı soru setiyle** (aynı hash) karşılaştır. Soru seti değişirse eski yapılandırmalar yeni setle tekrar çalıştırılır ve tablo yeniden kurulur.

### Arama kalitesi (cevapsız sorular hariç)

| Gün | Çalıştırma | Ne eklendi | Soru / hash | R@1 | R@5 | MRR | tek_madde R@5 | kelime_kesin R@5 | parafraz R@5 | cok_madde R@5 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `day1_dense` | Madde bazlı chunk + bge-m3 dense | 40 / `c7866ff604` | 0.81 | 0.97 | 0.93 | 1.00 | 0.88 | 1.00 | 1.00 |
| 2 | `day2_dense_clean` | + dipnot temizliği (koleksiyon `mevzuat_clean`) | 40 / `c7866ff604` | **0.84** | 0.97 | **0.94** | 1.00 | 0.88 | 1.00 | 1.00 |
| 2 | `day2_bm25_clean` | Sadece BM25 (karşılaştırma için) | 40 / `c7866ff604` | 0.39 | 0.64 | 0.54 | 0.93 | 0.62 | 0.29 | 0.30 |
| 2 | `day2_bm25f5_clean` | BM25 + Türkçe 5 harf kök kesme | 40 / `c7866ff604` | 0.39 | 0.71 | 0.54 | 1.00 | 0.62 | 0.43 | 0.40 |
| 2 | `day2_hybrid_clean` | dense + BM25-F5, RRF (k=60) | 40 / `c7866ff604` | 0.57 | 0.84 | 0.71 | 1.00 | 0.75 | 0.86 | 0.50 |
| 2 | `day2_dense_rerank_clean` | dense top 20 → bge-reranker-v2-m3 | 40 / `c7866ff604` | 0.77 | **1.00** | 0.91 | 1.00 | **1.00** | 1.00 | 1.00 |
| 2 | `day2_hybrid_rerank_clean` | hibrit top 20 → bge-reranker-v2-m3 | 40 / `c7866ff604` | 0.76 | 0.97 | 0.88 | 1.00 | 1.00 | 1.00 | 0.80 |

İlk 23 soruluk ölçüm (hash `5ef30cdef9`) `_arsiv/day1_dense_23soru/` altında duruyor. Soru seti değiştiği için yukarıdaki tabloyla karşılaştırılmaz.

### Gün 2 bulguları (arama)

- **Dipnot temizliği işe yaradı, ama az:** R@1 0.81 → 0.84, MRR 0.93 → 0.94. 951 parça 878'e indi, medyan parça 1062 → 826 karakter. 657'nin metninin %16'sı dipnottu.
- **BM25 tek başına zayıf:** R@5 0.64. Parafraz (0.29) ve çok madde (0.30) sorularında kelime örtüşmesi düşük, beklenen sonuç.
- **Türkçe kök kesme (F5) BM25'e yardım etti:** R@5 0.64 → 0.71. "kurulun / kurulu / kurulca" aynı köke iniyor.
- **Hibrit (RRF) dense'ten kötü çıktı:** R@5 0.97 → 0.84. RRF iki listeye eşit ağırlık verir. Listelerden biri (BM25) çok daha zayıfsa iyi listeyi aşağı çeker. "Hibrit her zaman daha iyidir" varsayımı bu veri setinde tutmadı.
- **k07 hâlâ çözülmedi:** BM25'te M19 1. sırada, çünkü kısa ve sorudaki kurum adını birebir içeriyor. Doğru madde M21 sadece "Kurul" diyor ve uzun olduğu için uzunluk cezası alıyor (BM25 12. sıra).
- **Bilinçli olarak yapılmayan:** RRF ağırlığını ayarlamak. 35 soruda ağırlık ayarlamak test setine göre ayar (overfitting) olur. Sıradaki deneme reranker: soruyu ve parçayı birlikte okuduğu için k07 tipi soruları çözmesi beklenir.
- **Reranker (cross-encoder) iki yönlü etki yaptı:**
  - R@5 0.97 → **1.00**: k07'de doğru madde M21 12. sıradan 5. sıraya çıktı, artık LLM'in göreceği ilk 5'te. kelime_kesin R@5 0.88 → 1.00.
  - Ama R@1 0.84 → 0.77, MRR 0.94 → 0.91. En çok parafraz düştü (R@1 0.86 → 0.57): p01, p06, p07'de doğru madde 1.'den 2.'ye indi. Reranker'ın 1. sıraya koyduğu maddeler komşu maddeler (p01: pazarlık yerine doğrudan temin M22, p07: katılamayacaklar M11 yerine yasak fiiller M58) ya da tanım maddesi (c03: M4).
  - 9 soruda sıra değişti: 3'ü iyileşti (t09, k07, p05), 6'sı kötüleşti, ama hepsi 1 sıra kayma.
  - Hız: dense 40 soruyu ~2 sn'de, reranker'lı ~74 sn'de ölçtü (soru başına ~2 sn ek, MacBook MPS). Ayrıca 2.2 GB model ve torch gerektiriyor.
  - Hibrit + reranker dense + reranker'dan kötü: BM25'in getirdiği zayıf adaylar reranker'ı da yanıltıyor (cok_madde R@5 0.80).
- **Karar:** Fark 35 soruda 1-2 soruluk, gürültü seviyesinde. Kesin bir kazanç yok. Varsayılan `dense` kalıyor, `dense_rerank` seçenek olarak duruyor. LLM ilk 5'i göreceği için asıl karar cevap üretiminde verilecek: aynı sorularla dense ve dense_rerank'in **cevap doğruluğu** karşılaştırılacak.
- **Varsayılan arama:** `dense` + `mevzuat_clean`.

### Cevap kalitesi (Gün 2'den itibaren)

| Gün | Çalıştırma | Model / prompt | Doğru cevap | Doğru ret (cevapsız) | Geçerli citation | Ort. süre |
|---|---|---|---|---|---|---|
| | | | | | | |

## Okuma notları

- **R@5 (Recall@5):** Doğru madde ilk 5 maddede mi? LLM sadece ilk 5'i göreceği için en önemli sayı.
- **MRR:** Doğru madde ne kadar üstte (1. sıra = 1, 2. sıra = 0.5, ...).
- **Kategori sütunları:** Toplam sayı iyileşirken bir kategori kötüleşebilir. Hangi tekniğin hangi soru türüne yaradığını buradan görürüz (ör. BM25'in kelime_kesin'e, dense'in parafraz'a).
- **R@1 tuzağı:** cok_madde sorularında iki madde aynı anda 1. sırada olamaz, R@1 en fazla 0.50 olur. TOPLAM R@1 bu yüzden düşük görünür, karşılaştırmada R@5 ve MRR'a bak.
- **Köken:** 23 soru `llm_draft_reviewed`, 17 soru `claude_assisted_reviewed`. Her rapor iki grubu ayrı gösterir (sızıntı payı).
- Cevapsız 5 soru arama metriğine katılmaz, cevap üretimi gelince "doğru ret" olarak ölçülecek.
