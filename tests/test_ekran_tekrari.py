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
    "venöz yorulan dka": ("venous", 7.05, 44, 136, 98, 2.0, 42.0),
    "venöz hızlı soluyan": ("venous", 7.50, 25, 136, 98, 2.0, 42.0),
    "sınırda hiperkapni": ("arterial", 7.34, 46, 140, 103, 1.2, 40.0),
    "sınırda baz açığı": ("venous", 7.34, 43, 139, 106, 1.4, 41.0),
    "sınırda venöz pCO₂ 48": ("venous", 7.30, 48, 138, 104, 1.2, 40.0),
    "dar SID": ("arterial", 7.37, 40, 138, 108, 1.0, 40.0),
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
