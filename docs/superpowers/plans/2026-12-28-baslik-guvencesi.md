# Başlık Güvencesi ve Metin Sadeleştirme: Uygulama Planı

> **Uygulayan ajan için:** Görevleri sırayla yap, her görevin sonunda dur ve raporla. Adımlar `- [ ]` ile işaretlidir.
> superpowers becerilerin varsa `executing-plans` kullan; ama **bu depoda commit ve push yasaktır.**

**Amaç:** Yüksek laktat, yüksek anyon açığı ve yüksek venöz pCO₂ başlıktan hiç düşmesin; ekrandaki tekrarlar ve çelişen ifadeler kalksın; aynı tür hata bir daha testten geçemesin.

**Mimari:** Bugün başlık, "ilk uyan kazanır" diye çalışan uzun bir zincirden çıkıyor; seçilen dalın bilmediği bulgu kayboluyor. Zincire yeni yama eklenmez. Zincirden çıkan her başlık `_baslik_guvencesi` adlı **tek bir son kontrolden** geçer. Kural hem kodda hem de "komşu hasta" testinde durur.

**Teknoloji:** Python (pytest), web: Next / React / TypeScript / Vitest. Yeni paket yok.

**Şartname:** Bu dosyanın 1. ve 3. bölümleri.

**Zemin:** `feature/venoz-mod`, `c9df24a`. Python 864, web 196 test.

---

## 1. ÖNCE BUNU KONTROL ET: klinik onay kapısı

**"Onay" sütununda "Onaylandı" yazmayan bir satır varsa kodlamaya başlama, Faruk'a sor.**

| No | Karar | Onay |
|---|---|---|
| K1 | Laktat ya da anyon açığı yüksekken başlık "Normal" demez, yüksek olanı söyler | Onaylandı (Faruk, 2026-12-28) |
| K2 | Metabolik değerler normal, venöz pCO₂ > 58: "Metabolik bozukluk yok; venöz pCO₂ yüksek (59 mmHg)." | Onaylandı (Faruk, 2026-12-28) |
| K3 | SID bu listeye eklenmez | Onaylandı (Faruk, 2026-12-28) |
| K4 | Öteki bütün başlıklarda da, başlık söylemiyorsa sonuna eklenir: "; anyon açığı da yüksek (18.8)" (kalan AG ≥ 15) ve "; laktat da yüksek (5.8 mmol/L)" (laktat > 4). **Arteriyelde de geçerlidir** | Onaylandı (Faruk, 2026-12-28) |
| K5 | 3. bölümdeki metin değişiklikleri | Onaylandı (Faruk, 2026-12-28) |

## 2. Çalışma kuralları

Kökteki `AGENTS.md` bağlayıcıdır, tamamını oku.

- **`git commit` ve `git push` yasak.** Dar kal; kapsam dışı hatayı düzeltme, raporla. Emin değilsen dur ve sor.
- **Önce test:** her görevde testi yaz, **kırıldığını gör ve çıktısını rapora koy**, sonra kodu yaz. İlk çalıştırmada geçen yeni test bir şey sınamıyordur; dur ve bildir. (Hangi testlerin baştan geçeceği görevde yazılı.)
- Bu plandaki test beklentilerini koda uydurmak için değiştirme. Değişebilecek eski testler 5. bölümde tek tek yazılıdır.
- Türkçe metin UTF-8, satır sonu LF. Kod yorumları Türkçe. `sys.path.insert` yok.

**DOKUNMA:** bütün hesap formülleri ve eşikler, `assess_compensation`, `generate_headline` içindeki dallar ve sıraları, `_gizli_asidoz` koşulu, kırmızı "Kaçırılmaması gereken" satırları, "ile uyumlu" ifadesi, değer tablosu, `SAMPLE_CASES`, sürüm numarası, `CHANGELOG.md` 4.0.0 bölümü, `.github/`, Docker, bağımlılıklar, `web/openapi.json`, `web/app/lib/api-types.ts`.

Terimler: **AG** (düzeltilmiş) anyon açığı. **Kalan AG** = AG − laktat (`_kalan_anyon_acigi`). **R4/R5/R6** = `VENOUS_ACIDEMIA` / `VENOUS_ALKALEMIA` / `VENOUS_AMBIGUOUS`.

## 3. Şartname

### 3.1 Başlık güvencesi (yukarıdan aşağı)

1. Başlık "kontrol edin." ya da "doğrulayın." ile bitiyorsa değişmez: girilen değerler şüphelidir.
2. Başlık "Normal asit-baz dengesi", "Normal metabolik durum" ya da "Belirgin asit-baz bozukluğu yok" ise ilk uyan:
   - pH normal ve (AG ≥ 15 ya da laktat > 2): bugünkü gizli asidoz cümlesi,
   - venöz ve pCO₂ > 58: K2 cümlesi,
   - AG < 3: "Anyon açığı düşük (1.0); Na, Cl ve albümini doğrulayın." Albümin girilmediyse "… Na ve Cl’yi doğrulayın."
3. Değilse K4 ekleri, sırayla anyon açığı ve laktat, virgülle ayrılır.

Laktat ile pCO₂ birlikte yüksekse başlık laktatı söyler; pCO₂ hemen alttaki solunum satırında zaten yazar.

### 3.2 Metinler

| Yer | Bugün | Yeni |
|---|---|---|
| `CDS_NOTES["chloride_mild"]` | Klor yüksekliği asidoza hafif katkıda bulunuyor. | Klor, sodyuma göre fazla; asidoza hafif katkısı var. |
| `CDS_NOTES["anion_low_caveat"]` | Toksik alkol alımı şüphesi varsa bu değer dışlamaz. | Bu anyon açığı toksik alkolü dışlamaz. |
| `CDS_NOTES["anion_moderate_caveat"]` | Toksik alkol ya da salisilat alımı şüphesi varsa bu değer dışlamaz. | Bu anyon açığı toksik alkolü ve salisilatı dışlamaz. |
| `SOFT_MESSAGES["missing_albumin"]` | Albümin değeri girilmediği için… | Albümin girilmedi; düşükse anyon açığı olduğundan küçük görünür. |
| `SOFT_MESSAGES["missing_lactate"]` | Laktat değeri girilmediği için… | Laktat girilmedi; laktat etkisi değerlendirilemedi. |
| `assess_sig_reliability` mesajının başı | SIG kategorik olarak yorumlanmadı: | SIG yorumlanmadı: |
| `VENOUS_TEXTS["resp_short"]` (yeni) | – | Kompanzasyon yorumlanmaz. |

### 3.3 Beklenen başlıklar

Na 140. İlk üç satır aynı hasta: laktat 1, albümin 18, Cl 99. Sonraki ikisinde laktat 5.8, albümin 42, Cl 104.

| Tür | pH | pCO₂ | Bugün | Yeni |
|---|---|---|---|---|
| Venöz | 7.43 | 42 | pH ve BE normal; anyon açığı hafif yüksek (19.4), … | aynı |
| Venöz | 7.44 | 42 | Hafif alkalemi; venöz değerlerle nedeni ayrılamıyor. | Hafif alkalemi; venöz değerlerle nedeni ayrılamıyor; anyon açığı da yüksek (18.8). |
| Venöz | 7.45 | 42 | Zayıf asit azalması (hipoalbüminemi) etkisi (+6.0 mEq/L) | Zayıf asit azalması (hipoalbüminemi) etkisi (+6.0 mEq/L); anyon açığı da yüksek (18.1). |
| Arteriyel | 7.40 | 42 | pH ve BE normal, ancak laktat yüksek (5.8 mmol/L); … | aynı |
| Arteriyel | 7.41 | 42.6 | Metabolik alkaloz ile uyumlu (BE +2.3 mEq/L). | Metabolik alkaloz ile uyumlu (BE +2.3 mEq/L); laktat da yüksek (5.8 mmol/L). |

## 4. Gözden kaçması en olası durumlar

1. pH normal değilken "pH ve BE normal" yazılması (3.1'deki pH koşulu bunun için).
2. R5 ve yüksek AG başlığı arteriyel gazı **söylemez**; o hastada not ve solunum satırı kısaltılmaz. Güvenlik uyarısı kaybolur.
3. "Metabolik bozukluk yok; venöz pCO₂ yüksek" Streamlit'te yeşil simge almamalı.
4. SIG hesaplanamayan gelişmiş analizde SID bölümü çizilmez; eksik uyarısı o zaman sayfa sonunda kalmalı.
5. `headline.respiratory_status` boşaltılırken `mechanism_analysis.respiratory_status` da boşaltılmalı; web ikincisine geri düşer.

## 5. Değişmesine izin verilen mevcut testler

Başka bir eski test kırılırsa **testi değil kodunu sorgula**, dur ve bildir.

| Görev | Test | Yeni beklenti |
|---|---|---|
| 1 | `test_denetim_basliklari.py` `test_metabolik_asidozda_pco2_45_ustundeyse` | 3. girdide (pH 7.22) başlığın sonu "; laktat da yüksek (6.9 mmol/L).", 4. girdide (pH 7.27) "; anyon açığı da yüksek (16.9)."; ilk ikisi aynı. Tam eşitlik korunur |
| 1 | `test_primer_bozukluk.py` `test_hipokapni_akut_respiratuvar_alkaloz` | "Primer respiratuvar alkaloz ile uyumlu (akut); anyon açığı da yüksek (15.8)." |
| 1 | `test_headline.py` `test_missing_lactate_names_…` | "girilmeyen laktat etkisini de içerir; anyon açığı da yüksek (21.4)." ile biter |
| 2 | `test_headline.py` `TestQuickModeSidWarning` ilk iki test | "Gelişmiş mod gerekir" satırı yerine `assert out.warnings == []` |
| 2 | `test_cds_notlari.py` `test_az_kademede_neden_listesi_yok`, `test_hafifte_neden_listesi_yok` | 3.2'deki yeni cümleler |
| 2 | `test_cds_notlari.py` `test_laktat_girilmediyse_…`, `test_albumin_girilmediyse_soylenir` | Cümle notta değil `out.soft_warnings` içinde aranır; öteki satırlar aynı |
| 2 | `test_venoz_kurallar.py` `test_pco2_satiri` | `(58.1, "yüksek")` satırı çıkar (test sayısı 1 azalır; o hasta artık yeni testlerde) |
| 2 | `test_venoz_kurallar.py` `test_not_kategorileri` V14 | `[]` |
| 2 | `test_venoz_kurallar.py` `test_venoz_solunum_notu_ilk_uyan_tektir` | Adı `test_r6_basligi_notu_gereksiz_kilar`; başlıkta "arteriyel gaz alınmalı", solunum satırı "Kompanzasyon yorumlanmaz.", not listesi boş |
| 3 | `sonuc.test.ts` "çekirdek artığı yorumladıysa…" | "Girilmeyen albümin etkisini de içerir; ayrı yorumlanmamalıdır." |
| 3 | `sonuc.test.ts` "değer uyarıları üstte…" | `mod` = "SIG yorumlanmadı: Ca²⁺ girilmediği için SIG olduğundan düşük çıkabilir." |
| 3 | `sonucGelismis.test.ts` "hızlı modda … gelişmiş modu önerir" | Tam metin "Diğer mekanizmaların açıklamadığı pay." |

---

## Görev 0: Zemin

- [ ] `git status --short` boş ya da yalnız bu plan dosyası, `git log -1 --format=%h` → `c9df24a` (ya da yalnız bu planı ekleyen commit). Değilse dur.
- [ ] `python -m pytest -q` → `864 passed`. `web` içinde `npm test` → 196 geçer. Farklıysa dur.
- [ ] Aşağıdaki betiği **depo dışına** `sayilar.py` olarak kaydet ve depo kökü ile `once.txt` için çalıştır (1260 satır). Son görevde hesapların değişmediğini kanıtlar.

```python
"""Kullanım: python -X utf8 sayilar.py <depo klasörü> <çıktı dosyası>  (yalnız hesaplanan sayıları yazar)"""
import itertools, json, logging, sys
logging.disable(50); sys.path.insert(0, sys.argv[1])
import core as c
ALAN = ("hco3_used", "be_used", "sid_effect", "albumin_effect", "lactate_effect", "residual_effect", "anion_gap", "anion_gap_corrected", "sig", "sid_effective")
with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as f:
    for t, m, ph, p, cl, (l, a) in itertools.product(("arterial", "venous"), ("quick", "advanced"), (7.05, 7.2, 7.31, 7.36, 7.4, 7.44, 7.52),
                                                     (22, 34, 45, 59, 80), (90, 100, 110), ((1.0, 42.0), (6.0, 18.0), (None, None))):
        o = c.analyze_stewart(c.StewartInput(ph=ph, pco2=p, na=140, cl=cl, lactate=l, albumin_gl=a, sample_type=t), m)[0]
        f.write(json.dumps([t, m, ph, p, cl, l, a, o.compensation_code.value, *[getattr(o, x) for x in ALAN]]) + "\n")
```

## Görev 1: Başlık güvencesi (`core.py`)

**Dosyalar:** oluştur `tests/test_baslik_guvencesi.py`; değiştir `core.py`; 5. bölümün "1" satırları.

**Sağladığı arayüz:**
- `_gizli_asidoz_cumlesi(kullanilan_ag: float, kalan: float, lactate: Optional[float]) -> str`
- `_baslik_guvencesi(metin: str, *, ph_normal: bool, pco2: float, venoz: bool, kullanilan_ag: float, kalan: float, lactate: Optional[float], albumin_girildi: bool) -> str`
- `_VENOZ_PCO2_BASLIGI = "Metabolik bozukluk yok; venöz pCO₂ yüksek"`

- [ ] **1. Testi yaz:** `tests/test_baslik_guvencesi.py`

```python
"""Başlık güvencesi: önemli bulgu başlıktan düşmez, komşu hastada da düşmez. Hastalar uydurmadır."""
import itertools

import pytest

from core import StewartInput, analyze_stewart

YORUMSUZ = ("kontrol edin.", "doğrulayın.")
TEMIZ = ("Normal asit-baz dengesi", "Normal metabolik durum", "Belirgin asit-baz bozukluğu yok",
         "Metabolik bozukluk yok; venöz pCO₂ yüksek")


def analiz(tur, ph, pco2, na, cl, laktat, albumin, mode="quick"):
    return analyze_stewart(StewartInput(ph=ph, pco2=pco2, na=na, cl=cl, lactate=laktat,
                                        albumin_gl=albumin, sample_type=tur), mode)[0]


def dusen_bulgular(out, tur, pco2, laktat):
    """Başlığın söylemediği önemli bulgular; boş küme beklenir."""
    baslik = out.headline.dominant_mechanism
    if baslik.endswith(YORUMSUZ):
        return set()
    ag = out.anion_gap if out.anion_gap_corrected is None else out.anion_gap_corrected
    laktat = laktat or 0.0
    kucuk, dusen = baslik.lower(), set()
    if round(ag - laktat, 1) >= 15 and "anyon" not in kucuk:
        dusen.add("anyon açığı")
    if laktat > 4 and "laktat" not in kucuk:
        dusen.add("laktat")
    if baslik.startswith(TEMIZ):
        if ag >= 15 or laktat > 2:
            dusen.add("temiz başlık: anyon açığı/laktat")
        if tur == "venous" and pco2 > 58 and "pCO₂" not in baslik:
            dusen.add("temiz başlık: pCO₂")
    return dusen


KOMSU = [(0, 0, 0), (.01, 0, 0), (-.01, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]


@pytest.mark.parametrize("tur", ["arterial", "venous"])
@pytest.mark.parametrize("laktat,albumin", [(1.0, 42.0), (6.0, 42.0), (1.0, 18.0), (3.0, 25.0), (None, None)])
def test_onemli_bulgu_komsu_hastada_da_basliktan_dusmez(tur, laktat, albumin):
    hatalar = []
    for ph, pco2, cl in itertools.product((7.05, 7.20, 7.31, 7.36, 7.40, 7.43, 7.45, 7.52), (22, 34, 40, 45, 58, 75), (92, 100, 108)):
        for dph, dp, dcl in KOMSU:
            h = (round(ph + dph, 2), pco2 + dp, 140, cl + dcl, laktat, albumin)
            out = analiz(tur, *h)
            dusen = dusen_bulgular(out, tur, h[1], laktat)
            if dusen:
                hatalar.append((h, out.headline.dominant_mechanism, dusen))
    assert not hatalar, f"{len(hatalar)} hasta; ilk üçü: {hatalar[:3]}"


@pytest.mark.parametrize("ph,pco2,na,cl,laktat,albumin,beklenen", [
    (7.33, 56.7, 136, 97, 6.9, 41.0, "pH ve BE normal, ancak laktat yüksek (6.9 mmol/L); asidoz maskelenmiş olabilir"),
    (7.33, 57.7, 136, 97, 6.9, 41.0, "pH ve BE normal, ancak laktat yüksek (6.9 mmol/L); asidoz maskelenmiş olabilir"),
    (7.42, 34.1, 140, 106, 4.6, 42.0, "pH ve BE normal, ancak laktat yüksek (4.6 mmol/L); asidoz maskelenmiş olabilir"),
    (7.31, 59.0, 140, 102, 1.0, 42.0, "Metabolik bozukluk yok; venöz pCO₂ yüksek (59 mmHg)."),
    (7.36, 48.0, 140, 104, 1.5, 42.0, "Normal asit-baz dengesi"),
    (7.36, 46.0, 140, 106, 1.0, 42.0, "Normal asit-baz dengesi"),
])
def test_venoz_normal_basligi(ph, pco2, na, cl, laktat, albumin, beklenen):
    assert analiz("venous", ph, pco2, na, cl, laktat, albumin).headline.dominant_mechanism == beklenen


@pytest.mark.parametrize("albumin,beklenen", [
    (40.0, "Anyon açığı düşük (1.0); Na, Cl ve albümini doğrulayın."),
    (None, "Anyon açığı düşük (0.5); Na ve Cl’yi doğrulayın."),
])
def test_normal_basligi_dusuk_anyon_acigini_gizlemez(albumin, beklenen):
    out = analiz("arterial", 7.40, 40, 135, 110, 1.0, albumin)
    assert out.headline.dominant_mechanism == beklenen
    metin = " ".join(x for n in out.cds_notes for x in (n.note, *n.lines))
    assert "doğrulanmalı" not in metin and "Ölçüm doğruysa düşün" in metin


def test_gercek_normal_arteriyel_degismez():
    assert analiz("arterial", 7.40, 40, 140, 104, 1.0, 42.0).headline.dominant_mechanism == "Normal asit-baz dengesi"
```

- [ ] **2. Kırıldığını gör:** `python -m pytest -q tests/test_baslik_guvencesi.py` → **15 failed, 4 passed**. Geçen dördü bugün doğru olan hastalardır.
- [ ] **3. Cümleyi ayır:** `_anyon_acigi_basligi` içinde `_gizli_asidoz` denetiminden sonraki cümle seçimini aynen `_gizli_asidoz_cumlesi`'ne taşı. Davranış değişmez.
- [ ] **4. `_baslik_guvencesi`'ni yaz:** 3.1'deki sıra birebir. "Başlık söylüyor mu" denetimi: küçük harfe çevrilmiş metinde `"anyon"` ve `"laktat"`. Sabitler: `CDS_UNMEASURED_MODERATE`, `CDS_LACTATE_MARKED`, `LACTATE_THRESHOLD`, `CDS_AG_LOW`, `SAMPLE_RANGES["venous"].pco2[1]`; sayıyı elle yazma. Ek: `f"{metin.removesuffix('.')}; {', '.join(ekler)}."`.
- [ ] **5. Bağla:** `analyze_stewart` içinde `headline = generate_headline(...)` satırından hemen sonra `headline.dominant_mechanism` bu fonksiyondan geçer. Başka yerden çağrılmaz.
- [ ] **6. Yorumsuz başlıklar:** `baslik_normal`, `_VENOZ_PCO2_BASLIGI` ile başlayan başlıkta da doğru; `kontrol_gerekli`, "doğrulayın." ile biten başlıkta da doğru olsun.
- [ ] **7. Not tekrarı:** `_basligi_yinelemeyen_notlar`: başlık "Anyon açığı düşük" ile başlıyorsa `dusuk_anyon` notunun ana cümlesi boşalır, yalnız `ag_low_causes` satırı kalır.
- [ ] **8. Eski testler:** 5. bölümün "1" satırları.
- [ ] **9. Doğrula:** `python -m pytest -q` → **883 passed**. Raporla ve dur.

## Görev 2: Tekrarlar ve ifadeler (`core.py`, `constants.py`, `ui_components.py`)

**Dosyalar:** oluştur `tests/test_ekran_tekrari.py`; değiştir üç dosya; 5. bölümün "2" satırları.
**Kullandığı:** Görev 1'in `_baslik_guvencesi` çıktısı.

- [ ] **1. Testi yaz:** `tests/test_ekran_tekrari.py`

```python
"""Ekranda aynı cümle iki kez yazılmaz (Faruk'un onayı, 2026-12-28). Hastalar uydurmadır."""
import collections
import re

import pytest

from core import StewartInput, analyze_stewart

HASTALAR = {
    "normal": ("arterial", 7.40, 40, 140, 104, 1.0, 42.0),
    "dka": ("arterial", 7.18, 22, 132, 98, 2.2, 42.0),
    "laktik": ("arterial", 7.15, 26, 138, 104, 8.5, 38.0),
    "hiperkloremik": ("arterial", 7.28, 34, 142, 116, 1.2, 38.0),
    "kusma": ("arterial", 7.50, 46, 138, 90, 1.5, 42.0),
    "akut hiperkapni": ("arterial", 7.21, 68, 140, 102, 1.0, 36.0),
    "kronik hiperkapni": ("arterial", 7.36, 62, 140, 94, 1.0, 40.0),
    "salisilat": ("arterial", 7.44, 20, 140, 102, 2.5, 40.0),
    "yorulan dka": ("arterial", 7.05, 38, 132, 96, 2.0, 42.0),
    "eksik girdi": ("arterial", 7.25, 30, 138, 100, None, None),
    "venöz normal": ("venous", 7.37, 46, 140, 104, 1.0, 42.0),
    "venöz hiperkapni": ("venous", 7.22, 85, 140, 98, 1.0, 42.0),
    "venöz hiperventilasyon": ("venous", 7.50, 30, 139, 105, 1.0, 42.0),
    "venöz ayrılamayan": ("venous", 7.33, 70, 140, 94, 1.0, 42.0),
    "venöz pCO₂ yüksek": ("venous", 7.31, 59, 140, 102, 1.0, 42.0),
    "venöz eksik girdi": ("venous", 7.25, 45, 138, 100, None, None),
}


def ekran(hasta, mode):
    tur, ph, pco2, na, cl, laktat, albumin = hasta
    out = analyze_stewart(StewartInput(ph=ph, pco2=pco2, na=na, cl=cl, lactate=laktat, albumin_gl=albumin,
                                       sample_type=tur), mode)[0]
    h = out.headline
    return h, [t for t in (h.dominant_mechanism, h.respiratory_status, h.pattern_note, *h.significant_mechanisms,
                           *(x for n in out.cds_notes for x in (n.note, *n.lines)),
                           *out.warnings, *out.soft_warnings) if t]


@pytest.mark.parametrize("mode", ["quick", "advanced"])
@pytest.mark.parametrize("ad", HASTALAR)
def test_ayni_cumle_iki_kez_yazilmaz(ad, mode):
    _, metinler = ekran(HASTALAR[ad], mode)
    parcalar = [re.sub(r"[\s.;:]+$", "", p).lower() for m in metinler for p in re.split(r"(?<=[a-zçğıöşü₂)])[.;] ", m)]
    tekrar = [p for p, n in collections.Counter(parcalar).items() if n > 1]
    assert not tekrar


@pytest.mark.parametrize("ad", ["venöz hiperkapni", "venöz hiperventilasyon", "venöz ayrılamayan", "venöz pCO₂ yüksek"])
def test_arteriyel_gaz_istegi_bir_kez_yazilir(ad):
    _, metinler = ekran(HASTALAR[ad], "quick")
    assert " ".join(metinler).lower().count("arteriyel gaz") == 1


@pytest.mark.parametrize("ad", ["eksik girdi", "venöz eksik girdi"])
def test_girilmeyen_deger_bir_kez_soylenir(ad):
    metin = " ".join(ekran(HASTALAR[ad], "quick")[1]).lower()
    assert metin.count("laktat girilmedi") == 1 and metin.count("albümin girilmedi") == 1


def test_uyusmayan_be_solunum_yorumu_yazdirmaz():
    out = analyze_stewart(StewartInput(ph=7.18, pco2=22, na=132, cl=98, lactate=2, albumin_gl=40, be=18), "quick")[0]
    assert out.headline.dominant_mechanism.endswith("kontrol edin.")
    assert out.headline.respiratory_status == "" and out.mechanism_analysis.respiratory_status == ""


def test_r5_yuksek_anyon_acikli_baslikta_gaz_istegi_kaybolmaz():
    # Başlık arteriyel gazı söylemediği için not söylemeli
    _, metinler = ekran(("venous", 7.46, 24, 140, 100, 1.5, 42.0), "quick")
    assert "arteriyel gaz" not in metinler[0] and "arteriyel gazla doğrulanmalı" in " ".join(metinler)
```

- [ ] **2. Kırıldığını gör:** çalıştır, sayıyı ve kırılan adları rapora yaz. "venöz hiperkapni" ve `test_uyusmayan_be_…` mutlaka kırılmalı; bugün zaten doğru olan hastalar geçer.
- [ ] **3. Metinler:** 3.2 tablosu. `chloride_mild` notunda `chloride_na_low` satırı artık eklenmez (aynı bilgi); belirgin hiperkloremide kalır.
- [ ] **4. Eksik değer:** `_olculmemis_anyon_notu` artık `albumin_missing` ve `lactate_missing` satırlarını yazmaz; iki anahtar `CDS_NOTES`'tan silinir. `anion_causes_no_lactate` kalır.
- [ ] **5. Hızlı mod uyarısı:** `analyze_stewart`'taki "… girilmedi; ileri analiz için Gelişmiş mod gerekir." uyarısı ve kullanılmayan `_IYON_ADI` kalkar. `SID_FULL_APPROXIMATE` bayrağı kalır.
- [ ] **6. Venöz solunum satırı:** kod R4/R5/R6 **ve** başlıkta "arteriyel gaz" geçiyorsa `respiratory_status` = `resp_short`. Öteki hastalarda bugünkü satır kalır.
- [ ] **7. Venöz not:** `_BASLIK_NOT_TEKRARI`'na ekle: ("Asidemi metabolik olarak", "Hiperkapni olabilir"), ("Asidemi ve yüksek anyon açığı", "Hiperkapni olabilir"), ("Alkalemi metabolik olarak", "Hiperventilasyon olabilir"). "Alkalemi ve yüksek anyon açığı" **eklenmez** (4. bölüm, 2). R6 başlığında ("Baz fazlası ve yüksek venöz pCO₂") `venoz_solunum` notu hiç yazılmaz.
- [ ] **8. Fazla not:** `_venoz_solunum_notu`'nun son dalı (pCO₂ > 58) ve `note_high_pco2`, `note_high_pco2_line` metinleri kalkar; solunum satırı aynı şeyi zaten söylüyor.
- [ ] **9. Uyuşmayan BE:** başlık "kontrol edin." ile bitiyorsa ve `be_uyusmuyor` ise solunum satırı iki yerde de boşalır (4. bölüm, 5).
- [ ] **10. Streamlit simgesi:** `ui_components.py`'de yeşil yalnız "normal" ya da "belirgin asit-baz bozukluğu yok" ile **başlayan** başlığa verilir.
- [ ] **11. Eski testler:** 5. bölümün "2" satırları.
- [ ] **12. Doğrula:** `python -m pytest -q` → **922 passed**. Raporla ve dur.

## Görev 3: Web arayüzü

**Dosyalar:** oluştur `web/app/lib/tekrar.test.ts`; değiştir `web/app/lib/sonuc.ts`, `components/SonucEkrani.tsx`, `SidBolumu.tsx`, `TemelDegerler.tsx`; 5. bölümün "3" satırları. Önce `web/AGENTS.md`'yi oku.

**Sağladığı arayüz:** `export function kontrolIsteniyor(sonuc: Sonuc): boolean` (bugün dışa açık değil), `export function sigEksikCumlesi(sonuc: Sonuc): string | null`.

- [ ] **1. Testi yaz:** `web/app/lib/tekrar.test.ts`

```ts
import { describe, expect, it } from "vitest";
import { katkilar, kontrolIsteniyor, ozetSatirlari, sigEksikCumlesi, uyariGruplari, type Sonuc } from "./sonuc";

// Uydurma hastalar; alanlar çekirdeğin gerçek çıktısından
function hasta(ek: object, baslik = "", solunum = ""): Sonuc {
  return {
    be_used: 6.8,
    sid_effect: 4,
    albumin_effect: 0,
    lactate_effect: -1,
    residual_effect: 3.8,
    headline: {
      dominant_mechanism: baslik,
      significant_mechanisms: [],
      contributing_mechanisms: [],
      respiratory_status: solunum,
    },
    ...ek,
  } as unknown as Sonuc;
}

describe("katkı başlığı solunumsal tabloda yön söylemez", () => {
  it.each(["venous_acidemia", "venous_alkalemia", "venous_ambiguous", "primary_resp_acidosis_chronic"])("%s", (kod) => {
    expect(katkilar(hasta({ compensation_code: kod }), 2).baslik).toBe("Hangi etki ne yönde?");
  });

  it("metabolik tabloda yön söylenir", () => {
    expect(katkilar(hasta({ compensation_code: "appropriate" }), 2).baslik).toBe("Alkaloza ne katkıda bulunuyor?");
  });
});

describe("tekrar eden metinler", () => {
  it("başlık primer solunumsal bozukluğu söylüyorsa satırda yalnız beklenen değer kalır", () => {
    const s = hasta(
      { compensation_details: "Beklenen HCO3- (akut): 26.8" },
      "Primer respiratuvar asidoz ile uyumlu (akut)",
      "Primer respiratuvar asidoz ile uyumlu",
    );
    expect(ozetSatirlari(s)).toEqual([{ ad: "Solunumsal yanıt", deger: "Beklenen HCO₃⁻ (akut): 26.8" }]);
  });

  it("tek katkı varken '12.7 = 12.7' yazılmaz", () => {
    const s = hasta({ be_used: -12.7, sid_effect: 0, albumin_effect: null, lactate_effect: null, residual_effect: -12.7 });
    expect(katkilar(s, 2).toplam).toBe("12.7 mEq/L baz açığı");
  });

  it("SIG hesaplandıysa eksik uyarısı yalnız SID bölümünde yazılır, hesaplanamadıysa sayfa sonunda kalır", () => {
    const sig = "SIG yorumlanmadı: Ca²⁺ girilmediği için SIG olduğundan düşük çıkabilir.";
    const sid = "Tam ve etkin SID, Ca²⁺ olmadan yaklaşık hesaplandı.";
    const uyari = { warnings: [sig], soft_warnings: [sid] };
    expect(uyariGruplari(hasta({ ...uyari, sig: 4.2 }))).toEqual({ ust: [], alt: [] });
    expect(sigEksikCumlesi(hasta({ ...uyari, sig: 4.2 }))).toBe(sig);
    expect(uyariGruplari(hasta({ ...uyari, sig: null })).alt).toEqual([sig, sid]);
  });

  it("başlık 'kontrol edin' diyorsa katkı grafiği gizlenir", () => {
    expect(kontrolIsteniyor(hasta({}, "Asidemi; girilen BE, pH ve pCO₂ ile uyuşmuyor, değerleri kontrol edin."))).toBe(true);
    expect(kontrolIsteniyor(hasta({}, "Normal asit-baz dengesi"))).toBe(false);
  });
});
```

- [ ] **2. Kırıldığını gör:** `npm test`.
- [ ] **3. Katkı başlığı:** `compensation_code` `primary_resp…` ya da R4/R5/R6 ise `katkilar` yön söylemeyen düzeni ("Hangi etki ne yönde?") kullanır.
- [ ] **4. Katkı grafiği:** `kontrolIsteniyor(sonuc)` doğruysa `SonucEkrani` `MekanizmaListesi`'ni çizmez.
- [ ] **5. Satır metinleri:** girilmeyen değer varken artık satırında yalnız "Girilmeyen … etkisini de içerir; ayrı yorumlanmamalıdır." Hızlı modun varsayılan metni "Diğer mekanizmaların açıklamadığı pay." Tek katkı varsa toplam satırında eşitlik yazılmaz.
- [ ] **6. Solunum satırı:** başlık solunum durumuyla başlıyorsa ve `compensation_details` varsa yalnız ayrıntı yazılır; bu satırda "HCO3-" → "HCO₃⁻".
- [ ] **7. SIG eksikliği:** `AYRINTI_UYARILARI = ["Tam ve etkin SID", "SIG yorumlanmadı"]`. `sonuc.sig` hesaplandıysa bu uyarılar sayfa sonunda yazılmaz; `SidBolumu`'nun kutusunda `sigEksikCumlesi` bir kez yazılır, "Eksik alanlara git" düğmesi kalır. Eksikte sağ üstteki etiket ve "Yorumlanmadı: …" cümlesi gizlenir.
- [ ] **8. Dipnot:** `TemelDegerler`'deki "Albümin girilmediği için düzeltilmiş değer hesaplanamadı." kalkar.
- [ ] **9. Doğrula:** `npm test` → **205 geçer**; `npm run lint` ve `npm run build` temiz.
- [ ] **10. Gözle bak:** masaüstü ve 375 px'te şu dört hasta: venöz 7.22/85/140/98; arteriyel 7.25/30/138/100 (laktat, albümin boş); arteriyel 7.21/68/140/102; gelişmiş modda Ca, Mg, fosfat boş DKA. Bakamıyorsan raporda "bakılmadı" yaz.

## Görev 4: Kalıcı önlem, belgeler ve son denetim

- [ ] **1.** Kök `AGENTS.md`, 9. bölümün ("Klinik hassasiyet") sonuna aynen ekle:

```markdown
- **Başlık kuralı:** Önemli bulgu (kalan anyon açığı ≥ 15, laktat > 4, "normal" başlıkta laktat > 2 ya da
  venöz pCO₂ > 58) başlıktan düşmez. Bunu `core._baslik_guvencesi` sağlar, `tests/test_baslik_guvencesi.py`
  komşu hastalarla sınar. Yeni başlık dalı bu fonksiyonu atlayamaz.
- **Önce test:** Yeni eşik ya da başlıkta önce sınırın **iki yanındaki** hastanın testi yazılır ve kırıldığı görülür.
- **Tekrar yok:** Yeni ekran metni eklenince o hasta `tests/test_ekran_tekrari.py`'deki `HASTALAR`'a eklenir.
```

- [ ] **2.** `CHANGELOG.md` "[Yayımlanmadı]" bölümünün sonuna "### Başlık güvencesi ve sade metinler" ekle: K1, K2, K4, K5 birer madde; **arteriyel başlıkların da değiştiğini** açıkça yaz.
- [ ] **3.** `sayilar.py`'yi yeniden çalıştır (`sonra.txt`); `once.txt` ile **birebir aynı** olmalı. Değilse dur.
- [ ] **4. Test gerçekten koruyor mu:** `_baslik_guvencesi`'nin ilk satırına geçici `return metin` koy; `test_baslik_guvencesi.py` 15 hata vermeli. Satırı geri al, 922 testin geçtiğini gör. İkisini de rapora yaz.
- [ ] **5.** `git diff --check` temiz; `git status --short` yalnız bu planın dosyalarını gösterir; commit yok.

## 6. Rapor

Her görevin raporunu `docs/superpowers/reports/2026-12-28-baslik-gorev-N.md` dosyasına yaz (geçen planın raporları bulunamadı). İçinde: başlangıç sayısı, yeni testin kırıldığını gösteren çıktı, değişen dosyalar, bitiş sayısı ve beklenenle farkı, plandan her sapma, bakılmayanlar. "Tamamlandı" tek başına rapor değildir.

## 7. Bu planın dışında (Faruk'la ayrıca konuşulacak)

- Arteriyel pCO₂ 62.5'te pH 7.40 "kronik respiratuvar asidoz", 7.41 "hipokloremik metabolik alkaloz" diyor.
- Venöz yorulan DKA (pH 7.05, pCO₂ 44, HCO₃ 12): K11 sınırı 46 olduğu için uyarı çıkmıyor.
- pH ve BE normalken klor yüksekliği ile düşük albüminin birbirini gizlediği hasta.
