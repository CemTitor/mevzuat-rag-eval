# Rapor: day2_dense_clean

- **Tarih:** 2026-11-30
- **Retriever:** `dense`  |  **Koleksiyon:** `mevzuat_clean`
- **Soru seti:** 40 soru (hash `c7866ff604`)
- **Köken dağılımı:** llm_draft_reviewed: 23, claude_assisted_reviewed: 17
- **Süre:** 2.2 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| tek_madde | 15 | 0.93 | 1.00 | 1.00 | 1.00 | 0.97 |
| kelime_kesin | 8 | 0.88 | 0.88 | 0.88 | 0.88 | 0.89 |
| parafraz | 7 | 0.86 | 1.00 | 1.00 | 1.00 | 0.93 |
| cok_madde | 5 | 0.50 | 0.80 | 1.00 | 1.00 | 1.00 |
| **TOPLAM** | 35 | 0.84 | 0.94 | 0.97 | 0.97 | 0.94 |

Cevapsız 5 soru arama metriğine katılmadı (doğru davranış reddetmek, cevap üretimi gelince ölçülecek).

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| llm_draft_reviewed | 23 | 0.91 | 0.96 | 0.94 |
| claude_assisted_reviewed | 12 | 0.71 | 1.00 | 0.96 |

Not: cok_madde'de iki madde aynı anda 1. sırada olamaz, bu yüzden Recall@1 en fazla 0.50 olur ve TOPLAM Recall@1'i aşağı çeker. Günler arası karşılaştırmada Recall@5 ve MRR'a bak.

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| k07 | kelime_kesin | Kişisel Verileri Koruma Kurulu kaç üyeden oluşur? | 6698 MADDE 21 | 12 | 6698 MADDE 33 |
| c01 | cok_madde | Bilgi edinme başvurusuna kurum ne kadar sürede cevap vermeli, cevap olumsuzsa vatandaş ne kadar sürede itiraz edebilir? | 4982 MADDE 11, 4982 MADDE 13 | 5, 1 | 4982 MADDE 13 |
| c02 | cok_madde | Hakkımdaki bilgiler için şirkete başvurdum ama cevap vermediler; ne kadar beklemeliyim ve sonra nereye şikâyet edebilirim? | 6698 MADDE 13, 6698 MADDE 14 | 4, 1 | 6698 MADDE 14 |
| t09 | tek_madde | Bilgi edinme başvurusu kaç iş günü içinde cevaplanır? | 4982 MADDE 11 | 2 | 4982 MADDE 13 |
| p05 | parafraz | Bir öğretmen veya memur bir partiye kayıt olabilir mi? | 657 MADDE 7 | 2 | 657 MADDE 89 |

## Cevap kalitesi

Henüz ölçülmüyor (LLM cevap üretimi Gün 2'de gelecek). Gelince: doğru cevap oranı, doğru ret oranı, citation geçerliliği.

## Notlarım (Cem dolduracak)

- Bugün ne eklendi:
- Neyi iyileştirdi / neyi bozdu:
- Dikkat çeken soru:
- Yarın denenecek:
