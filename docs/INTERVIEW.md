# Interview practice

**How did you confirm your notebook used the intended environment?**

I installed a kernelspec under the virtual environment, executed a temporary notebook
and compared its sys.prefix with the launching interpreter's prefix.

**What did the smoke tests catch by design?**

They check Python and project paths, imports, a small numeric result, a confusion matrix
with known counts and PNG rendering. A missing binary dependency could pass pip check
and still fail an import. These checks use fixed values and make no performance claims.

**Why keep two requirements files?**

The short list expresses what we chose. The snapshot records the resolved versions,
including indirect dependencies. A different platform may require different wheels.

## Design questions for the proposed system

- Why can a strongly connected component give a false impression of circular flow?
  Reachability ignores transfer order. Reconstruct a strictly increasing path.
- Why keep parallel edges? Aggregation can erase the timing and transaction IDs
  needed to explain an alert or distinguish retries from repeated payments.
- How would you show graph detection adds value? Compare against behavior alone
  on the same chronological runs at fixed review capacity, including benign hubs.
- What limits NetworkX on this machine? Object overhead and branching paths.
  Bound windows and search depth, measure memory and disclose missed coverage.

## Simulator questions

- Why integer paise? Exact debits and credits make conservation testable without
  rounding tolerances.
- Does a fixed seed prove generalization? It reproduces a run. Held-out shapes,
  seeds and independent IBM data test different sources of bias.
- Why add legitimate rings? A pattern can be innocent. Controls expose the cost
  of reviewing every occurrence.
- Can separate files prevent all leakage? No. Future rows, IDs and generation
  artifacts can still reveal outcomes. Restrict inputs and test temporal invariance.
- Why measure RSS separately from elapsed time? A fast run may still exhaust
  memory at larger sizes. Process RSS includes native SQLite allocations.

## Phase 3 questions

- Why can sorting by transaction ID leak information? A stable order cannot prove
  which tied event was observable first. Freeze state for the second.
- Why use a Counter instead of a set? Expiring one transfer must preserve peers
  that still have other active payments.
- Is replay constant-space? Window queues expire, but distinct lifetime pairs,
  devices and the largest tied batch can still grow.
- Why is a null flow share different from zero? Zero inflow with positive outflow
  has a defined share. No movement has a zero denominator.
- How would you detect leakage? Append future rows, permute ties, deny truth
  access and compare the prefix with a simple independent historical scan.

## Phase 4A

Practice the [graph questions](GRAPH_ENGINE.md#interview-questions) with the
eight-account example. Explain why a visited account can be skipped for ordinary
reachability but must be reconsidered when another route arrives earlier.
