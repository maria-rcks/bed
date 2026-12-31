"""How output flows: old beside new. sed_flow.py OLD NEW
Checks what has come out of a live pipe at a given moment, and how often a reader that leaves
early ends sed with SIGPIPE. Both programs are started under the name `sed`."""
import os, select, shutil, subprocess, sys, tempfile, time, concurrent.futures as cf

OLD, NEW = sys.argv[1:3]
ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8"}

def start(binary, args, **kw):
    return subprocess.Popen(["sed", *args], executable=binary, env=ENV, **kw)

def seen_while_open(binary, args, pieces):
    """Bytes that came out after each piece went in, with the input still open."""
    p = start(binary, args, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    os.set_blocking(p.stdout.fileno(), False)
    got, trail = b"", []
    for piece in pieces:
        p.stdin.write(piece); p.stdin.flush(); time.sleep(0.05)
        try: got += os.read(p.stdout.fileno(), 1 << 20)
        except BlockingIOError: pass
        trail.append(len(got))
    os.set_blocking(p.stdout.fileno(), True)
    rest = p.communicate()[0]
    return trail, got + rest, p.returncode

lines = b"".join(b"%d some text here\n" % i for i in range(4000))
def cut(n): return [lines[i:i + n] for i in range(0, min(len(lines), n * 14), n)]
exact = [b"x" * 4095 + b"\n", b"y" * 4095 + b"\n", b"z\n", b"q" * 9000 + b"\n", b"last"]
bad = 0
cases = [(a, p) for a in (["s/1/x/"], ["s/a/b/"], ["-n", "p"], [""], ["-n", "2,900p"], ["/9/d"], ["y/a/b/"], ["-n", "/1/{s/t/T/;p}"], ["$!N;s/\\n/,/"], ["G"], ["-n", "3p"])
         for p in (cut(1000), cut(4096), cut(300), cut(9000), exact)]
def flow(c): return c, seen_while_open(OLD, *c), seen_while_open(NEW, *c)
with cf.ThreadPoolExecutor(12) as pool:
    for (args, pieces), a, b in pool.map(flow, cases):
        if a != b:
            bad += 1; print("DIFF", args, len(pieces[0]), "old", a[0], a[2], "new", b[0], b[2])
print("flow cases", len(cases), "different", bad)

def left_in_pipe(binary, args, data):
    """What the next reader of the same full pipe finds after sed stopped early."""
    r, w = os.pipe(); os.write(w, data); os.close(w)
    p = start(binary, args, stdin=r, stdout=subprocess.PIPE); out = p.communicate()[0]
    rest = b""
    while piece := os.read(r, 1 << 16): rest += piece
    os.close(r)
    return out, p.returncode, rest
stops = [["1q"], ["5q"], ["$q"], ["2,3p;400q"], ["-n", "$p;300q"], ["N;N;q"], ["-s", "7q"], ["n;n;n;q3"], ["$!N;200q"], ["-n", "/99/{p;q}"], ["100Q"], ["-s", "$!d;q"], ["-n", "$=;170Q2"], ["240q"], ["241q"]]
n = 0
for args in stops:
    for data in (lines[:50000], b"x" * 4095 + b"\n" + lines[:9000], b"a\nb\n", b"", b"one", b"x" * 9000 + b"\ny\nz"):
        n += 1; a, b = left_in_pipe(OLD, args, data), left_in_pipe(NEW, args, data)
        if a != b: bad += 1; print("LEFT", args, len(data), "old", a[1], len(a[0]), len(a[2]), "new", b[1], len(b[0]), len(b[2]))
print("early stops", n)

# The next reader may share stdin.
for args in (["-u", "1q7"], ["-un", "/2/{p;q}"], ["--unbuffered", "N;Q3", "-"],
             ["-u", "$!q"], ["-uz", "1q"], ["-u", "s/1/x/;2q"],
             ["-us", "1q7"], ["-u", "-s", "$!q3", "-"], ["-usn", "=;$p"], ["-usz", "1q"],
             ["-n", "1F;1q"], ["-n", "1F;1q", "-"], ["-un", "1F;1q7"],
             ["-unz", "1F;1Q3", "-"], ["-nz", "F;p"], ["-usn", "1F", "-"],
             ["-n", "1F;1P;1q"], ["-un", "1F;1P;1q7", "-"], ["-unz", "1F;1P;1q"],
             ["-n", "1F;1d;2P"], ["-un", "1d;F;2q7", "-"], ["-unz", "F;1d;P;2Q3"],
             ["-n", "1F;1D;2P"], ["-un", "1D;F;2q7", "-"], ["-unz", "F;1D;P;2Q3"]):
    for data in (b"1\n2\n3\n", b"1\0two\0three", b"last", b""):
        a, b = left_in_pipe(OLD, args, data), left_in_pipe(NEW, args, data)
        if a != b: bad += 1; print("UNBUFFERED", args, data, a, b)
# A $ address peeks one byte ahead. Even on a seekable descriptor GNU leaves it consumed.
with os.fdopen(os.memfd_create("sed-flow"), "w+b", buffering=0) as stream:
    stream.write(lines)
    results = []
    for binary in (OLD, NEW):
        stream.seek(0)
        p = start(binary, ["-u", "$!q7"], stdin=stream, stdout=subprocess.PIPE)
        results.append((p.communicate()[0], p.returncode, stream.tell()))
    if results[0] != results[1]: bad += 1; print("UNBUFFERED OFFSET", results)
for args in (["-u", "s/1/x/"], ["-un", "p;$="], ["-u", "n"], ["-us", "n"]):
    pieces = [b"1\n", b"par", b"tial\n", b"last"]
    a, b = seen_while_open(OLD, args, pieces), seen_while_open(NEW, args, pieces)
    if a != b: bad += 1; print("UNBUFFERED FLOW", args, a, b)
with tempfile.TemporaryDirectory() as folder:
    path = os.path.join(folder, "input")
    with open(path, "wb") as f: f.write(b"first\nsecond\nlast")
    empty = os.path.join(folder, "empty")
    open(empty, "wb").close()
    other = os.path.join(folder, "other file α")
    with open(other, "wb") as f: f.write(b"one\ntwo\nthree\n")
    spelled = os.path.join(folder, ".", os.path.basename(other))
    nul = os.path.join(folder, "nul records")
    with open(nul, "wb") as f: f.write(b"one\0two")
    for flag in ("-n", "-un", "-sn", "-usn", "-nz", "-unz"):
        for name in (spelled, empty):
            p = start(NEW, [flag, "1F", name], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            expected = b"" if name == empty else os.fsencode(name) + (b"\0" if "z" in flag else b"\n")
            if p.communicate(timeout=5) != (expected, b"") or p.returncode != 0:
                bad += 1; print("SINGLE FILE NAME", flag, name, p.returncode)
    for args in (["-u", "1q7"], ["--unbuffered", "s/s/S/g"], ["-un", "N;P;Q3"],
                 ["-u", "-s", "2q7"], ["--unbuffered", "--separate", "-n", "=;$p"],
                 ["-us", "2q7", other], ["-usn", "1p;$=", other, empty],
                 ["-u", "-s", "n;p", other], ["-usn", "1,2p", other],
                 ["-us", "N;P", other], ["-us", "s/t/T/g", path, empty],
                 ["-un", "=;2,4p;$p", other, empty], ["-u", "2q7", other],
                 ["-u", "$!{3q5;}", other, empty], ["-un", "/two/,/second/p", other],
                 ["-u", "3n;p", other, empty], ["-un", "3{N;p;}", other],
                 ["--unbuffered", "-n", "$=", empty, other],
                 ["-un", "/three/h;/first/{g;p;}", other, empty],
                 ["-usn", "/three/h;/first/{g;p;}", other, empty],
                 ["-un", "1h;${g;p;}", other], ["-usn", "1h;${g;p;}", other],
                 ["-un", "x;p;4q7", other, empty], ["-usn", "x;p;2q7", other],
                 ["-u", "x", path, empty], ["-us", "x", path, empty],
                 ["-un", "H;${x;p;}", other, empty], ["-usn", "H;${x;p;}", other, empty],
                 ["-u", "G", empty, other], ["-us", "G", path, empty],
                 ["-un", "/last/H;/first/{G;p;}", path, empty],
                 ["-usn", "/last/H;/first/{G;p;}", path, empty],
                 ["-u", "H;G;2q7", other], ["-us", "G;h;$!d", other],
                 ["-un", "/t/s//bar/p", other, empty], ["-usn", "/t/s//bar/p", other, empty],
                 ["-un", "/t/s//bar/p;4q7", other, empty], ["-usn", "/t/s//bar/p;2q7", other],
                 ["-un", "/one/s//1/p;/first/s//2/p", other, empty],
                 ["-sn", "1F", other, empty], ["-usn", "1F", empty, other],
                 ["-sn", "$F", path, other], ["-usn", "$F", empty, spelled, empty],
                 ["-n", "$F"], ["-un", "$F"], ["-usn", "$F"],
                 ["-snz", "$F", nul, empty], ["-usnz", "$F", empty, nul], ["-s", "$F"],
                 ["-n", "$!F"], ["-un", "$!F"], ["-sn", "$!F", empty, spelled],
                 ["-usnz", "$!F", nul, empty], ["-sz", "$!F", empty, nul],
                 ["-n", "-e", "$F", "-e", "p"], ["-un", "-e", "$!F", "-e", "p"],
                 ["-sn", "$!F;p", path, empty, spelled], ["-usn", "$F;p", path, other],
                 ["-usnz", "$!F;p", nul, empty], ["-snz", "$F;p", nul, empty],
                 ["-snz", "1F", other, empty], ["-usn", "1F;2q7", other],
                 ["-sn", "1F;1Q3", empty, other],
                 ["-n", "F;p"], ["-n", "1F;1p"], ["-un", "p;F"], ["-un", "1p;1F"],
                 ["-n", "1F;1P;1q"], ["-unz", "P;F", nul, empty],
                 ["-n", "1F;1d;2P"], ["-usn", "1d;F;P", spelled, empty],
                 ["-snz", "F;1d;P", nul, empty],
                 ["-n", "1F;1D;2P"], ["-usn", "1D;F;P", spelled, empty],
                 ["-snz", "F;1D;P", nul, empty],
                 ["-sn", "1F;1p", spelled, empty], ["-usn", "p;F", empty, spelled],
                 ["-snz", "F;p", nul, empty], ["-usnz", "p;F", nul, empty],
                 ["-n", "1F", spelled], ["-un", "1F", empty, spelled],
                 ["-n", "3F;4F;4p", spelled, empty], ["-un", "=;F;p", spelled, empty],
                 ["-n", "F;p", path, empty, spelled], ["-unz", "p;F;=", nul, empty],
                 ["-un", "4F;4q7", spelled, empty],
                 ["-n", "/first/F"], ["-n", "/t/F;/t/p", spelled, empty],
                 ["-usn", "/^t/!F;/^t/!p", spelled, empty],
                 ["-sn", "/t/F;1p", spelled, empty], ["-un", "/two/F;/two/q7", spelled],
                 ["-nz", "/two/F;/two/p", nul, empty]):
        results = []
        for binary in (OLD, NEW):
            p = start(binary, [*args, path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            results.append((*p.communicate(timeout=5), p.returncode))
        if results[0] != results[1]: bad += 1; print("UNBUFFERED FILE", args, results)
    fifo = os.path.join(folder, "pipe")
    os.mkfifo(fifo)
    # Preflight must not open ordinary files twice or open files skipped by q.
    if trace := shutil.which("strace"):
        log = os.path.join(folder, "opens")
        for args, code, output, count in (
            (["-n", "-e", "F", "-e", "1q", "input", "empty"], 0, b"input\n", 1),
            (["-un", "/first/F;1q7", "input", "empty"], 7, b"input\n", 1),
            (["-un", "1q", "input", "empty"], 0, b"", 1),
            (["1q", "input"], 0, b"first\n", 1),
            (["-n", "1p", "input"], 0, b"first\n", 1),
            (["s/first/new/", "input"], 0, b"new\nsecond\nlast", 1),
            (["1q", "input", "empty"], 0, b"first\n", 1),
            (["/first/q7", "input", "empty"], 7, b"first\n", 1),
            (["1q", "input", "pipe"], 0, b"first\n", 1),
            (["p", "input", "missing"], 2, b"first\nfirst\nsecond\nsecond\nlast\nlast", 1),
            (["-n", "F", "input", "missing"], 2, b"input\n" * 3, 1),
        ):
            r = subprocess.run([trace, "-qq", "-e", "trace=open,openat", "-o", log,
                                os.path.abspath(NEW), *args], cwd=folder, env=ENV,
                               capture_output=True, timeout=5)
            with open(log) as f: opens = f.read()
            if (r.returncode != code or r.stdout != output or opens.count('"input"') != count
                    or '"empty"' in opens or '"pipe"' in opens):
                bad += 1; print("INPUT OPENS", args, r.returncode, opens)
        # Opening /dev/stdin on a regular file starts at zero without moving fd 0.
        with open(path, "rb", buffering=0) as stream:
            stream.seek(6)
            r = subprocess.run([trace, "-qq", "-e", "trace=open,openat", "-o", log,
                                os.path.abspath(NEW), "1q7", "/dev/stdin"], stdin=stream,
                               env=ENV, capture_output=True, timeout=5)
            with open(log) as f: opens = f.read()
            if ((r.returncode, r.stdout, r.stderr, stream.tell()) != (7, b"first\n", b"", 6)
                    or opens.count('"/dev/stdin"') != 1):
                bad += 1; print("STDIN OPENS", r, stream.tell(), opens)
    # A named pipe can be opened only once: whoever writes to it is gone after that.
    for args in (["-u", "s/./x/"], ["-ui", "1q"], ["-u", "p", path],
                 ["-us", "s/./x/"], ["-usi", "1q"], ["-us", "p", path],
                 ["-un", "/first/s//x/p", path], ["-sn", "1F", path], ["-usn", "1F", path],
                 ["-n", "1F"], ["-un", "1F"], ["-un", "F;p"], ["-n", "F;p", path],
                 ["-n", "/first/F", path]):
        results = []
        for binary in (OLD, NEW):
            writer = subprocess.Popen(["sh", "-c", 'printf "first\\nsecond\\nlast" > "$1"', "_", fifo], stderr=subprocess.DEVNULL)
            p = start(binary, [*args, fifo], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                results.append((*p.communicate(timeout=5), p.returncode))
            finally:
                p.kill(); p.wait(); writer.kill(); writer.wait()
        if results[0] != results[1]: bad += 1; print("NAMED PIPE", args, results)
    for args in (["-us", "p", path, path + ".missing"], ["-us", "1q", path, "-"],
                 ["-u", "p", path, path + ".missing"], ["-us", "h", path, "-"],
                 ["-u", "H;p", path, "-"], ["-us", "G", path, path + ".missing"],
                 ["-u", "p;s//x/", path, other], ["-us", "/first/!s//x/", path, other],
                 ["-u", "/first/Is//x/", path, other], ["-un", "/first/s//x/p", path, "-"],
                 ["-u", "x", path, path + ".missing"],
                 ["-n", "$F", path, other], ["-n", "p;$F", path, other],
                 ["-sn", "$F", "-"], ["-usn", "$F;1q", path, other], ["-si.bak", "$F", path],
                 ["-n", "$!F", path, other], ["-sn", "$!F", "-", path],
                 ["-usn", "$!F;1q", path], ["-si.bak", "$!F", path],
                 ["-n", "$F;p", path, other], ["-usn", "$!F;p", "-", path],
                 ["-n", "F;$p", path], ["-sn", "$F;1p", path], ["-n", "$!F;p;q", path],
                 ["-un", "$F;p"], ["-si.bak", "$F;p", path],
                 ["-n", "1F", path, "-"], ["-un", "F;p", path, path + ".missing"],
                 ["-sn", "1F", path, "-"], ["-sn", "1F", path, path + ".missing"],
                 ["-i.bak", "1F", path, other], ["-i.bak", "1F", path],
                 ["-n", "$F"], ["-un", "$F", "-"], ["-n", "1F", "-", "-"],
                 ["-n", "p;$F", path], ["-n", "F;N", "-"], ["-i.bak", "1F;1p", path],
                 ["-n", "P;$F", path], ["-un", "F;N;P", "-"], ["-n", "F;P", "-", path],
                 ["-n", "F;N;D", path], ["-un", "1d;$F", "-"], ["-n", "1d;F", "-", path],
 ["-un", "1D;$F", "-"], ["-i.bak", "F;D", path],
                 ["-n", "/first/F;//p", path], ["-n", "/first/F;$p", path, other],
                 ["-n", "/first/,/last/F", path], ["-n", "/./F", path],
                 ["-i.bak", "/first/F", path], ["-un", "/first/F", path, "-"],
                 ["-u", "p", path, "-"], ["-usi.bak", "d", path, other]):
        results = []
        kept = {name: open(name, "rb").read() for name in (path, other)}
        for binary in (OLD, NEW):
            p = start(binary, args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            results.append((*p.communicate(timeout=5), p.returncode, *(open(name, "rb").read() for name in (path, other))))
            for name in (path, other):
                with open(name, "wb") as f: f.write(kept[name])
                if os.path.exists(name + ".bak"): os.unlink(name + ".bak")
        if results[0] != results[1]: bad += 1; print("MANY FILES", args, results)
    for args in (["-u", "s/first/ok/;2q7"], ["-us", "s/first/ok/;2q7"]):
        results = []
        for binary in (OLD, NEW):
            with os.fdopen(os.open(fifo, os.O_RDWR | os.O_NONBLOCK), "r+b", buffering=0) as stream:
                p = start(binary, [*args, fifo], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                try:
                    stream.write(b"first\n")
                    first = os.read(p.stdout.fileno(), 32) if select.select([p.stdout], [], [], 5)[0] else None
                    stream.write(b"second\nlast\n")
                    results.append((first, *p.communicate(timeout=5), p.returncode, stream.read(32)))
                finally:
                    p.kill(); p.wait()
        if results[0] != results[1]: bad += 1; print("UNBUFFERED FIFO", args, results)

def left_early(binary, args, size, rounds=150):
    n = 0
    for _ in range(rounds):
        p = start(binary, args, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        h = subprocess.Popen(["head", "-1"], stdin=p.stdout, stdout=subprocess.DEVNULL); p.stdout.close()
        try: p.stdin.write(lines[:size]); p.stdin.close()
        except BrokenPipeError: pass
        h.wait(); n += p.wait() == -13
    return n
for args in (["s/1/x/"], ["-n", "p"]):
    for size in (3000, 7000, 20000, 60000):
        print("SIGPIPE of 150", args, size, "old", left_early(OLD, args, size), "new", left_early(NEW, args, size))
sys.exit(bad > 0)
