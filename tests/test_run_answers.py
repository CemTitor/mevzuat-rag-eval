from app.answer import Source
from app.citations import check
from scripts.run_answers import score_answer, summarize_answers

CTX = [Source(1, "4982", "MADDE 13", ""), Source(2, "4982", "MADDE 11", "")]
REF = "Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı."


def q(cat, *maddeler):
    return {"category": cat, "expected": [{"source": "4982", "madde": m} for m in maddeler]}


def row(question, answer, refused):
    r = score_answer(question, CTX, answer, refused, check(answer, CTX, refused))
    return {**r, "category": question["category"], "seconds": {"generate": 2.0}}


def test_false_refusal_is_split_by_whether_expected_was_in_context():
    assert row(q("tek_madde", "MADDE 11"), REF, True)["false_refusal"] == "model kaçırdı"
    assert row(q("tek_madde", "MADDE 21"), REF, True)["false_refusal"] == "arama kaçırdı"


def test_good_answer_cites_expected():
    r = row(q("tek_madde", "MADDE 11"), "On beş iş günü [2].", False)
    assert r["cites_expected"] and not r["citation_error"] and "false_refusal" not in r


def test_invalid_citation_is_error():
    assert row(q("tek_madde", "MADDE 11"), "On beş iş günü [11].", False)["citation_error"]


def test_summary_counts():
    rows = [
        row(q("tek_madde", "MADDE 11"), "On beş iş günü [2].", False),
        row(q("tek_madde", "MADDE 11"), REF, True),
        row(q("parafraz", "MADDE 21"), REF, True),
        row(q("parafraz", "MADDE 13"), "Süre [7].", False),
        row(q("cevapsiz"), REF, True),
        row(q("cevapsiz"), "Uydurma cevap [1].", False),
    ]
    s = summarize_answers(rows)
    t = s["TOPLAM"]
    assert (t["n"], t["cevap_verdi"], t["yanlis_ret_model"], t["yanlis_ret_arama"]) == (4, 2, 1, 1)
    assert (t["citation_hata"], t["beklenene_atif"]) == (1, 1)
    assert s["cevapsiz"] == {"n": 2, "dogru_ret": 1}
    assert s["_sure"]["ort_uretim_sn"] == 2.0
