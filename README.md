<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/wordmark-dark.svg">
  <img src="logo/wordmark-light.svg" alt="bed" height="56">
</picture>

`sed` for Linux, written in [Blood](https://blood-lang.org) and built on Anomaly's [`bsed`](https://github.com/anomalyco/blood). It gives the same output, messages, exit codes and files as GNU sed 4.9, only sooner. What it isn't sure of, it leaves to the original.

## How much faster

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">
  <img src="docs/numbers-light.svg" alt="Replace a word in 100 MB: bed 14 ms, bsed 14 ms, ripgrep 243 ms, uutils 268 ms, GNU sed 406 ms, FreeBSD 494 ms, Perl 498 ms, sd 710 ms. Replace a pattern in 100 MB: bed 30 ms, bsed 38 ms, ripgrep 202 ms, GNU sed 321 ms, Perl 371 ms, uutils 579 ms, sd 657 ms, BusyBox 876 ms. Print lines 100 to 200 of a small file: bed 309 µs, toybox 474 µs, bsed 584 µs, BusyBox 738 µs, FreeBSD 810 µs, uutils 886 µs, GNU sed 934 µs, Perl 1.4 ms. Edit 20 small files: bed 1.5 ms, bsed 1.8 ms, BusyBox 2.1 ms, FreeBSD 2.2 ms, sd 2.3 ms, GNU sed 2.4 ms, uutils 2.8 ms, Perl 3.3 ms. Find lines by a pattern in a 100 MB pipe: bed 41 ms, ripgrep 63 ms, Perl 262 ms, GNU sed 285 ms, FreeBSD 460 ms, uutils 567 ms, BusyBox 659 ms, bsed 661 ms. Print one line: toybox 246 µs, bed 281 µs, BusyBox 415 µs, bsed 582 µs, FreeBSD 729 µs, GNU sed 843 µs, uutils 866 µs, Perl 1.3 ms." width="760">
</picture>

Fastest in 38 of 63 tests, tied in 15, behind in 10. Behind are the start and an edit of one tiny file, where toybox is ahead by less than 0.1 ms, finding lines by a pattern in piped text with umlauts (ripgrep, bsed), and four where bsed leads by 5 to 20%. All files were in memory, not on a disk.

[All tests](docs/numbers.md)

## Build

You need Linux on x86-64 with a processor that has AVX2, [Blood](https://blood-lang.org) 0.0.22, clang 16 or newer, lld, and musl's static library (`musl-tools` on Debian and Ubuntu).

```sh
./build          # makes out/sed
test/run.sh      # compares it with /usr/bin/sed, which should be GNU sed 4.9
```

Keep the original installed. bed looks for it in `/usr/bin` and a few other usual folders, or at the absolute path in `BLOOD_SED_ORIGINAL`. With `BLOOD_TOOLS_OFF=1` every call goes to the original.

## What it does itself

Before it reads anything, bed decides whether it covers a call. If not, the process becomes the original, with the same arguments. Covered are line ranges, `s`, `y`, `p`, `d`, `q`, `n`, `N`, `D`, `G`, `H`, `h`, `g`, `x`, `a`, `i`, `c`, `=`, labels and branches, with `-n`, `-e`, `-E`, `-s`, `-z` and `-i`.

An edit with `-i` writes a new file beside the old one and renames it, as GNU sed does. A crash leaves the old text or the new, whole.

In a UTF-8 locale, `\w`, letter classes and case changes are certain only on ASCII text, and `.` only on well-formed text. If each line stands alone, bed does the lines before the first odd one, and the original gets the rest.

These always go to the original:

- `w`, `e`, `r`, `R`, `l`, `-f`, `-u`, `--posix`, and escapes such as `\x41`
- a script with a mistake in it, or one that isn't written plainly, before any file is touched, and a file that can't be read
- `^` and `$` anywhere but at the two ends of a pattern, `\b` and its relatives, `\1` inside a pattern, and `\1` in the text when a group is repeated or there is a choice
- `//` without a pattern of its own beside it, and files over 2 GB
- changes of case (`\U`, `\L`, `\u`, `\l`) with `-z`
- `.` and `[^x]` in the C locale, and ranges such as `[a-z]` in locales other than C and C.UTF-8
- `-i` on links, on files with access lists or other extended attributes, and on machines with SELinux
- everything on macOS

## Tests

`test/run.sh` compares both programs on random scripts and text, on broken scripts, on edits that are killed or run out of space, and on streams that change hands half way.

Of GNU sed's own suite 61 tests can run in our setup, and bed passes all of them, as GNU sed does. `test/gnu_suite.sh` fetches the suite and runs it. `test/alone.sh` checks what happens without an original; it changes `/usr/bin`, so run it only in a throwaway container.

## License

[GPL-3.0-or-later](LICENSE), like GNU sed. [ORIGINS.md](ORIGINS.md) says why, and [THIRD-PARTY.md](THIRD-PARTY.md) what is in here from others.
