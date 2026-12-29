# Phase 2 · Simulator guide

[Generator](../src/bank_fraud/simulator.py) · [CLI](../src/bank_fraud/simulate.py)
· [audit](../notebooks/inspect_run.py) · [tests](../tests/test_simulator.py)

## Development measurement

One fresh Python 3.12.8 process on the local M1. The CLI measured wall time around
generate including SQLite writes and manifest, excluding interpreter startup and
later inspection. Peak resident memory is the process high-water mark including
the interpreter, measured with getrusage. No graph or detector ran.

| Observation | Result |
|---|---|
| Elapsed, throughput, peak RSS | 0.068777 s, 145,397.9 transfers/s, 19.38 MiB |
| Customers and accounts | 910 individuals, 90 businesses, 1,000 accounts |
| Activity | 994 senders, 4,995 beneficiaries, 1,140 devices, 3,442 login attempts |
| UTC transfer range | 2025-01-01 00:00:17 to 2025-01-30 23:59:53 |
| Volume | 10,000 transfers totaling ₹5,162,637.21, 21 rows beyond distinct seconds |
| Opening and closing system funds | Both ₹347,882,117.11, minimum observed account balance ₹181,104.52 |
| Episodes | 9 suspicious and 9 controls, three of each per family |
| Planted transfers | 37 suspicious and 37 controls, remaining 9,926 background |
| Episode memberships | 16 target, 27 peer and 43 control assignments. Accounts may recur. |
| Episode starts by ten-day block | 10, 6, 2 |

Three takeover episodes and their controls each link a successful device login.
Each side has 10 takeover legs, 17 collection legs and 10 ring legs. These counts
describe generation only. Nine positives and sparse late coverage cannot estimate
detection quality. Use multiple longer runs and verify split coverage before scoring.

## Reproduce

Run the README commands with defaults of 1,000 accounts, 10,000 transactions,
30 days, three repeats per family and seed 42. Options are --accounts,
--transactions, --days, --repeats and --seed. Require at least 10 accounts and
40 transfers per repeat. Reserve --evaluation --seed 2027 for frozen evaluation.
The test suite exercises the reserved shape on a disposable fixture with seed 99.
The evaluation flag namespaces the RNG seed even if numbers coincide.

Pin Python, SQLite and source revision for comparisons. The two development
directories dev42 and dev42-repeat matched byte for byte. SHA-256 values follow.
File layouts can vary across SQLite versions. Compare logical rows across platforms.

```text
f12f3430e73d7d1b1af8f88fabaa8017d323f2d88d46d90c42efb74ea68384b9  events.sqlite
61ae7d14c045ee01bb160c5e18d246390cd1b25bc59946af409d2def45510017  truth.sqlite
3a055c14949359b979a60cdd6e6ae7c5765f54afeacb6d5d237776a0c559f602  config.json
```

## Boundaries

One customer owns one account. No external cash, fees, reversals or FX. Generous
opening balances simplify funding. Extreme activity with too few accounts can
exhaust a sender. Generation fails rather than inventing credit. Ignore incomplete
directories without config.json and retry in a new path. Two database commits
are separate. File separation prevents accidental feature joins but is not an
access-control mechanism. Keep the evaluation directory outside future detector
inputs and restrict readers to explicitly projected, time-filtered event fields.

Timing is uniform for ordinary transfers. Login history is partial. Synthetic actors
may overlap, benign explanations are illustrative and variants share templates.
The generator cannot establish intent. No calibration to bank traffic is claimed.
