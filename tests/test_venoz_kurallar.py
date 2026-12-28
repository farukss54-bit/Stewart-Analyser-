import pytest
from constants import CDS_NOTES, SAMPLE_RANGES, UI_TEXTS, VENOUS_PCO2_RULE_OUT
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

@pytest.mark.parametrize("pco2,parca", [(45, "olasılığı düşük"), (45.1, "dışlanamaz"), (58, "dışlanamaz")])
def test_pco2_satiri(pco2, parca):
    assert parca in venoz(7.36, pco2).headline.respiratory_status


def kategoriler(out):
    return [n.category for n in out.cds_notes]

@pytest.mark.parametrize("ph,pco2,na,cl,lac,ek,beklenen", [
    pytest.param(7.36, 48, 140, 104, 1.5, {}, [], id="V1"),
    pytest.param(7.34, 54, 140, 104, 1.0, {}, [], id="V2"),
    pytest.param(7.22, 85, 140, 98, 1.0, {}, ["venoz_solunum"], id="V6"),
    pytest.param(7.05, 55, 136, 98, 2.0, {}, ["venoz_solunum", "olculmemis_anyon"], id="V9"),
    pytest.param(7.45, 30, 140, 106, 1.0, {}, ["venoz_solunum"], id="V11"),
    pytest.param(7.46, 24, 140, 100, 1.5, {}, ["venoz_solunum", "olculmemis_anyon"], id="V12"),
    pytest.param(7.41, 30, 140, 110, 1.0, {},
                 ["hiperkloremi", "venoz_solunum", "olculmemis_anyon"], id="V13"),
    pytest.param(7.33, 70, 140, 94, 1.0, {}, [], id="V14"),
    pytest.param(7.12, 32, 136, 98, 2.0, {"be": 0.0}, ["olculmemis_anyon"], id="V16"),
    pytest.param(7.44, 42, 140, 102, 1.0, {}, [], id="V19"),
])
def test_not_kategorileri(ph, pco2, na, cl, lac, ek, beklenen):
    assert kategoriler(venoz(ph, pco2, na, cl, lac, **ek)) == beklenen

def test_yorulan_dka_arteriyel_gaz_ister():
    n = venoz(7.05, 55, 136, 98, 2.0).cds_notes[0]
    assert n.note == "Venöz pCO₂ bu asidoz için yüksek olabilir (55 mmHg)."
    assert n.lines == ["Kaçırılmaması gereken: solunum kası yorgunluğu ya da hipoventilasyon; arteriyel gaz alınmalı."]

# HCO3 cihazdan 10.0: beklenen arteriyel pCO2 = 1.5 x 10 + 8 = 23, sınır 43
@pytest.mark.parametrize("pco2,uyari", [(43, False), (43.1, True), (44, True), (46, True)])
def test_agir_asidozda_45in_altinda_da_uyarir(pco2, uyari):
    out = venoz(6.97, pco2, 136, 98, 2.0, hco3=10.0)
    assert (kategoriler(out)[0] == "venoz_solunum") is uyari
    assert ("olasılığı düşük" in out.headline.respiratory_status) is not uyari
    if pco2 == 44:
        assert out.headline.respiratory_status == (
            "Venöz pCO₂ bu asidoz için yüksek olabilir; arteriyel gaz alınmalı. Kompanzasyon yorumlanmaz.")

def test_venoz_laktat_satiri_yalniz_2nin_ustunde():
    satir = "Venöz laktat arteriyelden yüksek çıkabilir; klinik duruma göre arteriyel örnekle doğrulanmalı."
    tum = lambda out: [s for n in out.cds_notes for s in n.lines]
    assert satir in tum(venoz(7.36, 46, cl=103, lac=2.2))
    assert satir not in tum(venoz(7.36, 46, cl=103, lac=2.0))

def test_venoz_laktat_satiri_arteriyel_analize_sizmaz():
    satir = "Venöz laktat arteriyelden yüksek çıkabilir; klinik duruma göre arteriyel örnekle doğrulanmalı."
    venoz_sonuc = venoz(7.36, 46, cl=103, lac=2.2)
    assert satir in [s for n in venoz_sonuc.cds_notes for s in n.lines]
    arteriyel_sonuc, dogrulama = analyze_stewart(
        StewartInput(ph=7.36, pco2=46, na=140, cl=103, lactate=2.2, albumin_gl=42), "quick")
    assert dogrulama.is_valid
    assert any(n.category == "laktat" for n in arteriyel_sonuc.cds_notes)
    assert satir not in [s for n in arteriyel_sonuc.cds_notes for s in n.lines]

def test_metabolik_alkaloz_notu_venozde_4_5_ustu_ister():
    def kategorileri(ph=7.40, pco2=40, na=140, cl=112, lac=1.0, **kw):
        out, dogrulama = analyze_stewart(StewartInput(
            ph=ph, pco2=pco2, na=na, cl=cl, lactate=lac, albumin_gl=25,
            sample_type="venous", **kw), "quick")
        assert dogrulama.is_valid
        return kategoriler(out)
    assert "metabolik_alkaloz" not in kategorileri(be=4.5)
    assert "metabolik_alkaloz" in kategorileri(pco2=50, cl=105)

@pytest.mark.parametrize("ph", [7.30, 7.43])
def test_pH_normal_siniri_dahil_kronik_hiperventilasyon_notu(ph):
    notlar = [n for n in venoz(ph, 30).cds_notes if n.category == "venoz_solunum"]
    assert len(notlar) == 1
    assert notlar[0].note == "Baz açığı kronik hiperventilasyonun kompanzasyonu da olabilir."

def test_r6_basligi_notu_gereksiz_kilar():
    out = venoz(7.33, 70, na=140, cl=94)
    assert "arteriyel gaz alınmalı" in out.headline.dominant_mechanism
    assert out.headline.respiratory_status == "Kompanzasyon yorumlanmaz."
    assert out.mechanism_analysis.respiratory_status == "Kompanzasyon yorumlanmaz."
    assert out.cds_notes == []

@pytest.mark.parametrize("lac,beklenen", [
    (None, "Hafif alkalemi; venöz değerlerle nedeni ayrılamıyor."),
    (2.0, "Hafif alkalemi; venöz değerlerle nedeni ayrılamıyor."),
    (2.2, "Hafif alkalemi; laktat hafif yüksek (2.2 mmol/L), tekrarlanmalı."),
    (4.0, "Hafif alkalemi; laktat hafif yüksek (4 mmol/L), tekrarlanmalı."),
    (4.1, "Laktat yüksek (4.1 mmol/L); hafif alkalemi eşlik ediyor."),
    (5.0, "Laktat yüksek (5 mmol/L); hafif alkalemi eşlik ediyor."),
])
def test_venoz_sinirda_alkalemi_laktat(lac, beklenen):
    assert venoz(7.44, 42, cl=102, lac=lac).headline.dominant_mechanism == beklenen

def test_venoz_laktat_5_not_satiri_venoz_dogrulama_ile_biter():
    out = venoz(7.44, 42, cl=102, lac=5.0)
    laktat = [n for n in out.cds_notes if n.category == "laktat"]
    assert len(laktat) == 1
    assert laktat[0].lines[-1] == (
        "Venöz laktat arteriyelden yüksek çıkabilir; klinik duruma göre arteriyel örnekle doğrulanmalı.")

def test_r5_yuksek_kalan_ag_satiri():
    n = [n for n in venoz(7.46, 24, na=140, cl=100).cds_notes if n.category == "venoz_solunum"][0]
    assert n.note == "Hiperventilasyon olabilir; arteriyel gazla doğrulanmalı."
    assert n.lines[0].startswith("Eşlik eden yüksek anyon açıklı asidoz olabilir;")
    assert n.lines[1:] == CDS_NOTES["resp_alkalosis"]
