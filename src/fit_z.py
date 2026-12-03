"""Z mass: Voigt (Breit-Wigner with Γ_Z fixed, convolved with a Gaussian) + exponential background.
Nominal window 86-96 GeV. The 80-102 and 70-110 windows give the fit systematic (largest shift from nominal)."""
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit
from scipy.special import voigt_profile

from src.physics import load_config

GAMMA_Z = 2.4952  # GeV, PDG Z width, fixed in the fit
WINDOWS = [(86, 96), (80, 102), (70, 110)]  # first one is nominal
MERGE = 25  # 30000 bins of 0.009992 GeV -> 1200 bins of 0.2498 GeV (exact 0.25 GeV is not a whole number of bins)


def model(x, n, m, sigma, a, b):
    return n * voigt_profile(x - m, sigma, GAMMA_Z / 2) + a * np.exp(b * (x - 91))


b = load_config()["bins"]
counts = np.loadtxt("results/hist_columnar.txt").reshape(-1, MERGE).sum(axis=1)
edges = np.linspace(b["lo"], b["hi"], b["n"] + 1)[::MERGE]
centers = (edges[:-1] + edges[1:]) / 2


def fit(lo, hi):
    sel = (centers > lo) & (centers < hi)
    x, y = centers[sel], counts[sel]
    err = np.sqrt(y)  # Poisson
    p0 = [y.sum() * (edges[1] - edges[0]), 91, 1.5, y.min(), -0.05]
    p, cov = curve_fit(model, x, y, p0=p0, sigma=err, absolute_sigma=True, maxfev=20000)
    chi2 = (((y - model(x, *p)) / err) ** 2).sum() / (len(x) - len(p))
    return x, y, err, p, np.sqrt(cov[1, 1]), chi2


fits = {w: fit(*w) for w in WINDOWS}
print("| Window (GeV) | Pairs in window | m_Z (GeV) | stat (GeV) | Gaussian σ (GeV) | χ²/ndf |\n|---|---|---|---|---|---|")
for (lo, hi), (x, y, err, p, stat, chi2) in fits.items():
    print(f"| {lo}–{hi} | {int(y.sum()):,} | {p[1]:.3f} | {stat:.3f} | {abs(p[2]):.3f} | {chi2:.2f} |")
x, y, err, p, stat, _ = fits[WINDOWS[0]]
syst = max(abs(f[3][1] - p[1]) for f in fits.values())
print(f"\nZ mass = {p[1]:.3f} ± {stat:.3f} (stat) ± {syst:.3f} (syst, fit window) GeV")

fig, ax = plt.subplots(figsize=(8, 5))
ax.errorbar(x, y, err, fmt=".k", label="data (0.25 GeV bins)")
xf = np.linspace(x[0], x[-1], 500)
ax.plot(xf, model(xf, *p), "r", label=f"Voigt + exp: m = {p[1]:.3f} ± {stat:.3f} ± {syst:.3f} GeV")
ax.plot(xf, p[3] * np.exp(p[4] * (xf - 91)), "b--", label="background")
ax.set(xlabel="Dimuon mass [GeV]", ylabel="Events / bin", title="Z peak fit (86–96 GeV)", ylim=(0, y.max() * 1.4))
ax.legend(loc="upper left")
fig.savefig("plots/z_fit.png", dpi=150, bbox_inches="tight")
