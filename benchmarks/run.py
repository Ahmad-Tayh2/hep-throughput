"""Benchmark the implementations: 1 warm-up run, then 3 measured runs, median. Writes results/benchmark.md."""
import statistics
import subprocess
import sys
import time

import psutil
from dask.distributed import Client

from src.physics import load_config

DATA = load_config()["data"]
CORES = 6  # physical cores of the benchmark machine (Ryzen 5 5600H, 12 threads)
LOOP_EVENTS = 1_000_000
FULL_EVENTS = 61_540_413
PY = [sys.executable, "-m"]
K8S = "--k8s" in sys.argv  # also run #5 on the kind cluster (needs `make k8s-up` and a port-forward to 8786)
SCHED = "tcp://localhost:8786"


def k8s_cmd(n, max_events=None):
    """#5: driver on the laptop, n Dask workers in kind pods reading the node's /data."""
    extra = ["--max-events", str(max_events)] if max_events else []
    return PY + ["src.impl_dask", "--scheduler", SCHED, "--workers", str(n), "--input", "/data/" + DATA.rsplit("/", 1)[1],
                 "--output", "/dev/null", *extra]


def scale(n):
    """Scale the Dask worker group and wait until the scheduler sees exactly n workers (leaving ones linger)."""
    subprocess.run(["kubectl", "scale", "daskworkergroup", "hep-default", f"--replicas={n}"], check=True)
    with Client(SCHED) as c:
        while len(c.nthreads()) != n:
            time.sleep(1)

IMPLS = [  # name, command, events processed
    ("1. Python loop", PY + ["src.impl_loop", "--input", DATA, "--max-events", str(LOOP_EVENTS), "--output", "/dev/null"], LOOP_EVENTS),
    ("2. Columnar (1 process)", PY + ["src.impl_columnar", "--input", DATA, "--output", "/dev/null"], FULL_EVENTS),
    (f"3. Multi-process ({CORES} workers)", PY + ["src.impl_parallel", "--input", DATA, "--workers", str(CORES), "--output", "/dev/null"], FULL_EVENTS),
    (f"4. C++ RDataFrame ({CORES} threads)", ["build/dimuon", DATA, "/dev/null", str(CORES)], FULL_EVENTS),
]


def measure(cmd):
    """(wall seconds, peak memory GB) of one run. Peak = max(time -v max RSS, sampled sum of RSS over all processes)."""
    p = psutil.Popen(["/usr/bin/time", "-v", *cmd], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    peak_sum = 0
    while p.poll() is None:
        try:
            peak_sum = max(peak_sum, sum(c.memory_info().rss for c in p.children(recursive=True)))
        except psutil.NoSuchProcess:
            pass
        time.sleep(0.05)
    err = p.stderr.read()
    if p.returncode != 0:
        raise RuntimeError(err)
    stats = dict(line.strip().rsplit(": ", 1) for line in err.splitlines() if ": " in line)
    wall = sum(float(x) * 60**i for i, x in enumerate(reversed(stats["Elapsed (wall clock) time (h:mm:ss or m:ss)"].split(":"))))
    return wall, max(int(stats["Maximum resident set size (kbytes)"]) * 1024, peak_sum) / 1e9


def median_run(cmd, runs=3):
    measure(cmd)  # warm-up: file into the page cache
    results = [measure(cmd) for _ in range(runs)]
    return statistics.median(r[0] for r in results), statistics.median(r[1] for r in results)


def machine():
    cmd = "lscpu | grep -E 'Model name|^CPU\\(s\\):|Core\\(s\\) per socket'; free -h | sed -n 2p; lsblk -d -n -e 7 -o NAME,ROTA,MODEL"
    return "```\n" + subprocess.check_output(cmd, shell=True, text=True) + "```"


def main():
    rows = []
    impls = IMPLS + ([(f"5. Dask on Kubernetes ({CORES} workers)", k8s_cmd(CORES), FULL_EVENTS)] if K8S else [])
    for name, cmd, events in impls:
        k8s = name.startswith("5.")
        if k8s:
            scale(CORES)
        wall, mem = median_run(cmd)
        mem = None if k8s else mem  # the work runs in the pods: the laptop process's RSS would mislead
        rows.append((name, events, wall, mem))
        print(f"{name}: {wall:.2f} s, {events / wall / 1e6:.2f} M ev/s, {mem} GB", flush=True)
    base = rows[0][1] / rows[0][2]
    lines = ["| Implementation | Events | Wall time (s) | Events/s | Speedup vs loop | Peak memory (GB) |", "|---|---|---|---|---|---|"]
    lines += [f"| {n} | {e:,} | {w:.2f} | {e / w / 1e6:.2f} M | {e / w / base:.0f}× | {'n/a' if m is None else f'{m:.2f}'} |"
              for n, e, w, m in rows]
    with open("results/benchmark.md", "w") as f:
        f.write("# Benchmark\n\nMedian of 3 runs after 1 warm-up run (warm page cache). Wall time is the whole process "
                "(interpreter/ROOT start-up included). Peak memory: max RSS for one process, summed RSS over all processes "
                "for #3 (sampled every 50 ms). #5: driver on the laptop (port-forward), Dask workers in kind pods with "
                "1 CPU / 2 Gi each, all on this one machine. Its memory is not measured.\n\n"
                + "\n".join(lines) + "\n\n## Machine\n\n" + machine() + "\n")


if __name__ == "__main__":
    main()
