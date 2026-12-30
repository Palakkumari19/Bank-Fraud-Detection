# Proposed system design

Monitor completed transfers for unusual account behavior and coordinated flows.
An investigator should be able to reconstruct why a group surfaced, inspect nearby
activity and record a disposition. No automatic blocking, legal finding or filing.
The simulator, offline audit and [historical feature replay](FEATURES.md) exist. The monitoring pipeline below is planned. See [v1 contracts and ER diagram](CONTRACTS.md).

## Processing boundary

```text
simulator or public adapter → validated transfers → ordered replay / live intake
          ↓                                             ↓
 separate truth store                       prior profiles + window graph
          ↓                                             ↓
 offline evaluator ← frozen alert log ← rules + paths + later anomaly ranking
                                            ↓
                                  PostgreSQL → FastAPI → investigator UI
```

Use one package with separate ingestion, state, detection, cases and evaluation
modules. The detector accepts only opaque keys for joins, event time, endpoints,
amounts, currencies and observed transfer type. Never pass labels, scenario names,
seed, future aggregates, investigator outcomes or derived actor roles. Give the
evaluator exclusive access to truth. Keep ingestion time for replay and delay audits.

1. Validate positive amounts, known endpoints, currency and timestamp semantics.
   Start with one currency. Preserve both sides of FX transfers in later adapters.
   Accept identical retries once. Quarantine conflicting IDs and malformed events.
2. Replay by event time. Score each candidate at t against [t − W, t) plus that
   candidate only. Commit tied events together after scoring. An incoming transfer
   may update the receiver's alert as well as the sender's. Never infer order from IDs.
3. Maintain per-account rolling counts, sums and neighbor frequencies with expiry
   queues. Compare short-window activity to prior longer history, e.g. distinct
   payees in one hour versus previous complete hours. Flag insufficient history.
4. Save reasons, path edges, observed values, thresholds and versions. Group repeated
   signals into account-day alerts. Preserve first detection and subsequent revisions.
   Persist transfers, decisions and checkpoint atomically. Rebuild memory from
   committed history on restart. Test crash recovery against uninterrupted replay.
5. For live operation, buffer until an agreed lateness bound closes each timestamp.
   Quarantine later arrivals for audited replay. Never silently revise past decisions.
   Use AsyncIO for bounded intake and I/O. Keep CPU graph work off the API event loop.
   Add Redis Streams only if measured backlog or independent consumers require it.

## Graph engine

Implemented in Phase 4A — [rolling graphs and algorithms](GRAPH_ENGINE.md).
Replay optionally advances the graphs before yielding candidates and commits
after all tied candidates resume. Local metrics and traversal run on demand.
Suspicion rules, alert evidence and cycle detection below remain Phase 4B proposals.

Use a NetworkX MultiDiGraph with accounts as vertices and transfer IDs as edge
keys. Parallel transfers retain time and value. Keep only active windows in memory.
Retain isolated account history separately. For V active nodes and E active edges
storage is O(V + E) with substantial Python object overhead. Measure peak RSS.
Maintain queues for expiry and counters for distinct neighbors. Each edge enters
and leaves once, giving amortized constant work per counter with hash tables.

| Question | Method and trade-off |
|---|---|
| Who is nearby? | BFS over predecessors or successors finds minimum hop distance. DFS explores branches. Ordinary traversal costs O(V + E) time and O(V) visited space. Limit depth, edges and results for UI requests. |
| Is activity concentrated? | Count distinct inbound and outbound neighbors and sum values per window. Ten payments from one peer count as one neighbor. Compare with prior behavior to avoid treating every hub as suspicious. |
| Did money move on quickly? | For an outbound transfer inspect prior incoming legs within a short horizon. Compare outgoing value with recent receipts in the same currency. A high ratio alone cannot establish provenance. Avoid counting one receipt repeatedly when estimating matched amounts. |
| Did a path close? | For new u → v search prior paths v → … → u with strictly increasing times, then append the candidate. Use bounded DFS, path-local visited accounts and edge IDs. Start with three-edge cycles. Reject self-loops as rings. |
| Where are broader clusters? | Compute strongly connected components on a directed snapshot in O(V + E). Mutual reachability ignores time. Use as investigation context, then verify ordered paths. Later compare weighted community detection on an explicitly symmetrized snapshot and directed degree or PageRank against benign hubs. |

For example A → B at 09:00, B → C at 09:10 and C → A at 09:15 close a
15-minute cycle. Swapping the first two times preserves the static component
but invalidates that ordered route. A global visited set can discard a valid
earlier arrival. With up to b eligible edges per step, enumerating paths of
depth h can cost O(b^h). Index by time, cap exploration and mark truncated results.
A missing path after truncation is inconclusive.

## Relational design

Proposed PostgreSQL tables. First field is the primary key unless marked composite.
References use the corresponding parent ID. Scope external keys by run to isolate replays.

| Relation | Fields and constraints |
|---|---|
| runs | run_id, source, input_digest, schema_version, policy_version, checkpoint |
| banks | bank_id, run_id, external_key, unique per run |
| accounts | account_id, bank_id, external_key, opened_at nullable, unique per bank |
| transfers | transfer_id, run_id, source_event_id, sender_id and receiver_id referencing accounts, occurred_at, received_at, paid_minor, paid_currency, received_minor, received_currency, kind, unique (run_id, source_event_id) |
| alerts | alert_id, run_id, account_id, family, review_day, first_seen, status, unique (run_id, account_id, family, review_day) |
| alert_revisions | revision_id, alert_id, as_of, score, reasons, detector_version |
| evidence | composite (revision_id, path_no, position), transfer_id, role |
| cases | case_id, run_id, owner, status, created_at |
| case_alerts | composite (case_id, alert_id) |
| case_actions | action_id, case_id, actor, action, note, recorded_at |
| evaluation only | scenario_id, run_id, family, start, end, label_available_at with separate membership and leg tables keyed by scenario and account or transfer |

Enforce same-run references with composite foreign keys carrying run_id through
child tables. Use timezone-aware timestamps and positive integer minor units with
currency-specific scales. Index transfers by each endpoint then time, alerts by
status and review day, actions by case and time. Derive relationships from transfers.
Add parties and a dated many-to-many ownership table only with reliable ownership data.

Use SQLAlchemy and Alembic for persistence and migrations. FastAPI routes would
include GET /alerts, GET /accounts/{id}/graph with an as-of bound, POST /cases,
POST /cases/{id}/actions and later POST /transfers. React with TypeScript,
Tailwind and Cytoscape.js would show a ranked queue, directed evidence graph,
timeline and case history. Support open → investigating → dismissed or escalated
with append-only notes. Begin with refresh. Add WebSockets for live updates after
replay parity. Keep local until access control and publication are separately reviewed.
