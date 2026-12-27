"""Klinik doğrulaması yapılmadığı her arayüzde ve iki README'de yazar; laktat > 10 iken etilen glikol uyarısı."""
from pathlib import Path

import pytest

from constants import UI_TEXTS
from core import StewartInput, analyze_stewart

KOK = Path(__file__).resolve().parent.parent
CUMLE = "Bu aracın klinik doğrulaması henüz yapılmamıştır."


def test_streamlit_alt_metni():
    assert CUMLE in UI_TEXTS["disclaimer"]


@pytest.mark.parametrize("dosya, cumle", [
    ("web/app/components/Footer.tsx", CUMLE),
    ("README_TR.md", CUMLE),
    ("README.md", "This tool has not yet been clinically validated."),
])
def test_oteki_metinler(dosya, cumle):
    assert cumle in " ".join((KOK / dosya).read_text(encoding="utf-8").split())


@pytest.mark.parametrize("laktat, var", [(20, True), (10.1, True), (10, False), (3, False)])
def test_etilen_glikol_uyarisi(laktat, var):
    out, _ = analyze_stewart(StewartInput(ph=7.05, pco2=18, na=140, cl=104, lactate=laktat, albumin_gl=42), "quick")
    satirlar = next(n for n in out.cds_notes if n.category == "laktat").lines
    assert any(s.startswith("Kaçırılmaması gereken: etilen glikol") and "merkez laboratuvarda" in s
               for s in satirlar) is var
