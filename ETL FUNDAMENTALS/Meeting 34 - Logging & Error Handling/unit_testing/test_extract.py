from unittest.mock import patch
from extract import extract_users


@patch("extract.requests.get")
def test_extract_users_success(mock_get):
    # Data yang diharapkan
    expected_data = [
        {"id": 1, "name": "Andi"},
        {"id": 2, "name": "Budi"}
    ]

    # Atur return value dari response.json()
    mock_get.return_value.json.return_value = expected_data

    # Panggil function yang diuji
    result = extract_users("https://example.com/users")

    # Periksa hasilnya dengan assert
    assert result == expected_data
    mock_get.return_value.raise_for_status.assert_called_once()
