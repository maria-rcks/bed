# All the numbers

Fastest in 38 of 63 tests, tied in 15, behind in 10. That counts both tables below, always against the best of all the others. bed takes the least memory of all in 4 of 63 tests.

Each cell is the median time and the peak memory. The best time of a test is bold.

| Input | Call | bed | GNU sed 4.9 | bsed 0.0.22 | uutils 0.3.0 | BusyBox 1.36.1 | toybox 0.8.15 | FreeBSD's sed | Perl 5.40 | sd 1.0.0 | ripgrep 16.0.0 | Against the best other |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| small | `-n 1p`, one line | 0.28 ms, 1.1 MB | 0.84 ms, 2.4 MB | 0.58 ms, 2.8 MB | 0.87 ms, 3.4 MB | 0.41 ms, 1.4 MB | **0.25 ms**, 0.7 MB | 0.73 ms, 2.3 MB | 1.35 ms, 5.4 MB | – | – | 1.1x slower, toybox 0.8.15 |
| small | `-n 100,200p`, file | **0.31 ms**, 1.2 MB | 0.93 ms, 2.5 MB | 0.58 ms, 2.9 MB | 0.89 ms, 3.4 MB | 0.74 ms, 1.4 MB | 0.47 ms, 0.7 MB | 0.81 ms, 2.2 MB | 1.42 ms, 5.3 MB | – | – | 1.5x faster |
| small | `-n 100,200p`, pipe | **0.61 ms**, 1.2 MB | 0.97 ms, 2.5 MB | 0.69 ms, 2.7 MB | 0.99 ms, 3.4 MB | 0.90 ms, 1.3 MB | 0.75 ms, 0.7 MB | 0.85 ms, 2.3 MB | 1.63 ms, 5.3 MB | – | – | 1.1x faster |
| small | `s/^ *//`, pipe | **0.68 ms**, 1.6 MB | 1.25 ms, 2.5 MB | 0.94 ms, 3.3 MB | 1.92 ms, 4.4 MB | 1.28 ms, 1.4 MB | 1.54 ms, 0.7 MB | 1.08 ms, 2.2 MB | 2.25 ms, 5.7 MB | 1.72 ms, 3.8 MB | 1.80 ms, 5.2 MB | 1.4x faster |
| small | `s/[a-z]*_[0-9]*/X/g`, pipe | **0.67 ms**, 1.7 MB | 1.20 ms, 2.3 MB | 0.81 ms, 3.4 MB | 1.92 ms, 4.4 MB | 1.34 ms, 1.4 MB | 2.48 ms, 0.7 MB | 2.31 ms, 2.2 MB | 1.80 ms, 5.5 MB | 1.50 ms, 3.9 MB | 1.42 ms, 5.2 MB | 1.2x faster |
| small | `-E 's/fn ([a-z]+)_([0-9]+)/\2 \1/'`, pipe | **0.82 ms**, 1.7 MB | 1.39 ms, 2.4 MB | 1.11 ms, 3.3 MB | 1.95 ms, 4.3 MB | 1.26 ms, 1.4 MB | 2.07 ms, 0.7 MB | 1.58 ms, 2.2 MB | 2.03 ms, 5.5 MB | 1.57 ms, 3.8 MB | 1.50 ms, 5.2 MB | 1.4x faster |
| small | `-n '/^fn /,/^}/p'` | **0.47 ms**, 1.7 MB | 1.10 ms, 2.5 MB | 0.86 ms, 3.5 MB | 1.41 ms, 4.3 MB | 0.83 ms, 1.4 MB | 1.27 ms, 0.7 MB | 0.96 ms, 2.3 MB | 1.68 ms, 5.5 MB | – | – | 1.8x faster |
| small | `-i s/line/line/`, one file | 0.47 ms, 1.4 MB | 1.15 ms, 2.6 MB | 0.78 ms, 2.8 MB | 1.52 ms, 4.4 MB | 0.55 ms, 1.6 MB | **0.44 ms**, 0.7 MB | 0.96 ms, 2.2 MB | 1.68 ms, 5.6 MB | 1.02 ms, 3.8 MB | – | 1.1x slower, toybox 0.8.15 |
| small | `-i s/text/text/`, 20 files | **1.53 ms**, 1.4 MB | 2.44 ms, 2.5 MB | 1.79 ms, 2.8 MB | 2.82 ms, 4.4 MB | 2.06 ms, 1.6 MB | 6.86 ms, 0.7 MB | 2.15 ms, 2.3 MB | 3.25 ms, 5.5 MB | 2.27 ms, 3.7 MB | – | 1.2x faster |
| 1 MB | `-n` with 41 lines by number | **0.95 ms**, 2.1 MB | 1.88 ms, 2.5 MB | 1.03 ms, 3.3 MB | 1.49 ms, 4.4 MB | 4.16 ms, 1.4 MB | 2.87 ms, 0.7 MB | 1.81 ms, 2.3 MB | 3.65 ms, 5.5 MB | – | – | 1.1x faster |
| 1 MB | `s/error/fault/g` | **1.17 ms**, 2.4 MB | 5.52 ms, 2.5 MB | 1.30 ms, 3.4 MB | 4.38 ms, 5.2 MB | 8.97 ms, 1.6 MB | 18 ms, 0.7 MB | 6.21 ms, 2.3 MB | 6.92 ms, 5.8 MB | 8.25 ms, 3.9 MB | 3.96 ms, 6.0 MB | 1.1x faster |
| 1 MB | `s/[a-z]*_[0-9]*/X/g` | **1.74 ms**, 3.5 MB | 4.60 ms, 2.5 MB | 1.90 ms, 4.7 MB | 7.51 ms, 5.2 MB | 9.62 ms, 1.4 MB | 20 ms, 0.7 MB | 20 ms, 2.3 MB | 5.81 ms, 5.7 MB | 7.95 ms, 4.0 MB | 3.55 ms, 6.1 MB | 1.1x faster |
| 1 MB | `s/;$//` | **1.54 ms**, 3.0 MB | 4.33 ms, 2.5 MB | 3.60 ms, 4.5 MB | 2.87 ms, 5.2 MB | 7.79 ms, 1.6 MB | 16 ms, 0.7 MB | 3.87 ms, 2.3 MB | 8.06 ms, 5.9 MB | 9.45 ms, 3.9 MB | 5.35 ms, 6.0 MB | 1.9x faster |
| 1 MB | `s/error/fault/g`, all on one line | 1.46 ms, 3.2 MB | 4.81 ms, 5.5 MB | **1.38 ms**, 3.9 MB | 2.25 ms, 6.5 MB | 23 ms, 3.6 MB | 9.64 ms, 2.7 MB | 5.24 ms, 5.3 MB | 3.39 ms, 7.7 MB | 2.38 ms, 5.8 MB | 2.73 ms, 8.4 MB | 1.1x slower, bsed 0.0.22 |
| 1 MB | `-E 's/fn ([a-z]+)_([0-9]+)/\2 \1/'` | **2.65 ms**, 3.5 MB | 5.19 ms, 2.5 MB | 4.46 ms, 4.5 MB | 6.44 ms, 5.2 MB | 7.65 ms, 1.6 MB | 17 ms, 0.7 MB | 9.35 ms, 2.3 MB | 6.93 ms, 5.8 MB | 8.06 ms, 3.9 MB | 3.74 ms, 6.1 MB | 1.4x faster |
| 1 MB | `/foo$/d` | **1.52 ms**, 3.5 MB | 3.59 ms, 2.5 MB | 1.60 ms, 4.7 MB | 2.42 ms, 5.2 MB | 6.48 ms, 1.4 MB | 17 ms, 0.7 MB | 4.08 ms, 2.3 MB | 4.26 ms, 5.6 MB | – | 2.72 ms, 6.1 MB | level |
| 1 MB | `-n '/^fn error/,/^}/p'` | **1.16 ms**, 2.5 MB | 2.69 ms, 2.6 MB | 2.29 ms, 4.1 MB | 2.32 ms, 5.2 MB | 5.03 ms, 1.6 MB | 8.56 ms, 0.7 MB | 2.76 ms, 2.3 MB | 3.68 ms, 5.6 MB | – | – | 2.0x faster |
| 1 MB | `-n /config.*user/p`, pipe | **1.23 ms**, 1.6 MB | 3.86 ms, 2.6 MB | 6.71 ms, 3.6 MB | 6.91 ms, 4.6 MB | 6.77 ms, 1.6 MB | 14 ms, 0.7 MB | 5.34 ms, 2.4 MB | 4.04 ms, 5.6 MB | – | 2.18 ms, 5.5 MB | 1.8x faster |
| 1 MB | `s/error/fault/g`, pipe | **0.97 ms**, 1.5 MB | 5.43 ms, 2.5 MB | 1.10 ms, 3.2 MB | 4.88 ms, 4.5 MB | 8.82 ms, 1.6 MB | 17 ms, 0.7 MB | 6.00 ms, 2.3 MB | 6.46 ms, 5.8 MB | 7.81 ms, 3.9 MB | 3.54 ms, 5.2 MB | 1.1x faster |
| 100 MB | `-n` with 41 lines by number | 5.06 ms, 2.7 MB | 74 ms, 2.5 MB | **4.98 ms**, 3.3 MB | 49 ms, 99 MB | 316 ms, 1.6 MB | 215 ms, 0.7 MB | 77 ms, 2.2 MB | 194 ms, 5.4 MB | – | – | level |
| 100 MB | `s/error/fault/g` | **14 ms**, 2.9 MB | 406 ms, 2.5 MB | 14 ms, 3.3 MB | 268 ms, 100 MB | 822 ms, 1.6 MB | 1.8 s, 0.7 MB | 494 ms, 2.3 MB | 498 ms, 5.7 MB | 710 ms, 3.8 MB | 243 ms, 101 MB | level |
| 100 MB | `s/[a-z]*_[0-9]*/X/g` | **30 ms**, 5.1 MB | 321 ms, 2.5 MB | 38 ms, 4.7 MB | 579 ms, 100 MB | 876 ms, 1.6 MB | 2.0 s, 0.7 MB | 1.9 s, 2.3 MB | 371 ms, 5.7 MB | 657 ms, 3.9 MB | 202 ms, 101 MB | level |
| 100 MB | `s/;$//` | **31 ms**, 4.6 MB | 296 ms, 2.3 MB | 228 ms, 4.5 MB | 132 ms, 100 MB | 706 ms, 1.6 MB | 1.5 s, 0.7 MB | 267 ms, 2.3 MB | 596 ms, 5.7 MB | 793 ms, 3.8 MB | 373 ms, 101 MB | 4.2x faster |
| 100 MB | `s/error/fault/g`, all on one line | **15 ms**, 3.5 MB | 412 ms, 289 MB | 67 ms, 130 MB | 84 ms, 195 MB | – | 993 ms, 191 MB | 493 ms, 289 MB | 145 ms, 196 MB | 169 ms, 195 MB | 196 ms, 299 MB | 4.4x faster |
| 100 MB | `-E 's/fn ([a-z]+)_([0-9]+)/\2 \1/'` | **131 ms**, 5.1 MB | 410 ms, 2.4 MB | 322 ms, 4.4 MB | 532 ms, 100 MB | 730 ms, 1.6 MB | 1.7 s, 0.7 MB | 878 ms, 2.2 MB | 537 ms, 5.8 MB | 727 ms, 3.9 MB | 238 ms, 101 MB | 1.8x faster |
| 100 MB | `/foo$/d` | **16 ms**, 5.0 MB | 245 ms, 2.4 MB | 17 ms, 4.6 MB | 102 ms, 100 MB | 614 ms, 1.6 MB | 1.7 s, 0.7 MB | 311 ms, 2.3 MB | 265 ms, 5.6 MB | – | 138 ms, 101 MB | level |
| 100 MB | `-n '/^fn error/,/^}/p'` | **8.64 ms**, 3.2 MB | 157 ms, 2.6 MB | 113 ms, 4.4 MB | 83 ms, 100 MB | 453 ms, 1.6 MB | 861 ms, 0.7 MB | 172 ms, 2.3 MB | 214 ms, 5.6 MB | – | – | 9.6x faster |
| 100 MB | `-n /config.*user/p`, pipe | **41 ms**, 1.6 MB | 285 ms, 2.6 MB | 661 ms, 3.7 MB | 567 ms, 4.6 MB | 659 ms, 1.6 MB | 1.4 s, 0.7 MB | 460 ms, 2.4 MB | 262 ms, 5.7 MB | – | 63 ms, 5.5 MB | 1.5x faster |
| 100 MB | `s/error/fault/g`, pipe | **28 ms**, 1.5 MB | 456 ms, 2.4 MB | 35 ms, 3.3 MB | 371 ms, 4.4 MB | 868 ms, 1.6 MB | 1.8 s, 0.7 MB | 541 ms, 2.3 MB | 531 ms, 5.7 MB | 741 ms, 3.8 MB | 253 ms, 5.2 MB | 1.3x faster |
| 1 GB | `-n` with 41 lines by number | 37 ms, 2.7 MB | 792 ms, 2.3 MB | **31 ms**, 3.3 MB | 468 ms, 957 MB | 3.4 s, 1.6 MB | 2.3 s, 0.7 MB | 844 ms, 2.2 MB | 2.0 s, 5.3 MB | – | – | 1.2x slower, bsed 0.0.22 |
| 1 GB | `s/error/fault/g` | **109 ms**, 2.9 MB | 4.1 s, 2.3 MB | 112 ms, 3.2 MB | 2.7 s, 958 MB | 8.3 s, 1.6 MB | 18.3 s, 0.7 MB | 5.0 s, 2.2 MB | 4.9 s, 5.8 MB | 6.9 s, 3.8 MB | 2.4 s, 959 MB | level |
| 1 GB | `s/[a-z]*_[0-9]*/X/g` | **259 ms**, 5.1 MB | 3.1 s, 2.4 MB | 290 ms, 4.7 MB | 5.8 s, 958 MB | 8.7 s, 1.6 MB | 19.4 s, 0.7 MB | 19.2 s, 2.2 MB | 3.6 s, 5.8 MB | 6.6 s, 3.9 MB | 2.0 s, 959 MB | 1.1x faster |
| 1 GB | `s/;$//` | **302 ms**, 4.6 MB | 3.0 s, 2.4 MB | 2.2 s, 4.4 MB | 1.3 s, 958 MB | 7.1 s, 1.6 MB | 15.5 s, 0.7 MB | 2.7 s, 2.3 MB | 6.1 s, 5.8 MB | 8.3 s, 3.8 MB | 3.8 s, 959 MB | 4.3x faster |
| 1 GB | `s/error/fault/g`, all on one line | **126 ms**, 3.5 MB | 4.5 s, 2.9 GB | 473 ms, 988 MB | 655 ms, 1.9 GB | – | 9.2 s, 1.9 GB | 5.0 s, 2.9 GB | 1.5 s, 1.9 GB | 1.3 s, 1.9 GB | 1.6 s, 2.5 GB | 3.8x faster |

## A second set

Other sizes, words and line lengths. It is never looked at while making bed faster, so it shows whether the gains hold elsewhere.

| Input | Call | bed | GNU sed 4.9 | bsed 0.0.22 | uutils 0.3.0 | BusyBox 1.36.1 | toybox 0.8.15 | FreeBSD's sed | Perl 5.40 | sd 1.0.0 | ripgrep 16.0.0 | Against the best other |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| small | `-n 1p`, one line | 0.35 ms, 1.1 MB | 0.91 ms, 2.3 MB | 0.64 ms, 2.7 MB | 0.94 ms, 3.5 MB | 0.47 ms, 1.4 MB | **0.29 ms**, 0.7 MB | 0.80 ms, 2.3 MB | 1.43 ms, 5.3 MB | – | – | 1.2x slower, toybox 0.8.15 |
| small | `-n 100,200p`, file | **0.32 ms**, 1.2 MB | 0.92 ms, 2.5 MB | 0.64 ms, 2.7 MB | 0.92 ms, 3.4 MB | 0.59 ms, 1.4 MB | 0.43 ms, 0.7 MB | 0.82 ms, 2.2 MB | 1.44 ms, 5.3 MB | – | – | 1.3x faster |
| small | `-n 100,200p`, pipe | 0.41 ms, 1.2 MB | 0.88 ms, 2.4 MB | 0.58 ms, 2.8 MB | 0.91 ms, 3.5 MB | 0.53 ms, 1.3 MB | **0.41 ms**, 0.7 MB | 0.75 ms, 2.2 MB | 1.46 ms, 5.3 MB | – | – | level |
| small | `s/^ *//`, pipe | **0.46 ms**, 1.6 MB | 0.99 ms, 2.3 MB | 0.76 ms, 3.2 MB | 1.51 ms, 4.5 MB | 0.69 ms, 1.4 MB | 0.63 ms, 0.7 MB | 0.86 ms, 2.2 MB | 1.69 ms, 5.6 MB | 1.20 ms, 3.8 MB | 1.39 ms, 5.2 MB | 1.4x faster |
| small | `s/[a-z]*_[0-9]*/X/g`, pipe | **0.51 ms**, 1.6 MB | 1.02 ms, 2.4 MB | 0.73 ms, 3.3 MB | 1.56 ms, 4.4 MB | 0.76 ms, 1.4 MB | 1.28 ms, 0.7 MB | 1.52 ms, 2.3 MB | 1.55 ms, 5.5 MB | 1.15 ms, 3.9 MB | 1.27 ms, 5.2 MB | 1.4x faster |
| small | `-E 's/fn ([a-z]+)_([0-9]+)/\2 \1/'`, pipe | **0.67 ms**, 1.6 MB | 1.28 ms, 2.3 MB | 1.02 ms, 3.3 MB | 1.83 ms, 4.3 MB | 0.80 ms, 1.4 MB | 1.12 ms, 0.7 MB | 1.20 ms, 2.3 MB | 1.95 ms, 5.6 MB | 1.31 ms, 3.7 MB | 1.49 ms, 5.2 MB | 1.2x faster |
| small | `-n '/^fn /,/^}/p'` | **0.42 ms**, 1.6 MB | 0.97 ms, 2.5 MB | 0.73 ms, 3.2 MB | 1.32 ms, 4.5 MB | 0.60 ms, 1.4 MB | 0.69 ms, 0.7 MB | 0.83 ms, 2.3 MB | 1.43 ms, 5.5 MB | – | – | 1.4x faster |
| small | `-i s/line/line/`, one file | 0.52 ms, 1.4 MB | 1.19 ms, 2.6 MB | 0.81 ms, 2.8 MB | 1.59 ms, 4.4 MB | 0.62 ms, 1.6 MB | **0.48 ms**, 0.7 MB | 1.00 ms, 2.3 MB | 1.72 ms, 5.5 MB | 1.10 ms, 3.7 MB | – | 1.1x slower, toybox 0.8.15 |
| small | `-i s/text/text/`, 20 files | **2.53 ms**, 1.4 MB | 3.69 ms, 2.6 MB | 2.77 ms, 2.8 MB | 3.73 ms, 4.5 MB | 2.79 ms, 1.6 MB | 7.95 ms, 0.7 MB | 2.98 ms, 2.3 MB | 4.41 ms, 5.6 MB | 3.44 ms, 3.8 MB | – | level |
| 2.6 MB | `-n` with 41 lines by number | **1.16 ms**, 2.2 MB | 3.12 ms, 2.5 MB | 1.23 ms, 3.3 MB | 2.34 ms, 5.8 MB | 9.00 ms, 1.4 MB | 6.55 ms, 0.7 MB | 3.17 ms, 2.3 MB | 2.93 ms, 5.5 MB | – | – | level |
| 2.6 MB | `s/error/fault/g` | **1.40 ms**, 2.4 MB | 9.09 ms, 2.5 MB | 1.56 ms, 3.3 MB | 6.19 ms, 6.7 MB | 19 ms, 1.6 MB | 43 ms, 0.7 MB | 13 ms, 2.3 MB | 10 ms, 5.5 MB | 16 ms, 3.9 MB | 5.57 ms, 7.5 MB | 1.1x faster |
| 2.6 MB | `s/[a-z]*_[0-9]*/X/g` | 2.63 ms, 4.6 MB | 8.07 ms, 2.5 MB | **2.21 ms**, 4.7 MB | 14 ms, 6.7 MB | 23 ms, 1.6 MB | 47 ms, 0.7 MB | 53 ms, 2.3 MB | 11 ms, 5.8 MB | 17 ms, 4.0 MB | 6.17 ms, 7.6 MB | 1.2x slower, bsed 0.0.22 |
| 2.6 MB | `s/;$//` | **2.51 ms**, 3.6 MB | 11 ms, 2.5 MB | 7.28 ms, 4.5 MB | 5.01 ms, 6.7 MB | 18 ms, 1.6 MB | 40 ms, 0.7 MB | 7.78 ms, 2.3 MB | 16 ms, 5.9 MB | 20 ms, 3.9 MB | 10 ms, 7.5 MB | 2.0x faster |
| 2.6 MB | `s/error/fault/g`, all on one line | **1.40 ms**, 2.4 MB | 7.21 ms, 7.5 MB | 2.32 ms, 5.3 MB | 2.11 ms, 6.7 MB | 12 ms, 4.1 MB | 23 ms, 3.2 MB | 11 ms, 7.3 MB | 4.89 ms, 8.3 MB | 3.52 ms, 6.3 MB | 2.00 ms, 7.5 MB | 1.4x faster |
| 2.6 MB | `-E 's/fn ([a-z]+)_([0-9]+)/\2 \1/'` | **4.81 ms**, 4.6 MB | 9.97 ms, 2.5 MB | 8.10 ms, 4.5 MB | 15 ms, 6.7 MB | 17 ms, 1.6 MB | 46 ms, 0.7 MB | 15 ms, 2.3 MB | 16 ms, 5.8 MB | 17 ms, 3.9 MB | 8.29 ms, 7.6 MB | 1.7x faster |
| 2.6 MB | `/foo$/d` | 2.56 ms, 4.4 MB | 6.96 ms, 2.5 MB | **2.34 ms**, 4.7 MB | 4.17 ms, 6.7 MB | 14 ms, 1.6 MB | 44 ms, 0.7 MB | 8.89 ms, 2.3 MB | 8.42 ms, 5.6 MB | – | 5.47 ms, 7.6 MB | 1.1x slower, bsed 0.0.22 |
| 2.6 MB | `-n '/^fn error/,/^}/p'` | **1.66 ms**, 2.6 MB | 5.70 ms, 2.5 MB | 4.17 ms, 4.0 MB | 4.06 ms, 6.7 MB | 13 ms, 1.6 MB | 21 ms, 0.5 MB | 6.34 ms, 2.3 MB | 7.28 ms, 5.6 MB | – | – | 2.4x faster |
| 2.6 MB | `-n /config.*user/p`, pipe | 7.65 ms, 1.6 MB | 7.03 ms, 2.5 MB | **2.52 ms**, 3.5 MB | 15 ms, 4.7 MB | 16 ms, 1.6 MB | 34 ms, 0.5 MB | 9.57 ms, 2.3 MB | 7.73 ms, 5.6 MB | – | 3.97 ms, 5.5 MB | 3.0x slower, bsed 0.0.22 |
| 2.6 MB | `s/error/fault/g`, pipe | **2.02 ms**, 1.5 MB | 11 ms, 2.5 MB | 2.18 ms, 3.1 MB | 9.20 ms, 4.4 MB | 22 ms, 1.6 MB | 44 ms, 0.7 MB | 15 ms, 2.3 MB | 11 ms, 5.6 MB | 18 ms, 3.9 MB | 5.80 ms, 5.2 MB | 1.1x faster |
| 61 MB | `-n` with 41 lines by number | 3.60 ms, 2.2 MB | 51 ms, 2.4 MB | **3.42 ms**, 3.3 MB | 31 ms, 61 MB | 205 ms, 1.6 MB | 140 ms, 0.7 MB | 44 ms, 2.3 MB | 85 ms, 5.5 MB | – | – | level |
| 61 MB | `s/error/fault/g` | 6.78 ms, 2.4 MB | 178 ms, 2.4 MB | **6.36 ms**, 3.3 MB | 107 ms, 62 MB | 446 ms, 1.6 MB | 980 ms, 0.7 MB | 265 ms, 2.3 MB | 207 ms, 5.6 MB | 344 ms, 3.8 MB | 101 ms, 63 MB | level |
| 61 MB | `s/[a-z]*_[0-9]*/X/g` | 18 ms, 4.6 MB | 164 ms, 2.4 MB | **18 ms**, 4.7 MB | 311 ms, 62 MB | 568 ms, 1.6 MB | 1.2 s, 0.7 MB | 1.3 s, 2.3 MB | 210 ms, 5.8 MB | 350 ms, 4.0 MB | 107 ms, 63 MB | level |
| 61 MB | `s/;$//` | **19 ms**, 3.6 MB | 170 ms, 2.5 MB | 122 ms, 4.4 MB | 72 ms, 62 MB | 433 ms, 1.6 MB | 873 ms, 0.7 MB | 149 ms, 2.3 MB | 341 ms, 5.8 MB | 467 ms, 3.9 MB | 204 ms, 63 MB | 3.7x faster |
| 61 MB | `s/error/fault/g`, all on one line | **7.99 ms**, 2.4 MB | 129 ms, 119 MB | 40 ms, 93 MB | 8.05 ms, 62 MB | 276 ms, 60 MB | 533 ms, 59 MB | 199 ms, 119 MB | 57 ms, 64 MB | 56 ms, 62 MB | 12 ms, 63 MB | level |
| 61 MB | `-E 's/fn ([a-z]+)_([0-9]+)/\2 \1/'` | **71 ms**, 4.6 MB | 191 ms, 2.4 MB | 162 ms, 4.4 MB | 259 ms, 62 MB | 358 ms, 1.6 MB | 1.0 s, 0.7 MB | 344 ms, 2.3 MB | 324 ms, 5.9 MB | 364 ms, 3.8 MB | 128 ms, 63 MB | 1.8x faster |
| 61 MB | `/foo$/d` | **9.96 ms**, 4.4 MB | 111 ms, 2.4 MB | 10 ms, 4.7 MB | 57 ms, 62 MB | 300 ms, 1.6 MB | 941 ms, 0.7 MB | 134 ms, 2.3 MB | 135 ms, 5.6 MB | – | 68 ms, 63 MB | level |
| 61 MB | `-n '/^fn error/,/^}/p'` | **6.51 ms**, 2.6 MB | 77 ms, 2.4 MB | 59 ms, 3.8 MB | 42 ms, 62 MB | 238 ms, 1.6 MB | 457 ms, 0.5 MB | 85 ms, 2.3 MB | 103 ms, 5.4 MB | – | – | 6.5x faster |
| 61 MB | `-n /config.*user/p`, pipe | 71 ms, 1.6 MB | 102 ms, 2.5 MB | 44 ms, 3.4 MB | 273 ms, 4.6 MB | 305 ms, 1.6 MB | 712 ms, 0.5 MB | 163 ms, 2.3 MB | 113 ms, 5.6 MB | – | **22 ms**, 5.5 MB | 3.2x slower, ripgrep 16.0.0 |
| 61 MB | `s/error/fault/g`, pipe | 22 ms, 1.5 MB | 205 ms, 2.4 MB | **21 ms**, 3.2 MB | 158 ms, 4.3 MB | 474 ms, 1.6 MB | 975 ms, 0.7 MB | 296 ms, 2.3 MB | 193 ms, 5.5 MB | 344 ms, 3.7 MB | 90 ms, 5.2 MB | level |

## Against whom

"Other answer" means that the output differs from GNU sed 4.9's, so that time doesn't count. A dash means that the program can't do it, or would need more than a minute for one call. Perl, sd and ripgrep don't speak sed, so they do the same work in their own words. A missing newline at the very end is forgiven.

GNU sed 4.9 is Debian 13's. bsed is Anomaly's, from which bed is made, built from the source of Blood 0.0.22. It works on bytes, while bed treats UTF-8 text as GNU sed does. uutils is the rewrite in Rust. BusyBox is Ubuntu's static build, toybox the static one from its site. FreeBSD's sed was built for Linux. Perl is Debian's.

Left out: sad and ruplacer, which ask or print a difference instead of editing a stream, and rewrites that are only a few hundred lines.

Size of the program: bed 1.4 MB, GNU sed 4.9 1.1 MB, bsed 0.0.22 1.4 MB, uutils 0.3.0 3.2 MB, BusyBox 1.36.1 2.1 MB, toybox 0.8.15 0.8 MB, FreeBSD's sed 0.2 MB, Perl 5.40 4.1 MB, sd 1.0.0 2.4 MB, ripgrep 16.0.0 5.2 MB. The sizes include the libraries that only this program brings along, not the C library.

## How it was measured

On a virtual machine with 16 cores of an AMD EPYC and 32 GB of memory, in a Debian 13 image. The machine was quiet: other guests took less than a thousandth of its time. All programs take turns on a test, so a slow moment hits all of them. The time is the median, the memory the peak of the process. Input comes from memory and output goes to `/dev/null`. The input is made up; `test/climb.py` makes it.

Everything ran twice, and the tables show the mean of the two medians. Between the two runs the lead over the best other moved by 5% in a typical row, and by more than 27% in one row of ten. "Tied" (level in the table) means that the lead is under 5% in one of the runs, or that the two runs disagree about who leads.

## Running the current benchmarks

The current runner adds global capture replacement and a pipe filter that finds matches in both input sets. It uses grep, mawk and gawk from `/usr/bin` when available.

The tables above predate these additions. New runs check the final newline too. Each JSON row retains individual times in milliseconds, peak RSS in MiB from a separate run, the arguments and input mode, exit codes and output hashes. A `!` marks a mismatch and excludes that result from the ranking.

Use `sed` for the build under test. Add `sed-base` for an earlier build and `sed-compat` for the compatibility build. Both are excluded from the rival ranking. The runner checks stderr and writes stdout to temporary files even during timing. It prefers `/dev/shm` and falls back to the system temporary directory. Allow enough space for the largest output. It checks status and output length again on each run.

Zero peak RSS means the measurement is unavailable. The JSON retains the raw zero. The memory ratio uses the lowest positive peak among matching rivals and is null if either side lacks a positive measurement.

Put the programs in a folder and run

```sh
cc -O2 -static -o BIN/peak test/peak.c
uv run --no-project python test/climb.py BIN DATA OUT.json --tier tiny,mid,large,huge
uv run --no-project python test/climb.py BIN DATA SECOND.json --set second --tier tiny,mid,large
```

`BIN` holds `sed`, which is bed, and the rivals under the names in `test/climb.py`, `DATA` is a folder for about 6 GB of input.
