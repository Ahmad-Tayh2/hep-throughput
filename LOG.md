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
