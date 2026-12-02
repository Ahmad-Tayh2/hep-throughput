# hep-throughput

The dimuon mass spectrum from **61.5M CMS Open Data events**, computed 4 ways (Python loop, columnar NumPy,
multi-process, C++ ROOT RDataFrame) with **bit-identical histograms enforced by tests**, and benchmarked.

![Dimuon spectrum](plots/dimuon_spectrum.png)

## Results

**Z boson mass: 90.72 ± 0.001 (stat) GeV**: Gaussian + linear background fit, 70–110 GeV ([plot](plots/z_fit.png)).
The fit is approximate (χ²/ndf = 41; a Breit–Wigner gives the same mass, 90.73 GeV). The value sits 0.47 GeV below
the world average 91.19 GeV. No muon momentum-scale correction is applied.

**Validated against ROOT tutorial df102** (`df102_NanoAODDimuonAnalysis.C`, run on the same file): both select
**24,067,843** opposite-charge dimuon events out of 61,540,413 (31,104,343 with exactly two muons).

### Benchmark

AMD Ryzen 5 5600H (6 cores / 12 threads), 30 GiB RAM, NVMe SSD. Median of 3 runs after a warm-up run (**warm page
cache**). The wall time includes interpreter / ROOT start-up. Full table and method: [results/benchmark.md](results/benchmark.md).

| Implementation | Events | Wall time (s) | Events/s | Speedup vs loop | Peak memory (GB) |
|---|---|---|---|---|---|
| 1. Python loop | 1,000,000 | 4.89 | 0.20 M | 1× | 1.05 |
| 2. Columnar (1 process) | 61,540,413 | 20.62 | 2.98 M | 15× | 0.77 |
| 3. Multi-process (6 workers) | 61,540,413 | 6.66 | 9.24 M | 45× | 4.20 |
| 4. C++ RDataFrame (6 threads) | 61,540,413 | 5.58 | 11.03 M | 54× | 1.63 |

### Scaling

![Scaling](plots/scaling.png)

At 8 cores, multi-process reaches 3.2× and C++ 4.7×. Measured for #3 ([results/why_scaling.md](results/why_scaling.md)):
start-up cost (0.4 s), load imbalance (≤7%) and the CPU clock (it rises) are not the cause. Instead, each task runs
slower when others run at the same time: 1.3× slower with 4 tasks and 2.3× with 8, where 8 > 6 physical cores, so
SMT threads share a core.

## Reproduce

```bash
conda env create -f environment.yml && conda activate hep
python -m src.make_sample                       # tests/data/sample_10k.root (already committed)
$(root-config --cxx) -O2 -o build/dimuon cpp/dimuon.cpp $(root-config --cflags --libs)
pytest                                          # all implementations agree on the sample
python -m benchmarks.run                        # results/benchmark.md
python -m benchmarks.plot_scaling               # plots/scaling.png
```

The data file (2.2 GB) goes in `data/`:
`xrdcp root://eospublic.cern.ch//eos/opendata/cms/derived-data/AOD2NanoAODOutreachTool/Run2012BC_DoubleMuParked_Muons.root data/`

## Data and citations

- S. Wunsch, *DoubleMuParked dataset from 2012 in NanoAOD format reduced on muons*, CERN Open Data Portal,
  [DOI: 10.7483/OPENDATA.CMS.LVG5.QT81](https://doi.org/10.7483/OPENDATA.CMS.LVG5.QT81). It's derived from CMS
  2012 data [10.7483/OPENDATA.CMS.YLIC.86ZZ](https://doi.org/10.7483/OPENDATA.CMS.YLIC.86ZZ) and
  [10.7483/OPENDATA.CMS.M5AD.Y3V3](https://doi.org/10.7483/OPENDATA.CMS.M5AD.Y3V3).
- ROOT tutorial `df102_NanoAODDimuonAnalysis` (S. Wunsch), used for validation.
