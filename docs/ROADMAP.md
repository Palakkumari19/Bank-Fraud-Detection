# Phase plan

Phase 0 is complete. All subsequent phases await agreement. Each phase ends with
Pytest fixtures, README checks, measured evidence where applicable, limitations
and a review with Palak before advancing.

| Phase | Work | Exit evidence |
|---|---|---|
| 0 · Complete | Workspace, Python 3.12, notebooks, dependencies and Git | Environment and smoke checks recorded in PROGRESS.md |
| 1 · Scope | Agree data strategy, event contract, target roles, review budget, split and memory limits | Worked example with expected alerts, tie policy and matching rules signed off before coding |
| 2 · Simulator | Seed small histories, three MVP scenarios and paired benign controls. Separate truth exports | Repeatable hashes, valid balances and endpoints, counts by time and role, no truth in events |
| 3 · Replay | Validate, deduplicate, group ties, expire windows and maintain profiles | Hand-calculated counters, cold starts, chunk parity and future invariance |
| 4 · Detection | Add volume baseline, behavior rules, fan counts, rapid flows and bounded NetworkX cycle search | Positive and reversed-time fixtures, exact transfer evidence, memory and truncation logs |
| 5 · Evaluation | Group and rank alerts, compare components on validation, freeze MVP policy | Reproducible scorecard including misses, benign controls, delay and review load |
| 6 · Persistence | PostgreSQL, SQLAlchemy, Alembic, alert revisions and audited cases | Migration tests, idempotent replay, crash recovery and case history |
| 7 · Local MVP | FastAPI read routes and case actions, minimal React graph and timeline | Trace an alert to transfers and close a case. Benchmark locally and evaluate frozen MVP once on reserved data |
| 8 · Independent benchmark | After approval inspect IBM release, map a bounded window and audit labels | Source manifest, coverage gaps, memory profile and supported metrics only |
| 9 · Hybrid scoring | Train scikit-learn anomaly baseline and compare fusion against frozen rules | Ablations on validation and fresh holdout beyond MVP test. Retain only useful additions |
| 10 · Live intake | AsyncIO ingestion, lateness, backpressure, WebSockets and monitoring | Replay parity under retries and overload, latency, throughput, backlog and memory traces |
| 11 · Reproducibility | Consider Docker for repeatable services and GitHub Actions for synthetic tests after approval | Clean setup, migration and test logs, no records or secrets in artifacts |

## MVP boundary and research

Stop the first demo at Phase 7. One machine, one currency, ordered local replay,
three scenarios, a ranked queue and a minimal case workflow. Run services only
when needed. Scale down windows before adding infrastructure and report lost paths.

Research extensions include SCC filtering versus direct bounded search, community
stability across windows, centrality bias toward merchants, longer paths, multi-bank
visibility and cross-generator generalization. Compare each against a simpler baseline
at fixed review capacity and memory. Redis Streams requires evidence of queueing needs.
Deployment and publication require separate approval.
