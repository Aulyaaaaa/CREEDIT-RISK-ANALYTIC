# Arsitektur Sistem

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

## Alur data
1. Ingestion membaca CSV, menyimpan salinan mentah ke Parquet, dan mencatat hash di manifest.
2. Validasi memisahkan baris valid dan invalid. Baris invalid masuk quarantine beserta alasannya.
3. Transformasi membersihkan data valid dan menghasilkan clean.parquet.
4. Load membangun star schema di DuckDB.
5. Data quality tests memeriksa warehouse.
6. Analitik melatih model dan menyimpan skor ke tabel DuckDB agar bisa ditelusuri.