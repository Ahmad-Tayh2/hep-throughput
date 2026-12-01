"""Log-log dimuon spectrum from the full-file histogram, with the known peaks labelled."""
import matplotlib.pyplot as plt
import numpy as np

from src.physics import load_config

PEAKS = {"η": 0.548, "ρ/ω": 0.78, "φ": 1.019, "J/ψ": 3.097, "ψ(2S)": 3.686, "Υ(1S,2S,3S)": 9.46, "Z": 91.19}  # PDG, GeV

b = load_config()["bins"]
counts = np.loadtxt("results/hist_columnar.txt")
edges = np.linspace(b["lo"], b["hi"], b["n"] + 1)

fig, ax = plt.subplots(figsize=(10, 6))
ax.stairs(counts, edges, color="k", lw=0.5)
ax.set(xscale="log", yscale="log", xlim=(b["lo"], b["hi"]), ylim=(0.5, counts.max() * 5), xlabel="Dimuon mass [GeV]", ylabel="Events / bin",
       title=f"CMS Open Data 2012, opposite-charge dimuons ({int(counts.sum()):,} pairs)")
for name, m in PEAKS.items():
    i = np.searchsorted(edges, m)
    ax.text(m, counts[max(i - 5, 0):i + 5].max() * 1.6, name, ha="center")
fig.savefig("plots/dimuon_spectrum.png", dpi=150, bbox_inches="tight")
