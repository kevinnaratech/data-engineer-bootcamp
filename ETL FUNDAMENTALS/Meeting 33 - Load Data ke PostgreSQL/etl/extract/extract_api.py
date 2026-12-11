import requests


def extract_api(url, limit=10):
    all_data = []
    page = 1

    while True:

        params = {
            "_page": page,
            "_limit": limit
        }

        # TODO 1: Kirim GET request dengan params dan timeout
        response = requests.get(url, params=params, timeout=10)

        # TODO 2: Periksa HTTP status
        response.raise_for_status()

        # TODO 3: Ambil response JSON
        data = response.json()

        # TODO 4: Jika data kosong, hentikan loop
        if not data:
            break

        # TODO 5: Tambahkan data ke all_data
        all_data.extend(data)

        # TODO 6: Naikkan nomor page
        page += 1

    return all_data