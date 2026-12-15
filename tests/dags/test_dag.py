import pytest

airflow = pytest.importorskip("airflow")
from airflow.models import DagBag  # noqa: E402

DAG_ID = "credit_risk_pipeline"


def _load_bag():
    # bag.dags berisi DAG hasil parsing file, tanpa membaca database metadata
    return DagBag(dag_folder="dags", include_examples=False)


def test_dag_terbaca_tanpa_error():
    bag = _load_bag()
    assert not bag.import_errors, bag.import_errors
    assert DAG_ID in bag.dags
    assert len(bag.dags[DAG_ID].tasks) == 6


def test_urutan_dependensi():
    bag = _load_bag()
    dag = bag.dags[DAG_ID]
    assert "validate" in dag.get_task("ingest_raw").downstream_task_ids
    assert "transform" in dag.get_task("validate").downstream_task_ids