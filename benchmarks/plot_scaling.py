"""Speedup vs cores for #3 and #4 (and #5 with --k8s). Also times each config on 10k events = fixed start-up cost.
Writes results/scaling.md and plots/scaling.png."""
import matplotlib.pyplot as plt

from benchmarks.run import DATA, K8S, PY, k8s_cmd, median_run, scale
from src.physics import load_config

CORES = [1, 2, 4, 8]
SAMPLE = load_config()["sample"]


def cmds(path, n):
    c = {"3. Multi-process": PY + ["src.impl_parallel", "--input", path, "--workers", str(n), "--output", "/dev/null"],
         "4. C++ RDataFrame": ["build/dimuon", path, "/dev/null", str(n)]}
    if K8S:  # the sample isn't mounted in the cluster: first 10k events of the full file instead
        c["5. Dask on Kubernetes"] = k8s_cmd(n, 10_000 if path == SAMPLE else None)
    return c


names = list(cmds(DATA, 1))
wall, fixed = {k: [] for k in names}, {k: [] for k in names}
for n in CORES:
    if K8S:
        scale(n)
    for k in names:
        wall[k].append(median_run(cmds(DATA, n)[k])[0])
        fixed[k].append(median_run(cmds(SAMPLE, n)[k])[0])

lines = ["| Implementation | Cores | Wall (s) | Speedup | Fixed cost (s, 10k-event run) | Speedup of wall − fixed |", "|---|---|---|---|---|---|"]
fig, ax = plt.subplots(figsize=(6, 5))
for name, w in wall.items():
    f = fixed[name]
    ax.plot(CORES, [w[0] / x for x in w], "o-", label=name)
    lines += [f"| {name} | {n} | {w[i]:.2f} | {w[0] / w[i]:.2f} | {f[i]:.2f} | {(w[0] - f[0]) / (w[i] - f[i]):.2f} |" for i, n in enumerate(CORES)]
ax.plot(CORES, CORES, "k--", lw=0.8, label="ideal")
ax.axvline(6, color="gray", ls=":", label="6 physical cores")
ax.set(xlabel="Workers / threads", ylabel="Speedup vs 1", title="Scaling on 61.5M events (warm cache)", xticks=CORES)
ax.legend()
fig.savefig("plots/scaling.png", dpi=150, bbox_inches="tight")
with open("results/scaling.md", "w") as out:
    out.write("# Scaling\n\nMedian of 3 runs after 1 warm-up.\n\n" + "\n".join(lines) + "\n")
print("\n".join(lines))
