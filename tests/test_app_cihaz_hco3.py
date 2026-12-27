"""Cihaz değerini doğrulama kutusu, hesaplanan HCO₃ ya da BE giriş aralığının dışındayken de açılır."""
import logging
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")


@pytest.mark.parametrize("ph, pco2, kutu", [
    (6.90, 15.0, "quick_hco3_verify"),   # hesaplanan HCO₃ 5'in altında
    (7.70, 60.0, "quick_hco3_verify"),   # 50'nin üstünde
    (7.70, 60.0, "quick_be_verify"),     # hesaplanan BE aralığın üstünde
])
def test_dogrulama_kutusu_cokmez(ph, pco2, kutu):
    logging.disable(logging.CRITICAL)
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    at.number_input(key="quick_ph").set_value(ph)
    at.number_input(key="quick_pco2").set_value(pco2)
    at.run()
    at.checkbox(key="quick_verify_mode").check().run()
    at.checkbox(key=kutu).check().run()
    assert not at.exception
    # Kutu boş gelir: sınır değeri cihaz değeriymiş gibi analize girmez
    assert at.number_input(key=kutu.replace("verify", "manual")).value is None
