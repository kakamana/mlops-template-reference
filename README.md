# MLOps Template Reference (MLflow + BentoML + K8s)

> **A copy-pasteable template for the boring 80% of MLOps.** MLflow tracking, BentoML serving, Kubernetes canary deploy + rollback - wired around a tiny churn-style classifier so the pattern is the focus, not the model.

![Python](https://img.shields.io/badge/python-3.11-blue) ![MLflow](https://img.shields.io/badge/MLflow-2.x-blue) ![BentoML](https://img.shields.io/badge/BentoML-1.x-orange) ![License](https://img.shields.io/badge/license-MIT-green) ![Made in Dubai](https://img.shields.io/badge/made%20in-Dubai-cf2e2e)

## Why this project
- Most MLOps repos either show one tool in isolation or hide the wiring. This one is a thin reference that connects experiment tracking, model serving, and progressive rollout end-to-end.
- The example model is intentionally small (12-feature churn binary classifier) so a reviewer can focus on the **deploy + canary + rollback** mechanics, not the modeling.
- Production stack uses MLflow + BentoML + K8s. Notebook fallback uses MLflow with a local backend, BentoML with local serving, and a FastAPI canary-routing simulator so the demo runs laptop-only and in Dataiku.

## Table of contents
- [Business Requirements](./docs/01_business_requirements.md)
- [Feasibility Study](./docs/02_feasibility_study.md)
- [Methodology - tracking, serving, canary, rollback](./docs/03_methodology.md)
- [Evaluation Plan](./docs/04_evaluation.md)
- [Data card](./data/data_card.md) - [Data sources](./data/data_sources.md)
- [Notebooks](./notebooks/) - [Source](./src/mlops_template/) - [API](./api/main.py) - [UI](./ui/app/page.tsx)
- [CLAUDE.md](./CLAUDE.md)

## Headline results (target)

| Metric | Baseline | Our pipeline | Target |
|---|---|---|---|
| ROC-AUC (held-out) | 0.78 | **0.85** | +7 pts |
| Canary correctness (% routed) | manual | **exact** | within +/- 1% |
| Rollback time (request) | 5+ min | **< 1 s** | sub-second |
| Experiment reproducibility | scratch | **mlflow-tracked** | full |

## Quickstart

```bash
pip install -e ".[dev]"
python -m mlops_template.data       # generate 10k+ row churn-style dataset
jupyter lab notebooks/
uvicorn api.main:app --reload
cd ui && npm install && npm run dev
```

## Stack
Python - scikit-learn - MLflow - BentoML (prod) - FastAPI (notebook canary sim) - Next.js - Tailwind

## Author
Asad - MADS @ University of Michigan - Dubai HR
