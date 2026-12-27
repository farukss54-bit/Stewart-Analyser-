"""Toplu CSV: boş BD hücresi, eksi değer ve satır sonundaki fazla virgül (denetim, 2026-12-27)."""
import io

import pytest
from fastapi.testclient import TestClient

from api.main import app
from services import process_batch, read_batch_csv

client = TestClient(app)


def _satirlar(metin):
    return process_batch(read_batch_csv(metin), "quick")[0]


def test_bos_baz_acigi_hucresi_isareti_cevirmez():
    satirlar = _satirlar("ph,pco2,na,cl,be,is_base_deficit\n7.25,25,136,100,-15,\n7.25,25,136,100,15,1\n")
    assert [s["be_used"] for s in satirlar] == [-15, -15]


@pytest.mark.parametrize("sutun, ad", [
    ("lactate", "Laktat"), ("k", "K⁺"), ("albumin", "Albümin"), ("albumin_gl", "Albümin"), ("hco3", "HCO₃")])
def test_eksi_deger_sessizce_atilmaz(sutun, ad):
    s = _satirlar(f"ph,pco2,na,cl,{sutun}\n7.40,40,140,104,-3\n")[0]
    assert s["status"] == "ERROR"
    assert ad in s["errors"] and "eksi olamaz" in s["errors"]


@pytest.mark.parametrize("mod", ["quick", "advanced"])
def test_satir_sonundaki_fazla_virgul(mod):
    r = client.post("/api/batch", json={"csv": "ph,pco2,na,cl\n7.40,41,140,104,\n7.30,30,138,108,\n", "mode": mod})
    assert r.status_code == 200
    assert [(s["ph"], s["pco2"], s["status"]) for s in r.json()["rows"]] == [(7.40, 41, "OK"), (7.30, 30, "OK")]


def test_fazla_dolu_sutun_kaydirilmaz():
    govde = client.post("/api/batch", json={"csv": "ph,pco2,na,cl\n7,40,41,140,104\n", "mode": "quick"}).json()
    assert govde["is_valid"] is False
    assert "başlıktan fazla sütun" in govde["errors"][0]


def test_bayt_dosyasi_da_okunur():
    assert list(read_batch_csv(io.BytesIO(b"ph,pco2,na,cl\n7.4,40,140,104,\n")).columns) == ["ph", "pco2", "na", "cl"]


def test_potasyum_uyarisi_toplu_analizde_de_var():
    s = _satirlar("ph,pco2,na,cl,k\n7.40,40,140,104,6.8\n")[0]
    assert s["warnings"].count("ciddi hiperkalemi") == 1


@pytest.mark.parametrize("metin", [
    "ph;pco2;na;cl;lactate\n7,25;25;136;100;8,5\n",      # Türkçe Excel
    "\ufeffph;pco2;na;cl;lactate\r\n7,25;25;136;100;8,5;\r\n",
    "ph;pco2;na;cl;lactate\n7.25;25;136;100;8.5\n",
])
def test_noktali_virgullu_dosya(metin):
    for kaynak in (metin, io.BytesIO(metin.encode("utf-8"))):
        s = process_batch(read_batch_csv(kaynak), "quick")[0][0]
        assert (s["status"], s["ph"], s["lactate"]) == ("OK", 7.25, 8.5)
    satir = client.post("/api/batch", json={"csv": metin, "mode": "quick"}).json()["rows"][0]
    assert (satir["ph"], satir["status"]) == (7.25, "OK")
