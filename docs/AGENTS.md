# AGENTS.md — Stewart Asit-Baz Analizi

> Bu dosya, AI kodlama ajanlarının projeyi hızlıca anlaması ve doğru değişiklikler yapması için yazılmıştır. Proje hakkında ön bilgisi olmayan bir ajanın ihtiyaç duyacağı tüm kritik bilgiler burada toplanmıştır.

---

## 1. Proje Özeti

**Ad:** Stewart Asit-Baz Analizi  
**Versiyon:** v5.0.0  
**Tür:** Streamlit tabanlı web uygulaması  
**Amaç:** Kan gazı sonuçlarını Stewart-Fencl fizikokimyasal yaklaşımı ile analiz eden, fizyolojiye dayalı eğitim ve yorum aracı; tanı koymaz, klinik karar vermez.  
**Dil:** Türkçe (kod yorumları, docstring'ler, UI metinleri, dokümantasyon tamamen Türkçedir).  
**Kritik Uyarı:** Bu araç tanı koymaz ve tedavi önerisi vermez. Eğitim amaçlıdır. Tüm çıktılarda "fizyolojik mekanizma tanımlar; tanı veya tedavi önerisi değildir" anlayışı hakimdir.

---

## 2. Teknoloji Yığını (Technology Stack)

| Katman | Teknoloji | Versiyon |
|--------|-----------|----------|
| Dil | Python | 3.12 |
| Web UI | Streamlit | >=1.28.0 |
| Veri İşleme | Pandas, NumPy | >=2.0.0, >=1.24.0 |
| Görselleştirme | Plotly | >=5.18.0 |
| Test | pytest, pytest-cov | >=7.4.0, >=4.1.0 |
| Konteyner | Docker | python:3.12-slim |
| IDE | VS Code / GitHub Codespaces | devcontainer.json mevcut |

**Not:** `pyproject.toml` ve `setup.py` yoktur. Python tarafı düz `requirements.txt` ile yönetilir. React arayüzü için ek olarak `api/requirements.txt` (FastAPI) ve `web/package.json` (Next.js 16, React 19, TypeScript, Vitest) vardır; ikisi de Streamlit uygulamasının bağımlılıklarına karışmaz.

---

## 3. Proje Yapısı

Streamlit uygulamasının kaynak dosyaları proje kökündedir (flat yapı). React arayüzü için `api/` ve `web/` alt dizinleri, ortak yardımcılar için kökte `services.py` vardır.

```
.
├── app.py              # Ana UI orchestrator — Streamlit sayfa yapısı, batch mod, sidebar
├── core.py             # Hesaplama motoru — tüm dataclass'lar ve analiz mantığı
├── constants.py        # Sabitler — eşik değerler, literatür referansları, hazır vakalar, UI metinleri, SAMPLE_RANGES / VENOUS_TEXTS
├── ui_components.py    # UI bileşenleri — Streamlit render fonksiyonları, değer göstergeleri
├── visualization.py    # Görselleştirme — Plotly grafikleri (Gamblegram, SID waterfall, katkı grafiği, pH gauge)
├── validation.py       # Validasyon — Girdi temizleme, 3-katmanlı validasyon, CSV satır validasyonu, Na/Cl swap tespiti, parse_sample_type
├── logger.py           # Loglama — Yapılandırılmış log fonksiyonları, klinik bağlam desteği
├── tests/
│   ├── test_cds_differential.py  # CDS diferansiyel modül testleri
│   ├── test_core.py              # Birim testleri — Temel hesaplama, SID, SIG, katkı analizi, headline
│   ├── test_regression.py        # Regresyon testleri — Kritik düzeltmelerin doğrulanması
│   ├── test_ui_imports.py        # UI import duman testleri
│   └── test_validation.py        # Edge case testleri — Kirli girdi, CSV işleme, birim algılama
├── services.py         # Çerçevesiz ortak yardımcılar — process_batch, check_be_sign_error (Streamlit ve API kullanır)
├── api/                # FastAPI katmanı (main.py, schemas.py, batch.py) — hesaplama yapmaz, core.py'yi çağırır
├── web/                # Next.js arayüzü (app/components, app/lib, openapi.json, api-types.ts)
├── scripts/            # dev.ps1 (API + web birlikte), export_openapi.py (OpenAPI şemasını web/'e yazar)
├── requirements.txt    # Bağımlılıklar (Streamlit)
├── api/requirements.txt  # API bağımlılıkları (fastapi, uvicorn, httpx2)
├── Dockerfile          # Üretim konteyneri
└── .devcontainer/devcontainer.json  # VS Code / Codespaces yapılandırması
```

`tests/` altına ayrıca `test_api.py`, `test_api_batch.py` (API; çekirdekle altın testler), `test_services.py`, `test_app_bd.py` ve `test_app_ileri_alanlar.py` (Streamlit, `AppTest`) ile klinik denetim testleri eklenmiştir: `test_primer_bozukluk.py`, `test_kompanzasyon_formulleri.py`, `test_sig_yorumu.py`, `test_cds_esikleri.py`, `test_cds_notlari.py`, `test_app_anyon_acigi.py`, `test_headline.py`, `test_klinik_dil.py`, `test_birimler.py`, `test_giris_guvenligi.py`. Venöz mod testleri: `test_venoz_kurallar.py` (aralıklar, sınıflama, başlık, solunum satırı ve notlar), `test_venoz_csv.py` (`parse_sample_type`, toplu CSV, işaret denetimi, `output_to_dict`), `test_app_venoz.py` (Streamlit venöz mod, `AppTest`).

### Modül Sorumlulukları

- **`app.py`**: Streamlit sayfa konfigürasyonu, sidebar (mod seçimi, hazır vakalar, batch mod), hızlı/gelişmiş analiz formları, batch CSV işleme, türetilmiş değerler (HCO3/BE) doğrulama bölümü. `core.py`'den `analyze_stewart()`'ı çağırır, `ui_components.py`'den render fonksiyonlarını kullanır.
- **`core.py`**: Projenin en büyük ve en kritik dosyası. `StewartInput`, `StewartOutput`, `SIDValues`, `MechanismAnalysis`, `Headline`, `CDSNote` gibi tüm dataclass'ları içerir. `analyze_stewart()` ana fonksiyonu buradadır. SIG hesaplama, kompanzasyon değerlendirmesi, dominant bozukluk tespiti, mekanizma analizi, headline oluşturma tamamen bu dosyadadır.
- **`constants.py`**: Tüm klinik eşik değerler (pH, pCO2, elektrolitler, SID, SIG, BE), literatür referansları (Stewart-1983, Figge-1991, Figge-1992, Fencl-2000, Berend-2014, Kellum-2007, Morgan-2009, Story-2016), validasyon mesajları, 3-katmanlı validasyon modeli (`PHYSIOLOGIC_LIMITS`, `EXTREME_THRESHOLDS`, `REFERENCE_RANGES`), hazır vakalar (`SAMPLE_CASES`), UI metinleri (`UI_TEXTS`), CDS not şablonları (`CDS_NOTES`), klasik karşılaştırma mesajları (`CLASSIC_COMPARISON`), örnek türü aralıkları ve kuralları (`SAMPLE_RANGES`, `VENOUS_PCO2_RULE_OUT`, `VENOUS_PCO2_MARGIN`, `VENOUS_TEXTS`).
- **`ui_components.py`**: `render_headline()`, `render_basic_values()`, `render_contribution_breakdown()`, `render_sid_table()`, `render_stewart_params()`, `render_anion_gap()`, `render_compensation()`, `render_classic_comparison()`, `render_cds_notes()`, `render_soft_warnings()`, `render_warnings()`, `render_footer()` fonksiyonları. Emoji ve renk kodlamalı değer göstergeleri (`get_value_indicator()`).
- **`visualization.py`**: `create_gamblegram()`, `create_contribution_chart()`, `create_sid_waterfall()`, `create_ph_gauge()` Plotly figürleri ve bunların Streamlit'te render edilmesi.
- **`validation.py`**: `sanitize_numeric()` (virgül ondalık ayırıcı, boşluk temizleme, NaN/inf kontrolü), `parse_sample_type()` (arterial/venöz hücresini okur), `validate_input_dict()` (sözlük validasyonu), `validate_csv_row()` (CSV satır validasyonu), `detect_albumin_unit()` (g/dL vs g/L otomatik algılama), `analyze_na_cl_swap_suspicion()` (Na/Cl kolon yer değiştirme şüphesi — ASLA otomatik düzeltme yapmaz, sadece raporlar).
- **`logger.py`**: `log_user_action()`, `log_calculation_warning()`, `log_analysis_error()`, `log_batch_progress()`, `log_analysis_start()`, `log_analysis_complete()`, `log_extreme_value()`, `log_mechanism_result()`, `log_sid_calculation()`, `log_compensation_assessment()`, `log_debug()`. Tüm loglar JSON yapısında detay içerir. Hasta kimlik bilgisi (PHI) loglanmaz.

---

## 4. Derleme ve Çalıştırma Komutları

### Yerel Geliştirme
```bash
pip install -r requirements.txt
streamlit run app.py
```
Uygulama varsayılan olarak `http://localhost:8501` adresinde açılır.

### React/Next.js arayüzü
```bash
pip install -r requirements.txt -r api/requirements.txt
cd web && npm install && cd ..
.\scripts\dev.ps1                       # Windows: API (8000) + web (3000)
# ya da iki terminalde: uvicorn api.main:app --port 8000   ve   cd web && npm run dev
```
- API durumsuzdur; değer saklamaz. Hesaplama `core.py`'dedir, `api/` yalnızca çağırır ve JSON'a çevirir.
- Web arayüzü klinik sayı hesaplamaz: gösterilen değerler çekirdek çıktısından ve `/api/meta`'dan gelir (eşikler, sınırlar, referans aralıkları arayüzde sabit yazılmaz).
- API şeması değişirse: `python scripts/export_openapi.py`, ardından `cd web && npm run api:tipleri`. `tests/test_api.py::test_committed_openapi_schema_is_current` ve CI'daki git-diff adımı eski şemayı yakalar.

### Docker
```bash
docker build -t stewart-analyzer .
docker run -p 8501:8501 stewart-analyzer
```
- `Dockerfile`: `python:3.12-slim` tabanlı, root olmayan kullanıcı (`appuser`), healthcheck `/_stcore/health` endpoint'ine ping atar.
- Streamlit ortam değişkenleri: `STREAMLIT_SERVER_PORT=8501`, `STREAMLIT_SERVER_ADDRESS=0.0.0.0`, `STREAMLIT_SERVER_HEADLESS=true`.

### Devcontainer (VS Code / GitHub Codespaces)
`.devcontainer/devcontainer.json` yapılandırması mevcuttur. Açıldığında otomatik olarak bağımlılıklar yüklenir ve `streamlit run app.py` çalıştırılır.

---

## 5. Test Talimatları

### Tüm Testler
```bash
pytest -v
```

### Belirli Test Dosyaları
```bash
pytest tests/test_core.py -v           # Hesaplama motoru birim testleri
pytest tests/test_validation.py -v     # Edge case ve kirli girdi testleri
pytest tests/test_regression.py -v     # Kritik düzeltme regresyon testleri
pytest tests/test_cds_differential.py -v   # CDS diferansiyel modül testleri
pytest tests/test_ui_imports.py -v         # UI import duman testleri
pytest tests/test_api.py tests/test_api_batch.py -v   # HTTP API (FastAPI TestClient)
```

### Web arayüzü testleri
```bash
cd web
npm test          # Vitest (app/lib/*.test.ts)
npm run lint
npm run build
```
Tarayıcıda uçtan uca denetim (başsız tarayıcı + axe-core erişilebilirlik) depoda tutulmaz; sonuçları PR açıklamasında raporlanır.

### Coverage
```bash
pytest --cov=. --cov-report=html
```

### Test Dosyalarının Amaçları
- **`tests/test_core.py`**: `calculate_hco3()`, `calculate_be()`, SID hesaplamaları, SIG yorumlama, katkı ayrıştırma (`generate_contribution_breakdown`), headline oluşturma, mekanizma analizi.
- **`tests/test_validation.py`**: `sanitize_numeric()`'ın virgül ondalık, boşluk, NaN, boş string gibi kirli girdilerle başa çıkması; `validate_input_dict()`; `validate_csv_row()`; `detect_albumin_unit()`; batch validasyon.
- **`tests/test_regression.py`**: Primer respiratuvar bozukluk tanıma, SIG yanlış flaglenme, çelişkili çıktı, kronik respiratuvar bozukluklar, mikst bozukluklar gibi kritik fonksiyonelliğin regresyonunu önler.
- **`tests/test_venoz_kurallar.py`**: `SAMPLE_RANGES` aralıkları, venöz durum kodları (R4–R6), başlıklar (plan 6. bölümdeki bütün vakalar), venözde respiratuvar tanı adının geçmemesi, solunum satırı ve `venoz_solunum` notları, laktat notunun yalnız laktat > 2'de eklenmesi.
- **`tests/test_venoz_csv.py`**: `parse_sample_type()`, CSV'de `sample_type` sütunu (yoksa arteriyel, boş/tanınmayan hücre satır hatası), `output_to_dict` / `dict_to_input` tür taşıması, `check_be_sign_error` venöz sınırları.
- **`tests/test_app_venoz.py`**: Streamlit'te tür seçimi olmadan analizin kapalı olması, venöz not, hazır vakanın türü Arteriyel yapması, toplu mod bildirimi, göstergeler, pH gauge bandı ve indirilen CSV.

---

## 6. Kod Stili ve Geliştirme Kuralları

### Dil Kuralı (Kritik)
**Tüm kod yorumları, docstring'ler, değişken açıklamaları ve UI metinleri Türkçe olmalıdır.** İngilizce katkılar yapılacaksa bile mevcut Türkçe dokümantasyonun üzerine yazılmamalı, Türkçe korunmalıdır.

### Tanı Dışı Dil Kuralı (Kritik)
Uygulama bilerek tanısal terimlerden kaçınır. Örnekler:
- ❌ "Ketoasidoz" → ✅ "Ölçülmemiş anyon aracılı metabolik asidoz"
- ❌ "Laktik asidoz" → ✅ "Laktat aracılı metabolik asidoz"
- ❌ "HAGMA / NAGMA" → ✅ "Yüksek anyon gap metabolik asidoz" / "Normal anyon gap metabolik asidoz" (sadece klasik karşılaştırma bölümünde)

Yeni özellikler eklerken bu felsefeye sadık kalınmalıdır.

### Sabitler ve Eşik Değerler
- Tüm klinik eşik değerler `constants.py`'de tanımlanır.
- Her eşik değerin üzerinde literatür referansı yorum satırı bulunur (örn. `# Referans: [BEREND-2014]`).
- Yeni bir eşik değeri eklerken mutlaka fizyolojik gerekçe ve varsa literatür kaynağı eklenmelidir.
- Sabit isimleri `SCREAMING_SNAKE_CASE` ile yazılır.

### Dataclass Kullanımı
Proje yoğun şekilde `@dataclass` kullanır:
- `StewartInput` — analiz girdisi
- `StewartOutput` — analiz çıktısı
- `ValidationResult` — validasyon sonucu
- `SIDValues` — 3 katmanlı SID değerleri
- `MechanismAnalysis` — mekanizma analizi
- `Headline` — özet sonuç satırı
- `CDSNote` — yorum notu (iç adı CDS; ekranda "Yorum Notları")
- `ClassicComparison` — klasik yaklaşım karşılaştırması

Yeni bir veri yapısı eklerken `typing` modülünden `Optional`, `List`, `Dict`, `Tuple` kullanın. Alanlar için Türkçe docstring yazın.

### Fonksiyon İmzaları
- Analiz fonksiyonları `Tuple[StewartOutput, ValidationResult]` döner.
- `Optional[float]` kullanımı yaygındır; eksik parametreler `None` ile temsil edilir.
- Yuvarlama: Hesaplama sonuçları genellikle `round(value, 1)` ile 1 ondalığa yuvarlanır.

---

## 7. Mimari ve Analiz Modelleri

### Üç Katmanlı Validasyon Modeli
`constants.py` ve `validation.py`'de uygulanır:

1. **Fizyolojik Limitler (`PHYSIOLOGIC_LIMITS`)**: Hard reject. Bu sınırların dışındaki değerler fizyolojik olarak imkansız kabul edilir ve analiz reddedilir. Örnek: pH < 6.50 veya > 7.90.
2. **Ekstrem Eşikler (`EXTREME_THRESHOLDS`)**: Fizyolojik olarak mümkün ama nadir ve kritik. Uyarı verilir ama analiz devam eder. Örnek: pH < 7.0 (şiddetli asidemi), pCO2 > 120 (şiddetli hiperkapni), laktat > 10 (şok düzeyi).
3. **Referans Aralıkları (`REFERENCE_RANGES`)**: Sağlıklı bireylerdeki tipik değerler. Bilgilendirme amaçlı, kısıtlayıcı değil.

### Katkı Tabanlı Mekanizma Analizi (Contribution-Based Analysis)
`core.py`'deki `analyze_mechanisms()` ve `determine_metabolic_dominance()` fonksiyonlarında uygulanır:

- Mekanizmalar sadece varlıklarına göre değil, **mutlak mEq/L katkılarına** göre sıralanır.
- Dominant: ≥50% katkı
- Anlamlı (significant): 25-50% katkı
- Katkıda bulunan (contributing): 10-25% katkı
- Minimal: <10% katkı
- Laktat için özel eşikler vardır: ≥50% dominant, ≥25% anlamlı, >0% katkıda bulunan.
- Listeye yalnızca etkisi 2 mEq/L'den büyük olan mekanizmalar girer (`CLINICAL_SIGNIFICANCE_THRESHOLD`; laktat için `LACTATE_THRESHOLD`). BE büyükken yüzdesi 10'un altında kalan bir mekanizma da bu koşulu sağlıyorsa gösterilir.

### Koşullu SIG Yorumlaması (Kritik)
`core.py`'deki `analyze_stewart()` ve `analyze_mechanisms()`'ta uygulanır.

SIG (Strong Ion Gap) gelişmiş modda sayı olarak her zaman gösterilir, ama **SADECE** şu koşullarda yorumlanır:
- Panel tam: laktat, albümin, fosfat, K, iyonize Ca ve Mg girilmiş (`assess_sig_reliability()` → `reliable`)
- BE < -2 (metabolik asidoz; `CLINICAL_SIGNIFICANCE_THRESHOLD`)

SIG'in normali laboratuvara göre değişir; bu yüzden cümle SIG'in büyüklüğüne değil, yorum notlarıyla aynı "kalan" anyon açığı kademesine (15 / 20) bağlıdır.

Eksik panelde uyarı, eksik parametreyi ve SIG'in hangi yöne kaymış olabileceğini söyler (`SIG_MAY_BE_HIGH` / `SIG_MAY_BE_LOW`).

### Yorum notları
Metinler `constants.py` (`CDS_NOTES`), koşullar `core.py` (`generate_cds_notes()`) içindedir; her not Faruk'un onayıyla yazılmıştır. Notlar SIG'e değil "kalan" anyon açığına dayanır: albümine göre düzeltilmiş anyon açığı − laktat (< 15 az, 15–20 orta, ≥ 20 belirgin). Laktat ayrı nottur (> 2, > 4, > 10 mmol/L). Klor ve alkaloz notları yalnız aynı yönde metabolik bozukluk varken ve primer solunumsal bozukluk yokken çıkar. Girilen BE pH ve pCO₂ ile uyuşmuyorsa BE'ye dayanan notlar yazılmaz.

**Laktat yüksekliği SIG yorumunu engellemez:** SIG ve kalan etki laktattan zaten arındırılmıştır.

Kalan etki (BE − Na-Cl − albümin − laktat) iki modda da hesaplanır ve mekanizma olarak yalnızca BE < -2 iken listelenir. Laktat ya da albümin girilmemişse "ölçülmemiş anyon" denmez; "girilmeyen … etkisini de içerir" yazılır.

Değişiklik yaparken bu koşulları korumak zorunludur (`tests/test_sig_yorumu.py`).

### Dominant Bozukluk Tespiti Karar Sırası
"Primer bozukluk ne?" sorusunun tek kaynağı `assess_compensation()`'dır; başlık, yorum notları ve `determine_dominant_disorder()` aynı kararı kullanır. Bu karar başka bir yerde yeniden hesaplanmaz.

`assess_compensation()`:
1. Asidemi: BE < -2 ise primer metabolik asidoz; değilse pCO2 yüksekse primer respiratuvar asidoz. Alkalemi simetriktir.
2. pH normal, pCO2 ve BE aynı yönde anormal (kompanse tablo): primer bozukluk pH'ın 7.40'a göre tarafından seçilir; tam 7.40'ta iki yorum da yazılır.
3. pH normal, yukarıdaki kompanse tablo yok ve BE anormal: primer metabolik.
4. pH ve BE normal, pCO2 anormal: primer respiratuvar süreç.

`determine_dominant_disorder()` bu karara bileşenleri ekler:
1. Primer respiratuvar: HCO3 beklenen kronik kompanzasyonu aşıyorsa mikst.
2. Primer metabolik: metabolik bileşenler mEq/L büyüklüğüne göre sıralanır. Aynı yönlü ek respiratuvar bozukluk mikst sayılır; zıt yönlüde baskın süreç metabolik kalır. "Sınırda" kompanzasyon (metabolik asidoz ve alkalozda 2 < |fark| ≤ 5) bileşen eklemez.
3. Primer bozukluk bulunamadıysa normal ya da belirsiz durumlar.

### Kan Örneği Türü (Arteriyel / Venöz)
`StewartInput.sample_type` (`"arterial"` | `"venous"`, varsayılan `"arterial"`) tek hasta ve toplu analizde taşınır. Venöz kurallar yalnız `constants.py` ve `core.py`'dedir; API, Streamlit ve web yalnız seçimi iletir ve çekirdeğin döndürdüğünü gösterir. Yalnız periferik venöz kapsanır; santral venöz ve kapiller kapsam dışıdır. Şokta ve karma bozuklukta venöz değerler yanıltabilir. Venöz modun klinik doğrulaması yapılmamıştır. Dayanak: `docs/superpowers/plans/2026-12-27-venoz-mod.md` (3.6).

- **Kuralların yeri (`constants.py`):** `SAMPLE_RANGES` (arteriyel mevcut sabitlerden kurulur; venöz: pH 7.30–7.43, pCO₂ 38–58 mmHg, HCO₃ 22–30 mEq/L, BE −2…+4.5 mEq/L; sınır değerler normal), `VENOUS_PCO2_RULE_OUT` (45 mmHg, K2), `VENOUS_PCO2_MARGIN` (15 mmHg, K11), `VENOUS_TEXTS` (venöz başlık, solunum satırı ve not cümleleri), `UI_TEXTS` içindeki `arterial_notice`, `venous_notice`, `batch_sample_type_notice`. AG 15, kalan AG 15/20, laktat 2/4/10, K, albümin, SID ve ±2 etki eşiği iki türde aynıdır.
- **Çekirdekteki venöz işlevleri (`core.py`):** `_venoz_kod` (R4/R5/R6 → `VENOUS_ACIDEMIA` / `VENOUS_ALKALEMIA` / `VENOUS_AMBIGUOUS`; diğerleri `VENOUS_NOT_ASSESSED`), `_venoz_yanit_yetersiz` (K3 + K11; hem solunum satırı hem not kullanır), `_venoz_pco2_durumu` (solunum satırı), `_venoz_basligi` (R4–R6 başlığı), `_venoz_sinirda_ph_basligi` ("Hafif alkalemi"), `_venoz_solunum_notu` (en çok bir `venoz_solunum` notu, ilk uyan). Venözde `assess_compensation` beklenen pCO₂/HCO₃ için `None`, ayrıntı için `""` ve venöz durum kodunu döner; kompanzasyon yorumlanmaz. Katkı ayrıştırmada solunum etkisi `("Yorumlanmaz", 0.0, "venöz kan")` olur. Başlık, solunum satırı ve notlarda "respiratuvar asidoz/alkaloz" tanı adı geçmez. Laktat > 2 ise laktat notunun sonuna `VENOUS_TEXTS["note_lactate"]` eklenir.
- **Doğrulama (`validation.py`):** `parse_sample_type(value)` `arterial`/`arteriyel` → `"arterial"`, `venous`/`venöz`/`venoz` → `"venous"` (büyük/küçük harf ve kenar boşluğu önemsiz, `İ` → `i`), boş/NaN/tanınmayan → `None`. Toplu CSV'de `sample_type` sütunu yoksa bütün satırlar arteriyel sayılır; sütun varken boş ya da tanınmayan hücre satır hatasıdır (`sample_type arterial ya da venous olmalı`). `dict_to_input` aynı kuralı uygular. `output_to_dict` çıktısının ilk sütunu `ph`, son sütunu `sample_type`'tır.
- **İşaret denetimi:** `services.check_be_sign_error(ph, be, sample_type)` sınırları `SAMPLE_RANGES`'tan alır; venözde pH 7.30–7.43 ve BE −2…+4.5 kullanılır, sınır değerler hata sayılmaz.
- **Arayüz ve API:** Tek hasta analizinde Streamlit'te "Kan örneği" radio'su (`key="sample_type"`, `index=None`) ve web'de "Kan örneği" düğme grubu vardır; varsayılan tür yoktur, tür seçilmeden analiz yapılamaz ("Kan örneğinin türünü seçin."). Hazır vaka yüklemek seçimi Arteriyel yapar. Toplu modda tür seçici yoktur, `batch_sample_type_notice` gösterilir. API'de `AnalyzeRequest` ve `DerivedRequest` içinde `sample_type: Literal["arterial", "venous"] = "arterial"` vardır; `/api/meta` `venous_reference_ranges`, `venous_notice`, `batch_sample_type_notice` döner.

### Hazır Vakalar (Sample Cases)
`constants.py`'deki `SAMPLE_CASES` sözlüğü eğitim amaçlı vakalar içerir. Her vaka:
- `name`, `description`, `values`, `teaching_point` alanlarına sahiptir.
- Yeni bir hazır vaka eklerken `app.py`'deki sidebar seçim listesine otomatik olarak eklenir (key üzerinden).

---

## 8. Güvenlik ve Güvenlikle İlgili Hususlar

### Eğitim Amaçlı Sorumluluk Reddi
Uygulamanın her yerinde şu mesaj veya benzerleri görülür:
- `"Bu araç fizyolojik mekanizmaları tanımlar; tanı veya tedavi önerisi değildir."`
- `"Eğitim amaçlıdır. Klinik karar için uzman değerlendirmesi gerekir."`

Yeni UI bölümleri eklerken bu sorumluluk reddi metinlerini korumak veya benzerlerini eklemek gerekir.

### Girdi Güvenliği
- `validation.py`'deki `sanitize_numeric()` virgül ondalık ayırıcıyı (`7,40` → `7.40`), baştaki/sondaki boşlukları ve NaN/inf değerlerini işler. Sayı dışı karakter içeren değer (`7.3x`, `13 8`, `140 mmol/L`) temizlenip kabul edilmez; satır hatalı sayılır.
- `validate_input_dict()` ve `validate_csv_row()` üç katmanlı validasyon uygular.
- **Na/Cl Swap Tespiti**: `analyze_na_cl_swap_suspicion()` Na ve Cl kolonlarının yer değiştirmiş olabileceğini analiz eder ancak **ASLA otomatik düzeltme yapmaz**. Sadece şüpheyi raporlar ve kullanıcının karar vermesini bekler. Bu davranış değiştirilemez. Toplu analizde yüksek ve orta güvenli şüphede satırın durumu `OK` yerine `CHECK` olur.
- **Total Ca şüphesi (CSV)**: Ca > 1.6 mmol/L (`CA_TOTAL_SUPHE_ESIGI`) ise satır `CHECK` olur ve Ca hesaba katılmaz.
- **Birimler**: fosfat ve Mg mg/dL olarak da girilebilir (CSV'de `po4_mgdl`, `mg_mgdl`); aynı parametre iki birimde birden verilirse satır hatalıdır.
- **Aralık dışı BE, HCO3, albümin (CSV)**: değer kullanılmaz ve uyarı bunu açıkça söyler.
- **Örnek türü (CSV)**: `sample_type` sütunu yoksa bütün satırlar arteriyel sayılır; sütun varken boş, NaN ya da tanınmayan hücre satır hatasıdır (sessizce arteriyele düşülmez). Ayrıntı: "Kan Örneği Türü" bölümü.

### Loglama ve PHI (Hasta Kimlik Bilgisi)
- `logger.py`'deki `log_analysis_error()` sadece sayısal parametreleri loglar (`ph`, `pco2`, `na`, `cl`, vb.). Hasta adı, kimlik numarası, doğum tarihi gibi PHI asla loglanmaz.
- `log_user_action()` detayları 100 karakterle sınırlandırır ve string'e çevirir.
- Log seviyeleri: INFO (kullanıcı aksiyonları), WARNING (hesaplama uyarıları), ERROR (başarısız analizler), DEBUG (geliştirme detayları).

### BE İşaret Hatası Tespiti
- `services.py`'deki `check_be_sign_error(ph, be, sample_type="arterial")`, arteriyelde asidemide (pH < 7.35) BE > +2 ya da alkalemide (pH > 7.45) BE < -2 olduğunda olası işaret hatasını bildirir. Venözde sınırlar `SAMPLE_RANGES["venous"]`'tan gelir: asidemide (pH < 7.30) BE > +4.5 ya da alkalemide (pH > 7.43) BE < -2; sınır değerler hata sayılmaz. **Yalnızca uyarıdır, analizi durdurmaz:** bu birleşim solunumsal bozuklukta (örn. KOAH) fizyolojik olabilir.
- BD (baz açığı) işaretliyken negatif değer girilmesi çift işaret hatasıdır ve analizi durdurur (`core.validate_input`, `validation.validate_input_dict`).
- BD girişinde işareti yalnızca çekirdek çevirir; arayüz ham değeri ve bayrağı gönderir.

---

## 9. Ajanlar İçin Kritik Dosya Rehberi

| Değişiklik Amacı | Okunması Gereken Dosyalar |
|------------------|---------------------------|
| Yeni hesaplama / analiz mantığı | `core.py`, `constants.py` (sabitler), `tests/test_core.py` |
| Yeni UI bileşeni / sayfa düzeni | `app.py`, `ui_components.py`, `constants.py` (UI_TEXTS) |
| Yeni grafik / görselleştirme | `visualization.py`, `ui_components.py` (render fonksiyonları) |
| Yeni validasyon kuralı | `validation.py`, `constants.py` (VALIDATION_MESSAGES, limitler), `tests/test_validation.py` |
| Yeni eşik değer / klinik sabit | `constants.py` (tek kaynak), ardından etkilenen `core.py`, `validation.py` |
| Yeni log mesajı / log seviyesi | `logger.py`, `core.py` (log çağrıları) |
| Yeni hazır vaka | `constants.py` (SAMPLE_CASES), `app.py` (sidebar otomatik çeker) |
| Yeni CDS notu | `constants.py` (CDS_NOTES), `core.py` (generate_cds_notes) |
| Regresyon testi yazma | `tests/test_regression.py`, `tests/test_core.py` (örnekler) |
| Yeni API ucu / yanıt alanı | `api/main.py`, `api/schemas.py`, `tests/test_api.py`; ardından `scripts/export_openapi.py` + `npm run api:tipleri` |
| Web arayüzü bileşeni | `web/app/components`, `web/app/lib` (saf yardımcılar + Vitest testi), `web/app/globals.css` (tema değişkenleri) |
| Performans optimizasyonu | `core.py` (analyze_stewart ana fonksiyonu), `app.py` (Streamlit cache/SessionState) |

---

## 10. Sık Karşılaşılan Tuzaklar

1. **SIG'i her zaman yorumlamak**: SIG yalnızca tam panelde ve metabolik asidoz bağlamında yorumlanır. Primer respiratuvar bozukluk veya normal BE durumlarında yüksek SIG "ölçülmemiş anyon" olarak raporlanmamalıdır.
2. **Tanısal dil kullanmak**: "Ketoasidoz", "üremik asidoz", "laktik asidoz" gibi tanısal terimler kullanılmaz. Bunun yerine mekanizma odaklı, tanı dışı dil kullanılır.
3. **Na/Cl swap'i otomatik düzeltmek**: Validasyon modülü sadece şüphe raporlar, asla otomatik düzeltme yapmaz.
4. **Yeni sabitleri `core.py`'ye yazmak**: Tüm klinik sabitler `constants.py`'de toplanır. `core.py` sadece `constants.py`'den import eder.
5. **İngilizce yorum/docstring eklemek**: Mevcut Türkçe dokümantasyonu İngilizce ile karıştırmamak gerekir. Yeni kod Türkçe açıklamalarla yazılmalıdır.
6. **Web arayüzünde klinik sayı veya eşik yazmak**: Eşik, sınır, referans aralığı ve sonuç metni çekirdekten/`/api/meta`'dan gelir. Arayüzde yalnızca sunum (yerleşim, biçim, renk) olur; yeni bir klinik ifade gerekiyorsa önce `core.py`/`constants.py` tarafında karara bağlanır.
7. **OpenAPI şemasını güncellemeden API değiştirmek**: `web/openapi.json` ve `web/app/lib/api-types.ts` depoda tutulur; eski olursa pytest ve CI hata verir.

---

## 11. Mojibake ve Encoding Temizliği (En İyi Pratik)

Projede Türkçe karakterler (ç, ğ, ı, ö, ş, ü), bilimsel semboller (±, →, ↑, ↓, •, ≈, ≤) ve emoji (⚠️, ⚕️, 📚, 🧠) yoğun şekilde kullanılır. Windows/macOS/Linux arası dosya aktarımları veya farklı editörlerde bu karakterler **mojibake** (UTF-8 baytlarının Latin-1/CP1252 olarak yanlış okunması) haline gelebilir.

### Tespit
```bash
grep -rn "â€¢\|Â±\|â†\|â‰\|Ã—\|â^\|âš\|ðŸ\|â€" *.py
```

### Düzeltme — `ftfy` (Önerilen Yöntem)
El-yapımı string replace haritaları yerine **`ftfy.fix_encoding()`** kullanın. Bu yöntem:
- Sadece kodlama bozulmasını onarır, tırnak/boşluk/indent gibi yapısal değişiklik yapmaz.
- `≤`, `⚕️`, varyasyon seçicili `⚠️` gibi edge-case sembolleri de kapsar.
- Kaynak kodda güvenlidir (parse etmez, sadece encoding düzeltir).

```python
import ftfy
from pathlib import Path

for fn in ["constants.py", "core.py", "logger.py", "ui_components.py", "app.py", "visualization.py"]:
    p = Path(fn)
    text = p.read_text(encoding="utf-8")
    fixed = ftfy.fix_encoding(text)
    if fixed != text:
        p.write_text(fixed, encoding="utf-8", newline="\n")
        print(f"FIXED: {fn}")
```

**Not:** `ftfy` tek seferlik geliştirme aracıdır; `requirements.txt`'e eklenmemelidir.

### Düzeltme — Manuel (Yedek Yöntem)
Eğer `ftfy` kullanılamıyorsa, `fix_tr_text.py` gibi bir script ile karakter haritası (`MOJIBAKE_MAP`) oluşturulabilir. Ancak bu yöntem:
- Yeni/beklenmedik mojibake varyasyonlarını kaçırabilir.
- Çift karakterli mojibake'leri (örn. `Â±`, `âš ï¸`) yakalamak için hem byte hem de string literal girişleri gerektirir.

### Doğrulama
Düzeltme sonrası mutlaka şunları teyit edin:
1. `grep -rn "â€¢\|Â±\|â†\|â‰\|Ã—\|â^\|âš\|ðŸ\|â€" *.py` → **0 sonuç**.
2. `git diff -w core.py validation.py` → **0 satır** (hesaplama mantığı değişmemeli).
3. `pytest -v` → **Tüm testler yeşil**.

## 12. İletişim ve Referanslar

Projedeki literatür referansları `constants.py`'nin başında ve `REFERENCES` sözlüğünde dokümante edilmiştir. Ana kaynaklar:

- Stewart PA. Modern quantitative acid-base chemistry. Can J Physiol Pharmacol. 1983;61(12):1444-61. PMID 6423247
- Figge J, Rossing TH, Fencl V. The role of serum proteins in acid-base equilibria. J Lab Clin Med. 1991;117(6):453-67. PMID 2045713
- Figge J, Mydosh T, Fencl V. Serum proteins and acid-base equilibria: a follow-up. J Lab Clin Med. 1992;120(5):713-9. PMID 1431499
- Fencl V, Jabor A, Kazda A, Figge J. Diagnosis of metabolic acid-base disturbances in critically ill patients. Am J Respir Crit Care Med. 2000;162(6):2246-51. PMID 11112147
- Morgan TJ. The Stewart approach--one clinician's perspective. Clin Biochem Rev. 2009;30(2):41-54. PMID 19565024
- Kellum JA. Disorders of acid-base balance. Crit Care Med. 2007;35(11):2630-6. PMID 17893626
- Berend K, de Vries AP, Gans RO. Physiological approach to assessment of acid-base disturbances. N Engl J Med. 2014;371(15):1434-45. PMID 25295502
- Story DA. Stewart acid-base: a simplified bedside approach. Anesth Analg. 2016;123(2):511-5. PMID 27140683

Künyeler PubMed kaydından alındı (2026-11-12); tam liste `constants.py` → `REFERENCES`.
