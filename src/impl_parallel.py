"""Implementation 3: N processes, each runs process_range on its slice of the file."""
import argparse
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import uproot

from src.impl_columnar import process_range
from src.physics import load_config


def main():
    cfg = load_config()
    p = argparse.ArgumentParser()
    p.add_argument("--input", default=cfg["sample"])
    p.add_argument("--output", default="results/hist_parallel.txt")
    p.add_argument("--max-events", type=int)
    p.add_argument("--workers", type=int, default=os.cpu_count())
    a = p.parse_args()

    stop = a.max_events or uproot.open(a.input)["Events"].num_entries
    bounds = np.linspace(0, stop, a.workers + 1).astype(int).tolist()
    with ProcessPoolExecutor(a.workers) as ex:
        counts = sum(ex.map(process_range, [a.input] * a.workers, bounds[:-1], bounds[1:]))
    np.savetxt(a.output, counts, fmt="%d")
    print(f"events {stop} in_range {counts.sum()} workers {a.workers}")


if __name__ == "__main__":
    main()
