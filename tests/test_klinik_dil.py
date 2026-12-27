# test_klinik_dil.py
# Klinik denetim Adım 8: kullanıcıya görünen metinlerin dili (K16, K17, K21, K24, K29).
#
# Faruk'un kararları:
# - Kesin hüküm ("mevcut") yerine "ile uyumlu / olabilir".
# - Laktat dili: BE < −2 ise "laktat aracılı asidoz ile uyumlu", değilse "hiperlaktatemi (asidoz yönlü katkı)".
#   Laktat > 2 tek başına "laktik asidoz" etiketi almaz.
# - Hata mesajlarındaki aralıklar gerçekten uygulanan sınırları göstermeli (K17).

import contextlib
import io
import re

import pytest

import constants as C
import core
from core import StewartInput, analyze_stewart, generate_classic_comparison
from ui_components import get_value_indicator


def _analiz(**degerler):
    with contextlib.redirect_stdout(io.StringIO()):
        out, _ = analyze_stewart(StewartInput(**degerler), mode="quick")
    return out


# Asidoz bağlamında laktat: şok tablosu (BE belirgin negatif)
SOK = dict(ph=7.20, pco2=30, na=140, cl=104, lactate=8.0, albumin_gl=40.0)
# Asidoz yokken laktat: hipoalbüminemi laktatı dengeliyor, BE normal
DENGELI = dict(ph=7.40, pco2=40, na=140, cl=102, lactate=4.5, albumin_gl=25.0)


class TestHataMesajiAraliklari:
    @pytest.mark.parametrize("anahtar, alt, ust", [
        ("pco2_out_of_range", C.PCO2_MIN, C.PCO2_MAX),
        ("na_out_of_range", C.NA_MIN, C.NA_MAX),
        ("cl_out_of_range", C.CL_MIN, C.CL_MAX),
        ("k_out_of_range", C.K_MIN, C.K_MAX),
        ("ca_out_of_range", C.CA_MIN, C.CA_MAX),
        ("mg_out_of_range", C.MG_MIN, C.MG_MAX),
        ("lactate_out_of_range", C.LACTATE_MIN, C.LACTATE_MAX),
        ("albumin_gl_out_of_range", C.ALBUMIN_MIN_GL, C.ALBUMIN_MAX_GL),
        ("po4_out_of_range", C.PO4_MIN, C.PO4_MAX),
    ])
    def test_mesaj_uygulanan_siniri_gosterir(self, anahtar, alt, ust):
        assert f"({alt:g}-{ust:g}" in C.VALIDATION_MESSAGES[anahtar]

    def test_ph_mesaji(self):
        # Eski mesaj "(6.80-7.80)" diyordu; pH 6.6 kabul edilirken 6.45 reddediliyordu
        assert f"({C.PH_MIN:.2f}-{C.PH_MAX:.2f})" in C.VALIDATION_MESSAGES["ph_out_of_range"]


class TestKesinHukumYok:
    def test_solunumsal_durum_metinleri(self):
        for metin in list(core._RESP_STATUS_MAP.values()) + list(core.COMPENSATION_STATUS_TEXT_TR.values()):
            assert "mevcut" not in metin

    def test_cds_ve_klasik_karsilastirma_metinleri(self):
        for not_ in C.CDS_NOTES.values():
            for cumle in ([not_] if isinstance(not_, str) else not_):
                assert "mevcut" not in cumle
        for metin in C.CLASSIC_COMPARISON.values():
            assert "mevcut" not in metin

    def test_kronik_resp_asidoz_ozeti(self):
        out = _analiz(ph=7.37, pco2=60, na=140, cl=96, lactate=1.0, albumin_gl=42.0)
        assert out.headline.respiratory_status == "Primer respiratuvar asidoz ile uyumlu"

    def test_klasik_karsilastirma_kacirilan_maddeleri(self):
        # Na−Cl 33: HCO3 normal aralıkta, BE normal; güçlü iyon asidozu kesin hüküm değil
        out = _analiz(ph=7.39, pco2=40, na=140, cl=107, lactate=1.0, albumin_gl=20.0)
        maddeler = out.classic_comparison.missed_by_classic
        assert maddeler, "senaryo klasik karşılaştırma maddesi üretmeli"
        assert all("mevcut" not in m for m in maddeler)


class TestLaktatDili:
    def _tum_metin(self, out):
        parcalar = [out.headline.dominant_mechanism, out.mechanism_analysis.pattern_description]
        parcalar += [d for _, _, d in out.contribution.acidosis_contributors]
        parcalar += [m.description for m in out.mechanism_analysis.significant_mechanisms]
        if out.mechanism_analysis.dominant_mechanism:
            parcalar.append(out.mechanism_analysis.dominant_mechanism.description)
        return " | ".join(p for p in parcalar if p)

    def test_asidozda_laktat_aracili_asidoz_ile_uyumlu(self):
        out = _analiz(**SOK)
        assert out.be_used < -2
        metin = self._tum_metin(out)
        assert "laktat aracılı asidoz ile uyumlu" in metin.lower()
        assert "laktik asidoz" not in metin.lower()

    def test_asidoz_yokken_hiperlaktatemi(self):
        out = _analiz(**DENGELI)
        assert -2 <= out.be_used <= 2
        metin = self._tum_metin(out)
        assert "hiperlaktatemi (asidoz yönlü katkı)" in metin.lower()
        assert "laktik asidoz" not in metin.lower()
        assert "laktat aracılı" not in metin.lower()


class TestKalanAdlandirmasi:
    def test_katki_tablosu_kalani_kesin_olcülmemis_anyon_demez(self):
        # K24: kalan model artığıdır; katkı tablosu onu "Ölçülmemiş anyonlar" diye adlandırmaz
        out = _analiz(ph=7.25, pco2=28, na=140, cl=104, lactate=1.0, albumin_gl=42.0)
        adlar = [ad for ad, _, _ in out.contribution.acidosis_contributors]
        assert "Ölçülmemiş anyonlar" not in adlar
        assert any(ad.startswith("Kalan") for ad in adlar)


    def test_laktat_girilmemisse_kalan_bunu_soyler(self):
        out = _analiz(ph=7.25, pco2=28, na=140, cl=104, albumin_gl=42.0)
        kalan = [d for ad, _, d in out.contribution.acidosis_contributors if ad == "Kalan etki"]
        assert kalan == ["Girilmeyen laktat etkisini de içerir"]

    def test_asidoz_yokken_kalan_yalniz_model_artigi(self):
        # BE normal: kalan anlamlı olsa da ölçülmemiş iyon yorumu yapılmaz
        out = _analiz(**DENGELI)
        for ad, _, d in out.contribution.acidosis_contributors + out.contribution.alkalosis_contributors:
            if ad == "Kalan etki":
                assert "Ölçülmemiş" not in d

    def test_yorum_satiri_kalani_bozukluk_gibi_adlandirmaz(self):
        assert core.interpret_residual(-5.0)[0] == "Açıklanamayan kalan (asidoz yönlü)"
        assert core.interpret_residual(5.0)[0] == "Açıklanamayan kalan (alkaloz yönlü)"


class TestEksikLaktatMesaji:
    def test_laktik_asidoz_etiketi_yok(self):
        assert "laktik asidoz" not in C.SOFT_MESSAGES["missing_lactate"].lower()


class TestAdim8bKararlari:
    """Adım 8 sonrası Faruk'un kararları (plan: Adım 8b)."""

    def test_primer_respiratuvar_baslik_ile_uyumlu(self):
        # Kompanse olmayan KOAH alevlenmesi
        out = _analiz(ph=7.28, pco2=65, na=140, cl=100, lactate=1.0, albumin_gl=42.0)
        assert out.headline.dominant_mechanism.startswith("Primer respiratuvar asidoz ile uyumlu (")
        assert "ile uyumlu" in out.compensation_status

    def test_resp_alkalozda_laktat_kompanzasyon_sayilmaz(self):
        # Hiperventile eden septik hasta: respiratuvar alkalozun metabolik kompanzasyonu renaldir (Na−Cl),
        # laktat değil
        out = _analiz(ph=7.50, pco2=28, na=140, cl=102, lactate=6.0, albumin_gl=42.0)
        assert out.headline.dominant_mechanism.startswith("Primer respiratuvar alkaloz")
        satirlar = out.headline.significant_mechanisms
        # BE ≈ 0 olduğu için laktat dili "hiperlaktatemi"dir; önemli olan etiketin "Eşlik eden" olması
        assert satirlar == ["Eşlik eden: Hiperlaktatemi (asidoz yönlü katkı)"]
        assert not any("kompansatuar" in s for s in satirlar)

    def test_resp_alkalozda_na_cl_dusmesi_kompanzasyondur(self):
        # Kronik respiratuvar alkaloz, renal kompanzasyon: Cl tutulur, Na−Cl düşer
        out = _analiz(ph=7.44, pco2=28, na=140, cl=108, lactate=1.0, albumin_gl=42.0)
        satirlar = out.headline.significant_mechanisms
        assert satirlar and satirlar[0].startswith("Sekonder/kompansatuar: Hiperkloremik metabolik asidoz")

    def test_normal_laktat_mekanizma_sayilmaz(self):
        out = _analiz(ph=7.30, pco2=31, na=140, cl=112, lactate=1.5, albumin_gl=42.0)
        assert all(m.identifier != "lactate" for m in out.mechanism_analysis.all_mechanisms)

    def test_laktat_2_ustu_mekanizma_sayilir(self):
        out = _analiz(ph=7.30, pco2=31, na=140, cl=112, lactate=2.5, albumin_gl=42.0)
        assert any(m.identifier == "lactate" for m in out.mechanism_analysis.all_mechanisms)

    def test_hco3_normal_araligi_sabitten(self):
        # Arteriyel 22–28 (karar: Faruk, 2026-12-26)
        assert (C.HCO3_NORMAL_LOW, C.HCO3_NORMAL_HIGH) == (22.0, 28.0)
        assert C.PARAM_DEFINITIONS["hco3"]["normal"] == "22-28 mEq/L"
        assert "22–28 mEq/L" in C.PARAM_DEFINITIONS["hco3"]["long"]

    def test_hco3_gostergesi_araligi_izler(self):
        siddet = {v: get_value_indicator(v, "hco3")["severity"] for v in (21.9, 22.0, 27.0, 28.0, 28.1)}
        assert siddet == {21.9: "hafif", 22.0: "normal", 27.0: "normal", 28.0: "normal", 28.1: "hafif"}

    def test_hco3_27_normal_sayilir_sid_notu_cikar(self):
        def notlar(hco3):
            return generate_classic_comparison(hco3, 3.0, -4.0, None, None, 10.0, None, None).differences
        beklenen = C.CLASSIC_COMPARISON["hco3_normal_sid_low"]
        assert beklenen in notlar(27.0)
        assert beklenen not in notlar(28.1)

    def test_hiponatremide_hiperkloremi_paterni_yakalanir(self):
        # Na 128, Cl 100: Na−Cl 28 (etki −10), mutlak Cl normal
        out = _analiz(ph=7.28, pco2=30, na=128, cl=100, lactate=1.0, albumin_gl=42.0)
        klor = [n for n in out.cds_notes if n.category == "hiperkloremi"]
        assert klor and any("sodyuma göre göreceli fazla" in s for s in klor[0].lines)

    def test_buyuk_be_de_anlamli_bilesen_kaybolmaz(self):
        # Ağır ölçülmemiş anyon asidozu (BE ≈ −25) + hipoalbüminemi: albümin +2.5 mEq/L, BE'nin %10'undan
        # küçük ama anlamlı (≥ 2). Eskiden "minimal" sayılıp başlıktan düşüyordu.
        out = _analiz(ph=7.00, pco2=15, na=140, cl=100, lactate=1.0, albumin_gl=32.0)
        assert any(m.startswith("Albümin etkisi") for m in out.headline.contributing_mechanisms)
        for metin in out.headline.contributing_mechanisms:
            sayi = float(re.search(r"\(([−+-]?[\d.]+) mEq/L\)", metin).group(1).replace("−", "-"))
            assert abs(sayi) >= 2

    def test_konumlanma_tek_cumle(self):
        for metin in (C.UI_TEXTS["landing_description"], C.UI_TEXTS["disclaimer"]):
            assert "karar destek" not in metin.lower()
            assert "klinik destek" not in metin.lower()
        assert "klinik karar vermez" in C.UI_TEXTS["disclaimer"]

    def test_olu_kod_silindi(self):
        assert not hasattr(core, "interpret_lactate")
        assert not hasattr(C, "CONTRIBUTION_LABELS")
        assert not hasattr(C, "SID_INTERPRETATION")


class TestTooltipVeAdlar:
    def test_albumin_tooltipi_referans_notu(self):
        assert "laboratuvar" in C.PARAM_DEFINITIONS["anion_gap_corrected"]["long"].lower()

    def test_sig_tooltipi_kesin_hukum_vermez(self):
        tanim = C.PARAM_DEFINITIONS["sig"]
        assert "varlığını gösterir" not in tanim["short"] + tanim["long"]

    def test_duzeltilmis_ag_maskeleme_mantigi(self):
        # Maskeleme ham AG normal, düzeltilmiş AG yüksekken geçerlidir
        assert "Ham AG normal, düzeltilmiş AG yüksekse" in C.PARAM_DEFINITIONS["anion_gap_corrected"]["long"]

    def test_duzeltilmis_ag_normali_ag_ile_ayni(self):
        tanim = C.PARAM_DEFINITIONS["anion_gap_corrected"]
        assert "12-16" not in tanim["normal"] and "12–16" not in tanim["long"]
        assert tanim["normal"] == C.PARAM_DEFINITIONS["anion_gap"]["normal"]

    def test_sida_normali(self):
        tanim = C.PARAM_DEFINITIONS["sid_full"]
        assert tanim["normal"] == "≈ 40-42 mmol/L"
        assert "Primer metabolik" not in tanim["long"]

    def test_cl_na_normali_esikle_tutarli(self):
        tanim = C.PARAM_DEFINITIONS["cl_na_ratio"]
        assert str(C.CL_NA_RATIO_THRESHOLD) in tanim["normal"]
        assert "0.80" not in tanim["long"]

    def test_albumin_normali_formullerle_ayni(self):
        assert C.ALBUMIN_NORMAL_GL == 42.0
        assert C.ALBUMIN_NORMAL_GDL == 4.2

    def test_be_adi_standard_base_excess(self):
        assert "standard base excess" in core.calculate_be.__doc__.lower()
        assert not re.search(r"siggaard", core.calculate_be.__doc__, re.I)
