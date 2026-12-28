# app.py
# Stewart Asit-Baz Analizi - Streamlit UI Orchestrator
# Derived Value Management & Sign Error Detection
# UI components are imported from ui_components.py

import streamlit as st
import pandas as pd
from datetime import datetime
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# === CORE IMPORTS ===
from core import (
    StewartInput, analyze_stewart, classify_anion_gap, output_to_dict, dict_to_input,
    calculate_hco3, calculate_be, interpret_sid_direction,
    normalize_input
)

# === CONSTANTS ===
from constants import (
    PH_MIN, PH_MAX, PCO2_MIN, PCO2_MAX,
    NA_MIN, NA_MAX, CL_MIN, CL_MAX, K_MIN, K_MAX,
    CA_MIN, CA_MAX, CA_NORMAL, MG_MIN, MG_MAX, MG_NORMAL,
    LACTATE_MIN, LACTATE_MAX,
    ALBUMIN_MIN_GL, ALBUMIN_MAX_GL, ALBUMIN_NORMAL_GL,
    ALBUMIN_MIN_GDL, ALBUMIN_MAX_GDL, ALBUMIN_NORMAL_GDL,
    PO4_MIN, PO4_MAX, PO4_NORMAL,
    P_MOLAR_MASS, MG_MOLAR_MASS,
    BE_MIN, BE_MAX, HCO3_MIN, HCO3_MAX,
    UI_TEXTS, SAMPLE_CASES, REFERENCES
)
from validation import mgdl_to_mmol

# === UI COMPONENTS ===
from ui_components import (
    render_headline,
    render_basic_values,
    render_contribution_breakdown,
    render_sid_table,
    render_stewart_params,
    render_anion_gap,
    render_compensation,
    render_classic_comparison,
    render_cds_notes,
    render_soft_warnings,
    render_warnings,
    get_case_value,
    render_footer
)

# === VISUALIZATION ===
from visualization import render_visualization_section

# === LOGGING ===
from logger import log_user_action, log_analysis_error

# === SERVICES ===
from services import process_batch, read_batch_csv, check_be_sign_error


# =============================================================================
# PAGE CONFIG
# =============================================================================

st.set_page_config(page_title="Stewart Asit-Baz Analizi", page_icon="🩸", layout="wide")

# === HEADER ===
st.title(UI_TEXTS["app_title"])
st.markdown(f"*{UI_TEXTS['app_subtitle']}*")

# Landing description
with st.expander("ℹ️ Bu araç hakkında", expanded=False):
    st.markdown(UI_TEXTS["landing_description"])

# Disclaimer
st.caption(f"⚕️ {UI_TEXTS['disclaimer_short']}")

# Arayüz etiketleri → çekirdek örnek türü kodu; "Arteriyel"/"Venöz" çevirisi yalnız burada yapılır
SAMPLE_TYPE_CHOICES = {"Arteriyel": "arterial", "Venöz": "venous"}


# =============================================================================
# SIDEBAR
# =============================================================================

st.sidebar.header("⚙️ Ayarlar")
mod = st.sidebar.radio(
    "Hesaplama Modu", 
    ["Hızlı (Klinik)", "Gelişmiş"],
    help="Hızlı: Fencl-derived residual\nGelişmiş: SIG = SIDa - SIDe"
)

# =============================================================================
# SESSION STATE DEFAULTS
# =============================================================================
for prefix in ["quick", "adv"]:
    st.session_state.setdefault(f"{prefix}_ph", 7.40)
    st.session_state.setdefault(f"{prefix}_pco2", 40.0)
    st.session_state.setdefault(f"{prefix}_na", 140.0)
    st.session_state.setdefault(f"{prefix}_cl", 100.0)
    st.session_state.setdefault(f"{prefix}_k", 4.0)
    st.session_state.setdefault(f"{prefix}_lac", 1.0)
    st.session_state.setdefault(f"{prefix}_ca", CA_NORMAL)
    st.session_state.setdefault(f"{prefix}_mg", MG_NORMAL)
    st.session_state.setdefault(f"{prefix}_alb", ALBUMIN_NORMAL_GL)
    st.session_state.setdefault(f"{prefix}_alb_gdl", ALBUMIN_NORMAL_GDL)
    st.session_state.setdefault(f"{prefix}_po4", PO4_NORMAL)
    st.session_state.setdefault(f"{prefix}_alb_unit", "g/L")

st.session_state.setdefault("quick_k_var", False)
st.session_state.setdefault("quick_lac_var", False)
st.session_state.setdefault("quick_alb_var", False)
# Gelişmiş mod: ileri parametreler isteğe bağlıdır; varsayılan "girilmedi" (normal değer varsayılmaz)
for _anahtar in ("adv_k_var", "adv_lac_var", "adv_ca_var", "adv_mg_var", "adv_po4_var", "adv_alb_var"):
    st.session_state.setdefault(_anahtar, False)
st.session_state.setdefault("adv_mineral_unit", "mmol/L")
st.session_state.setdefault("adv_mg_mgdl", round(MG_NORMAL * MG_MOLAR_MASS / 10, 2))
st.session_state.setdefault("adv_po4_mgdl", round(PO4_NORMAL * P_MOLAR_MASS / 10, 2))

st.sidebar.divider()

# === SAMPLE CASES ===
st.sidebar.header("📚 Hazır Vakalar")
selected_case = st.sidebar.selectbox(
    "Örnek vaka seç",
    ["-- Seçiniz --"] + list(SAMPLE_CASES.keys()),
    format_func=lambda x: SAMPLE_CASES[x]["name"] if x in SAMPLE_CASES else x
)

if selected_case != "-- Seçiniz --":
    case = SAMPLE_CASES[selected_case]
    st.sidebar.info(f"**{case['name']}**\n\n{case['description']}")
    st.sidebar.caption(f"💡 {case['teaching_point']}")
    if st.sidebar.button("🔄 Değerleri Yükle", use_container_width=True):
        values = case["values"]
        # Hazır vaka arteriyel değerlerdir; önceki seçim "Venöz" kalmışsa arteriyel olur
        st.session_state["sample_type"] = "Arteriyel"
        # Temel parametreler (hem quick hem advanced)
        for key in ["ph", "pco2", "na", "cl"]:
            if key in values:
                val = float(values[key])
                st.session_state[f"quick_{key}"] = val
                st.session_state[f"adv_{key}"] = val
        if "k" in values:
            val = float(values["k"])
            st.session_state["quick_k"] = val
            st.session_state["adv_k"] = val
        st.session_state["adv_k_var"] = "k" in values
        st.session_state["quick_k_var"] = "k" in values
        # Vakalarda Ca, Mg ve fosfat yok: gelişmiş modda "girilmedi" olarak yüklenir
        for _anahtar in ("adv_ca_var", "adv_mg_var", "adv_po4_var"):
            st.session_state[_anahtar] = False
        if "lactate" in values:
            val = float(values["lactate"])
            st.session_state["quick_lac"] = val
            st.session_state["adv_lac"] = val
            st.session_state["quick_lac_var"] = True
            st.session_state["adv_lac_var"] = True
        else:
            st.session_state["quick_lac_var"] = False
            st.session_state["adv_lac_var"] = False
        if "albumin_gl" in values:
            alb = float(values["albumin_gl"])
            st.session_state["quick_alb"] = alb
            st.session_state["adv_alb"] = alb
            st.session_state["quick_alb_var"] = True
            st.session_state["adv_alb_var"] = True
            if alb > 10:
                st.session_state["quick_alb_unit"] = "g/L"
                st.session_state["adv_alb_unit"] = "g/L"
            else:
                st.session_state["quick_alb_unit"] = "g/dL"
                st.session_state["adv_alb_unit"] = "g/dL"
        else:
            st.session_state["quick_alb_var"] = False
            st.session_state["adv_alb_var"] = False
        if "be" in values:
            st.session_state["quick_be_manual"] = float(values["be"])
            st.session_state["adv_be_manual"] = float(values["be"])
        log_user_action("load_sample_case", {"case": selected_case})
        st.rerun()

st.sidebar.divider()
batch_mode = st.sidebar.checkbox("📊 Batch Modu (CSV)")


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def create_download_csv(inp, out):
    """Create downloadable CSV from single analysis"""
    data = output_to_dict(inp, out)
    df = pd.DataFrame([data])
    return df.to_csv(index=False).encode("utf-8")


def render_derived_values_section(ph: float, pco2: float, mode_prefix: str,
                                  sample_type: str = "arterial"):
    """
    Türetilmiş değerler (HCO₃ ve BE) için ortak UI bileşeni.
    Her iki modda da aynı mantığı kullanır.
    sample_type: BE işaret denetiminin normal sınırlarını belirler.

    Returns:
        tuple: (hco3_to_use, be_to_use, is_be_base_deficit, should_stop)
    """
    # Hesaplanan değerler
    hco3_calc = calculate_hco3(ph, pco2)
    be_calc = calculate_be(ph, hco3_calc)
    
    st.markdown("---")
    st.markdown("##### 📊 Türetilmiş Değerler")
    
    # Hesaplanan değerleri göster
    calc_col1, calc_col2 = st.columns(2)
    with calc_col1:
        st.metric("HCO₃⁻ (hesaplanan)", f"{hco3_calc:.1f} mEq/L")
    with calc_col2:
        st.metric("BE (hesaplanan)", f"{be_calc:+.1f} mEq/L")
    
    # Doğrulama modu checkbox
    verify_mode = st.checkbox(
        "🔍 Cihaz değerlerini doğrula",
        help="Kan gazı cihazınızın gösterdiği HCO₃ veya BE değerini girerek tutarlılığı kontrol edebilirsiniz.",
        key=f"{mode_prefix}_verify_mode"
    )
    
    # Varsayılan değerler
    hco3_to_use = None  # None = hesaplansın
    be_to_use = None    # None = hesaplansın
    is_bd = False
    should_stop = False
    
    if verify_mode:
        # Hesaplanan değer giriş aralığının dışındaysa kutu boş açılır: Streamlit aralık dışı başlangıçta
        # çöker, sınıra çekilen değer ise cihaz değeriymiş gibi analize girerdi
        def baslangic(hesaplanan, en_az, en_cok):
            return hesaplanan if en_az <= hesaplanan <= en_cok else None

        st.info("💡 Cihaz değerini girmek tutarlılık kontrolü sağlar. Fark >2 mEq/L ise uyarı alırsınız.")
        
        verify_col1, verify_col2 = st.columns(2)
        
        with verify_col1:
            hco3_verify = st.checkbox("HCO₃⁻ doğrula", key=f"{mode_prefix}_hco3_verify")
            if hco3_verify:
                hco3_manual = st.number_input(
                    "Cihaz HCO₃⁻ (mEq/L)", 
                    HCO3_MIN, HCO3_MAX, baslangic(hco3_calc, HCO3_MIN, HCO3_MAX), 0.1,
                    key=f"{mode_prefix}_hco3_manual"
                )
                hco3_diff = 0.0 if hco3_manual is None else abs(hco3_manual - hco3_calc)
                
                if hco3_manual is None:
                    st.info("Cihaz değeri girilmedi; hesaplanan HCO₃ kullanılacak.")
                elif hco3_diff > 2:
                    st.error(f"🚨 HCO₃ farkı: {hco3_diff:.1f} mEq/L (hesaplanan: {hco3_calc:.1f})")
                    st.warning("Bu fark önemli. Örnek kalitesi, cihaz kalibrasyonu veya giriş hatası olabilir.")
                else:
                    st.success(f"✅ HCO₃ tutarlı (fark: {hco3_diff:.1f} mEq/L)")
                
                hco3_to_use = hco3_manual
        
        with verify_col2:
            be_verify = st.checkbox("BE doğrula", key=f"{mode_prefix}_be_verify")
            if be_verify:
                be_col1, be_col2 = st.columns([3, 1])
                with be_col1:
                    be_manual = st.number_input(
                        "Cihaz BE (mEq/L)", 
                        BE_MIN, BE_MAX, baslangic(be_calc, BE_MIN, BE_MAX), 0.1,
                        key=f"{mode_prefix}_be_manual"
                    )
                with be_col2:
                    is_bd = st.checkbox("BD", key=f"{mode_prefix}_is_bd", help="Base Deficit olarak girdiyseniz işaretleyin")
                
                if be_manual is None:
                    st.info("Cihaz değeri girilmedi; hesaplanan BE kullanılacak.")
                    return hco3_to_use, None, False, should_stop

                # BD ise işareti çevir
                be_effective = -be_manual if is_bd else be_manual
                be_diff = abs(be_effective - be_calc)
                
                # İşaret hatası kontrolü
                sign_check = check_be_sign_error(ph, be_effective, sample_type)
                
                if sign_check["has_error"]:
                    st.warning(sign_check["message"])
                    st.info("ℹ️ Kronik solunumsal bozuklukta (örn. KOAH) bu birleşim görülebilir. İşaret hatası değilse analize devam edin.")
                    
                    # Net yönlendirme
                    if be_manual > 0:
                        st.info(f"💡 **İşaret hatasıysa:** Değeri **{-be_manual:.1f}** olarak değiştirin veya **BD** kutusunu işaretleyin.")
                    else:
                        st.info(f"💡 **İşaret hatasıysa:** Değeri **{-be_manual:.1f}** olarak değiştirin.")
                    
                    # Karar (Faruk): yalnızca uyarı, analiz ENGELLENMEZ. pH ile BE işareti çelişkisi
                    # akut/kronik solunumsal bozuklukta fizyolojik olabilir (örn. KOAH: pH 7.28, BE +4).
                
                elif be_diff > 2:
                    st.error(f"🚨 BE farkı: {be_diff:.1f} mEq/L (hesaplanan: {be_calc:+.1f})")
                    st.warning("Bu fark önemli. Örnek kalitesi, cihaz kalibrasyonu veya giriş hatası olabilir.")
                else:
                    st.success(f"✅ BE tutarlı (fark: {be_diff:.1f} mEq/L)")
                
                # HAM değer döner: BD bayrağıyla birlikte çekirdeğe gider ve işaret orada bir kez
                # çevrilir. be_effective gönderilirse işaret iki kez çevrilirdi.
                be_to_use = be_manual
    
    return hco3_to_use, be_to_use, is_bd, should_stop


# =============================================================================
# SAMPLE TYPE SELECTION
# =============================================================================

sample_type = None
if not batch_mode:
    sample_type_label = st.radio(
        "Kan örneği",
        list(SAMPLE_TYPE_CHOICES),
        index=None,
        horizontal=True,
        key="sample_type",
    )
    sample_type = SAMPLE_TYPE_CHOICES.get(sample_type_label)
    if sample_type is None:
        st.info("Kan örneğinin türünü seçin.")
    else:
        st.info(UI_TEXTS[f"{sample_type}_notice"])


# =============================================================================
# BATCH MODE
# =============================================================================

if batch_mode:
    st.header("📊 Batch Analiz")
    st.info(UI_TEXTS["batch_sample_type_notice"])
    st.caption(UI_TEXTS["electrolyte_source_notice"])
    
    # Sample CSV download
    sample_csv = """ph,pco2,na,cl,k,lactate,albumin_gl,be
7.40,40,140,102,4.0,1.0,40,0
7.30,30,138,108,4.5,3.0,35,-6
7.25,25,136,100,5.0,8.0,28,-12"""
    
    st.download_button(
        "📥 Örnek CSV İndir",
        sample_csv,
        "sample_stewart.csv",
        "text/csv",
        help="Bu formatı kullanarak kendi verilerinizi hazırlayın"
    )
    
    uploaded = st.file_uploader("CSV dosyası yükle", type=["csv"])
    
    if uploaded:
        try:
            df = read_batch_csv(uploaded)
            st.success(f"✅ {len(df)} satır yüklendi")
            st.dataframe(df.head())
            
            if st.button("🔬 Toplu Analiz Yap", type="primary"):
                log_user_action("batch_start", {"rows": len(df)})
                
                mode_key = "quick" if mod == "Hızlı (Klinik)" else "advanced"
                
                with st.spinner("Analiz ediliyor..."):
                    results, errors = process_batch(df, mode_key)
                
                if results:
                    st.success(f"✅ {len(results)} başarılı analiz")
                    kontrol = [r["row"] for r in results if r.get("status") == "CHECK"]
                    if kontrol:
                        st.warning(f"⚠️ {len(kontrol)} satırda Na/Cl kolonları yer değiştirmiş olabilir "
                                   f"(satır {', '.join(map(str, kontrol))}); status sütununda CHECK. Değerleri kontrol edin.")
                    result_df = pd.DataFrame(results)
                    st.dataframe(result_df)
                    
                    csv = result_df.to_csv(index=False).encode("utf-8")
                    st.download_button(
                        "📥 Sonuçları İndir",
                        csv,
                        f"stewart_results_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                        "text/csv"
                    )
                
                if errors:
                    st.error(f"❌ {len(errors)} hatalı satır")
                    for e in errors:
                        st.caption(f"Satır {e['row']}: {e['errors']}")
                
                log_user_action("batch_complete", {"success": len(results), "errors": len(errors)})
                
        except Exception as e:
            st.error(f"CSV okuma hatası: {e}")
            log_analysis_error("csv_parse_error", {"error": str(e)})


# =============================================================================
# QUICK MODE
# =============================================================================

elif mod == "Hızlı (Klinik)":
    st.header("🩸 Hızlı Analiz")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Kan Gazı (Ölçülen)")
        ph = st.number_input("pH", PH_MIN, PH_MAX, step=0.01, key="quick_ph")
        pco2 = st.number_input("pCO₂ (mmHg)", PCO2_MIN, PCO2_MAX, step=0.1, key="quick_pco2")
        
        # Türetilmiş değerler bölümü
        hco3, be_input, is_bd, should_stop = render_derived_values_section(
            ph, pco2, "quick", sample_type or "arterial")
    
    with col2:
        st.subheader("Elektrolitler")
        na = st.number_input("Na⁺ (mmol/L)", NA_MIN, NA_MAX, step=0.1, key="quick_na")
        cl = st.number_input("Cl⁻ (mmol/L)", CL_MIN, CL_MAX, step=0.1, key="quick_cl")
        st.caption(UI_TEXTS["electrolyte_source_notice"])
        
        k = st.number_input("K⁺ (mmol/L)", K_MIN, K_MAX, step=0.1, key="quick_k") \
            if st.checkbox("K⁺ var", key="quick_k_var") else None

        lac_var = st.checkbox("Laktat var", key="quick_lac_var")
        lactate = st.number_input("Laktat (mmol/L)", LACTATE_MIN, LACTATE_MAX, step=0.1, key="quick_lac") if lac_var else None
        
        alb_var = st.checkbox("Albümin var", key="quick_alb_var")
        if alb_var:
            alb_unit = st.selectbox("Birim", ["g/L", "g/dL"], key="quick_alb_unit")
            if alb_unit == "g/L":
                alb = st.number_input("Albümin (g/L)", ALBUMIN_MIN_GL, ALBUMIN_MAX_GL, step=0.1, key="quick_alb")
                albumin_gl = alb
            else:
                alb = st.number_input("Albümin (g/dL)", ALBUMIN_MIN_GDL, ALBUMIN_MAX_GDL, step=0.1, key="quick_alb_gdl")
                albumin_gl = alb * 10
        else:
            albumin_gl = None
    
    # === ANALYZE BUTTON ===
    analyze_disabled = should_stop or sample_type is None

    if should_stop:
        st.error("🚫 İşaret hatası düzeltilmeden analiz yapılamaz. Lütfen yukarıdaki uyarıyı kontrol edin.")

    if st.button("🔬 Analiz Et", type="primary", use_container_width=True, disabled=analyze_disabled):
        inp = StewartInput(
            ph=ph, pco2=pco2, na=na, cl=cl, k=k, hco3=hco3, be=be_input,
            is_be_base_deficit=is_bd, lactate=lactate, albumin_gl=albumin_gl,
            sample_type=sample_type
        )
        out, val = analyze_stewart(inp, "quick")
        
        if not val.is_valid:
            for e in val.errors:
                st.error(f"❌ {e}")
            st.stop()
        
        log_user_action("quick_analysis", {"ph": ph, "pco2": pco2})
        
        st.divider()
        
        # === RESULTS ===
        
        # Headline
        if out.headline:
            render_headline(out.headline, out.mechanism_analysis)
        st.info(UI_TEXTS[f"{sample_type}_notice"])

        st.divider()

        # Warnings
        render_warnings(out.warnings)

        # Basic values
        render_basic_values(ph, pco2, out.hco3_used, out.be_used, out.hco3_source, out.be_source,
                            k=k, sample_type=sample_type,
                            sinirda=" sınırda " in out.headline.dominant_mechanism)

        st.divider()

        # Contribution breakdown
        if out.contribution:
            render_contribution_breakdown(out.contribution, out.mechanism_analysis, out.mechanism_badges)

        st.divider()

        # SID table
        st.subheader("🔍 SID Değerleri")
        render_sid_table(out, interpret_sid_direction)

        # Anyon açığı normalken de görünür (Faruk, 2026-12-27); değerler şüpheliyken yalnız yüksekse
        if not out.headline.dominant_mechanism.endswith("kontrol edin.") or any(classify_anion_gap(ag) == "high"
               for ag in (out.anion_gap, out.anion_gap_corrected) if ag is not None):
            render_anion_gap(out)

        # Compensation
        render_compensation(out)
        
        # Classic comparison
        if out.classic_comparison:
            render_classic_comparison(out.classic_comparison)
        
        # CDS notes
        if out.cds_notes:
            render_cds_notes(out.cds_notes)
        
        # Soft warnings
        render_soft_warnings(out.soft_warnings)
        
        # Download
        st.divider()
        csv_data = create_download_csv(inp, out)
        st.download_button("📥 Sonucu İndir (CSV)", csv_data, "stewart_result.csv", "text/csv")


# =============================================================================
# ADVANCED MODE
# =============================================================================

else:  # Gelişmiş mod
    st.header("🔬 Gelişmiş Analiz")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("Kan Gazı (Ölçülen)")
        ph = st.number_input("pH", PH_MIN, PH_MAX, step=0.01, key="adv_ph")
        pco2 = st.number_input("pCO₂", PCO2_MIN, PCO2_MAX, step=0.1, key="adv_pco2")
        
        # Türetilmiş değerler bölümü
        hco3, be_input, is_bd, should_stop = render_derived_values_section(
            ph, pco2, "adv", sample_type or "arterial")
    
    with col2:
        st.subheader("Elektrolitler")
        na = st.number_input("Na⁺ (mmol/L)", NA_MIN, NA_MAX, step=0.1, key="adv_na")
        cl = st.number_input("Cl⁻ (mmol/L)", CL_MIN, CL_MAX, step=0.1, key="adv_cl")
        st.caption(UI_TEXTS["electrolyte_source_notice"])
        # İleri parametreler isteğe bağlıdır: işaretlenmeyen değer "girilmedi" sayılır (normal değer varsayılmaz)
        k = st.number_input("K⁺ (mmol/L)", K_MIN, K_MAX, step=0.1, key="adv_k") \
            if st.checkbox("K⁺ var", key="adv_k_var") else None
        lactate = st.number_input("Laktat (mmol/L)", LACTATE_MIN, LACTATE_MAX, step=0.1, key="adv_lac") \
            if st.checkbox("Laktat var", key="adv_lac_var") else None

    with col3:
        st.subheader("İleri Parametreler")
        ca = st.number_input("İyonize Ca²⁺ (mmol/L)", CA_MIN, CA_MAX, step=0.01, key="adv_ca",
                             help="İyonize kalsiyum; total Ca değil") \
            if st.checkbox("İyonize Ca²⁺ var", key="adv_ca_var") else None

        mineral_unit = st.selectbox("Mg²⁺ ve fosfat birimi", ["mmol/L", "mg/dL"], key="adv_mineral_unit")
        mg = None
        if st.checkbox("Mg²⁺ var", key="adv_mg_var"):
            if mineral_unit == "mmol/L":
                mg = st.number_input("Mg²⁺ (mmol/L)", MG_MIN, MG_MAX, step=0.01, key="adv_mg")
            else:
                mg_mgdl = st.number_input("Mg²⁺ (mg/dL)", round(MG_MIN * MG_MOLAR_MASS / 10, 2),
                                          round(MG_MAX * MG_MOLAR_MASS / 10, 2), step=0.1, key="adv_mg_mgdl")
                mg = round(mgdl_to_mmol(mg_mgdl, MG_MOLAR_MASS), 3)
        po4 = None
        if st.checkbox("Fosfat var", key="adv_po4_var"):
            if mineral_unit == "mmol/L":
                po4 = st.number_input("Fosfat (mmol/L)", PO4_MIN, PO4_MAX, step=0.1, key="adv_po4")
            else:
                po4_mgdl = st.number_input("Fosfat (mg/dL)", round(PO4_MIN * P_MOLAR_MASS / 10, 2),
                                           round(PO4_MAX * P_MOLAR_MASS / 10, 2), step=0.1, key="adv_po4_mgdl")
                po4 = round(mgdl_to_mmol(po4_mgdl, P_MOLAR_MASS), 3)

        albumin_gl = None
        if st.checkbox("Albümin var", key="adv_alb_var"):
            alb_unit = st.selectbox("Albümin birimi", ["g/L", "g/dL"], key="adv_alb_unit")
            if alb_unit == "g/L":
                albumin_gl = st.number_input("Albümin (g/L)", ALBUMIN_MIN_GL, ALBUMIN_MAX_GL, step=0.1, key="adv_alb")
            else:
                alb_gdl = st.number_input("Albümin (g/dL)", ALBUMIN_MIN_GDL, ALBUMIN_MAX_GDL, step=0.1, key="adv_alb_gdl")
                albumin_gl = alb_gdl * 10
    
    # === ANALYZE BUTTON ===
    analyze_disabled = should_stop or sample_type is None

    if should_stop:
        st.error("🚫 İşaret hatası düzeltilmeden analiz yapılamaz. Lütfen yukarıdaki uyarıyı kontrol edin.")

    if st.button("🔬 Gelişmiş Analiz", type="primary", use_container_width=True, disabled=analyze_disabled):
        inp = StewartInput(
            ph=ph, pco2=pco2, na=na, cl=cl, k=k,
            ca=ca, mg=mg, lactate=lactate,
            albumin_gl=albumin_gl, po4=po4,
            hco3=hco3, be=be_input, is_be_base_deficit=is_bd,
            sample_type=sample_type
        )
        out, val = analyze_stewart(inp, "advanced")
        
        if not val.is_valid:
            for e in val.errors:
                st.error(f"❌ {e}")
            st.stop()
        
        log_user_action("advanced_analysis", {"ph": ph, "pco2": pco2})
        
        st.divider()
        
        # === RESULTS ===
        
        # Headline
        if out.headline:
            render_headline(out.headline, out.mechanism_analysis)
        st.info(UI_TEXTS[f"{sample_type}_notice"])

        st.divider()

        # Warnings
        render_warnings(out.warnings)

        # Basic values
        render_basic_values(ph, pco2, out.hco3_used, out.be_used, out.hco3_source, out.be_source,
                            k=k, sample_type=sample_type,
                            sinirda=" sınırda " in out.headline.dominant_mechanism)

        st.divider()

        # Contribution breakdown
        if out.contribution:
            render_contribution_breakdown(out.contribution, out.mechanism_analysis, out.mechanism_badges)

        st.divider()

        # SID table
        st.subheader("🔍 SID Değerleri")
        render_sid_table(out, interpret_sid_direction)

        # Stewart parameters (advanced only)
        render_stewart_params(out, None)
        
        # Anion gap (advanced only)
        render_anion_gap(out)
        
        # Compensation
        render_compensation(out)
        
        # Visualization (advanced only)
        with st.expander("📈 Görselleştirme", expanded=False):
            render_visualization_section(inp, out)
        
        # Classic comparison
        if out.classic_comparison:
            render_classic_comparison(out.classic_comparison)
        
        # CDS notes
        if out.cds_notes:
            render_cds_notes(out.cds_notes)
        
        # Soft warnings
        render_soft_warnings(out.soft_warnings)
        
        # Download
        st.divider()
        csv_data = create_download_csv(inp, out)
        st.download_button("📥 Sonucu İndir (CSV)", csv_data, "stewart_result.csv", "text/csv")


# =============================================================================
# FOOTER
# =============================================================================

render_footer(REFERENCES)
