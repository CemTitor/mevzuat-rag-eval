from app.answer import Source
from app.citations import check, madde_mentions, numbers_in


def src(*maddeler):
    return [Source(i, "4982", m, "") for i, m in enumerate(maddeler, 1)]


CTX = src("MADDE 13", "MADDE 12", "MADDE 30", "MADDE 7", "MADDE 11")


def test_c01_article_numbers_used_as_citations_are_invalid():
    # Gerçek c01 çıktısı: model madde numaralarını bağlam numarası sandı.
    ans = ("Kurum ve kuruluşlar, başvurularına onbeş iş günü içinde cevap vermelidiler [2, 4, 11]. "
           "Başvuru sahibi karar reddini tebliğ aldan itibaren onbeş gün içinde Kurula itiraz edebilir [13].")
    r = check(ans, CTX, refused=False)
    assert r.invalid == [11, 13] and not r.ok


def test_mention_without_matching_citation_is_flagged():
    # Cem'in çalıştırması: "Madde 11 ve Madde 12'ye göre", ama sadece M11'e ([5]) atıf var, M12 ([2]) yok.
    ans = "Madde 11 ve Madde 12’ye göre onbeş iş günü içinde cevaplanır. Süre otuz güne uzayabilir [5]."
    r = check(ans, CTX, refused=False)
    assert r.ok  # kesin hata yok
    assert r.mismatch == ["Cevap Madde 12'den söz ediyor ama [2] atfı yok"]


def test_correct_answer_has_no_issues():
    ans = "Başvurular onbeş iş günü içinde cevaplanır (Madde 11) [5]. İtiraz süresi on beş gündür [1]."
    r = check(ans, CTX, refused=False)
    assert r.ok and r.issues() == []


def test_list_answer_with_heading_mention_is_not_flagged():
    # k02 yanlış alarmı: başlık cümlesi maddeyi anıyor, atıflar alttaki bentlerde.
    ans = "Haller Madde 13'te sayılmıştır:\n\na) Birinci hal. [1]\nb) İkinci hal. [1]"
    assert check(ans, CTX, refused=False).mismatch == []


def test_foreign_article_mention():
    r = check("Madde 40 uyarınca ceza verilir [1].", CTX, refused=False)
    assert r.foreign == [40] and r.ok


def test_no_citation_is_error_but_refusal_is_fine():
    assert not check("Onbeş iş günüdür.", CTX, refused=False).ok
    assert check("Sağlanan mevzuat metinlerinde bu sorunun cevabı bulunamadı.", CTX, refused=True).ok


def test_madde_mention_forms():
    assert madde_mentions("Madde 21 b) bendi, md. 7, 12. madde ve 13 üncü maddeye") == [21, 7, 12, 13]


def test_bent_letter_citations_are_parsed():
    # c04: model "[1a]", "[1b]" yazdı; eskiden hiç atıf yok sanılıyordu.
    assert numbers_in("a) Tek kişi [1a]. b) Özel hak [1b]. c) Ek [2, 3c].") == [1, 2, 3]
    assert check("Hal a [1a].", CTX, refused=False).ok


def test_k_prefixed_citations_from_prompt_v2():
    assert numbers_in("Süre on beş gündür [K5]. İtiraz [K1, K2]. [k3]") == [5, 1, 2, 3]
    assert check("Madde 11 uyarınca on beş gün [K5].", CTX, refused=False).issues() == []
    assert check("On beş gün [K11].", CTX, refused=False).invalid == [11]
