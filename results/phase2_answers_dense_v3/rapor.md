# Cevap raporu: phase2_answers_dense_v3

- **Tarih:** 2026-12-01  |  **Retriever:** `dense`  |  **Koleksiyon:** `mevzuat_clean`
- **Model:** `qwen2.5:7b-instruct`  |  **Prompt:** `v3`
- **Soru seti:** 40 soru (hash `c7866ff604`)  |  **Toplam süre:** 612.5 sn  |  **Ort. üretim:** 15.2 sn/soru

## Cevaplı sorular

| Kategori | n | Cevap verdi | Yanlış ret (model) | Yanlış ret (arama) | Çelişkili | Citation hatası | Citation uyarısı | Beklenen maddeye atıf |
|---|---|---|---|---|---|---|---|---|
| tek_madde | 15 | 14 | 1 | 0 | 0 | 0 / 14 | 1 / 14 | 13 / 14 |
| kelime_kesin | 8 | 7 | 0 | 1 | 0 | 0 / 7 | 1 / 7 | 6 / 7 |
| parafraz | 7 | 5 | 2 | 0 | 0 | 1 / 5 | 1 / 5 | 4 / 5 |
| cok_madde | 5 | 4 | 1 | 0 | 0 | 1 / 4 | 1 / 4 | 3 / 4 |
| **TOPLAM** | 35 | 30 | 4 | 1 | 0 | 2 / 30 | 4 / 30 | 26 / 30 |

## Cevapsız sorular

Doğru ret: **5 / 5**

### Nasıl okunur

- **Yanlış ret (model):** beklenen madde modele verilen 5 maddede vardı ama model reddetti. Prompt sorunu.
- **Yanlış ret (arama):** beklenen madde 5 maddeye hiç girmedi. Model doğru davranıp reddetti, sorun aramada.
- **Çelişkili:** atıflı bir cevap verip bir yerde ret cümlesi de yazmış. Cevap verdi sayılır, ama kullanıcı için kafa karıştırıcı.
- **Citation hatası:** bağlamda olmayan `[n]` ya da hiç atıf yok. **Uyarı:** anılan maddeye atıf yok ya da bağlam dışı bir madde anılıyor (masum olabilir, elle bak).
- İçerik doğruluğu (cevap `answer_hint` ile uyuşuyor mu) henüz ölçülmüyor. Aşağıdaki cevaplara elle bak.

## Sorunlu cevaplar

### t04 (tek_madde) model kaçırdı

**Soru:** İhaleyi kazanandan hangi oranda kesin teminat alınır?  
**Beklenen:** 4734 MADDE 43  
**Bağlam:** [1] 4734 MADDE 43, [2] 4734 MADDE 33, [3] 4734 MADDE 42, [4] 4734 MADDE 44, [5] 4734 MADDE 21  

> Bağlamda sorunun konusunu düzenleyen bir hüküm bulunmadığından, cevap:
> 
> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### t10 (tek_madde) 

**Soru:** Bilgi edinme isteği reddedilen kişi kaç gün içinde itiraz edebilir?  
**Beklenen:** 4982 MADDE 13  
**Bağlam:** [1] 4982 MADDE 13, [2] 4982 MADDE 12, [3] 6698 MADDE 14, [4] 4734 MADDE 55, [5] 4982 MADDE 11  
**Uyarı:** Cevap Madde 13'den söz ediyor ama [1] atfı yok  
**Uyarı:** Cevap Madde 12'den söz ediyor ama [2] atfı yok  

> Başvurunun reddedilmesi hâlinde, ilgili kişi, veri sorumlusunun cevabını öğrendiği tarihten itibaren otuz ve her hâlde başvuru tarihinden itibaren altmış gün içinde Kurula şikâyette bulunabilir. Ancak bu süre, Madde 13'deki 15 gün itiraz süresini kapsamlı olarak geçmektedir. Dolayısıyla, soru sorulan durumda 15 gün itiraz süresi dahil olmak üzere toplam 45 gün itiraz edilebilir. Ancak, Madde 12 ve Madde 13'e göre, yargı yoluna başvurmadan önce 15 gün itiraz süresi bulunmaktadır. Bu nedenle, reddedilen başvuru sahibi yargı yoluna başvurmadan önce 15 gün itiraz edebilir. [K3]

### k06 (kelime_kesin) 

**Soru:** Veri Sorumluları Siciline kayıt zorunlu mudur?  
**Beklenen:** 6698 MADDE 16  
**Bağlam:** [1] 6698 MADDE 16, [2] 6698 MADDE 28, [3] 6698 GEÇİCİ MADDE 1, [4] 6698 MADDE 12, [5] 6698 MADDE 9  
**Uyarı:** Cevap Madde 16'den söz ediyor ama [1] atfı yok  

> Evet, Veri Sorumluları Siciline kayıt zorunludur. Bu zorunluluk, [K2] madde 16 numaralı hükümda belirtilmiştir.

### k07 (kelime_kesin) arama kaçırdı

**Soru:** Kişisel Verileri Koruma Kurulu kaç üyeden oluşur?  
**Beklenen:** 6698 MADDE 21  
**Bağlam:** [1] 6698 MADDE 33, [2] 6698 MADDE 26, [3] 6698 MADDE 19, [4] 6698 MADDE 27, [5] 6698 GEÇİCİ MADDE 1  

> Bağlamda Kişisel Verileri Koruma Kurulu'nun tam üyeliği hakkında belirtilmemiş. Bu nedenle, cevap:
> 
> Bağlamda Kişisel Verileri Koruma Kurulu'nun üyeliği hakkında hüküm yok.

### p01 (parafraz) model kaçırdı

**Soru:** Depremden sonra belediye acil çadır ihtiyacını gazeteye ilan vermeden, birkaç firmayla konuşarak satın alabilir mi?  
**Beklenen:** 4734 MADDE 21  
**Bağlam:** [1] 4734 MADDE 21, [2] 4734 MADDE 22, [3] 4734 EK MADDE 2, [4] 4734 MADDE 13, [5] 4734 MADDE 2  

> Hayır, belediye acil çadır ihtiyacını gazeteye ilan vermeden, birkaç firmayla konuşarak satın alamaz. Bağlamda, Madde 21 b) bendi acil durumlar nedeniyle ivedi ihale yapılmasını gerektiren durumları belirtir ancak gazeteye ilan verme zorunluluğunu belirtmez. Bu durum için Madde 22 d) bendi uygulanabilir, ancak bu bendde ilan verme zorunluluğu belirtilmemiş ve acil durumlar nedeniyle ivedi ihale yapılmasını gerektiren durumlar belirtilmiştir. Dolayısıyla, belediye acil çadır ihtiyacını gazeteye ilan vermeden birkaç firmayla konuşarak satın alamaz.
> 
> Cevap: Bağlamda bu durum için bir hüküm bulunmadığından, ret: "Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı."

### p04 (parafraz) model kaçırdı

**Soru:** Devlette çalışan biri boş zamanında kendi dükkânını işletebilir mi?  
**Beklenen:** 657 MADDE 28  
**Bağlam:** [1] 657 MADDE 28, [2] 657 MADDE 4, [3] 657 MADDE 178, [4] 657 MADDE 223, [5] 657 MADDE 100  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### p07 (parafraz) 

**Soru:** Bir belediyenin ihalesine, o ihaleyi onaylayan yetkilinin kardeşinin şirketi girebilir mi?  
**Beklenen:** 4734 MADDE 11  
**Bağlam:** [1] 4734 MADDE 11, [2] 4734 MADDE 58, [3] 4734 MADDE 4, [4] 4734 MADDE 6, [5] 4734 EK MADDE 2  
**Hata:** Cevapta hiç [n] atfı yok  
**Uyarı:** Cevap Madde 11'den söz ediyor ama [1] atfı yok  

> Hayır, girebilmez. Bağlamda Madde 11'e göre, bir idarenin ihale yetkilisi kişileri ile bu yetkiye sahip kurullarda görevli kişiler, bu yetkiye sahip kişilerin eşleri ve akrabaları ihalelere katılamaz (Madde 11 c) ve e) bendleri). Bu ihale yetkilisinin kardeşinin şirketi bu kategoride yer alır ve bu nedenle ihalelere katılamaz.

### c02 (cok_madde) model kaçırdı

**Soru:** Hakkımdaki bilgiler için şirkete başvurdum ama cevap vermediler; ne kadar beklemeliyim ve sonra nereye şikâyet edebilirim?  
**Beklenen:** 6698 MADDE 13, 6698 MADDE 14  
**Bağlam:** [1] 6698 MADDE 14, [2] 4734 MADDE 55, [3] 4982 MADDE 13, [4] 6698 MADDE 13, [5] 4734 MADDE 56  

> Bağlamda sorunun konusunu düzenleyen bir hüküm bulunmadığından, cevap verilemeyecek.

### c04 (cok_madde) 

**Soru:** Kamu kurumları hangi durumlarda ilan yapmadan alım yapabilir?  
**Beklenen:** 4734 MADDE 21, 4734 MADDE 22  
**Bağlam:** [1] 4734 MADDE 22, [2] 4734 MADDE 21, [3] 4734 EK MADDE 12, [4] 4734 MADDE 13, [5] 4734 MADDE 28  
**Hata:** Cevapta hiç [n] atfı yok  
**Uyarı:** Cevap Madde 22'den söz ediyor ama [1] atfı yok  

> Kamu kurumları aşağıdaki durumlarda ilan yapmadan alım yapabilir:
> 
> - Madde 22 e) - İdarelerin ihtiyacına uygun taşınmaz mal alımı veya kiralanması.
> - Madde 22 f) - Özelliğinden ve belli süre içinde kullanılma zorunluluğundan dolayı stoklanması ekonomik olmayan veya acil durumlarda kullanılacak olan ilaç, aşı, serum, anti-serum, kan ve kan ürünleri ile ortez, protez gibi uygulama esnasında hastaya göre belirlenebilen ve hastaya özgü tıbbî sarf malzemeleri, test ve tetkik sarf malzemeleri alımları.
> 
> Bağlamda başka durumlar için ilan yapma gerekliliği bulunmaktadır.


Notlar faz dosyasında: `results/notlar/phase2.md`
