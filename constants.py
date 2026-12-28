# constants.py
# Stewart Asit-Baz Analizi - Sabitler, CDS Notları ve Hazır Vakalar
# Literatür Referanslı Threshold Dokümantasyonu

from typing import NamedTuple

# =============================================================================
# 📚 LİTERATÜR REFERANSLARI
# =============================================================================
# Bu dosyadaki eşik değerleri aşağıdaki kaynaklara dayanmaktadır.
# Künyeler PubMed kaydından alındı (2026-11-12). Kimlik (yazar/başlık/dergi/PMID)
# doğrulandı; aşağıda bir etiketle işaretlenen tek tek sayısal değerlerin makalenin
# tam metninde geçtiği ayrıca doğrulanmadı (yalnız özet okundu), satırında
# "Ref:" ile alıntı verilenler hariç.
#
# [STEWART-1983]   Stewart PA. Modern quantitative acid-base chemistry.
#                  Can J Physiol Pharmacol. 1983;61(12):1444-61. PMID 6423247
#
# [FIGGE-1991]     Figge J, Rossing TH, Fencl V. The role of serum proteins in
#                  acid-base equilibria. J Lab Clin Med. 1991;117(6):453-67.
#                  PMID 2045713
#
# [FIGGE-1992]     Figge J, Mydosh T, Fencl V. Serum proteins and acid-base
#                  equilibria: a follow-up. J Lab Clin Med. 1992;120(5):713-9.
#                  PMID 1431499
#
# [FENCL-2000]     Fencl V, Jabor A, Kazda A, Figge J. Diagnosis of metabolic
#                  acid-base disturbances in critically ill patients.
#                  Am J Respir Crit Care Med. 2000;162(6):2246-51. PMID 11112147
#
# [MORGAN-2009]    Morgan TJ. The Stewart approach--one clinician's perspective.
#                  Clin Biochem Rev. 2009;30(2):41-54. PMID 19565024
#
# [KELLUM-2007]    Kellum JA. Disorders of acid-base balance.
#                  Crit Care Med. 2007;35(11):2630-6. PMID 17893626
#                  (Eski etiket KELLUM-2009 / "2009;37(1):76-86" PubMed'de yoktu;
#                  aynı başlıklı makale 2007 kaydıdır.)
#
# [STORY-2016]     Story DA. Stewart acid-base: a simplified bedside approach.
#                  Anesth Analg. 2016;123(2):511-5. PMID 27140683
#
# [BEREND-2014]    Berend K, de Vries AP, Gans RO. Physiological approach to
#                  assessment of acid-base disturbances. N Engl J Med.
#                  2014;371(15):1434-45. PMID 25295502
# =============================================================================

# =============================================================================
# 🔬 pH ARALIKLARI
# =============================================================================
# Referans: [BEREND-2014], [KELLUM-2007]
# Normal arteriyel kan pH'ı: 7.35-7.45
# Yaşamla bağdaşan sınırlar: ~6.8 - ~7.8
# pH < 6.8 veya > 7.8: Ciddi enzim disfonksiyonu, kardiyak arrest riski

PH_MIN = 6.50              # Hard limit - bunun altı fizyolojik olarak imkansız
PH_MAX = 7.90              # Hard limit - bunun üstü fizyolojik olarak imkansız
PH_NORMAL_LOW = 7.35       # [BEREND-2014] Normal aralık alt sınırı
PH_NORMAL_HIGH = 7.45      # [BEREND-2014] Normal aralık üst sınırı
PH_PRIMER_AYRIM = 7.40     # Normal pH aralığında pCO2 ve BE aynı yönde anormalse primer bozukluk
                           # pH'ın 7.40'a göre tarafından seçilir (klasik kural; Faruk'un klinik kararı)

# Klinik yorumlama eşikleri:
# pH < 7.20: Şiddetli asidemi - acil müdahale
# pH < 7.35: Asidemi
# pH > 7.45: Alkalemi
# pH > 7.55: Şiddetli alkalemi - acil müdahale

# =============================================================================
# 🌬️ pCO2 ARALIKLARI (mmHg)
# =============================================================================
# Referans: [BEREND-2014], [KELLUM-2007]
# Normal: 35-45 mmHg (deniz seviyesinde)
# Fizyolojik kompanzasyon sınırları: ~10-80 mmHg
# Kritik değerler: <20 (şiddetli hipokapni), >80 (şiddetli hiperkapni)

PCO2_MIN = 5.0             # Hard limit - mekanik ventilasyon altında bile nadir
PCO2_MAX = 250.0           # Hard limit - şiddetli hiperkapnik solunum yetmezliği
PCO2_NORMAL_LOW = 35.0     # [BEREND-2014] Normal aralık alt sınırı
PCO2_NORMAL_HIGH = 45.0    # [BEREND-2014] Normal aralık üst sınırı
PCO2_NORMAL = 40.0         # Hesaplamalarda kullanılan referans değer

# =============================================================================
# 🧪 HCO3 ARALIKLARI (mEq/L)
# =============================================================================
# Referans: [BEREND-2014]
# Not: HCO3 doğrudan ölçülmez, Henderson-Hasselbalch ile hesaplanır
# Normal (arteriyel): 22-28 mEq/L
# Metabolik asidoz: <22, Metabolik alkaloz: >28

HCO3_MIN = 5.0             # Şiddetli metabolik asidoz (hayati tehlike)
HCO3_MAX = 50.0            # Şiddetli metabolik alkaloz
# Hesaplanan HCO3 bunun üstündeyse başlık yorum yapmaz, pH ve pCO2'nin kontrolünü ister (Faruk, 2026-12-27).
# Yayımlanmış bir sınır değildir: taramada bulunan en yüksek gerçek değer 94'tür (kusma, iyileşmiş; PMID 33442435).
HCO3_IMPLAUSIBLE = 100.0
HCO3_NORMAL = 24.0         # [BEREND-2014] Referans değer
HCO3_NORMAL_LOW = 22.0     # Arteriyel HCO3 referans aralığı alt sınırı
HCO3_NORMAL_HIGH = 28.0    # Arteriyel HCO3 referans aralığı üst sınırı
# 22–28: AACB 2022 kan gazı raporlama önerisi (arteriyel). Önerinin aslına ulaşılamadı; sayı onu
# kullanan Alfred Pathology Handbook'tan alındı (pathology.alfred.org.au/handbook/?testid=584).
# Sağlıklı erişkin çalışması (n=182, PMID 21619466) ikincil özete göre 21–27 bildirir. Eski
# 22–26 aralığının birincil kaynağı bulunamadı. Laboratuvarın kendi aralığı önceliklidir.
HCO3_MISMATCH_THRESHOLD = 2.0  # Manuel-hesaplanan fark toleransı

# =============================================================================
# ⚡ ELEKTROLİT ARALIKLARI (mmol/L)
# =============================================================================
# Referans: [KELLUM-2007], [STORY-2016]

# --- Sodyum (Na⁺) ---
# Normal: 135-145 mmol/L
# SID hesaplamasının temel katyonu
NA_MIN = 80.0              # Hard limit - <120 ciddi hiponatremi
NA_MAX = 220.0             # Hard limit - >160 ciddi hipernatremi
NA_NORMAL = 140.0          # [KELLUM-2007] Referans değer

# --- Potasyum (K⁺) ---
# Normal: 3.5-5.0 mmol/L
# SID_full hesaplamasında kullanılır (minör katkı)
K_MIN = 1.5                # Hard limit - kardiyak arrest riski
K_MAX = 10.0               # Hard limit - kardiyak arrest riski
K_NORMAL = 4.0             # Referans değer

# --- Klor (Cl⁻) ---
# Normal: 98-106 mmol/L
# SID hesaplamasının temel anyonu - hiperkloremik asidoz belirleyicisi
CL_MIN = 50.0              # Hard limit
CL_MAX = 200.0             # Hard limit
CL_NORMAL = 100.0          # [KELLUM-2007] Referans değer

# --- Kalsiyum İyonize (Ca²⁺) ---
# Normal: 1.1-1.4 mmol/L (iyonize)
# SID_full'da minör katkı (2x valans)
CA_MIN = 0.5               # Ciddi hipokalsemi
CA_MAX = 2.5               # Ciddi hiperkalsemi
CA_NORMAL = 1.25           # Referans değer
CA_TOTAL_SUPHE_ESIGI = 1.6  # CSV'de Ca bu üstündeyse total Ca olabilir (total normal ~2.1–2.6; iyonize > 1.6
                           # ciddi hiperkalsemi). Satır CHECK olur, Ca hesaba katılmaz (Faruk'un kararı, kapanış B3)

# --- Magnezyum (Mg²⁺) ---
# Normal: 0.7-1.0 mmol/L
# SID_full'da minör katkı (2x valans)
MG_MIN = 0.3               # Ciddi hipomagnezemi
MG_MAX = 3.0               # Ciddi hipermagnezemi
MG_NORMAL = 0.85           # Referans değer

# =============================================================================
# 🔥 LAKTAT (mmol/L)
# =============================================================================
# Referans: [KELLUM-2007], [MORGAN-2009]
# Normal: <2 mmol/L
# Laktat güçlü bir anyondur ve SID'i düşürür (asidoz yönünde)
# Yüksek laktat = doku hipoperfüzyonu, sepsis, şok göstergesi

LACTATE_MIN = 0.0          # Alt sınır
LACTATE_MAX = 40.0         # Hayatta kalma bildirilen en yüksek değerler
LACTATE_NORMAL = 1.0       # Normal üst sınır ~2
LACTATE_THRESHOLD = 2.0    # [KELLUM-2007] Klinik anlamlılık eşiği

# Klinik yorumlama:
# <2: Normal
# 2-4: Hafif yükselme (hipoperfüzyon olabilir)
# 4-10: Orta-şiddetli (ciddi hipoperfüzyon)
# >10: Kritik (şok, çoklu organ yetmezliği)

# =============================================================================
# 🥚 ALBÜMİN
# =============================================================================
# Referans: [FIGGE-1991], [FENCL-2000]
# Albümin zayıf bir asittir (Atot'un ana bileşeni)
# Düşük albümin = alkaloz yönünde etki (maskeleme!)
# Kritik hasta popülasyonunda sık görülür

ALBUMIN_MIN_GL = 5.0       # Şiddetli hipoalbüminemi
ALBUMIN_MAX_GL = 60.0      # Nadir görülen üst değerler
ALBUMIN_NORMAL_GL = 42.0   # Albümin etkisi formülündeki referansla aynı (Story 2004: 0.25 × (42 − Alb)).
                           # Figge 1998 (Crit Care Med 26:1807, PMID 9824071) düzeltilmiş AG'de laboratuvarın
                           # kendi normal albüminini önerir; tek doğru değer yok, 42 bilinçli seçim (Faruk, Adım 8b)
ALBUMIN_LOW_GL = 35.0      # CDS eşiği - bu altı "düşük" kabul edilir
ALBUMIN_MIN_GDL = 0.5      # g/dL cinsinden alt sınır
ALBUMIN_MAX_GDL = 6.0      # g/dL cinsinden üst sınır
ALBUMIN_NORMAL_GDL = 4.2   # ALBUMIN_NORMAL_GL ile aynı değer (g/dL)

# =============================================================================
# 🧫 FOSFAT (mmol/L)
# =============================================================================
# Referans: [FIGGE-1992]
# Fosfat da zayıf asit olarak Atot'a katkıda bulunur
# Albümine göre daha az etkili

PO4_MIN = 0.3              # Ciddi hipofosfatemi
PO4_MAX = 4.0              # Ciddi hiperfosfatemi
PO4_NORMAL = 1.0           # Referans değer

# --- mg/dL → mmol/L dönüşümü: mmol/L = mg/dL × 10 / molar kütle (g/mol) ---
# Standart atom kütleleri. Laboratuvarlar fosfor ve Mg'yi sıklıkla mg/dL bildirir.
P_MOLAR_MASS = 30.974      # Fosfor (fosfat P olarak raporlanır)
MG_MOLAR_MASS = 24.305     # Magnezyum

# =============================================================================
# ⚖️ BASE EXCESS (mEq/L)
# =============================================================================
# Referans: [BEREND-2014]
# BE = metabolik komponentin miktarsal göstergesi
# Negatif = metabolik asidoz, Pozitif = metabolik alkaloz

BE_MIN = -30.0             # Şiddetli metabolik asidoz
BE_MAX = 30.0              # Şiddetli metabolik alkaloz
BE_NORMAL = 0.0            # İdeal değer
# Girilen ile hesaplanan BE arasındaki fark toleransı. Doğrudan bir hata eşiği yayımlanmamıştır; yedi BE
# formülünün ortalama sapması 0.9–1.5 mmol/L'dir (Lang & Zander 2002, PMID 12059083), 2 bunun üstündedir.
BE_MISMATCH_THRESHOLD = 2.0

# =============================================================================
# 🔬 SID DEĞERLERİ (mEq/L) - STEWART YAKLAŞIMI
# =============================================================================
# Referans: [STEWART-1983], [FENCL-2000], [MORGAN-2009]
#
# SID (Strong Ion Difference) = Güçlü katyonlar - Güçlü anyonlar
# Stewart'a göre SID, pH'ın bağımsız belirleyicilerinden biridir
#
# SID_simple  = Na - Cl (pratik, hızlı değerlendirme)
# SID_basic   = Na - Cl - Lactate (laktat etkisi dahil)
# SID_full    = (Na + K + Ca×2 + Mg×2) - (Cl + Lactate) (tam hesaplama)

SID_NORMAL_SIMPLE = 38.0   # Na - Cl; normal Cl≈102 varsayımı. Literatür 35-40 arası; yaygın kullanım 38.
SID_NORMAL_BASIC = 37.0    # Türetilmiş: SID_simple(38) − normal laktat(~1). Birincil literatür alıntısı değil.
SID_NORMAL_FULL = 42.0     # [STEWART-1983], [FENCL-2000]
# SIDa = (Na + K + Ca×2 + Mg×2) − (Cl + Lactate)
# Literatür normal aralık: 40-42 mEq/L (LITFL, Critical Care)
SID_LOW_THRESHOLD = 36.0   # Na−Cl bu altı = metabolik asidoz yönünde (normal 38 − 2)
SID_HIGH_THRESHOLD = 40.0  # Na−Cl bu üstü = metabolik alkaloz yönünde (normal 38 + 2)
# Bu iki eşik CDS'te Na−Cl'ye (SID_simple) uygulanır. Ref: Story DA ve ark. Br J Anaesth 2004
# (PMID 14665553): "sodium-chloride effect = [Na+]-[Cl-]-38"; ±2 uygulamanın anlamlılık eşiği
# (CLINICAL_SIGNIFICANCE_THRESHOLD). Faruk'un klinik kararı.
SID_NORMAL_RANGE = 2.0     # Normal kabul edilen varyasyon
SID_THRESHOLD = 2.0        # Klinik anlamlılık eşiği

# =============================================================================
# 🔍 SIG DEĞERLERİ (mEq/L) - STRONG ION GAP
# =============================================================================
# Referans: [FENCL-2000], [KELLUM-2007]
#
# SIG = SIDapparent - SIDeffective
# SIG > 0: Ölçülmemiş anyonlar mevcut (ketonlar, laktat dışı organik asitler,
#          toksik alkoller, sülfatlar, üremik toksinler)
# SIG < 0: Ölçülmemiş katyonlar veya ölçüm hatası (nadir)
#
# Klasik AG'den farkı: Albümin düzeltmesi otomatik dahil

# Normali laboratuvara göre değişir. Sağlıklı erişkinde ortalama 1.4 (Gunnerson 2010, PMID 19942401),
# 4.0 (Kneidinger 2013, PMID 23860697) ve 10.0 (Brussee 2021, PMID 34352585) bildirilmiştir. Bu yüzden
# "ölçülmemiş anyon" cümlesi SIG'in kendisine değil CDS_UNMEASURED_* kademelerine bağlıdır (Faruk, 2026-12-26).
SIG_NORMAL = 0.0           # Kuramsal değer
SIG_THRESHOLD = 2.0        # Klinik anlamlılık eşiği
SIG_HIGH = 2.0             # Bu üstü = ölçülmemiş anyon varlığı
SIG_LOW = -2.0             # Bu altı = ölçülmemiş katyon (nadir, genellikle hata)

# =============================================================================
# 📊 Cl/Na ORANI
# =============================================================================
# Referans: [STORY-2016]
# Normal oran: ~0.75-0.79
# Yüksek oran (>0.79): Hiperkloremik asidoz lehine
# Düşük oran (<0.75): Hipokloremik alkaloz lehine

CL_NA_RATIO_THRESHOLD = 0.79  # Bu üstü hiperkloremik patern (normal aralığın üstü; Faruk'un klinik kararı)

# =============================================================================
# 🎯 ANYON GAP (mEq/L) - KLASİK YAKLAŞIM
# =============================================================================
# Referans: [BEREND-2014]
# AG = Na - (Cl + HCO3)
# Tek eşik: ≥ AG_HIGH_THRESHOLD (15) yüksek, altı "yüksek değil"; yardım metinleri bu sabitten okunur
# Düzeltilmiş AG = AG + 2.5 × (4.2 - Albümin_g/dL)

AG_NORMAL = 12.0           # [LEGACY] UI'da kullanılmıyor; uygulanan eşik AG_HIGH_THRESHOLD
AG_THRESHOLD = 2.0         # Klinik anlamlılık toleransı

# Tek AG eşiği (Faruk'un klinik kararı, 2026-12-26). Eski "normal ≤ 11, 11–15 sınırda" kademesi kaldırıldı:
# Na−Cl normali 38 iken beklenen AG ≈ 13.5 (38 − HCO3 24.5) olduğundan sağlıklı kişi "sınırda" görünüyordu.
# AG'nin normal aralığı laboratuvara ve cihaza göre değişir (Sadjadi 2013, PMID 23776389: tek merkezde 3–11);
# bu yüzden sabit bir normal üst sınır yazılmaz.
AG_HIGH_THRESHOLD = 15.0   # HAGMA tarama eşiği (yüksek duyarlılık)
                           # Ref: Singapore Med J 2026 (PMID 38478728)

# =============================================================================
# ⚖️ KLİNİK ANLAMLILIK EŞİĞİ
# =============================================================================
# Bu değer, hesaplanan etkilerin "anlamlı" kabul edilme sınırıdır
# <2 mEq/L farklar genellikle klinik olarak önemsizdir

CLINICAL_SIGNIFICANCE_THRESHOLD = 2.0

# =============================================================================
# 🫁 KOMPANZASYON SABİTLERİ
# =============================================================================
# Referans: [BEREND-2014], Standard fizyoloji kitapları
#
# --- Metabolik Asidoz için Winter's Formülü ---
# Beklenen pCO2 = 1.5 × HCO3 + 8 (±2)
# [BEREND-2014]: En yaygın kullanılan kompanzasyon formülü

WINTERS_HCO3_COEFFICIENT = 1.5
WINTERS_CONSTANT = 8
WINTERS_TOLERANCE = 2         # |fark| ≤ 2: uygun kompanzasyon
WINTERS_SINIR = 5             # 2 < |fark| ≤ 5: sınırda, ek respiratuvar bileşen olabilir; > 5: ek respiratuvar bozukluk
# İki kademe Faruk'un klinik kararıdır; kaynaklar toleransı ±2 (Albert 1967, PMID 6016545;
# Sithole 2022, PMID 36060846) ile ±5 (Kellum 2000, PMID 11094491) arasında verir.

# --- Metabolik Alkaloz için Kompanzasyon ---
# Beklenen pCO2 = 0.7 × (HCO3 − 24) + 40 (±2)
# Ref: Sithole N ve ark. Pan Afr Med J 2022;42:130 (PMID 36060846):
# "PaCO2 = {0.7 x ([HCO3] - 24) + 40 ± 2}"

ALKALOSIS_PCO2_COEFFICIENT = 0.7
ALKALOSIS_HCO3_REFERENCE = 24.0
ALKALOSIS_PCO2_REFERENCE = 40.0
ALKALOSIS_TOLERANCE = 2       # |fark| ≤ 2: uygun kompanzasyon
ALKALOSIS_SINIR = 5           # 2 < |fark| ≤ 5: sınırda; > 5: ek respiratuvar bozukluk (Faruk'un kararı, 2026-12-27)
# Kaynaklar aynı eğimle (0.7) payı ±2 (Sithole 2022) ile ±5 (Yee 2022, DOI 10.34067/KID.0008102021) arasında
# verir. Feldman 2012 (PMID 22854166, 52 hasta) eğimi 1.2 bulmuştur; tek çalışma olduğundan formül değiştirilmedi.

# --- Respiratuvar Asidoz Kompanzasyonu ---
# Akut: HCO3 = 24 + 0.1 × (pCO2 - 40)  → Her 10↑ pCO2 = 1↑ HCO3
# Kronik: HCO3 = 24 + 0.4 × (pCO2 - 40) → Her 10↑ pCO2 = 4↑ HCO3
# Ref (kronik): Sithole N ve ark. Pan Afr Med J 2022;42:130 (PMID 36060846):
# kronik respiratuvar asidozda HCO3 her ~10 mmHg pCO2 artışında "4-5 mmol/L" artar.

RESP_ACIDOSIS_ACUTE_COEFFICIENT = 0.1
RESP_ACIDOSIS_CHRONIC_COEFFICIENT = 0.4

# --- Respiratuvar Alkaloz Kompanzasyonu ---
# Akut: HCO3 = 24 - 0.2 × (40 - pCO2)  → Her 10↓ pCO2 = 2↓ HCO3
# Kronik: HCO3 = 24 - 0.5 × (40 - pCO2) → Her 10↓ pCO2 = 5↓ HCO3

RESP_ALKALOSIS_ACUTE_COEFFICIENT = 0.2
RESP_ALKALOSIS_CHRONIC_COEFFICIENT = 0.5
COMPENSATION_TOLERANCE = 2

# =============================================================================
# 🧮 FORMÜL SABİTLERİ
# =============================================================================
# Referans: [STEWART-1983], [FIGGE-1992]

# --- Henderson-Hasselbalch Denklemi ---
# pH = pK + log([HCO3] / (0.0307 × pCO2))
HH_CONSTANT = 6.1          # pK değeri (karbondioksit/bikarbonat sistemi)
HH_SOLUBILITY = 0.0307     # CO2 çözünürlük katsayısı (mmol/L per mmHg, 37 °C)
                           # Ref: Rocktaeschel J ve ark. Crit Care 2003;7:R60 (PMID 12930557):
                           # "The carbon dioxide solubility coefficient was 0.0307."

# --- Standard base excess (SBE) hesaplama (Kellum 2005, PMID 16277739, Eqn 4) ---
# BE = 0.9287 × (HCO3 - 24.4 + 14.83 × (pH - 7.4))
# Eski yaklaşık formül: BE ≈ 1.1 × (HCO3 - 24) + 32 × (pH - 7.40) [deprecated]
BE_COEFFICIENT = 0.9287        # SBE ana katsayısı
BE_HCO3_NORMAL = 24.4          # Referans HCO3 değeri
BE_PH_COEFFICIENT = 14.83      # pH katkı katsayısı
BE_PH_NORMAL = 7.4             # Referans pH değeri

# Geriye uyumluluk için eski sabitler (kullanılmıyor)
BE_HCO3_COEFFICIENT = 1.1      # [DEPRECATED — kullanılmıyor] Eski Van Slyke katsayısı; yalnızca tarihsel referans

# --- Figge-Fencl Albümin/Fosfat Katsayıları ---
# Referans: [FIGGE-1992] (model); [FENCL-2000] (klinik uygulama)
# Ref (formül metni): Rehm M ve ark. Anaesthesist 2004;53:347 (PMID 15088097), özet:
# "[A(-)]=[Alb x (0.123 x pH - 0.631)] + [Pi x (0.309 x pH - 0.469)]"
# SIDeffective hesaplamasında kullanılır
# A⁻ (zayıf asit yükü) = (0.123 × pH - 0.631) × Albumin_g/L + (0.309 × pH - 0.469) × PO4_mmol/L
ALBUMIN_PH_COEFFICIENT = 0.123   # [FIGGE-1992]
ALBUMIN_CONSTANT = 0.631        # [FIGGE-1992]
PO4_PH_COEFFICIENT = 0.309      # [FIGGE-1992]
PO4_CONSTANT = 0.469            # [FIGGE-1992]

# === VALIDASYON MESAJLARI ===
VALIDATION_MESSAGES = {
    # Aralıklar uygulanan sınır sabitlerinden okunur; mesaj ile denetim ayrışmaz (K17)
    "ph_out_of_range": f"pH değeri fizyolojik sınırlar dışında ({PH_MIN:.2f}-{PH_MAX:.2f})",
    "pco2_out_of_range": f"pCO2 değeri kabul edilebilir sınırlar dışında ({PCO2_MIN:g}-{PCO2_MAX:g} mmHg)",
    "na_out_of_range": f"Na+ değeri kabul edilebilir sınırlar dışında ({NA_MIN:g}-{NA_MAX:g} mmol/L)",
    "cl_out_of_range": f"Cl- değeri kabul edilebilir sınırlar dışında ({CL_MIN:g}-{CL_MAX:g} mmol/L)",
    "k_out_of_range": f"K+ değeri kabul edilebilir sınırlar dışında ({K_MIN:g}-{K_MAX:g} mmol/L)",
    "ca_out_of_range": f"Ca2+ değeri kabul edilebilir sınırlar dışında ({CA_MIN:g}-{CA_MAX:g} mmol/L)",
    "mg_out_of_range": f"Mg2+ değeri kabul edilebilir sınırlar dışında ({MG_MIN:g}-{MG_MAX:g} mmol/L)",
    "lactate_out_of_range": f"Laktat değeri kabul edilebilir sınırlar dışında ({LACTATE_MIN:g}-{LACTATE_MAX:g} mmol/L)",
    "albumin_gl_out_of_range": f"Albümin (g/L) değeri kabul edilebilir sınırlar dışında ({ALBUMIN_MIN_GL:g}-{ALBUMIN_MAX_GL:g} g/L)",
    "po4_out_of_range": f"Fosfat değeri kabul edilebilir sınırlar dışında ({PO4_MIN:g}-{PO4_MAX:g} mmol/L)",
    "be_mismatch": "Girilen BE, hesaplanandan {fark:g} mEq/L farklı; değerleri kontrol edin.",
    "hco3_mismatch": "Girilen HCO₃, hesaplanandan {fark:g} mEq/L farklı; değerleri kontrol edin.",
    # Hesaplanan HCO3, elle girişte kabul edilen aralığın (HCO3_MIN–HCO3_MAX) dışında. Analiz engellenmez:
    # çok ağır DKA'da 5'in altı gerçek olabilir. Sınır için ayrı bir kaynak aranmadı (Faruk, 2026-12-26).
    "hco3_unusual": "Hesaplanan HCO₃ ({hco3:g} mEq/L) olağan dışı; pH ve pCO₂ değerlerini kontrol edin.",
    "bd_negative": "BD (baz açığı) işaretliyken değeri eksi işaretsiz girin (ör. BD 5); eksi değer iki kez çevrilip BE'yi pozitif yapar.",
}
# SIG eksik veri uyarıları core.assess_sig_reliability içinde, eksik parametreye ve kayma yönüne göre üretilir.

# =============================================================================
# 🚦 SEVERITY / CRITICAL MESSAGE MAPS (validation.py uyumu)
# =============================================================================

SEVERITY_LEVELS = {
    "critical": "⚠️ KRİTİK",
    "severe": "🔴",
    "normal": "",
}

# validation.py şu key formatını üretir:
#   f"{param}_critical_low/high"
#   f"{param}_severe_low/high"
CRITICAL_MESSAGES = {
    # pH
    "ph_critical_low": "⚠️ KRİTİK: pH çok düşük (hayati düzey).",
    "ph_critical_high": "⚠️ KRİTİK: pH çok yüksek (hayati düzey).",
    "ph_severe_low": "🔴 pH çok düşük (şiddetli asidemi patern).",
    "ph_severe_high": "🔴 pH çok yüksek (şiddetli alkalemi patern).",

    # pCO2
    "pco2_critical_low": "⚠️ KRİTİK: pCO₂ çok düşük (hayati düzey).",
    "pco2_critical_high": "⚠️ KRİTİK: pCO₂ çok yüksek (hayati düzey).",
    "pco2_severe_low": "🔴 pCO₂ çok düşük (şiddetli hipokapni patern).",
    "pco2_severe_high": "🔴 pCO₂ çok yüksek (şiddetli hiperkapni patern).",

    # Na
    "na_critical_low": "⚠️ KRİTİK: Na⁺ çok düşük (hayati düzey).",
    "na_critical_high": "⚠️ KRİTİK: Na⁺ çok yüksek (hayati düzey).",
    "na_severe_low": "🔴 Na⁺ çok düşük (ciddi hiponatremi patern).",
    "na_severe_high": "🔴 Na⁺ çok yüksek (ciddi hipernatremi patern).",

    # Cl
    "cl_critical_low": "⚠️ KRİTİK: Cl⁻ çok düşük (hayati düzey).",
    "cl_critical_high": "⚠️ KRİTİK: Cl⁻ çok yüksek (hayati düzey).",
    "cl_severe_low": "🔴 Cl⁻ çok düşük (ciddi hipokloremi patern).",
    "cl_severe_high": "🔴 Cl⁻ çok yüksek (ciddi hiperkloremi patern).",

    # Lactate
    "lactate_critical_high": "⚠️ KRİTİK: Laktat çok yüksek (hayati düzey).",
    "lactate_severe_high": "🔴 Laktat çok yüksek (şiddetli hipoperfüzyon/şok patern).",
}


# =============================================================================
# 🚦 VALİDASYON EŞİKLERİ - ÜÇ KATMANLI MODEL
# =============================================================================
# Referans: Klinik pratiğe dayalı, literatür destekli
#
# KATMAN 1: PHYSIOLOGIC_LIMITS (Hard Limits)
# - Bu sınırların dışındaki değerler FİZYOLOJİK OLARAK İMKANSIZ
# - Giriş reddedilir, analiz yapılmaz
# - Örn: pH 5.0 veya Na 300 → Ölçüm hatası kesin
#
# KATMAN 2: EXTREME_THRESHOLDS (Extreme but Valid)
# - Fizyolojik olarak MÜMKÜN ama NADİR ve KRİTİK
# - Uyarı verilir ama analiz devam eder
# - Klinik aciliyet vurgulanır
# - Örn: pH 6.9 → Şiddetli asidemi, acil müdahale gerekir
#
# KATMAN 3: REFERENCE_RANGES (Normal Ranges)
# - Sağlıklı bireylerdeki tipik değerler
# - Bilgilendirme amaçlı, kısıtlayıcı değil

PHYSIOLOGIC_LIMITS = {
    "ph": (PH_MIN, PH_MAX),           # 6.50-7.90
    "pco2": (PCO2_MIN, PCO2_MAX),     # 5-250 mmHg
    "na": (NA_MIN, NA_MAX),           # 80-220 mmol/L
    "cl": (CL_MIN, CL_MAX),           # 50-200 mmol/L
    "k": (K_MIN, K_MAX),              # 1.5-10 mmol/L
    "lactate": (LACTATE_MIN, LACTATE_MAX),  # 0-40 mmol/L
}

EXTREME_THRESHOLDS = {
    # pH: <7.0 şiddetli asidemi, >7.7 şiddetli alkalemi
    # [KELLUM-2007]: pH <7.1 veya >7.6 acil müdahale gerektirir
    "ph": {"low": 7.0, "high": 7.7},
    
    # pCO2: >80 şiddetli hiperkapni, <20 şiddetli hipokapni
    # >120 genellikle mekanik ventilasyon gerektirir
    "pco2": {"high": 120.0},
    
    # Na: <120 ciddi hiponatremi (serebral ödem riski)
    #     >160 ciddi hipernatremi (nörolojik hasar riski)
    "na": {"low": 120.0, "high": 170.0},
    
    # Cl: <70 şiddetli hipokloremi, >130 şiddetli hiperkloremi
    "cl": {"low": 70.0, "high": 130.0},
    
    # K: kendi uyarısı var (K_SEVERE_LOW / K_SEVERE_HIGH, validation.potasyum_uyarisi)

    # Laktat: >4 ciddi hipoperfüzyon, >10 şok/çoklu organ yetmezliği
    "lactate": {"high": 10.0},
}

REFERENCE_RANGES = {
    "ph": (PH_NORMAL_LOW, PH_NORMAL_HIGH),    # 7.35-7.45
    "pco2": (PCO2_NORMAL_LOW, PCO2_NORMAL_HIGH),  # 35-45 mmHg
    "na": (135.0, 145.0),           # Normal sodyum
    "cl": (98.0, 110.0),            # Normal klor (bazı kaynaklar 98-106)
    "k": (3.5, 5.0),                # Normal potasyum
    "lactate": (0.5, 2.0),          # Normal laktat
}

# =============================================================================
# 🩸 KAN ÖRNEĞİ TÜRÜ: ARTERİYEL / PERİFERİK VENÖZ
# =============================================================================
# Kararlar K1–K11, Faruk (2026-12-27). Yalnız periferik venöz kapsanır (K9); santral venöz ve
# kapiller kapsam dışıdır. AG 15, kalan AG 15/20, laktat 2/4/10, K, albümin, SID ve ±2 etki
# anlamlılığı eşiği iki türde aynıdır; değişen yalnız pH, pCO₂, HCO₃ ve BE'nin sınıflanmasıdır.

class SampleRange(NamedTuple):
    """Bir örnek türünde pH, pCO₂, HCO₃ ve BE'nin normal aralıkları (alt, üst; sınırlar dahil)."""
    ph: tuple[float, float]
    pco2: tuple[float, float]
    hco3: tuple[float, float]
    be: tuple[float, float]

SAMPLE_RANGES: dict[str, SampleRange] = {
    # Arteriyel aralıklar mevcut sabitlerden kurulur; sayı yeniden yazılmaz.
    "arterial": SampleRange(
        ph=(PH_NORMAL_LOW, PH_NORMAL_HIGH),
        pco2=(PCO2_NORMAL_LOW, PCO2_NORMAL_HIGH),
        hco3=(HCO3_NORMAL_LOW, HCO3_NORMAL_HIGH),
        be=(-CLINICAL_SIGNIFICANCE_THRESHOLD, CLINICAL_SIGNIFICANCE_THRESHOLD),
    ),
    # Venöz aralıklar: Ress 2021 (DOI 10.1515/cclm-2020-1224), 134 sağlıklı kişi, periferik venöz,
    # aç, turnike ≤ 1 dk, 15 dk içinde ölçüm, tek cihaz (ABL827). Kaynaktaki BE aralığı
    # −1.9…+4.5; alt sınır −2'ye yuvarlandı. Yazarlar her laboratuvarın aralığı kendi
    # hastalarında (örn. 20 kişi) sınamasını önerir.
    "venous": SampleRange(
        ph=(7.30, 7.43),
        pco2=(38.0, 58.0),
        hco3=(22.0, 30.0),
        be=(-2.0, 4.5),
    ),
}

# Venöz pCO₂ ≤ 45 mmHg: arteriyel hiperkapni olasılığı düşük (K2). 45, Byrne 2025 Cochrane
# derlemesinde (DOI 10.1002/14651858.CD010841.pub2) sınanan venöz eşiğin ta kendisidir: 6 çalışma,
# 805 kişi, duyarlılık %98.1 (%90.9–99.6), özgüllük %53.6; kesinlik düşük/çok düşük. Hasta başı
# cihaz kullanan bir çalışmada (Ibrahim 2011) duyarlılık %84. Kelly 2010 (DOI
# 10.1111/j.1742-6723.2010.01344.x): 45 sınırı laboratuvar cihazıyla %100, hasta başı cihazla %79
# duyarlı. Woods 2015 (DOI 10.1136/emermed-2014-204599.2): KOAH atağında normal venöz pCO₂
# hiperkapniyi dışlar. Dürüstçe: 45'in altında hiperkapni tümüyle dışlanmaz; hasta başı cihazlarda
# daha çok kaçar (bir çalışmada kaçırmamak için sınır 30'a inmiş). Bu yüzden metin "olası değil"
# değil "olasılığı düşük" der (K2).
VENOUS_PCO2_RULE_OUT = 45.0

# K11 (Faruk, 2026-12-27): BE < −2 ve venöz pCO₂ > beklenen arteriyel pCO₂ + 15 ise de yanıt
# yetersizliği kuşkusu çıkar; K3 uyarısı 45'in altına genişler. Karar Faruk, 2026-12-28. Medarov 2025
# (PMID 40876214): 76 yoğun bakım hastasında venöz-arteriyel pCO₂ farkı ortalama 5.8, standart sapma
# 4.6 mmHg; ortalama + 2 standart sapma = 15. DKA'da sınanmış bir eşik değildir. Kelly 2010'da (DOI
# 10.1111/j.1742-6723.2010.01344.x) uyum sınırları ±20 mmHg'ye varır; bu yüzden uyarının çıkmaması
# solunumun yeterli olduğunu göstermez.
VENOUS_PCO2_MARGIN = 15.0

# Venöz metinler (K10, Faruk 2026-12-27; şartnamedeki cümleler aynen). R4–R6, K3 ve K11 klinik
# mantıktır; doğrudan sınayan bir çalışma yoktur. K11'deki 15 mmHg payı Medarov 2025'teki ortalama +
# 2 standart sapmadan (5.8 + 2 × 4.6 = 15) alındı. Venözde "respiratuvar asidoz/alkaloz" tanı adı geçmez.
VENOUS_TEXTS: dict[str, str] = {
    # --- 3.3 Başlık ---
    # R4: pH < 7.30 ve BE ≥ −2
    "headline_acidemia": (
        "Asidemi metabolik olarak açıklanmıyor (venöz pCO₂ {pco2:g} mmHg); "
        "hiperkapni için arteriyel gaz alınmalı."),
    # R4 ve kalan AG ≥ 15
    "headline_acidemia_high_ag": (
        "Asidemi ve yüksek anyon açığı birlikte; hiperkapni de olabilir, arteriyel gaz alınmalı."),
    # R5: pH > 7.43, BE ≤ +4.5 ve pCO₂ < 38
    "headline_alkalemia": (
        "Alkalemi metabolik olarak açıklanmıyor (venöz pCO₂ {pco2:g} mmHg); "
        "hiperventilasyon olabilir, arteriyel gazla doğrulanmalı."),
    # R5 ve kalan AG ≥ 15
    "headline_alkalemia_high_ag": (
        "Alkalemi ve yüksek anyon açığı birlikte; hiperventilasyon ve metabolik asidoz birlikte olabilir."),
    # R6: pH ≤ 7.43, BE > +4.5 ve pCO₂ > 58
    "headline_ambiguous": (
        "Baz fazlası ve yüksek venöz pCO₂ ({pco2:g} mmHg) birlikte; "
        "kronik hiperkapni ya da metabolik alkaloz olabilir, arteriyel gaz alınmalı."),
    # pH > 7.43, BE normal, pCO₂ ≥ 38, başka bulgu yok
    "headline_mild_alkalemia": "Hafif alkalemi; venöz değerlerle nedeni ayrılamıyor.",

    # --- 3.4 Solunum satırı (respiratory_status) ---
    # BE < −2, venöz pCO₂ ≤ 45 ve yanıt yetersizliği kuşkusu yok (Faruk, 2026-12-28)
    # Altta venoz_solunum notu varsa yazılmaz, yerine resp_short gelir (Faruk, 2026-12-28)
    "resp_acidosis_low_pco2": (
        "Bu pCO₂ solunumun yeterli olduğunu göstermez; hasta yoruluyorsa arteriyel gaz alınmalı."),
    # Venöz pCO₂ ≤ 45, kuşku yok (K2: "olası değil" değil "olasılığı düşük")
    "resp_low_pco2": (
        "Venöz pCO₂ 45 mmHg ya da altında; arteriyel hiperkapni olasılığı düşük, klinik kuşku varsa "
        "arteriyel gaz alınmalı. Kompanzasyon yorumlanmaz."),
    # 45 < venöz pCO₂ ≤ 58
    "resp_mid_pco2": "Venöz pCO₂ ile hiperkapni dışlanamaz; kompanzasyon yorumlanmaz.",
    # venöz pCO₂ > 58
    "resp_high_pco2": (
        "Venöz pCO₂ yüksek; hiperkapni için arteriyel gaz alınmalı. Kompanzasyon yorumlanmaz."),
    # Başlık arteriyel gaz istiyorsa (R4/R5/R6) ya da pCO₂ ≤ 45 iken yanıt yetersizliği kuşkusu
    # varsa: uyarıyı not söyler, solunum satırı yalnız kompanzasyon cümlesini söyler
    # resp_acidosis_low_pco2 yazılacakken altta venoz_solunum notu varsa da bu yazılır (Faruk, 2026-12-28)
    "resp_short": "Kompanzasyon yorumlanmaz.",

    # --- 3.4 Venöz solunum notu (en çok bir; category="venoz_solunum") ---
    # R4
    "note_acidemia": "Hiperkapni olabilir; arteriyel gazla doğrulanmalı.",
    # R5
    "note_alkalemia": "Hiperventilasyon olabilir; arteriyel gazla doğrulanmalı.",
    # Yanıt yetersizliği kuşkusu (K3 + K11)
    "note_insufficient": "Venöz pCO₂ bu asidoz için yüksek olabilir ({pco2:g} mmHg).",
    "note_insufficient_line": (
        "Kaçırılmaması gereken: solunum kası yorgunluğu ya da hipoventilasyon; arteriyel gaz alınmalı."),
    # pH normal, BE < −2, pCO₂ < 38
    "note_chronic_hyperventilation": "Baz açığı kronik hiperventilasyonun kompanzasyonu da olabilir.",
    # pH normal ve BE > +4.5, ya da R6
    "note_chronic_hypercapnia": "Baz fazlası kronik hiperkapninin kompanzasyonu da olabilir.",
    "note_arterial_gas_needed": "Ayrım için arteriyel gaz gerekir.",
    # Laktat notu çıkıyorsa (laktat > 2) sonuna eklenir. van Tienhoven 2019
    # (DOI 10.1016/j.ajem.2019.01.034): venöz laktat ≤ 2 arteriyel laktat yüksekliğini dışlar (duyarlılık
    # %97–100); > 2 ise klinik duruma göre arteriyelle doğrulanmalı.
    "note_lactate": (
        "Venöz laktat arteriyelden yüksek çıkabilir; klinik duruma göre arteriyel örnekle doğrulanmalı."),
}

# === YUMUŞAK MESAJLAR (Yargılamayan dil) ===
SOFT_MESSAGES = {
    "missing_albumin": "Albümin girilmedi; düşükse anyon açığı olduğundan küçük görünür.",
    "missing_lactate": "Laktat girilmedi; laktat etkisi değerlendirilemedi.",
    # Tek cümle: her eksik iyon için ayrı uyarı aynı şeyi yineliyordu (Faruk, 2026-12-26)
    "sid_approximate": "Tam ve etkin SID, {eksikler} olmadan yaklaşık hesaplandı.",
    "sig_not_calculated": "Yeterli veri olmadığı için SIG hesaplanamadı.",
}

# === FLAGS ===
FLAGS = {
    "VALIDATION_FAILED": "Validasyon başarısız",
    "INCOMPLETE_DATA": "Bazı parametreler eksik",
    "BE_MISMATCH": "BE tutarsızlığı",
    "HCO3_MISMATCH": "HCO3 tutarsızlığı",
    "HCO3_OUT_OF_RANGE": "Hesaplanan HCO3 olağan dışı",
    "SIG_APPROXIMATE": "SIG yaklaşık",
    "SIG_MAY_BE_HIGH": "Eksik laktat/albümin/fosfat nedeniyle SIG olduğundan yüksek çıkabilir",
    "SIG_MAY_BE_LOW": "Eksik K/Ca/Mg nedeniyle SIG olduğundan düşük çıkabilir",
    "SIG_UNRELIABLE": "Albümin girilmediği için SIG güvenilir değil",
    "SID_FULL_APPROXIMATE": "SID_full yaklaşık",
    "SID_EFFECTIVE_APPROXIMATE": "SID_effective yaklaşık",
    "BE_CALCULATED": "BE otomatik hesaplandı",
    "HCO3_CALCULATED": "HCO3 hesaplandı",
}

# ============================================================
# 🧠 YORUM NOTLARI (CDS)
# Sekiz not; metinleri ve kademeleri Faruk tek tek onayladı (2026-12-26).
# Kademe sınırları tanı eşiği değildir: notun ayrıntısını ve tonunu değiştirir.
# ============================================================

# "Kalan" = albümine göre düzeltilmiş anyon açığı − laktat (mmol/L). Laktat düşülmüş anyon açığı için
# yayımlanmış kademe bulunamadı; dayanak dolaylı: Gabow 1980 (PMID 6774247), Figge 2018 (PMID 29080515).
CDS_UNMEASURED_MODERATE = AG_HIGH_THRESHOLD
CDS_UNMEASURED_MARKED = 20.0

# Laktat (mmol/L): > 2 LACTATE_THRESHOLD. Sınırlar mortaliteye dayanır, neden ayırt etmez:
# Puskarich 2014 (PMID 24559577), Jung 2019 (PMID 31418093), Haas 2016 (PMID 26556617).
CDS_LACTATE_MARKED = 4.0
CDS_LACTATE_VERY_HIGH = 10.0

# Na−Cl etkisi (mEq/L) ve K (mmol/L): yayımlanmış kademe yok, Faruk'un kararı
CDS_CHLORIDE_MARKED = 5.0
CDS_K_LOW = 3.5
CDS_K_HIGH = 5.5
# Başlığın altındaki potasyum uyarısı (Faruk'un onayı, 2026-12-27): K < 2.5 ya da K ≥ 6.5.
# < 2.5: Tuttle 2022 (DOI 10.1016/j.jemermed.2022.06.007). ≥ 6.5 yaygın sınırdır; bu iş için kaynağı doğrulanmadı.
K_SEVERE_LOW = 2.5
K_SEVERE_HIGH = 6.5
K_SEVERE_MESSAGES = {
    "low": "K {k:g} mmol/L: ciddi hipokalemi. EKG ve Mg görülmeli.",
    "high": "K {k:g} mmol/L: ciddi hiperkalemi. EKG görülmeli; hemoliz olasılığı dışlanmalı.",
}
# (Düzeltilmiş) anyon açığı bunun altındaysa düşük sayılır: Jurado 1998 (DOI 10.1097/00007611-199807000-00004).
# 0'ın altında başlık yorumu durur (Faruk'un onayı, 2026-12-27).
CDS_AG_LOW = 3.0

# Sınırda başlık (Faruk'un onayı, 2026-12-28): bu dar bantta tam tanı yerine "sınırda" denir.
# Değerler klinik karardır; literatürde doğrudan bir eşik yoktur (ölçüm oynaklığı: PMID 12717128).
SINIRDA_BE = 3.0                 # 2 ≤ |BE| ≤ 3 (venözde yalnız −3 ≤ BE < −2)
SINIRDA_PCO2 = (33.0, 47.0)      # arteriyel 33 ≤ pCO₂ < 35 ya da 45 < pCO₂ ≤ 47
SINIRDA_PH_PAYI = 0.02           # pH normal aralığın en çok bu kadar dışında
DAR_SID = 31.0                   # Na − Cl bu değer ya da altıysa "Normal" denmez
CDS_NA_LOW = 135.0

# Do 2022 (PMID 35525634): pH ≥ 7.55 artmış mortaliteyle ilişkili
CDS_SEVERE_ALKALEMIA_PH = 7.55

# Tekrar kullanılan cümleler
_KETOASIDOZ_BOBREK = "ketoasidoz (diyabet, alkol, açlık), böbrek yetmezliği"
_LAKTIK_NEDENLER = "laktik asidoz (şok/hipoperfüzyon, sepsis, nöbet, organ iskemisi)"

CDS_NOTES = {
    # 1. Ölçülmemiş anyon
    "anion_low": "Laktat dışında belirgin ölçülmemiş anyon yok.",
    "anion_low_no_lactate": "Belirgin ölçülmemiş anyon yok.",
    "anion_low_caveat": "Bu anyon açığı toksik alkolü dışlamaz.",
    "anion_moderate": "Ölçülmemiş anyon orta düzeyde artmış.",
    "anion_moderate_with_lactate": "Laktat dışında ölçülmemiş anyon da orta düzeyde artmış.",
    "anion_marked": "Ölçülmemiş anyon belirgin artmış.",
    "anion_marked_with_lactate": "Laktat tek başına açıklamıyor: ölçülmemiş anyon da belirgin artmış.",
    "anion_causes": f"Olası nedenler: {_KETOASIDOZ_BOBREK}.",
    "anion_causes_marked_with_lactate": "Olası nedenler: böbrek yetmezliği, ketoasidoz (diyabet, alkol, açlık).",  # yalnız laktat > 4 iken
    "anion_causes_no_lactate": f"Olası nedenler: {_LAKTIK_NEDENLER}, {_KETOASIDOZ_BOBREK}.",
    "anion_toxins": "Bunlarla açıklanamıyorsa: metanol, etilen glikol, salisilat.",
    "anion_sepsis": "Sepsiste nedeni belirlenemeyen bir miktar artış da görülebilir.",
    "anion_tests": "Ayırt ettirir: {laktat}kan ketonu, kreatinin.",
    "anion_tests_marked": (
        "Ayırt ettirir: {laktat}kan ketonu, kreatinin; açıklanamıyorsa osmol açığı ve salisilat düzeyi."),
    "anion_tests_marked_with_lactate": (
        "Ayırt ettirir: kreatinin, kan ketonu; açıklanamıyorsa osmol açığı ve salisilat düzeyi."),
    "anion_euglycemic": (  # Long 2021 (PMID 33626481)
        "Glukozun < 250 mg/dL olması ketoasidozu dışlamaz: SGLT2 inhibitörü, açlık, gebelik, alkol, "
        "karaciğer hastalığı. Kan ketonuna bakılmalı."),
    "anion_moderate_caveat": "Bu anyon açığı toksik alkolü ve salisilatı dışlamaz.",
    "anion_marked_caveat": "Normal osmol açığı toksik alkolü dışlamaz.",

    # 2. Laktat
    "lactate_mild": [
        "Olası nedenler: sepsis, erken hipoperfüzyon, nöbet, karaciğer yetmezliği, beta-agonist.",
        "Enfeksiyon şüphesinde tansiyon normal olsa da önemsiz sayılmamalı; tekrarlanmalı.",
    ],
    "lactate_marked": [
        "Olası nedenler: şok/hipoperfüzyon, sepsis, nöbet.",
        "Kaçırılmaması gereken: organ iskemisi, metformin, CO ve siyanür zehirlenmesi.",
        "Laktat tekrarı seyri gösterir.",
    ],
    "lactate_very_high": [
        "Ağır hipoperfüzyonu öncelikle düşündürür.",
        "Olası nedenler: septik ya da kardiyojenik şok, arrest sonrası dönem.",
        "Kaçırılmaması gereken: mezenter iskemisi, metformin, siyanür zehirlenmesi.",
        # Brindley 2007 (PMID 17420492): glikolat Radiometer 700'de laktatı yalancı yükseltir, denenen öteki dört
        # cihazda çok az. O hastada kalan anyon açığı küçük görünür. > 10 sınırı kaynaktan değil, bu kademeden gelir.
        "Kaçırılmaması gereken: etilen glikol zehirlenmesi bazı kan gazı cihazlarında laktatı yalancı yüksek "
        "gösterebilir. Şüphe varsa laktat merkez laboratuvarda tekrarlanmalı, osmol açığına bakılmalı.",
        "Laktat tekrarı seyri gösterir.",
    ],

    # 3. Hiperkloremi (Berend 2017, doi 10.1159/000479279)
    "chloride_mild": "Klor, sodyuma göre fazla; asidoza hafif katkısı var.",
    "chloride_causes": (
        "Olası nedenler: salin yükü, diyare, renal tübüler asidoz, böbrek yetmezliğinin erken dönemi."),
    "chloride_with_anion": "Salin yükü ya da eşlik eden bikarbonat kaybı (diyare) düşünülmeli.",
    "chloride_tests": "Ayırt ettirir: verilen sıvı öyküsü, K, kreatinin.",
    "chloride_dka_recovery": (
        "Ketoasidoz tedavisi sırasında görülüyorsa, süren asidoz ketondan değil klordan kaynaklanıyor "
        "olabilir; keton ve anyon açığıyla izlenmeli."),
    "chloride_k_high": "K yüksek: Tip 4 renal tübüler asidoz ve böbrek yetmezliği öne çıkar.",
    "chloride_k_low": "K düşük: diyare ve distal/proksimal renal tübüler asidoz öne çıkar.",
    "chloride_na_low": "Klor mutlak olarak yüksek olmayabilir; sodyuma göre göreceli fazla.",

    # 4. Metabolik alkaloz (Do 2022, PMID 35525634)
    "alkalosis_chloride": [
        "Olası nedenler: kusma/nazogastrik drenaj (mide çıkış obstrüksiyonu, gastroparezi), diüretik, "
        "hiperkapni sonrası dönem (KOAH'ta hızlı ventilasyon).",
        "Hipertansiyon varsa mineralokortikoid fazlalığı düşünülmeli.",
        "Ayırt ettirir: volüm durumu ve idrar klorürü (< 20 mmol/L: kusma; > 20: etkisi süren diüretik ya da "
        "mineralokortikoid fazlalığı).",
    ],
    "alkalosis_albumin": "Kusma ya da diüretik öyküsü yoksa ek neden aramak gerekmeyebilir.",
    "alkalosis_severe": "Ağır alkalemi; bu düzey artmış mortaliteyle ilişkili.",
    "alkalosis_k_low": (
        "Hipokalemi alkalozu sürdürür; kusmada da görülür, tek başına mineralokortikoid fazlalığını göstermez. "
        "Mg'ye de bakılmalı."),
    "alkalosis_anion": (
        "Ölçülmemiş anyon da artmış; pH ve HCO₃ normale yakın olsa da eşlik eden asidoz var."),
    "device_gap": (  # Jaramillo 2020 (PMID 31753757)
        "Kusan diyabetlide kan gazı cihazının anyon açığı düşük çıkabilir; merkez laboratuvar elektrolitleri "
        "ve ketonla doğrulanmalı."),

    # 5. Solunumsal asidoz (Chung 2023, PMID 36210347; oksijen: PMID 20959284, randomize)
    "resp_acidosis_acute": [
        "Olası nedenler: opioid/sedatif, KOAH ya da astım atağı, pnömoni, kalp yetmezliği.",
        "Kaçırılmaması gereken: üst hava yolu tıkanıklığı, nöromusküler hastalık (Guillain-Barré, miyasteni), "
        "santral neden.",
        "Ayırt ettirir: bilinç durumu, solunum sayısı, pupiller, akciğer grafisi.",
    ],
    "resp_acidosis_chronic": [
        "Olası nedenler: KOAH, obezite-hipoventilasyon/uyku solunum bozukluğu, nöromusküler hastalık.",
        "Ayırt ettirir: önceki kan gazları.",
    ],
    "resp_acidosis_acidemia": (
        "Akut kötüleşme olabilir: enfeksiyon, kalp yetmezliği, sedatif, yüksek akım oksijen. "
        "KOAH'ta oksijen titre edilmeli."),
    "resp_acidosis_normal_pco2": "Normal görünen pCO₂ yanıltıcı olabilir.",
    "resp_acidosis_added": "Düşün: solunum kası yorgunluğu, sedasyon, akciğer hastalığı.",
    "resp_acidosis_on_alkalosis": "Eşlik eden hipoventilasyon olabilir (KOAH, sedatif).",

    # 6. Solunumsal alkaloz (Foster 2001, PMID 11262557; Sidlak 2025, PMID 41049912)
    "resp_alkalosis": [
        "Olası nedenler: hipoksemi (pnömoni, astım, akciğer ödemi), ağrı/ateş, sepsis, karaciğer yetmezliği, "
        "gebelik, anksiyete.",
        "Kaçırılmaması gereken: pulmoner emboli, sepsis, salisilat zehirlenmesi, santral sinir sistemi olayı.",
        "Ayırt ettirir: SpO₂/PaO₂, ateş, laktat, akciğer grafisi.",
        "Anksiyete bir dışlama tanısıdır.",
    ],
    "resp_alkalosis_anion": (
        "Eşlik eden yüksek anyon açıklı asidoz {kesinlik}; salisilat zehirlenmesi ve sepsis düşünülmeli. "
        "Normale yakın pH yanıltıcıdır. Ayırt ettirir: salisilat düzeyi, laktat, kan ketonu."),
    "resp_alkalosis_lactate": (
        "Hiperventilasyon laktatı hafif yükseltebilir; önce sepsis ve hipoperfüzyon dışlanmalı."),
    "resp_alkalosis_severe": (
        "Ağır alkalemi; iyonize kalsiyum ve potasyum düşebilir, aritmi riski artar."),
    "resp_alkalosis_ventilator": (
        "Mekanik ventilasyondaysa ventilatör ayarı (aşırı ventilasyon) gözden geçirilmeli."),
    "resp_alkalosis_added": "Eşlik eden hiperventilasyon nedeni (salisilat, sepsis) düşünülmeli.",

    # 7. Karma: yüksek anyon açığı + metabolik alkaloz (Cao 2023, PMID 36849308)
    "mixed": [
        "pH ve HCO₃ normal ya da yüksek olsa da ketoasidoz ağır olabilir.",
        "Düşün: kusma ya da diüretikle birlikte ketoasidoz, böbrek yetmezliği.",
    ],

    # 8. Gizli asidoz ve düşük albümin (Fencl 2000, PMID 11112147; Figge 1998, PMID 9824071)
    "hidden": "pH, BE ve HCO₃ normal, ama gizli asidoz olabilir.",
    "hidden_albumin": "Düşük albümin asidozu maskeliyor olabilir.",
    "albumin_low": "Düzeltilmiş değere bakılmalı.",

    # 9. Düşük ya da negatif anyon açığı (salisilat: Wiederkehr 2021, doi 10.1016/j.amjmed.2021.03.017;
    # bromür: Friedman 2022, doi 10.1016/j.ajem.2022.08.005)
    "ag_low_check": "Na, Cl ve albümin doğrulanmalı.",
    "ag_low_causes": (
        "Ölçüm doğruysa düşün: salisilat (kloru yalancı yüksek okutabilir), bromür, paraproteinemi (miyelom), "
        "lityum."),
}

# === KLASİK YAKLAŞIM KARŞILAŞTIRMA MESAJLARI ===
CLASSIC_COMPARISON = {
    "hco3_normal_sid_low": "HCO3- normal görünmesine rağmen SID düşük → klasik analizde metabolik asidoz gözden kaçabilirdi.",
    "normal_be_low_sid": "BE/HCO3 normal görünse de SID düşük → klasik yaklaşımda güçlü iyon asidozu gözden kaçabilir.",
    "albumin_masking": "Düşük albümin eşlik eden asidozu maskelemiş olabilir → albümine göre düzeltilmiş AG ile birlikte değerlendirilebilir.",
    "sid_primary": "SID değişikliği primer mekanizma olarak öne çıkıyor → klasik yaklaşımda bu ayrım belirgin olmayabilir.",
    "ag_vs_sig": "Anyon gap normal ama SIG yüksek olabilir → ölçülmemiş anyonlar AG'de görünmeyebilir.",
    "mixed_hidden": "Karşıt etkiler birbirini kısmen dengeliyor olabilir → klasik tek parametre değerlendirmesi yetersiz kalabilir.",
}

# ============================================================
# 📚 HAZIR VAKALAR (Case-Based Learning)
# ============================================================

SAMPLE_CASES = {
    "sepsis_hipoalb": {
        "name": "Sepsis + Hipoalbüminemi",
        "description": "65 yaş, pnömoni kaynaklı sepsis, uzun süreli yoğun bakım",
        "values": {
            "ph": 7.38, "pco2": 32.0, "na": 138.0, "cl": 108.0,
            "k": 4.2, "lactate": 3.5, "albumin_gl": 22.0, "be": -5.6
        },
        "teaching_point": "pH normal, BE yalnız hafif düşük. Na−Cl ve laktat kaynaklı asidoz yönlü etkiler, hipoalbümineminin alkaloz yönlü etkisiyle kısmen dengelenmiş olabilir; asidozun büyüklüğü BE'de olduğundan küçük görünür. Albümine göre düzeltilmiş AG, düzeltilmemiş AG'den belirgin yüksek. pCO2 beklenenden biraz düşük: ek respiratuvar alkaloz bileşeni olabilir."
    },
    "dka": {
        "name": "Diyabetik Ketoasidoz (DKA)",
        "description": "28 yaş, Tip 1 DM, bulantı-kusma, dehidratasyon",
        "values": {
            "ph": 7.18, "pco2": 22.0, "na": 132.0, "cl": 98.0,
            "k": 5.8, "lactate": 2.2, "albumin_gl": 42.0, "be": -18.2
        },
        "teaching_point": "Yüksek anyon gap'li metabolik asidoz. Baz açığının büyük kısmı açıklanamayan kalanda; ölçülmemiş anyon (keton anyonları) birikimi ile uyumlu. Uygun respiratuvar kompanzasyon."
    },
    "nacl_infusion": {
        "name": "NaCl İnfüzyonu Sonrası",
        "description": "45 yaş, cerrahi sonrası 4L %0.9 NaCl verilmiş",
        "values": {
            "ph": 7.28, "pco2": 34.0, "na": 142.0, "cl": 116.0,
            "k": 3.8, "lactate": 1.2, "albumin_gl": 38.0, "be": -9.6
        },
        "teaching_point": "Hiperkloremik metabolik asidoz ile uyumlu. SID düşük (Cl yüksek). Normal anyon gap. Dilüsyonel asidoz örneği."
    },
    "copd_acute": {
        "name": "KOAH Akut Alevlenme",
        "description": "72 yaş, KOAH, akut solunum sıkıntısı",
        "values": {
            "ph": 7.21, "pco2": 68.0, "na": 140.0, "cl": 102.0,
            "k": 4.5, "lactate": 1.0, "albumin_gl": 36.0, "be": -0.3
        },
        "teaching_point": "Akut respiratuvar asidoz ile uyumlu. HCO3 yalnız akut kompanzasyonun beklediği kadar yükselmiş; kronik kompanzasyon (belirgin HCO3 artışı) yok."
    },
    "vomiting": {
        "name": "Uzamış Kusma",
        "description": "35 yaş, 3 gündür kusma, dehidratasyon",
        "values": {
            "ph": 7.52, "pco2": 48.0, "na": 138.0, "cl": 88.0,
            "k": 2.8, "lactate": 1.5, "albumin_gl": 44.0, "be": 15.0
        },
        "teaching_point": "Hipokloremik metabolik alkaloz ile uyumlu. SID yüksek (Cl düşük). Uygun respiratuvar kompanzasyon."
    },
    "renal_failure": {
        "name": "Kronik Böbrek Yetmezliği",
        "description": "68 yaş, GFR 15, diyaliz öncesi",
        "values": {
            "ph": 7.30, "pco2": 30.0, "na": 136.0, "cl": 106.0,
            "k": 5.6, "lactate": 1.8, "albumin_gl": 32.0, "be": -10.5
        },
        "teaching_point": "Karma metabolik asidoz ile uyumlu: SID düşük ve albümine göre düzeltilmiş AG yüksek; ölçülmemiş anyonlar (sülfat, fosfat vb.) olabilir. Fosfat girilmediği için etkisi kalan etki içinde görünür. Hipoalbüminemi asidozu kısmen maskeliyor olabilir."
    },
    "normal": {
        "name": "Normal Kan Gazı",
        "description": "Sağlıklı erişkin, rutin kontrol",
        "values": {
            "ph": 7.40, "pco2": 40.0, "na": 140.0, "cl": 102.0,
            "k": 4.0, "lactate": 0.8, "albumin_gl": 42.0, "be": 0.1
        },
        "teaching_point": "Normal değerler. SID ~38, tüm bileşenler dengede."
    },
    "lactic_acidosis": {
        "name": "Laktik Asidoz (Şok)",
        "description": "55 yaş, septik şok, hipotansiyon",
        "values": {
            "ph": 7.22, "pco2": 24.0, "na": 140.0, "cl": 100.0,
            "k": 4.8, "lactate": 8.5, "albumin_gl": 28.0, "be": -16.1
        },
        "teaching_point": "Laktat belirgin yüksek, ancak baz açığının tamamını açıklamıyor. Yüksek düzeltilmiş AG ve açıklanamayan kalan, laktat dışı ölçülmemiş anyonlarla da uyumlu olabilir. Hipoalbüminemi asidozu kısmen maskeliyor olabilir; asidoz göründüğünden şiddetli olabilir."
    },
}

# === UI METİNLERİ ===
UI_TEXTS = {
    "app_title": "Stewart Asit-Baz Analizi",
    "app_subtitle": "Fizikokimyasal yaklaşımla kan gazı değerlendirmesi",
    "landing_description": """
Bu araç, kompleks asit-baz bozukluklarını **Stewart-Fencl sentezi** ile analiz etmek için 
geliştirilmiş, fizyolojiye dayalı bir eğitim ve yorum aracıdır; tanı koymaz, klinik karar vermez.

**Klasik yaklaşımdan farkı:**
- Sadece pH ve HCO3'e bakmak yerine, asit-baz dengesini etkileyen **tüm güçlü iyonları** değerlendirir
- **Maskelenmiş bozuklukları** (örn. hipoalbüminemi + asidoz) ortaya çıkarır  
- Her bileşenin **ayrı ayrı katkısını** gösterir
""",
    "disclaimer": "⚕️ Fizyolojiye dayalı eğitim ve yorum aracıdır; tanı koymaz, klinik karar vermez. Tüm klinik kararlar uzman hekim değerlendirmesi gerektirir. Bu aracın klinik doğrulaması henüz yapılmamıştır.",
    "disclaimer_short": "Eğitim amaçlıdır. Klinik karar için uzman değerlendirmesi gerekir.",
    # Örnek türü arayüzde seçilir (K7); arteriyel seçiliyken bu not görünür. Venöz-arteriyel pCO₂
    # farkı ±20 mmHg'ye varır (Kelly 2010, DOI 10.1111/j.1742-6723.2010.01344.x). İki arayüz de bu
    # metni kullanır. Metin K10'da onaylandı (Faruk, 2026-12-27).
    "arterial_notice": "Yorumlar arteriyel kan içindir. Örnek venözse “Venöz” seçilmeli; venöz pCO₂ ile kompanzasyon yorumlanamaz.",
    # Yalnız periferik venöz için (K9). Şok ve karma bozuklukta veri sınırlıdır (Kelly 2010);
    # Prasad 2023 (DOI 10.1186/s12245-023-00486-0) hipotansif 250 hastada iyi uyum bildirir, ama
    # pCO₂ uyum sınırı yine ±10 mmHg'dir.
    "venous_notice": "Periferik venöz kan için geçerlidir; santral venöz örnekte kullanılmamalı. Şokta ve karma bozuklukta venöz değerler yanıltabilir.",
    # CSV sütunu kuralı (K8, Faruk 2026-12-27).
    "batch_sample_type_notice": "Venöz örnekler için dosyaya sample_type sütunu ekleyin (arterial ya da venous). Sütun yoksa bütün satırlar arteriyel sayılır.",
    # Aynı hastalarda Na-Cl ve AG kan gazı cihazında ~3 mEq/L düşük bulunmuştur (Morimatsu 2003, PMID 12717128);
    # başka bir cihazda fark küçüktür (Allardet-Servent 2017, PMID 28072822), bu yüzden sabit düzeltme yapılmaz.
    "electrolyte_source_notice": "Na ve Cl'yi aynı cihazdan girin. Kan gazı cihazında Na−Cl farkı ve anyon açığı merkez laboratuvardan farklı çıkabilir.",
}

# Referanslar PubMed'de tek tek sorgulanarak doğrulandı (2026-11-07); künyeler PubMed kaydından alındı.
# Doğrulanamayan üç eski girdi listeden çıkarıldı (PubMed'de yazar/başlık/yıl eşleşmesi bulunamadı):
#   "Maria TH, et al. Traditional vs Stewart approach comparison. 2017"
#   "Tsuboi N, et al. Clinical application modeling. 2020"
#   "Kimura S, et al. Albumin masking effect. 2018"
# Gerçek künyeleri sağlanırsa PMID/DOI ile doğrulanarak geri eklenebilir.
# CDS_NOTES "refs" alanlarından da çıkarıldılar (2026-11-12, K15).
# Formül/sabit kaynakları 2026-11-12'de eklendi (PubMed kaydından; K15).
REFERENCES = {
    "albert_1967": "Albert MS, Dell RB, Winters RW. Quantitative displacement of acid-base equilibrium in metabolic acidosis. Ann Intern Med. 1967;66(2):312-22. PMID 6016545. doi:10.7326/0003-4819-66-2-312",
    "stewart_1983": "Stewart PA. Modern quantitative acid-base chemistry. Can J Physiol Pharmacol. 1983;61(12):1444-61. PMID 6423247. doi:10.1139/y83-207",
    "figge_1991": "Figge J, Rossing TH, Fencl V. The role of serum proteins in acid-base equilibria. J Lab Clin Med. 1991;117(6):453-67. PMID 2045713",
    "figge_1992": "Figge J, Mydosh T, Fencl V. Serum proteins and acid-base equilibria: a follow-up. J Lab Clin Med. 1992;120(5):713-9. PMID 1431499",
    "fencl_1993": "Fencl V, Leith DE. Stewart's quantitative acid-base chemistry: applications in biology and medicine. Respir Physiol. 1993;91(1):1-16. PMID 8441866. doi:10.1016/0034-5687(93)90085-O",
    "figge_1998": "Figge J, Jabor A, Kazda A, Fencl V. Anion gap and hypoalbuminemia. Crit Care Med. 1998;26(11):1807-10. PMID 9824071. doi:10.1097/00003246-199811000-00019",
    "fencl_2000": "Fencl V, Jabor A, Kazda A, Figge J. Diagnosis of metabolic acid-base disturbances in critically ill patients. Am J Respir Crit Care Med. 2000;162(6):2246-51. PMID 11112147. doi:10.1164/ajrccm.162.6.9904099",
    "kellum_2000": "Kellum JA. Determinants of blood pH in health and disease. Crit Care. 2000;4(1):6-14. PMID 11094491. doi:10.1186/cc644",
    "rocktaeschel_2003": "Rocktaeschel J, Morimatsu H, Uchino S, Goldsmith D, Poustie S, Story D, Gutteridge G, Bellomo R. Acid-base status of critically ill patients with acute renal failure: analysis based on Stewart-Figge methodology. Crit Care. 2003;7(4):R60. PMID 12930557. doi:10.1186/cc2333",
    "rehm_2004": "Rehm M, Conzen PF, Peter K, Finsterer U. The Stewart model: \"modern\" approach to the interpretation of the acid-base metabolism [German]. Anaesthesist. 2004;53(4):347-57. PMID 15088097. doi:10.1007/s00101-004-0660-x",
    "story_2004": "Story DA, Morimatsu H, Bellomo R. Strong ions, weak acids and base excess: a simplified Fencl-Stewart approach to clinical acid-base disorders. Br J Anaesth. 2004;92(1):54-60. PMID 14665553. doi:10.1093/bja/aeh018",
    "kellum_2005": "Kellum JA. Clinical review: reunification of acid-base physiology. Crit Care. 2005;9(5):500-7. PMID 16277739. doi:10.1186/cc3789",
    "quintard_2007": "Quintard H, Hubert S, Ichai C. What is the contribution of Stewart's concept in acid-base disorders analysis? [French]. Ann Fr Anesth Reanim. 2007;26(5):423-33. PMID 17462852. doi:10.1016/j.annfar.2007.02.012",
    "kellum_2007": "Kellum JA. Disorders of acid-base balance. Crit Care Med. 2007;35(11):2630-6. PMID 17893626. doi:10.1097/01.CCM.0000286399.21008.64",
    "morgan_2009": "Morgan TJ. The Stewart approach: one clinician's perspective. Clin Biochem Rev. 2009;30(2):41-54. PMID 19565024",
    "berend_2014": "Berend K, de Vries AP, Gans RO. Physiological approach to assessment of acid-base disturbances. N Engl J Med. 2014;371(15):1434-45. PMID 25295502. doi:10.1056/NEJMra1003327",
    "masevicius_2015": "Masevicius FD, Dubin A. Has Stewart approach improved our ability to diagnose acid-base disorders in critically ill patients? World J Crit Care Med. 2015;4(1):62-70. PMID 25685724. doi:10.5492/wjccm.v4.i1.62",
    "szrama_2016": "Szrama J, Smuszkiewicz P. An acid-base disorders analysis with the use of the Stewart approach in patients with sepsis treated in an intensive care unit. Anaesthesiol Intensive Ther. 2016;48(3):180-4. PMID 27000203. doi:10.5603/AIT.a2016.0020",
    "story_2016": "Story DA. Stewart acid-base: a simplified bedside approach. Anesth Analg. 2016;123(2):511-5. PMID 27140683. doi:10.1213/ANE.0000000000001261",
    "kilic_2020": "Kilic O, Gultekin Y, Yazici S. The impact of intravenous fluid therapy on acid-base status of critically ill adults: a Stewart approach-based perspective. Int J Nephrol Renovasc Dis. 2020;13:219-30. PMID 33061531. doi:10.2147/IJNRD.S266864",
    "sithole_2022": "Sithole N, Lalla U, Davids MR, Chothia MY. The frequency of acid-base disorders on admission to the intensive care and its association with in-hospital outcome, Cape Town, South Africa: a retrospective cohort study. Pan Afr Med J. 2022;42:130. PMID 36060846. doi:10.11604/pamj.2022.42.130.32570",
    "franconieri_2025": "Franconieri F, Fayolle S, Raviol P. Non-diabetic ketoacidosis in a patient with amyotrophic lateral sclerosis: the role of Stewart's approach in analyzing acid-base disorders. Cureus. 2025;17(4):e82585. PMID 40390742. doi:10.7759/cureus.82585",
}

# ============================================================
# 📚 PARAMETRE TANIMLARI (Tooltip / Help için)
# ============================================================

PARAM_DEFINITIONS = {
    # === SID Tanımları ===
    "sid_simple": {
        "short": "Na − Cl farkı. Klor yükünü değerlendirmek için pratik gösterge.",
        "long": """**SID_simple (Na − Cl)**

Sodyum ile klor arasındaki farktır. Klor yükünü değerlendirmek için pratik bir göstergedir.

**Normal:** ≈ 36–40 mmol/L

**Düşükse:**
• Klor göreceli olarak yüksek
• Hiperkloremik metabolik asidoz eğilimi

**Yüksekse:**
• Klor göreceli olarak düşük
• Metabolik alkaloz eğilimi (örn. kusma, diüretik)""",
        "normal": "≈ 38 mmol/L"
    },
    
    "sid_basic": {
        "short": "Na − Cl − Laktat. Laktatın asidoz yükünü SID üzerinden yansıtır.",
        "long": """**SID_basic (Na − Cl − Lactate)**

Na–Cl farkına laktatın eklenmiş halidir. Laktatın asidoz yükünü SID üzerinden yansıtır.

**Normal:** ≈ 36–38 mmol/L

**Düşükse:**
• Laktat artışı ve/veya klor fazlalığı
• Laktat ve/veya klorür aracılı asidoz yönünde etki

**Yüksekse:**
• Metabolik alkaloz yönlü durumlar""",
        "normal": "≈ 37 mmol/L"
    },
    
    "sid_full": {
        "short": "Tüm güçlü iyonlarla hesaplanan apparent SID. Stewart'ın ana değişkeni.",
        "long": """**SID_full / SIDapparent (Na+K+Ca+Mg − Cl − Lactate)**

Tüm ölçülen güçlü iyonlar kullanılarak hesaplanan teorik apparent SID. Stewart yaklaşımının ana değişkenlerinden biridir.

**Normal:** ≈ 40–42 mmol/L

**Düşükse:**
• Güçlü anyon fazlalığı veya katyon azlığı
• Metabolik asidoz yönünde etki

**Yüksekse:**
• Güçlü katyon fazlalığı veya anyon azlığı
• Metabolik alkaloz yönünde etki

⚠️ Ca2+/Mg2+ eksikse yaklaşık (approximate) kabul edilir.""",
        "normal": "≈ 40-42 mmol/L"
    },
    
    "sid_effective": {
        "short": "HCO3 ve zayıf asitlerin etkisini içeren 'etkin' SID. SIG hesabında kullanılır.",
        "long": """**SIDeffective**

Bikarbonat ve zayıf asitlerin (albümin, fosfat) etkisini içeren "etkin" SID değeridir.

SIG hesaplamasında kullanılır:
**SIG = SIDapparent − SIDeffective**

Doğrudan referans aralığı yoktur; SIDapparent ile karşılaştırılarak yorumlanır.""",
        "normal": "SIDa ile karşılaştırılır"
    },
    
    # === Stewart Parametreleri ===
    "sig": {
        "short": "Ölçülmemiş anyon (keton, toksin, sülfat vb.) birikimi yönünde ipucu verebilir.",
        "long": """**SIG (Strong Ion Gap)**

Ölçülmemiş anyon (ketonlar, toksinler, sülfatlar vb.) birikimi yönünde ipucu verebilir; eksik elektrolit verisinde sapabilir.

**Formül:** SIG = SIDapparent − SIDeffective

**Normal:** Laboratuvara göre değişir

**Yorum:** SIG tek başına değil, anyon açığıyla birlikte yorumlanır (albümine göre düzeltilmiş anyon açığı − laktat):
• 15'in altında: belirgin ölçülmemiş anyon yok
• 15–20: olası ek ölçülmemiş anyon
• 20 ve üstü: belirgin ölçülmemiş anyon

**Negatifse (< −2):**
• Laboratuvar ve hesap farkından kaynaklanabilir
• Klinik olarak nadir

⚠️ Eksik elektrolitlerde yaklaşık kabul edilir.""",
        "normal": "Laboratuvara göre değişir"
    },
    
    "cl_na_ratio": {
        "short": "Klor yükünü sodyuma göre değerlendiren pratik oran.",
        "long": """**Cl/Na Oranı**

Klor yükünü sodyuma göre değerlendiren pratik bir orandır.

**Normal:** ≈ 0.75 – 0.79

**Yüksekse (> 0.79):**
• Göreceli klor fazlalığı
• Hiperkloremik metabolik asidoz lehine

**Düşükse:**
• Klor kaybı
• Metabolik alkaloz lehine""",
        "normal": "0.75-0.79"
    },
    
    # === Anyon Gap ===
    "anion_gap": {
        "short": "Klasik yaklaşımla ölçülen anyon-katyon farkı. AG = Na − (Cl + HCO3)",
        "long": f"""**Anyon Gap (AG)**

Klasik yaklaşımla ölçülen anyon–katyon farkı.

**Formül:** AG = Na − (Cl + HCO3)

**Yüksek:** ≥ {AG_HIGH_THRESHOLD:g} mmol/L (tarama eşiği). Normal aralık laboratuvara ve cihaza göre değişir; kendi laboratuvarınızın aralığına bakın.

**Yüksekse:**
• Laktat, keton, toksin gibi asit yükleri
• Yüksek AG metabolik asidoz (HAGMA)

**Normal/Düşükse:**
• Asidoz yok veya hiperkloremik asidoz (NAGMA) olabilir""",
        "normal": f"< {AG_HIGH_THRESHOLD:g} mmol/L yüksek değil (normal aralık laboratuvara göre değişir)"
    },
    
    "anion_gap_corrected": {
        "short": "Albümin düzeyi dikkate alınarak düzeltilmiş AG.",
        "long": f"""**Düzeltilmiş Anyon Gap**

Albümin düzeyi dikkate alınarak hesaplanan AG.

**Formül:** AG_düz = AG + 2.5 × (4.2 − Albümin_g/dL)

⚠️ Normal albümin 4.2 g/dL alınır; laboratuvarınızın normali farklıysa sonuç ≈ ±1 mmol/L kayabilir (Figge 1998).

**Yüksek:** ≥ {AG_HIGH_THRESHOLD:g} mmol/L (düzeltme albümini normale çektiği için AG ile aynı eşik). Normal aralık laboratuvara ve cihaza göre değişir.

**Yüksekse:**
• Albümin düşüklüğüne rağmen gerçek AG artışı
• Yüksek AG asidozu ile uyumlu olabilir

**Ham AG normal, düzeltilmiş AG yüksekse:**
• Hipoalbüminemi AG artışını maskelemiş olabilir""",
        "normal": f"< {AG_HIGH_THRESHOLD:g} mmol/L yüksek değil (normal aralık laboratuvara göre değişir)"
    },
    
    # === Bileşen Etkileri ===
    "sid_effect": {
        "short": "SID'in BE'ye katkısı. Negatif = asidoz yönünde, Pozitif = alkaloz yönünde.",
        "long": """**SID Etkisi**

SID'in Base Excess'e katkısıdır.

**Formül:** SID_effect = SID_simple − 38

**Negatif değer:** Asidoz yönünde etki (hiperkloremik)
**Pozitif değer:** Alkaloz yönünde etki (hipokloremik)""",
        "normal": "0 ± 2 mEq/L"
    },
    
    "albumin_effect": {
        "short": "Albüminin BE'ye katkısı. Düşük albümin = alkaloz yönünde etki.",
        "long": """**Albümin Etkisi**

Albüminin Base Excess'e katkısıdır.

**Formül:** Alb_effect = 2.5 × (4.2 − Albümin_g/dL)

**Pozitif değer (düşük albümin):** Alkaloz yönünde etki, asidozu maskeleyebilir
**Negatif değer (yüksek albümin):** Asidoz yönünde etki""",
        "normal": "0 ± 2 mEq/L"
    },
    
    "lactate_effect": {
        "short": "Laktatın BE'ye katkısı. Her mmol/L laktat ≈ 1 mEq/L asidoz.",
        "long": """**Laktat Etkisi**

Laktatın Base Excess'e katkısıdır.

**Formül:** Lac_effect = −Laktat

Her 1 mmol/L laktat artışı ≈ 1 mEq/L asidoz etkisi yapar.""",
        "normal": "−1 ile 0 mEq/L"
    },
    
    "residual_effect": {
        "short": "Açıklanamayan kısım. Negatif = ölçülmemiş anyonlar olabilir.",
        "long": """**Residual / Ölçülmemiş Bileşen**

BE'den bilinen bileşenlerin çıkarılmasıyla elde edilen açıklanamayan kısımdır.

**Formül:** Residual = BE − SID_effect − Alb_effect − Lac_effect

**Negatif değer:** Ölçülmemiş anyonlar (keton, toksin vb.) olabilir
**Pozitif değer:** Laboratuvar ve hesap farkından kaynaklanabilir

⚠️ Bu tam SIG değildir, Fencl-derived yaklaşık değerdir.""",
        "normal": "0 ± 2 mEq/L"
    },
    
    # === Temel Kan Gazı ===
    "ph": {
        "short": "Kan asitliği. < 7.35 asidemi, > 7.45 alkalemi.",
        "long": """**pH**

Kanın asitlik derecesini gösteren logaritmik ölçek.

**Normal:** 7.35 – 7.45

**< 7.35:** Asidemi
**> 7.45:** Alkalemi""",
        "normal": "7.35-7.45"
    },
    
    "pco2": {
        "short": "Karbondioksit parsiyel basıncı. Solunumsal bileşeni yansıtır.",
        "long": """**pCO2 (mmHg)**

Karbondioksit parsiyel basıncı. Asit-baz dengesinin solunumsal bileşenini yansıtır.

**Normal:** 35–45 mmHg

**Yüksekse:** Respiratuvar asidoz (hipoventilasyon)
**Düşükse:** Respiratuvar alkaloz (hiperventilasyon)""",
        "normal": "35-45 mmHg"
    },
    
    "hco3": {
        "short": "Bikarbonat. Metabolik bileşeni yansıtır.",
        "long": """**HCO3- (mEq/L)**

Bikarbonat konsantrasyonu. Asit-baz dengesinin metabolik bileşenini yansıtır.

**Normal:** 22–28 mEq/L

**Düşükse:** Metabolik asidoz
**Yüksekse:** Metabolik alkaloz""",
        "normal": "22-28 mEq/L"
    },
    
    "be": {
        "short": "Base Excess. Metabolik bileşenin miktarını gösterir.",
        "long": """**Base Excess (mEq/L)**

Metabolik asit-baz bozukluğunun miktarını gösteren değer.

**Normal:** −2 ile +2 mEq/L

**Negatif:** Metabolik asidoz (baz eksikliği)
**Pozitif:** Metabolik alkaloz (baz fazlalığı)""",
        "normal": "−2 ile +2 mEq/L"
    },
}

# Kısa tooltip'ler için helper
def get_tooltip(param: str) -> str:
    """Parametre için kısa tooltip döndür"""
    if param in PARAM_DEFINITIONS:
        return PARAM_DEFINITIONS[param]["short"]
    return ""

def get_full_definition(param: str) -> str:
    """Parametre için uzun tanım döndür"""
    if param in PARAM_DEFINITIONS:
        return PARAM_DEFINITIONS[param]["long"]
    return ""
