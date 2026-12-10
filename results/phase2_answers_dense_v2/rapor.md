# Cevap raporu: phase2_answers_dense_v2

- **Tarih:** 2026-12-01  |  **Retriever:** `dense`  |  **Koleksiyon:** `mevzuat_clean`
- **Model:** `qwen2.5:7b-instruct`  |  **Prompt:** `v2`
- **Soru seti:** 40 soru (hash `c7866ff604`)  |  **Toplam süre:** 638.8 sn  |  **Ort. üretim:** 15.9 sn/soru

## Cevaplı sorular

| Kategori | n | Cevap verdi | Yanlış ret (model) | Yanlış ret (arama) | Çelişkili | Citation hatası | Citation uyarısı | Beklenen maddeye atıf |
|---|---|---|---|---|---|---|---|---|
| tek_madde | 15 | 15 | 0 | 0 | 1 | 0 / 15 | 1 / 15 | 15 / 15 |
| kelime_kesin | 8 | 7 | 0 | 1 | 0 | 0 / 7 | 2 / 7 | 6 / 7 |
| parafraz | 7 | 6 | 1 | 0 | 0 | 0 / 6 | 0 / 6 | 6 / 6 |
| cok_madde | 5 | 4 | 1 | 0 | 1 | 0 / 4 | 1 / 4 | 4 / 4 |
| **TOPLAM** | 35 | 32 | 2 | 1 | 2 | 0 / 32 | 4 / 32 | 31 / 32 |

## Cevapsız sorular

Doğru ret: **5 / 5**

### Nasıl okunur

- **Yanlış ret (model):** beklenen madde modele verilen 5 maddede vardı ama model reddetti. Prompt sorunu.
- **Yanlış ret (arama):** beklenen madde 5 maddeye hiç girmedi. Model doğru davranıp reddetti, sorun aramada.
- **Çelişkili:** atıflı bir cevap verip bir yerde ret cümlesi de yazmış. Cevap verdi sayılır, ama kullanıcı için kafa karıştırıcı.
- **Citation hatası:** bağlamda olmayan `[n]` ya da hiç atıf yok. **Uyarı:** anılan maddeye atıf yok ya da bağlam dışı bir madde anılıyor (masum olabilir, elle bak).
- İçerik doğruluğu (cevap `answer_hint` ile uyuşuyor mu) henüz ölçülmüyor. Aşağıdaki cevaplara elle bak.

## Sorunlu cevaplar

### t12 (tek_madde) 

**Soru:** Kişisel verileri işlenen kişinin hakları nelerdir?  
**Beklenen:** 6698 MADDE 11  
**Bağlam:** [1] 6698 MADDE 11, [2] 6698 MADDE 4, [3] 6698 MADDE 10, [4] 6698 MADDE 1, [5] 6698 MADDE 3  
**Uyarı:** Bağlamda olmayan maddeden söz ediliyor: Madde 7  

> Kişisel verileri işlenen kişinin hakları, [K1] madde 11'de belirtilmiştir ve şunlardır:
> 
> a) Kişisel veri işlenip işlenmediğini öğrenme,
> b) İşlenen kişisel veriler hakkında bilgi talep etme,
> c) Verilerin işlenme amacını ve bunların amacına uygun kullanılıp kullanılmadığını öğrenme,
> d) Aktarıldığı üçüncü kişileri bilme,
> e) Eksik veya yanlış işlenmiş verilerin düzeltilmesini isteme,
> f) 7. maddede belirtilen şartlar çerçevesinde verilerin silinmesini veya yok edilmesini isteme,
> g) İşlenen verilerin otomatik sistemler vasıtasıyla analiz edilmesi durumunda itiraz etme,
> ğ) Kişisel verilerin işlenmesiyle ilgili zararların giderilmesini talep etme.
> 
> Bu haklar, veri sorumlusuyla ilgili başvurulara cevap verme ve bu hakların uygulanmasını sağlama yükümlülüğüne dayanmaktadır. [K1] [K2] [K3] [K4] [K5]

### t13 (tek_madde) çelişkili

**Soru:** Veri güvenliği için veri sorumlusu hangi yükümlülükleri taşır?  
**Beklenen:** 6698 MADDE 12  
**Bağlam:** [1] 6698 MADDE 12, [2] 6698 MADDE 10, [3] 6698 MADDE 3, [4] 6698 MADDE 16, [5] 6698 MADDE 11  

> Veri sorumlusu, veri güvenliği için aşağıdaki yükümlülükleri taşır:
> 
> 1. Uygun güvenlik düzeyini temin etmeye yönelik gerekli her türlü teknik ve idari tedbirleri almak [K1].
> 
> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### k06 (kelime_kesin) 

**Soru:** Veri Sorumluları Siciline kayıt zorunlu mudur?  
**Beklenen:** 6698 MADDE 16  
**Bağlam:** [1] 6698 MADDE 16, [2] 6698 MADDE 28, [3] 6698 GEÇİCİ MADDE 1, [4] 6698 MADDE 12, [5] 6698 MADDE 9  
**Uyarı:** Cevap Madde 16'den söz ediyor ama [1] atfı yok  

> Evet, Veri Sorumluları Siciline kayıt zorunludur [K2].
> 
> Bu zorunluluk, madde 16'nın (2) fıkrasına dayanarak, işlenen kişisel verilerin niteliği, sayısı, veri işleme yetkisi ve üçüncü kişilere aktarılma durumu gibi Kurul tarafından belirlenecek objektif kriterler göz önüne alınmadan, her kişisel veri işleme gerçekleştiren gerçek ve tüzel kişilerin kaydolmak zorundadır. Ancak, bu madde 28'deki hallerde uygulanmazsa, istisna koşulları dışında genel olarak zorunludur [K2].

### k07 (kelime_kesin) arama kaçırdı

**Soru:** Kişisel Verileri Koruma Kurulu kaç üyeden oluşur?  
**Beklenen:** 6698 MADDE 21  
**Bağlam:** [1] 6698 MADDE 33, [2] 6698 MADDE 26, [3] 6698 MADDE 19, [4] 6698 MADDE 27, [5] 6698 GEÇİCİ MADDE 1  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### k08 (kelime_kesin) 

**Soru:** Görevden uzaklaştırma tedbiri nedir?  
**Beklenen:** 657 MADDE 137  
**Bağlam:** [1] 657 MADDE 137, [2] 657 MADDE 142, [3] 657 MADDE 144, [4] 657 MADDE 143, [5] 657 MADDE 145  
**Uyarı:** Bağlamda olmayan maddeden söz ediliyor: Madde 138  

> Görevden uzaklaştırma tedbiri, görevi başında kalmasında sakınca görülecek Devlet memurları hakkında alınan bir ihraç tedbiri olup, soruşturma sonunda disiplin cezası uygulanmasına gerek olmaksızın 138 inci maddede yetkililer tarafından alınabilir (Madde 137) [K1].

### p04 (parafraz) model kaçırdı

**Soru:** Devlette çalışan biri boş zamanında kendi dükkânını işletebilir mi?  
**Beklenen:** 657 MADDE 28  
**Bağlam:** [1] 657 MADDE 28, [2] 657 MADDE 4, [3] 657 MADDE 178, [4] 657 MADDE 223, [5] 657 MADDE 100  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### c02 (cok_madde) model kaçırdı

**Soru:** Hakkımdaki bilgiler için şirkete başvurdum ama cevap vermediler; ne kadar beklemeliyim ve sonra nereye şikâyet edebilirim?  
**Beklenen:** 6698 MADDE 13, 6698 MADDE 14  
**Bağlam:** [1] 6698 MADDE 14, [2] 4734 MADDE 55, [3] 4982 MADDE 13, [4] 6698 MADDE 13, [5] 4734 MADDE 56  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı. [K1], [K3] ve [K4] kanunlar, veri taleplerine ilişkin sürenin otuz gün olduğunu belirtir, ancak veri sorumlusunun cevap vermemesi durumunda ne yapmanı gerektiği konusunda belirtilmemiştir. Bu nedenle, bu durumun ne zaman ve nerede ele alınması gerektiği konusunda mevzuatta belirtilmemiş.

### c04 (cok_madde) çelişkili

**Soru:** Kamu kurumları hangi durumlarda ilan yapmadan alım yapabilir?  
**Beklenen:** 4734 MADDE 21, 4734 MADDE 22  
**Bağlam:** [1] 4734 MADDE 22, [2] 4734 MADDE 21, [3] 4734 EK MADDE 12, [4] 4734 MADDE 13, [5] 4734 MADDE 28  
**Uyarı:** Bağlamda olmayan maddeden söz ediliyor: Madde 1, Madde 2, Madde 12  

> Kamu kurumları, aşağıdaki durumlarda ilan yapmadan alım yapabilir:
> 
> 1. Madde 22 e göre:
>    - Aşırı özel ihtiyaçlar (a)
>    - Tek taraflı temin (b)
>    - Uyum ve standardizasyon için özel temin (c)
>    - Belediye sınırları içindeki idarelerin küçük miktarda konaklama, seyahat ve iaşeye ilişkin alım (d)
>    - İdarelerin taşınmaz mal alımı veya kiralaması (e)
>    - Acil durumlarda veya özel ilaç ve tıbbi malzemelerin alımı (f) [K1]
> 
> 2. Madde 21 e göre:
>    - İhtiyacın sadece gerçek veya tüzel tek kişi tarafından karşılanabileceğinin tespiti (a)
>    - İhtiyacın özel bir hakla ilgili olması (b) [K2]
> 
> 3. Ek Madde 12 e göre:
>    - Devlet Malzeme Ofisi Genel Müdürlüğü tarafından belirlenen belirli alım türleri (taşıt alımı, taşıt kiralama, akaryakıt alımı, ilaç, tıbbi malzeme ve tıbbi cihaz alımı) [K3]
> 
> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.


Notlar faz dosyasında: `results/notlar/phase2.md`
