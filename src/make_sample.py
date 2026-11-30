import ROOT

ROOT.RDataFrame("Events", "data/Run2012BC_DoubleMuParked_Muons.root") \
    .Range(10000).Snapshot("Events", "tests/data/sample_10k.root")
