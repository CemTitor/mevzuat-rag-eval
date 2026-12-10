# Rapor: phase4_g100_bm25

- **Tarih:** 2026-12-10
- **Retriever:** `bm25`  |  **Koleksiyon:** `mevzuat_clean`
- **Soru seti:** 100 soru (hash `7159cb6dd5`)
- **Köken dağılımı:** web_kvkk_100_soru: 50, web_kvkk_100_soru_birlesik: 3, web_akdeniz_657_test: 37, web_memurlar_net_izinler: 10
- **Süre:** 0.1 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| tek_madde | 96 | 0.51 | 0.74 | 0.80 | 0.86 | 0.64 |
| cok_madde | 4 | 0.25 | 0.62 | 0.62 | 0.88 | 0.66 |
| **TOPLAM** | 100 | 0.50 | 0.73 | 0.80 | 0.86 | 0.64 |

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| web_kvkk_100_soru | 50 | 0.40 | 0.76 | 0.56 |
| web_kvkk_100_soru_birlesik | 3 | 0.17 | 0.50 | 0.55 |
| web_akdeniz_657_test | 37 | 0.61 | 0.84 | 0.72 |
| web_memurlar_net_izinler | 10 | 0.70 | 0.90 | 0.78 |

Not: cok_madde'de iki madde aynı anda 1. sırada olamaz, bu yüzden Recall@1 en fazla 0.50 olur ve TOPLAM Recall@1'i aşağı çeker. Fazlar arası karşılaştırmada Recall@5 ve MRR'a bak.

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| kv01 | tek_madde | Kişisel Verilerin Korunması Kanunu ne zaman yürürlüğe girdi? | 6698 MADDE 32 | >20 | 6698 GİRİŞ |
| kv03 | tek_madde | KVKK kimleri kapsar? | 6698 MADDE 2 | >20 | 657 MADDE 36 |
| kv04 | tek_madde | KVKK hangi durumlarda hiç uygulanmaz (tam istisna halleri)? | 6698 MADDE 28 | >20 | 657 GEÇİCİ MADDE 4 |
| kv05 | tek_madde | KVKK'da kısmi istisna halleri nelerdir? | 6698 MADDE 28 | >20 | 4734 MADDE 58 |
| kv23 | tek_madde | KVKK'ya göre ilgili kişinin hakları nelerdir? | 6698 MADDE 11 | >20 | 6698 MADDE 10 |
| kv42 | tek_madde | Kamu kurumları KVKK'yı ihlal ederse ne olur? | 6698 MADDE 18 | >20 | 6698 MADDE 28 |
| kv49 | tek_madde | Kişisel Verileri Koruma Kurumunun gelirleri nelerdir? | 6698 MADDE 29 | >20 | 6698 MADDE 26 |
| kv53 | cok_madde | Hakkımdaki verilerin silinmesini kimden ve nasıl isteyebilirim? | 6698 MADDE 11, 6698 MADDE 13 | 1, >20 | 6698 MADDE 11 |
| dm01 | tek_madde | Devlet memurları şikâyetlerini hangi yolla yapar? | 657 MADDE 21 | >20 | 657 GEÇİCİ MADDE 4 |
| dm31 | tek_madde | 657'ye göre geçici personel kimdir? | 657 MADDE 4 | >20 | 4734 GEÇİCİ MADDE 12 |
| dm47 | tek_madde | Askere giden memurun durumu nedir? | 657 MADDE 108 | >20 | 657 MADDE 157 |
| kv45 | tek_madde | Kişisel Verileri Koruma Kurulu kaç üyeden oluşur? | 6698 MADDE 21 | 19 | 6698 MADDE 26 |
| dm12 | tek_madde | Memurluktan çıkarma cezasını kim verir? | 657 MADDE 126 | 15 | 657 MADDE 128 |
| kv24 | tek_madde | Veri sorumlusunun veri güvenliğine ilişkin yükümlülükleri nelerdir? | 6698 MADDE 12 | 12 | 6698 MADDE 22 |
| dm29 | tek_madde | Memurlara hangi görevler ikinci görev olarak verilebilir? | 657 MADDE 88 | 9 | 657 MADDE 86 |
| dm16 | tek_madde | Memurun derece yükselmesi için hangi şartlar aranır? | 657 MADDE 68 | 8 | 657 MADDE 179 |
| kv18 | tek_madde | Özel nitelikli kişisel veriler hangi şartlarda işlenebilir? | 6698 MADDE 6 | 7 | 6698 MADDE 4 |
| kv36 | tek_madde | Kurulun ihlal kararlarını kim, ne kadar sürede yerine getirir? | 6698 MADDE 15 | 7 | 6698 MADDE 25 |
| kv52 | cok_madde | Sağlık verisi özel nitelikli veri midir ve hangi şartlarda işlenebilir? | 6698 MADDE 6 | 7 | 6698 MADDE 10 |
| dm21 | tek_madde | Uyarma cezası nedir? | 657 MADDE 125 | 7 | 657 MADDE 126 |
| kv29 | tek_madde | Veri sorumlusu ilgili kişinin talebine nasıl cevap verebilir? | 6698 MADDE 13 | 6 | 6698 MADDE 9 |
| kv43 | tek_madde | Kişisel Verileri Koruma Kurumunun hukuki statüsü nedir? | 6698 MADDE 19 | 5 | 6698 MADDE 26 |
| kv44 | tek_madde | Kişisel Verileri Koruma Kurumunun görevleri nelerdir? | 6698 MADDE 20 | 5 | 6698 MADDE 26 |
| kv02 | tek_madde | KVKK'nın amacı nedir? | 6698 MADDE 1 | 4 | 657 MADDE 124 |
| kv07 | tek_madde | Özel nitelikli kişisel veriler nelerdir? | 6698 MADDE 6 | 4 | 6698 MADDE 5 |
| kv22 | tek_madde | Veri sorumlusunun aydınlatma yükümlülüğü neleri kapsar? | 6698 MADDE 10 | 4 | 6698 MADDE 9 |
| dm18 | tek_madde | Başka kuruma yer değiştirerek atanan memurun aylığı nerede ödenir? | 657 MADDE 169 | 4 | 657 MADDE 161 |
| kv12 | tek_madde | Kişisel verilerin anonim hale getirilmesi ne demektir? | 6698 MADDE 3 | 3 | 6698 MADDE 6 |
| kv15 | tek_madde | Kişisel verilerin işlenme şartları nelerdir? | 6698 MADDE 5 | 3 | 6698 MADDE 4 |
| kv27 | tek_madde | Veri sorumlusuna yapılan başvuru ücretli midir? | 6698 MADDE 13 | 3 | 6698 MADDE 12 |
| kv51 | cok_madde | Veri sorumlusu başvuruma cevap vermezse ne kadar beklemeliyim ve Kurula ne zamana kadar şikâyet edebilirim? | 6698 MADDE 13, 6698 MADDE 14 | 3, 2 | 6698 MADDE 15 |
| dm05 | tek_madde | Memura hastalık nedeniyle en çok ne kadar izin verilebilir? | 657 MADDE 105 | 3 | 657 MADDE 108 |
| dm11 | tek_madde | Devlet memurlarına verilebilecek disiplin cezaları nelerdir? | 657 MADDE 125 | 3 | 657 MADDE 123 |
| dm19 | cok_madde | Memur görevden ayrıldıktan sonra kamu hizmetine ilişkin gizli bilgileri açıklayabilir mi, açıklarsa cezası nedir? | 657 MADDE 31, 657 MADDE 125 | 1, 3 | 657 MADDE 31 |
| dm26 | tek_madde | Atandığı göreve süresinde başlamayan kişi kaç yıl memur olarak istihdam edilemez? | 657 MADDE 63 | 3 | 657 MADDE 4 |
| dm38 | tek_madde | Memurun yıllık izni kaç gündür? | 657 MADDE 102 | 3 | 657 MADDE 104 |
| kv06 | tek_madde | Kişisel veri nedir? | 6698 MADDE 3 | 2 | 6698 MADDE 16 |
| kv08 | tek_madde | Kişisel verilerin işlenmesi ne demektir? | 6698 MADDE 3 | 2 | 6698 MADDE 28 |
| kv20 | tek_madde | Kişisel verilerin yurt içinde üçüncü kişilere aktarılması nasıl düzenlenmiştir? | 6698 MADDE 8 | 2 | 6698 MADDE 11 |
| kv21 | tek_madde | Kişisel veriler yurt dışına hangi durumlarda aktarılabilir? | 6698 MADDE 9 | 2 | 6698 MADDE 8 |
| kv26 | tek_madde | Veri sorumlusuna başvuru nasıl yapılır? | 6698 MADDE 13 | 2 | 6698 MADDE 12 |
| kv28 | tek_madde | Veri sorumlusu ilgili kişinin başvurusunu ne kadar sürede sonuçlandırmalıdır? | 6698 MADDE 13 | 2 | 6698 MADDE 9 |
| kv37 | tek_madde | Kurul veri işlemeyi durdurabilir mi? | 6698 MADDE 15 | 2 | 6698 MADDE 9 |
| kv38 | tek_madde | Veri Sorumluları Sicili nedir? | 6698 MADDE 16 | 2 | 6698 MADDE 15 |
| kv47 | tek_madde | Kurul üyeleri nerede yemin eder? | 6698 MADDE 21 | 2 | 4734 MADDE 53 |
| kv50 | tek_madde | Kanunun yayımından önce işlenmiş kişisel veriler için geçiş süresi var mıdır? | 6698 GEÇİCİ MADDE 1 | 2 | 6698 MADDE 7 |
| dm06 | tek_madde | Memur tüketim kooperatifinin yönetim kurulunda görev alabilir mi? | 657 MADDE 28 | 2 | 657 MADDE 129 |
| dm13 | tek_madde | Disiplin soruşturmasında memura savunma için en az ne kadar süre verilir? | 657 MADDE 130 | 2 | 657 MADDE 108 |
| dm22 | tek_madde | Özürsüz olarak işe geç gelen memura hangi disiplin cezası verilir? | 657 MADDE 125 | 2 | 657 MADDE 126 |
| dm24 | tek_madde | İş arkadaşına söz veya hareketle sataşan memura hangi disiplin cezası verilir? | 657 MADDE 125 | 2 | 657 MADDE 126 |
| dm45 | tek_madde | Ağır hastalığı olan yakınına bakan memura refakat izni verilir mi? | 657 MADDE 105 | 2 | 657 MADDE 104 |

Cevap kalitesi ayrı ölçülür: `scripts/run_answers.py` (results/<ad>_answers/).

Notlar faz dosyasında: `results/notlar/phase4.md`
