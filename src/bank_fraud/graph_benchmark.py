"""Run each measurement in a fresh Python process via the module CLI."""

import json
import resource
import sys
from pathlib import Path
from statistics import median
from time import perf_counter as clock

from bank_fraud.graph import Graphs
from bank_fraud.replay import replay
from bank_fraud.traversal import bfs, components, dfs, temporal_paths


class Measured(Graphs):
    def __init__(self):
        super().__init__()
        self.insert = self.expire = 0.0
        self.peaks = {w: [0, 0] for w in self.windows}

    def advance(self, t):
        start = clock()
        super().advance(t)
        self.expire += clock() - start

    def commit(self, rows):
        start = clock()
        super().commit(rows)
        self.insert += clock() - start
        for w, state in self.windows.items():
            peak = self.peaks[w]
            peak[0] = max(peak[0], len(state.graph))
            peak[1] = max(peak[1], len(state.queue))


def queries(g):
    # Fixed workload for each repeat. Choose a well-connected source.
    root = max(g, key=lambda a: len(g.succ[a]))
    result = {"root": root}
    for name, fn in (
        ("bfs", bfs),
        ("dfs", dfs),
        ("scc", lambda g, _: list(components(g))),
    ):
        start = clock()
        value = fn(g, root)
        result[name + "_ms"] = (clock() - start) * 1000
        result[name + "_count"] = len(value)
    times = []
    stops = hits = scans = 0
    for node in list(g)[:100]:
        target = next(iter(g.succ[node]), root)
        start = clock()
        answer = temporal_paths(
            g, node, target, hops=4, duration=86400, limit=5, budget=2000
        )
        times.append((clock() - start) * 1e6)
        stops += answer.truncated
        hits += bool(answer.paths)
        scans += answer.examined
    return dict(
        result,
        path_us=median(times),
        p95_us=sorted(times)[94],
        stops=stops,
        hits=hits,
        scans=scans,
    )


def measure(directory, mode):
    graphs = {"base": lambda: None, "combined": Graphs, "detail": Measured}[mode]()
    start = clock()
    n = sum(1 for _ in replay(directory, graphs=graphs))
    elapsed = clock() - start
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    result = dict(
        run=directory.name,
        mode=mode,
        n=n,
        s=elapsed,
        tps=n / elapsed,
        mib=peak / (1048576 if sys.platform == "darwin" else 1024),
    )
    if mode == "detail":
        result.update(
            insert=graphs.insert,
            expire=graphs.expire,
            build=graphs.insert + graphs.expire,
            updates=n / (graphs.insert + graphs.expire),
            peaks=graphs.peaks,
            final={w: [len(v.graph), len(v.queue)] for w, v in graphs.windows.items()},
            **queries(graphs[604800]),
        )
    return result


if __name__ == "__main__":
    print(json.dumps(measure(Path(sys.argv[1]), sys.argv[2])))
