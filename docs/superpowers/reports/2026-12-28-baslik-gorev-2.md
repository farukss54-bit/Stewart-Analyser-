# Başlık Güvencesi — Görev 2 Raporu: Tekrarlar ve İfadeler (2026-12-28)

Kapsam: yalnız Görev 2. Görev 3'e geçilmedi, commit/push/stash/reset/checkout yapılmadı.
Plandaki 1–12. adımlar sırayla uygulandı.

## 1. Zemin

- `git branch --show-current` → `feature/venoz-mod`
- `git log --oneline -3` → son commit `9f821e7 feat: başlık güvencesi, önemli bulgu başlıktan düşmez`
  (Görev 1 commit'lenmiş; prompt zemin koşulu (b)).
- `git status --short` (başlangıç) → boş (çalışma klasörü temiz).
- `python -m pytest -q` (başlangıç) → `883 passed in 34.13s` (beklenen 883).
- Küçük not: `docs/superpowers/plans/2026-12-28-baslik-guvencesi.md` başlangıçta okundu; promptta
  anılan "2. bölüm DOKUNMA listesi" ile birlikte uygulandı.
- Prompt gereği işe başlamadan önce yedekler alındı:
  `C:/Users/faruk/AppData/Local/Temp/baslik-g2/core.py` ve
  `C:/Users/faruk/AppData/Local/Temp/baslik-g2/tests/test_headline.py`.
  `C:/Users/faruk/AppData/Local/Temp/baslik-g0` klasörüne dokunulmadı (çağrı betiği yalnız `once.txt`'i okudu).

## 2. Yeni testin kırıldığını gösteren çıktı (kod yazmadan önce)

`tests/test_ekran_tekrari.py` plandaki kodla aynen oluşturuldu, hiçbir kod değişikliği yapılmadan
koşuldu: `python -m pytest -q tests/test_ekran_tekrari.py`

```
FAILED tests/test_ekran_tekrari.py::test_ayni_cumle_iki_kez_yazilmaz[ven\xf6z hiperkapni-quick]
FAILED tests/test_ekran_tekrari.py::test_ayni_cumle_iki_kez_yazilmaz[ven\xf6z hiperkapni-advanced]
FAILED tests/test_ekran_tekrari.py::test_ayni_cumle_iki_kez_yazilmaz[ven\xf6z pCO\u2082 y\xfcksek-quick]
FAILED tests/test_ekran_tekrari.py::test_ayni_cumle_iki_kez_yazilmaz[ven\xf6z pCO\u2082 y\xfcksek-advanced]
FAILED tests/test_ekran_tekrari.py::test_arteriyel_gaz_istegi_bir_kez_yazilir[ven\xf6z hiperkapni]
FAILED tests/test_ekran_tekrari.py::test_arteriyel_gaz_istegi_bir_kez_yazilir[ven\xf6z hiperventilasyon]
FAILED tests/test_ekran_tekrari.py::test_arteriyel_gaz_istegi_bir_kez_yazilir[ven\xf6z ayr\u0131lamayan]
FAILED tests/test_ekran_tekrari.py::test_arteriyel_gaz_istegi_bir_kez_yazilir[ven\xf6z pCO\u2082 y\xfcksek]
FAILED tests/test_ekran_tekrari.py::test_uyusmayan_be_solunum_yorumu_yazdirmaz
9 failed, 31 passed in 0.70s
```

Beklenen `9 failed, 31 passed` ile birebir aynı. Planın "mutlaka kırılmalı" dediği
`venöz hiperkapni` ve `test_uyusmayan_be_solunum_yorumu_yazdirmaz` dahil. Test toplamı 40
(32 + 4 + 2 + 1 + 1).

## 3. Eski testler güncellenmeden önceki tam koşu

Kod değişiklikleri uygulandıktan sonra, eski testlere dokunmadan `python -m pytest -q` koşuldu:

```
FAILED tests/test_cds_notlari.py::TestOlculmemisAnyon::test_az_kademede_neden_listesi_yok
FAILED tests/test_cds_notlari.py::TestOlculmemisAnyon::test_laktat_girilmediyse_soylenir_ve_laktik_nedenler_eklenir
FAILED tests/test_cds_notlari.py::TestOlculmemisAnyon::test_albumin_girilmediyse_soylenir
FAILED tests/test_cds_notlari.py::TestHiperkloremi::test_hafifte_neden_listesi_yok
FAILED tests/test_headline.py::TestQuickModeSidWarning::test_quick_mode_uses_the_friendly_sentence
FAILED tests/test_headline.py::TestQuickModeSidWarning::test_only_the_missing_ions_are_named
FAILED tests/test_venoz_kurallar.py::test_pco2_satiri[58.1-y\xfcksek]
FAILED tests/test_venoz_kurallar.py::test_not_kategorileri[V14]
FAILED tests/test_venoz_kurallar.py::test_venoz_solunum_notu_ilk_uyan_tektir
9 failed, 914 passed in 42.87s
```

Kırılan 9 test, promptun 12. maddesinde ve planın 5. bölüm "2" satırlarında yazılı olanların
tamamıdır; başka eski test kırılmadı. (914 = 883 + 40 yeni − 9 kırık.)

## 4. Dosya dosya değişiklikler ve nedenleri

### `constants.py`

- 3.2 tablosundaki metin değişiklikleri (harfi harfine):
  - `CDS_NOTES["chloride_mild"]` → `"Klor, sodyuma göre fazla; asidoza hafif katkısı var."`
  - `CDS_NOTES["anion_low_caveat"]` → `"Bu anyon açığı toksik alkolü dışlamaz."`
  - `CDS_NOTES["anion_moderate_caveat"]` → `"Bu anyon açığı toksik alkolü ve salisilatı dışlamaz."`
  - `SOFT_MESSAGES["missing_albumin"]` → `"Albümin girilmedi; düşükse anyon açığı olduğundan küçük görünür."`
  - `SOFT_MESSAGES["missing_lactate"]` → `"Laktat girilmedi; laktat etkisi değerlendirilemedi."`
- `VENOUS_TEXTS["resp_short"] = "Kompanzasyon yorumlanmaz."` eklendi (3.2, adım 6).
- `CDS_NOTES["albumin_missing"]` ve `CDS_NOTES["lactate_missing"]` silindi (adım 4).
- `VENOUS_TEXTS["note_high_pco2"]` ve `VENOUS_TEXTS["note_high_pco2_line"]` silindi (adım 8).
- `CDS_NOTES["chloride_na_low"]` **silinmedi**; yalnız `chloride_mild` dalında eklenmez oldu (adım 3;
  düzenleme `core._hiperkloremi_notu` içinde).
- `CDS_NOTES["anion_causes_no_lactate"]` ve `SOFT_MESSAGES["sid_approximate"]` aynen kaldı.
- `SAMPLE_CASES`, eşikler, formüller değişmedi.

### `core.py`

- `assess_sig_reliability`: mesajın başı `"SIG kategorik olarak yorumlanmadı: "` →
  `"SIG yorumlanmadı: "` (3.2).
- Kullanılmayan `_IYON_ADI` sözlüğü (ve yorumu) silindi. `_ve_ile_birlestir` başka iki yerde
  (`assess_sig_reliability`, `sid_approximate` uyarısı) kullanıldığı için kaldı (adım 5).
- `_olculmemis_anyon_notu`: `albumin_missing` ve `lactate_missing` satırları artık yazılmıyor;
  `anion_low_caveat` tek satır; belirgin/orta kademede `satirlar = []` ile başlanıp eskisi gibi
  dolduruluyor. `anion_causes_no_lactate` laktat girilmediyse eklenmeye devam ediyor (adım 4).
  Albümin satırı kalkınca kullanılmaz kalan `albumin_gl` parametresi fonksiyondan çıkarıldı ve tek
  çağrı yeri `generate_cds_notes` güncellendi (bkz. bölüm 9, uygulama notu).
- `_hiperkloremi_notu`: `na < CDS_NA_LOW` iken `chloride_na_low` eklemesi `else` (belirgin
  hiperkloremi) dalına taşındı; `chloride_mild` dalında artık eklenmiyor (adım 3).
- `_venoz_solunum_notu`: son dal (`pco2 > 58` → `note_high_pco2` / `note_high_pco2_line`) kaldırıldı;
  fonksiyon artık `None` döner (adım 8).
- `_BASLIK_NOT_TEKRARI`: üç çift eklendi (adım 7):
  `("Asidemi metabolik olarak", "Hiperkapni olabilir")`,
  `("Asidemi ve yüksek anyon açığı", "Hiperkapni olabilir")`,
  `("Alkalemi metabolik olarak", "Hiperventilasyon olabilir")`.
  `("Alkalemi ve yüksek anyon açığı", ...)` bilinçli olarak **eklenmedi** (4. bölüm, 2).
- `_basligi_yinelemeyen_notlar`: başlık `"Baz fazlası ve yüksek venöz pCO₂"` ile başlıyorsa (R6)
  `category == "venoz_solunum"` notu listeden çıkarılıyor; R6'da bu not hiç kalmıyor (adım 7).
  Diğer üç eşleşmede notun yalnız ana cümlesi boşalıp neden satırları kalıyor (mevcut davranış).
- `analyze_stewart` hızlı mod uyarısı: `if mode == "quick": ... warnings.append(...Gelişmiş mod gerekir.)`
  bloğu kaldırıldı; `flags.append("SID_FULL_APPROXIMATE")` ve
  `log_calculation_warning("sid_full_approximate", ...)` kaldı (adım 5). Boş if bloğu bırakılmadı;
  kalan bloğun yorumu yeni davranışı anlatacak şekilde güncellendi.
- `analyze_stewart`, `_baslik_guvencesi`'nden hemen sonra (güncel başlığa bakarak):
  - Adım 6: örnek venöz, `comp_code` R4 (`VENOUS_ACIDEMIA`) / R5 (`VENOUS_ALKALEMIA`) / R6
    (`VENOUS_AMBIGUOUS`) **ve** `"arteriyel gaz" in headline.dominant_mechanism.lower()` ise
    `headline.respiratory_status` ve `mechanism_analysis.respiratory_status` birlikte
    `VENOUS_TEXTS["resp_short"]` ("Kompanzasyon yorumlanmaz.") yapılıyor. Öteki hastalarda satır aynen
    kalıyor.
  - Adım 9: `be_uyusmuyor and headline.dominant_mechanism.endswith("kontrol edin.")` ise iki alan
    birden `""` yapılıyor.
- `_baslik_guvencesi`, `_gizli_asidoz`, formüller, eşikler, `generate_headline` dalları/sıraları
  değişmedi.

### `ui_components.py`

- `render_headline` içindeki yeşil simge koşulu (adım 10):
  `elif "normal" in dominant_lower or "yok" in dominant_lower:` →
  `elif dominant_lower.startswith(("normal", "belirgin asit-baz bozukluğu yok")):`.
  Asidoz (🔴) ve alkaloz (🔵) denetimleri aynı sırada ve değişmedi. Böylece
  "Metabolik bozukluk yok; venöz pCO₂ yüksek…" başlığı artık yeşil almıyor (⚪).

### `tests/test_ekran_tekrari.py` (yeni)

- Plandaki test dosyası harfi harfine kopyalandı (40 test). Hiçbir beklenti koda uydurulmadı.

### `tests/test_headline.py`, `tests/test_cds_notlari.py`, `tests/test_venoz_kurallar.py`

- Yalnız 5. bölümün "2" satırlarındaki testler değişti (bkz. bölüm 6).

### Değişmeyenler

- `web/` hiç değişmedi; Görev 3 dosyalarına dokunulmadı. `tests/test_baslik_guvencesi.py`,
  `docs/` (plan ve Görev 1 raporu), `CHANGELOG.md`, `.github/` değişmedi.
- Görev 1 işi (`_baslik_guvencesi`, `_gizli_asidoz_cumlesi`, `test_baslik_guvencesi.py`) değişmedi.

## 5. Silinen/değişen anahtar ve adlar için arama sonuçları

Değişiklik öncesi (Grep, depo geneli):

- `_IYON_ADI` → `core.py:1224` tanım, `core.py:2385` kullanım (başka yer yok).
- `"albumin_missing"` → `constants.py:704` tanım, `core.py:1834` kullanım.
- `"lactate_missing"` → `constants.py:705` tanım, `core.py:1847` kullanım; ayrıca durum kodu olarak
  `core.py:380` (`return None, "lactate_missing"`), `tests/test_core.py:60`,
  `web/app/lib/sonucGelismis.test.ts:65` (`sid_basic_status` fikstürü).
- `"note_high_pco2"` / `"note_high_pco2_line"` → `constants.py:605-606` tanım, `core.py:2002-2003`
  kullanım.
- Eski metinler: `"Klor yüksekliği asidoza hafif katkıda bulunuyor."` (`constants.py:729`,
  `tests/test_cds_notlari.py:154`), `"Toksik alkol alımı şüphesi varsa bu değer dışlamaz."`
  (`constants.py:684`, `tests/test_cds_notlari.py:45`), `"Toksik alkol ya da salisilat alımı şüphesi
  varsa bu değer dışlamaz."` (`constants.py:702`), `"SIG kategorik olarak yorumlanmadı: "`
  (`core.py:457`, ayrıca web `sonuc.ts:428`), `"Gelişmiş mod gerekir"` (`core.py:2387`,
  `tests/test_headline.py:173,180,186`, web `sonuc.ts:428`, `sonuc.test.ts:46,294`).

Değişiklik sonrası `*.py` araması:

```
core.py:380:        return None, "lactate_missing"
tests\test_core.py:60:        assert status == "lactate_missing"
```

- Silinen `CDS_NOTES["albumin_missing"]`, `CDS_NOTES["lactate_missing"]`, `note_high_pco2`,
  `note_high_pco2_line` ve `_IYON_ADI` için Python kodunda başka referans yok.
- Kalan iki `"lactate_missing"` kaydı **durum kodudur** (prompt m. 4): dokunulmadı.
  Web'deki `sonucGelismis.test.ts:65` de aynı durum kodunun fikstürüdür.
- `_ve_ile_birlestir` kaldı ve iki yerde kullanılıyor (`assess_sig_reliability` ve
  `sid_approximate` yumuşak uyarısı).
- `chloride_na_low` anahtarı `constants.py:736`'da duruyor; `core._hiperkloremi_notu`'nun yalnız
  belirgin dalında ekleniyor; `tests/test_cds_notlari.py:174` ve yeni `test_ekran_tekrari.py`
  davranışı koruyor.
- `Gelişmiş mod gerekir` Python'da yalnız `tests/test_headline.py:186`'daki negatif assert'te
  (`assert not any("Gelişmiş mod gerekir" in w for w in out.warnings)`) kaldı; plan bu üçüncü testi
  değiştirmiyordu, dokunulmadı.

`web/` içindeki eski metinler (Görev 3'te değişecek; bu görevde dokunulmadı):

- `web/app/lib/sonuc.ts:428`:
  `const AYRINTI_UYARILARI = ["Gelişmiş mod gerekir", "Tam ve etkin SID", "SIG kategorik olarak"];`
- `web/app/lib/sonuc.test.ts:46`:
  `warnings: ["K⁺, Ca²⁺ ve Mg²⁺ girilmedi; ileri analiz için Gelişmiş mod gerekir."]`
- `web/app/lib/sonuc.test.ts:294`:
  `const mod = "K⁺, Ca²⁺ ve Mg²⁺ girilmedi; ileri analiz için Gelişmiş mod gerekir.";`

## 6. Değişen eski testler: eski → yeni beklentiler

1. `tests/test_headline.py::TestQuickModeSidWarning::test_quick_mode_uses_the_friendly_sentence`
   - Eski: `"K⁺, Ca²⁺ ve Mg²⁺ girilmedi; ileri analiz için Gelişmiş mod gerekir." in out.warnings`
   - Yeni: `assert out.warnings == []` (diğer iki assert aynen kaldı).
2. `tests/test_headline.py::TestQuickModeSidWarning::test_only_the_missing_ions_are_named`
   - Eski: `"Ca²⁺ ve Mg²⁺ girilmedi; ileri analiz için Gelişmiş mod gerekir." in out.warnings`
   - Yeni: `assert out.warnings == []`.
3. `tests/test_cds_notlari.py::TestOlculmemisAnyon::test_az_kademede_neden_listesi_yok`
   - Eski satır: `["Toksik alkol alımı şüphesi varsa bu değer dışlamaz."]`
   - Yeni satır: `["Bu anyon açığı toksik alkolü dışlamaz."]` (ana cümle aynı kaldı).
4. `tests/test_cds_notlari.py::TestHiperkloremi::test_hafifte_neden_listesi_yok`
   - Eski not: `"Klor yüksekliği asidoza hafif katkıda bulunuyor."`
   - Yeni not: `"Klor, sodyuma göre fazla; asidoza hafif katkısı var."` (`n.lines == []` aynı kaldı).
5. `tests/test_cds_notlari.py::TestOlculmemisAnyon::test_laktat_girilmediyse_soylenir_ve_laktik_nedenler_eklenir`
   - Eski: `"Laktat girilmedi; …"` satırı `n.lines` içinde aranıyordu.
   - Yeni: `"Laktat girilmedi; laktat etkisi değerlendirilemedi."` `out.soft_warnings` içinde aranıyor;
     ek olarak `n.lines` içinde `"Laktat girilmedi;"` ile başlayan satır olmadığı da denetleniyor
     ("cümle notta değil" beklentisini sıkılaştıran ek assert). Öteki iki satır assert'i aynen kaldı.
6. `tests/test_cds_notlari.py::TestOlculmemisAnyon::test_albumin_girilmediyse_soylenir`
   - Eski: `"Albümin girilmedi; düşükse anyon açığı olduğundan küçük görünür."` `n.lines` içinde aranıyordu.
   - Yeni: aynı cümle `out.soft_warnings` içinde aranıyor; ek olarak `n.lines` içinde
     `"Albümin girilmedi;"` ile başlayan satır olmadığı denetleniyor.
7. `tests/test_venoz_kurallar.py::test_pco2_satiri`
   - Eski parametreler: `[(45, "olasılığı düşük"), (45.1, "dışlanamaz"), (58, "dışlanamaz"), (58.1, "yüksek")]`
   - Yeni: `(58.1, "yüksek")` satırı çıkarıldı (plan 5. bölüm; test sayısı 1 azalır). Kalan üç satır aynı.
8. `tests/test_venoz_kurallar.py::test_not_kategorileri[V14]`
   - Eski beklenti: `["venoz_solunum"]`
   - Yeni beklenti: `[]`.
9. `tests/test_venoz_kurallar.py::test_venoz_solunum_notu_ilk_uyan_tektir` →
   `test_r6_basligi_notu_gereksiz_kilar`
   - Eski: `venoz(7.33, 70, na=140, cl=94)` için `venoz_solunum` notunun 1 adet olduğu ve notun
     `"Baz fazlası kronik hiperkapninin kompanzasyonu da olabilir."` olduğu.
   - Yeni: aynı hastada başlıkta `"arteriyel gaz alınmalı"` geçtiği,
     `out.headline.respiratory_status == "Kompanzasyon yorumlanmaz."`,
     `out.mechanism_analysis.respiratory_status == "Kompanzasyon yorumlanmaz."` (iki alanın birlikte
     değiştiğini denetleyen ek assert) ve `out.cds_notes == []` (not listesi boş).

## 7. Bitiş doğrulaması

- `python -m pytest -q tests/test_ekran_tekrari.py` (kod değişikliklerinden sonra) → `40 passed in 0.49s`.
- `python -m pytest -q` (tüm değişikliklerden sonra):

```
922 passed in 51.09s
```

- Beklenen: 922 passed · Gerçek: 922 passed · Fark: 0.
  (883 + 40 yeni test − `test_pco2_satiri`'nden çıkan 1 satır = 922; bu azalma planda onaylıdır.)
- `sayilar.py` karşılaştırması:

```
python -X utf8 C:/Users/faruk/AppData/Local/Temp/baslik-g0/sayilar.py . C:/Users/faruk/AppData/Local/Temp/baslik-g2/sonra2.txt
cmp -s once.txt sonra2.txt → IDENTICAL
wc -l → 1260 once.txt, 1260 sonra2.txt
```

  `once.txt` ile `sonra2.txt` birebir aynı (hesaplanan sayılar değişmedi).
- `git diff --check` → çıktı yok, çıkış kodu 0.
- Satır sonu/kodlama (Python ile bayt düzeyinde): `core.py`, `constants.py`, `ui_components.py`,
  `tests/test_ekran_tekrari.py`, `tests/test_headline.py`, `tests/test_cds_notlari.py`,
  `tests/test_venoz_kurallar.py` → hepsinde CRLF 0, UTF-8 çözümlenebilir.

## 8. `git status --short` ve `git diff --stat`

`git status --short` (bu rapor dosyası yazılmadan hemen önce):

```
 M constants.py
 M core.py
 M tests/test_cds_notlari.py
 M tests/test_headline.py
 M tests/test_venoz_kurallar.py
 M ui_components.py
?? tests/test_ekran_tekrari.py
```

(Rapor dosyası `docs/superpowers/reports/2026-12-28-baslik-gorev-2.md` yazıldıktan sonra
`?? docs/superpowers/reports/2026-12-28-baslik-gorev-2.md` satırı da eklenir; izin verilen dosya.)

`git diff --stat` (izlenen dosyalar; yeni test untracked olduğu için diff'te görünmez):

```
 constants.py                 | 17 +++++++--------
 core.py                      | 50 ++++++++++++++++++++++---------------------
 tests/test_cds_notlari.py    | 16 ++++++++------
 tests/test_headline.py       |  4 ++--
 tests/test_venoz_kurallar.py | 14 +++++++------
 ui_components.py             |  2 +-
 6 files changed, 54 insertions(+), 49 deletions(-)
```

## 9. Sapma beyanı, emin olmadıklarım, bakmadıklarım

- **Plandan davranışsal sapma:** Yok. 1–12. adımlar uygulandı; 3.2 metinleri harfi harfine;
  DOKUNMA listesine uyuldu; formüller/eşikler/`assess_compensation`/`generate_headline` dalları/
  `_gizli_asidoz` koşulu/"Kaçırılmaması gereken" satırları/Görev 1 işi değişmedi.
- **Uygulama notları (sapma değil, diff'te görünür):**
  - `_olculmemis_anyon_notu`'nun `albumin_gl` parametresi kaldırıldı: albümin satırı artık yazılmadığı
    için parametre kullanılmaz kalıyordu; tek çağrı yeri `generate_cds_notes` güncellendi.
  - `_basligi_yinelemeyen_notlar` docstring'ine R6 davranışını açıklayan bir cümle eklendi;
    `resp_short` sabitinin üstüne açıklama yorumu eklendi; hızlı mod uyarısı kalkınca
    `analyze_stewart`'taki kalan yorum yeni davranışı anlatacak şekilde güncellendi.
  - Adım 7'deki "R6'da `venoz_solunum` notu hiç yazılmaz" kuralı, üretimden sonra
    `_basligi_yinelemeyen_notlar` içinde bu kategorinin listeden çıkarılmasıyla uygulandı
    (çıktıda R6'da not hiç yok; V14 `cds_notes == []`).
  - Güncellenen iki CDS testine "notta değil" beklentisini sıkılaştıran birer negatif assert, yeni
    R6 testine `mechanism_analysis.respiratory_status` kontrolü eklendi (bölüm 6'da açık yazıldı).
- **Emin olmadıklarım:** Yok. `render_headline` yeşil simge koşulunda "başlayan" ifadesi
  `startswith(("normal", "belirgin asit-baz bozukluğu yok"))` olarak küçük harfli başlık üzerinde
  uygulandı; şartnamedeki gibi.
- **Bakmadıklarım / yapmadıklarım:**
  - Streamlit ekranına gözle bakılmadı (**bakılmadı**). Yeşil simge değişikliği kod düzeyinde
    yapıldı; mevcut testlerde `render_headline`/simge için test yok (Grep: eşleşme yok), tam takım
    yalnız çökme olmadığını doğruladı; görsel kontrol yapılmadı.
  - `web/` arayüzü değiştirilmedi, web testleri (`npm test`) bu görevde koşulmadı; Görev 3 yapılmadı.
  - Görev 4 (belgeler, `CHANGELOG.md`, `AGENTS.md` kalıcı önlem, `sonra.txt`, geçici `return metin`
    denemesi) yapılmadı.
  - Commit/push/stash/reset/checkout yapılmadı; değişiklikler çalışma klasöründe bırakıldı.
