# Cevap raporu: phase4_g100_answers_dense_v2

- **Tarih:** 2026-12-10  |  **Retriever:** `dense`  |  **Koleksiyon:** `mevzuat_clean`
- **Model:** `qwen2.5:7b-instruct`  |  **Prompt:** `v2`
- **Soru seti:** 100 soru (hash `7159cb6dd5`)  |  **Toplam süre:** 1917.0 sn  |  **Ort. üretim:** 19.1 sn/soru

## Cevaplı sorular

| Kategori | n | Cevap verdi | Yanlış ret (model) | Yanlış ret (arama) | Çelişkili | Citation hatası | Citation uyarısı | Beklenen maddeye atıf |
|---|---|---|---|---|---|---|---|---|
| tek_madde | 96 | 83 | 9 | 4 | 6 | 7 / 83 | 15 / 83 | 64 / 83 |
| cok_madde | 4 | 4 | 0 | 0 | 0 | 0 / 4 | 0 / 4 | 4 / 4 |
| **TOPLAM** | 100 | 87 | 9 | 4 | 6 | 7 / 87 | 15 / 87 | 68 / 87 |

### Nasıl okunur

- **Yanlış ret (model):** beklenen madde modele verilen 5 maddede vardı ama model reddetti. Prompt sorunu.
- **Yanlış ret (arama):** beklenen madde 5 maddeye hiç girmedi. Model doğru davranıp reddetti, sorun aramada.
- **Çelişkili:** atıflı bir cevap verip bir yerde ret cümlesi de yazmış. Cevap verdi sayılır, ama kullanıcı için kafa karıştırıcı.
- **Citation hatası:** bağlamda olmayan `[n]` ya da hiç atıf yok. **Uyarı:** anılan maddeye atıf yok ya da bağlam dışı bir madde anılıyor (masum olabilir, elle bak).
- İçerik doğruluğu (cevap `answer_hint` ile uyuşuyor mu) henüz ölçülmüyor. Aşağıdaki cevaplara elle bak.

## Sorunlu cevaplar

### kv03 (tek_madde) arama kaçırdı

**Soru:** KVKK kimleri kapsar?  
**Beklenen:** 6698 MADDE 2  
**Bağlam:** [1] 6698 MADDE 33, [2] 6698 MADDE 21, [3] 6698 MADDE 25, [4] 6698 MADDE 27, [5] 6698 GEÇİCİ MADDE 2  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı. KVKK'nin kapsamı konusunda belirli bir hüküm bulunmamaktadır.

### kv04 (tek_madde) çelişkili

**Soru:** KVKK hangi durumlarda hiç uygulanmaz (tam istisna halleri)?  
**Beklenen:** 6698 MADDE 28  
**Bağlam:** [1] 6698 MADDE 28, [2] 4734 GEÇİCİ MADDE 4, [3] 4734 GEÇİCİ MADDE 18, [4] 6698 MADDE 3, [5] 6698 MADDE 5  
**Uyarı:** Bağlamda olmayan maddeden söz ediliyor: Madde 10, Madde 16, Madde 4  

> KVKK'nın uygulanmasında aşağıdaki hallerde tam istisna olarak uygulanmaz:
> 
> 1. Kişisel verilerin, üçüncü kişilere verilmemek ve veri güvenliğine ilişkin yükümlülüklerle işlenmesi konusunda (Madde 28 a) [K1].
> 
> 2. Kişisel verilerin resmi istatistik ile anonim hale getirilerek araştırma, planlama ve istatistik gibi amaçlarla işlenmesi (Madde 28 b) [K1].
> 
> 3. Kişisel verilerin milli savunmayı, milli güvenliği, kamu güvenliğini, kamu düzenini, ekonomik güvenliği, özel hayatın gizliliğini veya kişilik haklarını ihlal etmemek veya suç teşkil etmemek kaydıyla sanat, tarih, edebiyat veya bilimsel amaçlarla ya da ifade özgürlüğü kapsamında işlenmesi (Madde 28 c) [K1].
> 
> 4. Kişisel verilerin milli savunmayı, milli güvenliği, kamu güvenliğini, kamu düzenini veya ekonomik güvenliği sağlamaya yönelik olarak kanunla görev ve yetki verilmiş kamu kurum ve kuruluşları tarafından yürütülen önleyici, koruyucu ve istihbari faaliyetler kapsamında işlenmesi (Madde 28 d) [K1].
> 
> 5. Kişisel verilerin soruşturma, kovuşturma, yargılama veya infaz işlemlerine ilişkin olarak yargı makamları veya infaz mercileri tarafından işlenmesi (Madde 28 d) [K1].
> 
> 6. Veri sorumluluğunun aydınlatma yükümlülüğünü düzenleyen 10. maddelerin ve Veri Sorumluları Siciline kaydıyla veri sorumluluğunun aydınlatma yükümlülüğünü düzenleyen 16. maddelerin uygulanmasında, veri sorumlusu kanunun verdiği yetkiye dayanılarak görevli ve yetkili kamu kurum ve kuruluşları ile kamu kurumu niteliğindeki meslek kuruluşları arasında, denetleme veya düzenleme görevlerinin yürütülmesi veya disiplin soruşturma veya kovuşturması için gerekli olmasında (Geçici Madde 4 c) [K2].
> 
> 7. Veri sorumluluğunun aydınlatma yükümlülüğünü düzenleyen 10. maddelerin ve Veri Sorumluları Siciline kaydıyla veri sorumluluğunun aydınlatma yükümlülüğünü düzenleyen 16. maddelerin uygulanmasında, veri işlemenin bütçe, vergi ve mali konulara ilişkin olarak Devletin ekonomik ve mali çıkarlarının korunması için gerekli olmasında (Geçici Madde 4 ç) [K2].
> 
> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### kv05 (tek_madde) 

**Soru:** KVKK'da kısmi istisna halleri nelerdir?  
**Beklenen:** 6698 MADDE 28  
**Bağlam:** [1] 4734 MADDE 2, [2] 657 GEÇİCİ MADDE 41, [3] 6698 MADDE 27, [4] 657 GEÇİCİ MADDE 52, [5] 657 GEÇİCİ MADDE 37  
**Uyarı:** Bağlamda olmayan maddeden söz ediliyor: Madde 4  

> KVKK'da kısmi istisna halleri, madde 27'de belirtilen geçici 4. maddesinin kapsamına girenlerin görevlerinde geçirilen sürelerin makam tazminatı ile temsil tazminatı ödenmesi gereken süre olarak değerlendirilmesi ve kurumun muvafakati ile geçici olarak görevlendirilen memurlar için belirli hükümlerdir. [K3]

### kv14 (tek_madde) model kaçırdı

**Soru:** Kişisel veriler ne kadar süre saklanabilir?  
**Beklenen:** 6698 MADDE 4  
**Bağlam:** [1] 6698 MADDE 4, [2] 6698 MADDE 17, [3] 6698 MADDE 9, [4] 6698 MADDE 7, [5] 4982 MADDE 21  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### kv20 (tek_madde) model kaçırdı

**Soru:** Kişisel verilerin yurt içinde üçüncü kişilere aktarılması nasıl düzenlenmiştir?  
**Beklenen:** 6698 MADDE 8  
**Bağlam:** [1] 6698 MADDE 3, [2] 6698 MADDE 9, [3] 6698 MADDE 8, [4] 6698 MADDE 28, [5] 6698 MADDE 1  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### kv21 (tek_madde) 

**Soru:** Kişisel veriler yurt dışına hangi durumlarda aktarılabilir?  
**Beklenen:** 6698 MADDE 9  
**Bağlam:** [1] 6698 MADDE 9, [2] 6698 MADDE 8, [3] 6698 MADDE 28, [4] 6698 MADDE 3, [5] 6698 MADDE 15  
**Uyarı:** Bağlamda olmayan maddeden söz ediliyor: Madde 6, Madde 5, Madde 1, Madde 10  

> Kişisel veriler yurt dışına aktarılabilir durumlar şunlardır:
> 
> 1. **Mevzuat Belirtilen Şartların Varlığı**: 5. ve 6. maddelerde belirtilen şartlardan birinin varlığı (MADDE 9 [K1], MADDE 5 ve MADDE 6 [K1]).
> 
> 2. **Yeterlilik Kararının Verilmesi**: Yeterlilik kararı, Kurul tarafından verilir ve Resmî Gazete’de yayımlanır. Bu kararı, veri sorumluları ve veri işleyenlerin yurt dışına aktarım yapma imkânı sağlar (MADDE 9 [K1], MADDE 1 [K2]).
> 
> 3. **Açık Rızanın Olmaması**: 8. maddede belirtilen şartlardan birinin varlığı hâlinde, açık rızanın olmaması da yurt dışına aktarımı mümkün kılar (MADDE 8 [K2]).
> 
> 4. **Yeterlilik Kararının Bulunması**: Yeterlilik kararı bulunması ve ilgili güvencelerin sağlanması durumunda, yurt dışına aktarım yapılabilmektedir (MADDE 9 [K1]).
> 
> 5. **Ön Tanımlı Güvencelerin Sağlanması**: Standart sözleşmenin varlığı, yeterli korumayı sağlayacak taahhütnamenin varlığı ve Kurul tarafından aktarıma izin verilmesi durumunda yurt dışına aktarım yapılabilmektedir (MADDE 9 [K1]).
> 
> 6. **Ön Tanımlı Hallerin Varlığı**: Altıncı madde 10. fıkrasında belirtilen hallerde, yurt dışına aktarım yapılabilmektedir (MADDE 9 [K1]).
> 
> Sağlanan mevzuat metinlerine göre, bu durumlarda yurt dışına aktarım yapılabilmektedir.

### kv22 (tek_madde) 

**Soru:** Veri sorumlusunun aydınlatma yükümlülüğü neleri kapsar?  
**Beklenen:** 6698 MADDE 10  
**Bağlam:** [1] 6698 MADDE 18, [2] 6698 MADDE 28, [3] 6698 MADDE 9, [4] 6698 MADDE 12, [5] 6698 MADDE 10  
**Hata:** Bağlamda olmayan atıf: [10]  
**Uyarı:** Cevap Madde 10'den söz ediyor ama [5] atfı yok  
**Uyarı:** Cevap Madde 18'den söz ediyor ama [1] atfı yok  
**Uyarı:** Bağlamda olmayan maddeden söz ediliyor: Madde 11  

> Veri sorumlusunun aydınlatma yükümlülüğü, 6698 KVKK'nın Madde 10 ve Madde 18'a göre aşağıdaki konuları kapsar:
> 
> - Veri sorumlusunun ve varsa temsilcisinin kimliği [K10].
> - Kişisel verilerin hangi amaçla işleneceği [K10].
> - İşlenen kişisel verilerin kimlere ve hangi amaçla aktarılabileceği [K10].
> - Kişisel veri toplamanın yöntemi ve hukuki sebebi [K10].
> - 11. maddede sayılan diğer haklar [K10].
> 
> Bu yükümlülük, veri sorumlusu tarafından ilgili kişilere bildirilmelidir [K10].

### kv23 (tek_madde) 

**Soru:** KVKK'ya göre ilgili kişinin hakları nelerdir?  
**Beklenen:** 6698 MADDE 11  
**Bağlam:** [1] 6698 MADDE 11, [2] 6698 MADDE 14, [3] 6698 MADDE 1, [4] 6698 MADDE 22, [5] 6698 MADDE 10  
**Uyarı:** Bağlamda olmayan maddeden söz ediliyor: Madde 7  

> KVKK'ya göre ilgili kişinin hakları şunlardır:
> 
> a) Kişisel veri işlenip işlenmediğini öğrenme,
> b) Kişisel verileri işlenmişse buna ilişkin bilgi talep etme,
> c) Kişisel verilerin işlenme amacını ve bunların amacına uygun kullanılıp kullanılmadığını öğrenme,
> ç) Yurt içinde veya yurt dışında kişisel verilerin aktarıldığı üçüncü kişileri bilme,
> d) Kişisel verilerin eksik veya yanlış işlenmiş olması hâlinde bunların düzeltilmesini isteme,
> e) 7. maddede öngörülen şartlar çerçevesinde kişisel verilerin silinmesini veya yok edilmesini isteme,
> f) (d) ve (e) bentleri uyarınca yapılan işlemlerin, kişisel verilerin aktarıldığı üçüncü kişilere bildirilmesini isteme,
> g) İşlenen verilerin münhasıran otomatik sistemler vasıtasıyla analiz edilmesi suretiyle kişinin kendisi aleyhine bir sonucun ortaya çıkmasına itiraz etme,
> ğ) Kişisel verilerin kanuna aykırı olarak işlenmesi sebebiyle zarara uğraması hâlinde zararın giderilmesini talep etme. [K1]

### kv24 (tek_madde) çelişkili

**Soru:** Veri sorumlusunun veri güvenliğine ilişkin yükümlülükleri nelerdir?  
**Beklenen:** 6698 MADDE 12  
**Bağlam:** [1] 6698 MADDE 12, [2] 6698 MADDE 10, [3] 6698 MADDE 11, [4] 6698 MADDE 22, [5] 6698 MADDE 16  

> Veri sorumlusunun veri güvenliğine ilişkin yükümlülükleri şunlardır:
> 
> 1. Uygun güvenlik düzeyini temin etmeye yönelik gerekli her türlü teknik ve idari tedbirleri almak [K1].
> 
> 2. Kendi kurumunda veya kuruluşunda, Kanun hükümlerinin uygulanmasını sağlamak amacıyla gerekli denetimleri yapmak veya yaptırmak [K1].
> 
> 3. Veri sorumluları ile veri işleyen kişilerin, öğrendikleri kişisel verileri Kanun hükümlerine aykırı olarak başkasına açıklayamaz ve işleme amacı dışında kullanamazlarını ve bu yükümlülüklerin görevden ayrılmalarından sonra da devam etmesini sağlamak [K1].
> 
> 4. Kanuni olmayan yollarla elde edilen işlenen kişisel verilerin durumunu en kısa sürede ilgilisine ve Kurula bildirmek [K1].
> 
> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### kv25 (tek_madde) 

**Soru:** Veriler veri sorumlusu adına başka bir kişi tarafından işlenirse güvenlik tedbirlerinden kim sorumludur?  
**Beklenen:** 6698 MADDE 12  
**Bağlam:** [1] 6698 MADDE 12, [2] 6698 MADDE 3, [3] 6698 MADDE 16, [4] 6698 MADDE 11, [5] 6698 MADDE 10  
**Hata:** Cevapta hiç [n] atfı yok  
**Uyarı:** Cevap Madde 12'den söz ediyor ama [1] atfı yok  

> Veri sorumlusu, verileri kendi adına başka bir gerçek veya tüzel kişi tarafından işlenmesi hâlinde, gerekli güvenlik tedbirlerinin alınması konusunda bu kişilerle birlikte müştereken sorumludur [K1, MADDE 12(2)].

### kv30 (tek_madde) 

**Soru:** Kurula şikâyet hangi süre içinde yapılmalıdır?  
**Beklenen:** 6698 MADDE 14  
**Bağlam:** [1] 4734 MADDE 55, [2] 6698 MADDE 14, [3] 4734 MADDE 56, [4] 4982 MADDE 13, [5] 6698 MADDE 15  
**Uyarı:** Bağlamda olmayan maddeden söz ediliyor: Madde 21  

> Kurula şikâyet, ihale sürecindeki işlem veya eylemlerin hukuka aykırılığı iddiasıyla, bu işlem veya eylemlerin farkına varıldığı veya farkına varılmış olması gereken tarihten itibaren 21 inci maddenin (b) ve (c) bendlerine göre yapılan ihalelerde beş gün, diğer hallerde ise on gün içinde ve sözleşmenin imzalanmasından önce, ihaleyi yapan idareye yapılır. [K1]

### kv35 (tek_madde) 

**Soru:** Kurul şikâyete ne kadar sürede cevap vermek zorundadır?  
**Beklenen:** 6698 MADDE 15  
**Bağlam:** [1] 4734 MADDE 56, [2] 4734 MADDE 55, [3] 6698 MADDE 15, [4] 6698 MADDE 14, [5] 4982 MADDE 13  
**Uyarı:** Cevap Madde 14'den söz ediyor ama [4] atfı yok  

> Kurul, şikayet üzerine talebi inceleyerek 60 gün içinde cevap vermek zorundadır ([K3] Madde 14). Eğer cevap verilmezse, şikayetçi talebin reddi kabul edilecektir.

### kv40 (tek_madde) model kaçırdı

**Soru:** Kişisel verilere ilişkin suçlar KVKK'da nasıl düzenlenmiştir?  
**Beklenen:** 6698 MADDE 17  
**Bağlam:** [1] 6698 MADDE 1, [2] 6698 MADDE 17, [3] 6698 MADDE 28, [4] 6698 MADDE 3, [5] 6698 MADDE 22  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı. KVKK, kişisel verilere ilişkin suçlar hakkında özel hüküm vermemektedir. Bu konuda düzenlemeler, [K2] maddesine dayanılarak 26/9/2004 tarihli ve 5237 sayılı Türk Ceza Kanunu'nun 135 ile 140. maddelerinin hükümlerine uyulmaktadır.

### kv41 (tek_madde) 

**Soru:** KVKK'da hangi ihlaller için idari para cezası öngörülmüştür?  
**Beklenen:** 6698 MADDE 18  
**Bağlam:** [1] 6698 MADDE 18, [2] 6698 MADDE 21, [3] 4734 GEÇİCİ MADDE 2, [4] 4982 MADDE 29, [5] 6698 GEÇİCİ MADDE 1  
**Uyarı:** Bağlamda olmayan maddeden söz ediliyor: Madde 10, Madde 12, Madde 15, Madde 16, Madde 9  

> KVKK'da idari para cezası öngörülen ihlaller şunlardır:
> 
> a) 10. maddesinde öngörülen aydınlatma yükümlülüğünü yerine getirmeyenler [K1].
> b) 12. maddesinde öngörülen veri güvenliğine ilişkin yükümlülükleri yerine getirmeyenler [K1].
> c) 15. maddesinde Kurul tarafından verilen kararları yerine getirmeyenler [K1].
> d) 16. maddesinde öngörülen Veri Sorumluları Siciline kayıt ve bildirim yükümlülüğüne aykırı hareket edenler [K1].
> e) 9. maddenin beşinci fıkrasında öngörülen bildirim yükümlülüğünü yerine getirmeyenler [K1].
> 
> Bu ihlaller için 5.000 Türk lirasından 1.000.000 Türk lirasına kadar idari para cezası verilebilir. [K1]

### kv43 (tek_madde) model kaçırdı

**Soru:** Kişisel Verileri Koruma Kurumunun hukuki statüsü nedir?  
**Beklenen:** 6698 MADDE 19  
**Bağlam:** [1] 6698 MADDE 19, [2] 6698 MADDE 26, [3] 6698 MADDE 20, [4] 6698 MADDE 22, [5] 6698 MADDE 33  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### kv44 (tek_madde) çelişkili

**Soru:** Kişisel Verileri Koruma Kurumunun görevleri nelerdir?  
**Beklenen:** 6698 MADDE 20  
**Bağlam:** [1] 6698 MADDE 20, [2] 6698 MADDE 19, [3] 6698 MADDE 22, [4] 6698 MADDE 26, [5] 6698 MADDE 25  

> Kişisel Verileri Koruma Kurumunun görevleri şunlardır:
> 
> a) Kişisel verilerin, temel hak ve özgürlüklere uygun şekilde işlenmesini sağlamak [K3].
> 
> b) Şikâyet üzerine veya ihlal iddiasını öğrenmesi durumunda resen görev alanına giren konularda kişisel verilerin kanunlara uygun olarak işlenip işlenmediğini incelemek ve gerekli geçici önlemleri almak [K3].
> 
> c) Özel nitelikli kişisel verilerin işlenmesi için aranan yeterli önlemleri belirlemek [K3].
> 
> d) Veri Sorumluları Sicilinin tutulmasını sağlamak [K3].
> 
> e) Kurulun görev alanı ile Kurumun işleyişine ilişkin konularda gerekli düzenleyici işlemler yapmak [K3].
> 
> f) Veri güvenliğine ilişkin yükümlülükleri belirlemek amacıyla düzenleyici işlem yapmak [K3].
> 
> g) Veri sorumlusunun ve temsilcisinin görev, yetki ve sorumluluklarına ilişkin düzenleyici işlem yapmak [K3].
> 
> h) Bu Kanunda öngörülen idari yaptırımlara karar vermek [K3].
> 
> i) Kurumun stratejik planını karara bağlamak, amaç ve hedeflerini, hizmet kalite standartlarını ve performans kriterlerini belirlemek [K3].
> 
> j) Kurumun stratejik planı ile amaç ve hedeflerine uygun olarak hazırlanan bütçe teklifini görüşmek ve karara bağlamak [K3].
> 
> k) Kurumun performansı, mali durumu, yıllık faaliyetleri ve ihtiyaç duyulan konular hakkında rapor hazırlamak [K3].
> 
> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### kv45 (tek_madde) arama kaçırdı

**Soru:** Kişisel Verileri Koruma Kurulu kaç üyeden oluşur?  
**Beklenen:** 6698 MADDE 21  
**Bağlam:** [1] 6698 MADDE 33, [2] 6698 MADDE 26, [3] 6698 MADDE 19, [4] 6698 MADDE 27, [5] 6698 GEÇİCİ MADDE 1  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### kv46 (tek_madde) 

**Soru:** Kurul üyelerinin görev süresi kaç yıldır?  
**Beklenen:** 6698 MADDE 21  
**Bağlam:** [1] 6698 MADDE 21, [2] 4734 GEÇİCİ MADDE 10, [3] 4734 MADDE 53, [4] 4982 MADDE 14, [5] 6698 GEÇİCİ MADDE 1  
**Hata:** Cevapta hiç [n] atfı yok  

> Kurul üyelerinin görev süresi dört yıldır. Bu bilgi, Kurul üyeleri hakkında belirtilen kurumun görev ve yetkileri bölümünde açıkça verilmiştir.

### kv47 (tek_madde) 

**Soru:** Kurul üyeleri nerede yemin eder?  
**Beklenen:** 6698 MADDE 21  
**Bağlam:** [1] 4734 MADDE 53, [2] 6698 MADDE 21, [3] 657 MADDE 6, [4] 6698 MADDE 23, [5] 4982 MADDE 14  
**Hata:** Cevapta hiç [n] atfı yok  

> Kurul üyeleri, görevine başlamadan önce Yargıtay Birinci Başkanlık Kurulu huzurunda yemin ederler. Yemin edileceği şekilde belirtilmiştir:
> 
> "Yargıtay Birinci Başkanlık Kurulu huzurunda 'Görevimi Anayasaya ve kanunlara uygun olarak, tam bir tarafsızlık, dürüstlük, hakkaniyet ve adalet anlayışı içinde yerine getireceğime, namusum ve şerefim üzerine yemin ederim.' şeklinde yemin ederler."
> 
> Bu yemin, kurul üyeleri görevlerine başlamadan önce ve görevlerini yerine getirirken Anayasaya ve kanunlara uygun olarak tarafsız, dürüst, hakkaniyetli ve adalet anlayışı içinde yerine getireceklerini vurgulayan bir ifadedir.

### kv49 (tek_madde) arama kaçırdı

**Soru:** Kişisel Verileri Koruma Kurumunun gelirleri nelerdir?  
**Beklenen:** 6698 MADDE 29  
**Bağlam:** [1] 6698 MADDE 19, [2] 6698 MADDE 20, [3] 6698 MADDE 22, [4] 6698 MADDE 26, [5] 6698 MADDE 33  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### kv50 (tek_madde) 

**Soru:** Kanunun yayımından önce işlenmiş kişisel veriler için geçiş süresi var mıdır?  
**Beklenen:** 6698 GEÇİCİ MADDE 1  
**Bağlam:** [1] 6698 GEÇİCİ MADDE 1, [2] 6698 MADDE 3, [3] 6698 MADDE 1, [4] 6698 MADDE 28, [5] 6698 MADDE 9  
**Uyarı:** Cevap Madde 1'den söz ediyor ama [3] atfı yok  

> Evet, geçiş süresi var [K1]-GEÇİCİ MADDE 1-3. Bu madde, Kanunun yayımı tarihinden önce işlenmiş kişisel veriler için iki yıl süre içinde bu Kanun hükümlerine uygun hâle getirilmesi gerektiğini belirtir. Ancak bu süre içinde Kanun hükmüne aykırı olduğu tespit edilen kişisel veriler derhâl silinir, yok edilir veya anonim hâle getirilir.

### dm05 (tek_madde) 

**Soru:** Memura hastalık nedeniyle en çok ne kadar izin verilebilir?  
**Beklenen:** 657 MADDE 105  
**Bağlam:** [1] 657 MADDE 105, [2] 657 MADDE 108, [3] 657 MADDE 104, [4] 657 MADDE 72, [5] 657 MADDE 101  
**Uyarı:** Cevap Madde 105'den söz ediyor ama [1] atfı yok  

> Memura hastalık nedeniyle en çok on sekiz aya kadar izin verilebilir. Bu süre, Madde 105'in son fıkralarına dayanır: "Memura, 105 inci maddenin son fıkrası uyarınca verilen iznin bitiminden itibaren, sağlık kurulu raporuyla belgelendirilmesi şartıyla, istekleri üzerine onsekiz aya kadar aylıksız izin verilebilir." [K2]

### dm07 (tek_madde) model kaçırdı

**Soru:** Memurlar ticaret yapabilir mi?  
**Beklenen:** 657 MADDE 28  
**Bağlam:** [1] 657 MADDE 28, [2] 657 MADDE 29, [3] 657 MADDE 27, [4] 657 MADDE 218, [5] 657 MADDE 10  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı. [K1] kanunu, memurların ticaret yapmalarını yasaklıyor ancak bu yasağın kapsamını belirlemeden, diğer kanunlar veya mevzuatlar bu konuda daha spesifik bir düzenlemeye sahip olabilir. Ancak verilen mevzuat metinlerinde bu konu ele alınmamaktadır.

### dm15 (tek_madde) 

**Soru:** Disiplin cezasına itiraz edilirse itiraz mercii kaç gün içinde karar verir?  
**Beklenen:** 657 MADDE 135  
**Bağlam:** [1] 657 MADDE 135, [2] 657 MADDE 128, [3] 4982 MADDE 13, [4] 657 MADDE 127, [5] 657 MADDE 133  
**Uyarı:** Cevap Madde 135'den söz ediyor ama [1] atfı yok  

> İtiraz mercileri, itiraz dilekçesi ile karar ve eklerinin kendilerine intikalinden itibaren otuz gün içinde kararlarını vermek zorundadır [K1, Madde 135, [K2]].

### dm16 (tek_madde) çelişkili

**Soru:** Memurun derece yükselmesi için hangi şartlar aranır?  
**Beklenen:** 657 MADDE 68  
**Bağlam:** [1] 657 MADDE 68, [2] 657 MADDE 67, [3] 657 MADDE 64, [4] 657 MADDE 36, [5] 657 MADDE 37  

> Derece yükselmesi için aşağıdaki şartlar aranır:
> 
> 1. Üst derecelerden boş bir kadronun bulunması (A Bendsi, [K1] Madde 68 A a).
> 
> 2. Derecesi içinde en az 3 yıl ve bu derecenin 3 üncü kademesinde 1 yıl bulunması (A Bendsi, [K1] Madde 68 A b).
> 
> 3. Kadronun tahsis edildiği görev için öngörülen nitelikleri elde etmesi (A Bendsi, [K1] Madde 68 A c).
> 
> 4. Sınıfların 1, 2, 3 ve 4 üncü derecelerindeki kadrolarına, derece yükselmesindeki süre kaydı aranmaksızın, atanmasındaki usule göre daha aşağıdaki derecelerden atama yapılabilir (B Bendsi, [K1] Madde 68 B).
> 
> 5. 1. dereceli kadrolardan ek göstergesi 5300 ve daha yukarıda olanlar için en az 12 yıl, 1. ve 2. dereceli kadrolardan ek göstergesi 5300'den az olanlar için en az 10 yıl, 3. ve 4. dereceli kadrolar için en az 8 yıl hizmetinin bulunması ve yükseköğrenim görmüş olması (B Bendsi, [K1] Madde 68 B a, b, c).
> 
> 6. Derece yükselmesi ile ilgili onay mercii atamaya yetkili amirdir (C Bendsi, [K1] Madde 68 C).
> 
> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### dm20 (tek_madde) 

**Soru:** Memura hangi hallerde fazla çalışma yaptırılabilir?  
**Beklenen:** 657 MADDE 178  
**Bağlam:** [1] 657 MADDE 178, [2] 657 MADDE 122, [3] 657 MADDE 105, [4] 657 MADDE 104, [5] 657 MADDE 4  
**Hata:** Cevapta hiç [n] atfı yok  
**Uyarı:** Cevap Madde 178'den söz ediyor ama [1] atfı yok  

> Memura, Madde 178 A) ve B) hükümlerine göre fazla çalışma yaptırılabilir:
> 
> A) Olağanüstü hallerde (salgın hastalık, tabii afetler gibi) ve iş yerlerinde işçi çalıştıran kurumların hizmetin gereği olarak işçi ile birlikte çalışma saatleri ve günü dışında çalışmanın zorunlu bulunması durumunda (Madde 178 A).
> 
> B) Kurumların personeli günlük çalışma saatleri dışında fazla çalışma ücreti vermeksizin çalıştırabilirler. Bu durumda, her sekiz saati için bir gün izin verilebilir (Madde 178 B).
> 
> Bu fazla çalışma uygulama esas ve usulleri Devlet Personel Başkanlığı ile Maliye Bakanlığı müştereken belirlenir (Madde 178 A ve B).

### dm24 (tek_madde) çelişkili

**Soru:** İş arkadaşına söz veya hareketle sataşan memura hangi disiplin cezası verilir?  
**Beklenen:** 657 MADDE 125  
**Bağlam:** [1] 657 MADDE 125, [2] 657 MADDE 126, [3] 657 MADDE 128, [4] 657 MADDE 127, [5] 657 MADDE 132  

> İş arkadaşına söz veya hareketle sataşan memura "sataşma" fiili ve hali göre "sataşma" cezası verilir. Ancak, BAĞLAM'daki mevzuatta "sataşma" cezası hakkında açık bir hüküm bulunmamaktadır. Bu durumda, mevzuat metinlerinde bu sorunun cevabı bulunamadı. [K1]

### dm26 (tek_madde) çelişkili

**Soru:** Atandığı göreve süresinde başlamayan kişi kaç yıl memur olarak istihdam edilemez?  
**Beklenen:** 657 MADDE 63  
**Bağlam:** [1] 657 MADDE 4, [2] 657 MADDE 63, [3] 657 GEÇİCİ MADDE 48, [4] 657 GEÇİCİ MADDE 37, [5] 657 MADDE 97  

> Yok. BAĞLAM'daki mevzuat metninde belirtilen süre, atandığı göreve başlamayan kişi memur olarak istihdam edileme konusunda belirtilmemiştir. Bu nedenle, sorunun cevabı mevzuat metinlerinde bulunamadı. [K2]

### dm28 (tek_madde) 

**Soru:** Memurluğa giriş, ilerleme ve görevin sona ermesi 657'de hangi ilkeye dayandırılmıştır?  
**Beklenen:** 657 MADDE 3  
**Bağlam:** [1] 657 MADDE 3, [2] 657 MADDE 92, [3] 657 GEÇİCİ MADDE 52, [4] 657 GEÇİCİ MADDE 4, [5] 657 GİRİŞ  
**Hata:** Cevapta hiç [n] atfı yok  

> 657 sayılı Devlet Memurları Kanunu'nda memurluğa giriş, ilerleme ve görevin sona ermesi konularında kullanılan temel ilkeye göre:
> 
> 1. Memurluğa Giriş:
> - "İşgücü ve yeteneklerin en uygun şekilde kullanılması" ilkesine dayanmaktadır.
> 
> 2. İlerleme:
> - "İşverenin memurlarına en uygun olanı seçme" ilkesine dayanmaktadır.
> 
> 3. Görevin Sona Ermesi:
> - "İşverenin memurlarından en uygun olanı seçme" ilkesine dayanmaktadır.
> 
> Bu ilkelere dayanarak kanun, memurluğunun organizasyonu, istihdam şekilleri ve memurların görevlerinin ataması konularında karar vermektedir.

### dm31 (tek_madde) 

**Soru:** 657'ye göre geçici personel kimdir?  
**Beklenen:** 657 MADDE 4  
**Bağlam:** [1] 657 GEÇİCİ MADDE 4, [2] 657 GEÇİCİ MADDE 2, [3] 657 GEÇİCİ MADDE 52, [4] 657 MADDE 239, [5] 657 MADDE 1  
**Hata:** Cevapta hiç [n] atfı yok  

> 657 sayılı Devlet Memurları Kanunu'nda geçici personel terimi genel anlamda şu grupları kapsar:
> 
> 1. Geçici görevliler: Genel olarak belirli bir süre için atanan personeller.
> 
> 2. İstisnai memuriyet kadrolarında olanlar: Belirli durumlarda memuriyet kadrolarına alınmış, ancak normal memur olmayan personeller.
> 
> 3. Sonsuz izinli cami görevlileri: Cami görevlerinde sonsuz izinli olarak görev yapan personeller.
> 
> 4. Hakimler, hakim yardımcıları, savcılar, savcı yardımcıları, Danıştay ve Sayıştay meslek mensupları gibi özel kadrolarda çalışan personeller.
> 
> 5. Ek Geçici Maddeler: 657 sayılı Kanunun çeşitli ek geçici maddeleri tarafından belirlenen özel durumlar altında çalışan personeller.
> 
> 6. İptal Kararlarına Tabi Personel: Anayasa Mahkemesi kararıyla geçici olarak yürürlüğe giren bazı kanun maddelerinin yürürlüğünden kaldırıldığı durumlarda, o maddelerin yürürlüğünden kaldırıldığı tarih itibariyle hala görevde olan personeller.
> 
> Bu gruplar genel olarak Kanunun yürürlüğe girdiği tarihten itibaren, belirli geçici durumlar veya özel durumlar altında çalışan ve normal memur olmayan personelleri ifade eder. Ancak, kesin tanımlama için belirli geçici maddelerin içeriği dikkatlice incelenebilir.

### dm37 (tek_madde) 

**Soru:** Yer değiştirme suretiyle atamalar hangi esasa göre yapılır?  
**Beklenen:** 657 MADDE 72  
**Bağlam:** [1] 657 MADDE 72, [2] 657 MADDE 73, [3] 657 MADDE 76, [4] 4734 MADDE 53, [5] 657 GEÇİCİ MADDE 48  
**Uyarı:** Cevap Madde 76'den söz ediyor ama [3] atfı yok  

> Yer değiştirme suretiyle atamalar, aile birimini muhafaza etmek bakımından kurumlar arasında gerekli koordinasyon sağlanarak memur olan diğer eşin de isteği halinde, atamaya tabi tutulan memurun atandığı yere 74. ve 76. maddelerde belirtilen esaslar çerçevesinde yapılır. [K1]

### dm39 (tek_madde) model kaçırdı

**Soru:** Kullanılmayan yıllık izin sonraki yıllara devreder mi?  
**Beklenen:** 657 MADDE 103  
**Bağlam:** [1] 657 MADDE 103, [2] 657 MADDE 77, [3] 657 MADDE 102, [4] 657 GEÇİCİ MADDE 42, [5] 657 GEÇİCİ MADDE 43  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### dm41 (tek_madde) 

**Soru:** Eşi doğum yapan memura kaç gün babalık izni verilir?  
**Beklenen:** 657 MADDE 104  
**Bağlam:** [1] 657 MADDE 104, [2] 657 MADDE 108, [3] 657 EK MADDE 43, [4] 657 MADDE 105, [5] 657 MADDE 101  
**Uyarı:** Cevap Madde 104'den söz ediyor ama [1] atfı yok  

> Eşi doğum yapan memura on gün babalık izni verilir. Bu bilgi, BAĞLAM'daki [K2] madde 108B kısma dayanır: "Doğum yapan memura, 104 üncü madde uyarınca verilen doğum sonrası analık izni süresinin veya aynı maddenin (F) fıkrası uyarınca verilen izin süresinin bitiminden; eşi doğum yapan memura ise, doğum tarihinden itibaren istekleri üzerine yirmidört aya kadar aylıksız izin verilir." Ancak, sorunun sadece babalık izni ile ilgilendiği belirtilmediği için, buradan doğrudan babalık izni süresi çıkarılamaz. Ancak, genel olarak eşi doğum yapan memur için verilen süre yirmidört gün olarak belirtilmiştir. Bu süre içinde memur babalık izni için isteklerine göre gün sayısını belirleyebilir. [K2]

### dm42 (tek_madde) model kaçırdı

**Soru:** Memur evlenince veya yakını vefat edince kaç gün izin alır?  
**Beklenen:** 657 MADDE 104  
**Bağlam:** [1] 657 MADDE 104, [2] 657 MADDE 108, [3] 657 EK MADDE 43, [4] 657 MADDE 105, [5] 657 MADDE 102  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### dm43 (tek_madde) model kaçırdı

**Soru:** Memura başka mazeretler için ne kadar izin verilebilir?  
**Beklenen:** 657 MADDE 104  
**Bağlam:** [1] 657 MADDE 104, [2] 657 MADDE 105, [3] 657 MADDE 108, [4] 657 MADDE 72, [5] 657 MADDE 103  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### dm45 (tek_madde) model kaçırdı

**Soru:** Ağır hastalığı olan yakınına bakan memura refakat izni verilir mi?  
**Beklenen:** 657 MADDE 105  
**Bağlam:** [1] 657 MADDE 105, [2] 657 MADDE 104, [3] 657 MADDE 188, [4] 657 MADDE 108, [5] 657 MADDE 208  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### dm47 (tek_madde) arama kaçırdı

**Soru:** Askere giden memurun durumu nedir?  
**Beklenen:** 657 MADDE 108  
**Bağlam:** [1] 657 MADDE 83, [2] 657 MADDE 84, [3] 657 MADDE 105, [4] 657 GEÇİCİ MADDE 52, [5] 657 MADDE 82  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.


Notlar faz dosyasında: `results/notlar/phase4.md`
