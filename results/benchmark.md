# Benchmark

Median of 3 runs after 1 warm-up run (warm page cache). Wall time is the whole process (interpreter/ROOT start-up included). Peak memory: max RSS for one process, summed RSS over all processes for #3 (sampled every 50 ms). #5: driver on the laptop (port-forward), Dask workers in kind pods with 1 CPU / 2 Gi each, all on this one machine. Its memory is not measured.

| Implementation | Events | Wall time (s) | Events/s | Speedup vs loop | Peak memory (GB) |
|---|---|---|---|---|---|
| 1. Python loop | 1,000,000 | 4.73 | 0.21 M | 1× | 1.08 |
| 2. Columnar (1 process) | 61,540,413 | 20.24 | 3.04 M | 14× | 0.81 |
| 3. Multi-process (6 workers) | 61,540,413 | 6.52 | 9.44 M | 45× | 4.17 |
| 4. C++ RDataFrame (6 threads) | 61,540,413 | 5.46 | 11.27 M | 53× | 1.64 |
| 5. Dask on Kubernetes (6 workers) | 61,540,413 | 8.97 | 6.86 M | 32× | n/a |

## Machine

```
CPU(s):                                  12
Model name:                              AMD Ryzen 5 5600H with Radeon Graphics
Core(s) per socket:                      6
Mem:            30Gi        14Gi       3.0Gi       379Mi        13Gi        15Gi
nvme0n1 0 SAMSUNG MZVL2512HCJQ-00BH1
```
