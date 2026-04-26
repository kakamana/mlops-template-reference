# Business Requirements - MLOps Template Reference

## 1. Problem Statement
Every data team in the company reinvents the same MLOps wiring whenever a new model has to ship. The result: experiments without tracking, models without registration, deployments without canaries, and rollbacks that take hours. We need a **template repo** that wires MLflow tracking, BentoML serving, and Kubernetes canary deploy + rollback together so a new ML project can clone and customise instead of rebuilding.

## 2. Stakeholders
| Role | Interest | Success criterion |
|------|----------|-------------------|
| ML engineer | Faster project ramp-up | Clone-to-prod < 1 day |
| Platform | Standardised deploys | Same canary mechanic everywhere |
| SRE | Fast rollback | Sub-second rollback |
| ML lead | Experiment lineage | All runs in MLflow |
| Risk | Blast-radius control | Canary % capped per env |

## 3. Business Objectives
1. Provide a reference repo with MLflow tracking + BentoML serving + canary deploy.
2. Demonstrate canary routing at any percentage with deterministic per-request hashing.
3. Demonstrate sub-second rollback via a versioned routing table.
4. Keep the example model small and the pattern unmistakable.

## 4. KPIs
| KPI | Target | Baseline |
|-----|--------|----------|
| Clone-to-deploy time | < 1 day | 1-2 wk |
| Canary routing precision | within +/- 1% | manual |
| Rollback latency | < 1 s | 5+ min |
| Experiment reproducibility | 100% (MLflow tracked) | scratch |

## 5. Scope
**In scope:** template repo, two model versions (stable + canary), routing simulator, rollback mechanic.
**Out of scope:** real K8s cluster, blue/green, A/B with statistical analysis, secrets manager wiring.

## 6. Risks
| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Canary routes too aggressively | Medium | High | Cap canary at 50% in template default |
| Rollback to broken older version | Medium | High | Keep history of last 5 versions |
| MLflow run pollution | Low | Low | Tagged experiment per template clone |
