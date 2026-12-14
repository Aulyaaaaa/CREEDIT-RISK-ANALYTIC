import pandas as pd

from src.transformation.clean import clean


def test_duplikat_dihapus(make_row):
    out, stats = clean(pd.DataFrame([make_row(), make_row()]))
    assert len(out) == 1
    assert stats["exact_duplicates_removed"] == 1


def test_missing_diimputasi_dan_ditandai(make_row):
    df = pd.DataFrame([make_row(person_emp_length=None), make_row(person_emp_length=4.0)])
    out, _ = clean(df)
    assert out["person_emp_length"].isna().sum() == 0
    assert out["emp_length_missing"].sum() == 1