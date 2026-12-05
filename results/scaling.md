# Scaling

Median of 3 runs after 1 warm-up.

| Implementation | Cores | Wall (s) | Speedup | Fixed cost (s, 10k-event run) | Speedup of wall − fixed |
|---|---|---|---|---|---|
| 3. Multi-process | 1 | 20.43 | 1.00 | 0.42 | 1.00 |
| 3. Multi-process | 2 | 11.51 | 1.77 | 0.42 | 1.80 |
| 3. Multi-process | 4 | 7.14 | 2.86 | 0.42 | 2.98 |
| 3. Multi-process | 8 | 6.54 | 3.12 | 0.46 | 3.29 |
| 4. C++ RDataFrame | 1 | 24.83 | 1.00 | 0.28 | 1.00 |
| 4. C++ RDataFrame | 2 | 13.31 | 1.87 | 0.32 | 1.89 |
| 4. C++ RDataFrame | 4 | 7.36 | 3.37 | 0.31 | 3.48 |
| 4. C++ RDataFrame | 8 | 5.51 | 4.51 | 0.30 | 4.71 |
| 5. Dask on Kubernetes | 1 | 29.08 | 1.00 | 0.72 | 1.00 |
| 5. Dask on Kubernetes | 2 | 18.23 | 1.60 | 0.70 | 1.62 |
| 5. Dask on Kubernetes | 4 | 11.37 | 2.56 | 0.73 | 2.67 |
| 5. Dask on Kubernetes | 8 | 9.57 | 3.04 | 0.78 | 3.23 |
