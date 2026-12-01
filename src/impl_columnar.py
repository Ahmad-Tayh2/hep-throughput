"""Implementation 2: columnar NumPy/awkward, file read in pieces."""
import argparse

import awkward as ak
import numpy as np
import uproot

from src.physics import invariant_mass, load_config

MUON = ["Muon_pt", "Muon_eta", "Muon_phi", "Muon_mass"]


def process_range(path, start, stop):
    """Histogram counts for entries [start, stop). Reused by the parallel and Dask versions."""
    cfg = load_config()
    b = cfg["bins"]
    counts = np.zeros(b["n"], dtype=np.int64)
    tree = uproot.open(path)["Events"]
    for c in tree.iterate(MUON + ["Muon_charge"], step_size=cfg["step_size"], entry_start=start, entry_stop=stop):
        c = c[(ak.num(c.Muon_pt) == 2) & (ak.sum(c.Muon_charge, axis=1) == 0)]
        # float64 like the loop: muon 1 (pt, eta, phi, m) then muon 2
        m = invariant_mass(*(np.asarray(c[k][:, i], dtype=np.float64) for i in (0, 1) for k in MUON), xp=np)
        # np.histogram puts m == hi in the last bin; ROOT and the loop don't, so drop it
        counts += np.histogram(m[m < b["hi"]], bins=b["n"], range=(b["lo"], b["hi"]))[0]
    return counts


def main():
    cfg = load_config()
    p = argparse.ArgumentParser()
    p.add_argument("--input", default=cfg["sample"])
    p.add_argument("--output", default="results/hist_columnar.txt")
    p.add_argument("--max-events", type=int)
    a = p.parse_args()

    stop = a.max_events or uproot.open(a.input)["Events"].num_entries
    counts = process_range(a.input, 0, stop)
    np.savetxt(a.output, counts, fmt="%d")
    print(f"events {stop} in_range {counts.sum()}")


if __name__ == "__main__":
    main()
