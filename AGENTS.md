# Working agreement

Read docs/PROGRESS.md and docs/DECISIONS.md first. Work one agreed phase at a time.
Teach the motivation, implementation and trade-offs in plain language. Run routine tasks
and report commands, evidence, limitations and interview questions. Keep README and docs
current. Separate implemented functionality from proposals.

Use the open workspace and its Python 3.12 .venv exclusively. No global installs.
Keep direct requirements in requirements.in and refresh requirements.txt from a clean,
verified environment after changes. Respect the M1's 8 GiB memory budget.
Keep reusable code in src/bank_fraud, exploration in notebooks and tests in tests.
Run the README checks before claiming completion. Preserve unrelated user settings.

Ask Palak before major architecture choices, large downloads, destructive operations,
paid services or publication. Only public or synthetic data. Keep credentials, data,
notebook outputs containing records and trained artifacts out of Git.
Use strictly past information, chronological evaluation and training-only fitting and
resampling. Report rare-event metrics, costs and limitations. Never invent results.

## Monitoring scope

Prioritize accounts, directed relationships, ordered transfers and analyst cases.
Distinguish fraud hypotheses from AML indicators. Alerts require human review.
Exclude European cards and the Handbook simulator as primary sources.
Use NetworkX on bounded windows first. Keep truth, actor roles and scenario metadata
outside detector inputs. Test benign lookalikes, ties, duplicates and future invariance.
Compare components and their combination on account, network, delay, review and
resource metrics. Explain complexity and failure modes. Read docs/ROADMAP.md for
phase gates. Follow approved choices in DECISIONS.md.
Keep simulator logic independent of detectors. Reserve distinct seeds and unseen
variants for evaluation. Use integer paise for INR and preserve external currency
semantics. Never expose truth databases, seed or final balances to feature code.
