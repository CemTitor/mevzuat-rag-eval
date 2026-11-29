from app.text import chunk_by_madde, tokenize, tr_lower

SAMPLE = """KAMU İHALE KANUNU
Kanun Numarası : 4734
BİRİNCİ KISIM
MADDE 1 – Bu Kanunun amacı; kamu hukukuna tabi olan kuruluşların yapacakları ihalelerde
uygulanacak esas ve usulleri belirlemektir.
MADDE 2 – Bu Kanun kapsamındaki idareler şunlardır:
a) Genel bütçe kapsamındaki kamu idareleri.
EK MADDE 1 – Ek hüküm metni.
Geçici Madde 3 – Geçici hüküm metni.
"""


def test_tr_lower():
    assert tr_lower("İHALE ISPARTA") == "ihale ısparta"


def test_tokenize():
    assert tokenize("Kamu İhale Kanunu, MADDE 21/b") == ["kamu", "ihale", "kanunu", "madde", "21", "b"]


def test_chunk_by_madde_labels():
    chunks = chunk_by_madde(SAMPLE, source="4734")
    labels = [c.madde for c in chunks]
    assert labels == ["GİRİŞ", "MADDE 1", "MADDE 2", "EK MADDE 1", "GEÇİCİ MADDE 3"]
    assert "esas ve usulleri" in chunks[1].text


def test_ids_are_deterministic():
    a = chunk_by_madde(SAMPLE, source="4734")
    b = chunk_by_madde(SAMPLE, source="4734")
    assert [c.id for c in a] == [c.id for c in b]


def test_repeated_labels_get_unique_ids():
    # Değiştirici kanunun geçici maddeleri numaralandırmayı yeniden başlatır.
    text = "GEÇİCİ MADDE 1 – Asıl hüküm.\nMADDE 2 – Ara.\nGEÇİCİ MADDE 1 – Değiştirici kanunun hükmü.\n"
    chunks = chunk_by_madde(text, source="4734")
    ids = [c.id for c in chunks]
    assert len(ids) == len(set(ids))
    assert [c.occurrence for c in chunks if c.madde == "GEÇİCİ MADDE 1"] == [0, 1]


def test_long_madde_is_split_with_overlap():
    long = "MADDE 5 – " + ("Uzun bir cümle burada. " * 200)
    chunks = chunk_by_madde(long, source="x", max_chars=500, overlap=100)
    assert len(chunks) > 1
    assert all(c.madde == "MADDE 5" for c in chunks)
    assert [c.part for c in chunks] == list(range(len(chunks)))


FOOTNOTED = """MADDE 102 – Memurlara yıllık izin verilir.
162 2/7/2018 tarihli ve 703 sayılı Kanun Hükmünde Kararnamenin 182 nci maddesiyle bu maddenin
birinci fıkrasında yer alan “Bakanlar Kurulunca” ibaresi “Cumhurbaşkanınca” şeklinde değiştirilmiştir.
Hizmeti on yıldan fazla olanlar için 30 gündür.
163 25/4/2013 tarihli ve 6470 sayılı Kanunun 1 inci maddesiyle bu fıkraya cümle eklenmiştir.
MADDE 103 – Diğer hüküm.
"""


def test_strip_footnotes_removes_blocks_keeps_law_text():
    from app.text import strip_footnotes
    out, n = strip_footnotes(FOOTNOTED)
    assert n == 2
    assert "Cumhurbaşkanınca" not in out and "6470" not in out
    assert "30 gündür" in out and "MADDE 103" in out


def test_strip_footnotes_leaves_unterminated_block():
    from app.text import strip_footnotes
    text = "5 1/1/2020 tarihli ve 1 sayılı Kanun ile\n" + "devam eden madde metni\n" * 10
    out, n = strip_footnotes(text)
    assert n == 0 and out == text


def test_chunk_strip_notes_flag():
    dirty = chunk_by_madde(FOOTNOTED, source="657")
    clean_ = chunk_by_madde(FOOTNOTED, source="657", strip_notes=True)
    assert "703 sayılı" in dirty[0].text and "703 sayılı" not in clean_[0].text
    assert [c.id for c in dirty] == [c.id for c in clean_]  # aynı madde, aynı id
