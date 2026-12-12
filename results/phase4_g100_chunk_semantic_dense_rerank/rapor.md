# Rapor: phase4_g100_chunk_semantic_dense_rerank

- **Tarih:** 2026-12-11
- **Retriever:** `dense_rerank`  |  **Koleksiyon:** `mevzuat_semantic`
- **Soru seti:** 100 soru (hash `7159cb6dd5`)
- **Köken dağılımı:** web_kvkk_100_soru: 50, web_kvkk_100_soru_birlesik: 3, web_akdeniz_657_test: 37, web_memurlar_net_izinler: 10
- **Süre:** 188.5 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| tek_madde | 96 | 0.83 | 0.94 | 0.96 | 0.97 | 0.89 |
| cok_madde | 4 | 0.62 | 0.88 | 1.00 | 1.00 | 0.88 |
| **TOPLAM** | 100 | 0.82 | 0.94 | 0.96 | 0.97 | 0.89 |

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| web_kvkk_100_soru | 50 | 0.82 | 0.94 | 0.87 |
| web_kvkk_100_soru_birlesik | 3 | 0.67 | 1.00 | 0.83 |
| web_akdeniz_657_test | 37 | 0.88 | 0.97 | 0.93 |
| web_memurlar_net_izinler | 10 | 0.70 | 1.00 | 0.82 |

Not: cok_madde'de iki madde aynı anda 1. sırada olamaz, bu yüzden Recall@1 en fazla 0.50 olur ve TOPLAM Recall@1'i aşağı çeker. Fazlar arası karşılaştırmada Recall@5 ve MRR'a bak.

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| kv01 | tek_madde | Kişisel Verilerin Korunması Kanunu ne zaman yürürlüğe girdi? | 6698 MADDE 32 | >20 | 6698 GİRİŞ |
| kv49 | tek_madde | Kişisel Verileri Koruma Kurumunun gelirleri nelerdir? | 6698 MADDE 29 | >20 | 6698 MADDE 18 |
| dm28 | tek_madde | Memurluğa giriş, ilerleme ve görevin sona ermesi 657'de hangi ilkeye dayandırılmıştır? | 657 MADDE 3 | >20 | 657 MADDE 1 |
| kv14 | tek_madde | Kişisel veriler ne kadar süre saklanabilir? | 6698 MADDE 4 | 10 | 6698 GEÇİCİ MADDE 1 |
| dm19 | cok_madde | Memur görevden ayrıldıktan sonra kamu hizmetine ilişkin gizli bilgileri açıklayabilir mi, açıklarsa cezası nedir? | 657 MADDE 31, 657 MADDE 125 | 1, 5 | 657 MADDE 30 |
| dm31 | tek_madde | 657'ye göre geçici personel kimdir? | 657 MADDE 4 | 4 | 657 MADDE 164 |
| dm47 | tek_madde | Askere giden memurun durumu nedir? | 657 MADDE 108 | 4 | 657 MADDE 48 |
| kv20 | tek_madde | Kişisel verilerin yurt içinde üçüncü kişilere aktarılması nasıl düzenlenmiştir? | 6698 MADDE 8 | 3 | 6698 MADDE 9 |
| kv23 | tek_madde | KVKK'ya göre ilgili kişinin hakları nelerdir? | 6698 MADDE 11 | 3 | 6698 MADDE 9 |
| kv46 | tek_madde | Kurul üyelerinin görev süresi kaç yıldır? | 6698 MADDE 21 | 3 | 4982 MADDE 14 |
| kv53 | cok_madde | Hakkımdaki verilerin silinmesini kimden ve nasıl isteyebilirim? | 6698 MADDE 11, 6698 MADDE 13 | 2, 3 | 6698 MADDE 6 |
| kv30 | tek_madde | Kurula şikâyet hangi süre içinde yapılmalıdır? | 6698 MADDE 14 | 2 | 4734 MADDE 55 |
| kv45 | tek_madde | Kişisel Verileri Koruma Kurulu kaç üyeden oluşur? | 6698 MADDE 21 | 2 | 6698 MADDE 33 |
| kv47 | tek_madde | Kurul üyeleri nerede yemin eder? | 6698 MADDE 21 | 2 | 4734 MADDE 53 |
| dm12 | tek_madde | Memurluktan çıkarma cezasını kim verir? | 657 MADDE 126 | 2 | 657 MADDE 128 |
| dm16 | tek_madde | Memurun derece yükselmesi için hangi şartlar aranır? | 657 MADDE 68 | 2 | 657 MADDE 64 |
| dm39 | tek_madde | Kullanılmayan yıllık izin sonraki yıllara devreder mi? | 657 MADDE 103 | 2 | 657 MADDE 86 |
| dm43 | tek_madde | Memura başka mazeretler için ne kadar izin verilebilir? | 657 MADDE 104 | 2 | 657 MADDE 105 |

Cevap kalitesi ayrı ölçülür: `scripts/run_answers.py` (results/<ad>_answers/).

Notlar faz dosyasında: `results/notlar/phase4.md`
