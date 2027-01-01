"""Fixed cases, complete within their bounds: `text.*text` over every short line of a few characters, whole and broken,
and edits of files with an access list or another attribute. sed_set.py OLD NEW"""
import itertools, locale, os, resource, signal, subprocess, sys, tempfile
OLD, NEW = [os.path.abspath(x) for x in sys.argv[1:3]]; os.chdir(tempfile.mkdtemp()); n = bad = 0
def run(b, a, env="C.UTF-8", data=None): p = subprocess.run(["sed", *a], executable=b, input=data, capture_output=True, env={"PATH": "/usr/bin:/bin", "LC_ALL": env}); return p.returncode, p.stdout, p.stderr
def same(what, x, y):
    global n, bad
    n += 1
    if x != y:
        bad += 1; i = next((i for i, (p, q) in enumerate(zip(x[1].split(b"\n"), y[1].split(b"\n"))) if p != q), 0)
        if bad < 12: print("DIFFERENT", what, x[0], y[0], "line", i, x[1].split(b"\n")[i][:80], y[1].split(b"\n")[i][:80], x[2][:120], y[2][:120])
# Without it installed GNU sed reads bytes, and bed doesn't.
own = locale.setlocale(locale.LC_ALL)
try: locale.setlocale(locale.LC_ALL, "en_US.UTF-8"); ENGLISH = ("en_US.UTF-8",)
except locale.Error: ENGLISH = (); print("note: en_US.UTF-8 isn't installed, so it is left out")
OLD_SETS = []
for name, signs in (("ja_JP.SJIS", b"\x95\\ \x83[ \x83] \x89\x80 \xb1 \x82\x60 \x82\x81 a \xff"), ("ja_JP.eucJP", b"\xa4\xa2 \xa2\xa4 \x8f\xb0\xa1 \xa3\xc1 \xa3\xe1 a \xff"), ("zh_TW.BIG5", b"\xa5\\ \xae{ \xa4@ a \xff"), ("el_GR.ISO-8859-7", b"\xd3 \xf3 \xf2 a \xff")):
    try: locale.setlocale(locale.LC_ALL, name); OLD_SETS.append((name, signs.split(b" ")))
    except locale.Error: print(f"note: {name} isn't installed, so it is left out")
locale.setlocale(locale.LC_ALL, own)
SIGNS = [b"a", b"b", b"c", "\u00e9".encode(), b"\xff", b"\xc3", b"\xf8\x88\x80\x80\x80", b"\xed\xa0\x80"]
lines = [b"".join(t) for k in range(7) for t in itertools.product(SIGNS[:4] if k > 5 else SIGNS[:6] if k > 4 else SIGNS, repeat=k)]
good = b"\n".join(l for l in lines if l.isascii()) + b"\n"; mixed = b"\n".join(lines) + b"\n"; WORDS = ["a", "ab", "aa", "aba", "b", "bc", "abc"]
for text, name in ((good, "ascii"), (mixed, "mixed")):
    open("f", "wb").write(text)
    for x, y in itertools.product(WORDS, WORDS):
        for s in (f"s/{x}.*{y}/<&>/", f"s/{x}.*{y}/-/g", f"/{x}.*{y}/d"):
            for env in ("C.UTF-8", "C") if s[0] == "/" else ("C.UTF-8",): same((s, name, env), run(OLD, [s, "f"], env), run(NEW, [s, "f"], env))
        same((x, y, name, "pipe"), run(OLD, ["-n", f"s/{x}.*{y}/<&>/p"], data=text), run(NEW, ["-n", f"s/{x}.*{y}/<&>/p"], data=text))
# A match crossing a file read must survive partial-line output. Only the
# actual end of the unterminated line needs a separator before the next file.
for at in (65531, 65534, 65536, 1048574):
    with open("f", "wb") as f: f.write(b"x" * at + b"alphaalpha" + b"x" * 100 + b"alpha")
    for script in ("s/alpha/bravo/g", "s/alpha/z/g", "s/alpha/longer/g", "y/ax/bc/"):
        args = [script, "f", "f"]
        p = subprocess.run([NEW, *args], capture_output=True,
                           env={"LC_ALL": "C.UTF-8"})
        same((at, script), run(OLD, args), (p.returncode, p.stdout, p.stderr))
# The first read retains "al". The next read shares 512 KiB with those
# two bytes and ends in another partial match surrounded by short lines.
for sep, flags in ((b"\n", []), (b"\0", ["-z"])):
    block = (b"x" + sep) * 32767 + b"alpha" + sep
    block += (b"y" + sep) * 262140 + b"alpha" + sep + b"alpha"
    with open("f", "wb") as f: f.write(block)
    args = [*flags, "s/alpha/bravo/g", "f"]
    p = subprocess.run([NEW, *args], capture_output=True,
                       env={"LC_ALL": "C.UTF-8"})
    same(("short lines", sep), run(OLD, args), (p.returncode, p.stdout, p.stderr))
# Keep a short line before a split suffix and another after a record that
# outgrows the large input buffer. The final matching line has no separator.
for sep, flags in ((b"\n", []), (b"\0", ["-z"])):
    block = sep.join([b"keep", b"x" * 65529 + b"foo", b"y" * 1048575 + b"foo",
                      b"after", b"z" * 2097149 + b"foo", b"keep too",
                      b"x" * (4 * 1024 * 1024 - 3) + b"foo", b"y" * 4521984 + b"bar", b"z" * 524287 + b"lastfoo"])
    with open("f", "wb") as f: f.write(block)
    for script in (["/foo$/d"], ["-n", "/foo$/p"]):
        args = [*flags, *script, "f"]
        p = subprocess.run([NEW, *args], capture_output=True,
                           env={"LC_ALL": "C.UTF-8"})
        same(("split suffix", sep, script), run(OLD, args), (p.returncode, p.stdout, p.stderr))
        p = subprocess.run([NEW, *flags, *script], input=block, capture_output=True,
                           env={"LC_ALL": "C.UTF-8"})
        same(("split suffix pipe", sep, script), run(OLD, [*flags, *script], data=block),
             (p.returncode, p.stdout, p.stderr))
    # A later piece fails after earlier writes succeeded. GNU names the
    # entire record and leaves exactly the accepted prefix on disk.
    results = []
    for binary in (OLD, NEW):
        with tempfile.TemporaryFile() as out:
            p = subprocess.run(["sed", *flags, "/foo$/d"], executable=binary, input=block,
                               stdout=out, stderr=subprocess.PIPE,
                               env={"LC_ALL": "C.UTF-8"},
                               preexec_fn=lambda: (signal.signal(signal.SIGXFSZ, signal.SIG_IGN),
                                                   resource.setrlimit(resource.RLIMIT_FSIZE, (600000, 600000))))
            out.seek(0)
            results.append((p.returncode, out.read(), p.stderr))
    same(("partial split write", sep), *results)
# The guard scans from the first non-ASCII byte. A lead byte near the end
# of a block may need continuation bytes from the next one.
for offset in (31, 32, 61, 62, 63, 64, 127, 4095, 65533, 65534, 131069):
    for seq in (b"\xed\x9f\xbf", b"\xf4\x8f\xbf\xbf", b"\xff", b"\xed\xa0\x80", b"\xf4\x90\x80\x80", b"\xf8\x88\x80\x80\x80"):
        data = b"\na\xc3\xa9" + b"x" * (offset - 2) + seq + b"b\n\nab"
        args = ["-n", "/a.*b/p"]
        expected = run(OLD, args, data=data)
        same((offset, seq), expected, run(NEW, args, data=data))
# every pair of small patterns on whole and broken characters, in three locales
T = "\u00e9\na\u00e9\n\u00e9a\na\u00e9b\n \u00e9 \nx\u00e9x\n\u00e9\u00e9\na \u00e9 b\n\u65e5\u672c\n".encode() + b"\xff\n\xc3\n\xa9a\n\xff\xfe\na\xffb\n"
A = ["\\B","\\b","\\<","\\>","\\w","\\W",r"x*","a*","","\\s*","[a-z]*","[^a]*","[^a]",".",".*","b\\?","[[:alpha:]]","[[:alpha:]]*","[[:space:]]*","\\S","\\S*","^","$","\\w*","\\W*","[\u00e9]","\u00e9","\u00e9*","[^\u00e9]","\u00e9\\?","\\(a\\|\\)","a\\{0,1\\}","[[:punct:]]","[[:print:]]","[^[:print:]]","[^[:space:]]","[[:upper:]]","\\`","\\'", "\\(x*\\)", "\\(^\\|x\\)", "[[:digit:]]*", "\\(\\w\\)*", "\\n*", "[a-z]\\{0,2\\}", "[]a]*", "[^]a]*", "\\t*", "b\\{0\\}[^-Z]\\{0\\}", "x\\{0,0\\}", "[^-Z]*", "[^z]\\{0,1\\}"]
for l in ("C", "C.UTF-8", *ENGLISH):
    for x, y in itertools.product(A, [""] + A):
        for s in (f"s/{x}{y}/X/g", f"s/{x}{y}/X/2", f"/{x}{y}/d", f"s/{x}{y}/<&>/gI"): same((s, l), run(OLD, [s], l, T), run(NEW, [s], l, T))
# an access list, `user::rw- user:1234:rw- group::r-- mask::rw- other::---`, and a plain attribute
ACL = bytes.fromhex("02000000" "01000600ffffffff" "02000600d2040000" "04000400ffffffff" "10000600ffffffff" "20000000ffffffff"); ran = 0
for attr, value in (("system.posix_acl_access", ACL), ("user.note", b"kept?"), ("system.posix_acl_access", None)):
    for a in (["-i", "s/a/b/"], ["-i.bak", "s/a/b/"], ["-i", "p"], ["-n", "-i", "1p"]):
        got = []
        for b in (OLD, NEW):
            for x in os.listdir("."): os.unlink(x)
            open("f", "wb").write(b"aa\nba\n"); os.chmod("f", 0o640)
            try: value is not None and os.setxattr("f", attr, value); ran += value is not None
            except OSError: pass
            r = run(b, a + ["f"]); got.append((r[0], b"|".join([r[1]] + [b" ".join([x.encode(), oct(os.stat(x).st_mode).encode(), open(x, "rb").read()] + [k.encode() + b"=" + os.getxattr(x, k) for k in sorted(os.listxattr(x))]) for x in sorted(os.listdir("."))]).replace(b"\n", b"/"), r[2]))
        same((attr, a), *got)
if not ran: print("note: this file system takes no attributes, so that part proved nothing")
# a NUL that `H`, `G` and `N` put between two lines under -z, where case and patterns may stop
open("z1", "wb").write(b"one two x"); open("z2", "wb").write(b"three"); open("z3", "wb").write(b"one\0two x"); open("z4", "wb").write(b"\0thr\xc3\xa9e\0")
for join in ("H;x;", "H;$!d;x;", "G;", "h;G;", "x;G;", "N;", "$!N;", "H;g;", "H;x;s/^.//;"):
    for change in (r"s/.*/\U&/", r"s/[a-z]*$/\U&/", r"s/\(.\)\(.*\)/\u\1\L\2/", r"s/o/\U&/g", r"s/.*/\u&/", r"s/T/\l&/I", "s/.*/<&>/", "s/[^o]*/-/g", "s/\\w/X/g", "s/x.t/-/", "s/[a-z]$/X/", "y/ot/OT/", "s/T/X/Ig"):
        for l in ("C", "C.UTF-8", *ENGLISH):
            for z in (["-z"], ["-z", "-n"], []):
                q = [*z, join + change + (";p" if "-n" in z else "")]; [same((q, l, f), run(OLD, [*q, *f], l), run(NEW, [*q, *f], l)) for f in (["z1"], ["z1", "z2"], ["-s", "z1", "z2"], ["z3", "z4"])]; same((q, l, "pipe"), run(OLD, q, l, b"s"), run(NEW, q, l, b"s"))
# little room on the stack
open("g", "w").write("".join(f"line {i} of text\n" for i in range(100000)) + "caf\u00e9\n")
for s in ("s/\\w/X/", "s/some/S/", "s/\\(t.*\\)/<\\1>/"):
    for k in (64, 128, 512): same((s, "stack", k), *(((p.returncode, p.stdout, p.stderr) for p in (subprocess.run(["sed", s, "g"], executable=b, capture_output=True, preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_STACK, (k << 10, k << 10))) for b in (OLD, NEW)))))
# Sets from before Unicode, in which the second byte of a letter can be a sign and a bracket must not take half of one.
for name, signs in OLD_SETS:
    with open("f", "wb") as f: f.write(b"\n".join(b"".join(t) for k in range(4) for t in itertools.product(signs, repeat=k)) + b"\n")
    for c in signs:
        for s in (b"s/" + c + b"/<&>/g", b"s/[" + c + b"]/<&>/g", b"s/[^" + c + b"]/-/g", b"/^.." + c + b"$/Id", b"y/" + c + b"/Q/", b"s|" + c + b"\\w*|\\U&\\E.\\L&|", b"s/a/" + c + b"/2"):
            if c.endswith(b"\\") and len(c) == 1: continue
            same((s, name), run(OLD, [s, "f"], name), run(NEW, [s, "f"], name))
print("fixed cases", n, "different", bad); sys.exit(bad > 0)
