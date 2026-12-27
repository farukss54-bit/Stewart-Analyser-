"""
Streamlit gelişmiş modu: ileri parametreler isteğe bağlıdır (klinik denetim Adım 6).

Eskiden K⁺, laktat, Ca²⁺, Mg²⁺, albümin ve fosfat alanları "normal" varsayılan değerlerle dolu
geliyordu ve boş bırakılamıyordu: kullanıcı bilmediği bir değeri girmese de analiz varsayılan normal
değerle yapılıyor, "girilmedi" uyarıları hiç çıkmıyordu. Artık her biri bir "… var" kutucuğuyla
açılır; varsayılan "girilmedi"dir. Mg²⁺ ve fosfat mg/dL olarak da girilebilir.
"""

import logging
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")
ILERI = ("adv_k_var", "adv_lac_var", "adv_ca_var", "adv_mg_var", "adv_po4_var", "adv_alb_var")


def _gelismis() -> AppTest:
    logging.disable(logging.CRITICAL)
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    at.sidebar.radio[0].set_value("Gelişmiş")
    at.run()
    return at


def test_ileri_parametreler_varsayilan_olarak_girilmedi():
    at = _gelismis()
    for anahtar in ILERI:
        assert at.checkbox(key=anahtar).value is False, anahtar


def test_girilmeyen_parametreler_analizde_uyari_uretir():
    at = _gelismis()
    at.radio(key="sample_type").set_value("Arteriyel")
    at.run()
    at.button[0].click()
    at.run()
    metin = " ".join(str(w.value) for w in at.markdown) + " ".join(str(w.value) for w in at.caption)
    metin += " ".join(str(w.value) for w in at.warning) + " ".join(str(w.value) for w in at.info)
    assert "girilmedi" in metin.lower()


def test_mg_ve_fosfat_mgdl_secilince_mgdl_alanlari_acilir():
    at = _gelismis()
    at.checkbox(key="adv_mg_var").check()
    at.checkbox(key="adv_po4_var").check()
    at.run()
    at.selectbox(key="adv_mineral_unit").set_value("mg/dL")
    at.run()
    assert at.number_input(key="adv_mg_mgdl") is not None
    assert at.number_input(key="adv_po4_mgdl") is not None
