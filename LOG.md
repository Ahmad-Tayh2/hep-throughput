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
