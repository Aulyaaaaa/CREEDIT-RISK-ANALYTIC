import os

import duckdb
import pytest

DB = os.getenv("DUCKDB_PATH", "data/warehouse/credit.duckdb")


@pytest.fixture(scope="module")
def con():
    if not os.path.exists(DB):
        pytest.skip("Warehouse belum dibangun; jalankan pipeline terlebih dahulu")
    c = duckdb.connect(DB, read_only=True)
    yield c
    c.close()


def test_loan_id_unik(con):
    n = con.execute("SELECT COUNT(*) - COUNT(DISTINCT loan_id) FROM fact_loan").fetchone()[0]
    assert n == 0


def test_tidak_ada_fk_yatim_ke_grade(con):
    n = con.execute("""
        SELECT COUNT(*) FROM fact_loan f
        LEFT JOIN dim_loan_grade g ON f.grade_key = g.grade_key
        WHERE g.grade_key IS NULL
    """).fetchone()[0]
    assert n == 0


def test_target_biner(con):
    vals = {r[0] for r in con.execute("SELECT DISTINCT is_default FROM fact_loan").fetchall()}
    assert vals <= {0, 1}


def test_jumlah_pinjaman_positif(con):
    n = con.execute("SELECT COUNT(*) FROM fact_loan WHERE loan_amnt <= 0").fetchone()[0]
    assert n == 0