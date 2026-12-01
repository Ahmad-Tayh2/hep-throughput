"""Fit Gaussian + straight line to the Z peak (70-110 GeV)."""
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit

from src.physics import load_config


def model(x, a, mu, s, c0, c1):
    return a * np.exp(-0.5 * ((x - mu) / s) ** 2) + c0 + c1 * x


b = load_config()["bins"]
counts = np.loadtxt("results/hist_columnar.txt")
edges = np.linspace(b["lo"], b["hi"], b["n"] + 1)
x = (edges[:-1] + edges[1:]) / 2
sel = (x > 70) & (x < 110)
x, y = x[sel], counts[sel]
err = np.sqrt(np.maximum(y, 1))  # Poisson errors per bin

p, cov = curve_fit(model, x, y, p0=[y.max(), 91, 3, 0, 0], sigma=err, absolute_sigma=True)
chi2 = (((y - model(x, *p)) / err) ** 2).sum() / (len(x) - len(p))
print(f"Z mass = {p[1]:.3f} ± {np.sqrt(cov[1, 1]):.3f} GeV, width sigma = {abs(p[2]):.3f} GeV, chi2/ndf = {chi2:.2f}")

fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(x, y, ".", ms=2, color="k", label="data")
ax.plot(x, model(x, *p), "r", label=f"Gaussian + line: m = {p[1]:.2f} ± {np.sqrt(cov[1, 1]):.2f} GeV")
ax.set(xlabel="Dimuon mass [GeV]", ylabel="Events / bin", title="Z peak fit")
ax.legend()
fig.savefig("plots/z_fit.png", dpi=150, bbox_inches="tight")
