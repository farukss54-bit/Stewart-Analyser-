# test_core.py
# Stewart Asit-Baz Analizi - Unit Tests
# pytest test_core.py -v

import pytest

from core import (
    StewartInput, analyze_stewart,
    calculate_hco3, calculate_be,
    calculate_sid_simple, calculate_sid_basic, calculate_sid_full,
    calculate_sig, interpret_sig_categorical,
    calculate_anion_gap, calculate_corrected_anion_gap, classify_anion_gap,
    generate_contribution_breakdown, generate_headline,
    generate_classic_comparison, generate_cds_notes,
    determine_dominant_disorder, validate_input,
    analyze_mechanisms, classify_contribution_level, interpret_sid_direction,
    determine_metabolic_dominance, CompensationStatus,
)
from constants import (
    SID_NORMAL_SIMPLE, SIG_THRESHOLD, CLINICAL_SIGNIFICANCE_THRESHOLD,
    LACTATE_THRESHOLD, SAMPLE_CASES
)


class TestBasicCalculations:
    def test_hco3_normal(self):
        assert 23 <= calculate_hco3(7.40, 40) <= 25
    
    def test_be_normal(self):
        assert -2 <= calculate_be(7.40, 24) <= 2
    
    def test_sid_simple(self):
        assert calculate_sid_simple(140, 102) == 38

    # CO2 çözünürlük katsayısı 0.0307 mmol/L/mmHg (37 °C), pK 6.1.
    # Kaynak: Rocktaeschel J ve ark. Crit Care 2003;7:R60 (PMID 12930557):
    # "The carbon dioxide solubility coefficient was 0.0307."
    def test_hco3_cozunurluk_katsayisi_normal_kan_gazi(self):
        # 0.0307 × 40 × 10^(7.40 − 6.1) = 24.50
        assert calculate_hco3(7.40, 40) == 24.5

    def test_hco3_cozunurluk_katsayisi_hiperkapni(self):
        # 0.0307 × 60 × 10^(7.30 − 6.1) = 29.19
        assert calculate_hco3(7.30, 60) == 29.2

    def test_normal_kan_gazinda_be_sifira_yakin(self):
        # pH 7.40 / pCO2 40'ta SBE ≈ 0 olmalı (0.03 ile −0.5 çıkıyordu)
        assert calculate_be(7.40, calculate_hco3(7.40, 40)) == 0.1


class TestSIDCalculations:
    def test_sid_basic_with_lactate(self):
        sid, status = calculate_sid_basic(140, 100, 2)
        assert sid == 38
        assert status == "measured"
    
    def test_sid_basic_no_lactate(self):
        sid, status = calculate_sid_basic(140, 100, None)
        assert sid is None
        assert status == "lactate_missing"
    
    def test_sid_full_complete(self):
        sid, status, missing = calculate_sid_full(140, 100, 4, 1.25, 0.5, 1)
        assert status == "complete"
        assert len(missing) == 0

    def test_sid_full_divalent_charge(self):
        # Ca ve Mg ×2 (mEq/L) ile hesaplanmalı
        # (140+4+1.25*2+0.85*2) - (100+1) = (140+4+2.5+1.7) - 101 = 47.2
        sid, status, missing = calculate_sid_full(140, 100, 4, 1.25, 0.85, 1)
        assert status == "complete"
        assert sid == 47.2

    def test_sid_full_ca_mg_doubled_vs_none(self):
        # Ca/Mg eklenince fark tam olarak 2*(ca+mg) olmalı
        sid_with, _, _ = calculate_sid_full(140, 100, 4, 1.0, 0.5, 1)
        sid_without, _, _ = calculate_sid_full(140, 100, 4, None, None, 1)
        assert round(sid_with - sid_without, 1) == 3.0   # 2*(1.0+0.5)


class TestSIGInterpretation:
    def test_sig_positive(self):
        interp = interpret_sig_categorical(5.0, kalan=22.0)
        assert "anyon" in interp.lower()
    
    def test_sig_negative(self):
        interp = interpret_sig_categorical(-3.0, kalan=8.0)
        assert "katyon" in interp.lower() or "nadir" in interp.lower()
    
    def test_sig_belirgin_anyon_yok(self):
        # SIG'in sabit normali yoktur; cümle "kalan" kademesinden gelir (Faruk, 2026-12-26)
        interp = interpret_sig_categorical(0.5, kalan=10.0)
        assert interp == "Belirgin ölçülmemiş anyon yok"


class TestAnionGapClassification:
    def test_classify_anion_gap_tiers(self):
        """Tek eşik (Faruk'un kararı, 2026-12-26): 15'in altı "yüksek değil", ≥ 15 yüksek; "sınırda" kademesi yok"""
        assert classify_anion_gap(8.0) == "not_high"
        assert classify_anion_gap(11.1) == "not_high"
        assert classify_anion_gap(14.9) == "not_high"
        assert classify_anion_gap(15.0) == "high"        # ≥15 sınırı
        assert classify_anion_gap(20.0) == "high"


class TestContributionBreakdown:
    def test_acidosis_contributors(self):
        contrib = generate_contribution_breakdown(
            sid_effect=-5, albumin_effect=0, lactate_effect=-3,
            residual_effect=-2, pco2=40, be=-10
        )
        assert len(contrib.acidosis_contributors) >= 2
    
    def test_alkalosis_contributors(self):
        contrib = generate_contribution_breakdown(
            sid_effect=0, albumin_effect=4, lactate_effect=0,
            residual_effect=0, pco2=40, be=4
        )
        assert len(contrib.alkalosis_contributors) >= 1
    
    def test_mixed_effects(self):
        contrib = generate_contribution_breakdown(
            sid_effect=-5, albumin_effect=4, lactate_effect=-2,
            residual_effect=0, pco2=40, be=-3
        )
        assert len(contrib.acidosis_contributors) > 0
        assert len(contrib.alkalosis_contributors) > 0
        assert "karşıt" in contrib.summary.lower()


class TestHeadlineGeneration:
    def test_mechanism_based_headline(self):
        """Test that headline is mechanism-based, not presence-based"""
        # Case: BE = -10, but SID effect is dominant
        from core import analyze_mechanisms, generate_headline, MechanismAnalysis
        
        mechanism = analyze_mechanisms(
            be=-10, sid_effect=-8, albumin_effect=2, lactate_effect=-2,
            residual_effect=-2, sig=None, pco2=30, compensation_status=CompensationStatus.NONE
        )
        
        headline = generate_headline(mechanism, 7.28, 30, -10)
        
        # Should identify SID as dominant (80% contribution), not lactate
        assert headline.dominant_mechanism.startswith("Hiperkloremik metabolik asidoz")
        assert "Laktik asidoz" not in headline.dominant_mechanism  # Should NOT label as "lactic acidosis"
    
    def test_lactate_contribution_levels(self):
        """Test lactate classification by contribution size"""
        from core import classify_contribution_level
        
        # <25% = contributing
        assert classify_contribution_level(20) == "contributing"
        # 25-50% = significant
        assert classify_contribution_level(35) == "significant"
        # >50% = dominant
        assert classify_contribution_level(60) == "dominant"


class TestMechanismAnalysis:
    def test_contribution_percent_calculation(self):
        """Test contribution percentage calculation"""
        from core import calculate_contribution_percent
        
        # SID effect -8 mEq/L out of BE -10 = 80%
        assert calculate_contribution_percent(-8, -10) == 80.0
        
        # Lactate -2 mEq/L out of BE -10 = 20%
        assert calculate_contribution_percent(-2, -10) == 20.0
    
    def test_sid_interpretation(self):
        """Test SID direction interpretation"""
        # Low SID = acidosis direction
        interp = interpret_sid_direction(32, "simple")
        assert "asidoz" in interp.lower()
        
        # High SID = alkalosis direction
        interp = interpret_sid_direction(46, "simple")
        assert "alkaloz" in interp.lower()
        
        # Normal SID = neutral
        interp = interpret_sid_direction(38, "simple")
        assert "normal" in interp.lower() or "nötr" in interp.lower()
    
    def test_mechanism_analysis_non_diagnostic(self):
        """Test that mechanism analysis uses non-diagnostic language"""
        mechanism = analyze_mechanisms(
            be=-10, sid_effect=-5, albumin_effect=0, lactate_effect=-3,
            residual_effect=-2, sig=3, pco2=30, compensation_status=CompensationStatus.NONE
        )
        
        # Should NOT contain diagnostic terms like "ketoasidoz"
        assert "ketoasidoz" not in mechanism.pattern_description.lower()
        
        # Should contain physiology-focused language
        if mechanism.dominant_mechanism:
            assert "hiperkloremik metabolik asidoz" == mechanism.dominant_mechanism.description.lower()

    def test_lactate_dominance_by_contribution(self):
        """Lactate dominance should be percentage-based, not presence-based"""
        mechanism = analyze_mechanisms(
            be=-12, sid_effect=-3, albumin_effect=0, lactate_effect=-7,
            residual_effect=-1, sig=6, pco2=30, compensation_status=CompensationStatus.NONE
        )

        assert mechanism.dominant_mechanism is not None
        assert "laktat" in mechanism.dominant_mechanism.description.lower()
        assert mechanism.dominant_mechanism.level == "dominant"

    def test_lactate_only_contributing_when_small(self):
        """Small lactate effect should not become dominant just by presence"""
        mechanism = analyze_mechanisms(
            # Klinik denetim Adım 8b (4a): laktat mekanizması laktat > 2 mmol/L'de sayılır; 2.0 eşik değeridir,
            # bu yüzden "küçük ama anlamlı" laktat örneği 3.0 alındı
            be=-12, sid_effect=-8, albumin_effect=0, lactate_effect=-3,
            residual_effect=-1, sig=4, pco2=28, compensation_status=CompensationStatus.NONE
        )

        assert mechanism.dominant_mechanism is not None
        assert "sid" in mechanism.dominant_mechanism.description.lower()
        lactate_mech = [m for m in mechanism.all_mechanisms if "laktat" in m.name.lower()][0]
        assert lactate_mech.level in ("contributing", "significant")

    def test_single_source_unmeasured_anion_dominance(self):
        mechanism = analyze_mechanisms(
            be=-14, sid_effect=-2, albumin_effect=0, lactate_effect=-1,
            residual_effect=-9, sig=8, pco2=32, compensation_status=CompensationStatus.NONE
        )

        assert mechanism.dominant_mechanism is not None
        assert mechanism.dominant_mechanism.identifier == "unmeasured"
        assert "laktat" not in mechanism.dominant_mechanism.description.lower()

    def test_true_lactic_acidosis_dominant(self):
        mechanism = analyze_mechanisms(
            be=-18, sid_effect=-3, albumin_effect=0, lactate_effect=-12,
            residual_effect=-2, sig=10, pco2=28, compensation_status=CompensationStatus.NONE
        )

        assert mechanism.dominant_mechanism is not None
        assert mechanism.dominant_mechanism.identifier == "lactate"

    def test_hyperchloremic_dominance(self):
        mechanism = analyze_mechanisms(
            be=-10, sid_effect=-8, albumin_effect=0, lactate_effect=-1,
            residual_effect=-1, sig=2, pco2=40, compensation_status=CompensationStatus.NONE
        )

        assert mechanism.dominant_mechanism is not None
        assert mechanism.dominant_mechanism.identifier == "sid"

    def test_masked_acidosis_flag_present(self):
        dominance = determine_metabolic_dominance(
            {
                "be": -2.5,
                "sig": 6,
                "mechanisms": [
                    {"identifier": "sid", "name": "SID etkisi", "description": "SID etkisi", "effect": -6, "direction": "acidosis"},
                    {"identifier": "albumin", "name": "Albümin", "description": "Albümin", "effect": 4, "direction": "alkalosis"},
                ],
            },
            [],
        )

        assert "masked_acidosis_risk" in dominance.pattern_flags

    def test_non_acidotic_be_avoids_acidosis_dominance(self):
        dominance = determine_metabolic_dominance(
            {
                "be": 1.0,
                "sig": None,
                "mechanisms": [
                    {"identifier": "sid", "name": "SID etkisi", "description": "SID", "effect": -4, "direction": "acidosis"},
                    {"identifier": "albumin", "name": "Albümin", "description": "Albümin", "effect": 3.5, "direction": "alkalosis"},
                ],
            },
            [],
        )

        assert dominance.dominant is None or dominance.dominant.direction != "acidosis"


class TestClassicComparison:
    def test_sid_low_hco3_normal(self):
        comparison = generate_classic_comparison(
            hco3=24, be=0, sid_effect=-5, albumin_gl=40,
            albumin_effect=0, anion_gap=12, anion_gap_corrected=12, sig=0
        )
        assert len(comparison.differences) > 0
    
    def test_albumin_masking(self):
        comparison = generate_classic_comparison(
            hco3=22, be=-2, sid_effect=-3, albumin_gl=25,
            albumin_effect=4, anion_gap=12, anion_gap_corrected=16, sig=2
        )
        assert len(comparison.missed_by_classic) > 0

    def test_ag_vs_sig_uses_classification_threshold(self):
        # AG açıkça normal (<15) + SIG yüksek → fark çıkmalı
        comp = generate_classic_comparison(
            hco3=20, be=-6, sid_effect=-1, albumin_gl=40,
            albumin_effect=0, anion_gap=10, anion_gap_corrected=10, sig=5
        )
        assert any("AG normal" in m for m in comp.missed_by_classic)

        # AG zaten "yüksek" sınıfında (≥15) → fark ÇIKMAMALI
        comp2 = generate_classic_comparison(
            hco3=20, be=-6, sid_effect=-1, albumin_gl=40,
            albumin_effect=0, anion_gap=15.5, anion_gap_corrected=15.5, sig=5
        )
        assert not any("AG normal" in m for m in comp2.missed_by_classic)


class TestCDSNotes:
    @staticmethod
    def _kategoriler(**degisen):
        girdi = dict(ph=7.30, pco2=34, be=-6, hco3=18, na=140, k=None, lactate=1, albumin_gl=42,
                     sid_effect=-6, albumin_effect=0, ag=14, ag_corrected=14,
                     comp_code=CompensationStatus.APPROPRIATE)
        return [n.category for n in generate_cds_notes(**{**girdi, **degisen})]

    def test_sid_low_note(self):
        assert "hiperkloremi" in self._kategoriler()

    def test_albumin_low_note(self):
        assert "albumin" in self._kategoriler(albumin_gl=25, albumin_effect=4)

    def test_masking_pattern_note(self):
        # Normal pH, BE ve HCO3 + yüksek düzeltilmiş anyon açığı = gizli asidoz
        assert "gizli_asidoz" in self._kategoriler(
            ph=7.39, pco2=38, be=-1.7, hco3=22.7, sid_effect=2, albumin_gl=22, albumin_effect=5,
            ag=17.3, ag_corrected=22.3, comp_code=CompensationStatus.NONE)


class TestSampleCases:
    def test_all_cases_valid(self):
        for case_id, case in SAMPLE_CASES.items():
            inp = StewartInput(
                ph=case["values"]["ph"],
                pco2=case["values"]["pco2"],
                na=case["values"]["na"],
                cl=case["values"]["cl"],
                k=case["values"].get("k"),
                lactate=case["values"].get("lactate"),
                albumin_gl=case["values"].get("albumin_gl"),
                be=case["values"].get("be")
            )
            out, val = analyze_stewart(inp, "quick")
            assert val.is_valid, f"Case {case_id} failed validation"
    
    def test_sepsis_case_has_masking(self):
        case = SAMPLE_CASES["sepsis_hipoalb"]
        inp = StewartInput(
            ph=case["values"]["ph"], pco2=case["values"]["pco2"],
            na=case["values"]["na"], cl=case["values"]["cl"],
            lactate=case["values"].get("lactate"),
            albumin_gl=case["values"].get("albumin_gl"),
            be=case["values"].get("be")
        )
        out, _ = analyze_stewart(inp, "quick")
        # Hipoalbüminemi etkisi olmalı
        assert out.albumin_effect is not None
        assert out.albumin_effect > CLINICAL_SIGNIFICANCE_THRESHOLD


class TestClinicalPatterns:
    def test_hyperchloremic_acidosis_mechanism(self):
        inp = StewartInput(ph=7.32, pco2=38, na=140, cl=118, lactate=1.0, albumin_gl=40)
        out, val = analyze_stewart(inp, "quick")
        assert val.is_valid
        assert out.mechanism_analysis.dominant_mechanism is not None
        assert "sid" in out.mechanism_analysis.dominant_mechanism.description.lower()

    def test_missing_ca_mg_flags_approximate(self):
        inp = StewartInput(ph=7.25, pco2=30, na=140, cl=100, lactate=6.0, albumin_gl=18)
        out, val = analyze_stewart(inp, "advanced")
        assert val.is_valid
        assert any("Ca²⁺, Mg²⁺" in w and "yaklaşık hesaplandı" in w for w in out.soft_warnings)
        assert "SID_FULL_APPROXIMATE" in out.flags


class TestFullAnalysis:
    def test_normal_case(self):
        inp = StewartInput(ph=7.40, pco2=40, na=140, cl=102, lactate=1, albumin_gl=40)
        out, val = analyze_stewart(inp, "quick")
        assert val.is_valid
        assert out.headline.dominant_mechanism == "Normal asit-baz dengesi"
    
    def test_contributions_present(self):
        inp = StewartInput(ph=7.30, pco2=30, na=138, cl=110, lactate=3, albumin_gl=25)
        out, val = analyze_stewart(inp, "quick")
        assert out.contribution is not None
        assert out.contribution.net_metabolic != 0
    
    def test_cds_notes_generated(self):
        inp = StewartInput(ph=7.28, pco2=28, na=140, cl=115, lactate=2, albumin_gl=30)
        out, val = analyze_stewart(inp, "quick")
        assert len(out.cds_notes) > 0
    
    def test_classic_comparison_generated(self):
        inp = StewartInput(ph=7.38, pco2=38, na=140, cl=108, lactate=2, albumin_gl=25)
        out, val = analyze_stewart(inp, "quick")
        assert out.classic_comparison is not None


class TestValidation:
    def test_invalid_ph(self):
        inp = StewartInput(ph=6.2, pco2=40, na=140, cl=100)
        val = validate_input(inp)
        assert not val.is_valid
    
    def test_valid_with_optional_missing(self):
        inp = StewartInput(ph=7.40, pco2=40, na=140, cl=100)
        val = validate_input(inp)
        assert val.is_valid


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
