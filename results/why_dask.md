# Why #5 is slower than #3 (`python -m benchmarks.why_dask`)

Same `process_range` on the full file, 1 core, after a warm-up.

| Setup | Time (s) |
|---|---|
| Plain process | 19.91 |
| Worker image `hep-dask`, plain Docker | 20.11 |
| Worker image `hep-dask`, Docker `--cpus=1` (as the pod limit) | 20.52 |
| Plain process + `MALLOC_TRIM_THRESHOLD_=65536` | 26.61 |
| Dask worker, default config (sets `MALLOC_TRIM_THRESHOLD_=65536`) | 27.05 |
| Dask worker, `MALLOC_TRIM_THRESHOLD_` not set | 19.85 |
