# Graph-Based Banking Fraud Detection and Financial Crime Investigation Platform

Which accounts warrant investigation now, what sequence connects them, and which
transfers support that judgment? The proposed system will rank suspicious activity
for human review using only information available at each decision. A transfer can
trigger an alert. The investigation concerns the accounts and their network.

**Implemented** — Phase 0 environment and smoke tests only. Scope revised before
Phase 1. No data acquired, simulator, detector, model, database or service yet.

**Proposed MVP** — replay small synthetic histories, detect unusual account activity
and time-ordered money movement, then inspect ranked alerts and record a case
decision locally. See the [architecture and schema](docs/ARCHITECTURE.md),
[scenarios and evaluation](docs/EVALUATION.md) and [phase gates](docs/ROADMAP.md).

## How this builds on Palak's previous work

| Earlier deployed card project | Proposed banking project |
|---|---|
| Classify individual European card records | Maintain account histories and directed transfer networks |
| Tune logistic regression, forests and XGBoost with resampling | Compare behavioral rules, graph searches and anomaly scores |
| Explain feature contributions with SHAP | Reconstruct ordered paths with transfer IDs and timestamps |
| Optimize a threshold and serve individual Streamlit predictions | Prioritize a review queue, link alerts to cases and measure detection delay |
| Track model experiments with MLflow | Version replay inputs, detector policies, evidence and analyst actions |

A useful demonstration would show why a payroll hub and a collection account
can have similar degree but different histories and onward flows.

## Local setup

From the repository root on Apple Silicon with Python 3.12, create a virtual environment
only on a fresh checkout with `python3.12 -m venv .venv`. Reuse the existing one otherwise.

```sh
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m ipykernel install --sys-prefix --name bank-fraud --display-name "Bank Fraud (Python 3.12)"
```

requirements.in lists direct dependencies. requirements.txt pins the tested macOS environment.
After intentional dependency changes, review `python -m pip freeze` before updating the pins.

## Verify and explore

```sh
source .venv/bin/activate
python -m pip check
ruff check .
ruff format --check .
python -m pytest -q
python -m notebook --version
```

To explore, run `python -m notebook` separately. Keep it private. Choose Bank Fraud (Python 3.12).
In VS Code use the Python and Jupyter extensions. If a prior selection persists, select
.venv/bin/python for both interpreter and notebook kernel. Check sys.prefix in the notebook.

Keep originals in data/raw, derived tables in data/processed and generated outputs in artifacts.
Use notebooks for exploration. Pytest adds src to its import path. The package is not installed.

See [progress](docs/PROGRESS.md), [roadmap](docs/ROADMAP.md), [dataset research](docs/DATASETS.md),
[design](docs/DECISIONS.md), [learning notes](docs/LEARNING.md) and [interview practice](docs/INTERVIEW.md).
