# hep-throughput: working rules

Follow [plan.md](plan.md) part by part, in its order.

1. **One commit per step** (e.g. 0.3, A4). Never put a `Co-Authored-By` line or any other attribution in a commit.
2. **Log every step in [LOG.md](LOG.md)**: what was done, the key decisions, and the results/numbers. Keep it short, a few lines per step.
3. **Never assume.** If something is unclear, search for it or ask. If an assumption is unavoidable, say "I can assume X but cannot confirm it" and ask before going on.
4. **Minimal code.** Write the least code and complexity that reaches the step's goal. No over-engineering.

## Project facts
- Repo root is this folder. Public GitHub repo `hep-throughput`: push after each commit.
- Conda env `hep` (Miniforge in `~/miniforge3`).
- The invariant-mass formula comes from `PROJECT_GUIDE_CERN.md` (the user provides it).
