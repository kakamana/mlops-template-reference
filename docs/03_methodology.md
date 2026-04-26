# Methodology - MLOps Template

Three concerns wired together:
1. **Track** - MLflow run per training; metrics + params + artefact.
2. **Serve** - BentoML in production; FastAPI in the notebook fallback.
3. **Deploy** - canary by hashed-request routing + sub-second rollback via routing-table versioning.

> Production stack: MLflow + BentoML + K8s. Notebook fallback: MLflow with local backend, BentoML local serve,
> FastAPI routing simulator. Both share the same `routing_table.json` shape so the swap is one line.

---

## 1. Model

A scikit-learn `LogisticRegression` (baseline) and `GradientBoostingClassifier` (canary) trained on the
synthetic 12-feature churn dataset. Each saved as a joblib artefact + MLflow run.

The *model* matters less than the *plumbing*. We document this explicitly so the reviewer
focuses on the pipeline, not the AUC.

## 2. MLflow tracking

```python
with mlflow.start_run(run_name=name):
    mlflow.log_params(params)
    mlflow.log_metrics(metrics)
    mlflow.log_artifact(model_path)
```

Each training writes:
- params (`solver`, `C`, `max_iter`, `n_estimators`, etc.)
- metrics (`roc_auc`, `pr_auc`, `accuracy`, `brier`)
- artefact (`models/<version>.joblib`)

## 3. BentoML serving (production stand-in)

```python
import bentoml
bentoml.sklearn.save_model("churn_template", clf)
```

In the notebook, we skip the actual `bentoml.Service` and call the underlying sklearn model directly via FastAPI.

## 4. Canary routing

For each request we hash a stable client identifier (`employee_ref` or auto-generated UUID) and route to
the canary if:

$$ \text{hash}(\text{ref}) \mod 100 < \text{canary\_pct} $$

This gives deterministic routing per client - the same ref always goes to the same model in the same
canary configuration. That's what makes A/B analysis trustworthy.

## 5. Rollback

Rollback writes a new `routing_table.json` with `canary_pct=0`. Because the table is versioned,
the system reverts immediately on the next request. The new routing_table version is appended to
`models/routing_log.parquet` for audit.

## 6. K8s mapping (production stand-in)

| Concept | Notebook fallback | Kubernetes |
|---------|-------------------|------------|
| stable version | `routing_table.stable_version` | `Deployment` `app=stable` |
| canary version | `routing_table.canary_version` | `Deployment` `app=canary` |
| canary % | `routing_table.canary_pct` | Service mesh traffic split (Istio/Linkerd) |
| rollback | `canary_pct -> 0` | `kubectl rollout undo` |

## 7. References
- Sato, Wider, *Continuous Delivery for Machine Learning*, martinfowler.com.
- Google SRE - canary deployments.
- MLflow docs - https://mlflow.org/docs/latest/index.html
- BentoML docs - https://docs.bentoml.org/
