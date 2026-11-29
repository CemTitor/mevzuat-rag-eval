# Rapor: day1_dense

- **Tarih:** 2026-11-29
- **Retriever:** `dense`
- **Soru seti:** 40 soru (hash `c7866ff604`)
- **Köken dağılımı:** llm_draft_reviewed: 23, claude_assisted_reviewed: 17
- **Süre:** 2.3 s

## Arama kalitesi (kategori bazlı)

| Kategori | n | Recall@1 | Recall@3 | Recall@5 | Recall@10 | MRR |
|---|---|---|---|---|---|---|
| tek_madde | 15 | 0.93 | 1.00 | 1.00 | 1.00 | 0.97 |
| kelime_kesin | 8 | 0.75 | 0.88 | 0.88 | 1.00 | 0.82 |
| parafraz | 7 | 0.86 | 1.00 | 1.00 | 1.00 | 0.93 |
| cok_madde | 5 | 0.50 | 0.80 | 1.00 | 1.00 | 1.00 |
| **TOPLAM** | 35 | 0.81 | 0.94 | 0.97 | 1.00 | 0.93 |

Cevapsız 5 soru arama metriğine katılmadı (doğru davranış reddetmek, cevap üretimi gelince ölçülecek).

## Köken bazlı (sızıntı payı)

Soruyu kim yazdı? LLM maddeye bakarak yazdıysa maddenin kelimelerini kullanır ve arama kolaylaşır.

| Köken | n | Recall@1 | Recall@5 | MRR |
|---|---|---|---|---|
| llm_draft_reviewed | 23 | 0.87 | 0.96 | 0.92 |
| claude_assisted_reviewed | 12 | 0.71 | 1.00 | 0.96 |

Not: cok_madde'de iki madde aynı anda 1. sırada olamaz, bu yüzden Recall@1 en fazla 0.50 olur ve TOPLAM Recall@1'i aşağı çeker. Günler arası karşılaştırmada Recall@5 ve MRR'a bak.

## İdeal sırada gelmeyen sorular

Tek maddeli soruda doğru madde 1. sırada değilse, çok maddeli soruda beklenen maddeler ilk sıraları kaplamıyorsa burada listelenir.

| id | Kategori | Soru | Beklenen | Sıra(lar) | 1. sıradaki |
|---|---|---|---|---|---|
| k07 | kelime_kesin | Kişisel Verileri Koruma Kurulu kaç üyeden oluşur? | 6698 MADDE 21 | 10 | 6698 MADDE 33 |
| c01 | cok_madde | Bilgi edinme başvurusuna kurum ne kadar sürede cevap vermeli, cevap olumsuzsa vatandaş ne kadar sürede itiraz edebilir? | 4982 MADDE 11, 4982 MADDE 13 | 5, 1 | 4982 MADDE 13 |
| c02 | cok_madde | Hakkımdaki bilgiler için şirkete başvurdum ama cevap vermediler; ne kadar beklemeliyim ve sonra nereye şikâyet edebilirim? | 6698 MADDE 13, 6698 MADDE 14 | 4, 1 | 6698 MADDE 14 |
| t09 | tek_madde | Bilgi edinme başvurusu kaç iş günü içinde cevaplanır? | 4982 MADDE 11 | 2 | 4982 MADDE 13 |
| k02 | kelime_kesin | Doğrudan temin usulüne hangi hallerde başvurulabilir? | 4734 MADDE 22 | 2 | 4734 MADDE 4 |
| p05 | parafraz | Bir öğretmen veya memur bir partiye kayıt olabilir mi? | 657 MADDE 7 | 2 | 657 MADDE 89 |

## Cevap kalitesi

Henüz ölçülmüyor (LLM cevap üretimi Gün 2'de gelecek). Gelince: doğru cevap oranı, doğru ret oranı, citation geçerliliği.

## Notlarım (Cem dolduracak)

- Bugün ne eklendi:
  - Madde bazlı chunking (`app/text.py`), Türkçe büyük/küçük harf desteği, deterministik ID (uuid5 + `occurrence`) ile 16 çakışmanın düzeltilmesi
  - Ingestion: 4 kanun → 951 parça, bge-m3 embedding ile Qdrant'a yazıldı
  - Dense arama CLI (`scripts/search.py`) ve 6 birim test
  - Eval seti: önce 23 taslak soru (elle gözden geçirme betiği `review_eval.py` ile onaylandı), sonra 17 yeni soru (parafraz, çok madde, cevapsız) eklenip toplam 40 soruya çıkıldı
  - Eval runner (`scripts/run_eval.py`): kategori bazlı ve köken bazlı Recall@k / MRR raporu, tek komutla çalışıyor
  - Plan (`PLAN.md`) ve terim sözlüğü (`SOZLUK.md`)
  - Streamlit arayüzü (`ui/app.py`): jsonl dosyalarını terminale bakmadan okumak için. Arama sekmesi (soru yaz, madde metniyle sonuçları gör), Eval sekmesi (metrikler, kategori/köken filtresi, 1. sırada olmayan sorular, yeni eval çalıştırma), Karşılaştırma sekmesi (günler arası metrik tablosu ve sırası değişen sorular), Soru seti sekmesi (golden set tablosu). Doğrulama: arayüzdeki metrikler `metrics.json` ile aynı (R@1 0.81, R@5 0.97, MRR 0.93) ve "1. sırada olmayan" filtresi rapordaki 6 soruyla tutuyor. Başlatma: `uv run --group ui streamlit run ui/app.py`
- Neyi iyileştirdi / neyi bozdu: Bozulan bir şey olmadı. Zaten ilk prototip ve eval setini yeni kurduk, karşılaştıracak önceki bir sürüm yok. 23 soruluk ilk ölçümü 40 soruya çıkarınca sonuçlar yine iyi: Recall@5 0.97, Recall@10 1.00, MRR 0.93. Daha ilk prototipte arama kalitesi iyi görünüyor.
- Dikkat çeken soru: Sadece embedding ile yapılan dense arama bile gayet iyi çalışıyor. Golden set soruları fazla kolay olabilir mi diye düşünüyorum; mevzuata çok hakim olmadığım için daha zor sorular hazırlayamamış olabilirim. Bu yüzden skorlar iyimser olabilir. Gerçekten zorlanan sorular k07 (Kurul kaç üyeden oluşur, doğru madde 10. sırada) ve k02 (doğrudan temin, 2. sırada).
- 1. sırada gelmeyen soru cevapları: Bazı sorularda doğru madde 2. veya 10. sırada. Sebep: dense arama, soruyla kelime olarak yakın ama genel bir maddeyi öne çıkarabiliyor. k02'de 1. sıradaki Madde 4 ihale usullerini genel anlatıyor (0.706), asıl cevap Madde 22 ise halleri sayan bir liste olduğu için soruyla kelime örtüşmesi az (0.638). k07 için de benzer sebep düşünüyorum, henüz doğrulamadım. 2. sıra ilk 5'in içinde, LLM görür; 10. sıra dışında, görmez. Yani k07 gerçek kayıp, k02 sıralama sorunu.
- Yarın denenecek: Arama kalitesi skorlarını daha da yükseğe çekebilir miyiz diye birkaç yeni teknik entegre edip sonuçlara bakacağız: BM25 + RRF hibrit arama, reranker vb. Özellikle k07, k02, t09 gibi sırası düşen sorulara etkisine bakılacak. Mümkünse golden sete biraz daha zor sorular da eklenecek.
