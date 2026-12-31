# bed in detail

## Build

You need Linux on x86-64 with a processor that has AVX2, [Blood](https://blood-lang.org) 0.0.22, clang 16 or newer, lld, and musl's static library (`musl-tools` on Debian and Ubuntu).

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
- bed knows two kinds of locale. One whose name ends in `.UTF-8` reads UTF-8, and every other one reads bytes, as C does. In both, ranges such as `[a-z]` go by character number. GNU sed sorts some letters by the rules of the language in locales such as en_US.UTF-8, and reads bytes when the named locale isn't installed.
- `--version` answers as Debian's GNU sed 4.9 does, because scripts look for that.

Where GNU sed 4.9 has a mistake that changes its output, bed has it too. In the C locale, for example, `\U` and `\L` turn each byte past ASCII into byte 255.

## Tests

`test/run.sh` compares both programs on random scripts and text, on broken scripts, on edits that are killed or run out of space, and on streams that change hands half way.

Of GNU sed's own suite 61 tests can run in our setup, and bed passes all of them, as GNU sed does. `test/gnu_suite.sh` fetches the suite and runs it. `test/alone.sh` checks what happens without an original; it changes `/usr/bin`, so run it only in a throwaway container.
