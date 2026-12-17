import pytest
import requests
from transform import clean_names


def test_clean_names():
    # Input
    names = [" andi ", "budi ", " citra"]

    # Expected output
    expected = ["ANDI", "BUDI", "CITRA"]

    # Jalankan function dan simpan hasilnya
    result = clean_names(names)

    # Gunakan assert untuk membandingkan hasil dan expected
    assert result == expected

def test_clean_names_empty_list():
    names = []
    expected = []
    assert clean_names(names) == expected


# Test 2 — Whitespace only
def test_clean_names_whitespace():
    names = ["", " "]
    expected = ["", ""]
    assert clean_names(names) == expected

def test_clean_names_invalid_input():
    # Uji clean_names(None)
    with pytest.raises(TypeError):
        clean_names(None)

def extract_users(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    return response.json()