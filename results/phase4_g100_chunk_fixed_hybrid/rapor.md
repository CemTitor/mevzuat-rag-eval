# Rapor: phase4_g100_chunk_fixed_hybrid

- **Tarih:** 2026-12-11
- **Retriever:** `hybrid`  |  **Koleksiyon:** `mevzuat_fixed`
- **Soru seti:** 100 soru (hash `7159cb6dd5`)
- **Köken dağılımı:** web_kvkk_100_soru: 50, web_kvkk_100_soru_birlesik: 3, web_akdeniz_657_test: 37, web_memurlar_net_izinler: 10
- **Süre:** 6.8 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| tek_madde | 96 | 0.75 | 0.91 | 0.95 | 0.97 | 0.84 |
| cok_madde | 4 | 0.75 | 0.75 | 0.88 | 0.88 | 1.00 |
| **TOPLAM** | 100 | 0.75 | 0.90 | 0.94 | 0.96 | 0.84 |

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| web_kvkk_100_soru | 50 | 0.68 | 0.92 | 0.79 |
| web_kvkk_100_soru_birlesik | 3 | 0.83 | 0.83 | 1.00 |
| web_akdeniz_657_test | 37 | 0.85 | 0.97 | 0.91 |
| web_memurlar_net_izinler | 10 | 0.70 | 1.00 | 0.83 |

Not: cok_madde'de iki madde aynı anda 1. sırada olamaz, bu yüzden Recall@1 en fazla 0.50 olur ve TOPLAM Recall@1'i aşağı çeker. Fazlar arası karşılaştırmada Recall@5 ve MRR'a bak.

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| kv01 | tek_madde | Kişisel Verilerin Korunması Kanunu ne zaman yürürlüğe girdi? | 6698 MADDE 32 | >20 | 6698 GİRİŞ |
| kv49 | tek_madde | Kişisel Verileri Koruma Kurumunun gelirleri nelerdir? | 6698 MADDE 29 | >20 | 6698 MADDE 18 |
| dm31 | tek_madde | 657'ye göre geçici personel kimdir? | 657 MADDE 4 | >20 | 657 GEÇİCİ MADDE 2 |
| kv53 | cok_madde | Hakkımdaki verilerin silinmesini kimden ve nasıl isteyebilirim? | 6698 MADDE 11, 6698 MADDE 13 | 1, 11 | 6698 MADDE 10 |
| kv05 | tek_madde | KVKK'da kısmi istisna halleri nelerdir? | 6698 MADDE 28 | 10 | 657 GEÇİCİ MADDE 41 |
| kv03 | tek_madde | KVKK kimleri kapsar? | 6698 MADDE 2 | 6 | 6698 MADDE 24 |
| kv04 | tek_madde | KVKK hangi durumlarda hiç uygulanmaz (tam istisna halleri)? | 6698 MADDE 28 | 5 | 6698 MADDE 9 |
| kv42 | tek_madde | Kamu kurumları KVKK'yı ihlal ederse ne olur? | 6698 MADDE 18 | 5 | 6698 MADDE 13 |
| dm19 | cok_madde | Memur görevden ayrıldıktan sonra kamu hizmetine ilişkin gizli bilgileri açıklayabilir mi, açıklarsa cezası nedir? | 657 MADDE 31, 657 MADDE 125 | 1, 5 | 657 MADDE 29 |
| kv24 | tek_madde | Veri sorumlusunun veri güvenliğine ilişkin yükümlülükleri nelerdir? | 6698 MADDE 12 | 4 | 6698 MADDE 22 |
| dm12 | tek_madde | Memurluktan çıkarma cezasını kim verir? | 657 MADDE 126 | 4 | 657 MADDE 127 |
| kv14 | tek_madde | Kişisel veriler ne kadar süre saklanabilir? | 6698 MADDE 4 | 3 | 6698 GEÇİCİ MADDE 1 |
| dm47 | tek_madde | Askere giden memurun durumu nedir? | 657 MADDE 108 | 3 | 657 MADDE 105 |
| kv08 | tek_madde | Kişisel verilerin işlenmesi ne demektir? | 6698 MADDE 3 | 2 | 6698 MADDE 28 |
| kv12 | tek_madde | Kişisel verilerin anonim hale getirilmesi ne demektir? | 6698 MADDE 3 | 2 | 6698 MADDE 6 |
| kv20 | tek_madde | Kişisel verilerin yurt içinde üçüncü kişilere aktarılması nasıl düzenlenmiştir? | 6698 MADDE 8 | 2 | 6698 MADDE 9 |
| kv22 | tek_madde | Veri sorumlusunun aydınlatma yükümlülüğü neleri kapsar? | 6698 MADDE 10 | 2 | 6698 MADDE 28 |
| kv34 | tek_madde | Veri sorumlusu Kurulun bilgi ve belge taleplerine ne kadar sürede cevap vermelidir? | 6698 MADDE 15 | 2 | 6698 MADDE 13 |
| kv36 | tek_madde | Kurulun ihlal kararlarını kim, ne kadar sürede yerine getirir? | 6698 MADDE 15 | 2 | 4734 GEÇİCİ MADDE 5 |
| kv44 | tek_madde | Kişisel Verileri Koruma Kurumunun görevleri nelerdir? | 6698 MADDE 20 | 2 | 6698 MADDE 18 |
| kv46 | tek_madde | Kurul üyelerinin görev süresi kaç yıldır? | 6698 MADDE 21 | 2 | 4982 MADDE 14 |
| dm01 | tek_madde | Devlet memurları şikâyetlerini hangi yolla yapar? | 657 MADDE 21 | 2 | 657 MADDE 22 |
| dm05 | tek_madde | Memura hastalık nedeniyle en çok ne kadar izin verilebilir? | 657 MADDE 105 | 2 | 657 MADDE 107 |
| dm28 | tek_madde | Memurluğa giriş, ilerleme ve görevin sona ermesi 657'de hangi ilkeye dayandırılmıştır? | 657 MADDE 3 | 2 | 657 GEÇİCİ MADDE 9 |
| dm41 | tek_madde | Eşi doğum yapan memura kaç gün babalık izni verilir? | 657 MADDE 104 | 2 | 657 MADDE 107 |
| dm42 | tek_madde | Memur evlenince veya yakını vefat edince kaç gün izin alır? | 657 MADDE 104 | 2 | 657 MADDE 108 |

Cevap kalitesi ayrı ölçülür: `scripts/run_answers.py` (results/<ad>_answers/).

Notlar faz dosyasında: `results/notlar/phase4.md`
