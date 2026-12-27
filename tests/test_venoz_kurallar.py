import pytest
from constants import SAMPLE_RANGES, UI_TEXTS, VENOUS_PCO2_RULE_OUT

def test_araliklar():
    assert SAMPLE_RANGES["arterial"] == ((7.35, 7.45), (35, 45), (22, 28), (-2, 2))
    assert SAMPLE_RANGES["venous"] == ((7.30, 7.43), (38, 58), (22, 30), (-2, 4.5))
    assert VENOUS_PCO2_RULE_OUT == 45

def test_venoz_bildirimi():
    for ifade in ("Periferik", "santral", "Şokta"):
        assert ifade in UI_TEXTS["venous_notice"]
