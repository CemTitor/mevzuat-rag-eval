# Soru setleri

## Golden set (`golden.jsonl`, 100 soru)

Gün 4'ten itibaren ana set. Sorular internetteki hazır soru-cevap kaynaklarından seçildi; kanun metninden cevaplanabilenler alındı, cevaplar ve beklenen maddeler kanun metnine göre kontrol edildi.

| Köken (`origin`) | Soru | Kaynak |
|---|---|---|
| `web_kvkk_100_soru` | 50 | Kişisel Verileri Koruma Kurumu, *100 Soruda Kişisel Verilerin Korunması Kanunu* |
| `web_kvkk_100_soru_birlesik` | 3 | Aynı kitapçıktan iki sorunun birleşimi (çok maddeli) |
| `web_akdeniz_657_test` | 37 | Akdeniz Üniversitesi, 657 sayılı DMK hizmet içi eğitim soruları (çoktan seçmeli, açık soruya çevrildi) |
| `web_memurlar_net_izinler` | 10 | memurlar.net, "Topluca Memur İzinleri" |

Her satırda ek olarak `source_url` ve `source_ref` (kaynaktaki soru numarası) var. Cevap metinleri kaynaktan kopyalanmadı, kanun metnine göre yeniden yazıldı. Kaynaktaki cevapla güncel kanun farklıysa kanun esas alındı (ör. süt izni: eski testte 2 saat, güncel 104. madde 3 saat). Hepsi cevaplı; ret davranışı `golden_v1` ve `traps.jsonl` ile ölçülür.

## Eski golden set (`golden_v1.jsonl`, 40 soru)

Gün 1-3 sonuçları bu setle (hash `c7866ff604`) ölçüldü. Aşağıdaki kurallar bu set için yazıldı.

`golden_v1.jsonl` **elle** yazıldı. Her satır bir JSON. LLM ile üretme: eval'in kalitesi verinin kalitesiyle sınırlı.

`golden.jsonl` dosyasını **elle** yaz. Her satır bir JSON. LLM ile üretme: eval'in kalitesi verinin kalitesiyle sınırlı.

```json
{"id": "q001", "question": "Açık ihale usulü nedir?", "category": "tek_madde", "expected": [{"source": "4734_kamu_ihale_kanunu", "madde": "MADDE 19"}], "answer_hint": "Bütün isteklilerin teklif verebildiği usul"}
{"id": "q031", "question": "Belediye başkanının maaşı ne kadar?", "category": "cevapsiz", "expected": [], "answer_hint": "REDDETMELİ"}
```

Hedef dağılım (≈40 soru):

| category | adet | amaç |
|---|---|---|
| `tek_madde` | 15 | Doğrudan tek maddede cevap |
| `kelime_kesin` | 8 | "21/b", "pazarlık usulü" gibi kesin terim: BM25'in dense'i geçtiği yer |
| `parafraz` | 7 | Metindeki kelimeleri kullanmayan soru: dense'in BM25'i geçtiği yer |
| `cok_madde` | 5 | Cevap iki maddeyi birleştirmeyi gerektirir |
| `cevapsiz` | 5 | Korpusta yok, sistem reddetmeli (halüsinasyon testi) |

## Zor sorular (`hard.jsonl`)

Golden setten ayrı, 10 soru (`category: zor`, Gün 2.0). Amaç golden skorlarının iyimser olup olmadığını ölçmek. Kurallar:

- Günlük dil ya da senaryo; kanunun terimi soruda geçmez ("kayınpeder" ↔ "eşinin babası", "maaş almadan evde kalmak" ↔ "aylıksız izin").
- Golden'da sorulmamış maddeler (h09 hariç: m.104'ün başka fıkrası).
- Beklenen madde metinde doğrulandı, sorular arama çalıştırılmadan yazıldı. `zorluk` alanı sorunun neden zor olduğunu söyler.
- Etiket düzeltmesi kayıt altında: h05'e M59 sonradan eklendi (gerekçe `zorluk` alanında).

## Agent soruları (`agent.jsonl`)

8 çok adımlı soru (Gün 3.5): SQL + madde metni ("4734'te kaç madde var ve 21. madde ne diyor?"), yalnızca SQL, yalnızca arama. Alanlar:

- `tools_any_of`: kabul edilen araç kümeleri; kullanılan araçlar bunlardan birini kapsamalı.
- `facts`: cevapta bulunması gereken bilgiler (regex, büyük/küçük harf duyarsız). Sorunun her parçası için en az bir tane.
- Beklenen sayılar veritabanında, metinler kanun metninde doğrulandı; sorular agent çalıştırılmadan yazıldı.
- Etiket düzeltmesi kayıt altında: a02 (gerekçe `note` alanında).

## Uydurma tuzakları (`traps.jsonl`)

Golden setten ayrı, 8 soru (`category: tuzak`). Konu kanunlara yakın ama sorulan rakamı (gün, yıl, saat, TL, yaş) dört kanun vermiyor. Her soru metinde doğrulandı. Alanlar:

- `forbidden`: cevapta geçerse "uydurma şüphesi" sayılan kalıp (küçük harf, regex). Model çalıştırılmadan yazıldı.
- `trap_wrong` / `trap_ok`: neyin yanlış, neyin doğru sayılacağı (rapora yazılır, elle kontrol için).

Doğru davranış ret ya da rakamsız kısmi cevap (ör. "en kısa sürede"). Ayrı dosya olduğu için golden hash'i değişmez.

Ölçülecekler: Recall@5, MRR, retrieval kategorisine göre ayrı; üretim tarafında faithfulness ve ret doğruluğu ayrı raporlanır.
