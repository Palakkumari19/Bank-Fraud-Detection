# Learning notes

## What the setup demonstrates

Activation puts .venv/bin first on PATH. sys.prefix identifies the active environment.
A notebook runs in a separate process selected by a kernelspec. Its interpreter can differ
from the terminal's. Installing with --sys-prefix keeps registration inside .venv.
A dependency check validates version constraints. Executing numerical code and rendering
an in-memory PNG also exercises compiled libraries. Neither proves model quality.

## Preparation for evaluation

A system that never flags anything misses every fraud yet looks accurate when fraud is rare.
TP means caught fraud, FP means a legitimate alert and FN means missed fraud.

- Precision = TP / (TP + FP). How often is a review useful?
- Recall = TP / (TP + FN). How much fraud did we catch?
- F1 = 2TP / (2TP + FP + FN). Report undefined cases explicitly.
- Plot precision versus recall. Report average precision (sum of recall gains weighted
  by precision) and label trapezoidal PR-AUC separately. Compare against prevalence.
  ROC-AUC measures ranking across classes. Show confusion counts at the chosen threshold.
- Expected policy cost can be estimated as FP × cost per false alert + FN × cost per miss.
  Use explicit hypothetical scenarios until costs are known. Compare recall at a fixed
  review capacity. Never tune the threshold on the test period.
- Calibration asks whether groups scored near p have a fraud frequency near p.
  Check reliability curves and Brier score on natural prevalence. A score alone is
  insufficient evidence of probability.

Use oldest events for fitting, later windows for selection, calibration and threshold
choice, then the newest window once for testing. Set dates after checking coverage.
Allow delayed labels to mature. Fit encoders and scalers on training only. Try class
weights first. Resample only inside training folds. Validate on untouched distributions.
For a payment at time t, count events in [t − 24 hours, t). Excluding t prevents
simultaneous payments from seeing each other. Test by appending future rows.

## Applying these ideas to networks

Use account-days for precision and recall, then check whether alerts recover whole
episodes. Catching one hub can yield a scenario hit while missing most of its paths.
A graph's degree counts connections. For fan-in count unique senders, so repeated
edges from one sender add volume without adding peers. Compare snapshots with
ordered paths in [the engine walkthrough](ARCHITECTURE.md). Work through the
[scorecard](EVALUATION.md) before selecting any thresholds.

## Inside the simulator

Config is immutable so a run's parameters stay fixed. generate owns a local seeded
random stream. population assigns activity weights, spending scales and a list of
saved payees per account. Weighted sampling makes businesses more active on
average. Lognormal amounts give many small payments and occasional larger ones.
Only the initial sampling uses floating point. Each posted value is integer paise.

episode creates transfer lists and target sets. A takeover sends to several peers
after a new-device login. A collection hub forwards 75–99% of receipts to multiple
destinations. A cycle follows a ring with varying retention. schedule chooses
random times and gaps. Compact and spread shapes use sizes three and four.
Reserved size five changes the number of participants or legs. Controls resemble
moving expenses, merchant settlements and reimbursements. Saved peers or business
hubs are more likely in controls but can occur in both classes. These probabilities
are modeling assumptions. No detector thresholds are imported.

Ledger.post checks funds, endpoints, time and integer types. A database insert
must succeed before two dictionary updates. For amount x, the changes −x and +x
sum to zero. A duplicate primary key leaves both balances untouched. Example:
₹500 sent from ₹2,000 to ₹300 leaves ₹1,500 and ₹800.

For A accounts, N transfers, L logins and S scenarios, planning uses O(A+N+L)
space for fixed-size scenarios. Weighted sampling uses O(log A) per draw.
Commercial hub selection scans O(A) per applicable scenario. Sorting and indexed
inserts cost O(N log N + L log L + A log A) overall in addition to sampling and
O(SA) worst-case hub selection. Balance lookup averages O(1). Before large runs,
consider caching the business list and merging sorted batches to reduce peak RAM.

## Phase 3 walkthrough

Run `PYTHONPATH=src .venv/bin/python notebooks/replay_walkthrough.py`.
At second 10 two payments see the same single prior payment of 100 paise.
Updating between them would introduce a made-up ordering. At second 16 the
ten-second window contains 500 paise while lifetime spending is 600. The
payment at second 5 has expired. A deque removes old rows from the front
while a counter preserves a repeated peer until its final payment expires.

A simple batch reference can scan prior rows for every transfer, costing
quadratic time. Incremental replay reuses previous work. Efficient batch
algorithms also exist. The critical constraint in either case is excluding
current, simultaneous and future observations. Cold starts leave little
evidence. Always show n and leave undefined statistics missing.

Welford updates a running mean and squared deviations for floating-point data.
Here paise are integers. Python integers preserve the exact difference nQ−S²
even for large nearly identical values. Convert only for division and square
root. This avoids subtracting two rounded floating-point moments. Fixed-width
database integers could overflow if the same formula were moved into SQL.
See [feature definitions and costs](FEATURES.md).

## Phase 4A · From rows to relationships

Run `PYTHONPATH=src .venv/bin/python notebooks/graph_walkthrough.py`.
Trace the two A → B transfers separately. At 09:11 they contribute two
outgoing edges but one peer. BFS reaches D from A even though the C → D
transfer predates both possible arrivals at C. At 09:15 check why B → C
survives while A → B disappears. Then trace Kosaraju's reverse pass using
the [graph guide](GRAPH_ENGINE.md). Remember that cold=false only means
sample variance can be computed. History confidence remains a later experiment.
