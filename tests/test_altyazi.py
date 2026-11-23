"""Altyazı filtresinin blok sözleşmesini doğrudan sınar."""

from __future__ import annotations

from tr_itn.altyazi import srt_cevir, vtt_cevir, zaman_damgali_cevir
from tr_itn.stil import Stil


def test_vtt_blok_yapisi_korunur() -> None:
    metin = (
        "\ufeffWEBVTT\n"
        "00:01.000 --> 00:02.000\n"
        "üç\n"
        "X-TIMESTAMP-MAP=MPEGTS:900000,LOCAL:00:00:00.000\n"
        "\n"
        "NOTE\n"
        "00:01.000 --> 00:02.000\n"
        "üç\n"
        "\n"
        "STYLE\n"
        "00:01.000 --> 00:02.000\n"
        "üç\n"
        "\n"
        "REGION\n"
        "00:01.000 --> 00:02.000\n"
        "üç\n"
        "\n"
        "bölüm üç\n"
        "00:01.000 --> 00:02.000 align:start position:10%\n"
        "üç NOTE beş\n"
        "\n"
        "STYLE üç\n"
        "00:03.000 --> 00:04.000\n"
        "üç\n"
        "\n"
        "bölüm beş\n"
        "00:05.000 --> 00:06.000\n"
        "NOTE üç\n"
        "\n"
        "NOTE\tüç\n"
        "00:07.000 --> 00:08.000\n"
        "üç\n"
        "\n"
        "NOTEBOOK üç\n"
        "00:09.000 --> 00:10.000\n"
        "üç"
    )
    assert vtt_cevir(metin) == (
        "\ufeffWEBVTT\n"
        "00:01.000 --> 00:02.000\n"
        "üç\n"
        "X-TIMESTAMP-MAP=MPEGTS:900000,LOCAL:00:00:00.000\n"
        "\n"
        "NOTE\n"
        "00:01.000 --> 00:02.000\n"
        "üç\n"
        "\n"
        "STYLE\n"
        "00:01.000 --> 00:02.000\n"
        "üç\n"
        "\n"
        "REGION\n"
        "00:01.000 --> 00:02.000\n"
        "üç\n"
        "\n"
        "bölüm üç\n"
        "00:01.000 --> 00:02.000 align:start position:10%\n"
        "3 NOTE 5\n"
        "\n"
        "STYLE üç\n"
        "00:03.000 --> 00:04.000\n"
        "3\n"
        "\n"
        "bölüm beş\n"
        "00:05.000 --> 00:06.000\n"
        "NOTE 3\n"
        "\n"
        "NOTE\tüç\n"
        "00:07.000 --> 00:08.000\n"
        "üç\n"
        "\n"
        "NOTEBOOK üç\n"
        "00:09.000 --> 00:10.000\n"
        "3"
    )


def test_vtt_bosluklu_satir_bloku_bolmez() -> None:
    metin = "WEBVTT\n\n00:01.000 --> 00:02.000\nüç\n \t\nbeş"
    assert vtt_cevir(metin) == "WEBVTT\n\n00:01.000 --> 00:02.000\n3\n \t\n5"
    # Windows satır sonlarında boşluklu satır yine konuşma gövdesidir.
    assert vtt_cevir(metin.replace("\n", "\r\n")) == (
        "WEBVTT\r\n\r\n00:01.000 --> 00:02.000\r\n3\r\n \t\r\n5"
    )
    not_blogu = "WEBVTT\n\nNOTE\n \t\n00:01.000 --> 00:02.000\nüç"
    assert vtt_cevir(not_blogu) == not_blogu


def test_vtt_basliksiz_parca_blok_sozlesmesi() -> None:
    metin = (
        "üç --> beş\n"
        "00:01.000 --> 00:02.000\n"
        "altı\n"
        "\n"
        "bölüm üç\n"
        "00:03.000 --> 00:04.000\n"
        "altı"
    )
    assert vtt_cevir(metin) == (
        "üç --> beş\n"
        "00:01.000 --> 00:02.000\n"
        "altı\n"
        "\n"
        "bölüm üç\n"
        "00:03.000 --> 00:04.000\n"
        "6"
    )


def test_srt_taninmayan_blok_korunur() -> None:
    metin = (
        "1\n00:00:01,000 --> 00:00:02,000\nüç\n"
        "\n"
        "2\nüç --> beş\naltı\n"
        "\n"
        "3\nüç\n00:00:05,000 --> 00:00:06,000\naltı"
    )
    assert srt_cevir(metin) == (
        "1\n00:00:01,000 --> 00:00:02,000\n3\n"
        "\n"
        "2\nüç --> beş\naltı\n"
        "\n"
        "3\nüç\n00:00:05,000 --> 00:00:06,000\naltı"
    )


def test_srt_karma_satir_sonlari_korunur() -> None:
    metin = (
        "1\r\n00:00:01,000 --> 00:00:02,000\r\nüç\r\n"
        "\r\n"
        "2\n00:00:03,000 --> 00:00:04,000\nbeş\n"
        " \t\n"
        "3\r00:00:05,000 --> 00:00:06,000\rüç virgül beş"
    )
    assert srt_cevir(metin) == (
        "1\r\n00:00:01,000 --> 00:00:02,000\r\n3\r\n"
        "\r\n"
        "2\n00:00:03,000 --> 00:00:04,000\n5\n"
        " \t\n"
        "3\r00:00:05,000 --> 00:00:06,000\r3,5"
    )


def test_srt_gecersiz_zaman_satiri_korunur() -> None:
    metin = (
        "1\n00:00:01,000 --> 00:00:02,0000\nüç\n"
        "\n"
        "2\n٠٠:00:03,000 --> 00:00:04,000\nbeş\n"
        "\n"
        "3\n00:00:05,000 --> 00:00:06,000x\naltı\n"
        "\n"
        "4\n00:60:05,000 --> 00:00:06,000\nyedi\n"
        "\n"
        "5\n00:00:07,000 --> 00:60:08,000\nsekiz\n"
        "\n"
        "6\n00:00:60,000 --> 00:01:02,000\ndokuz\n"
        "\n"
        "7\n00:01:03,000 --> 00:01:60,000\non"
    )
    assert srt_cevir(metin) == metin


def test_vtt_gecersiz_zaman_satiri_korunur() -> None:
    metin = (
        "WEBVTT\n"
        "\n"
        "00:01.000 --> 00:02.0000\nüç\n"
        "\n"
        "00:٠١.000 --> 00:02.000\nbeş\n"
        "\n"
        "00:03.000 -->00:04.000\naltı\n"
        "\n"
        "00:60.000 --> 00:02.000\nyedi\n"
        "\n"
        "00:01.000 --> 00:60.000\nsekiz\n"
        "\n"
        "00:60:00.000 --> 00:00:02.000\ndokuz\n"
        "\n"
        "00:00:01.000 --> 00:00:60.000\non"
    )
    assert vtt_cevir(metin) == metin


def test_vtt_uzun_saatli_bolum_cevrilir() -> None:
    metin = (
        "WEBVTT\n"
        "\n"
        "bölüm üç\n"
        "100:00:01.000 --> 100:00:02.000 align:start\n"
        "beş\n"
        "\n"
        "bölüm yedi\n"
        "00:59.000 --> 100:00:02.000 position:10%\n"
        "altı"
    )
    assert vtt_cevir(metin) == (
        "WEBVTT\n"
        "\n"
        "bölüm üç\n"
        "100:00:01.000 --> 100:00:02.000 align:start\n"
        "5\n"
        "\n"
        "bölüm yedi\n"
        "00:59.000 --> 100:00:02.000 position:10%\n"
        "6"
    )


def test_vtt_uzun_saat_dakika_sinirini_gevsetmez() -> None:
    metin = (
        "WEBVTT\n"
        "\n"
        "bölüm üç\n"
        "1:00:01.000 --> 100:00:02.000\n"
        "beş\n"
        "\n"
        "bölüm yedi\n"
        "100:60:01.000 --> 100:00:02.000\n"
        "beş"
    )
    assert vtt_cevir(metin) == metin


def test_srt_sira_numarasiz_bolum_bom_korunur() -> None:
    metin = "\ufeff00:00:01,000 --> 00:00:02,000\nüç\n\n00:00:03,000 --> 00:00:04,000\nbeş"
    assert srt_cevir(metin) == (
        "\ufeff00:00:01,000 --> 00:00:02,000\n3\n\n00:00:03,000 --> 00:00:04,000\n5"
    )


def test_srt_cevir_bicimi_zorlar() -> None:
    metin = "WEBVTT\n\n1\n00:00:01,000 --> 00:00:02,000\nüç"
    assert srt_cevir(metin) == "WEBVTT\n\n1\n00:00:01,000 --> 00:00:02,000\n3"


def test_zaman_damgali_cevir_bicim_secer() -> None:
    srt = "1\n00:00:01,000 --> 00:00:02,000\nüç"
    vtt = "\ufeffWEBVTT\n\n00:01.000 --> 00:02.000\nüç"
    assert zaman_damgali_cevir(srt) == "1\n00:00:01,000 --> 00:00:02,000\n3"
    assert zaman_damgali_cevir(vtt) == "\ufeffWEBVTT\n\n00:01.000 --> 00:02.000\n3"


def test_srt_isaretleme_ve_basvurular_korunur() -> None:
    stil = Stil(ondalik_ayirici=".")
    metin = (
        "1\r\n00:00:01,000 --> 00:00:02,000\r\nyirmi &#32; beş <i>yedi</i>\r\n"
        "\r\n"
        "2\n00:00:03,000 --> 00:00:04,000\n"
        "<font color='red'><B>üç virgül beş</B></font> ve <font color=blue>iki</font>\n"
        "\n"
        "3\n00:00:05,000 --> 00:00:06,000\n"
        "<u><S>dört</S></u> &#x20; altı &amp; yedi"
    )
    assert srt_cevir(metin, stil) == (
        "1\r\n00:00:01,000 --> 00:00:02,000\r\n20 &#32; 5 <i>7</i>\r\n"
        "\r\n"
        "2\n00:00:03,000 --> 00:00:04,000\n"
        "<font color='red'><B>3.5</B></font> ve <font color=blue>2</font>\n"
        "\n"
        "3\n00:00:05,000 --> 00:00:06,000\n"
        "<u><S>4</S></u> &#x20; 6 &amp; 7"
    )


def test_vtt_isaretleme_ve_basvurular_korunur() -> None:
    metin = (
        "WEBVTT\n"
        "\n"
        "00:01.000 --> 00:02.000\n"
        "<v üç ses><c.yedi>beş</c></v> &amp; <00:01.500><lang tr>altı</lang>\n"
        "\n"
        "bölüm üç\n"
        "00:03.000 --> 00:04.000\n"
        "<b><ruby>iki<rt>iki</rt></ruby></b> &#x20; yedi\n"
        "\n"
        "00:05.000 --> 00:06.000\n"
        "<c.yedi\u00a0sekiz>beş</c>"
    )
    assert vtt_cevir(metin) == (
        "WEBVTT\n"
        "\n"
        "00:01.000 --> 00:02.000\n"
        "<v üç ses><c.yedi>5</c></v> &amp; <00:01.500><lang tr>6</lang>\n"
        "\n"
        "bölüm üç\n"
        "00:03.000 --> 00:04.000\n"
        "<b><ruby>2<rt>2</rt></ruby></b> &#x20; 7\n"
        "\n"
        "00:05.000 --> 00:06.000\n"
        "<c.yedi\u00a0sekiz>5</c>"
    )


def test_taninmayan_isaretli_satir_butunuyle_korunur() -> None:
    srt = (
        "1\n00:00:01,000 --> 00:00:02,000\nüç <b>beş</b> <x>altı</x>\n"
        "\n"
        "2\n00:00:03,000 --> 00:00:04,000\nüç <bozuk ve beş\naltı\n"
        "\n"
        "3\n00:00:05,000 --> 00:00:06,000\nüç"
    )
    assert srt_cevir(srt) == (
        "1\n00:00:01,000 --> 00:00:02,000\nüç <b>beş</b> <x>altı</x>\n"
        "\n"
        "2\n00:00:03,000 --> 00:00:04,000\nüç <bozuk ve beş\n6\n"
        "\n"
        "3\n00:00:05,000 --> 00:00:06,000\n3"
    )
    vtt = (
        "WEBVTT\r\n"
        "\r\n"
        "00:01.000 --> 00:02.000\r\n"
        "üç <v>beş</v>\r\n"
        "altı\r\n"
        "\r\n"
        "00:03.000 --> 00:04.000\r\n"
        "üç <lang>beş</lang>\r\n"
        "yedi\r\n"
        "\r\n"
        "00:05.000 --> 00:06.000\r\n"
        "üç <c.yedi&sekiz>beş</c>\r\n"
        "sekiz\r\n"
        "\r\n"
        "00:07.000 --> 00:08.000\r\n"
        "üç <v  >beş</v>\r\n"
        "dokuz\r\n"
        "\r\n"
        "00:09.000 --> 00:10.000\r\n"
        "üç <lang\t\t>beş</lang>\r\n"
        "on\r\n"
        "\r\n"
        "00:11.000 --> 00:12.000\r\n"
        "üç <v açıklama beş\r\n"
        "on bir"
    )
    assert vtt_cevir(vtt) == (
        "WEBVTT\r\n"
        "\r\n"
        "00:01.000 --> 00:02.000\r\n"
        "üç <v>beş</v>\r\n"
        "6\r\n"
        "\r\n"
        "00:03.000 --> 00:04.000\r\n"
        "üç <lang>beş</lang>\r\n"
        "7\r\n"
        "\r\n"
        "00:05.000 --> 00:06.000\r\n"
        "üç <c.yedi&sekiz>beş</c>\r\n"
        "8\r\n"
        "\r\n"
        "00:07.000 --> 00:08.000\r\n"
        "üç <v  >beş</v>\r\n"
        "9\r\n"
        "\r\n"
        "00:09.000 --> 00:10.000\r\n"
        "üç <lang\t\t>beş</lang>\r\n"
        "10\r\n"
        "\r\n"
        "00:11.000 --> 00:12.000\r\n"
        "üç <v açıklama beş\r\n"
        "11"
    )
