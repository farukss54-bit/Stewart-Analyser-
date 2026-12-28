"""Venözde yorulan metabolik asidoz hastası: uyarı payı 15 mmHg (Faruk, 2026-12-28)."""
import pytest

from core import StewartInput, analyze_stewart

KISA = "Kompanzasyon yorumlanmaz."  # uyarıyı hemen alttaki not söyler
YETERLI_DEGIL = "Bu pCO₂ solunumun yeterli olduğunu göstermez; hasta yoruluyorsa arteriyel gaz alınmalı."
DUSUK = ("Venöz pCO₂ 45 mmHg ya da altında; arteriyel hiperkapni olasılığı düşük, klinik kuşku varsa "
         "arteriyel gaz alınmalı. Kompanzasyon yorumlanmaz.")

def coz(ph, pco2, tur="venous", **ek):
    out, dogrulama = analyze_stewart(StewartInput(
        ph=ph, pco2=pco2, na=136, cl=98, lactate=2.0, albumin_gl=42, sample_type=tur, **ek),
        "quick")
    assert dogrulama.is_valid
    return out.headline.respiratory_status, [n.category for n in out.cds_notes]

@pytest.mark.parametrize("ph,pco2", [(7.05, 44), (7.05, 40), (7.00, 40), (6.95, 38), (7.10, 45)])
def test_yorulan_hasta_uyari_alir(ph, pco2):
    satir, notlar = coz(ph, pco2)
    assert satir == KISA
    assert "venoz_solunum" in notlar

# Beklenen arteriyel pCO2 = 1.5 x HCO3 + 8; HCO3 10 için 23, HCO3 12 için 26
@pytest.mark.parametrize("hco3,pco2,uyari", [(10.0, 38, False), (10.0, 38.1, True), (12.0, 41, False), (12.0, 41.1, True)])
def test_sinirin_iki_yani(hco3, pco2, uyari):
    satir, notlar = coz(7.02, pco2, hco3=hco3)
    assert satir == (KISA if uyari else YETERLI_DEGIL)
    assert ("venoz_solunum" in notlar) is uyari

@pytest.mark.parametrize("ph,pco2", [(7.15, 40), (7.10, 25), (7.20, 30)])
def test_asidozda_uyari_yoksa_rahatlatici_cumle_yazilmaz(ph, pco2):
    assert coz(ph, pco2)[0] == YETERLI_DEGIL

@pytest.mark.parametrize("be,satir", [(-2.0, DUSUK), (-2.1, YETERLI_DEGIL)])
def test_be_sinirinin_iki_yani(be, satir):
    assert coz(7.34, 42, be=be)[0] == satir

def test_asidozu_olmayan_hastada_eski_cumle_kalir():
    assert coz(7.38, 44)[0] == DUSUK

def test_arteriyel_satir_degismez():
    satir = coz(7.05, 44, tur="arterial")[0]
    assert satir not in (KISA, YETERLI_DEGIL, DUSUK)

# Altta solunum notu varsa satır "yeterli olduğunu göstermez" demez; arteriyel gaz isteği notta kalır
@pytest.mark.parametrize("ph,pco2,kisa", [
    (7.50, 25, True), (7.44, 28, True),      # hızlı soluyan alkalemi
    (7.40, 33, True), (7.33, 37.9, True),    # pH normal, pCO₂ düşük
    (7.33, 38, False), (7.29, 30, False),    # not yok: cümle kalır
])
def test_solunum_notu_varsa_satir_kisalir(ph, pco2, kisa):
    out = analyze_stewart(StewartInput(ph=ph, pco2=pco2, na=136, cl=98, lactate=2.0, albumin_gl=42,
                                       sample_type="venous"), "quick")[0]
    satir = KISA if kisa else YETERLI_DEGIL
    assert out.headline.respiratory_status == out.mechanism_analysis.respiratory_status == satir
    notlar = [n for n in out.cds_notes if n.category == "venoz_solunum"]
    assert bool(notlar) is kisa
    if kisa:
        assert "arteriyel gaz" in " ".join([notlar[0].note, *notlar[0].lines])
