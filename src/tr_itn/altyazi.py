"""SRT/VTT altyazı filtresi.

Zaman damgalarına, sıra numaralarına ve üstveri bloklarına dokunmaz;
yalnızca tanınan bölümlerin zaman satırından sonraki konuşma satırlarını
dönüştürür. Böylece ASR çıktısından üretilmiş bir altyazı dosyası tek
komutla okunur biçime gelir.
"""

from __future__ import annotations

import re

from .motor import cevir
from .stil import Stil

_SRT_ZAMAN = re.compile(
    r"^[0-9]{2}:(?:[0-5][0-9]):(?:[0-5][0-9]),[0-9]{3}[ \t]+-->[ \t]+"
    r"[0-9]{2}:(?:[0-5][0-9]):(?:[0-5][0-9]),[0-9]{3}[ \t]*$"
)
_VTT_ZAMAN_DAMGASI = r"(?:[0-9]{2,}:)?(?:[0-5][0-9]):(?:[0-5][0-9])\.[0-9]{3}"
_VTT_ZAMAN = re.compile(
    rf"^{_VTT_ZAMAN_DAMGASI}[ \t]+-->[ \t]+{_VTT_ZAMAN_DAMGASI}(?:[ \t].*)?$"
)
_VTT_BASLIK = re.compile(r"^WEBVTT(?:[ \t]|$)")
_VTT_USTVERI = re.compile(r"^(?:NOTE(?:[ \t]|$)|(?:STYLE|REGION)[ \t]*$)")
_SIRA_NO = re.compile(r"^[0-9]+$")
_SATIR_SONU = re.compile(r"\r\n|\r|\n")
_BOM = "\ufeff"
_SRT_ISARET = re.compile(
    r"</(?:b|i|u|s|font)>"
    r"|<(?:b|i|u|s)>"
    r"|<font[ \t]+color=(?:\"[^\"<>]*\"|'[^'<>]*'|[^\s<>\"']+)[ \t]*>",
    re.ASCII | re.IGNORECASE,
)
_VTT_ISARET = re.compile(
    r"</(?:b|i|u|c|v|lang|ruby|rt)>"
    r"|<(?:b|i|u|c|ruby|rt)(?:\.[^ \t\n\r\f\v<>.&]+)*>"
    r"|<(?:v|lang)(?:\.[^ \t\n\r\f\v<>.&]+)*[ \t]+[^ \t<>][^<>]*>"
    rf"|<{_VTT_ZAMAN_DAMGASI}>"
)
_KARAKTER_BASVURU = re.compile(r"&(?:#[0-9]+|#[xX][0-9a-fA-F]+|[A-Za-z][A-Za-z0-9]*);")


def _parcala(metin: str) -> list[str]:
    """Yalnızca CRLF, LF ve CR sınırlarından satır dilimleri üretir."""
    parcalar: list[str] = []
    bas = 0
    for eslesme in _SATIR_SONU.finditer(metin):
        parcalar.append(metin[bas : eslesme.end()])
        bas = eslesme.end()
    if bas < len(metin):
        parcalar.append(metin[bas:])
    return parcalar


def _bloklar(satirlar: list[str], bicim: str) -> list[tuple[list[str], str]]:
    """Boş satırlardan bloklara ayırır.

    WebVTT'de yalnızca tamamen boş satır bölümü bitirir; boşluk/sekme içeren
    satır konuşma gövdesinin parçasıdır. SRT'de boşluklu satır da sınırdır.
    """
    bloklar: list[tuple[list[str], str]] = []
    mevcut: list[str] = []
    for satir in satirlar:
        govde = satir.rstrip("\r\n")
        sinir = not govde if bicim == "vtt" else not govde.strip(" \t")
        if sinir:
            bloklar.append((mevcut, satir))
            mevcut = []
        else:
            mevcut.append(satir)
    if mevcut:
        bloklar.append((mevcut, ""))
    return bloklar


def _zaman_indeksi(govdeler: list[str], bicim: str) -> int | None:
    """Bölüm girişinin zaman satırı konumu; ilk iki satır dışına bakmaz."""
    if bicim == "srt":
        if _SRT_ZAMAN.match(govdeler[0]):
            return 0
        if len(govdeler) > 1 and _SIRA_NO.match(govdeler[0].strip()):
            return 1 if _SRT_ZAMAN.match(govdeler[1]) else None
        return None
    if _VTT_ZAMAN.match(govdeler[0]):
        return 0
    # WebVTT kimliği `-->` içeremez; böyle bir satır kimlik sayılmaz.
    if len(govdeler) > 1 and "-->" not in govdeler[0] and _VTT_ZAMAN.match(govdeler[1]):
        return 1
    return None


def _isaret_parcalari(govde: str, bicim: str) -> list[tuple[bool, str]] | None:
    """Satırı (işaret mi, dilim) çiftlerine ayırır; tanınmayan açılı ayraçta None."""
    desen = _VTT_ISARET if bicim == "vtt" else _SRT_ISARET
    parcalar: list[tuple[bool, str]] = []
    bas = 0
    i = 0
    while i < len(govde):
        if govde[i] == "<":
            eslesme = desen.match(govde, i)
            if eslesme is None:
                return None
        elif govde[i] == "&":
            eslesme = _KARAKTER_BASVURU.match(govde, i)
            if eslesme is None:
                i += 1
                continue
        else:
            i += 1
            continue
        parcalar.append((False, govde[bas:i]))
        parcalar.append((True, eslesme.group()))
        i = bas = eslesme.end()
    parcalar.append((False, govde[bas:]))
    return [parca for parca in parcalar if parca[1]]


def _konusma_cevir(govde: str, bicim: str, stil: Stil | None) -> str:
    """Korunan işaretlerin arasındaki düz metni ayrı ayrı çevirir."""
    parcalar = _isaret_parcalari(govde, bicim)
    if parcalar is None:
        return govde
    return "".join(parca if isaret else cevir(parca, stil) for isaret, parca in parcalar)


def _blok_cevir(blok: list[str], ayirici: str, bicim: str, stil: Stil | None) -> str:
    if not blok:
        return ayirici
    govdeler = [satir.rstrip("\r\n") for satir in blok]
    if bicim == "vtt" and _VTT_USTVERI.match(govdeler[0]):
        return "".join(blok) + ayirici
    indis = _zaman_indeksi(govdeler, bicim)
    if indis is None:
        return "".join(blok) + ayirici
    cikti = blok[: indis + 1]
    for satir, govde in zip(blok[indis + 1 :], govdeler[indis + 1 :], strict=True):
        cikti.append(_konusma_cevir(govde, bicim, stil) + satir[len(govde) :])
    return "".join(cikti) + ayirici


def _bicimle_cevir(metin: str, bicim: str, stil: Stil | None) -> str:
    bom = _BOM if metin.startswith(_BOM) else ""
    satirlar = _parcala(metin[len(bom) :])
    baslik = (
        bicim == "vtt"
        and bool(satirlar)
        and _VTT_BASLIK.match(satirlar[0].rstrip("\r\n")) is not None
    )
    cikti: list[str] = []
    for blok, ayirici in _bloklar(satirlar, bicim):
        # Başlık varsa ilk blok bütünüyle üstveridir.
        if baslik and blok:
            baslik = False
            cikti.append("".join(blok) + ayirici)
        else:
            cikti.append(_blok_cevir(blok, ayirici, bicim, stil))
    return bom + "".join(cikti)


def _bicim_sec(metin: str) -> str:
    kalan = metin[len(_BOM) :] if metin.startswith(_BOM) else metin
    ilk = _SATIR_SONU.split(kalan, maxsplit=1)[0]
    return "vtt" if _VTT_BASLIK.match(ilk) else "srt"


def zaman_damgali_cevir(metin: str, stil: Stil | None = None) -> str:
    """Biçimi başlıktan seçerek altyazıyı blok blok çevirir; yapıyı korur."""
    return _bicimle_cevir(metin, _bicim_sec(metin), stil)


def srt_cevir(metin: str, stil: Stil | None = None) -> str:
    """SRT dosyası için kısayol."""
    return _bicimle_cevir(metin, "srt", stil)


def vtt_cevir(metin: str, stil: Stil | None = None) -> str:
    """WebVTT dosyası için kısayol."""
    return _bicimle_cevir(metin, "vtt", stil)
