
from src.phone_validator import normalize_phone

def test_valid_egyptian_number():
    assert normalize_phone("01012345678") == "+201012345678"

def test_invalid_number():
    assert normalize_phone("12345") is None

def test_empty_number():
    assert normalize_phone("") is None

