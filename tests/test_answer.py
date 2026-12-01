from app.answer import build_sources, format_context, is_refusal, load_prompt, parse_citations


def h(src, madde, text):
    return {"source": src, "madde": madde, "text": text}


def test_build_sources_merges_chunks_of_same_article_and_stops_at_k():
    hits = [h("4734", "MADDE 21", "a"), h("4734", "MADDE 22", "b"), h("4734", "MADDE 21", "c"),
            h("657", "MADDE 7", "d"), h("657", "MADDE 8", "e")]
    s = build_sources(hits, k=3)
    assert [(x.n, x.madde) for x in s] == [(1, "MADDE 21"), (2, "MADDE 22"), (3, "MADDE 7")]
    assert s[0].text == "a\nc"


def test_build_sources_merges_late_chunk_of_included_article():
    hits = [h("x", "M1", "a"), h("x", "M2", "b"), h("x", "M3", "c"), h("x", "M1", "z")]
    s = build_sources(hits, k=2)
    assert len(s) == 2 and s[0].text == "a\nz"


def test_format_context_numbers_sources():
    ctx = format_context(build_sources([h("4982", "MADDE 11", "on beş iş günü")]))
    assert ctx.startswith("[1] 4982 MADDE 11\non beş iş günü")


def test_parse_citations_handles_lists_and_duplicates():
    assert parse_citations("A [2]. B [1, 3]. C [2][4].") == [2, 1, 3, 4]
    assert parse_citations("atıf yok") == []


def test_is_refusal():
    assert is_refusal("Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.")
    assert not is_refusal("15 iş günü içinde cevaplanır [1].")


def test_prompt_v1_has_placeholders():
    p = load_prompt("v1")
    assert "{context}" in p["user"] and "{question}" in p["user"]
    assert p["user"].format(context="C", question="Q")
