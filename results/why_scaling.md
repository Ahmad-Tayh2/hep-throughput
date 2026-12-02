# Why #3 stops scaling (`python -m benchmarks.why_scaling`)

| Tasks at once | Mean task time (s) | Ideal (1-task time / n) | Slowdown per task | Slowest / mean task | Mean CPU MHz |
|---|---|---|---|---|---|
| 1 | 20.37 | 20.37 | 1.00 | 1.00 | 3614 |
| 2 | 11.13 | 10.18 | 1.09 | 1.01 | 3730 |
| 4 | 6.67 | 5.09 | 1.31 | 1.02 | 3955 |
| 8 | 5.90 | 2.55 | 2.32 | 1.07 | 3939 |
