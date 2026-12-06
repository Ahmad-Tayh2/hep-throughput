# Log

## 0.1 Install conda
- Miniforge installed batch-mode into `~/miniforge3`, `conda init bash` (edits ~/.bashrc). conda 26.9.4.

## 0.2 Environment
- `conda create -n hep` with the packages listed in the plan. Check passed: imports ok, ROOT 6.40.04, xrdcp v6.2.2.
- Machine: 12 cores, 30 GiB RAM, 30 GB free disk.

## 0.3 Repo
- Decision: the repo is this project folder, not ~/hep-throughput (user's choice). plan.md, CLAUDE.md and LOG.md are committed.
- Folders, .gitignore, pyproject.toml and a one-line README created. Public GitHub repo `hep-throughput`.

## 0.4 environment.yml
- Package names from the plan, pinned to the exact installed versions (python 3.11.18, root 6.40.04, uproot 5.7.9, awkward 2.15.1, numpy 2.4.6).
- Not yet verified that it builds a fresh env. That gets checked in C2 (Docker).

## A1 Data
- xrdcp from eospublic worked on the first try. The file is 2.24 GB in `data/` (gitignored).
- Opens with uproot: **61,540,413 events**, branches nMuon, Muon_pt/eta/phi/mass/charge.

## A2 10k sample
- `src/make_sample.py` (RDataFrame Range+Snapshot) writes `tests/data/sample_10k.root` (369 KB, committed).
- `tests/test_sample.py` checks 10,000 entries and the 6 branches: passes.
- Note: on disk the branches are float32 (charge int32, nMuon uint32). Per the plan's rule, the mass is computed in float64.
- Bug in the plan's .gitignore: `data/` also matched `tests/data/`, so the sample wasn't committed. Fixed with root-anchored `/data/` and `/build/` (and ignored `.pytest_cache/`).

## A3 Physics + config
- Formula from the guide (§A step 2): full 4-vector, `m² = (E1+E2)² − |p1+p2|²`, E = sqrt(p²+m²).
- Decision: `invariant_mass(..., xp=math|numpy)` is one function used by every Python implementation, so the formula order is the same by construction. The C++ version must copy this exact order.
- `configs/default.yaml` as in the plan. Tests: back-to-back 45.6 GeV gives 91.2, numpy == math bit-for-bit on that case, config loads. 4/4 pass, ruff clean.

## Fix: private docs out of the public repo
- PROJECT_GUIDE_CERN.md and plan.md (CV wording, deadlines) had been pushed. Removed from every commit with `git filter-branch`, force-pushed, and gitignored. Both are kept locally.
- GitHub still served the old commits by hash, so the GitHub repo was deleted and recreated (public) from the clean history. Verified: the old commit 8203e97 returns "No commit found".

## A4 Implementation 1: Python loop
- Binning check (scratch script, ROOT TH1D.FindBin vs numpy on 1.09M values incl. every bin edge ±1 ulp): ROOT 6.40 == np.histogram's edge rule (0 differences). The naive `int(n*(x-lo)/(hi-lo))` was wrong 11,737 times. Decision: every implementation uses the linspace edges, keeping `lo <= m < hi` like ROOT. Added `bin_edges()` (pure Python, tested equal to np.linspace).
- `src/impl_loop.py`: uproot chunked read, `.tolist()` to plain Python floats, then a per-event loop. Selection is nMuon==2 and q1+q2==0.
- Sample: 10,000 events, 4,504 selected, 4,478 in range.
- 1M events: 371,508 selected, **4.67 s wall (~214k ev/s), 1.0 GB peak RSS** (cold, a single run, not the benchmark yet).
- Histogram outputs are gitignored (`results/hist_*.txt`), and `results/.gitkeep` is added.

## A5 Implementation 2: columnar
- `src/impl_columnar.py`: `process_range(path, start, stop)` iterates in 100 MB pieces, masks `ak.num(pt)==2 & sum(charge)==0`, casts to float64, uses the same `invariant_mass(xp=np)`, then np.histogram. Values with m == hi are dropped to match the ROOT/loop rule.
- `tests/test_agree.py` runs both CLIs on the sample: identical (4,478 entries). It's also byte-identical to the loop on 1M events.
- Full file: **61,540,413 events, 23,947,405 in range, 20.6 s wall (~3.0M ev/s), 0.75 GB peak RSS** (single run, warm-ish cache).

## A6 Spectrum plot (milestone 1)
- `src/plot_spectrum.py` reads `results/hist_columnar.txt` and draws log-log stairs with labels at PDG masses, saved to `plots/dimuon_spectrum.png` (committed).
- All peaks visible: η, ρ/ω, φ, J/ψ, ψ(2S), Υ(1S,2S,3S) (3 separate peaks), Z. The 23.9M pairs in range.

## A7 Z fit
- `src/fit_z.py`: Gaussian + line, bins 70–110 GeV, curve_fit with Poisson (√N) weights (my choice, the plan didn't say). Saves `plots/z_fit.png`.
- **Z mass = 90.722 ± 0.001 (stat) GeV**, σ = 2.52 GeV. Passes the plan's 90.5–91.5 check. But the fit is poor (χ²/ndf = 41): a Gaussian misses the peak's tails.
- Cross-check (scratch, not committed): Breit–Wigner + line gives 90.726, χ²/ndf = 11. The mass doesn't depend on the shape. It is 0.47 GeV below PDG 91.19. Possibly the uncorrected muon momentum scale / FSR, **not confirmed**.

## A8 Implementation 3: parallel
- `src/impl_parallel.py`: splits `[0, N)` into `--workers` ranges (default: cpu_count), ProcessPoolExecutor runs `process_range`, sums the histograms.
- Tests with 1 and 4 workers == columnar on the sample (8/8 tests pass).
- Full file, 8 workers: **6.7 s wall (~9.2M ev/s)**, histogram byte-identical to columnar. The 0.70 GB RSS is the largest single process only; the summed RSS comes in A10.

## A9 Implementation 4: C++ RDataFrame (milestone 2)
- `cpp/dimuon.cpp`: EnableImplicitMT(threads), two Filters (lambdas), Define with my own double-precision `invariant_mass` (same operation order as physics.py), `Histo1D` with 30000 bins over 0.25–300 (hardcoded, commented "must match config").
- Build: `$(root-config --cxx) -O2 ...`. Decision: the conda compiler ROOT was built with, not the system g++, to avoid libstdc++ mismatches. Checked that `root-config --cflags` has no -march, so no FMA to change the rounding.
- Test `test_cpp` (needs build/dimuon): == columnar on the sample. 9/9 tests pass.
- Full file, 8 threads: **5.0 s wall, 2.07 GB RSS**, 24,067,843 selected. Histogram **byte-identical** to columnar and parallel on all 61.5M events.
- **df102** (copied to scratch, input path changed to the local file): pass nMuon==2 = 31,104,343, opposite charge = **24,067,843 = ours exactly**. df102 computes the mass in float, so only the counts are compared. Line added to README.
- Trap found: running an impl with its defaults (sample input) overwrites `results/hist_*.txt` that the plots read from the full run. It happened once and I regenerated the file. The Makefile (C1) must always pass --input explicitly.

## A10 Benchmark
- `benchmarks/run.py`: each impl runs as a subprocess, 1 warm-up + 3 runs, median. Wall time comes from `/usr/bin/time -v` (whole process, start-up included). Peak memory = max(time's max RSS, psutil-sampled sum of RSS over the process tree every 50 ms), so one rule also covers #3's workers. Outputs go to /dev/null. Writes `results/benchmark.md` with the machine specs.
- Decision: #3/#4 use **6 workers/threads = physical cores** (Ryzen 5 5600H, 6C/12T, 30 GiB, Samsung NVMe). It's a single constant `CORES`.
- Results (warm cache): loop 0.20 M ev/s (1M events) | columnar 2.98 M ev/s, 0.77 GB | multi-process 9.24 M ev/s, 4.20 GB summed | **C++ 11.03 M ev/s, 1.63 GB, 54× the loop**.
- Caveat: laptop, other apps running (~12 GB used). Numbers can move a few %.

## A11 Scaling
- `benchmarks/plot_scaling.py`: #3 and #4 at 1/2/4/8 cores (median of 3 + warm-up), giving `plots/scaling.png` and `results/scaling.md`. It also times each config on the 10k sample = fixed start-up cost.
- Speedup at 8: multi-process **3.19×**, C++ **4.71×** (at 4: 2.84× and 3.28×). The best wall times are 6.45 s (#3, 8 workers) and 5.33 s (#4, 8 threads).
- Measured causes (`benchmarks/why_scaling.py`, output in `results/why_scaling.md`, #3 only):
  - Not start-up: the fixed cost is only 0.3–0.4 s, and wall minus fixed still scales the same way.
  - Not load imbalance: slowest/mean task ≤ 1.07.
  - Not the CPU clock: the mean clock goes *up* (3.6 → 3.9 GHz) with more tasks.
  - It is per-task slowdown under concurrency: each task runs 1.31× slower with 4 at once, and 2.32× with 8. 8 > 6 physical cores, so pairs share a core (SMT). At 4 (no SMT), the likely cause is shared memory bandwidth / L3. **Not confirmed with hardware counters.**
- The C++ causes are not measured separately. It's only known that 8 threads also cross into SMT.
- Disk is not the bottleneck in these runs: warm page cache. Cold-cache behaviour is not measured.

## A12 README (Part A complete)
- README: one sentence, spectrum plot, Z mass (with the honest fit-quality note), df102 validation, benchmark table + machine, scaling plot + measured reasons, reproduce commands, citations.
- Citation checked, not assumed: DOI 10.7483/OPENDATA.CMS.LVG5.QT81 resolves to record 12341. The real title is "DoubleMuParked dataset from 2012 in NanoAOD format reduced on muons", author S. Wunsch (my first draft wrongly said "CMS collaboration"; fixed). The parent DOIs from the df102 header resolve to records 6004/6030.

## A7 redo: Z fit (user request)
- `src/fit_z.py` rewritten: rebinned by merging 25 bins = **0.2498 GeV** (exact 0.25 GeV is impossible: the fine bins are 0.0099917 GeV). Voigt (`scipy.special.voigt_profile`, BW HWHM = Γ_Z/2 with Γ_Z = 2.4952 fixed) + exp background, Poisson weights.
- Nominal 86–96: **m_Z = 90.861 ± 0.002 (stat)**, σ_gauss 1.28 GeV, χ²/ndf 15.8. 80–102: 90.773 (χ² 182). 70–110: 90.721 (χ² 330).
- Decision: syst = largest |shift from nominal| = **0.140 GeV**. Result: **90.861 ± 0.002 (stat) ± 0.140 (syst) GeV**.
- Stat error is tiny: 4.1M pairs in the window, ~width/√N. The model shape limits the result, not statistics. The 0.33 GeV gap to PDG 91.188 isn't covered (no momentum-scale correction, not evaluated).
- Measured selected vs in-range (scratch script over the full file): 24,067,843 selected = 23,947,405 in range + 112,529 below 0.25 GeV + 7,909 ≥ 300 GeV, 0 NaN.
- README updated with all of the above.

## C1 Makefile
- Targets: data, sample, build, test, bench (benchmark + scaling + why_scaling), plots (full columnar run, then spectrum + Z fit). Every run passes `--input` explicitly (fixes the overwrite trap from A9). `why_scaling.py` now prints its own title, so its output file is fully generated.
- Decision: the `k8s-*` targets are not added yet. They come with Part K.
- Checks: `make -n bench` ok, `make plots` regenerates byte-identical plots, **fresh `git clone` + `make test`: 9 passed**.

## C2 Dockerfile
- Base pinned to `condaforge/miniforge3:26.9.4-0` (same conda as `latest`; a tag is reproducible, `latest` isn't). Env from environment.yml, then `ENV PATH=.../envs/hep/bin ROOTSYS=...`, with no `conda activate` (checked: ROOT's activate script only sets ROOTSYS). `RUN make build`, CMD `make test`.
- The base image has no `make`, so `make=4.4.1` (conda-forge) was added to environment.yml and installed in the local env too.
- `.dockerignore`: data/ (2.2 GB), build/, .git, caches, hist outputs, and the private plan.md / PROJECT_GUIDE_CERN.md.
- Checks: `docker build` ok (this also confirms environment.yml builds a fresh env, the open point from 0.4). `docker run --rm hep-throughput make test`: 9 passed. Image 4.54 GB, ROOT 6.40.04.

## C3 CI
- `.github/workflows/ci.yml`: on push, ubuntu-latest, `actions/checkout@v7` + `mamba-org/setup-micromamba@v3` (latest majors, checked via the GitHub API) with environment.yml + env cache, `bash -el` shell. Steps: ruff, make build, make test.
- First run **green in 56 s**. The log shows ruff clean and "9 passed". Badge on the README's first line.
- Two commits (workflow, then this log), because the CI result only exists after the push.

## K0 Install
- kind/kubectl/helm were not installed. Decision: install all of them from conda-forge into the `hep` env and pin them in environment.yml (one env everywhere, no sudo, ~+150 MB on the image). Package names checked: `kubernetes-kind` (`kind` is only an alias that fails to install), `kubernetes-client` (= kubectl), `kubernetes-helm`.
- A dry run showed only NEW packages, with no pinned version changed.
- Versions: dask 2026.11.0, distributed 2026.11.0, dask-kubernetes 2026.3.0, kind 0.33.0, kubectl 1.37.4, helm 4.3.3. All plan checks pass.
- Image rebuilt: Python 3.11.18 / dask / distributed are identical in the image and on the laptop. `make test` in the image: 9 passed.

## K1 Implementation 5: Dask (local)
- `src/impl_dask.py`: one range per worker (count from `client.nthreads()`), `client.map(process_range)`, then `client.submit(sum)`. With no `--scheduler`, starts `LocalCluster(n_workers=--workers, threads_per_worker=1)`. The event count is read on a worker (`num_entries`), so `--input` can be a path that exists only inside the cluster.
- Checked: in distributed 2026.11 `scheduler_info()` lists all workers by default (I had remembered a cap of 5 — wrong). `nthreads()` is used anyway.
- `test_dask_local` (2 workers) == columnar on the sample, runs in CI without k8s. 10/10 pass.
- Full file, LocalCluster with 6 workers: byte-identical to columnar.

## K2 kind cluster
- Disk problem: only 11 GB free, and the full image grew to 5.4 GB in K0 (I had estimated +150 MB; it was +0.85 GB). **User decision: a slim worker image.** `k8s/Dockerfile.worker` builds image `hep-dask` (1.38 GB) with only python/numpy/awkward/uproot/pyyaml/dask/distributed, pins read from environment.yml (one source). Versions verified identical to the laptop.
- `k8s/kind-config.yaml`: 1 control-plane + 2 workers, extraMounts data→/data (read-only) and results→/results (for K4). Relative hostPaths work (checked in the node), so no home path in the repo.
- Image loaded only on the 2 worker nodes. `kubectl get nodes`: 3 Ready (k8s v1.37.0).
- Even so, the disk hit **100% (1.6 GB free)**: kind node volumes plus per-node image copies used ~9 GB. Freed only things created this session: conda tarball cache (`conda clean --all`, 1.3 GB), the rebuildable `hep-throughput` image, and Docker build cache (8.8 GB, from today's builds). Now 12 GB free. Rebuild `hep-throughput` for C4.
- Makefile: `k8s-up` (build worker image, create cluster, load image) and `k8s-down`.

## K3 Dask on the cluster (milestone 3)
- Read from the installed dask-kubernetes, not from memory: Helm chart `dask-kubernetes-operator` from helm.dask.org, version **2026.3.0** (= dask-kubernetes), and a DaskCluster example from its test resources. The image has `dask worker` / `dask scheduler`.
- `k8s/dask-cluster.yaml`: cluster `hep`, image `hep-dask` (`imagePullPolicy: Never`), worker requests = limits = 1 CPU / 2 Gi, `--nthreads 1`, hostPath /data mounted read-only.
- `client.get_versions(check=True)` with warnings as errors: passed (laptop == pods).
- **Full 61,540,413 events on k8s (2 workers, via port-forward): histogram byte-identical to columnar, 20.05 s wall.**
- `make k8s-up` now also installs the operator (`helm --wait`), applies the cluster and waits for the pods. The DaskCluster status lags behind (Pending while pods run), so it isn't used. A first wait on the deployments raced (worker deployments not created yet), replaced by `wait --for=create pod -l component=worker` + `wait Ready`. Full `make k8s-down && make k8s-up` from scratch: 2 min 57 s. The new waits were re-tested by re-applying the DaskCluster only. Remaining small race: --for=create returns when the first worker pod exists. K4 closes it client-side.

## K4 Driver as a Kubernetes Job
- `k8s/job.yaml`: Job `dimuon`, image hep-dask, runs `src.impl_dask --scheduler tcp://hep-scheduler:8786 --workers 2`, writes `/results/hist_k8s_job.txt` (hostPath → repo results/). No port-forward.
- Decision: `runAsUser/runAsGroup: 1000` (checked `id -u` = owner of results/), so the output isn't a root-owned file in the repo.
- `impl_dask`: with `--scheduler`, `--workers N` now waits for N workers (`wait_for_workers`, 300 s). This closes the K3 race. LocalCluster default stays 4. Tests 10/10.
- Result: `kubectl logs job/dimuon` → "events 61540413 in_range 23947405 workers 2". The file is owned by ahmad and **byte-identical to columnar**.
- Re-running needs `kubectl delete job dimuon` first (Jobs are immutable).

## K5 Benchmark on Kubernetes
- `run.py` / `plot_scaling.py --k8s` add #5: `kubectl scale daskworkergroup hep-default`, then wait until the scheduler sees exactly N workers (leaving workers linger). #5's fixed cost uses `--max-events 10000` on /data (the sample isn't mounted). #5's memory = n/a (the work runs in pods). `make k8s-bench` port-forwards, runs both, then stops. Total 14 min 50 s.
- New run (all 5): loop 0.21 | columnar 3.04 | multi-process 9.44 | C++ 11.27 | **Dask on k8s 6.86 M ev/s** (6 workers, 8.97 s = 1.38× slower than #3). Speedup at 8: #3 3.12×, #4 4.51×, #5 3.04×.
- Why #5 is slower, measured step by step (`benchmarks/why_dask.py` → `results/why_dask.md`):
  - Fixed cost is only 0.7 vs 0.4 s.
  - The hep-dask image (21.0 s) and `--cpus=1` (20.8 s) equal the laptop (20.5 s).
  - A plain thread (20.2 s) and Dask's profiler off (28.1 s) are not it.
  - **It's Dask's nanny default `MALLOC_TRIM_THRESHOLD_=65536`**: plain process + that var 27.8 s, default Dask worker 28.8 s, Dask worker with it unset 21.1 s.
- Trap: the nanny also sets the variable in the parent process, so a later "unset" cluster inherited it (the first why_dask run showed 27.8 s). The script now pops it and asserts the worker's real env.
- I did **not** change the cluster config: the benchmark shows Dask defaults. Unsetting the var is an option for the user.
- Dashboard screenshot (gstack browse; bun was in ~/.bun/bin, not on PATH) → `plots/dask_dashboard.png`. README: 5-way table, #5 section with the honest kind note and the measured cause.

## K6b Kill a worker mid-run (stretch)
- `k8s/kill_worker.sh`: scale to 2, start the full run, delete one worker pod after 10 s, compare.
- Result: scheduler log "Remove worker ... hep-default-worker-0713c96ccb" mid-run, the run completed (61,540,413 events), **histogram identical**. Run ~31 s vs ~18 s normal. Consistent with the lost task being re-run, but the log doesn't show the re-run itself.

## K6a CI on kind (stretch)
- New CI job `k8s`: same micromamba env, copies the sample into data/, `make k8s-up`, runs #5 via port-forward on /data/sample_10k.root, `cmp` with columnar.
- Decision: no `helm/kind-action`. kind/kubectl/helm are already pinned in environment.yml, so CI uses the same versions and the same `make k8s-up` as the laptop.
- First run green: test 44 s, **k8s 3 min 22 s**. The log shows "events 10000 in_range 4478 workers 2" and "k8s == columnar". This also shows `make k8s-up` works on a clean machine.
- **Part K complete.**

## C4 Final README + clean-machine check
- `make k8s-down` (user: keep the Dask defaults).
- No notebook-only numbers. Three README facts came from scratch scripts, now in the repo:
  - `build/dimuon` prints under/overflow (112,529 below / 7,909 above).
  - New `make df102` runs the tutorial on the local file (31,104,343 / 24,067,843).
  - `why_dask.py` has 2 Docker rows (worker image: 20.1 s, `--cpus=1`: 20.5 s) and runs in `make k8s-bench`. Rerun numbers: plain 19.9, Dask default 27.1, Dask unset 19.9. README updated to these.
- README: 5-way intro, Reproduce section rewritten with `make` targets (test, data, plots, df102, bench, k8s-up/bench/down, kill_worker, Job, docker).
- **Clean-machine check:** fresh `git clone` of the commit → `docker build` → `docker run`: **10 passed**. Image 5.39 GB.
