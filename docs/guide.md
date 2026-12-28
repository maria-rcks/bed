# bed in detail

## Build

You need Linux on x86-64 with a processor that has AVX2, [Blood](https://blood-lang.org) 0.0.22, clang 16 or newer, lld, and musl's static library (`musl-tools` on Debian and Ubuntu).

```sh
./build          # makes out/sed
test/run.sh      # compares it with /usr/bin/sed, which should be GNU sed 4.9
```

Keep the original installed. bed looks for it in `/usr/bin` and a few other usual folders, or at the absolute path in `BLOOD_SED_ORIGINAL`. With `BLOOD_TOOLS_OFF=1` every call goes to the original.

## What it does itself

Before it reads anything, bed decides whether it covers a call. If not, the process becomes the original, with the same arguments. Covered are line ranges, `s`, `y`, `p`, `d`, `q`, `n`, `N`, `D`, `G`, `H`, `h`, `g`, `x`, `a`, `i`, `c`, `=`, labels and branches, with `-n`, `-e`, `-E`, `-s`, `-z` and `-i`.

With `-u` on standard input, a single regular file or a named pipe, bed reads one byte at a time and flushes output before waiting for more. After `sed -u '1q'`, the next reader of the pipe starts at the second line.

With multiple readable regular files, `-u` counts lines and matches ranges across files. The `$` address selects the last line of the last nonempty file. The hold space used by `h`, `H`, `g`, `G` and `x` carries over to the next file. Adding `-s` clears the hold space, restarts numbering and ranges at each file and makes `$` match each file's last line. In both modes, `q` ends the whole run.

In `sed -un '/foo/s//bar/p' a b`, the substitution reuses its own address pattern, `foo`. If the pattern depends on an earlier command or file, bed hands the script to the original before reading input.

`sed -n '1F' a b` prints the name of the first nonempty file. Line numbers continue across files, so `sed -n '3F;3p' a b` prints the name of the file containing the third line, then the line itself. Use `-s` to restart numbering in each file.

`sed -sn '$F' a b` prints each nonempty file's name at its last record. `sed -sn '$!F' a b` prints the name for every record except the last in each file. Follow either command with `p` to also print every record, as in `sed -n -e '$F' -e p a`. Bed handles these scripts on one regular file or with `-s` on multiple regular files, including with `-u` or `-z`.

`sed -n '/error/F;/error/p' a b` prints each matching filename and line. Bed handles `F` on regular files or standard input alone with `=`, `p`, `P`, `d`, `D`, `q` or `Q` and single line-number or nonempty regex addresses. With no file argument or a single `-`, `F` prints `-`. Patterns needing a preliminary character check and other uses of `F` go to the original.

An edit with `-i` writes a new file beside the old one and renames it. With `-i.bak`, bed first moves the input to its backup name, replacing any previous backup. If installing the new file fails, bed checks the backup's device and inode and tries to move it back without overwriting a newly created target. It reports the result and exits 4. If recovery fails, check the backup path in the diagnostic.

The two moves are separate. An interruption between them can leave the input only at the backup path. The backup check cannot prevent another writer from changing it immediately afterwards. There is no power-loss guarantee.

In a UTF-8 locale, `\w`, letter classes and case changes are certain only on ASCII text, and `.` only on well-formed text. If each line stands alone, bed does the lines before the first odd one, and the original gets the rest.

These always go to the original:

- `w`, `e`, `r`, `R`, `l`, `-f`, `--posix`, and escapes such as `\x41`
- `-u` with `-i`, patterns that need a character check, or multiple inputs unless all are regular files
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
