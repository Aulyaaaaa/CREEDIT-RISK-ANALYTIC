"""Kontrak data: skema, domain nilai, rentang, dan quarantine baris invalid."""
from __future__ import annotations

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = [
    "person_age", "person_income", "person_home_ownership", "person_emp_length",
    "loan_intent", "loan_grade", "loan_amnt", "loan_int_rate", "loan_status",
    "loan_percent_income", "cb_person_default_on_file", "cb_person_cred_hist_length",
]
NULLABLE_COLUMNS = {"person_emp_length", "loan_int_rate"}
ALLOWED_VALUES = {
    "person_home_ownership": {"RENT", "OWN", "MORTGAGE", "OTHER"},
    "loan_intent": {"EDUCATION", "MEDICAL", "VENTURE", "PERSONAL",
                    "DEBTCONSOLIDATION", "HOMEIMPROVEMENT"},
    "loan_grade": {"A", "B", "C", "D", "E", "F", "G"},
    "cb_person_default_on_file": {"Y", "N"},
    "loan_status": {0, 1},
}
RANGES = {
    "person_age": (16, 120),
    "person_income": (0, 10_000_000),
    "person_emp_length": (0, 80),
    "loan_amnt": (1, 1_000_000),
    "loan_int_rate": (0, 100),
    "loan_percent_income": (0, 1),
    "cb_person_cred_hist_length": (0, 120),
}


class QuarantineThresholdError(RuntimeError):
    """Dilempar jika proporsi data invalid melewati batas."""


def validate(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Kembalikan (valid, quarantine). Quarantine memiliki kolom reject_reason."""
    missing = sorted(set(REQUIRED_COLUMNS) - set(df.columns))
    if missing:
        raise ValueError(f"Skema tidak sesuai, kolom hilang: {missing}")

    reasons: list[list[str]] = [[] for _ in range(len(df))]

    def flag(mask: np.ndarray, label: str) -> None:
        for i in np.flatnonzero(mask):
            reasons[i].append(label)

    for col in REQUIRED_COLUMNS:
        if col not in NULLABLE_COLUMNS:
            flag(df[col].isna().to_numpy(), f"null:{col}")

    for col, allowed in ALLOWED_VALUES.items():
        s = df[col]
        flag((s.notna() & ~s.isin(allowed)).to_numpy(), f"domain:{col}")

    for col, (lo, hi) in RANGES.items():
        s = pd.to_numeric(df[col], errors="coerce")
        flag((s.notna() & ((s < lo) | (s > hi))).to_numpy(), f"range:{col}")

    bad = np.array([len(r) > 0 for r in reasons], dtype=bool)
    quarantine = df.loc[bad].copy()
    quarantine["reject_reason"] = ["|".join(r) for r, b in zip(reasons, bad) if b]
    valid = df.loc[~bad].copy()
    return valid, quarantine


def enforce_quarantine_threshold(n_total: int, n_bad: int, max_ratio: float) -> float:
    """Gagal keras jika terlalu banyak data invalid (memicu alert di Airflow)."""
    ratio = n_bad / max(n_total, 1)
    if ratio > max_ratio:
        raise QuarantineThresholdError(
            f"{ratio:.1%} baris invalid, melebihi batas {max_ratio:.1%}"
        )
    return ratio