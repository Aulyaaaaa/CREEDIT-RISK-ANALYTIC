# Credit Risk Data Pipeline

[![CI](https://github.com/USERNAME/REPO/actions/workflows/ci.yml/badge.svg)](https://github.com/USERNAME/REPO/actions/workflows/ci.yml)

End-to-end data pipeline for credit risk analysis: idempotent ingestion, data validation with quarantine, DuckDB star schema, Apache Airflow orchestration, and CI with GitHub Actions. The pipeline is built on the public [Credit Risk Dataset](https://www.kaggle.com/datasets/laotse/credit-risk-dataset) (32,581 loan applications).

## Architecture

```
Kaggle CSV → Ingestion (Parquet + hash manifest) → Validation (data contract)
          → Valid data → Transformation (cleaning) → DuckDB star schema
          → Data quality tests → Analytics (Logistic Regression, XGBoost)
          ↳ Invalid rows → Quarantine (with reject reason)
```

Orchestrated by an Airflow DAG (`credit_risk_pipeline`) with six tasks: `ingest_raw → validate → transform → load_star_schema → data_quality_tests → analytics_model`.

See [`docs/architecture.md`](docs/architecture.md) and [`docs/data_dictionary.md`](docs/data_dictionary.md) for details.

## Tech Stack

- **Language:** Python 3.11
- **Data:** pandas, PyArrow (Parquet), DuckDB
- **Modeling:** scikit-learn, XGBoost
- **Orchestration:** Apache Airflow 2.10.4 (standalone mode)
- **Infrastructure:** Docker, Docker Compose
- **Testing and quality:** pytest, ruff
- **CI:** GitHub Actions

## Results

| Stage | Result |
|---|---|
| Ingestion | 32,581 rows |
| Validation | 32,574 valid, 7 quarantined |
| Transformation | 165 duplicates removed, 32,409 rows in clean output |
| Warehouse | `fact_loan` 32,409 rows; 7 grades, 6 loan intents, 4 home ownership types |
| Model (test set) | Logistic Regression ROC-AUC 0.8714 · XGBoost ROC-AUC 0.9489 |

Default rate in the dataset: 21.82%.

## Project Structure

```
├── dags/                  # Airflow DAG
├── src/
│   ├── ingestion/         # CSV → Parquet, idempotent via SHA-256 manifest
│   ├── validation/        # Data contract, quarantine, threshold check
│   ├── transformation/    # Cleaning and imputation
│   ├── modeling/          # DuckDB star schema builder
│   └── analytics/         # Model training and evaluation
├── sql/                   # Star schema DDL and EDA queries
├── tests/
│   ├── unit/              # Unit tests
│   ├── dags/              # DAG structure tests
│   └── data_quality/      # Data quality tests on the warehouse
├── scripts/               # Profiling, sampling, local run, failure simulation
├── docs/                  # Architecture and data dictionary
├── reports/               # Model metrics
├── Dockerfile
├── docker-compose.yml
└── .github/workflows/ci.yml
```

## How to Run

### Option 1: Local (without Airflow)

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Download the dataset from Kaggle and save it as `data/raw/credit_risk_dataset.csv`, then run:

```bash
python -m scripts.run_local
```

### Option 2: Docker and Airflow

```bash
cp .env.example .env
docker compose up -d --build
```

Open `http://localhost:8080`. Create a local admin user first:

```bash
docker compose exec airflow airflow users create --username Aulya --firstname First --lastname Last --role Admin --email you@example.com --password password
```

Enable and trigger the DAG:

```bash
docker compose exec airflow airflow dags unpause credit_risk_pipeline
docker compose exec airflow airflow dags trigger credit_risk_pipeline
```

## Testing

```bash
pytest tests/unit -v                                  # 9 tests
pytest tests/data_quality -v                          # 4 tests (needs warehouse)
docker compose exec -w /opt/airflow/project airflow python -m pytest tests/dags -v   # 2 tests
ruff check .
```

## Failure Scenario

To demonstrate monitoring and recovery, `scripts/make_faulty.py` corrupts 15% of rows. The validation task detects invalid categories, exceeds the 5% quarantine threshold, fails, retries, and writes an alert to `alerts.log`. Restoring the original file and rerunning the DAG completes successfully, because ingestion is idempotent.

## Limitations

- The dataset has no borrower ID, so each row is treated as one loan application.
- Median imputation is computed before the train/test split.
- The decision threshold is fixed at 0.5 and not optimized.
- No cross-validation yet.
- Airflow runs in standalone mode with SQLite, which is suitable for development only.
- Deployment is manual (`docker compose up -d --build`).

## Data Source and License

- Dataset: [laotse/credit-risk-dataset](https://www.kaggle.com/datasets/laotse/credit-risk-dataset) on Kaggle
- Raw data is not committed to this repository. Only the small sample in `data/sample/` is shared.