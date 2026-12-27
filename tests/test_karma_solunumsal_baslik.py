"""Solunumsal alkaloza eşlik eden yüksek anyon açıklı asidoz başlıkta da yazar (Faruk'un kararı, 2026-12-27)."""
import pytest

from core import StewartInput, analyze_stewart

KARMA = "Respiratuvar alkaloz ve yüksek anyon açıklı metabolik asidoz birlikte."


def _baslik(**girdi):
    out, _ = analyze_stewart(StewartInput(**girdi), "quick")
    return out.headline


@pytest.mark.parametrize("girdi", [
    # "Panik atak" denmiş, kulağı çınlayan hasta: düzeltilmiş anyon açığı 21.6
    dict(ph=7.45, pco2=21, na=140, cl=104, k=3.6, lactate=2.6, albumin_gl=42),
    dict(ph=7.44, pco2=20, na=140, cl=103, lactate=3.0, albumin_gl=42),
])
def test_iki_bozukluk_da_baslikta(girdi):
    baslik = _baslik(**girdi)
    assert baslik.dominant_mechanism == KARMA
    # "uyumlu olabilir" diyen satır başlıkla çelişirdi
    assert baslik.significant_mechanisms == []


@pytest.mark.parametrize("ph, pco2, na, cl, beklenen", [
    (7.53, 49, 136, 84, "beklenen 52 ± 2"),    # kusma, pCO2 beklenenin biraz altında
    (7.45, 62, 138, 88, "beklenen 53 ± 2"),    # alkaloz + hipoventilasyon
    (7.10, 38, 138, 100, "beklenen 26 ± 2"),   # yorulan ketoasidoz hastası
])
def test_kompanzasyon_uygun_degilse_de_beklenen_pco2_yazar(ph, pco2, na, cl, beklenen):
    out, _ = analyze_stewart(StewartInput(ph=ph, pco2=pco2, na=na, cl=cl), "quick")
    assert beklenen in out.compensation_details


@pytest.mark.parametrize("girdi", [
    # BE normal: asidoz yalnız "olabilir"; not söyler, başlık kesin konuşmaz
    dict(ph=7.60, pco2=23, na=140, cl=102, lactate=0.5, albumin_gl=40),
    # Anyon açığı yüksek değil
    dict(ph=7.47, pco2=28, na=134, cl=104, lactate=2.0, albumin_gl=25),
])
def test_otekilerde_baslik_degismez(girdi):
    assert _baslik(**girdi).dominant_mechanism.startswith("Primer respiratuvar alkaloz ile uyumlu")
