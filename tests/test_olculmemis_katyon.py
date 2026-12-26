"""Kullanıcıya görünen metinlerde "ölçülmemiş katyon" denmez (Faruk'un kararı, 2026-12-26)."""

import constants
from core import StewartInput, analyze_stewart, interpret_sig, interpret_sig_categorical


def _metinler(deger):
    if isinstance(deger, str):
        yield deger
    elif isinstance(deger, dict):
        for d in deger.values():
            yield from _metinler(d)
    elif isinstance(deger, (list, tuple)):
        for d in deger:
            yield from _metinler(d)


def test_sabit_metinlerde_gecmez():
    for ad, deger in vars(constants).items():
        if ad.isupper():
            assert not any("ölçülmemiş katyon" in m.lower() for m in _metinler(deger)), ad


def test_sig_yorumlarinda_gecmez():
    for metin in (interpret_sig_categorical(-5.0, kalan=8.0), interpret_sig(-5.0, kalan=8.0)[0]):
        assert "katyon" not in metin.lower()
        assert "laboratuvar" in metin.lower()


def test_analiz_ciktisinda_gecmez():
    """Kalan pozitif: hem asidozda (salin) hem alkalozda."""
    for girdi in (
        dict(ph=7.30, pco2=34, na=140, cl=114, lactate=1.0, albumin_gl=42),
        dict(ph=7.46, pco2=43, na=138, cl=97, lactate=1.0, albumin_gl=38),
    ):
        out, _ = analyze_stewart(StewartInput(**girdi), "quick")
        assert out.residual_effect > 2
        assert "katyon" not in repr(out).lower()
