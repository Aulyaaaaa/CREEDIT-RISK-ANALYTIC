# Kamus Data: Credit Risk Dataset

## Informasi Sumber

| Keterangan | Isi |
|---|---|
| Sumber | https://www.kaggle.com/datasets/laotse/credit-risk-dataset |
| Penerbit / pengunggah | laotse (Kaggle) |
| Lisensi | [isi sesuai bagian License di halaman Kaggle] |
| Tanggal akses | [isi tanggal kamu mengunduh] |
| Versi / periode data | [isi jika tersedia di halaman Kaggle; jika tidak, tulis "tidak disebutkan"] |
| Unit observasi | 1 baris = 1 pengajuan pinjaman (dataset tidak memiliki ID peminjam) |
| Jumlah data | 32.581 baris, 12 kolom |
| Keterbatasan | Tidak ada ID peminjam; periode dan cakupan geografis tidak disebutkan secara jelas; belum dapat dipastikan apakah data asli atau sintetis. |

## Kamus Kolom Asli

Aturan di kolom terakhir sesuai dengan `src/validation/contract.py`.

| Kolom | Tipe | Deskripsi | Aturan Validasi |
|---|---|---|---|
| person_age | int | Umur peminjam (tahun) | 16–120. Di atas 80 ditandai sebagai outlier (`is_age_outlier`), tidak dihapus. |
| person_income | int | Pendapatan tahunan peminjam (USD) | 0–10.000.000 |
| person_home_ownership | string | Status kepemilikan rumah | RENT, OWN, MORTGAGE, OTHER |
| person_emp_length | float | Lama bekerja (tahun) | 0–80. Boleh kosong; nilai kosong diisi median per grade dan ditandai `emp_length_missing`. |
| loan_intent | string | Tujuan pinjaman | EDUCATION, MEDICAL, VENTURE, PERSONAL, DEBTCONSOLIDATION, HOMEIMPROVEMENT |
| loan_grade | string | Grade kredit | A sampai G |
| loan_amnt | int | Jumlah pinjaman (USD) | 1–1.000.000 |
| loan_int_rate | float | Suku bunga pinjaman (%) | 0–100. Boleh kosong; nilai kosong diisi median per grade dan ditandai `int_rate_missing`. |
| loan_status | int | Target: 1 = gagal bayar, 0 = tidak gagal bayar | 0 atau 1 |
| loan_percent_income | float | Rasio jumlah pinjaman terhadap pendapatan | 0–1 |
| cb_person_default_on_file | string | Riwayat gagal bayar yang tercatat | Y atau N |
| cb_person_cred_hist_length | int | Lama riwayat kredit (tahun) | 0–120 |

## Kolom Turunan (dibuat oleh pipeline)

| Kolom | Tipe | Dibuat oleh | Keterangan |
|---|---|---|---|
| loan_id | int | `clean()` | Nomor urut baris setelah deduplikasi. Kunci penghubung ke semua tabel. |
| emp_length_missing | int (0/1) | `clean()` | 1 jika `person_emp_length` kosong di data asli. |
| int_rate_missing | int (0/1) | `clean()` | 1 jika `loan_int_rate` kosong di data asli. |
| is_age_outlier | int (0/1) | `clean()` | 1 jika `person_age` di atas 80. |
| emp_length_inconsistent | int (0/1) | `clean()` | 1 jika lama bekerja lebih dari umur dikurangi 14. |
| prior_default_flag | boolean | `build_star_schema` | Versi boolean dari `cb_person_default_on_file`. |