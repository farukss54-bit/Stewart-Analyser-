"""
Yorum notları (Faruk'un tek tek onayladığı sekiz not, 2026-12-26).

"Kalan" = albümine göre düzeltilmiş anyon açığı − laktat. Tek sınır + tek sabit liste yerine kademe:
< 15 az, 15–20 orta, ≥ 20 belirgin; laktat > 2, > 4, > 10; klor etkisi 2–5 ve > 5 mEq/L.
Hasta değerleri uydurmadır.
"""

import pytest

from core import StewartInput, analyze_stewart


def _analiz(ph, pco2, na, cl, lactate=1.0, albumin_gl=42.0, mode="quick", **kw):
    out, _ = analyze_stewart(
        StewartInput(ph=ph, pco2=pco2, na=na, cl=cl, lactate=lactate, albumin_gl=albumin_gl, **kw), mode)
    return out


def _notlar(out):
    return {n.category: n for n in out.cds_notes}


def _metin(not_):
    return " ".join([not_.note, *not_.lines])


def _hepsi(out):
    return " ".join(_metin(n) for n in out.cds_notes)


DKA = dict(ph=7.10, pco2=20, na=136, cl=100, lactate=2.0)
HAFIF_KETO = dict(ph=7.28, pco2=32, na=138, cl=104, lactate=1.5)
SALIN = dict(ph=7.30, pco2=34, na=140, cl=114, albumin_gl=30.0)
KUSMA = dict(ph=7.50, pco2=46, na=138, cl=90, lactate=1.5)
SEPSIS = dict(ph=7.28, pco2=30, na=138, cl=104, lactate=7.0, albumin_gl=20.0)
SEPSIS_UREMI = dict(ph=7.15, pco2=26, na=136, cl=100, lactate=7.0, albumin_gl=22.0)
DKA_KUSMA = dict(ph=7.42, pco2=38, na=136, cl=88, lactate=2.0)


class TestOlculmemisAnyon:
    def test_az_kademede_neden_listesi_yok(self):
        n = _notlar(_analiz(**SALIN))["olculmemis_anyon"]
        assert n.note == "Laktat dışında belirgin ölçülmemiş anyon yok."
        assert n.lines == ["Bu anyon açığı toksik alkolü dışlamaz."]

    def test_orta_kademe(self):
        n = _notlar(_analiz(**HAFIF_KETO))["olculmemis_anyon"]
        assert n.note == "Ölçülmemiş anyon orta düzeyde artmış."
        assert "Olası nedenler: ketoasidoz (diyabet, alkol, açlık), böbrek yetmezliği." in n.lines
        assert "Ayırt ettirir: kan ketonu, kreatinin." in n.lines
        assert "metanol" not in _metin(n)

    def test_belirgin_kademe_toksinleri_acar(self):
        n = _notlar(_analiz(**DKA))["olculmemis_anyon"]
        assert n.note == "Ölçülmemiş anyon belirgin artmış."
        assert "Bunlarla açıklanamıyorsa: metanol, etilen glikol, salisilat." in n.lines
        assert "Normal osmol açığı toksik alkolü dışlamaz." in n.lines

    def test_oglisemik_ketoasidoz_cumlesi(self):
        assert "Glukozun < 250 mg/dL olması ketoasidozu dışlamaz" in _metin(
            _notlar(_analiz(**DKA))["olculmemis_anyon"])

    def test_laktat_girilmediyse_soylenir_ve_laktik_nedenler_eklenir(self):
        out = _analiz(**{**DKA, "lactate": None})
        n = _notlar(out)["olculmemis_anyon"]
        assert "Laktat girilmedi; laktat etkisi değerlendirilemedi." in out.soft_warnings
        assert not any(s.startswith("Laktat girilmedi;") for s in n.lines)
        assert any("laktik asidoz (şok/hipoperfüzyon, sepsis, nöbet, organ iskemisi)" in s for s in n.lines)
        assert any("metanol" in s for s in n.lines)

    def test_laktat_girilmedi_az_kademede_laktat_disinda_denmez(self):
        n = _notlar(_analiz(**{**SALIN, "lactate": None}))["olculmemis_anyon"]
        assert "Laktat dışında" not in _metin(n)

    def test_albumin_girilmediyse_soylenir(self):
        out = _analiz(**{**DKA, "albumin_gl": None})
        n = _notlar(out)["olculmemis_anyon"]
        assert "Albümin girilmedi; düşükse anyon açığı olduğundan küçük görünür." in out.soft_warnings
        assert not any(s.startswith("Albümin girilmedi;") for s in n.lines)

    def test_salin_hastasina_toksin_yazilmaz_tam_panelde_de(self):
        out = _analiz(**SALIN, mode="advanced", k=4.0, ca=1.2, mg=0.85, po4=1.0)
        assert "metanol" not in _hepsi(out) and "ketoasidoz (diyabet" not in _hepsi(out)


class TestLaktat:
    @pytest.mark.parametrize("laktat,parca", [
        (3.0, "Laktat hafif yüksek (3 mmol/L)"),
        (4.0, "Laktat hafif yüksek (4 mmol/L)"),
        (4.1, "Laktat belirgin yüksek (4.1 mmol/L)"),
        (10.0, "Laktat belirgin yüksek (10 mmol/L)"),
        (15.0, "Laktat çok yüksek (15 mmol/L)"),
    ])
    def test_kademeler(self, laktat, parca):
        assert _notlar(_analiz(7.20, 28, 140, 103, lactate=laktat))["laktat"].note.startswith(parca)

    def test_3_ve_15_ayni_notu_almaz(self):
        az = _notlar(_analiz(7.36, 38, 140, 102, lactate=3.0))["laktat"]
        cok = _notlar(_analiz(7.08, 25, 140, 103, lactate=15.0, albumin_gl=40.0))["laktat"]
        assert "tansiyon normal olsa da önemsiz sayılmamalı" in _metin(az)
        assert "Ağır hipoperfüzyonu öncelikle düşündürür." in cok.lines
        assert "siyanür" in _metin(cok) and "siyanür" not in _metin(az)

    def test_2_ve_altinda_not_yok(self):
        assert "laktat" not in _notlar(_analiz(7.30, 34, 140, 110, lactate=2.0))

    def test_asidoz_yoksa_katki_denmez(self):
        assert "asidoza katkıda" not in _notlar(_analiz(7.40, 40, 140, 102, lactate=3.0))["laktat"].note
        assert "asidoza katkıda bulunuyor" in _notlar(_analiz(**SEPSIS))["laktat"].note

    def test_sepsis_iki_notu_birlikte_alir(self):
        n = _notlar(_analiz(**SEPSIS))
        assert "laktat" in n
        assert n["olculmemis_anyon"].note == "Laktat dışında ölçülmemiş anyon da orta düzeyde artmış."
        assert "Sepsiste nedeni belirlenemeyen bir miktar artış da görülebilir." in n["olculmemis_anyon"].lines

    @pytest.mark.parametrize("laktat, ilk", [(2.4, "ketoasidoz"), (4.0, "ketoasidoz"), (6.2, "böbrek yetmezliği")])
    def test_belirgin_kademede_ilk_neden(self, laktat, ilk):
        # Laktat asıl neden değilken ketoasidoz önde (Faruk, 2026-12-27)
        n = _notlar(_analiz(ph=7.12, pco2=18, na=135, cl=94, lactate=laktat, albumin_gl=43))["olculmemis_anyon"]
        assert any(s.startswith(f"Olası nedenler: {ilk}") for s in n.lines)

    def test_septik_sok_ve_uremi(self):
        n = _notlar(_analiz(**SEPSIS_UREMI))
        assert n["laktat"].note.startswith("Laktat belirgin yüksek")
        assert n["olculmemis_anyon"].note == (
            "Laktat tek başına açıklamıyor: ölçülmemiş anyon da belirgin artmış.")
        assert "Olası nedenler: böbrek yetmezliği, ketoasidoz (diyabet, alkol, açlık)." in n["olculmemis_anyon"].lines
        assert any(s.startswith("Ayırt ettirir: kreatinin, kan ketonu;") for s in n["olculmemis_anyon"].lines)


class TestBasligiTekrarEtmez:
    """Başlığın söylediği bulgu notta yinelenmez; o not başlığı açıkladığı için ilk sıradadır (Faruk, 2026-12-27)."""

    @pytest.mark.parametrize("hasta, kategori", [
        (SALIN, "hiperkloremi"), (KUSMA, "metabolik_alkaloz"), (DKA_KUSMA, "karma")])
    def test_ana_cumle_bos_ve_not_ilk_sirada(self, hasta, kategori):
        ilk = _analiz(**hasta).cds_notes[0]
        assert (ilk.category, ilk.note) == (kategori, "")
        assert ilk.lines

    def test_baslik_baska_bir_sey_soyluyorsa_ana_cumle_kalir(self):
        n = _notlar(_analiz(7.20, 26, 140, 112, lactate=2.0, albumin_gl=38.0))
        assert "hiperkloremik asidoz birlikte" in n["hiperkloremi"].note
        assert all(n.note for n in _analiz(**SEPSIS_UREMI).cds_notes)


class TestHiperkloremi:
    def test_belirgin(self):
        n = _notlar(_analiz(**SALIN))["hiperkloremi"]
        assert n.lines[0].startswith("Olası nedenler: salin yükü")
        assert "Ayırt ettirir: verilen sıvı öyküsü, K, kreatinin." in n.lines
        assert any("Ketoasidoz tedavisi sırasında" in s for s in n.lines)

    def test_hafifte_neden_listesi_yok(self):
        n = _notlar(_analiz(7.33, 37, 140, 106))["hiperkloremi"]
        assert n.note == "Klor, sodyuma göre fazla; asidoza hafif katkısı var."
        assert n.lines == []

    def test_klor_100_iken_klor_yuksekligi_denmez(self):
        # DKA, Na 136 / Cl 100: etki tam −2.0, anlamlılık sınırını aşmıyor (mekanizma listesiyle aynı kural)
        assert "hiperkloremi" not in _notlar(_analiz(**DKA))

    @pytest.mark.parametrize("k,parca", [(6.0, "Tip 4 renal tübüler asidoz"), (3.0, "distal/proksimal renal tübüler")])
    def test_potasyum(self, k, parca):
        assert parca in _metin(_notlar(_analiz(**SALIN, mode="advanced", k=k))["hiperkloremi"])

    def test_normal_potasyumda_ek_cumle_yok(self):
        assert "Tip 4" not in _hepsi(_analiz(**SALIN, mode="advanced", k=4.0))

    def test_hiponatremide_goreceli_fazlalik(self):
        n = _notlar(_analiz(7.28, 30, 128, 100))["hiperkloremi"]
        assert "Klor mutlak olarak yüksek olmayabilir; sodyuma göre göreceli fazla." in n.lines

    def test_primer_solunumsal_bozuklukta_cikmaz(self):
        assert "hiperkloremi" not in _notlar(_analiz(7.44, 28, 140, 110))

    def test_yuksek_anyon_acigiyla_birlikte(self):
        n = _notlar(_analiz(7.20, 26, 140, 112, lactate=2.0, albumin_gl=38.0))
        assert n["hiperkloremi"].note == "Yüksek anyon açıklı ve hiperkloremik asidoz birlikte (klor etkisi −10.0 mEq/L)."
        assert "olculmemis_anyon" in n


class TestMetabolikAlkaloz:
    def test_kusma(self):
        n = _notlar(_analiz(**KUSMA))["metabolik_alkaloz"]
        assert n.lines[0].startswith("Olası nedenler: kusma")
        metin = _metin(n)
        assert "mide çıkış obstrüksiyonu, gastroparezi" in metin
        assert "Hipertansiyon varsa mineralokortikoid fazlalığı düşünülmeli." in metin
        assert "idrar klorürü" in metin
        assert "merkez laboratuvar elektrolitleri ve ketonla doğrulanmalı" in metin

    def test_hipokalemi_mineralokortikoidi_gostermez(self):
        metin = _metin(_notlar(_analiz(**KUSMA, mode="advanced", k=2.8))["metabolik_alkaloz"])
        assert "kusmada da görülür, tek başına mineralokortikoid fazlalığını göstermez" in metin
        assert "Hipokalemi" not in _metin(_notlar(_analiz(**KUSMA))["metabolik_alkaloz"])

    def test_agir_alkalemi(self):
        assert "Ağır alkalemi" in _hepsi(_analiz(7.60, 50, 134, 75))
        assert "Ağır alkalemi" not in _hepsi(_analiz(**KUSMA))

    def test_albumin_ondeyse(self):
        n = _notlar(_analiz(7.47, 42, 140, 103, albumin_gl=18.0))["metabolik_alkaloz"]
        assert n.note == "Alkaloz yönündeki etki büyük ölçüde düşük albüminden (+6.0 mEq/L)."


class TestSolunumsalAsidoz:
    def test_akut(self):
        n = _notlar(_analiz(7.18, 75, 140, 102))["solunumsal_asidoz"]
        assert n.note == "Akut hiperkapni: alveolar hipoventilasyon."
        assert "opioid/sedatif" in _metin(n)

    def test_kronik_kompanse_ve_kotulesen(self):
        kompanse = _notlar(_analiz(7.36, 60, 140, 96))["solunumsal_asidoz"]
        kotulesen = _notlar(_analiz(7.25, 85, 140, 94))["solunumsal_asidoz"]
        assert kompanse.note == kotulesen.note == "Hiperkapniye metabolik kompanzasyon gelişmiş."
        assert "oksijen titre edilmeli" not in _metin(kompanse)
        assert "oksijen titre edilmeli" in _metin(kotulesen)

    def test_yorulan_dka_hastasi(self):
        n = _notlar(_analiz(7.00, 40, 136, 100, lactate=2.0))
        assert n["solunumsal_asidoz"].note == "pCO₂ bu asidoz için yüksek; solunumsal yanıt yetersiz."
        assert "Normal görünen pCO₂ yanıltıcı olabilir." in n["solunumsal_asidoz"].lines
        assert "olculmemis_anyon" in n

    def test_metabolik_alkaloza_eklenmis(self):
        n = _notlar(_analiz(7.44, 60, 138, 86))["solunumsal_asidoz"]
        assert "alkalozun beklenen kompanzasyonundan yüksek" in n.note


class TestSolunumsalAlkaloz:
    def test_temel(self):
        n = _notlar(_analiz(7.49, 30, 140, 105))["solunumsal_alkaloz"]
        metin = _metin(n)
        assert n.note == "Hiperventilasyon."
        assert "pulmoner emboli" in metin and "Anksiyete bir dışlama tanısıdır." in metin
        assert "Mekanik ventilasyondaysa" in metin
        assert "salisilat düzeyi" not in metin

    def test_salisilat_karma(self):
        out = _analiz(7.44, 20, 140, 104, lactate=3.0)
        metin = _metin(_notlar(out)["solunumsal_alkaloz"])
        assert "Eşlik eden yüksek anyon açıklı asidoz var" in metin and "salisilat düzeyi" in metin
        assert "Hiperventilasyon laktatı hafif yükseltebilir" in metin

    def test_be_normalken_eslik_eden_asidoz_kesin_soylenmez(self):
        # Akut hiperventilasyon, BE +0.3, kalan 16.2: bulgu yalnız anyon açığından geliyor (Faruk, 2026-12-26)
        n = _notlar(_analiz(7.60, 23, 140, 102, lactate=0.5, albumin_gl=40.0, hco3=21.8, be=0.3))
        metin = _metin(n["solunumsal_alkaloz"])
        assert "Eşlik eden yüksek anyon açıklı asidoz olabilir; salisilat" in metin
        assert "asidoz var" not in metin

    def test_metabolik_asidoza_eklenmis(self):
        n = _notlar(_analiz(7.30, 20, 140, 104, lactate=3.0))["solunumsal_alkaloz"]
        assert "beklenenden düşük olabilir" in n.note


class TestKarmaVeGizli:
    BASLIK = "Yüksek anyon açıklı metabolik asidoz ve metabolik alkaloz birlikte."

    @pytest.mark.parametrize("ph,pco2,cl", [(7.42, 38, 88), (7.50, 40, 82)])
    def test_dka_ve_kusma(self, ph, pco2, cl):
        out = _analiz(ph, pco2, 136, cl, lactate=2.0)
        n = _notlar(out)
        assert out.headline.dominant_mechanism == self.BASLIK
        assert "ketoasidoz ağır olabilir" in _metin(n["karma"])
        assert "metabolik_alkaloz" not in n and "gizli_asidoz" not in n

    def test_kompanse_koah_karma_sayilmaz(self):
        # Düşük klor burada kompanzasyondur, ayrı bir metabolik alkaloz değil
        assert "karma" not in _notlar(_analiz(7.36, 60, 146, 96, albumin_gl=30.0))

    def test_maskeli_uremi(self):
        out = _analiz(7.39, 38, 138, 98, lactate=1.5, albumin_gl=22.0)
        n = _notlar(out)["gizli_asidoz"]
        assert out.headline.dominant_mechanism == (
            "pH ve BE normal, ancak yüksek anyon açıklı asidoz maskelenmiş olabilir")
        assert n.note == "pH, BE ve HCO₃ normal, ama gizli asidoz olabilir."
        assert "Neden: düzeltilmiş anyon açığı yüksek (22.3)." in n.lines
        assert "Düşük albümin asidozu maskeliyor olabilir." in n.lines

    def test_maskeli_sepsis(self):
        out = _analiz(7.40, 38, 138, 103, lactate=5.0, albumin_gl=20.0)
        assert out.headline.dominant_mechanism == (
            "pH ve BE normal, ancak laktat yüksek (5 mmol/L); asidoz maskelenmiş olabilir")
        assert "laktat yüksek (5 mmol/L)" in _metin(_notlar(out)["gizli_asidoz"])

    def test_yalniz_dusuk_albumin(self):
        out = _analiz(7.42, 40, 138, 104, albumin_gl=20.0)
        assert out.headline.dominant_mechanism == "Belirgin asit-baz bozukluğu yok"
        assert out.cds_notes == []

    @pytest.mark.parametrize("cl", [102, 105, 108])
    def test_saglikli_kisi_isaretlenmez(self, cl):
        out = _analiz(7.40, 40, 140, cl)
        assert out.headline.dominant_mechanism == "Normal asit-baz dengesi"
        assert out.cds_notes == []

    def test_asidozda_dusuk_albumin_uyarisi(self):
        assert _notlar(_analiz(**SEPSIS))["albumin"].note.startswith("Albümin düşük (20 g/L);")
        assert "albumin" not in _notlar(_analiz(**DKA))


class TestBaslikVeTekrar:
    def test_dka_basligi(self):
        out = _analiz(**DKA)
        assert out.headline.dominant_mechanism == (
            "Yüksek anyon açıklı metabolik asidoz ile uyumlu; ölçülmemiş anyonlar baskın (−17.1 mEq/L).")

    @pytest.mark.parametrize("hasta", [DKA, HAFIF_KETO, SALIN, KUSMA, SEPSIS, SEPSIS_UREMI, DKA_KUSMA,
                                       dict(ph=7.46, pco2=43, na=138, cl=97, albumin_gl=38.0)])
    def test_baslik_listesinde_tekrar_yok(self, hasta):
        h = _analiz(**hasta).headline
        satirlar = [h.dominant_mechanism, *h.significant_mechanisms, *h.contributing_mechanisms]
        assert len(satirlar) == len(set(satirlar))

    def test_laktat_basligi_paternle_tekrarlanmaz(self):
        assert "laktat" not in _analiz(**SEPSIS).headline.pattern_note.lower()

    @pytest.mark.parametrize("hasta", [DKA, SALIN, KUSMA, SEPSIS, SEPSIS_UREMI, DKA_KUSMA])
    def test_notlarda_ayni_satir_iki_kez_yok(self, hasta):
        satirlar = [s for n in _analiz(**hasta).cds_notes for s in (n.note, *n.lines)]
        assert len(satirlar) == len(set(satirlar))


class TestBeUyusmuyor:
    def test_be_ye_dayanan_notlar_cikmaz_laktat_kalir(self):
        # pH 7.10, pCO2 25 iken BE 0 olamaz: klor/solunum yorumu yapılmaz; laktat BE'ye dayanmaz
        n = _notlar(_analiz(7.10, 25, 140, 112, lactate=6.0, albumin_gl=20.0, be=0.0))
        assert "laktat" in n and "asidoza katkıda" not in n["laktat"].note
        assert not {"hiperkloremi", "metabolik_alkaloz", "gizli_asidoz", "solunumsal_asidoz",
                    "solunumsal_alkaloz"} & set(n)
