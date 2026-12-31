"""Random scripts, options and input through /usr/bin/sed and NEW; prints every difference.
sed_fuzz.py NEW SECONDS WORKERS [SEED]
Input arrives as a file, a pipe or a shared file, whose leftover offset is compared too."""
import sys,os,random,subprocess,time,tempfile,shutil,multiprocessing as mp
NEW=sys.argv[1]; SECS=float(sys.argv[2]); W=int(sys.argv[3]); SEED=int(sys.argv[4]) if len(sys.argv)>4 else int(time.time())
O='/usr/bin/sed'; EDGES=float(os.environ.get('EDGES','.06'))
WORDS=['a','ab','foo','bar','x','  ','\t','é','日本','😀','A','Foo','1','23','/','.','*','[x]','$','^','\\','&','}',';','a,b','k=v','#','\x7f']
def line(r):
    s=''.join(r.choice(WORDS) for _ in range(r.randint(0,7))).encode()
    if r.random()<.06: s+=r.choice([bytes([r.choice([0xff,0xc3,0x80,0xe2,0])])+r.choice([b'',b'z']),b'\xed\xa0\x80b',b'\xf5\x80\x80\x80a',b'\xf4\x90\x80\x80',b'\xe0\x80\x80'])
    if r.random()<.05: s+=b'\r'
    return s
def nuls(r,b):
    # NUL bytes at the start, in the middle and at the end of some lines
    out=[]
    for x in b:
        for _ in range(r.choice([0,0,0,1,1,2])): i=r.choice([0,len(x),r.randint(0,len(x))]); x=x[:i]+b'\0'*r.choice([1,1,3])+x[i:]
        out.append(x)
    return out
def data(r):
    k=r.random()
    if k<.05: return b''
    n=r.choice([1,2,3,5,9,20]) if k<.9 else r.choice([400,3000])
    b=[line(r) for _ in range(min(n,30))]; b=(b*(n//len(b)+1))[:n]
    if r.random()<.35: b=[x.decode('utf8','ignore').encode('ascii','ignore') for x in b]
    if r.random()<.25: b=nuls(r,b)
    return b'\n'.join(b)+(b'' if r.random()<.3 else b'\n')
def atom(r,ere):
    return r.choice(['a','b','o','foo','x','1',' ','=',',','.','[a-z]','[0-9]','[^a]','[^,]','[ab]','[[:space:]]','[[:alpha:]]','[]x]','[a\\]','\\.','\\/','\\*','\\t','\\s','\\w','\\S','\\b','é','日','\\$','\\[','&','-','#','%'] + (['(a|b)','(foo)','(a*)','a|x','(x|xa)(b*)'] if ere else ['\\(a\\|b\\)','\\(foo\\)','\\(a*\\)','+','?','|','{','\\(x\\)\\(b*\\)']))
def edges(r,ere):
    # Edges of words, mostly beside a letter that must be there.
    o,c,b=('(',')','') if ere else ('\\(','\\)','\\'); w=lambda: r.choice(['a','foo','x','A','1','b','bar','_','ab'])
    e=lambda q: r.choice([q,q,'\\b'])
    return r.choice([lambda:e('\\<')+w()+e('\\>'),lambda:e('\\<')+w(),lambda:w()+e('\\>'),lambda:e('\\<')+o+w()+b+'|'+w()+c+e('\\>'),lambda:o+e('\\<')+w()+c+atom(r,ere),lambda:w()+e('\\>')+atom(r,ere)+e('\\<')+w(),lambda:e('\\<')+w()+r.choice(['*',b+'+',b+'?',b+'{0,2'+b+'}'])+atom(r,ere),lambda:'.*'+e('\\<')+w(),lambda:'^'+e('\\<')+w()+e('\\>')+'$',lambda:e('\\<')+w()+e('\\>')+b+'|'+w(),lambda:w()+e('\\>')+e('\\<')+w()])()
def rx(r,ere):
    if r.random()<EDGES: return edges(r,ere)
    if r.random()<.06:
        o,c,b=('(',')','') if ere else ('\\(','\\)','\\'); q=lambda: r.choice(['*',b+'+',b+'?',b+'{1,2'+b+'}',b+'{0,3'+b+'}','',''])
        return r.choice(['','^'])+o+r.choice(['é*','é'+b+'?'+b+'|a','日*é*','a*','ab','a*b*','a'+b+'|','x*'+b+'|b',o+'a*'+c+'b','[a-z]*',' *','.*,','b'+b+'?'])+c+q()+r.choice(['','x','[^a]','b',',','$'])+r.choice(['',o+'a*'+c+q()])
    if r.random()<.08: return r.choice(['.*','^.*$','[^x]*','.','\\(.*\\)' if not ere else '(.*)','.*a','a.*'])
    s='^' if r.random()<.2 else ''
    for _ in range(r.randint(1,3)):
        s+=atom(r,ere)
        if r.random()<.3: s+=r.choice(['*','*']+(['+','?','{2}','{1,2}','{0,1}'] if ere else ['\\+','\\?','\\{2\\}','\\{1,\\}']))
    if r.random()<.2: s+='$'
    if r.random()<.03: s+=r.choice(['$\\s','$x','x^a','(a$|b)','$[^a]','^$^'] if ere else ['$\\s','x^a'])
    if r.random()<.02: s+=r.choice(['\\1','\\(','(','[','\\','**','{','\\{1'])
    return s
def repl(r):
    return ''.join(r.choice(['X','','&','\\1','\\2','[&]','\\n','\\t','a b','\\&','\\U&','\\u&','\\L\\1\\E','\\U\\1x&','\\l&','\\u\\L&','\\E','é','\\/','-']) for _ in range(r.randint(0,3)))
def addr(r,ere):
    k=r.random()
    if k<.35: return str(r.choice([0,1,2,3,5,8,20,399,400,5000]))
    if k<.5: return '$'
    if k<.9: return '/'+rx(r,ere).replace('/','x')+'/'+r.choice(['','','','','I','M'])
    if k<.95: return '%d~%d'%(r.randint(0,4),r.randint(0,4))
    return '\\,'+rx(r,ere).replace(',','x')+','
def addrs(r,ere):
    k=r.random()
    if k<.35: return ''
    a=addr(r,ere)
    if k<.75: a+=','+r.choice([addr(r,ere),addr(r,ere),'+%d'%r.randint(0,4),'~%d'%r.randint(0,4)])
    if r.random()<.12: a+=r.choice(['!',' ! '])
    return a
def cmd(r,ere,d=0):
    k=r.random(); a=addrs(r,ere)
    if k<.35:
        c=r.choice(['/','/','|',',','#'])
        f=''.join(r.sample(['g','p','2','I','','','3','M'],r.randint(0,2)))
        return a+'s'+c+rx(r,ere).replace(c,'x')+c+repl(r).replace(c,'y')+c+f
    if k<.62: return a+r.choice(['p','p','d','p','='])
    if k<.74: return a+r.choice('nNDPhHgGxzF')
    if k<.79: return a+r.choice(['q','Q','q5','Q3','q 2'])
    if k<.84: return a+r.choice(['y/abo/xyz/','y/abo/ABO/','y/a\\n/\\nb/'])
    if k<.9: return a+r.choice(['a','i','c'])+r.choice([' text\n','\\\ntwo\\\nlines\n','foo\n','\\  lead\n','\n'])
    if k<.95 and d<2: return a+'{'+';'.join(cmd(r,ere,d+1) for _ in range(r.randint(1,3)))+r.choice(['}',';}','\n}'])
    if k<.97: return ':a;'+r.choice(['N;$!ba;s/\\n/,/g','s/x/y/;ta','/a$/{N;ba}'])
    if r.random()<.5: return r.choice([a+'s//X/'+r.choice(['','g','p']),'//'+r.choice('pd='),a+'s/a/b/;s//c/','/a/s//<&>/g','/a/,//p','//,/b/d','/a/!s//x/','2{/b/d};s//q/','/x/b;//p','$!{s/o/0/};//d'])
    return r.choice([a+'k',a+'l','}','{',a,a+'p x','#n\np','s/a/b','w','r nofile',a+'pp',a+'p;;p','# note\np'])
def script(r,ere):
    if r.random()<.25:
        n=lambda:str(r.choice([1,2,3,5,7,10,399,400,2999,3000,9999]))
        return r.choice([f'{n()},{n()}p',f'{n()}p',f'{n()},$p',f'{n()}p;{n()}p',f'{n()},{n()}p;{n()}q',f'{n()},{n()}d',f'{n()}q',f'{n()}{{p;q}}',f'${r.choice("pd")}'])
    return r.choice([';','\n']).join(cmd(r,ere) for _ in range(r.choice([1,1,1,2,3])))
def show(x,y):
    j=next((i for i in range(min(len(x[1]),len(y[1]))) if x[1][i]!=y[1][i]),min(len(x[1]),len(y[1])))
    return [(z[0],'@%d/%d'%(j,len(z[1])),z[1][max(0,j-25):j+35],z[2][:110],z[3]) for z in(x,y)]
def child(w,q):
    r=random.Random(SEED*1000+w); D=tempfile.mkdtemp(prefix='sf'); end=time.time()+SECS; n=0;bad=[]
    while time.time()<end and len(bad)<8:
        ere=r.random()<.4; s=script(r,ere); a=[]
        if r.random()<.6: a.append('-n')
        if ere: a.append(r.choice(['-E','-r']))
        if r.random()<.06: a.append(r.choice(['-s','-z','-z','-z','-u','--posix','-nE','--quiet','--bogus','-l5']))
        a+=['-e',s] if r.random()<.2 else [s]
        if r.random()<.05: a+=['-e',script(r,ere)] if '-e' in a else []
        k=r.random(); files=[]; b=data(r); mode='stdin'
        if k<.55:
            mode='file'; open(D+'/f1','wb').write(b); files=['f1']
            if r.random()<.2: open(D+'/f2','wb').write(data(r)); files.append('f2')
            if r.random()<.04: files.insert(r.randint(0,len(files)),r.choice(['nope','.','-']))
        elif k<.75: mode='shared'
        env={'PATH':'/usr/bin:/bin','LC_ALL':r.choice(['C.UTF-8']*5+['C','C','en_US.UTF-8'])}
        res=[]
        for b_ in(O,NEW):
            try:
                if mode=='shared':
                    with open(D+'/in','wb') as f: f.write(b)
                    with open(D+'/in','rb') as f:
                        p=subprocess.run(['sed']+a+files,executable=b_,stdin=f,capture_output=True,cwd=D,env=env,timeout=10); left=os.lseek(f.fileno(),0,1)
                else:
                    p=subprocess.run(['sed']+a+files,executable=b_,input=b,capture_output=True,cwd=D,env=env,timeout=10); left=0
                res.append((p.returncode,p.stdout,p.stderr,left))
            except subprocess.TimeoutExpired: res.append(('timeout',b'',b'',0))
            except ValueError: res=None; break
        if not res: continue
        n+=1
        if res[0]!=res[1]: bad.append((a+files,env['LC_ALL'],mode,b[:120],show(*res)))
    shutil.rmtree(D); q.put((n,bad))
if __name__=='__main__':
    q=mp.Queue(); P=[mp.Process(target=child,args=(w,q)) for w in range(W)]
    [p.start() for p in P]; R=[q.get() for _ in P]; [p.join() for p in P]
    bad=[b for r in R for b in r[1]]; print('seed',SEED,'cases',sum(r[0] for r in R),'different',len(bad))
    for a,l,m,b,(x,y) in sorted(bad,key=lambda z:len(str(z[0])))[:22]: print(a,l,m,b,'\n   gnu  ',x,'\n   blood',y)
    sys.exit(bool(bad))
