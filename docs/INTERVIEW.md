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
