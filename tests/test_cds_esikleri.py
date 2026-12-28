# test_cds_esikleri.py
# Klinik denetim Adım 5: CDS eşikleri ve maskeleme metinleri (K9, Cl/Na, K12).
#
# Faruk'un klinik kararları:
# - Na−Cl etkisi normal 38'e göre hesaplanır (Story DA ve ark. Br J Anaesth 2004, PMID 14665553:
#   "sodium-chloride effect = [Na+]-[Cl-]-38"); klor notu yalnız BE bozukluğu da gösteriyorsa çıkar.
#   Eski "Na−Cl < 36 / > 40" ve "Cl/Na > 0.79" notları kaldırıldı (Faruk, 2026-12-26).
# - "Karşıt etkiler" ve "albümin maskeleme" mesajları yalnız anlamlı (≥ 2 mEq/L) etkilerde.
# - BE normalken karşıt yönde en az iki anlamlı ölçülen bileşen varsa başlık "Normal asit-baz dengesi" demez.

import io
import contextlib

import pytest

from core import StewartInput, analyze_stewart


def _analiz(**degerler):
    with contextlib.redirect_stdout(io.StringIO()):
        out, _ = analyze_stewart(StewartInput(**degerler), mode="quick")
    return out


def _cds(out):
    return [n.category for n in out.cds_notes]


class TestNaClEsigi:
    def test_na_cl_37_not_cikarmaz(self):
        out = _analiz(ph=7.40, pco2=40, na=140, cl=103, lactate=1.0, albumin_gl=42.0)
        assert _cds(out) == []

    def test_na_cl_35_dusuk_notu(self):
        out = _analiz(ph=7.36, pco2=38, na=140, cl=105, lactate=1.0, albumin_gl=42.0)
        assert "hiperkloremi" in _cds(out)

    def test_na_cl_42_yuksek_notu(self):
        out = _analiz(ph=7.44, pco2=42, na=140, cl=98, lactate=1.0, albumin_gl=42.0)
        assert "metabolik_alkaloz" in _cds(out)


class TestClNaOrani:
    def test_normal_oran_not_cikarmaz(self):
        # 106 / 140 = 0.757
        out = _analiz(ph=7.40, pco2=40, na=140, cl=106, lactate=1.0, albumin_gl=42.0)
        assert _cds(out) == []

    def test_yuksek_oran_notu(self):
        # 112 / 140 = 0.80
        out = _analiz(ph=7.30, pco2=33, na=140, cl=112, lactate=1.0, albumin_gl=42.0)
        assert "hiperkloremi" in _cds(out)


class TestMaskelemeMesajlari:
    def test_kucuk_karsit_etkiler_maskeleme_sayilmaz(self):
        # Albümin etkisi +0.3, Na−Cl etkisi −1.0
        out = _analiz(ph=7.40, pco2=40, na=140, cl=103, lactate=1.0, albumin_gl=41.0)
        assert "Karşıt etkiler birbirini maskelemiş olabilir" not in out.classic_comparison.missed_by_classic

    def test_anlamli_karsit_etkiler_maskeleme(self):
        # Na−Cl etkisi −8, albümin etkisi +5.5, BE ≈ 0
        out = _analiz(ph=7.40, pco2=40, na=140, cl=110, lactate=1.0, albumin_gl=20.0)
        assert "Karşıt etkiler birbirini maskelemiş olabilir" in out.classic_comparison.missed_by_classic

    def test_asidoz_yoksa_albumin_maskeleme_denmez(self):
        # Hipoalbüminemi (etki +3) var ama Na−Cl normal ve BE ≈ 0: maskelenen bir asidoz yok
        out = _analiz(ph=7.42, pco2=40, na=140, cl=102, lactate=1.0, albumin_gl=30.0)
        assert "Hipoalbüminemi maskeleme etkisi" not in out.classic_comparison.missed_by_classic

    def test_asidoz_varken_albumin_maskeleme(self):
        out = _analiz(ph=7.40, pco2=40, na=140, cl=110, lactate=1.0, albumin_gl=20.0)
        assert "Hipoalbüminemi maskeleme etkisi" in out.classic_comparison.missed_by_classic


class TestMaskelenmisBaslik:
    def test_karsit_bilesenler_varken_baslik_normal_demez(self):
        out = _analiz(ph=7.40, pco2=40, na=140, cl=110, lactate=1.0, albumin_gl=20.0)
        assert out.headline.dominant_mechanism == (
            "pH ve BE normal; klor sodyuma göre yüksek (Na − Cl 30), klinikle birlikte değerlendirilmeli.")
        # Karşıt etkiler başlıktan indi, mekanizma listesinde görünmeye devam eder
        assert {m.identifier: m.effect_meq for m in out.mechanism_analysis.all_mechanisms} == {
            "sid": pytest.approx(-8.0), "albumin": pytest.approx(5.5, abs=0.05)}

    def test_gercekten_normalde_baslik_normal(self):
        out = _analiz(ph=7.40, pco2=40, na=140, cl=102, lactate=0.8, albumin_gl=42.0)
        assert out.headline.dominant_mechanism == "Normal asit-baz dengesi"
