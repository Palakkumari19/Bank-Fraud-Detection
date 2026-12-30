# Phase 3 · Temporal features

## Pre-implementation review

The 10k sample has only ten outgoing payments per account on average and nine
suspicious episodes. Measure coverage and cold starts, never infer detection
quality here. Retain counts beside estimates. Generous opening balances do not
represent affordability, so omit balances. Login capture is partial. Empty logs
cannot certify safety. Ties have no reliable order. Freeze the prior state for
the entire second. Uniform background timing offers little daily or weekly
realism. Report observed UTC hours without fitting a seasonal baseline.
Cold accounts and short observation periods must remain visible even when
window counts are zero. No simulator redesign or use of labels in replay.

## Snapshot contract

[Replay](../src/bank_fraud/replay.py) reads the simulator's validated v1
events.sqlite in one read-only transaction. Transfer, login and beneficiary
cursors merge by UTC second. Stable IDs order output only. No label, account
balance, simulator metadata or device-registration lookup enters replay.
An existing primary key prevents duplicate transfers in this source. This is
offline replay of complete records with immediate availability. Unvalidated
feeds, late arrivals, deletions and live retry handling are outside its contract.

At second t, expire rows older than t−W, yield all candidates from the same
prior state and then apply the entire group. Each detached snapshot carries
id, ts, sender, recipient and current amount x for context. Never train on IDs.
Only x and endpoint selection are current inputs to historical comparisons.
Use replay(path, windows=(300,3600)) to customize widths in positive seconds.
The defaults are 300, 3600, 86400, 604800 and 2592000. Output window keys are
decimal strings. Null means undefined. Zero counts describe observed records only.

### Sender history

Unless indicated, use all prior transfers with sender A and ts < t. Inputs are
ts, sender, recipient and amount in paise. Let B be the candidate recipient.
For examples take t=100, outgoing A→B at 70 for 100 and A→C at 90 for 300,
and a candidate A→B for 400. All accesses below average O(1) with fixed bins.

| Names | Calculation and structure | Missing policy and example |
|---|---|---|
| n, cold | Profile counter n and n < 2 | Always defined. 2, false. Cold means insufficient sample variance history. |
| history_s, previous_s | t minus first and last outgoing timestamps, two scalar fields | Null at n=0. 30 and 10 seconds. Duration measures observed payment history, not account age. |
| mean | S/n using integer sum S | Null at n=0. 200 paise. |
| sd | Sample deviation √((nQ−S²)/(n(n−1))) with Q=sum of squares | Null below two observations. Identical amounts give 0. Example 141.42 paise. |
| relative | xn/S | Null without positive S. Example 2. |
| z | (xn−S)/(n × sd) | Null for absent or zero sd. Example 1.414. |
| hours | 24-bin UTC count array indexed by floor(ts/3600) mod 24 | All zero without observations. Example bin 0 has 2. Divide by n only when positive for proportions. |
| paid, payments | Peer dictionary keyed by B, count > 0 and lifetime count | False and zero for unseen B. Example true and 1. |
| peer_age_s | t minus earliest observed A→B timestamp in peer dictionary | Null for unseen B. Example 30. |
| saved | Membership of (A,B) in set of beneficiaries with added < t | False if absent or added at t. Example true if added at 60, independently of payments. |

### Both endpoints

For each width W and endpoint E use flows[W][sender] or flows[W][recipient].
Only [t−W,t) contributes. Incoming means recipient=E and outgoing means sender=E.
Use the example above with W=30 and add D→A for 200 at 80. Window queues
drive additions and removals. Each lookup is O(1) on average.

| Names | Inputs and maintained state | Example for A |
|---|---|---|
| in_count, out_count | Count directed transfers by endpoint and ts | 1, 2 |
| in_paise, out_paise | Integer sums I and O of transfer amount by direction | 200, 400 |
| senders, recipients | Sizes of incoming sender and outgoing recipient frequency maps. Remove a key at zero. | 1, 2 |
| in_share, out_share | I/(I+O), O/(I+O) | 1/3, 2/3. Both null when I+O=0. |
| failures | Count login rows with account=E and success=0 by ts | One failure at 70 gives 1. |

Counts and sums start at zero. Read counts beside shares. Zero logged failures
can also indicate absent login coverage. Short histories may cover only part of W.

### Sender access

Use prior logins for account A with ts < t. Suppose the only record is a
successful login at 95 from device 8. All operations average O(1) per record.

| Names | Inputs and state | Example and missing policy |
|---|---|---|
| login_attempts, devices | Cumulative attempt count and size of device ID set across successes and failures | 1 and 1. Both 0 with no records. |
| success_s | t minus latest ts with success=1 | 5. Null without success. |
| new_device | At least one device in latest successful second absent from all attempts before that second. Store flag before updating the device set. | True. Null without success. First observed use may reflect missing logs. |
| first_after_new | Latest successful second was new and no subsequent outgoing transfer before t. Compare last outgoing and last success. | True. Null without success or if latest payment ties that new login. All co-first candidates share the flag. A newer known-device success resets it. |

## Cost and verification

With N events, K widths and largest tied batch B, three-way cursor merging costs
O(N) after SQL ordering. Transfer and login indexes support chronological reads.
SQLite may sort P saved payees in O(P log P). Each queued event enters and leaves
once per width. Work averages O(K) per event, with bursts on expiration after idle
periods. Space is O(B + A + P + R + D + sum of active events per window) for
A accounts, R observed payment pairs and D account-device pairs. Lifetime sets
grow with diversity. A 30-day window can retain the entire past of a short run.
No future transaction list or complete snapshot array is built by replay.

[Tests](../tests/test_replay.py) compare every field against independent full
history scans, including generated data, hand examples, ties, chunk boundaries,
future appends and large close amounts. Read-only opening and a fake corrupt
truth file exercise separation. Evaluation uses [available_at](../src/bank_fraud/maturity.py)
separately. Default delay is seven days from episode end or negative day close.

## Development benchmarks

Fresh processes, default windows, 30 days, one observation per size. Timer covers
cursor opening through consuming snapshots. Peak RSS includes interpreter and
SQLite through that pass. A separate replay pass writes gzip JSON Lines and
counts missing fields. Disk sizes are compressed bytes. No scoring or export
time is included in throughput. Account density changes between runs.

| Seed | Accounts | Snapshots | Seconds | Transfers/s | Peak MiB | Bytes |
|---|---:|---:|---:|---:|---:|---:|
| 42 | 1,000 | 10,000 | 0.239001 | 41,840.9 | 24.09 | 3,356,181 |
| 43 | 2,500 | 100,000 | 3.198233 | 31,267.3 | 65.20 | 42,712,745 |

| Snapshot condition | 10k | 100k |
|---|---:|---:|
| Cold, n < 2 | 19.69% | 5.00% |
| No outgoing history, undefined history_s, previous_s, mean, relative | 9.94% | 2.50% |
| Undefined sd and z | 19.69% | 5.00% |
| Undefined peer_age_s | 63.40% | 41.809% |
| Undefined success_s, new_device, first_after_new | 19.03% | 4.751% |
| Undefined shares, 5 min, sender / recipient | 99.42% / 99.71% | 98.890% / 98.936% |
| Undefined shares, 1 h | 96.29% / 97.23% | 87.698% / 88.882% |
| Undefined shares, 24 h | 48.31% / 51.00% | 7.615% / 9.206% |
| Undefined shares, 7 d | 5.74% / 6.45% | 1.218% / 1.283% |
| Undefined shares, 30 d | 4.80% / 5.20% | 1.217% / 1.283% |

All other fields were defined. These are per-transfer rates, not percentages
of distinct accounts. Greater density gives more historical observations.
This comparison does not measure detection quality or isolate scaling effects.

## History confidence after Phase 4A

Keep cold = n < 2 for compatibility. Two payments permit a sample variance
but provide little evidence of a stable spending distribution. In Phase 5
evaluate configurable confidence categories such as unseen, sparse, developing
and established using prior count, elapsed history and active days. Choose
cutoffs on training/validation data, freeze before testing and report coverage
and performance by category. No new confidence fields have been introduced.
