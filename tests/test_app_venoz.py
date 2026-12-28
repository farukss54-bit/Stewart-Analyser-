"""
Streamlit venöz mod: örnek türü seçimi, göstergeler, kompanzasyon ve indirilen CSV.

Plan: docs/superpowers/plans/2026-12-27-venoz-mod.md, Görev 6.
Venöz aralıklar constants.SAMPLE_RANGES["venous"]'tan gelir; arteriyel davranış değişmez.
"""

import csv
import io
import logging
from pathlib import Path
from unittest import mock

import pytest
import streamlit.testing.v1.app_test as app_test_mod
from streamlit.runtime.memory_media_file_storage import MemoryMediaFileStorage
from streamlit.testing.v1 import AppTest

from constants import SAMPLE_CASES, SAMPLE_RANGES, UI_TEXTS
from ui_components import get_value_indicator
from visualization import create_ph_gauge

APP = str(Path(__file__).resolve().parent.parent / "app.py")

VENOZ_TANIM = (
    "Aşağıdaki normal değerler arteriyel kan içindir. Periferik venöz: "
    "pH 7.30–7.43, pCO₂ 38–58 mmHg, HCO₃ 22–30 mEq/L, BE −2 ile +4.5 mEq/L."
)


def _uygulama(mod: str = "Hızlı (Klinik)", tur=None) -> AppTest:
    """Uygulamayı açar; önce mod, sonra örnek türü seçilir."""
    logging.disable(logging.CRITICAL)
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    if mod != "Hızlı (Klinik)":
        at.sidebar.radio[0].set_value(mod)
        at.run()
    if tur is not None:
        at.radio(key="sample_type").set_value(tur)
        at.run()
    return at


def _hizli_degerler(at: AppTest, ph=7.36, pco2=48.0, na=140.0, cl=104.0) -> AppTest:
    at.number_input(key="quick_ph").set_value(ph)
    at.number_input(key="quick_pco2").set_value(pco2)
    at.number_input(key="quick_na").set_value(na)
    at.number_input(key="quick_cl").set_value(cl)
    at.run()
    return at


def _analiz_et(at: AppTest) -> AppTest:
    next(b for b in at.button if "Analiz" in b.label).click()
    at.run()
    assert not at.exception
    return at


def _metin(at: AppTest) -> str:
    parcalar = []
    for grup in (at.markdown, at.info, at.warning, at.error, at.success, at.caption):
        parcalar.extend(str(e.value) for e in grup)
    return "\n".join(parcalar)


# --- Plan 1. adım: seçim, not, hazır vaka ---

@pytest.mark.parametrize("mod,parca", [
    ("Hızlı (Klinik)", "Analiz Et"),
    ("Gelişmiş", "Gelişmiş Analiz"),
])
def test_secim_yokken_analiz_dugmesi_kapali_ve_uyari_gorunur(mod, parca):
    at = _uygulama(mod)
    dugme = next(b for b in at.button if parca in b.label)
    assert dugme.disabled
    metin = _metin(at)
    assert "Kan örneğinin türünü seçin." in metin
    # Tür seçilmeden hiçbir örnek türü bildirimi gösterilmez
    assert UI_TEXTS["arterial_notice"] not in metin
    assert UI_TEXTS["venous_notice"] not in metin


def test_venoz_saglikli_gaz_normal_baslik_ve_venoz_notu():
    at = _analiz_et(_hizli_degerler(_uygulama(tur="Venöz")))
    metin = _metin(at)
    assert "Normal asit-baz dengesi" in metin
    assert sum(UI_TEXTS["venous_notice"] in str(i.value) for i in at.info) == 2
    assert UI_TEXTS["arterial_notice"] not in metin


def test_venoz_seciliyken_hazir_vaka_sekimi_arteriyel_yapar():
    at = _uygulama(tur="Venöz")
    assert at.radio(key="sample_type").value == "Venöz"
    at.sidebar.selectbox[0].set_value(next(iter(SAMPLE_CASES)))
    at.run()
    at.sidebar.button[0].click()
    at.run()
    assert not at.exception
    assert at.radio(key="sample_type").value == "Arteriyel"


def test_toplu_modda_tur_secici_yok_batch_notu_var():
    at = _uygulama()
    at.sidebar.checkbox[0].check()
    at.run()
    assert not at.exception
    assert "Kan örneği" not in [r.label for r in at.radio]
    assert UI_TEXTS["batch_sample_type_notice"] in _metin(at)


# --- Ek koşullar ---

def test_yorulan_dka_venozde_arteriyel_gaz_uyarir_kompanzasyon_uyarisi_yok():
    at = _uygulama(tur="Venöz")
    at.number_input(key="quick_ph").set_value(7.05)
    at.number_input(key="quick_pco2").set_value(55.0)
    at.number_input(key="quick_na").set_value(136.0)
    at.number_input(key="quick_cl").set_value(98.0)
    at.checkbox(key="quick_lac_var").check()
    at.run()
    at.number_input(key="quick_lac").set_value(2.0)
    at.run()
    at = _analiz_et(at)
    metin = _metin(at)
    assert "Venöz pCO₂ bu asidoz için yüksek olabilir (55 mmHg)." in metin
    assert "arteriyel gaz alınmalı" in metin
    assert "Venöz kanda kompanzasyon yorumlanmaz" in metin
    assert not any("kompanzasyon yorumlanmaz" in str(w.value) for w in at.warning)
    assert "Met. Asidoz" in metin


def _pco2_analizi(tur: str, pco2: float) -> AppTest:
    return _analiz_et(_hizli_degerler(_uygulama(tur=tur), pco2=pco2))


def test_venoz_pco2_etiketleri_ve_ekranda_resp_gecmez():
    metin65 = _metin(_pco2_analizi("Venöz", 65.0))
    assert "🟠 ⬆ Yüksek" in metin65
    assert "Hafif Yüksek" not in metin65
    assert "Resp." not in metin65

    metin59 = _metin(_pco2_analizi("Venöz", 59.0))
    assert "🟡 ⬆ Hafif Yüksek" in metin59
    assert "Resp." not in metin59

    metin_arteriyel = _metin(_pco2_analizi("Arteriyel", 65.0))
    assert "Orta Resp. Asidoz" in metin_arteriyel


def test_venozde_isaret_uyarisi_cikmaz():
    at = _uygulama(tur="Venöz")
    at.number_input(key="quick_ph").set_value(7.32)
    at.run()
    at.checkbox(key="quick_verify_mode").check()
    at.run()
    at.checkbox(key="quick_be_verify").check()
    at.run()
    at.number_input(key="quick_be_manual").set_value(3.0)
    at.run()
    assert not at.exception
    assert "İşaret hatası olabilir" not in _metin(at)
    assert not any("gösteriyor ama BE" in str(w.value) for w in at.warning)


def test_gelismis_modda_venoz_analiz_ve_ph_gostergesi_yesil_bandi():
    at = _uygulama(mod="Gelişmiş", tur="Venöz")
    at.number_input(key="adv_ph").set_value(7.36)
    at.number_input(key="adv_pco2").set_value(48.0)
    at.number_input(key="adv_na").set_value(140.0)
    at.number_input(key="adv_cl").set_value(104.0)
    at.run()
    at = _analiz_et(at)

    venoz = create_ph_gauge(7.36, "venous")
    yesil = next(s for s in venoz.data[0].gauge.steps if s.color == "#C8E6C9")
    assert tuple(yesil.range) == tuple(SAMPLE_RANGES["venous"].ph) == (7.30, 7.43)

    arteriyel = create_ph_gauge(7.40, "arterial")
    yesil_art = next(s for s in arteriyel.data[0].gauge.steps if s.color == "#C8E6C9")
    assert tuple(yesil_art.range) == (7.35, 7.45)


class _YakalayanDepo(MemoryMediaFileStorage):
    """AppTest'in geçici medya deposunu yakalar (indirilen CSV'nin baytları için)."""
    son = None

    def __init__(self, media_endpoint):
        super().__init__(media_endpoint)
        _YakalayanDepo.son = self


def test_indirilen_csvnin_son_sutunu_venous():
    _YakalayanDepo.son = None
    with mock.patch.object(app_test_mod, "MemoryMediaFileStorage", _YakalayanDepo):
        at = _analiz_et(_hizli_degerler(_uygulama(tur="Venöz")))
        url = at.get("download_button")[0].proto.url
        dosya = url.rsplit("/", 1)[-1]
        icerik = _YakalayanDepo.son.get_file(dosya).content.decode("utf-8")
    satirlar = list(csv.reader(io.StringIO(icerik)))
    assert satirlar[0][-1] == "sample_type"
    assert satirlar[1][-1] == "venous"


# --- Gösterge ve tanım satırı ---

@pytest.mark.parametrize("param,deger", [
    ("ph", 7.30), ("ph", 7.43),
    ("pco2", 38), ("pco2", 58),
    ("hco3", 22), ("hco3", 30),
    ("be", -2), ("be", 4.5),
])
def test_venoz_normal_sinirlari_dahil(param, deger):
    assert get_value_indicator(deger, param, "venous")["text"] == "Normal"


@pytest.mark.parametrize("param,deger", [
    ("ph", 7.29), ("ph", 7.44),
    ("pco2", 37), ("pco2", 59),
    ("hco3", 21.9), ("hco3", 30.1),
    ("be", -2.1), ("be", 4.6),
])
def test_venoz_aralik_disi_normal_gorunmez(param, deger):
    assert get_value_indicator(deger, param, "venous")["text"] != "Normal"


def test_venoz_ph_44_hafif_alkalemi():
    assert get_value_indicator(7.44, "ph", "venous")["text"] == "Hafif Alkalemi"


@pytest.mark.parametrize("deger,metin", [
    (121, "KRİTİK YÜKSEK"), (120, "Çok Yüksek"), (81, "Çok Yüksek"),
    (80, "Yüksek"), (61, "Yüksek"), (60, "Hafif Yüksek"), (59, "Hafif Yüksek"),
    (58, "Normal"), (38, "Normal"), (37.9, "Hafif Düşük"), (25, "Hafif Düşük"),
    (24.9, "Düşük"), (20, "Düşük"), (19.9, "Çok Düşük"), (15, "Çok Düşük"),
    (14.9, "KRİTİK DÜŞÜK"),
])
def test_venoz_pco2_kademeleri(deger, metin):
    assert get_value_indicator(deger, "pco2", "venous")["text"] == metin


@pytest.mark.parametrize("param,deger,metin", [
    ("ph", 7.34, "Hafif Asidemi"), ("ph", 7.35, "Normal"),
    ("ph", 7.45, "Normal"), ("ph", 7.46, "Hafif Alkalemi"),
    ("pco2", 34, "Hafif Resp. Alkaloz"), ("pco2", 35, "Normal"),
    ("pco2", 45, "Normal"), ("pco2", 46, "Hafif Resp. Asidoz"),
    ("pco2", 65, "Orta Resp. Asidoz"),
    ("hco3", 21.9, "Hafif Düşük"), ("hco3", 22, "Normal"),
    ("hco3", 28, "Normal"), ("hco3", 28.1, "Hafif Yüksek"),
    ("be", -2.1, "Hafif Met. Asidoz"), ("be", -2, "Normal"),
    ("be", 2, "Normal"), ("be", 2.1, "Hafif Met. Alkaloz"),
])
def test_arteriyel_etiketler_aynen(param, deger, metin):
    assert get_value_indicator(deger, param)["text"] == metin


def test_venoz_be_met_etiketini_korur():
    assert get_value_indicator(-13.6, "be", "venous")["text"] == "Orta Met. Asidoz"
    assert get_value_indicator(4.6, "be", "venous")["text"] == "Hafif Met. Alkaloz"


def test_venoz_tanim_satiri_yalniz_venozde():
    venoz = _analiz_et(_hizli_degerler(_uygulama(tur="Venöz")))
    assert any(VENOZ_TANIM in str(m.value) for m in venoz.markdown)
    arteriyel = _analiz_et(_hizli_degerler(_uygulama(tur="Arteriyel")))
    assert not any(VENOZ_TANIM in str(m.value) for m in arteriyel.markdown)


@pytest.mark.parametrize("tur,degerler,var,yok", [
    ("Arteriyel", (7.34, 46.0, 140.0, 103.0), "Hafif Yüksek", "Resp. Asidoz"),
    ("Venöz", (7.34, 43.0, 139.0, 106.0), "Hafif Düşük", "Met. Asidoz"),
])
def test_sinirda_baslikta_deger_kutusu_tani_adi_yazmaz(tur, degerler, var, yok):
    at = _hizli_degerler(_uygulama(tur=tur), *degerler)
    at.checkbox(key="quick_lac_var").check()
    at.run()
    at.number_input(key="quick_lac").set_value(1.2)
    metin = _metin(_analiz_et(at))
    assert "sınırda" in metin and var in metin and yok not in metin
