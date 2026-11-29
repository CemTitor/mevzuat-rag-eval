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

## Karşılaştırma tablosu

**Kural:** Satırları sadece **aynı soru setiyle** (aynı hash) karşılaştır. Soru seti değişirse eski yapılandırmalar yeni setle tekrar çalıştırılır ve tablo yeniden kurulur.

### Arama kalitesi (cevapsız sorular hariç)

| Gün | Çalıştırma | Ne eklendi | Soru / hash | R@1 | R@5 | MRR | tek_madde R@5 | kelime_kesin R@5 | parafraz R@5 | cok_madde R@5 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `gun1_dense` | Madde bazlı chunk + bge-m3 dense | 23 / `5ef30cdef9` | 0.87 | 0.96 | 0.92 | 1.00 | 0.88 | — | — |

### Cevap kalitesi (Gün 2'den itibaren)

| Gün | Çalıştırma | Model / prompt | Doğru cevap | Doğru ret (cevapsız) | Geçerli citation | Ort. süre |
|---|---|---|---|---|---|---|
| | | | | | | |

## Okuma notları

- **R@5 (Recall@5):** Doğru madde ilk 5 maddede mi? LLM sadece ilk 5'i göreceği için en önemli sayı.
- **MRR:** Doğru madde ne kadar üstte (1. sıra = 1, 2. sıra = 0.5, ...).
- **Kategori sütunları:** Toplam sayı iyileşirken bir kategori kötüleşebilir. Hangi tekniğin hangi soru türüne yaradığını buradan görürüz (ör. BM25'in kelime_kesin'e, dense'in parafraz'a).
- Gün 1 sayıları **iyimser**: 23 sorunun hepsi LLM taslağı, maddenin kelimelerini kullanıyor. 40 soruya tamamlanınca `gun1_dense` yeniden çalıştırılacak.
