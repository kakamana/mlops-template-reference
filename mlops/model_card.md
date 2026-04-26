# Model Card - MLOps Template Reference

## Intended use
This is a **template** repo. The example model is a churn-style binary classifier on a small
synthetic dataset; the focus is the MLOps wiring (tracking, serving, canary, rollback), not
the model itself.

## Components
- **MLflow tracking** - experiment + run per training; metrics + params + artefact.
- **BentoML serving** - in production (the notebook fallback uses FastAPI direct sklearn).
- **Canary routing** - hash(customer_ref) % 100 < canary_pct.
- **Rollback** - one-line API that sets `canary_pct=0` and bumps the routing-table version.

## Limitations
- Routing decisions logged to a local parquet; in production, ship to a central audit store.
- Canary routing uses a stable hash of `customer_ref`; if the ref is missing we fall back to
  a deterministic hash of the request payload.
- The example model is intentionally trivial.

## Ethical considerations
Template includes this model card so downstream forks publish theirs. When forking, replace
the synthetic dataset and update the limitations section.

## Ownership
Asad - Dubai HR portfolio.
