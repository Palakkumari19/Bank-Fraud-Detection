# Project handoff

## 2026-12-29

Phase 0 complete in the open Documents/projects workspace. Desktop path absent.
Reused isolated ARM64 Python 3.12.8 and pip 26.3.1. Git 2.55.0 initialized on main.
M1, eight logical CPUs, 8 GiB RAM, 22 GiB disk available before installation.
Sandbox restrictions on hardware inspection, Git initialization and PyPI access were
resolved with approved commands. All installations stayed in .venv.

Installed requirements.in and captured 111 pins. pip check, Ruff lint and format passed.
Two Pytest smoke tests passed. Notebook 7.7.0 and a temporary bank-fraud notebook
execution verified the environment. Local kernel warned about unencrypted TCP.
Keep local only. VS Code settings written. Interactive interpreter selection unverified.

Phase 1 prepared in DATASETS.md and DECISIONS.md. Await Palak's choice of data
and review objective before generation or download. Next define the event contract,
label delay assumptions, review budget and temporal split policy. No training, dataset,
commit, remote publication or running service.

## 2026-12-29 — scope revision before Phase 1

The previous authorization proposal is superseded. Phase 0 remains intact.
Reviewed project documentation and public source descriptions. Replaced the
classifier roadmap and drafted dataset comparison, architecture, relational schema,
scenario controls and evaluation protocol. These are design proposals only.
Next discuss the three choices in DECISIONS.md with Palak. Phase 1 has not begun.
No data downloaded, simulator implemented, model trained or services provisioned.

Revision checks in .venv (Python 3.12.8) passed. pip check found no broken
requirements with pip cache disabled. Ruff lint and format passed, Pytest passed
both smoke tests, notebook --version returned 7.7.0 and local Markdown links
resolved. Interactive server launch is now listed separately from verification.

## 2026-12-29 — Phases 1 and 2 complete

Palak approved the three scope choices and both phases. See CONTRACTS.md for
Phase 1 and SIMULATOR.md for the Phase 2 run, limitations and hashes.
Executed PYTHONPATH=src .venv/bin/python -m bank_fraud.simulate data/processed/dev42
and .venv/bin/python notebooks/inspect_run.py data/processed/dev42.
10,000 transfers across 1,000 accounts, 0.068777 s, peak process RSS 19.38 MiB.
Second generation matched all three files. git check-ignore confirmed local outputs
are excluded. No dependency changes. pip check passed with cache disabled, Ruff
check and format passed, python -m pytest -q passed 9 tests in 11.55 s and
python -m notebook --version returned 7.7.0.

Stop before Phase 3. No detection, external downloads, training or PostgreSQL.
Next discuss approval for chronological replay and whether the assumed seven-day
label delay should remain the baseline. Keep evaluation seed 2027 untouched.

## 2026-12-29 — Phase 3 complete

Palak approved replay and behavioral profiles. See [features](FEATURES.md)
for all definitions, null rates and timing scope. Existing dev42 events checksum
matches Phase 2. Simulator and dependencies unchanged. Reserved seed 2027 unused.

Commands in the activated .venv with PYTHONPATH=src are recorded below.
Output paths already exist. Choose fresh names to repeat.

```sh
python -m bank_fraud.benchmark data/processed/dev42 artifacts/replay42.jsonl.gz
python -m bank_fraud.simulate data/processed/dev43-100k --accounts 2500 --transactions 100000 --seed 43
python -m bank_fraud.benchmark data/processed/dev43-100k artifacts/replay43.jsonl.gz
python notebooks/replay_walkthrough.py
```

Measured replay at 0.239001 s / 24.09 MiB for 10k and 3.198233 s / 65.20 MiB
for 100k. Verified both gzip exports by parsing every row, checking ordering,
counts and five window entries. Git ignores outputs. README checks passed in
.venv, pip cache disabled, Ruff clean, 17 tests passed in 12.41 s, Notebook
7.7.0. Markdown local links and git diff --check passed. Stop before Phase 4.
Sparse short windows and missing login observations remain important limits.

## 2026-12-30 — Phase 4A complete

NetworkX 3.7 was the only change to the verified .venv freeze. Optional rolling
graphs preserve all 110,000 Phase 3 snapshots by field-by-field comparison with
the two saved gzip exports. [Graph guide](GRAPH_ENGINE.md) records implementation,
commands and ranges from 18 fresh processes. Median combined replay was 0.443 s
for 10k and 3.862 s for 100k. Median peak RSS was 46.94 and 112.81 MiB.
Benchmark JSONL and graph-walkthrough.png are ignored under artifacts.
Ran the demo and README checks. pip check passed with cache disabled, Ruff lint
and format passed, 23 tests passed in 3.55 s, Notebook 7.7.0, local links and
git diff --check passed. No dataset changes or evaluation seed use.
Stop before Phase 4B. Detection rules and investigation evidence await approval.
