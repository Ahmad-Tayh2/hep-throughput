"""Why #5 (Dask) is slower than #3: time the same process_range on the full file in 4 setups. Prints markdown."""
import os
import subprocess
import sys
import time

import dask
from dask.distributed import Client, LocalCluster

from benchmarks.run import DATA
from src.impl_columnar import process_range

N_EVENTS = 61_540_413
TRIM = "distributed.nanny.pre-spawn-environ.MALLOC_TRIM_THRESHOLD_"  # Dask default: 65536; None = not set


def timed():
    process_range(DATA, 0, N_EVENTS)  # warm-up
    t = time.perf_counter()
    process_range(DATA, 0, N_EVENTS)
    return time.perf_counter() - t


def in_process(env):
    cmd = [sys.executable, "-c", "from benchmarks.why_dask import timed; print(timed())"]
    return float(subprocess.check_output(cmd, env={**os.environ, **env}, text=True))


def in_image(*docker_args):
    """The same timing inside the slim k8s worker image `hep-dask` (built by `make k8s-up`), under plain Docker."""
    f, n = "/data/" + os.path.basename(DATA), N_EVENTS
    code = (f"import time; from src.impl_columnar import process_range as p; p('{f}', 0, {n}); "
            f"t = time.perf_counter(); p('{f}', 0, {n}); print(time.perf_counter() - t)")
    mount = f"{os.path.dirname(os.path.abspath(DATA))}:/data:ro"
    return float(subprocess.check_output(["docker", "run", "--rm", *docker_args, "-v", mount, "hep-dask", "python", "-c", code], text=True))


def in_dask_worker(trim):
    os.environ.pop("MALLOC_TRIM_THRESHOLD_", None)  # the nanny sets it in this process too; spawned workers inherit it
    with dask.config.set({TRIM: trim}), LocalCluster(n_workers=1, threads_per_worker=1) as cluster, Client(cluster) as c:
        env = next(iter(c.run(lambda: os.environ.get("MALLOC_TRIM_THRESHOLD_")).values()))
        assert env == (None if trim is None else str(trim)), env
        return c.submit(timed).result()


if __name__ == "__main__":
    rows = [("Plain process", in_process({})),
            ("Worker image `hep-dask`, plain Docker", in_image()),
            ("Worker image `hep-dask`, Docker `--cpus=1` (as the pod limit)", in_image("--cpus=1")),
            ("Plain process + `MALLOC_TRIM_THRESHOLD_=65536`", in_process({"MALLOC_TRIM_THRESHOLD_": "65536"})),
            ("Dask worker, default config (sets `MALLOC_TRIM_THRESHOLD_=65536`)", in_dask_worker(65536)),
            ("Dask worker, `MALLOC_TRIM_THRESHOLD_` not set", in_dask_worker(None))]
    print("# Why #5 is slower than #3 (`python -m benchmarks.why_dask`)\n\n"
          "Same `process_range` on the full file, 1 core, after a warm-up.\n\n| Setup | Time (s) |\n|---|---|")
    for name, t in rows:
        print(f"| {name} | {t:.2f} |")
