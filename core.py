# core.py
# Stewart Asit-Baz Analizi - Hesaplama Motoru
# CDS Entegrasyonu, Contribution Breakdown, Headline Generation

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Tuple, Any
from enum import Enum
import math

from constants import (
    PH_MIN, PH_MAX, PH_NORMAL_LOW, PH_NORMAL_HIGH, PH_PRIMER_AYRIM,
    PCO2_MIN, PCO2_MAX, PCO2_NORMAL_LOW, PCO2_NORMAL_HIGH, PCO2_NORMAL,
    HCO3_NORMAL, HCO3_NORMAL_LOW, HCO3_NORMAL_HIGH, HCO3_MISMATCH_THRESHOLD,
    NA_MIN, NA_MAX, CL_MIN, CL_MAX, K_MIN, K_MAX,
    CA_MIN, CA_MAX, MG_MIN, MG_MAX,
    LACTATE_MIN, LACTATE_MAX, LACTATE_THRESHOLD,
    ALBUMIN_MIN_GL, ALBUMIN_MAX_GL, ALBUMIN_LOW_GL,
    PO4_MIN, PO4_MAX,
    BE_MIN, BE_MAX, BE_MISMATCH_THRESHOLD, HCO3_MIN, HCO3_MAX, HCO3_IMPLAUSIBLE,
    SID_NORMAL_SIMPLE, SID_NORMAL_BASIC, SID_NORMAL_FULL,
    SID_THRESHOLD,
    SIG_NORMAL, SIG_THRESHOLD, SIG_HIGH, SIG_LOW,
    AG_HIGH_THRESHOLD,
    CDS_UNMEASURED_MODERATE, CDS_UNMEASURED_MARKED, CDS_LACTATE_MARKED, CDS_LACTATE_VERY_HIGH,
    CDS_CHLORIDE_MARKED, CDS_K_LOW, CDS_K_HIGH, CDS_NA_LOW, CDS_SEVERE_ALKALEMIA_PH, CDS_AG_LOW, K_SEVERE_LOW,
    SINIRDA_BE, SINIRDA_PCO2, SINIRDA_PH_PAYI, DAR_SID,
    CLINICAL_SIGNIFICANCE_THRESHOLD,
    HH_CONSTANT, HH_SOLUBILITY,
    BE_COEFFICIENT, BE_HCO3_NORMAL, BE_PH_COEFFICIENT, BE_PH_NORMAL,
    ALBUMIN_PH_COEFFICIENT, ALBUMIN_CONSTANT,
    PO4_PH_COEFFICIENT, PO4_CONSTANT,
    WINTERS_HCO3_COEFFICIENT, WINTERS_CONSTANT, WINTERS_TOLERANCE, WINTERS_SINIR,
    ALKALOSIS_PCO2_COEFFICIENT, ALKALOSIS_HCO3_REFERENCE, ALKALOSIS_PCO2_REFERENCE, ALKALOSIS_TOLERANCE,
    ALKALOSIS_SINIR,
    RESP_ACIDOSIS_ACUTE_COEFFICIENT, RESP_ACIDOSIS_CHRONIC_COEFFICIENT,
    RESP_ALKALOSIS_ACUTE_COEFFICIENT, RESP_ALKALOSIS_CHRONIC_COEFFICIENT,
    COMPENSATION_TOLERANCE,
    VALIDATION_MESSAGES, SOFT_MESSAGES, FLAGS,
    CDS_NOTES, CLASSIC_COMPARISON,
    EXTREME_THRESHOLDS,
    SAMPLE_RANGES, VENOUS_TEXTS, VENOUS_PCO2_RULE_OUT, VENOUS_PCO2_MARGIN, SampleRange
)
from validation import (
    validate_input_dict, validate_csv_row, analyze_na_cl_swap_suspicion, potasyum_uyarisi,
    parse_sample_type,
)
from logger import (
    log_calculation_warning, 
    log_analysis_error, 
    log_batch_progress,
    log_analysis_start,
    log_analysis_complete,
    log_extreme_value,
    log_mechanism_result,
    log_sid_calculation,
    log_compensation_assessment,
    log_debug
)


# === DATA CLASSES ===

@dataclass
class ValidationResult:
    """Girdi validasyon sonucu"""
    is_valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


@dataclass
class StewartInput:
    """Stewart analizi için girdi parametreleri"""
    ph: float
    pco2: float
    na: float
    cl: float
    hco3: Optional[float] = None
    be: Optional[float] = None
    k: Optional[float] = None
    ca: Optional[float] = None
    mg: Optional[float] = None
    lactate: Optional[float] = None
    albumin_gl: Optional[float] = None
    po4: Optional[float] = None
    is_be_base_deficit: bool = False
    sample_type: str = "arterial"


@dataclass
class SIDValues:
    """3 katmanlı SID değerleri"""
    sid_simple: float
    sid_simple_status: str
    sid_basic: Optional[float]
    sid_basic_status: str
    sid_full: Optional[float]
    sid_full_status: str
    sid_full_missing: List[str]


@dataclass
class ContributionBreakdown:
    """pH'a etki eden kuvvetlerin ayrıştırılması"""
    # Asidoz yönüne itenler (negatif değerler)
    acidosis_contributors: List[Tuple[str, float, str]]  # (isim, değer, açıklama)
    
    # Alkaloz yönüne itenler (pozitif değerler)
    alkalosis_contributors: List[Tuple[str, float, str]]
    
    # Respiratuvar etki
    respiratory_effect: Tuple[str, float, str]  # (yön, değer, açıklama)
    
    # Net metabolik etki
    net_metabolic: float
    
    # Özet
    summary: str


@dataclass
class MechanismContribution:
    """Bir mekanizmanın BE'ye katkısı"""
    name: str                    # Mekanizma adı (non-diagnostic)
    identifier: str              # Tekil kimlik ("sid", "lactate", "albumin", "unmeasured")
    effect_meq: float           # mEq/L olarak etki
    contribution_percent: float  # BE'ye yüzde katkı
    level: str                  # "dominant", "significant", "contributing", "minimal"
    direction: str              # "acidosis" veya "alkalosis"
    description: str            # Açıklama


@dataclass
class MechanismAnalysis:
    """Contribution-based mekanizma analizi"""
    total_metabolic_effect: float  # Total BE
    
    # Ranked mechanisms by contribution
    dominant_mechanism: Optional[MechanismContribution] = None
    significant_mechanisms: List[MechanismContribution] = field(default_factory=list)
    contributing_mechanisms: List[MechanismContribution] = field(default_factory=list)
    
    # All mechanisms for detailed view
    all_mechanisms: List[MechanismContribution] = field(default_factory=list)
    
    # Pattern description (non-diagnostic)
    pattern_description: str = ""
    
    # Respiratory status
    respiratory_status: str = ""
    respiratory_details: str = ""


@dataclass
class DominanceResult:
    """Tekil kaynak: metabolik dominans sonucu"""
    total_metabolic_effect: float
    all_mechanisms: List[MechanismContribution]
    dominant: Optional[MechanismContribution]
    significant: List[MechanismContribution]
    contributing: List[MechanismContribution]
    pattern_flags: List[str] = field(default_factory=list)


@dataclass
class Headline:
    """Primer sonuç satırı - REFACTORED for mechanism-based output"""
    dominant_mechanism: str           # Dominant metabolik mekanizma
    significant_mechanisms: List[str] = field(default_factory=list)  # Anlamlı katkıda bulunanlar
    contributing_mechanisms: List[str] = field(default_factory=list) # Katkıda bulunanlar
    respiratory_status: str = ""      # Solunumsal durum
    pattern_note: str = ""            # Patern notu (non-diagnostic)
    confidence: str = "high"          # high, medium, low


@dataclass
class ClassicComparison:
    """Klasik yaklaşıma göre fark analizi"""
    differences: List[str]  # Tespit edilen farklar
    missed_by_classic: List[str]  # Klasik yaklaşımda kaçırılabilecekler
    stewart_advantage: str  # Stewart'ın avantajı


@dataclass 
class CDSNote:
    """Klinik karar destek notu"""
    category: str   # notun kimliği: "laktat", "olculmemis_anyon", ...
    condition: str  # ekrandaki etiket: "Laktat", "Ölçülmemiş anyon", ...
    note: str       # ana cümle
    lines: List[str] = field(default_factory=list)  # nedenler, tetkikler ve uyarılar; her biri ayrı satır


class CompensationStatus(str, Enum):
    APPROPRIATE = "appropriate"
    ADDED_RESP_ALKALOSIS = "added_resp_alkalosis"
    ADDED_RESP_ACIDOSIS = "added_resp_acidosis"
    ADDED_RESP_ALKALOSIS_BORDERLINE = "added_resp_alkalosis_borderline"
    ADDED_RESP_ACIDOSIS_BORDERLINE = "added_resp_acidosis_borderline"
    PRIMARY_RESP_ACIDOSIS_ACUTE = "primary_resp_acidosis_acute"
    PRIMARY_RESP_ACIDOSIS_SUBACUTE = "primary_resp_acidosis_subacute"
    PRIMARY_RESP_ACIDOSIS_CHRONIC = "primary_resp_acidosis_chronic"
    PRIMARY_RESP_ALKALOSIS_ACUTE = "primary_resp_alkalosis_acute"
    PRIMARY_RESP_ALKALOSIS_SUBACUTE = "primary_resp_alkalosis_subacute"
    PRIMARY_RESP_ALKALOSIS_CHRONIC = "primary_resp_alkalosis_chronic"
    NONE = "none"
    VENOUS_NOT_ASSESSED = "venous_not_assessed"
    VENOUS_ACIDEMIA = "venous_acidemia"
    VENOUS_ALKALEMIA = "venous_alkalemia"
    VENOUS_AMBIGUOUS = "venous_ambiguous"


# Koddan Türkçe statü metni — assess_compensation'ın eskiden döndürdüğü
# string'lerin BİREBİR aynısı:
COMPENSATION_STATUS_TEXT_TR = {
    CompensationStatus.APPROPRIATE: "Uygun respiratuvar kompanzasyon",
    CompensationStatus.ADDED_RESP_ALKALOSIS: "Ek respiratuvar alkaloz",
    CompensationStatus.ADDED_RESP_ACIDOSIS: "Ek respiratuvar asidoz",
    CompensationStatus.ADDED_RESP_ALKALOSIS_BORDERLINE: "Sınırda: ek respiratuvar alkaloz bileşeni olabilir",
    CompensationStatus.ADDED_RESP_ACIDOSIS_BORDERLINE: "Sınırda: ek respiratuvar asidoz bileşeni olabilir",
    CompensationStatus.PRIMARY_RESP_ACIDOSIS_ACUTE: "Akut respiratuvar asidoz ile uyumlu",
    CompensationStatus.PRIMARY_RESP_ACIDOSIS_SUBACUTE: "Subakut respiratuvar asidoz ile uyumlu",
    CompensationStatus.PRIMARY_RESP_ACIDOSIS_CHRONIC: "Kronik respiratuvar asidoz ile uyumlu",
    CompensationStatus.PRIMARY_RESP_ALKALOSIS_ACUTE: "Akut respiratuvar alkaloz ile uyumlu",
    CompensationStatus.PRIMARY_RESP_ALKALOSIS_SUBACUTE: "Subakut respiratuvar alkaloz ile uyumlu",
    CompensationStatus.PRIMARY_RESP_ALKALOSIS_CHRONIC: "Kronik respiratuvar alkaloz ile uyumlu",
    CompensationStatus.NONE: "Belirgin primer bozukluk yok",
    CompensationStatus.VENOUS_NOT_ASSESSED: "Venöz kanda kompanzasyon yorumlanmaz",
    CompensationStatus.VENOUS_ACIDEMIA: "Venöz kanda kompanzasyon yorumlanmaz",
    CompensationStatus.VENOUS_ALKALEMIA: "Venöz kanda kompanzasyon yorumlanmaz",
    CompensationStatus.VENOUS_AMBIGUOUS: "Venöz kanda kompanzasyon yorumlanmaz",
}


@dataclass
class StewartOutput:
    """Stewart analizi çıktıları"""
    # Temel değerler
    hco3_calculated: float
    hco3_used: float
    hco3_source: str
    be_calculated: float
    be_used: float
    be_source: str
    
    # SID
    sid_values: SIDValues
    sid_effective: Optional[float] = None
    sig: Optional[float] = None
    sig_reliability: str = "unknown"
    sig_interpretation: str = ""  # Kategorik yorum
    
    # Cl/Na oranı
    cl_na_ratio: float = 0.0
    
    # Bileşen etkileri
    sid_effect: float = 0.0
    albumin_effect: Optional[float] = None
    lactate_effect: Optional[float] = None
    residual_effect: Optional[float] = None
    respiratory_effect: float = 0.0  # pCO2'nin BE'ye etkisi (yaklaşık)
    
    # Anyon gap
    anion_gap: float = 0.0
    anion_gap_corrected: Optional[float] = None
    
    # Kompanzasyon
    expected_pco2: Optional[float] = None
    expected_hco3: Optional[float] = None
    compensation_status: str = ""
    compensation_code: Optional[CompensationStatus] = None
    compensation_details: str = ""
    observed_expected_diff: Optional[float] = None
    
    # YENİ: Contribution Breakdown
    contribution: Optional[ContributionBreakdown] = None
    
    # YENİ: Mechanism Analysis (contribution-based)
    mechanism_analysis: Optional[MechanismAnalysis] = None
    
    # YENİ: Headline (refactored)
    headline: Optional[Headline] = None
    # Katkı satırlarının rozetleri (_mekanizma_rozetleri); başlık normal ya da "kontrol edin" iken boş
    mechanism_badges: Dict[str, str] = field(default_factory=dict)
    
    # YENİ: Klasik karşılaştırma
    classic_comparison: Optional[ClassicComparison] = None
    
    # YENİ: CDS Notları
    cds_notes: List[CDSNote] = field(default_factory=list)
    
    # Flags ve yorumlar
    flags: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    soft_warnings: List[str] = field(default_factory=list)  # Yumuşak uyarılar
    interpretations: List[str] = field(default_factory=list)
    
    # Dominant disorder
    dominant_disorder: Optional[str] = None
    disorder_components: List[str] = field(default_factory=list)
    
    # Eksik parametreler
    missing_params: List[str] = field(default_factory=list)
    assumed_params: List[str] = field(default_factory=list)


# === VALİDASYON ===

def validate_input(inp: StewartInput) -> ValidationResult:
    """Girdi validasyonu"""
    errors = []
    warnings = []
    
    if not (PH_MIN <= inp.ph <= PH_MAX):
        errors.append(VALIDATION_MESSAGES["ph_out_of_range"])
    if not (PCO2_MIN <= inp.pco2 <= PCO2_MAX):
        errors.append(VALIDATION_MESSAGES["pco2_out_of_range"])
    if not (NA_MIN <= inp.na <= NA_MAX):
        errors.append(VALIDATION_MESSAGES["na_out_of_range"])
    if not (CL_MIN <= inp.cl <= CL_MAX):
        errors.append(VALIDATION_MESSAGES["cl_out_of_range"])
    if inp.k is not None and not (K_MIN <= inp.k <= K_MAX):
        errors.append(VALIDATION_MESSAGES["k_out_of_range"])
    if inp.ca is not None and not (CA_MIN <= inp.ca <= CA_MAX):
        errors.append(VALIDATION_MESSAGES["ca_out_of_range"])
    if inp.mg is not None and not (MG_MIN <= inp.mg <= MG_MAX):
        errors.append(VALIDATION_MESSAGES["mg_out_of_range"])
    if inp.lactate is not None and not (LACTATE_MIN <= inp.lactate <= LACTATE_MAX):
        errors.append(VALIDATION_MESSAGES["lactate_out_of_range"])
    if inp.albumin_gl is not None and not (ALBUMIN_MIN_GL <= inp.albumin_gl <= ALBUMIN_MAX_GL):
        errors.append(VALIDATION_MESSAGES["albumin_gl_out_of_range"])
    if inp.po4 is not None and not (PO4_MIN <= inp.po4 <= PO4_MAX):
        errors.append(VALIDATION_MESSAGES["po4_out_of_range"])
    # BD işaretliyken negatif değer çift işaret giriş hatasıdır (Faruk'un kararı); pH–BE işaret
    # çelişkisi ise yalnız uyarıdır ve burada denetlenmez
    if inp.is_be_base_deficit and inp.be is not None and inp.be < 0:
        errors.append(VALIDATION_MESSAGES["bd_negative"])

    return ValidationResult(is_valid=len(errors) == 0, errors=errors, warnings=warnings)


# === TEMEL HESAPLAMALAR ===

def calculate_hco3(ph: float, pco2: float) -> float:
    """Henderson-Hasselbalch ile HCO3"""
    return round(HH_SOLUBILITY * pco2 * (10 ** (ph - HH_CONSTANT)), 1)


def calculate_be(ph: float, hco3: float) -> float:
    """
    Standard base excess (SBE; ekstrasellüler sıvı BE'si) hesaplama.

    Formül: SBE = 0.9287 × (HCO3 - 24.4 + 14.83 × (pH - 7.4))

    Kan gazı cihazının verdiği BE türü (BE-B / BE-ecf) cihaza göre değişebilir.

    Referans: Kellum JA. Crit Care 2005 (PMID 16277739), Eqn 4 "standard base excess"

    Test: pH=7.40, HCO3=24 → BE≈0
    """
    return round(BE_COEFFICIENT * (hco3 - BE_HCO3_NORMAL + BE_PH_COEFFICIENT * (ph - BE_PH_NORMAL)), 1)


def check_hco3_consistency(hco3_manual: float, hco3_calc: float) -> Tuple[bool, float]:
    diff = abs(hco3_manual - hco3_calc)
    return diff <= HCO3_MISMATCH_THRESHOLD, round(diff, 1)


def check_be_consistency(be_manual: float, be_calc: float) -> Tuple[bool, float]:
    diff = abs(be_manual - be_calc)
    return diff <= BE_MISMATCH_THRESHOLD, round(diff, 1)


# === SID HESAPLAMALARI ===

def calculate_sid_simple(na: float, cl: float) -> float:
    return round(na - cl, 1)


def calculate_sid_basic(na: float, cl: float, lactate: Optional[float]) -> Tuple[Optional[float], str]:
    if lactate is None:
        return None, "lactate_missing"
    return round(na - cl - lactate, 1), "measured"


def calculate_sid_full(na: float, cl: float, k: Optional[float], ca: Optional[float], 
                       mg: Optional[float], lactate: Optional[float]) -> Tuple[Optional[float], str, List[str]]:
    missing = []
    cations = na
    if k is not None: cations += k
    else: missing.append("K+")
    if ca is not None: cations += ca * 2   # divalan: mmol/L → mEq/L
    else: missing.append("Ca2+")
    if mg is not None: cations += mg * 2   # divalan: mmol/L → mEq/L
    else: missing.append("Mg2+")
    
    anions = cl
    if lactate is not None: anions += lactate
    else: missing.append("Laktat")
    
    status = "complete" if len(missing) == 0 else ("partial" if len(missing) <= 2 else "incomplete")
    return round(cations - anions, 1), status, missing


def calculate_all_sids(inp: StewartInput) -> SIDValues:
    sid_simple = calculate_sid_simple(inp.na, inp.cl)
    sid_basic, sid_basic_status = calculate_sid_basic(inp.na, inp.cl, inp.lactate)
    sid_full, sid_full_status, sid_full_missing = calculate_sid_full(
        inp.na, inp.cl, inp.k, inp.ca, inp.mg, inp.lactate)
    return SIDValues(sid_simple, "measured", sid_basic, sid_basic_status, 
                     sid_full, sid_full_status, sid_full_missing)


def calculate_sid_effective(ph: float, hco3: float, albumin_gl: Optional[float], 
                           po4: Optional[float]) -> Tuple[float, List[str]]:
    missing = []
    sid_e = hco3
    if albumin_gl is not None:
        sid_e += albumin_gl * (ALBUMIN_PH_COEFFICIENT * ph - ALBUMIN_CONSTANT)
    else:
        missing.append("Albümin")
    if po4 is not None:
        sid_e += po4 * (PO4_PH_COEFFICIENT * ph - PO4_CONSTANT)
    else:
        missing.append("Fosfat")
    return round(sid_e, 1), missing


def calculate_sig(sid_apparent: float, sid_effective: float) -> float:
    return round(sid_apparent - sid_effective, 1)


def assess_sig_reliability(lactate: Optional[float], ca: Optional[float],
                          mg: Optional[float], albumin_gl: Optional[float],
                          k: Optional[float], po4: Optional[float]) -> Tuple[str, List[str], List[str]]:
    """
    SIG'in güvenilirliği: SIDa (K, Ca, Mg, laktat) ve SIDe (albümin, fosfat) bileşenlerinin hepsi girildi mi.

    Eksik bileşenin SIG'i kaydırdığı yön (Kellum JA. Crit Care 2005, Eqn 8):
    - laktat girilmezse SIDa'dan çıkarılmaz → SIG laktat kadar yüksek çıkar
    - albümin ya da fosfat girilmezse SIDe eksik kalır → SIG yüksek çıkar
    - K, Ca ya da Mg girilmezse SIDa eksik kalır → SIG düşük çıkar

    Döner: (durum, uyarılar, yön işaretleri). durum: "reliable" | "approximate" | "unreliable" (albümin yok).
    """
    yuksek = [ad for ad, deger in (("laktat", lactate), ("albümin", albumin_gl), ("fosfat", po4)) if deger is None]
    dusuk = [ad for ad, deger in (("K⁺", k), ("Ca²⁺", ca), ("Mg²⁺", mg)) if deger is None]
    if not yuksek and not dusuk:
        return "reliable", [], []

    parcalar = []
    isaretler = []
    if yuksek:
        parcalar.append(f"{_ve_ile_birlestir(yuksek)} girilmediği için SIG olduğundan yüksek çıkabilir")
        isaretler.append("SIG_MAY_BE_HIGH")
    if dusuk:
        parcalar.append(f"{_ve_ile_birlestir(dusuk)} girilmediği için SIG olduğundan düşük çıkabilir")
        isaretler.append("SIG_MAY_BE_LOW")
    mesaj = "SIG yorumlanmadı: " + "; ".join(parcalar) + "."
    durum = "unreliable" if albumin_gl is None else "approximate"
    return durum, [mesaj], isaretler


def interpret_sig_categorical(sig: Optional[float], kalan: float) -> str:
    """
    SIG kategorik yorum (yalnız tam panel ve metabolik asidoz bağlamında çağrılmalı).

    SIG'in normali laboratuvara göre değiştiği için cümle, notlarla aynı kademeye bağlıdır:
    kalan = albümine göre düzeltilmiş anyon açığı − laktat.
    """
    if sig is None:
        return "Hesaplanamadı"
    if sig < SIG_LOW:
        return "SIG negatif (nadir); laboratuvar ve hesap farkından kaynaklanabilir"
    if kalan >= CDS_UNMEASURED_MARKED:
        return "Belirgin ölçülmemiş anyon"
    if kalan >= CDS_UNMEASURED_MODERATE:
        return "Olası ek ölçülmemiş anyon"
    return "Belirgin ölçülmemiş anyon yok"


# === BİLEŞEN ETKİLERİ ===

def calculate_sid_effect(sid_simple: float) -> float:
    return round(sid_simple - SID_NORMAL_SIMPLE, 1)


def calculate_albumin_effect(albumin_gdl: float) -> float:
    return round(2.5 * (4.2 - albumin_gdl), 1)


def calculate_lactate_effect(lactate: float) -> float:
    return round(-lactate, 1)


def calculate_respiratory_effect(pco2: float) -> float:
    """pCO2'nin yaklaşık BE etkisi"""
    # pCO2 yüksekse asidoz yönünde, düşükse alkaloz yönünde
    delta_pco2 = pco2 - PCO2_NORMAL
    # Her 10 mmHg değişim için yaklaşık ±1-2 mEq/L etki
    return round(-0.1 * delta_pco2, 1)


def calculate_residual_effect(be: float, sid_effect: float, albumin_effect: Optional[float],
                             lactate_effect: Optional[float]) -> float:
    residual = be - sid_effect
    if albumin_effect is not None:
        residual -= albumin_effect
    if lactate_effect is not None:
        residual -= lactate_effect
    return round(residual, 1)


def interpret_sid_direction(sid_value: float, sid_type: str = "simple") -> str:
    """
    SID değeri için yön yorumu döndür.
    Non-diagnostic, physiology-focused language.
    """
    if sid_type == "simple":
        normal = SID_NORMAL_SIMPLE
    elif sid_type == "basic":
        normal = SID_NORMAL_BASIC
    else:
        normal = SID_NORMAL_FULL
    
    diff = sid_value - normal
    
    if diff < -4:
        return "Güçlü iyon aracılı metabolik asidoz yönünde (belirgin)"
    elif diff < -2:
        return "Güçlü iyon aracılı metabolik asidoz yönünde (hafif)"
    elif diff > 4:
        return "Güçlü iyon aracılı metabolik alkaloz yönünde (belirgin)"
    elif diff > 2:
        return "Güçlü iyon aracılı metabolik alkaloz yönünde (hafif)"
    else:
        return "Normal aralıkta (nötr)"


# === ANYON GAP ===

def calculate_anion_gap(na: float, cl: float, hco3: float) -> float:
    return round(na - (cl + hco3), 1)


def calculate_corrected_anion_gap(ag: float, albumin_gdl: float) -> float:
    return round(ag + 2.5 * (4.2 - albumin_gdl), 1)


def classify_anion_gap(value: float) -> str:
    """AG tek eşikli sınıflama: ≥ AG_HIGH_THRESHOLD "high", altı "not_high".

    Ref: Singapore Med J 2026 (PMID 38478728)
    """
    return "high" if value >= AG_HIGH_THRESHOLD else "not_high"


# === KOMPANZASYON ===

def calculate_expected_pco2_metabolic_acidosis(hco3: float) -> float:
    return round(WINTERS_HCO3_COEFFICIENT * hco3 + WINTERS_CONSTANT, 0)


def calculate_expected_pco2_metabolic_alkalosis(hco3: float) -> float:
    """Beklenen pCO2 = 0.7 × (HCO3 − 24) + 40 (Sithole 2022)."""
    return round(ALKALOSIS_PCO2_COEFFICIENT * (hco3 - ALKALOSIS_HCO3_REFERENCE) + ALKALOSIS_PCO2_REFERENCE, 0)


def calculate_expected_hco3_respiratory_acidosis(pco2: float, is_chronic: bool = False) -> float:
    delta_pco2 = pco2 - PCO2_NORMAL
    coef = RESP_ACIDOSIS_CHRONIC_COEFFICIENT if is_chronic else RESP_ACIDOSIS_ACUTE_COEFFICIENT
    return round(HCO3_NORMAL + coef * delta_pco2, 1)


def calculate_expected_hco3_respiratory_alkalosis(pco2: float, is_chronic: bool = False) -> float:
    delta_pco2 = PCO2_NORMAL - pco2
    coef = RESP_ALKALOSIS_CHRONIC_COEFFICIENT if is_chronic else RESP_ALKALOSIS_ACUTE_COEFFICIENT
    return round(HCO3_NORMAL - coef * delta_pco2, 1)


_RESP_ASIDOZ_PRIMER = (
    CompensationStatus.PRIMARY_RESP_ACIDOSIS_ACUTE,
    CompensationStatus.PRIMARY_RESP_ACIDOSIS_SUBACUTE,
    CompensationStatus.PRIMARY_RESP_ACIDOSIS_CHRONIC,
    CompensationStatus.VENOUS_ACIDEMIA,
    CompensationStatus.VENOUS_AMBIGUOUS,
)
_RESP_ALKALOZ_PRIMER = (
    CompensationStatus.PRIMARY_RESP_ALKALOSIS_ACUTE,
    CompensationStatus.PRIMARY_RESP_ALKALOSIS_SUBACUTE,
    CompensationStatus.PRIMARY_RESP_ALKALOSIS_CHRONIC,
    CompensationStatus.VENOUS_ALKALEMIA,
)

_Kompanzasyon = Tuple[Optional[float], Optional[float], CompensationStatus, str, Optional[float]]


def _metabolik_asidoz_kompanzasyonu(pco2: float, hco3: float) -> _Kompanzasyon:
    expected_pco2 = calculate_expected_pco2_metabolic_acidosis(hco3)
    diff = pco2 - expected_pco2
    beklenen = f"; beklenen {expected_pco2:.0f} ± {WINTERS_TOLERANCE}"
    if pco2 > PCO2_NORMAL_HIGH:
        # Metabolik asidozun kompanzasyonu pCO2'yi düşürür; normalin üstündeki pCO2 kompanzasyon olamaz
        return expected_pco2, None, CompensationStatus.ADDED_RESP_ACIDOSIS, "Metabolik asidozda pCO2 normalin üstünde; ek respiratuvar asidoz ile uyumlu" + beklenen, round(diff, 1)
    if abs(diff) <= WINTERS_TOLERANCE:
        return expected_pco2, None, CompensationStatus.APPROPRIATE, f"Beklenen pCO2: {expected_pco2:.0f} ± {WINTERS_TOLERANCE}", round(diff, 1)
    if abs(diff) <= WINTERS_SINIR:
        if diff < 0:
            return expected_pco2, None, CompensationStatus.ADDED_RESP_ALKALOSIS_BORDERLINE, f"pCO2 beklenenden {abs(diff):.0f} düşük (sınırda)" + beklenen, round(diff, 1)
        return expected_pco2, None, CompensationStatus.ADDED_RESP_ACIDOSIS_BORDERLINE, f"pCO2 beklenenden {diff:.0f} yüksek (sınırda)" + beklenen, round(diff, 1)
    if diff < 0:
        return expected_pco2, None, CompensationStatus.ADDED_RESP_ALKALOSIS, f"pCO2 beklenenden {abs(diff):.0f} düşük" + beklenen, round(diff, 1)
    return expected_pco2, None, CompensationStatus.ADDED_RESP_ACIDOSIS, f"pCO2 beklenenden {diff:.0f} yüksek" + beklenen, round(diff, 1)


def _metabolik_alkaloz_kompanzasyonu(pco2: float, hco3: float) -> _Kompanzasyon:
    expected_pco2 = calculate_expected_pco2_metabolic_alkalosis(hco3)
    diff = pco2 - expected_pco2
    beklenen = f"; beklenen {expected_pco2:.0f} ± {ALKALOSIS_TOLERANCE}"
    if pco2 < PCO2_NORMAL_LOW:
        # Metabolik alkalozun kompanzasyonu pCO2'yi yükseltir; normalin altındaki pCO2 kompanzasyon olamaz
        return expected_pco2, None, CompensationStatus.ADDED_RESP_ALKALOSIS, "Metabolik alkalozda pCO2 normalin altında; ek respiratuvar alkaloz ile uyumlu" + beklenen, round(diff, 1)
    if abs(diff) <= ALKALOSIS_TOLERANCE:
        return expected_pco2, None, CompensationStatus.APPROPRIATE, f"Beklenen pCO2: {expected_pco2:.0f} ± {ALKALOSIS_TOLERANCE}", round(diff, 1)
    if abs(diff) <= ALKALOSIS_SINIR:
        if diff < 0:
            return expected_pco2, None, CompensationStatus.ADDED_RESP_ALKALOSIS_BORDERLINE, f"pCO2 beklenenden {abs(diff):.0f} düşük (sınırda)" + beklenen, round(diff, 1)
        return expected_pco2, None, CompensationStatus.ADDED_RESP_ACIDOSIS_BORDERLINE, f"pCO2 beklenenden {diff:.0f} yüksek (sınırda)" + beklenen, round(diff, 1)
    if diff < 0:
        return expected_pco2, None, CompensationStatus.ADDED_RESP_ALKALOSIS, f"pCO2 beklenenden {abs(diff):.0f} düşük" + beklenen, round(diff, 1)
    return expected_pco2, None, CompensationStatus.ADDED_RESP_ACIDOSIS, f"pCO2 beklenenden {diff:.0f} yüksek" + beklenen, round(diff, 1)


def _respiratuvar_asidoz_kompanzasyonu(pco2: float, hco3: float) -> _Kompanzasyon:
    exp_acute = calculate_expected_hco3_respiratory_acidosis(pco2, False)
    exp_chronic = calculate_expected_hco3_respiratory_acidosis(pco2, True)
    if hco3 <= exp_acute + COMPENSATION_TOLERANCE:
        return None, exp_acute, CompensationStatus.PRIMARY_RESP_ACIDOSIS_ACUTE, f"Beklenen HCO3- (akut): {exp_acute:.1f}", round(hco3 - exp_acute, 1)
    elif hco3 >= exp_chronic - COMPENSATION_TOLERANCE:
        detay = f"Beklenen HCO3- (kronik): {exp_chronic:.1f}"
        if hco3 > exp_chronic + COMPENSATION_TOLERANCE:
            detay += "; HCO3- beklenen kronik kompanzasyonu aşıyor, eşlik eden metabolik alkaloz olabilir"
        return None, exp_chronic, CompensationStatus.PRIMARY_RESP_ACIDOSIS_CHRONIC, detay, round(hco3 - exp_chronic, 1)
    return None, exp_acute, CompensationStatus.PRIMARY_RESP_ACIDOSIS_SUBACUTE, f"HCO3- akut ve kronik arasında", None


def _respiratuvar_alkaloz_kompanzasyonu(pco2: float, hco3: float) -> _Kompanzasyon:
    exp_acute = calculate_expected_hco3_respiratory_alkalosis(pco2, False)
    exp_chronic = calculate_expected_hco3_respiratory_alkalosis(pco2, True)
    if hco3 >= exp_acute - COMPENSATION_TOLERANCE:
        return None, exp_acute, CompensationStatus.PRIMARY_RESP_ALKALOSIS_ACUTE, f"Beklenen HCO3- (akut): {exp_acute:.1f}", round(hco3 - exp_acute, 1)
    elif hco3 <= exp_chronic + COMPENSATION_TOLERANCE:
        detay = f"Beklenen HCO3- (kronik): {exp_chronic:.1f}"
        if hco3 < exp_chronic - COMPENSATION_TOLERANCE:
            detay += "; HCO3- beklenen kronik kompanzasyonun altında, eşlik eden metabolik asidoz olabilir"
        return None, exp_chronic, CompensationStatus.PRIMARY_RESP_ALKALOSIS_CHRONIC, detay, round(hco3 - exp_chronic, 1)
    return None, exp_acute, CompensationStatus.PRIMARY_RESP_ALKALOSIS_SUBACUTE, f"HCO3- akut ve kronik arasında", None


def _iki_yorum_notu(sonuc: _Kompanzasyon, diger: str) -> _Kompanzasyon:
    """pH tam 7.40 iken primer bozukluk ayırt edilemez; ikinci yorum ayrıntıya eklenir."""
    exp_pco2, exp_hco3, kod, detay, fark = sonuc
    return exp_pco2, exp_hco3, kod, f"{detay}; pH 7.40: {diger} ile de uyumlu", fark


def _kompanzasyonu_asiyor(kod: CompensationStatus, fark: Optional[float]) -> bool:
    """Kronik respiratuvar bozuklukta HCO3- beklenen kompanzasyonun ötesinde mi (eşlik eden metabolik bozukluk)."""
    if fark is None:
        return False
    if kod == CompensationStatus.PRIMARY_RESP_ACIDOSIS_CHRONIC:
        return fark > COMPENSATION_TOLERANCE
    if kod == CompensationStatus.PRIMARY_RESP_ALKALOSIS_CHRONIC:
        return fark < -COMPENSATION_TOLERANCE
    return False


def _venoz_kod(ph: float, pco2: float, be: float) -> CompensationStatus:
    """Periferik venözde durum kodu (3.2), yukarıdan aşağı ilk uyan."""
    aralik = SAMPLE_RANGES["venous"]
    if ph < aralik.ph[0] and be >= aralik.be[0]:                        # R4
        return CompensationStatus.VENOUS_ACIDEMIA
    if ph > aralik.ph[1] and be <= aralik.be[1] and pco2 < aralik.pco2[0]:  # R5
        return CompensationStatus.VENOUS_ALKALEMIA
    if ph <= aralik.ph[1] and be > aralik.be[1] and pco2 > aralik.pco2[1]:  # R6
        return CompensationStatus.VENOUS_AMBIGUOUS
    return CompensationStatus.VENOUS_NOT_ASSESSED


def _venoz_yanit_yetersiz(pco2: float, be: float, hco3: float) -> bool:
    """K3 + K11: metabolik asidozda venöz pCO₂ yanıt yetersizliğini düşündürüyor mu?"""
    if be >= -CLINICAL_SIGNIFICANCE_THRESHOLD:
        return False
    beklenen = calculate_expected_pco2_metabolic_acidosis(hco3)
    return pco2 > VENOUS_PCO2_RULE_OUT or pco2 > beklenen + VENOUS_PCO2_MARGIN


def _venoz_pco2_durumu(pco2: float, be: float, hco3: float) -> str:
    """Venöz solunum satırı (3.4, ilk tablo)."""
    aralik = SAMPLE_RANGES["venous"]
    if pco2 <= VENOUS_PCO2_RULE_OUT:
        if _venoz_yanit_yetersiz(pco2, be, hco3):
            return VENOUS_TEXTS["resp_short"]
        if be < -CLINICAL_SIGNIFICANCE_THRESHOLD:
            return VENOUS_TEXTS["resp_acidosis_low_pco2"]
        return VENOUS_TEXTS["resp_low_pco2"]
    if pco2 <= aralik.pco2[1]:
        return VENOUS_TEXTS["resp_mid_pco2"]
    return VENOUS_TEXTS["resp_high_pco2"]


def _venoz_basligi(kod: CompensationStatus, pco2: float, kalan: float) -> Optional[str]:
    """Venözde R4/R5/R6 başlığı (3.3); VENOUS_NOT_ASSESSED için None."""
    if kod == CompensationStatus.VENOUS_ACIDEMIA:
        if kalan >= CDS_UNMEASURED_MODERATE:
            return VENOUS_TEXTS["headline_acidemia_high_ag"]
        return VENOUS_TEXTS["headline_acidemia"].format(pco2=pco2)
    if kod == CompensationStatus.VENOUS_ALKALEMIA:
        if kalan >= CDS_UNMEASURED_MODERATE:
            return VENOUS_TEXTS["headline_alkalemia_high_ag"]
        return VENOUS_TEXTS["headline_alkalemia"].format(pco2=pco2)
    if kod == CompensationStatus.VENOUS_AMBIGUOUS:
        return VENOUS_TEXTS["headline_ambiguous"].format(pco2=pco2)
    return None


def assess_compensation(ph: float, pco2: float, hco3: float, be: float,
                        sample_type: str = "arterial") -> _Kompanzasyon:
    """
    Primer bozukluk ve kompanzasyon değerlendirmesi — "primer bozukluk ne?" sorusunun tek kaynağı.

    - Asidemi: metabolik asidoz (BE < −2) varsa o primerdir (Winter); yoksa pCO2 yüksekse primer respiratuvar asidoz.
    - Alkalemi: simetrik.
    - pH normal aralıkta ve pCO2 ile BE aynı yönde anormal (kompanse tablo): primer bozukluk pH'ın 7.40'a göre
      tarafından seçilir; pH tam 7.40 ise ikinci yorum ayrıntıya yazılır.
    - Venözde kompanzasyon yorumlanmaz; yalnız durum kodu (3.2) döner.
    """
    if sample_type == "venous":
        return None, None, _venoz_kod(ph, pco2, be), "", None

    is_acidemia = ph < PH_NORMAL_LOW
    is_alkalemia = ph > PH_NORMAL_HIGH
    is_pco2_high = pco2 > PCO2_NORMAL_HIGH
    is_pco2_low = pco2 < PCO2_NORMAL_LOW
    is_met_acidosis = be < -CLINICAL_SIGNIFICANCE_THRESHOLD
    is_met_alkalosis = be > CLINICAL_SIGNIFICANCE_THRESHOLD

    if is_acidemia:
        if is_met_acidosis:
            return _metabolik_asidoz_kompanzasyonu(pco2, hco3)
        if is_pco2_high:
            return _respiratuvar_asidoz_kompanzasyonu(pco2, hco3)
        return None, None, CompensationStatus.NONE, "", None

    if is_alkalemia:
        if is_met_alkalosis:
            return _metabolik_alkaloz_kompanzasyonu(pco2, hco3)
        if is_pco2_low:
            return _respiratuvar_alkaloz_kompanzasyonu(pco2, hco3)
        return None, None, CompensationStatus.NONE, "", None

    # pH normal aralıkta
    if is_pco2_high and is_met_alkalosis:
        if ph < PH_PRIMER_AYRIM:
            return _respiratuvar_asidoz_kompanzasyonu(pco2, hco3)
        if ph == PH_PRIMER_AYRIM:
            return _iki_yorum_notu(_respiratuvar_asidoz_kompanzasyonu(pco2, hco3),
                                   "metabolik alkaloz + respiratuvar asidoz")
        return _metabolik_alkaloz_kompanzasyonu(pco2, hco3)

    if is_pco2_low and is_met_acidosis:
        if ph > PH_PRIMER_AYRIM:
            return _respiratuvar_alkaloz_kompanzasyonu(pco2, hco3)
        if ph == PH_PRIMER_AYRIM:
            return _iki_yorum_notu(_respiratuvar_alkaloz_kompanzasyonu(pco2, hco3),
                                   "metabolik asidoz + respiratuvar alkaloz")
        return _metabolik_asidoz_kompanzasyonu(pco2, hco3)

    if is_met_acidosis:
        return _metabolik_asidoz_kompanzasyonu(pco2, hco3)
    if is_met_alkalosis:
        return _metabolik_alkaloz_kompanzasyonu(pco2, hco3)

    # pH ve BE normal, pCO2 anormal: primer respiratuvar süreç (kapanış B2, Faruk'un kararı)
    if is_pco2_high:
        return _respiratuvar_asidoz_kompanzasyonu(pco2, hco3)
    if is_pco2_low:
        return _respiratuvar_alkaloz_kompanzasyonu(pco2, hco3)

    return None, None, CompensationStatus.NONE, "", None


# === YORUMLAMA ===

def interpret_ph(ph: float, aralik: SampleRange = SAMPLE_RANGES["arterial"]) -> Tuple[str, str]:
    if ph < aralik.ph[0]: return "Asidemi", "critical"
    elif ph > aralik.ph[1]: return "Alkalemi", "critical"
    return "Normal", "normal"


def interpret_pco2(pco2: float) -> Tuple[str, str]:
    if pco2 > PCO2_NORMAL_HIGH: return "Respiratuvar asidoz", "warning"
    elif pco2 < PCO2_NORMAL_LOW: return "Respiratuvar alkaloz", "warning"
    return "Normal", "normal"


def interpret_sid_effect(sid_effect: float) -> Tuple[str, str]:
    if sid_effect < -CLINICAL_SIGNIFICANCE_THRESHOLD: return "SID asidozu", "warning"
    elif sid_effect > CLINICAL_SIGNIFICANCE_THRESHOLD: return "SID alkalozu", "info"
    return "Normal", "normal"


def interpret_albumin_effect(alb_effect: float) -> Tuple[str, str]:
    if alb_effect > CLINICAL_SIGNIFICANCE_THRESHOLD: return "Hipoalbüminemik alkaloz", "info"
    elif alb_effect < -CLINICAL_SIGNIFICANCE_THRESHOLD: return "Hiperalbüminemik asidoz", "warning"
    return "Normal", "normal"


def laktat_dili(be: float) -> str:
    """Laktat katkısının metni (Faruk'un kuralı): laktat yüksekliği tek başına 'laktik asidoz' değildir.

    BE < −2 → laktat aracılı asidoz ile uyumlu; değilse hiperlaktatemi (asidoz yönlü katkı).
    """
    if be < -CLINICAL_SIGNIFICANCE_THRESHOLD:
        return "Laktat aracılı asidoz ile uyumlu"
    return "Hiperlaktatemi (asidoz yönlü katkı)"


def interpret_sig(sig: float, kalan: float) -> Tuple[str, str]:
    if sig < SIG_LOW: return interpret_sig_categorical(sig, kalan), "info"
    if kalan >= CDS_UNMEASURED_MODERATE: return interpret_sig_categorical(sig, kalan), "warning"
    return "Normal", "normal"


def interpret_residual(residual: float) -> Tuple[str, str]:
    if residual < -CLINICAL_SIGNIFICANCE_THRESHOLD: return "Açıklanamayan kalan (asidoz yönlü)", "warning"
    elif residual > CLINICAL_SIGNIFICANCE_THRESHOLD: return "Açıklanamayan kalan (alkaloz yönlü)", "info"
    return "Normal", "normal"


# === YENİ: CONTRIBUTION BREAKDOWN ===

def generate_contribution_breakdown(
    sid_effect: float,
    albumin_effect: Optional[float],
    lactate_effect: Optional[float],
    residual_effect: Optional[float],
    pco2: float,
    be: float,
    sample_type: str = "arterial"
) -> ContributionBreakdown:
    """pH'a etki eden kuvvetlerin ayrıştırılması"""
    
    acidosis_contributors = []
    alkalosis_contributors = []
    
    # SID etkisi
    if sid_effect < -CLINICAL_SIGNIFICANCE_THRESHOLD:
        acidosis_contributors.append(("SID etkisi", sid_effect, "Düşük SID (hiperkloremik patern)"))
    elif sid_effect > CLINICAL_SIGNIFICANCE_THRESHOLD:
        alkalosis_contributors.append(("SID etkisi", sid_effect, "Yüksek SID (hipokloremik patern)"))
    
    # Laktat etkisi
    if lactate_effect is not None and lactate_effect < -CLINICAL_SIGNIFICANCE_THRESHOLD:
        acidosis_contributors.append(("Laktat etkisi", lactate_effect, laktat_dili(be)))
    
    # Albümin etkisi
    if albumin_effect is not None:
        if albumin_effect > CLINICAL_SIGNIFICANCE_THRESHOLD:
            alkalosis_contributors.append(("Albümin etkisi", albumin_effect, "Hipoalbüminemi"))
        elif albumin_effect < -CLINICAL_SIGNIFICANCE_THRESHOLD:
            acidosis_contributors.append(("Albümin etkisi", albumin_effect, "Hiperalbüminemi"))
    
    # Residual/SIG etkisi
    if residual_effect is not None:
        # Kalan bir model artığıdır (BE − bilinen bileşenler); fizyolojik bulgu gibi adlandırılmaz (K24).
        # Girilmeyen laktat/albümin kalanın içinde kalır; ölçülmemiş iyon yorumu yalnız tam veride ve
        # asidoz bağlamında (BE < −2) yapılır (analyze_mechanisms ile aynı kural).
        girilmeyen = [ad for ad, etki in (("laktat", lactate_effect), ("albümin", albumin_effect)) if etki is None]
        if girilmeyen:
            kalan_aciklama = f"Girilmeyen {' ve '.join(girilmeyen)} etkisini de içerir"
        elif residual_effect < -CLINICAL_SIGNIFICANCE_THRESHOLD and be < -CLINICAL_SIGNIFICANCE_THRESHOLD:
            kalan_aciklama = "Ölçülmemiş anyon birikimi ile uyumlu olabilir"
        elif residual_effect > CLINICAL_SIGNIFICANCE_THRESHOLD and be < -CLINICAL_SIGNIFICANCE_THRESHOLD:
            kalan_aciklama = "Laboratuvar ve hesap farkından kaynaklanabilir"
        else:
            kalan_aciklama = "Model artığı (bilinen bileşenlerin açıklamadığı pay)"
        if residual_effect < -CLINICAL_SIGNIFICANCE_THRESHOLD:
            acidosis_contributors.append(("Kalan etki", residual_effect, kalan_aciklama))
        elif residual_effect > CLINICAL_SIGNIFICANCE_THRESHOLD:
            alkalosis_contributors.append(("Kalan etki", residual_effect, kalan_aciklama))
    
    # Respiratuvar etki
    if sample_type == "venous":
        resp = ("Yorumlanmaz", 0.0, "venöz kan")
    else:
        respiratory_effect_val = calculate_respiratory_effect(pco2)
        if pco2 > PCO2_NORMAL_HIGH:
            resp = ("Asidoz yönünde", respiratory_effect_val, f"pCO2 yüksek ({pco2:.0f} mmHg)")
        elif pco2 < PCO2_NORMAL_LOW:
            resp = ("Alkaloz yönünde", respiratory_effect_val, f"pCO2 düşük ({pco2:.0f} mmHg)")
        else:
            resp = ("Nötr", 0.0, "pCO2 normal")
    
    # Net metabolik etki
    net_metabolic = sid_effect
    if albumin_effect is not None:
        net_metabolic += albumin_effect
    if lactate_effect is not None:
        net_metabolic += lactate_effect
    if residual_effect is not None:
        net_metabolic += residual_effect
    
    # Özet
    if len(acidosis_contributors) > 0 and len(alkalosis_contributors) > 0:
        summary = "Karşıt yönlü etkiler - bileşenler birbirini kısmen dengeliyor"
    elif len(acidosis_contributors) > 0:
        summary = f"{len(acidosis_contributors)} asidoz yönlü etki tespit edildi"
    elif len(alkalosis_contributors) > 0:
        summary = f"{len(alkalosis_contributors)} alkaloz yönlü etki tespit edildi"
    else:
        summary = "Belirgin metabolik bozukluk yok"
    
    return ContributionBreakdown(
        acidosis_contributors=acidosis_contributors,
        alkalosis_contributors=alkalosis_contributors,
        respiratory_effect=resp,
        net_metabolic=round(net_metabolic, 1),
        summary=summary
    )


# === YENİ: CONTRIBUTION-BASED MECHANISM ANALYSIS ===

def calculate_contribution_percent(effect: float, total_effect: float) -> float:
    """Bir bileşenin BE'ye yüzde katkısını hesapla"""
    if abs(total_effect) < 0.1:
        return 0.0
    return round(abs(effect) / abs(total_effect) * 100, 1)


def classify_contribution_level(percent: float, mechanism_name: str = "") -> str:
    """Contribution yüzdesine göre seviye belirle"""
    name_lower = mechanism_name.lower()

    if "laktat" in name_lower:
        if percent >= 50:
            return "dominant"
        if percent >= 25:
            return "significant"
        if percent > 0:
            return "contributing"
        return "minimal"

    if percent >= 50:
        return "dominant"
    if percent >= 25:
        return "significant"
    if percent >= 10:
        return "contributing"
    return "minimal"


def determine_metabolic_dominance(contributions: Dict[str, Any], flags: List[str]) -> DominanceResult:
    """
    Tekil kaynak: mekanizma katkılarından dominant metabolik mekanizmayı belirler.

    Beklenen giriş:
        contributions = {
            "be": float,
            "sig": Optional[float],
            "mechanisms": [
                {"identifier": "sid", "name": "SID etkisi", "description": str,
                 "effect": float, "direction": "acidosis"|"alkalosis"},
                ...
            ],
            "compensation": Optional[str]
        }
    """

    be = contributions.get("be", 0.0)
    sig = contributions.get("sig")
    mechanism_inputs = contributions.get("mechanisms", [])

    total_acidosis = sum(abs(m.get("effect", 0.0)) for m in mechanism_inputs if m.get("direction") == "acidosis")
    total_alkalosis = sum(m.get("effect", 0.0) for m in mechanism_inputs if m.get("direction") == "alkalosis")

    if be < -CLINICAL_SIGNIFICANCE_THRESHOLD:
        total_reference = max(abs(be), total_acidosis)
    elif be > CLINICAL_SIGNIFICANCE_THRESHOLD:
        total_reference = max(abs(be), total_alkalosis)
    else:
        total_reference = max(abs(be), total_acidosis, total_alkalosis)

    mechanism_contributions: List[MechanismContribution] = []
    for m in mechanism_inputs:
        effect = m.get("effect", 0.0)
        if abs(effect) < CLINICAL_SIGNIFICANCE_THRESHOLD:
            continue
        percent = calculate_contribution_percent(effect, total_reference)
        level = classify_contribution_level(percent, m.get("name", ""))
        mechanism_contributions.append(
            MechanismContribution(
                name=m.get("name", ""),
                identifier=m.get("identifier", ""),
                effect_meq=round(effect, 1),
                contribution_percent=percent,
                level=level,
                direction=m.get("direction", ""),
                description=m.get("description", m.get("name", "")),
            )
        )

    mechanism_contributions.sort(key=lambda x: x.contribution_percent, reverse=True)

    dominant = None
    significant: List[MechanismContribution] = []
    contributing: List[MechanismContribution] = []

    for mc in mechanism_contributions:
        if mc.level == "dominant" and dominant is None:
            dominant = mc
        elif mc.level == "significant":
            significant.append(mc)
        elif mc.level in ("contributing", "minimal"):
            # Buraya gelen her bileşen |etki| ≥ 2 mEq/L; BE büyükken yüzdesi küçük kalsa da anlamlıdır
            # ve gösterilir (Adım 8b, karar 4d)
            contributing.append(mc)

    if dominant is None and mechanism_contributions:
        dominant = mechanism_contributions[0]

    if be < -CLINICAL_SIGNIFICANCE_THRESHOLD and dominant and dominant.direction == "alkalosis":
        # Baz açığı varken başlık alkaloz yönünde bir etkiyi söylemez (Faruk, 2026-12-27)
        dominant = next((m for m in mechanism_contributions if m.direction == "acidosis"), None)
        significant = [m for m in significant if m is not dominant]
        contributing = [m for m in contributing if m is not dominant]

    pattern_flags: List[str] = []
    if dominant:
        if dominant.identifier == "unmeasured":
            pattern_flags.append("unmeasured_anion")
        if dominant.identifier == "sid" and dominant.direction == "acidosis":
            pattern_flags.append("hyperchloremic_pattern")
        if dominant.identifier == "lactate":
            pattern_flags.append("lactate_dominant")

    lactate_component = next((m for m in mechanism_contributions if m.identifier == "lactate"), None)
    if lactate_component and lactate_component.level in ("significant", "dominant") and "lactate_dominant" not in pattern_flags:
        pattern_flags.append("lactate_significant")

    if sig is not None and sig > SIG_THRESHOLD:
        pattern_flags.append("sig_elevated")

    if total_acidosis > 2 and total_alkalosis > 2:
        pattern_flags.append("masking_present")

    albumin_component = next((m for m in mechanism_contributions if m.identifier == "albumin" and m.direction == "alkalosis"), None)
    if albumin_component and total_acidosis > CLINICAL_SIGNIFICANCE_THRESHOLD:
        pattern_flags.append("masked_acidosis_risk")

    if be >= 0 and dominant and dominant.direction == "acidosis":
        alkalosis_leader = next((m for m in mechanism_contributions if m.direction == "alkalosis"), None)
        dominant = alkalosis_leader

    if abs(total_reference) < CLINICAL_SIGNIFICANCE_THRESHOLD:
        dominant = None
        pattern_flags = []

    return DominanceResult(
        total_metabolic_effect=be,
        all_mechanisms=mechanism_contributions,
        dominant=dominant,
        significant=significant,
        contributing=contributing,
        pattern_flags=pattern_flags,
    )


# Solunumsal durum eşlemesi — tek doğruluk kaynağı: assess_compensation
_RESP_STATUS_MAP = {
    CompensationStatus.APPROPRIATE: "Uygun solunumsal kompanzasyon",
    CompensationStatus.ADDED_RESP_ACIDOSIS: "Eklenmiş respiratuvar asidoz bileşeni",
    CompensationStatus.ADDED_RESP_ALKALOSIS: "Eklenmiş respiratuvar alkaloz bileşeni",
    CompensationStatus.ADDED_RESP_ALKALOSIS_BORDERLINE: "Kompanzasyon sınırında; ek respiratuvar alkaloz bileşeni olabilir",
    CompensationStatus.ADDED_RESP_ACIDOSIS_BORDERLINE: "Kompanzasyon sınırında; ek respiratuvar asidoz bileşeni olabilir",
    CompensationStatus.PRIMARY_RESP_ACIDOSIS_ACUTE: "Primer respiratuvar asidoz ile uyumlu",
    CompensationStatus.PRIMARY_RESP_ACIDOSIS_SUBACUTE: "Primer respiratuvar asidoz ile uyumlu",
    CompensationStatus.PRIMARY_RESP_ACIDOSIS_CHRONIC: "Primer respiratuvar asidoz ile uyumlu",
    CompensationStatus.PRIMARY_RESP_ALKALOSIS_ACUTE: "Primer respiratuvar alkaloz ile uyumlu",
    CompensationStatus.PRIMARY_RESP_ALKALOSIS_SUBACUTE: "Primer respiratuvar alkaloz ile uyumlu",
    CompensationStatus.PRIMARY_RESP_ALKALOSIS_CHRONIC: "Primer respiratuvar alkaloz ile uyumlu",
    CompensationStatus.NONE: "Solunumsal bileşen normal",
    CompensationStatus.VENOUS_NOT_ASSESSED: "",
    CompensationStatus.VENOUS_ACIDEMIA: "",
    CompensationStatus.VENOUS_ALKALEMIA: "",
    CompensationStatus.VENOUS_AMBIGUOUS: "",
}

# Primer respiratuvar bozukluk manşet başlıkları
_PRIMARY_RESP_HEADLINE = {
    CompensationStatus.PRIMARY_RESP_ACIDOSIS_ACUTE: "Primer respiratuvar asidoz ile uyumlu (akut)",
    CompensationStatus.PRIMARY_RESP_ACIDOSIS_SUBACUTE: "Primer respiratuvar asidoz ile uyumlu (subakut)",
    CompensationStatus.PRIMARY_RESP_ACIDOSIS_CHRONIC: "Primer respiratuvar asidoz ile uyumlu (kronik)",
    CompensationStatus.PRIMARY_RESP_ALKALOSIS_ACUTE: "Primer respiratuvar alkaloz ile uyumlu (akut)",
    CompensationStatus.PRIMARY_RESP_ALKALOSIS_SUBACUTE: "Primer respiratuvar alkaloz ile uyumlu (subakut)",
    CompensationStatus.PRIMARY_RESP_ALKALOSIS_CHRONIC: "Primer respiratuvar alkaloz ile uyumlu (kronik)",
}


def analyze_mechanisms(
    be: float,
    sid_effect: float,
    albumin_effect: Optional[float],
    lactate_effect: Optional[float],
    residual_effect: Optional[float],
    sig: Optional[float],
    pco2: float,
    compensation_status: CompensationStatus,
    ph: float = 7.4,
    anion_gap_corrected: Optional[float] = None
) -> MechanismAnalysis:
    """
    Contribution-based mechanism analysis.
    Determines dominant mechanism based on absolute mEq/L contribution, not presence.

    KRİTİK: Ölçülmemiş bileşen (kalan) yalnız metabolik asidoz bağlamında (BE < −2) yorumlanır.
    Laktat yüksek olsa da gösterilir; laktat ve kalan büyüklük sırasıyla listelenir.
    """

    mechanisms: List[Dict[str, Any]] = []

    # SID etkisi
    if abs(sid_effect) > CLINICAL_SIGNIFICANCE_THRESHOLD:
        direction = "acidosis" if sid_effect < 0 else "alkalosis"
        mechanisms.append({
            "identifier": "sid",
            "name": "SID etkisi",
            "description": "Hiperkloremik metabolik asidoz" if direction == "acidosis" else "Hipokloremik metabolik alkaloz",
            "effect": sid_effect,
            "direction": direction,
        })

    # Laktat etkisi
    if lactate_effect is not None and -lactate_effect > LACTATE_THRESHOLD:
        mechanisms.append({
            "identifier": "lactate",
            "name": "Laktat aracılı etki",
            "description": laktat_dili(be),
            "effect": lactate_effect,
            "direction": "acidosis",
        })

    # Albümin etkisi
    if albumin_effect is not None and abs(albumin_effect) > CLINICAL_SIGNIFICANCE_THRESHOLD:
        direction = "alkalosis" if albumin_effect > 0 else "acidosis"
        mechanisms.append({
            "identifier": "albumin",
            "name": "Albümin etkisi",
            "description": f"Zayıf asit {'azalması (hipoalbüminemi)' if direction == 'alkalosis' else 'artışı'} etkisi",
            "effect": albumin_effect,
            "direction": direction,
        })

    # ÖLÇÜLMEMİŞ ANYON/KATYON - KOŞULLU YORUMLAMA
    # Kalan (BE − Na-Cl − albümin − laktat) laktattan zaten arındırılmıştır; laktatın yüksek olması
    # kalanı "açıklanmış" yapmaz. Yorum yalnız metabolik asidoz bağlamında (BE < −2) yapılır.
    should_interpret_sig = False
    if residual_effect is not None and abs(residual_effect) > CLINICAL_SIGNIFICANCE_THRESHOLD:
        if be < -CLINICAL_SIGNIFICANCE_THRESHOLD:
            should_interpret_sig = True

    if should_interpret_sig:
        direction = "acidosis" if residual_effect < 0 else "alkalosis"
        # Girilmeyen laktat/albümin kalanın içinde kalır: o durumda "ölçülmemiş iyon" denmez (B1)
        eksik = [ad for ad, etki in (("laktat", lactate_effect), ("albümin", albumin_effect)) if etki is None]
        if eksik:
            aciklama = f"Kalan etki (girilmeyen {' ve '.join(eksik)} etkisini de içerir)"
        elif direction == "acidosis":
            aciklama = "Kalan etki (ölçülmemiş anyon birikimi ile uyumlu olabilir)"
        else:
            aciklama = "Kalan etki (laboratuvar ve hesap farkından kaynaklanabilir)"
        mechanisms.append({
            "identifier": "unmeasured",
            "name": "Ölçülmemiş bileşen etkisi",
            "description": aciklama,
            "effect": residual_effect,
            "direction": direction,
        })

    dominance_result = determine_metabolic_dominance(
        {
            "be": be,
            "sig": sig,
            "mechanisms": mechanisms,
        },
        [],
    )

    # Pattern tanımlaması - sadece anlamlı durumlarda
    pattern = ""
    if dominance_result.dominant:
        if dominance_result.dominant.identifier == "unmeasured" and should_interpret_sig:
            pattern = (
                "Patern: ölçülmemiş anyon birikimi ile uyumlu (örn. keton birikimi, toksik metabolitler, organik asitler)."
            )
        elif dominance_result.dominant.identifier == "lactate":
            pattern = f"Patern: {laktat_dili(be).lower()}; fizyoloji odaklı, tanı dışı bilgilendirme."

    if "masking_present" in dominance_result.pattern_flags:
        pattern = f"{pattern} Karşıt yönlü metabolik etkiler birbirini kısmen maskeleyebilir.".strip()

    # Solunumsal durum — tek doğruluk kaynağı: assess_compensation çıktısı
    resp_status = _RESP_STATUS_MAP.get(compensation_status, "Solunumsal bileşen normal")

    return MechanismAnalysis(
        total_metabolic_effect=be,
        dominant_mechanism=dominance_result.dominant,
        significant_mechanisms=dominance_result.significant,
        contributing_mechanisms=dominance_result.contributing,
        all_mechanisms=dominance_result.all_mechanisms,
        pattern_description=pattern,
        respiratory_status=resp_status,
        respiratory_details=compensation_status,
    )


def _ve_ile_birlestir(adlar: List[str]) -> str:
    """["K⁺", "Ca²⁺", "Mg²⁺"] -> "K⁺, Ca²⁺ ve Mg²⁺"; tek ad olduğu gibi döner."""
    if len(adlar) <= 1:
        return "".join(adlar)
    return f"{', '.join(adlar[:-1])} ve {adlar[-1]}"


def _meq_metni(deger: float) -> str:
    """Başlıkta etki büyüklüğü: işaretli, bir ondalık, tipografik eksi ("−12.2")."""
    return f"{deger:+.1f}".replace("-", "\u2212")


def _maskelenmis_baslik(component_effects: Optional[Dict[str, Optional[float]]]) -> Optional[str]:
    """
    BE normalken karşıt yönde anlamlı (≥ 2 mEq/L) ölçülen bileşenler birbirini dengeliyorsa "Normal"
    yerine yazılan başlık; yoksa None. Etkiler mekanizma listesinde görünür, başlıkta sayılmaz
    (Faruk, 2026-12-26). Kalan kullanılmaz: BE normalken diğerlerinin tersine kendiliğinden büyür.
    """
    if not component_effects:
        return None
    etkiler = [component_effects.get(ad) or 0.0 for ad in ("sid", "albumin", "lactate")]
    if (min(etkiler) <= -CLINICAL_SIGNIFICANCE_THRESHOLD
            and max(etkiler) >= CLINICAL_SIGNIFICANCE_THRESHOLD):
        return "Belirgin asit-baz bozukluğu yok"
    return None


# Hafif anyon açığı/laktat artışı başlıklarının başı; altlarında asidoz satırı yazılmaz
_HAFIF_GIZLI_BASLIK = "pH ve BE normal;"

# Venöz pCO₂ > 58 iken metabolik değerler normalse başlık (K2; Faruk, 2026-12-28)
_VENOZ_PCO2_BASLIGI = "Metabolik bozukluk yok; venöz pCO₂ yüksek"

# Na − Cl ≤ 31 iken başlık "Normal" demez (Faruk, 2026-12-28)
_DAR_SID_CUMLESI = "sodyuma göre yüksek (Na − Cl "

# Başlık güvencesinde "Normal" sayılan başlıkların başlangıçları (K1, K2; Faruk, 2026-12-28)
_BASLIK_GUVENCE_NORMALLERI = (
    "Normal asit-baz dengesi", "Normal metabolik durum", "Belirgin asit-baz bozukluğu yok",
)


def _gizli_asidoz_cumlesi(kullanilan_ag: float, kalan: float, lactate: Optional[float]) -> str:
    """_gizli_asidoz doğruysa başlık cümlesi: sınırda hafif artış ya da maskelenmiş asidoz."""
    laktat_yuksek = lactate is not None and lactate > LACTATE_THRESHOLD
    if kullanilan_ag < CDS_UNMEASURED_MARKED and (lactate or 0.0) <= CDS_LACTATE_MARKED:
        # Sınırdaki değer sağlıklı kişide de görülür: "maskelenmiş asidoz" denmez (Faruk, 2026-12-27)
        if classify_anion_gap(kullanilan_ag) != "high":
            return f"{_HAFIF_GIZLI_BASLIK} laktat hafif yüksek ({lactate:g} mmol/L), tekrarlanmalı."
        if laktat_yuksek:
            return (f"{_HAFIF_GIZLI_BASLIK} anyon açığı ({kullanilan_ag:.1f}) ve laktat ({lactate:g} mmol/L) hafif "
                    "yüksek, klinikle birlikte değerlendirilmeli.")
        return (f"{_HAFIF_GIZLI_BASLIK} anyon açığı hafif yüksek ({kullanilan_ag:.1f}), klinikle birlikte "
                "değerlendirilmeli.")
    if kalan < CDS_UNMEASURED_MODERATE and laktat_yuksek:
        return f"pH ve BE normal, ancak laktat yüksek ({lactate:g} mmol/L); asidoz maskelenmiş olabilir"
    return "pH ve BE normal, ancak yüksek anyon açıklı asidoz maskelenmiş olabilir"


def _anyon_acigi_basligi(
    ph: float, be: float, hco3: float, ag: float, ag_corrected: Optional[float],
    lactate: Optional[float], sid_effect: float, comp_code: CompensationStatus,
    aralik: SampleRange = SAMPLE_RANGES["arterial"],
) -> Optional[str]:
    """pH/BE'nin gösteremediği iki durumun başlığı: karma bozukluk ve gizli asidoz; ikisi de yoksa None."""
    kalan = _kalan_anyon_acigi(ag, ag_corrected, lactate)
    if _karma_anyon_alkaloz(kalan, sid_effect, comp_code) and comp_code not in _RESP_ALKALOZ_PRIMER:
        return "Yüksek anyon açıklı metabolik asidoz ve metabolik alkaloz birlikte."
    if not _gizli_asidoz(ph, be, hco3, ag, ag_corrected, lactate, comp_code, aralik):
        return None
    kullanilan_ag = ag if ag_corrected is None else ag_corrected
    return _gizli_asidoz_cumlesi(kullanilan_ag, kalan, lactate)


def _sinirda_baslik(
    metin: str, *, ph: float, pco2: float, be: float, venoz: bool, na_cl: float,
    kullanilan_ag: float, lactate: Optional[float], k: Optional[float],
) -> Optional[str]:
    """
    Değer sınırı kıl payı geçtiyse tam tanı yerine yazılacak başlık; koşul uymuyorsa None (Faruk, 2026-12-28).

    Önemli bir bulgu varken yumuşatılmaz: AG ≥ 15, laktat > 2 ya da girilmemiş, K normal dışı, Na − Cl ≤ 31,
    pH belirgin normal dışı, ya da BE ile pCO₂ pH'ı aynı yöne itiyor.
    """
    if metin.startswith((*_BASLIK_GUVENCE_NORMALLERI, _HAFIF_GIZLI_BASLIK)) or metin.endswith(
            ("kontrol edin.", "doğrulayın.")):
        return None
    aralik = SAMPLE_RANGES["venous" if venoz else "arterial"]
    if not (round(aralik.ph[0] - SINIRDA_PH_PAYI, 2) <= ph <= round(aralik.ph[1] + SINIRDA_PH_PAYI, 2)):
        return None
    if (lactate is None or lactate > LACTATE_THRESHOLD or kullanilan_ag >= CDS_UNMEASURED_MODERATE
            or na_cl <= DAR_SID or (k is not None and not CDS_K_LOW <= k <= CDS_K_HIGH)):
        return None
    if venoz:
        be_yon = -1 if -SINIRDA_BE <= be < aralik.be[0] else 0
        be_uygun, pco2_yon = be_yon != 0, 0
        pco2_uygun = aralik.pco2[0] <= pco2 <= aralik.pco2[1]
    else:
        be_yon = 0 if abs(be) < CLINICAL_SIGNIFICANCE_THRESHOLD else (1 if be > 0 else -1)
        be_uygun = abs(be) <= SINIRDA_BE
        pco2_yon = 1 if pco2 > aralik.pco2[1] else (-1 if pco2 < aralik.pco2[0] else 0)
        pco2_uygun = SINIRDA_PCO2[0] <= pco2 <= SINIRDA_PCO2[1]
    if not (be_uygun and pco2_uygun) or be_yon * pco2_yon < 0 or not (be_yon or pco2_yon):
        return None
    yon = "yüksek" if (be_yon or pco2_yon) > 0 else "düşük"
    if be_yon and pco2_yon:
        bulgu = f"BE ({_meq_metni(be)} mEq/L) ve pCO₂ ({pco2:g} mmHg) sınırda {yon}"
    elif be_yon:
        bulgu = f"BE sınırda {yon} ({_meq_metni(be)} mEq/L)"
    else:
        bulgu = f"pCO₂ sınırda {yon} ({pco2:g} mmHg)"
    return f"{bulgu}; klinikle birlikte değerlendirilmeli."


def _baslik_guvencesi(
    metin: str, *, ph_normal: bool, pco2: float, venoz: bool, kullanilan_ag: float,
    kalan: float, lactate: Optional[float], albumin_girildi: bool, na_cl: float, be_normal: bool,
) -> str:
    """
    Başlık zincirinin sonunda tek son kontrol: önemli bulgu başlıktan düşmez (K1, K2, K4; Faruk, 2026-12-28).

    - Değer denetimi isteyen başlık ("kontrol edin.", "doğrulayın.") değişmez.
    - "Normal" sayılan başlıkta ilk uyan: gizli asidoz (pH normal ve AG ≥ 15 ya da laktat > 2), venöz
      pCO₂ > 58 (K2), düşük anyon açığı (AG < 3). Hiçbiri uymazsa K4 eklerine düşer.
    - "Normal" sayılan başlıkta son olarak: Na − Cl ≤ 31 ise klor yüksekliği söylenir (Faruk, 2026-12-28).
    - Öteki başlıklarda başlığın söylemediği kalan AG ≥ 15 ve laktat > 4 bulguları sonuna eklenir (K4).
    """
    if metin.endswith(("kontrol edin.", "doğrulayın.")):
        return metin
    if metin.startswith(_BASLIK_GUVENCE_NORMALLERI):
        if ph_normal and (kullanilan_ag >= CDS_UNMEASURED_MODERATE
                          or (lactate is not None and lactate > LACTATE_THRESHOLD)):
            return _gizli_asidoz_cumlesi(kullanilan_ag, kalan, lactate)
        if venoz and pco2 > SAMPLE_RANGES["venous"].pco2[1]:
            return f"{_VENOZ_PCO2_BASLIGI} ({pco2:g} mmHg)."
        if kullanilan_ag < CDS_AG_LOW:
            if albumin_girildi:
                return f"Anyon açığı düşük ({kullanilan_ag:.1f}); Na, Cl ve albümini doğrulayın."
            return f"Anyon açığı düşük ({kullanilan_ag:.1f}); Na ve Cl’yi doğrulayın."
        if na_cl <= DAR_SID:
            giris = f"{_HAFIF_GIZLI_BASLIK} klor" if ph_normal and be_normal else "Klor"
            return f"{giris} {_DAR_SID_CUMLESI}{na_cl:g}), klinikle birlikte değerlendirilmeli."
    kucuk = metin.lower()
    ekler = []
    if "anyon" not in kucuk and kalan >= CDS_UNMEASURED_MODERATE:
        ekler.append(f"anyon açığı da yüksek ({kullanilan_ag:.1f})")
    if lactate is not None and lactate > CDS_LACTATE_MARKED and "laktat" not in kucuk:
        ekler.append(f"laktat da yüksek ({lactate:g} mmol/L)")
    if not ekler:
        return metin
    return f"{metin.removesuffix('.')}; {', '.join(ekler)}."


def _girilen_be_bozuklugu_gizliyor(ph: float, pco2: float, be_girilen: float,
                                   aralik: SampleRange = SAMPLE_RANGES["arterial"]) -> bool:
    """
    Girilen BE, pH ve pCO2'den hesaplanandan BE_MISMATCH_THRESHOLD'dan çok farklı VE metabolik bozukluğu
    göstermiyor (|BE| ≤ 2 ya da ters işaretli) mi? Örneğin pH 7.10, pCO2 25 iken BE 0 olamaz.

    Fark tek başına yetmez: ağır asidozda doğru okunmuş tam kan BE'si (BE-B) de hesaplanan SBE'den
    2'den çok sapabilir (Lang & Zander 2002 formülüyle ~4'e kadar); o hastada yorum sürmelidir.
    """
    # Elle girilen HCO3 de yanlış olabilir; karşılaştırma yalnız pH ve pCO2 iledir
    beklenen = calculate_be(ph, calculate_hco3(ph, pco2))
    if check_be_consistency(be_girilen, beklenen)[0]:
        return False
    if aralik.ph[0] <= ph <= aralik.ph[1] and aralik.be[0] <= beklenen <= aralik.be[1]:
        if aralik == SAMPLE_RANGES["arterial"]:
            return True  # pH, pCO2 ve hesaplanan BE normal: girilen değer olmayan bir bozukluk gösteriyor
        # Venözde normal aralıktaki girilen BE, normal pH ve hesaplanan BE ile çelişki sayılmaz
        return not (aralik.be[0] <= be_girilen <= aralik.be[1])
    return (aralik.be[0] <= be_girilen <= aralik.be[1]) or be_girilen * beklenen < 0


def _uyusmayan_girdiler(ph: float, pco2: float, be: Optional[float], hco3: Optional[float],
                        aralik: SampleRange = SAMPLE_RANGES["arterial"]) -> str:
    """Girilen BE ve HCO3'ten metabolik durumu yanlış gösterenlerin adı ("BE", "HCO₃", "BE ve HCO₃") ya da ""."""
    adlar = []
    if be is not None and _girilen_be_bozuklugu_gizliyor(ph, pco2, be, aralik):
        adlar.append("BE")
    if hco3 is not None and _girilen_be_bozuklugu_gizliyor(ph, pco2, calculate_be(ph, hco3), aralik):
        adlar.append("HCO₃")
    return " ve ".join(adlar)


def _sinirda_ph_laktat_cumlesi(ad: str, lactate: Optional[float]) -> Optional[str]:
    """Sınırda pH başlığında laktat > 2 ise cümle; laktat girilmediyse ya da ≤ 2 ise None (Faruk'un onayı, 2026-12-27)."""
    if lactate is None or lactate <= LACTATE_THRESHOLD:
        return None
    if lactate > CDS_LACTATE_MARKED:
        return f"Laktat yüksek ({lactate:g} mmol/L); hafif {ad} eşlik ediyor."
    return f"Hafif {ad}; laktat hafif yüksek ({lactate:g} mmol/L), tekrarlanmalı."


def _sinirda_ph_basligi(ph: float, lactate: Optional[float] = None) -> Optional[str]:
    """
    pCO2 ve BE normal sınırlardayken pH normal dışıysa başlık cümlesi; pH normalse None.
    pH < 7.35 asidemi, > 7.45 alkalemidir (MSD Manual, Acid-Base Disorders); "Normal" denmez.
    Laktat yüksekse cümle laktatı da söyler; başlığın çıktığı hastalar değişmez.
    """
    if PH_NORMAL_LOW <= ph <= PH_NORMAL_HIGH:
        return None
    ad = "asidemi" if ph < PH_NORMAL_LOW else "alkalemi"
    return _sinirda_ph_laktat_cumlesi(ad, lactate) or (
        f"Hafif {ad}; solunumsal ve metabolik bileşenler tek başına sınırı aşmıyor.")


def _venoz_sinirda_ph_basligi(ph: float, pco2: float, be: float,
                              lactate: Optional[float] = None) -> Optional[str]:
    """Venözde pH > 7.43, BE normal ve pCO₂ ≥ 38 iken hafif alkalemi başlığı (3.3); değilse None.
    Laktat yüksekse cümle laktatı da söyler; başlığın çıktığı hastalar değişmez."""
    aralik = SAMPLE_RANGES["venous"]
    if ph > aralik.ph[1] and aralik.be[0] <= be <= aralik.be[1] and pco2 >= aralik.pco2[0]:
        return _sinirda_ph_laktat_cumlesi("alkalemi", lactate) or VENOUS_TEXTS["headline_mild_alkalemia"]
    return None


def _en_buyuk_pay_cumlesi(
    be: float,
    component_effects: Dict[str, Optional[float]],
    ag_yuksek: bool = False,
) -> Optional[str]:
    """
    Baz açığının (fazlasının) en büyük payı açıklanamayan kalan ise başlık cümlesi; değilse None.

    Karşılaştırma yalnızca baz açığıyla aynı yöndeki etkiler arasında yapılır (karşıt yönlü bir etki
    açığa "pay" değildir). Laktat ya da albümin girilmediyse kalan onların payını da içerir; bu durumda
    "ölçülmemiş anyon" denmez, eksik değerler söylenir.
    """
    if abs(be) < CLINICAL_SIGNIFICANCE_THRESHOLD:
        return None
    yon = -1 if be < 0 else 1
    adaylar = {
        ad: etki for ad, etki in component_effects.items()
        if etki is not None and etki * yon >= CLINICAL_SIGNIFICANCE_THRESHOLD
    }
    if not adaylar or max(adaylar, key=lambda ad: abs(adaylar[ad])) != "residual":
        return None

    kalan = adaylar["residual"]
    giris = "Baz açığının" if be < 0 else "Baz fazlasının"
    cumle = f"{giris} en büyük payı açıklanamayan kalan ({_meq_metni(kalan)} mEq/L)"
    eksik = [
        ad for ad, anahtar in (("laktat", "lactate"), ("albümin", "albumin"))
        if component_effects.get(anahtar) is None
    ]
    if eksik:
        return f"{cumle}; girilmeyen {' ve '.join(eksik)} etkisini de içerir."
    if kalan > 0:
        # "Ölçülmemiş katyon" klinikte kullanılan bir terim değil (Faruk, 2026-12-26); kalan _alkaloz_kalan_notu'nda
        return f"Metabolik alkaloz ile uyumlu (BE {_meq_metni(be)} mEq/L)."
    if ag_yuksek:
        return ("Yüksek anyon açıklı metabolik asidoz ile uyumlu; ölçülmemiş anyonlar baskın "
                f"({_meq_metni(kalan)} mEq/L).")
    return f"{cumle}; ölçülmemiş anyonlarla uyumlu olabilir."


def _alkaloz_kalan_notu(component_effects: Dict[str, Optional[float]]) -> str:
    """Alkalozda en büyük pay kalan ise başlığın altındaki not; laktat ya da albümin girilmediyse boş."""
    if component_effects.get("lactate") is None or component_effects.get("albumin") is None:
        return ""
    bilinen = [ad for ad, anahtar in (("klor düşüklüğü", "sid"), ("düşük albümin", "albumin"))
               if round(component_effects.get(anahtar) or 0, 1) > 0]
    giris = ""
    if bilinen:
        metin = " ve ".join(bilinen)
        giris = f"{metin[0].upper()}{metin[1:]} bunun bir kısmını açıklıyor. "
    return (f"{giris}Kalan fark ({_meq_metni(component_effects['residual'])} mEq/L) "
            "laboratuvar ve hesap farkından kaynaklanabilir.")


# Bozukluk bildirmeyen başlıklar; altlarında asidoz/alkaloz yorumu da yazılmaz (Faruk, 2026-12-26)
_NORMAL_BASLIKLAR = ("Normal asit-baz dengesi", "Normal metabolik durum")


# Sınırda başlığın altında yazılmayan notlar (tanı adı ve neden listesi içerirler)
_SINIRDA_YAZILMAYAN_NOTLAR = ("hiperkloremi", "metabolik_alkaloz", "solunumsal_asidoz", "solunumsal_alkaloz")

_IKI_ASIDOZ_BASLIGI = "Respiratuvar asidoz ve metabolik asidoz birlikte."


def _na_cl_suphesi(na: float, cl: float) -> bool:
    """Na ile Cl yer değiştirmiş olabilir mi? Cl ≥ Na beklenmez; takas denetiminin her düzeyi de sayılır."""
    return cl >= na or analyze_na_cl_swap_suspicion(na, cl).is_suspicious


def _mekanizma_rozetleri(be: float, etkiler: Dict[str, Optional[float]],
                         mekanizmalar: List[MechanismContribution],
                         aralik: SampleRange = SAMPLE_RANGES["arterial"]) -> Dict[str, str]:
    """
    Katkı satırlarının rozeti: {"sid" | "albumin" | "lactate" | "residual": "dominant" | "significant"}.

    "dominant" en çok bir tanedir: BE bozukken, bozukluk yönündeki en büyük etki. Kalan pozitifse (hesap
    farkı) ya da laktat/albümin girilmediği için onların payını içeriyorsa rozet almaz; en büyük pay oysa
    hiçbir satır "dominant" sayılmaz.
    """
    kalan_yorumlanamaz = ((etkiler["residual"] or 0.0) > 0 or etkiler["lactate"] is None
                          or etkiler["albumin"] is None)
    duzey = {("residual" if m.identifier == "unmeasured" else m.identifier): m.level for m in mekanizmalar}
    anlamli = {ad: e for ad, e in etkiler.items()
               if e is not None and abs(e) > CLINICAL_SIGNIFICANCE_THRESHOLD}
    rozetler = {}
    for ad in anlamli:
        if ad == "residual" and kalan_yorumlanamaz:
            continue
        if duzey.get(ad, "significant") in ("dominant", "significant"):
            rozetler[ad] = "significant"
    if not (aralik.be[0] <= be <= aralik.be[1]):
        ayni_yon = [ad for ad, e in anlamli.items() if e * be > 0]
        en_buyuk = max(ayni_yon, key=lambda ad: abs(anlamli[ad]), default=None)
        if en_buyuk is not None and not (en_buyuk == "residual" and kalan_yorumlanamaz):
            rozetler[en_buyuk] = "dominant"
    return rozetler


def generate_headline(
    mechanism_analysis: MechanismAnalysis,
    ph: float,
    pco2: float,
    be: float,
    dominant_disorder: str = "",
    compensation_status: CompensationStatus = CompensationStatus.NONE,
    component_effects: Optional[Dict[str, Optional[float]]] = None,
    kompanzasyonu_asiyor: bool = False,
    uyusmayan_girdi: str = "",
    ag_yuksek: bool = False,
    anyon_acigi_basligi: Optional[str] = None,
    na_cl_suphesi: bool = False,
    gaz_suphesi: bool = False,
    eslik_eden_anyon_asidozu: bool = False,
    kalan_anyon: float = 0.0,
    negatif_ag: Optional[float] = None,
    sample_type: str = "arterial",
    lactate: Optional[float] = None,
) -> Headline:
    """
    Generate mechanism-based headline (non-diagnostic).

    KRİTİK: Primer respiratuvar bozuklukları düzgün raporla.
    Mekanizma sırası mEq/L katkısına göredir; başlıkta etkiler yüzde değil mEq/L olarak yazılır.

    component_effects: {"sid", "albumin", "lactate", "residual"} etkileri (mEq/L). Verilirse ve baz
    açığının en büyük payı açıklanamayan kalan ise başlık bunu söyler (mekanizma listesi artığı dışarıda
    bıraksa bile).
    anyon_acigi_basligi: karma ya da gizli bozukluk cümlesi (_anyon_acigi_basligi); varsa metabolik
    başlığın yerine geçer.
    uyusmayan_girdi: pH ve pCO2 ile uyuşmayan elle girilmiş değerin adı (_uyusmayan_girdiler).
    kalan_anyon: laktat çıkarılınca kalan (düzeltilmiş) anyon açığı.
    negatif_ag: 0'ın altındaki (düzeltilmiş) anyon açığı; değilse None.
    lactate: sınırda pH başlığında kullanılır; > 2 ise cümle laktatı da söyler.
    """

    dominant_str = ""
    significant_list = []
    contributing_list = []
    residual_largest = False
    laktat_baslikta = False

    # ÖNCE PRİMER RESPİRATUVAR BOZUKLUKLARı KONTROL ET
    aralik = SAMPLE_RANGES["venous"] if sample_type == "venous" else SAMPLE_RANGES["arterial"]
    is_acidemia = ph < aralik.ph[0]
    is_alkalemia = ph > aralik.ph[1]
    is_resp_acidosis = False if sample_type == "venous" else pco2 > PCO2_NORMAL_HIGH
    is_resp_alkalosis = False if sample_type == "venous" else pco2 < PCO2_NORMAL_LOW
    is_be_normal = aralik.be[0] <= be <= aralik.be[1]

    # Na ve Cl yer değiştirmiş görünüyorsa hiçbir yorum yazılmaz: önce değerlere bakılmalı (Faruk, 2026-12-26)
    if na_cl_suphesi:
        return Headline(
            dominant_mechanism="Na ve Cl yer değiştirmiş olabilir; değerleri kontrol edin.",
            significant_mechanisms=[],
            contributing_mechanisms=[],
            respiratory_status=mechanism_analysis.respiratory_status,
            pattern_note="",
        )

    # pH ve pCO2 bağdaşmıyorsa solunumsal durum da yazılmaz: ikisi de bu değerlerden çıkar (Faruk, 2026-12-27)
    if gaz_suphesi:
        return Headline(
            dominant_mechanism="pH ve pCO₂ değerlerini kontrol edin.",
            significant_mechanisms=[],
            contributing_mechanisms=[],
            respiratory_status="",
            pattern_note="",
        )

    # pH normalken "primer respiratuvar alkaloz" sonucu girilen BE/HCO3'e dayanır; o değer yanlışsa yazılmaz.
    # Hiperkapni pCO2'den bellidir, başlığı kalır.
    ph_normal = not (is_acidemia or is_alkalemia)
    dayanaksiz_alkaloz = bool(uyusmayan_girdi) and ph_normal and compensation_status in _RESP_ALKALOZ_PRIMER

    # Primer respiratuvar bozukluk kontrolü — tek kaynak: comp_status
    if compensation_status in _PRIMARY_RESP_HEADLINE and not dayanaksiz_alkaloz:
        if eslik_eden_anyon_asidozu and compensation_status in _RESP_ALKALOZ_PRIMER:
            # Yalnız solunumu söyleyen başlık salisilat/sepsis hastasında yanıltır (Faruk, 2026-12-27)
            return Headline(
                dominant_mechanism="Respiratuvar alkaloz ve yüksek anyon açıklı metabolik asidoz birlikte.",
                significant_mechanisms=[],
                contributing_mechanisms=[],
                respiratory_status=mechanism_analysis.respiratory_status,
                pattern_note="",
            )
        resp_basligi = _PRIMARY_RESP_HEADLINE[compensation_status]
        if compensation_status in _RESP_ASIDOZ_PRIMER and not uyusmayan_girdi:
            # Hiperkapniye anyon açığı da eşlik ediyorsa başlık ikisini de söyler (Faruk, 2026-12-27)
            if kalan_anyon >= CDS_UNMEASURED_MARKED:
                return Headline(
                    dominant_mechanism="Respiratuvar asidoz ve yüksek anyon açıklı metabolik asidoz birlikte.",
                    significant_mechanisms=[],
                    contributing_mechanisms=[],
                    respiratory_status=mechanism_analysis.respiratory_status,
                    pattern_note="",
                )
            if kalan_anyon >= CDS_UNMEASURED_MODERATE:
                resp_basligi = "Respiratuvar asidoz; yüksek anyon açıklı metabolik asidoz eşlik ediyor olabilir."
        significant_list = []
        dm = mechanism_analysis.dominant_mechanism
        if dm:
            # Respiratuvar asidozun kompanzasyonu alkaloz yönlü, respiratuvar alkalozunki asidoz yönlüdür.
            # Aynı yöndeki bir metabolik mekanizma kompanzasyon değil, eşlik eden bir süreçtir.
            # Kompanzasyon renaldir (HCO3/klorür) ve Na−Cl (SID) etkisinde görünür; laktat, kalan ve
            # albümin yönü ne olursa olsun kompanzasyon sayılmaz (Faruk'un kararı, Adım 8b).
            kompanzasyon_yonu = "alkalosis" if compensation_status in _RESP_ASIDOZ_PRIMER else "acidosis"
            if dm.identifier != "sid" or dm.direction != kompanzasyon_yonu:
                etiket = "Eşlik eden"
            elif kompanzasyonu_asiyor:
                etiket = "Beklenen kompanzasyonu aşan; eşlik eden metabolik bozukluk olabilir"
            else:
                etiket = "Sekonder/kompansatuar"
            significant_list.append(f"{etiket}: {dm.description}")
        return Headline(
            dominant_mechanism=resp_basligi,
            significant_mechanisms=significant_list,
            contributing_mechanisms=[],
            respiratory_status=mechanism_analysis.respiratory_status,
            pattern_note="",
        )

    # Girilen BE bozukluğu gizliyorsa ona dayanan hiçbir metabolik cümle yazılmaz (Faruk, 2026-12-26)
    if uyusmayan_girdi:
        if not ph_normal:
            uyari = (f"{'Asidemi' if is_acidemia else 'Alkalemi'}; girilen {uyusmayan_girdi}, pH ve pCO₂ ile "
                     "uyuşmuyor, değerleri kontrol edin.")
        else:
            uyari = f"Girilen {uyusmayan_girdi}, pH ve pCO₂ ile uyuşmuyor; değerleri kontrol edin."
        return Headline(
            dominant_mechanism=uyari,
            significant_mechanisms=[],
            contributing_mechanisms=[],
            respiratory_status=mechanism_analysis.respiratory_status,
            pattern_note="",
        )

    # Venözde R4/R5/R6 başlığı: Na/Cl, pH–pCO₂ ve girilen BE/HCO₃ denetimlerinden sonra (3.3)
    if sample_type == "venous":
        venoz_baslik = _venoz_basligi(compensation_status, pco2, kalan_anyon)
        if venoz_baslik is not None:
            return Headline(
                dominant_mechanism=venoz_baslik,
                significant_mechanisms=[],
                contributing_mechanisms=[],
                respiratory_status=mechanism_analysis.respiratory_status,
                pattern_note="",
            )

    # Metabolik asidozda pCO2 düşmeliydi: 45'in üstü ikinci bir bozukluktur (Faruk, 2026-12-27)
    iki_asidoz = be < -CLINICAL_SIGNIFICANCE_THRESHOLD and is_resp_acidosis

    # Negatif anyon açığında Na/Cl'ye dayanan yorum yazılmaz; hiperkapni bundan etkilenmez, başlıkta kalır
    if negatif_ag is not None:
        return Headline(
            dominant_mechanism=_IKI_ASIDOZ_BASLIGI if iki_asidoz else (
                f"Anyon açığı negatif ({_meq_metni(negatif_ag)}); Na ve Cl'yi doğrulayın."),
            significant_mechanisms=[],
            contributing_mechanisms=[],
            respiratory_status=mechanism_analysis.respiratory_status,
            pattern_note="",
        )

    # METABOLİK BOZUKLUKLARı RAPORLA (respiratuvar primer değilse)
    # Arteriyelde |BE| < 2 (sınır 2.0 ayrı ele alınır); venözde BE'nin kendisi aralığa göre normal mi?
    be_normal_baslik = (aralik.be[0] <= be <= aralik.be[1] if sample_type == "venous"
                        else abs(be) < CLINICAL_SIGNIFICANCE_THRESHOLD)
    sinirda_baslik = (_venoz_sinirda_ph_basligi(ph, pco2, be, lactate) if sample_type == "venous"
                      else _sinirda_ph_basligi(ph, lactate))
    if anyon_acigi_basligi:
        dominant_str = anyon_acigi_basligi
        dm = mechanism_analysis.dominant_mechanism
        if dm is not None:
            significant_list.append(f"{dm.description} ({_meq_metni(dm.effect_meq)} mEq/L)")
    elif be_normal_baslik and not (is_resp_acidosis or is_resp_alkalosis):
        dominant_str = (sinirda_baslik or _maskelenmis_baslik(component_effects)
                        or _NORMAL_BASLIKLAR[0])
    elif component_effects is not None and _en_buyuk_pay_cumlesi(be, component_effects, ag_yuksek):
        dominant_str = _en_buyuk_pay_cumlesi(be, component_effects, ag_yuksek)
        residual_largest = True
    elif mechanism_analysis.dominant_mechanism:
        dm = mechanism_analysis.dominant_mechanism
        # Format: "Mechanism (−11.0 mEq/L)"
        dominant_str = f"{dm.description} ({_meq_metni(dm.effect_meq)} mEq/L)"
        laktat = -((component_effects or {}).get("lactate") or 0.0)
        if dm.identifier == "sid" and dm.direction == "acidosis" and laktat > CDS_LACTATE_MARKED:
            dominant_str += f" ve laktat yüksekliği ({laktat:g} mmol/L) birlikte."
            laktat_baslikta = True
    else:
        if be < -CLINICAL_SIGNIFICANCE_THRESHOLD:
            dominant_str = "Metabolik asidoz (mekanizma belirlenemedi)"
        elif be > CLINICAL_SIGNIFICANCE_THRESHOLD:
            dominant_str = "Metabolik alkaloz (mekanizma belirlenemedi)"
        else:
            # |BE| tam sınırda (2.0) ya da pCO2 normal dışı
            solunum_normal = not (is_resp_acidosis or is_resp_alkalosis)
            dominant_str = (sinirda_baslik if solunum_normal else None) or _NORMAL_BASLIKLAR[1]

    # Başlık artığı söylüyorsa mekanizma listesinin baskın mekanizması başlıktan düşer; bilgi kaybolmasın
    # diye anlamlı mekanizmalara taşınır. Artığın kendisi (ölçülmemiş bileşen) zaten başlık cümlesindedir.
    if residual_largest:
        dm = mechanism_analysis.dominant_mechanism
        if dm is not None and dm.identifier != "unmeasured":
            significant_list.append(f"{dm.description} ({_meq_metni(dm.effect_meq)} mEq/L)")

    if dominant_str in _NORMAL_BASLIKLAR or dominant_str.startswith(_HAFIF_GIZLI_BASLIK):
        # "Normal" (ya da hafif artış) başlığının altında bozukluk sayan satır yazılmaz; etkiler mekanizma listesinde görünür
        return Headline(
            dominant_mechanism=dominant_str,
            significant_mechanisms=[],
            contributing_mechanisms=[],
            respiratory_status=mechanism_analysis.respiratory_status,
            pattern_note="",
        )

    # Significant mechanisms
    for sm in mechanism_analysis.significant_mechanisms:
        if (residual_largest and sm.identifier == "unmeasured") or (laktat_baslikta and sm.identifier == "lactate"):
            continue
        significant_list.append(f"{sm.description} ({_meq_metni(sm.effect_meq)} mEq/L)")

    # Contributing mechanisms
    for cm in mechanism_analysis.contributing_mechanisms:
        if (residual_largest and cm.identifier == "unmeasured") or (laktat_baslikta and cm.identifier == "lactate"):
            continue
        # Listeye giren her bileşen zaten |etki| ≥ 2 mEq/L (determine_metabolic_dominance); yüzde kuralı yok
        contributing_list.append(f"{cm.name} ({_meq_metni(cm.effect_meq)} mEq/L)")

    # Baskın mekanizma, significant listesinde de yer alabiliyor: aynı satır iki kez yazılmaz
    significant_list = [s for s in dict.fromkeys(significant_list) if s != dominant_str]

    # Pattern note
    pattern_note = mechanism_analysis.pattern_description
    dm = mechanism_analysis.dominant_mechanism
    if residual_largest or anyon_acigi_basligi or (dm is not None and dm.identifier == "lactate"):
        # Başlık artığı, karma ya da gizli bozukluğu söylüyorsa patern cümlesi çelişirdi; laktatta ise
        # başlığı tekrarlardı. Yalnızca "karşıt etkiler maskeleyebilir" uyarısı kalır
        maske = "Karşıt yönlü metabolik etkiler birbirini kısmen maskeleyebilir."
        pattern_note = maske if maske in pattern_note else ""
        if residual_largest and be > 0:
            pattern_note = " ".join(filter(None, (_alkaloz_kalan_notu(component_effects), pattern_note)))

    if iki_asidoz:
        # Metabolik neden başlıktan hemen alttaki satıra iner
        if "belirlenemedi" not in dominant_str:
            significant_list.insert(0, dominant_str.removesuffix("."))
        dominant_str = _IKI_ASIDOZ_BASLIGI

    return Headline(
        dominant_mechanism=dominant_str,
        significant_mechanisms=significant_list,
        contributing_mechanisms=contributing_list,
        respiratory_status=mechanism_analysis.respiratory_status,
        pattern_note=pattern_note
    )


# === YENİ: KLASİK KARŞILAŞTIRMA ===

def generate_classic_comparison(
    hco3: float, be: float, sid_effect: float,
    albumin_gl: Optional[float], albumin_effect: Optional[float],
    anion_gap: float, anion_gap_corrected: Optional[float],
    sig: Optional[float],
    aralik: SampleRange = SAMPLE_RANGES["arterial"],
) -> ClassicComparison:
    """Klasik yaklaşıma göre fark analizi"""

    differences = []
    missed = []
    advantage = ""

    # HCO3 normal ama SID düşük
    if aralik.hco3[0] <= hco3 <= aralik.hco3[1] and sid_effect < -CLINICAL_SIGNIFICANCE_THRESHOLD:
        differences.append(CLASSIC_COMPARISON["hco3_normal_sid_low"])
        missed.append("SID düşük - güçlü iyon asidozu ile uyumlu")

    # BE normal ama SID düşük
    if aralik.be[0] <= be <= aralik.be[1] and sid_effect < -CLINICAL_SIGNIFICANCE_THRESHOLD:
        differences.append(CLASSIC_COMPARISON["normal_be_low_sid"])
        missed.append("Maskelenmiş asidoz olabilir")
    
    # Albümin maskeleme — yalnız maskelenecek bir asidoz varsa (BE ya da Na−Cl etkisi anlamlı negatif)
    asidoz_var = be < -CLINICAL_SIGNIFICANCE_THRESHOLD or sid_effect < -CLINICAL_SIGNIFICANCE_THRESHOLD
    if albumin_gl is not None and albumin_gl < ALBUMIN_LOW_GL and albumin_effect is not None and asidoz_var:
        if albumin_effect > CLINICAL_SIGNIFICANCE_THRESHOLD:
            differences.append(CLASSIC_COMPARISON["albumin_masking"])
            missed.append("Hipoalbüminemi maskeleme etkisi")
    
    # AG vs SIG farkı
    if anion_gap_corrected is not None and sig is not None:
        if classify_anion_gap(anion_gap) != "high" and sig > SIG_HIGH:
            differences.append(CLASSIC_COMPARISON["ag_vs_sig"])
            missed.append("AG normal ama SIG yüksek")
    
    # Karşıt etkiler — ikisi de anlamlı (≥ 2 mEq/L) olmalı
    if (albumin_effect is not None
            and abs(albumin_effect) >= CLINICAL_SIGNIFICANCE_THRESHOLD
            and abs(sid_effect) >= CLINICAL_SIGNIFICANCE_THRESHOLD):
        if (albumin_effect > 0 and sid_effect < 0) or (albumin_effect < 0 and sid_effect > 0):
            differences.append(CLASSIC_COMPARISON["mixed_hidden"])
            missed.append("Karşıt etkiler birbirini maskelemiş olabilir")
    
    # Fark varsa kapanış cümlesi yazılmaz (reklam tonlu; farklar ve "gözden kaçabilecekler" yeterli)
    if differences:
        advantage = ""
    else:
        advantage = "Bu vakada klasik ve Stewart yaklaşımları benzer sonuç veriyor."
    
    return ClassicComparison(differences=differences, missed_by_classic=missed, stewart_advantage=advantage)


# === YENİ: CDS NOT OLUŞTURMA ===

def _kalan_anyon_acigi(ag: float, ag_corrected: Optional[float], lactate: Optional[float]) -> float:
    """Albümine göre düzeltilmiş anyon açığından (yoksa ölçülenden) laktat çıkarılınca kalan (mmol/L)."""
    return round((ag if ag_corrected is None else ag_corrected) - (lactate or 0.0), 1)


def _karma_anyon_alkaloz(kalan: float, sid_effect: float, comp_code: CompensationStatus) -> bool:
    """Yüksek anyon açıklı asidoz + metabolik alkaloz. Primer respiratuvar asidozda düşük klor kompanzasyondur."""
    return (kalan >= CDS_UNMEASURED_MODERATE and sid_effect > CDS_CHLORIDE_MARKED
            and comp_code not in _RESP_ASIDOZ_PRIMER)


def _gizli_asidoz(ph: float, be: float, hco3: float, ag: float, ag_corrected: Optional[float],
                  lactate: Optional[float], comp_code: CompensationStatus,
                  aralik: SampleRange = SAMPLE_RANGES["arterial"]) -> bool:
    """pH, BE ve HCO3 normalken (düzeltilmiş) anyon açığı yüksek ya da laktat > 2 mi?"""
    normal = (aralik.ph[0] <= ph <= aralik.ph[1] and aralik.be[0] <= be <= aralik.be[1]
              and aralik.hco3[0] <= hco3 <= aralik.hco3[1])
    if not normal or comp_code in _RESP_ASIDOZ_PRIMER or comp_code in _RESP_ALKALOZ_PRIMER:
        return False
    yuksek_ag = classify_anion_gap(ag if ag_corrected is None else ag_corrected) == "high"
    return yuksek_ag or (lactate is not None and lactate > LACTATE_THRESHOLD)


def _olculmemis_anyon_notu(kalan: float, lactate: Optional[float], asidoz: bool) -> Optional[CDSNote]:
    M = CDS_NOTES
    laktat_yok = lactate is None
    if kalan < CDS_UNMEASURED_MODERATE:
        if not asidoz:
            return None
        baslik = M["anion_low_no_lactate"] if laktat_yok else M["anion_low"]
        return CDSNote("olculmemis_anyon", "Ölçülmemiş anyon", baslik, [M["anion_low_caveat"]])

    satirlar = []
    belirgin = kalan >= CDS_UNMEASURED_MARKED
    laktat_yuksek = lactate is not None and lactate > LACTATE_THRESHOLD
    # Laktat asıl nedense (şok) böbrek yetmezliği, değilse ketoasidoz önde yazılır (Faruk, 2026-12-27)
    laktat_belirgin = lactate is not None and lactate > CDS_LACTATE_MARKED
    baslik = M[f"anion_{'marked' if belirgin else 'moderate'}{'_with_lactate' if laktat_yuksek else ''}"]
    if laktat_yok:
        satirlar.append(M["anion_causes_no_lactate"])
    else:
        satirlar.append(M["anion_causes_marked_with_lactate" if belirgin and laktat_belirgin else "anion_causes"])
    if belirgin:
        satirlar.append(M["anion_toxins"])
    elif laktat_yuksek:
        satirlar.append(M["anion_sepsis"])
    if belirgin and laktat_belirgin:
        satirlar.append(M["anion_tests_marked_with_lactate"])
    else:
        satirlar.append(M["anion_tests_marked" if belirgin else "anion_tests"].format(
            laktat="laktat, " if laktat_yok else ""))
    satirlar.append(M["anion_euglycemic"])
    satirlar.append(M["anion_marked_caveat"] if belirgin else M["anion_moderate_caveat"])
    return CDSNote("olculmemis_anyon", "Ölçülmemiş anyon", baslik, satirlar)


def _dusuk_anyon_notu(kullanilan_ag: float, duzeltilmis: bool) -> Optional[CDSNote]:
    """(Düzeltilmiş) anyon açığı 3'ün altındaysa ölçüm denetimi ve nedenler (Faruk'un onayı, 2026-12-27)."""
    if kullanilan_ag >= CDS_AG_LOW:
        return None
    if kullanilan_ag < 0:
        baslik = f"Anyon açığı negatif ({_meq_metni(kullanilan_ag)}); Na ve Cl'yi doğrulayın."
        return CDSNote("dusuk_anyon", "Düşük anyon açığı", baslik, [CDS_NOTES["ag_low_causes"]])
    baslik = f"{'Düzeltilmiş anyon' if duzeltilmis else 'Anyon'} açığı düşük ({kullanilan_ag:.1f})."
    return CDSNote("dusuk_anyon", "Düşük anyon açığı", baslik, [CDS_NOTES["ag_low_check"], CDS_NOTES["ag_low_causes"]])


def _laktat_notu(lactate: Optional[float], asidoz: bool) -> Optional[CDSNote]:
    if lactate is None or lactate <= LACTATE_THRESHOLD:
        return None
    if lactate > CDS_LACTATE_VERY_HIGH:
        derece, satirlar = "çok", CDS_NOTES["lactate_very_high"]
    elif lactate > CDS_LACTATE_MARKED:
        derece, satirlar = "belirgin", CDS_NOTES["lactate_marked"]
    else:
        derece, satirlar = "hafif", CDS_NOTES["lactate_mild"]
    katki = " ve asidoza katkıda bulunuyor" if asidoz else ""
    return CDSNote("laktat", "Laktat", f"Laktat {derece} yüksek ({lactate:g} mmol/L){katki}.", list(satirlar))


def _hiperkloremi_notu(sid_effect: float, kalan: float, na: float, k: Optional[float]) -> Optional[CDSNote]:
    M = CDS_NOTES
    if sid_effect >= -CLINICAL_SIGNIFICANCE_THRESHOLD:
        return None
    satirlar = []
    if sid_effect >= -CDS_CHLORIDE_MARKED:
        baslik = M["chloride_mild"]
    else:
        if kalan >= CDS_UNMEASURED_MODERATE:
            baslik = ("Yüksek anyon açıklı ve hiperkloremik asidoz birlikte "
                      f"(klor etkisi {_meq_metni(sid_effect)} mEq/L).")
            satirlar = [M["chloride_with_anion"], M["chloride_tests"]]
        else:
            baslik = f"Hiperkloremik asidoz ({_meq_metni(sid_effect)} mEq/L)."
            satirlar = [M["chloride_causes"], M["chloride_tests"], M["chloride_dka_recovery"]]
        if k is not None and k > CDS_K_HIGH:
            satirlar.append(M["chloride_k_high"])
        elif k is not None and k < CDS_K_LOW:
            satirlar.append(M["chloride_k_low"])
        if na < CDS_NA_LOW:
            satirlar.append(M["chloride_na_low"])
    return CDSNote("hiperkloremi", "Hiperkloremi", baslik, satirlar)


def _alkaloz_ekleri(ph: float, k: Optional[float]) -> List[str]:
    ekler = []
    if ph >= CDS_SEVERE_ALKALEMIA_PH:
        ekler.append(CDS_NOTES["alkalosis_severe"])
    if k is not None and k < CDS_K_LOW:
        ekler.append(CDS_NOTES["alkalosis_k_low"])
    return ekler


def _metabolik_alkaloz_notu(sid_effect: float, albumin_effect: Optional[float], kalan: float,
                            ph: float, k: Optional[float]) -> Optional[CDSNote]:
    M = CDS_NOTES
    alb = albumin_effect or 0.0
    if max(sid_effect, alb) <= CLINICAL_SIGNIFICANCE_THRESHOLD:
        return None
    if sid_effect >= alb:
        baslik = f"Hipokloremik metabolik alkaloz ({_meq_metni(sid_effect)} mEq/L)."
        satirlar = [*M["alkalosis_chloride"], M["device_gap"]]
    else:
        baslik = f"Alkaloz yönündeki etki büyük ölçüde düşük albüminden ({_meq_metni(alb)} mEq/L)."
        satirlar = [M["alkalosis_albumin"]]
    if kalan >= CDS_UNMEASURED_MODERATE:
        satirlar.insert(0, M["alkalosis_anion"])
    return CDSNote("metabolik_alkaloz", "Metabolik alkaloz", baslik, satirlar + _alkaloz_ekleri(ph, k))


def _solunum_notu(ph: float, pco2: float, be: float, lactate: Optional[float], kalan: float,
                  comp_code: CompensationStatus) -> Optional[CDSNote]:
    M = CDS_NOTES
    asidoz = ("solunumsal_asidoz", "Solunumsal asidoz")
    alkaloz = ("solunumsal_alkaloz", "Solunumsal alkaloz")
    if comp_code == CompensationStatus.PRIMARY_RESP_ACIDOSIS_ACUTE:
        return CDSNote(*asidoz, "Akut hiperkapni: alveolar hipoventilasyon.", list(M["resp_acidosis_acute"]))
    if comp_code in _RESP_ASIDOZ_PRIMER:
        satirlar = list(M["resp_acidosis_chronic"])
        if ph < PH_NORMAL_LOW:
            satirlar.append(M["resp_acidosis_acidemia"])
        return CDSNote(*asidoz, "Hiperkapniye metabolik kompanzasyon gelişmiş.", satirlar)
    if comp_code in _RESP_ALKALOZ_PRIMER:
        satirlar = list(M["resp_alkalosis"])
        if kalan >= CDS_UNMEASURED_MODERATE:
            # BE normalken tek dayanak anyon açığıdır: kesin konuşulmaz (Faruk, 2026-12-26)
            satirlar.insert(0, M["resp_alkalosis_anion"].format(
                kesinlik="var" if be < -CLINICAL_SIGNIFICANCE_THRESHOLD else "olabilir"))
        if lactate is not None and LACTATE_THRESHOLD < lactate <= CDS_LACTATE_MARKED:
            satirlar.append(M["resp_alkalosis_lactate"])
        if ph >= CDS_SEVERE_ALKALEMIA_PH:
            satirlar.append(M["resp_alkalosis_severe"])
        satirlar.append(M["resp_alkalosis_ventilator"])
        return CDSNote(*alkaloz, "Hiperventilasyon.", satirlar)
    if comp_code == CompensationStatus.ADDED_RESP_ACIDOSIS:
        if be < 0:
            satirlar = [M["resp_acidosis_normal_pco2"]] if pco2 <= PCO2_NORMAL_HIGH else []
            return CDSNote(*asidoz, "pCO₂ bu asidoz için yüksek; solunumsal yanıt yetersiz.",
                           [*satirlar, M["resp_acidosis_added"]])
        return CDSNote(*asidoz, "pCO₂, alkalozun beklenen kompanzasyonundan yüksek.",
                       [M["resp_acidosis_on_alkalosis"]])
    if be < 0 and comp_code in (CompensationStatus.ADDED_RESP_ALKALOSIS,
                                CompensationStatus.ADDED_RESP_ALKALOSIS_BORDERLINE):
        return CDSNote(*alkaloz, "pCO₂ bu asidoz için beklenenden düşük olabilir.", [M["resp_alkalosis_added"]])
    return None


def _venoz_solunum_notu(ph: float, pco2: float, be: float, hco3: float, kalan: float,
                        comp_code: CompensationStatus) -> Optional[CDSNote]:
    """Venöz solunum notu (3.4): en çok bir not, ilk uyan. Venözde _solunum_notu kullanılmaz."""
    aralik = SAMPLE_RANGES["venous"]
    M = CDS_NOTES
    T = VENOUS_TEXTS
    kat, kosul = "venoz_solunum", "Venöz pCO₂"
    if comp_code == CompensationStatus.VENOUS_ACIDEMIA:                    # R4
        return CDSNote(kat, kosul, T["note_acidemia"], list(M["resp_acidosis_acute"]))
    if comp_code == CompensationStatus.VENOUS_ALKALEMIA:                   # R5
        satirlar = list(M["resp_alkalosis"])
        if kalan >= CDS_UNMEASURED_MODERATE:
            satirlar.insert(0, M["resp_alkalosis_anion"].format(kesinlik="olabilir"))
        return CDSNote(kat, kosul, T["note_alkalemia"], satirlar)
    if _venoz_yanit_yetersiz(pco2, be, hco3):                              # K3 + K11
        return CDSNote(kat, kosul, T["note_insufficient"].format(pco2=pco2),
                       [T["note_insufficient_line"]])
    ph_normal = aralik.ph[0] <= ph <= aralik.ph[1]
    if ph_normal and be < -CLINICAL_SIGNIFICANCE_THRESHOLD and pco2 < aralik.pco2[0]:
        return CDSNote(kat, kosul, T["note_chronic_hyperventilation"],
                       [T["note_arterial_gas_needed"]])
    if (ph_normal and be > aralik.be[1]) or comp_code == CompensationStatus.VENOUS_AMBIGUOUS:
        return CDSNote(kat, kosul, T["note_chronic_hypercapnia"],
                       [T["note_arterial_gas_needed"]])
    return None


# Başlık bu cümleyle başlıyorsa, karşısındaki not ana cümlesi aynı bulguyu yineler
_BASLIK_NOT_TEKRARI = (
    ("Hiperkloremik metabolik asidoz", "Hiperkloremik asidoz ("),
    ("Hipokloremik metabolik alkaloz", "Hipokloremik metabolik alkaloz ("),
    ("Yüksek anyon açıklı metabolik asidoz ve metabolik alkaloz birlikte", "Yüksek anyon açıklı asidoz ve metabolik alkaloz birlikte"),
    ("Anyon açığı negatif", "Anyon açığı negatif"),
    ("Asidemi metabolik olarak", "Hiperkapni olabilir"),
    ("Asidemi ve yüksek anyon açığı", "Hiperkapni olabilir"),
    ("Alkalemi metabolik olarak", "Hiperventilasyon olabilir"),
)


def _basligi_yinelemeyen_notlar(notlar: List[CDSNote], baslik: str) -> List[CDSNote]:
    """
    Başlığın söylediği bulguyu notta yinelemez: ana cümle boşalır, not nedenlerle başlar (Faruk, 2026-12-27).
    Etiketsiz kalan bu not başlığı açıkladığı için en üste alınır.
    R6 başlığı ("Baz fazlası ve yüksek venöz pCO₂") venöz solunum notunu gereksiz kılar.
    """
    if baslik.startswith("Baz fazlası ve yüksek venöz pCO₂"):
        notlar = [n for n in notlar if n.category != "venoz_solunum"]
    for i, n in enumerate(notlar):
        if n.category == "dusuk_anyon" and baslik.startswith("Anyon açığı düşük"):
            # Ana cümle ve "doğrulanmalı" satırı başlığı yineler; nedenler kalır
            return [CDSNote(n.category, n.condition, "", [CDS_NOTES["ag_low_causes"]]),
                    *notlar[:i], *notlar[i + 1:]]
        if n.lines and any(baslik.startswith(b) and n.note.startswith(c) for b, c in _BASLIK_NOT_TEKRARI):
            return [CDSNote(n.category, n.condition, "", n.lines), *notlar[:i], *notlar[i + 1:]]
    return notlar


def generate_cds_notes(
    ph: float, pco2: float, be: float, hco3: float,
    na: float, k: Optional[float],
    lactate: Optional[float], albumin_gl: Optional[float],
    sid_effect: float, albumin_effect: Optional[float],
    ag: float, ag_corrected: Optional[float],
    comp_code: CompensationStatus,
    be_uyusmuyor: bool = False,
    sample_type: str = "arterial",
) -> List[CDSNote]:
    """
    Yorum notları (metinler constants.CDS_NOTES; Faruk'un onayı 2026-12-26).

    Notlar birbirinden bağımsızdır: laktat ile ölçülmemiş anyon birlikte çıkabilir. Girilen BE, pH ve
    pCO2 ile uyuşmuyorsa BE'ye dayanan notlar (klor, alkaloz, solunum, gizli asidoz) yazılmaz.
    Venözde _solunum_notu yerine en çok bir _venoz_solunum_notu üretilir (3.4).
    """
    kalan = _kalan_anyon_acigi(ag, ag_corrected, lactate)
    venous = sample_type == "venous"
    aralik = SAMPLE_RANGES["venous"] if venous else SAMPLE_RANGES["arterial"]
    asidoz = be < -CLINICAL_SIGNIFICANCE_THRESHOLD and not be_uyusmuyor
    alkaloz = be > aralik.be[1] and not be_uyusmuyor
    primer_solunumsal = comp_code in _RESP_ASIDOZ_PRIMER or comp_code in _RESP_ALKALOZ_PRIMER
    # Primer solunumsal bozuklukta BE değişimi kompanzasyon olabilir; "metabolik asidoz" sayılmaz
    met_asidoz = asidoz and not primer_solunumsal
    solunum = None if be_uyusmuyor else (
        _venoz_solunum_notu(ph, pco2, be, hco3, kalan, comp_code) if venous
        else _solunum_notu(ph, pco2, be, lactate, kalan, comp_code))
    karma = not be_uyusmuyor and _karma_anyon_alkaloz(kalan, sid_effect, comp_code)

    notlar: List[Optional[CDSNote]] = []
    if primer_solunumsal:
        notlar.append(solunum)
    if karma:
        notlar.append(CDSNote(
            "karma", "Karma bozukluk", "Yüksek anyon açıklı asidoz ve metabolik alkaloz birlikte.",
            [*CDS_NOTES["mixed"], CDS_NOTES["device_gap"], *_alkaloz_ekleri(ph, k)]))
    elif not be_uyusmuyor and _gizli_asidoz(ph, be, hco3, ag, ag_corrected, lactate, comp_code,
                                             aralik):
        nedenler = []
        kullanilan_ag = ag if ag_corrected is None else ag_corrected
        if classify_anion_gap(kullanilan_ag) == "high":
            nedenler.append(f"{'' if ag_corrected is None else 'düzeltilmiş '}anyon açığı yüksek ({kullanilan_ag:.1f})")
        if lactate is not None and lactate > LACTATE_THRESHOLD:
            nedenler.append(f"laktat yüksek ({lactate:g} mmol/L)")
        satirlar = [f"Neden: {', '.join(nedenler)}."]
        if albumin_gl is not None and albumin_gl < ALBUMIN_LOW_GL:
            satirlar.append(CDS_NOTES["hidden_albumin"])
        notlar.append(CDSNote("gizli_asidoz", "Gizli asidoz", CDS_NOTES["hidden"], satirlar))
    laktat_notu = _laktat_notu(lactate, met_asidoz)
    if venous and laktat_notu is not None:
        laktat_notu = CDSNote(
            laktat_notu.category, laktat_notu.condition, laktat_notu.note,
            [*laktat_notu.lines, VENOUS_TEXTS["note_lactate"]])
    notlar.append(laktat_notu)
    kullanilan_ag = ag if ag_corrected is None else ag_corrected
    negatif_ag = kullanilan_ag < 0
    # Uyuşmayan HCO3 anyon açığını da bozar; o hastada önce girilen değer denetlenir
    dusuk = None if be_uyusmuyor else _dusuk_anyon_notu(kullanilan_ag, ag_corrected is not None)
    olculmemis = dusuk or _olculmemis_anyon_notu(kalan, lactate, met_asidoz)
    if venous and not primer_solunumsal:
        # Metabolik kodda venöz not hiperkloremi/alkaloz notundan sonra, ölçülmemiş anyondan önce (3.4)
        if met_asidoz and not negatif_ag:
            notlar.append(_hiperkloremi_notu(sid_effect, kalan, na, k))
        if alkaloz and not karma and not negatif_ag:
            notlar.append(_metabolik_alkaloz_notu(sid_effect, albumin_effect, kalan, ph, k))
        notlar.append(solunum)
        notlar.append(olculmemis)
    else:
        notlar.append(olculmemis)
        if met_asidoz and not negatif_ag:
            notlar.append(_hiperkloremi_notu(sid_effect, kalan, na, k))
        if alkaloz and not primer_solunumsal and not karma and not negatif_ag:
            notlar.append(_metabolik_alkaloz_notu(sid_effect, albumin_effect, kalan, ph, k))
        if not primer_solunumsal:
            notlar.append(solunum)
    if met_asidoz and not negatif_ag and albumin_gl is not None and albumin_gl < ALBUMIN_LOW_GL:
        notlar.append(CDSNote(
            "albumin", "Albümin",
            f"Albümin düşük ({albumin_gl:g} g/L); ölçülen anyon açığı olduğundan küçük görünür.",
            [CDS_NOTES["albumin_low"]]))
    return [n for n in notlar if n is not None]


# === DOMINANT DISORDER ===

def determine_dominant_disorder(
    ph: float, pco2: float, be: float, sid_effect: float,
    albumin_effect: Optional[float], lactate: Optional[float],
    residual_effect: Optional[float], sig: Optional[float],
    hco3: Optional[float] = None,
    sample_type: str = "arterial",
) -> Tuple[str, List[str]]:
    """
    Baskın bozukluk ve bileşenleri.

    Primer bozukluk kararı assess_compensation'dan gelir (tek kaynak); bu fonksiyon yalnızca
    bileşenleri adlandırır. Metabolik bileşenler mEq/L büyüklüğüne göre sıralanır, böylece
    components[0] başlıktaki baskın mekanizmayla aynı yöndedir.

    hco3 verilmezse pH ve pCO2'den Henderson-Hasselbalch ile hesaplanır.
    """

    if hco3 is None:
        hco3 = calculate_hco3(ph, pco2)
    _, _, comp, _, fark = assess_compensation(ph, pco2, hco3, be, sample_type=sample_type)
    asiyor = _kompanzasyonu_asiyor(comp, fark)

    components = []
    is_ph_normal = PH_NORMAL_LOW <= ph <= PH_NORMAL_HIGH

    is_resp_acidosis = pco2 > PCO2_NORMAL_HIGH
    is_resp_alkalosis = pco2 < PCO2_NORMAL_LOW
    is_pco2_normal = PCO2_NORMAL_LOW <= pco2 <= PCO2_NORMAL_HIGH

    is_be_normal = abs(be) <= CLINICAL_SIGNIFICANCE_THRESHOLD

    # Metabolik bileşenler (detay için)
    has_sid_acidosis = sid_effect < -CLINICAL_SIGNIFICANCE_THRESHOLD
    has_sid_alkalosis = sid_effect > CLINICAL_SIGNIFICANCE_THRESHOLD
    has_alb_alkalosis = albumin_effect is not None and albumin_effect > CLINICAL_SIGNIFICANCE_THRESHOLD
    has_lactic_acidosis = lactate is not None and lactate > LACTATE_THRESHOLD
    has_unmeasured = (residual_effect is not None and residual_effect < -CLINICAL_SIGNIFICANCE_THRESHOLD) or \
                     (sig is not None and sig > SIG_THRESHOLD)

    # Asidoz ve alkaloz yönlü bileşenler, büyüklüğe göre (mEq/L) azalan sırada
    asidoz: List[Tuple[str, float]] = []
    if has_sid_acidosis:
        asidoz.append(("hyperchloremic_acidosis", abs(sid_effect)))
    if has_lactic_acidosis:
        asidoz.append(("lactic_acidosis", lactate))
    if has_unmeasured:
        if residual_effect is not None and residual_effect < 0:
            asidoz.append(("hagma", abs(residual_effect)))
        else:
            asidoz.append(("hagma", sig if sig is not None else 0.0))
    asidoz.sort(key=lambda b: b[1], reverse=True)
    asidoz_adlari = [ad for ad, _ in asidoz]

    alkaloz: List[Tuple[str, float]] = []
    if has_sid_alkalosis:
        alkaloz.append(("hypochloremic_alkalosis", sid_effect))
    if has_alb_alkalosis:
        alkaloz.append(("hypoalbuminemic_alkalosis", albumin_effect))
    alkaloz.sort(key=lambda b: b[1], reverse=True)
    alkaloz_adlari = [ad for ad, _ in alkaloz]

    # 0. VENÖZ: R4/R5/R6 belirlenemez; normal ise normal, değilse metabolik dal (respiratuvar bileşen yok)
    if sample_type == "venous":
        venoz_aralik = SAMPLE_RANGES["venous"]
        if comp in (CompensationStatus.VENOUS_ACIDEMIA, CompensationStatus.VENOUS_ALKALEMIA,
                    CompensationStatus.VENOUS_AMBIGUOUS):
            return "undetermined", []
        if venoz_aralik.be[0] <= be <= venoz_aralik.be[1]:
            if venoz_aralik.ph[0] <= ph <= venoz_aralik.ph[1]:
                return "normal", []
            return "undetermined", []

    # 1. PRİMER RESPİRATUVAR (assess_compensation kararı)
    # HCO3- beklenen kronik kompanzasyonu aşıyorsa eşlik eden metabolik bozukluk vardır → mikst
    if comp in _RESP_ASIDOZ_PRIMER:
        components = ["respiratory_acidosis"]
        if asiyor:
            components += [ad for ad in alkaloz_adlari if ad == "hypochloremic_alkalosis"] or ["metabolic_alkalosis"]
            return "mixed_disorder", components
        return "respiratory_acidosis", components

    if comp in _RESP_ALKALOZ_PRIMER:
        components = ["respiratory_alkalosis"]
        if asiyor:
            components += asidoz_adlari or ["metabolic_acidosis"]
            return "mixed_disorder", components
        return "respiratory_alkalosis", components

    # 2. PRİMER METABOLİK (assess_compensation kararı)
    metabolik_kodlar = (
        CompensationStatus.APPROPRIATE, CompensationStatus.ADDED_RESP_ACIDOSIS,
        CompensationStatus.ADDED_RESP_ALKALOSIS,
        CompensationStatus.ADDED_RESP_ACIDOSIS_BORDERLINE,
        CompensationStatus.ADDED_RESP_ALKALOSIS_BORDERLINE,
    )
    # Venözde BE anormal ve R4/R5/R6 dışı (VENOUS_NOT_ASSESSED) metabolik dalla sürer
    if sample_type == "venous" and comp == CompensationStatus.VENOUS_NOT_ASSESSED:
        metabolik_kodlar = metabolik_kodlar + (CompensationStatus.VENOUS_NOT_ASSESSED,)
    if comp in metabolik_kodlar:
        # "Sınırda" kademe "olabilir" düzeyindedir; baskın bozukluğa respiratuvar bileşen eklemez
        if be < -CLINICAL_SIGNIFICANCE_THRESHOLD:
            components = asidoz_adlari + (["hypoalbuminemic_alkalosis"] if has_alb_alkalosis else [])  # maskeleme
            varsayilan = "metabolic_acidosis"
        else:
            components = alkaloz_adlari
            varsayilan = "metabolic_alkalosis"
        if not components:
            components = [varsayilan]
        metabolik_asidoz = be < -CLINICAL_SIGNIFICANCE_THRESHOLD
        if comp == CompensationStatus.ADDED_RESP_ACIDOSIS:
            if metabolik_asidoz:
                # Aynı yönlü iki asidoz pH'ı birlikte düşürür → mikst
                return "mixed_disorder", components + ["respiratory_acidosis"]
            # Metabolik alkaloz + zıt yönlü ek respiratuvar asidoz: baskın metabolik süreç, bileşen eklenir
            return components[0], components + ["respiratory_acidosis"]
        if comp == CompensationStatus.ADDED_RESP_ALKALOSIS:
            if not metabolik_asidoz:
                # Aynı yönlü iki alkaloz → mikst
                return "mixed_disorder", components + ["respiratory_alkalosis"]
            # Metabolik asidoz + zıt yönlü ek respiratuvar alkaloz: baskın metabolik süreç, bileşen eklenir
            return components[0], components + ["respiratory_alkalosis"]
        return components[0], components

    # 3. NORMAL veya BELİRSİZ (assess_compensation bir primer bozukluk bulamadı)
    if is_ph_normal and is_be_normal and is_pco2_normal:
        return "normal", []

    # Belirsiz durumlar için fallback
    if is_resp_acidosis: components.append("respiratory_acidosis")
    if is_resp_alkalosis: components.append("respiratory_alkalosis")
    if has_sid_acidosis: components.append("hyperchloremic_acidosis")
    if has_sid_alkalosis: components.append("hypochloremic_alkalosis")
    if has_alb_alkalosis: components.append("hypoalbuminemic_alkalosis")
    if has_lactic_acidosis: components.append("lactic_acidosis")
    if has_unmeasured: components.append("hagma")

    if len(components) == 0: return "normal", []
    elif len(components) == 1: return components[0], components
    elif len(components) == 2: return "mixed_disorder", components
    return "triple_disorder", components


# === LOGGING HELPERS ===

def _check_and_log_extreme_values(inp: StewartInput) -> None:
    """
    Extreme değerleri kontrol et ve logla.
    EXTREME_THRESHOLDS'daki eşiklere göre uyarı üretir.
    """
    # pH kontrolü
    ph_thresholds = EXTREME_THRESHOLDS.get("ph", {})
    if "low" in ph_thresholds and inp.ph < ph_thresholds["low"]:
        log_extreme_value("ph", inp.ph, "low", "Şiddetli asidemi - acil müdahale gerekebilir")
    elif "high" in ph_thresholds and inp.ph > ph_thresholds["high"]:
        log_extreme_value("ph", inp.ph, "high", "Şiddetli alkalemi - acil müdahale gerekebilir")
    
    # pCO2 kontrolü
    pco2_thresholds = EXTREME_THRESHOLDS.get("pco2", {})
    if "high" in pco2_thresholds and inp.pco2 > pco2_thresholds["high"]:
        log_extreme_value("pco2", inp.pco2, "high", "Şiddetli hiperkapni")
    
    # Na kontrolü
    na_thresholds = EXTREME_THRESHOLDS.get("na", {})
    if "low" in na_thresholds and inp.na < na_thresholds["low"]:
        log_extreme_value("na", inp.na, "low", "Ciddi hiponatremi")
    elif "high" in na_thresholds and inp.na > na_thresholds["high"]:
        log_extreme_value("na", inp.na, "high", "Ciddi hipernatremi")
    
    # Cl kontrolü
    cl_thresholds = EXTREME_THRESHOLDS.get("cl", {})
    if "low" in cl_thresholds and inp.cl < cl_thresholds["low"]:
        log_extreme_value("cl", inp.cl, "low", "Ciddi hipokloremi")
    elif "high" in cl_thresholds and inp.cl > cl_thresholds["high"]:
        log_extreme_value("cl", inp.cl, "high", "Ciddi hiperkloremi")
    
    # K kontrolü
    k_uyarisi = potasyum_uyarisi(inp.k)
    if k_uyarisi:
        log_extreme_value("k", inp.k, "low" if inp.k < K_SEVERE_LOW else "high", k_uyarisi)
    
    # Laktat kontrolü
    if inp.lactate is not None:
        lac_thresholds = EXTREME_THRESHOLDS.get("lactate", {})
        if "high" in lac_thresholds and inp.lactate > lac_thresholds["high"]:
            log_extreme_value("lactate", inp.lactate, "high", "Şiddetli laktik asidoz - şok/hipoperfüzyon")


# === ANA ANALİZ FONKSİYONU ===

def analyze_stewart(inp: StewartInput, mode: str = "quick") -> Tuple[StewartOutput, ValidationResult]:
    """Ana Stewart analizi"""
    import time
    start_time = time.time()
    
    # === LOGGING: Analiz başlangıcı ===
    log_analysis_start(mode, {
        "ph": inp.ph,
        "pco2": inp.pco2,
        "na": inp.na,
        "cl": inp.cl,
        "has_lactate": inp.lactate is not None,
        "has_albumin": inp.albumin_gl is not None
    })
    
    # === LOGGING: Extreme value kontrolü ===
    _check_and_log_extreme_values(inp)
    
    validation = validate_input(inp)
    if not validation.is_valid:
        # === LOGGING: Validasyon başarısız ===
        log_analysis_error("validation_failed", {
            "ph": inp.ph, "pco2": inp.pco2, "na": inp.na, "cl": inp.cl,
            "errors": "; ".join(validation.errors)
        })
        empty_sid = SIDValues(0, "", None, "", None, "", [])
        return StewartOutput(
            hco3_calculated=0, hco3_used=0, hco3_source="",
            be_calculated=0, be_used=0, be_source="",
            sid_values=empty_sid, flags=["VALIDATION_FAILED"]
        ), validation
    
    # HCO3
    hco3_calculated = calculate_hco3(inp.ph, inp.pco2)
    flags = []
    warnings = []
    soft_warnings = []
    k_uyarisi = potasyum_uyarisi(inp.k)
    if k_uyarisi:
        warnings.append(k_uyarisi)
    if not HCO3_MIN <= hco3_calculated <= HCO3_MAX:
        warnings.append(VALIDATION_MESSAGES["hco3_unusual"].format(hco3=hco3_calculated))
        flags.append("HCO3_OUT_OF_RANGE")
    
    if inp.hco3 is not None:
        hco3_used, hco3_source = inp.hco3, "manual"
        is_consistent, diff = check_hco3_consistency(inp.hco3, hco3_calculated)
        if not is_consistent:
            warnings.append(VALIDATION_MESSAGES["hco3_mismatch"].format(fark=abs(diff)))
            flags.append("HCO3_MISMATCH")
    else:
        hco3_used, hco3_source = hco3_calculated, "calculated"
        flags.append("HCO3_CALCULATED")
    
    # BE
    be_calculated = calculate_be(inp.ph, hco3_used)
    if inp.be is not None:
        be_input = -inp.be if inp.is_be_base_deficit else inp.be
        be_used, be_source = be_input, "manual"
        is_consistent, diff = check_be_consistency(be_input, be_calculated)
        if not is_consistent:
            warnings.append(VALIDATION_MESSAGES["be_mismatch"].format(fark=abs(diff)))
            flags.append("BE_MISMATCH")
    else:
        be_used, be_source = be_calculated, "calculated"
        flags.append("BE_CALCULATED")
    
    # SID
    sid_values = calculate_all_sids(inp)
    albumin_gdl = inp.albumin_gl / 10 if inp.albumin_gl is not None else None

    # === LOGGING: SID hesaplama sonuçları ===
    log_sid_calculation(sid_values.sid_simple, sid_values.sid_basic, sid_values.sid_full)

    if sid_values.sid_full_status != "complete":
        # Hızlı modda uyarı yazılmaz; gelişmiş modda eksikler yumuşak uyarılarda tek cümleyle bildirilir
        flags.append("SID_FULL_APPROXIMATE")
        log_calculation_warning("sid_full_approximate", {"missing": sid_values.sid_full_missing})
    
    # Bileşen etkileri
    sid_effect = calculate_sid_effect(sid_values.sid_simple)
    albumin_effect = calculate_albumin_effect(albumin_gdl) if albumin_gdl is not None else None
    lactate_effect = calculate_lactate_effect(inp.lactate) if inp.lactate is not None else None
    residual_effect = calculate_residual_effect(be_used, sid_effect, albumin_effect, lactate_effect)
    respiratory_effect = calculate_respiratory_effect(inp.pco2)
    
    # AG
    ag = calculate_anion_gap(inp.na, inp.cl, hco3_used)
    ag_corrected = calculate_corrected_anion_gap(ag, albumin_gdl) if albumin_gdl is not None else None
    
    # Cl/Na
    cl_na_ratio = round(inp.cl / inp.na, 3) if inp.na > 0 else 0
    
    # Advanced mod
    sid_effective, sig, sig_reliability, sig_interpretation = None, None, "unknown", ""
    sig_warnings = []
    # Yorum yapan fonksiyonlara giden SIG: yalnız tam panelde, metabolik asidoz bağlamında ve "kalan" kademesi
    # ölçülmemiş anyonu desteklerken (ya da SIG negatifken); değilse None.
    # SIG sayısı (sig) her durumda çıktıda kalır.
    sig_yorum = None
    
    if mode == "advanced":
        sid_effective, sid_effective_missing = calculate_sid_effective(inp.ph, hco3_used, inp.albumin_gl, inp.po4)
        if sid_effective_missing:
            flags.append("SID_EFFECTIVE_APPROXIMATE")
            log_calculation_warning(
                "sid_effective_approximate", {"missing": sid_effective_missing}
            )
        if sid_values.sid_full is not None:
            sig = calculate_sig(sid_values.sid_full, sid_effective)
            sig_reliability, sig_warnings, sig_yon_isaretleri = assess_sig_reliability(
                inp.lactate, inp.ca, inp.mg, inp.albumin_gl, inp.k, inp.po4)
            warnings.extend(sig_warnings)
            if sig_reliability == "approximate": flags.append("SIG_APPROXIMATE")
            elif sig_reliability == "unreliable": flags.append("SIG_UNRELIABLE")
            flags.extend(sig_yon_isaretleri)
            if sig_reliability != "reliable":
                sig_interpretation = "Yorumlanmadı: SIG eksik parametrelerle yaklaşık hesaplandı"
            elif be_used >= -CLINICAL_SIGNIFICANCE_THRESHOLD:
                sig_interpretation = "Yorumlanmadı: metabolik asidoz yok (SIG yalnız metabolik asidozda yorumlanır)"
            else:
                kalan = _kalan_anyon_acigi(ag, ag_corrected, inp.lactate)
                sig_interpretation = interpret_sig_categorical(sig, kalan)
                sig_metni, sig_duzeyi = interpret_sig(sig, kalan)
                if sig_duzeyi != "normal":
                    sig_yorum = sig
    
    aralik = SAMPLE_RANGES["venous"] if inp.sample_type == "venous" else SAMPLE_RANGES["arterial"]

    # Kompanzasyon
    expected_pco2, expected_hco3, comp_code, comp_details, obs_exp_diff = assess_compensation(
        inp.ph, inp.pco2, hco3_used, be_used, sample_type=inp.sample_type)
    comp_status_text = COMPENSATION_STATUS_TEXT_TR[comp_code]
    
    # === LOGGING: Kompanzasyon değerlendirmesi ===
    primary_type = "metabolic_acidosis" if be_used < -2 else ("metabolic_alkalosis" if be_used > 2 else "normal")
    log_compensation_assessment(
        primary_type,
        expected_pco2 or expected_hco3,
        inp.pco2 if expected_pco2 else hco3_used,
        comp_status_text
    )
    
    # Contribution Breakdown
    contribution = generate_contribution_breakdown(
        sid_effect, albumin_effect, lactate_effect, residual_effect, inp.pco2, be_used,
        sample_type=inp.sample_type)
    
    # Mechanism Analysis (contribution-based)
    mechanism_analysis = analyze_mechanisms(
        be_used, sid_effect, albumin_effect, lactate_effect,
        residual_effect, sig_yorum, inp.pco2, comp_code,
        ph=inp.ph, anion_gap_corrected=ag_corrected)
    
    # === LOGGING: Mekanizma analizi sonucu ===
    log_mechanism_result(
        mechanism_analysis.dominant_mechanism.identifier if mechanism_analysis.dominant_mechanism else None,
        [m.identifier for m in mechanism_analysis.significant_mechanisms] if mechanism_analysis.significant_mechanisms else None,
        None  # pattern_flags ayrıca DominanceResult'ta
    )
    
    na_cl_suphesi = _na_cl_suphesi(inp.na, inp.cl)
    gaz_suphesi = hco3_calculated > HCO3_IMPLAUSIBLE
    if inp.sample_type == "venous":
        # Venöz solunum satırı başlık kurulmadan önce yazılır (3.4)
        mechanism_analysis.respiratory_status = _venoz_pco2_durumu(inp.pco2, be_used, hco3_used)
    if gaz_suphesi:
        mechanism_analysis.respiratory_status = ""
    uyusmayan_girdi = _uyusmayan_girdiler(
        inp.ph, inp.pco2, be_used if be_source == "manual" else None, inp.hco3, aralik)
    be_uyusmuyor = bool(uyusmayan_girdi)
    kullanilan_ag = ag if ag_corrected is None else ag_corrected
    kalan_anyon = _kalan_anyon_acigi(ag, ag_corrected, inp.lactate)

    # Headline (refactored - mechanism-based)
    headline = generate_headline(
        mechanism_analysis, inp.ph, inp.pco2, be_used,
        compensation_status=comp_code,
        component_effects={
            "sid": sid_effect, "albumin": albumin_effect,
            "lactate": lactate_effect, "residual": residual_effect,
        },
        kompanzasyonu_asiyor=_kompanzasyonu_asiyor(comp_code, obs_exp_diff),
        uyusmayan_girdi=uyusmayan_girdi,
        ag_yuksek=classify_anion_gap(ag if ag_corrected is None else ag_corrected) == "high",
        anyon_acigi_basligi=_anyon_acigi_basligi(
            inp.ph, be_used, hco3_used, ag, ag_corrected, inp.lactate, sid_effect, comp_code, aralik),
        na_cl_suphesi=na_cl_suphesi,
        gaz_suphesi=gaz_suphesi,
        # Notun "asidoz var" dediği koşul (_solunum_notu); BE normalken yalnız "olabilir" denir
        eslik_eden_anyon_asidozu=(be_used < -CLINICAL_SIGNIFICANCE_THRESHOLD and not be_uyusmuyor
                                  and kalan_anyon >= CDS_UNMEASURED_MODERATE),
        kalan_anyon=kalan_anyon,
        negatif_ag=kullanilan_ag if kullanilan_ag < 0 else None,
        sample_type=inp.sample_type,
        lactate=inp.lactate,
    )
    na_cl = round(inp.na - inp.cl, 1)
    sinirda = _sinirda_baslik(
        headline.dominant_mechanism, ph=inp.ph, pco2=inp.pco2, be=be_used,
        venoz=inp.sample_type == "venous", na_cl=na_cl, kullanilan_ag=kullanilan_ag,
        lactate=inp.lactate, k=inp.k)
    if sinirda is not None:
        durum = headline.respiratory_status
        if inp.sample_type != "venous" and durum != "Solunumsal bileşen normal":
            durum = ""
        headline = Headline(
            dominant_mechanism=sinirda, significant_mechanisms=[], contributing_mechanisms=[],
            respiratory_status=durum, pattern_note="")
        mechanism_analysis.respiratory_status = durum
        if not durum:
            # Kompanzasyon bölümü de "respiratuvar asidoz/alkaloz" adını yazmaz
            comp_status_text = comp_details = ""
    zincir_normal = headline.dominant_mechanism in _NORMAL_BASLIKLAR
    headline.dominant_mechanism = _baslik_guvencesi(
        headline.dominant_mechanism,
        ph_normal=aralik.ph[0] <= inp.ph <= aralik.ph[1],
        pco2=inp.pco2,
        venoz=inp.sample_type == "venous",
        kullanilan_ag=kullanilan_ag,
        kalan=kalan_anyon,
        lactate=inp.lactate,
        albumin_girildi=inp.albumin_gl is not None,
        na_cl=na_cl,
        be_normal=aralik.be[0] <= be_used <= aralik.be[1],
    )
    dar_sid = _DAR_SID_CUMLESI in headline.dominant_mechanism
    # Düşük albüminin gizlediği tabloda ("Belirgin … yok") karşılaştırma ve etki adları kalır
    yumusak = sinirda is not None or (dar_sid and zincir_normal)
    # Venözde R4/R5/R6 başlığı arteriyel gaz istiyorsa solunum satırı yalnız kompanzasyonu söyler (3.4)
    if (inp.sample_type == "venous"
            and comp_code in (CompensationStatus.VENOUS_ACIDEMIA,
                              CompensationStatus.VENOUS_ALKALEMIA,
                              CompensationStatus.VENOUS_AMBIGUOUS)
            and "arteriyel gaz" in headline.dominant_mechanism.lower()):
        headline.respiratory_status = VENOUS_TEXTS["resp_short"]
        mechanism_analysis.respiratory_status = VENOUS_TEXTS["resp_short"]
    # Girilen BE pH ve pCO₂ ile uyuşmuyorsa solunum yorumu yazılmaz (4. bölüm, 5)
    if be_uyusmuyor and headline.dominant_mechanism.endswith("kontrol edin."):
        headline.respiratory_status = ""
        mechanism_analysis.respiratory_status = ""

    # Başlık "Normal" ya da "değerleri kontrol edin" diyorsa katkı satırları yalnız sayı olarak kalır:
    # rozet, asidoz/alkaloz adı ve klasik karşılaştırma başlıkla çelişirdi (Faruk, 2026-12-26)
    baslik_normal = (headline.dominant_mechanism in _NORMAL_BASLIKLAR
                     or headline.dominant_mechanism.startswith(_VENOZ_PCO2_BASLIGI))
    kontrol_gerekli = (na_cl_suphesi or gaz_suphesi or kullanilan_ag < 0
                       or headline.dominant_mechanism.endswith(("kontrol edin.", "doğrulayın.")))
    yorumsuz = baslik_normal or kontrol_gerekli
    mechanism_badges = {} if yorumsuz or yumusak else _mekanizma_rozetleri(
        be_used, {"sid": sid_effect, "albumin": albumin_effect, "lactate": lactate_effect,
                  "residual": residual_effect}, mechanism_analysis.all_mechanisms, aralik)
    if yumusak:
        for m in mechanism_analysis.all_mechanisms:
            m.description = "Tek başına bozukluk göstermez."
    elif yorumsuz:
        for m in mechanism_analysis.all_mechanisms:
            m.description = ("Değerler doğrulanmadan yorumlanmaz." if kontrol_gerekli
                             else "Diğer etkilerle dengeleniyor; tek başına bozukluk göstermez.")
    
    # Classic Comparison
    classic_comparison = generate_classic_comparison(
        hco3_used, be_used, sid_effect, inp.albumin_gl, albumin_effect, ag, ag_corrected, sig_yorum,
        aralik)
    if yorumsuz:
        # Fark yokken yazılan nötr cümle yalnız normal hastada doğrudur
        classic_comparison = ClassicComparison(
            differences=[], missed_by_classic=[],
            stewart_advantage="Bu vakada klasik ve Stewart yaklaşımları benzer sonuç veriyor." if baslik_normal else "")
    elif yumusak or (not dar_sid and headline.dominant_mechanism.startswith(_HAFIF_GIZLI_BASLIK)):
        # Başlığın "maskelenmiş" demediği hastada karşılaştırma da demez
        classic_comparison = ClassicComparison(differences=[], missed_by_classic=[], stewart_advantage="")

    # CDS Notes
    cds_notes = generate_cds_notes(
        ph=inp.ph, pco2=inp.pco2, be=be_used, hco3=hco3_used, na=inp.na, k=inp.k,
        lactate=inp.lactate, albumin_gl=inp.albumin_gl,
        sid_effect=sid_effect, albumin_effect=albumin_effect,
        ag=ag, ag_corrected=ag_corrected, comp_code=comp_code, be_uyusmuyor=be_uyusmuyor,
        sample_type=inp.sample_type)
    if na_cl_suphesi or gaz_suphesi:
        # Laktat dışındaki notlar şüpheli değerlere (Na, Cl ya da HCO3) dayanır
        cds_notes = [n for n in cds_notes if n.category == "laktat"]
    if sinirda is not None:
        # Tam tanı konmayan hastada neden listesi de yazılmaz
        cds_notes = [n for n in cds_notes if n.category not in _SINIRDA_YAZILMAYAN_NOTLAR]
        if any(n.category == "venoz_solunum" for n in cds_notes):
            # Kırmızı yorgunluk uyarısı yerine yumuşak satır; arteriyel gaz isteği kalır (Faruk, 2026-12-28)
            cds_notes = [n for n in cds_notes if n.category != "venoz_solunum"]
            headline.respiratory_status = VENOUS_TEXTS["resp_acidosis_low_pco2"]
            mechanism_analysis.respiratory_status = VENOUS_TEXTS["resp_acidosis_low_pco2"]
    cds_notes = _basligi_yinelemeyen_notlar(cds_notes, headline.dominant_mechanism)
    # Altta venöz solunum notu varsa arteriyel gazı o ister; "yeterli olduğunu göstermez" cümlesi
    # hızlı soluyan hastada notla çelişir (Faruk, 2026-12-28)
    if (headline.respiratory_status == VENOUS_TEXTS["resp_acidosis_low_pco2"]
            and any(n.category == "venoz_solunum" for n in cds_notes)):
        headline.respiratory_status = VENOUS_TEXTS["resp_short"]
        mechanism_analysis.respiratory_status = VENOUS_TEXTS["resp_short"]
    
    # Yorumlar
    interpretations = []
    ph_interp, _ = interpret_ph(inp.ph, aralik)
    if ph_interp != "Normal": interpretations.append(f"pH: {ph_interp}")
    if inp.sample_type != "venous":
        pco2_interp, _ = interpret_pco2(inp.pco2)
        if pco2_interp != "Normal":
            yon = "düşük" if inp.pco2 < PCO2_NORMAL_LOW else "yüksek"
            if comp_code == CompensationStatus.APPROPRIATE:
                # Uygun kompanzasyonda pCO2 değişimi ayrı bir bozukluk değil, beklenen yanıttır
                interpretations.append(f"pCO2: {yon} (beklenen kompanzasyon)")
            elif comp_code in (CompensationStatus.ADDED_RESP_ACIDOSIS_BORDERLINE,
                               CompensationStatus.ADDED_RESP_ALKALOSIS_BORDERLINE):
                interpretations.append(f"pCO2: {yon} (kompanzasyon sınırında)")
            else:
                interpretations.append(f"pCO2: {pco2_interp}")
    
    if mode == "quick":
        sid_interp, _ = interpret_sid_effect(sid_effect)
        if sid_interp != "Normal": interpretations.append(f"{abs(sid_effect):.1f} mEq/L {sid_interp}")
        if albumin_effect is not None:
            alb_interp, _ = interpret_albumin_effect(albumin_effect)
            if alb_interp != "Normal": interpretations.append(f"{abs(albumin_effect):.1f} mEq/L {alb_interp}")
        if inp.lactate is not None and inp.lactate > LACTATE_THRESHOLD:
            interpretations.append(f"{inp.lactate:.1f} mmol/L laktat artışı (asidoz yönlü katkı)")
        if residual_effect is not None:
            res_interp, _ = interpret_residual(residual_effect)
            if res_interp != "Normal": interpretations.append(f"{abs(residual_effect):.1f} mEq/L {res_interp}")
    else:
        if sig_yorum is not None:
            interpretations.append(f"SIG: {sig_yorum:.1f} mEq/L – {sig_metni}")
    
    # Eksik parametreler (yumuşak dil)
    missing_params = []
    if inp.albumin_gl is None:
        missing_params.append("Albümin")
        soft_warnings.append(SOFT_MESSAGES["missing_albumin"])
    if inp.lactate is None:
        missing_params.append("Laktat")
        soft_warnings.append(SOFT_MESSAGES["missing_lactate"])
    if mode == "advanced":
        eksikler = [ad for ad, deger in (("K⁺", inp.k), ("Ca²⁺", inp.ca), ("Mg²⁺", inp.mg), ("fosfat", inp.po4))
                    if deger is None]
        if eksikler:
            soft_warnings.append(SOFT_MESSAGES["sid_approximate"].format(eksikler=_ve_ile_birlestir(eksikler)))
        missing_params.extend(sid_values.sid_full_missing)
    
    if missing_params: flags.append("INCOMPLETE_DATA")
    
    # Dominant disorder
    dominant, disorder_components = determine_dominant_disorder(
        inp.ph, inp.pco2, be_used, sid_effect, albumin_effect, inp.lactate, residual_effect, sig_yorum,
        hco3=hco3_used, sample_type=inp.sample_type)
    
    # === LOGGING: Analiz tamamlandı ===
    duration_ms = (time.time() - start_time) * 1000
    log_analysis_complete(mode, duration_ms, {
        "dominant": dominant,
        "be": be_used,
        "sid_simple": sid_values.sid_simple,
        "sig": sig,
        "flags_count": len(flags),
        "warnings_count": len(warnings)
    })
    
    return StewartOutput(
        hco3_calculated=hco3_calculated, hco3_used=hco3_used, hco3_source=hco3_source,
        be_calculated=be_calculated, be_used=be_used, be_source=be_source,
        sid_values=sid_values, sid_effective=sid_effective, sig=sig,
        sig_reliability=sig_reliability, sig_interpretation=sig_interpretation,
        cl_na_ratio=cl_na_ratio,
        sid_effect=sid_effect, albumin_effect=albumin_effect,
        lactate_effect=lactate_effect, residual_effect=residual_effect,
        respiratory_effect=respiratory_effect,
        anion_gap=ag, anion_gap_corrected=ag_corrected,
        expected_pco2=expected_pco2, expected_hco3=expected_hco3,
        compensation_status=comp_status_text, compensation_code=comp_code,
        compensation_details=comp_details,
        observed_expected_diff=obs_exp_diff,
        contribution=contribution, mechanism_analysis=mechanism_analysis, headline=headline,
        mechanism_badges=mechanism_badges,
        classic_comparison=classic_comparison, cds_notes=cds_notes,
        flags=flags, warnings=warnings, soft_warnings=soft_warnings,
        interpretations=interpretations,
        dominant_disorder=dominant, disorder_components=disorder_components,
        missing_params=missing_params, assumed_params=[]
    ), validation


# === CSV EXPORT/IMPORT ===

def output_to_dict(inp: StewartInput, out: StewartOutput) -> Dict:
    return {
        "ph": inp.ph, "pco2": inp.pco2, "na": inp.na, "cl": inp.cl,
        "k": inp.k, "ca": inp.ca, "mg": inp.mg, "lactate": inp.lactate,
        "albumin_gl": inp.albumin_gl, "po4": inp.po4,
        "be_input": inp.be, "hco3_input": inp.hco3,
        "hco3_calculated": out.hco3_calculated, "hco3_used": out.hco3_used,
        "be_calculated": out.be_calculated, "be_used": out.be_used,
        "sid_simple": out.sid_values.sid_simple,
        "sid_basic": out.sid_values.sid_basic,
        "sid_full": out.sid_values.sid_full,
        "sid_effective": out.sid_effective, "sig": out.sig,
        "sig_reliability": out.sig_reliability,
        "cl_na_ratio": out.cl_na_ratio,
        "sid_effect": out.sid_effect, "albumin_effect": out.albumin_effect,
        "lactate_effect": out.lactate_effect, "residual_effect": out.residual_effect,
        "anion_gap": out.anion_gap, "anion_gap_corrected": out.anion_gap_corrected,
        "compensation_status": out.compensation_status,
        "headline_dominant": out.headline.dominant_mechanism if out.headline else "",
        "headline_significant": "|".join(out.headline.significant_mechanisms) if out.headline else "",
        "headline_contributing": "|".join(out.headline.contributing_mechanisms) if out.headline else "",
        "headline_respiratory": out.headline.respiratory_status if out.headline else "",
        "headline_pattern": out.headline.pattern_note if out.headline else "",
        "headline_confidence": out.headline.confidence if out.headline else "",
        "dominant_disorder": out.dominant_disorder,
        "disorder_components": ",".join(out.disorder_components),
        "flags": ",".join(out.flags),
        "warnings": "|".join(out.warnings),
        "soft_warnings": "|".join(out.soft_warnings),
        "missing_params": ",".join(out.missing_params),
        "cds_notes_count": len(out.cds_notes),
        "sample_type": inp.sample_type,
    }


def dict_to_input(d: Dict) -> StewartInput:
    def safe_float(val):
        if val is None or val == "" or (isinstance(val, float) and math.isnan(val)):
            return None
        return float(val)
    
    sample_type = "arterial"
    if "sample_type" in d:
        sample_type = parse_sample_type(d.get("sample_type"))
        if sample_type is None:
            raise ValueError("sample_type arterial ya da venous olmalı")

    return StewartInput(
        ph=float(d.get("ph", 7.4)), pco2=float(d.get("pco2", 40)),
        na=float(d.get("na", 140)), cl=float(d.get("cl", 100)),
        hco3=safe_float(d.get("hco3") or d.get("hco3_input")),
        be=safe_float(d.get("be") or d.get("be_input")),
        k=safe_float(d.get("k")), ca=safe_float(d.get("ca")),
        mg=safe_float(d.get("mg")), lactate=safe_float(d.get("lactate")),
        albumin_gl=safe_float(d.get("albumin_gl")), po4=safe_float(d.get("po4")),
        sample_type=sample_type,
    )


def stewart_input_from_normalized(values: Dict[str, float]) -> StewartInput:
    """Construct StewartInput from normalized numeric dictionary"""
    return StewartInput(
        ph=values["ph"],
        pco2=values["pco2"],
        na=values["na"],
        cl=values["cl"],
        hco3=values.get("hco3"),
        be=values.get("be"),
        k=values.get("k"),
        ca=values.get("ca"),
        mg=values.get("mg"),
        lactate=values.get("lactate"),
        albumin_gl=values.get("albumin_gl"),
        po4=values.get("po4"),
        is_be_base_deficit=values.get("is_be_base_deficit", False),
        sample_type=values.get("sample_type", "arterial"),
    )


def normalize_input(data: Dict, mode: str = "quick") -> Tuple[Optional[StewartInput], Any]:
    """Single entry point for validation + normalization"""
    validation = validate_input_dict(data, mode=mode)
    if not validation.is_valid:
        return None, validation

    normalized = validation.normalized_values
    inp = stewart_input_from_normalized(normalized)
    return inp, validation
