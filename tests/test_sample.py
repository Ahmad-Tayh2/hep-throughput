import uproot

BRANCHES = {"nMuon", "Muon_pt", "Muon_eta", "Muon_phi", "Muon_mass", "Muon_charge"}


def test_sample():
    t = uproot.open("tests/data/sample_10k.root")["Events"]
    assert t.num_entries == 10000
    assert BRANCHES <= set(t.keys())
