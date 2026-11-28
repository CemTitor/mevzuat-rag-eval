# Altın soru seti (golden set)

`golden.jsonl` dosyasını **elle** yaz. Her satır bir JSON. LLM ile üretme: eval'in kalitesi verinin kalitesiyle sınırlı.

```json
{"id": "q001", "question": "Açık ihale usulü nedir?", "category": "tek_madde", "expected": [{"source": "4734_kamu_ihale_kanunu", "madde": "MADDE 19"}], "answer_hint": "Bütün isteklilerin teklif verebildiği usul"}
{"id": "q031", "question": "Belediye başkanının maaşı ne kadar?", "category": "cevapsiz", "expected": [], "answer_hint": "REDDETMELİ"}
```

Hedef dağılım (≈40 soru):

| category | adet | amaç |
|---|---|---|
| `tek_madde` | 15 | Doğrudan tek maddede cevap |
| `kelime_kesin` | 8 | "21/b", "pazarlık usulü" gibi kesin terim: BM25'in dense'i geçtiği yer |
| `parafraz` | 7 | Metindeki kelimeleri kullanmayan soru: dense'in BM25'i geçtiği yer |
| `cok_madde` | 5 | Cevap iki maddeyi birleştirmeyi gerektirir |
| `cevapsiz` | 5 | Korpusta yok, sistem reddetmeli (halüsinasyon testi) |

Ölçülecekler: Recall@5, MRR, retrieval kategorisine göre ayrı; üretim tarafında faithfulness ve ret doğruluğu ayrı raporlanır.
