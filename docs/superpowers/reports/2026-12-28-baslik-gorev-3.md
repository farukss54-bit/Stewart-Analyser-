# Başlık Güvencesi — Görev 3 Raporu: Web Arayüzü (2026-12-28)

Kapsam: yalnız Görev 3. Görev 4'e geçilmedi; `git commit`, `git push`, `git stash`,
`git reset`, `git checkout` çalıştırılmadı. Plandaki 1–10. adımlar sırayla uygulandı.
`C:/Users/faruk/AppData/Local/Temp/baslik-g0` klasörüne dokunulmadı.

## 1. Zemin

- `git branch --show-current` → `feature/venoz-mod`
- `git log --oneline -5` → son commit `14e0650 feat: ekrandaki tekrarlar kalkar, not metinleri sadeleşir`
  (Görev 2 commit'lenmiş; prompt zemin koşulu (b)).
- `git status --short` (başlangıç) → boş (çalışma klasörü temiz).
- `python -m pytest -q` (başlangıç) → `922 passed in 41.52s` (beklenen 922).
- `web` içinde `npm test` (başlangıç) → `Test Files 9 passed (9)`, `Tests 196 passed (196)`
  (beklenen 196).
- `web/AGENTS.md` okundu; `web/node_modules/next/dist/docs/` (`01-app`, `02-pages`,
  `03-architecture`, `04-community`, `index.md`) listelendi. Değişiklikler yalnız client
  bileşeni ve saf TS kütüphane fonksiyonları olduğundan Next.js API'si kullanılmadı.

## 2. Yeni testin kırıldığını gösteren çıktı (kod yazmadan önce)

`web/app/lib/tekrar.test.ts` plandaki kod bloğuyla aynen oluşturuldu. Plandaki 60 satırlık
blok ile dosyanın birebir aynı olduğu programla doğrulandı
(`plan_ts == actual` → `True`).

Hiçbir kod değişikliği yapılmadan `npm test` (web klasöründe):

```
 FAIL  app/lib/tekrar.test.ts > katkı başlığı solunumsal tabloda yön söylemez > venous_acidemia
 FAIL  app/lib/tekrar.test.ts > katkı başlığı solunumsal tabloda yön söylemez > venous_alkalemia
 FAIL  app/lib/tekrar.test.ts > katkı başlığı solunumsal tabloda yön söylemez > venous_ambiguous
 FAIL  app/lib/tekrar.test.ts > katkı başlığı solunumsal tabloda yön söylemez > primary_resp_acidosis_chronic
 FAIL  app/lib/tekrar.test.ts > tekrar eden metinler > başlık primer solunumsal bozukluğu söylüyorsa satırda yalnız beklenen değer kalır
 FAIL  app/lib/tekrar.test.ts > tekrar eden metinler > tek katkı varken '12.7 = 12.7' yazılmaz
 FAIL  app/lib/tekrar.test.ts > tekrar eden metinler > SIG hesaplandıysa eksik uyarısı yalnız SID bölümünde yazılır, hesaplanamadıysa sayfa sonunda kalır
 FAIL  app/lib/tekrar.test.ts > tekrar eden metinler > başlık 'kontrol edin' diyorsa katkı grafiği gizlenir
 Test Files  1 failed | 9 passed (10)
      Tests  8 failed | 197 passed (205)
```

Beklenen `8 failed, 197 passed` ile birebir aynı. Yeni dosyadan baştan geçen tek test
"metabolik tabloda yön söylenir" (yalnız var olan `katkilar` fonksiyonunu çağırıyor).

## 3. Eski testler güncellenmeden önceki tam koşunun kırılan testleri

Kod değişiklikleri uygulandıktan sonra, eski testlere dokunmadan `npm test`:

```
 FAIL  app/lib/sonuc.test.ts > artık satırı ve girilmeyen parametreler > çekirdek artığı yorumladıysa onun açıklaması korunur, uyarı eklenir
 FAIL  app/lib/sonuc.test.ts > ozetSatirlari ve uyarilar > değer uyarıları üstte, ek hesap uyarıları altta; tanınmayan üstte kalır
 FAIL  app/lib/sonucGelismis.test.ts > açıklanamayan kalan satırının varsayılan metni > hızlı modda ölçülmemiş anyonlar için gelişmiş modu önerir
 Test Files  2 failed | 8 passed (10)
      Tests  3 failed | 202 passed (205)
```

Kırılan 3 test, promptun 12. maddesinde ve planın 5. bölüm "3" satırlarında yazılı olanların
tamamıdır; başka eski test kırılmadı. (202 = 196 eski + 9 yeni − 3 kırık.)

**Kendi hatam (doğrulama yakaladı, düzeltildi):** `ozetSatirlari`'nın ilk yazımında başlık
solunum durumuyla başlarken satırda yalnız ayrıntı yerine `solunum + ayrıntı` bırakılmıştı;
yeni test bunu yakaladı (ara koşu: `4 failed | 201 passed`). Kodu düzelttikten sonra
`3 failed | 202 passed` görüldü ve yalnız izinli üç eski test kırık kaldı. Aşağıdaki tüm
sayılar ve görsel kontrol düzeltilmiş kodla alınmıştır.

## 4. Dosya dosya değişiklikler ve nedenleri

### `web/app/lib/sonuc.ts`

- `mekanizmaSatirlari`: artık satırı `soluk` iken metin yalnız
  `Girilmeyen … etkisini de içerir; ayrı yorumlanmamalıdır.` Çekirdeğin `m.description`'ı öne
  eklenmiyor (`metin = m ? `${m.description}. ${uyari}` : uyari` kalktı). Soluk değilse davranış
  aynı (`m?.description ?? varsayilanMetin(...)`).
- `varsayilanMetin`: hızlı modda artık satırının varsayılan metni
  `"Diğer mekanizmaların açıklamadığı pay."` oldu; gelişmiş modun
  `"Diğer mekanizmaların açıklamadığı pay. Ölçülmemiş anyonlar için SIG satırına bakın."`
  metni aynen kaldı.
- `kontrolIsteniyor`: anlamı değişmeden `export` edildi (`endsWith("kontrol edin.")`).
- Yeni `YON_SOYLENMEYEN_VENOZ = ["venous_acidemia", "venous_alkalemia", "venous_ambiguous"]` ve
  `yonSoylenmez(kod)`: `primary_resp` ile başlayan ya da bu üç kod olan `compensation_code`'da
  `katkilar` yön söylemeyen düzene (`bozukluk = null` → "Hangi etki ne yönde?", "Asit
  yönünde"/"Baz yönünde", "Toplam baz fazlası …") geçiyor. `venous_not_assessed` listede
  değil; bugünkü davranışı koruyor. Kod yoksa (`undefined`/`null`) da davranış değişmedi.
- `toplamaMetni`: `katki.length + karsi.length === 1` ise yalnız `sayiYaz(toplam)` döner;
  toplam satırı örn. `12.7 mEq/L baz açığı` olur, `12.7 = 12.7` yazılmaz. İki ya da daha çok
  satırda `=` / `≈` mantığı aynen kaldı.
- `ozetSatirlari` solunum satırı: `solunum = baslik?.respiratory_status ||
  sonuc.mechanism_analysis?.respiratory_status` (geri düşme aynı). `compensation_details`
  doluysa ve `baslik.dominant_mechanism.startsWith(solunum)` ise satırda yalnız
  `compensation_details` yazılır (` (…)` parantezi ve `solunum` öneki yok); değilse bugünkü
  `solunum` ya da `solunum (ayrıntı)` biçimi kalır. Her iki durumda da sonuç metnine
  `/HCO3-/g → HCO₃⁻` uygulanır (örn. `Beklenen HCO₃⁻ (akut): 26.8`).
- `AYRINTI_UYARILARI = ["Tam ve etkin SID", "SIG yorumlanmadı"]` (2 öğe).
- `uyariGruplari`: `sonuc.sig !== null && sonuc.sig !== undefined` ise (0 da hesaplanmış sayılır)
  ayrıntı uyarıları ne `ust` ne `alt` listesinde yer alır (`alt: []`); hesaplanamadıysa bugünkü
  gibi `alt`'a düşer. Tanınmayan uyarılar `ust`'te kalır.
- Yeni `export function sigEksikCumlesi(sonuc): string | null`: `uyarilar(sonuc)` içinde
  `"SIG yorumlanmadı"` geçen ilk uyarıyı döndürür, yoksa `null`.
- `anyonAcigiMetni` (içindeki "Albümin girilmediği için düzeltilmiş değer hesaplanamadı."
  cümlesi dahil) ve `anyonAcigiGoster` değişmedi.

### `web/app/components/SonucEkrani.tsx`

- `kontrolIsteniyor` import edildi; `const grafikGoster = !kontrolIsteniyor(sonuc)`.
- `grafikGoster` doğruysa `styles.ikili` içinde `TemelDegerler` + `MekanizmaListesi` (bugünkü
  gibi); yanlışsa `MekanizmaListesi` çizilmez ve `TemelDegerler` `.ikili` ızgarasına
  sokulmadan doğrudan tek sütun olarak çizilir. Böylece iki sütunlu ızgarada boş sütun kalmaz;
  CSS dosyasına dokunulmadı.

### `web/app/components/SidBolumu.tsx`

- `sigEksikCumlesi` import edildi; `eksikVar = eksikler.length > 0`.
- `eksikVar` iken: sağ üstteki etiket (`styles.durum`) gizlenir; `styles.not` paragrafında
  `yorum` ("Yorumlanmadı: …") öneki yazılmaz, `SIG’in normali laboratuvara göre değişir.`
  cümlesi kalır; `styles.hatirlatma` kutusunda eski arayüz cümlesi
  ("Girilmeyenler: … Tam katman ve SIG eksik veriyle hesaplandı; girdiğinizde sonuç değişebilir.")
  yerine `sigEksikCumlesi(sonuc)` bir kez yazılır; "Eksik alanlara git" düğmesi korunur
  (hedefi `eksikler[0].alan` aynı).
- `eksikVar` değilken etiket, `yorum` ve cümle bugünkü gibidir (kutu zaten çizilmez).

### `web/app/components/TemelDegerler.tsx`

- Yalnız `agNotu`'ndan `" Albümin girilmediği için düzeltilmiş değer hesaplanamadı."` cümlesi
  kaldırıldı; dipnot artık her durumda ` Anyon açığının normali laboratuvara göre değişir.`

### `web/app/lib/tekrar.test.ts` (yeni)

- Plandaki test dosyası birebir kopyalandı (60 satır, 9 test). Hiçbir beklenti koda
  uydurulmadı.

### `web/app/lib/sonuc.test.ts`, `web/app/lib/sonucGelismis.test.ts`

- Yalnız 5. bölümün "3" satırlarındaki üç beklenti güncellendi (bkz. bölüm 5). İki testin adı
  yeni davranışa uymadığı için değiştirildi (prompt m. 12 izniyle).

### Değişmeyenler

- Python dosyaları, `web/openapi.json`, `web/app/lib/api-types.ts`, `package.json`,
  `package-lock.json`, CSS dosyaları (`*.module.css`), `web/next.config.ts`, `web/AGENTS.md`
  değişmedi. Yeni paket kurulmadı.
- `web/app/lib/duzen.test.ts` ve diğer eski web testleri değişmedi; kırılmadı.

## 5. Değişen eski testler: eski → yeni beklentiler

1. `web/app/lib/sonuc.test.ts` → `artık satırı ve girilmeyen parametreler`
   - Test adı: `çekirdek artığı yorumladıysa onun açıklaması korunur, uyarı eklenir`
     → **`çekirdek artığı yorumladıysa satırda yalnız girilmeyen albümin uyarısı kalır`**
   - Eski: `expect(s.metin).toBe("Ölçülmemiş anyon aracılı etki. Girilmeyen albümin etkisini de içerir; ayrı yorumlanmamalıdır.")`
   - Yeni: `expect(s.metin).toBe("Girilmeyen albümin etkisini de içerir; ayrı yorumlanmamalıdır.")`
2. `web/app/lib/sonuc.test.ts` → `ozetSatirlari ve uyarilar` → `değer uyarıları üstte, ek hesap
   uyarıları altta; tanınmayan üstte kalır` (adı değişmedi)
   - Eski `mod`: `"K⁺, Ca²⁺ ve Mg²⁺ girilmedi; ileri analiz için Gelişmiş mod gerekir."`
   - Yeni `mod`: `"SIG yorumlanmadı: Ca²⁺ girilmediği için SIG olduğundan düşük çıkabilir."`
   - `ust`/`alt` beklentisi (`ust: [olagandisi, "yeni uyarı"]`, `alt: [mod]`) aynen kaldı.
3. `web/app/lib/sonucGelismis.test.ts` → `açıklanamayan kalan satırının varsayılan metni`
   - Test adı: `hızlı modda ölçülmemiş anyonlar için gelişmiş modu önerir`
     → **`hızlı modda yalnız açıklanamayan payı söyler`**
   - Eski: `expect(artik(false)).toContain("gelişmiş mod gerekir")`
   - Yeni: `expect(artik(false)).toBe("Diğer mekanizmaların açıklamadığı pay.")`

## 6. Bitiş doğrulaması: komut son satırları, beklenen vs gerçek

- `cd web && npm test`:

```
 Test Files  10 passed (10)
      Tests  205 passed (205)
```

  Beklenen: 205 passed (196 eski + 9 yeni) · Gerçek: 205 passed · Fark: 0.

- `cd web && npm run lint`:

```
> web@4.0.0 lint
> eslint app
```

  Çıktı yok, hata yok (çıkış kodu 0).

- `cd web && npm run build` (çıkış kodu 0):

```
✓ Compiled successfully in 3.5s
  Running TypeScript ...
  Finished TypeScript in 8.2s ...
✓ Generating static pages using 5 workers (4/4) in 2.5s

Turbopack build encountered 1 warning:
./ Warning: Failed to find font override values for font `Atkinson Hyperlegible Next`
Skipping generating a fallback font.

Route (app)
┌ ○ /
└ ○ /_not-found
```

  Not: Build hata vermedi; yukarıdaki tek uyarı yazı tipi yedek değerleriyle ilgilidir
  (derlemeyi durdurmadı, çıkış kodu 0). Görsel kontrol için ikinci bir build
  `STEWART_API_URL=http://127.0.0.1:8010` ile yapıldı, o da çıkış kodu 0.

- `python -m pytest -q` (depo kökünde):

```
922 passed in 48.81s
```

  Beklenen: 922 passed (Python değişmedi) · Gerçek: 922 passed · Fark: 0.

- `git diff --check` → çıktı yok, çıkış kodu 0.
- Satır sonu/kodlama (Python ile bayt düzeyinde): `sonuc.ts`, `SonucEkrani.tsx`,
  `SidBolumu.tsx`, `TemelDegerler.tsx`, `tekrar.test.ts`, `sonuc.test.ts`,
  `sonucGelismis.test.ts` → hepsinde CRLF 0, UTF-8 çözümlenebilir, BOM yok, dosya LF ile bitiyor.
- Build/dev hiçbir izlenen dosyayı değiştirmedi (`git status --short` yalnız aşağıdaki satırları
  gösteriyor; `web/AGENTS.md` dahil).

## 7. Gözle bakma (10. adım) — **bakıldı**

Yöntem: Kendi API sunucumu `python -m uvicorn api.main:app --port 8010` ve web'i
`STEWART_API_URL=http://127.0.0.1:8010 npm run build` + `npx next start -p 3100` ile ayrı
portlarda başlattım (port 3000/8000'de başka/önceki oturumdan kalan `next dev` ve `uvicorn`
vardı; onlara dokunulmadı). Arayüzü headless Edge (own profil/port 9333) + CDP ile sürdüm:
gerçek form dolduruldu, "Analiz et" tıklandı, sonuç ekranı masaüstü (1280×900 viewport, sayfa
1265 CSS px içerik) ve 375×812 emülasyonla tam sayfa ekran görüntüsü alınarak gözle incelendi.
Kendi başlattığım Edge, web (3100) ve API (8010) süreçleri kapatıldı; 3000/8000 süreçlerine
dokunulmadı. Ekran görüntüleri: `C:/Users/faruk/AppData/Local/Temp/baslik-g3/shots/`
(depo dışı).

İncelenen hastalar (hepsi hem masaüstü hem 375 px):

1. **Venöz 7.22/85/140/98** (hızlı mod; laktat, albümin boş): Başlık "Asidemi metabolik olarak
   açıklanmıyor (venöz pCO₂ 85 mmHg); hiperkapni için arteriyel gaz alınmalı." Özet satırı
   "Kompanzasyon yorumlanmaz." Katkı başlığı "Hangi etki ne yönde?" (venous_acidemia; yön
   söylenmiyor), "Kalan fark" satırında yalnız "Girilmeyen laktat ve albümin etkisini de
   içerir; ayrı yorumlanmamalıdır." Temel değerler dipnotunda albümin cümlesi yok.
2. **Arteriyel 7.25/30/138/100** (hızlı mod; laktat, albümin boş): Katkı başlığı "Asidoza ne
   katkıda bulunuyor?"; tek satır "Kalan fark 12.7" ve toplam **`12.7 mEq/L baz açığı`**
   (`12.7 = 12.7` yok). Artık satırı yalnız girilmeyen uyarısını taşıyor; TemelDegerler
   dipnotu "BE pH ve pCO₂’den hesaplandı. Anyon açığının normali laboratuvara göre değişir."
   (albümin cümlesi yok).
3. **Arteriyel 7.21/68/140/102** (hızlı mod): Özet satırı **`Beklenen HCO₃⁻ (akut): 26.8`**
   (solunum durumu başlıkta zaten yazdığı için tekrar yok, `HCO3-` dönüşmüş). Katkı başlığı
   "Hangi etki ne yönde?" (primary_resp_acidosis_acute).
4. **Gelişmiş mod DKA**: pH 7.18, pCO₂ 22, Na 132, Cl 98, K⁺ 4, laktat 2.2, albümin 42 g/L;
   Ca²⁺, Mg²⁺, fosfat boş. SID bölümünde sağ üstteki etiket **yok**, "Yorumlanmadı: …"
   cümlesi **yok**, `SIG’in normali laboratuvara göre değişir.` **var**; kutuda
   `SIG yorumlanmadı: fosfat girilmediği için SIG olduğundan yüksek çıkabilir; Ca²⁺ ve Mg²⁺
   girilmediği için SIG olduğundan düşük çıkabilir.` **bir kez** yazılıyor ve "Eksik alanlara
   git" düğmesi duruyor. Sayfa başında ve sonunda ("Uyarılar" bölümü) bu iki ayrıntı uyarısı
   görünmüyor; "SIG yorumlanmadı" sayfada 1 kez, "Tam ve etkin SID" 0 kez.

Ek olarak (düzen doğrulaması için) iki hasta daha aynı iki genişlikte bakıldı:

- **x1 "kontrol edin."** (arteriyel 7.40/40, Na 110, Cl 150): Başlık "… değerleri kontrol
  edin." Katkı grafiği çizilmiyor; "Değerler" bölümü boş sütun bırakmadan tüm genişliği
  kullanıyor (masaüstünde 853/853 px; parent `display: flex`, grid değil). 375 px'te de tek
  sütun düzgün.
- **x2 "doğrulayın."** (arteriyel 7.40/40/135/110, laktat 1, albümin 40): Başlık "Anyon açığı
  düşük (1.0); Na, Cl ve albümini doğrulayın." Katkı grafiği **görünüyor** ("Hangi etki ne
  yönde?", iki sütun) — "doğrulayın." başlığında grafik gizlenmiyor.

Ölçülenler: Altı hastanın hepsinde tarayıcı konsol hatası yok; yatay taşma yok (masaüstü
scrollWidth 1265 ≤ innerWidth 1280; mobil scrollWidth 375 = innerWidth 375).

Gözlem (kapsam dışı, düzeltilmedi): 375 px tam sayfa yakalamada `.sonucCubugu` sabit alt barı
(`position: sticky; bottom: 0`) uzun sayfalarda bazı satırların üstüne denk geliyor; bu
mevcut CSS davranışıdır, bu görevde CSS değişmedi.

## 8. `git status --short` ve `git diff --stat`

`git status --short` (bu rapor dosyası yazılmadan hemen önce):

```
 M web/app/components/SidBolumu.tsx
 M web/app/components/SonucEkrani.tsx
 M web/app/components/TemelDegerler.tsx
 M web/app/lib/sonuc.test.ts
 M web/app/lib/sonuc.ts
 M web/app/lib/sonucGelismis.test.ts
?? web/app/lib/tekrar.test.ts
```

(Rapor dosyası `docs/superpowers/reports/2026-12-28-baslik-gorev-3.md` yazıldıktan sonra
`?? docs/superpowers/reports/2026-12-28-baslik-gorev-3.md` satırı da eklenir; izin verilen
dosya.)

`git diff --stat` (izlenen dosyalar; yeni test untracked olduğu için diff'te görünmez):

```
 web/app/components/SidBolumu.tsx     | 30 ++++++++++++++------
 web/app/components/SonucEkrani.tsx   | 40 +++++++++++++++++----------
 web/app/components/TemelDegerler.tsx |  4 +--
 web/app/lib/sonuc.test.ts            |  8 ++----
 web/app/lib/sonuc.ts                 | 53 ++++++++++++++++++++++++++----------
 web/app/lib/sonucGelismis.test.ts    |  4 +--
 6 files changed, 90 insertions(+), 49 deletions(-)
```

## 9. Sapma beyanı, emin olmadıklarım, bakmadıklarım

- **Plandan davranışsal sapma:** Yok. Plan 1–10. adımlar uygulandı; DOKUNMA listesine uyuldu.
- **Uygulama notları (sapma değil, diff'te görünür):**
  - İki eski testin adı yeni davranışa uymadığı için değiştirildi (prompt m. 12 izniyle;
    bölüm 5'te eski/yeni adlar yazılı).
  - `SidBolumu`'ndaki eski arayüz cümlesi ("Girilmeyenler: … Tam katman ve SIG eksik veriyle
    hesaplandı; girdiğinizde sonuç değişebilir.") kutuda `sigEksikCumlesi` yazılmasıyla
    kaldırıldı; yerine yeni metin eklenmedi (prompt m. 9/11). Eksik değer yokken etiket ve
    `yorum` bugünkü gibi kaldı.
  - `ozetSatirlari`'nın başlık eşleşmesi `dominant_mechanism.startsWith(solunum)` olarak
    yorumlandı ("başlık solunum durumuyla başlıyor"); `solunum`, headline → mechanism_analysis
    geri düşmesiyle çözülen değerdir (mevcut satırın kullandığı değer).
  - `sigEksikCumlesi`, `uyarilar(sonuc)` içinde `"SIG yorumlanmadı"` geçen ilk uyarıyı
    döndürür (çekirdek tek bir birleşik cümle üretiyor); yoksa `null`.
  - `SonucEkrani`'da grafik gizliyken `.ikili` sınıfı hiç uygulanmıyor (TemelDegerler tek
    sütun, tam genişlik); CSS dosyasına dokunulmadı.
- **Kendi hatam (bölüm 3'te ayrıntılı):** İlk `ozetSatirlari` yazımı yeni testi kırdı; kendi
  doğrulamam yakaladı, düzelttim ve rapora yazdım.
- **Kapsam dışı gözlemler (dokunulmadı):**
  - `web/app/lib/sonuc.test.ts` içindeki `ORNEK` fikstürünün `warnings` alanında eski
    `"K⁺, Ca²⁺ ve Mg²⁺ girilmedi; ileri analiz için Gelişmiş mod gerekir."` metni duruyor;
    hiçbir test bu alanı doğrulamıyor, planın 5. bölümü yalnız üç beklentiyi değiştiriyordu,
    bu yüzden dokunulmadı.
  - `npm run build` font yedek değeri uyarısı veriyor (`Atkinson Hyperlegible Next`); hata
    değil, çıkış kodu 0.
  - Port 3000 (`next dev`, PID 21520) ve 8000 (`uvicorn api.main:app`, PID 23076) başlangıçta
    dolu olduğundan kendi sunucularımı 3100/8010'da çalıştırdım; o iki sürece dokunulmadı.
    3100'de `next dev` aynı klasörde çalışan mevcut dev sunucusu yüzünden reddedildi
    ("Another next dev server is already running"), görsel kontrol üretim build + `next start`
    ile yapıldı. Build/dev hiçbir izlenen dosyayı değiştirmedi.
- **Emin olmadıklarım:** Yok; yukarıdaki iki yorum (başlık eşleşmesi ve kutu metninin eski
  cümlenin yerine geçmesi) uygulama notu olarak açık yazıldı.
- **Bakmadıklarım / yapmadıklarım:**
  - Görev 4 (AGENTS.md kalıcı önlem, CHANGELOG, `sayilar.py` sonra.txt, geçici
    `return metin` denemesi) yapılmadı.
  - Streamlit arayüzüne bakılmadı (bu görevin kapsamı web).
  - Mevcut 3000/8000 sunucularının durumu/hangi kodu sunduğu incelenmedi; kullanılmadı.
  - Commit/push/stash/reset/checkout yapılmadı; değişiklikler çalışma klasöründe bırakıldı.
