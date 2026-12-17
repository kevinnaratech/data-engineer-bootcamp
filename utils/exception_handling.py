import requests
import logging

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)

def extract_data(url):

    try:
        # TODO: Kirim GET request
        logging.info(f"mengambil data dari: {url}")
        response = requests.get(url, timeout=10)

        # TODO: Periksa HTTP status
        response.raise_for_status()

        # TODO: Ambil JSON  
        data = response.json()

    except requests.exceptions.Timeout:
        logging.error("Permintaan timeout")
        raise

    except requests.exceptions.HTTPError as http_err:
        logging.error(f"HTTP terjadi error: {http_err}")
        raise

    except requests.exceptions.ConnectionError:
        logging.error("Gagal terhubung ke server, periksa koneksi internet anda")
        raise

    except Exception as err:
        logging.error(f"Terjadi kesalahan tidak terduga: {err}")
        raise

    else:
        logging.info("Data berhasil di ekstrak")
        return data 

    finally:
        logging.info("Proses extract_data selesai dijalankan.")

if __name__ == "__main__":
    url = "https://jsonplaceholder.typicode.com/users"

    try:
        data = extract_data(url)
        print(data)

    except requests.exceptions.RequestException:
        logging.error("Pipeline gagal mengambil data")