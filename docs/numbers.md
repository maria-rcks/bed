# All the numbers

Fastest in 58 of 63 tests, tied in 4, behind in 1. That counts both tables below, always against the best of all the others. bed takes the least memory of all in 5 of 63 tests.

Each cell is the median time and the peak memory. The best time of a test is bold.

| Input | Call | bed | GNU sed 4.9 | uutils 0.3.0 | BusyBox 1.36.1 | toybox 0.8.15 | FreeBSD's sed | Perl 5.40 | sd 1.0.0 | ripgrep 16.0.0 | Against the best other |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| small | `-n 1p`, one line | 0.32 ms, 1.1 MB | 0.99 ms, 2.3 MB | 1.03 ms, 3.3 MB | 0.49 ms, 1.4 MB | **0.30 ms**, 0.4 MB | 0.87 ms, 2.1 MB | 1.56 ms, 5.1 MB | – | – | level |
| small | `-n 100,200p`, file | **0.29 ms**, 1.2 MB | 0.94 ms, 2.3 MB | 0.94 ms, 3.5 MB | 0.72 ms, 1.4 MB | 0.47 ms, 0.4 MB | 0.83 ms, 2.2 MB | 1.41 ms, 5.2 MB | – | – | 1.6x faster |
| small | `-n 100,200p`, pipe | **0.57 ms**, 1.2 MB | 0.95 ms, 2.3 MB | 1.02 ms, 3.5 MB | 0.91 ms, 1.3 MB | 0.75 ms, 0.4 MB | 0.86 ms, 2.1 MB | 1.56 ms, 5.1 MB | – | – | 1.3x faster |
| small | `s/^ *//`, pipe | **0.70 ms**, 1.5 MB | 1.27 ms, 2.3 MB | 2.00 ms, 4.5 MB | 1.33 ms, 1.4 MB | 1.58 ms, 0.4 MB | 1.09 ms, 2.1 MB | 2.23 ms, 5.4 MB | 1.81 ms, 3.8 MB | 2.01 ms, 4.3 MB | 1.6x faster |
| small | `s/[a-z]*_[0-9]*/X/g`, pipe | **0.76 ms**, 1.6 MB | 1.40 ms, 2.3 MB | 2.36 ms, 4.4 MB | 1.54 ms, 1.4 MB | 3.02 ms, 0.4 MB | 2.89 ms, 2.2 MB | 2.13 ms, 5.3 MB | 1.88 ms, 3.9 MB | 1.92 ms, 4.3 MB | 1.8x faster |
| small | `-E 's/fn ([a-z]+)_([0-9]+)/\2 \1/'`, pipe | **0.80 ms**, 1.6 MB | 1.30 ms, 2.3 MB | 2.00 ms, 4.3 MB | 1.27 ms, 1.4 MB | 1.93 ms, 0.4 MB | 1.50 ms, 2.2 MB | 1.95 ms, 5.4 MB | 1.55 ms, 3.8 MB | 1.68 ms, 4.3 MB | 1.6x faster |
| small | `-n '/^fn /,/^}/p'` | **0.45 ms**, 1.6 MB | 1.13 ms, 2.2 MB | 1.52 ms, 4.4 MB | 0.85 ms, 1.4 MB | 1.22 ms, 0.4 MB | 0.95 ms, 2.2 MB | 1.71 ms, 5.2 MB | – | – | 1.9x faster |
| small | `-i s/line/line/`, one file | **0.38 ms**, 1.4 MB | 1.00 ms, 2.4 MB | 1.48 ms, 4.4 MB | 0.53 ms, 1.6 MB | 0.38 ms, 0.4 MB | 0.82 ms, 2.1 MB | 1.54 ms, 5.3 MB | 0.97 ms, 3.7 MB | – | level |
| small | `-i s/text/text/`, 20 files | **1.38 ms**, 1.4 MB | 2.44 ms, 2.4 MB | 2.95 ms, 4.4 MB | 1.99 ms, 1.6 MB | 6.68 ms, 0.4 MB | 2.14 ms, 2.1 MB | 3.29 ms, 5.3 MB | 2.34 ms, 3.7 MB | – | 1.4x faster |
| 1 MB | `-n` with 41 lines by number | **0.72 ms**, 1.4 MB | 2.00 ms, 2.3 MB | 1.72 ms, 4.3 MB | 4.27 ms, 1.4 MB | 2.99 ms, 0.4 MB | 1.95 ms, 2.2 MB | 3.76 ms, 5.4 MB | – | – | 2.4x faster |
| 1 MB | `s/error/fault/g` | **0.99 ms**, 1.5 MB | 5.76 ms, 2.3 MB | 4.70 ms, 5.2 MB | 9.26 ms, 1.6 MB | 18 ms, 0.4 MB | 6.43 ms, 2.2 MB | 6.95 ms, 5.6 MB | 8.10 ms, 3.8 MB | 4.45 ms, 5.0 MB | 4.5x faster |
| 1 MB | `s/[a-z]*_[0-9]*/X/g` | **1.49 ms**, 1.9 MB | 4.88 ms, 2.3 MB | 9.18 ms, 5.2 MB | 10 ms, 1.4 MB | 21 ms, 0.4 MB | 21 ms, 2.2 MB | 6.35 ms, 5.6 MB | 8.63 ms, 3.9 MB | 4.24 ms, 5.3 MB | 2.8x faster |
| 1 MB | `s/;$//` | **1.48 ms**, 1.7 MB | 5.39 ms, 2.3 MB | 3.74 ms, 5.2 MB | 10 ms, 1.6 MB | 21 ms, 0.4 MB | 5.06 ms, 2.2 MB | 11 ms, 5.7 MB | 10 ms, 3.8 MB | 6.77 ms, 5.2 MB | 2.5x faster |
| 1 MB | `s/error/fault/g`, all on one line | **1.20 ms**, 1.7 MB | 6.16 ms, 5.3 MB | 3.00 ms, 6.4 MB | 29 ms, 3.6 MB | 13 ms, 2.4 MB | 6.61 ms, 5.2 MB | 4.26 ms, 7.5 MB | 3.25 ms, 5.8 MB | 3.75 ms, 7.4 MB | 2.5x faster |
| 1 MB | `-E 's/fn ([a-z]+)_([0-9]+)/\2 \1/'` | **2.77 ms**, 1.9 MB | 6.76 ms, 2.3 MB | 7.53 ms, 5.2 MB | 9.90 ms, 1.6 MB | 21 ms, 0.4 MB | 13 ms, 2.2 MB | 8.85 ms, 5.6 MB | 9.14 ms, 3.8 MB | 4.81 ms, 5.2 MB | 1.7x faster |
| 1 MB | `/foo$/d` | **1.29 ms**, 1.9 MB | 4.29 ms, 2.3 MB | 3.18 ms, 5.2 MB | 8.21 ms, 1.4 MB | 22 ms, 0.4 MB | 5.40 ms, 2.2 MB | 5.28 ms, 5.4 MB | – | 3.51 ms, 5.1 MB | 2.5x faster |
| 1 MB | `-n '/^fn error/,/^}/p'` | **1.09 ms**, 1.6 MB | 3.05 ms, 2.5 MB | 2.96 ms, 5.3 MB | 6.46 ms, 1.6 MB | 12 ms, 0.4 MB | 3.47 ms, 2.2 MB | 4.15 ms, 5.4 MB | – | – | 2.7x faster |
| 1 MB | `-n /config.*user/p`, pipe | **1.34 ms**, 1.5 MB | 4.46 ms, 2.4 MB | 7.61 ms, 4.6 MB | 7.42 ms, 1.6 MB | 14 ms, 0.4 MB | 5.96 ms, 2.3 MB | 4.53 ms, 5.4 MB | – | 2.77 ms, 4.6 MB | 2.1x faster |
| 1 MB | `s/error/fault/g`, pipe | **1.21 ms**, 1.5 MB | 6.25 ms, 2.3 MB | 6.21 ms, 4.5 MB | 9.93 ms, 1.6 MB | 20 ms, 0.4 MB | 6.97 ms, 2.2 MB | 7.32 ms, 5.6 MB | 8.68 ms, 3.8 MB | 4.66 ms, 4.2 MB | 3.8x faster |
| 100 MB | `-n` with 41 lines by number | **6.26 ms**, 1.4 MB | 90 ms, 2.4 MB | 60 ms, 99 MB | 349 ms, 1.6 MB | 239 ms, 0.4 MB | 86 ms, 2.2 MB | 206 ms, 5.2 MB | – | – | 9.6x faster |
| 100 MB | `s/error/fault/g` | **17 ms**, 1.5 MB | 413 ms, 2.2 MB | 275 ms, 99 MB | 826 ms, 1.6 MB | 1.7 s, 0.4 MB | 491 ms, 2.1 MB | 462 ms, 5.4 MB | 650 ms, 3.8 MB | 244 ms, 99 MB | 14.5x faster |
| 100 MB | `s/[a-z]*_[0-9]*/X/g` | **26 ms**, 1.9 MB | 328 ms, 2.3 MB | 593 ms, 100 MB | 887 ms, 1.6 MB | 2.0 s, 0.4 MB | 1.9 s, 2.1 MB | 367 ms, 5.6 MB | 646 ms, 3.9 MB | 201 ms, 100 MB | 7.7x faster |
| 100 MB | `s/;$//` | **35 ms**, 1.7 MB | 307 ms, 2.3 MB | 148 ms, 99 MB | 724 ms, 1.6 MB | 1.6 s, 0.4 MB | 281 ms, 2.2 MB | 601 ms, 5.5 MB | 806 ms, 3.8 MB | 384 ms, 99 MB | 4.2x faster |
| 100 MB | `s/error/fault/g`, all on one line | **23 ms**, 1.7 MB | 520 ms, 289 MB | 87 ms, 195 MB | – | 988 ms, 191 MB | 404 ms, 288 MB | 183 ms, 196 MB | 403 ms, 194 MB | 184 ms, 297 MB | 3.8x faster |
| 100 MB | `-E 's/fn ([a-z]+)_([0-9]+)/\2 \1/'` | **143 ms**, 1.9 MB | 416 ms, 2.3 MB | 525 ms, 100 MB | 734 ms, 1.6 MB | 1.8 s, 0.4 MB | 878 ms, 2.1 MB | 514 ms, 5.6 MB | 708 ms, 3.8 MB | 249 ms, 100 MB | 1.7x faster |
| 100 MB | `/foo$/d` | **23 ms**, 1.9 MB | 249 ms, 2.3 MB | 113 ms, 100 MB | 628 ms, 1.6 MB | 1.8 s, 0.4 MB | 316 ms, 2.2 MB | 249 ms, 5.4 MB | – | 145 ms, 100 MB | 4.9x faster |
| 100 MB | `-n '/^fn error/,/^}/p'` | **8.56 ms**, 1.6 MB | 151 ms, 2.4 MB | 82 ms, 100 MB | 449 ms, 1.6 MB | 808 ms, 0.4 MB | 167 ms, 2.2 MB | 184 ms, 5.5 MB | – | – | 9.6x faster |
| 100 MB | `-n /config.*user/p`, pipe | **30 ms**, 1.5 MB | 278 ms, 2.4 MB | 543 ms, 4.6 MB | 621 ms, 1.6 MB | 1.3 s, 0.4 MB | 454 ms, 2.3 MB | 243 ms, 5.5 MB | – | 54 ms, 4.6 MB | 1.8x faster |
| 100 MB | `s/error/fault/g`, pipe | **29 ms**, 1.5 MB | 450 ms, 2.3 MB | 360 ms, 4.3 MB | 871 ms, 1.6 MB | 1.9 s, 0.4 MB | 530 ms, 2.2 MB | 483 ms, 5.5 MB | 707 ms, 3.8 MB | 241 ms, 4.2 MB | 8.4x faster |
| 1 GB | `-n` with 41 lines by number | **62 ms**, 1.4 MB | 784 ms, 2.3 MB | 507 ms, 957 MB | 3.3 s, 1.6 MB | 2.3 s, 0.4 MB | 862 ms, 2.1 MB | 1.8 s, 5.0 MB | – | – | 8.1x faster |
| 1 GB | `s/error/fault/g` | **151 ms**, 1.5 MB | 4.2 s, 2.2 MB | 2.8 s, 958 MB | 8.2 s, 1.6 MB | 17.5 s, 0.4 MB | 4.9 s, 2.2 MB | 4.7 s, 5.6 MB | 6.5 s, 3.7 MB | 2.4 s, 958 MB | 15.7x faster |
| 1 GB | `s/[a-z]*_[0-9]*/X/g` | **295 ms**, 1.9 MB | 3.2 s, 2.3 MB | 6.1 s, 958 MB | 9.7 s, 1.6 MB | 20.6 s, 0.4 MB | 19.7 s, 2.1 MB | 3.6 s, 5.6 MB | 6.3 s, 3.8 MB | 2.1 s, 958 MB | 7.2x faster |
| 1 GB | `s/;$//` | **341 ms**, 1.7 MB | 3.2 s, 2.3 MB | 1.5 s, 958 MB | 7.8 s, 1.6 MB | 17.1 s, 0.4 MB | 2.9 s, 2.1 MB | 6.6 s, 5.5 MB | 8.2 s, 3.8 MB | 4.1 s, 958 MB | 4.3x faster |
| 1 GB | `s/error/fault/g`, all on one line | **146 ms**, 1.7 MB | 3.9 s, 2.9 GB | 681 ms, 1.9 GB | – | 9.5 s, 1.9 GB | 4.5 s, 2.9 GB | 1.4 s, 1.9 GB | 1.3 s, 1.9 GB | 1.6 s, 2.5 GB | 4.7x faster |

## A second set

Other sizes, words and line lengths. It is never looked at while making bed faster, so it shows whether the gains hold elsewhere.

| Input | Call | bed | GNU sed 4.9 | uutils 0.3.0 | BusyBox 1.36.1 | toybox 0.8.15 | FreeBSD's sed | Perl 5.40 | sd 1.0.0 | ripgrep 16.0.0 | Against the best other |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| small | `-n 1p`, one line | 0.35 ms, 1.1 MB | 1.07 ms, 2.3 MB | 1.13 ms, 3.4 MB | 0.56 ms, 1.4 MB | **0.33 ms**, 0.4 MB | 0.92 ms, 2.2 MB | 1.65 ms, 5.1 MB | – | – | level |
| small | `-n 100,200p`, file | **0.35 ms**, 1.1 MB | 1.06 ms, 2.3 MB | 1.10 ms, 3.5 MB | 0.69 ms, 1.4 MB | 0.51 ms, 0.4 MB | 0.94 ms, 2.1 MB | 1.65 ms, 5.3 MB | – | – | 1.5x faster |
| small | `-n 100,200p`, pipe | **0.38 ms**, 1.1 MB | 0.98 ms, 2.3 MB | 1.01 ms, 3.4 MB | 0.64 ms, 1.3 MB | 0.47 ms, 0.4 MB | 0.84 ms, 2.1 MB | 1.56 ms, 5.1 MB | – | – | 1.2x faster |
| small | `s/^ *//`, pipe | **0.47 ms**, 1.4 MB | 1.15 ms, 2.3 MB | 1.76 ms, 4.4 MB | 0.80 ms, 1.4 MB | 0.73 ms, 0.4 MB | 0.97 ms, 2.2 MB | 1.83 ms, 5.3 MB | 1.33 ms, 3.7 MB | 1.67 ms, 4.3 MB | 1.6x faster |
| small | `s/[a-z]*_[0-9]*/X/g`, pipe | **0.50 ms**, 1.5 MB | 1.14 ms, 2.3 MB | 1.74 ms, 4.4 MB | 0.87 ms, 1.4 MB | 1.45 ms, 0.4 MB | 1.80 ms, 2.1 MB | 1.68 ms, 5.3 MB | 1.32 ms, 3.9 MB | 1.59 ms, 4.3 MB | 1.7x faster |
| small | `-E 's/fn ([a-z]+)_([0-9]+)/\2 \1/'`, pipe | **0.57 ms**, 1.5 MB | 1.13 ms, 2.3 MB | 1.78 ms, 4.4 MB | 0.76 ms, 1.4 MB | 0.94 ms, 0.4 MB | 1.08 ms, 2.2 MB | 1.72 ms, 5.3 MB | 1.28 ms, 3.8 MB | 1.57 ms, 4.3 MB | 1.3x faster |
| small | `-n '/^fn /,/^}/p'` | **0.40 ms**, 1.5 MB | 0.93 ms, 2.3 MB | 1.39 ms, 4.4 MB | 0.63 ms, 1.4 MB | 0.69 ms, 0.4 MB | 0.82 ms, 2.2 MB | 1.44 ms, 5.2 MB | – | – | 1.6x faster |
| small | `-i s/line/line/`, one file | 0.48 ms, 1.4 MB | 1.23 ms, 2.4 MB | 1.70 ms, 4.3 MB | 0.67 ms, 1.6 MB | **0.48 ms**, 0.4 MB | 1.03 ms, 2.2 MB | 1.79 ms, 5.4 MB | 1.17 ms, 3.8 MB | – | level |
| small | `-i s/text/text/`, 20 files | **1.80 ms**, 1.4 MB | 3.04 ms, 2.5 MB | 3.58 ms, 4.3 MB | 2.45 ms, 1.6 MB | 7.31 ms, 0.4 MB | 2.74 ms, 2.2 MB | 3.78 ms, 5.3 MB | 3.01 ms, 3.8 MB | – | 1.4x faster |
| 2.6 MB | `-n` with 41 lines by number | **0.93 ms**, 1.4 MB | 3.94 ms, 2.3 MB | 2.93 ms, 5.8 MB | 9.54 ms, 1.4 MB | 7.23 ms, 0.4 MB | 3.69 ms, 2.2 MB | 3.60 ms, 5.3 MB | – | – | 3.1x faster |
| 2.6 MB | `s/error/fault/g` | **1.47 ms**, 1.5 MB | 11 ms, 2.3 MB | 7.88 ms, 6.7 MB | 27 ms, 1.6 MB | 48 ms, 0.4 MB | 13 ms, 2.2 MB | 13 ms, 5.3 MB | 17 ms, 3.8 MB | 7.17 ms, 6.4 MB | 4.9x faster |
| 2.6 MB | `s/[a-z]*_[0-9]*/X/g` | **2.33 ms**, 1.9 MB | 8.70 ms, 2.3 MB | 18 ms, 6.7 MB | 26 ms, 1.6 MB | 50 ms, 0.4 MB | 60 ms, 2.2 MB | 13 ms, 5.6 MB | 17 ms, 3.9 MB | 7.91 ms, 6.7 MB | 3.4x faster |
| 2.6 MB | `s/;$//` | **2.23 ms**, 1.7 MB | 10 ms, 2.3 MB | 6.51 ms, 6.7 MB | 19 ms, 1.6 MB | 37 ms, 0.4 MB | 8.14 ms, 2.2 MB | 16 ms, 5.7 MB | 21 ms, 3.8 MB | 12 ms, 6.7 MB | 2.9x faster |
| 2.6 MB | `s/error/fault/g`, all on one line | **1.24 ms**, 1.5 MB | 7.62 ms, 7.3 MB | 2.73 ms, 6.7 MB | 15 ms, 4.1 MB | 28 ms, 2.9 MB | 12 ms, 7.2 MB | 5.25 ms, 8.0 MB | 4.84 ms, 6.2 MB | 2.65 ms, 6.4 MB | 2.1x faster |
| 2.6 MB | `-E 's/fn ([a-z]+)_([0-9]+)/\2 \1/'` | **4.46 ms**, 1.9 MB | 12 ms, 2.3 MB | 16 ms, 6.7 MB | 18 ms, 1.6 MB | 53 ms, 0.4 MB | 19 ms, 2.2 MB | 18 ms, 5.5 MB | 20 ms, 3.9 MB | 7.95 ms, 6.7 MB | 1.8x faster |
| 2.6 MB | `/foo$/d` | **1.88 ms**, 1.9 MB | 7.99 ms, 2.3 MB | 5.27 ms, 6.7 MB | 17 ms, 1.6 MB | 49 ms, 0.4 MB | 7.97 ms, 2.2 MB | 9.44 ms, 5.3 MB | – | 6.17 ms, 6.4 MB | 2.8x faster |
| 2.6 MB | `-n '/^fn error/,/^}/p'` | **1.61 ms**, 1.6 MB | 5.91 ms, 2.3 MB | 4.14 ms, 6.7 MB | 13 ms, 1.6 MB | 24 ms, 0.4 MB | 6.03 ms, 2.2 MB | 7.44 ms, 5.4 MB | – | – | 2.6x faster |
| 2.6 MB | `-n /config.*user/p`, pipe | **2.75 ms**, 1.5 MB | 7.69 ms, 2.3 MB | 16 ms, 4.6 MB | 18 ms, 1.6 MB | 42 ms, 0.4 MB | 10 ms, 2.2 MB | 8.46 ms, 5.4 MB | – | 3.85 ms, 4.6 MB | 1.4x faster |
| 2.6 MB | `s/error/fault/g`, pipe | **2.27 ms**, 1.5 MB | 11 ms, 2.3 MB | 10 ms, 4.4 MB | 25 ms, 1.6 MB | 48 ms, 0.4 MB | 15 ms, 2.2 MB | 12 ms, 5.4 MB | 19 ms, 3.8 MB | 7.20 ms, 4.2 MB | 3.2x faster |
| 61 MB | `-n` with 41 lines by number | **3.43 ms**, 1.4 MB | 44 ms, 2.3 MB | 28 ms, 61 MB | 194 ms, 1.6 MB | 143 ms, 0.4 MB | 52 ms, 2.1 MB | 90 ms, 5.2 MB | – | – | 8.2x faster |
| 61 MB | `s/error/fault/g` | **5.44 ms**, 1.5 MB | 172 ms, 2.3 MB | 110 ms, 62 MB | 425 ms, 1.6 MB | 923 ms, 0.4 MB | 267 ms, 2.1 MB | 165 ms, 5.3 MB | 303 ms, 3.8 MB | 84 ms, 62 MB | 15.5x faster |
| 61 MB | `s/[a-z]*_[0-9]*/X/g` | **16 ms**, 1.9 MB | 165 ms, 2.3 MB | 289 ms, 62 MB | 522 ms, 1.6 MB | 1.1 s, 0.4 MB | 1.2 s, 2.1 MB | 182 ms, 5.5 MB | 301 ms, 3.8 MB | 102 ms, 62 MB | 6.2x faster |
| 61 MB | `s/;$//` | **18 ms**, 1.7 MB | 161 ms, 2.3 MB | 69 ms, 62 MB | 399 ms, 1.6 MB | 817 ms, 0.4 MB | 139 ms, 2.2 MB | 306 ms, 5.6 MB | 390 ms, 3.7 MB | 189 ms, 62 MB | 3.9x faster |
| 61 MB | `s/error/fault/g`, all on one line | **9.25 ms**, 1.5 MB | 118 ms, 119 MB | 12 ms, 62 MB | 246 ms, 60 MB | 493 ms, 59 MB | 182 ms, 119 MB | 56 ms, 64 MB | 57 ms, 62 MB | 18 ms, 62 MB | 1.3x faster |
| 61 MB | `-E 's/fn ([a-z]+)_([0-9]+)/\2 \1/'` | **55 ms**, 1.9 MB | 192 ms, 2.3 MB | 250 ms, 62 MB | 358 ms, 1.6 MB | 968 ms, 0.4 MB | 307 ms, 2.1 MB | 295 ms, 5.6 MB | 339 ms, 3.8 MB | 118 ms, 62 MB | 2.1x faster |
| 61 MB | `/foo$/d` | **12 ms**, 2.0 MB | 116 ms, 2.3 MB | 53 ms, 62 MB | 295 ms, 1.6 MB | 961 ms, 0.4 MB | 144 ms, 2.2 MB | 132 ms, 5.5 MB | – | 74 ms, 62 MB | 4.3x faster |
| 61 MB | `-n '/^fn error/,/^}/p'` | **6.35 ms**, 1.6 MB | 84 ms, 2.3 MB | 43 ms, 62 MB | 233 ms, 1.6 MB | 450 ms, 0.4 MB | 90 ms, 2.1 MB | 92 ms, 5.3 MB | – | – | 6.7x faster |
| 61 MB | `-n /config.*user/p`, pipe | 43 ms, 1.5 MB | 124 ms, 2.3 MB | 260 ms, 4.5 MB | 296 ms, 1.6 MB | 697 ms, 0.4 MB | 165 ms, 2.2 MB | 108 ms, 5.2 MB | – | **19 ms**, 4.6 MB | 2.2x slower, ripgrep 16.0.0 |
| 61 MB | `s/error/fault/g`, pipe | **36 ms**, 1.5 MB | 194 ms, 2.3 MB | 152 ms, 4.3 MB | 435 ms, 1.6 MB | 897 ms, 0.4 MB | 276 ms, 2.1 MB | 173 ms, 5.3 MB | 303 ms, 3.7 MB | 86 ms, 4.2 MB | 2.4x faster |

## Against whom

"Other answer" means that the output differs from GNU sed 4.9's, so that time doesn't count. A dash means that the program can't do it, or would need more than a minute for one call. Perl, sd and ripgrep don't speak sed, so they do the same work in their own words. A missing newline at the very end is forgiven.

GNU sed 4.9 is Debian 13's. uutils is the rewrite in Rust. BusyBox is Ubuntu's static build, toybox the static one from its site. FreeBSD's sed was built for Linux. Perl is Debian's.

Left out: sad and ruplacer, which ask or print a difference instead of editing a stream, and rewrites that are only a few hundred lines.

Size of the program: bed 1.4 MB, GNU sed 4.9 1.1 MB, uutils 0.3.0 3.2 MB, BusyBox 1.36.1 2.1 MB, toybox 0.8.15 0.8 MB, FreeBSD's sed 0.2 MB, Perl 5.40 4.1 MB, sd 1.0.0 2.4 MB, ripgrep 16.0.0 5.2 MB. The sizes include the libraries that only this program brings along, not the C library.

## How it was measured

On a virtual machine with 16 cores of an AMD EPYC and 32 GB of memory, in a Debian 13 image. All programs take turns on a test, so a slow moment hits all of them. The time is the median, the memory the peak of the process. Input comes from memory and output goes to `/dev/null`. The input is made up; `test/climb.py` makes it.

Everything ran twice, and the tables show the mean of the two medians. Between the two runs the lead over the best other moved by 6% in a typical row, and by more than 25% in one row of ten. "Tied" (level in the table) means that the lead is under 5% in one of the runs, or that the two runs disagree about who leads.

To repeat it, put the programs in a folder and run

```sh
cc -O2 -static -o BIN/peak test/peak.c
python3 test/climb.py BIN DATA OUT.json --tier tiny,mid,large,huge
python3 test/climb.py BIN DATA SECOND.json --set second --tier tiny,mid,large
```

`BIN` holds `sed`, which is bed, and the rivals under the names in `test/climb.py`, `DATA` is a folder for about 6 GB of input.
