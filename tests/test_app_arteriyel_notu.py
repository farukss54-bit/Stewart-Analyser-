"""
Arteriyel kan notu: "Arteriyel" seçildiğinde görünen not.

Venöz pCO₂ arteriyelden yüksektir ve fark kişiden kişiye çok değişir (Kelly 2010, PMID 21143397);
sağlıklı aralıktaki venöz bir değer "respiratuvar asidoz" diye yorumlanabilir. Not hem girişte hem
sonuçta görünür (karar: Faruk, 2026-12-26). Örnek türü uygulamada seçilir (karar K7); venözde
venous_notice görünür.
"""

import logging
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from constants import UI_TEXTS

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def _not_sayisi(at: AppTest) -> int:
    return sum(UI_TEXTS["arterial_notice"] in str(i.value) for i in at.info)


def test_not_metni_arteriyel_venoz_ve_kompanzasyonu_soyler():
    metin = UI_TEXTS["arterial_notice"]
    for ifade in ("arteriyel", "Venöz", "pCO₂", "kompanzasyon"):
        assert ifade in metin


@pytest.mark.parametrize("mod", ["Hızlı (Klinik)", "Gelişmiş"])
def test_not_giriste_ve_sonucta_gorunur(mod):
    logging.disable(logging.CRITICAL)
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    at.sidebar.radio[0].set_value(mod)
    at.run()
    at.radio(key="sample_type").set_value("Arteriyel")
    at.run()
    assert _not_sayisi(at) == 1
    at.button[0].click()
    at.run()
    assert not at.exception
    assert _not_sayisi(at) == 2
