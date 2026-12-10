# Cevap raporu: phase2_hard_answers_dense_v2

- **Tarih:** 2026-12-01  |  **Retriever:** `dense`  |  **Koleksiyon:** `mevzuat_clean`
- **Model:** `qwen2.5:7b-instruct`  |  **Prompt:** `v2`
- **Soru seti:** 10 soru (hash `e366c55158`)  |  **Toplam süre:** 227.8 sn  |  **Ort. üretim:** 22.7 sn/soru

## Cevaplı sorular

| Kategori | n | Cevap verdi | Yanlış ret (model) | Yanlış ret (arama) | Çelişkili | Citation hatası | Citation uyarısı | Beklenen maddeye atıf |
|---|---|---|---|---|---|---|---|---|
| zor | 10 | 4 | 3 | 3 | 0 | 0 / 4 | 1 / 4 | 3 / 4 |
| **TOPLAM** | 10 | 4 | 3 | 3 | 0 | 0 / 4 | 1 / 4 | 3 / 4 |

### Nasıl okunur

- **Yanlış ret (model):** beklenen madde modele verilen 5 maddede vardı ama model reddetti. Prompt sorunu.
- **Yanlış ret (arama):** beklenen madde 5 maddeye hiç girmedi. Model doğru davranıp reddetti, sorun aramada.
- **Çelişkili:** atıflı bir cevap verip bir yerde ret cümlesi de yazmış. Cevap verdi sayılır, ama kullanıcı için kafa karıştırıcı.
- **Citation hatası:** bağlamda olmayan `[n]` ya da hiç atıf yok. **Uyarı:** anılan maddeye atıf yok ya da bağlam dışı bir madde anılıyor (masum olabilir, elle bak).
- İçerik doğruluğu (cevap `answer_hint` ile uyuşuyor mu) henüz ölçülmüyor. Aşağıdaki cevaplara elle bak.

## Sorunlu cevaplar

### h01 (zor) arama kaçırdı

**Soru:** Komşumun hangi hastalıkları olduğunu ve ne kadar kazandığını devlet dairesine dilekçe vererek öğrenebilir miyim?  
**Beklenen:** 4982 MADDE 21  
**Bağlam:** [1] 657 MADDE 188, [2] 657 MADDE 14, [3] 657 EK MADDE 39, [4] 657 MADDE 105, [5] 4734 MADDE 3  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### h03 (zor) arama kaçırdı

**Soru:** Maaşlar düşük diye bir dairedeki bütün memurlar anlaşıp bir hafta işe gitmese buna izin var mı?  
**Beklenen:** 657 MADDE 26  
**Bağlam:** [1] 657 MADDE 108, [2] 657 MADDE 99, [3] 657 MADDE 146, [4] 657 MADDE 104, [5] 657 MADDE 72  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### h05 (zor) 

**Soru:** Bir ihalede rakipleriyle fiyatı gizlice ayarladığı ortaya çıkan firma ne kadar süre devlet işlerinden uzak tutulur?  
**Beklenen:** 4734 MADDE 58, 4734 MADDE 59  
**Bağlam:** [1] 4734 MADDE 58, [2] 4734 MADDE 59, [3] 4734 MADDE 61, [4] 4734 MADDE 10, [5] 4734 MADDE 11  
**Uyarı:** Cevap Madde 58'den söz ediyor ama [1] atfı yok  

> İhalede rakipleriyle fiyatı gizlice ayarladığı bir firmanın, bu fiil veya davranış nedeniyle idarece 58. maddeye göre verilen yasaklama kararı, üç yıla kadar devlet işlerinden uzak tutulması gerekmektedir [K2].
> 
> Bu süre, idarece 58. maddenin ikinci fıkrasında belirtilen, haklarında ceza hükmolunanlar ve bu kişilerin sermayesinin yarısından fazlasına sahip olduğu sermaye şirketleri veya bu kişilerin ortağı olduğu şahıs şirketleri için de geçerlidir [K2].

### h07 (zor) arama kaçırdı

**Soru:** Bakanlıktan, son on yılda hangi ilde kaç kişinin işe alındığını karşılaştıran yeni bir analiz hazırlayıp bana göndermesini isteyebilir miyim?  
**Beklenen:** 4982 MADDE 7  
**Bağlam:** [1] 657 MADDE 239, [2] 4734 EK MADDE 9, [3] 657 EK MADDE 42, [4] 657 MADDE 152, [5] 4734 MADDE 62  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### h08 (zor) model kaçırdı

**Soru:** Erkek bir memur, çocuğu doğduktan sonra maaş almadan iki yıla yakın evde kalabilir mi?  
**Beklenen:** 657 MADDE 108  
**Bağlam:** [1] 657 MADDE 104, [2] 657 MADDE 108, [3] 657 EK MADDE 43, [4] 657 MADDE 105, [5] 657 MADDE 101  

> Hayır, erkek bir memur çocuk doğduktan sonra maaş almadan iki yıla yakın evde kalamaz. 
> 
> Bu durumda, memur doğum yapan eşinin maaş almadan iki yıla yakın evde kalmamasına benzer bir durumu ifade ediyor. Ancak, mevzuat, erkek memur için doğum sonrası analık izni ve süt izni gibi özel izinler belirli sürelerde tanır. 
> 
> Doğum yapan memur için madde 104, doğumdan sonra 24 hafta süreyle analık izni verilir. Ancak, soruda bahsedilen durum erkek memur için geçerli değildir. Erkek memur için doğum sonrası analık izni veya süt izni gibi özel izinler belirli sürelerde tanınır, ancak maaş almadan iki yıla yakın evde kalmak için belirli bir izin tanınmamaktadır.
> 
> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### h09 (zor) model kaçırdı

**Soru:** Kayınpederi vefat eden bir memur kaç gün izin alabilir?  
**Beklenen:** 657 MADDE 104  
**Bağlam:** [1] 657 MADDE 104, [2] 657 MADDE 105, [3] 657 MADDE 102, [4] 657 MADDE 101, [5] 657 MADDE 99  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### h10 (zor) model kaçırdı

**Soru:** Bir yazar romanında yaşayan gerçek kişilerin adlarını kullanırsa kişisel verileri koruma kanunu uygulanır mı?  
**Beklenen:** 6698 MADDE 28  
**Bağlam:** [1] 6698 MADDE 28, [2] 6698 MADDE 2, [3] 6698 MADDE 17, [4] 6698 MADDE 3, [5] 6698 MADDE 1  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı. [K1] ve [K2] maddelerinde realiteye dayalı faaliyetlerin ve otomatik olmayan işlemlerin kapsamı hakkında bilgi verilmiştir, ancak roman yazarının gerçek kişilerin adlarını kullanması konusunda açık bir hüküm bulunmamaktadır. Bu nedenle, mevzuatta belirtilen özel durumlar ve hallerde kişisel verilerin işlenmesi yasaklanmamaktadır.


Notlar faz dosyasında: `results/notlar/phase2.md`
