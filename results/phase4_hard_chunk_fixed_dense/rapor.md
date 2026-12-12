# Rapor: phase4_hard_chunk_fixed_dense

- **Tarih:** 2026-12-11
- **Retriever:** `dense`  |  **Koleksiyon:** `mevzuat_fixed`
- **Soru seti:** 10 soru (hash `e366c55158`)
- **Köken dağılımı:** manual_verified: 10
- **Süre:** 0.9 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| zor | 10 | 0.25 | 0.70 | 0.70 | 0.70 | 0.45 |
| **TOPLAM** | 10 | 0.25 | 0.70 | 0.70 | 0.70 | 0.45 |

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| manual_verified | 10 | 0.25 | 0.70 | 0.45 |

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| h01 | zor | Komşumun hangi hastalıkları olduğunu ve ne kadar kazandığını devlet dairesine dilekçe vererek öğrenebilir miyim? | 4982 MADDE 21 | >20 | 657 EK MADDE 38 |
| h03 | zor | Maaşlar düşük diye bir dairedeki bütün memurlar anlaşıp bir hafta işe gitmese buna izin var mı? | 657 MADDE 26 | >20 | 657 MADDE 108 |
| h07 | zor | Bakanlıktan, son on yılda hangi ilde kaç kişinin işe alındığını karşılaştıran yeni bir analiz hazırlayıp bana göndermesini isteyebilir miyim? | 4982 MADDE 7 | >20 | 657 MADDE 36 |
| h02 | zor | Ailemin fotoğraflarını ve telefon numaralarını evdeki bilgisayarımda saklamam kişisel verilerle ilgili kanuna tabi mi? | 6698 MADDE 28 | 3 | 6698 GİRİŞ |
| h09 | zor | Kayınpederi vefat eden bir memur kaç gün izin alabilir? | 657 MADDE 104 | 3 | 657 MADDE 105 |
| h10 | zor | Bir yazar romanında yaşayan gerçek kişilerin adlarını kullanırsa kişisel verileri koruma kanunu uygulanır mı? | 6698 MADDE 28 | 3 | 6698 MADDE 2 |
| h06 | zor | Eskiden üye olduğum bir alışveriş sitesinden hakkımdaki her şeyi kalıcı olarak ortadan kaldırmasını isteyebilir miyim? | 6698 MADDE 7 | 2 | 6698 MADDE 11 |

Cevap kalitesi ayrı ölçülür: `scripts/run_answers.py` (results/<ad>_answers/).

Notlar faz dosyasında: `results/notlar/phase4.md`
