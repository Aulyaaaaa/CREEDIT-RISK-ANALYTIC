import pytest

airflow = pytest.importorskip("airflow")
from airflow.models import DagBag  # noqa: E402


def test_dag_terbaca_tanpa_error():
    bag = DagBag(dag_folder="dags", include_examples=False)
    assert not bag.import_errors, bag.import_errors
    dag = bag.get_dag("credit_risk_pipeline")
    assert dag is not None
    assert len(dag.tasks) == 6


def test_urutan_dependensi():
    bag = DagBag(dag_folder="dags", include_examples=False)
    dag = bag.get_dag("credit_risk_pipeline")
    assert "validate" in dag.get_task("ingest_raw").downstream_task_ids
    assert "transform" in dag.get_task("validate").downstream_task_ids