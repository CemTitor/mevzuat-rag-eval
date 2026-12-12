# Rapor: phase4_g100_chunk_semantic_bm25

- **Tarih:** 2026-12-11
- **Retriever:** `bm25`  |  **Koleksiyon:** `mevzuat_semantic`
- **Soru seti:** 100 soru (hash `7159cb6dd5`)
- **Köken dağılımı:** web_kvkk_100_soru: 50, web_kvkk_100_soru_birlesik: 3, web_akdeniz_657_test: 37, web_memurlar_net_izinler: 10
- **Süre:** 0.1 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| tek_madde | 96 | 0.55 | 0.75 | 0.83 | 0.89 | 0.67 |
| cok_madde | 4 | 0.75 | 0.75 | 0.75 | 0.75 | 1.00 |
| **TOPLAM** | 100 | 0.56 | 0.75 | 0.83 | 0.88 | 0.68 |

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| web_kvkk_100_soru | 50 | 0.48 | 0.82 | 0.61 |
| web_kvkk_100_soru_birlesik | 3 | 0.83 | 0.83 | 1.00 |
| web_akdeniz_657_test | 37 | 0.61 | 0.82 | 0.71 |
| web_memurlar_net_izinler | 10 | 0.70 | 0.90 | 0.78 |

Not: cok_madde'de iki madde aynı anda 1. sırada olamaz, bu yüzden Recall@1 en fazla 0.50 olur ve TOPLAM Recall@1'i aşağı çeker. Fazlar arası karşılaştırmada Recall@5 ve MRR'a bak.

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| kv01 | tek_madde | Kişisel Verilerin Korunması Kanunu ne zaman yürürlüğe girdi? | 6698 MADDE 32 | >20 | 6698 GİRİŞ |
| kv03 | tek_madde | KVKK kimleri kapsar? | 6698 MADDE 2 | >20 | 657 MADDE 36 |
| kv04 | tek_madde | KVKK hangi durumlarda hiç uygulanmaz (tam istisna halleri)? | 6698 MADDE 28 | >20 | 6698 MADDE 9 |
| kv05 | tek_madde | KVKK'da kısmi istisna halleri nelerdir? | 6698 MADDE 28 | >20 | 657 GEÇİCİ MADDE 48 |
| kv23 | tek_madde | KVKK'ya göre ilgili kişinin hakları nelerdir? | 6698 MADDE 11 | >20 | 6698 MADDE 5 |
| kv42 | tek_madde | Kamu kurumları KVKK'yı ihlal ederse ne olur? | 6698 MADDE 18 | >20 | 6698 MADDE 14 |
| kv53 | cok_madde | Hakkımdaki verilerin silinmesini kimden ve nasıl isteyebilirim? | 6698 MADDE 11, 6698 MADDE 13 | 1, >20 | 6698 MADDE 11 |
| dm01 | tek_madde | Devlet memurları şikâyetlerini hangi yolla yapar? | 657 MADDE 21 | >20 | 657 GEÇİCİ MADDE 3 |
| dm31 | tek_madde | 657'ye göre geçici personel kimdir? | 657 MADDE 4 | >20 | 657 MADDE 48 |
| dm47 | tek_madde | Askere giden memurun durumu nedir? | 657 MADDE 108 | >20 | 657 MADDE 157 |
| kv49 | tek_madde | Kişisel Verileri Koruma Kurumunun gelirleri nelerdir? | 6698 MADDE 29 | 18 | 6698 MADDE 3 |
| dm12 | tek_madde | Memurluktan çıkarma cezasını kim verir? | 657 MADDE 126 | 16 | 657 MADDE 127 |
| dm19 | cok_madde | Memur görevden ayrıldıktan sonra kamu hizmetine ilişkin gizli bilgileri açıklayabilir mi, açıklarsa cezası nedir? | 657 MADDE 31, 657 MADDE 125 | 1, 11 | 657 MADDE 30 |
| dm04 | tek_madde | Göreve yeni başlayan aday memurun ilk aylığı ne zaman ödenir? | 657 MADDE 165 | 10 | 657 MADDE 189 |
| kv24 | tek_madde | Veri sorumlusunun veri güvenliğine ilişkin yükümlülükleri nelerdir? | 6698 MADDE 12 | 9 | 6698 MADDE 22 |
| dm16 | tek_madde | Memurun derece yükselmesi için hangi şartlar aranır? | 657 MADDE 68 | 9 | 657 MADDE 48 |
| kv36 | tek_madde | Kurulun ihlal kararlarını kim, ne kadar sürede yerine getirir? | 6698 MADDE 15 | 8 | 6698 MADDE 20 |
| dm18 | tek_madde | Başka kuruma yer değiştirerek atanan memurun aylığı nerede ödenir? | 657 MADDE 169 | 7 | 657 MADDE 180 |
| kv02 | tek_madde | KVKK'nın amacı nedir? | 6698 MADDE 1 | 5 | 657 MADDE 123 |
| kv45 | tek_madde | Kişisel Verileri Koruma Kurulu kaç üyeden oluşur? | 6698 MADDE 21 | 5 | 6698 MADDE 18 |
| dm21 | tek_madde | Uyarma cezası nedir? | 657 MADDE 125 | 5 | 657 MADDE 126 |
| dm26 | tek_madde | Atandığı göreve süresinde başlamayan kişi kaç yıl memur olarak istihdam edilemez? | 657 MADDE 63 | 5 | 657 MADDE 165 |
| kv08 | tek_madde | Kişisel verilerin işlenmesi ne demektir? | 6698 MADDE 3 | 4 | 6698 MADDE 28 |
| kv37 | tek_madde | Kurul veri işlemeyi durdurabilir mi? | 6698 MADDE 15 | 4 | 6698 MADDE 9 |
| kv47 | tek_madde | Kurul üyeleri nerede yemin eder? | 6698 MADDE 21 | 4 | 4734 MADDE 53 |
| dm05 | tek_madde | Memura hastalık nedeniyle en çok ne kadar izin verilebilir? | 657 MADDE 105 | 4 | 657 MADDE 108 |
| kv14 | tek_madde | Kişisel veriler ne kadar süre saklanabilir? | 6698 MADDE 4 | 3 | 6698 GEÇİCİ MADDE 1 |
| kv20 | tek_madde | Kişisel verilerin yurt içinde üçüncü kişilere aktarılması nasıl düzenlenmiştir? | 6698 MADDE 8 | 3 | 6698 MADDE 11 |
| kv29 | tek_madde | Veri sorumlusu ilgili kişinin talebine nasıl cevap verebilir? | 6698 MADDE 13 | 3 | 6698 MADDE 9 |
| kv43 | tek_madde | Kişisel Verileri Koruma Kurumunun hukuki statüsü nedir? | 6698 MADDE 19 | 3 | 6698 MADDE 3 |
| dm36 | tek_madde | 657'de memurların hizmet sınıflarından ilki hangisidir ve kimleri kapsar? | 657 MADDE 36 | 3 | 4734 EK MADDE 8 |
| dm45 | tek_madde | Ağır hastalığı olan yakınına bakan memura refakat izni verilir mi? | 657 MADDE 105 | 3 | 657 MADDE 104 |
| kv06 | tek_madde | Kişisel veri nedir? | 6698 MADDE 3 | 2 | 6698 MADDE 16 |
| kv10 | tek_madde | Açık rıza nedir? | 6698 MADDE 3 | 2 | 6698 MADDE 9 |
| kv11 | tek_madde | Veri işleyen kimdir? | 6698 MADDE 3 | 2 | 6698 MADDE 12 |
| kv12 | tek_madde | Kişisel verilerin anonim hale getirilmesi ne demektir? | 6698 MADDE 3 | 2 | 6698 MADDE 6 |
| kv17 | tek_madde | Veri sorumlusunun meşru menfaati için veri işlenmesi hangi koşulla mümkündür? | 6698 MADDE 5 | 2 | 6698 MADDE 9 |
| kv18 | tek_madde | Özel nitelikli kişisel veriler hangi şartlarda işlenebilir? | 6698 MADDE 6 | 2 | 6698 MADDE 4 |
| kv28 | tek_madde | Veri sorumlusu ilgili kişinin başvurusunu ne kadar sürede sonuçlandırmalıdır? | 6698 MADDE 13 | 2 | 6698 MADDE 9 |
| kv46 | tek_madde | Kurul üyelerinin görev süresi kaç yıldır? | 6698 MADDE 21 | 2 | 4982 MADDE 14 |
| dm06 | tek_madde | Memur tüketim kooperatifinin yönetim kurulunda görev alabilir mi? | 657 MADDE 28 | 2 | 657 MADDE 128 |
| dm08 | tek_madde | Üç kez başarı belgesi alan memura ne verilir? | 657 MADDE 122 | 2 | 657 MADDE 104 |
| dm22 | tek_madde | Özürsüz olarak işe geç gelen memura hangi disiplin cezası verilir? | 657 MADDE 125 | 2 | 657 MADDE 126 |
| dm24 | tek_madde | İş arkadaşına söz veya hareketle sataşan memura hangi disiplin cezası verilir? | 657 MADDE 125 | 2 | 657 MADDE 126 |
| dm38 | tek_madde | Memurun yıllık izni kaç gündür? | 657 MADDE 102 | 2 | 657 MADDE 104 |

Cevap kalitesi ayrı ölçülür: `scripts/run_answers.py` (results/<ad>_answers/).

Notlar faz dosyasında: `results/notlar/phase4.md`
