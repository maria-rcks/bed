# bed in detail

## Build

You need Linux on x86-64 with a processor that has AVX2, [Blood](https://blood-lang.org) 0.0.22, clang 16 or newer, lld, and musl's static library (`musl-tools` on Debian and Ubuntu).

```sh
./build          # makes out/sed
test/run.sh      # compares it with /usr/bin/sed, which should be GNU sed 4.9
```

For the default build, keep the original installed. bed looks for it in `/usr/bin` and a few other usual folders, or at the absolute path in `BLOOD_SED_ORIGINAL`. With `BLOOD_TOOLS_OFF=1` every call goes to the original.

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

## Standalone

Run `./build --standalone` for `out/standalone/sed`. This build never invokes the original sed. It ignores `BLOOD_TOOLS_OFF` and `BLOOD_SED_ORIGINAL`.

Use `LC_ALL=C` for bytes or `LC_ALL=C.UTF-8` for UTF-8. For example, try `printf 'one two\n' | LC_ALL=C out/standalone/sed 's/two/three/'`. Scripts from `-f` go through the same checks as inline scripts.

Unsupported scripts, options such as `--posix`, locale-dependent ranges and unsafe in-place edits can fail with status 1. Some character checks run as the input arrives. A failing command can already have printed earlier records. Check the exit status before using the output.
