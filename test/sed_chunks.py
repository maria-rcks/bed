"""The paths that work on whole blocks of input: OLD beside NEW on made-up text up to a few blocks
long, with block edges, long lines, no last newline, several files, `-z`, pipes and odd bytes.
sed_chunks.py OLD NEW SECONDS WORKERS [SEED]"""
import sys, os, random, subprocess, time, tempfile, shutil, multiprocessing as mp
OLD, NEW = sys.argv[1:3]; SECS, WORKERS = float(sys.argv[3]), int(sys.argv[4]); SEED = int(sys.argv[5]) if len(sys.argv) > 5 else int(time.time())
W = ["\x1b[31m", "\x1b[0m", "\x1b[1;32m", "+++ b/", "{", "\x07", "foo", "bar", "fn ", "x", " ", "  ", ";", "=", ":", "foo;", "end", "}", "a_12", "12", "/", "é", "日本", "\t", "Foo", "name: ", "http://a.b", "#", ",", "xx", "o"]
LIT = ["+++", "{", "\\x1b[", "\\x1b", "foo", "x", ";", "end", "fn ", " ", "=", "o", "12", "}", "a_", "é", "name: ", "xx", "nope", "oo;"]
CLS = ["[0-9]", "[a-z]", "[ \\t]", "[a-z0-9_]", "[^ ]", "[^:]", ".", " ", "x", "[;x]", "[[:space:]]", "[[:digit:]]", "o", "\\w", "[[:alpha:]]", "\\W", "[[:upper:]]", "\\b", "[^a-z]", "\\x1b\\[[0-9;]*", "[0-9;\\x1b]", "\\o033", "\\d027", "\\x07", "+", "{", "\\x09"]
def esc(s): return s.replace("/", "\\/")
def pat(r, ere):
    k = r.random(); plus = "+" if ere else "\\+"; o, c = ("(", ")") if ere else ("\\(", "\\)")
    lit = lambda: esc(r.choice(LIT)); cq = lambda: r.choice(CLS) + r.choice(["*", plus, "*", ""])
    if r.random() < .12: return lit() + ".*" + lit()
    if k < .12: return lit() + "$"
    if k < .24: return "^" + lit()
    if k < .36: return "^" + cq()
    if k < .48: return cq() + "$"
    if k < .56: return lit()
    if k < .66: return lit() + cq()
    if k < .74: return cq() + lit()
    if k < .82: return "^" + o + cq() + c + lit() + o + cq() + c
    if k < .88: return o + cq() + c + lit() + cq() + r.choice(["$", ""])
    if k < .93: return cq() + cq()
    if k < .96: return r.choice(["^", "$", "^$", "^ *$", "^#", "a\\|b" if not ere else "foo|bar"])
    return lit() + cq() + lit() + r.choice(["$", ""])
def rep(r, p):
    g = p.count("(")
    return r.choice(["", "", "X", "\\x1b[1m&\\x1b[0m", "a\\x09b", "\\o033x", "\\x41", "\\\\x1b", "a longer replacement than before", "&", "[&]", "x&", "\\n", " "] + ["\\1"] * (2 * (g > 0)) + ["<\\2\\1>"] * (2 * (g > 1)))
def command(r, ere):
    k = r.random(); p = pat(r, ere); adr = lambda: "/" + pat(r, ere) + "/" + r.choice(["", "", "!"])
    if k < .5: return "s/" + p + "/" + (r.choice(["\\U&", "\\u&", "\\L&\\E!", "\\l&", "x\\U&\\Ey&", "\\u\\L&"]) if r.random() < .12 else rep(r, p)) + "/" + r.choice(["", "", "g", "2", "g", "3", "2g", "I", "gI"])
    if k < .62: return adr() + r.choice(["d", "p", "d", "p"])
    if k < .72: return "/" + pat(r, ere) + "/,/" + pat(r, ere) + "/" + r.choice(["p", "d", "!d", "!p"])
    if k < .82: return adr() + "s/" + p + "/" + rep(r, p) + "/" + r.choice(["", "g"])
    if k < .88: return "%d,%d%s" % (r.randint(1, 3000), r.randint(1, 9000), r.choice("pd"))
    if k < .92: return "y/" + r.choice(["abc/xyz", "a/b", "o;/;o", "x /_x"]) + "/"
    if k < .95: return r.choice(["$d", "1d", "$p", "$!d", "2q", "1~3d", "=", "$=", "n;d", "N;s/\\n/ /", "$!N;s/\\n/+/", "G", "1!G;h;$!d"])
    return "%s,%s%s" % (r.randint(1, 50), "/" + pat(r, ere) + "/", r.choice("pd"))
def text(r):
    n = r.choice([0, 1, 3, 40, 40, 300, 3000, 9000, 14000]); few = [" ".join(r.choice(W) for _ in range(r.randint(0, 7))) if r.random() < .5 else "".join(r.choice(W) for _ in range(r.randint(0, 9))) for _ in range(r.choice([4, 40, 400]))]
    if r.random() < .5: few = [x for x in few if x.isascii()] or ["foo"]
    out = [r.choice(few) for _ in range(n)]
    if n and r.random() < .3:
        out = [x for x in out if x.isascii()] or ["foo"]; out.insert(r.randrange(len(out) + 1), r.choice(["é", "日本 foo", "fooé;", "x \u00c9nd", "\U0001f600"]))  # one odd line, anywhere
    if n and r.random() < .12: out[r.randrange(len(out))] = r.choice(few) * r.choice([9000, 60000])
    nul = r.random() < .2
    s = "\n".join((x[:i] + "\0" * r.choice([1, 1, 2]) + x[i:]) if nul and r.random() < .4 and (i := r.choice([0, len(x), r.randint(0, len(x))])) >= 0 else x for x in out).encode() + (b"" if r.random() < .2 or not n else b"\n")
    for _ in range(r.choice([0] * 12 + [1, 3, 30])): i = r.randrange(len(s) + 1); s = s[:i] + r.choice([b"\xff", b"\xc3", b"\xed\xa0\x80", b"\0", b"\xf4\x90\x80\x80"]) + s[i:]
    return s
NEEDLES = ["foo", "x", "xx", "abab", "abc", "value=", "é", "aXa", "foo" * 30, "\\n", "\\x00"]
def long_line(r, needle):
    """Lines longer than a block of 256 KB, full of the needle and pieces of it."""
    n = {"\\n": "\n", "\\x00": "\0"}.get(needle, needle); bits = [n, n[:-1] or "y", n[1:] or "z", n + n, n[0], "-", " and "]
    if r.random() < .3: bits = ["-" * 97, "text without it "] + [n] * (r.random() < .5)
    out = [("".join(r.choice(bits) for _ in range(r.randint(1, 60))) * 300000)[: r.choice([5, 4095, 262143, 262144, 262145, 262144 + r.randint(0, 99), 524288 - r.randint(0, 99), r.randint(3, 900000)])] for _ in range(r.choice([1, 1, 1, 2, 3]))]
    return r.choice(["\n", "\n", "\0"]).join(out).encode() + r.choice([b"", b"\n", b"\0"])
def call(b, a, d, env, stdin):
    try: p = subprocess.run(["sed"] + a, executable=b, cwd=d, env=env, stdin=open(d + "/" + stdin, "rb") if stdin and stdin != "pipe" else None, input=open(d + "/f0", "rb").read() if stdin == "pipe" else None, capture_output=True, timeout=30) if stdin else subprocess.run(["sed"] + a, executable=b, cwd=d, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=30); return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired: return "timeout", b"", b""
def child(w, q):
    r = random.Random(SEED * 1000 + w); d = tempfile.mkdtemp(prefix="ch", dir="/dev/shm"); end = time.time() + SECS; n = 0; bad = []
    while time.time() < end and len(bad) < 6:
        k = r.choice([1, 1, 1, 2, 3]); needle = r.choice(NEEDLES) if r.random() < .15 else None
        for i in range(k): open(f"{d}/f{i}", "wb").write(long_line(r, needle) if needle else text(r))
        for _ in range(8):
            ere = r.random() < .4; cs = [command(r, ere) for _ in range(r.choice([1, 1, 1, 1, 2, 3]))]
            if needle: cs = [r.choice(["s/%s/%s/g" % (needle, r.choice(["", "X", "[" + needle.replace("\\", "/") .replace("/", "") + "]", needle[::-1].replace("\\", ""), "a longer text than before"]))] * 4 + ["y/abc/xyz/", "s/%s/-/" % needle, "s/%s/-/gp" % needle, "/%s/d" % needle])] + ([f"s/{r.choice(NEEDLES[:5])}/=/g"] if r.random() < .15 else [])
            how = r.choice(["files", "files", "pipe", "f0"])
            a = (["-n"] if r.random() < .35 else []) + (["-E"] if ere else []) + (["-s"] if r.random() < .08 else []) + (["-z"] if r.random() < .06 else []) + [x for c in cs for x in ("-e", c)] + ([f"f{i}" for i in range(k)] if how == "files" else [])
            env = {"PATH": "/usr/bin:/bin", "LC_ALL": r.choice(["C.UTF-8"] * 5 + ["C", "en_US.UTF-8"])}; s = None if how == "files" else how
            x, y = call(OLD, a, d, env, s), call(NEW, a, d, env, s); n += 1
            if x[0] == "timeout": continue  # some patterns take GNU minutes
            if x != y: bad.append((a, env["LC_ALL"], how, [os.path.getsize(f"{d}/f{i}") for i in range(k)], x, y, shutil.copytree(d, f"/tmp/chunks-{SEED}-{w}-{len(bad)}", dirs_exist_ok=True)))
    shutil.rmtree(d); q.put((n, bad))
if __name__ == "__main__":
    q = mp.Queue(); ps = [mp.Process(target=child, args=(w, q)) for w in range(WORKERS)]; [p.start() for p in ps]; res = [q.get() for _ in ps]; [p.join() for p in ps]; bad = [b for x in res for b in x[1]]
    print("seed", SEED, "cases", sum(x[0] for x in res), "different", len(bad))
    for a, l, how, sizes, x, y, kept in sorted(bad, key=lambda b: sum(b[3]))[:8]:
        j = next((i for i, (p, q) in enumerate(zip(x[1], y[1])) if p != q), min(len(x[1]), len(y[1])))
        print(a, l, how, sizes, "exit", x[0], y[0], "at", j, "of", len(x[1]), len(y[1]), "\n   old", x[1][max(0, j - 30):j + 50], x[2][:90], "\n   new", y[1][max(0, j - 30):j + 50], y[2][:90])
    sys.exit(bool(bad))
