from app.retrieval import f5, rrf


def d(i):
    return {"id": i, "source": "x", "madde": i}


def test_f5_truncates_tokens():
    assert f5(["kurulun", "kurulca", "üye"]) == ["kurul", "kurul", "üye"]


def test_rrf_rewards_items_high_in_both_lists():
    dense_list = [d("a"), d("b"), d("c")]
    bm25_list = [d("c"), d("b"), d("x")]
    fused = [x["id"] for x in rrf([dense_list, bm25_list])]
    # b iki listede 2. sırada; a ve c birer listede 1. ama diğerinde yok/3.
    assert fused[0] in {"b", "c"} and set(fused) == {"a", "b", "c", "x"}


def test_rrf_single_list_keeps_order():
    lst = [d("a"), d("b"), d("c")]
    assert [x["id"] for x in rrf([lst])] == ["a", "b", "c"]


def test_rerank_orders_by_score_and_keeps_ties_stable():
    from app.rerank import rerank

    items = [d("a"), d("b"), d("c"), d("e")]
    fake = {"a": 0.1, "b": 0.9, "c": 0.1, "e": 0.5}
    out = rerank("soru", items, lambda it: it["id"], scorer=lambda q, docs: [fake[x] for x in docs])
    assert [x["id"] for x in out] == ["b", "e", "a", "c"]


def test_rerank_empty():
    from app.rerank import rerank

    assert rerank("soru", [], str, scorer=lambda q, docs: []) == []
