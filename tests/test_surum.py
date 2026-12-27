"""Sürüm numarası depoda her yerde aynıdır (kaynak: __init__.py)."""
import json
import re
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parent.parent


def _oku(dosya: str) -> str:
    return (KOK / dosya).read_text(encoding="utf-8")


SURUM = re.search(r'__version__ = "([^"]+)"', _oku("__init__.py")).group(1)


@pytest.mark.parametrize("dosya, metin", [
    ("ui_components.py", f"**v{SURUM}**"),
    ("docs/AGENTS.md", f"**Versiyon:** v{SURUM}"),
    ("CITATION.cff", f'\nversion: "{SURUM}"\n'),
    ("CHANGELOG.md", f"\n## [{SURUM}]"),
])
def test_metinlerdeki_surum(dosya, metin):
    assert metin in _oku(dosya)


def test_web_paketinin_surumu():
    kilit = json.loads(_oku("web/package-lock.json"))
    assert json.loads(_oku("web/package.json"))["version"] == SURUM
    assert (kilit["version"], kilit["packages"][""]["version"]) == (SURUM, SURUM)
