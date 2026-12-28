"""Venöz mod: doğrulama, CSV, işaret denetimi ve türün korunması (Görev 4)."""
import io

import pandas as pd
import pytest

from core import (
    StewartInput,
    analyze_stewart,
    dict_to_input,
    output_to_dict,
    stewart_input_from_normalized,
)
from services import check_be_sign_error, process_batch, read_batch_csv
from validation import parse_sample_type, sanitize_csv_row, validate_csv_row, validate_input_dict


def coz(csv):
    return process_batch(read_batch_csv(csv), "quick")[0]


# --- Planın kırmızı testleri ---

@pytest.mark.parametrize("hucre", ["venous", "VENÖZ", " venoz "])
def test_venoz_satir(hucre):
    r = coz(f"ph,pco2,na,cl,sample_type\n7.36,48,140,104,{hucre}")[0]
    assert (r["status"], r["sample_type"]) == ("OK", "venous")
    assert r["headline_dominant"] == "Normal asit-baz dengesi"

def test_arteriyel_turkce_buyuk_harf():
    assert coz("ph,pco2,na,cl,sample_type\n7.40,40,140,102,ARTERİYEL")[0]["sample_type"] == "arterial"

def test_sutun_yoksa_arteriyel():
    r = coz("ph,pco2,na,cl\n7.36,48,140,104")[0]
    assert (r["status"], r["sample_type"]) == ("OK", "arterial")

@pytest.mark.parametrize("hucre", ["", "kapiller", "1"])
def test_bos_ya_da_taninmayan_tur_satir_hatasidir(hucre):
    r = coz(f"ph,pco2,na,cl,sample_type,k\n7.36,48,140,104,{hucre},4.0")[0]
    assert r["status"] == "ERROR" and "sample_type" in r["errors"]

def test_isaret_denetimi_venoz_araligi_kullanir():
    assert check_be_sign_error(7.32, 3.0)["has_error"] is True
    assert check_be_sign_error(7.32, 3.0, "venous")["has_error"] is False
    assert check_be_sign_error(7.20, 5.0, "venous")["has_error"] is True


# --- parse_sample_type ---

@pytest.mark.parametrize("hucre", ["arterial", "arteriyel", "ARTERİYEL", " Arterial "])
def test_parse_arteriyel(hucre):
    assert parse_sample_type(hucre) == "arterial"

@pytest.mark.parametrize("hucre", ["venous", "venoz", "venöz", "VENÖZ", " Venoz "])
def test_parse_venoz(hucre):
    assert parse_sample_type(hucre) == "venous"

@pytest.mark.parametrize("hucre", [None, float("nan"), "", "   ", "kapiller", "1", 1])
def test_parse_taninmayan_none(hucre):
    assert parse_sample_type(hucre) is None


# --- Başlık boşlukları yalnız sample_type için ---

@pytest.mark.parametrize("baslik", ["sample_type ", " Sample_Type"])
def test_tur_sutunu_baslik_bosluguna_ragmen_taninir(baslik):
    r = coz(f"ph,pco2,na,cl,{baslik}\n7.36,48,140,104,Venöz")[0]
    assert (r["status"], r["sample_type"]) == ("OK", "venous")

def test_sanitize_yalniz_sample_type_basligini_kirpar():
    satir = sanitize_csv_row({" Sample_Type": "Venöz", " ph": "7.40", "PCO2": "48"})
    assert satir["sample_type"] == "Venöz"
    assert " ph" in satir and "ph" not in satir
    assert "pco2" in satir


# --- sample_type başlığı: boşluk ve tire varyantları (Görev 4 denetimi) ---

@pytest.mark.parametrize("baslik", ["Sample Type", "sample type", "sample-type"])
def test_tur_sutunu_bosluk_ve_tire_varyantlariyla_taninir(baslik):
    assert sanitize_csv_row({baslik: "Venöz"}) == {"sample_type": "Venöz"}

def test_diger_basliklar_icin_bosluk_ve_tire_donusumu_yok():
    satir = sanitize_csv_row({"sample types": "Venöz", "Pco-Type": "48", " ph": "7.40"})
    assert satir == {"sample types": "Venöz", "pco-type": "48", " ph": "7.40"}


# --- Anahtarın varlığı değeri değil ---

@pytest.mark.parametrize("hucre", [float("nan"), None, ""])
def test_tur_anahtari_varsa_gecersiz_hucre_sessizce_arteriyel_olmaz(hucre):
    sonuc = validate_input_dict(
        {"ph": 7.36, "pco2": 48, "na": 140, "cl": 104, "sample_type": hucre})
    assert sonuc.is_valid is False
    assert any("sample_type" in e for e in sonuc.errors)
    assert "sample_type" not in sonuc.normalized_values


# --- normalized_values → stewart_input_from_normalized ---

def test_normalized_values_turu_tasir_ve_input_korur():
    sonuc = validate_csv_row(
        {"ph": 7.36, "pco2": 48, "na": 140, "cl": 104, "lactate": 1.5,
         "albumin_gl": 42, "sample_type": "VENÖZ"}, 0)
    assert sonuc.is_valid
    assert sonuc.normalized_values["sample_type"] == "venous"
    assert stewart_input_from_normalized(sonuc.normalized_values).sample_type == "venous"

def test_sutun_yoksa_normalized_arteriyel():
    sonuc = validate_csv_row({"ph": 7.36, "pco2": 48, "na": 140, "cl": 104}, 0)
    assert sonuc.is_valid
    assert sonuc.normalized_values["sample_type"] == "arterial"


# --- output_to_dict / dict_to_input ---

def test_output_to_dict_ilk_sutun_ph_son_sutun_sample_type():
    inp = StewartInput(ph=7.36, pco2=48, na=140, cl=104, lactate=1.5, albumin_gl=42,
                       sample_type="venous")
    out, dogrulama = analyze_stewart(inp, "quick")
    assert dogrulama.is_valid
    satir = output_to_dict(inp, out)
    sutunlar = list(satir)
    assert sutunlar[0] == "ph"
    assert sutunlar[-1] == "sample_type"
    assert satir["sample_type"] == "venous"

    arteriyel = StewartInput(ph=7.36, pco2=48, na=140, cl=104, lactate=1.5, albumin_gl=42)
    out_a, _ = analyze_stewart(arteriyel, "quick")
    assert output_to_dict(arteriyel, out_a)["sample_type"] == "arterial"

def test_dict_to_input_turu_korur_ve_alan_yoksa_arteriyel():
    inp = StewartInput(ph=7.36, pco2=48, na=140, cl=104, lactate=1.5, albumin_gl=42,
                       sample_type="venous")
    out, _ = analyze_stewart(inp, "quick")
    satir = output_to_dict(inp, out)
    assert dict_to_input(satir).sample_type == "venous"
    satir.pop("sample_type")
    assert dict_to_input(satir).sample_type == "arterial"


# --- dict_to_input: tanınmayan tür sessizce arteriyel sayılmaz (Görev 4 denetimi) ---

@pytest.mark.parametrize("deger", ["kapiller", "", None, 1])
def test_dict_to_input_taninmayan_tur_value_error(deger):
    with pytest.raises(ValueError) as hata:
        dict_to_input({"ph": 7.36, "pco2": 48, "na": 140, "cl": 104, "sample_type": deger})
    assert str(hata.value) == "sample_type arterial ya da venous olmalı"

def test_dict_to_input_alan_yoksa_arteriyel():
    assert dict_to_input({"ph": 7.36, "pco2": 48, "na": 140, "cl": 104}).sample_type == "arterial"


# --- İndirilen sonuç dosyası geri yüklenince tür korunur ---

@pytest.mark.parametrize("bomlu", [False, True])
def test_indirilen_sonuc_dosyasi_venoz_satiri_venoz_kalar(bomlu):
    df = read_batch_csv(
        "ph,pco2,na,cl,lactate,albumin_gl,sample_type\n7.36,48,140,104,1.5,42,VENÖZ")
    sonuc = validate_csv_row(df.iloc[0].to_dict(), 0)
    assert sonuc.is_valid
    inp = stewart_input_from_normalized(sonuc.normalized_values)
    out, dogrulama = analyze_stewart(inp, "quick")
    assert dogrulama.is_valid
    # Uygulamadaki "Sonucu İndir (CSV)" gibi tek satırlık UTF-8 metin
    dosya = pd.DataFrame([output_to_dict(inp, out)]).to_csv(index=False)
    kaynak = io.BytesIO(("\ufeff" + dosya).encode("utf-8")) if bomlu else dosya
    geri = process_batch(read_batch_csv(kaynak), "quick")[0][0]
    assert (geri["status"], geri["sample_type"]) == ("OK", "venous")
    assert geri["headline_dominant"] == "Normal asit-baz dengesi"


# --- check_be_sign_error: arteriyel aynen, venöz sınırlar ---

@pytest.mark.parametrize("ph,be,beklenen", [
    (7.35, 5.0, False),
    (7.34, 2.0, False),
    (7.34, 2.1, True),
    (7.45, -5.0, False),
    (7.46, -2.0, False),
    (7.46, -2.1, True),
])
def test_isaret_denetimi_arteriyel_sinirlar_aynen(ph, be, beklenen):
    sonuc = check_be_sign_error(ph, be)
    assert sonuc["has_error"] is beklenen
    assert check_be_sign_error(ph, be, "arterial") == sonuc

def test_isaret_denetimi_arteriyel_mesajlar_aynen():
    assert check_be_sign_error(7.20, 5.0)["message"] == (
        "⚠️ pH (7.20) asidemi gösteriyor ama BE (+5.0) pozitif. İşaret hatası olabilir!")
    assert check_be_sign_error(7.50, -5.0)["message"] == (
        "⚠️ pH (7.50) alkalemi gösteriyor ama BE (-5.0) negatif. İşaret hatası olabilir!")

@pytest.mark.parametrize("ph,be,beklenen", [
    (7.30, 5.0, False),
    (7.29, 4.5, False),
    (7.29, 4.6, True),
    (7.43, -5.0, False),
    (7.44, -2.0, False),
    (7.44, -2.1, True),
    (7.32, 3.0, False),
])
def test_isaret_denetimi_venoz_sinirlar(ph, be, beklenen):
    assert check_be_sign_error(ph, be, "venous")["has_error"] is beklenen


# --- Türkçe Excel: noktalı virgül ve ondalık virgül ---

def test_turkce_excel_noktali_virgullu_dosya():
    csv = ("ph;pco2;na;cl;sample_type\n"
           "7,36;48;140;104;VENÖZ\n"
           "7,40;40;140;102;ARTERİYEL\n"
           "7,36;48;140;104;\n")
    for kaynak in (csv, io.BytesIO(csv.replace("\n", "\r\n").encode("utf-8-sig"))):
        satirlar = process_batch(read_batch_csv(kaynak), "quick")[0]
        assert [(s["status"], s.get("sample_type")) for s in satirlar[:2]] == [
            ("OK", "venous"), ("OK", "arterial")]
        assert satirlar[0]["headline_dominant"] == "Normal asit-baz dengesi"
        assert satirlar[2]["status"] == "ERROR" and "sample_type" in satirlar[2]["errors"]
