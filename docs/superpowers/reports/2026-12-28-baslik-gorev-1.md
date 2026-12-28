# Başlık Güvencesi — Görev 0 ve Görev 1 Raporu (2026-12-28)

Kapsam: yalnız Görev 0 (zemin) ve Görev 1 (başlık güvencesi). Görev 2'ye geçilmedi,
commit/push yapılmadı.

## 1. Zemin (Görev 0)

- `git branch --show-current` → `feature/venoz-mod`
- `git log -1 --format=%h` → `c9df24a`
- `git status --short` (başlangıç):

```
?? docs/superpowers/plans/2026-12-28-baslik-guvencesi.md
```

- `python -m pytest -q` (başlangıç) → `864 passed in 55.54s` (beklenen 864)
- `web/` içinde `npm test` → `Test Files  9 passed (9)`, `Tests  196 passed (196)` (beklenen 196)
- Plandaki `sayilar.py` betiği aynen `C:/Users/faruk/AppData/Local/Temp/baslik-g0/sayilar.py`
  dosyasına kaydedildi ve depo kökünden çalıştırıldı:

```
python -X utf8 C:/Users/faruk/AppData/Local/Temp/baslik-g0/sayilar.py . C:/Users/faruk/AppData/Local/Temp/baslik-g0/once.txt
wc -l → 1260 C:/Users/faruk/AppData/Local/Temp/baslik-g0/once.txt
```

  `once.txt` 1260 satır (beklenen 1260). Klasör silinmedi; Görev 4 için yerinde duruyor.
  Betik çalıştırıldığında `core.py` henüz değiştirilmemişti.

## 2. Yeni testin kırıldığını gösteren çıktı (kod yazmadan önce)

`tests/test_baslik_guvencesi.py` plandan aynen kopyalandı ve hiçbir kod değişikliği
yapılmadan koşuldu:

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
FAILED tests/test_baslik_guvencesi.py::test_venoz_normal_basligi[7.33-57.7-136-97-6.9-41.0-pH ve BE normal, ancak laktat yüksek (6.9 mmol/L); asidoz maskelenmiş olabilir]
FAILED tests/test_baslik_guvencesi.py::test_venoz_normal_basligi[7.42-34.1-140-106-4.6-42.0-pH ve BE normal, ancak laktat yüksek (4.6 mmol/L); asidoz maskelenmiş olabilir]
FAILED tests/test_baslik_guvencesi.py::test_venoz_normal_basligi[7.31-59.0-140-102-1.0-42.0-Metabolik bozukluk yok; venöz pCO₂ yüksek (59 mmHg).]
FAILED tests/test_baslik_guvencesi.py::test_normal_basligi_dusuk_anyon_acigini_gizlemez[40.0-Anyon açığı düşük (1.0); Na, Cl ve albümini doğrulayın.]
FAILED tests/test_baslik_guvencesi.py::test_normal_basligi_dusuk_anyon_acigini_gizlemez[None-Anyon açığı düşük (0.5); Na ve Cl’yi doğrulayın.]
15 failed, 4 passed in 16.69s
```

15 failed, 4 passed (beklenen 15 failed, 4 passed). Geçen 4: `test_venoz_normal_basligi`
içindeki üç doğru hasta (7.33/56.7, 7.36/48, 7.36/46) ve `test_gercek_normal_arteriyel_degismez`.

## 3. Eski testler güncellenmeden önce tam koşu

Kod değişiklikleri uygulandıktan sonra, eski testlere dokunmadan önce tam takım koşuldu:

```
FAILED tests/test_denetim_basliklari.py::TestIkiAsidozBirlikte::test_metabolik_asidozda_pco2_45_ustundeyse[girdi2]
FAILED tests/test_denetim_basliklari.py::TestIkiAsidozBirlikte::test_metabolik_asidozda_pco2_45_ustundeyse[girdi3]
FAILED tests/test_headline.py::TestLargestShareIsTheResidual::test_missing_lactate_names_the_missing_value_instead_of_unmeasured_anions
FAILED tests/test_primer_bozukluk.py::TestNormalPhNormalBeAnormalPco2::test_hipokapni_akut_respiratuvar_alkaloz
4 failed, 879 passed in 91.54s (0:01:31)
```

Beklenen 4 hata (plan 5. bölüm "1" satırları; `test_metabolik_asidozda_pco2_45_ustundeyse`
iki girdide kırıldı). Başka eski test kırılmadı.

## 4. Dosya dosya değişiklikler ve nedenleri

### `core.py`

- `_VENOZ_PCO2_BASLIGI = "Metabolik bozukluk yok; venöz pCO₂ yüksek"` ve
  `_BASLIK_GUVENCE_NORMALLERI` ("Normal asit-baz dengesi", "Normal metabolik durum",
  "Belirgin asit-baz bozukluğu yok") eklendi (plan 3.1, K1/K2).
- `_anyon_acigi_basligi` içindeki cümle seçimi **aynen** yeni
  `_gizli_asidoz_cumlesi(kullanilan_ag, kalan, lactate)` fonksiyonuna taşındı; `_anyon_acigi_basligi`
  artık yalnız `_gizli_asidoz` doğruysa bu fonksiyonu çağırıyor. Üretilen cümleler harfi harfine
  aynı (metinler ve koşullar değişmedi).
- `_baslik_guvencesi(metin, *, ph_normal, pco2, venoz, kullanilan_ag, kalan, lactate, albumin_girildi)`
  eklendi; plan 3.1 sırası birebir:
  1. "kontrol edin." / "doğrulayın." ile biten başlık aynen döner.
  2. Başlık üç "Normal" önekinden biriyle başlıyorsa ilk uyan: (a) pH normal ve (AG ≥ 15 ya da
     laktat > 2) → `_gizli_asidoz_cumlesi`; (b) venöz ve pCO₂ > `SAMPLE_RANGES["venous"].pco2[1]` →
     `f"{_VENOZ_PCO2_BASLIGI} ({pco2:g} mmHg)."`; (c) AG < `CDS_AG_LOW` → albümin girildiyse
     "… Na, Cl ve albümini doğrulayın.", girilmediyse "… Na ve Cl’yi doğrulayın." (kıvrık kesme
     işareti plandaki gibi; eski düz kesmeli metinlere dokunulmadı). Hiçbiri uymazsa akış devam eder.
  3. K4 ekleri: metin küçük harfte "anyon" içermiyor ve kalan AG ≥ `CDS_UNMEASURED_MODERATE` →
     `anyon açığı da yüksek ({kullanilan_ag:.1f})`; laktat > `CDS_LACTATE_MARKED` ve metin
     "laktat" içermiyor → `laktat da yüksek ({lactate:g} mmol/L)`; virgülle sırayla eklenir, biçim
     `f"{metin.removesuffix('.')}; {', '.join(ekler)}."`. Laktat None olabilir.
- `_basligi_yinelemeyen_notlar`: başlık "Anyon açığı düşük" ile başlıyorsa `dusuk_anyon` notunun
  ana cümlesi boşaltılıyor, yalnız `CDS_NOTES["ag_low_causes"]` satırı kalıyor (plan adım 7).
- `analyze_stewart`: `headline = generate_headline(...)` çağrısından hemen sonra
  `headline.dominant_mechanism` tek yerden `_baslik_guvencesi`'nden geçiriliyor; `ph_normal` örnek
  türünün kendi aralığından (`aralik.ph`), `kullanilan_ag` düzeltilmişse düzeltilmiş AG'den geliyor.
  `baslik_normal` bundan sonra güncel başlıktan hesaplanıyor ve `_VENOZ_PCO2_BASLIGI` ile başlayan
  başlığı da kapsıyor; `kontrol_gerekli` "doğrulayın." ile biten başlıkta da doğru oluyor (bu
  koşul `na_cl_suphesi or gaz_suphesi or kullanilan_ag < 0` ile birlikte; "kontrol edin."
  başlıklarının hepsi zaten bu koşullardan biriyle ya da `be_uyusmuyor` ile yakalanıyordu).

### `tests/test_baslik_guvencesi.py` (yeni)

Plandaki dosya aynen kopyalandı (19 test: 10 komşu hasta + 6 venöz normal + 2 düşük AG + 1 gerçek
normal). Hiçbir beklenti koda uydurulmadı.

### `tests/test_denetim_basliklari.py`, `tests/test_primer_bozukluk.py`, `tests/test_headline.py`

Yalnız 5. bölümün "1" satırlarındaki üç test fonksiyonu değişti (bkz. bölüm 5).

## 5. Değişen eski testler: eski → yeni beklentiler

1. `tests/test_denetim_basliklari.py::TestIkiAsidozBirlikte::test_metabolik_asidozda_pco2_45_ustundeyse`
   - Eski: dört girdinin hepsinde tam eşitlik `assert _baslik(**girdi) == IKI_ASIDOZ`
     (`"Respiratuvar asidoz ve metabolik asidoz birlikte."`).
   - Yeni: `@pytest.mark.parametrize("girdi,beklenen", ...)` ile tam eşitlik korundu:
     - girdi 1 (pH 7.08): `IKI_ASIDOZ` (aynı)
     - girdi 2 (pH 7.05): `IKI_ASIDOZ` (aynı)
     - girdi 3 (pH 7.22): `"Respiratuvar asidoz ve metabolik asidoz birlikte; laktat da yüksek (6.9 mmol/L)."`
     - girdi 4 (pH 7.27): `"Respiratuvar asidoz ve metabolik asidoz birlikte; anyon açığı da yüksek (16.9)."`
2. `tests/test_primer_bozukluk.py::TestNormalPhNormalBeAnormalPco2::test_hipokapni_akut_respiratuvar_alkaloz`
   - Eski: `"Primer respiratuvar alkaloz ile uyumlu (akut)"`
   - Yeni: `"Primer respiratuvar alkaloz ile uyumlu (akut); anyon açığı da yüksek (15.8)."`
3. `tests/test_headline.py::TestLargestShareIsTheResidual::test_missing_lactate_names_the_missing_value_instead_of_unmeasured_anions`
   - Eski `endswith`: `"girilmeyen laktat etkisini de içerir."`
   - Yeni `endswith`: `"girilmeyen laktat etkisini de içerir; anyon açığı da yüksek (21.4)."`
     (tam yeni başlık: `"Baz açığının en büyük payı açıklanamayan kalan (−8.5 mEq/L); girilmeyen laktat etkisini de içerir; anyon açığı da yüksek (21.4)."`; "ölçülmemiş" içermeme assert'i aynen kaldı).

## 6. Bitiş doğrulaması

- Yeni test dosyası kod değişikliklerinden sonra: `19 passed in 31.43s`.
- Tam takım (eski testler güncellendikten sonra):

```
883 passed in 44.34s
```

- Beklenen: 883 passed · Gerçek: 883 passed · Fark: 0.
- `git diff --check` → çıktı yok, çıkış kodu 0 (temiz).
- Satır sonları ve kodlama kontrolü (Python ile bayt düzeyinde):
  `core.py`, `tests/test_baslik_guvencesi.py`, `tests/test_denetim_basliklari.py`,
  `tests/test_primer_bozukluk.py`, `tests/test_headline.py` → CRLF 0, UTF-8 çözümlenebilir.

## 7. `git status --short` ve `git diff --stat`

`git status --short` (rapor dosyası yazıldıktan sonra):

```
 M core.py
 M tests/test_denetim_basliklari.py
 M tests/test_headline.py
 M tests/test_primer_bozukluk.py
?? docs/superpowers/plans/2026-12-28-baslik-guvencesi.md
?? docs/superpowers/reports/
?? tests/test_baslik_guvencesi.py
```

`git diff --stat` (izlenen dosyalar; yeni iki dosya untracked olduğu için diff'te görünmez):

```
 core.py                          | 93 +++++++++++++++++++++++++++++++++-------
 tests/test_denetim_basliklari.py | 16 ++++---
 tests/test_headline.py           |  3 +-
 tests/test_primer_bozukluk.py    |  3 +-
 4 files changed, 91 insertions(+), 24 deletions(-)
```

## 8. Sapma beyanı, emin olmadıklarım, bakmadıklarım

- **Sapma:** Plan adımlarından sapma yok. `constants.py`, `ui_components.py`, `web/` ve
  Görev 2+ dosyaları değişmedi. `generate_headline` dalları/sıraları, `_gizli_asidoz` koşulu,
  formüller ve eşikler değişmedi. Commit/push/stash/reset/checkout yapılmadı.
- **Uygulama notu (sapma değil):** `kontrol_gerekli`'nde eski `be_uyusmuyor and ...endswith("kontrol edin.")`
  yerine `...endswith(("kontrol edin.", "doğrulayın."))` yazıldı (plan adım 6 gereği). "kontrol edin."
  ile biten başlıkların hepsi zaten `na_cl_suphesi`, `gaz_suphesi` ya da `be_uyusmuyor` kaynaklı
  olduğundan mevcut hastalarda davranış değişmedi; tam takım bunu doğruluyor (yalnız izin verilen
  4 hata).
- **Emin olmadıklarım:** Yok. `_baslik_guvencesi`'nde 3.1'deki "Normal" listesine
  `_VENOZ_PCO2_BASLIGI` dahil edilmedi (şartnamede üç başlık öneki sayılıyor); K2 başlığının kendisi
  zaten K4 koşullarını sağlamadığında değişmeden dönüyor.
- **Bakmadıklarım:** Görev 2, web arayüzü, UI elle kontrol, `sayilar.py`'nin Görev 4'teki tekrar
  koşumu (plan gereği son göreve ait) yapılmadı. Görev 0'da web testleri koşuldu; Python dosyaları
  dışında web kodu değişmediği için Görev 1 sonunda web testleri yeniden koşulmadı.
