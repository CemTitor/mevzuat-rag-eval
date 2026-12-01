from scripts.difficulty import classify


def r(retriever, recall5, first):
    return {"retriever": retriever, "recall@5": recall5, "first_rank": first}


def test_unanswerable_has_no_runs():
    assert classify([]) == "cevapsız"


def test_easy_when_all_find_mostly_first():
    assert classify([r("dense", 1, 1), r("bm25", 1, 2), r("hybrid", 1, 1)]) == "kolay"


def test_ranking_hard_when_all_find_but_rarely_first():
    assert classify([r("dense", 1, 2), r("bm25", 1, 2), r("hybrid", 1, 1)]) == "sıralama zor"


def test_needs_meaning_when_only_dense_family_reliable():
    assert classify([r("dense", 1, 1), r("dense_rerank", 1, 1), r("bm25", 0, None), r("bm25_f5", 0, 9)]) == "anlam gerekir"


def test_needs_keywords_when_only_bm25_reliable():
    assert classify([r("dense", 0, 8), r("bm25", 1, 1), r("bm25_f5", 1, 2), r("hybrid", 1, 3)]) == "kelime gerekir"


def test_hard_when_most_miss():
    assert classify([r("dense", 0, 12), r("dense_rerank", 1, 5), r("bm25", 0, 19), r("hybrid", 0, 9)]) == "zor"


def test_partial_recall_counts_as_miss():
    # cok_madde: iki maddeden biri ilk 5'te değilse bulunmadı sayılır
    assert classify([r("dense", 0.5, 1), r("bm25", 0.5, 1), r("hybrid", 0.5, 2)]) == "zor"
