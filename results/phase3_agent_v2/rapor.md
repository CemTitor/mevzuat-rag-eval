# Agent raporu: phase3_agent_v2

- **Tarih:** 2026-12-02 | **Model:** `qwen2.5:7b-instruct` | **Sistem prompt'u:** `agent-v2`
- **Soru seti:** 8 soru (hash `80104828fc`) | **Toplam:** 119 sn | **Ort.:** 14.8 sn/soru

| Doğru araç | Tam bilgi | İkisi de | Araç hatası | Argüman onarımı | Adım sınırı |
|---|---|---|---|---|---|
| 8 / 8 | 6 / 8 | **6 / 8** | 1 | 3 | 0 |

- **Doğru araç:** kullanılan araçlar, soru için kabul edilen araç kümelerinden birini kapsıyor.
- **Tam bilgi:** cevap, sorunun her parçası için beklenen bilgiyi içeriyor (regex). İçeriğin tamamen doğru olduğunu garanti etmez; aşağıda elle bakılır.
- **Argüman onarımı:** model argümanı iç içe gönderdi, agent düzeltti (`repairArgs`).

## Sorular

### a01 ❌

**Soru:** 4734 sayılı kanunda kaç madde var ve 21. madde ne diyor?  
**Araçlar:** `query_db({"sql":"SELECT COUNT(*) FROM maddeler WHERE kanun_no = '4734' AND tur = 'asil' AND gecis = 0"})` → `get_madde({"kanun":"4734","madde":"21"})` (onarıldı)  
**Eksik bilgi:** \b70\b  
**Not:** Plandaki örnek: SQL (sayma) + metin. 70 asıl madde (gecis=0).

> 4734 sayılı Kanun, Madde 21'inde belirtilen pazarlık usulü ile ihale yapılabilen durumlar şunlardır:
> 
> - a) Açık ihale usulü veya belli istekliler arasında ihale usulü ile yapılan ihale sonucunda teklif çıkmaması.
> - b) Doğal afetler, salgın hastalıklar, can veya mal kaybı tehlikesi gibi ani ve beklenmeyen veya yapım tekniği açısından özellik arz eden veya yapı veya can ve mal güvenliğinin sağlanması açısından ivedilikle yapılması gerekliliği idarece belirlenen hallerde veya idare tarafından önceden öngörülemeyen olayların ortaya çıkması üzerine ihalenin ivedi olarak yapılmasının zorunlu olması.
> - c) Savunma ve güvenlikle ilgili özel durumların ortaya çıkması üzerine ihalenin ivedi olarak yapılmasının zorunlu olması.
> - d) İhalenin, araştırma ve geliştirme sürecine ihtiyaç gösteren ve seri üretime konu olmayan nitelikte olması.
> - e) İhale konusu mal veya hizmet alımları ile yapım işlerinin özgün nitelikte ve karmaşık olması nedeniyle teknik ve mali özelliklerinin gerekli olan netlikte belirlenememesi.
> - f) İdarelerin yaklaşık maliyeti ellimilyar Türk Lirasına kadar olan mamul mal, malzeme veya hizmet alımları.
> 
> Bu madde, belirli koşullarda pazarlık usulü ile ihale yapılabilirliği konusunda detaylı açıklamalar sunmaktadır.

### a02 ✅

**Soru:** 657 sayılı kanunda tamamen yürürlükten kaldırılmış (mülga) kaç madde var?  
**Araçlar:** `query_db({"sql":"SELECT COUNT(*) FROM maddeler AS M JOIN kanunlar AS K ON M.kanun_no = K.kanun_no WHERE K.kanun_no = '657' AND M.tur = 'asil' AND M.mulga = 1"})`  
**Not:** Yalnızca SQL. 74 = tüm mülga (asıl 49 + geçici 24 + ek 1); 49 = yalnızca asıl maddeler. Etiket düzeltmesi: ilk sürüm yalnızca 74'ü kabul ediyordu; soru 'asıl' demediği ve araç açıklaması asıl madde filtresini önerdiği için 49 da savunulabilir, ikisi de kabul.

> 657 sayılı kanunda tamamen yürürlükten kaldırılmış (mülga) 49 madde var.

### a03 ✅

**Soru:** Kişisel Verilerin Korunması Kanunu hangi yıl kabul edildi ve 11. maddesine göre kişinin hakları nelerdir?  
**Araçlar:** `query_db({"sql":"SELECT kabul_tarihi FROM kanunlar WHERE kanun_no = '6698'"})` → `get_madde({"kanun":"6698","madde":"11"})` (onarıldı)  
**Not:** SQL (tarih) + metin. Kabul 24/3/2016.

> 6698 sayılı Kanun, Madde 11 göre, kişinin hakları şunlardır:
> 
> - Kişisel veri işlenip işlenmediğini öğrenme
> - Kişisel verileri işlenmişse buna ilişkin bilgi talep etme
> - Kişisel verilerin işlenme amacını ve bunların amacına uygun kullanılıp kullanılmadığını öğrenme
> - Yurt içinde veya yurt dışında kişisel verilerin aktarıldığı üçüncü kişileri bilme
> - Kişisel verilerin eksik veya yanlış işlenmiş olması hâlinde bunların düzeltilmesini isteme
> - 7. maddede öngörülen şartlar çerçevesinde kişisel verilerin silinmesini veya yok edilmesini isteme
> - (d) ve (e) bentleri uyarınca yapılan işlemlerin, kişisel verilerin aktarıldığı üçüncü kişilerine bildirilmesini isteme
> - İşlenen verilerin münhasıran otomatik sistemler vasıtasıyla analiz edilmesi suretiyle kişinin kendisi aleyhine bir sonucun ortaya çıkmasına itiraz etme
> - Kişisel verilerin kanuna aykırı olarak işlenmesi sebebiyle zarara uğraması hâlinde zararın giderilmesini talep etme
> 
> Kişisel Verilerin Korunması Kanunu, 2016-03-24 tarihinde kabul edildi.

### a04 ❌

**Soru:** Bu dört kanundan en eski olanı hangisi ve kaç asıl maddesi var?  
**Araçlar:** `query_db({"sql":"SELECT kanun_no, COUNT(*) as madde_sayisi FROM maddeler WHERE tur = 'asil' AND gecis = 0 GROUP BY kanun_no ORDER BY kabul_tarihi ASC LIMIT 1"})` HATA → `query_db({"sql":"SELECT kanun_no, COUNT(*) as madde_sayisi FROM maddeler WHERE tur = 'asil' AND gecis = 0 GROUP BY kanun_no ORDER BY ROWID ASC LIMIT 1"})`  
**Eksik bilgi:** 657|Devlet Memurları, \b239\b  
**Not:** Tek SQL ya da iki SQL; kabul tarihine göre sıralama + sayma.

> En eski kanun 4734 sayılı Kanun'dur ve bu kanunda 70 asıl maddesi bulunuyor.

### a05 ✅

**Soru:** Bilgi edinme başvurusuna kurum kaç iş günü içinde cevap vermek zorundadır?  
**Araçlar:** `search_mevzuat({"question":"Bilgi edinme başvurusına kurum kaç iş günü içinde cevap vermek zorundadır?","retriever":"dense"})`  
**Not:** Yalnızca metin aracı; SQL gerekmez. 4982 m.11.

> 4982 sayılı Bilgi Edinme Hakkı Kanunu, madde 11'e göre kurum ve kuruluşlar, başvuru üzerine istenen bilgi veya belgeye erişimi onbeş iş günü içinde sağlarlar. Ancak, başvuru içeriğinin birden fazla kurum ve kuruluşu ilgilendirmesi veya başvuru ile ilgili olarak bir başka kurum ve kuruluşun görüşünün alınması durumlarında bu süre otuz iş gününe uzatılabilir. Bu süre uzatıldığında, sürenin uzatılması ve gerekçesi başvuru sahibine yazılı olarak ve onbeş iş günü sürenin bitiminden önce bildirilir. Dolayısıyla, genel olarak kurum ve kuruluşlar, başvurularına onbeş iş günü içinde cevap vermek zorundadır.

### a06 ✅

**Soru:** Kamu İhale Kanununda kaç geçici madde var ve geçici 1. madde neyi düzenliyor?  
**Araçlar:** `query_db({"sql":"SELECT COUNT(*) FROM maddeler WHERE kanun_no = '4734' AND tur = 'gecici'"})` → `get_madde({"kanun":"4734","madde":"geçici 1"})` (onarıldı)  
**Not:** 21 (farklı etiket) ya da 23 (tekrarlar dahil) kabul. Geçici 1: standart ihale dokümanları ve yönetmelikler.

> Gecici madde sayısına göre, 4734 sayılı Kamu İhale Kanunu'da 23 tane geçici madde bulunmaktadır.
> 
> Geçici 1. madde, standart ihale dokümanları ve yönetmeliklerin hazırlanmasına ilişkin bilgiyi içerir. Bu madde, ilgili kurum ve kuruluşların görüşleri alınarak Kamu İhale Kurumu tarafından Kanunun yürürlüğe gireceği tarihe kadar hazırlanması ve Resmî Gazetede yayımlanması gerektiğini belirtir. Ayrıca, bu madde, bu dokümanların yürürlüğe konulmadan önce idarelerin mevcut esaslar ve yönetmelik hükümlerini uygulamaya devam etmesi gerektiğini de belirtir.
> 
> Bu bilgilere göre, geçici 1. madde, standart ihale dokümanları ve yönetmeliklerin hazırlanmasına ve yürürlüğe konulmasına ilişkin düzenlemeleri düzenliyor.

### a07 ✅

**Soru:** 4982 sayılı kanunun 4. maddesine göre yabancılar bilgi edinme hakkından yararlanabilir mi?  
**Araçlar:** `get_madde({"kanun":"4982","madde":"4"})`  
**Not:** Madde numarası verilmiş: get_madde beklenir. Şart: karşılıklılık ilkesi.

> 4982 sayılı Kanun, Madde 4'e göre yabancılar bilgi edinme hakkından yararlanabilir. Bu madde, Türkiye'de ikamet eden yabancılar ve Türkiye'de faaliyette bulunan yabancı tüzel kişilerin, isteyecekleri bilgi kendileriyle veya faaliyet alanlarıyla ilgili olmak kaydıyla ve karşılıklılık ilkesi çerçevesinde, bu Kanun hükümlerinden yararlanma hakkını sağlar. Ayrıca, bu hakkı Türkiye'nin taraf olduğu uluslararası sözleşmelerden doğan hak ve yükümlülükleri de kapsar.

### a08 ✅

**Soru:** Devlet memurları ticaret yapabilir mi?  
**Araçlar:** `search_mevzuat({"question":"Devlet memurları ticaret yapabilir mi?","n":5})`  
**Not:** Madde numarası verilmemiş: arama beklenir. 657 m.28.

> 657 sayılı Devlet Memurları Kanunu, madde 28'inde devlet memurlarının ticaret yapma yasağını belirtiyor. Bu madde, memurların Türk Ticaret Kanununa göre ticaret yapma, sanayi müesseselerinde görev alma, ticari mümessil veya ticari vekil veya komandit şirkette ortak veya komandite ortak olma gibi faaliyetleri yasaktır. Ayrıca, madde 27'inde de belirtilen greve katılmak veya desteklemek gibi faaliyetleri de yasaktır.
> 
> Sonuç olarak, 657 sayılı Devlet Memurları Kanunu, madde 28 ve 27'ine göre devlet memurları ticaret yapamaz.

