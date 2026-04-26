# Evaluation Plan - MLOps Template

## 1. Held-out test set
20% stratified holdout on the synthetic churn data.

## 2. Primary scorecard
| Model | ROC-AUC | PR-AUC | Brier | Accuracy |
|-------|---------|--------|-------|----------|
| Stable (logistic) | target 0.78 | target 0.42 | target 0.18 | target 0.74 |
| Canary (gradient boosting) | target 0.85 | target 0.55 | target 0.15 | target 0.79 |

## 3. Canary routing correctness
Send 10,000 demo requests at `canary_pct = 0, 10, 50, 100` and confirm the empirical share matches
the configured % within +/- 1 pt.

## 4. Rollback correctness
After a `rollback`, send 1,000 requests and confirm 100% are routed to stable.

## 5. Robustness
- Same client ref hits the same version repeatedly (deterministic).
- Routing table version monotonically increments.

## 6. Deployment readiness checklist
- [ ] At least 2 MLflow runs logged (stable + canary)
- [ ] `/predict` routes per `canary_pct`
- [ ] `/rollout/canary` updates routing_table version
- [ ] `/rollout/rollback` returns rolled_back_to_version
- [ ] Model card published
