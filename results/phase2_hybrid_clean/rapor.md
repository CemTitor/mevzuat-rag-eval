# Rapor: phase2_hybrid_clean

- **Tarih:** 2026-12-10
- **Retriever:** `hybrid`  |  **Koleksiyon:** `mevzuat_clean`
- **Soru seti:** 40 soru (hash `c7866ff604`)
- **Köken dağılımı:** llm_draft_reviewed: 23, claude_assisted_reviewed: 17
- **Süre:** 3.7 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| tek_madde | 15 | 0.80 | 0.93 | 1.00 | 1.00 | 0.88 |
| kelime_kesin | 8 | 0.62 | 0.75 | 0.88 | 0.88 | 0.71 |
| parafraz | 7 | 0.14 | 0.29 | 0.57 | 1.00 | 0.30 |
| cok_madde | 5 | 0.30 | 0.50 | 0.50 | 0.60 | 0.71 |
| **TOPLAM** | 35 | 0.56 | 0.70 | 0.81 | 0.91 | 0.70 |

Cevapsız 5 soru arama metriğine katılmadı (doğru davranış reddetmek, cevap üretimi gelince ölçülecek).

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| llm_draft_reviewed | 23 | 0.74 | 0.96 | 0.82 |
| claude_assisted_reviewed | 12 | 0.21 | 0.54 | 0.47 |

Not: cok_madde'de iki madde aynı anda 1. sırada olamaz, bu yüzden Recall@1 en fazla 0.50 olur ve TOPLAM Recall@1'i aşağı çeker. Fazlar arası karşılaştırmada Recall@5 ve MRR'a bak.

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| c01 | cok_madde | Bilgi edinme başvurusuna kurum ne kadar sürede cevap vermeli, cevap olumsuzsa vatandaş ne kadar sürede itiraz edebilir? | 4982 MADDE 11, 4982 MADDE 13 | >20, 1 | 4982 MADDE 13 |
| k07 | kelime_kesin | Kişisel Verileri Koruma Kurulu kaç üyeden oluşur? | 6698 MADDE 21 | 14 | 6698 MADDE 26 |
| c05 | cok_madde | Kamu ihalesine giren bir firma teklif verirken ve sözleşmeyi imzalarken ne kadar güvence parası yatırmalı? | 4734 MADDE 33, 4734 MADDE 43 | 14, 13 | 4734 MADDE 44 |
| c04 | cok_madde | Kamu kurumları hangi durumlarda ilan yapmadan alım yapabilir? | 4734 MADDE 21, 4734 MADDE 22 | 13, 2 | 4734 MADDE 13 |
| p04 | parafraz | Devlette çalışan biri boş zamanında kendi dükkânını işletebilir mi? | 657 MADDE 28 | 10 | 657 MADDE 86 |
| p06 | parafraz | Ordunun ve ülke güvenliğinin gizli belgelerini dilekçeyle isteyebilir miyim? | 4982 MADDE 16 | 10 | 4982 MADDE 19 |
| p03 | parafraz | Bir firma müşterilerinin bilgilerini başka ülkedeki bir sunucuya gönderebilir mi? | 6698 MADDE 9 | 7 | 657 EK MADDE 34 |
| c02 | cok_madde | Hakkımdaki bilgiler için şirkete başvurdum ama cevap vermediler; ne kadar beklemeliyim ve sonra nereye şikâyet edebilirim? | 6698 MADDE 13, 6698 MADDE 14 | 6, 1 | 6698 MADDE 14 |
| p01 | parafraz | Depremden sonra belediye acil çadır ihtiyacını gazeteye ilan vermeden, birkaç firmayla konuşarak satın alabilir mi? | 4734 MADDE 21 | 5 | 4734 EK MADDE 12 |
| p02 | parafraz | Bir şirket benden izin almadan telefon numaramı ve adresimi kullanabilir mi? | 6698 MADDE 5 | 5 | 6698 MADDE 9 |
| t02 | tek_madde | Belli istekliler arasında ihale usulü hangi işlerde uygulanabilir? | 4734 MADDE 20 | 4 | 4734 MADDE 19 |
| k05 | kelime_kesin | Özel nitelikli kişisel veri nedir? | 6698 MADDE 6 | 4 | 6698 MADDE 5 |
| k01 | kelime_kesin | Kamu İhale Kanunu 21/b hangi durumu kapsar? | 4734 MADDE 21 | 3 | 4734 MADDE 68 |
| p07 | parafraz | Bir belediyenin ihalesine, o ihaleyi onaylayan yetkilinin kardeşinin şirketi girebilir mi? | 4734 MADDE 11 | 3 | 4734 MADDE 58 |
| c03 | cok_madde | Açık ihale ile belli istekliler arasında ihale arasındaki fark nedir? | 4734 MADDE 19, 4734 MADDE 20 | 1, 3 | 4734 MADDE 19 |
| t09 | tek_madde | Bilgi edinme başvurusu kaç iş günü içinde cevaplanır? | 4982 MADDE 11 | 2 | 4982 MADDE 13 |
| t13 | tek_madde | Veri güvenliği için veri sorumlusu hangi yükümlülükleri taşır? | 6698 MADDE 12 | 2 | 6698 MADDE 10 |

Cevap kalitesi ayrı ölçülür: `scripts/run_answers.py` (results/<ad>_answers/).

Notlar faz dosyasında: `results/notlar/phase2.md`
