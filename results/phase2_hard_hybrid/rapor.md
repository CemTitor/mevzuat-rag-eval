# Rapor: phase2_hard_hybrid

- **Tarih:** 2026-12-10
- **Retriever:** `hybrid`  |  **Koleksiyon:** `mevzuat_clean`
- **Soru seti:** 10 soru (hash `e366c55158`)
- **Köken dağılımı:** manual_verified: 10
- **Süre:** 1.0 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| zor | 10 | 0.20 | 0.45 | 0.55 | 0.60 | 0.39 |
| **TOPLAM** | 10 | 0.20 | 0.45 | 0.55 | 0.60 | 0.39 |

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| manual_verified | 10 | 0.20 | 0.55 | 0.39 |

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| h03 | zor | Maaşlar düşük diye bir dairedeki bütün memurlar anlaşıp bir hafta işe gitmese buna izin var mı? | 657 MADDE 26 | >20 | 657 MADDE 104 |
| h07 | zor | Bakanlıktan, son on yılda hangi ilde kaç kişinin işe alındığını karşılaştıran yeni bir analiz hazırlayıp bana göndermesini isteyebilir miyim? | 4982 MADDE 7 | >20 | 657 MADDE 189 |
| h01 | zor | Komşumun hangi hastalıkları olduğunu ve ne kadar kazandığını devlet dairesine dilekçe vererek öğrenebilir miyim? | 4982 MADDE 21 | 16 | 657 MADDE 188 |
| h04 | zor | Bir firma, işi diğer herkesin yarı fiyatına yapacağını yazdı. İdare bu teklifi hemen elemeli mi? | 4734 MADDE 38 | 12 | 4734 MADDE 52 |
| h05 | zor | Bir ihalede rakipleriyle fiyatı gizlice ayarladığı ortaya çıkan firma ne kadar süre devlet işlerinden uzak tutulur? | 4734 MADDE 58, 4734 MADDE 59 | 2, 8 | 4734 MADDE 10 |
| h10 | zor | Bir yazar romanında yaşayan gerçek kişilerin adlarını kullanırsa kişisel verileri koruma kanunu uygulanır mı? | 6698 MADDE 28 | 4 | 6698 MADDE 3 |
| h02 | zor | Ailemin fotoğraflarını ve telefon numaralarını evdeki bilgisayarımda saklamam kişisel verilerle ilgili kanuna tabi mi? | 6698 MADDE 28 | 2 | 6698 MADDE 3 |
| h08 | zor | Erkek bir memur, çocuğu doğduktan sonra maaş almadan iki yıla yakın evde kalabilir mi? | 657 MADDE 108 | 2 | 657 MADDE 104 |

Cevap kalitesi ayrı ölçülür: `scripts/run_answers.py` (results/<ad>_answers/).

Notlar faz dosyasında: `results/notlar/phase2.md`
