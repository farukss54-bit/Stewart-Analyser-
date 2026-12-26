"""
SIG cümlesi "kalan" anyon açığı kademesine bağlıdır; bağdaşmayan pH ve pCO2 uyarı verir; hızlı modda K girilebilir
(Faruk, 2026-12-26).

Sağlıklı erişkinde SIG yayından yayına değişir (1.4: PMID 19942401; 4.0: PMID 23860697; 10.0: PMID 34352585),
bu yüzden sabit SIG > 2 sınırı ölçülmemiş anyonu olmayan hiperkloremik hastayı da işaretliyordu.
"""

import logging
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from core import StewartInput, analyze_stewart

TAM = dict(k=4.0, ca=1.25, mg=0.85, po4=1.0)
APP = str(Path(__file__).resolve().parent.parent / "app.py")


def _analiz(mode="advanced", **d):
    return analyze_stewart(StewartInput(**d), mode)[0]


@pytest.mark.parametrize("girdi, cumle", [
    (dict(ph=7.32, pco2=35, na=140, cl=108, lactate=1.0, albumin_gl=42), "Belirgin ölçülmemiş anyon yok"),
    (dict(ph=7.25, pco2=34, na=140, cl=116, lactate=1.2, albumin_gl=38), "Belirgin ölçülmemiş anyon yok"),
    (dict(ph=7.20, pco2=28, na=140, cl=100, lactate=10.0, albumin_gl=40), "Olası ek ölçülmemiş anyon"),
    (dict(ph=7.10, pco2=20, na=138, cl=100, lactate=2.0, albumin_gl=42), "Belirgin ölçülmemiş anyon"),
])
def test_sig_cumlesi_kademeye_gore(girdi, cumle):
    out = _analiz(**girdi, **TAM)
    assert out.sig > 2
    assert out.sig_interpretation == cumle


def test_hiperkloremide_sig_hicbir_ciktida_yuksek_sayilmaz():
    out = _analiz(ph=7.32, pco2=35, na=140, cl=108, lactate=1.0, albumin_gl=42, **TAM)
    assert "hagma" not in out.disorder_components
    assert not any(i.startswith("SIG") for i in out.interpretations)
    assert "AG normal ama SIG yüksek" not in out.classic_comparison.missed_by_classic


class TestBagdasmayanGazDegerleri:
    UYARI = "pH ve pCO₂ değerlerini kontrol edin"

    @pytest.mark.parametrize("ph, pco2", [(7.90, 60), (6.80, 10)])
    def test_uyarir_ama_analizi_engellemez(self, ph, pco2):
        out = _analiz("quick", ph=ph, pco2=pco2, na=140, cl=102)
        assert sum(self.UYARI in w for w in out.warnings) == 1
        assert "HCO3_OUT_OF_RANGE" in out.flags
        assert out.headline is not None

    @pytest.mark.parametrize("ph, pco2", [(7.40, 40), (7.10, 20), (7.52, 48), (7.18, 75)])
    def test_olagan_hastada_uyarmaz(self, ph, pco2):
        out = _analiz("quick", ph=ph, pco2=pco2, na=140, cl=102)
        assert not any(self.UYARI in w for w in out.warnings)


def test_streamlit_hizli_modda_potasyum_girilebilir():
    logging.disable(logging.CRITICAL)
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    assert any(c.key == "quick_k_var" for c in at.checkbox)
    at.checkbox(key="quick_k_var").check().run()
    assert not at.exception
    assert any(n.key == "quick_k" for n in at.number_input)
