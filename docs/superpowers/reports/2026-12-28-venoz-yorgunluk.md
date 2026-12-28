# 2026-12-28 — Venözde yorulan metabolik asidoz uyarısı

## 1. Zemin

- `git branch --show-current` → `feature/venoz-mod`
- `git log -1 --format=%h` → `3b89025`
- `git status --short` → boş (temiz)
- `python -m pytest -q` → `922 passed in 47.49s`
- `C:/Users/faruk/AppData/Local/Temp/baslik-g0/` içinde `sayilar.py` ve `once.txt` var; değiştirilmedi, silinmedi.
- Kökteki `AGENTS.md`, `constants.py` "KAN ÖRNEĞİ TÜRÜ" bölümü, `core.py` içindeki
  `_venoz_yanit_yetersiz`, `_venoz_pco2_durumu`, `_venoz_solunum_notu`, `tests/test_venoz_kurallar.py`,
  `tests/test_ekran_tekrari.py` okundu.

## 2. Yeni testin kırıldığını gösteren çıktı (kod yazmadan önce)

Komut: `python -m pytest -q tests/test_venoz_yorgunluk.py`

```
FAILED tests/test_venoz_yorgunluk.py::test_yorulan_hasta_uyari_alir[7.05-44]
FAILED tests/test_venoz_yorgunluk.py::test_yorulan_hasta_uyari_alir[7.05-40]
FAILED tests/test_venoz_yorgunluk.py::test_yorulan_hasta_uyari_alir[7.0-40]
FAILED tests/test_venoz_yorgunluk.py::test_yorulan_hasta_uyari_alir[6.95-38]
FAILED tests/test_venoz_yorgunluk.py::test_yorulan_hasta_uyari_alir[7.1-45]
FAILED tests/test_venoz_yorgunluk.py::test_sinirin_iki_yani[10.0-38-False]
FAILED tests/test_venoz_yorgunluk.py::test_sinirin_iki_yani[10.0-38.1-True]
FAILED tests/test_venoz_yorgunluk.py::test_sinirin_iki_yani[12.0-41-False]
FAILED tests/test_venoz_yorgunluk.py::test_sinirin_iki_yani[12.0-41.1-True]
FAILED tests/test_venoz_yorgunluk.py::test_asidozda_uyari_yoksa_rahatlatici_cumle_yazilmaz[7.15-40]
FAILED tests/test_venoz_yorgunluk.py::test_asidozda_uyari_yoksa_rahatlatici_cumle_yazilmaz[7.1-25]
FAILED tests/test_venoz_yorgunluk.py::test_asidozda_uyari_yoksa_rahatlatici_cumle_yazilmaz[7.2-30]
FAILED tests/test_venoz_yorgunluk.py::test_be_sinirinin_iki_yani[-2.1-...]
13 failed, 3 passed in 0.53s
```

Beklenen: 13 failed, 3 passed. Gerçek: 13 failed, 3 passed. Test dosyası koda uydurulmak için
değiştirilmedi.

## 3. Eski test güncellenmeden önceki tam koşunun kırılan testleri

Kod değişikliğinden (`constants.py` + `core.py`) sonra, `tests/test_venoz_kurallar.py` ve
`tests/test_ekran_tekrari.py` güncellenmeden önce tam takım:

```
FAILED tests/test_venoz_kurallar.py::test_agir_asidozda_45in_altinda_da_uyarir[43-False]
FAILED tests/test_venoz_kurallar.py::test_agir_asidozda_45in_altinda_da_uyarir[44-True]
2 failed, 936 passed in 40.71s
```

Yalnız şartnamede beklenen iki girdi kırıldı (`[43-False]` ve `[44-True]`); başka test kırılmadı.
936 = 922 + 16 (yeni dosya; eski testler hâlâ eski hâliyle içeride).

## 4. Dosya dosya değişiklikler ve gerekçe

### `constants.py`
- `VENOUS_PCO2_MARGIN`: `20.0` → `15.0` (Karar A). Üstteki K11 yorumu güncellendi: +15, Karar Faruk
  2026-12-28, Medarov 2025 (PMID 40876214) ortalama 5.8 + 2 × 4.6 = 15 gerekçesi, DKA'da sınanmış
  eşik olmadığı ve Kelly 2010 uyum sınırlarının ±20 mmHg'ye vardığı (uyarının çıkmaması yeterlilik
  göstergesi değildir) notları eklendi.
- `VENOUS_TEXTS` üstündeki yorum: "K11'deki 20 mmHg, Kelly 2010'daki ±20 mmHg sapmadan alındı."
  cümlesi yeni gerekçeye uyduruldu: "K11'deki 15 mmHg payı Medarov 2025'teki ortalama + 2 standart
  sapmadan (5.8 + 2 × 4.6 = 15) alındı."
- `VENOUS_TEXTS["resp_acidosis_low_pco2"]` eklendi (Karar B cümlesi, aynen): "Bu pCO₂ solunumun
  yeterli olduğunu göstermez; hasta yoruluyorsa arteriyel gaz alınmalı." Üstüne ne zaman yazıldığını
  söyleyen yorum: "BE < −2, venöz pCO₂ ≤ 45 ve yanıt yetersizliği kuşkusu yok (Faruk, 2026-12-28)".
- `VENOUS_TEXTS["resp_insufficient"]` ve yorumu silindi (Karar D; kullanan kalmadı).
- `resp_short` yorumu yeni kullanımı da kapsayacak biçimde güncellendi (başlığın arteriyel gaz
  istediği R4/R5/R6 durumuna ek olarak pCO₂ ≤ 45 + yanıt yetersizliği kuşkusu; uyarıyı not söyler).
- İleri satırlardaki "±20 mmHg'ye varır (Kelly 2010…)" yorumuna dokunulmadı.
- `note_insufficient`, `note_insufficient_line` metinlerine dokunulmadı.

### `core.py`
- Yalnız `_venoz_pco2_durumu` içindeki `pco2 <= VENOUS_PCO2_RULE_OUT` dalı:
  1. `_venoz_yanit_yetersiz` doğruysa `VENOUS_TEXTS["resp_short"]` (Karar D),
  2. değilse `be < -CLINICAL_SIGNIFICANCE_THRESHOLD` ise `VENOUS_TEXTS["resp_acidosis_low_pco2"]`
     (Karar B; eşik `CLINICAL_SIGNIFICANCE_THRESHOLD` sabitinden, elle sayı yazılmadı; BE tam −2.0
     asidoz sayılmaz),
  3. değilse `VENOUS_TEXTS["resp_low_pco2"]` (Karar C, bugünkü cümle aynen).
- `_venoz_yanit_yetersiz`, `_venoz_solunum_notu`, pCO₂ > 45 dalları, başlıklar, arteriyel mod
  değişmedi.

### `tests/test_venoz_yorgunluk.py` (yeni)
- Şartnamedeki içerik aynen oluşturuldu (16 test).

### `tests/test_venoz_kurallar.py`
- Yalnız `test_agir_asidozda_45in_altinda_da_uyarir` güncellendi (bkz. bölüm 6). Başka satıra
  dokunulmadı.

### `tests/test_ekran_tekrari.py`
- `HASTALAR` sonuna yalnız şu satır eklendi:
  `"venöz yorulan dka": ("venous", 7.05, 44, 136, 98, 2.0, 42.0),`
- Bu 2 yeni test üretir (quick + advanced), ikisi de geçti. Başka satıra dokunulmadı.

### `docs/AGENTS.md`
- `VENOUS_PCO2_MARGIN` (20 mmHg, K11) → (15 mmHg, K11). Yalnız bu sayı değişti.

### `CHANGELOG.md`
- `[Yayımlanmadı]` bölümünün sonuna, `## [4.0.0]` satırından önce "### Venözde solunum yetersizliği
  uyarısı" başlığı ve üç madde eklendi. `4.0.0` bölümüne ve sürüm numarasına dokunulmadı.

## 5. `resp_insufficient` araması ve sonucu

Değişiklik öncesi repo genelinde arama (`node_modules`, `.next` hariç):

```
constants.py:578:    "resp_insufficient": (
core.py:700:            return VENOUS_TEXTS["resp_insufficient"]
```

Tanım `constants.py`'de, tek kullanım `core.py:700`'deydi (bu görevle değiştirilen satır). Başka
kullanan (test, doküman, web dahil) yoktu; bu yüzden anahtar ve yorumu silindi. Değişiklik sonrası
aynı aramada sonuç yok.

## 6. Değişen eski testin eski ve yeni beklentileri

`tests/test_venoz_kurallar.py::test_agir_asidozda_45in_altinda_da_uyarir`

| | Eski | Yeni |
|---|---|---|
| Üstteki yorum | "beklenen … = 23, sınır 43" | "beklenen … = 23, sınır 38" |
| Girdiler | `[(43, False), (43.1, True), (44, True), (46, True)]` | `[(38, False), (38.1, True), (44, True), (46, True)]` |
| Uyarısız satır kontrolü | `"olasılığı düşük" in ...` is not uyari | `"yeterli olduğunu göstermez" in ...` is not uyari |
| pCO₂ 44 satırı | "Venöz pCO₂ bu asidoz için yüksek olabilir; arteriyel gaz alınmalı. Kompanzasyon yorumlanmaz." | "Kompanzasyon yorumlanmaz." |
| Kategori kontrolü | `(kategoriler(out)[0] == "venoz_solunum") is uyari` | aynen kaldı |

## 7. Test sonucu ve sayıların karşılaştırması

- `python -m pytest -q` son satırı: `940 passed in 40.80s`
- Beklenen: 940 (922 + 16 yeni + 2 ekran tekrarı). Gerçek: 940. Eşleşiyor.
- Dosya bazında: `tests/test_venoz_yorgunluk.py` → 16 passed; `tests/test_ekran_tekrari.py` → 42
  passed; `tests/test_venoz_kurallar.py` → 56 passed.
- `python -X utf8 C:/Users/faruk/AppData/Local/Temp/baslik-g0/sayilar.py . C:/Users/faruk/AppData/Local/Temp/baslik-g0/sonra-yorgunluk.txt`
  ardından `cmp once.txt sonra-yorgunluk.txt` → çıktı yok, komut "IDENTICAL" ile sonuçlandı
  (bayt bayt aynı).

## 8. git durumu

`git status --short`:

```
 M CHANGELOG.md
 M constants.py
 M core.py
 M docs/AGENTS.md
 M tests/test_ekran_tekrari.py
 M tests/test_venoz_kurallar.py
?? tests/test_venoz_yorgunluk.py
```

(Rapor dosyası `docs/superpowers/reports/2026-12-28-venoz-yorgunluk.md` bu çıktı alındıktan sonra
yazıldı; ilk oluşturmada izin verilen dosyalar arasındaydı.)

`git diff --stat` (izlenen dosyalar; rapor hariç):

```
 CHANGELOG.md                 |  7 +++++++
 constants.py                 | 24 ++++++++++++++----------
 core.py                      |  4 +++-
 docs/AGENTS.md               |  2 +-
 tests/test_ekran_tekrari.py  |  1 +
 tests/test_venoz_kurallar.py |  9 ++++-----
 6 files changed, 30 insertions(+), 17 deletions(-)
```

- `git diff --check` → çıktı yok (temiz).
- Satır sonları: değişen/eklenen tüm dosyalar LF (`grep $'\r'` yok).
- Kodlama: tüm değişen/eklenen dosyalar UTF-8 okundu.
- `sys.path.insert`: değişen/eklenen dosyalarda yok.
- `git status --short` yalnız izin verilen dosyaları gösteriyor (rapor dosyası bu listeye eklendi;
  temp klasöründeki `sayilar.py` ve `once.txt` değiştirilmedi; yeni oluşan `sonra-yorgunluk.txt`
  depo dışında).

## 9. Sapmalar, emin olmadıklar, bakılmayanlar

- **Sapma (metin düzeyi, CHANGELOG):** Şartnamede ikinci madde "… yerine B cümlesi yazılır" diye
  yazıyordu; CHANGELOG okuyucusu için "B cümlesi" anlamsız bir atıf olduğundan cümlenin kendisi
  ("Bu pCO₂ solunumun yeterli olduğunu göstermez; hasta yoruluyorsa arteriyel gaz alınmalı.")
  tırnak içinde yazıldı. Üçüncü madde de yarım cümle yerine tam cümleye çevrildi ("15 mmHg DKA'da
  sınanmış bir eşik değildir; hesaplanan sayılar ve arteriyel yorum değişmedi."). Anlam şartnameyle
  aynı.
- **Sapma (biçim, yeni test dosyası):** Şartnamedeki pasted metinde satır sonları görüntü/sarma
  nedeniyle bölünmüştü; geçerli Python olarak tek satırlara/birleştirilmiş parantezlere yazıldı
  (ör. `DUSUK` iki string'in parantezli birleşimi, `parametrize` listeleri tek satır). İçerik
  aynen korundu.
- **Yorum ifadesi (constants.py):** Şartnamede K11 yorumunun yeni gerekçesi ve `VENOUS_TEXTS` üstü
  yorum için serbest ifade istendi; yukarıdaki cümleler benim yazdığım biçimdir (sayılar ve
  kaynaklar şartnameden aynen).
- **Emin olmadıklarım:** Yok.
- **Bakmadıklarım:** Ekran/arayüz görsel olarak bakılmadı (Streamlit/web çalıştırılmadı). Web koduna
  dokunulmadı. `docs/superpowers/plans` altındaki eski plan dosyalarına bakılmadı/dokunulmadı.
- Commit atılmadı, push yapılmadı.

---

# Ek düzeltme: hızlı soluyan hastada çelişen solunum satırı (Faruk'un onayı, 2026-12-28)

Kural: Altta `venoz_solunum` notu varsa "Bu pCO₂ solunumun yeterli olduğunu göstermez; …" satırı
yazılmaz, yerine yalnız "Kompanzasyon yorumlanmaz." yazılır. Not değişmez.

## A. Zemin

- Dal `feature/venoz-mod`; önceki venöz yorgunluk değişiklikleri staged duruyordu, geri alınmadı.
- `python -m pytest -q` → `940 passed in 38.01s` (beklenen 940).

## B. Testin kırıldığını gösteren çıktı (kod yazmadan önce)

Komut: `python -m pytest -q tests/test_venoz_yorgunluk.py tests/test_ekran_tekrari.py`

```
FAILED tests/test_venoz_yorgunluk.py::test_solunum_notu_varsa_satir_kisalir[7.5-25-True]
FAILED tests/test_venoz_yorgunluk.py::test_solunum_notu_varsa_satir_kisalir[7.44-28-True]
FAILED tests/test_venoz_yorgunluk.py::test_solunum_notu_varsa_satir_kisalir[7.4-33-True]
FAILED tests/test_venoz_yorgunluk.py::test_solunum_notu_varsa_satir_kisalir[7.33-37.9-True]
4 failed, 62 passed in 0.83s
```

Beklenen 4 failed, 62 passed. Dördü de satır "Kompanzasyon yorumlanmaz." yerine uzun cümle olduğu için kırıldı.

## C. Son test sayısı

Tam takım, süre kısalsın diye üç parçada aynı anda koşuldu:

```
tests/test_app_*.py                      84 passed
tests/test_api*.py tests/test_[b-e]*.py  393 passed
tests/test_[f-z]*.py                     471 passed
pytest --collect-only                    948 tests collected
```

Toplam 948 passed, beklenen 948 (940 + 6 + 2). Kırılan test yok. `git diff --check` temiz.

Ek tarama (depoya eklenmedi): 3300 venöz hastanın 1200'ünde solunum notu var. Hiçbirinde uzun cümle
notla birlikte çıkmadı; hepsinde başlık ya da not arteriyel gaz istiyor. Taranan değerler: pH 6.90–7.62,
pCO₂ 15–45, Na 136, Cl 90–114, laktat 1–6, albümin 42; hızlı mod.

## D. Değişen dosyalar

- `core.py`: `analyze_stewart` içinde `_basligi_yinelemeyen_notlar` çağrısından sonra 6 satır.
- `constants.py`: `resp_acidosis_low_pco2` ve `resp_short` üstüne birer yorum satırı; metinler aynı.
- `CHANGELOG.md`: "Venözde solunum yetersizliği uyarısı" bölümüne bir madde.
- `tests/test_venoz_yorgunluk.py`: 6 yeni test. `tests/test_ekran_tekrari.py`: `HASTALAR`'a bir hasta (2 test).
- Bu rapor.

## E. Sapmalar ve bakılmayanlar

- Son tam koşu tek `python -m pytest -q` komutuyla değil, üç parçada yapıldı; tek komutluk 948 çıktısı yok.
- CHANGELOG maddesi bölümün sonuna değil, "bu cümle"nin neyi kastettiği anlaşılsın diye o cümleyi
  anlatan maddenin hemen altına kondu.
- Bakılmadı: Streamlit ve web ekranı çalıştırılmadı; web koduna dokunulmadı.
- Yeni değişiklikler staged değil; `git diff` yalnız bu düzeltmeyi gösterir. Commit ve push yapılmadı.
