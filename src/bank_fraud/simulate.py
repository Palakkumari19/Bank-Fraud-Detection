"""Generate a fresh development export and report process measurements."""

import argparse
import resource
import sys
import time
from pathlib import Path

from bank_fraud.simulator import Config, generate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    for name, default in vars(Config()).items():
        if name == "evaluation":
            parser.add_argument("--evaluation", action="store_true")
        else:
            parser.add_argument("--" + name, type=int, default=default)
    args = vars(parser.parse_args())
    path = args.pop("path")
    cfg = Config(**args)
    start = time.perf_counter()
    generate(path, cfg)
    elapsed = time.perf_counter() - start
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    mib = rss / (1048576 if sys.platform == "darwin" else 1024)
    print(
        f"{elapsed:.6f} s, {cfg.transactions / elapsed:.1f} transfers/s, "
        f"{mib:.2f} MiB peak process RSS"
    )


if __name__ == "__main__":
    main()
