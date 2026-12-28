# Sınırda Venöz Hastada Yorgunluk Uyarısı — Rapor (2026-12-28)

Plan: `docs/superpowers/plans/2026-12-28-sinirda-venoz-uyari.md`, Adım 0–5.
Kapsam yalnız bu plan. Commit ve push yapılmadı.

## 1. Zemin (Adım 0)

- `git branch --show-current` → `feature/sinirda-baslik`
- `git log -1 --oneline` → `4d15892 docs: sınırda başlık kuralı ve değişiklik kaydı`
- `git status --short` (başlangıç) →

```
?? docs/superpowers/plans/2026-12-28-sinirda-venoz-uyari.md
```

- `python -m pytest -q` → `976 passed in 38.99s` (plandaki 976 ile aynı).

## 2. Adım 1 — önce test (kod değişmeden)

Üç test dosyasına plandaki "Test değişikliği" diff'i aynen uygulandı; kod dosyalarına dokunulmadı.
Değişiklikler: `tests/test_app_venoz.py` +13, `tests/test_ekran_tekrari.py` +1,
`tests/test_sinirda_baslik.py` +17 satır.

Komut:

```
python -m pytest -q tests/test_sinirda_baslik.py tests/test_ekran_tekrari.py tests/test_app_venoz.py
```

Sonuç (beklenen ve gerçek: `3 failed, 140 passed`):

```
FAILED tests/test_sinirda_baslik.py::test_sinirda_venozde_yorgunluk_uyarisi_yumusar[7.3-48-104-1.2-False]
FAILED tests/test_app_venoz.py::test_sinirda_baslikta_deger_kutusu_tani_adi_yazmaz[Arteriyel-degerler0-Hafif Yüksek-Resp. Asidoz]
FAILED tests/test_app_venoz.py::test_sinirda_baslikta_deger_kutusu_tani_adi_yazmaz[Venöz-degerler1-Hafif Düşük-Met. Asidoz]
3 failed, 140 passed in 16.69s
```

- İlk kırılma: sınırda venöz hastanın notlarında "solunum kası yorgunluğu" hâlâ vardı; yumuşak satır yazılmıyordu.
- İkinci ve üçüncü kırılma: değer kutusu "Hafif Yüksek" / "Hafif Düşük" yazmıyordu.

## 3. Adım 2 — kod ve belge değişiklikleri (dosya dosya)

- `core.py`: `analyze_stewart` içindeki `if sinirda is not None:` bloğuna 5 satır eklendi:
  `venoz_solunum` notu varsa not listeden çıkarılır, `headline.respiratory_status` ve
  `mechanism_analysis.respiratory_status` → `VENOUS_TEXTS["resp_acidosis_low_pco2"]`.
- `ui_components.py`: `_sinirda_etiketi` yardımcısı eklendi; `render_basic_values` imzasına
  `sinirda: bool = False` ve docstring satırı eklendi; pCO₂ ve BE göstergeleri bu yardımcıdan geçirildi.
- `app.py`: Hızlı ve Gelişmiş moddaki iki `render_basic_values` çağrısına
  `sinirda=" sınırda " in out.headline.dominant_mechanism` eklendi.
- `AGENTS.md`: "Sınırda basamağı" maddesi plandaki metinle değiştirildi.
- `CHANGELOG.md`: "Sınırda değer ve dar SID başlıkları" bölümüne plandaki iki madde eklendi.
- `tests/test_app_venoz.py`, `tests/test_ekran_tekrari.py`, `tests/test_sinirda_baslik.py`:
  Adım 1'deki plandaki test diff'leri.

Plandaki değişikliklerin harfi harfine uygulandığının kanıtı — değişen 8 dosyanın
`git hash-object` değerleri plandaki yeni index hash'leriyle birebir aynı:

| Dosya | Plan hedefi | Gerçek |
|---|---|---|
| `tests/test_app_venoz.py` | `0ccf1f0` | `0ccf1f0` |
| `tests/test_ekran_tekrari.py` | `6be5e90` | `6be5e90` |
| `tests/test_sinirda_baslik.py` | `52ea2dd` | `52ea2dd` |
| `AGENTS.md` | `cfc4b3e` | `cfc4b3e` |
| `CHANGELOG.md` | `561ad85` | `561ad85` |
| `app.py` | `6365cd2` | `6365cd2` |
| `core.py` | `044e7ca` | `044e7ca` |
| `ui_components.py` | `cbe59a1` | `cbe59a1` |

`git diff --stat`:

```
 AGENTS.md                    |  5 +++--
 CHANGELOG.md                 |  4 ++++
 app.py                       |  6 ++++--
 core.py                      |  5 +++++
 tests/test_app_venoz.py      | 13 +++++++++++++
 tests/test_ekran_tekrari.py  |  1 +
 tests/test_sinirda_baslik.py | 17 +++++++++++++++++
 ui_components.py             | 14 +++++++++++---
 8 files changed, 58 insertions(+), 7 deletions(-)
```

## 4. Adım 3 — doğrulama

- `python -m pytest -q` → `985 passed in 40.38s`
- Beklenen 985 (976 + 2 + 2 + 5) · Gerçek 985 · Fark 0.
- `git diff --check` → çıktı yok, çıkış kodu 0.
- `git ls-files --eol` → sekiz dosyanın hepsi `i/lf w/lf attr/text eol=lf`.

## 5. Adım 4 — ekran

**Yöntem:** `python -m streamlit run app.py --server.headless true --server.port 8599`
(PID 5080, `/_stcore/health` 200) ve headless Edge (`--remote-debugging-port=9333`, temp
kullanıcı profili, PID 24612) başlatıldı. CDP ile gerçek form dolduruldu: örnek türü radio'su,
pH, pCO₂, Na, Cl, "Laktat var" → 1.2, "Albümin var" → birim g/L → 40; "🔬 Analiz Et" tıklandı;
sonuç ekranı ve "🧠 Yorum Notları" açılır kutusu açılıp `document.body.innerText` okundu.
Girilen değerler analiz öncesi input'lardan doğrulandı:
`pH 7.30 / pCO₂ 48.00 / Na 138.00 / Cl ... / Laktat 1.20 / Albümin 40.00`.

Kendi başlattığım süreçler kapatıldı: PID 5080 ve 24612 durduruldu; port 8599 ve 9333'te
dinleyen kalmadı.

### V1 — Venöz 7.30 / 48, Na 138, Cl 104 (laktat 1.2, albümin 40 g/L)

```
Dominant metabolik mekanizma: ⚪ BE sınırda düşük (−2.3 mEq/L); klinikle birlikte değerlendirilmeli.

Solunumsal durum: ⚪ Bu pCO₂ solunumun yeterli olduğunu göstermez; hasta yoruluyorsa arteriyel gaz alınmalı.

Periferik venöz kan için geçerlidir; santral venöz örnekte kullanılmamalı. Şokta ve karma bozuklukta venöz değerler yanıltabilir.

📊 Temel Değerler
pH 7.30 🟢 Normal
pCO₂ 48.0 mmHg 🟢 Normal
HCO₃⁻ 23.4 (hes.) 🟢 Normal
BE -2.3 🟡 ⬇ Hafif Düşük

🧠 Yorum Notları
Ölçülmemiş anyon: Laktat dışında belirgin ölçülmemiş anyon yok.
Bu anyon açığı toksik alkolü dışlamaz.
```

"solunum kası yorgunluğu" ekranda yok; `st.error`/`st.warning` kutusu yok.

### V2 — Venöz 7.30 / 48, Na 138, Cl 98 (laktat 1.2, albümin 40 g/L)

```
Dominant metabolik mekanizma: 🔴 Yüksek anyon açıklı metabolik asidoz ile uyumlu; ölçülmemiş anyonlar baskın (−3.6 mEq/L).

Solunumsal durum: ⚪ Venöz pCO₂ ile hiperkapni dışlanamaz; kompanzasyon yorumlanmaz.

Periferik venöz kan için geçerlidir; santral venöz örnekte kullanılmamalı. Şokta ve karma bozuklukta venöz değerler yanıltabilir.

📊 Temel Değerler
pH 7.30 🟢 Normal
pCO₂ 48.0 mmHg 🟢 Normal
HCO₃⁻ 23.4 (hes.) 🟢 Normal
BE -2.3 🟡 ⬇ Hafif Met. Asidoz

🧠 Yorum Notları
Venöz pCO₂: Venöz pCO₂ bu asidoz için yüksek olabilir (48 mmHg).
Kaçırılmaması gereken: solunum kası yorgunluğu ya da hipoventilasyon; arteriyel gaz alınmalı.
Ölçülmemiş anyon: Ölçülmemiş anyon orta düzeyde artmış.
Olası nedenler: ketoasidoz (diyabet, alkol, açlık), böbrek yetmezliği.
...
```

### A1 — Arteriyel 7.34 / 46, Na 138, Cl 101 (laktat 1.2, albümin 40 g/L)

```
Dominant metabolik mekanizma: ⚪ pCO₂ sınırda yüksek (46 mmHg); klinikle birlikte değerlendirilmeli.

Yorumlar arteriyel kan içindir. Örnek venözse “Venöz” seçilmeli; venöz pCO₂ ile kompanzasyon yorumlanamaz.

📊 Temel Değerler
pH 7.34 🟡 ⬇ Hafif Asidemi
pCO₂ 46.0 mmHg 🟡 ⬆ Hafif Yüksek
HCO₃⁻ 24.5 (hes.) 🟢 Normal
BE -0.7 🟢 Normal
```

"Resp. Asidoz" ekranda yok.

### Beklenen vs. ekranda okunan

| Hasta | Beklenen | Ekranda | Sonuç |
|---|---|---|---|
| Venöz 7.30 / 48, Cl 104 | Başlık "BE sınırda düşük…"; altta "hasta yoruluyorsa…"; kırmızı uyarı yok | Başlık `BE sınırda düşük (−2.3 mEq/L); klinikle birlikte değerlendirilmeli.`; solunumsal durum `Bu pCO₂ solunumun yeterli olduğunu göstermez; hasta yoruluyorsa arteriyel gaz alınmalı.`; "solunum kası yorgunluğu" yok | Eşleşti |
| Venöz 7.30 / 48, Cl 98 | Anyon açığı yüksek; kırmızı "solunum kası yorgunluğu" uyarısı var | Başlık `Yüksek anyon açıklı metabolik asidoz ile uyumlu…`; Yorum Notları'nda `Kaçırılmaması gereken: solunum kası yorgunluğu ya da hipoventilasyon; arteriyel gaz alınmalı.` | Eşleşti |
| Arteriyel 7.34 / 46, Cl 101 | pCO₂ kutusu "Hafif Yüksek"; "Resp. Asidoz" yazmaz | pCO₂ kutusu `🟡 ⬆ Hafif Yüksek`; "Resp. Asidoz" hiçbir yerde yok | Eşleşti |

## 6. git durumu

`git status --short` (rapor yazılmadan hemen önce):

```
 M AGENTS.md
 M CHANGELOG.md
 M app.py
 M core.py
 M tests/test_app_venoz.py
 M tests/test_ekran_tekrari.py
 M tests/test_sinirda_baslik.py
 M ui_components.py
?? docs/superpowers/plans/2026-12-28-sinirda-venoz-uyari.md
```

(Rapor dosyası yazıldıktan sonra `?? docs/superpowers/reports/2026-12-28-sinirda-venoz-uyari.md`
satırı da eklenir.) Commit ve push yapılmadı; staged dosya yok.

## 7. Sapmalar, emin olmadıklarım, bakmadıklarım

- **Sapma (plan değişiklikleri):** Yok. Sekiz dosyanın blob hash'leri plandaki hedef hash'lerle
  birebir aynı. Plan dosyasına dokunulmadı; untracked kaldı.
- **Repo dışı yardımcı dosyalar:** Ekran kontrolü için
  `D:/Projeler/Stewart Analyser/_sinirda_scratch/` altına `st_probe.py`, `st_ekran.py`,
  `st-ekran.json`, `st-ekran.log`, `st-out.log`, `st-err.log`, `st.pid`, `edge.pid` yazıldı;
  Edge profili `C:/Users/faruk/AppData/Local/Temp/stewart-st-edge` altında. Repo içine
  eklenmedi, `git status` onları göstermiyor.
- **Ekran yöntemi:** Plan "Streamlit'i yeni bir portta aç" dedi; yeni port 8599 ve headless Edge
  (CDP 9333) kullanıldı. Görsel ekran görüntüsü alınmadı; ekrandaki metin `innerText` ile
  okundu. Başka çalışan süreçlere (ör. eski 3000/8000/9222) dokunulmadı; yalnız kendi
  başlattığım PID 5080 ve 24612 kapatıldı.
- **Not — "kırmızı uyarı":** V2'deki "solunum kası yorgunluğu" satırı Streamlit'te
  `render_cds_notes` içinde kalın markdown olarak, kapalı başlayan "🧠 Yorum Notları"
  açılır kutusunda görünür; ayrı bir kırmızı `st.error`/`st.warning` kutusu yoktur (bu planda
  değişmemesi istenen mevcut sunum). Metnin V1'de olmaması, V2'de olması testteki kategori
  beklentisiyle aynı.
- **Emin olmadıklarım:** "kırmızı" tarifi bu ekranda görsel renk olarak karşılık bulmuyor;
  içerik olarak beklenen satır V2'de var, V1'de yok.
- **Bakmadıklarım / yapılmayanlar:** Web arayüzü ve web testleri (web dosyaları değişmedi,
  dokunma listesinde değildi); Gelişmiş mod ekranı (plan yalnız Hızlı modda 3 hastayı istedi);
  diğer hastalar için ekran kontrolü; commit ve push yapılmadı, `git add` çalıştırılmadı.
