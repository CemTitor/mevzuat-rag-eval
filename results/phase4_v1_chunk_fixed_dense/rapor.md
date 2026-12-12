# Rapor: phase4_v1_chunk_fixed_dense

- **Tarih:** 2026-12-11
- **Retriever:** `dense`  |  **Koleksiyon:** `mevzuat_fixed`
- **Soru seti:** 40 soru (hash `c7866ff604`)
- **Köken dağılımı:** llm_draft_reviewed: 23, claude_assisted_reviewed: 17
- **Süre:** 2.4 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| tek_madde | 15 | 0.87 | 0.93 | 1.00 | 1.00 | 0.91 |
| kelime_kesin | 8 | 0.75 | 1.00 | 1.00 | 1.00 | 0.88 |
| parafraz | 7 | 0.43 | 0.71 | 0.86 | 1.00 | 0.62 |
| cok_madde | 5 | 0.70 | 0.70 | 0.70 | 0.90 | 1.00 |
| **TOPLAM** | 35 | 0.73 | 0.87 | 0.93 | 0.99 | 0.86 |

Cevapsız 5 soru arama metriğine katılmadı (doğru davranış reddetmek, cevap üretimi gelince ölçülecek).

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| llm_draft_reviewed | 23 | 0.83 | 1.00 | 0.90 |
| claude_assisted_reviewed | 12 | 0.54 | 0.79 | 0.78 |

Not: cok_madde'de iki madde aynı anda 1. sırada olamaz, bu yüzden Recall@1 en fazla 0.50 olur ve TOPLAM Recall@1'i aşağı çeker. Fazlar arası karşılaştırmada Recall@5 ve MRR'a bak.

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| c03 | cok_madde | Açık ihale ile belli istekliler arasında ihale arasındaki fark nedir? | 4734 MADDE 19, 4734 MADDE 20 | >20, 1 | 4734 MADDE 20 |
| c05 | cok_madde | Kamu ihalesine giren bir firma teklif verirken ve sözleşmeyi imzalarken ne kadar güvence parası yatırmalı? | 4734 MADDE 33, 4734 MADDE 43 | 9, 1 | 4734 MADDE 43 |
| c04 | cok_madde | Kamu kurumları hangi durumlarda ilan yapmadan alım yapabilir? | 4734 MADDE 21, 4734 MADDE 22 | 8, 1 | 4734 MADDE 22 |
| p01 | parafraz | Depremden sonra belediye acil çadır ihtiyacını gazeteye ilan vermeden, birkaç firmayla konuşarak satın alabilir mi? | 4734 MADDE 21 | 6 | 4734 MADDE 22 |
| t01 | tek_madde | Açık ihale usulü nedir? | 4734 MADDE 19 | 5 | 4734 MADDE 4 |
| p07 | parafraz | Bir belediyenin ihalesine, o ihaleyi onaylayan yetkilinin kardeşinin şirketi girebilir mi? | 4734 MADDE 11 | 5 | 4734 MADDE 58 |
| t11 | tek_madde | Veri sorumlusu kişisel veri toplarken ilgili kişiye hangi konularda bilgi vermek zorundadır? | 6698 MADDE 10 | 2 | 6698 MADDE 12 |
| k02 | kelime_kesin | Doğrudan temin usulüne hangi hallerde başvurulabilir? | 4734 MADDE 22 | 2 | 4734 MADDE 4 |
| k08 | kelime_kesin | Görevden uzaklaştırma tedbiri nedir? | 657 MADDE 137 | 2 | 657 MADDE 143 |
| p02 | parafraz | Bir şirket benden izin almadan telefon numaramı ve adresimi kullanabilir mi? | 6698 MADDE 5 | 2 | 6698 MADDE 10 |
| p06 | parafraz | Ordunun ve ülke güvenliğinin gizli belgelerini dilekçeyle isteyebilir miyim? | 4982 MADDE 16 | 2 | 4982 MADDE 7 |

Cevap kalitesi ayrı ölçülür: `scripts/run_answers.py` (results/<ad>_answers/).

Notlar faz dosyasında: `results/notlar/phase4.md`
