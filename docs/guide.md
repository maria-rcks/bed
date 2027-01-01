# bed in detail

## Build

You need Linux on x86-64 with a processor that has AVX2, [Blood](https://blood-lang.org) 0.0.30, clang 16 or newer, lld, and musl's static library (`musl-tools` on Debian and Ubuntu).

```sh
./build          # makes out/sed
test/run.sh      # compares it with /usr/bin/sed, which should be GNU sed 4.9
```

bed never calls another `sed`. `BLOOD_SED_ORIGINAL` and `BLOOD_TOOLS_OFF`, which earlier versions read, do nothing now.

## How it works

There are two ways through bed, and both give the same answer.

The fast one is for ordinary calls: line ranges, `s`, `y`, `p`, `d`, `q`, `n`, `N`, `D`, `G`, `H`, `h`, `g`, `x`, `a`, `i`, `c`, `=`, `F`, labels and branches, with plain patterns and readable files. Before it reads anything, bed decides whether it is certain about a call.

The complete one is for the rest. It is a port of GNU sed 4.9 with the pattern matching of glibc 2.41, so it has every option, command, message and exit code: `w`, `r`, `R`, `W`, `e`, `l`, `-f`, `--posix`, `--debug`, `--sandbox`, `--follow-symlinks`, back-references, word edges, missing files and wrong scripts. It is slower than the fast way. For complicated patterns on large files it is roughly as fast as GNU sed, sometimes slower.

If each line stands alone, bed can change over in the middle of a file, at the first line that isn't plain text.

With `-u`, bed reads one byte at a time and flushes output before waiting for more. After `sed -u '1q'`, the next reader of the pipe starts at the second line.

An edit with `-i` writes a new file beside the old one and renames it. With `-i.bak`, the old file moves to its backup name first, replacing any previous backup. An interruption between the two moves can leave the file only at the backup path. There is no power-loss guarantee.

## Where it differs from GNU sed

- Messages are in English, whatever the language set.
- bed takes the character set from the end of the locale's name and never looks whether that locale is installed. GNU sed reads bytes when it isn't. `.UTF-8` is UTF-8. The older sets are Shift-JIS, CP932, EUC-JP, EUC-KR, CP949, GB2312, GBK, GB18030, Big5, Big5-HKSCS, EUC-TW, ISO-8859-1 to -16, KOI8-R, -U and -T, CP1250 to CP1257 without CP1255, TIS-620, GEORGIAN-PS, PT154 and RK1048. `ja_JP`, `ko_KR`, `zh_CN`, `zh_SG`, `zh_TW` and `zh_HK` alone mean the set they have in glibc. Every other name means bytes, as in C.
- Ranges such as `[a-z]` go by character number. GNU sed sorts some letters by the rules of the language in locales such as en_US.UTF-8.
- In the older sets of East Asia, GNU sed ends with an abort when `\U` or `\L` meets a letter whose other case the set doesn't have. bed leaves the letter as it is. Where CP932 or Big5 has the same character twice, GNU sed doesn't find the second one, and bed does. GB18030's characters of four bytes all count as letters without case.
- `--version` answers as Debian's GNU sed 4.9 does, because scripts look for that.

Where GNU sed 4.9 has a mistake that changes its output, bed has it too. In the C locale, for example, `\U` and `\L` turn each byte past ASCII into byte 255, and in a set of single bytes each letter whose other case it doesn't have.

## Tests

`test/run.sh` compares both programs on random scripts and text, on broken scripts, on edits that are killed or run out of space, and on streams that change over half way.

Of the 68 tests in GNU sed's own suite, 64 ran on January 1, 2027, with the locales they ask for, and bed passed all of them, as GNU sed did. Both skip the other four. `test/gnu_suite.sh` fetches the suite and runs it.
