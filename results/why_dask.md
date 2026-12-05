# Why #5 is slower than #3 (`python -m benchmarks.why_dask`)

Same `process_range` on the full file, 1 core, after a warm-up.

| Setup | Time (s) |
|---|---|
| Plain process | 20.93 |
| Plain process + `MALLOC_TRIM_THRESHOLD_=65536` | 27.83 |
| Dask worker, default config (sets `MALLOC_TRIM_THRESHOLD_=65536`) | 28.84 |
| Dask worker, `MALLOC_TRIM_THRESHOLD_` not set | 21.08 |
