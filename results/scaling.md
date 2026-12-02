# Scaling

Median of 3 runs after 1 warm-up.

| Implementation | Cores | Wall (s) | Speedup | Fixed cost (s, 10k-event run) | Speedup of wall − fixed |
|---|---|---|---|---|---|
| 3. Multi-process | 1 | 20.56 | 1.00 | 0.39 | 1.00 |
| 3. Multi-process | 2 | 11.44 | 1.80 | 0.39 | 1.83 |
| 3. Multi-process | 4 | 7.24 | 2.84 | 0.40 | 2.95 |
| 3. Multi-process | 8 | 6.45 | 3.19 | 0.42 | 3.34 |
| 4. C++ RDataFrame | 1 | 25.13 | 1.00 | 0.27 | 1.00 |
| 4. C++ RDataFrame | 2 | 13.45 | 1.87 | 0.27 | 1.89 |
| 4. C++ RDataFrame | 4 | 7.66 | 3.28 | 0.27 | 3.36 |
| 4. C++ RDataFrame | 8 | 5.33 | 4.71 | 0.28 | 4.92 |
