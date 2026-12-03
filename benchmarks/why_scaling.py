"""Why #3 doesn't scale linearly: per-task slowdown when tasks run concurrently, load imbalance, CPU clock."""
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import psutil

from benchmarks.run import DATA
from src.impl_columnar import process_range

N_EVENTS = 61_540_413


def timed(start, stop):
    t = time.perf_counter()
    process_range(DATA, start, stop)
    return time.perf_counter() - t


def concurrent(n):
    """Per-task seconds with n tasks running at once, and the mean CPU MHz meanwhile."""
    b = np.linspace(0, N_EVENTS, n + 1).astype(int).tolist()
    with ProcessPoolExecutor(n) as ex:
        futs = [ex.submit(timed, b[i], b[i + 1]) for i in range(n)]
        mhz = []
        while not all(f.done() for f in futs):
            mhz.append(psutil.cpu_freq().current)
            time.sleep(0.2)
        return [f.result() for f in futs], np.mean(mhz)


if __name__ == "__main__":
    timed(0, N_EVENTS)  # warm-up
    alone, mhz1 = concurrent(1)
    print("# Why #3 stops scaling (`python -m benchmarks.why_scaling`)\n")
    print(f"| Tasks at once | Mean task time (s) | Ideal (1-task time / n) | Slowdown per task | Slowest / mean task | Mean CPU MHz |\n|---|---|---|---|---|---|\n"
          f"| 1 | {alone[0]:.2f} | {alone[0]:.2f} | 1.00 | 1.00 | {mhz1:.0f} |")
    for n in [2, 4, 8]:
        t, mhz = concurrent(n)
        ideal = alone[0] / n
        print(f"| {n} | {np.mean(t):.2f} | {ideal:.2f} | {np.mean(t) / ideal:.2f} | {max(t) / np.mean(t):.2f} | {mhz:.0f} |")
