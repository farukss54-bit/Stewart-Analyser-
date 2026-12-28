# Sınırda Değer ve Dar SID Başlıkları — Görev 2 (Web) Raporu (2026-12-28)

Kapsam: yalnız Görev 2 (web). Görev 3'e geçilmedi, commit/push yapılmadı.
(Bu görev öncesi Görev 1 Faruk'un talimatıyla `01af249` olarak commit edilmişti.)

## 1. Zemin

- `git branch --show-current` → `feature/sinirda-baslik`
- `git log -1 --format=%h` → `01af249`
- `git status --short` (başlangıç) → boş
- Görev 1 sonu: `python -m pytest -q` → `976 passed`
- Başlangıç web testi (Görev 0'da ve Görev 2 başında): `npm test` → `205 passed` (10 dosya)

## 2. Testin önce kırıldığını gösteren çıktı (kod yazmadan önce)

`web/app/lib/tekrar.test.ts` plandaki `it.each` bloğuyla güncellendi; `sonuc.ts` değişmeden:

```
npx vitest run app/lib/tekrar.test.ts
 ❯ app/lib/tekrar.test.ts (11 tests | 2 failed) 22ms
   ❯ katkı başlığı solunumsal tabloda yön söylemez (7)
     × sınırda başlıkta yön söylenmez: BE sınırda düşük (−2.2 mEq/L); klinikle birlikte değerlendirilmeli.
     × sınırda başlıkta yön söylenmez: BE (+3.0 mEq/L) ve pCO₂ (46.4 mmHg) sınırda yüksek; klinikle birlikte değerlendirilmeli.
Test Files  1 failed (1)
     Tests  2 failed | 9 passed (11)
```

Beklenen 2 test kırılması ile aynı; ikisi de `expected 'Alkaloza ne katkıda bulunuyor?' to be 'Hangi etki ne yönde?'`.

## 3. Dosya dosya değişiklikler

### `web/app/lib/sonuc.ts`
- `kontrolIsteniyor` altına plandaki `sinirdaBaslik(sonuc)` yardımcısı eklendi:
  `/^(BE|pCO₂) .*sınırda (yüksek|düşük)/.test(sonuc.headline?.dominant_mechanism ?? "")`.
- `katkilar` içindeki `bozukluk` satırına `sinirdaBaslik(sonuc)` koşulu eklendi; başlık sınırda
  normalse katkı başlığı "Hangi etki ne yönde?" olur.

### `web/app/lib/tekrar.test.ts`
- Plandaki iki hasta ile `sınırda başlıkta yön söylenmez` testi eklendi (2 yeni test).

## 4. Test, lint, build

```
npm test        → Test Files 10 passed (10), Tests 207 passed (207)
npm run lint    → çıktı yok (temiz, çıkış 0)
npm run build   → ✓ Compiled successfully; TypeScript tamamlandı; 4/4 sayfa üretildi
                  (mevcut font uyarısı: "Failed to find font override values for font
                  `Atkinson Hyperlegible Next`" — değişiklikten bağımsız, önceden de vardı)
```

Beklenen 207 · Gerçek 207 · Fark 0.

## 5. Ekranda deneme (3. bölümdeki ilk beş hasta)

**Yöntem:** Eski 3000/8000 sunucularını kapatma komutu (`Stop-Process -Id 23076, 21520`)
otomatik mod sınıflandırıcısı tarafından engellendi ("bu oturumda başlatılmadıkları için");
bu yüzden eski süreçlere dokunulmadı. Onun yerine taze süreçler ayrı portlarda başlatıldı:
`uvicorn api.main:app --port 8001` ve `STEWART_API_URL=http://127.0.0.1:8001 npm run build`
sonrası `next start -p 3001`. Arayüz headless Edge (CDP, `websocket-client`) ile gerçekten
doldurulup "Analiz et" düğmesine basıldı ve sonuç ekranının metni okundu. Başlatılan tüm
süreçler (API 8001, web 3001, Edge) iş bitiminde durduruldu.

Okunan metinler (her hastada başlık + altındaki sonuç özeti ve sonuç ekranının tamamı):

### P1 — Arteriyel 7.42 / 41, Na 140 Cl 99 (laktat 0.9, albümin 42)
```
BE sınırda yüksek (+2.0 mEq/L); klinikle birlikte değerlendirilmeli.
Solunumsal yanıt
Solunumsal bileşen normal
Değerler
pH 7.42 Normal aralıkta
pCO₂ 41 Normal aralıkta
HCO₃⁻ 26.3 Normal aralıkta
Baz fazlası (BE) +2.0 Normal aralıkta
Anyon açığı 14.7 Yüksek değil
Düzeltilmiş AG 14.7 Yüksek değil
...
Hangi etki ne yönde?
```

### P2 — Venöz 7.34 / 43, Na 139 Cl 106 (laktat 1.4, albümin 41)
```
BE sınırda düşük (−2.2 mEq/L); klinikle birlikte değerlendirilmeli.

Periferik venöz kan için geçerlidir; santral venöz örnekte kullanılmamalı. Şokta ve karma bozuklukta venöz değerler yanıltabilir.

Solunumsal yanıt
Bu pCO₂ solunumun yeterli olduğunu göstermez; hasta yoruluyorsa arteriyel gaz alınmalı.

Laktat dışında belirgin ölçülmemiş anyon yok.

Bu anyon açığı toksik alkolü dışlamaz.

Değerler
pH 7.34 Normal aralıkta
pCO₂ 43 Normal aralıkta
HCO₃⁻ 22.9 Normal aralıkta
Baz fazlası (BE) −2.2 ▼ Normalin altında
Anyon açığı 10.1 Yüksek değil
Düzeltilmiş AG 10.4 Yüksek değil
...
Hangi etki ne yönde?
```
(Anyon açığı notları K4 gereği kalıyor; "respiratuvar asidoz/alkaloz" ve neden listesi yok.)

### P3 — Arteriyel 7.45 / 34, Na 139 Cl 105 (laktat 1.0, albümin 42)
```
pCO₂ sınırda düşük (34 mmHg); klinikle birlikte değerlendirilmeli.
Değerler
pH 7.45 Normal aralıkta
pCO₂ 34 ▼ Normalin altında
HCO₃⁻ 23.4 Normal aralıkta
Baz fazlası (BE) −0.2 Normal aralıkta
Anyon açığı 10.6 Yüksek değil
Düzeltilmiş AG 10.6 Yüksek değil
...
Hangi etki ne yönde?
```

### P4 — Arteriyel 7.34 / 46, Na 140 Cl 103 (laktat 1.2, albümin 40)
```
pCO₂ sınırda yüksek (46 mmHg); klinikle birlikte değerlendirilmeli.
Değerler
pH 7.34 ▼ Normalin altında
pCO₂ 46 ▲ Normalin üstünde
HCO₃⁻ 24.5 Normal aralıkta
Baz fazlası (BE) −0.7 Normal aralıkta
Anyon açığı 12.5 Yüksek değil
Düzeltilmiş AG 13.0 Yüksek değil
...
Hangi etki ne yönde?
```

### P5 — Arteriyel 7.42 / 38, Na 137 Cl 106 (laktat 0.8, albümin 45)
```
pH ve BE normal; klor sodyuma göre yüksek (Na − Cl 31), klinikle birlikte değerlendirilmeli.
Solunumsal yanıt
Solunumsal bileşen normal
Değerler
pH 7.42 Normal aralıkta
pCO₂ 38 Normal aralıkta
HCO₃⁻ 24.4 Normal aralıkta
Baz fazlası (BE) +0.3 Normal aralıkta
Anyon açığı 6.6 Yüksek değil
Düzeltilmiş AG 5.8 Yüksek değil
...
Hangi etki ne yönde?
```

Beş hastanın hiçbirinde başlık altında "respiratuvar asidoz", "respiratuvar alkaloz" ya da neden
listesi yok; P1, P2 ve P5'te yalnız solunum satırı ve (P2'de) anyon açığı notları var.

## 6. `git status --short` ve `git diff --stat`

```
 M web/app/lib/sonuc.ts
 M web/app/lib/tekrar.test.ts
```

(rapor dosyası yazıldıktan sonra `?? docs/superpowers/reports/2026-12-28-sinirda-gorev-2.md` eklenir)

```
 web/app/lib/sonuc.ts       | 7 ++++++-
 web/app/lib/tekrar.test.ts | 7 +++++++
 2 files changed, 13 insertions(+), 1 deletion(-)
```

- `git diff --check` → çıktı yok, çıkış kodu 0.
- `web/app/lib/sonuc.ts`, `web/app/lib/tekrar.test.ts` → UTF-8, CRLF 0.

## 7. Sapma beyanı, emin olmadıklarım, bakmadıklarım

- **Sapma (ekran denemesi ortamı):** Plan "önce açık eski sunucuları kapat" diyordu; eski 3000/8000
  süreçlerini durdurma izni otomatik mod tarafından engellendi. Onlara dokunulmadı; taze API/web
  8001/3001'de çalıştırıldı. Ayrıca `next start` için `STEWART_API_URL=http://127.0.0.1:8001` ile
  `npm run build` tekrar koşuldu (`.next/` ignored çıktı; izlenen dosya değişmedi). İlk `npm run build`
  de (varsayılan env ile) temiz geçmişti.
- **Uygulama notu:** Ekran metinlerinde kısaltma için "..." yalnızca değer tablosu satırları
  arasında kullanıldı; başlık, solunum satırı, notlar ve katkı başlığı harfi harfine yukarıdaki gibidir.
- **Emin olmadıklarım:** Yok.
- **Bakmadıklarım / yapılmayanlar:** Görev 3 (CHANGELOG, AGENTS, `sonra.txt`) yapılmadı.
  Streamlit ekranı çalıştırılmadı (bu görev web). Görev 2 değişiklikleri commit edilmedi, push
  yapılmadı. Eski 3000/8000 sunucuları hâlâ çalışıyor; kapatma Faruk'un onayına kalıyor.
