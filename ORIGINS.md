# Where bed comes from

bed was written by an AI model, called "the author" here. This page lists the projects whose source the author opened while writing it. Tests count as source.

## In this repository

**Blood's `bsed`** (Anomaly, MIT), at commit d5715270f6fe of [anomalyco/blood](https://github.com/anomalyco/blood). All of it was read. It is where most of `sed/` started: the parser, the instruction loop, the pattern translation and the paths that work on whole blocks. Written new were `sed/cover.blood`, `sed/in_place.blood`, `sed/hand_over.blood`, `original/`, `build`, `mem.c`, `alloc.c`, `start.c`, and everything in `test/`. The error messages in `original/words.blood` are what Debian's C library answers when it is asked for each number.

**Blood's `regex` package and standard library** (Anomaly, MIT). Read to use them. The build fetches `regex`.

**musl** (MIT). Its static library is linked into the program. `mem.c` and `alloc.c`, which take the place of its copying and its `malloc`, were written here after watching what the finished program does. This part of the record wasn't searched for opened files of musl's; its license would allow that.

The way it is built, with musl and as one piece, comes from bcore, a sister project under MIT, whose build script was read. The search for the original in `start.c` was taken in parts from bproc's `build/start.c`, another one, also under MIT.

What the authors of `bsed` had read isn't known. Its comments describe GNU sed's behaviour in detail.

## Read, but not in this repository

**GNU sed 4.9** (GPL-3.0-or-later). Its source package was downloaded and built, to run its test suite.

- The author read what these tests printed when they failed, which includes parts of the test scripts: `cmd-0r`, `cmd-l`, `cmd-R`, `colon-with-no-label`, `compile-tests`, `execute-tests`, `compile-errors`, `command-endings`, `help-version`, `mb-bad-delim`, `mb-y-translate`, `missing-filename`, `normalize-text`, `panic-tests`, `posix-char-class`, `posix-mode-addr`, `posix-mode-bad-ref`, `posix-mode-s`, `regex-errors`, `recursive-escape-c`, `subst-options`, `sandbox`, `unbuffered`, `eval`, `help` and `misc`. Messages and options were then changed to match.
- The author opened the script `testsuite/bug32082.sh`, and worked from failures of `bug32271-2.sh` and `temp-file-cleanup.sh`.
- No sign was found that the author opened the C code in `sed/` or `lib/`. The record of the work was searched for the parts where patterns, UTF-8 and output were written, not from end to end.

**glibc** (LGPL-2.1-or-later). No file was opened as far as the record shows. But the rule for where an empty match can sit in UTF-8 text (`glibc_reads_bytes` in `sed/cover.blood`) was written with knowledge of how `regcomp.c` works inside, down to the name of its function `optimize_utf8`. The author knew that beforehand and confirmed it by running sed.

**GNU diffutils 3.10** (GPL-3.0-or-later). The functions `discard_confusing_lines` and `shift_boundaries` in `src/analyze.c` were read for another tool that was then dropped. Nothing here does that job, but the later parts of `sed/` were written after it.

**mawk 1.3.4** (GPL-2.0). The first 60 lines of `hash.c` and the `#define` lines of `array.c` were read for an awk that was then given up. Nothing here does that job.

**The other programs in [docs/numbers.md](docs/numbers.md)** were only run, for the numbers.

The rest was learned by running GNU sed and comparing.

## What follows for the license

GNU sed's tests are under the GPL, and they were read for the parts written here. So bed is under the same license as GNU sed, GPL-3.0-or-later. The parts from Anomaly stay available under MIT.
