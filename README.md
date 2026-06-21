# ETL Pipeline - Fundamental Pemrosesan Data

Repositori ini berisi pipeline ETL (Extract, Transform, Load) berbasis Python yang dirancang untuk mengambil, membersihkan, dan menyimpan data produk fashion dari Fashion Studio Dicoding secara otomatis.

---

## 🚀 Alur Kerja ETL (Pipeline Workflow)

Pipeline ini terdiri dari tiga tahap utama:

1. **Extract (Ekstraksi)**
   - Mengambil data produk fashion dari halaman katalog [Fashion Studio Dicoding](https://fashion-studio.dicoding.dev) (halaman 1 s.d. 50).
   - Menggunakan library `requests` untuk HTTP request dan `BeautifulSoup4` untuk parsing dokumen HTML (web scraping).
   - Mengumpulkan atribut seperti *Title*, *Price*, *Rating*, *Colors*, *Size*, dan *Gender*, serta mencatat waktu ekstraksi (*timestamp*).

2. **Transform (Transformasi)**
   - Membersihkan data mentah menggunakan library `pandas` dan `numpy`.
   - Mengonversi harga produk dari USD ke IDR dengan kurs Rp16.000.
   - Menghapus prefix label teks pada atribut *Rating*, *Colors*, *Size*, dan *Gender*.
   - Menyaring data tidak valid (menghapus produk bernama "Unknown Product", baris kosong, dan data duplikat).
   - Menyesuaikan tipe data kolom agar siap digunakan pada proses analisis lebih lanjut.

3. **Load (Pemuatan)**
   - Menyimpan data hasil transformasi ke dalam file CSV (`products.csv` dan `product.csv`).
   - Mengunggah data bersih ke spreadsheet Google Sheets target menggunakan **Google Sheets API V4**.

---

## 📁 Struktur Proyek

```text
├── docs/                         # Gambar dokumentasi pengujian
│   ├── Hasil Coverage.png        # Hasil coverage pengujian unit test
│   └── units test.png            # Log keberhasilan unit test
├── tests/                        # Folder berisi file Unit Test
│   ├── test_extract.py           # Pengujian untuk modul Extract
│   ├── test_transform.py         # Pengujian untuk modul Transform
│   └── test_load.py              # Pengujian untuk modul Load
├── utils/                        # Folder helper / modul pendukung
│   ├── extract.py                # Implementasi logika Extract
│   ├── transform.py              # Implementasi logika Transform
│   └── load.py                   # Implementasi logika Load
├── .gitignore                    # File untuk mengecualikan kredensial dan cache dari git
├── google-sheets-api.json.example# Template kredensial Google Sheets
├── main.py                       # Script utama untuk menjalankan ETL
├── requirements.txt              # Daftar dependensi library Python
└── submission.txt                # Catatan petunjuk submission asli
```

---

## 🛠️ Instalasi & Persiapan

1. **Kloning Repositori**
   ```bash
   git clone https://github.com/Kevinadiputra/ETL-Pipeline.git
   cd ETL-Pipeline
   ```

2. **Instal Dependensi**
   Pastikan Anda telah menginstal Python 3.8+ kemudian jalankan:
   ```bash
   pip install -r requirements.txt
   ```

3. **Konfigurasi Kredensial Google Sheets (Opsional)**
   - Salin file template kredensial:
     ```bash
     copy google-sheets-api.json.example google-sheets-api.json
     ```
   - Isi file `google-sheets-api.json` dengan kredensial Google Service Account Anda.
   - Bagikan akses edit spreadsheet target Anda ke email service account yang tercantum di file JSON tersebut.
   - (Opsional) Set Environment Variable `GOOGLE_SPREADSHEET_ID` jika ingin menulis ke Spreadsheet selain default.

---

## 🏃 Menjalankan Pipeline

Jalankan skrip utama untuk mengeksekusi pipeline ETL:
```bash
python main.py
```

---

## 🧪 Pengujian & Coverage (Unit Testing)

Aplikasi ini dilengkapi dengan unit test menggunakan pytest untuk memastikan stabilitas setiap fungsi extract, transform, dan load.

* **Menjalankan Unit Test:**
  ```bash
  python -m pytest tests
  ```

* **Menjalankan Analisis Coverage:**
  ```bash
  coverage run -m pytest tests
  coverage report
  ```

### Hasil Pengujian & Code Coverage

Berikut adalah bukti dokumentasi hasil unit test dan persentase cakupan kode (coverage) dari pipeline ini:

#### 1. Hasil Unit Test
![Unit Test](docs/units%20test.png)

#### 2. Hasil Code Coverage (100%)
![Coverage](docs/Hasil%20Coverage.png)

---

## 🔗 Tautan Terkait

* **Google Sheets Hasil ETL:** [Buka Spreadsheet](https://docs.google.com/spreadsheets/d/1OsVjlGFLeGxOvtRlhR9LFWAhakCQwWB7Xfwz2Jl7jEY/edit?usp=sharing)
