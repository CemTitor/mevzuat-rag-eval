# Rapor: phase4_g100_chunk_semantic_dense

- **Tarih:** 2026-12-11
- **Retriever:** `dense`  |  **Koleksiyon:** `mevzuat_semantic`
- **Soru seti:** 100 soru (hash `7159cb6dd5`)
- **Köken dağılımı:** web_kvkk_100_soru: 50, web_kvkk_100_soru_birlesik: 3, web_akdeniz_657_test: 37, web_memurlar_net_izinler: 10
- **Süre:** 6.3 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| tek_madde | 96 | 0.73 | 0.89 | 0.95 | 0.97 | 0.82 |
| cok_madde | 4 | 0.62 | 0.75 | 0.75 | 1.00 | 0.88 |
| **TOPLAM** | 100 | 0.72 | 0.88 | 0.94 | 0.97 | 0.83 |

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| web_kvkk_100_soru | 50 | 0.60 | 0.94 | 0.74 |
| web_kvkk_100_soru_birlesik | 3 | 0.67 | 0.83 | 0.83 |
| web_akdeniz_657_test | 37 | 0.88 | 0.96 | 0.93 |
| web_memurlar_net_izinler | 10 | 0.80 | 0.90 | 0.86 |

Not: cok_madde'de iki madde aynı anda 1. sırada olamaz, bu yüzden Recall@1 en fazla 0.50 olur ve TOPLAM Recall@1'i aşağı çeker. Fazlar arası karşılaştırmada Recall@5 ve MRR'a bak.

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| kv01 | tek_madde | Kişisel Verilerin Korunması Kanunu ne zaman yürürlüğe girdi? | 6698 MADDE 32 | >20 | 6698 GİRİŞ |
| kv49 | tek_madde | Kişisel Verileri Koruma Kurumunun gelirleri nelerdir? | 6698 MADDE 29 | >20 | 6698 MADDE 18 |
| dm28 | tek_madde | Memurluğa giriş, ilerleme ve görevin sona ermesi 657'de hangi ilkeye dayandırılmıştır? | 657 MADDE 3 | >20 | 657 GEÇİCİ MADDE 4 |
| kv14 | tek_madde | Kişisel veriler ne kadar süre saklanabilir? | 6698 MADDE 4 | 10 | 6698 GİRİŞ |
| kv53 | cok_madde | Hakkımdaki verilerin silinmesini kimden ve nasıl isteyebilirim? | 6698 MADDE 11, 6698 MADDE 13 | 2, 9 | 6698 MADDE 6 |
| dm47 | tek_madde | Askere giden memurun durumu nedir? | 657 MADDE 108 | 7 | 657 MADDE 84 |
| dm19 | cok_madde | Memur görevden ayrıldıktan sonra kamu hizmetine ilişkin gizli bilgileri açıklayabilir mi, açıklarsa cezası nedir? | 657 MADDE 31, 657 MADDE 125 | 1, 6 | 657 MADDE 30 |
| kv03 | tek_madde | KVKK kimleri kapsar? | 6698 MADDE 2 | 4 | 6698 MADDE 25 |
| kv05 | tek_madde | KVKK'da kısmi istisna halleri nelerdir? | 6698 MADDE 28 | 4 | 4734 MADDE 3 |
| kv08 | tek_madde | Kişisel verilerin işlenmesi ne demektir? | 6698 MADDE 3 | 4 | 6698 MADDE 4 |
| kv11 | tek_madde | Veri işleyen kimdir? | 6698 MADDE 3 | 4 | 6698 MADDE 11 |
| kv20 | tek_madde | Kişisel verilerin yurt içinde üçüncü kişilere aktarılması nasıl düzenlenmiştir? | 6698 MADDE 8 | 4 | 6698 MADDE 9 |
| kv30 | tek_madde | Kurula şikâyet hangi süre içinde yapılmalıdır? | 6698 MADDE 14 | 4 | 4734 MADDE 55 |
| kv23 | tek_madde | KVKK'ya göre ilgili kişinin hakları nelerdir? | 6698 MADDE 11 | 3 | 6698 MADDE 14 |
| kv02 | tek_madde | KVKK'nın amacı nedir? | 6698 MADDE 1 | 2 | 6698 MADDE 23 |
| kv12 | tek_madde | Kişisel verilerin anonim hale getirilmesi ne demektir? | 6698 MADDE 3 | 2 | 6698 MADDE 6 |
| kv17 | tek_madde | Veri sorumlusunun meşru menfaati için veri işlenmesi hangi koşulla mümkündür? | 6698 MADDE 5 | 2 | 6698 MADDE 6 |
| kv35 | tek_madde | Kurul şikâyete ne kadar sürede cevap vermek zorundadır? | 6698 MADDE 15 | 2 | 4734 MADDE 56 |
| kv40 | tek_madde | Kişisel verilere ilişkin suçlar KVKK'da nasıl düzenlenmiştir? | 6698 MADDE 17 | 2 | 6698 GİRİŞ |
| kv45 | tek_madde | Kişisel Verileri Koruma Kurulu kaç üyeden oluşur? | 6698 MADDE 21 | 2 | 6698 MADDE 27 |
| kv46 | tek_madde | Kurul üyelerinin görev süresi kaç yıldır? | 6698 MADDE 21 | 2 | 4982 MADDE 14 |
| kv47 | tek_madde | Kurul üyeleri nerede yemin eder? | 6698 MADDE 21 | 2 | 4734 MADDE 53 |
| kv48 | tek_madde | Kurul nasıl toplanır ve karar alır? | 6698 MADDE 23 | 2 | 4982 MADDE 14 |
| kv50 | tek_madde | Kanunun yayımından önce işlenmiş kişisel veriler için geçiş süresi var mıdır? | 6698 GEÇİCİ MADDE 1 | 2 | 6698 GİRİŞ |
| dm21 | tek_madde | Uyarma cezası nedir? | 657 MADDE 125 | 2 | 657 MADDE 126 |
| dm23 | tek_madde | Devlete ait araç ve gereçleri özel işinde kullanan memura hangi ceza verilir? | 657 MADDE 125 | 2 | 657 MADDE 11 |
| dm36 | tek_madde | 657'de memurların hizmet sınıflarından ilki hangisidir ve kimleri kapsar? | 657 MADDE 36 | 2 | 657 GEÇİCİ MADDE 2 |
| dm39 | tek_madde | Kullanılmayan yıllık izin sonraki yıllara devreder mi? | 657 MADDE 103 | 2 | 657 MADDE 77 |

Cevap kalitesi ayrı ölçülür: `scripts/run_answers.py` (results/<ad>_answers/).

Notlar faz dosyasında: `results/notlar/phase4.md`
