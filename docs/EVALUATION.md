# Proposed scenarios and evaluation

Fraud monitoring asks whether an account may have been misused or a victim deceived.
AML monitoring asks whether flows may conceal the origin or destination of funds.
They can overlap. A ring does not prove laundering and an unusual payment does not
prove unauthorized access. Report the two tasks separately.

| Scenario | Target and evidence | Benign challenge |
|---|---|---|
| MVP fraud, simulated takeover | Compromised sender suddenly pays multiple new beneficiaries above its historic pace | Moving house or first payroll run |
| MVP AML, collection and redistribution | Intermediary receives from many peers then rapidly distributes similar total value | Marketplace settlements or charity disbursement |
| MVP AML, circular movement | Participating accounts return value along three ordered transfers within a short window | Reimbursements among friends |
| Later fraud, coordinated scam proceeds | Multiple victims pay a common collector that forwards funds to a shared destination. Target the collector and downstream operators | Group purchase |
| Later AML, fragmented layering | Repeated small transfers split across intermediaries and reconverge over several days | Supplier installments |

Vary timing, amount retention, background traffic and participant overlap. Generate
benign controls with overlapping amounts and degrees. Include quiet periods, inactive
accounts and first-time customers. Keep hidden roles distinct from innocent peers.
A compromised sender is a victim account requiring review, never an inferred offender.

## Replay protocol

- Reserve warm-up, oldest training, later validation and final untouched test periods.
  Choose dates after coverage checks. Use complete days and exclude or separately
  report scenarios crossing boundaries. Carry past observable history forward.
  Only use labels available by each fitting cutoff. Wait for outcome maturity before
  counting negatives. Report unknowns and censored cases separately.
- Freeze rules, windows, preprocessing, weights, match criteria, alert grouping
  and budget on validation. Fit transforms and any resampling on training only.
  Keep natural prevalence for evaluation. Repeat on held-out seeds and unseen
  scenario variations. Append future events, shuffle ties and remove truth files
  to verify identical historical outputs.
- Compare volume-only, behavior-only, graph-only, combined rules, then anomaly-only
  and full hybrid on identical runs. Try Isolation Forest on past account profiles
  only once baselines exist. Unusual activity can be benign. Scale component scores
  using training distributions. Rank by a weighted mean with nonnegative weights
  summing to one. Log contributions and remove one component at a time to measure
  incremental value. Scores express priority, not probability.

## Proposed scorecard

Use one account-day per task, UTC for local data. Collapse multiple alerts to the
highest score available by day end for daily review. Measure live delay separately.
A positive is a designated target active that day. Use known negatives only.

| Measure | Counting rule |
|---|---|
| Account precision and recall | TP / (TP + FP) and TP / (TP + FN) over account-days. Also report unique accounts over the period, requiring a timely hit for credit. |
| Scenario detection | Fraction of eligible instances with a correct family alert on a target during the scenario. Report by type and macro average. |
| Suspicious network detection | Among planted multi-account networks, require linked evidence covering at least two target accounts and half the planted edges within the episode. Match each evidence group to at most one network by largest edge overlap. Report edge coverage and unrelated edges too. |
| False positives | Counts per day, per 1,000 active account-days and by benign control. Record repeated alerts and analyst workload. |
| Delay | First qualifying alert time minus episode start. Report median and p95 for hits alongside missed count and observation horizon. Separate processing lag from event time. |
| Prioritization | Precision among up to K reviewed daily, recall at K and distinct scenarios found versus chronological review. Start with hypothetical K = 10. Report unused slots, average precision and prevalence. |
| Cost | Compare review count × assumed review cost plus missed episodes × assumed miss cost under multiple explicit assumptions. Avoid double counting network legs. |
| Operations | Sustained committed transfers/second, backlog, p50/p95/p99 request latency by endpoint, errors, peak resident memory per process and disk growth. Record hardware, window, concurrency, warm-up, run duration and repetitions. |

Publish denominators and mark undefined metrics unavailable. Log search truncation,
late events, missing history, alert volume and changes in score distributions over
time. Only simulator throughput has been measured. No detection results exist. Synthetic success cannot establish real-world
effectiveness or compliance.

## Phase 1 defaults

Use the first 10% of complete run days for warm-up, next 50% training, next
20% validation and last 20% test (floor cumulative boundaries). For short runs
without all periods use smoke checks only. Assume labels mature seven days after
episode end or negative day close. Exclude pending outcomes at each cutoff.
Use a separate evaluation seed and reserved variants for a second frozen-policy
challenge. Do not inspect its outcomes during development. The 10,000-row run
is development only. Daily K defaults to 10 configurable alerts across both
tasks, with deterministic account ID tie breaks and separate task reporting.

Phase 3 implements only the maturity calculation in
[available_at](../src/bank_fraud/maturity.py). Pass delay_days to vary the
seven-day default. No label reads or maturity filtering occur in replay.
See [coverage](FEATURES.md) before using sparse short-window ratios.

Phase 5 should compare reliability by configurable [history confidence](FEATURES.md#history-confidence-after-phase-4a).
Keep transaction counts and weighted degrees shared with Phase 3 from being
counted twice or credited as novel graph information in ablations.
