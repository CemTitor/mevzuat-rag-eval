from scripts.run_eval import article_ranking, score_question, summarize


def h(source, madde):
    return {"source": source, "madde": madde}


def test_article_ranking_dedupes_parts():
    hits = [h("a", "M1"), h("a", "M2"), h("a", "M1"), h("b", "M1")]
    assert article_ranking(hits) == [{("a", "M1")}, {("a", "M2")}, {("b", "M1")}]


def u(*keys):
    return [frozenset([k]) for k in keys]


def test_score_single_article():
    s = score_question([h("a", "M2")], u(("a", "M1"), ("a", "M2")))
    assert s["first_rank"] == 2 and s["rr"] == 0.5
    assert s["recall@1"] == 0 and s["recall@3"] == 1


def test_score_missing_article():
    s = score_question([h("a", "M9")], u(("a", "M1")))
    assert s["first_rank"] is None and s["rr"] == 0 and s["recall@10"] == 0


def test_score_multi_article_partial_recall():
    s = score_question([h("a", "M1"), h("a", "M7")], u(("a", "M1"), ("a", "M2"), ("a", "M3")))
    assert s["recall@5"] == 0.5 and s["first_rank"] == 1


def test_summarize_skips_unanswerable():
    rows = [
        {"category": "tek_madde", "rr": 1.0, **{f"recall@{k}": 1.0 for k in (1, 3, 5, 10)}},
        {"category": "cevapsiz"},
    ]
    s = summarize(rows)
    assert "cevapsiz" not in s and s["TOPLAM"]["n"] == 1


def test_multi_article_chunk_is_one_rank_and_hits_each_article():
    # Sabit parça M1 ve M2'yi kapsıyor: ikisi de 1. sırada; sonraki parça 2. sıra.
    hits = [{"source": "a", "madde": "M1", "maddeler": ["M1", "M2"]}, {"source": "a", "madde": "M3"}]
    s = score_question([h("a", "M2"), h("a", "M3")], article_ranking(hits))
    assert s["ranks"] == [1, 2] and s["recall@1"] == 0.5


def test_chunk_with_only_seen_articles_does_not_advance_rank():
    hits = [{"source": "a", "madde": "M1", "maddeler": ["M1", "M2"]},
            {"source": "a", "madde": "M2", "maddeler": ["M2"]}, {"source": "a", "madde": "M5"}]
    assert score_question([h("a", "M5")], article_ranking(hits))["ranks"] == [2]
