"""Synthetic churn-style dataset for the template's example model.

Run as:
    python -m mlops_template.data

Writes:
    data/processed/churn.parquet
"""
from __future__ import annotations

import uuid
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.datasets import make_classification

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
PROCESSED = DATA_DIR / "processed"

SEED = 42
N_ROWS = 10_000


def make_dataset(n: int = N_ROWS, seed: int = SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    # Use sklearn for the underlying signal, then dress it as a churn dataset.
    X, y = make_classification(
        n_samples=n,
        n_features=10,
        n_informative=6,
        n_redundant=2,
        n_repeated=0,
        n_classes=2,
        weights=[0.78, 0.22],
        flip_y=0.03,
        class_sep=1.1,
        random_state=seed,
    )
    df = pd.DataFrame()
    df["customer_ref"] = [f"cust-{uuid.UUID(int=int(rng.integers(0, 2**64))).hex[:10]}" for _ in range(n)]
    df["tenure_months"] = np.clip((X[:, 0] * 12 + 24).round().astype(int), 0, 72)
    df["monthly_spend"] = np.clip(X[:, 1] * 30 + 80, 0, None).round(2)
    df["support_tickets"] = np.clip((X[:, 2] * 2 + 1).round().astype(int), 0, None)
    df["nps"] = np.clip((X[:, 3] * 2 + 6).round().astype(int), 0, 10)
    df["has_addons"] = (X[:, 4] > 0).astype(int)
    plan = rng.choice(["basic", "pro", "enterprise"], size=n, p=[0.6, 0.3, 0.1])
    df["plan_tier"] = plan
    df["auto_renew"] = (X[:, 5] > -0.2).astype(int)
    df["login_30d"] = np.clip((X[:, 6] * 5 + 8).round().astype(int), 0, None)
    df["feature_rollouts_used"] = np.clip((X[:, 7] * 1.5 + 2).round().astype(int), 0, 5)
    df["billing_failures_90d"] = np.clip((X[:, 8] * 0.6 + 0.4).round().astype(int), 0, 3)
    df["segment"] = rng.choice(["smb", "mid", "ent"], size=n, p=[0.55, 0.30, 0.15])
    df["churn"] = y.astype(int)
    return df


def write_dataset() -> Path:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    df = make_dataset()
    out = PROCESSED / "churn.parquet"
    df.to_parquet(out, index=False)
    return out


if __name__ == "__main__":
    out = write_dataset()
    df = pd.read_parquet(out)
    print(f"wrote {len(df):,} rows -> {out}")
    print(f"churn rate = {df['churn'].mean():.3f}")
