"""Train + log + persist two model versions (stable + canary).

Both versions are saved to:
    models/<version>.joblib
and tracked via MLflow under the experiment defined in mlops/mlflow_config.yaml.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    brier_score_loss,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from .features import build_feature_pipeline, split_xy

MODEL_DIR = Path(__file__).resolve().parents[2] / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)
MLRUNS_URI = (Path(__file__).resolve().parents[2] / "mlruns").as_uri()


def _eval(model: Pipeline, X: pd.DataFrame, y: pd.Series) -> dict[str, float]:
    p = model.predict_proba(X)[:, 1]
    yhat = (p > 0.5).astype(int)
    return dict(
        roc_auc=float(roc_auc_score(y, p)),
        pr_auc=float(average_precision_score(y, p)),
        accuracy=float(accuracy_score(y, yhat)),
        brier=float(brier_score_loss(y, p)),
    )


def _log_to_mlflow(name: str, params: dict[str, Any], metrics: dict[str, float], artefact_path: Path) -> str | None:
    """Log a run to MLflow if available; return run_id (or None if mlflow not installed)."""
    try:
        import mlflow
    except ImportError:
        return None
    mlflow.set_tracking_uri(MLRUNS_URI)
    mlflow.set_experiment("mlops_template_reference")
    with mlflow.start_run(run_name=name) as run:
        mlflow.log_params(params)
        mlflow.log_metrics(metrics)
        mlflow.log_artifact(str(artefact_path))
        return run.info.run_id


def _train_one(name: str, model_estimator, df: pd.DataFrame) -> dict[str, Any]:
    X, y = split_xy(df)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.20, stratify=y, random_state=42)
    pipe = Pipeline([
        ("pre", build_feature_pipeline()),
        ("clf", model_estimator),
    ])
    pipe.fit(Xtr, ytr)
    metrics = _eval(pipe, Xte, yte)
    out = MODEL_DIR / f"{name}.joblib"
    joblib.dump(pipe, out)
    params = pipe.get_params()
    safe_params = {k: str(v) for k, v in params.items() if not callable(v)}
    run_id = _log_to_mlflow(name, safe_params, metrics, out)
    return dict(name=name, path=str(out), metrics=metrics, run_id=run_id)


def train_stable(df: pd.DataFrame) -> dict[str, Any]:
    return _train_one("stable", LogisticRegression(max_iter=300, C=1.0, solver="liblinear"), df)


def train_canary(df: pd.DataFrame) -> dict[str, Any]:
    return _train_one("canary", GradientBoostingClassifier(n_estimators=200, max_depth=3, random_state=42), df)


def load(name: str) -> Pipeline:
    return joblib.load(MODEL_DIR / f"{name}.joblib")


def list_models() -> list[str]:
    return sorted(p.stem for p in MODEL_DIR.glob("*.joblib"))
