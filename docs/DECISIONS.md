# Decisions

## Adopted

Keep Phase 0 unchanged. Python 3.12 and pip on ARM64, direct requirements plus a
Mac-specific frozen snapshot without hashes, Ruff and Pytest. No dependency changes.

Palak redirected the project before Phase 1. Account behavior, temporal networks
and investigations are primary. Payment classification is secondary. Retire the
authorization classifier roadmap. Start graph work with NetworkX. Neither European
cards nor the Handbook simulator will be the primary data source.

## Approved by Palak for Phases 1 and 2

1. Start with seeded single-currency synthetic transfers and separate evaluation
   truth. Later replay IBM Small independently if access, disk and license permit.
   This gives precise scenario tests first but delays testing against another generator.
2. Use a local modular Python application with one ordered writer. Start with files,
   add PostgreSQL for durable cases before the API. This keeps infrastructure small
   but limits write concurrency. See [design](ARCHITECTURE.md).
3. Start with completed transfers, account-day ranking and a hypothetical ten
   reviews per day. Evaluate fraud and AML separately. See [evaluation](EVALUATION.md) for initial matching and time defaults.

Palak approved custom generation then independent IBM benchmarking, the modular
monolith with NetworkX then PostgreSQL and FastAPI, and account/network evaluation
with configurable daily capacity (default 10). No external acquisition authorized.
Implementation choices for v1 are INR paise, UTC seconds, one customer per account
and SQLite export files using the standard library. PostgreSQL remains Phase 6.
See [contracts](CONTRACTS.md) for defaults and limitations.

## Phase 3 approved

Observable chronological replay and behavioral profiling only. Palak retained
a configurable seven-day maturity delay for evaluation. Keep maturity entirely
outside feature generation. Use strict [t-W,t) windows and integer paise moments.
See [features](FEATURES.md) for scope, assumptions and missingness.

## Phase 4A · 2026-12-30

Palak approved structural graph work only. Added NetworkX 3.7 in .venv and
refreshed the verified pins. Maintain three independent directed multigraphs
for simple window-specific traversal. Historical state stays separate from
the candidate until all tied transfers have been yielded. Query local measures
and global algorithms on demand. See [costs and limits](GRAPH_ENGINE.md).
Phase 4B requires separate approval.
