"""
Çerçeveden bağımsız servis fonksiyonları (Streamlit içermez).

Bu fonksiyonlar önceden app.py içindeydi; hem Streamlit arayüzü hem de HTTP API
tarafından kullanılabilsin diye buraya taşındı. Gövdeleri değiştirilmeden taşınmıştır.
"""

import io
import warnings

import pandas as pd

from core import analyze_stewart, output_to_dict, stewart_input_from_normalized
from validation import validate_csv_row
from constants import SAMPLE_RANGES, SOFT_MESSAGES
from logger import log_analysis_error, log_batch_progress


def read_batch_csv(kaynak):
    """
    Toplu analiz CSV'sini okur (metin ya da ikili dosya). Hata: ValueError.

    Satırlarda başlıktan fazla sütun varsa pandas ilk sütunları sessizce dizin yapar ve değerler kayar.
    Fazlalık yalnız satır sonundaki boş hücrelerse (sondaki virgül) atılır, doluysa dosya reddedilir.
    """
    icerik = kaynak if isinstance(kaynak, str) else kaynak.read()
    ac = io.StringIO if isinstance(icerik, str) else io.BytesIO
    # Türkçe Excel alanları noktalı virgülle ayırır; ondalık virgülü validation.sanitize_numeric çevirir
    basliklar = (icerik if isinstance(icerik, str) else icerik.decode("utf-8", "replace")).lstrip().split("\n", 1)[0]
    ayirac = ";" if basliklar.count(";") > basliklar.count(",") else ","
    df = pd.read_csv(ac(icerik), sep=ayirac)
    if isinstance(df.index, pd.RangeIndex):
        return df
    fazla = df.index.nlevels
    if not df.iloc[:, -fazla:].isna().all(axis=None):
        raise ValueError("satırlarda başlıktan fazla sütun var. Ondalık virgüllü değerleri tırnak içine alın "
                         "ya da nokta kullanın.")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", pd.errors.ParserWarning)
        return pd.read_csv(ac(icerik), sep=ayirac, index_col=False)


def process_batch(df, mode):
    """Process batch CSV data"""
    results = []
    errors = []
    total = max(len(df), 1)

    for idx, (_, row) in enumerate(df.iterrows()):
        _progress = min((idx + 1) / total, 1.0)
        log_batch_progress(idx + 1, total, "processing")

        row_dict = row.to_dict()
        validation = validate_csv_row(row_dict, idx)

        if not validation.is_valid:
            error_msg = "; ".join(validation.errors)
            results.append({"row": idx + 1, "status": "ERROR", "errors": error_msg})
            errors.append({"row": idx + 1, "errors": error_msg})
            continue

        try:
            inp = stewart_input_from_normalized(validation.normalized_values)
            out, val = analyze_stewart(inp, mode)

            if val.is_valid:
                result = output_to_dict(inp, out)
                # Satır doğrulamasının uyarıları (örn. Na/Cl kolon yer değiştirme şüphesi) da sonuca girer;
                # aksi halde şüpheli satır uyarısız analiz edilmiş görünürdü
                result.update({
                    "row": idx + 1,
                    "status": "OK",
                    "warnings": "|".join(validation.warnings + val.warnings),
                })
                # Na/Cl kolon yer değiştirme şüphesi (yüksek/orta güven): değerler düzeltilmez ama satır
                # "OK" görünmez; aksi halde araştırma tablosunda geçerli veri gibi kullanılabilirdi
                if validation.kontrol_gerekli:
                    result["status"] = "CHECK"
                    nedenler = "; ".join(validation.kontrol_nedenleri)
                    result["headline_dominant"] = f"Kontrol gerekli ({nedenler}): {result['headline_dominant']}"
                # Aralık dışı diye atılan albümin için "girilmedi" denmez (satır uyarısı nedenini söyler)
                if "albumin" in validation.atilan:
                    result["soft_warnings"] = "|".join(
                        u for u in result["soft_warnings"].split("|") if u and u != SOFT_MESSAGES["missing_albumin"]
                    )
                results.append(result)
            else:
                error_text = "; ".join(val.errors)
                results.append({"row": idx + 1, "status": "ERROR", "errors": error_text})
                errors.append({"row": idx + 1, "errors": error_text})
        except Exception as e:
            err = str(e)
            results.append({"row": idx + 1, "status": "ERROR", "errors": err})
            errors.append({"row": idx + 1, "errors": err})
            log_analysis_error("batch_row_failed", {"row": idx, "error": err})

    log_batch_progress(total, total, "complete")
    return results, errors


def check_be_sign_error(ph: float, be: float, sample_type: str = "arterial") -> dict:
    """
    BE işaret hatası kontrolü.

    Normal sınırlar örnek türüne göre SAMPLE_RANGES'tan alınır (venözde pH 7.30–7.43,
    BE −2…+4.5); sınır değerler hata sayılmaz. Arteriyel davranış aynen korunur.

    Returns:
        dict with keys:
        - has_error: bool
        - message: str
        - suggested_be: float (işaret düzeltilmiş)
    """
    aralik = SAMPLE_RANGES["venous"] if sample_type == "venous" else SAMPLE_RANGES["arterial"]
    ph_low, ph_high = aralik.ph
    be_low, be_high = aralik.be

    # pH asidemi gösteriyor ama BE pozitif (alkaloz)
    if ph < ph_low and be > be_high:
        return {
            "has_error": True,
            "message": f"⚠️ pH ({ph:.2f}) asidemi gösteriyor ama BE ({be:+.1f}) pozitif. İşaret hatası olabilir!",
            "suggested_be": -be
        }

    # pH alkalemi gösteriyor ama BE negatif (asidoz)
    if ph > ph_high and be < be_low:
        return {
            "has_error": True,
            "message": f"⚠️ pH ({ph:.2f}) alkalemi gösteriyor ama BE ({be:+.1f}) negatif. İşaret hatası olabilir!",
            "suggested_be": -be
        }
    
    return {"has_error": False, "message": "", "suggested_be": be}
