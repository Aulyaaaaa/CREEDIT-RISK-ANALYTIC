"""Pembersihan dan transformasi data yang sudah tervalidasi."""
from __future__ import annotations

import logging

import pandas as pd

log = logging.getLogger(__name__)
CAT_COLS = ["person_home_ownership", "loan_intent", "loan_grade", "cb_person_default_on_file"]


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    stats: dict = {"input_rows": len(df)}
    out = df.copy()

    # 1. Standardisasi string
    for c in CAT_COLS:
        out[c] = out[c].astype("string").str.strip().str.upper()

    # 2. Hapus duplikat persis (jumlahnya dicatat)
    before = len(out)
    out = out.drop_duplicates().reset_index(drop=True)
    stats["exact_duplicates_removed"] = int(before - len(out))

    # 3. Tandai missing SEBELUM imputasi agar efeknya bisa dikontrol di analisis
    out["emp_length_missing"] = out["person_emp_length"].isna().astype("int8")
    out["int_rate_missing"] = out["loan_int_rate"].isna().astype("int8")
    stats["emp_length_missing"] = int(out["emp_length_missing"].sum())
    stats["int_rate_missing"] = int(out["int_rate_missing"].sum())

    # 4. Imputasi median per grade (suku bunga memang bergantung pada grade)
    for c in ["person_emp_length", "loan_int_rate"]:
        out[c] = out.groupby("loan_grade")[c].transform(lambda s: s.fillna(s.median()))
        out[c] = out[c].fillna(out[c].median())

    # 5. Outlier: ditandai, tidak dihapus (keputusan didokumentasikan)
    out["is_age_outlier"] = (out["person_age"] > 80).astype("int8")
    out["emp_length_inconsistent"] = (
        out["person_emp_length"] > (out["person_age"] - 14)
    ).astype("int8")
    stats["age_outliers_flagged"] = int(out["is_age_outlier"].sum())
    stats["emp_length_inconsistent"] = int(out["emp_length_inconsistent"].sum())

    # 6. Tipe data dan kunci sederhana
    out["person_age"] = out["person_age"].astype("int16")
    out["loan_status"] = out["loan_status"].astype("int8")
    out.insert(0, "loan_id", list(range(1, len(out) + 1)))

    stats["output_rows"] = len(out)
    log.info("Transformasi selesai: %s", stats)
    return out, stats