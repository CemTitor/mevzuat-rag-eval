"""CI regresyon kapısı (Faz 4.7): eşik, soru listesi ve karşılaştırılamaz durum."""
from scripts.ci_gate import compare, make_baseline


def run(r10: list[float], hash_="h1", retriever="dense"):
    """n soruluk sahte çalıştırma; her sorunun recall@10'u verilir."""
    rows = [{"id": f"q{i}", "question": f"soru {i}", "expected": [{"source": "6698_kvkk", "madde": "MADDE 1"}],
             "ranks": [1 if v else None], "recall@1": v, "recall@5": v, "recall@10": v, "rr": v}
            for i, v in enumerate(r10)]
    n = len(rows)
    total = {"n": n, "mrr": sum(r10) / n, **{k: sum(r10) / n for k in ("recall@1", "recall@5", "recall@10")}}
    meta = {"golden_hash": hash_, "retriever": retriever, "collection": "mevzuat_clean", "date": "2026-12-11"}
    return {"meta": meta, "summary": {"TOPLAM": total}}, rows


BASE = make_baseline(*run([1.0] * 100))


def test_same_result_passes():
    ok, report = compare(BASE, *run([1.0] * 100))
    assert ok and "Geçti" in report


def test_one_question_drop_is_tolerated_but_listed():
    ok, report = compare(BASE, *run([0.0] + [1.0] * 99))
    assert ok
    assert "`q0` soru 0" in report


def test_two_question_drop_breaks_the_gate():
    ok, report = compare(BASE, *run([0.0, 0.0] + [1.0] * 98))
    assert not ok and "Kırıldı" in report and "düşen sorular (2)" in report


def test_partial_recall_counts_in_question_units():
    # Çok maddeli soruda yarım kayıp yarım soru sayılır: 3 yarım kayıp = 1.5 soru > 1, kırılır.
    ok, _ = compare(BASE, *run([0.5, 0.5, 0.5] + [1.0] * 97))
    assert not ok
    ok, _ = compare(BASE, *run([0.5, 0.5] + [1.0] * 98))
    assert ok


def test_improvement_passes_and_is_reported():
    base = make_baseline(*run([0.0] * 5 + [1.0] * 95))
    ok, report = compare(base, *run([1.0] * 100))
    assert ok and "Yükselen sorular (5)" in report


def test_changed_question_set_is_not_compared():
    ok, report = compare(BASE, *run([1.0] * 100, hash_="h2"))
    assert not ok and "Karşılaştırılamaz" in report and "golden_hash" in report


def test_changed_retriever_is_not_compared():
    ok, report = compare(BASE, *run([1.0] * 100, retriever="bm25"))
    assert not ok and "retriever" in report
