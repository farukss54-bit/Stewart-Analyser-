"""Sınırda değerde tam tanı yerine "sınırda", dar SID'de "Normal" denmez (Faruk, 2026-12-28). Hastalar uydurmadır."""
import itertools

import pytest

from core import StewartInput, analyze_stewart

SON = "; klinikle birlikte değerlendirilmeli."
DAR = "pH ve BE normal; klor sodyuma göre yüksek (Na − Cl {}), klinikle birlikte değerlendirilmeli."
YASAK_NOT = {"hiperkloremi", "metabolik_alkaloz", "solunumsal_asidoz", "solunumsal_alkaloz"}


def analiz(tur, ph, pco2, na, cl, laktat=1.0, albumin=42.0, **ek):
    return analyze_stewart(StewartInput(ph=ph, pco2=pco2, na=na, cl=cl, lactate=laktat, albumin_gl=albumin,
                                        sample_type=tur, **ek), "quick")[0]


def baslik(*a, **k):
    return analiz(*a, **k).headline.dominant_mechanism


@pytest.mark.parametrize("hasta,beklenen", [
    (("arterial", 7.42, 41, 140, 99, 0.9, 42.0), "BE sınırda yüksek (+2.0 mEq/L)" + SON),
    (("venous", 7.34, 43, 139, 106, 1.4, 41.0), "BE sınırda düşük (−2.2 mEq/L)" + SON),
    (("arterial", 7.45, 34, 139, 105, 1.0, 42.0), "pCO₂ sınırda düşük (34 mmHg)" + SON),
    (("arterial", 7.34, 46, 140, 103, 1.2, 40.0), "pCO₂ sınırda yüksek (46 mmHg)" + SON),
    (("arterial", 7.39, 46.4, 148, 110, 1.5, None), "BE (+3.0 mEq/L) ve pCO₂ (46.4 mmHg) sınırda yüksek" + SON),
])
def test_sinirda_degerde_tam_tani_konmaz(hasta, beklenen):
    out = analiz(*hasta)
    assert out.headline.dominant_mechanism == beklenen
    assert out.headline.significant_mechanisms == [] and out.mechanism_badges == {}
    assert not YASAK_NOT & {n.category for n in out.cds_notes}
    metin = " ".join([out.headline.respiratory_status, out.compensation_status, out.compensation_details or ""])
    assert "respiratuvar" not in metin.lower()


@pytest.mark.parametrize("ph,pco2,cl,laktat,kirmizi", [
    (7.30, 48, 104, 1.2, False),   # sınırda: BE −2.3
    (7.34, 43, 106, 1.4, False),   # sınırda, pCO₂ ≤ 45
    (7.29, 47, 104, 1.2, True),    # BE −3.5: bandın dışı
    (7.30, 48, 104, 2.1, True),    # laktat yüksek: yumuşatılmaz
    (7.30, 48, 98, 1.2, True),     # anyon açığı yüksek: yumuşatılmaz
])
def test_sinirda_venozde_yorgunluk_uyarisi_yumusar(ph, pco2, cl, laktat, kirmizi):
    out = analiz("venous", ph, pco2, 138, cl, laktat, 40.0)
    metin = " ".join(x for n in out.cds_notes for x in (n.note, *n.lines))
    assert ("solunum kası yorgunluğu" in metin) is kirmizi
    assert ("sınırda" in out.headline.dominant_mechanism) is not kirmizi
    if not kirmizi:
        satir = "Bu pCO₂ solunumun yeterli olduğunu göstermez; hasta yoruluyorsa arteriyel gaz alınmalı."
        assert out.headline.respiratory_status == out.mechanism_analysis.respiratory_status == satir


@pytest.mark.parametrize("hasta,parca", [
    (("arterial", 7.36, 38, 140, 106, 1.1, 41.0), "Hiperkloremik metabolik asidoz"),       # BE −3.5
    (("arterial", 7.43, 42, 139, 101, 1.0, 42.0), "Metabolik alkaloz"),                    # BE +3.4
    (("arterial", 7.33, 48, 140, 103, 1.2, 40.0), "Primer respiratuvar asidoz"),           # pCO₂ 48
    (("arterial", 7.46, 32, 139, 105, 1.0, 42.0), "Primer respiratuvar alkaloz"),          # pCO₂ 32
    (("arterial", 7.37, 39, 138, 108, 1.0, 40.0), "Hiperkloremik metabolik asidoz"),       # Na − Cl 30
    (("venous", 7.39, 50, 138, 100, 1.1, 41.0), "Metabolik alkaloz"),                      # venözde üst bant yok
])
def test_bandin_disinda_baslik_degismez(hasta, parca):
    assert parca in baslik(*hasta)


@pytest.mark.parametrize("ek", [
    {"laktat": 2.1}, {"laktat": None}, {"cl": 97}, {"k": 3.4}, {"k": 5.6},
])
def test_onemli_bulgu_varken_yumusatilmaz(ek):
    h = {"cl": 103, "laktat": 1.2, "albumin": 40.0, **ek}
    assert "sınırda" not in baslik("arterial", 7.34, 46, 140, **h)


@pytest.mark.parametrize("hasta,beklenen", [
    (("arterial", 7.42, 38, 137, 106, 0.8, 45.0), DAR.format(31)),
    (("arterial", 7.37, 40, 138, 108, 1.0, 40.0), DAR.format(30)),
    (("venous", 7.36, 46, 140, 109, 1.0, 42.0), DAR.format(31)),
    (("arterial", 7.42, 38, 137, 105, 0.8, 45.0), "Normal asit-baz dengesi"),
    (("arterial", 7.40, 40, 140, 109, 3.0, 42.0), "pH ve BE normal; laktat hafif yüksek (3 mmol/L), tekrarlanmalı."),
])
def test_dar_sid_normal_denmez(hasta, beklenen):
    assert baslik(*hasta) == beklenen


def test_normalden_tam_taniya_atlanmaz():
    """Genel kural: AG < 15, laktat normal, Na − Cl > 31 iken tek adımda "Normal" tam tanıya dönmez."""
    def sinif(o):
        b = o.headline.dominant_mechanism
        return "normal" if b.startswith(("Normal", "Belirgin asit-baz")) else (
            "ara" if any(x in b for x in ("sınırda", "hafif", "Hafif")) else "tani")

    hatalar, normal_sayisi = [], 0
    for i, pco2, cl in itertools.product(range(7), (35, 37, 40, 43, 45), (103, 105)):
        ph = round(7.35 + i / 60, 2)
        o = analiz("arterial", ph, pco2, 140, cl)
        if sinif(o) != "normal":
            continue
        normal_sayisi += 1
        for dph, dp in ((.01, 0), (-.01, 0), (0, 1), (0, -1)):
            k = analiz("arterial", round(ph + dph, 2), pco2 + dp, 140, cl)
            if sinif(k) == "tani" and k.anion_gap_corrected < 15:
                hatalar.append((ph, pco2, cl, dph, dp, k.headline.dominant_mechanism))
    assert normal_sayisi >= 15
    assert not hatalar, hatalar[:3]
