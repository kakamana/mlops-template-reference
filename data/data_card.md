# Data Card - #56 MLOps Template

## Composition
A synthetic churn-style binary classification dataset emitted by `src/mlops_template/data.py`.
12 features, ~10,000 rows. Generated with sklearn `make_classification` plus light schema-shaping
to mimic a SaaS churn problem (tenure, monthly_spend, support_tickets, ...).

## Fields
| Column | Type | Notes |
|--------|------|-------|
| customer_ref | str | unique - used for canary hashing |
| tenure_months | int | 0..72 |
| monthly_spend | float | gamma-distributed |
| support_tickets | int | poisson |
| nps | int | 0..10 |
| has_addons | int | 0/1 |
| plan_tier | str enum | basic / pro / enterprise |
| auto_renew | int | 0/1 |
| login_30d | int | poisson |
| feature_rollouts_used | int | 0..5 |
| billing_failures_90d | int | 0..3 |
| segment | str enum | smb / mid / ent |
| churn | int | binary target |

Total: **10,000 rows**.

## Splits
70 / 15 / 15 train / val / test, stratified on `churn`.

## PII
None. All fields synthetic; `customer_ref` is a synthetic UUID.

## Reproducing
```bash
python -m mlops_template.data
```
