"""Going over to the original in the middle of a stream: OLD beside NEW with writers that wait,
readers that leave, files as standard input, and a look at what stays running.
sed_over.py OLD NEW"""
import sys, os, subprocess, time, tempfile, concurrent.futures as cf
OLD, NEW = sys.argv[1:3]; bad = 0; d = tempfile.mkdtemp(); os.chdir(d)
big = b"".join(b"line %d some text\n" % i for i in range(60000)); odd = "caf\u00e9 \u00c9 d\u00e9j\u00e0\n".encode()
open("mid", "wb").write(big + odd + big); open("one", "wb").write(odd); open("end", "wb").write(big + odd[:-1]); open("lax", "wb").write(b"abc\n\xed\xa0\x80x\nabc\n")
ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8"}
LINES = r"""cat mid | SED 's/\w/X/g' | md5sum
SED 's/\w/X/g' mid | md5sum
SED 's/\w/X/g' < mid | md5sum
SED -n '/\bcaf/p' mid; echo $?
cat mid | SED -n '/[[:alpha:]]é/p'; echo $?
cat mid | SED -E 's/(\w+) (\w+)/\2 \1/; /^x/d; $d' | md5sum
cat mid | SED '$s/\w/Z/;s/e.t/&&/' | tail -2
cat end | SED 's/\w/X/' | tail -c 20 | od -c
SED 's/\w/X/' end | tail -c 20 | od -c
cat one | SED 's/\w/X/3'
SED 's/./X/2' lax | od -c
cat lax | SED 's/./X/2' | od -c
cat lax lax mid | SED -n 's/a./<&>/p' | od -c | tail -3
cat mid | SED 's/\w/X/' | head -1; echo ${PIPESTATUS[*]}
yes 'é' | SED 's/\w/X/' | head -2
yes 'e' | SED 's/\w/X/' | head -2
(cat mid; yes é) | SED 's/\w/X/' | head -60003 | tail -2
(SED -n 's/\w/X/p' | tail -1; cat) < mid
SED -s 's/\w/X/' mid mid | md5sum
SED 's/\w/X/' one mid | md5sum
SED -z 's/\w/X/' mid | md5sum
printf 'a\0é\0b' | SED -z 's/\w/X/' | od -c
SED -e 's/\w/X/' -e 'a\' -e 'more' one
SED '/\w/i\  text' one
SED '#n' one; SED '#n
/\w/p' one
SED -n -E -e '/\w+/p;p' < one
SED 's/\w/X/' one > /dev/full; echo $?
printf 'a\0b c\nd\0e\n' | SED 's/.*/\U&/' | od -c
printf 'a\0b c\nd\0e\n' > nul; SED 's/.*/\U&/' nul | od -c; SED -i 's/[a-z]/\u&/g' nul; od -c nul
printf 'A\0B C\nD\0E\n' | SED 's/B/\L&x&/;s/.*/\L&/' | od -c
printf 'ab\0cd\0' | SED -z 's/.*/\U&/' | od -c
printf 'ab\nc\0d\nef\n' > nul; SED 's/\(.*\)/\U\1/' nul nul | od -c
(ulimit -n 3; cat mid | SED 's/\w/X/' | md5sum); (ulimit -n 4; SED 's/\w/X/' mid | md5sum)
(ulimit -u 1; cat mid | SED 's/\w/X/' | md5sum) 2>&1 | grep -c .
SED 's/\w/X/' mid > /dev/full; echo $?
BLOOD_SED_ORIGINAL=/nonexistent SED -z 's/[a-z]*_[0-9]*/X/g' mid > /dev/full; echo $?
tr '\n' '\0' < mid | BLOOD_SED_ORIGINAL=/nonexistent SED -z 's/[a-z]*_[0-9]*/X/g' > /dev/full; echo $?
cat one | SED 's/\w/X/' >&-; echo $?
(ulimit -n 5; cat mid | SED 's/\w/X/' | md5sum)
SED 's/\w/X/' <(cat mid) | md5sum
cp one ed; SED -i 's/\w/X/' ed; cat ed
SED '2q;s/\w/X/' mid | md5sum
SED -n '/caf\w/,+1p' mid
SED 'y/abc/xyz/;s/\w$/!/' mid | md5sum
cat mid | SED -n '$=;/\w/!p' | md5sum
cat mid | BLOOD_TOOLS_OFF=1 SED 's/\w/X/' | md5sum""".split("\n")
cases = []
for l in LINES:
    if l == "/\\w/p' one": cases[-1] += "\n" + l
    else: cases.append(l)
def sh(b, c, **k): return subprocess.run(["bash", "-c", 'SED() { (exec -a sed "$BIN" "$@"); }; ' + c], env={**ENV, "BIN": b}, capture_output=True, timeout=60, stdin=subprocess.DEVNULL, **k)
for c in cases:
    x, y = sh(OLD, c), sh(NEW, c)
    if (x.returncode, x.stdout, x.stderr) != (y.returncode, y.stdout, y.stderr): bad += 1; print("DIFF", c, "\n   old", x.returncode, x.stdout[-200:], x.stderr[-120:], "\n   new", y.returncode, y.stdout[-200:], y.stderr[-120:])
print("command lines", len(cases), "different", bad)
# all of this proves something only if NEW does the first part itself: with nothing in the original's
# place, the lines before the odd one still come out
own = 0; M = ENV | {"BLOOD_SED_ORIGINAL": "/nonexistent"}; FIRST = b"".join(b"Xine %d\n" % i for i in range(20000))
for how in ("cat f | SED 's/\\w/X/'", "SED 's/\\w/X/' f", "SED 's/\\w/X/' < f", "SED -E 's/(\\w)/X/;/^$/d' f", "SED '$!s/\\w/X/' f"):
    open("f", "wb").write(FIRST.replace(b"X", b"l") + "\u00e9\n".encode() + b"end\n"); o = subprocess.run(["bash", "-c", 'SED() { (exec -a sed "$BIN" "$@"); }; ' + how], env=M | {"BIN": NEW}, capture_output=True).stdout
    own += o == FIRST
print("first part done here", own, "of 5"); bad += own != 5
# a writer that waits: every line has to come out when it does from the original, here with 4,096 bytes a line
def pace(b, script, lines):
    p = subprocess.Popen(["sed", script], executable=b, env=ENV, stdin=subprocess.PIPE, stdout=subprocess.PIPE); os.set_blocking(p.stdout.fileno(), False); seen = []
    for l in lines: p.stdin.write(l); p.stdin.flush(); time.sleep(.15); seen.append(len(p.stdout.read() or b""))
    p.stdin.close(); p.wait(timeout=5); seen.append(len(p.stdout.read() or b"")); return seen, p.returncode
a, e = b"x" * 5000 + b"\n", ("\u00e9" * 2500 + "\n").encode(); jobs = [(s, l) for s in ("s/\\w/X/", "s/x./--/", "/\\bzz/d") for l in ([a, a, e, a, e], [e, a, a], [a, a, a], [a, b"\xed\xa0\x80" + a, a, a], [b"a\n", "\u00e9\n".encode(), b"b\n"])]
with cf.ThreadPoolExecutor(8) as P: res = list(P.map(lambda j: (pace(OLD, *j), pace(NEW, *j)), jobs))
wrong = 0
for (s, l), (x, y) in zip(jobs, res):
    # the hand-over empties the buffer early, so the blocks end elsewhere; less than one is held back either way
    if x[1] != y[1] or sum(x[0]) != sum(y[0]) or any(sum(y[0][:i]) <= sum(x[0][:i]) - 4096 for i in range(len(x[0]))): wrong += 1; print("PACE", s, [len(q) for q in l], x, y)
print("waiting writers", len(jobs), "different", wrong); bad += wrong
# what goes wrong around the hand-over: both programs in the same trouble
import socket, struct, signal, threading
for n in (signal.SIGINT, signal.SIGHUP, signal.SIGTERM):
    if signal.getsignal(n) == signal.SIG_IGN: signal.signal(n, signal.SIG_DFL)  # started in the background or by nohup: children would ignore them too
S = "s/\\w/X/"; HALF = b"".join(b"line %d\n" % i for i in range(20000)); FULL = HALF + "\u00e9\n".encode() + HALF
def start(b, stdin, args=(S,), out=subprocess.PIPE): return subprocess.Popen(["sed", *args], executable=b, env=ENV, stdin=stdin, stdout=out, stderr=subprocess.PIPE)
def under(b, what, script=S):
    """The file loses its name, or its place to another, while the reader is slow."""
    w = tempfile.mkdtemp(); f = f"{w}/f"; open(f, "wb").write(FULL); p = start(b, subprocess.DEVNULL, (script, f)); time.sleep(.25)
    if what != "delete": open(f + ".new", "wb").write(b"other\n" * (200000 if what == "longer" else 3))
    {"replace": lambda: os.rename(f + ".new", f), "longer": lambda: os.rename(f + ".new", f), "delete": lambda: os.unlink(f), "forbid": lambda: os.chmod(f, 0)}[what]()
    o, e = p.communicate(timeout=20); return p.returncode, o, e.replace(w.encode(), b"")
def reset(b, parts, script=S, args=()):
    """Standard input is a socket that sends PARTS and is then reset."""
    l = socket.socket(); l.bind(("127.0.0.1", 0)); l.listen(1); c = socket.create_connection(l.getsockname()); a, _ = l.accept(); p = start(b, a.fileno(), (*args, script)); a.close(); got = []; t = threading.Thread(target=lambda: got.extend(p.communicate(timeout=20))); t.start()
    for x in parts: c.sendall(x); time.sleep(.2)
    c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0)); c.close(); t.join(); l.close(); return p.returncode, *got
def leave(b, script=S):
    """The reader leaves while the writer is silent but still there. How long until sed ends, roughly."""
    p = start(b, subprocess.PIPE, (script,))
    def feed():
        try: p.stdin.write(FULL); p.stdin.flush()
        except BrokenPipeError: pass
    w = threading.Thread(target=feed, daemon=True); w.start(); p.stdout.read(300000); time.sleep(.2); p.stdout.close(); t = time.time()
    try: p.wait(timeout=6)
    except subprocess.TimeoutExpired: p.kill(); return "still there", None
    return p.returncode, "soon" if time.time() - t < 1 else "late"
def killed(b, sig):
    """sed is killed in the second half: what it ends with, and whether a later write still finds a reader."""
    r, w = os.pipe(); p = start(b, r, out=subprocess.DEVNULL); os.close(r); os.write(w, "a\n\u00e9\nb\n".encode()); time.sleep(.25); p.send_signal(sig); p.wait(timeout=5); time.sleep(.1)
    try: os.write(w, b"x\n"); again = "written"
    except BrokenPipeError: again = "no reader"
    os.close(w); return p.returncode, again
odd = "\u00e9 odd\n".encode(); T = [(f"{w} {s}", lambda b, w=w, s=s: under(b, w, s)) for w in ("replace", "longer", "delete", "forbid") for s in (S, "s/x./--/", "/\\bq/d")]
T += [(f"reset {n} {s}", lambda b, x=x, s=s: reset(b, x, s)) for n, x in (("after odd", [b"a\n", odd, b"b\nc\n"]), ("in a line", [b"a\n", odd, b"b\nhalf"]), ("no odd", [b"a\nb\n", b"c\n"]), ("no odd, half", [b"a\n", b"half"]), ("many", [HALF, odd, HALF]), ("many, no odd", [HALF, HALF])) for s in (S, "s/a/b/", "/\\w/!d;s/b/c/;$!n" if n == "none" else "s/b/&&/2")]
def pour(w):
    try: os.write(w, FULL); os.write(w, FULL)
    except BrokenPipeError: pass  # the reader left, as some of these do
    finally: os.close(w)
def childless(b, how):
    """Whoever starts sed ignores SIGCHLD, as some servers do."""
    r, w = os.pipe(); p = subprocess.Popen(["bash", "-c", 'trap "" CHLD; exec -a sed "$BIN" "s/\\w/X/"' if how != "limit" else 'trap "" CHLD; ulimit -f 1; exec -a sed "$BIN" "s/\\w/X/" > out.$$'], env=ENV | {"BIN": b}, stdin=r, stdout=subprocess.PIPE, stderr=subprocess.PIPE, preexec_fn=lambda: signal.signal(signal.SIGCHLD, signal.SIG_IGN)); os.close(r)
    t = threading.Thread(target=pour, args=(w,), daemon=True); t.start()
    if how == "leave": p.stdout.read(300000); p.stdout.close()
    try: p.wait(timeout=15) if how == "leave" else p.communicate(timeout=15)
    except subprocess.TimeoutExpired: p.kill(); return "still there"
    return p.returncode
signal.signal(signal.SIGPIPE, signal.SIG_IGN); T += [(f"no SIGCHLD, {h}", lambda b, h=h: (childless(b, h),)) for h in ("leave", "all", "limit")]
T += [(f"leaves {s}", lambda b, s=s: leave(b, s)) for s in (S, "s/a/b/")] + [(f"killed by {k}", lambda b, k=k: killed(b, k)) for k in (signal.SIGKILL, signal.SIGTERM, signal.SIGINT, signal.SIGHUP)]
with cf.ThreadPoolExecutor(6) as P: res = list(P.map(lambda t: (t[1](OLD), t[1](NEW)), T))
wrong = 0
for (n, _), (x, y) in zip(T, res):
    if x != y: wrong += 1; print("TROUBLE", n, "\n   old", *(str(q)[-90:] if isinstance(q, bytes) else q for q in x), "\n   new", *(str(q)[-90:] if isinstance(q, bytes) else q for q in y))
print("in trouble", len(T), "different", wrong); bad += wrong
# the original, running as a child, is killed: that has to show
r, w = os.pipe(); p = start(NEW, r); os.close(r); os.write(w, "a\n\u00e9\nb\n".encode()); time.sleep(.3); kids = [k for t in os.listdir(f"/proc/{p.pid}/task") for k in open(f"/proc/{p.pid}/task/{t}/children").read().split()]
for k in kids: os.kill(int(k), signal.SIGKILL)
p.wait(timeout=5); os.close(w); print("child killed:", len(kids), "ends with", p.returncode); bad += len(kids) != 1 or p.returncode != -9
# nothing stays behind once the reader has left, even while the writer is silent
p = subprocess.run(["bash", "-c", '(printf "a\\n\u00e9\\n"; sleep 3) | (exec -a sed "$BIN" "s/\\w/X/") | cat; echo done'], env={**ENV, "BIN": NEW}, capture_output=True, timeout=20)
def argv(pid):
    try: return open(f"/proc/{pid}/cmdline").read().split("\0")
    except OSError: return []
left = sum(argv(x)[:2] == ["sed", "s/\\w/X/"] for x in os.listdir("/proc") if x.isdigit()); print("left running", left); bad += left != 0 or p.stdout != "X\nX\ndone\n".encode()
sys.exit(bad > 0)
