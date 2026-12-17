import logging
import time
import requests

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)


def extract_with_retry(url, max_retries=3):
    retryable_status_codes = {429, 500, 502, 503, 504}

    for attempt in range(1, max_retries + 1):
        try:
            # TODO 1: Kirim GET request dengan timeout 10
            logging.info(f"Percobaan ke-{attempt} mengambil data dari: {url}")
            response = requests.get(url, timeout=10)

            # TODO 2: Periksa HTTP status
            response.raise_for_status()

            # TODO 3: Return JSON jika berhasil
            logging.info("Data berhasil diekstrak.")
            return response.json()

        except requests.exceptions.RequestException as err:
            # Tentukan apakah error ini layak untuk di-retry
            is_retryable = False

            if isinstance(
                err,
                (requests.exceptions.Timeout, requests.exceptions.ConnectionError),
            ):
                is_retryable = True
                logging.warning(
                    f"Percobaan ke-{attempt} gagal karena masalah jaringan/timeout: {err}"
                )

            elif isinstance(err, requests.exceptions.HTTPError):
                status_code = err.response.status_code if err.response else None
                if status_code in retryable_status_codes:
                    is_retryable = True
                    logging.warning(
                        f"Percobaan ke-{attempt} gagal dengan status retryable ({status_code}): {err}"
                    )
                else:
                    logging.error(
                        f"Error HTTP permanen ({status_code}), tidak di-retry: {err}"
                    )

            else:
                logging.error(f"Error request tidak terduga: {err}")

            # Jika tidak layak retry ATAU sudah mencapai batas maksimal percobaan
            if not is_retryable or attempt == max_retries:
                logging.error(
                    f"Berhenti setelah {attempt} percobaan. Meneruskan error."
                )
                raise

            # TODO 6: Hitung exponential backoff
            delay = 1 * (2 ** (attempt - 1))

            # TODO 7: Tunggu sebelum mencoba kembali
            logging.info(f"Menunggu {delay} detik sebelum mencoba lagi...")
            time.sleep(delay)
