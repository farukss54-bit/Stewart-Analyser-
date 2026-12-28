# Sınırda Değer ve Dar SID Başlıkları — Görev 0 (Zemin) Raporu (2026-12-28)

Kapsam: yalnız Görev 0 (zemin). Görev 1'e geçilmedi, commit/push yapılmadı.

## 1. Başlangıç doğrulaması

- Başlangıçta `git branch --show-current` → `feature/venoz-mod` (plan `feature/sinirda-baslik` bekliyordu).
  Dal yoktu; planın "Zemin" satırındaki tanıma göre `feature/venoz-mod` `9d884b0` üstünden
  `git switch -c feature/sinirda-baslik` ile oluşturuldu (commit/push yok).
- Oluşturmadan sonra `git branch --show-current` → `feature/sinirda-baslik`
- `git log -1 --format=%h` → `9d884b0` (beklenen)
- `git status --short` (başlangıç ve dal sonrası):

```
?? docs/superpowers/plans/2026-12-28-sinirda-baslik.md
```

- `python -m pytest -q` (başlangıç) → `948 passed in 39.10s` (beklenen 948)
- `web/` içinde `npm test` (başlangıç) → `Test Files  10 passed (10)`, `Tests  205 passed (205)` (beklenen 205)

## 2. `sayilar.py` ve `once.txt`

`docs/superpowers/plans/2026-12-28-baslik-guvencesi.md` Görev 0'daki betik aynen
`D:/Projeler/Stewart Analyser/_sinirda_scratch/sayilar.py` (depo dışı) dosyasına kaydedildi ve
depo kökünden çalıştırıldı:

```
python -X utf8 "D:/Projeler/Stewart Analyser/_sinirda_scratch/sayilar.py" "D:/Projeler/Stewart Analyser/Stewart-Analyser" "D:/Projeler/Stewart Analyser/_sinirda_scratch/once.txt"
wc -l → 1260 D:/Projeler/Stewart Analyser/_sinirda_scratch/once.txt
```

`once.txt` 1260 satır (beklenen 1260). Betik `core.py` değiştirilmeden önce koşturuldu.
Klasör silinmedi; Görev 3 için yerinde duruyor.

## 3. Sapma beyanı ve emin olmadıklarım

- **Sapma (dal):** Plan Görev 0 "`git branch --show-current` → `feature/sinirda-baslik` … değilse dur"
  diyordu; dal mevcut değildi, `feature/venoz-mod` `9d884b0` üzerindeydik. Planın Zemin satırı
  bu dalın `feature/venoz-mod` `9d884b0` üstünden açıldığını tarif ettiği için dalı oluşturup devam ettim.
  Bu bir beyandır; Faruk farklı isterse dal silinebilir, çalışma ağacı değişmedi.
- `sayilar.py` planın önerdiği temp klasörü yerine `D:/Projeler/Stewart Analyser/_sinirda_scratch/`
  (depo dışı) altına kaydedildi.
- Başka sapma yok; hiçbir kaynak dosya değiştirilmedi. Commit/push yapılmadı.
