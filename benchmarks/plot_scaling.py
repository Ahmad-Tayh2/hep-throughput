"""Speedup vs cores for #3 and #4. Also times each config on the 10k sample = fixed start-up cost.
Writes results/scaling.md and plots/scaling.png."""
import matplotlib.pyplot as plt

from benchmarks.run import DATA, PY, median_run
from src.physics import load_config

CORES = [1, 2, 4, 8]
SAMPLE = load_config()["sample"]


def cmds(path, n):
    return {"3. Multi-process": PY + ["src.impl_parallel", "--input", path, "--workers", str(n), "--output", "/dev/null"],
            "4. C++ RDataFrame": ["build/dimuon", path, "/dev/null", str(n)]}


wall = {name: [median_run(cmds(DATA, n)[name])[0] for n in CORES] for name in cmds(DATA, 1)}
fixed = {name: [median_run(cmds(SAMPLE, n)[name])[0] for n in CORES] for name in cmds(DATA, 1)}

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
