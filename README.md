# Credit Risk Data Pipeline

[![CI](https://github.com/Aulyaaaaa/CREEDIT-RISK-ANALYTIC/actions/workflows/ci.yml/badge.svg)](https://github.com/Aulyaaaaa/CREEDIT-RISK-ANALYTIC/actions/workflows/ci.yml)

Pipeline data end-to-end untuk menganalisis risiko gagal bayar pinjaman. Pipeline ini mengolah data mentah dari Kaggle menjadi dataset analitik yang tervalidasi, tersimpan dalam star schema DuckDB, dan dapat digunakan untuk model prediksi. Seluruh tahap diorkestrasi dengan Apache Airflow di dalam Docker, diuji secara otomatis, dan diperiksa setiap perubahan kode melalui GitHub Actions.

---

## 1. Masalah dan Pertanyaan Analitik

**Masalah:** Lembaga pembiayaan perlu mengetahui faktor yang berkaitan dengan gagal bayar pinjaman agar keputusan pemberian kredit lebih terukur.

**Pertanyaan analitik:**
> Faktor apa yang paling berkaitan dengan gagal bayar pinjaman, dan seberapa baik model machine learning memprediksinya?

**Tujuan pipeline:** mengubah data mentah menjadi data yang bersih, tervalidasi, dan dapat ditelusuri, sehingga hasil analisis dapat dipertanggungjawabkan.

---

## 2. Dataset

| Keterangan | Isi |
|---|---|
| Nama dataset | Credit Risk Dataset |
| Sumber | https://www.kaggle.com/datasets/laotse/credit-risk-dataset |
| Penerbit / pengunggah | laotse (Kaggle) |
| Lisensi | [isi sesuai halaman Kaggle, bagian License] |
| Tanggal akses | [isi tanggal kamu mengunduh] |
| Unit observasi | 1 baris = 1 pengajuan pinjaman |
| Jumlah data mentah | 32.581 baris, 12 kolom |
| Variabel target | `loan_status` (1 = gagal bayar, 0 = tidak) |
| Proporsi gagal bayar | 21,82% |
| Keterbatasan | Tidak ada ID peminjam; periode dan cakupan geografis tidak disebutkan secara jelas; data asli atau sintetis belum dapat dipastikan dari metadata. |

Deskripsi setiap kolom, tipe data, dan aturan nilainya ada di [`docs/data_dictionary.md`](docs/data_dictionary.md).

**Data yang dibagikan:** Data mentah tidak diunggah ke repository. Hanya sampel 200 baris yang disertakan di [`data/sample/credit_risk_sample_200.csv`](data/sample/credit_risk_sample_200.csv).

---

## 3. Arsitektur

```mermaid
flowchart LR
  A[Kaggle CSV<br/>credit_risk_dataset.csv] --> B[Ingestion<br/>src/ingestion]
  B --> C[(Raw Parquet<br/>data/raw/parquet)]
  C --> D{Validasi<br/>kontrak data}
  D -- valid --> E[Transformasi<br/>src/transformation]
  D -- invalid --> Q[(Quarantine<br/>data/quarantine)]
  E --> F[(clean.parquet)]
  F --> G[Load Star Schema<br/>DuckDB]
  G --> H[(credit.duckdb<br/>fact_loan + dim_*)]
  H --> I[Data Quality Tests]
  H --> J[Analitik & Model<br/>LogReg / XGBoost]
  J --> K[(analytics_model_scores<br/>reports/model_metrics.json)]
  AF[Airflow DAG] -.orkestrasi.-> B
```

**Alur data:**

1. **Ingestion** membaca CSV, menyimpan salinan mentah ke Parquet, dan mencatat hash SHA-256 di `manifest.json`. File yang sudah pernah masuk dilewati.
2. **Validasi** memeriksa skema, domain nilai, dan rentang. Baris yang tidak valid masuk ke quarantine beserta alasannya. Jika proporsi quarantine melebihi 5%, task gagal.
3. **Transformasi** menghapus duplikat, menstandarkan string, mengimputasi nilai kosong dengan median per grade, dan menandai outlier.
4. **Load** membangun star schema di DuckDB, terdiri dari tabel fakta `fact_loan` dan tabel dimensi.
5. **Data quality test** memeriksa kunci unik, relasi, nilai target, dan nilai pinjaman di warehouse.
6. **Analitik** melatih model Logistic Regression (baseline) dan XGBoost, lalu menyimpan skor ke DuckDB agar hasilnya dapat ditelusuri ke `loan_id`.

---

## 4. Teknologi

| Kebutuhan | Teknologi |
|---|---|
| Bahasa | Python 3.11 (container dan CI), 3.10 (eksekusi lokal di Windows) |
| Pengolahan data | pandas, PyArrow (Parquet) |
| Penyimpanan analitik | DuckDB |
| Machine learning | scikit-learn, XGBoost |
| Orkestrasi | Apache Airflow 2.10.4 (mode standalone) |
| Containerization | Docker, Docker Compose |
| Pengujian dan kualitas kode | pytest, ruff |
| CI | GitHub Actions |

---

## 5. Struktur Repository

```
├── .github/workflows/ci.yml   # Pipeline CI (lint dan test)
├── dags/
│   └── data_pipeline_dag.py   # DAG Airflow
├── src/
│   ├── ingestion/             # CSV → Parquet, idempoten dengan manifest hash
│   ├── validation/            # Kontrak data, quarantine, threshold
│   ├── transformation/        # Cleaning dan imputasi
│   ├── modeling/              # Pembangun star schema DuckDB
│   └── analytics/             # Pelatihan dan evaluasi model
├── sql/                       # DDL star schema dan query EDA
├── tests/
│   ├── unit/                  # Unit test
│   ├── dags/                  # Test struktur DAG
│   └── data_quality/          # Test kualitas data di warehouse
├── scripts/                   # Profiling, sampling, run lokal, simulasi gagal
├── docs/                      # Arsitektur dan data dictionary
├── data/sample/               # Sampel data yang boleh dibagikan
├── reports/                   # Metrik model
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── requirements.txt
```

---

## 6. Instalasi

**Prasyarat:** Git, Python 3.10 atau 3.11, dan Docker Desktop (untuk menjalankan Airflow).

**1.** Clone repository
```bash
git clone https://github.com/Aulyaaaaa/CREEDIT-RISK-ANALYTIC.git
cd CREEDIT-RISK-ANALYTIC
```

**2.** Buat dan aktifkan virtual environment
```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
```

**3.** Pasang dependensi
```bash
pip install -r requirements.txt
```

**4.** Unduh dataset dari Kaggle, lalu simpan sebagai `data/raw/credit_risk_dataset.csv`. Dataset tidak disertakan di repository.

**5.** Salin file konfigurasi. File ini berisi nilai lokal dan tidak di-commit ke Git.
```bash
cp .env.example .env             # Windows PowerShell: Copy-Item .env.example .env
```

---

## 7. Cara Menjalankan

### A. Manual (tanpa Airflow)

Jalankan seluruh tahap secara berurutan dari folder root proyek:

```bash
python -m scripts.run_local
```

Pada Windows PowerShell, set `PYTHONPATH` terlebih dahulu jika diperlukan:
```powershell
$env:PYTHONPATH="."; python -m scripts.run_local
```

Output yang diharapkan berisi ringkasan setiap tahap: `Ingest`, `Valid / Quarantine`, `Transformasi`, `Warehouse`, dan `Model`.

### B. Airflow di Docker (dijalankan manual)

**1.** Bangun dan jalankan container
```bash
docker compose up -d --build
```

**2.** Buat user admin untuk login ke UI. Ganti `USER` dan `PASSWORD` dengan nilai yang kamu pilih. Jangan menyimpan password di file yang di-commit.
```bash
docker compose exec airflow airflow users create --username USER --firstname Nama --lastname Akhir --role Admin --email email@contoh.com --password PASSWORD
```

**3.** Buka `http://localhost:8080`, login, lalu aktifkan dan jalankan DAG `credit_risk_pipeline`. Dari terminal:
```bash
docker compose exec airflow airflow dags unpause credit_risk_pipeline
docker compose exec airflow airflow dags trigger credit_risk_pipeline
```

### C. Airflow di Docker (terjadwal)

DAG `credit_risk_pipeline` memakai `schedule="@daily"`, sehingga berjalan otomatis setiap hari setelah DAG diaktifkan (unpause). Dengan `catchup=False`, Airflow tidak menjalankan ulang periode yang sudah lewat sejak `start_date`. Status jadwal dapat dilihat di kolom **Next Run** pada halaman DAG.

---

## 8. Pengujian

| Jenis | Yang diuji | Perintah | Hasil |
|---|---|---|---|
| Unit test | Fungsi validasi, transformasi, dan idempotensi ingestion | `python -m pytest tests/unit -v` | 9 lolos |
| Data quality test | Kunci unik, relasi antar tabel, nilai target, nilai pinjaman | `python -m pytest tests/data_quality -v` (butuh warehouse) | 4 lolos |
| DAG test | Struktur DAG, jumlah task, urutan dependensi | `docker compose exec -w /opt/airflow/project airflow python -m pytest tests/dags -v` | 2 lolos |
| Linting | Gaya kode dan kesalahan umum | `ruff check .` | Tanpa error |

Test DAG dijalankan di dalam container karena Airflow hanya terpasang di sana. Di lokal Windows, test ini otomatis dilewati.

---

## 9. Monitoring, Alerting, dan Skenario Gagal

**Deteksi:** Task yang gagal ditandai merah di UI Airflow, dan log setiap task dapat dibuka. Setiap kegagalan akhir (setelah retry) memicu `notify_failure`, yang menulis pesan ke `alerts.log`. Jika variabel `ALERT_WEBHOOK_URL` diisi, pesan juga dikirim ke webhook.

**Retry:** Setiap task dicoba ulang dua kali dengan jeda satu menit, untuk kegagalan sementara seperti file terkunci atau gangguan jaringan.

**Skenario gagal yang disengaja:**

1. Jalankan `python scripts/make_faulty.py`. Script ini membuat `credit_risk_FAULTY.csv` dengan 15% baris (4.887 baris) yang kategori `loan_grade`-nya diganti menjadi `Z`.
2. Ganti `data/raw/credit_risk_dataset.csv` dengan file rusak tersebut, lalu jalankan DAG.
3. Task `validate` mendeteksi 4.893 baris invalid. Proporsinya melebihi batas 5%, sehingga task gagal. Setelah dua kali retry, alert tercatat di `alerts.log`. Task setelahnya berstatus `upstream_failed`.
4. Lihat isi quarantine di `data/quarantine/rejected.parquet`. Kolom `reject_reason` menjelaskan alasan setiap baris.

**Pemulihan:**

1. Kembalikan file asli ke `data/raw/credit_risk_dataset.csv`.
2. Jalankan DAG kembali. Ingestion mengenali hash file asli yang sudah tercatat di manifest dan melewatinya (`status: skipped`). Seluruh task berhasil.

Pemulihan aman karena pipeline bersifat idempoten: menjalankan ulang tidak menggandakan data.

---

## 10. Alur Perubahan Kode (Commit sampai Deployment)

1. **Buat branch** untuk setiap perubahan, misalnya `feature/nama-perubahan`.
2. **Ubah kode dan uji lokal** dengan `pytest` dan `ruff check .`.
3. **Commit dan push** branch ke GitHub.
4. **Buka Pull Request** ke `main`. GitHub Actions menjalankan workflow `CI` secara otomatis.
5. **CI memeriksa** dengan dua langkah: `ruff check .` untuk linting, dan `pytest tests/unit tests/dags` untuk unit test dan DAG test.
6. **Merge** hanya dilakukan jika CI berwarna hijau.
7. **Deployment:** setelah perubahan masuk ke `main`, deployment dilakukan di mesin tujuan dengan `docker compose up -d --build`. Perintah ini membangun ulang image dari kode terbaru dan menjalankan ulang container.

Deployment masih dilakukan secara manual. Penjelasan lebih lanjut ada di bagian Keterbatasan.

---

## 11. Hasil

### Hasil pipeline (run terakhir)

| Tahap | Hasil |
|---|---|
| Ingestion | 32.581 baris |
| Validasi | 32.574 valid, 7 masuk quarantine |
| Transformasi | 165 duplikat dihapus; 887 nilai lama kerja dan 3.094 suku bunga kosong diimputasi (median per grade); 2 outlier umur ditandai |
| Warehouse | `fact_loan` 32.409 baris; 4 status kepemilikan rumah; 6 tujuan pinjaman; 7 grade |

Jumlah baris dapat diperiksa: 32.581 − 7 = 32.574, lalu 32.574 − 165 = 32.409.

### Analisis eksploratif

[Isi 2–3 temuan dari hasil `sql/analysis_queries.sql`, misalnya default rate per grade, per tujuan pinjaman, dan menurut riwayat gagal bayar.]

### Model prediksi (data uji 20%)

| Model | ROC-AUC | F1 | Akurasi |
|---|---|---|---|
| Logistic Regression (baseline) | 0,8714 | 0,6371 | 0,8053 |
| XGBoost | 0,9489 | 0,7982 | 0,9099 |

XGBoost memiliki performa lebih baik pada semua metrik. Akurasi tidak dijadikan metrik utama karena data tidak seimbang: model yang selalu memprediksi "tidak gagal bayar" sudah memperoleh akurasi di atas 78%. Karena itu ROC-AUC dan F1 dipakai sebagai acuan utama.

Hasil lengkap tersimpan di [`reports/model_metrics.json`](reports/model_metrics.json).

---

## 12. Keterbatasan

- Dataset tidak memiliki ID peminjam, sehingga setiap baris diperlakukan sebagai satu pengajuan pinjaman.
- Periode dan cakupan geografis data tidak disebutkan secara jelas.
- Imputasi median dihitung sebelum pembagian train dan test. Idealnya, median dihitung dari data training saja.
- Threshold keputusan tetap 0,5 dan belum dioptimalkan dengan kurva precision-recall.
- Evaluasi memakai satu pembagian data 80/20, belum menggunakan cross-validation.
- Model belum disimpan sebagai file. Hanya metrik dan skor yang disimpan.
- Airflow berjalan dalam mode standalone dengan SQLite, sehingga cocok untuk pengembangan dan demo, tetapi tidak untuk produksi.
- Deployment masih manual. Belum ada job CD otomatis.
- Notifikasi gagal baru berupa file log. Webhook sudah disiapkan, tetapi `ALERT_WEBHOOK_URL` belum diisi.

---

## 13. Rekomendasi

1. Hitung median imputasi dari data training saja, lalu bandingkan hasilnya.
2. Gunakan 5-fold cross-validation dan pilih threshold dari kurva precision-recall.
3. Simpan model yang sudah dilatih dan tambahkan analisis feature importance.
4. Hubungkan `ALERT_WEBHOOK_URL` ke kanal Slack atau email untuk notifikasi.
5. Ganti SQLite dengan PostgreSQL dan tambahkan job CD di GitHub Actions.

---

## 14. Keamanan

- Repository tidak berisi kredensial, token, atau password. File `.env` masuk `.gitignore`.
- Data mentah dan warehouse tidak di-commit, sesuai ketentuan lisensi dan ukuran.
- Password admin Airflow pada panduan instalasi hanya contoh. Setiap pengguna wajib membuat password sendiri untuk lingkungan lokal.

---

## 15. Sumber

- Dataset: [Credit Risk Dataset, laotse, Kaggle](https://www.kaggle.com/datasets/laotse/credit-risk-dataset)
- Dokumentasi Apache Airflow: https://airflow.apache.org/docs/
- Dokumentasi DuckDB: https://duckdb.org/docs/
