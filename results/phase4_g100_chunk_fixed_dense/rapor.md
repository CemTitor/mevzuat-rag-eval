# Rapor: phase4_g100_chunk_fixed_dense

- **Tarih:** 2026-12-11
- **Retriever:** `dense`  |  **Koleksiyon:** `mevzuat_fixed`
- **Soru seti:** 100 soru (hash `7159cb6dd5`)
- **Köken dağılımı:** web_kvkk_100_soru: 50, web_kvkk_100_soru_birlesik: 3, web_akdeniz_657_test: 37, web_memurlar_net_izinler: 10
- **Süre:** 6.3 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| tek_madde | 96 | 0.76 | 0.91 | 0.96 | 0.98 | 0.84 |
| cok_madde | 4 | 0.62 | 0.75 | 0.88 | 1.00 | 0.88 |
| **TOPLAM** | 100 | 0.76 | 0.90 | 0.95 | 0.98 | 0.85 |

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| web_kvkk_100_soru | 50 | 0.70 | 0.92 | 0.80 |
| web_kvkk_100_soru_birlesik | 3 | 0.67 | 1.00 | 0.83 |
| web_akdeniz_657_test | 37 | 0.80 | 0.99 | 0.88 |
| web_memurlar_net_izinler | 10 | 0.90 | 1.00 | 0.93 |

Not: cok_madde'de iki madde aynı anda 1. sırada olamaz, bu yüzden Recall@1 en fazla 0.50 olur ve TOPLAM Recall@1'i aşağı çeker. Fazlar arası karşılaştırmada Recall@5 ve MRR'a bak.

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| kv49 | tek_madde | Kişisel Verileri Koruma Kurumunun gelirleri nelerdir? | 6698 MADDE 29 | >20 | 6698 MADDE 19 |
| kv01 | tek_madde | Kişisel Verilerin Korunması Kanunu ne zaman yürürlüğe girdi? | 6698 MADDE 32 | 14 | 6698 GİRİŞ |
| dm19 | cok_madde | Memur görevden ayrıldıktan sonra kamu hizmetine ilişkin gizli bilgileri açıklayabilir mi, açıklarsa cezası nedir? | 657 MADDE 31, 657 MADDE 125 | 1, 9 | 657 MADDE 29 |
| kv14 | tek_madde | Kişisel veriler ne kadar süre saklanabilir? | 6698 MADDE 4 | 7 | 6698 GİRİŞ |
| kv02 | tek_madde | KVKK'nın amacı nedir? | 6698 MADDE 1 | 6 | 6698 MADDE 24 |
| kv53 | cok_madde | Hakkımdaki verilerin silinmesini kimden ve nasıl isteyebilirim? | 6698 MADDE 11, 6698 MADDE 13 | 2, 5 | 6698 MADDE 6 |
| dm26 | tek_madde | Atandığı göreve süresinde başlamayan kişi kaç yıl memur olarak istihdam edilemez? | 657 MADDE 63 | 5 | 657 GEÇİCİ MADDE 48 |
| kv03 | tek_madde | KVKK kimleri kapsar? | 6698 MADDE 2 | 4 | 6698 MADDE 33 |
| kv30 | tek_madde | Kurula şikâyet hangi süre içinde yapılmalıdır? | 6698 MADDE 14 | 4 | 4734 MADDE 55 |
| dm30 | tek_madde | Kadrosu kaldırılan memur ne kadar sürede yeni kadroya atanır? | 657 MADDE 91 | 4 | 657 MADDE 92 |
| dm31 | tek_madde | 657'ye göre geçici personel kimdir? | 657 MADDE 4 | 4 | 657 MADDE 3 |
| kv22 | tek_madde | Veri sorumlusunun aydınlatma yükümlülüğü neleri kapsar? | 6698 MADDE 10 | 3 | 6698 MADDE 28 |
| dm06 | tek_madde | Memur tüketim kooperatifinin yönetim kurulunda görev alabilir mi? | 657 MADDE 28 | 3 | 657 MADDE 36 |
| dm47 | tek_madde | Askere giden memurun durumu nedir? | 657 MADDE 108 | 3 | 657 MADDE 82 |
| kv12 | tek_madde | Kişisel verilerin anonim hale getirilmesi ne demektir? | 6698 MADDE 3 | 2 | 6698 MADDE 6 |
| kv16 | tek_madde | İlgili kişinin kendisi tarafından alenileştirilen veriler açık rıza olmadan işlenebilir mi? | 6698 MADDE 5 | 2 | 6698 MADDE 6 |
| kv20 | tek_madde | Kişisel verilerin yurt içinde üçüncü kişilere aktarılması nasıl düzenlenmiştir? | 6698 MADDE 8 | 2 | 6698 MADDE 9 |
| kv23 | tek_madde | KVKK'ya göre ilgili kişinin hakları nelerdir? | 6698 MADDE 11 | 2 | 6698 MADDE 21 |
| kv32 | tek_madde | Kişilik hakları ihlal edilen ilgili kişi tazminat talep edebilir mi? | 6698 MADDE 14 | 2 | 6698 MADDE 11 |
| kv34 | tek_madde | Veri sorumlusu Kurulun bilgi ve belge taleplerine ne kadar sürede cevap vermelidir? | 6698 MADDE 15 | 2 | 6698 MADDE 13 |
| kv40 | tek_madde | Kişisel verilere ilişkin suçlar KVKK'da nasıl düzenlenmiştir? | 6698 MADDE 17 | 2 | 6698 GİRİŞ |
| kv46 | tek_madde | Kurul üyelerinin görev süresi kaç yıldır? | 6698 MADDE 21 | 2 | 4982 MADDE 14 |
| dm04 | tek_madde | Göreve yeni başlayan aday memurun ilk aylığı ne zaman ödenir? | 657 MADDE 165 | 2 | 657 MADDE 169 |
| dm21 | tek_madde | Uyarma cezası nedir? | 657 MADDE 125 | 2 | 657 MADDE 135 |
| dm25 | tek_madde | Gerçeğe aykırı rapor ve belge düzenleyen memura hangi ceza verilir? | 657 MADDE 125 | 2 | 4982 MADDE 29 |

Cevap kalitesi ayrı ölçülür: `scripts/run_answers.py` (results/<ad>_answers/).

Notlar faz dosyasında: `results/notlar/phase4.md`
