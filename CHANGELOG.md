# Sürüm notları

## [Yayımlanmadı]

## [5.0.0] - 2026-12-28

**Bu sürüm aynı hastayı 4.0.0'dan farklı yorumlayabilir.** Başlıklar ve yorum notları arteriyelde de değişti;
arteriyel örnekte hesaplanan sayılar değişmedi. İki sürümün sonuçları karşılaştırılırken sürüm numarası
belirtilmelidir.

Bu aracın klinik doğrulaması henüz yapılmamıştır; venöz mod ve sınırda değer kuralları da buna dahildir.

### Kan örneği türü (arteriyel / venöz)
- Analizden önce kan örneği türü seçilir (Arteriyel ya da Venöz); tek hasta analizinde varsayılan tür yoktur,
  tür seçilmeden analiz yapılamaz. Hazır vaka yüklemek seçimi Arteriyel yapar.
- Venöz mod yalnız periferik venöz kan içindir; santral venöz örnekte kullanılmaz (kapiller de kapsam dışıdır).
  Şokta ve karma bozuklukta venöz değerler yanıltabilir. Venöz modun klinik doğrulaması yapılmamıştır.
- Venöz normal aralıklar: pH 7.30–7.43, pCO₂ 38–58 mmHg, HCO₃ 22–30 mEq/L, BE −2 ile +4.5 mEq/L.
  Diğer eşikler ve ±2 mEq/L etki eşiği iki türde aynıdır.
- Venözde kompanzasyon yorumlanmaz; venöz pCO₂ ile solunumsal tanı (respiratuvar asidoz/alkaloz) konmaz.
  Araç olası hiperkapni ya da hiperventilasyonu belirtir ve gerektiğinde arteriyel gaz ister.
- Toplu CSV'de isteğe bağlı `sample_type` sütunu (`arterial` ya da `venous`; `arteriyel`, `venöz`, `venoz` de
  kabul edilir). Sütun yoksa bütün satırlar arteriyel sayılır; sütun varken hücre boş ya da tanınmıyorsa satır
  hata verir.
- Tek analiz sonuç CSV'sinin sonuna `sample_type` sütunu eklendi; başarılı satırlarda toplu analiz sonuç
  dosyasında da `sample_type` sütunu yer alır.
- API (`/api/analyze` ve `/api/derived` isteklerinde `sample_type`; `/api/meta` venöz aralıkları ve bildirimleri
  döner), Streamlit ve web arayüzü örnek türünü destekler.

### Sınırda pH başlığı ve laktat
- pH normal aralık dışındayken pCO₂ ve BE tek başına sınırı aşmıyorsa ve laktat > 2 mmol/L ise başlık laktatı da
  söyler: 2 < laktat ≤ 4 için "Hafif alkalemi; laktat hafif yüksek (… mmol/L), tekrarlanmalı." (pH düşükse
  "Hafif asidemi; …"), laktat > 4 için "Laktat yüksek (… mmol/L); hafif alkalemi eşlik ediyor." (pH düşükse
  "… hafif asidemi eşlik ediyor.").
- Bu değişiklik **arteriyel başlığı da değiştirir**; başlığın çıktığı hastalar, diğer başlıklar, notlar ve solunum
  satırı değişmez.

### Başlık güvencesi ve sade metinler
- Laktat (> 2 mmol/L) ya da anyon açığı (≥ 15) yüksekken başlık "Normal" demez, yüksek olanı söyler; pH normalken
  geçerli gizli asidoz cümlesi kullanılır.
- Venözde metabolik değerler normal, pCO₂ > 58 mmHg ise başlık "Metabolik bozukluk yok; venöz pCO₂ yüksek
  (… mmHg)." olur.
- Öteki başlıklarda, başlık söylemiyorsa sonuna "; anyon açığı da yüksek (…)" ve "; laktat da yüksek (…
  mmol/L)" eklenir. Koşul, laktat düşüldükten sonra **kalan** anyon açığının ≥ 15 ve laktatın > 4 mmol/L
  olmasıdır; parantezde kullanılan (albümin girildiyse düzeltilmiş) anyon açığı yazar. "kontrol edin." ya
  da "doğrulayın." ile biten başlıklara ek yapılmaz.
- Ekrandaki tekrarlar kaldırıldı; not ve uyarı metinleri sadeleşti (Streamlit ve web arayüzü). Bu değişiklik
  **arteriyel başlıkları da değiştirir**; hesaplanan sayılar ve eşikler değişmez.

### Venözde solunum yetersizliği uyarısı
- Metabolik asidozda uyarı artık venöz pCO₂ beklenen arteriyel değeri 20 yerine 15 mmHg aşınca
  çıkar (45 mmHg üstü kuralı aynı).
- Uyarı çıkmayan asidozlu hastada pCO₂ ≤ 45 iken "hiperkapni olasılığı düşük" yerine "Bu pCO₂
  solunumun yeterli olduğunu göstermez; hasta yoruluyorsa arteriyel gaz alınmalı." yazılır.
- Altta venöz solunum notu varsa bu cümle yazılmaz, satır yalnız "Kompanzasyon yorumlanmaz." der;
  arteriyel gaz isteği notta kalır.
- 15 mmHg DKA'da sınanmış bir eşik değildir; hesaplanan sayılar ve arteriyel yorum değişmedi.

### Sınırda değer ve dar SID başlıkları
- Değer sınırı kıl payı geçtiyse (|BE| 2–3 mEq/L; arteriyel pCO₂ 33–34 ya da 46–47 mmHg) başlık tam tanı yerine
  "BE sınırda düşük (−2.2 mEq/L); klinikle birlikte değerlendirilmeli." biçiminde yazılır; neden listesi ve
  kompanzasyon yorumu yazılmaz. Venözde yalnız −3 ≤ BE < −2 için geçerlidir.
- Anyon açığı ≥ 15, laktat > 2 ya da girilmemiş, K 3.5–5.5 dışında, Na − Cl ≤ 31, pH normal aralığın 0.02'den çok
  dışında ya da BE ile pCO₂ pH'ı aynı yöne itiyorsa başlık eskisi gibi kalır.
- Venözde sınırda başlığın altında kırmızı "solunum kası yorgunluğu" uyarısı yerine "Bu pCO₂ solunumun yeterli
  olduğunu göstermez; hasta yoruluyorsa arteriyel gaz alınmalı." yazar. Anyon açığı ya da laktat yüksekse kırmızı
  uyarı kalır.
- Streamlit değer kutusu sınırda hastada "Hafif Resp. Asidoz" yerine "Hafif Yüksek" ya da "Hafif Düşük" yazar.
- Na − Cl ≤ 31 mEq/L iken başlık "Normal" demez, klorun sodyuma göre yüksek olduğunu söyler.
- Bu değişiklik **arteriyel başlıkları da değiştirir**; hesaplanan sayılar değişmez. Sınırlar klinik karardır,
  yayımlanmış bir eşiğe dayanmaz.

## [4.0.0] - 2026-12-27

**Bu sürüm aynı hastayı 3.5.0'dan farklı yorumlayabilir.** Eşikler, başlıklar ve yorum notları değişti.
İki sürümün sonuçları karşılaştırılırken sürüm numarası belirtilmelidir.

Bu aracın klinik doğrulaması henüz yapılmamıştır.

### Hesap ve eşikler
- CO₂ çözünürlük katsayısı 0.03 yerine 0.0307 (hesaplanan HCO₃ ve BE'yi değiştirir).
- HCO₃ normal aralığı 22–26 yerine 22–28 mEq/L.
- Anyon açığında tek eşik: 15 mmol/L ve üstü yüksek. Ara kademe kaldırıldı.
- Kompanzasyonda "sınırda" kademesi; metabolik alkalozda beklenen pCO₂ formülü.
- SIG yalnızca metabolik asidozda ve gereken bütün değerler girildiğinde yorumlanır.

### Başlıklar
- Birlikte görülen bozukluklar başlıkta yazılır (örneğin respiratuvar ve metabolik asidoz birlikte).
- Klinikte kullanılan adlar: "Hiperkloremik metabolik asidoz", "Yüksek anyon açıklı metabolik asidoz".
- pH ve BE normalken yüksek anyon açığı ya da laktat ayrıca belirtilir.
- "Ölçülmemiş katyon" ifadesi kaldırıldı.

### Yorum notları
- Sekiz konu yeniden yazıldı: ölçülmemiş anyon, laktat, hiperkloremi, metabolik alkaloz, solunumsal asidoz,
  solunumsal alkaloz, karma bozukluklar, düşük albümin ve gizli asidoz.
- Notlar kademelidir: laktat 2, 4 ve 10 mmol/L; laktat düşülmüş anyon açığı 15 ve 20 mmol/L. İkincisinin
  yayımlanmış bir dayanağı yoktur.
- Laktat 10 mmol/L'nin üstündeyken etilen glikolün laktatı yalancı yükseltebileceği uyarısı.

### Giriş güvenliği
- Uyarılar: yer değiştirmiş olabilecek Na ve Cl, negatif anyon açığı, pH ve pCO₂ ile uyuşmayan BE ya da HCO₃,
  ciddi hipokalemi ve hiperkalemi.
- Yorumların arteriyel kan için olduğu giriş ekranında yazar.
- Toplu CSV: noktalı virgüllü dosyalar okunur; bozuk hücre ve kayan sütun sessizce kabul edilmez.

### Arayüz
- Yeni web arayüzü (Next.js) ve hesap API'si (FastAPI); ev sunucusu için Docker Compose kurulumu.
- Streamlit arayüzü aynı hesap çekirdeğini kullanır.

### Yayın
- CITATION.cff eklendi; kaynak künyeleri PubMed kayıtlarıyla karşılaştırılıp düzeltildi.
