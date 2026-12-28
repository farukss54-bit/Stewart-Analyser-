"""
Başlık cümlesi, klasik karşılaştırma kapanışı ve hızlı moddaki SID uyarısı (Faruk kararları, 2026-11-06).

- Başlıkta yüzde yok; etkiler alttaki çubuklarla aynı birimde (mEq/L) yazılır.
- Baz açığının en büyük payı açıklanamayan kalan ise başlık bunu söyler (temkinli dille).
- Klasik karşılaştırmanın "Stewart ortaya çıkardı" kapanış cümlesi yazılmaz.
- Hızlı modda "SID_full yaklaşık" teknik uyarısı yerine yönlendirici cümle çıkar; gelişmiş modda eksikler tek cümlede sayılır.
"""

import pytest

from constants import SAMPLE_CASES
from core import StewartInput, analyze_stewart

EKSI = "−"


def _case_input(case_id: str) -> StewartInput:
    v = SAMPLE_CASES[case_id]["values"]
    return StewartInput(
        ph=v["ph"], pco2=v["pco2"], na=v["na"], cl=v["cl"], k=v.get("k"),
        lactate=v.get("lactate"), albumin_gl=v.get("albumin_gl"), be=v.get("be"),
    )


def _all_headline_texts(out) -> list[str]:
    h = out.headline
    return [h.dominant_mechanism, *h.significant_mechanisms, *h.contributing_mechanisms]


class TestSinirdaPhLaktat:
    """pH sınır dışındayken laktat yüksekse sınırda pH başlığı laktatı söyler (Faruk'un onayı, 2026-12-27)."""

    SON = "solunumsal ve metabolik bileşenler tek başına sınırı aşmıyor."

    @staticmethod
    def _baslik(ph, pco2, cl=104, lactate=None):
        out, dogrulama = analyze_stewart(StewartInput(
            ph=ph, pco2=pco2, na=140, cl=cl, lactate=lactate, albumin_gl=42.0), "quick")
        assert dogrulama.is_valid
        return out.headline.dominant_mechanism

    @pytest.mark.parametrize("lactate,beklenen", [
        (None, f"Hafif alkalemi; {SON}"),
        (2.2, "Hafif alkalemi; laktat hafif yüksek (2.2 mmol/L), tekrarlanmalı."),
        (5, "Laktat yüksek (5 mmol/L); hafif alkalemi eşlik ediyor."),
    ])
    def test_alkalemi(self, lactate, beklenen):
        assert self._baslik(7.46, 36, lactate=lactate) == beklenen

    @pytest.mark.parametrize("lactate,beklenen", [
        (None, f"Hafif asidemi; {SON}"),
        (2.2, "Hafif asidemi; laktat hafif yüksek (2.2 mmol/L), tekrarlanmalı."),
        (5, "Laktat yüksek (5 mmol/L); hafif asidemi eşlik ediyor."),
    ])
    def test_asidemi(self, lactate, beklenen):
        assert self._baslik(7.34, 44, lactate=lactate) == beklenen

    def test_normal_pH_degismez(self):
        assert self._baslik(7.40, 40, cl=102, lactate=5) == (
            "pH ve BE normal, ancak laktat yüksek (5 mmol/L); asidoz maskelenmiş olabilir")


class TestHeadlineUsesMeqNotPercent:
    DESIGN_EXAMPLE = StewartInput(ph=7.30, pco2=31, na=141, cl=114, lactate=2.8, albumin_gl=25)

    def test_design_example_headline(self):
        out, _ = analyze_stewart(self.DESIGN_EXAMPLE, "quick")
        assert out.headline.dominant_mechanism == f"Hiperkloremik metabolik asidoz ({EKSI}11.0 mEq/L)"
        assert out.headline.significant_mechanisms == ["Zayıf asit azalması (hipoalbüminemi) etkisi (+4.2 mEq/L)"]
        assert out.headline.contributing_mechanisms == [f"Laktat aracılı etki ({EKSI}2.8 mEq/L)"]

    @pytest.mark.parametrize("case_id", list(SAMPLE_CASES))
    def test_no_percent_in_any_sample_case_headline(self, case_id):
        out, _ = analyze_stewart(_case_input(case_id), "quick")
        assert not any("%" in t for t in _all_headline_texts(out))

    def test_alkalosis_effect_is_signed(self):
        out, _ = analyze_stewart(_case_input("vomiting"), "quick")
        assert "(+12.0 mEq/L)" in out.headline.dominant_mechanism

    def test_normal_case_is_unchanged(self):
        out, _ = analyze_stewart(_case_input("normal"), "quick")
        assert out.headline.dominant_mechanism == "Normal asit-baz dengesi"


class TestLargestShareIsTheResidual:
    def test_dka_case_headline_is_the_approved_sentence(self):
        out, _ = analyze_stewart(_case_input("dka"), "quick")
        assert out.headline.dominant_mechanism == (
            "Yüksek anyon açıklı metabolik asidoz ile uyumlu; "
            f"ölçülmemiş anyonlar baskın ({EKSI}12.0 mEq/L)."
        )

    def test_headline_never_states_a_diagnosis(self):
        out, _ = analyze_stewart(_case_input("dka"), "quick")
        text = " ".join(_all_headline_texts(out) + [out.headline.pattern_note]).lower()
        assert "ketoasidoz" not in text and "dka" not in text

    def test_conflicting_pattern_sentence_is_dropped(self):
        """Başlık artığı söylerken "hiperkloremik güçlü iyon" paterni çelişirdi."""
        out, _ = analyze_stewart(_case_input("dka"), "quick")
        assert "Patern" not in out.headline.pattern_note

    def test_masking_note_is_kept(self):
        out, _ = analyze_stewart(_case_input("lactic_acidosis"), "quick")
        assert out.headline.pattern_note == "Karşıt yönlü metabolik etkiler birbirini kısmen maskeleyebilir."

    def test_displaced_dominant_mechanism_moves_to_significant(self):
        """Laktik asidoz vakasında laktat (−8.5) başlıktan düşmemeli, anlamlı mekanizmalara taşınmalı."""
        out, _ = analyze_stewart(_case_input("lactic_acidosis"), "quick")
        assert out.headline.dominant_mechanism.startswith("Yüksek anyon açıklı metabolik asidoz ile uyumlu")
        assert any("Laktat" in t and f"{EKSI}8.5 mEq/L" in t for t in out.headline.significant_mechanisms)

    def test_opposing_effect_is_not_a_share(self):
        """Albümin +4.2 baz yönünde; baz açığının payı sayılmaz, başlık SID'i söyler."""
        out, _ = analyze_stewart(TestHeadlineUsesMeqNotPercent.DESIGN_EXAMPLE, "quick")
        assert "en büyük payı" not in out.headline.dominant_mechanism

    def test_missing_lactate_names_the_missing_value_instead_of_unmeasured_anions(self):
        """Laktat girilmediyse kalan onun payını da içerir: "ölçülmemiş anyon" denmez."""
        inp = StewartInput(ph=7.30, pco2=31, na=140, cl=104, albumin_gl=40, be=-10)
        out, _ = analyze_stewart(inp, "quick")
        assert out.headline.dominant_mechanism.endswith(
            "girilmeyen laktat etkisini de içerir; anyon açığı da yüksek (21.4).")
        assert "ölçülmemiş" not in out.headline.dominant_mechanism

    def test_both_missing_are_named(self):
        inp = StewartInput(ph=7.30, pco2=31, na=140, cl=104, be=-10)
        out, _ = analyze_stewart(inp, "quick")
        assert "girilmeyen laktat ve albümin etkisini de içerir" in out.headline.dominant_mechanism

    def test_base_excess_wording_for_alkalosis(self):
        inp = StewartInput(ph=7.52, pco2=40, na=140, cl=104, lactate=1.0, albumin_gl=40, be=10)
        out, _ = analyze_stewart(inp, "quick")
        assert out.headline.dominant_mechanism == "Metabolik alkaloz ile uyumlu (BE +10.0 mEq/L)."
        assert "laboratuvar ve hesap farkından kaynaklanabilir" in out.headline.pattern_note

    def test_alkalosis_note_names_known_contributors(self):
        """Hafif diüretik alkalozu: bilinen paylar ve kalan fark başlığın altında söylenir."""
        inp = StewartInput(ph=7.46, pco2=43, na=138, cl=97, lactate=1.0, albumin_gl=38)
        out, _ = analyze_stewart(inp, "quick")
        assert out.headline.dominant_mechanism == "Metabolik alkaloz ile uyumlu (BE +6.2 mEq/L)."
        assert out.headline.pattern_note == (
            "Klor düşüklüğü ve düşük albümin bunun bir kısmını açıklıyor. "
            "Kalan fark (+3.2 mEq/L) laboratuvar ve hesap farkından kaynaklanabilir."
        )

    def test_mechanism_analysis_itself_is_unchanged(self):
        """Yalnızca başlık metni değişir; mekanizma listesi ve etkiler aynı kalır."""
        out, _ = analyze_stewart(_case_input("dka"), "quick")
        assert out.residual_effect == pytest.approx(-12.0)  # vaka BE −18.2 (Adım 10: hesaplanan BE)
        # Klinik denetim Adım 4 (K3): laktat ≥ 2 olsa da ölçülmemiş bileşen listede kalır
        assert {m.identifier for m in out.mechanism_analysis.all_mechanisms} == {"sid", "lactate", "unmeasured"}


class TestClassicComparisonClosing:
    def test_no_closing_sentence_when_differences_exist(self):
        out, _ = analyze_stewart(_case_input("sepsis_hipoalb"), "quick")
        assert out.classic_comparison.differences
        assert out.classic_comparison.stewart_advantage == ""

    def test_neutral_sentence_stays_when_there_is_no_difference(self):
        out, _ = analyze_stewart(_case_input("normal"), "quick")
        assert not out.classic_comparison.differences
        assert out.classic_comparison.stewart_advantage == "Bu vakada klasik ve Stewart yaklaşımları benzer sonuç veriyor."


class TestQuickModeSidWarning:
    def test_quick_mode_uses_the_friendly_sentence(self):
        inp = StewartInput(ph=7.30, pco2=31, na=141, cl=114, lactate=2.8, albumin_gl=25)
        out, _ = analyze_stewart(inp, "quick")
        assert "K⁺, Ca²⁺ ve Mg²⁺ girilmedi; ileri analiz için Gelişmiş mod gerekir." in out.warnings
        assert not any("SID_full yaklaşık" in w for w in out.warnings)
        assert "SID_FULL_APPROXIMATE" in out.flags

    def test_only_the_missing_ions_are_named(self):
        inp = StewartInput(ph=7.30, pco2=31, na=141, cl=114, k=4.1, lactate=2.8, albumin_gl=25)
        out, _ = analyze_stewart(inp, "quick")
        assert "Ca²⁺ ve Mg²⁺ girilmedi; ileri analiz için Gelişmiş mod gerekir." in out.warnings

    def test_advanced_mode_lists_missing_ions_in_one_sentence(self):
        inp = StewartInput(ph=7.30, pco2=31, na=141, cl=114, lactate=2.8, albumin_gl=25)
        out, _ = analyze_stewart(inp, "advanced")
        assert "Tam ve etkin SID, K⁺, Ca²⁺, Mg²⁺ ve fosfat olmadan yaklaşık hesaplandı." in out.soft_warnings
        assert not any("Gelişmiş mod gerekir" in w for w in out.warnings)


class TestResidualLabelWithMissingInputs:
    """Kapanış denetimi B1: girilmeyen laktat/albümin varken kalan "ölçülmemiş anyon" diye etiketlenmez."""

    def test_missing_lactate_and_albumin_named_in_significant_mechanisms(self):
        out, _ = analyze_stewart(StewartInput(ph=7.25, pco2=28, na=140, cl=110), "quick")
        texts = out.headline.significant_mechanisms + out.headline.contributing_mechanisms
        kalan = [t for t in texts if t.startswith("Kalan etki")]
        assert kalan and "girilmeyen laktat ve albümin etkisini de içerir" in kalan[0]
        assert not any("ölçülmemiş anyon" in t for t in texts)

    def test_full_inputs_keep_unmeasured_anion_wording(self):
        out, _ = analyze_stewart(_case_input("renal_failure"), "quick")
        assert any("ölçülmemiş anyon birikimi" in t for t in out.headline.significant_mechanisms)


class TestAnionGapTextsMatchThresholds:
    """Kapanış denetimi B4 ve B5: öğretim notu ve yardım metni, uygulanan AG sınıflamasıyla aynı şeyi söyler."""

    def test_nacl_case_anion_gap_is_normal_as_its_note_says(self):
        from core import classify_anion_gap
        out, _ = analyze_stewart(_case_input("nacl_infusion"), "advanced")
        assert "Normal anyon gap" in SAMPLE_CASES["nacl_infusion"]["teaching_point"]
        assert classify_anion_gap(out.anion_gap) == "not_high"

    def test_healthy_person_is_not_flagged(self):
        """Na-Cl 38 normaliyle beklenen AG ~13.5; sağlıklı kişide AG için uyarı simgesi çıkmaz."""
        from ui_components import _get_anion_gap_status
        out, _ = analyze_stewart(_case_input("normal"), "advanced")
        assert out.anion_gap == 13.5
        simge, metin = _get_anion_gap_status(out.anion_gap)
        assert simge == "🟢" and "Yüksek değil" in metin
        assert _get_anion_gap_status(15.0) == ("🔴⬆", "Yüksek (≥ 15); ileri değerlendirme gerekir")


class TestSinirdaPh:
    """pH normal dışıyken pCO2 ve BE tek başına sınırı aşmıyorsa başlık "Normal" demez (Faruk, 2026-12-26)."""

    SON = "solunumsal ve metabolik bileşenler tek başına sınırı aşmıyor."

    @staticmethod
    def _baslik(**kw) -> str:
        girdi = dict(na=140, cl=103, lactate=1.0, albumin_gl=42.0)
        out, _ = analyze_stewart(StewartInput(**{**girdi, **kw}), "advanced")
        return out.headline.dominant_mechanism

    def test_hafif_asidemi(self):
        assert self._baslik(ph=7.34, pco2=45) == f"Hafif asidemi; {self.SON}"

    def test_hafif_alkalemi(self):
        assert self._baslik(ph=7.46, pco2=35.5) == f"Hafif alkalemi; {self.SON}"

    @pytest.mark.parametrize("be", [2.0, -2.0])
    def test_be_tam_sinirda_da_normal_denmez(self, be):
        assert "Normal" not in self._baslik(ph=7.34, pco2=45, be=be)

    @pytest.mark.parametrize("ph,pco2", [(7.35, 44), (7.40, 40), (7.45, 36)])
    def test_ph_normalse_normal_kalir(self, ph, pco2):
        assert self._baslik(ph=ph, pco2=pco2) == "Normal asit-baz dengesi"

    UYUSMUYOR = "girilen BE, pH ve pCO₂ ile uyuşmuyor, değerleri kontrol edin."

    @pytest.mark.parametrize("ph,pco2,be,ad", [
        (7.10, 40, 0.0, "Asidemi"),   # olması gereken BE −15.4; eskiden "Hafif asidemi"
        (7.10, 25, 0.0, "Asidemi"),   # DKA benzeri; eskiden "Normal metabolik durum"
        (7.55, 40, 0.0, "Alkalemi"),
    ])
    def test_be_uyusmuyorsa_baslik_uyarir(self, ph, pco2, be, ad):
        assert self._baslik(ph=ph, pco2=pco2, be=be) == f"{ad}; {self.UYUSMUYOR}"

    @pytest.mark.parametrize("pco2,be", [
        (25, 0.0),    # eskiden "hipoalbüminemi etkisi (+5.5)"
        (40, 0.0),    # eskiden "BE normal görünüyor; ... birbirini dengeliyor"
        (25, 20.0),   # işaret hatası: olması gereken −20
    ])
    def test_uyari_diger_metabolik_basliklarin_da_yerine_gecer(self, pco2, be):
        out, _ = analyze_stewart(StewartInput(
            ph=7.10, pco2=pco2, na=140, cl=112, lactate=1.0, albumin_gl=20.0, be=be), "advanced")
        assert _all_headline_texts(out) == [f"Asidemi; {self.UYUSMUYOR}"]
        assert out.headline.pattern_note == ""

    def test_agir_asidozda_dogru_cihaz_be_si_yorumu_engellemez(self):
        # Ağır asidozda cihazın BE'si (tam kan BE'si) hesaplanan −19.6'dan 2'den çok sapabilir;
        # girilen değer bozukluğu gösterdiği için metabolik yorum sürer
        baslik = self._baslik(ph=7.10, pco2=25, lactate=10.0, be=-22.0)
        assert "uyuşmuyor" not in baslik and "Normal" not in baslik

    def test_primer_respiratuvar_baslik_degismez(self):
        assert self._baslik(ph=7.10, pco2=60, be=0.0).startswith("Primer respiratuvar asidoz")

    def test_bd_olarak_girilen_be_de_denetlenir(self):
        assert self._baslik(ph=7.10, pco2=40, be=0.5, is_be_base_deficit=True) == f"Asidemi; {self.UYUSMUYOR}"

    def test_kucuk_be_farki_uyarmaz(self):
        # Hesaplanan −1.2; fark 1.2 ≤ 2 (formül farkı düzeyinde)
        assert self._baslik(ph=7.34, pco2=45, be=0.0) == f"Hafif asidemi; {self.SON}"

    def test_be_girilmediyse_uyarmaz(self):
        assert "uyuşmuyor" not in self._baslik(ph=7.10, pco2=25)

    def test_ag_help_text_uses_applied_thresholds(self):
        from constants import PARAM_DEFINITIONS, AG_HIGH_THRESHOLD
        for anahtar in ("anion_gap", "anion_gap_corrected"):
            tanim = PARAM_DEFINITIONS[anahtar]
            assert f"≥ {AG_HIGH_THRESHOLD:g}" in tanim["long"]
            assert f"< {AG_HIGH_THRESHOLD:g}" in tanim["normal"]
            assert "laboratuvara" in tanim["long"]
            assert "sınırda" not in tanim["long"] and "sınırda" not in tanim["normal"]
            assert "8–12" not in tanim["long"] and "8-12" not in tanim["normal"]
