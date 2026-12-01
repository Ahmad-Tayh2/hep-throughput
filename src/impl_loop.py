"""Implementation 1: plain Python loop, one event at a time (the slow baseline)."""
import argparse
import bisect

import uproot

from src.physics import bin_edges, invariant_mass, load_config

BRANCHES = ["nMuon", "Muon_pt", "Muon_eta", "Muon_phi", "Muon_mass", "Muon_charge"]


def main():
    cfg = load_config()
    p = argparse.ArgumentParser()
    p.add_argument("--input", default=cfg["sample"])
    p.add_argument("--output", default="results/hist_loop.txt")
    p.add_argument("--max-events", type=int)
    a = p.parse_args()

    b = cfg["bins"]
    edges = bin_edges(b)
    counts = [0] * b["n"]
    n_events = n_selected = 0
    tree = uproot.open(a.input)["Events"]
    for chunk in tree.iterate(BRANCHES, step_size=cfg["step_size"], entry_stop=a.max_events):
        # tolist gives Python floats (exact float32 -> float64), so the math below is plain Python
        for n_mu, pt, eta, phi, m, q in zip(*(chunk[k].tolist() for k in BRANCHES)):
            n_events += 1
            if n_mu != 2 or q[0] + q[1] != 0:
                continue
            n_selected += 1
            mass = invariant_mass(pt[0], eta[0], phi[0], m[0], pt[1], eta[1], phi[1], m[1])
            if b["lo"] <= mass < b["hi"]:
                counts[bisect.bisect_right(edges, mass) - 1] += 1

    with open(a.output, "w") as f:
        f.write("\n".join(map(str, counts)) + "\n")
    print(f"events {n_events} selected {n_selected} in_range {sum(counts)}")


if __name__ == "__main__":
    main()
