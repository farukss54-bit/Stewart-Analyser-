# test_giris_guvenligi.py
# Klinik denetim Adım 7: CSV ve giriş güvenliği (K10, K30, K23, K22).
#
# - K30 (Faruk'un kararı): BD (baz açığı) işaretliyken negatif değer girilmesi çift işaret giriş
#   hatasıdır; analiz durur. pH ile BE işaret çelişkisi ise eskisi gibi yalnız uyarıdır.
# - K10: Na/Cl kolonları yer değiştirmiş olabilecek satırlar (yüksek/orta güven) "OK" değil
#   "CHECK" (kontrol gerekli) durumuyla döner; değerler düzeltilmez.
# - K23: aralık dışı diye atılan ölçülmüş değerin yerine hesaplananın kullanıldığı söylenir;
#   atılan albümin için "girilmedi" denmez.
# - K22: pH < 7.0 ve pCO2 < 20, ağır metabolik asidozda beklenen kompanzasyondur; "olağandışı" denmez.

import io
import contextlib

import pandas as pd
from fastapi.testclient import TestClient

from api.main import app
from core import StewartInput, analyze_stewart
from services import process_batch
from validation import validate_csv_row, validate_input_dict

client = TestClient(app)


def _batch(satirlar):
    with contextlib.redirect_stdout(io.StringIO()):
        sonuclar, _ = process_batch(pd.DataFrame(satirlar), "quick")
    return sonuclar


class TestBdVeNegatifBe:
    def test_cekirdek_bd_isaretli_negatif_degeri_reddeder(self):
        with contextlib.redirect_stdout(io.StringIO()):
            _, val = analyze_stewart(StewartInput(ph=7.30, pco2=30, na=140, cl=108, be=-5.0,
                                                  is_be_base_deficit=True), "quick")
        assert not val.is_valid
        assert any("BD" in e for e in val.errors)

    def test_bd_isaretli_pozitif_deger_eskisi_gibi_negatif_be(self):
        with contextlib.redirect_stdout(io.StringIO()):
            out, val = analyze_stewart(StewartInput(ph=7.30, pco2=30, na=140, cl=108, be=5.0,
                                                    is_be_base_deficit=True), "quick")
        assert val.is_valid
        assert out.be_used == -5.0

    def test_csv_yolunda_da_reddedilir(self):
        r = validate_input_dict({"ph": "7.3", "pco2": "30", "na": "140", "cl": "108",
                                 "be": "-5", "is_base_deficit": "evet"})
        assert not r.is_valid

    def test_api_yolunda_da_reddedilir(self):
        body = client.post("/api/analyze", json={"ph": 7.30, "pco2": 30, "na": 140, "cl": 108,
                                                 "be": -5.0, "is_be_base_deficit": True}).json()
        assert body["is_valid"] is False

    def test_ph_ile_be_isaret_celiskisi_hala_yalniz_uyari(self):
        # KOAH alevlenmesi: pH 7.28, BE +4 (BD işaretsiz) analiz edilir
        with contextlib.redirect_stdout(io.StringIO()):
            _, val = analyze_stewart(StewartInput(ph=7.28, pco2=68, na=140, cl=98, be=4.0), "quick")
        assert val.is_valid


class TestNaClYerDegistirme:
    def test_yuksek_guvenli_supheli_satir_kontrol_gerekli(self):
        satir = _batch([{"ph": "7.38", "pco2": "40", "na": "102", "cl": "140"}])[0]
        assert satir["status"] == "CHECK"
        assert satir["headline_dominant"].startswith("Kontrol gerekli")

    def test_orta_guvenli_supheli_satir_kontrol_gerekli(self):
        satir = _batch([{"ph": "7.38", "pco2": "40", "na": "112", "cl": "133"}])[0]
        assert satir["status"] == "CHECK"

    def test_normal_satir_ok(self):
        satir = _batch([{"ph": "7.40", "pco2": "40", "na": "140", "cl": "102"}])[0]
        assert satir["status"] == "OK"

    def test_api_kontrol_durumunu_tasir(self):
        csv = "ph,pco2,na,cl\n7.38,40,102,140\n7.40,40,140,102\n"
        body = client.post("/api/batch", json={"csv": csv, "mode": "quick"}).json()
        assert [r["status"] for r in body["rows"]] == ["CHECK", "OK"]


class TestAtilanDegerler:
    def test_aralik_disi_be_icin_hesaplanan_kullanildi_denir(self):
        r = validate_input_dict({"ph": "7.4", "pco2": "40", "na": "140", "cl": "102", "be": "-32"})
        assert any("hesaplanan" in w and "kullanılmadı" in w for w in r.warnings)

    def test_aralik_disi_hco3_icin_hesaplanan_kullanildi_denir(self):
        r = validate_input_dict({"ph": "7.4", "pco2": "40", "na": "140", "cl": "102", "hco3": "4"})
        assert any("hesaplanan" in w and "kullanılmadı" in w for w in r.warnings)

    def test_atilan_albumin_icin_girilmedi_denmez(self):
        satir = _batch([{"ph": "7.40", "pco2": "40", "na": "140", "cl": "102", "albumin": "9.5"}])[0]
        assert "Albümin değeri girilmediği" not in satir["soft_warnings"]
        assert "kullanılmadı" in satir["warnings"]


class TestAgirDkaUyarisi:
    def test_ph_7_alti_pco2_20_alti_olagandisi_denmez(self):
        r = validate_csv_row({"ph": "6.95", "pco2": "14", "na": "138", "cl": "100"}, 0)
        assert not any("olağandışı" in w for w in r.warnings)


class TestCsvTotalKalsiyumSuphesi:
    """Kapanış denetimi B3 (Faruk'un kararı): CSV'de Ca > 1.6 mmol/L total Ca olabilir; satır CHECK olur,
    uyarı verilir ve Ca hesaba katılmaz (iyonize Ca ×2 yerine total Ca ×2 SIG'i ~+2.4 kaydırırdı)."""

    SATIR = {"ph": "7.30", "pco2": "31", "na": "140", "cl": "110", "k": "4.0", "ca": "2.4",
             "mg": "0.85", "po4": "1.0", "lactate": "1.0", "albumin_gl": "40"}

    def test_total_ca_supheli_satir_check_ve_ca_kullanilmaz(self):
        satir = _batch([self.SATIR])[0]
        assert satir["status"] == "CHECK"
        assert "total Ca olabilir" in satir["warnings"]
        assert satir["ca"] is None
        assert satir["headline_dominant"].startswith("Kontrol gerekli (total Ca şüphesi)")

    def test_ca_girilmedi_yumusak_uyarisi_cikmaz(self):
        satir = _batch([self.SATIR])[0]
        assert "Ca2+ girilmediği" not in satir["soft_warnings"]

    def test_iyonize_ca_normal_satir_ok(self):
        satir = _batch([{**self.SATIR, "ca": "1.20"}])[0]
        assert satir["status"] == "OK"
        assert satir["ca"] == 1.2

    def test_esik_tam_1_6_kabul(self):
        satir = _batch([{**self.SATIR, "ca": "1.6"}])[0]
        assert satir["ca"] == 1.6
