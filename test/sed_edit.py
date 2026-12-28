"""`sed -i`, old beside new. sed_edit.py OLD NEW [SECONDS]
1. Everyday and awkward edits: files, modes, owners, links, leftovers, messages, exit codes.
2. Random scripts on random files for SECONDS.
3. Crash tests of NEW alone: SIGKILL on entry to each system call in turn, failures injected into
   each call that writes, a full disk, a file size limit, and readers watching while it edits.
   The file has to be the old text or the new text, whole, every time.
Needs strace for part 3. `ulimit -c 0` is set for children."""
import os, sys, subprocess, tempfile, shutil, stat, random, re, time, resource, threading, importlib.util
import concurrent.futures as cf

OLD, NEW = sys.argv[1:3]
SECS = float(sys.argv[3]) if len(sys.argv) > 3 else 20
ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8"}
TEMP = re.compile(rb"sed[A-Za-z0-9]{6}")
bad = 0

def snapshot(d):
    out = {}
    for root, dirs, files in os.walk(d):
        for n in sorted(files + dirs):
            p = os.path.join(root, n); s = os.lstat(p); rel = TEMP.sub(b"sedXXXXXX", os.path.relpath(p, d).encode())
            body = os.readlink(p) if stat.S_ISLNK(s.st_mode) else open(p, "rb").read() if stat.S_ISREG(s.st_mode) and os.access(p, os.R_OK) else None
            attrs = [] if stat.S_ISLNK(s.st_mode) else [(a, os.getxattr(p, a)) for a in sorted(os.listxattr(p))]
            out[rel] = (oct(s.st_mode), s.st_uid, s.st_gid, s.st_nlink, attrs, body)
    return out

# ACL FOLDER: new files in it can be read and written by user 1234 too
ACL = "ACL() { python3 -c 'import os, sys; os.setxattr(sys.argv[1], \"system.posix_acl_default\", bytes.fromhex(\"0200000001000700ffffffff02000700d204000004000500ffffffff10000700ffffffff20000000ffffffff\"))' \"$1\"; }; "

def run(binary, setup, cmd):
    d = tempfile.mkdtemp(prefix="edit"); 
    try:
        subprocess.run(["bash", "-c", setup], cwd=d, env=ENV, check=True, capture_output=True)
        # SED stands for the program, started under the name `sed`
        p = subprocess.run(["bash", "-c", ACL + 'SED() { (exec -a sed "$BIN" "$@"); }; ' + cmd], cwd=d, env={**ENV, "BIN": binary}, capture_output=True, stdin=subprocess.DEVNULL, timeout=10)
        res = p.returncode, p.stdout, TEMP.sub(b"sedXXXXXX", p.stderr), snapshot(d)
        subprocess.run(["chmod", "-R", "u+rwx", d]); return res
    finally: shutil.rmtree(d, ignore_errors=True)

BASE = "printf 'one\\ntwo é\\nthree\\nfour' > a; printf 'x\\ny\\nz\\n' > b; : > empty; seq 1 5000 > big; mkdir s; cp a s/c; chmod 640 a"
CASES = [(BASE, c) for c in """SED -i s/o/0/ a
SED -i s/o/0/g a b s/c
SED -i.bak s/o/0/ a b
SED -ibak -e s/o/0/ -e 's/$/!/' s/c
SED --in-place=.orig s/o/0/ a
SED --in-place s/o/0/ a
SED -i -n 2p a
SED -ni 2p a
SED -i -E 's/(o)(n|u)/<\\1\\2>/' a b
SED -i -n '$=' a b
SED -i 2d a; SED -i '$d' a; SED -i 1d a
SED -i d a
SED -i '' a
SED -i '' s/o/0/ a
SED -i s/o/0/
SED -i
SED -i 2q a b; echo $?
SED -i 2Q5 a b; echo $?
SED -i '1i top' a b empty
SED -i '$a end' a b empty
SED -i '2c new' a
SED -i 's/é/e/' a
SED -i 's/./X/2' a
SED -i '/two/,/three/s/^/# /' a
SED -i 'N;P;D' a
SED -i '$!N;s/\\n/,/' a b
SED -i G a; SED -i 'x;p;x' b
SED -i 'H;$!d;x' a b
SED -i 's/o/0/;s//1/' a b
SED -i '=' a b
SED -i F a b
SED -i 's/2/two/g;3,7d' big
SED -i s/a/b/ missing a; echo $?
SED -i s/a/b/ a missing; echo $?
SED -i p s
SED -i p a s b
SED -i p -
SED -i p /dev/null
SED -i 's/a/b' a
SED -i 's/o/0/w out' a
SED -i s/o/0/ a a
SED -i s/o/0/ a ./a
SED -s -i '1d' a b
SED -i -z 's/\\n/;/g' a
SED -n -i.b p a b
SED -i.bak p a; SED -i.bak p a
SED -i'x*y' s/o/0/ a
SED -i's/*' s/o/0/ a
ln -s a l; SED -i s/o/0/ l
ln -s a l; SED -i --follow-symlinks s/o/0/ l
ln -s nope l; SED -i s/o/0/ l
ln a h; SED -i s/o/0/ a
chmod 444 a; SED -i s/o/0/ a
chmod 000 a; SED -i s/o/0/ a
chmod 755 a; SED -i s/o/0/ a
chmod 4755 a; SED -i s/o/0/ a
chmod 2755 a; SED -i s/o/0/ a
chmod 1644 a; SED -i s/o/0/ a
chmod 555 s; SED -i s/o/0/ s/c
chmod 555 s; SED -i s/o/0/ a s/c b
mkfifo p; timeout 1 "$BIN" -i p p; echo $?
umask 077; SED -i s/o/0/ a
umask 000; SED -i.bak s/o/0/ a
setfattr -n user.x -v 1 a; SED -i s/o/0/ a; getfattr -d a 2>/dev/null
ACL s; SED -i s/o/0/ s/c
ACL s; SED -i.bak s/o/0/ s/c
ACL .; SED -i s/o/0/ a b
ACL s; SED -i s/o/0/ a s/c b
ACL s; cp a s/d; SED -i s/o/0/ s/d
ACL s; cd s; SED -i s/o/0/ c
ACL s; SED -i s/o/0/ "$PWD/s/c"
setfattr -n user.x -v 1 s; SED -i s/o/0/ s/c
touch -- -n; SED -i s/o/0/ -- -n a
cp a 'sp ace'; SED -i s/o/0/ 'sp ace'
cp a $'new\\nline'; SED -i s/o/0/ $'new\\nline'
mkdir a.bak; SED -i.bak s/o/0/ a
cd s; SED -i s/o/0/ ../a c
SED -i s/o/0/ $PWD/a; ls
SED -i s/o/0/ a > /dev/full; echo $?
SED -i s/o/0/ a >&-; echo $?
SED -i s/o/0/ a <&-; echo $?
ulimit -n 4; SED -i s/o/0/ a b
ls | SED -i 1d a
find . -name '[ab]' | xargs -n1 "$BIN" -i s/o/0/ 
SED -i 's/x/y/' $(seq -f 'f%g' 1 3)
printf '\\377\\n' > a; SED -i 's/./x/' a
printf 'a\\0b\\n' > a; SED -i 's/b/c/' a
printf 'a\\r\\n' > a; SED -i 's/\\r$//' a
SED -i '1~2d' big; SED -i '/9$/!d' big
SED -i "1r b" a
SED -i 'y/ab/ba/' a""".split("\n")]

# A bracketed period is literal in byte locales. Block fallback so GNU can't mask a handoff.
CASES += [(r"printf ': .4g\n:.4g :x4g :.4g\n\377:.4g' > table.py; chmod 640 table.py",
           f"export LC_ALL={locale} BLOOD_SED_ORIGINAL=/dev/null/sed; SED {flag} 's/:[.]4g/:.5g/g' table.py")
          for locale in ("C", "POSIX") for flag in ("-i", "-i.bak")]

def compare(c):
    x, y = run(OLD, *c), run(NEW, *c); return c, x, y
def show(c, x, y):
    print("DIFF", c[1]); [print("   ", n, "\n      old", str(p)[:260], "\n      new", str(q)[:260]) for n, p, q in zip(("exit", "out", "err", "files"), x, y) if p != q and n != "files"]
    for k in sorted(set(x[3]) | set(y[3])):
        if x[3].get(k) != y[3].get(k): print("    file", k, "\n      old", str(x[3].get(k))[:200], "\n      new", str(y[3].get(k))[:200])
with cf.ThreadPoolExecutor(12) as pool:
    for c, x, y in pool.map(compare, CASES):
        if x != y: bad += 1; show(c, x, y)
print("edits", len(CASES), "different", bad)

# random scripts, borrowed from the stream fuzzer
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sed_fuzz.py")).read().split("def show(")[0]
src = src.replace("NEW=sys.argv[1]; SECS=float(sys.argv[2]); W=int(sys.argv[3]); SEED=int(sys.argv[4]) if len(sys.argv)>4 else int(time.time())", "")
g = {}; exec(src, g); end = time.time() + SECS
def fuzz(w):
    r = random.Random(w * 7919 + int(SECS)); n = 0; out = []
    while time.time() < end and len(out) < 4:
        ere = r.random() < .4; s = g["script"](r, ere); a = ["-i" + r.choice(["", "", ".b"])] + (["-n"] if r.random() < .3 else []) + (["-E"] if ere else []) + [s]
        files = [g["data"](r) for _ in range(r.choice([1, 1, 2, 3]))]; res = []
        for b in (OLD, NEW):
            d = tempfile.mkdtemp(prefix="ef")
            for i, f in enumerate(files): open(f"{d}/f{i}", "wb").write(f)
            try:
                p = subprocess.run(["sed", *a, *(f"f{i}" for i in range(len(files)))], executable=b, cwd=d, env=ENV, capture_output=True, stdin=subprocess.DEVNULL, timeout=10)
                res.append((p.returncode, p.stdout, TEMP.sub(b"sedXXXXXX", p.stderr), snapshot(d)))
            except (subprocess.TimeoutExpired, ValueError): res.append(None)
            shutil.rmtree(d)
        n += 1
        if res[0] != res[1]: out.append((("", str(a) + " " + str(files)[:160]), *res))
    return n, out
with cf.ThreadPoolExecutor(12) as pool:
    done = list(pool.map(fuzz, range(12)))
for n, out in done:
    for c, x, y in out: bad += 1; show(c, x, y) if x and y else print("TIMEOUT", c)
print("random edits", sum(n for n, _ in done), "different", sum(len(o) for _, o in done))

# crash tests
d = tempfile.mkdtemp(prefix="crash"); text = b"".join(b"line %d of the old text\n" % i for i in range(20000)); want = text.replace(b"old", b"new")
def fresh(name):
    p = f"{d}/{name}"; os.makedirs(p); open(f"{p}/f", "wb").write(text); os.chmod(f"{p}/f", 0o640); return p
def whole(p, backup=False):
    f = open(f"{p}/f", "rb").read() if os.path.exists(f"{p}/f") else None
    if f in (text, want): return oct(os.stat(f"{p}/f").st_mode & 0o777) == "0o640"
    return backup and f is None and open(f"{p}/f.bak", "rb").read() == text
def calls(suffix, tag="count"):
    p = fresh(tag + suffix); subprocess.run(["strace", "-qq", "-o", f"{p}/log", NEW, "-i" + suffix, "s/old/new/", "f"], cwd=p, env=ENV); return [l.split("(")[0] for l in open(f"{p}/log") if "(" in l]
kills = lost = 0
for suffix in ("", ".bak"):
    seen = {}
    jobs = []
    for name in calls(suffix):
        if name in ("execve", "exit_group"): continue
        seen[name] = seen.get(name, 0) + 1; jobs.append((name, seen[name]))
    def kill(j):
        p = fresh(f"k{suffix}{j[0]}{j[1]}"); r = subprocess.run(["strace", "-qq", "-o", "/dev/null", "-e", f"inject={j[0]}:signal=KILL:when={j[1]}", NEW, "-i" + suffix, "s/old/new/", "f"], cwd=p, env=ENV, capture_output=True)
        return j, r.returncode, whole(p, suffix == ".bak"), open(f"{p}/f", "rb").read() == want if os.path.exists(f"{p}/f") else None
    with cf.ThreadPoolExecutor(12) as pool:
        for j, code, ok, _ in pool.map(kill, jobs):
            kills += 1
            if not ok: lost += 1; print("LOST after SIGKILL at", j, suffix)
print("killed at", kills, "system calls; files damaged", lost); bad += lost
fails = lost = 0
def inject(j):
    name, n, err = j; p = fresh(f"e{name}{n}{err}")
    r = subprocess.run(["strace", "-qq", "-o", "/dev/null", "-e", f"inject={name}:error={err}:when={n}", NEW, "-i", "s/old/new/", "f"], cwd=p, env=ENV, capture_output=True)
    left = [x for x in os.listdir(p) if x.startswith("sed")]; same = open(f"{p}/f", "rb").read()
    return j, r.returncode, whole(p), left, same == want, r.stderr[-120:]
names = calls(suffix="", tag="errors")
jobs = [(n, k, e) for n, es in (("write", ("ENOSPC", "EIO", "EDQUOT", "EINTR")), ("close", ("EIO", "ENOSPC")), ("rename", ("EXDEV", "EACCES", "ENOSPC")), ("fchmod", ("EPERM",)), ("read", ("EIO",)), ("openat", ("EMFILE", "ENOSPC"))) for k in range(1, names.count(n) + 1) for e in es]
with cf.ThreadPoolExecutor(12) as pool:
    for j, code, ok, left, new, err in pool.map(inject, jobs):
        fails += 1
        # success has to mean the new text; failure has to say so and leave nothing behind
        if not ok or (code == 0) != new or (code != 0 and left and j[0] != "openat"): lost += 1; print("BAD after", j, "exit", code, "whole", ok, "new text", new, "left", left, err)
print("failures injected", fails, "wrong", lost); bad += lost
# A failed install after moving the input to f.bak should restore the original inode.
for blocked in (False, True):
    p = fresh(f"backup{blocked}")
    original = os.stat(f"{p}/f")
    args = ["strace", "-qq", "-o", "/dev/null", "-e", "inject=rename:error=ENOSPC:when=2"]
    if blocked: args += ["-e", "inject=renameat2:error=EEXIST:when=1"]
    r = subprocess.run([*args, NEW, "-i.bak", "s/old/new/", "f"], cwd=p,
                       env={**ENV, "BLOOD_SED_ORIGINAL": "/dev/null/sed"}, capture_output=True)
    name = "f.bak" if blocked else "f"
    message = b"Cannot restore f from f.bak" if blocked else b"Restored f from f.bak"
    if (r.returncode != 4 or r.stdout or b"No space left on device" not in r.stderr or message not in r.stderr
            or os.listdir(p) != [name] or not os.path.samestat(original, os.stat(f"{p}/{name}"))
            or open(f"{p}/{name}", "rb").read() != text):
        bad += 1; print("BAD backup recovery", blocked, r.returncode, r.stderr, os.listdir(p))
p = fresh("fsize"); r = subprocess.run([NEW, "-i", "s/old/new/", "f"], cwd=p, env=ENV, capture_output=True, preexec_fn=lambda: (resource.setrlimit(resource.RLIMIT_CORE, (0, 0)), resource.setrlimit(resource.RLIMIT_FSIZE, (100000, 100000)))); ok = whole(p) and r.returncode != 0
print("file size limit: exit", r.returncode, "whole", ok); bad += not ok
# readers during many edits never see a partial file
p = fresh("watch"); stop = []; torn = []
def watch():
    while not stop:
        try: b = open(f"{p}/f", "rb").read()
        except FileNotFoundError: torn.append("missing"); continue
        if len(b) != len(text) or b[-1:] != b"\n": torn.append(len(b))
ts = [threading.Thread(target=watch) for _ in range(3)]; [t.start() for t in ts]
for i in range(150): subprocess.run([NEW, "-i", "s/old/new/" if i % 2 == 0 else "s/new/old/", "f"], cwd=p, env=ENV)
stop.append(1); [t.join() for t in ts]; print("150 edits under 3 readers; partial reads", len(torn)); bad += len(torn)
# two editors at once: one of them wins, whole
p = fresh("race")
for i in range(60):
    open(f"{p}/f", "wb").write(text); a = [subprocess.Popen([NEW, "-i", f"s/old/{w}/", "f"], cwd=p, env=ENV) for w in ("AAA", "BBB")]; [x.wait() for x in a]
    b = open(f"{p}/f", "rb").read()
    if b not in (text.replace(b"old", b"AAA"), text.replace(b"old", b"BBB")): bad += 1; print("RACE left a mixed file")
print("60 pairs of editors done"); shutil.rmtree(d); sys.exit(bad > 0)
