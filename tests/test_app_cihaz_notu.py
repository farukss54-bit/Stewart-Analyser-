"""
Na/Cl cihaz notu: kan gazı cihazı ile merkez laboratuvarın Na−Cl farkı ve anyon açığı farklı çıkabilir
(Morimatsu 2003, PMID 12717128). Not giriş ekranında görünür (karar: Faruk, 2026-12-26).
"""

import logging
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from constants import UI_TEXTS

APP = str(Path(__file__).resolve().parent.parent / "app.py")


@pytest.mark.parametrize("mod", ["Hızlı (Klinik)", "Gelişmiş"])
def test_not_giriste_gorunur(mod):
    logging.disable(logging.CRITICAL)
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    at.sidebar.radio[0].set_value(mod)
    at.run()
    assert not at.exception
    assert [c.value for c in at.caption].count(UI_TEXTS["electrolyte_source_notice"]) == 1
