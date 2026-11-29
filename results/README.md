# Sonuçlar: Her adım neye katkı sağladı?

Her gün sonunda aynı soru setiyle ölçüm yapılır ve buraya bir satır eklenir. Amaç, hangi tekniğin (BM25, RRF, reranker, prompt v2, model değişikliği...) sonucu **ne kadar** değiştirdiğini sayıyla görmek.

## Nasıl çalıştırılır

```bash
uv run python -m scripts.run_eval --name day1_dense --retriever dense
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

İlk 23 soruluk ölçüm (hash `5ef30cdef9`) `_arsiv/day1_dense_23soru/` altında duruyor. Soru seti değiştiği için yukarıdaki tabloyla karşılaştırılmaz.

### Gün 2 bulguları (arama)

- **Dipnot temizliği işe yaradı, ama az:** R@1 0.81 → 0.84, MRR 0.93 → 0.94. 951 parça 878'e indi, medyan parça 1062 → 826 karakter. 657'nin metninin %16'sı dipnottu.
- **BM25 tek başına zayıf:** R@5 0.64. Parafraz (0.29) ve çok madde (0.30) sorularında kelime örtüşmesi düşük, beklenen sonuç.
- **Türkçe kök kesme (F5) BM25'e yardım etti:** R@5 0.64 → 0.71. "kurulun / kurulu / kurulca" aynı köke iniyor.
- **Hibrit (RRF) dense'ten kötü çıktı:** R@5 0.97 → 0.84. RRF iki listeye eşit ağırlık verir. Listelerden biri (BM25) çok daha zayıfsa iyi listeyi aşağı çeker. "Hibrit her zaman daha iyidir" varsayımı bu veri setinde tutmadı.
- **k07 hâlâ çözülmedi:** BM25'te M19 1. sırada, çünkü kısa ve sorudaki kurum adını birebir içeriyor. Doğru madde M21 sadece "Kurul" diyor ve uzun olduğu için uzunluk cezası alıyor (BM25 12. sıra).
- **Bilinçli olarak yapılmayan:** RRF ağırlığını ayarlamak. 35 soruda ağırlık ayarlamak test setine göre ayar (overfitting) olur. Sıradaki deneme reranker: soruyu ve parçayı birlikte okuduğu için k07 tipi soruları çözmesi beklenir.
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
