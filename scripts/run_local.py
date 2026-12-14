"""Jalankan seluruh pipeline secara manual, tanpa Airflow. Jalankan dari root project."""
import os

import pandas as pd

from src.analytics.train import main as train
from src.ingestion.ingest import ingest_csv
from src.modeling.warehouse import build_star_schema
from src.transformation.clean import clean
from src.validation.contract import enforce_quarantine_threshold, validate

os.makedirs("data/processed", exist_ok=True)
os.makedirs("data/quarantine", exist_ok=True)

raw = ingest_csv()
print("Ingest:", raw)

df = pd.read_parquet(raw["path"])
valid, quarantine = validate(df)
valid.to_parquet("data/processed/validated.parquet", index=False)
quarantine.to_parquet("data/quarantine/rejected.parquet", index=False)
print("Valid:", len(valid), "| Quarantine:", len(quarantine))
enforce_quarantine_threshold(len(df), len(quarantine),
                             float(os.getenv("MAX_QUARANTINE_RATIO", "0.05")))

out, stats = clean(valid)
out.to_parquet("data/processed/clean.parquet", index=False)
print("Transformasi:", stats)

print("Warehouse:", build_star_schema("data/processed/clean.parquet"))
print("Model:", train())