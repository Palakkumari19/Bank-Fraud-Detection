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
