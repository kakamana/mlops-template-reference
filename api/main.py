"""FastAPI for the MLOps Template Reference.

Endpoints:
    GET  /health
    POST /predict                 - routed by canary % to stable or canary
    POST /rollout/canary          - update canary_pct (and optionally canary_version)
    POST /rollout/rollback        - set canary_pct to 0
    GET  /routing_table           - current routing table
    GET  /routing_history         - rollout history (last 50)
"""
from __future__ import annotations

from typing import Any, Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="MLOps Template Reference", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class Features(BaseModel):
    customer_ref: str | None = None
    tenure_months: int = Field(ge=0, le=120)
    monthly_spend: float = Field(ge=0)
    support_tickets: int = Field(ge=0)
    nps: int = Field(ge=0, le=10)
    has_addons: int = Field(ge=0, le=1)
    plan_tier: Literal["basic", "pro", "enterprise"]
    auto_renew: int = Field(ge=0, le=1)
    login_30d: int = Field(ge=0)
    feature_rollouts_used: int = Field(ge=0, le=5)
    billing_failures_90d: int = Field(ge=0, le=10)
    segment: Literal["smb", "mid", "ent"]


class PredictResponse(BaseModel):
    customer_ref: str
    served_by_version: str
    churn_probability: float


class CanaryRolloutRequest(BaseModel):
    new_version: str = Field(..., description="Model version name to use as canary (e.g. 'canary')")
    pct: int = Field(..., ge=0, le=100)


class CanaryRolloutResponse(BaseModel):
    stable_version: str
    canary_version: str
    canary_pct: int
    routing_table_version: int


class RollbackResponse(BaseModel):
    rolled_back_to_version: str
    routing_table_version: int


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/routing_table")
def routing_table() -> dict[str, Any]:
    try:
        from mlops_template.serve import get_routing_table

        return get_routing_table()
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/predict", response_model=PredictResponse)
def predict(req: Features) -> PredictResponse:
    try:
        from mlops_template.serve import predict as _predict

        result = _predict(req.model_dump())
        return PredictResponse(**result)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=f"Model not trained: {exc}")
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/rollout/canary", response_model=CanaryRolloutResponse)
def rollout_canary(req: CanaryRolloutRequest) -> CanaryRolloutResponse:
    try:
        from mlops_template.serve import set_canary

        table = set_canary(req.new_version, req.pct)
        return CanaryRolloutResponse(
            stable_version=table["stable_version"],
            canary_version=table["canary_version"],
            canary_pct=table["canary_pct"],
            routing_table_version=table["version"],
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/rollout/rollback", response_model=RollbackResponse)
def rollout_rollback() -> RollbackResponse:
    try:
        from mlops_template.serve import rollback

        return RollbackResponse(**rollback())
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/routing_history")
def routing_history() -> list[dict[str, Any]]:
    try:
        from mlops_template.serve import routing_history as _hist

        return _hist()
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc))
