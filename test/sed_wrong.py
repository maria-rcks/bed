"""Scripts that are broken a little: OLD and NEW must refuse the same ones, with the same message and exit
code, and leave the same file behind. sed_wrong.py OLD NEW SECONDS WORKERS [SEED]
What GNU refuses and we ran would change files that should stay as they are.
Some of the scripts have the command `e`, which starts programs, so PATH leads nowhere here."""
import resource, sys, os, random, subprocess, time, tempfile, shutil, multiprocessing as mp
OLD, NEW = sys.argv[1:3]; SECS, WORKERS = float(sys.argv[3]), int(sys.argv[4]); SEED = int(sys.argv[5]) if len(sys.argv) > 5 else int(time.time())
# every escape, everywhere a script can have one
SWEEP = [f"s/{b}/X/g" for b in ("[:]", "[^:]", "[::]", "[^::]", "[:::]", "[:-]", "[-:]", "[:a]", "[a:]", "[^:a]", "[^a:]", "[:a:]", "[^:a:]", "[:]:]", "[]:]", "[^]:]", "[:a-c]", "[:a-c:]", "[a:b:]", "[:a b:]", "[.]", "[..]", "[^.]", "[.a]", "[.a.]", "[=]", "[==]", "[^=]", "[=a]", "[=a=]", "[^=a=]", "[:.]", "[.:]", "[:=:]", "[:[:]", "[[:]", "[[:]]", "[[::]]", "[:[:alpha:]]", "[[:alpha:]:]", "[:[:alpha:]:]", "[^:]*:", "[:/]", "[^:/]*", "[:\\n]", "[:\\]", "[:\\]:]", "a\\{300\\}", ".\\{999\\}", ".\\{1000\\}", ".\\{1001\\}", "a{300}", "[a-c]{1000}", "(a){300}", ".{0,90}")] + [f.replace("@", "\\" + c) for c in map(chr, range(33, 127)) for f in ("s/@/X/g", "s/[@]/X/g", "s/[ @b]*$//", "s/[^@]/X/g", "s/x/@/", "s/x/a@b/g", "y/x/@/", "y/@/x/", "a\\\na@b", "a b@", "i\\\n@b", "c\\\nx@", "/@/d", "/[@]/d", "s/x@*/X/", "s/(@)/<\\1>/", "s/a@/X/I")]
CLASSES = ["alpha", "digit", "alnum", "upper", "lower", "space", "blank", "punct", "print", "graph", "cntrl", "xdigit", "foo", "a", "", "Space", "word"]
KNOWN = r"""s/[:space:]*$//|/[:digit:]/d|s/[^:space:]//|/[:]/d|/[::]/d|/[:a:]/d|/[.a.]/d|/[=a=]/d|/[[.a.]]/d|/[[=a=]]/d|/[[.space.]]/d|/[[:foo:]]/d|/[[:alpha:]/d|/[a-[:digit:]]/d|/[[:digit:]-z]/d|/[z-a]/d|/[a-c-e]/d|/[a-/d|/[]/d|/[^]/d|/[]a/d|0,/\(a\1\)/d|s/\(a\1\)/X/|s/\((\1)x\)/Y/|s/\1/X/|s/\(a\)\2/X/|s/\(a\)/\2/|s/a/\1/|s/a\{2,1\}/X/|s/a\{1/X/|s/a\{x\}/X/|s/a\{,2\}/X/|s/a\{99999\}/X/|s/\(a/X/|s/a\)/X/|s/a\/X/|s/*a/X/|s/\(*a\)/X/|s/a**/X/|s/^*a/X/|s/a/X/gg|s/a/X/pp|s/a/X/2 3|s/a/X/0|s/a/X/q|s/a/X|s/a|s|y/ab/c/|y/a/b|y/a\bc/xyz/|d d|dp|pd|p;;p|p;}|{p|{p}}|{;}|}|!!d|1!!d|1!d|1,d|,2d|1,2,3d|0d|0,2d|0,/a/d|0~0d|2~0d|1,~0d|1,+d|+1d|~2d|$!N;$!D|b nowhere|t|:|: |:a b|:a;ba|b;p|1:a|=x|1,2=|a|a\|a foo|i|1,2i x|1,2a x|$a|c|1,2c x|q5|q 5|1,2q|Q|l 5|L|r|w|e|F|z|v|v 9.9|v 4.2|n;n|k|k5|/a/I,/b/Id|/a/Xd|/a/,/b/,d|/a|\|a|b\xaxd|\nand|#n|# x|s/a/b/;#c|s/a/b/#c|s/a/b/ ; p|s/a/\n/|s/a/\cX/|s//X/|//d|s/\n/X/|N;P;D|1,3{p;d|1,3{p;d}|1,3{p;d};|1,3{p;d}p|s/a/&\|s/\(a\|b\)\{2\}/X/|s/[[:space:]/X/|s/[[:space:]]/X/|s/[a\]]/X/|s/[\n]/X/|s/[\]/X/|s/\q/X/|s/\-/X/|s/\{/X/|s/\+/X/|s/a\{2\}\{3\}/X/|s/a*\{2\}/X/|s/a\?\+/X/|s/\(\)/X/|s/\(\|a\)/X/|s/a\|\|b/X/|s/x\(^a\)/X/|s/\(a$\)x/X/|s,a\,b,X,|s,a[,]b,X,|s a b |s;a;b;|s\a\b\|s|a|b|2,1p|2,1!p|s/$)./X/|/$)./!d|s/$)*./X/|s/$)\+/X/|s/a$b/X/|s/a^b/X/|s/$a/X/|s/.*\B/X/g|s/a}*\B/X/g|s/[a$]*\B/X/g|s/\B/X/|s/x*\b/X/g|s/\`a/X/|:a b;ba|:a}|: a;ba|ba x|:a#b|#np|a\text|a \  text|s+a\+b+X+|s/a/x/M|//d|/a/!s//X/|$,1p|/x/,1d|0,5p|1,0p|--debug|--help""".replace("s|a|b", "s\x00a\x00b").split("|") + [r"s/\(^x\)\+/Y/", r"s/\(b\|^a\)\+/Y/", r"s/\(^a\)\{1,\}/Y/", r"s/\(^a\)\{0,2\}/Y/", r"s/\(^ \)\+/Y/", r"s/\(a$\)*/Y/", "s/(^a)+/Y/", "s/(^a|b)*/Y/", "s/(a$)?/Y/g", "s/^a|b$/Y/g", "s/a|^b/Y/", r"s/^a\|x/Y/g", r"s/\(\ba\)*/Y/g", r"s/\(a\>\)\+/Y/", r"s/\(a*\)\1/Y/", r"s/\(.\)\1/Y/g", "/a/Is//Y/", r"s/\(a\{1,2\}\)\{0,2\}/[\1]/", r"s/a\(a\+\)\{0,2\}/[\1]/", r"s/\(b\)\+\|ab/[\1]/g", r"s/b\{1,\}$\|\(b\)/[\1]/", r"/\(a\)*/s//[\1]/", "/A/I{s//Y/}", "s/^$|*a/X/", "s/$|*./X/", "s/a$|b/X/", r"s/a$\|b/X/"]
ALPHA = ["[", "]", "[:", ":]", "[[:", ":]]", "(", ")", "\\(", "\\)", "\\", "{", "}", "\\{", "\\}", "*", "+", "?", "\\+", "\\?", "|", "\\|", "^", "$", ".", ",", ";", "!", "/", "-", "a", "x", "1", "2", "0", "\\1", "\\2", "\\n", "\\t", "\\w", "\\b", "&", "g", "p", "I", "M", "e", "w", "d", "s", "y", "=", " ", "\n", "#", "~", "%", ":", "=", "é", "[=a=]", "[.-.]", "a-z", "z-a", "{2,1}", "{1,2}", "\\{2,1\\}", "\\'", "\\`", "\\c", "\\x41", "\\d065", "\\o101", "\\q", "\\/"]
def valid(r, ere):
    o, c, b = ("(", ")", "") if ere else ("\\(", "\\)", "\\")
    def atom(d=0):
        k = r.random()
        if k < .4: return r.choice("abx1 :.") if r.random() < .8 else "\\" + r.choice(".*[]$^/wWsSbBnt")
        if k < .65: return "[" + r.choice(["", "^"]) + "".join(r.choice(["a", "b", "x", "0-9", "a-c", "[:" + r.choice(CLASSES[:12]) + ":]", ":", ":", ".", "=", " ", "-" if r.random() < .3 else "z"]) for _ in range(r.randint(1, 3))) + "]"
        if k < .8 and d < 3: return o + "".join(atom(d + 1) + rep() for _ in range(r.randint(1, 2))) + (b + "|" + atom(d + 1) if r.random() < .3 else "") + c
        if k < .85: return "\\" + r.choice("12")
        return r.choice(["foo", "pass", "ab", "."])
    def rep(): return r.choice(["", "", "", "", "*", b + "+", b + "?", b + "{" + r.choice(["2", "1,", "0,1", "1,3"]) + b + "}"])
    def rx(): return ("^" if r.random() < .15 else "") + "".join(atom() + rep() for _ in range(r.randint(1, 3))) + ("$" if r.random() < .15 else "")
    def ad(): return r.choice(["", "", "", "1", "2", "$", "0,/" + rx() + "/", "/" + rx() + "/", "/" + rx() + "/I", "1,3", "2,$", "/" + rx() + "/,/" + rx() + "/", "/" + rx() + "/,+1", "1~2", "2,~2", "2!", "$!"])
    def cm(d=0):
        k = r.random()
        if k < .05: x = r.choice("|,#.+&(*[;:% "); return ad() + "s" + x + rx().replace("/", x if r.random() < .3 else "\\" + x) + r.choice(["", "\\" + x, "a"]) + x + r.choice(["X", "\\" + x, "&"]) + x + r.choice(["", "g"])
        if k < .5: return ad() + "s/" + rx() + "/" + "".join(r.choice(["X", "&", "\\1", "\\2", "-", "\\n", "\\U", "\\E"]) for _ in range(r.randint(0, 2))) + "/" + r.choice(["", "", "g", "2", "p", "I", "gI", "2g", "w /dev/stdout", "w out"])
        if k < .75: return ad() + r.choice("dpnNDPhHgGx=qQz")
        if k < .8: return ad() + "y/" + r.choice(["ab/xy", "a\\n/x ", "\\/a/xy", "a\\\\/xy", "ab/\\nx", "a\\t/xy", "a:/:a"]) + "/"
        if k < .9 and d < 2: return ad() + "{" + ";".join(cm(d + 1) for _ in range(r.randint(1, 2))) + r.choice([";", ""]) + "}"
        return r.choice(["w out", ":l", "bl", "tl", "b", "t", "a\\\nmore", "a more", "$i\\\nx", "1c\\\ny", "#c", "1i\\foo", "$a\\  two", "a \\  x", "2c\\\n\\tt", "a  a\\tb", "i\\\n  one\\\ntwo", "1a x\\", "a\\\n\\  y", "i\\text", "c\\\n"])
    return r.choice([";", "\n", ";"]).join(cm() for _ in range(r.choice([1, 1, 1, 2, 3])))
def hurt(r, s):
    for _ in range(r.choice([0, 1, 1, 1, 2, 3])):
        i = r.randrange(len(s) + 1); k = r.random()
        if k < .3 and s: s = s[:i] + s[i + 1:]
        elif k < .7: s = s[:i] + r.choice(ALPHA) + s[i:]
        elif k < .85 and s: j = min(len(s), i + r.randint(1, 4)); s = s[:i] + s[i:j] * 2 + s[j:]
        elif s: j = r.randrange(len(s) + 1); a, b = min(i, j), max(i, j); s = s[:a] + s[b:]
        if r.random() < .15: s = s.replace("[[:", "[:").replace(":]]", ":]")
    return s.replace("\0", "")
def child(w, q):
    r = random.Random(SEED * 1000 + w); d = tempfile.mkdtemp(prefix="sw", dir="/dev/shm"); os.chdir(d); end = time.time() + SECS; n = refused = 0; bad = []; known = [(s.replace("\0", "|"), e, i) for s in KNOWN + SWEEP for e in (0, 1) for i in (0, 1)][w::WORKERS]
    while (time.time() < end or known) and len(bad) < 6:
        if known: s, ere, inplace = known.pop()
        else: ere = r.random() < .5; s = hurt(r, valid(r, ere)); inplace = r.random() < .5
        text = b"".join(r.choice([b"class Spec:\n", b"    pass\n", b"x\n", b"aab x1\n", b"\n", b"foo bar: digit\n", b"a:b\n", "caf\u00e9 ab\n".encode(), b"off value conf  \n", b"a\fb\vc\ad\te\r\n", b"\\x [w] {2} ^$ .*\n", b"a$)b $)z\n", b"$|a ab cd\n", b"aab xxa  a\n", b"  xx aa\n", b"b\xf8\x88\x80\x80\x80c \xfc\x84\x80\x80\x80\x80\n" if r.random() < .3 else b"xx\n"]) for _ in range(r.randint(1, 6))); text = text if r.random() < .8 else text[:-1]
        env = {"PATH": "/nonexistent", "LC_ALL": r.choice(["C", "C.UTF-8", "C.UTF-8", "en_US.UTF-8"])}; a = (["-n"] if r.random() < .3 else []) + (["-E"] if ere else []) + ([r.choice(["-i", "-i", "-i", "-i.bak"])] if inplace else []) + (["-s"] if r.random() < .05 else []) + (["-z"] if r.random() < .05 else []) + (["-e"] if s.startswith("-") or r.random() < .3 else []) + [s, "f"]; res = []
        for b in (OLD, NEW):
            open("f", "wb").write(text)
            try:
                p = subprocess.run(["sed"] + a, executable=b, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=3, preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (3_000_000, 3_000_000)))
                # What the command `e` starts says things in any order.
                res.append(("still running",) if p.returncode < 0 else (p.returncode, p.stdout, b"" if b"sh: " in p.stderr or b" copied" in p.stderr else p.stderr, {x: open(x, "rb").read() for x in sorted(os.listdir(".")) if os.path.isfile(x)}))
            except (subprocess.TimeoutExpired, ValueError): res.append(("still running",))
            for x in os.listdir("."): x != "f" and os.path.isfile(x) and os.unlink(x)
        n += 1; refused += res[0][0] not in (0, "still running")
        # Some patterns with many repeats take GNU longer than anyone waits.
        if res[0] != res[1] and res[0][0] != "still running": bad.append((a, env["LC_ALL"], text, *res))
    shutil.rmtree(d); q.put((n, refused, bad))
if __name__ == "__main__":
    q = mp.Queue(); ps = [mp.Process(target=child, args=(w, q)) for w in range(WORKERS)]; [p.start() for p in ps]; res = [q.get() for _ in ps]; [p.join() for p in ps]; bad = [b for x in res for b in x[2]]
    print("seed", SEED, "scripts", sum(x[0] for x in res), "refused by the original", sum(x[1] for x in res), "different", len(bad))
    for a, l, t, x, y in sorted(bad, key=lambda b: len(str(b[0])))[:14]: print(a, l, t, "\n   old", x[:4], "\n   new", y[:4])
    sys.exit(bool(bad))
