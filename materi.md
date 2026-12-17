# Meeting 34 — Logging, Error Handling, Orchestration & Unit Testing (Project 2, Final)

## Ringkasan
Pertemuan terakhir Project 2. Membahas Python logging beserta levelnya, exception handling, retry mechanism dengan exponential backoff, transaction untuk mencegah partial load (database reliability), pengenalan pipeline orchestration dengan Apache Airflow (DAG dan task), serta unit testing dengan pytest. Semuanya digabungkan ke dalam ETL pipeline end-to-end.

## 1. Learning Objectives

Setelah pertemuan ini, kita harus bisa:

1. mengimplementasikan Python logging,
2. memahami exception handling,
3. membedakan error yang perlu di-retry dan yang tidak,
4. mengimplementasikan retry mechanism,
5. memastikan pipeline tidak menghasilkan data parsial ketika proses gagal,
6. menggabungkan semuanya ke dalam ETL pipeline end-to-end.

---

# Bagian A — Logging & Error Handling

## 2. Logging

**Logging** adalah mekanisme untuk mencatat aktivitas aplikasi selama program berjalan.

Bayangkan pipeline ETL berjalan otomatis setiap hari pukul 02.00. Kalau pipeline gagal, bagaimana kita tahu:

- proses extract berhasil atau gagal?
- berapa banyak data yang berhasil diambil?
- apakah transform mengalami masalah?
- apakah database berhasil menerima data?
- apa penyebab kegagalannya?

Di sinilah logging digunakan.

### Logging levels
Python menyediakan lima level logging utama.

| Level | Fungsi |
|-------|--------|
| `DEBUG` | informasi detail untuk debugging |
| `INFO` | informasi aktivitas normal |
| `WARNING` | ada kondisi mencurigakan |
| `ERROR` | terjadi kegagalan suatu proses |
| `CRITICAL` | kegagalan serius yang mengancam aplikasi |

Contoh penggunaan dalam ETL:

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filename="etl_pipeline.log"
)

logging.info("ETL Pipeline started")
logging.info("Extract completed")
logging.warning("Some records contain null values")
logging.error("Failed to load data")
```

### Kenapa logging, bukan `print()`?
Karena logging menyediakan:

- timestamp,
- severity level,
- output ke file,
- kemudahan monitoring,
- informasi error yang lebih terstruktur.

Di production, logging jauh lebih berguna daripada sekadar `print()`.

## 3. Exception Handling

Kita sudah pernah memakai `try-except` saat API extraction. Sekarang kita tingkatkan penerapannya.

```python
try:
    extract_data()

except requests.exceptions.Timeout:
    logging.error("API request timeout")

except requests.exceptions.RequestException:
    logging.exception("API extraction failed")

except Exception:
    logging.exception("Unexpected error occurred")
```

Perhatikan perbedaannya:

| Fungsi | Perilaku |
|--------|----------|
| `logging.error()` | mencatat pesan error |
| `logging.exception()` | mencatat pesan sekaligus traceback (dipanggil di dalam exception handler) |

**Prinsip penting:** jangan menangkap semua exception lalu membiarkan pipeline tetap berjalan seolah-olah berhasil. Kalau extraction gagal, transform dan load tidak boleh diam-diam melanjutkan proses dengan data kosong.

## 4. Retry Mechanism

Bayangkan API sedang mengalami gangguan sementara. Request pertama gagal, tetapi request kedua berhasil. Apakah pipeline harus langsung dihentikan? Belum tentu. Kita bisa memakai **retry mechanism**.

### Alur retry pada ETL

```text
API Request
     ↓
Request gagal?
 ├── Tidak → Lanjutkan ETL
 └── Ya → Retry request
            ↓
      Batas retry tercapai?
       ├── Belum → ulangi request
       └── Sudah → hentikan pipeline dan catat error
```

Jika retry berhasil, lanjutkan. Jika seluruh percobaan gagal, hentikan pipeline dan catat error.

Contoh implementasi sederhana:

```python
import time
import logging
import requests

def extract_with_retry(url, max_retries=3):
    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(
                url,
                timeout=10
            )
            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException:
            logging.exception(
                f"Request failed: attempt {attempt}"
            )

            if attempt == max_retries:
                raise

            time.sleep(2 ** (attempt - 1))
```

Di sini kita memakai **exponential backoff**:

| Retry | Waktu tunggu |
|-------|--------------|
| 1 | 1 detik |
| 2 | 2 detik |
| 3 | 4 detik |

**Catatan:** retry cocok untuk kegagalan sementara seperti timeout, koneksi terputus, atau HTTP 503. Jangan sembarangan me-retry HTTP 400 atau 401, karena biasanya itu butuh perbaikan request atau autentikasi.

## 5. Transaction & Data Integrity

Bagian ini penting untuk Data Engineer.

### 5.1 Masalah partial load
Bayangkan pipeline melakukan:

1. insert 500 data ke PostgreSQL,
2. insert 300 data berhasil,
3. terjadi error pada data berikutnya.

Apa yang terjadi kalau tidak memakai transaction? Database mungkin menyimpan 300 data pertama meskipun keseluruhan proses gagal. Ini disebut masalah **partial load**. Solusinya adalah transaction.

### 5.2 Database Reliability
**Database reliability** adalah kemampuan sistem untuk menjaga konsistensi dan keutuhan data meskipun proses mengalami kegagalan.

Bayangkan pipeline berikut:

```text
Extract API
    |
Transform Data
    |
Load dim_users
    |
Load fact_orders
```

Misalnya:

- `dim_users` berhasil dimasukkan ke PostgreSQL,
- `fact_orders` gagal karena constraint violation.

Tanpa mekanisme reliability, database bisa berisi data setengah jadi (partial load). Dalam Data Engineering, kondisi ini harus dihindari ketika kedua operasi memang harus berhasil sebagai satu kesatuan.

### 5.3 Database Transaction
Transaction memungkinkan beberapa operasi database diperlakukan sebagai satu unit kerja. Prinsip utamanya adalah **ACID**:

| Prinsip | Arti |
|---------|------|
| Atomicity | semua operasi berhasil atau semuanya dibatalkan |
| Consistency | data tetap memenuhi aturan database |
| Isolation | transaction tidak saling mengganggu secara tidak semestinya |
| Durability | perubahan yang sudah commit tetap tersimpan |

Dua konsep yang wajib dipahami:

- `COMMIT`: menyimpan perubahan secara permanen.
- `ROLLBACK`: membatalkan perubahan transaction yang gagal.

### 5.4 Implementasi dengan SQLAlchemy
Kita memakai fitur transaction dari SQLAlchemy:

```python
with engine.begin() as connection:
    connection.execute(
        text("INSERT INTO dim_users (user_id, name) VALUES (1, 'Andi')")
    )
    connection.execute(
        text("INSERT INTO dim_users (user_id, name) VALUES (2, 'Budi')")
    )
```

Apa yang terjadi?

- Jika semua query berhasil, SQLAlchemy melakukan commit.
- Jika ada exception, SQLAlchemy melakukan rollback.

Jadi kita tidak perlu memanggil `commit()` dan `rollback()` secara manual pada pola context manager ini.

---

# Bagian B — Pipeline Orchestration

## 6. Apa Itu Pipeline Orchestration?

**Pipeline orchestration** adalah proses mengatur, menjalankan, dan memantau rangkaian task dalam sebuah data pipeline berdasarkan urutan dan dependency tertentu.

ETL Project 2 kita:

```text
       START
         |
         v
   Extract API
         |
         v
  Transform Data
         |
         v
 Data Quality Check
         |
         v
   Load PostgreSQL
         |
         v
       DONE
```

Urutannya tidak boleh sembarangan:

- Transform tidak boleh berjalan sebelum Extract selesai.
- Load tidak boleh berjalan jika Data Quality Check gagal.
- Pipeline harus mencatat status setiap task.

Itulah fungsi orchestration.

## 7. Kenapa Butuh Orchestration?

Bayangkan pipeline sudah punya 10 proses. Kalau semuanya dijalankan manual dengan Python:

```python
extract_data()
transform_data()
validate_data()
load_data()
```

Memang bisa jalan. Tetapi bagaimana jika:

- pipeline harus berjalan setiap hari pukul 00.00?
- extract gagal dan perlu retry?
- kita ingin menjalankan ulang task tertentu?
- kita ingin melihat task mana yang gagal?
- pipeline punya dependency antar-task?

Kita membutuhkan orchestration tool.

## 8. Mengenal Apache Airflow

**Apache Airflow** adalah workflow orchestration platform untuk mengatur dan memantau workflow berbasis task. Dokumentasi: [Apache Airflow Documentation](https://airflow.apache.org/docs/).

Konsep utama Airflow:

| Komponen | Fungsi |
|----------|--------|
| DAG | mendefinisikan workflow |
| Task | satu unit pekerjaan |
| Operator | mendefinisikan jenis pekerjaan |
| Scheduler | menentukan kapan DAG dijalankan |
| Executor | menentukan bagaimana task dieksekusi |
| Web UI | monitoring workflow |

### A. DAG (Directed Acyclic Graph)
DAG adalah representasi workflow yang mendefinisikan task dan dependency-nya. Contoh sederhana:

```python
extract_task >> transform_task >> load_task
```

Artinya:

1. Extract harus selesai terlebih dahulu.
2. Setelah berhasil, Transform dijalankan.
3. Setelah Transform berhasil, Load dijalankan.

### B. Task
Task adalah unit pekerjaan dalam DAG. Contoh:

```text
Task 1: Extract API
Task 2: Transform Data
Task 3: Validate Data
Task 4: Load PostgreSQL
```

Setiap task memiliki status seperti: `scheduled`, `queued`, `running`, `success`, `failed`, dan `up_for_retry`.

## 9. Python Script vs Airflow

| Python Script | Airflow |
|---------------|---------|
| menjalankan fungsi | mengatur workflow |
| eksekusi manual atau terjadwal eksternal | scheduler bawaan |
| logging yang kita bangun sendiri | monitoring dan task logs |
| retry perlu kita implementasikan | mendukung retry per task |
| dependency kita atur sendiri | dependency di DAG |

**Penting:** Airflow bukan pengganti Python, SQL, atau ETL code. Airflow mengatur **kapan dan bagaimana** kode tersebut dijalankan.

---

# Bagian C — Unit Testing

## 10. Apa Itu Unit Testing?

**Unit testing** adalah proses menguji bagian terkecil dari program, biasanya satu function, untuk memastikan hasilnya sesuai dengan yang diharapkan.

Bayangkan ETL pipeline kita:

```text
Extract API
    |
Transform Data
    |
Validate Data
    |
Load PostgreSQL
```

Tanpa unit testing, kita mungkin harus menjalankan seluruh pipeline setiap kali ingin memastikan satu fungsi bekerja. Dengan unit testing, kita bisa menguji setiap fungsi secara terpisah. Contohnya:

- Apakah Extract berhasil mengambil data?
- Apakah Transform berhasil membersihkan data?
- Apakah Validate mendeteksi data duplikat?
- Apakah fungsi memberikan error ketika input tidak valid?

## 11. Apa Itu pytest?

**pytest** adalah framework Python untuk menulis dan menjalankan automated tests. Dokumentasi: [pytest documentation](https://docs.pytest.org/).

Kenapa memakai pytest?

1. Sintaks sederhana.
2. Bisa menguji banyak function secara otomatis.
3. Bisa memeriksa hasil menggunakan `assert`.
4. Mendukung mocking dan fixtures.
5. Banyak digunakan dalam Python development.

## 12. Struktur Dasar Unit Testing

Misalnya kita punya function di `transform.py`:

```python
def uppercase_names(names):
    return [name.upper() for name in names]
```

Function tersebut bertugas mengubah seluruh nama menjadi uppercase. Sekarang kita buat test di `test_transform.py`:

```python
from transform import uppercase_names

def test_uppercase_names():
    result = uppercase_names(["andi", "budi"])
    assert result == ["ANDI", "BUDI"]
```

Perhatikan bagian ini:

```python
assert result == ["ANDI", "BUDI"]
```

`assert` digunakan untuk memastikan hasil aktual sama dengan hasil yang diharapkan. Jika sesuai, test berhasil. Jika tidak, test gagal.

## 13. Menjalankan pytest

Install terlebih dahulu:

```bash
pip install pytest
```

Jalankan dari root project:

```bash
pytest
```

Contoh output:

```text
==================== test session starts ====================

test_transform.py .                         [100%]

===================== 1 passed ===============================
```

Arti simbol:

| Simbol | Arti |
|--------|------|
| `.` | test passed |
| `F` | test failed |
| `E` | error saat setup atau eksekusi test |

---

## Cheat Sheet

| Topik | Ringkasan |
|-------|-----------|
| Logging | `logging.info/warning/error`, jangan pakai `print()` di production |
| `logging.exception()` | mencatat pesan beserta traceback di dalam `except` |
| Exception handling | tangkap error spesifik, jangan diam-diam lanjut dengan data kosong |
| Retry | untuk kegagalan sementara (timeout, 503), pakai exponential backoff |
| Jangan retry | HTTP 400 / 401, karena butuh perbaikan request atau autentikasi |
| Partial load | sebagian data masuk saat proses gagal, dicegah dengan transaction |
| `engine.begin()` | otomatis commit jika sukses dan rollback jika exception |
| Orchestration | mengatur urutan, jadwal, retry, dan monitoring task |
| Airflow | DAG, Task, Operator, Scheduler, Executor, Web UI |
| `extract >> transform >> load` | menyatakan dependency antar-task |
| pytest | `assert hasil == yang_diharapkan`, jalankan dengan `pytest` |

Gambaran akhir ETL pipeline Project 2:

```text
Extract (retry + logging)
        ↓
Transform (Pandas)
        ↓
Data Quality Check
        ↓
Load (transaction, tanpa partial load)
        ↓
Unit test di setiap tahap · Orchestration dengan Airflow
```