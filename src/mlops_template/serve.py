"""Serving layer with canary routing and rollback.

Routing table (`models/routing_table.json`):
    {"stable_version": "stable", "canary_version": "canary", "canary_pct": 10, "version": 3}

Per-request routing:
    bucket = sha1(customer_ref) % 100
    -> canary if bucket < canary_pct
    -> stable otherwise

Rollback: write a new routing-table version with canary_pct=0.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

from . import models as M

MODELS_DIR = Path(__file__).resolve().parents[2] / "models"
ROUTING_PATH = MODELS_DIR / "routing_table.json"
ROUTING_LOG = MODELS_DIR / "routing_log.parquet"

DEFAULT_TABLE = dict(
    stable_version="stable",
    canary_version="canary",
    canary_pct=0,
    version=0,
)


def _ensure_dirs() -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)


def get_routing_table() -> dict[str, Any]:
    _ensure_dirs()
    if not ROUTING_PATH.exists():
        ROUTING_PATH.write_text(json.dumps(DEFAULT_TABLE, indent=2))
    return json.loads(ROUTING_PATH.read_text())


def _write_routing_table(table: dict[str, Any]) -> dict[str, Any]:
    _ensure_dirs()
    table = {**table, "version": table.get("version", 0) + 1, "ts": datetime.utcnow().isoformat()}
    ROUTING_PATH.write_text(json.dumps(table, indent=2))
    log = pd.DataFrame([{
        "ts": table["ts"],
        "version": table["version"],
        "stable_version": table["stable_version"],
        "canary_version": table["canary_version"],
        "canary_pct": table["canary_pct"],
    }])
    if ROUTING_LOG.exists():
        log = pd.concat([pd.read_parquet(ROUTING_LOG), log], ignore_index=True)
    log.to_parquet(ROUTING_LOG, index=False)
    return table


def set_canary(canary_version: str, pct: int) -> dict[str, Any]:
    if pct < 0 or pct > 100:
        raise ValueError("canary_pct must be in [0, 100]")
    table = get_routing_table()
    table["canary_version"] = canary_version
    table["canary_pct"] = int(pct)
    return _write_routing_table(table)


def rollback() -> dict[str, Any]:
    table = get_routing_table()
    table["canary_pct"] = 0
    new = _write_routing_table(table)
    return dict(rolled_back_to_version=new["stable_version"], routing_table_version=new["version"])


def _bucket(customer_ref: str) -> int:
    h = hashlib.sha1(customer_ref.encode("utf-8")).hexdigest()
    return int(h, 16) % 100


def route(customer_ref: str) -> str:
    table = get_routing_table()
    if _bucket(customer_ref) < int(table["canary_pct"]):
        return table["canary_version"]
    return table["stable_version"]


def predict(features: dict[str, Any]) -> dict[str, Any]:
    customer_ref = str(features.get("customer_ref") or "anon-" + hashlib.sha1(json.dumps(features, sort_keys=True, default=str).encode()).hexdigest()[:10])
    version = route(customer_ref)
    model = M.load(version)
    df = pd.DataFrame([{k: v for k, v in features.items() if k != "customer_ref"}])
    p = float(model.predict_proba(df)[:, 1][0])
    return dict(
        customer_ref=customer_ref,
        served_by_version=version,
        churn_probability=p,
    )


def routing_history() -> list[dict[str, Any]]:
    if not ROUTING_LOG.exists():
        return []
    return pd.read_parquet(ROUTING_LOG).tail(50).to_dict(orient="records")
