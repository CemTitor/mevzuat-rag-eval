# Rapor: phase4_v1_chunk_semantic_dense

- **Tarih:** 2026-12-11
- **Retriever:** `dense`  |  **Koleksiyon:** `mevzuat_semantic`
- **Soru seti:** 40 soru (hash `c7866ff604`)
- **Köken dağılımı:** llm_draft_reviewed: 23, claude_assisted_reviewed: 17
- **Süre:** 2.4 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| tek_madde | 15 | 0.73 | 0.93 | 1.00 | 1.00 | 0.84 |
| kelime_kesin | 8 | 0.75 | 0.88 | 0.88 | 0.88 | 0.82 |
| parafraz | 7 | 0.71 | 1.00 | 1.00 | 1.00 | 0.83 |
| cok_madde | 5 | 0.40 | 0.60 | 0.60 | 1.00 | 0.69 |
| **TOPLAM** | 35 | 0.69 | 0.89 | 0.91 | 0.97 | 0.81 |

Cevapsız 5 soru arama metriğine katılmadı (doğru davranış reddetmek, cevap üretimi gelince ölçülecek).

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| llm_draft_reviewed | 23 | 0.74 | 0.96 | 0.83 |
| claude_assisted_reviewed | 12 | 0.58 | 0.83 | 0.78 |

Not: cok_madde'de iki madde aynı anda 1. sırada olamaz, bu yüzden Recall@1 en fazla 0.50 olur ve TOPLAM Recall@1'i aşağı çeker. Fazlar arası karşılaştırmada Recall@5 ve MRR'a bak.

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| k01 | kelime_kesin | Kamu İhale Kanunu 21/b hangi durumu kapsar? | 4734 MADDE 21 | 14 | 4734 MADDE 62 |
| c05 | cok_madde | Kamu ihalesine giren bir firma teklif verirken ve sözleşmeyi imzalarken ne kadar güvence parası yatırmalı? | 4734 MADDE 33, 4734 MADDE 43 | 9, 1 | 4734 MADDE 43 |
| c03 | cok_madde | Açık ihale ile belli istekliler arasında ihale arasındaki fark nedir? | 4734 MADDE 19, 4734 MADDE 20 | 8, 7 | 4734 MADDE 63 |
| c01 | cok_madde | Bilgi edinme başvurusuna kurum ne kadar sürede cevap vermeli, cevap olumsuzsa vatandaş ne kadar sürede itiraz edebilir? | 4982 MADDE 11, 4982 MADDE 13 | 7, 1 | 4982 MADDE 12 |
| t01 | tek_madde | Açık ihale usulü nedir? | 4734 MADDE 19 | 5 | 4734 EK MADDE 12 |
| t02 | tek_madde | Belli istekliler arasında ihale usulü hangi işlerde uygulanabilir? | 4734 MADDE 20 | 3 | 4734 MADDE 5 |
| p01 | parafraz | Depremden sonra belediye acil çadır ihtiyacını gazeteye ilan vermeden, birkaç firmayla konuşarak satın alabilir mi? | 4734 MADDE 21 | 3 | 4734 EK MADDE 2 |
| c02 | cok_madde | Hakkımdaki bilgiler için şirkete başvurdum ama cevap vermediler; ne kadar beklemeliyim ve sonra nereye şikâyet edebilirim? | 6698 MADDE 13, 6698 MADDE 14 | 3, 3 | 6698 MADDE 15 |
| t03 | tek_madde | İhalelerde geçici teminat en az hangi oranda alınır? | 4734 MADDE 33 | 2 | 4734 MADDE 43 |
| t09 | tek_madde | Bilgi edinme başvurusu kaç iş günü içinde cevaplanır? | 4982 MADDE 11 | 2 | 4982 MADDE 12 |
| k07 | kelime_kesin | Kişisel Verileri Koruma Kurulu kaç üyeden oluşur? | 6698 MADDE 21 | 2 | 6698 MADDE 27 |
| p07 | parafraz | Bir belediyenin ihalesine, o ihaleyi onaylayan yetkilinin kardeşinin şirketi girebilir mi? | 4734 MADDE 11 | 2 | 4734 MADDE 58 |

Cevap kalitesi ayrı ölçülür: `scripts/run_answers.py` (results/<ad>_answers/).

Notlar faz dosyasında: `results/notlar/phase4.md`
