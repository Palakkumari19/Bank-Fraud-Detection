# Decisions

## Adopted

Keep Phase 0 unchanged. Python 3.12 and pip on ARM64, direct requirements plus a
Mac-specific frozen snapshot without hashes, Ruff and Pytest. No dependency changes.

Palak redirected the project before Phase 1. Account behavior, temporal networks
and investigations are primary. Payment classification is secondary. Retire the
authorization classifier roadmap. Start graph work with NetworkX. Neither European
cards nor the Handbook simulator will be the primary data source.

## Awaiting Palak's decision

1. Start with seeded single-currency synthetic transfers and separate evaluation
   truth. Later replay IBM Small independently if access, disk and license permit.
   This gives precise scenario tests first but delays testing against another generator.
2. Use a local modular Python application with one ordered writer. Start with files,
   add PostgreSQL for durable cases before the API. This keeps infrastructure small
   but limits write concurrency. See [design](ARCHITECTURE.md).
3. Start with completed transfers, account-day ranking and a hypothetical ten
   reviews per day. Evaluate fraud and AML separately. Agree budget, time windows,
   target roles and match rules in [evaluation](EVALUATION.md) before generation.

These are proposals. No architecture approval, download, implementation or deployment
is implied. Record accepted choices and rationale here at each phase boundary.
