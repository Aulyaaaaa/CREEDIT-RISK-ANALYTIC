# Data Dictionary: Credit Risk Dataset

**Sumber:** https://www.kaggle.com/datasets/laotse/credit-risk-dataset
**Penerbit/pengunggah:** laotse (Kaggle)
**Unit observasi:** 1 baris = 1 pengajuan pinjaman (dataset tidak punya ID peminjam)

| Kolom | Tipe | Deskripsi | Aturan |
|---|---|---|---|
| person_age | int | Umur peminjam (tahun) | 16–120; di atas 80 ditandai outlier |
| person_income | int | Pendapatan tahunan (USD) | 0–10.000.000 |
| person_home_ownership | string | Status kepemilikan rumah | RENT, OWN, MORTGAGE, OTHER |
| person_emp_length | float | Lama bekerja (tahun) | 0–80, boleh null |
| loan_intent | string | Tujuan pinjaman | Lihat ALLOWED_VALUES |
| loan_grade | string | Grade kredit | A–G (verifikasi saat profiling) |
| loan_amnt | int | Jumlah pinjaman (USD) | 1–1.000.000 |
| loan_int_rate | float | Suku bunga (%) | 0–100, boleh null |
| loan_status | int | Target: 1 = gagal bayar, 0 = tidak | 0 atau 1 |
| loan_percent_income | float | Pinjaman / pendapatan | 0–1 |
| cb_person_default_on_file | string | Riwayat gagal bayar | Y atau N |
| cb_person_cred_hist_length | int | Lama riwayat kredit (tahun) | 0–120 |