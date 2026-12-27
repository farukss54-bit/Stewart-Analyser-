# test_sig_yorumu.py
# Klinik denetim Adım 4: SIG yorumu, laktat ve eksik veri (K2, K3, K4, K5).
#
# Faruk'un klinik kararları:
# - SIG her zaman sayı olarak gösterilir; "ölçülmemiş anyon" yorumu yalnız BE < −2 iken ve
#   kesin hüküm bildirmeden yapılır; cümle "kalan" anyon açığı kademesine (15 / 20) bağlıdır. SIG için "HAGMA" etiketi kullanılmaz.
# - Laktat ile ölçülmemiş anyon ayrı ayrı, büyüklük sırasıyla gösterilir; SIG laktat çıkarıldıktan
#   sonra hesaplanır (Kellum JA. Crit Care 2005; PMID 16277739: "we do not consider lactate as unmeasured").
# - SIDa/SIDe bileşenlerinden biri (laktat, albümin, fosfat, K, Ca, Mg) eksikse SIG hesaplanır ama
#   kategorik yorum yapılmaz; uyarı eksik parametreyi ve kayma yönünü söyler
#   (laktat/albümin/fosfat eksik → SIG yüksek çıkar; K/Ca/Mg eksik → düşük çıkar).

import io
import contextlib

from core import StewartInput, analyze_stewart, interpret_sig_categorical

TAM = dict(k=4.0, ca=1.2, mg=0.85, po4=1.0, albumin_gl=42.0)


def _analiz(mode="advanced", **degerler):
    with contextlib.redirect_stdout(io.StringIO()):
        out, _ = analyze_stewart(StewartInput(**degerler), mode=mode)
    return out


def _mekanizmalar(out):
    return [m.identifier for m in out.mechanism_analysis.all_mechanisms]


class TestLaktatSigiSusturmaz:
    def test_keto_ve_laktat_ikisi_de_buyukluk_sirasiyla(self):
        # Ketoasidoz + laktat 4: kalan −16.7, laktat −4.0
        out = _analiz(ph=7.10, pco2=22, na=138, cl=100, lactate=4.0, **TAM)
        assert _mekanizmalar(out)[:2] == ["unmeasured", "lactate"]
        assert {"laktat", "olculmemis_anyon"} <= {n.category for n in out.cds_notes}

    def test_laktat_buyukse_once_laktat_sonra_olculmemis_anyon(self):
        # Laktat 10 + gizli anyon: laktat −10, kalan ≈ −6
        out = _analiz(ph=7.15, pco2=25, na=140, cl=104, lactate=10.0, **TAM)
        assert _mekanizmalar(out)[:2] == ["lactate", "unmeasured"]
        assert {"laktat", "olculmemis_anyon"} <= {n.category for n in out.cds_notes}


class TestSigYalnizMetabolikAsidozdaYorumlanir:
    def test_normal_panelde_olculmemis_anyon_denmez(self):
        # Na 140, Cl 106, AG normal, BE ≈ 0, tam panel: SIG ≈ 3 ama metabolik asidoz yok
        out = _analiz(ph=7.40, pco2=40, na=140, cl=106, lactate=1.0, **TAM)
        assert out.sig is not None and out.sig > 2
        assert "anyon" not in out.sig_interpretation.lower()
        assert out.cds_notes == []
        assert "AG normal ama SIG yüksek" not in out.classic_comparison.missed_by_classic
        assert "hagma" not in out.disorder_components
        assert not any(i.startswith("SIG") for i in out.interpretations)

    def test_metabolik_asidozda_olasilik_diliyle_yorumlanir(self):
        out = _analiz(ph=7.20, pco2=30, na=140, cl=105, lactate=1.0, **TAM)
        assert out.sig_interpretation == "Belirgin ölçülmemiş anyon"
        assert "mevcut" not in out.sig_interpretation
        assert not any("HAGMA" in i for i in out.interpretations)


class TestEksikVeri:
    def test_laktat_eksik_sig_yuksek_cikabilir_der(self):
        out = _analiz(ph=7.25, pco2=30, na=140, cl=104, **TAM)
        metin = " ".join(out.warnings)
        assert "laktat" in metin and "yüksek çıkabilir" in metin
        assert "düşük hesaplanmıştır" not in metin
        assert "SIG_UNDERESTIMATED" not in out.flags
        assert "yorumlanmadı" in out.sig_interpretation.lower()

    def test_albumin_eksik_kategorik_yorum_yok(self):
        out = _analiz(ph=7.40, pco2=40, na=140, cl=102, lactate=1.0, k=4.0, ca=1.2, mg=0.85, po4=1.0)
        assert out.sig_reliability == "unreliable"
        assert "anyon" not in out.sig_interpretation.lower()
        assert any("albümin" in w and "yüksek çıkabilir" in w for w in out.warnings)

    def test_potasyum_eksik_guvenilir_sayilmaz(self):
        out = _analiz(ph=7.40, pco2=40, na=140, cl=104, lactate=1.0, ca=1.2, mg=0.85, po4=1.0, albumin_gl=42.0)
        assert out.sig_reliability != "reliable"
        assert any("K⁺" in w and "düşük çıkabilir" in w for w in out.warnings)

    def test_fosfat_eksik_guvenilir_sayilmaz(self):
        out = _analiz(ph=7.40, pco2=40, na=140, cl=104, lactate=1.0, k=4.0, ca=1.2, mg=0.85, albumin_gl=42.0)
        assert out.sig_reliability != "reliable"
        assert any("fosfat" in w and "yüksek çıkabilir" in w for w in out.warnings)

    def test_eksik_veride_metabolik_asidozda_bile_sig_notu_cikmaz(self):
        # BE belirgin negatif ama Ca/Mg girilmedi: SIG sayısı var, kategorik yorum yok. Ölçülmemiş anyon
        # notu SIG'e değil anyon açığına dayandığı için çıkabilir ama SIG'den söz etmez
        out = _analiz(ph=7.20, pco2=30, na=140, cl=105, lactate=1.0, k=4.0, po4=1.0, albumin_gl=42.0)
        assert out.sig is not None
        assert not any("SIG" in s for n in out.cds_notes for s in (n.condition, n.note, *n.lines))


class TestSigKategorikMetinleri:
    def test_metinler_kesin_hukum_bildirmez(self):
        for kalan in (10.0, 17.0, 25.0):
            metin = interpret_sig_categorical(5.0, kalan)
            assert "mevcut" not in metin and "(unmeasured" not in metin
