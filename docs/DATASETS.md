# Data options for temporal networks

External sources remain desk research only. See [local results](SIMULATOR.md). Scale estimates guide planning,
and release headers, terms and actual resource use still need verification.

| Source | Identity, time and history | Truth and graph fit | Reproduction, terms and M1 cost |
|---|---|---|---|
| [IBM AML data](https://github.com/IBM-Labs/AML-Data) and [paper, Table 4 and datasheet](https://arxiv.org/pdf/2306.16424) | Pair bank and account at each end. Timestamped payments with currencies and formats support repeated directed edges. Verify unique transaction keys in the actual CSV. | Synthetic laundering labels. High and low illicit variants. Best public AML candidate. Check pattern files and join ambiguity before claiming network truth. | Even Small is millions of transfers. Pin variant, release and checksum. Stream a contiguous period. Data uses [CDLA-Sharing 1.0](https://spdx.org/licenses/CDLA-Sharing-1.0.html), distinct from Apache-2.0 repository code. Review sharing obligations before redistribution. |
| [IBM AMLSim](https://github.com/IBM-Labs/AMLSim) and [example schema](https://github.com/IBM/AMLSim/blob/master/tests/json/schema.json) | Configurable account graph, origin and destination, transaction IDs and simulation steps mapped to dates. Verify emitted time precision. | Planted alert patterns and memberships can test coordinated activity. Verify actual positive flags and coverage against generated transfers. Separate simulator from IBM's released benchmark. | Apache-2.0 code. Check output terms separately. Save commit, dependencies, seeds and parameter files. Java and Python setup plus graph generation add memory and compatibility costs. Defer. |
| [PaySim release](https://www.kaggle.com/ealaxi/paysim1/metadata) and [generator](https://github.com/EdgarLopezPhD/PaySim) | nameOrig to nameDest, hourly steps for about a month. No unique event key in listed fields. Measure repeat senders and recipient reuse. Within-hour paths are ambiguous. | Mobile money account takeover and cash-out fraud. isFraud is transaction truth only. Exclude isFlaggedFraud and all four balance columns due to policy and cancellation effects. Weak AML benchmark. | Millions of rows. Pin file hash and version, scan selected fields in chunks. GPL-3.0 generator. Confirm dataset license independently before use. |
| Implemented local simulator | Stable opaque event and account IDs, exact UTC times, repeated counterparties and configurable history | Explicit roles, network IDs, ordered legs and benign controls. Best for debugging. Rules may simply rediscover generator assumptions. | Record code revision, seed, config and output hashes. Start with hundreds of accounts and thousands of transfers. Original synthetic inputs only. Publication and license undecided. |

## Recommended combination

Use two separate runs with a shared event contract. Start with local scenarios.
Later consider IBM HI-Small for more positives, then LI-Small to stress alert volume.
Do not merge populations or treat different label meanings as interchangeable.
For a later injection study, use a separate copy of a public window, document
actor mapping and balance constraints, and compare with its untouched counterpart.
Keep injected truth separate and report results by source. Check terms first.

Before any acquisition confirm access, compressed and expanded size, available disk
and permission. For each run record schema, time basis, missing values, duplicate
keys, ties, active accounts, repeat rates and truth coverage by period. Preserve
source order for identity only. Where IDs are missing use file digest plus original
row ordinal, never deduplicate on amount and time alone. This cannot identify retries
across different exports. Keep raw identifiers opaque and outside model features.

Avoid random row samples that break paths. Include warm-up history, check ordering
across chunks and externally sort if needed. Track excluded currencies and edges,
boundary effects and peak memory. If only edge truth is reliable, report edge
coverage separately and leave unsupported account or network metrics unavailable.
Neither European cards nor the Handbook generator is a primary candidate.
