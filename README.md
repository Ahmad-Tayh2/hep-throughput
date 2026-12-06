# hep-throughput [![CI](https://github.com/Ahmad-Tayh2/hep-throughput/actions/workflows/ci.yml/badge.svg)](https://github.com/Ahmad-Tayh2/hep-throughput/actions/workflows/ci.yml)

The dimuon mass spectrum from **61.5M CMS Open Data events**, computed 5 ways (Python loop, columnar NumPy,
multi-process, C++ ROOT RDataFrame, Dask on Kubernetes) with **bit-identical histograms enforced by tests**,
and benchmarked.

![Dimuon spectrum](plots/dimuon_spectrum.png)

## Results

**Z boson mass: 90.861 ± 0.002 (stat) ± 0.140 (syst) GeV** ([plot](plots/z_fit.png)). The fit is a Voigt profile
(a Breit–Wigner with Γ_Z fixed at 2.4952 GeV, convolved with a Gaussian for the detector resolution) plus an
exponential background, on 0.25 GeV bins (exactly 0.2498 GeV: 25 merged histogram bins), 86–96 GeV.
The systematic is the largest shift of the mass when the fit window changes:

| Window (GeV) | Pairs in window | m_Z (GeV) | stat (GeV) | Gaussian σ (GeV) | χ²/ndf |
|---|---|---|---|---|---|
| **86–96 (nominal)** | 4,134,208 | 90.861 | 0.002 | 1.282 | 15.83 |
| 80–102 | 4,935,255 | 90.773 | 0.001 | 1.484 | 182.27 |
| 70–110 | 5,449,550 | 90.721 | 0.001 | 1.574 | 330.36 |

The statistical error is tiny because the window holds 4.1M pairs. A peak position is known to about
width/√N ≈ 1.3 GeV / 2000 ≈ 0.001 GeV. So the sample size does not limit the precision; the model does. With this
many events the simple shape no longer describes the peak in detail (low-side radiative tail, non-Gaussian
resolution), as the χ²/ndf values show, and the mass moves by 0.14 GeV with the window. The remaining 0.33 GeV gap
to the world average (91.188 GeV) is not covered by this systematic. No muon momentum-scale correction is applied,
and that effect is not evaluated here.

**Validated against ROOT tutorial df102** (`df102_NanoAODDimuonAnalysis.C`, run on the same file): both select
**24,067,843** opposite-charge dimuon events out of 61,540,413 (31,104,343 with exactly two muons).
Of these, 23,947,405 fall inside the histogram range 0.25–300 GeV: 112,529 pairs have a mass below 0.25 GeV, and
7,909 have 300 GeV or more.

### Benchmark

AMD Ryzen 5 5600H (6 cores / 12 threads), 30 GiB RAM, NVMe SSD. Median of 3 runs after a warm-up run (**warm page
cache**). The wall time includes interpreter / ROOT start-up. Full table and method: [results/benchmark.md](results/benchmark.md).

| Implementation | Events | Wall time (s) | Events/s | Speedup vs loop | Peak memory (GB) |
|---|---|---|---|---|---|
| 1. Python loop | 1,000,000 | 4.73 | 0.21 M | 1× | 1.08 |
| 2. Columnar (1 process) | 61,540,413 | 20.24 | 3.04 M | 14× | 0.81 |
| 3. Multi-process (6 workers) | 61,540,413 | 6.52 | 9.44 M | 45× | 4.17 |
| 4. C++ RDataFrame (6 threads) | 61,540,413 | 5.46 | 11.27 M | 53× | 1.64 |
| 5. Dask on Kubernetes (6 workers) | 61,540,413 | 8.97 | 6.86 M | 32× | n/a |

### Scaling

![Scaling](plots/scaling.png)

At 8 cores, multi-process reaches 3.1×, C++ 4.5× and Dask on Kubernetes 3.0× ([results/scaling.md](results/scaling.md)).
Measured for #3 ([results/why_scaling.md](results/why_scaling.md)): start-up cost (0.4 s), load imbalance (≤7%) and the
CPU clock (it rises) are not the cause. Instead, each task runs slower when others run at the same time: 1.3× slower
with 4 tasks and 2.3× with 8, where 8 > 6 physical cores, so SMT threads share a core.

### Implementation 5: Dask on Kubernetes

The same `process_range` runs on Dask workers that the [Dask Kubernetes operator](https://kubernetes.dask.org)
schedules on a local [kind](https://kind.sigs.k8s.io) cluster (1 control-plane + 2 worker nodes). Each worker pod is
limited to 1 CPU / 2 Gi and reads the data file through a `hostPath` mount. The driver runs on the laptop or as a
Kubernetes Job (`k8s/job.yaml`). It gives the identical histogram on all 61.5M events.

**Honest note:** kind runs every node on this one machine. These numbers measure what Dask and Kubernetes **cost**
compared with plain multiprocessing (#3), not multi-machine scaling.

With 6 workers it is 1.38× slower than #3 (8.97 s vs 6.52 s). Measured, not guessed
([results/why_dask.md](results/why_dask.md)):
- Scheduling, serialisation and pod start-up are small: the fixed cost of a 10k-event run is 0.7 s vs 0.4 s for #3.
- The container image and the 1-CPU pod limit change nothing: one full-file task takes 20.1 s in the worker image
  and 20.5 s with `--cpus=1`, vs 19.9 s in a plain process.
- The cost is a Dask default. To keep worker memory low, the Dask nanny starts workers with
  `MALLOC_TRIM_THRESHOLD_=65536`, so glibc returns freed memory to the OS at once. This code allocates large arrays
  for every chunk, so one full-file task takes **27.1 s** in a default Dask worker, against **19.9 s** with the
  variable unset. The benchmark keeps Dask's defaults.

![Dask dashboard during a 6-worker run](plots/dask_dashboard.png)

## Reproduce

```bash
conda env create -f environment.yml && conda activate hep
make test        # compile the C++, then check that all 5 implementations agree on the committed 10k sample
make data        # download the 2.2 GB file with xrdcp into data/
make plots       # full-file histogram, spectrum plot and Z fit
make df102       # ROOT tutorial df102 on the same file: events passing each cut
make bench       # benchmark table, scaling plot and why_scaling (~10 min)

make k8s-up      # kind cluster + Dask operator + DaskCluster (~3 min, needs ~12 GB free disk)
make k8s-bench   # benchmarks again with #5 on the cluster, plus why_dask (~20 min)
k8s/kill_worker.sh                                # kill a worker mid-run: same histogram
kubectl apply -f k8s/job.yaml                     # the driver as a Kubernetes Job
make k8s-down

docker build -t hep-throughput . && docker run --rm hep-throughput   # the tests, in a container
```

CI runs ruff, the build and the tests on every push, plus a job that runs #5 on a kind cluster.

## Data and citations

- S. Wunsch, *DoubleMuParked dataset from 2012 in NanoAOD format reduced on muons*, CERN Open Data Portal,
  [DOI: 10.7483/OPENDATA.CMS.LVG5.QT81](https://doi.org/10.7483/OPENDATA.CMS.LVG5.QT81). It's derived from CMS
  2012 data [10.7483/OPENDATA.CMS.YLIC.86ZZ](https://doi.org/10.7483/OPENDATA.CMS.YLIC.86ZZ) and
  [10.7483/OPENDATA.CMS.M5AD.Y3V3](https://doi.org/10.7483/OPENDATA.CMS.M5AD.Y3V3).
- ROOT tutorial `df102_NanoAODDimuonAnalysis` (S. Wunsch), used for validation.
