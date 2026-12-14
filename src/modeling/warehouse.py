from __future__ import annotations

import os
from pathlib import Path

import duckdb

TABLES = ["fact_loan", "dim_borrower", "dim_home_ownership",
          "dim_loan_intent", "dim_loan_grade", "mart_loan_analytics"]


def build_star_schema(processed_path: str, db_path: str | None = None) -> dict:
    db_path = db_path or os.getenv("DUCKDB_PATH", "data/warehouse/credit.duckdb")
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    sql = Path("sql/build_star_schema.sql").read_text(encoding="utf-8")
    sql = sql.replace("{{PROCESSED_PATH}}", processed_path)

    con = duckdb.connect(db_path)
    try:
        con.execute(sql)
        counts = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABLES}
    finally:
        con.close()
    return counts