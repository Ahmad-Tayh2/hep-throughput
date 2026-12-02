# Benchmark

Median of 3 runs after 1 warm-up run (warm page cache). Wall time is the whole process (interpreter/ROOT start-up included). Peak memory: max RSS for one process, summed RSS over all processes for #3 (sampled every 50 ms).

| Implementation | Events | Wall time (s) | Events/s | Speedup vs loop | Peak memory (GB) |
|---|---|---|---|---|---|
| 1. Python loop | 1,000,000 | 4.89 | 0.20 M | 1× | 1.05 |
| 2. Columnar (1 process) | 61,540,413 | 20.62 | 2.98 M | 15× | 0.77 |
| 3. Multi-process (6 workers) | 61,540,413 | 6.66 | 9.24 M | 45× | 4.20 |
| 4. C++ RDataFrame (6 threads) | 61,540,413 | 5.58 | 11.03 M | 54× | 1.63 |

## Machine

```
CPU(s):                                  12
Model name:                              AMD Ryzen 5 5600H with Radeon Graphics
Core(s) per socket:                      6
Mem:            30Gi        12Gi       4.6Gi       460Mi        13Gi        17Gi
nvme0n1 0 SAMSUNG MZVL2512HCJQ-00BH1
```
