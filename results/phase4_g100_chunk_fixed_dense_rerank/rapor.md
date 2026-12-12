# Rapor: phase4_g100_chunk_fixed_dense_rerank

- **Tarih:** 2026-12-11
- **Retriever:** `dense_rerank`  |  **Koleksiyon:** `mevzuat_fixed`
- **Soru seti:** 100 soru (hash `7159cb6dd5`)
- **Köken dağılımı:** web_kvkk_100_soru: 50, web_kvkk_100_soru_birlesik: 3, web_akdeniz_657_test: 37, web_memurlar_net_izinler: 10
- **Süre:** 120.3 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| tek_madde | 96 | 0.85 | 0.99 | 0.99 | 0.99 | 0.92 |
| cok_madde | 4 | 0.75 | 0.75 | 0.88 | 1.00 | 1.00 |
| **TOPLAM** | 100 | 0.85 | 0.98 | 0.98 | 0.99 | 0.92 |

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| web_kvkk_100_soru | 50 | 0.82 | 0.98 | 0.90 |
| web_kvkk_100_soru_birlesik | 3 | 0.83 | 0.83 | 1.00 |
| web_akdeniz_657_test | 37 | 0.88 | 1.00 | 0.94 |
| web_memurlar_net_izinler | 10 | 0.90 | 1.00 | 0.95 |

Not: cok_madde'de iki madde aynı anda 1. sırada olamaz, bu yüzden Recall@1 en fazla 0.50 olur ve TOPLAM Recall@1'i aşağı çeker. Fazlar arası karşılaştırmada Recall@5 ve MRR'a bak.

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| kv49 | tek_madde | Kişisel Verileri Koruma Kurumunun gelirleri nelerdir? | 6698 MADDE 29 | >20 | 6698 MADDE 28 |
| kv53 | cok_madde | Hakkımdaki verilerin silinmesini kimden ve nasıl isteyebilirim? | 6698 MADDE 11, 6698 MADDE 13 | 1, 6 | 6698 MADDE 10 |
| dm19 | cok_madde | Memur görevden ayrıldıktan sonra kamu hizmetine ilişkin gizli bilgileri açıklayabilir mi, açıklarsa cezası nedir? | 657 MADDE 31, 657 MADDE 125 | 1, 4 | 657 MADDE 29 |
| kv14 | tek_madde | Kişisel veriler ne kadar süre saklanabilir? | 6698 MADDE 4 | 3 | 6698 GEÇİCİ MADDE 1 |
| dm16 | tek_madde | Memurun derece yükselmesi için hangi şartlar aranır? | 657 MADDE 68 | 3 | 657 MADDE 74 |
| dm31 | tek_madde | 657'ye göre geçici personel kimdir? | 657 MADDE 4 | 3 | 657 GEÇİCİ MADDE 43 |
| kv01 | tek_madde | Kişisel Verilerin Korunması Kanunu ne zaman yürürlüğe girdi? | 6698 MADDE 32 | 2 | 6698 GİRİŞ |
| kv02 | tek_madde | KVKK'nın amacı nedir? | 6698 MADDE 1 | 2 | 6698 MADDE 22 |
| kv12 | tek_madde | Kişisel verilerin anonim hale getirilmesi ne demektir? | 6698 MADDE 3 | 2 | 6698 MADDE 6 |
| kv16 | tek_madde | İlgili kişinin kendisi tarafından alenileştirilen veriler açık rıza olmadan işlenebilir mi? | 6698 MADDE 5 | 2 | 6698 MADDE 6 |
| kv20 | tek_madde | Kişisel verilerin yurt içinde üçüncü kişilere aktarılması nasıl düzenlenmiştir? | 6698 MADDE 8 | 2 | 6698 MADDE 9 |
| kv46 | tek_madde | Kurul üyelerinin görev süresi kaç yıldır? | 6698 MADDE 21 | 2 | 4982 MADDE 14 |
| kv47 | tek_madde | Kurul üyeleri nerede yemin eder? | 6698 MADDE 21 | 2 | 4734 MADDE 53 |
| dm12 | tek_madde | Memurluktan çıkarma cezasını kim verir? | 657 MADDE 126 | 2 | 657 MADDE 127 |
| dm25 | tek_madde | Gerçeğe aykırı rapor ve belge düzenleyen memura hangi ceza verilir? | 657 MADDE 125 | 2 | 4982 MADDE 29 |
| dm47 | tek_madde | Askere giden memurun durumu nedir? | 657 MADDE 108 | 2 | 657 MADDE 48 |

Cevap kalitesi ayrı ölçülür: `scripts/run_answers.py` (results/<ad>_answers/).

Notlar faz dosyasında: `results/notlar/phase4.md`
