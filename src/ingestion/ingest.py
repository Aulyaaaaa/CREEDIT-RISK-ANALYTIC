"""Ingestion: CSV mentah -> Parquet. Idempotent berkat manifest berbasis hash."""
from __future__ import annotations

import hashlib
import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

log = logging.getLogger(__name__)

RAW_CSV = Path(os.getenv("RAW_CSV_PATH", "data/raw/credit_risk_dataset.csv"))
RAW_DIR = Path(os.getenv("RAW_DIR", "data/raw/parquet"))
MANIFEST = RAW_DIR / "manifest.json"


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest() -> dict:
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    return {"ingested": {}}


def save_manifest(manifest: dict) -> None:
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")


@retry(
    retry=retry_if_exception_type(requests.RequestException),
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=1, min=2, max=30),
    reraise=True,
)
def download_with_retry(url: str, dest: Path) -> Path:
    """Unduh file dengan timeout, retry, dan exponential backoff (opsional)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, stream=True, timeout=(10, 120)) as r:
        r.raise_for_status()
        with dest.open("wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                f.write(chunk)
    return dest


def ingest_csv(csv_path: Path = RAW_CSV) -> dict:
    """Ingest CSV. Jika file sudah pernah masuk (hash sama), langkah ini dilewati."""
    source_url = os.getenv("SOURCE_URL")  # opsional: jika sumber berupa URL
    if source_url:
        download_with_retry(source_url, csv_path)

    if not csv_path.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {csv_path}")

    file_hash = sha256_of(csv_path)
    manifest = load_manifest()
    if file_hash in manifest["ingested"]:
        entry = manifest["ingested"][file_hash]
        log.info("Hash %s sudah pernah di-ingest, dilewati.", file_hash[:12])
        return {"status": "skipped", "hash": file_hash,
                "path": entry["parquet_file"].replace("\\", "/"), "rows": entry["rows"]}

    df = pd.read_csv(csv_path)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    out = RAW_DIR / f"credit_risk_{ts}.parquet"
    df.to_parquet(out, index=False)

    manifest["ingested"][file_hash] = {
        "source_file": str(csv_path),
        "parquet_file": out.as_posix(),
        "rows": len(df),
        "ingested_at": ts,
    }
    save_manifest(manifest)
    log.info("Ingest selesai: %d baris -> %s", len(df), out)
    return {"status": "ingested", "hash": file_hash,"path": out.as_posix(), "rows": len(df)}


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print(ingest_csv())