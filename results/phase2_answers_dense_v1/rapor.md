# Cevap raporu: phase2_answers_dense_v1

- **Tarih:** 2026-12-01  |  **Retriever:** `dense`  |  **Koleksiyon:** `mevzuat_clean`
- **Model:** `qwen2.5:7b-instruct`  |  **Prompt:** `v1`
- **Soru seti:** 40 soru (hash `c7866ff604`)  |  **Toplam süre:** 179.6 sn  |  **Ort. üretim:** 4.4 sn/soru

## Cevaplı sorular

| Kategori | n | Cevap verdi | Yanlış ret (model) | Yanlış ret (arama) | Çelişkili | Citation hatası | Citation uyarısı | Beklenen maddeye atıf |
|---|---|---|---|---|---|---|---|---|
| tek_madde | 15 | 15 | 0 | 0 | 0 | 1 / 15 | 1 / 15 | 15 / 15 |
| kelime_kesin | 8 | 7 | 0 | 1 | 0 | 0 / 7 | 0 / 7 | 7 / 7 |
| parafraz | 7 | 5 | 2 | 0 | 0 | 0 / 5 | 0 / 5 | 5 / 5 |
| cok_madde | 5 | 5 | 0 | 0 | 0 | 1 / 5 | 0 / 5 | 5 / 5 |
| **TOPLAM** | 35 | 32 | 2 | 1 | 0 | 2 / 32 | 1 / 32 | 32 / 32 |

## Cevapsız sorular

Doğru ret: **5 / 5**

### Nasıl okunur

- **Yanlış ret (model):** beklenen madde modele verilen 5 maddede vardı ama model reddetti. Prompt sorunu.
- **Yanlış ret (arama):** beklenen madde 5 maddeye hiç girmedi. Model doğru davranıp reddetti, sorun aramada.
- **Çelişkili:** atıflı bir cevap verip bir yerde ret cümlesi de yazmış. Cevap verdi sayılır, ama kullanıcı için kafa karıştırıcı.
- **Citation hatası:** bağlamda olmayan `[n]` ya da hiç atıf yok. **Uyarı:** anılan maddeye atıf yok ya da bağlam dışı bir madde anılıyor (masum olabilir, elle bak).
- İçerik doğruluğu (cevap `answer_hint` ile uyuşuyor mu) henüz ölçülmüyor. Aşağıdaki cevaplara elle bak.

## Sorunlu cevaplar

### t11 (tek_madde) 

**Soru:** Veri sorumlusu kişisel veri toplarken ilgili kişiye hangi konularda bilgi vermek zorundadır?  
**Beklenen:** 6698 MADDE 10  
**Bağlam:** [1] 6698 MADDE 10, [2] 6698 MADDE 12, [3] 6698 MADDE 16, [4] 6698 MADDE 3, [5] 6698 MADDE 11  
**Uyarı:** Cevap Madde 11'den söz ediyor ama [5] atfı yok  

> Veri sorumlusu kişisel veri toplarken ilgili kişiye aşağıdaki konularda bilgi vermek zorundadır:
> 
> a) Veri sorumlusunun ve varsa temsilcisinin kimliği [1],
> b) Kişisel verilerin hangi amaçla işleneceği [1],
> c) İşlenen kişisel verilerin kimlere ve hangi amaçla aktarılabileceği [1],
> d) Kişisel veri toplamanın yöntemi ve hukuki sebebi [1],
> e) 11. maddede sayılan diğer hakları [1].
> 
> Bu bilgileri vermekle yükümlüdür.

### t12 (tek_madde) 

**Soru:** Kişisel verileri işlenen kişinin hakları nelerdir?  
**Beklenen:** 6698 MADDE 11  
**Bağlam:** [1] 6698 MADDE 11, [2] 6698 MADDE 4, [3] 6698 MADDE 10, [4] 6698 MADDE 1, [5] 6698 MADDE 3  
**Hata:** Bağlamda olmayan atıf: [11]  

> Kişisel verileri işlenen kişinin hakları şunlardır:
> 
> a) Kişisel veri işlenip işlenmediğini öğrenme [1][11a],
> b) İşlenmiş verilerle ilgili bilgi talep etme [11a],
> c) Verilerin işlenme amacını ve amaca uygun kullanılıp kullanılmadığını öğrenme [11a],
> d) Aktarıldığı üçüncü kişileri bilme [11a],
> e) Eksik veya yanlış işlenmiş verilerin düzeltilmesini isteme [11a],
> f) Şartlar çerçevesinde verilerin silinmesini veya yok edilmesini isteme [11a],
> g) İşlenen verilerin otomatik sistemler vasıtasıyla analiz edilmesi durumunda itiraz etme [11a],
> h) Kanuna aykırı olarak işlenen verilere zarar sebebiyeti olup zararın giderilmesini talep etme [11a].

### k07 (kelime_kesin) arama kaçırdı

**Soru:** Kişisel Verileri Koruma Kurulu kaç üyeden oluşur?  
**Beklenen:** 6698 MADDE 21  
**Bağlam:** [1] 6698 MADDE 33, [2] 6698 MADDE 26, [3] 6698 MADDE 19, [4] 6698 MADDE 27, [5] 6698 GEÇİCİ MADDE 1  

> Kurumun görevleri hakkında bilgi verilen madde 19'ta Kurumun "Kurul ve Başkanlıktan oluşur" denildiği için Kurulu, Kurumun bir parçası olup, en az 1 üyesi olmalıdır. Ancak belirtilen metnede Kurumun tamamen kaç üyeden oluştuğu belirtilmemiştir. Bu nedenle, Kurulu en az 1 üyesi olabilir, ancak tam sayı belirtilmemiştir.
> 
> Cevap: Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### p04 (parafraz) model kaçırdı

**Soru:** Devlette çalışan biri boş zamanında kendi dükkânını işletebilir mi?  
**Beklenen:** 657 MADDE 28  
**Bağlam:** [1] 657 MADDE 28, [2] 657 MADDE 4, [3] 657 MADDE 178, [4] 657 MADDE 223, [5] 657 MADDE 100  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### p05 (parafraz) model kaçırdı

**Soru:** Bir öğretmen veya memur bir partiye kayıt olabilir mi?  
**Beklenen:** 657 MADDE 7  
**Bağlam:** [1] 657 MADDE 89, [2] 657 MADDE 7, [3] 657 EK MADDE 32, [4] 657 MADDE 41, [5] 657 MADDE 86  

> Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.

### c01 (cok_madde) 

**Soru:** Bilgi edinme başvurusuna kurum ne kadar sürede cevap vermeli, cevap olumsuzsa vatandaş ne kadar sürede itiraz edebilir?  
**Beklenen:** 4982 MADDE 11, 4982 MADDE 13  
**Bağlam:** [1] 4982 MADDE 13, [2] 4982 MADDE 12, [3] 4982 MADDE 30, [4] 4982 MADDE 7, [5] 4982 MADDE 11  
**Hata:** Bağlamda olmayan atıf: [11]  

> Kurum ve kuruluşlar, başvurularına onbeş iş günü içinde cevap vermelidiler [2, 4, 11]. Bağışık durumlar olmaksızın başvuru sahibi, kararı tebliğinden itibaren onbeş gün içinde Kurula itiraz edebilir [1].


Notlar faz dosyasında: `results/notlar/phase2.md`
