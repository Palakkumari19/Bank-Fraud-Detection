# Phase plan

Phases 0–4A are complete. Phase 4B awaits approval. Each phase ends with
Pytest fixtures, README checks, measured evidence where applicable, limitations
and a review with Palak before advancing.

| Phase | Work | Exit evidence |
|---|---|---|
| 0 · Complete | Workspace, Python 3.12, notebooks, dependencies and Git | Environment and smoke checks recorded in PROGRESS.md |
| 1 · Complete | Agree data strategy, event contract, target roles, review budget, split and memory limits | Worked example with expected alerts, tie policy and documented matching defaults |
| 2 · Complete | Seed small histories, three MVP scenarios and paired benign controls. Separate truth exports | Repeatable hashes, valid balances and endpoints, counts by time and role, no truth in events |
| 3 · Complete | Stream validated unique SQLite rows, group ties, expire windows and maintain profiles | Hand-calculated counters, cold starts, chunk parity and future invariance |
| 4A · Complete | Rolling MultiDiGraphs, local measures, iterative traversal and temporal queries | Reconstruction parity, NetworkX checks, eight-account demo and repeated benchmarks |
| 4B · Detection | Add volume baseline, behavior rules, fan counts, rapid flows and bounded NetworkX cycle search | Positive and reversed-time fixtures, exact transfer evidence, memory and truncation logs |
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

## Research protocol

How much does incorporating temporal graph information improve suspicious account
detection compared with behavioural features alone?

Compare fixed rules, behavior only, graph only, combined behavior and graph,
and ML on graph-derived features. Use identical account-days, cutoffs, seeds,
label maturity and review capacity. Hold the learner and tuning budget fixed
for feature ablations. Report paired changes in recall at K and network recovery
alongside precision, delay and runtime across seeds. GNNs are optional research.

Run fresh-process benchmarks at 10,000 then 100,000 then 500,000 transfers.
Only attempt 1,000,000 if projected memory and disk allow. Record elapsed time,
peak RSS, committed transfers/s and later p50/p95/p99 event-to-alert latency.
Stop scaling at swap pressure or projected process RSS over 2 GiB on this 8 GiB
Mac. Stream sorted exports and limit graph lifetime to active windows.
