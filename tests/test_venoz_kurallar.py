import pytest
from constants import SAMPLE_RANGES, UI_TEXTS, VENOUS_PCO2_RULE_OUT
from core import CompensationStatus as CS, StewartInput, analyze_stewart

def test_araliklar():
    assert SAMPLE_RANGES["arterial"] == ((7.35, 7.45), (35, 45), (22, 28), (-2, 2))
    assert SAMPLE_RANGES["venous"] == ((7.30, 7.43), (38, 58), (22, 30), (-2, 4.5))
    assert VENOUS_PCO2_RULE_OUT == 45

def test_venoz_bildirimi():
    for ifade in ("Periferik", "santral", "Şokta"):
        assert ifade in UI_TEXTS["venous_notice"]

def venoz(ph, pco2, na=140, cl=104, lac=1.0, mode="quick", **kw):
    out, dogrulama = analyze_stewart(StewartInput(ph=ph, pco2=pco2, na=na, cl=cl, lactate=lac,
                                                  albumin_gl=42, sample_type="venous", **kw), mode)
    assert dogrulama.is_valid
    return out

# 6. bölümdeki tablonun BÜTÜN satırları: (ph, pco2, na, cl, laktat, ek, kod, başlığın başı)
VAKALAR = [
    pytest.param(7.36, 48, 140, 104, 1.5, {}, CS.VENOUS_NOT_ASSESSED,
                 "Normal asit-baz dengesi", id="V1"),
    pytest.param(7.34, 54, 140, 104, 1.0, {}, CS.VENOUS_NOT_ASSESSED,
                 "Normal asit-baz dengesi", id="V2"),
    pytest.param(7.12, 32, 136, 98, 2.0, {}, CS.VENOUS_NOT_ASSESSED,
                 "Yüksek anyon açıklı metabolik asidoz ile uyumlu", id="V3"),
    pytest.param(7.28, 42, 140, 116, 1.0, {}, CS.VENOUS_NOT_ASSESSED,
                 "Hiperkloremik metabolik asidoz (−14.0 mEq/L)", id="V4"),
    pytest.param(7.48, 52, 138, 88, 1.5, {}, CS.VENOUS_NOT_ASSESSED,
                 "Hipokloremik metabolik alkaloz (+12.0 mEq/L)", id="V5"),
    pytest.param(7.22, 85, 140, 98, 1.0, {}, CS.VENOUS_ACIDEMIA,
                 "Asidemi metabolik olarak açıklanmıyor (venöz pCO₂ 85 mmHg)", id="V6"),
    pytest.param(7.37, 46, 140, 98, 1.5, {}, CS.VENOUS_NOT_ASSESSED,
                 "pH ve BE normal; anyon açığı hafif yüksek (15.7), klinikle birlikte değerlendirilmeli.",
                 id="V8"),
    pytest.param(7.05, 55, 136, 98, 2.0, {}, CS.VENOUS_NOT_ASSESSED,
                 "Yüksek anyon açıklı metabolik asidoz ile uyumlu", id="V9"),
    pytest.param(7.36, 46, 140, 103, 2.2, {}, CS.VENOUS_NOT_ASSESSED,
                 "pH ve BE normal; laktat hafif yüksek (2.2 mmol/L), tekrarlanmalı.", id="V10"),
    pytest.param(7.45, 30, 140, 106, 1.0, {}, CS.VENOUS_ALKALEMIA,
                 "Alkalemi metabolik olarak açıklanmıyor (venöz pCO₂ 30 mmHg)", id="V11"),
    pytest.param(7.46, 24, 140, 100, 1.5, {}, CS.VENOUS_ALKALEMIA,
                 "Alkalemi ve yüksek anyon açığı birlikte", id="V12"),
    pytest.param(7.41, 30, 140, 110, 1.0, {}, CS.VENOUS_NOT_ASSESSED,
                 "Hiperkloremik metabolik asidoz (−8.0 mEq/L)", id="V13"),
    pytest.param(7.33, 70, 140, 94, 1.0, {}, CS.VENOUS_AMBIGUOUS,
                 "Baz fazlası ve yüksek venöz pCO₂ (70 mmHg) birlikte", id="V14"),
    pytest.param(7.12, 32, 136, 98, 2.0, {"be": 0.0}, CS.VENOUS_ACIDEMIA,
                 "Asidemi; girilen BE", id="V16"),
    pytest.param(7.36, 48, 104, 140, 1.5, {}, CS.VENOUS_NOT_ASSESSED,
                 "Na ve Cl yer değiştirmiş olabilir; değerleri kontrol edin.", id="V17"),
    pytest.param(7.44, 42, 140, 102, 1.0, {}, CS.VENOUS_NOT_ASSESSED,
                 "Hafif alkalemi; venöz değerlerle nedeni ayrılamıyor.", id="V19"),
]

@pytest.mark.parametrize("ph,pco2,na,cl,lac,ek,kod,baslik", VAKALAR)
def test_kod_ve_baslik(ph, pco2, na, cl, lac, ek, kod, baslik):
    out = venoz(ph, pco2, na, cl, lac, **ek)
    assert out.compensation_code is kod
    assert out.headline.dominant_mechanism.startswith(baslik)
    assert (out.expected_pco2, out.expected_hco3) == (None, None)

@pytest.mark.parametrize("ph,pco2", [(7.30, 50), (7.30, 58), (7.43, 38), (7.37, 50)])
def test_sinirdaki_saglikli_venoz_gaz_normaldir(ph, pco2):
    out = venoz(ph, pco2)
    assert out.headline.dominant_mechanism == "Normal asit-baz dengesi"
    assert (out.dominant_disorder, out.cds_notes) == ("normal", [])

@pytest.mark.parametrize("mode", ["quick", "advanced"])
def test_venozde_respiratuvar_tani_adi_gecmez(mode):
    for ph100 in range(690, 771, 5):
        for pco2 in range(15, 111, 5):
            out = venoz(ph100 / 100, pco2, mode=mode)
            metin = " ".join([out.headline.dominant_mechanism, out.headline.respiratory_status,
                              *out.headline.significant_mechanisms, *out.interpretations,
                              out.contribution.respiratory_effect[0]]).lower()
            assert "respiratuvar" not in metin and "solunumsal asidoz" not in metin
            assert "asidoz yönünde" not in out.contribution.respiratory_effect[0].lower()
            assert not any(b.startswith("respiratory") for b in out.disorder_components)

@pytest.mark.parametrize("pco2,parca", [(45, "olasılığı düşük"), (45.1, "dışlanamaz"), (58, "dışlanamaz"), (58.1, "yüksek")])
def test_pco2_satiri(pco2, parca):
    assert parca in venoz(7.36, pco2).headline.respiratory_status
