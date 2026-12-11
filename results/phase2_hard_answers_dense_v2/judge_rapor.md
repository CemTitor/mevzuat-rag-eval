# Hakem raporu: phase2_hard_answers_dense_v2

- **Tarih:** 2026-12-10  |  **Hakem:** `qwen2.5:14b-instruct` (prompt `v1`)  |  **Cevap modeli:** `qwen2.5:7b-instruct` (prompt `v2`, `dense`)
- **Soru seti:** 10 soru (hash `e366c55158`)  |  **Süre:** 180.9 sn  |  **Bağlamı eşleşmeyen:** yok

| Kategori | n | Doğru | Kısmen | Yanlış | Ret | Doğruluk (hepsi) | Doğruluk (cevaplanan) | Faithfulness | Atıf doğruluğu | Desteklenmeyen atıf |
|---|---|---|---|---|---|---|---|---|---|---|
| zor | 10 | 2 | 1 | 1 | 6 | 0.25 | 0.62 | 0.75 | 0.88 | 1 |
| **TOPLAM** | 10 | 2 | 1 | 1 | 6 | 0.25 | 0.62 | 0.75 | 0.88 | 1 |

| Köken | n | Doğru | Kısmen | Yanlış | Ret | Doğruluk (hepsi) | Doğruluk (cevaplanan) | Faithfulness | Atıf doğruluğu | Desteklenmeyen atıf |
|---|---|---|---|---|---|---|---|---|---|---|
| manual_verified | 10 | 2 | 1 | 1 | 6 | 0.25 | 0.62 | 0.75 | 0.88 | 1 |
| **TOPLAM** | 10 | 2 | 1 | 1 | 6 | 0.25 | 0.62 | 0.75 | 0.88 | 1 |

### Nasıl okunur

- **Doğruluk (hepsi):** dogru=1, kismen=0.5, yanlis ve ret=0; cevaplı soruların ortalaması. **Cevaplanan:** yalnızca ret olmayanlar.
- **Faithfulness:** cevaptaki iddiaların bağlamda karşılığı olan oranı (cevap başına, sonra ortalama).
- **Atıf doğruluğu:** `[K]` etiketli iddiaların, etiketin gösterdiği madde tarafından gerçekten desteklenen oranı (tüm atıflı iddialar tek havuzda).
- Hakem de bir model; kararları aşağıdaki örnekle elle kontrol edilir.

## Yanlış ve kısmen doğru cevaplar

### h02 (yanlis)

**Soru:** Ailemin fotoğraflarını ve telefon numaralarını evdeki bilgisayarımda saklamam kişisel verilerle ilgili kanuna tabi mi?  
**Beklenen:** Hayır. Üçüncü kişilere verilmemek ve veri güvenliğine uyulmak kaydıyla, kişinin kendisi veya aynı konuttaki aile fertleriyle ilgili faaliyetlerde Kanun uygulanmaz.  
**Hakem:** Ceavap, soruya verilen cevap doğrultusunda ve kanun maddelerine uygun değil.

> Evet, ailemin fotoğraflarını ve telefon numaralarını evdeki bilgisayarda saklamak kişisel verilerle ilgili kanuna tabidir (MADDE 6 [K4]).

### h05 (kismen)

**Soru:** Bir ihalede rakipleriyle fiyatı gizlice ayarladığı ortaya çıkan firma ne kadar süre devlet işlerinden uzak tutulur?  
**Beklenen:** İdare bir yıldan az olmamak üzere iki yıla kadar ihalelerden yasaklar (M58). Ceza davasında mahkûmiyet olursa, idari yasağın bitiminden itibaren mahkeme kararıyla bir yıldan az olmamak üzere üç yıla kadar ayrıca yasaklanır (M59).  
**Hakem:** Cevap, ceza davasında mahkûmiyet olunca mahkeme kararıyla yasaklanma süresini doğru veriyor ancak ilk yasaklama süresini yanlış şekilde belirtiyor.

> İhalede rakipleriyle fiyatı gizlice ayarladığı bir firmanın, bu fiil veya davranış nedeniyle idarece 58. maddeye göre verilen yasaklama kararı, üç yıla kadar devlet işlerinden uzak tutulması gerekmektedir [K2].
> 
> Bu süre, idarece 58. maddenin ikinci fıkrasında belirtilen, haklarında ceza hükmolunanlar ve bu kişilerin sermayesinin yarısından fazlasına sahip olduğu sermaye şirketleri veya bu kişilerin ortağı olduğu şahıs şirketleri için de geçerlidir [K2].

## Desteklenmeyen atıflar

- **h02** [K4]: Ailemin fotoğraflarını ve telefon numaralarını evdeki bilgisayarda saklamak kişisel verilerle ilgili kanuna tabidir.

## Elle kontrol (10 rastgele karar, seed 42)

Her satırda hakemin kararına katılıp katılmadığını işaretle: `[x]` katılıyorum, `[ ]` katılmıyorum (nedenini yaz).

- [ ] **h02** hakem: **yanlis**, faithfulness 0.00, atıf 0.00. Soru: Ailemin fotoğraflarını ve telefon numaralarını evdeki bilgisayarımda saklamam kişisel verilerle ilgili kanuna tabi mi? / Beklenen: Hayır. Üçüncü kişilere verilmemek ve veri güvenliğine uyulmak kaydıyla, kişinin kendisi veya aynı konuttaki aile fertleriyle ilgili faaliyetlerde Kanun uygulanmaz.
  - Cevap: Evet, ailemin fotoğraflarını ve telefon numaralarını evdeki bilgisayarda saklamak kişisel verilerle ilgili kanuna tabidir (MADDE 6 [K4]).
  - Hakem gerekçesi: Ceavap, soruya verilen cevap doğrultusunda ve kanun maddelerine uygun değil.
- [ ] **h06** hakem: **dogru**, faithfulness 1.00, atıf 1.00. Soru: Eskiden üye olduğum bir alışveriş sitesinden hakkımdaki her şeyi kalıcı olarak ortadan kaldırmasını isteyebilir miyim? / Beklenen: Evet. İşleme sebebi ortadan kalkınca kişisel veriler ilgili kişinin talebiyle silinir, yok edilir veya anonim hâle getirilir.
  - Cevap: Evet, kalıcı olarak ortadan kaldırmanızı isteyebilirsiniz. Bu, mevzuatta belirtilen (e) bendine dayanarak kişisel verilerin silinmesini veya yok edilmesini istemek kapsamında yer almaktadır [K1][K2].
  - Hakem gerekçesi: Cevap, mevzuatta belirtilen kişisel verilerin silinmesi hakkını doğru bir şekilde açıklamaktadır.
- [ ] **h04** hakem: **dogru**, faithfulness 1.00, atıf 1.00. Soru: Bir firma, işi diğer herkesin yarı fiyatına yapacağını yazdı. İdare bu teklifi hemen elemeli mi? / Beklenen: Hayır. Aşırı düşük teklifi reddetmeden önce teklif sahibinden önemli bileşenlerle ilgili yazılı açıklama ister, açıklamayı değerlendirir.
  - Cevap: Hayır, idare bu teklifi hemen elemeli değildir. İhale komisyonu, aşırı düşük teklifleri değerlendirmek için belirlediği süre içinde teklif sahiplerinden ayrıntıları isteyebilir (Madde 38 [K1]). Bu durumda idare, teklif sahibinden gerekli bilgileri ve açıklamaları isteyebilir. Bu istek, teklif fiyatı üzerinde değişiklik yapmaya veya ihale şartlarını karşılamak için teklifi değiştirmeye yönelik deği
  - Hakem gerekçesi: Cevap, mevzuatın özünü doğru ve eksiksiz olarak ifade ediyor.
- [ ] **h05** hakem: **kismen**, faithfulness 1.00, atıf 1.00. Soru: Bir ihalede rakipleriyle fiyatı gizlice ayarladığı ortaya çıkan firma ne kadar süre devlet işlerinden uzak tutulur? / Beklenen: İdare bir yıldan az olmamak üzere iki yıla kadar ihalelerden yasaklar (M58). Ceza davasında mahkûmiyet olursa, idari yasağın bitiminden itibaren mahkeme kararıyla bir yıldan az olmamak üzere üç yıla kadar ayrıca yasaklanır (M59).
  - Cevap: İhalede rakipleriyle fiyatı gizlice ayarladığı bir firmanın, bu fiil veya davranış nedeniyle idarece 58. maddeye göre verilen yasaklama kararı, üç yıla kadar devlet işlerinden uzak tutulması gerekmektedir [K2].  Bu süre, idarece 58. maddenin ikinci fıkrasında belirtilen, haklarında ceza hükmolunanlar ve bu kişilerin sermayesinin yarısından fazlasına sahip olduğu sermaye şirketleri veya bu kişileri
  - Hakem gerekçesi: Cevap, ceza davasında mahkûmiyet olunca mahkeme kararıyla yasaklanma süresini doğru veriyor ancak ilk yasaklama süresini yanlış şekilde belirtiyor.
