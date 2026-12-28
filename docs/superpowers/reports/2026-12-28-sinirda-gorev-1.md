# Sınırda Değer ve Dar SID Başlıkları — Görev 1 Raporu (2026-12-28)

Kapsam: yalnız Görev 1 (çekirdek ve Streamlit). Görev 2'ye geçilmedi.
Faruk'un talimatıyla Görev 0 commit edildi (`3d5d07b`); Görev 1 değişiklikleri commit edilmedi, push yapılmadı.

## 1. Başlangıç doğrulaması

- `git branch --show-current` → `feature/sinirda-baslik`
- `git log -1 --format=%h` → `3d5d07b` (Görev 0 commit'i: plan + görev 0 raporu)
- `git status --short` (Görev 1 öncesi) → boş
- `python -m pytest -q` (Görev 1 öncesi, Görev 0'da ölçülen) → `948 passed`

## 2. Testin önce kırıldığını gösteren çıktı (kod yazmadan önce)

`tests/test_sinirda_baslik.py` plandan aynen oluşturuldu; `tests/test_cds_esikleri.py` ve
`tests/test_ekran_tekrari.py` yalnız plandaki değişikliklerle güncellendi. Kod değişikliği yokken:

```
python -m pytest -q tests/test_sinirda_baslik.py tests/test_ekran_tekrari.py tests/test_cds_esikleri.py
...
10 failed, 73 passed in 1.45s
```

Kırılanlar (beklenen: yeni dosyada 9 + `test_cds_esikleri.py`'de 1):

```
FAILED tests/test_sinirda_baslik.py::test_sinirda_degerde_tam_tani_konmaz[hasta0-...]
FAILED tests/test_sinirda_baslik.py::test_sinirda_degerde_tam_tani_konmaz[hasta1-...]
FAILED tests/test_sinirda_baslik.py::test_sinirda_degerde_tam_tani_konmaz[hasta2-...]
FAILED tests/test_sinirda_baslik.py::test_sinirda_degerde_tam_tani_konmaz[hasta3-...]
FAILED tests/test_sinirda_baslik.py::test_sinirda_degerde_tam_tani_konmaz[hasta4-...]
FAILED tests/test_sinirda_baslik.py::test_dar_sid_normal_denmez[hasta0-...]
FAILED tests/test_sinirda_baslik.py::test_dar_sid_normal_denmez[hasta1-...]
FAILED tests/test_sinirda_baslik.py::test_dar_sid_normal_denmez[hasta2-...]
FAILED tests/test_sinirda_baslik.py::test_normalden_tam_taniya_atlanmaz
FAILED tests/test_cds_esikleri.py::TestMaskelenmisBaslik::test_karsit_bilesenler_varken_baslik_normal_demez
```

## 3. Dosya dosya değişiklikler

Plandaki kod birebir uygulandı (uygulanan diff'in blob indeksleri plandakiyle uyumlu; `core.py`
yalnız plandaki ek açıklama satırı kadar farklı):

### `constants.py`
- `CDS_AG_LOW` sonrasına `SINIRDA_BE = 3.0`, `SINIRDA_PCO2 = (33.0, 47.0)`,
  `SINIRDA_PH_PAYI = 0.02`, `DAR_SID = 31.0` ve yorumları eklendi.

### `core.py`
- `constants` importuna `SINIRDA_BE, SINIRDA_PCO2, SINIRDA_PH_PAYI, DAR_SID` eklendi.
- `_DAR_SID_CUMLESI = "sodyuma göre yüksek (Na − Cl "` eklendi.
- `_sinirda_baslik(...)` eklendi (plandaki gövdeyle birebir).
- `_baslik_guvencesi` imzasına `na_cl`, `be_normal` eklendi; "Normal" başlıkta son adım olarak
  `na_cl <= DAR_SID` ise klor yüksekliği cümlesi döner. Açıklamaya plandaki satır eklendi:
  `- "Normal" sayılan başlıkta son olarak: Na − Cl ≤ 31 ise klor yüksekliği söylenir (Faruk, 2026-12-28).`
- `_SINIRDA_YAZILMAYAN_NOTLAR` sabiti eklendi.
- `analyze_stewart`: `na_cl`, `sinirda = _sinirda_baslik(...)`, sınırda başlıkta `Headline` yenileme ve
  `comp_status_text = comp_details = ""`, `zincir_normal`, `_baslik_guvencesi` yeni argümanları,
  `dar_sid`, `yumusak`, rozet/description/classic_comparison/cds_notes dalları plandaki gibi uygulandı.

### `ui_components.py`
- `render_compensation` başında kompanzasyon metni ve ayrıntısı boşsa erken dönüş eklendi.

### `tests/test_sinirda_baslik.py` (yeni)
- Plandaki dosya aynen kopyalandı (22 test).

### `tests/test_cds_esikleri.py`
- Yalnız izin verilen `test_karsit_bilesenler_varken_baslik_normal_demez` beklentisi plandaki
  "pH ve BE normal; klor sodyuma göre yüksek (Na − Cl 30), klinikle birlikte değerlendirilmeli." oldu.

### `tests/test_ekran_tekrari.py`
- `HASTALAR`'a plandaki 3 hasta eklendi (`sınırda hiperkapni`, `sınırda baz açığı`, `dar SID`).

## 4. Bitiş doğrulaması

- Hedefli koşu (kod sonrası): `83 passed in 0.64s`
- Tam takım:

```
976 passed in 36.30s
```

- Beklenen: 976 passed · Gerçek: 976 passed · Fark: 0.
- `git diff --check` → çıktı yok, çıkış kodu 0.
- Kodlama/satır sonu (bayt düzeyinde): `constants.py`, `core.py`, `ui_components.py`,
  `tests/test_sinirda_baslik.py`, `tests/test_cds_esikleri.py`, `tests/test_ekran_tekrari.py`
  → UTF-8 çözümlenebilir, CRLF 0.

## 5. `git status --short` ve `git diff --stat`

```
 M constants.py
 M core.py
 M tests/test_cds_esikleri.py
 M tests/test_ekran_tekrari.py
 M ui_components.py
?? tests/test_sinirda_baslik.py
```

(rapor dosyası yazıldıktan sonra `?? docs/superpowers/reports/2026-12-28-sinirda-gorev-1.md` de eklenir)

```
 constants.py                |  7 ++++
 core.py                     | 87 ++++++++++++++++++++++++++++++++++++++++++---
 tests/test_cds_esikleri.py  |  3 +-
 tests/test_ekran_tekrari.py |  3 ++
 ui_components.py            |  2 ++
 5 files changed, 97 insertions(+), 5 deletions(-)
```

## 6. Sapma beyanı, emin olmadıklarım, bakmadıklarım

- **Sapma:** Plandaki kod ve testlerden sapma yok. `generate_headline`, `assess_compensation`,
  hesap formülleri, eşikler, `CDS_NOTES`, `compensation_code`, `SAMPLE_CASES`, sürüm numarası,
  `CHANGELOG.md`, `AGENTS.md`, web dosyaları değiştirilmedi.
- **Değişen eski test:** Yalnız planın izin verdiği `tests/test_cds_esikleri.py` testi ve
  `tests/test_ekran_tekrari.py`'ye eklenen 3 hasta; başka eski test kırılmadı.
- **Emin olmadıklarım:** Yok.
- **Bakmadıklarım / yapılmayanlar:** Görev 2 (web), Görev 3 (CHANGELOG/AGENTS/son sayılar), UI'da
  elle kontrol yapılmadı. Görev 1 değişiklikleri commit edilmedi (yalnız Faruk'un istediği Görev 0
  commit'i yapıldı), push yapılmadı.
