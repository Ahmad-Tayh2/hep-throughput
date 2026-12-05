"""Implementation 5: Dask. The same process_range, one range per Dask worker (LocalCluster or a remote scheduler)."""
import argparse

import numpy as np
import uproot
from dask.distributed import Client, LocalCluster

from src.impl_columnar import process_range
from src.physics import load_config


def num_entries(path):
    return uproot.open(path)["Events"].num_entries


def main():
    cfg = load_config()
    p = argparse.ArgumentParser()
    p.add_argument("--input", default=cfg["sample"])
    p.add_argument("--output", default="results/hist_dask.txt")
    p.add_argument("--max-events", type=int)
    p.add_argument("--scheduler", help="e.g. tcp://localhost:8786. If not given, start a LocalCluster")
    p.add_argument("--workers", type=int, help="LocalCluster size (default 4). With --scheduler: wait for this many workers")
    a = p.parse_args()

    if a.scheduler:
        client = Client(a.scheduler)
        if a.workers:
            client.wait_for_workers(a.workers, timeout=300)  # pods can still be starting
    else:
        client = Client(LocalCluster(n_workers=a.workers or 4, threads_per_worker=1))
    n = len(client.nthreads())
    # read on a worker: with a remote cluster, --input is a path inside the cluster
    stop = a.max_events or client.submit(num_entries, a.input).result()
    b = np.linspace(0, stop, n + 1).astype(int).tolist()
    parts = client.map(process_range, [a.input] * n, b[:-1], b[1:])
    counts = client.submit(sum, parts).result()
    np.savetxt(a.output, counts, fmt="%d")
    print(f"events {stop} in_range {counts.sum()} workers {n}")
    client.close()


if __name__ == "__main__":
    main()
