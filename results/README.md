# Sonuçlar: Her adım neye katkı sağladı?

Her gün sonunda aynı soru setiyle ölçüm yapılır ve buraya bir satır eklenir. Amaç, hangi tekniğin (BM25, RRF, reranker, prompt v2, model değişikliği...) sonucu **ne kadar** değiştirdiğini sayıyla görmek.

## Nasıl çalıştırılır

```bash
uv run python -m scripts.run_eval --name gun1_dense --retriever dense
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
| 1 | `gun1_dense` | Madde bazlı chunk + bge-m3 dense | 40 / `c7866ff604` | 0.81 | 0.97 | 0.93 | 1.00 | 0.88 | 1.00 | 1.00 |

İlk 23 soruluk ölçüm (hash `5ef30cdef9`) `_arsiv/gun1_dense_23soru/` altında duruyor. Soru seti değiştiği için yukarıdaki tabloyla karşılaştırılmaz.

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
