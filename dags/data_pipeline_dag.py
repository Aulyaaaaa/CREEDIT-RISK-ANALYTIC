"""DAG pipeline credit risk: ingest -> validate -> transform -> load -> dq -> analytics."""
from __future__ import annotations

import functools
import logging
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

from airflow import DAG
from airflow.operators.python import PythonOperator

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

log = logging.getLogger(__name__)


def in_project(fn):
    """Jalankan task dari folder project agar path relatif selalu benar."""
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        previous = os.getcwd()
        os.chdir(PROJECT_ROOT)
        try:
            return fn(*args, **kwargs)
        finally:
            os.chdir(previous)
    return wrapper


def notify_failure(context):
    """Alert: tulis ke alerts.log dan kirim webhook jika ALERT_WEBHOOK_URL diisi."""
    import requests

    ti = context["task_instance"]
    msg = (f"[ALERT] dag={ti.dag_id} task={ti.task_id} run={context['run_id']} "
           f"try={ti.try_number} error={context.get('exception')}")
    log.error(msg)
    with open(PROJECT_ROOT / "alerts.log", "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().isoformat()} {msg}\n")
    url = os.getenv("ALERT_WEBHOOK_URL")
    if url:
        requests.post(url, json={"text": msg}, timeout=10)


@in_project
def task_ingest(**_):
    from src.ingestion.ingest import ingest_csv
    return ingest_csv()


@in_project
def task_validate(ti, **_):
    import pandas as pd

    from src.validation.contract import enforce_quarantine_threshold, validate

    raw = ti.xcom_pull(task_ids="ingest_raw")
    df = pd.read_parquet(raw["path"].replace("\\", "/"))
    valid, quarantine = validate(df)
    Path("data/processed").mkdir(parents=True, exist_ok=True)
    Path("data/quarantine").mkdir(parents=True, exist_ok=True)
    valid.to_parquet("data/processed/validated.parquet", index=False)
    quarantine.to_parquet("data/quarantine/rejected.parquet", index=False)
    enforce_quarantine_threshold(len(df), len(quarantine),
                                 float(os.getenv("MAX_QUARANTINE_RATIO", "0.05")))
    return {"valid_rows": len(valid), "rejected_rows": len(quarantine)}


@in_project
def task_transform(**_):
    import pandas as pd

    from src.transformation.clean import clean

    out, stats = clean(pd.read_parquet("data/processed/validated.parquet"))
    out.to_parquet("data/processed/clean.parquet", index=False)
    return stats


@in_project
def task_load(**_):
    from src.modeling.warehouse import build_star_schema
    return build_star_schema("data/processed/clean.parquet")


@in_project
def task_dq(**_):
    import subprocess

    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/data_quality", "-v", "-p", "no:cacheprovider"],
        capture_output=True,
        text=True,
        cwd=PROJECT_ROOT,
    )
    log.info("Output pytest:\n%s", result.stdout)
    if result.returncode != 0:
        raise RuntimeError(
            f"Data quality test gagal (exit code {result.returncode}):\n{result.stdout[-2000:]}"
        )


@in_project
def task_analytics(**_):
    from src.analytics.train import main
    return main()


default_args = {
    "owner": "kelompok-final-project",
    "retries": 2,
    "retry_delay": timedelta(minutes=1),
    "on_failure_callback": notify_failure,
}

with DAG(
    dag_id="credit_risk_pipeline",
    description="Pipeline end-to-end data kredit",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
    default_args=default_args,
    tags=["final-project"],
) as dag:
    ingest = PythonOperator(task_id="ingest_raw", python_callable=task_ingest)
    validate = PythonOperator(task_id="validate", python_callable=task_validate)
    transform = PythonOperator(task_id="transform", python_callable=task_transform)
    load = PythonOperator(task_id="load_star_schema", python_callable=task_load)
    dq = PythonOperator(task_id="data_quality_tests", python_callable=task_dq)
    analytics = PythonOperator(task_id="analytics_model", python_callable=task_analytics)

    ingest >> validate >> transform >> load >> dq >> analytics