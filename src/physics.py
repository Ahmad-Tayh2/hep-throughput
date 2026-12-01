import math

import yaml


def invariant_mass(pt1, eta1, phi1, m1, pt2, eta2, phi2, m2, xp=math):
    """Dimuon mass. xp=math for scalars, xp=numpy for arrays: one formula, same order everywhere."""
    px1, py1, pz1 = pt1 * xp.cos(phi1), pt1 * xp.sin(phi1), pt1 * xp.sinh(eta1)
    px2, py2, pz2 = pt2 * xp.cos(phi2), pt2 * xp.sin(phi2), pt2 * xp.sinh(eta2)
    e1 = xp.sqrt(px1 * px1 + py1 * py1 + pz1 * pz1 + m1 * m1)
    e2 = xp.sqrt(px2 * px2 + py2 * py2 + pz2 * pz2 + m2 * m2)
    px, py, pz, e = px1 + px2, py1 + py2, pz1 + pz2, e1 + e2
    return xp.sqrt(e * e - (px * px + py * py + pz * pz))


def load_config(path="configs/default.yaml"):
    with open(path) as f:
        return yaml.safe_load(f)


def bin_edges(b):
    """Pure-Python copy of np.linspace(lo, hi, n+1): the edges np.histogram and ROOT use."""
    step = (b["hi"] - b["lo"]) / b["n"]
    return [i * step + b["lo"] for i in range(b["n"])] + [b["hi"]]
