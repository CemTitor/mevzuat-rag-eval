# Rapor: day2_bm25_clean

- **Tarih:** 2026-11-30
- **Retriever:** `bm25`  |  **Koleksiyon:** `mevzuat_clean`
- **Soru seti:** 40 soru (hash `c7866ff604`)
- **Köken dağılımı:** llm_draft_reviewed: 23, claude_assisted_reviewed: 17
- **Süre:** 0.1 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| tek_madde | 15 | 0.60 | 0.87 | 0.93 | 1.00 | 0.76 |
| kelime_kesin | 8 | 0.50 | 0.62 | 0.62 | 0.75 | 0.59 |
| parafraz | 7 | 0.00 | 0.29 | 0.29 | 0.29 | 0.12 |
| cok_madde | 5 | 0.10 | 0.30 | 0.30 | 0.40 | 0.42 |
| **TOPLAM** | 35 | 0.39 | 0.61 | 0.64 | 0.71 | 0.54 |

Cevapsız 5 soru arama metriğine katılmadı (doğru davranış reddetmek, cevap üretimi gelince ölçülecek).

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| llm_draft_reviewed | 23 | 0.56 | 0.83 | 0.70 |
| claude_assisted_reviewed | 12 | 0.04 | 0.29 | 0.24 |

Not: cok_madde'de iki madde aynı anda 1. sırada olamaz, bu yüzden Recall@1 en fazla 0.50 olur ve TOPLAM Recall@1'i aşağı çeker. Günler arası karşılaştırmada Recall@5 ve MRR'a bak.

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| p01 | parafraz | Depremden sonra belediye acil çadır ihtiyacını gazeteye ilan vermeden, birkaç firmayla konuşarak satın alabilir mi? | 4734 MADDE 21 | >20 | 4734 MADDE 28 |
| p02 | parafraz | Bir şirket benden izin almadan telefon numaramı ve adresimi kullanabilir mi? | 6698 MADDE 5 | >20 | 6698 MADDE 9 |
| p03 | parafraz | Bir firma müşterilerinin bilgilerini başka ülkedeki bir sunucuya gönderebilir mi? | 6698 MADDE 9 | >20 | 657 MADDE 78 |
| p04 | parafraz | Devlette çalışan biri boş zamanında kendi dükkânını işletebilir mi? | 657 MADDE 28 | >20 | 657 MADDE 92 |
| p06 | parafraz | Ordunun ve ülke güvenliğinin gizli belgelerini dilekçeyle isteyebilir miyim? | 4982 MADDE 16 | >20 | 6698 MADDE 9 |
| c01 | cok_madde | Bilgi edinme başvurusuna kurum ne kadar sürede cevap vermeli, cevap olumsuzsa vatandaş ne kadar sürede itiraz edebilir? | 4982 MADDE 11, 4982 MADDE 13 | >20, 1 | 4982 MADDE 13 |
| c02 | cok_madde | Hakkımdaki bilgiler için şirkete başvurdum ama cevap vermediler; ne kadar beklemeliyim ve sonra nereye şikâyet edebilirim? | 6698 MADDE 13, 6698 MADDE 14 | >20, 2 | 6698 MADDE 15 |
| c04 | cok_madde | Kamu kurumları hangi durumlarda ilan yapmadan alım yapabilir? | 4734 MADDE 21, 4734 MADDE 22 | >20, 11 | 657 MADDE 53 |
| c05 | cok_madde | Kamu ihalesine giren bir firma teklif verirken ve sözleşmeyi imzalarken ne kadar güvence parası yatırmalı? | 4734 MADDE 33, 4734 MADDE 43 | >20, >20 | 4734 MADDE 44 |
| k07 | kelime_kesin | Kişisel Verileri Koruma Kurulu kaç üyeden oluşur? | 6698 MADDE 21 | 19 | 6698 MADDE 26 |
| k01 | kelime_kesin | Kamu İhale Kanunu 21/b hangi durumu kapsar? | 4734 MADDE 21 | 16 | 4734 MADDE 68 |
| k05 | kelime_kesin | Özel nitelikli kişisel veri nedir? | 6698 MADDE 6 | 10 | 6698 MADDE 5 |
| t02 | tek_madde | Belli istekliler arasında ihale usulü hangi işlerde uygulanabilir? | 4734 MADDE 20 | 9 | 4734 MADDE 19 |
| c03 | cok_madde | Açık ihale ile belli istekliler arasında ihale arasındaki fark nedir? | 4734 MADDE 19, 4734 MADDE 20 | 2, 7 | 4734 MADDE 18 |
| t13 | tek_madde | Veri güvenliği için veri sorumlusu hangi yükümlülükleri taşır? | 6698 MADDE 12 | 4 | 6698 MADDE 10 |
| p07 | parafraz | Bir belediyenin ihalesine, o ihaleyi onaylayan yetkilinin kardeşinin şirketi girebilir mi? | 4734 MADDE 11 | 3 | 4734 MADDE 58 |
| t01 | tek_madde | Açık ihale usulü nedir? | 4734 MADDE 19 | 2 | 4734 MADDE 18 |
| t07 | tek_madde | 21/b ve 21/c dışındaki ihalelerde şikâyet başvurusu kaç gün içinde yapılır? | 4734 MADDE 55 | 2 | 4734 MADDE 41 |
| t09 | tek_madde | Bilgi edinme başvurusu kaç iş günü içinde cevaplanır? | 4982 MADDE 11 | 2 | 4982 MADDE 13 |
| t12 | tek_madde | Kişisel verileri işlenen kişinin hakları nelerdir? | 6698 MADDE 11 | 2 | 6698 MADDE 10 |
| k02 | kelime_kesin | Doğrudan temin usulüne hangi hallerde başvurulabilir? | 4734 MADDE 22 | 2 | 4734 MADDE 4 |
| p05 | parafraz | Bir öğretmen veya memur bir partiye kayıt olabilir mi? | 657 MADDE 7 | 2 | 657 MADDE 4 |

## Cevap kalitesi

Henüz ölçülmüyor (LLM cevap üretimi Gün 2'de gelecek). Gelince: doğru cevap oranı, doğru ret oranı, citation geçerliliği.

## Notlarım (Cem dolduracak)

- Bugün ne eklendi:
- Neyi iyileştirdi / neyi bozdu:
- Dikkat çeken soru:
- Yarın denenecek:
