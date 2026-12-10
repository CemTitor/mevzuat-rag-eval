# Rapor: phase4_g100_hybrid

- **Tarih:** 2026-12-10
- **Retriever:** `hybrid`  |  **Koleksiyon:** `mevzuat_clean`
- **Soru seti:** 100 soru (hash `7159cb6dd5`)
- **Köken dağılımı:** web_kvkk_100_soru: 50, web_kvkk_100_soru_birlesik: 3, web_akdeniz_657_test: 37, web_memurlar_net_izinler: 10
- **Süre:** 7.1 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| tek_madde | 96 | 0.65 | 0.86 | 0.90 | 0.95 | 0.76 |
| cok_madde | 4 | 0.38 | 0.88 | 0.88 | 0.88 | 0.88 |
| **TOPLAM** | 100 | 0.64 | 0.86 | 0.90 | 0.94 | 0.77 |

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| web_kvkk_100_soru | 50 | 0.52 | 0.86 | 0.68 |
| web_kvkk_100_soru_birlesik | 3 | 0.33 | 0.83 | 0.83 |
| web_akdeniz_657_test | 37 | 0.74 | 0.95 | 0.84 |
| web_memurlar_net_izinler | 10 | 0.90 | 0.90 | 0.91 |

Not: cok_madde'de iki madde aynı anda 1. sırada olamaz, bu yüzden Recall@1 en fazla 0.50 olur ve TOPLAM Recall@1'i aşağı çeker. Fazlar arası karşılaştırmada Recall@5 ve MRR'a bak.

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| kv01 | tek_madde | Kişisel Verilerin Korunması Kanunu ne zaman yürürlüğe girdi? | 6698 MADDE 32 | >20 | 6698 GİRİŞ |
| kv49 | tek_madde | Kişisel Verileri Koruma Kurumunun gelirleri nelerdir? | 6698 MADDE 29 | >20 | 6698 MADDE 26 |
| kv53 | cok_madde | Hakkımdaki verilerin silinmesini kimden ve nasıl isteyebilirim? | 6698 MADDE 11, 6698 MADDE 13 | 1, >20 | 6698 MADDE 11 |
| dm47 | tek_madde | Askere giden memurun durumu nedir? | 657 MADDE 108 | 17 | 657 MADDE 105 |
| kv45 | tek_madde | Kişisel Verileri Koruma Kurulu kaç üyeden oluşur? | 6698 MADDE 21 | 14 | 6698 MADDE 26 |
| kv03 | tek_madde | KVKK kimleri kapsar? | 6698 MADDE 2 | 11 | 657 MADDE 36 |
| dm01 | tek_madde | Devlet memurları şikâyetlerini hangi yolla yapar? | 657 MADDE 21 | 9 | 657 MADDE 20 |
| dm31 | tek_madde | 657'ye göre geçici personel kimdir? | 657 MADDE 4 | 9 | 657 GEÇİCİ MADDE 4 |
| kv23 | tek_madde | KVKK'ya göre ilgili kişinin hakları nelerdir? | 6698 MADDE 11 | 8 | 6698 MADDE 10 |
| kv04 | tek_madde | KVKK hangi durumlarda hiç uygulanmaz (tam istisna halleri)? | 6698 MADDE 28 | 7 | 4734 EK MADDE 2 |
| kv24 | tek_madde | Veri sorumlusunun veri güvenliğine ilişkin yükümlülükleri nelerdir? | 6698 MADDE 12 | 7 | 6698 MADDE 22 |
| kv05 | tek_madde | KVKK'da kısmi istisna halleri nelerdir? | 6698 MADDE 28 | 5 | 657 GEÇİCİ MADDE 41 |
| dm12 | tek_madde | Memurluktan çıkarma cezasını kim verir? | 657 MADDE 126 | 4 | 657 MADDE 128 |
| dm29 | tek_madde | Memurlara hangi görevler ikinci görev olarak verilebilir? | 657 MADDE 88 | 4 | 657 MADDE 87 |
| kv11 | tek_madde | Veri işleyen kimdir? | 6698 MADDE 3 | 3 | 6698 MADDE 2 |
| kv18 | tek_madde | Özel nitelikli kişisel veriler hangi şartlarda işlenebilir? | 6698 MADDE 6 | 3 | 6698 MADDE 5 |
| kv22 | tek_madde | Veri sorumlusunun aydınlatma yükümlülüğü neleri kapsar? | 6698 MADDE 10 | 3 | 6698 MADDE 9 |
| kv44 | tek_madde | Kişisel Verileri Koruma Kurumunun görevleri nelerdir? | 6698 MADDE 20 | 3 | 6698 MADDE 19 |
| dm16 | tek_madde | Memurun derece yükselmesi için hangi şartlar aranır? | 657 MADDE 68 | 3 | 657 MADDE 64 |
| dm19 | cok_madde | Memur görevden ayrıldıktan sonra kamu hizmetine ilişkin gizli bilgileri açıklayabilir mi, açıklarsa cezası nedir? | 657 MADDE 31, 657 MADDE 125 | 1, 3 | 657 MADDE 31 |
| kv07 | tek_madde | Özel nitelikli kişisel veriler nelerdir? | 6698 MADDE 6 | 2 | 6698 MADDE 5 |
| kv12 | tek_madde | Kişisel verilerin anonim hale getirilmesi ne demektir? | 6698 MADDE 3 | 2 | 6698 MADDE 7 |
| kv15 | tek_madde | Kişisel verilerin işlenme şartları nelerdir? | 6698 MADDE 5 | 2 | 6698 MADDE 4 |
| kv21 | tek_madde | Kişisel veriler yurt dışına hangi durumlarda aktarılabilir? | 6698 MADDE 9 | 2 | 6698 MADDE 8 |
| kv27 | tek_madde | Veri sorumlusuna yapılan başvuru ücretli midir? | 6698 MADDE 13 | 2 | 6698 MADDE 12 |
| kv29 | tek_madde | Veri sorumlusu ilgili kişinin talebine nasıl cevap verebilir? | 6698 MADDE 13 | 2 | 6698 MADDE 10 |
| kv31 | tek_madde | Veri sorumlusuna başvurmadan doğrudan Kurula şikâyette bulunulabilir mi? | 6698 MADDE 14 | 2 | 6698 MADDE 13 |
| kv34 | tek_madde | Veri sorumlusu Kurulun bilgi ve belge taleplerine ne kadar sürede cevap vermelidir? | 6698 MADDE 15 | 2 | 6698 MADDE 13 |
| kv35 | tek_madde | Kurul şikâyete ne kadar sürede cevap vermek zorundadır? | 6698 MADDE 15 | 2 | 4734 MADDE 56 |
| kv42 | tek_madde | Kamu kurumları KVKK'yı ihlal ederse ne olur? | 6698 MADDE 18 | 2 | 6698 MADDE 28 |
| kv43 | tek_madde | Kişisel Verileri Koruma Kurumunun hukuki statüsü nedir? | 6698 MADDE 19 | 2 | 6698 MADDE 26 |
| kv47 | tek_madde | Kurul üyeleri nerede yemin eder? | 6698 MADDE 21 | 2 | 4734 MADDE 53 |
| kv52 | cok_madde | Sağlık verisi özel nitelikli veri midir ve hangi şartlarda işlenebilir? | 6698 MADDE 6 | 2 | 6698 MADDE 5 |
| dm05 | tek_madde | Memura hastalık nedeniyle en çok ne kadar izin verilebilir? | 657 MADDE 105 | 2 | 657 MADDE 108 |
| dm21 | tek_madde | Uyarma cezası nedir? | 657 MADDE 125 | 2 | 657 MADDE 126 |
| dm23 | tek_madde | Devlete ait araç ve gereçleri özel işinde kullanan memura hangi ceza verilir? | 657 MADDE 125 | 2 | 657 MADDE 16 |
| dm26 | tek_madde | Atandığı göreve süresinde başlamayan kişi kaç yıl memur olarak istihdam edilemez? | 657 MADDE 63 | 2 | 657 MADDE 4 |

Cevap kalitesi ayrı ölçülür: `scripts/run_answers.py` (results/<ad>_answers/).

Notlar faz dosyasında: `results/notlar/phase4.md`
