# test_birimler.py
# Klinik denetim Adım 6 (K8): fosfat ve Mg için mg/dL ↔ mmol/L birim seçimi.
#
# Dönüşüm: mmol/L = mg/dL × 10 / molar kütle (g/mol). Standart atom kütleleri:
# Mg 24.305, P 30.974. Örnekler: fosfor 3.5 mg/dL = 1.130 mmol/L; Mg 2.0 mg/dL = 0.823 mmol/L.

import io
import contextlib

import pytest
from fastapi.testclient import TestClient

from api.main import app
from validation import mgdl_to_mmol, validate_input_dict, validate_csv_row
from constants import MG_MOLAR_MASS, P_MOLAR_MASS

client = TestClient(app)

TEMEL = {"ph": 7.30, "pco2": 32, "na": 140, "cl": 105, "k": 4.0, "ca": 1.2,
         "lactate": 1.0, "albumin": 40.0, "mode": "advanced"}


class TestDonusum:
    def test_fosfat_mgdl_mmol(self):
        assert mgdl_to_mmol(3.5, P_MOLAR_MASS) == pytest.approx(1.130, abs=0.001)

    def test_mg_mgdl_mmol(self):
        assert mgdl_to_mmol(2.0, MG_MOLAR_MASS) == pytest.approx(0.823, abs=0.001)


class TestApiBirimSecimi:
    def test_fosfat_mgdl_ile_mmol_ayni_sonuc(self):
        mmol = client.post("/api/analyze", json={**TEMEL, "mg": 0.85, "po4": 1.13}).json()["result"]
        mgdl = client.post("/api/analyze", json={**TEMEL, "mg": 0.85, "po4": 3.5, "po4_unit": "mg/dL"}).json()["result"]
        assert mgdl["sig"] == pytest.approx(mmol["sig"], abs=0.1)

    def test_mg_mgdl_ile_mmol_ayni_sonuc(self):
        mmol = client.post("/api/analyze", json={**TEMEL, "po4": 1.0, "mg": 0.82}).json()["result"]
        mgdl = client.post("/api/analyze", json={**TEMEL, "po4": 1.0, "mg": 2.0, "mg_unit": "mg/dL"}).json()["result"]
        assert mgdl["sig"] == pytest.approx(mmol["sig"], abs=0.1)

    def test_varsayilan_birim_mmol(self):
        a = client.post("/api/analyze", json={**TEMEL, "mg": 0.85, "po4": 1.0}).json()["result"]
        b = client.post("/api/analyze", json={**TEMEL, "mg": 0.85, "po4": 1.0,
                                              "mg_unit": "mmol/L", "po4_unit": "mmol/L"}).json()["result"]
        assert a == b

    def test_meta_mgdl_sinirlarini_verir(self):
        limits = client.get("/api/meta").json()["limits"]
        assert limits["po4_mgdl"]["max"] == pytest.approx(4.0 * P_MOLAR_MASS / 10, abs=0.01)
        assert limits["mg_mgdl"]["max"] == pytest.approx(3.0 * MG_MOLAR_MASS / 10, abs=0.01)


class TestCsvKolonlari:
    def test_po4_mgdl_kolonu_cevrilir_ve_uyarilir(self):
        r = validate_input_dict({"ph": "7.3", "pco2": "32", "na": "140", "cl": "105", "po4_mgdl": "3,5"})
        assert r.normalized_values["po4"] == pytest.approx(1.130, abs=0.001)
        assert any("mg/dL" in w for w in r.warnings)

    def test_mg_mgdl_kolonu_cevrilir(self):
        r = validate_csv_row({"pH": "7.3", "pCO2": "32", "Na": "140", "Cl": "105", "Mg_mgdl": "2.0"}, 0)
        assert r.normalized_values["mg"] == pytest.approx(0.823, abs=0.001)

    def test_iki_birimde_birden_verilirse_hata(self):
        r = validate_input_dict({"ph": "7.3", "pco2": "32", "na": "140", "cl": "105", "po4": "1.1", "po4_mgdl": "3.5"})
        assert not r.is_valid

    def test_okunamayan_mgdl_hucresi_hata(self):
        r = validate_input_dict({"ph": "7.3", "pco2": "32", "na": "140", "cl": "105", "po4_mgdl": "3.5x"})
        assert not r.is_valid
