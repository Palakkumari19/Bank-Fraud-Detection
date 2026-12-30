# Phase 4A · Historical transfer graphs

## Representation and lifecycle

[Graphs](../src/bank_fraud/graph.py) owns three NetworkX MultiDiGraphs by
default. A node is an active account. An edge (sender, recipient, transaction ID)
has integer amount in paise and ts in UTC seconds. Graph loses direction and
parallel transfers. DiGraph preserves direction but collapses repeated edges.
MultiGraph keeps parallel edges but loses direction. MultiDiGraph preserves both
and lets us expire exactly one payment while retaining its parallel siblings.

[Replay](../src/bank_fraud/replay.py) reads the same validated events.sqlite
cursors as Phase 3. The optional graphs parameter introduces no imports for
ordinary replay. Only completed v1 INR transfers enter the graphs. No balance,
login fields, seed, labels, future transfers or scenario definitions are passed.
Clock advancement follows all observable timestamps including login-only batches.

```python
from pathlib import Path
from bank_fraud.graph import Graphs, local
from bank_fraud.replay import replay

history = Graphs((3600, 86400, 604800))
for candidate in replay(Path("data/processed/dev42"), graphs=history):
    prior = history[3600]
    profile = local(prior, candidate["sender"])
    # Inspect candidate separately here. Never mutate prior.
```

At each t, advance removes edges with ts < t−W using a FIFO deque and exact
endpoint/key removal. Nodes with neither predecessors nor successors disappear.
Phase 3 profiles persist. Each yielded row sees [t−W,t). Commit the entire group
only when iteration resumes past its final candidate. A paused or abandoned
generator has not committed that group. Graph references are live. Copy only
small snapshots if needed. After exhaustion the final batch is committed.
Reconstruct using a fresh Graphs and the same ordered input. IDs stabilize
iteration within a second without implying causal order.

The SQLite PK enforces lifetime ID uniqueness. Commit rejects duplicates within
a batch and across active edges even for different endpoints. A standalone caller
must guarantee uniqueness beyond retention. A set of every ID would grow with
the entire stream. An invalid batch fails validation before insertion.

For K windows, each transfer costs expected O(K) amortized maintenance. Each
queue entry expires once. Expiring m edges after a gap costs O(m) for that
window. Space is O(sum of Vw + Ew across windows, plus the largest batch).
Each window owns adjacency, active IDs and queue references. A single longest
graph with filtered views would reduce duplicated adjacency but repeatedly
test timestamps during local queries and traversals. Three independent windows
favor simple reads. Avoid retaining per-candidate graph copies.

## Local measures

Call local(g, a) on demand. Let m(u,v) count active parallel edges, I be
predecessors and O successors. The result is all zeros for an absent account.
Computation scans incident edges in O(1 + in-degree + out-degree) time with
constant auxiliary space. No global searches run on insert.

| Output | Definition |
|---|---|
| in_degree, out_degree | Sum m(u,a) over I and m(a,v) over O |
| incoming_peers, outgoing_peers | Sizes of I and O |
| in_paise, out_paise | Sum incident amounts by direction. These are amount-weighted degrees. |
| reciprocal | Size of I intersection O |
| repeated | Number of incident ordered pairs with multiplicity ≥2. Two repeated directions count twice. |
| neighbors | Size of I union O, counting each peer once |

The first six overlap Phase 3 flow fields on matching windows. Use one copy
in later experiments. Repeated relationships count pairs rather than extra
payments. Two payments A → B for ₹90 and ₹70 give out-degree 2, one outgoing
peer and weighted out-degree 16,000 paise.

## Algorithms and pseudocode

[Traversal implementations](../src/bank_fraud/traversal.py) are iterative.
V denotes nodes, E individual transfers and P distinct directed pairs. Static
queries traverse neighbor keys, giving O(V+P) time, bounded by O(V+E), and
O(V) additional space for each algorithm below. Use existing start nodes for
BFS and DFS. Reachability handles absent nodes as false.

**Breadth-first search** finds minimum hop distance by visiting successive
layers. A queue keeps all distance d nodes ahead of distance d+1. Use to
identify nearby recipients. Hop count ignores money and timing.

```text
enqueue source at distance zero
while queue nonempty
    pop front u
    for each unseen successor v record distance[u]+1 and enqueue v
```

**Depth-first search** follows a branch until exhausted. A stack of neighbor
iterators retains the return point. Use to explore downstream structure.
Discovery order depends on adjacency order and need not be shortest.

```text
mark root and push its iterator
while stack nonempty
    if next unseen child exists mark it and push its iterator
    otherwise pop and record finish
```

**Directed reachability** asks whether any static path leads from s to d.
Reuse DFS discovery with early exit. This can screen impossible connections.
Existing nodes reach themselves in zero hops. A true result says nothing about
timing or the reverse direction.

```text
if source absent return false
for each discovery in DFS(source) return true on target
return false after exhaustion
```

**Kosaraju SCCs** partition nodes by mutual reachability. Decreasing finish
order on the forward graph lets each reverse traversal isolate one component.
Use incoming adjacency as the transpose without copying edges. This identifies
groups with return routes but ignores transfer order and intent.

```text
run DFS from all unseen roots appending nodes on finish
clear seen
for each unseen root in reverse finish order
    yield nodes newly reached via predecessor iterators
```

**Temporal paths** require strictly increasing times with last minus first
at most duration seconds. A stack of edge iterators explores parallel transfers
separately. A path-local set excludes repeated accounts only within that path.
Arriving at B at 09:09 can fail to extend to a 09:05 transfer while a different
arrival at 09:01 succeeds. A global visited set would lose this second chance.

```text
push outgoing edge iterator for source
while stack has work and limits allow
    inspect next edge or backtrack and undo path membership
    skip repeats, non-increasing times and excessive duration
    emit path plus edge at target
    otherwise descend if hop capacity remains
```

Returns transaction IDs, endpoints, times and amounts. Search is for nonempty
simple paths between distinct accounts. No revisits or cycle queries. With
branching b and hop cap H, work can grow as the sum of b^i for i=1..H.
An edge examination budget B bounds work to O(B + LH) including copying up
to L paths. Additional space O(H + LH). Defaults H=4, duration=3,600, L=10,
B=10,000. Results follow traversal order, without a shortest-path guarantee.
Truncation is conservative when the result cap is reached. A capped search
can miss routes. Even valid chronology cannot establish that the same funds
moved between accounts.

## Eight-account exercise

Run the [walkthrough](../notebooks/graph_walkthrough.py) from the root.

```sh
PYTHONPATH=src .venv/bin/python notebooks/graph_walkthrough.py
```

Open artifacts/graph-walkthrough.png. At 09:11 A → B at :01 or :04 can
precede B → C at :05. C → D at :03 is too early. Static BFS still reaches D.
The SCCs are ABC, DEF, G and H. At 09:15 the ten-minute window drops both
A → B transfers and C → D, retains B → C exactly at the boundary and leaves
only DEF as a multi-account SCC.

## Measured performance on the M1

Three fresh Python 3.12 processes per dataset and mode, NetworkX 3.7. Values
are medians with min–max ranges. Base and combined both import NetworkX to
hold startup memory constant. This explains why base RSS differs from the
standalone Phase 3 run. Timer covers streaming replay and snapshot consumption
without serialization, local analytics or traversal. Peak process RSS through
replay includes Python and SQLite. Combined maintains all three windows.

| Transfers / mode | Seconds | Transfers/s | Peak MiB |
|---|---:|---:|---:|
| 10k base | 0.259 (0.252–0.289) | 38,649 (34,559–39,619) | 44.13 (43.78–44.19) |
| 10k combined | 0.443 (0.396–0.450) | 22,559 (22,213–25,254) | 46.94 (44.86–47.17) |
| 100k base | 2.476 (2.355–3.184) | 40,393 (31,409–42,460) | 86.78 (86.64–89.63) |
| 100k combined | 3.862 (3.784–4.868) | 25,894 (20,543–26,427) | 112.81 (109.36–114.38) |

Detail mode separately times all commit and advance calls including validation,
empty batches and clock checks. Build is their sum per run. Update rate divides
source transfers by that sum. This measures incremental construction only.

| Metric | 10k | 100k |
|---|---:|---:|
| Insert seconds | 0.061 (0.054–0.063) | 0.629 (0.579–0.677) |
| Expiry seconds | 0.085 (0.070–0.085) | 0.813 (0.726–0.879) |
| Build seconds | 0.146 (0.124–0.148) | 1.442 (1.305–1.555) |
| Updates/s | 68,593 (67,467–80,432) | 69,351 (64,298–76,651) |

| Window | 10k final nodes / edges | 10k peak | 100k final nodes / edges | 100k peak |
|---|---:|---:|---:|---:|
| 1 h | 22 / 11 | 59 / 30 | 257 / 135 | 337 / 182 |
| 24 h | 493 / 361 | 515 / 383 | 2,256 / 3,312 | 2,313 / 3,505 |
| 7 d | 979 / 2,345 | 982 / 2,419 | 2,500 / 23,370 | 2,500 / 23,637 |

Peaks are independent maxima after commits. Final seven-day queries use the
source with most distinct outgoing peers for BFS and DFS. They reached 777
and 2,496 accounts respectively by dataset. SCC counts were 414 and 17.
For the first 100 nodes in insertion order query the first successor or the
root if absent. This favors direct paths. Caps were four hops, one day, five
results and 2,000 examined edges. Zero and three queries respectively hit a
cap. The table reports medians of per-run timings or query percentiles.

| Algorithm | 10k | 100k |
|---|---:|---:|
| BFS ms | 0.238 (0.237–0.324) | 1.564 (1.518–2.456) |
| DFS ms | 0.381 (0.380–0.444) | 3.745 (3.499–5.625) |
| SCC ms | 1.267 (1.192–1.396) | 4.216 (4.075–4.586) |
| Path median µs | 9.31 (9.25–11.29) | 131.63 (129.63–163.75) |
| Path p95 µs | 30.00 (29.38–51.00) | 361.17 (346.88–467.00) |

These small synthetic workloads differ in density. Measurements do not predict
production capacity or detection throughput. Watch NetworkX dictionary overhead
and the growth of Phase 3 lifetime profiles before increasing scale.

```sh
for run in dev42 dev43-100k; do
  for trial in 1 2 3; do
    for mode in base combined detail; do
      PYTHONPATH=src .venv/bin/python -m bank_fraud.graph_benchmark data/processed/$run $mode
    done
  done
done
```

## Interview questions

- How can three payments imply out-degree three but only one outgoing peer?
- Why must the expiry queue remember endpoints as well as the transaction key?
- When is a global visited set correct for reachability but unsafe for timed paths?
- Why can a large SCC contain no complete chronological return route?
- What do edge budgets limit when a query returns zero results?
