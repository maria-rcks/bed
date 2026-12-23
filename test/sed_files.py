"""Every small combination of two files, with and without a newline at the end, and scripts that swap or
copy the hold space: `-s`, `-i` and neither. sed_files.py OLD NEW"""
import itertools, os, subprocess, sys, tempfile
OLD, NEW = [os.path.abspath(x) for x in sys.argv[1:3]]; os.chdir(tempfile.mkdtemp()); n = 0; bad = []
C = [b"", b"a", b"a\n", b"a\nb", b"a\nb\n", b"a\n\n", b"\n", b"a\nb\nc", b"a\nb\nc\n"]
S = ["$,2x", "$x", "$!x", "x", "2x", "$,2x;p", "$g", "$G", "$h;$x", "1h;$x", "x;$G", "$,1x", "$!{x;d}", "1,~3p\n$,2x", "1,~2p", "2,~2x"]
def run(b, a, f1, f2):
    for x, t in (("f1", f1), ("f2", f2)): open(x, "wb").write(t)
    p = subprocess.run(["sed", *a, "f1", "f2"], executable=b, capture_output=True); return p.returncode, p.stdout, p.stderr, open("f1", "rb").read(), open("f2", "rb").read()
for f1, f2, s, o in itertools.product(C, C, S, (["-s"], [], ["-n", "-s"], ["-i"], ["-n", "-i"])):
    x, y = run(OLD, o + [s], f1, f2), run(NEW, o + [s], f1, f2); n += 1
    if x != y: bad.append((o, s, f1, f2, x, y))
print("two files", n, "different", len(bad)); [print("  ", *b) for b in bad[:9]]; sys.exit(bool(bad))
