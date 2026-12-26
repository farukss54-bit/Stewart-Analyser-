"""
Ekranda birbiriyle çelişen ya da yanıltan metinler (arayüz denetimi; Faruk'un onayı, 2026-12-26).

- Na ile Cl yer değiştirmişse "Normal" denmez, değerlere bakılması istenir.
- Başlık "Normal" iken asidoz/baskın sözü çıkmaz; sayılar değişmez.
- En çok bir "baskın" mekanizma vardır ve o, bozukluk yönündeki en büyük etkidir.
- Uyarılar kısa ve Türkçedir. Hasta değerleri uydurmadır.
"""

import pytest

from core import StewartInput, analyze_stewart

TAKAS = "Na ve Cl yer değiştirmiş olabilir; değerleri kontrol edin."


def _analiz(ph, pco2, na, cl, lactate=1.0, albumin_gl=42.0, mode="quick", **kw):
    out, val = analyze_stewart(
        StewartInput(ph=ph, pco2=pco2, na=na, cl=cl, lactate=lactate, albumin_gl=albumin_gl, **kw), mode)
    assert val.is_valid
    return out


def _metinler(out):
    h, k = out.headline, out.classic_comparison
    return " ".join([
        h.dominant_mechanism, *h.significant_mechanisms, *h.contributing_mechanisms, h.pattern_note,
        *(m.description for m in out.mechanism_analysis.all_mechanisms), *k.differences, *k.missed_by_classic,
        *(s for n in out.cds_notes for s in (n.note, *n.lines))]).lower()


class TestNaClTakasi:
    @pytest.mark.parametrize("na,cl", [(100, 140), (102, 138), (113, 134), (118, 122), (105, 110)])
    def test_baslik_kontrol_ister(self, na, cl):
        out = _analiz(7.40, 40, na, cl, lactate=None, albumin_gl=None)
        assert out.headline.dominant_mechanism == TAKAS
        assert out.mechanism_badges == {}
        metin = _metinler(out)
        assert "normal" not in metin and "asidoz" not in metin

    def test_asidozda_ve_solunumsal_bozuklukta_da_once_kontrol(self):
        assert _analiz(7.10, 20, 100, 136).headline.dominant_mechanism == TAKAS
        assert _analiz(7.18, 75, 102, 140).headline.dominant_mechanism == TAKAS

    def test_na_cl_ye_dayanmayan_laktat_notu_kalir(self):
        notlar = [n.category for n in _analiz(7.10, 25, 100, 140, lactate=12.0).cds_notes]
        assert "laktat" in notlar and not {"hiperkloremi", "olculmemis_anyon"} & set(notlar)

    @pytest.mark.parametrize("na,cl", [(140, 102), (128, 100), (140, 118), (118, 90)])
    def test_gercekci_degerlerde_cikmaz(self, na, cl):
        assert _analiz(7.30, 34, na, cl).headline.dominant_mechanism != TAKAS


class TestBaslikNormalken:
    @pytest.mark.parametrize("cl", [102, 105, 108])
    def test_asidoz_ve_maskelenme_sozu_yok(self, cl):
        out = _analiz(7.40, 40, 140, cl)
        assert out.headline.dominant_mechanism == "Normal asit-baz dengesi"
        assert "asidoz" not in _metinler(out) and "maskel" not in _metinler(out)
        assert out.mechanism_badges == {}
        assert out.classic_comparison.differences == []

    def test_sayilar_degismez(self):
        out = _analiz(7.40, 40, 140, 105)
        assert out.sid_effect == -3.0
        assert [m.effect_meq for m in out.mechanism_analysis.all_mechanisms] == [-3.0]

    def test_maskeli_uremi_etkilenmez(self):
        out = _analiz(7.39, 38, 138, 98, lactate=1.5, albumin_gl=22.0)
        assert "maskelenmiş olabilir" in out.headline.dominant_mechanism
        assert out.mechanism_badges == {"albumin": "significant", "residual": "significant"}


class TestTekBaskin:
    @pytest.mark.parametrize("hasta,baskin", [
        (dict(ph=7.10, pco2=20, na=136, cl=100, lactate=2.0), "residual"),
        (dict(ph=7.28, pco2=30, na=138, cl=104, lactate=7.0, albumin_gl=20.0), "lactate"),
        (dict(ph=7.30, pco2=34, na=140, cl=114, albumin_gl=30.0), "sid"),
        (dict(ph=7.50, pco2=46, na=138, cl=90, lactate=1.5), "sid"),
        (dict(ph=7.15, pco2=26, na=136, cl=100, lactate=7.0, albumin_gl=22.0), "residual"),
    ])
    def test_bozukluk_yonundeki_en_buyuk_etki(self, hasta, baskin):
        rozetler = _analiz(**hasta).mechanism_badges
        assert [ad for ad, r in rozetler.items() if r == "dominant"] == [baskin]

    def test_be_normalken_baskin_yok(self):
        rozetler = _analiz(7.40, 38, 138, 103, lactate=5.0, albumin_gl=20.0).mechanism_badges
        assert rozetler and "dominant" not in rozetler.values()

    def test_en_buyuk_pay_hesap_farkiysa_baskin_yok(self):
        # Hafif diüretik alkalozu: SID +3.0, kalan +3.2 ("laboratuvar ve hesap farkı")
        assert "dominant" not in _analiz(7.46, 43, 138, 97, albumin_gl=38.0).mechanism_badges.values()

    def test_be_uyusmuyorsa_rozet_ve_metabolik_yorum_yok(self):
        out = _analiz(7.10, 40, 140, 112, albumin_gl=20.0, be=0.0)
        assert out.mechanism_badges == {}
        assert out.classic_comparison.differences == []


class TestUyarilar:
    def test_be_uyusmazligi_turkce(self):
        uyari = _analiz(7.10, 40, 140, 112, be=0.0).warnings[0]
        assert uyari == "Girilen BE, hesaplanandan 15.4 mEq/L farklı; değerleri kontrol edin."

    def test_hco3_uyusmazligi_turkce(self):
        uyari = _analiz(7.40, 40, 140, 102, hco3=30.0).warnings[0]
        assert uyari.startswith("Girilen HCO₃, hesaplanandan ") and "mismatch" not in uyari

    def test_eksik_degerler_tek_cumlede_ve_yalniz_eksik_olanlar(self):
        out = _analiz(7.50, 46, 138, 90, lactate=1.5, mode="advanced", k=2.8)
        assert out.soft_warnings == ["Tam ve etkin SID, Ca²⁺, Mg²⁺ ve fosfat olmadan yaklaşık hesaplandı."]
        assert len(out.warnings) == 1 and out.warnings[0].startswith("SIG")
        assert "SID_FULL_APPROXIMATE" in out.flags and "SID_EFFECTIVE_APPROXIMATE" in out.flags

    def test_kod_adi_gecmez(self):
        out = _analiz(7.20, 30, 140, 104, lactate=None, albumin_gl=None, mode="advanced", be=5.0, hco3=30.0)
        metin = " ".join(out.warnings + out.soft_warnings)
        for ad in ("mismatch", "SID_", "SIDapparent", "SIDeffective", "Ca2+"):
            assert ad not in metin
