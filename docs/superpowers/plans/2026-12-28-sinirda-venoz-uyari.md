# Sınırda Venöz Hastada Yorgunluk Uyarısı — Ek Plan (2026-12-28)

**Amaç:** Başlık "sınırda" derken altında kırmızı alarm ya da tanı adı kalmasın.
**Dal:** `feature/sinirda-baslik`. **Önceki plan:** `2026-12-28-sinirda-baslik.md`.

## Karar (Faruk onayladı, 2026-12-28)

- **K5:** Başlık "sınırda" ise venözde kırmızı "solunum kası yorgunluğu" notu yazılmaz. Yerine solunum satırı:
  "Bu pCO₂ solunumun yeterli olduğunu göstermez; hasta yoruluyorsa arteriyel gaz alınmalı."
  Laktat > 2 ya da anyon açığı ≥ 15 olan hasta zaten "sınırda" sayılmaz; onda kırmızı uyarı **kalır**.
- **Ekler:** Streamlit değer kutusu sınırda hastada tanı adı yazmaz; `AGENTS.md`'deki fazla genel cümle düzeltilir.

## Kurallar

- Hesaplar, eşikler, başlıklar, `CDS_NOTES`, `VENOUS_TEXTS`, `get_value_indicator` ve web dosyaları değişmez.
- Başka bir test kırılırsa testi değiştirme; dur ve bildir.
- Commit ve push yapma.

## Adımlar

- [ ] **0. Zemin.** Dal `feature/sinirda-baslik`; `git status --short` boş ya da yalnız bu plan dosyası.
  `python -m pytest -q` → `976 passed`. Farklıysa dur.
- [ ] **1. Önce test.** Aşağıdaki "Test değişikliği"ni uygula, kodu değiştirme. Çalıştır:
  `python -m pytest -q tests/test_sinirda_baslik.py tests/test_ekran_tekrari.py tests/test_app_venoz.py`
  → `3 failed, 140 passed`. Çıktıyı rapora koy.
- [ ] **2. Kod ve belge.** Aşağıdaki "Kod ve belge değişikliği"ni aynen uygula.
- [ ] **3. Doğrula.** `python -m pytest -q` → `985 passed`; `git diff --check` temiz.
- [ ] **4. Ekran.** Streamlit'i yeni bir portta aç, kendi açtığın süreci sonra kapat. Laktat 1.2, albümin 40 g/L ile:

  | Hasta (Na 138) | Beklenen |
  |---|---|
  | Venöz 7.30 / 48, Cl 104 | Başlık "BE sınırda düşük…"; altta "hasta yoruluyorsa…"; kırmızı uyarı yok |
  | Venöz 7.30 / 48, Cl 98 | Anyon açığı yüksek; kırmızı "solunum kası yorgunluğu" uyarısı var |
  | Arteriyel 7.34 / 46, Cl 101 | pCO₂ kutusu "Hafif Yüksek"; "Resp. Asidoz" yazmaz |

- [ ] **5. Rapor.** `docs/superpowers/reports/2026-12-28-sinirda-venoz-uyari.md`: kırılan test çıktısı, son sayı,
  değişen dosyalar, ekranda okunan metinler, sapmalar ve bakmadıkların. Sonra dur.

## Test değişikliği

```diff
diff --git a/tests/test_app_venoz.py b/tests/test_app_venoz.py
index 3baf192..0ccf1f0 100644
--- a/tests/test_app_venoz.py
+++ b/tests/test_app_venoz.py
@@ -265,3 +265,16 @@ def test_venoz_tanim_satiri_yalniz_venozde():
     assert any(VENOZ_TANIM in str(m.value) for m in venoz.markdown)
     arteriyel = _analiz_et(_hizli_degerler(_uygulama(tur="Arteriyel")))
     assert not any(VENOZ_TANIM in str(m.value) for m in arteriyel.markdown)
+
+
+@pytest.mark.parametrize("tur,degerler,var,yok", [
+    ("Arteriyel", (7.34, 46.0, 140.0, 103.0), "Hafif Yüksek", "Resp. Asidoz"),
+    ("Venöz", (7.34, 43.0, 139.0, 106.0), "Hafif Düşük", "Met. Asidoz"),
+])
+def test_sinirda_baslikta_deger_kutusu_tani_adi_yazmaz(tur, degerler, var, yok):
+    at = _hizli_degerler(_uygulama(tur=tur), *degerler)
+    at.checkbox(key="quick_lac_var").check()
+    at.run()
+    at.number_input(key="quick_lac").set_value(1.2)
+    metin = _metin(_analiz_et(at))
+    assert "sınırda" in metin and var in metin and yok not in metin
diff --git a/tests/test_ekran_tekrari.py b/tests/test_ekran_tekrari.py
index ae88e7c..6be5e90 100644
--- a/tests/test_ekran_tekrari.py
+++ b/tests/test_ekran_tekrari.py
@@ -27,6 +27,7 @@ HASTALAR = {
     "venöz hızlı soluyan": ("venous", 7.50, 25, 136, 98, 2.0, 42.0),
     "sınırda hiperkapni": ("arterial", 7.34, 46, 140, 103, 1.2, 40.0),
     "sınırda baz açığı": ("venous", 7.34, 43, 139, 106, 1.4, 41.0),
+    "sınırda venöz pCO₂ 48": ("venous", 7.30, 48, 138, 104, 1.2, 40.0),
     "dar SID": ("arterial", 7.37, 40, 138, 108, 1.0, 40.0),
 }

diff --git a/tests/test_sinirda_baslik.py b/tests/test_sinirda_baslik.py
index e9d6283..52ea2dd 100644
--- a/tests/test_sinirda_baslik.py
+++ b/tests/test_sinirda_baslik.py
@@ -35,6 +35,23 @@ def test_sinirda_degerde_tam_tani_konmaz(hasta, beklenen):
     assert "respiratuvar" not in metin.lower()


+@pytest.mark.parametrize("ph,pco2,cl,laktat,kirmizi", [
+    (7.30, 48, 104, 1.2, False),   # sınırda: BE −2.3
+    (7.34, 43, 106, 1.4, False),   # sınırda, pCO₂ ≤ 45
+    (7.29, 47, 104, 1.2, True),    # BE −3.5: bandın dışı
+    (7.30, 48, 104, 2.1, True),    # laktat yüksek: yumuşatılmaz
+    (7.30, 48, 98, 1.2, True),     # anyon açığı yüksek: yumuşatılmaz
+])
+def test_sinirda_venozde_yorgunluk_uyarisi_yumusar(ph, pco2, cl, laktat, kirmizi):
+    out = analiz("venous", ph, pco2, 138, cl, laktat, 40.0)
+    metin = " ".join(x for n in out.cds_notes for x in (n.note, *n.lines))
+    assert ("solunum kası yorgunluğu" in metin) is kirmizi
+    assert ("sınırda" in out.headline.dominant_mechanism) is not kirmizi
+    if not kirmizi:
+        satir = "Bu pCO₂ solunumun yeterli olduğunu göstermez; hasta yoruluyorsa arteriyel gaz alınmalı."
+        assert out.headline.respiratory_status == out.mechanism_analysis.respiratory_status == satir
+
+
 @pytest.mark.parametrize("hasta,parca", [
     (("arterial", 7.36, 38, 140, 106, 1.1, 41.0), "Hiperkloremik metabolik asidoz"),       # BE −3.5
     (("arterial", 7.43, 42, 139, 101, 1.0, 42.0), "Metabolik alkaloz"),                    # BE +3.4
```

## Kod ve belge değişikliği

```diff
diff --git a/AGENTS.md b/AGENTS.md
index df944c0..cfc4b3e 100644
--- a/AGENTS.md
+++ b/AGENTS.md
@@ -159,8 +159,9 @@ Bu bir tıbbi araçtır. Hesaplama mantığı klinik literatüre sadıktır:
 - **Başlık kuralı:** Önemli bulgu (kalan anyon açığı ≥ 15, laktat > 4, "normal" başlıkta laktat > 2 ya da
   venöz pCO₂ > 58) başlıktan düşmez. Bunu `core._baslik_guvencesi` sağlar, `tests/test_baslik_guvencesi.py`
   komşu hastalarla sınar. Yeni başlık dalı bu fonksiyonu atlayamaz.
-- **Sınırda basamağı:** Tek adımlık değişiklik (pH 0.01, pCO₂ 1) "Normal" başlığını tam tanıya çevirmez; arada
-  "sınırda" vardır (`core._sinirda_baslik`, `tests/test_sinirda_baslik.py`).
+- **Sınırda basamağı:** Arteriyelde önemli bulgu yokken tek adımlık değişiklik (pH 0.01, pCO₂ 1) "Normal" başlığını
+  tam tanıya çevirmez; arada "sınırda" vardır (`core._sinirda_baslik`, `tests/test_sinirda_baslik.py`). Venözde
+  basamak yalnız −3 ≤ BE < −2 içindir; BE 4.5'in ya da pH 7.30'un öte yanında başlık doğrudan değişebilir.
 - **Önce test:** Yeni eşik ya da başlıkta önce sınırın **iki yanındaki** hastanın testi yazılır ve kırıldığı görülür.
 - **Tekrar yok:** Yeni ekran metni eklenince o hasta `tests/test_ekran_tekrari.py`'deki `HASTALAR`'a eklenir.

diff --git a/CHANGELOG.md b/CHANGELOG.md
index 6430a93..561ad85 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -54,6 +54,10 @@
   kompanzasyon yorumu yazılmaz. Venözde yalnız −3 ≤ BE < −2 için geçerlidir.
 - Anyon açığı ≥ 15, laktat > 2 ya da girilmemiş, K 3.5–5.5 dışında, Na − Cl ≤ 31, pH normal aralığın 0.02'den çok
   dışında ya da BE ile pCO₂ pH'ı aynı yöne itiyorsa başlık eskisi gibi kalır.
+- Venözde sınırda başlığın altında kırmızı "solunum kası yorgunluğu" uyarısı yerine "Bu pCO₂ solunumun yeterli
+  olduğunu göstermez; hasta yoruluyorsa arteriyel gaz alınmalı." yazar. Anyon açığı ya da laktat yüksekse kırmızı
+  uyarı kalır.
+- Streamlit değer kutusu sınırda hastada "Hafif Resp. Asidoz" yerine "Hafif Yüksek" ya da "Hafif Düşük" yazar.
 - Na − Cl ≤ 31 mEq/L iken başlık "Normal" demez, klorun sodyuma göre yüksek olduğunu söyler.
 - Bu değişiklik **arteriyel başlıkları da değiştirir**; hesaplanan sayılar değişmez. Sınırlar klinik karardır,
   yayımlanmış bir eşiğe dayanmaz.
diff --git a/app.py b/app.py
index 6b1bbb5..6365cd2 100644
--- a/app.py
+++ b/app.py
@@ -481,7 +481,8 @@ elif mod == "Hızlı (Klinik)":

         # Basic values
         render_basic_values(ph, pco2, out.hco3_used, out.be_used, out.hco3_source, out.be_source,
-                            k=k, sample_type=sample_type)
+                            k=k, sample_type=sample_type,
+                            sinirda=" sınırda " in out.headline.dominant_mechanism)

         st.divider()

@@ -621,7 +622,8 @@ else:  # Gelişmiş mod

         # Basic values
         render_basic_values(ph, pco2, out.hco3_used, out.be_used, out.hco3_source, out.be_source,
-                            k=k, sample_type=sample_type)
+                            k=k, sample_type=sample_type,
+                            sinirda=" sınırda " in out.headline.dominant_mechanism)

         st.divider()

diff --git a/core.py b/core.py
index 4dbb03c..044e7ca 100644
--- a/core.py
+++ b/core.py
@@ -2638,6 +2638,11 @@ def analyze_stewart(inp: StewartInput, mode: str = "quick") -> Tuple[StewartOutp
     if sinirda is not None:
         # Tam tanı konmayan hastada neden listesi de yazılmaz
         cds_notes = [n for n in cds_notes if n.category not in _SINIRDA_YAZILMAYAN_NOTLAR]
+        if any(n.category == "venoz_solunum" for n in cds_notes):
+            # Kırmızı yorgunluk uyarısı yerine yumuşak satır; arteriyel gaz isteği kalır (Faruk, 2026-12-28)
+            cds_notes = [n for n in cds_notes if n.category != "venoz_solunum"]
+            headline.respiratory_status = VENOUS_TEXTS["resp_acidosis_low_pco2"]
+            mechanism_analysis.respiratory_status = VENOUS_TEXTS["resp_acidosis_low_pco2"]
     cds_notes = _basligi_yinelemeyen_notlar(cds_notes, headline.dominant_mechanism)
     # Altta venöz solunum notu varsa arteriyel gazı o ister; "yeterli olduğunu göstermez" cümlesi
     # hızlı soluyan hastada notla çelişir (Faruk, 2026-12-28)
diff --git a/ui_components.py b/ui_components.py
index 7f8958a..cbe59a1 100644
--- a/ui_components.py
+++ b/ui_components.py
@@ -241,9 +241,16 @@ def render_headline(headline, mechanism_analysis=None):
         st.info(f"📋 {headline.pattern_note}")


+def _sinirda_etiketi(ind: dict, sinirda: bool) -> dict:
+    """Başlık "sınırda" diyorsa değer kutusu "Hafif Resp. Asidoz" gibi tanı adı yazmaz (Faruk, 2026-12-28)."""
+    if not sinirda or ind["severity"] != "hafif":
+        return ind
+    return {**ind, "text": "Hafif Yüksek" if ind["arrow"] == "⬆" else "Hafif Düşük"}
+
+
 def render_basic_values(ph: float, pco2: float, hco3_used: float, be_used: float,
                         hco3_source: str, be_source: str, k: Optional[float] = None,
-                        sample_type: str = "arterial"):
+                        sample_type: str = "arterial", sinirda: bool = False):
     """
     Render basic blood gas values with SINGLE arrow and severity-based coloring.

@@ -253,6 +260,7 @@ def render_basic_values(ph: float, pco2: float, hco3_used: float, be_used: float
     - Single clear arrow direction per value

     sample_type: "arterial" ya da "venous"; normal sınırlar SAMPLE_RANGES'tan gelir.
+    sinirda: başlık "sınırda" diyorsa pCO₂ ve BE kutusu yalnız yüksek/düşük der.
     """
     st.subheader("📊 Temel Değerler")
     c1, c2, c3, c4 = st.columns(4)
@@ -271,7 +279,7 @@ def render_basic_values(ph: float, pco2: float, hco3_used: float, be_used: float
         )

     with c2:
-        ind = get_value_indicator(pco2, "pco2", sample_type)
+        ind = _sinirda_etiketi(get_value_indicator(pco2, "pco2", sample_type), sinirda)
         st.metric("pCO₂", f"{pco2:.1f} mmHg")
         arrow_text = f"{ind['arrow']} " if ind['arrow'] else ""
         st.markdown(
@@ -296,7 +304,7 @@ def render_basic_values(ph: float, pco2: float, hco3_used: float, be_used: float
         )

     with c4:
-        ind = get_value_indicator(be_used, "be", sample_type)
+        ind = _sinirda_etiketi(get_value_indicator(be_used, "be", sample_type), sinirda)
         src_help = "Hesaplanan değer" if be_source == "calculated" else "Cihaz değeri"
         st.metric("BE", f"{be_used:+.1f}", help=src_help)
         arrow_text = f"{ind['arrow']} " if ind['arrow'] else ""
```
