# Rapor: day2_hybrid_rerank_clean

- **Tarih:** 2026-11-30
- **Retriever:** `hybrid_rerank`  |  **Koleksiyon:** `mevzuat_clean`
- **Soru seti:** 40 soru (hash `c7866ff604`)
- **Köken dağılımı:** llm_draft_reviewed: 23, claude_assisted_reviewed: 17
- **Süre:** 72.7 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| tek_madde | 15 | 0.93 | 1.00 | 1.00 | 1.00 | 0.97 |
| kelime_kesin | 8 | 0.88 | 0.88 | 1.00 | 1.00 | 0.90 |
| parafraz | 7 | 0.57 | 1.00 | 1.00 | 1.00 | 0.79 |
| cok_madde | 5 | 0.30 | 0.60 | 0.80 | 0.80 | 0.70 |
| **TOPLAM** | 35 | 0.76 | 0.91 | 0.97 | 0.97 | 0.88 |

Cevapsız 5 soru arama metriğine katılmadı (doğru davranış reddetmek, cevap üretimi gelince ölçülecek).

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| llm_draft_reviewed | 23 | 0.91 | 1.00 | 0.94 |
| claude_assisted_reviewed | 12 | 0.46 | 0.92 | 0.75 |

Not: cok_madde'de iki madde aynı anda 1. sırada olamaz, bu yüzden Recall@1 en fazla 0.50 olur ve TOPLAM Recall@1'i aşağı çeker. Günler arası karşılaştırmada Recall@5 ve MRR'a bak.

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| c05 | cok_madde | Kamu ihalesine giren bir firma teklif verirken ve sözleşmeyi imzalarken ne kadar güvence parası yatırmalı? | 4734 MADDE 33, 4734 MADDE 43 | >20, >20 | 4734 MADDE 44 |
| k07 | kelime_kesin | Kişisel Verileri Koruma Kurulu kaç üyeden oluşur? | 6698 MADDE 21 | 5 | 6698 MADDE 33 |
| c01 | cok_madde | Bilgi edinme başvurusuna kurum ne kadar sürede cevap vermeli, cevap olumsuzsa vatandaş ne kadar sürede itiraz edebilir? | 4982 MADDE 11, 4982 MADDE 13 | 4, 1 | 4982 MADDE 13 |
| c02 | cok_madde | Hakkımdaki bilgiler için şirkete başvurdum ama cevap vermediler; ne kadar beklemeliyim ve sonra nereye şikâyet edebilirim? | 6698 MADDE 13, 6698 MADDE 14 | 4, 1 | 6698 MADDE 14 |
| c03 | cok_madde | Açık ihale ile belli istekliler arasında ihale arasındaki fark nedir? | 4734 MADDE 19, 4734 MADDE 20 | 2, 3 | 4734 MADDE 4 |
| t13 | tek_madde | Veri güvenliği için veri sorumlusu hangi yükümlülükleri taşır? | 6698 MADDE 12 | 2 | 6698 MADDE 11 |
| p01 | parafraz | Depremden sonra belediye acil çadır ihtiyacını gazeteye ilan vermeden, birkaç firmayla konuşarak satın alabilir mi? | 4734 MADDE 21 | 2 | 4734 MADDE 22 |
| p06 | parafraz | Ordunun ve ülke güvenliğinin gizli belgelerini dilekçeyle isteyebilir miyim? | 4982 MADDE 16 | 2 | 4982 MADDE 6 |
| p07 | parafraz | Bir belediyenin ihalesine, o ihaleyi onaylayan yetkilinin kardeşinin şirketi girebilir mi? | 4734 MADDE 11 | 2 | 4734 MADDE 58 |

## Cevap kalitesi

Henüz ölçülmüyor (LLM cevap üretimi Gün 2'de gelecek). Gelince: doğru cevap oranı, doğru ret oranı, citation geçerliliği.

## Notlarım (Cem dolduracak)

- Bugün ne eklendi:
- Neyi iyileştirdi / neyi bozdu:
- Dikkat çeken soru:
- Yarın denenecek:
