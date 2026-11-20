"""Altyazı filtresinin blok sözleşmesini doğrudan sınar."""

from __future__ import annotations

from tr_itn.altyazi import srt_cevir, vtt_cevir, zaman_damgali_cevir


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
