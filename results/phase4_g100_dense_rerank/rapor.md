# Rapor: phase4_g100_dense_rerank

- **Tarih:** 2026-12-10
- **Retriever:** `dense_rerank`  |  **Koleksiyon:** `mevzuat_clean`
- **Soru seti:** 100 soru (hash `7159cb6dd5`)
- **Köken dağılımı:** web_kvkk_100_soru: 50, web_kvkk_100_soru_birlesik: 3, web_akdeniz_657_test: 37, web_memurlar_net_izinler: 10
- **Süre:** 200.2 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| tek_madde | 96 | 0.83 | 0.95 | 0.99 | 0.99 | 0.90 |
| cok_madde | 4 | 0.50 | 0.88 | 0.88 | 1.00 | 0.88 |
| **TOPLAM** | 100 | 0.82 | 0.94 | 0.98 | 0.99 | 0.90 |

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| web_kvkk_100_soru | 50 | 0.78 | 0.98 | 0.86 |
| web_kvkk_100_soru_birlesik | 3 | 0.50 | 0.83 | 0.83 |
| web_akdeniz_657_test | 37 | 0.88 | 1.00 | 0.93 |
| web_memurlar_net_izinler | 10 | 0.90 | 1.00 | 0.95 |

Not: cok_madde'de iki madde aynı anda 1. sırada olamaz, bu yüzden Recall@1 en fazla 0.50 olur ve TOPLAM Recall@1'i aşağı çeker. Fazlar arası karşılaştırmada Recall@5 ve MRR'a bak.

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| kv01 | tek_madde | Kişisel Verilerin Korunması Kanunu ne zaman yürürlüğe girdi? | 6698 MADDE 32 | >20 | 6698 GİRİŞ |
| kv53 | cok_madde | Hakkımdaki verilerin silinmesini kimden ve nasıl isteyebilirim? | 6698 MADDE 11, 6698 MADDE 13 | 2, 8 | 6698 MADDE 7 |
| kv22 | tek_madde | Veri sorumlusunun aydınlatma yükümlülüğü neleri kapsar? | 6698 MADDE 10 | 5 | 6698 MADDE 28 |
| kv45 | tek_madde | Kişisel Verileri Koruma Kurulu kaç üyeden oluşur? | 6698 MADDE 21 | 5 | 6698 MADDE 33 |
| dm16 | tek_madde | Memurun derece yükselmesi için hangi şartlar aranır? | 657 MADDE 68 | 5 | 657 MADDE 64 |
| dm31 | tek_madde | 657'ye göre geçici personel kimdir? | 657 MADDE 4 | 4 | 657 MADDE 1 |
| kv14 | tek_madde | Kişisel veriler ne kadar süre saklanabilir? | 6698 MADDE 4 | 3 | 6698 MADDE 9 |
| kv51 | cok_madde | Veri sorumlusu başvuruma cevap vermezse ne kadar beklemeliyim ve Kurula ne zamana kadar şikâyet edebilirim? | 6698 MADDE 13, 6698 MADDE 14 | 3, 1 | 6698 MADDE 14 |
| kv05 | tek_madde | KVKK'da kısmi istisna halleri nelerdir? | 6698 MADDE 28 | 2 | 6698 MADDE 27 |
| kv12 | tek_madde | Kişisel verilerin anonim hale getirilmesi ne demektir? | 6698 MADDE 3 | 2 | 6698 MADDE 7 |
| kv15 | tek_madde | Kişisel verilerin işlenme şartları nelerdir? | 6698 MADDE 5 | 2 | 6698 MADDE 4 |
| kv18 | tek_madde | Özel nitelikli kişisel veriler hangi şartlarda işlenebilir? | 6698 MADDE 6 | 2 | 6698 MADDE 5 |
| kv20 | tek_madde | Kişisel verilerin yurt içinde üçüncü kişilere aktarılması nasıl düzenlenmiştir? | 6698 MADDE 8 | 2 | 6698 MADDE 9 |
| kv23 | tek_madde | KVKK'ya göre ilgili kişinin hakları nelerdir? | 6698 MADDE 11 | 2 | 6698 MADDE 10 |
| kv24 | tek_madde | Veri sorumlusunun veri güvenliğine ilişkin yükümlülükleri nelerdir? | 6698 MADDE 12 | 2 | 6698 MADDE 11 |
| dm12 | tek_madde | Memurluktan çıkarma cezasını kim verir? | 657 MADDE 126 | 2 | 657 MADDE 128 |
| dm25 | tek_madde | Gerçeğe aykırı rapor ve belge düzenleyen memura hangi ceza verilir? | 657 MADDE 125 | 2 | 4982 MADDE 29 |
| dm47 | tek_madde | Askere giden memurun durumu nedir? | 657 MADDE 108 | 2 | 657 MADDE 48 |

Cevap kalitesi ayrı ölçülür: `scripts/run_answers.py` (results/<ad>_answers/).

Notlar faz dosyasında: `results/notlar/phase4.md`
