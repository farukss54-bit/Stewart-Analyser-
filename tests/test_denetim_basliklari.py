"""Denetim sonrası başlık ve uyarı kuralları (Faruk'un onayı, 2026-12-27). Hastalar uydurmadır."""
import pytest

from core import StewartInput, analyze_stewart

IKI_ASIDOZ = "Respiratuvar asidoz ve metabolik asidoz birlikte."


def _analiz(**girdi):
    out, val = analyze_stewart(StewartInput(**girdi), "quick")
    assert val.is_valid, val.errors
    return out


def _baslik(**girdi):
    return _analiz(**girdi).headline.dominant_mechanism


def _notlar(out):
    return {n.category: " ".join([n.note, *n.lines]) for n in out.cds_notes}


class TestIkiAsidozBirlikte:
    @pytest.mark.parametrize("girdi,beklenen", [
        (dict(ph=7.08, pco2=85, na=140, cl=104), IKI_ASIDOZ),
        (dict(ph=7.05, pco2=80, na=140, cl=103, lactate=1, albumin_gl=42), IKI_ASIDOZ),
        # Eskiden "Hipokloremik metabolik alkaloz" yazıyordu
        (dict(ph=7.22, pco2=61, na=134, cl=88, lactate=6.9),
         "Respiratuvar asidoz ve metabolik asidoz birlikte; laktat da yüksek (6.9 mmol/L)."),
        # Eskiden "Zayıf asit azalması" yazıyordu
        (dict(ph=7.27, pco2=47, na=129, cl=96, albumin_gl=21),
         "Respiratuvar asidoz ve metabolik asidoz birlikte; anyon açığı da yüksek (16.9)."),
    ])
    def test_metabolik_asidozda_pco2_45_ustundeyse(self, girdi, beklenen):
        assert _baslik(**girdi) == beklenen

    def test_metabolik_neden_altta_yazar(self):
        h = _analiz(ph=7.10, pco2=50, na=140, cl=116, lactate=1, albumin_gl=42).headline
        assert h.dominant_mechanism == IKI_ASIDOZ
        assert h.significant_mechanisms[0].startswith("Hiperkloremik metabolik asidoz")

    def test_pco2_45_ve_altinda_degismez(self):
        assert _baslik(ph=7.10, pco2=45, na=140, cl=116, lactate=1, albumin_gl=42).startswith("Hiperkloremik")

    @pytest.mark.parametrize("girdi", [
        dict(ph=7.25, pco2=70, na=140, cl=85), dict(ph=7.20, pco2=70, na=140, cl=90)])
    def test_respiratuvar_asidozda_kalan_20_ve_ustu(self, girdi):
        assert _baslik(**girdi) == "Respiratuvar asidoz ve yüksek anyon açıklı metabolik asidoz birlikte."

    def test_respiratuvar_asidozda_kalan_15_20(self):
        assert _baslik(ph=7.25, pco2=70, na=140, cl=92, lactate=1, albumin_gl=42) == (
            "Respiratuvar asidoz; yüksek anyon açıklı metabolik asidoz eşlik ediyor olabilir.")

    def test_yalniz_hiperkapnide_degismez(self):
        assert _baslik(ph=7.25, pco2=70, na=140, cl=101, lactate=1, albumin_gl=42).startswith(
            "Primer respiratuvar asidoz ile uyumlu")


class TestYonVeLaktat:
    def test_baz_acigi_olan_hastada_baslik_alkaloz_yonunde_degil(self):
        out = _analiz(ph=7.32, pco2=36, na=138, cl=112, lactate=8, albumin_gl=40)
        assert out.mechanism_analysis.dominant_mechanism.direction == "acidosis"
        assert "Kalan etki" not in out.headline.dominant_mechanism
        assert "ölçülmemiş anyon birikimi" not in out.headline.pattern_note

    def test_asidoz_yonlu_etki_yoksa_mekanizma_belirlenemedi(self):
        # Kalan −2'den küçük, tek anlamlı etki düşük albümin (alkaloz yönünde)
        out = _analiz(ph=7.32, pco2=43, na=136, cl=104, lactate=1, albumin_gl=20)
        assert out.be_used < -2
        assert "alkaloz" not in out.headline.dominant_mechanism
        assert "azalması" not in out.headline.dominant_mechanism

    def test_laktat_4_ustundeyse_basliga_girer(self):
        h = _analiz(ph=7.26, pco2=28, na=140, cl=112, lactate=6, albumin_gl=25).headline
        assert h.dominant_mechanism == (
            "Hiperkloremik metabolik asidoz (−10.0 mEq/L) ve laktat yüksekliği (6 mmol/L) birlikte.")
        assert not any("aktat" in s for s in h.significant_mechanisms + h.contributing_mechanisms)

    def test_laktat_4_iken_girmez(self):
        assert "laktat" not in _baslik(ph=7.26, pco2=28, na=140, cl=112, lactate=4, albumin_gl=25)


class TestYanlisGirilenDeger:
    @pytest.mark.parametrize("girdi, ad", [
        (dict(ph=7.36, pco2=22, be=12), "BE"),
        (dict(ph=7.40, pco2=40, be=-15), "BE"),
        (dict(ph=7.36, pco2=22, hco3=28), "HCO₃"),
        # Eskiden "Primer respiratuvar alkaloz" yazıyordu; gerçek BE −12
        (dict(ph=7.36, pco2=22, be=0), "BE"),
        (dict(ph=7.36, pco2=22, hco3=24), "HCO₃"),
    ])
    def test_ph_normalken(self, girdi, ad):
        out = _analiz(na=140, cl=104, **girdi)
        assert out.headline.dominant_mechanism == (
            f"Girilen {ad}, pH ve pCO₂ ile uyuşmuyor; değerleri kontrol edin.")
        assert out.mechanism_badges == {}
        assert not {"hiperkloremi", "metabolik_alkaloz", "gizli_asidoz"} & _notlar(out).keys()

    def test_hiperkapni_basligi_kalir(self):
        assert _baslik(ph=7.36, pco2=60, na=140, cl=96, be=0).startswith("Primer respiratuvar asidoz")

    def test_asidemide_hco3(self):
        assert _baslik(ph=7.10, pco2=25, na=140, cl=104, hco3=28) == (
            "Asidemi; girilen HCO₃, pH ve pCO₂ ile uyuşmuyor, değerleri kontrol edin.")

    @pytest.mark.parametrize("girdi", [
        dict(ph=7.40, pco2=40, be=0.5), dict(ph=7.40, pco2=40, hco3=24.5), dict(ph=7.36, pco2=22, be=-11),
        dict(ph=7.10, pco2=25, hco3=8, be=-21),
    ])
    def test_dogru_girilende_cikmaz(self, girdi):
        assert "uyuşmuyor" not in _baslik(na=140, cl=104, **girdi)


class TestDusukAnyonAcigi:
    def test_negatifse_yorum_durur(self):
        out = _analiz(ph=7.38, pco2=38, na=138, cl=128, lactate=1, albumin_gl=40)
        n = _notlar(out)
        assert out.headline.dominant_mechanism.startswith("Anyon açığı negatif (−")
        assert out.headline.dominant_mechanism.endswith("); Na ve Cl'yi doğrulayın.")
        assert out.headline.significant_mechanisms == [] and out.mechanism_badges == {}
        assert "salisilat" in n["dusuk_anyon"] and "bromür" in n["dusuk_anyon"]
        assert not {"hiperkloremi", "olculmemis_anyon"} & n.keys()

    def test_0_3_arasinda_yalniz_not(self):
        out = _analiz(ph=7.38, pco2=38, na=138, cl=114, lactate=1, albumin_gl=42)
        assert 0 <= out.anion_gap_corrected < 3
        assert "doğrulayın" not in out.headline.dominant_mechanism
        assert "paraproteinemi" in _notlar(out)["dusuk_anyon"]

    def test_3_ustunde_not_yok(self):
        assert "dusuk_anyon" not in _notlar(_analiz(ph=7.40, pco2=40, na=140, cl=110, lactate=1, albumin_gl=42))

    def test_hiperkapni_basligi_kaybolmaz(self):
        out = _analiz(ph=7.15, pco2=80, na=138, cl=128, lactate=1, albumin_gl=40)
        assert "espiratuvar asidoz" in out.headline.dominant_mechanism
        assert "Na ve Cl'yi doğrulayın" in _notlar(out)["dusuk_anyon"]


class TestGizliAsidozDili:
    @pytest.mark.parametrize("girdi, beklenen", [
        (dict(ph=7.41, pco2=40, na=142, cl=101, lactate=1, albumin_gl=44),
         "pH ve BE normal; anyon açığı hafif yüksek (15.4), klinikle birlikte değerlendirilmeli."),
        (dict(ph=7.40, pco2=40, na=140, cl=104, lactate=2.1, albumin_gl=42),
         "pH ve BE normal; laktat hafif yüksek (2.1 mmol/L), tekrarlanmalı."),
    ])
    def test_hafifse_yumusak(self, girdi, beklenen):
        out = _analiz(**girdi)
        assert out.headline.dominant_mechanism == beklenen
        assert out.headline.significant_mechanisms == []
        assert out.classic_comparison.missed_by_classic == []
        assert "gizli asidoz olabilir" in _notlar(out)["gizli_asidoz"]

    def test_belirginse_ayni_kalir(self):
        assert _baslik(ph=7.39, pco2=38.5, na=140, cl=98, lactate=1, albumin_gl=22) == (
            "pH ve BE normal, ancak yüksek anyon açıklı asidoz maskelenmiş olabilir")


class TestPotasyumUyarisi:
    @pytest.mark.parametrize("k, beklenen", [
        (9.5, "K 9.5 mmol/L: ciddi hiperkalemi. EKG görülmeli; hemoliz olasılığı dışlanmalı."),
        (6.5, "K 6.5 mmol/L: ciddi hiperkalemi. EKG görülmeli; hemoliz olasılığı dışlanmalı."),
        (2.4, "K 2.4 mmol/L: ciddi hipokalemi. EKG ve Mg görülmeli."),
    ])
    def test_uyari_ilk_sirada(self, k, beklenen):
        assert _analiz(ph=7.40, pco2=40, na=140, cl=104, k=k).warnings[0] == beklenen

    @pytest.mark.parametrize("k", [6.4, 2.5, 4.0])
    def test_sinirlarin_icinde_yok(self, k):
        assert not any("kalemi" in w for w in _analiz(ph=7.40, pco2=40, na=140, cl=104, k=k).warnings)
