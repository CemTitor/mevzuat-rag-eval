# Rapor: day2_hard_hybrid_rerank

- **Tarih:** 2026-12-01
- **Retriever:** `hybrid_rerank`  |  **Koleksiyon:** `mevzuat_clean`
- **Soru seti:** 10 soru (hash `e366c55158`)
- **Köken dağılımı:** manual_verified: 10
- **Süre:** 29.1 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| zor | 10 | 0.35 | 0.65 | 0.75 | 0.75 | 0.56 |
| **TOPLAM** | 10 | 0.35 | 0.65 | 0.75 | 0.75 | 0.56 |

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| manual_verified | 10 | 0.35 | 0.75 | 0.56 |

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| h03 | zor | Maaşlar düşük diye bir dairedeki bütün memurlar anlaşıp bir hafta işe gitmese buna izin var mı? | 657 MADDE 26 | >20 | 657 MADDE 108 |
| h05 | zor | Bir ihalede rakipleriyle fiyatı gizlice ayarladığı ortaya çıkan firma ne kadar süre devlet işlerinden uzak tutulur? | 4734 MADDE 58, 4734 MADDE 59 | 1, >20 | 4734 MADDE 58 |
| h07 | zor | Bakanlıktan, son on yılda hangi ilde kaç kişinin işe alındığını karşılaştıran yeni bir analiz hazırlayıp bana göndermesini isteyebilir miyim? | 4982 MADDE 7 | >20 | 657 MADDE 239 |
| h01 | zor | Komşumun hangi hastalıkları olduğunu ve ne kadar kazandığını devlet dairesine dilekçe vererek öğrenebilir miyim? | 4982 MADDE 21 | 4 | 6698 MADDE 15 |
| h08 | zor | Erkek bir memur, çocuğu doğduktan sonra maaş almadan iki yıla yakın evde kalabilir mi? | 657 MADDE 108 | 3 | 657 EK MADDE 43 |
| h06 | zor | Eskiden üye olduğum bir alışveriş sitesinden hakkımdaki her şeyi kalıcı olarak ortadan kaldırmasını isteyebilir miyim? | 6698 MADDE 7 | 2 | 6698 MADDE 11 |
| h09 | zor | Kayınpederi vefat eden bir memur kaç gün izin alabilir? | 657 MADDE 104 | 2 | 657 MADDE 102 |

Cevap kalitesi ayrı ölçülür: `scripts/run_answers.py` (results/<ad>_answers/).

Notlar günlük dosyada: `results/notlar/day2.md`
