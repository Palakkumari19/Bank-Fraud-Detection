"""Separate replay-only timing from a second streaming coverage and export pass."""

import argparse
import gzip
import json
import resource
import sys
from collections import Counter
from pathlib import Path
from time import perf_counter

from bank_fraud.replay import replay


def measure(directory, output):
    start = perf_counter()
    n = sum(1 for _ in replay(directory))
    elapsed = perf_counter() - start
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if not n:
        raise ValueError("No transfers")
    print(
        n,
        "snapshots",
        round(elapsed, 6),
        "seconds",
        round(n / elapsed, 1),
        "tx/s",
        round(rss / (1048576 if sys.platform == "darwin" else 1024), 2),
        "MiB peak",
    )
    missing = Counter()
    cold = empty = 0
    with (
        output.open("xb") as raw,
        gzip.GzipFile(
            filename="", fileobj=raw, mode="wb", mtime=0, compresslevel=1
        ) as out,
    ):
        for row in replay(directory):
            cold += row["cold"]
            empty += row["n"] == 0
            missing.update(k for k, v in row.items() if v is None)
            for w, ends in row["flows"].items():
                for side, f in ends.items():
                    if f["in_share"] is None:
                        missing[f"{w}.{side}.both_shares"] += 1
            out.write(
                (
                    json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n"
                ).encode()
            )
    print(output.stat().st_size, "bytes", cold, "cold", empty, "no prior payments")
    for key, count in sorted(missing.items()):
        print(key, count, f"{count / n:.3%}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("output", type=Path)
    measure(**vars(parser.parse_args()))
