"""Melatih model baseline (Logistic Regression) dan XGBoost, lalu menyimpan skor ke DuckDB."""
from __future__ import annotations

import json
import os
from pathlib import Path

import duckdb
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

DB_PATH = os.getenv("DUCKDB_PATH", "data/warehouse/credit.duckdb")


def main() -> dict:
    con = duckdb.connect(DB_PATH, read_only=True)
    df = con.execute("SELECT * FROM mart_loan_analytics").df()
    con.close()

    y = df["is_default"].astype(int)
    ids = df["loan_id"]
    X = df.drop(columns=["loan_id", "is_default"])
    X["prior_default"] = X["prior_default"].astype(int)
    X = pd.get_dummies(X, columns=["home_ownership", "loan_intent", "loan_grade"],
                       drop_first=True).astype(float)

    X_tr, X_te, y_tr, y_te, _, id_te = train_test_split(
        X, y, ids, test_size=0.2, stratify=y, random_state=42
    )
    pos_weight = float((y_tr == 0).sum() / (y_tr == 1).sum())

    models = {
        "logreg": make_pipeline(StandardScaler(),
                                LogisticRegression(max_iter=2000, class_weight="balanced")),
        "xgboost": XGBClassifier(n_estimators=300, max_depth=5, learning_rate=0.05,
                                 subsample=0.8, colsample_bytree=0.8,
                                 scale_pos_weight=pos_weight,
                                 eval_metric="logloss", random_state=42),
    }

    metrics: dict = {}
    scores = pd.DataFrame({"loan_id": id_te.to_numpy(), "is_default": y_te.to_numpy()})
    for name, model in models.items():
        model.fit(X_tr, y_tr)
        proba = model.predict_proba(X_te)[:, 1]
        pred = (proba >= 0.5).astype(int)
        metrics[name] = {
            "roc_auc": round(float(roc_auc_score(y_te, proba)), 4),
            "f1": round(float(f1_score(y_te, pred)), 4),
            "accuracy": round(float(accuracy_score(y_te, pred)), 4),
        }
        scores[f"{name}_proba"] = proba

    Path("reports").mkdir(exist_ok=True)
    Path("reports/model_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    con = duckdb.connect(DB_PATH)
    con.register("scores_df", scores)
    con.execute("CREATE OR REPLACE TABLE analytics_model_scores AS SELECT * FROM scores_df")
    con.close()
    return metrics


if __name__ == "__main__":
    print(main())