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
