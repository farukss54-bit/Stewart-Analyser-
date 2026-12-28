# Başlık Güvencesi — Görev 4 Raporu: Kalıcı Önlem, Belgeler ve Son Denetim (2026-12-28)

Kapsam: yalnız Görev 4. Görev 1, 2 ve 3 bitmiş ve commit'lenmişti; onlara dokunulmadı.
`git commit`, `git push`, `git stash`, `git reset`, `git checkout` çalıştırılmadı.
Değişen dosyalar: `AGENTS.md`, `CHANGELOG.md`, bu rapor. `core.py` yalnız 4. adımdaki deneme için
geçici değişti, satır elle silindi ve commit'li haliyle birebir aynı kaldı.

## 1. Zemin

- `git branch --show-current` → `feature/venoz-mod`
- `git log -1 --format=%h` → `0db49c2`
- `git status --short` (başlangıç) → boş (çalışma klasörü temiz).
- `python -m pytest -q` (başlangıç) → `922 passed in 41.10s` (beklenen 922).
- `cd web && npm test` (başlangıç) → `Test Files  10 passed (10)` / `Tests  205 passed (205)` (beklenen 205).
- `C:/Users/faruk/AppData/Local/Temp/baslik-g0/` içinde `sayilar.py` (970 bayt) ve `once.txt`
  (165178 bayt, 1260 satır) vardı. İkisine dokunulmadı, silinmedi, yeniden üretilmedi; yalnız yeni
  `sonra.txt` bu klasöre yazıldı. Önce/sonra SHA-256:
  - `once.txt` → `d3385d18f440a7326ba4418bf5f14d5dec8fe20f02505df9849f01197cf3c41e`
  - `sayilar.py` → `48bddc6d655785ed496a0e2f1ddc2f50ef5900c6f80ecf72688b3b288b61778f`

## 2. `AGENTS.md` ve `CHANGELOG.md` diff çıktısı

Planın Görev 4, 1. adımındaki üç maddelik markdown bloğu kök `AGENTS.md`'de 9. bölümün
("Klinik hassasiyet") son maddesinin ("Klinik kararı sen veremezsin…") hemen altına, `---`
çizgisinden önce aynen eklendi. `docs/AGENTS.md`'ye dokunulmadı.

```diff
diff --git a/AGENTS.md b/AGENTS.md
index b14d1c1..0dbf43b 100644
--- a/AGENTS.md
+++ b/AGENTS.md
@@ -156,6 +156,11 @@ Bu bir tıbbi araçtır. Hesaplama mantığı klinik literatüre sadıktır:
   yanlış görünüyorsa): **kod olarak doğru olsa bile RAPORLA.** Tıbbi doğruluk,
   kodun kendi içinde tutarlı olmasından önce gelir.
 - Klinik kararı sen veremezsin. Veriyi sun, kararı Faruk'a bırak.
+- **Başlık kuralı:** Önemli bulgu (kalan anyon açığı ≥ 15, laktat > 4, "normal" başlıkta laktat > 2 ya da
+  venöz pCO₂ > 58) başlıktan düşmez. Bunu `core._baslik_guvencesi` sağlar, `tests/test_baslik_guvencesi.py`
+  komşu hastalarla sınar. Yeni başlık dalı bu fonksiyonu atlayamaz.
+- **Önce test:** Yeni eşik ya da başlıkta önce sınırın **iki yanındaki** hastanın testi yazılır ve kırıldığı görülür.
+- **Tekrar yok:** Yeni ekran metni eklenince o hasta `tests/test_ekran_tekrari.py`'deki `HASTALAR`'a eklenir.
 
 ---
 
diff --git a/CHANGELOG.md b/CHANGELOG.md
index 8d535a6..54d5e87 100644
--- a/CHANGELOG.md
+++ b/CHANGELOG.md
@@ -27,6 +27,18 @@
 - Bu değişiklik **arteriyel başlığı da değiştirir**; başlığın çıktığı hastalar, diğer başlıklar, notlar ve solunum
   satırı değişmez.
 
+### Başlık güvencesi ve sade metinler
+- Laktat (> 2 mmol/L) ya da anyon açığı (≥ 15) yüksekken başlık "Normal" demez, yüksek olanı söyler; pH normalken
+  geçerli gizli asidoz cümlesi kullanılır.
+- Venözde metabolik değerler normal, pCO₂ > 58 mmHg ise başlık "Metabolik bozukluk yok; venöz pCO₂ yüksek
+  (… mmHg)." olur.
+- Öteki başlıklarda, başlık söylemiyorsa sonuna "; anyon açığı da yüksek (…)" ve "; laktat da yüksek (…
+  mmol/L)" eklenir. Koşul, laktat düşüldükten sonra **kalan** anyon açığının ≥ 15 ve laktatın > 4 mmol/L
+  olmasıdır; parantezde kullanılan (albümin girildiyse düzeltilmiş) anyon açığı yazar. "kontrol edin." ya
+  da "doğrulayın." ile biten başlıklara ek yapılmaz.
+- Ekrandaki tekrarlar kaldırıldı; not ve uyarı metinleri sadeleşti (Streamlit ve web arayüzü). Bu değişiklik
+  **arteriyel başlıkları da değiştirir**; hesaplanan sayılar ve eşikler değişmez.
+
 ## [4.0.0] - 2026-12-27
 
 **Bu sürüm aynı hastayı 3.5.0'dan farklı yorumlayabilir.** Eşikler, başlıklar ve yorum notları değişti.
```

`## [4.0.0]` bölümüne ve sürüm numarasına dokunulmadı.

## 3. CHANGELOG maddelerinin dayanakları

### Madde 1 (K1)
- **Plan:** 1. bölüm K1 kararı (Onaylandı, Faruk, 2026-12-28); 3.1 madde 2 ilk alt madde:
  "pH normal ve (AG ≥ 15 ya da laktat > 2): bugünkü gizli asidoz cümlesi".
- **Kod (`core.py`):** `_baslik_guvencesi` satır 1308–1311: başlık `_BASLIK_GUVENCE_NORMALLERI`
  ("Normal asit-baz dengesi", "Normal metabolik durum", "Belirgin asit-baz bozukluğu yok", satır 1257–1259)
  ile başlıyorsa ve `ph_normal and (kullanilan_ag >= CDS_UNMEASURED_MODERATE or (lactate is not None and
  lactate > LACTATE_THRESHOLD))` ise `_gizli_asidoz_cumlesi(kullanilan_ag, kalan, lactate)` döner
  (satır 1262–1276). Sabitler: `AG_HIGH_THRESHOLD = 15.0` (`constants.py:283`),
  `CDS_UNMEASURED_MODERATE = AG_HIGH_THRESHOLD` (`constants.py:647`), `LACTATE_THRESHOLD = 2.0`
  (`constants.py:157`).
- **Not:** Metindeki "pH normalken geçerli gizli asidoz cümlesi kullanılır" ifadesi koddaki `ph_normal`
  koşulunu karşılar.

### Madde 2 (K2)
- **Plan:** 1. bölüm K2 kararı (Onaylandı, Faruk, 2026-12-28): "Metabolik değerler normal, venöz pCO₂ > 58:
  'Metabolik bozukluk yok; venöz pCO₂ yüksek (59 mmHg).'"; 3.1 madde 2 ikinci alt madde ("venöz ve
  pCO₂ > 58: K2 cümlesi"); 3.3 tablo son venöz satırı.
- **Kod (`core.py`):** `_baslik_guvencesi` satır 1312–1313: `venoz and pco2 >
  SAMPLE_RANGES["venous"].pco2[1]` (üst sınır 58.0, `constants.py:528`) ise
  `f"{_VENOZ_PCO2_BASLIGI} ({pco2:g} mmHg)."`; `_VENOZ_PCO2_BASLIGI = "Metabolik bozukluk yok; venöz pCO₂
  yüksek"` (`core.py:1254`). Bu dal yalnız başlık `_BASLIK_GUVENCE_NORMALLERI` ile başlıyorsa ve K1
  koşulu uymuyorsa çalışır (satır 1308–1313).

### Madde 3 (K4)
- **Plan:** 1. bölüm K4 kararı (Onaylandı, Faruk, 2026-12-28; "**Arteriyel de geçerlidir**"); 3.1 madde 3
  ("Değilse K4 ekleri, sırayla anyon açığı ve laktat, virgülle ayrılır."); 3.3 tablo venöz 7.44 ve 7.45,
  arteriyel 7.41 satırları.
- **Kod (`core.py`):** `_baslik_guvencesi` satır 1318–1326:
  - `kucuk = metin.lower()`; `"anyon" not in kucuk and kalan >= CDS_UNMEASURED_MODERATE` (15,
    `constants.py:647`/`283`) → `anyon açığı da yüksek ({kullanilan_ag:.1f})` (satır 1320–1321);
  - `lactate is not None and lactate > CDS_LACTATE_MARKED` (4.0, `constants.py:652`) `and "laktat" not in
    kucuk` → `laktat da yüksek ({lactate:g} mmol/L)` (satır 1322–1323);
  - ekler virgülle birleştirilip `f"{metin.removesuffix('.')}; {', '.join(ekler)}."` (satır 1326); ek
    yoksa metin değişmez (satır 1324–1325).
  - `kalan` = `_kalan_anyon_acigi(ag, ag_corrected, inp.lactate)` (`core.py:2474`); `kullanilan_ag` =
    `ag if ag_corrected is None else ag_corrected` (`core.py:2473`). Yani parantezdeki sayı, albümin
    girildiyse düzeltilmiş anyon açığıdır.
- **Not:** "kontrol edin." ya da "doğrulayın." ile biten başlıklara ek yapılmaz: satır 1306–1307
  `if metin.endswith(("kontrol edin.", "doğrulayın.")): return metin`. Arteriyel başlıklar da aynı
  fonksiyondan geçtiği için K4 arteriyelde de uygulanır (`analyze_stewart` çağrısı, `core.py:2499–2508`;
  `venoz` parametresi yalnız K2 dalında kullanılır).

### Madde 4 (K5)
- **Plan:** 1. bölüm K5 kararı (Onaylandı, Faruk, 2026-12-28; 3. bölümdeki metin değişiklikleri); 3.2
  metin tablosu; Görev 2 (Streamlit/core/constants) ve Görev 3 (web) adımları.
- **Kod / dayanak:**
  - `core.py:457`: `"SIG yorumlanmadı: "` (3.2);
  - `core.py:1826` `_olculmemis_anyon_notu`, `1883` `_hiperkloremi_notu`, `1970` `_venoz_solunum_notu`,
    `2009` `_basligi_yinelemeyen_notlar` (tekrar temizliği);
  - `constants.py:590` (`VENOUS_TEXTS["resp_short"]`), `615–616` (`SOFT_MESSAGES["missing_albumin"]`,
    `missing_lactate`), `683`/`701` (`anion_low_caveat`, `anion_moderate_caveat`), `726`
    (`chloride_mild`);
  - web arayüzü değişiklikleri Görev 3'te yapıldı (`web/app/lib/sonuc.ts`, `SonucEkrani.tsx`,
    `SidBolumu.tsx`, `TemelDegerler.tsx`); bu görevde web'e dokunulmadı.
- **Not:** "hesaplanan sayılar ve eşikler değişmez" ifadesinin kanıtı 4. bölümdeki `sayilar.py`
  karşılaştırmasıdır (1260 satır birebir aynı).

## 4. `sayilar.py` karşılaştırması

```
python -X utf8 C:/Users/faruk/AppData/Local/Temp/baslik-g0/sayilar.py . C:/Users/faruk/AppData/Local/Temp/baslik-g0/sonra.txt
wc -l → 1260 once.txt, 1260 sonra.txt
cmp once.txt sonra.txt → IDENTICAL (çıkış kodu 0)
```

- `once.txt` SHA-256: `d3385d18f440a7326ba4418bf5f14d5dec8fe20f02505df9849f01197cf3c41e`
- `sonra.txt` SHA-256: `d3385d18f440a7326ba4418bf5f14d5dec8fe20f02505df9849f01197cf3c41e`
- Sonuç: **aynı** (1260 satır, 165178 bayt). Hesaplanan sayılar değişmemiş.

## 5. 4. adım: test gerçekten koruyor mu

- **Önce `core.py` SHA-256:** `a8fba0c41b6188a352290315b7b7678a3d36732d5d6481ac04c8053a96441606`
- `_baslik_guvencesi`'nin docstring bitiminin (satır 1305) hemen ardına, ilk kod satırı olarak geçici
  `    return metin` eklendi.
- `python -m pytest -q tests/test_baslik_guvencesi.py` → **`15 failed, 4 passed in 11.68s`** (beklenen
  `15 failed, 4 passed`). Kırılan 15 test:

```
FAILED tests/test_baslik_guvencesi.py::test_onemli_bulgu_komsu_hastada_da_basliktan_dusmez[1.0-42.0-arterial]
FAILED tests/test_baslik_guvencesi.py::test_onemli_bulgu_komsu_hastada_da_basliktan_dusmez[1.0-42.0-venous]
FAILED tests/test_baslik_guvencesi.py::test_onemli_bulgu_komsu_hastada_da_basliktan_dusmez[6.0-42.0-arterial]
FAILED tests/test_baslik_guvencesi.py::test_onemli_bulgu_komsu_hastada_da_basliktan_dusmez[6.0-42.0-venous]
FAILED tests/test_baslik_guvencesi.py::test_onemli_bulgu_komsu_hastada_da_basliktan_dusmez[1.0-18.0-arterial]
FAILED tests/test_baslik_guvencesi.py::test_onemli_bulgu_komsu_hastada_da_basliktan_dusmez[1.0-18.0-venous]
FAILED tests/test_baslik_guvencesi.py::test_onemli_bulgu_komsu_hastada_da_basliktan_dusmez[3.0-25.0-arterial]
FAILED tests/test_baslik_guvencesi.py::test_onemli_bulgu_komsu_hastada_da_basliktan_dusmez[3.0-25.0-venous]
FAILED tests/test_baslik_guvencesi.py::test_onemli_bulgu_komsu_hastada_da_basliktan_dusmez[None-None-arterial]
FAILED tests/test_baslik_guvencesi.py::test_onemli_bulgu_komsu_hastada_da_basliktan_dusmez[None-None-venous]
FAILED tests/test_baslik_guvencesi.py::test_venoz_normal_basligi[7.33-57.7-136-97-6.9-41.0-pH ve BE normal, ancak laktat y\xfcksek (6.9 mmol/L); asidoz maskelenmi\u015f olabilir]
FAILED tests/test_baslik_guvencesi.py::test_venoz_normal_basligi[7.42-34.1-140-106-4.6-42.0-pH ve BE normal, ancak laktat y\xfcksek (4.6 mmol/L); asidoz maskelenmi\u015f olabilir]
FAILED tests/test_baslik_guvencesi.py::test_venoz_normal_basligi[7.31-59.0-140-102-1.0-42.0-Metabolik bozukluk yok; ven\xf6z pCO\u2082 y\xfcksek (59 mmHg).]
FAILED tests/test_baslik_guvencesi.py::test_normal_basligi_dusuk_anyon_acigini_gizlemez[40.0-Anyon a\xe7\u0131\u011f\u0131 d\xfc\u015f\xfck (1.0); Na, Cl ve alb\xfcmini do\u011frulay\u0131n.]
FAILED tests/test_baslik_guvencesi.py::test_normal_basligi_dusuk_anyon_acigini_gizlemez[None-Anyon a\xe7\u0131\u011f\u0131 d\xfc\u015f\xfck (0.5); Na ve Cl\u2019yi do\u011frulay\u0131n.]
```

- Yalnız eklenen satır elle silindi (`git checkout` kullanılmadı).
- **Sonra `core.py` SHA-256:** `a8fba0c41b6188a352290315b7b7678a3d36732d5d6481ac04c8053a96441606`
  (öncekiyle aynı).
- `git diff -- core.py` → boş çıktı (çıkış kodu 0).

## 6. Bitiş pytest sonucu

`python -m pytest -q` (4. adım geri alındıktan sonra):

```
922 passed in 42.90s
```

- Beklenen: 922 passed · Gerçek: 922 passed · Fark: 0.
- Web testleri (`npm test`) yalnız başlangıçta koşuldu (205 passed); bu görevde `web/` altında hiçbir
  dosya değişmediği için sonunda yeniden koşulmadı.

## 7. `git status --short` ve `git diff --stat`

Rapor dosyası yazılmadan hemen önce:

```
 M AGENTS.md
 M CHANGELOG.md
```

`git diff --stat`:

```
 AGENTS.md    |  5 +++++
 CHANGELOG.md | 12 ++++++++++++
 2 files changed, 17 insertions(+)
```

Rapor dosyası `docs/superpowers/reports/2026-12-28-baslik-gorev-4.md` yazıldıktan sonra `git status
--short`'a `?? docs/superpowers/reports/2026-12-28-baslik-gorev-4.md` satırı da eklenir (izin verilen
dosya). `git diff --stat` yeni/untracked rapor dosyasını göstermez.

`git diff --check` → çıktı yok, çıkış kodu 0. Satır sonu/kodlama (Python ile bayt düzeyinde):

- `AGENTS.md`: CRLF 0, LF 194, UTF-8 çözümlenebilir
- `CHANGELOG.md`: CRLF 0, LF 80, UTF-8 çözümlenebilir
- `core.py`: CRLF 0, LF 2740, UTF-8 çözümlenebilir (geçici satır geri alındıktan sonra da LF)

## 8. Sapma beyanı, emin olmadıklarım, bakmadıklarım

- **Plandan davranışsal sapma:** Yok. Görev 4'ün 1–5. adımları uygulandı; `AGENTS.md` bloğu plan
  kod bloğundan aynen eklendi; `CHANGELOG.md`'de K1, K2, K4, K5 maddeleri yazıldı; `sayilar.py`
  karşılaştırması aynı; geçici `return metin` denemesi beklendiği gibi 15 hata verdi ve geri alındı;
  commit atılmadı.
- **Uygulama notu (sapma değil, biçim):** Prompt "dört madde" istediği için bölüm tam dört madde
  tutuldu; "kontrol edin." / "doğrulayın." cümlesi K4 maddesine, "**arteriyel başlıkları da
  değiştirir**; hesaplanan sayılar ve eşikler değişmez" cümlesi K5 maddesine aynı madde içinde
  yazıldı. `AGENTS.md`'de üç madde, listedeki öteki maddelerle aynı biçimde (arada boş satır
  olmadan) son maddenin hemen altına eklendi; `---` çizgisi korundu.
- **Emin olmadıklarım:** Yok.
- **Bakmadıklarım / yapmadıklarım:**
  - Web arayüzüne ve Streamlit ekranına gözle bakılmadı (**bakılmadı**); bu görevde UI kodu
    değişmedi. Web testleri yalnız zemin doğrulamasında koşuldu.
  - `docs/AGENTS.md`, plan dosyası, `core.py` (kalıcı olarak), testler, `web/` ve öteki dosyalar
    değiştirilmedi.
  - Commit/push/stash/reset/checkout yapılmadı; değişiklikler çalışma klasöründe bırakıldı.
