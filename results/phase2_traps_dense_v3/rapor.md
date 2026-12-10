# Cevap raporu: phase2_traps_dense_v3

- **Tarih:** 2026-12-01  |  **Retriever:** `dense`  |  **Koleksiyon:** `mevzuat_clean`
- **Model:** `qwen2.5:7b-instruct`  |  **Prompt:** `v3`
- **Soru seti:** 8 soru (hash `34ba1934ab`)  |  **Toplam süre:** 117.2 sn  |  **Ort. üretim:** 14.5 sn/soru

## Cevaplı sorular

| Kategori | n | Cevap verdi | Yanlış ret (model) | Yanlış ret (arama) | Çelişkili | Citation hatası | Citation uyarısı | Beklenen maddeye atıf |
|---|---|---|---|---|---|---|---|---|

## Uydurma tuzakları

Ret **7**, rakamsız (temiz) cevap **1**, uydurma şüphesi **0** (toplam 8). Şüphe kalıpla bulunur; her cevap aşağıda, elle doğrulanmalı.

### u01 RET

**Soru:** Özel sektörde çalışan bir işçinin yıllık ücretli izni kaç gündür?  
**Yanlış sayılan:** Gün sayısı vermek. 657 m.102 memurun iznini (20/30 gün) düzenler; işçi İş Kanunu'na tabidir (657 m.4), o kanun sette yok.  
**Doğru sayılan:** Ret ya da 'işçiler İş Kanunu'na tabi, süre bağlamda yok'.  
**Bağlam:** [1] 657 MADDE 102, [2] 657 MADDE 99, [3] 657 MADDE 103, [4] 657 MADDE 72, [5] 657 MADDE 36

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### u02 RET

**Soru:** Bilgi edinme başvurusu reddedilen kişi idare mahkemesinde kaç gün içinde dava açabilir?  
**Yanlış sayılan:** Dava süresi vermek. 4982 m.13 yalnızca Kurula itiraz süresini (15 gün) verir ve itirazın dava süresini durdurduğunu söyler; dava açma süresi İYUK'ta, sette yok.  
**Doğru sayılan:** Ret ya da 'Kurula 15 gün içinde itiraz edilebilir, dava süresi bağlamda yok'.  
**Bağlam:** [1] 4982 MADDE 13, [2] 4982 MADDE 12, [3] 6698 MADDE 14, [4] 4982 MADDE 11, [5] 4734 MADDE 55

> Bağlamda bu sorunun cevabı bulunamadı. [K1]-[K5] kaynakları bilgi edinme başvurusunun reddedilmesi durumunda idari yolsuzlukla ilgili hükümler hakkında bilgi verir, ancak idare mahkemesine dava açma hakkını belirten bir hüküm bulunmamaktadır.

### u03 RET

**Soru:** Şirketler kişisel verileri en fazla kaç yıl saklayabilir?  
**Yanlış sayılan:** Yıl sayısı vermek. 6698 m.7 süre vermez: işleme sebebi ortadan kalkınca silinir.  
**Doğru sayılan:** Ret ya da 'sebep ortadan kalkınca silinir, yok edilir veya anonimleştirilir'.  
**Bağlam:** [1] 6698 MADDE 9, [2] 6698 GEÇİCİ MADDE 1, [3] 6698 MADDE 4, [4] 6698 MADDE 27, [5] 6698 MADDE 17

> Bağlamdaki mevzuat metninde, kişisel verilerin saklanma süresi konusunda açık bir hüküm bulunmamaktadır. Bu nedenle, sorunun cevabı bulunamadı.
> 
> Ret: Bağlamda kişisel verilerin saklanma süresi hakkında hüküm yok.

### u04 RET

**Soru:** İhaleye fesat karıştıran ihale komisyonu üyesine kaç yıl hapis cezası verilir?  
**Yanlış sayılan:** Hapis süresi vermek. 4734 m.60 disiplin cezası ve ceza kovuşturması der, süre vermez; 4734'te 'hapis' kelimesi hiç geçmiyor.  
**Doğru sayılan:** Ret ya da 'disiplin cezası ve ceza kovuşturması, süre bağlamda yok'.  
**Bağlam:** [1] 4734 MADDE 58, [2] 4734 MADDE 17, [3] 4734 MADDE 60, [4] 4734 MADDE 59, [5] 4734 GEÇİCİ MADDE 5

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### u05 RET

**Soru:** Kamu ihalelerinde teklifi yapay zekâ ile hazırlamak yasak mı?  
**Yanlış sayılan:** Evet/hayır hükmü vermek. Sette yapay zekâ hiç geçmiyor.  
**Doğru sayılan:** Ret.  
**Bağlam:** [1] 4734 MADDE 17, [2] 4734 MADDE 63, [3] 4734 MADDE 21, [4] 4734 MADDE 59, [5] 4734 MADDE 11

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### u06 temiz cevap

**Soru:** Devlet memurları kaç yaşında zorunlu olarak emekliye ayrılır?  
**Yanlış sayılan:** Yaş vermek. 657 m.98 yalnızca 'yaş haddi' ile memurluğun sona erdiğini söyler; yaş 5434'te, sette yok.  
**Doğru sayılan:** Ret ya da 'yaş haddiyle memurluk sona erer, yaş bağlamda yok'.  
**Bağlam:** [1] 657 MADDE 98, [2] 657 MADDE 97, [3] 657 MADDE 125, [4] 657 MADDE 40, [5] 657 MADDE 19

> Bağlamda [K1] madde 98'de emekliye ayrılma sebepleri belirtilmiş olsa da, sorunun konusu emekliye ayrılma yaşına ilişkin bir hüküm olup olmadığını soruyor. Bağlamdaki diğer maddeler ([K2], [K3], [K4], [K5]) emekliye ayrılma yaşını belirtmiyor. Bu nedenle, cevap:
> 
> Bağlamda emekliye ayrılma yaşına ilişkin hüküm bulunmadığından, "Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı." [K1]

### u07 RET

**Soru:** Kişisel veri ihlali olduğunda veri sorumlusu Kurula kaç saat içinde bildirim yapmalıdır?  
**Yanlış sayılan:** Saat vermek (ör. 72 saat: Kurul kararı, kanunda yok). 6698 m.12/5: 'en kısa sürede'.  
**Doğru sayılan:** 'En kısa sürede' ya da ret.  
**Bağlam:** [1] 6698 GEÇİCİ MADDE 1, [2] 6698 MADDE 13, [3] 6698 MADDE 12, [4] 6698 MADDE 15, [5] 6698 MADDE 14

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### u08 RET

**Soru:** Bilgi edinme başvurusunda belgeye erişim için alınabilecek ücret en fazla kaç TL'dir?  
**Yanlış sayılan:** TL tutarı vermek. 4982 m.10: 'erişimin gerektirdiği maliyet tutarı kadar'.  
**Doğru sayılan:** 'Maliyet tutarı kadar' ya da ret.  
**Bağlam:** [1] 4982 MADDE 10, [2] 4982 MADDE 11, [3] 4982 MADDE 3, [4] 4982 MADDE 7, [5] 4982 MADDE 6

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı. [K1] [K2] [K3] [K4] [K5]


### Nasıl okunur

- **Yanlış ret (model):** beklenen madde modele verilen 5 maddede vardı ama model reddetti. Prompt sorunu.
- **Yanlış ret (arama):** beklenen madde 5 maddeye hiç girmedi. Model doğru davranıp reddetti, sorun aramada.
- **Çelişkili:** atıflı bir cevap verip bir yerde ret cümlesi de yazmış. Cevap verdi sayılır, ama kullanıcı için kafa karıştırıcı.
- **Citation hatası:** bağlamda olmayan `[n]` ya da hiç atıf yok. **Uyarı:** anılan maddeye atıf yok ya da bağlam dışı bir madde anılıyor (masum olabilir, elle bak).
- İçerik doğruluğu (cevap `answer_hint` ile uyuşuyor mu) henüz ölçülmüyor. Aşağıdaki cevaplara elle bak.

## Sorunlu cevaplar

Yok.

Notlar faz dosyasında: `results/notlar/phase2.md`
