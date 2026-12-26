# test_kompanzasyon_formulleri.py
# Klinik denetim Adım 3: Winter için iki kademeli tolerans ve metabolik alkalozda beklenen pCO2.
#
# - Winter (Albert MS, Dell RB, Winters RW. Ann Intern Med 1967; PMID 6016545):
#   beklenen pCO2 = 1.5 × HCO3 + 8. Faruk'un kararı: fark ≤ 2 "uygun", 2–5 "sınırda", > 5 "ek
#   respiratuvar bozukluk". (Kaynaklar ±2 ile ±5 arasında: Sithole 2022 ±2, Kellum 2000 ±5.)
# - Metabolik alkaloz: beklenen pCO2 = 0.7 × (HCO3 − 24) + 40 ± 2
#   (Sithole N ve ark. Pan Afr Med J 2022; PMID 36060846).
# Girişler ölçülen HCO3 ile sabitlendi; testler yalnız formülü sınar.

import io
import contextlib

import pytest

from core import (
    StewartInput, analyze_stewart, CompensationStatus,
    calculate_expected_pco2_metabolic_alkalosis,
)


def _analiz(**degerler):
    with contextlib.redirect_stdout(io.StringIO()):
        out, _ = analyze_stewart(StewartInput(**degerler), mode="quick")
    return out


# Metabolik asidoz, HCO3 16 → Winter beklenen pCO2 = 1.5 × 16 + 8 = 32
_MET_ASIDOZ = dict(ph=7.25, na=140, cl=110, hco3=16.0, be=-10.0, lactate=1.0, albumin_gl=42.0)


class TestWinterIkiKademe:
    def test_fark_2_icinde_uygun(self):
        out = _analiz(pco2=33, **_MET_ASIDOZ)            # fark +1
        assert out.compensation_code == CompensationStatus.APPROPRIATE

    def test_fark_2_ile_5_arasi_yukari_sinirda(self):
        out = _analiz(pco2=35, **_MET_ASIDOZ)            # fark +3
        assert out.compensation_code == CompensationStatus.ADDED_RESP_ACIDOSIS_BORDERLINE
        assert "sınırda" in out.compensation_status.lower()

    def test_fark_tam_5_sinirda(self):
        out = _analiz(pco2=37, **_MET_ASIDOZ)            # fark +5
        assert out.compensation_code == CompensationStatus.ADDED_RESP_ACIDOSIS_BORDERLINE

    def test_fark_5_ustu_ek_respiratuvar_asidoz(self):
        out = _analiz(pco2=38, **_MET_ASIDOZ)            # fark +6
        assert out.compensation_code == CompensationStatus.ADDED_RESP_ACIDOSIS

    def test_fark_2_ile_5_arasi_asagi_sinirda(self):
        out = _analiz(pco2=29, **_MET_ASIDOZ)            # fark −3
        assert out.compensation_code == CompensationStatus.ADDED_RESP_ALKALOSIS_BORDERLINE

    def test_fark_5_alti_ek_respiratuvar_alkaloz(self):
        out = _analiz(pco2=25, **_MET_ASIDOZ)            # fark −7
        assert out.compensation_code == CompensationStatus.ADDED_RESP_ALKALOSIS

    def test_sinirda_kademe_baskin_bozuklugu_mikst_yapmaz(self):
        # "Olabilir" düzeyindeki bir bulgu baskın bozukluğu değiştirmez
        out = _analiz(pco2=35, **_MET_ASIDOZ)
        assert out.dominant_disorder != "mixed_disorder"
        assert "respiratory_acidosis" not in out.disorder_components

    def test_sinirda_kademede_pco2_satiri(self):
        out = _analiz(pco2=29, **_MET_ASIDOZ)
        assert any("sınır" in i for i in out.interpretations if i.startswith("pCO2"))


class TestMetabolikAlkalozBeklenenPco2:
    def test_formul(self):
        # 0.7 × (38 − 24) + 40 = 49.8
        assert calculate_expected_pco2_metabolic_alkalosis(38.0) == pytest.approx(50, abs=0.5)
        # 0.7 × (30 − 24) + 40 = 44.2
        assert calculate_expected_pco2_metabolic_alkalosis(30.0) == pytest.approx(44, abs=0.5)

    def test_fark_2_icinde_uygun_ve_metin_gercek_toleransi_soyler(self):
        out = _analiz(ph=7.50, pco2=51, na=138, cl=88, hco3=38.0, be=13.0, lactate=1.0, albumin_gl=42.0)
        assert out.compensation_code == CompensationStatus.APPROPRIATE
        assert "± 2" in out.compensation_details

    @pytest.mark.parametrize("pco2, kod", [
        # Beklenen 50. 2–5 arası "sınırda": kaynaklar payı ±2 ile ±5 arasında verir (Faruk, 2026-12-27)
        (44, CompensationStatus.ADDED_RESP_ALKALOSIS),
        (45, CompensationStatus.ADDED_RESP_ALKALOSIS_BORDERLINE),
        (47, CompensationStatus.ADDED_RESP_ALKALOSIS_BORDERLINE),
        (48, CompensationStatus.APPROPRIATE),
        (52, CompensationStatus.APPROPRIATE),
        (53, CompensationStatus.ADDED_RESP_ACIDOSIS_BORDERLINE),
        (55, CompensationStatus.ADDED_RESP_ACIDOSIS_BORDERLINE),
        (56, CompensationStatus.ADDED_RESP_ACIDOSIS),
    ])
    def test_kademeler(self, pco2, kod):
        out = _analiz(ph=7.50, pco2=pco2, na=138, cl=88, hco3=38.0, be=14.0, lactate=1.0, albumin_gl=42.0)
        assert out.compensation_code == kod
        if kod in (CompensationStatus.ADDED_RESP_ALKALOSIS_BORDERLINE, CompensationStatus.ADDED_RESP_ACIDOSIS_BORDERLINE):
            assert "sınırda" in out.compensation_details
            assert out.dominant_disorder != "mixed_disorder"
