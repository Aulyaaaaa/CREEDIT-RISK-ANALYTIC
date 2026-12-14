import src.ingestion.ingest as ing


def test_ingest_idempoten(tmp_path, monkeypatch):
    raw = tmp_path / "raw.csv"
    raw.write_text("a,b\n1,2\n3,4\n", encoding="utf-8")
    monkeypatch.setattr(ing, "RAW_DIR", tmp_path / "parquet")
    monkeypatch.setattr(ing, "MANIFEST", tmp_path / "parquet" / "manifest.json")

    first = ing.ingest_csv(raw)
    second = ing.ingest_csv(raw)
    assert first["status"] == "ingested"
    assert second["status"] == "skipped"
    assert second["path"] == first["path"]