# Sınırda Değer ve Dar SID Başlıkları: Uygulama Planı

> **Uygulayan ajan için:** Görevleri sırayla yap, her görevin sonunda dur ve raporla. Adımlar `- [ ]` ile işaretlidir.
> superpowers becerilerin varsa `executing-plans` kullan; ama **bu depoda commit ve push yasaktır.**

**Amaç:** Sınırı kıl payı geçen değerde başlık tam tanı koymasın, "sınırda" desin. Na − Cl farkı belirgin darsa başlık "Normal" demesin.

**Neden:** Faruk normale yakın 24 uydurma hastayı programı görmeden yorumladı. Program 6 hastada ondan belirgin ağır konuştu, 2 hastada dar SID'i "Normal" diye geçti.

**Mimari:** Başlık zincirine (`generate_headline`) dokunulmaz. Zincirden sonra `_sinirda_baslik` çalışır, ardından bugünkü son kontrol `_baslik_guvencesi` gelir; dar SID kuralı onun içindedir. Hesaplar ve mevcut eşikler değişmez.

**Zemin:** `feature/venoz-mod` `9d884b0` üstünden açılan `feature/sinirda-baslik` dalı. Python 948, web 205 test.

---

## 1. ÖNCE BUNU KONTROL ET: klinik onay kapısı

**"Onay" sütununda "Onaylandı" yazmayan bir satır varsa kodlamaya başlama, Faruk'a sor.**

| No | Karar | Onay |
|---|---|---|
| K1 | Na − Cl ≤ 31 ise başlık "Normal" demez: "pH ve BE normal; klor sodyuma göre yüksek (Na − Cl 31), klinikle birlikte değerlendirilmeli." Arteriyel ve venöz | Onaylandı (Faruk, 2026-12-28) |
| K2 | Sınırda bant: \|BE\| 2–3, arteriyel pCO₂ 33–34 ya da 46–47. Başlık tam tanı yerine "… sınırda yüksek/düşük (…); klinikle birlikte değerlendirilmeli." AG ≥ 15 ya da laktat > 2 ise bugünkü başlık kalır; belirgin asidemi/alkalemide yumuşatma yok | Onaylandı (Faruk, 2026-12-28) |
| K3 | Şu hastalarda da yumuşatma yok, bugünkü başlık kalır: laktat girilmemiş; K 3.5–5.5 dışında; Na − Cl ≤ 31; BE ile pCO₂ pH'ı aynı yöne itiyor (BE düşük + pCO₂ yüksek ya da tersi). "Belirgin" sınırı: pH normal aralığın 0.02'den çok dışında | Onaylandı (Faruk, 2026-12-28) |
| K4 | Sınırda başlığın altında neden listesi (opioid, Guillain-Barré, salin…) ve "respiratuvar asidoz/alkaloz" yazan kompanzasyon satırı yazılmaz. Anyon açığı notu ve venöz solunum satırı kalır | Onaylandı (Faruk, 2026-12-28) |

K1 ve K2'deki sayılar klinik karardır, literatürde doğrudan eşik yoktur. Dayanak: aynı hastada kan gazı cihazı ile merkez laboratuvar arasında SID ortalama 3.1 mEq/L farklıdır (Morimatsu 2003, PMID 12717128, DOI 10.1097/00000542-200305000-00009).

## 2. Çalışma kuralları

Kökteki `AGENTS.md` bağlayıcıdır, tamamını oku.

- **`git commit` ve `git push` yasak.** Dar kal; kapsam dışı hatayı düzeltme, raporla. Emin değilsen dur ve sor.
- **Önce test:** testi yaz, **kırıldığını gör, çıktısını rapora koy**, sonra kodu yaz.
- Test beklentisini koda uydurma. Değişmesine izin verilen **tek** eski test: `tests/test_cds_esikleri.py` `test_karsit_bilesenler_varken_baslik_normal_demez` (bu hastada Na − Cl 30; K1 gereği başlık değişir). Başka eski test kırılırsa dur ve bildir.
- Aşağıdaki kod ayrı bir kopyada denendi. Olduğu gibi uygula; satır numarası kaymışsa bağlama bak, tutmuyorsa dur.
- UTF-8, satır sonu LF.

**DOKUNMA:** `generate_headline`, `assess_compensation`, hesap formülleri, mevcut eşikler, `CDS_NOTES`, `compensation_code`, `SAMPLE_CASES`, sürüm numarası, `CHANGELOG.md` 4.0.0 bölümü, `.github/`, Docker, bağımlılıklar, `web/openapi.json`, `web/app/lib/api-types.ts`.

## 3. Beklenen başlıklar

| Hasta | Bugün | Yeni |
|---|---|---|
| Arteriyel 7.42 / 41, Na 140 Cl 99 | Hipokloremik metabolik alkaloz (+3.0 mEq/L) | BE sınırda yüksek (+2.0 mEq/L); klinikle birlikte değerlendirilmeli. |
| Venöz 7.34 / 43, Na 139 Cl 106 | Hiperkloremik metabolik asidoz (−5.0 mEq/L) | BE sınırda düşük (−2.2 mEq/L); klinikle birlikte değerlendirilmeli. |
| Arteriyel 7.45 / 34, Na 139 Cl 105 | Primer respiratuvar alkaloz ile uyumlu (akut) | pCO₂ sınırda düşük (34 mmHg); klinikle birlikte değerlendirilmeli. |
| Arteriyel 7.34 / 46, Na 140 Cl 103 | Primer respiratuvar asidoz ile uyumlu (akut) | pCO₂ sınırda yüksek (46 mmHg); klinikle birlikte değerlendirilmeli. |
| Arteriyel 7.42 / 38, Na 137 Cl 106 | Normal asit-baz dengesi | pH ve BE normal; klor sodyuma göre yüksek (Na − Cl 31), klinikle birlikte değerlendirilmeli. |
| Arteriyel 7.36 / 38, BE −3.5 | Hiperkloremik metabolik asidoz (−4.0 mEq/L) | aynı |

## 4. Gözden kaçması en olası durumlar

1. Yumuşatılan başlığın altında başka bir satırın "respiratuvar asidoz" demesi (solunum satırı, kompanzasyon, notlar).
2. Yüksek AG ya da laktatın "sınırda" cümlesiyle örtülmesi.
3. BE tam 2.0 iken zincir tam tanı yazar; bant bu yüzden 2.0'ı içerir (arteriyel).
4. Venözde BE −2 ile +4.5 normaldir; üst tarafta sınırda bant yoktur.
5. Düşük albüminin gizlediği hiperkloremide (Cl 110, albümin 20) klasik karşılaştırmanın maskeleme uyarısı kaybolmamalı.

---

## Görev 0: Zemin

- [ ] `git branch --show-current` → `feature/sinirda-baslik`. `git log -1 --format=%h` → `9d884b0` ya da yalnız bu planı ekleyen commit. `git status --short` boş ya da yalnız bu plan. Değilse dur.
- [ ] `python -m pytest -q` → `948 passed`; `web` içinde `npm test` → 205 geçer. Farklıysa dur.
- [ ] `docs/superpowers/plans/2026-12-28-baslik-guvencesi.md` Görev 0'daki `sayilar.py` betiğini depo dışına kaydet, depo kökü ile `once.txt` için çalıştır.

## Görev 1: Çekirdek ve Streamlit

- [ ] **Test.** `tests/test_sinirda_baslik.py` dosyasını oluştur:

````python
"""Sınırda değerde tam tanı yerine "sınırda", dar SID'de "Normal" denmez (Faruk, 2026-12-28). Hastalar uydurmadır."""
import itertools

import pytest

from core import StewartInput, analyze_stewart

SON = "; klinikle birlikte değerlendirilmeli."
DAR = "pH ve BE normal; klor sodyuma göre yüksek (Na − Cl {}), klinikle birlikte değerlendirilmeli."
YASAK_NOT = {"hiperkloremi", "metabolik_alkaloz", "solunumsal_asidoz", "solunumsal_alkaloz"}


def analiz(tur, ph, pco2, na, cl, laktat=1.0, albumin=42.0, **ek):
    return analyze_stewart(StewartInput(ph=ph, pco2=pco2, na=na, cl=cl, lactate=laktat, albumin_gl=albumin,
                                        sample_type=tur, **ek), "quick")[0]


def baslik(*a, **k):
    return analiz(*a, **k).headline.dominant_mechanism


@pytest.mark.parametrize("hasta,beklenen", [
    (("arterial", 7.42, 41, 140, 99, 0.9, 42.0), "BE sınırda yüksek (+2.0 mEq/L)" + SON),
    (("venous", 7.34, 43, 139, 106, 1.4, 41.0), "BE sınırda düşük (−2.2 mEq/L)" + SON),
    (("arterial", 7.45, 34, 139, 105, 1.0, 42.0), "pCO₂ sınırda düşük (34 mmHg)" + SON),
    (("arterial", 7.34, 46, 140, 103, 1.2, 40.0), "pCO₂ sınırda yüksek (46 mmHg)" + SON),
    (("arterial", 7.39, 46.4, 148, 110, 1.5, None), "BE (+3.0 mEq/L) ve pCO₂ (46.4 mmHg) sınırda yüksek" + SON),
])
def test_sinirda_degerde_tam_tani_konmaz(hasta, beklenen):
    out = analiz(*hasta)
    assert out.headline.dominant_mechanism == beklenen
    assert out.headline.significant_mechanisms == [] and out.mechanism_badges == {}
    assert not YASAK_NOT & {n.category for n in out.cds_notes}
    metin = " ".join([out.headline.respiratory_status, out.compensation_status, out.compensation_details or ""])
    assert "respiratuvar" not in metin.lower()


@pytest.mark.parametrize("hasta,parca", [
    (("arterial", 7.36, 38, 140, 106, 1.1, 41.0), "Hiperkloremik metabolik asidoz"),       # BE −3.5
    (("arterial", 7.43, 42, 139, 101, 1.0, 42.0), "Metabolik alkaloz"),                    # BE +3.4
    (("arterial", 7.33, 48, 140, 103, 1.2, 40.0), "Primer respiratuvar asidoz"),           # pCO₂ 48
    (("arterial", 7.46, 32, 139, 105, 1.0, 42.0), "Primer respiratuvar alkaloz"),          # pCO₂ 32
    (("arterial", 7.37, 39, 138, 108, 1.0, 40.0), "Hiperkloremik metabolik asidoz"),       # Na − Cl 30
    (("venous", 7.39, 50, 138, 100, 1.1, 41.0), "Metabolik alkaloz"),                      # venözde üst bant yok
])
def test_bandin_disinda_baslik_degismez(hasta, parca):
    assert parca in baslik(*hasta)


@pytest.mark.parametrize("ek", [
    {"laktat": 2.1}, {"laktat": None}, {"cl": 97}, {"k": 3.4}, {"k": 5.6},
])
def test_onemli_bulgu_varken_yumusatilmaz(ek):
    h = {"cl": 103, "laktat": 1.2, "albumin": 40.0, **ek}
    assert "sınırda" not in baslik("arterial", 7.34, 46, 140, **h)


@pytest.mark.parametrize("hasta,beklenen", [
    (("arterial", 7.42, 38, 137, 106, 0.8, 45.0), DAR.format(31)),
    (("arterial", 7.37, 40, 138, 108, 1.0, 40.0), DAR.format(30)),
    (("venous", 7.36, 46, 140, 109, 1.0, 42.0), DAR.format(31)),
    (("arterial", 7.42, 38, 137, 105, 0.8, 45.0), "Normal asit-baz dengesi"),
    (("arterial", 7.40, 40, 140, 109, 3.0, 42.0), "pH ve BE normal; laktat hafif yüksek (3 mmol/L), tekrarlanmalı."),
])
def test_dar_sid_normal_denmez(hasta, beklenen):
    assert baslik(*hasta) == beklenen


def test_normalden_tam_taniya_atlanmaz():
    """Genel kural: AG < 15, laktat normal, Na − Cl > 31 iken tek adımda "Normal" tam tanıya dönmez."""
    def sinif(o):
        b = o.headline.dominant_mechanism
        return "normal" if b.startswith(("Normal", "Belirgin asit-baz")) else (
            "ara" if any(x in b for x in ("sınırda", "hafif", "Hafif")) else "tani")

    hatalar, normal_sayisi = [], 0
    for i, pco2, cl in itertools.product(range(7), (35, 37, 40, 43, 45), (103, 105)):
        ph = round(7.35 + i / 60, 2)
        o = analiz("arterial", ph, pco2, 140, cl)
        if sinif(o) != "normal":
            continue
        normal_sayisi += 1
        for dph, dp in ((.01, 0), (-.01, 0), (0, 1), (0, -1)):
            k = analiz("arterial", round(ph + dph, 2), pco2 + dp, 140, cl)
            if sinif(k) == "tani" and k.anion_gap_corrected < 15:
                hatalar.append((ph, pco2, cl, dph, dp, k.headline.dominant_mechanism))
    assert normal_sayisi >= 15
    assert not hatalar, hatalar[:3]
````

- [ ] **Test.** İki mevcut dosyada yalnız şu değişiklikler:

````diff
diff --git a/tests/test_cds_esikleri.py b/tests/test_cds_esikleri.py
index e605a6a..2975f69 100644
--- a/tests/test_cds_esikleri.py
+++ b/tests/test_cds_esikleri.py
@@ -77,5 +77,6 @@ class TestMaskelenmisBaslik:
     def test_karsit_bilesenler_varken_baslik_normal_demez(self):
         out = _analiz(ph=7.40, pco2=40, na=140, cl=110, lactate=1.0, albumin_gl=20.0)
-        assert out.headline.dominant_mechanism == "Belirgin asit-baz bozukluğu yok"
+        assert out.headline.dominant_mechanism == (
+            "pH ve BE normal; klor sodyuma göre yüksek (Na − Cl 30), klinikle birlikte değerlendirilmeli.")
         # Karşıt etkiler başlıktan indi, mekanizma listesinde görünmeye devam eder
         assert {m.identifier: m.effect_meq for m in out.mechanism_analysis.all_mechanisms} == {
diff --git a/tests/test_ekran_tekrari.py b/tests/test_ekran_tekrari.py
index 0492a60..ae88e7c 100644
--- a/tests/test_ekran_tekrari.py
+++ b/tests/test_ekran_tekrari.py
@@ -26,4 +26,7 @@ HASTALAR = {
     "venöz yorulan dka": ("venous", 7.05, 44, 136, 98, 2.0, 42.0),
     "venöz hızlı soluyan": ("venous", 7.50, 25, 136, 98, 2.0, 42.0),
+    "sınırda hiperkapni": ("arterial", 7.34, 46, 140, 103, 1.2, 40.0),
+    "sınırda baz açığı": ("venous", 7.34, 43, 139, 106, 1.4, 41.0),
+    "dar SID": ("arterial", 7.37, 40, 138, 108, 1.0, 40.0),
 }
 
````

- [ ] `python -m pytest -q tests/test_sinirda_baslik.py tests/test_ekran_tekrari.py tests/test_cds_esikleri.py` → **10 failed, 73 passed**. Kırılanlar: yeni dosyada 9, `test_cds_esikleri.py`'de 1. Yeni dosyanın bandın dışını ve önemli bulguyu sınayan testleri ile tekrar testleri baştan geçer; bunlar kod yazıldıktan sonra da geçmelidir.
- [ ] **Kod:**

````diff
diff --git a/constants.py b/constants.py
index 106cad8..9391a04 100644
--- a/constants.py
+++ b/constants.py
@@ -674,4 +674,11 @@ K_SEVERE_MESSAGES = {
 # 0'ın altında başlık yorumu durur (Faruk'un onayı, 2026-12-27).
 CDS_AG_LOW = 3.0
+
+# Sınırda başlık (Faruk'un onayı, 2026-12-28): bu dar bantta tam tanı yerine "sınırda" denir.
+# Değerler klinik karardır; literatürde doğrudan bir eşik yoktur (ölçüm oynaklığı: PMID 12717128).
+SINIRDA_BE = 3.0                 # 2 ≤ |BE| ≤ 3 (venözde yalnız −3 ≤ BE < −2)
+SINIRDA_PCO2 = (33.0, 47.0)      # arteriyel 33 ≤ pCO₂ < 35 ya da 45 < pCO₂ ≤ 47
+SINIRDA_PH_PAYI = 0.02           # pH normal aralığın en çok bu kadar dışında
+DAR_SID = 31.0                   # Na − Cl bu değer ya da altıysa "Normal" denmez
 CDS_NA_LOW = 135.0
 
diff --git a/core.py b/core.py
index 0bc8f81..ea6c0ce 100644
--- a/core.py
+++ b/core.py
@@ -24,4 +24,5 @@ from constants import (
     CDS_UNMEASURED_MODERATE, CDS_UNMEASURED_MARKED, CDS_LACTATE_MARKED, CDS_LACTATE_VERY_HIGH,
     CDS_CHLORIDE_MARKED, CDS_K_LOW, CDS_K_HIGH, CDS_NA_LOW, CDS_SEVERE_ALKALEMIA_PH, CDS_AG_LOW, K_SEVERE_LOW,
+    SINIRDA_BE, SINIRDA_PCO2, SINIRDA_PH_PAYI, DAR_SID,
     CLINICAL_SIGNIFICANCE_THRESHOLD,
     HH_CONSTANT, HH_SOLUBILITY,
@@ -1256,4 +1257,7 @@ _HAFIF_GIZLI_BASLIK = "pH ve BE normal;"
 _VENOZ_PCO2_BASLIGI = "Metabolik bozukluk yok; venöz pCO₂ yüksek"
 
+# Na − Cl ≤ 31 iken başlık "Normal" demez (Faruk, 2026-12-28)
+_DAR_SID_CUMLESI = "sodyuma göre yüksek (Na − Cl "
+
 # Başlık güvencesinde "Normal" sayılan başlıkların başlangıçları (K1, K2; Faruk, 2026-12-28)
 _BASLIK_GUVENCE_NORMALLERI = (
@@ -1294,7 +1298,47 @@ def _anyon_acigi_basligi(
 
 
+def _sinirda_baslik(
+    metin: str, *, ph: float, pco2: float, be: float, venoz: bool, na_cl: float,
+    kullanilan_ag: float, lactate: Optional[float], k: Optional[float],
+) -> Optional[str]:
+    """
+    Değer sınırı kıl payı geçtiyse tam tanı yerine yazılacak başlık; koşul uymuyorsa None (Faruk, 2026-12-28).
+
+    Önemli bir bulgu varken yumuşatılmaz: AG ≥ 15, laktat > 2 ya da girilmemiş, K normal dışı, Na − Cl ≤ 31,
+    pH belirgin normal dışı, ya da BE ile pCO₂ pH'ı aynı yöne itiyor.
+    """
+    if metin.startswith((*_BASLIK_GUVENCE_NORMALLERI, _HAFIF_GIZLI_BASLIK)) or metin.endswith(
+            ("kontrol edin.", "doğrulayın.")):
+        return None
+    aralik = SAMPLE_RANGES["venous" if venoz else "arterial"]
+    if not (round(aralik.ph[0] - SINIRDA_PH_PAYI, 2) <= ph <= round(aralik.ph[1] + SINIRDA_PH_PAYI, 2)):
+        return None
+    if (lactate is None or lactate > LACTATE_THRESHOLD or kullanilan_ag >= CDS_UNMEASURED_MODERATE
+            or na_cl <= DAR_SID or (k is not None and not CDS_K_LOW <= k <= CDS_K_HIGH)):
+        return None
+    if venoz:
+        be_yon = -1 if -SINIRDA_BE <= be < aralik.be[0] else 0
+        be_uygun, pco2_yon = be_yon != 0, 0
+        pco2_uygun = aralik.pco2[0] <= pco2 <= aralik.pco2[1]
+    else:
+        be_yon = 0 if abs(be) < CLINICAL_SIGNIFICANCE_THRESHOLD else (1 if be > 0 else -1)
+        be_uygun = abs(be) <= SINIRDA_BE
+        pco2_yon = 1 if pco2 > aralik.pco2[1] else (-1 if pco2 < aralik.pco2[0] else 0)
+        pco2_uygun = SINIRDA_PCO2[0] <= pco2 <= SINIRDA_PCO2[1]
+    if not (be_uygun and pco2_uygun) or be_yon * pco2_yon < 0 or not (be_yon or pco2_yon):
+        return None
+    yon = "yüksek" if (be_yon or pco2_yon) > 0 else "düşük"
+    if be_yon and pco2_yon:
+        bulgu = f"BE ({_meq_metni(be)} mEq/L) ve pCO₂ ({pco2:g} mmHg) sınırda {yon}"
+    elif be_yon:
+        bulgu = f"BE sınırda {yon} ({_meq_metni(be)} mEq/L)"
+    else:
+        bulgu = f"pCO₂ sınırda {yon} ({pco2:g} mmHg)"
+    return f"{bulgu}; klinikle birlikte değerlendirilmeli."
+
+
 def _baslik_guvencesi(
     metin: str, *, ph_normal: bool, pco2: float, venoz: bool, kullanilan_ag: float,
-    kalan: float, lactate: Optional[float], albumin_girildi: bool,
+    kalan: float, lactate: Optional[float], albumin_girildi: bool, na_cl: float, be_normal: bool,
 ) -> str:
     """
@@ -1318,4 +1362,7 @@ def _baslik_guvencesi(
                 return f"Anyon açığı düşük ({kullanilan_ag:.1f}); Na, Cl ve albümini doğrulayın."
             return f"Anyon açığı düşük ({kullanilan_ag:.1f}); Na ve Cl’yi doğrulayın."
+        if na_cl <= DAR_SID:
+            giris = f"{_HAFIF_GIZLI_BASLIK} klor" if ph_normal and be_normal else "Klor"
+            return f"{giris} {_DAR_SID_CUMLESI}{na_cl:g}), klinikle birlikte değerlendirilmeli."
     kucuk = metin.lower()
     ekler = []
@@ -1451,4 +1498,7 @@ _NORMAL_BASLIKLAR = ("Normal asit-baz dengesi", "Normal metabolik durum")
 
 
+# Sınırda başlığın altında yazılmayan notlar (tanı adı ve neden listesi içerirler)
+_SINIRDA_YAZILMAYAN_NOTLAR = ("hiperkloremi", "metabolik_alkaloz", "solunumsal_asidoz", "solunumsal_alkaloz")
+
 _IKI_ASIDOZ_BASLIGI = "Respiratuvar asidoz ve metabolik asidoz birlikte."
 
@@ -2499,4 +2549,21 @@ def analyze_stewart(inp: StewartInput, mode: str = "quick") -> Tuple[StewartOutp
         lactate=inp.lactate,
     )
+    na_cl = round(inp.na - inp.cl, 1)
+    sinirda = _sinirda_baslik(
+        headline.dominant_mechanism, ph=inp.ph, pco2=inp.pco2, be=be_used,
+        venoz=inp.sample_type == "venous", na_cl=na_cl, kullanilan_ag=kullanilan_ag,
+        lactate=inp.lactate, k=inp.k)
+    if sinirda is not None:
+        durum = headline.respiratory_status
+        if inp.sample_type != "venous" and durum != "Solunumsal bileşen normal":
+            durum = ""
+        headline = Headline(
+            dominant_mechanism=sinirda, significant_mechanisms=[], contributing_mechanisms=[],
+            respiratory_status=durum, pattern_note="")
+        mechanism_analysis.respiratory_status = durum
+        if not durum:
+            # Kompanzasyon bölümü de "respiratuvar asidoz/alkaloz" adını yazmaz
+            comp_status_text = comp_details = ""
+    zincir_normal = headline.dominant_mechanism in _NORMAL_BASLIKLAR
     headline.dominant_mechanism = _baslik_guvencesi(
         headline.dominant_mechanism,
@@ -2508,5 +2575,10 @@ def analyze_stewart(inp: StewartInput, mode: str = "quick") -> Tuple[StewartOutp
         lactate=inp.lactate,
         albumin_girildi=inp.albumin_gl is not None,
+        na_cl=na_cl,
+        be_normal=aralik.be[0] <= be_used <= aralik.be[1],
     )
+    dar_sid = _DAR_SID_CUMLESI in headline.dominant_mechanism
+    # Düşük albüminin gizlediği tabloda ("Belirgin … yok") karşılaştırma ve etki adları kalır
+    yumusak = sinirda is not None or (dar_sid and zincir_normal)
     # Venözde R4/R5/R6 başlığı arteriyel gaz istiyorsa solunum satırı yalnız kompanzasyonu söyler (3.4)
     if (inp.sample_type == "venous"
@@ -2529,8 +2601,11 @@ def analyze_stewart(inp: StewartInput, mode: str = "quick") -> Tuple[StewartOutp
                        or headline.dominant_mechanism.endswith(("kontrol edin.", "doğrulayın.")))
     yorumsuz = baslik_normal or kontrol_gerekli
-    mechanism_badges = {} if yorumsuz else _mekanizma_rozetleri(
+    mechanism_badges = {} if yorumsuz or yumusak else _mekanizma_rozetleri(
         be_used, {"sid": sid_effect, "albumin": albumin_effect, "lactate": lactate_effect,
                   "residual": residual_effect}, mechanism_analysis.all_mechanisms, aralik)
-    if yorumsuz:
+    if yumusak:
+        for m in mechanism_analysis.all_mechanisms:
+            m.description = "Tek başına bozukluk göstermez."
+    elif yorumsuz:
         for m in mechanism_analysis.all_mechanisms:
             m.description = ("Değerler doğrulanmadan yorumlanmaz." if kontrol_gerekli
@@ -2546,5 +2621,5 @@ def analyze_stewart(inp: StewartInput, mode: str = "quick") -> Tuple[StewartOutp
             differences=[], missed_by_classic=[],
             stewart_advantage="Bu vakada klasik ve Stewart yaklaşımları benzer sonuç veriyor." if baslik_normal else "")
-    elif headline.dominant_mechanism.startswith(_HAFIF_GIZLI_BASLIK):
+    elif yumusak or (not dar_sid and headline.dominant_mechanism.startswith(_HAFIF_GIZLI_BASLIK)):
         # Başlığın "maskelenmiş" demediği hastada karşılaştırma da demez
         classic_comparison = ClassicComparison(differences=[], missed_by_classic=[], stewart_advantage="")
@@ -2560,4 +2635,7 @@ def analyze_stewart(inp: StewartInput, mode: str = "quick") -> Tuple[StewartOutp
         # Laktat dışındaki notlar şüpheli değerlere (Na, Cl ya da HCO3) dayanır
         cds_notes = [n for n in cds_notes if n.category == "laktat"]
+    if sinirda is not None:
+        # Tam tanı konmayan hastada neden listesi de yazılmaz
+        cds_notes = [n for n in cds_notes if n.category not in _SINIRDA_YAZILMAYAN_NOTLAR]
     cds_notes = _basligi_yinelemeyen_notlar(cds_notes, headline.dominant_mechanism)
     # Altta venöz solunum notu varsa arteriyel gazı o ister; "yeterli olduğunu göstermez" cümlesi
diff --git a/ui_components.py b/ui_components.py
index 5deb4d0..7f8958a 100644
--- a/ui_components.py
+++ b/ui_components.py
@@ -538,4 +538,6 @@ _VENOZ_COMPANZASYON_KODLARI = (
 def render_compensation(out):
     """Render compensation section"""
+    if not out.compensation_status and not out.compensation_details:
+        return  # sınırda başlık: çekirdek kompanzasyonu yorumlamadı
     st.subheader("🫁 Kompanzasyon")
     if out.compensation_code in _VENOZ_COMPANZASYON_KODLARI:
````

- [ ] `_baslik_guvencesi` açıklamasına bir satır ekle: `- "Normal" sayılan başlıkta son olarak: Na − Cl ≤ 31 ise klor yüksekliği söylenir (Faruk, 2026-12-28).`
- [ ] `python -m pytest -q` → **976 passed**. Rapor: `docs/superpowers/reports/2026-12-28-sinirda-gorev-1.md`. **Dur.**

## Görev 2: Web

Sınırda başlıkta katkı bölümü "Asidoza ne katkıda bulunuyor?" demez, "Hangi etki ne yönde?" der.

- [ ] **Test:**

````diff
diff --git a/web/app/lib/tekrar.test.ts b/web/app/lib/tekrar.test.ts
index c7c4dc9..b57384b 100644
--- a/web/app/lib/tekrar.test.ts
+++ b/web/app/lib/tekrar.test.ts
@@ -25,4 +25,11 @@ describe("katkı başlığı solunumsal tabloda yön söylemez", () => {
   });
 
+  it.each([
+    "BE sınırda düşük (−2.2 mEq/L); klinikle birlikte değerlendirilmeli.",
+    "BE (+3.0 mEq/L) ve pCO₂ (46.4 mmHg) sınırda yüksek; klinikle birlikte değerlendirilmeli.",
+  ])("sınırda başlıkta yön söylenmez: %s", (baslik) => {
+    expect(katkilar(hasta({ compensation_code: "appropriate" }, baslik), 2).baslik).toBe("Hangi etki ne yönde?");
+  });
+
   it("metabolik tabloda yön söylenir", () => {
     expect(katkilar(hasta({ compensation_code: "appropriate" }), 2).baslik).toBe("Alkaloza ne katkıda bulunuyor?");
````

- [ ] `npx vitest run app/lib/tekrar.test.ts` → 2 test kırılır.
- [ ] **Kod:**

````diff
diff --git a/web/app/lib/sonuc.ts b/web/app/lib/sonuc.ts
index 31e296a..0879ab7 100644
--- a/web/app/lib/sonuc.ts
+++ b/web/app/lib/sonuc.ts
@@ -146,4 +146,9 @@ export function kontrolIsteniyor(sonuc: Sonuc): boolean {
 }
 
+/** Başlık "BE sınırda yüksek (…)" gibi tanı koymuyorsa katkı başlığı da asidoz/alkaloz demez */
+function sinirdaBaslik(sonuc: Sonuc): boolean {
+  return /^(BE|pCO₂) .*sınırda (yüksek|düşük)/.test(sonuc.headline?.dominant_mechanism ?? "");
+}
+
 /** Yön (asidoz/alkaloz) adının konmadığı venöz durumlar; venous_not_assessed bunlardan değildir */
 const YON_SOYLENMEYEN_VENOZ = ["venous_acidemia", "venous_alkalemia", "venous_ambiguous"];
@@ -170,5 +175,5 @@ export function katkilar(
   const supheli = degerlerSupheli(sonuc);
   const beNormal = beAraligi ? toplam >= beAraligi.low && toplam <= beAraligi.high : Math.abs(toplam) <= esik;
-  const bozukluk = supheli || beNormal || yonSoylenmez(sonuc.compensation_code) ? null : toplam < 0 ? "asit" : "baz";
+  const bozukluk = supheli || beNormal || sinirdaBaslik(sonuc) || yonSoylenmez(sonuc.compensation_code) ? null : toplam < 0 ? "asit" : "baz";
 
   const satirlar = mekanizmaSatirlari(sonuc, esik, gelismis)
````

- [ ] `npm test` → **207** geçer; `npm run lint` ve `npm run build` temiz.
- [ ] Ekranda dene (önce açık eski sunucuları kapat): 3. bölümdeki ilk beş hasta. Başlığın altında "respiratuvar asidoz", "respiratuvar alkaloz" ya da neden listesi olmamalı. Okuduğun metni rapora koy: `2026-12-28-sinirda-gorev-2.md`. **Dur.**

## Görev 3: Belge ve son kontrol

- [ ] `CHANGELOG.md` "[Yayımlanmadı]" içine:

```markdown
### Sınırda değer ve dar SID başlıkları
- Değer sınırı kıl payı geçtiyse (|BE| 2–3 mEq/L; arteriyel pCO₂ 33–34 ya da 46–47 mmHg) başlık tam tanı yerine
  "BE sınırda düşük (−2.2 mEq/L); klinikle birlikte değerlendirilmeli." biçiminde yazılır; neden listesi ve
  kompanzasyon yorumu yazılmaz. Venözde yalnız −3 ≤ BE < −2 için geçerlidir.
- Anyon açığı ≥ 15, laktat > 2 ya da girilmemiş, K 3.5–5.5 dışında, Na − Cl ≤ 31, pH normal aralığın 0.02'den çok
  dışında ya da BE ile pCO₂ pH'ı aynı yöne itiyorsa başlık eskisi gibi kalır.
- Na − Cl ≤ 31 mEq/L iken başlık "Normal" demez, klorun sodyuma göre yüksek olduğunu söyler.
- Bu değişiklik **arteriyel başlıkları da değiştirir**; hesaplanan sayılar değişmez. Sınırlar klinik karardır,
  yayımlanmış bir eşiğe dayanmaz.
```

- [ ] `AGENTS.md` "Başlık kuralı" maddesinden sonra:

```markdown
- **Sınırda basamağı:** Tek adımlık değişiklik (pH 0.01, pCO₂ 1) "Normal" başlığını tam tanıya çevirmez; arada
  "sınırda" vardır (`core._sinirda_baslik`, `tests/test_sinirda_baslik.py`).
```

- [ ] `sayilar.py` ile `sonra.txt` üret; `once.txt` ile **aynı** olmalı.
- [ ] `python -m pytest -q` → 976; `npm test` → 207; `git diff --check` temiz; `git status --short` yalnız bu planda adı geçen dosyalar.
- [ ] Rapor: `2026-12-28-sinirda-gorev-3.md`. **Dur.** Commit Faruk'undur.
