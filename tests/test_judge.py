"""LLM hakem: çıktı okuma, puan hesabı, rapor özeti ve /ask entegrasyonu (hakem modeli yerine sahte fonksiyon)."""
import json

import app.api as api
from app.judge import citation_issues, judge, parse_verdict
from scripts.run_judge import judged_row, summarize
from tests.test_api import client, fake_ask  # noqa: F401  (fixture)


def raw(label="dogru", claims=()):
    return json.dumps({"dogruluk": label, "gerekce": "g", "iddialar": list(claims)}, ensure_ascii=False)


def claim(text="i", ctx=True, cites=(1,), sup=True):
    return {"iddia": text, "baglamda": ctx, "atif": list(cites), "atif_destekliyor": sup}


def test_scores_are_computed_from_labels():
    v = parse_verdict(raw("kismen", [claim(), claim(ctx=False, sup=False), claim(cites=())]), n_sources=5)
    assert v.correctness_score == 0.5
    assert v.faithfulness == 2 / 3                     # 3 iddiadan 2'si bağlamda
    assert v.citation_accuracy == 0.5                  # atıflı 2 iddiadan 1'i destekleniyor
    assert v.claims[2].supported is None and len(v.unsupported()) == 1


def test_citation_to_missing_source_counts_as_unsupported():
    v = parse_verdict(raw(claims=[claim(cites=("K7",), sup=True)]), n_sources=5)
    assert v.claims[0].cites == [7] and v.claims[0].supported is False


def test_k_labels_and_string_booleans_are_read():
    v = parse_verdict(raw("Doğru", [{"iddia": "x", "baglamda": "true", "atif": ["[K2]"], "atif_destekliyor": "evet"}]), 5)
    assert v.correctness == "dogru" and v.claims[0].cites == [2] and v.claims[0].supported


def test_broken_output_is_marked_not_scored():
    v = parse_verdict("puan: iyi", 5)
    assert v.correctness == "hata" and v.correctness_score is None and v.faithfulness is None


def test_judge_sends_hint_context_and_answer():
    seen = {}

    def chat(messages, options):
        seen["user"] = messages[1]["content"]
        return raw()
    v = judge("Soru?", "Cevap [K1].", "[K1] 4982 MADDE 11\nmetin", 1, hint="on beş gün", chat=chat)
    assert v.correctness == "dogru"
    assert "on beş gün" in seen["user"] and "[K1] 4982 MADDE 11" in seen["user"] and "Cevap [K1]." in seen["user"]


def test_judge_without_hint_says_yok():
    seen = {}

    def chat(messages, options):
        seen["user"] = messages[1]["content"]
        return raw("bilinmiyor")
    assert judge("S", "C", "B", 1, chat=chat).correctness_score is None
    assert "BEKLENEN CEVAP: (yok)" in seen["user"]


def test_summary_counts_refusal_as_zero_and_pools_citations():
    rows = [
        {"category": "tek", **judged_row({"expected": [1]}, parse_verdict(raw("dogru", [claim()]), 5))},
        {"category": "tek", **judged_row({"expected": [1]}, parse_verdict(raw("yanlis", [claim(sup=False)]), 5))},
        {"category": "tek", **judged_row({"expected": [1]}, None)},
    ]
    s = summarize(rows, "category")["TOPLAM"]
    assert (s["dogru"], s["yanlis"], s["ret"]) == (1, 1, 1)
    assert s["dogruluk"] == round(1 / 3, 3) and s["dogruluk_cevaplananda"] == 0.5
    assert s["atif_dogrulugu"] == 0.5 and s["desteklenmeyen_atif"] == 1


def test_ask_without_flag_does_not_call_judge(client, monkeypatch):  # noqa: F811
    monkeypatch.setattr(api, "judge", lambda *a, **k: (_ for _ in ()).throw(AssertionError("çağrılmamalı")))
    assert client.post("/ask", json={"question": "q"}).status_code == 200


def test_ask_verify_citations_adds_unsupported_claim_warning(client, monkeypatch):  # noqa: F811
    v = parse_verdict(raw(claims=[claim("süre on beş gündür", sup=False)]), 2)
    monkeypatch.setattr(api, "judge", lambda *a, **k: v)
    body = client.post("/ask", json={"question": "q", "verify_citations": True}).json()
    assert any("[K1]" in i["message"] and "on beş" in i["message"] for i in body["issues"])
    assert "judge" in body["seconds"]
    assert citation_issues(v)[0][0] == "uyarı"
