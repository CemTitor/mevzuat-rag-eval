# Faz 1 notları

Çalıştırmalar: `phase1_dense`

- Bugün ne eklendi:
  - Madde bazlı chunking (`app/text.py`), Türkçe büyük/küçük harf desteği, deterministik ID (uuid5 + `occurrence`) ile 16 çakışmanın düzeltilmesi
  - Ingestion: 4 kanun → 951 parça, bge-m3 embedding ile Qdrant'a yazıldı
  - Dense arama CLI (`scripts/search.py`) ve 6 birim test
  - Eval seti: önce 23 taslak soru (elle gözden geçirme betiği `review_eval.py` ile onaylandı), sonra 17 yeni soru (parafraz, çok madde, cevapsız) eklenip toplam 40 soruya çıkıldı
  - Eval runner (`scripts/run_eval.py`): kategori bazlı ve köken bazlı Recall@k / MRR raporu, tek komutla çalışıyor
  - Plan (`PLAN.md`) ve terim sözlüğü (`SOZLUK.md`)
  - Streamlit arayüzü (`ui/app.py`): jsonl dosyalarını terminale bakmadan okumak için. Arama sekmesi (soru yaz, madde metniyle sonuçları gör), Eval sekmesi (metrikler, kategori/köken filtresi, 1. sırada olmayan sorular, yeni eval çalıştırma), Karşılaştırma sekmesi (fazlar arası metrik tablosu ve sırası değişen sorular), Soru seti sekmesi (golden set tablosu). Doğrulama: arayüzdeki metrikler `metrics.json` ile aynı (R@1 0.81, R@5 0.97, MRR 0.93) ve "1. sırada olmayan" filtresi rapordaki 6 soruyla tutuyor. Başlatma: `uv run --group ui streamlit run ui/app.py`
- Neyi iyileştirdi / neyi bozdu: Bozulan bir şey olmadı. Zaten ilk prototip ve eval setini yeni kurduk, karşılaştıracak önceki bir sürüm yok. 23 soruluk ilk ölçümü 40 soruya çıkarınca sonuçlar yine iyi: Recall@5 0.97, Recall@10 1.00, MRR 0.93. Daha ilk prototipte arama kalitesi iyi görünüyor.
- Dikkat çeken soru: Sadece embedding ile yapılan dense arama bile gayet iyi çalışıyor. Golden set soruları fazla kolay olabilir mi diye düşünüyorum; mevzuata çok hakim olmadığım için daha zor sorular hazırlayamamış olabilirim. Bu yüzden skorlar iyimser olabilir. Gerçekten zorlanan sorular k07 (Kurul kaç üyeden oluşur, doğru madde 10. sırada) ve k02 (doğrudan temin, 2. sırada).
- 1. sırada gelmeyen soru cevapları: Bazı sorularda doğru madde 2. veya 10. sırada. Sebep: dense arama, soruyla kelime olarak yakın ama genel bir maddeyi öne çıkarabiliyor. k02'de 1. sıradaki Madde 4 ihale usullerini genel anlatıyor (0.706), asıl cevap Madde 22 ise halleri sayan bir liste olduğu için soruyla kelime örtüşmesi az (0.638). k07 için de benzer sebep düşünüyorum, henüz doğrulamadım. 2. sıra ilk 5'in içinde, LLM görür; 10. sıra dışında, görmez. Yani k07 gerçek kayıp, k02 sıralama sorunu.
- Yarın denenecek: Arama kalitesi skorlarını daha da yükseğe çekebilir miyiz diye birkaç yeni teknik entegre edip sonuçlara bakacağız: BM25 + RRF hibrit arama, reranker vb. Özellikle k07, k02, t09 gibi sırası düşen sorulara etkisine bakılacak. Mümkünse golden sete biraz daha zor sorular da eklenecek.
