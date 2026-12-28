# test_primer_bozukluk.py
# Klinik denetim Adım 2: primer bozukluk kararı, kompanse kronik respiratuvar bozukluklar,
# "kompansatuar" etiketinin yönü, baskın bozukluğun büyüklük sırası ve pCO2 yorum satırı.
#
# Kurallar (Faruk'un klinik kararı):
# - pH 7.35–7.45 içinde pCO2 ve BE aynı yönde anormalse primer bozukluk pH'ın 7.40'a göre
#   hangi tarafta olduğuna göre seçilir. Primer respiratuvar ise HCO3 kronik beklentiyle karşılaştırılır.
# - Kronik respiratuvar asidozda HCO3 her 10 mmHg için +4 (Sithole N ve ark. Pan Afr Med J 2022;
#   PMID 36060846: "4-5 mmol/L"); kronik respiratuvar alkalozda −5.
# Beklenen değerler HCO3 çözünürlüğü 0.0307 ile elle hesaplandı.

import io
import contextlib

import pytest

from core import StewartInput, analyze_stewart, CompensationStatus
from constants import SAMPLE_CASES

TAM_PANEL = dict(k=4.0, ca=1.2, mg=0.85, po4=1.0, albumin_gl=42.0, lactate=1.0)


def _analiz(mode="advanced", **degerler):
    with contextlib.redirect_stdout(io.StringIO()):
        out, _ = analyze_stewart(StewartInput(**degerler), mode=mode)
    return out


class TestKompanseKronikRespiratuvar:
    def test_kompanse_kronik_respiratuvar_asidoz_primer_respiratuvar(self):
        # Stabil KOAH: pH 7.36, pCO2 60 → HCO3 33.5; kronik beklenen 24 + 0.4 × 20 = 32 (±2) → uyumlu
        out = _analiz(ph=7.36, pco2=60, na=140, cl=96, **TAM_PANEL)
        assert out.compensation_code == CompensationStatus.PRIMARY_RESP_ACIDOSIS_CHRONIC
        assert out.headline.dominant_mechanism == "Primer respiratuvar asidoz ile uyumlu (kronik)"
        assert out.dominant_disorder == "respiratory_acidosis"

    def test_kompanse_kronik_respiratuvar_alkaloz_primer_respiratuvar(self):
        # pH 7.43, pCO2 26 → HCO3 17.1; kronik beklenen 24 − 0.5 × 14 = 17 → uyumlu
        out = _analiz(ph=7.43, pco2=26, na=140, cl=108, **TAM_PANEL)
        assert out.compensation_code == CompensationStatus.PRIMARY_RESP_ALKALOSIS_CHRONIC
        assert out.headline.dominant_mechanism == "Primer respiratuvar alkaloz ile uyumlu (kronik)"
        assert out.dominant_disorder == "respiratory_alkalosis"

    def test_kronik_katsayi_0_4(self):
        # pH 7.36, pCO2 60: beklenen kronik HCO3 = 24 + 0.4 × 20 = 32.0
        out = _analiz(ph=7.36, pco2=60, na=140, cl=96, **TAM_PANEL)
        assert out.expected_hco3 == pytest.approx(32.0)

    def test_kompanzasyonu_asan_hco3_eslik_eden_metabolik_alkaloz_notu(self):
        # pH 7.38, pCO2 55 → HCO3 32.2; kronik beklenen 30 → +2.2, toleransı aşıyor
        out = _analiz(ph=7.38, pco2=55, na=140, cl=94, **TAM_PANEL)
        assert out.compensation_code == CompensationStatus.PRIMARY_RESP_ACIDOSIS_CHRONIC
        assert "metabolik alkaloz" in out.compensation_details
        assert any("eşlik eden" in s.lower() for s in out.headline.significant_mechanisms)

    def test_ph_7_40_iki_yorum_birlikte(self):
        # pH tam 7.40, pCO2 55, BE belirgin pozitif: iki yorum da uyar
        out = _analiz(ph=7.40, pco2=55, na=140, cl=94, **TAM_PANEL)
        assert out.compensation_code == CompensationStatus.PRIMARY_RESP_ACIDOSIS_CHRONIC
        assert "ile de uyumlu" in out.compensation_details

    def test_alkali_tarafta_metabolik_alkaloz_primer_kalir(self):
        # pH 7.44 (> 7.40), pCO2 48, BE pozitif → primer metabolik alkaloz
        out = _analiz(ph=7.44, pco2=48, na=140, cl=94, **TAM_PANEL)
        assert out.compensation_code not in (
            CompensationStatus.PRIMARY_RESP_ACIDOSIS_ACUTE,
            CompensationStatus.PRIMARY_RESP_ACIDOSIS_SUBACUTE,
            CompensationStatus.PRIMARY_RESP_ACIDOSIS_CHRONIC,
        )
        assert out.dominant_disorder != "respiratory_acidosis"

    def test_primer_respiratuvarda_sid_cds_notlari_bastirilir(self):
        # Kronik respiratuvar asidozda yüksek SID kompanzasyondur; metabolik alkaloz notu çıkmamalı
        out = _analiz(ph=7.36, pco2=60, na=140, cl=94, **TAM_PANEL)
        assert "metabolik_alkaloz" not in [n.category for n in out.cds_notes]


class TestKompansatuarEtiketininYonu:
    def test_ayni_yondeki_metabolik_asidoz_kompansatuar_denmez(self):
        # Akut resp. asidoz + laktat 3.5 (BE −0.5): laktat asidoz yönlü, kompanzasyon olamaz
        out = _analiz(mode="quick", ph=7.28, pco2=55, na=140, cl=104, lactate=3.5, albumin_gl=42.0)
        assert out.headline.dominant_mechanism.startswith("Primer respiratuvar asidoz")
        assert not any(s.startswith("Sekonder/kompansatuar") for s in out.headline.significant_mechanisms)
        assert any(s.startswith("Eşlik eden") for s in out.headline.significant_mechanisms)

    def test_kompanzasyon_yonundeki_metabolik_alkaloz_kompansatuar(self):
        # Kronik resp. asidozda SID artışı (alkaloz yönü) beklenen kompanzasyondur
        out = _analiz(ph=7.36, pco2=60, na=140, cl=96, **TAM_PANEL)
        assert any(s.startswith("Sekonder/kompansatuar") for s in out.headline.significant_mechanisms)


class TestBaskinBozuklukBuyuklukSirasi:
    def test_dka_vakasinda_baskin_bozukluk_olculmemis_anyon(self):
        # DKA hazır vakası: kalan −11.8 > Na−Cl −4.0 > laktat −2.2 → baskın 'hagma'
        out = _analiz(mode="quick", **SAMPLE_CASES["dka"]["values"])
        assert out.dominant_disorder == "hagma"
        assert out.disorder_components[0] == "hagma"


class TestEkRespiratuvarBilesen:
    def test_metabolik_asidozda_normalin_ustundeki_pco2_kompanzasyon_olamaz(self):
        # BE −5 (metabolik asidoz), pCO2 55: Winter girilen HCO3 32 ile 56 bekliyor ama
        # metabolik asidozun kompanzasyonu pCO2'yi yükseltemez → ek respiratuvar asidoz
        out = _analiz(mode="quick", ph=7.38, pco2=55, na=140, cl=105, hco3=32.0, be=-5.0,
                      lactate=3.0, albumin_gl=25.0)
        assert out.compensation_code == CompensationStatus.ADDED_RESP_ACIDOSIS

    def test_metabolik_alkalozda_normalin_altindaki_pco2_kompanzasyon_olamaz(self):
        # BE +5 (metabolik alkaloz), pCO2 33; girilen HCO3 18 ile formül 0.7 × 18 + 20 = 32.6 bekler ve
        # "uygun" derdi. Metabolik alkalozun kompanzasyonu pCO2'yi düşüremez → ek respiratuvar alkaloz
        out = _analiz(mode="quick", ph=7.50, pco2=33, na=140, cl=96, hco3=18.0, be=5.0,
                      lactate=1.0, albumin_gl=42.0)
        assert out.compensation_code == CompensationStatus.ADDED_RESP_ALKALOSIS

    def test_metabolik_asidoz_ek_resp_alkaloz_baskin_metabolik_bilesen_listede(self):
        # pH 7.28, HCO3 18, BE −8, laktat 5.5: Winter 35, pCO2 28 (fark −7, sınırın ötesinde) → ek resp. alkaloz
        out = _analiz(mode="quick", ph=7.28, pco2=28, na=140, cl=100, hco3=18.0, be=-8.0,
                      lactate=5.5, albumin_gl=40.0)
        assert out.compensation_code == CompensationStatus.ADDED_RESP_ALKALOSIS
        assert out.dominant_disorder == "lactic_acidosis"
        assert "respiratory_alkalosis" in out.disorder_components


class TestPco2YorumSatiri:
    def test_uygun_kompanzasyonda_respiratuvar_alkaloz_yazilmaz(self):
        # DKA: kompanzasyon uygun; düşük pCO2 ayrı bir bozukluk gibi yazılmamalı
        out = _analiz(mode="quick", **SAMPLE_CASES["dka"]["values"])
        assert out.compensation_code == CompensationStatus.APPROPRIATE
        assert "pCO2: Respiratuvar alkaloz" not in out.interpretations
        assert any("beklenen kompanzasyon" in i for i in out.interpretations)


class TestNormalPhNormalBeAnormalPco2:
    """Kapanış denetimi B2 (Faruk'un kararı): pH ve BE normal, pCO2 anormalse primer respiratuvar süreç.
    Başlık, solunum satırı, baskın bozukluk ve yorum satırı aynı şeyi söyler."""

    def test_hipokapni_akut_respiratuvar_alkaloz(self):
        # pH 7.44, pCO2 33 → HCO3 22.2, BE −1.5; akut beklenen 24 − 0.2 × 7 = 22.6 → akut
        out = _analiz(mode="quick", ph=7.44, pco2=33, na=140, cl=102)
        assert out.compensation_code == CompensationStatus.PRIMARY_RESP_ALKALOSIS_ACUTE
        assert out.headline.dominant_mechanism == (
            "Primer respiratuvar alkaloz ile uyumlu (akut); anyon açığı da yüksek (15.8).")
        assert out.headline.respiratory_status != "Solunumsal bileşen normal"
        assert out.dominant_disorder == "respiratory_alkalosis"

    def test_hiperkapni_akut_respiratuvar_asidoz(self):
        # pH 7.36, pCO2 47 → HCO3 25.9, BE +1.2; akut beklenen 24 + 0.1 × 7 = 24.7 → akut (±2)
        out = _analiz(mode="quick", ph=7.36, pco2=47, na=140, cl=102)
        assert out.compensation_code == CompensationStatus.PRIMARY_RESP_ACIDOSIS_ACUTE
        assert out.headline.dominant_mechanism == "Primer respiratuvar asidoz ile uyumlu (akut)"
        assert out.dominant_disorder == "respiratory_acidosis"

    def test_tamamen_normal_degismez(self):
        out = _analiz(mode="quick", ph=7.40, pco2=40, na=140, cl=102)
        assert out.compensation_code == CompensationStatus.NONE
        assert out.dominant_disorder == "normal"
