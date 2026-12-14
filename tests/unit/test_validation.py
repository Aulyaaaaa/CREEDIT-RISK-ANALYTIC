import pandas as pd
import pytest

from src.validation.contract import QuarantineThresholdError, enforce_quarantine_threshold, validate


def test_baris_valid_lolos(make_row):
    valid, q = validate(pd.DataFrame([make_row()]))
    assert len(valid) == 1 and len(q) == 0


def test_umur_tidak_masuk_akal_ditolak(make_row):
    _, q = validate(pd.DataFrame([make_row(person_age=144)]))
    assert len(q) == 1
    assert "range:person_age" in q.iloc[0]["reject_reason"]


def test_kategori_tidak_dikenal_ditolak(make_row):
    _, q = validate(pd.DataFrame([make_row(loan_grade="Z")]))
    assert "domain:loan_grade" in q.iloc[0]["reject_reason"]


def test_missing_suku_bunga_tetap_lolos(make_row):
    valid, q = validate(pd.DataFrame([make_row(loan_int_rate=None)]))
    assert len(valid) == 1 and len(q) == 0


def test_kolom_wajib_hilang_menghentikan_batch(make_row):
    df = pd.DataFrame([make_row()]).drop(columns=["loan_amnt"])
    with pytest.raises(ValueError):
        validate(df)


def test_threshold_quarantine_dipicu():
    with pytest.raises(QuarantineThresholdError):
        enforce_quarantine_threshold(100, 20, 0.05)