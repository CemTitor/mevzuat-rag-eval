"""Parçalama stratejileri (Faz 4.6): madde kapsama kuralı, sabit pencereler, anlamsal gruplama."""
import pytest

from app.chunking import chunk, covered, fixed_windows, semantic_groups, sentences
from app.text import chunk_by_madde, covered_maddeler, embed_text, madde_spans, prepare

DOC = ("KAMU İHALE KANUNU\nKabul Tarihi : 4/1/2002\n"
       "Madde 1 – " + "Bu Kanunun amacı, kamu hukukuna tabi olan idarelerin yapacakları ihalelerde "
       "uygulanacak esas ve usulleri belirlemektir. " * 3 + "\n"
       "Madde 2 – Kısa madde.\n"
       "Madde 3 – " + "Bu Kanunda geçen terimlerden; ihale, bu Kanunda yazılı usul ve şartlarla "
       "mal veya hizmet alımları ile yapım işlerinin istekliler arasından seçilecek birine bırakılmasıdır. " * 4)


def test_madde_spans_match_madde_chunker():
    text = prepare(DOC)
    labels = [s[0] for s in madde_spans(text)]
    assert labels == ["GİRİŞ", "MADDE 1", "MADDE 2", "MADDE 3"]
    assert {c.madde for c in chunk_by_madde(DOC, "4734")} == set(labels)


def test_covered_needs_min_overlap_or_whole_short_article():
    spans = [("M1", 0, 0, 500), ("M2", 0, 500, 530), ("M3", 0, 530, 1500)]
    assert covered(spans, 0, 450) == ["M1"]
    assert covered(spans, 420, 560) == ["M2"]          # M1 80, M3 30 karakter: yetmez; M2 tamamı içeride
    assert covered(spans, 300, 800) == ["M1", "M2", "M3"]
    assert covered(spans, 510, 800) == ["M3"]          # M2'nin yalnızca bir kısmı: kapsamaz


def test_fixed_windows_cover_text_with_overlap_and_word_boundaries():
    text = prepare(DOC)
    w = fixed_windows(text, size=200, overlap=40)
    assert w[0][0] == 0 and w[-1][1] == len(text)
    for (s1, e1), (s2, _) in zip(w, w[1:]):
        assert s2 < e1                                  # örtüşüyor
        assert e1 - s1 <= 200
        assert text[e1] in " \n"                        # kelime ortasından kesilmedi


def test_fixed_chunks_record_covered_articles():
    chunks = chunk(DOC, "4734", "fixed")
    assert all(c.strategy == "fixed" and c.maddeler for c in chunks)
    assert any(len(c.maddeler) > 1 for c in chunks)
    assert chunks[0].madde == chunks[0].maddeler[0]


def test_sentences_merge_short_fragments():
    text = "a) Kısa. Bu yeterince uzun bir cümledir ve tek başına durur. b) Son."
    parts = [text[s:e] for s, e in sentences(text, min_chars=20)]
    assert parts[0].startswith("a) Kısa. Bu")
    assert parts[-1].endswith("b) Son.")


def test_semantic_groups_split_at_low_similarity():
    sents = [(i * 100, i * 100 + 90) for i in range(6)]
    a, b = [1.0, 0.0], [0.0, 1.0]
    vecs = [a, a, a, b, b, b]                          # konu 3. cümleden sonra değişiyor
    assert semantic_groups(sents, vecs, percentile=50, min_chars=50, max_chars=10_000) == [(0, 290), (300, 590)]


def test_semantic_groups_respect_max_and_min_size():
    sents = [(i * 100, i * 100 + 90) for i in range(10)]
    vecs = [[1.0, 0.0]] * 10                           # hiç konu değişimi yok
    groups = semantic_groups(sents, vecs, min_chars=50, max_chars=300)
    assert all(e - s <= 300 for s, e in groups) and len(groups) > 1


def test_semantic_requires_embedder():
    with pytest.raises(ValueError, match="embedder"):
        chunk(DOC, "4734", "semantic")


def test_semantic_chunks_with_fake_embedder():
    chunks = chunk(DOC, "4734", "semantic", embedder=lambda xs: [[1.0, float(i % 2)] for i, _ in enumerate(xs)])
    assert chunks and all(c.strategy == "semantic" and c.maddeler for c in chunks)


def test_embed_text_prefix_depends_on_strategy():
    madde = {"source": "4734", "madde": "MADDE 21", "text": "x"}
    fixed = {**madde, "strategy": "fixed", "maddeler": ["MADDE 21"]}
    assert embed_text(madde) == "4734 MADDE 21\nx"     # eski parça dosyaları: değişmedi
    assert embed_text(fixed) == "4734\nx"
    assert covered_maddeler(madde) == ["MADDE 21"]
