"""
Streamlit hızlı mod: anyon açığı normalken de görünür (Faruk, 2026-12-27) ve yorum notları tek blok
halinde yazılır (Faruk, 2026-12-26).
"""

import logging
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def _hizli_analiz(ph, pco2, na, cl) -> AppTest:
    logging.disable(logging.CRITICAL)
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    for ad, deger in (("ph", ph), ("pco2", pco2), ("na", na), ("cl", cl)):
        at.number_input(key=f"quick_{ad}").set_value(float(deger))
    at.run()
    at.radio(key="sample_type").set_value("Arteriyel")
    at.run()
    next(b for b in at.button if "Analiz" in b.label).click()
    at.run()
    assert not at.exception
    return at


@pytest.mark.parametrize("hasta,gorunur", [
    ((7.10, 20, 136, 100), True),   # anyon açığı 30
    ((7.40, 40, 140, 105), True),   # sağlıklı, anyon açığı 11
    ((7.40, 40, 100, 140), False),  # Na ve Cl yer değiştirmiş: hesap anlamsız
])
def test_anyon_acigi_hizli_modda(hasta, gorunur):
    at = _hizli_analiz(*hasta)
    assert ("AG" in [m.label for m in at.metric]) is gorunur


def test_basligi_tekrar_eden_not_yalniz_etiketle_yazilir():
    metinler = [m.value for m in _hizli_analiz(7.53, 50, 136, 84).markdown]
    assert "**Metabolik alkaloz**" in metinler


def test_yorum_notu_tek_blok():
    metinler = [m.value for m in _hizli_analiz(7.10, 20, 136, 100).markdown]
    assert "**Ölçülmemiş anyon: Ölçülmemiş anyon belirgin artmış.**" in metinler
    assert any(m.startswith("- ") and "metanol" in m for m in metinler)
