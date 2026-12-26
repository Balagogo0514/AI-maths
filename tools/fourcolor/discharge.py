"""放電規則的實測（圖論 §8.12）。用法：python3 discharge.py <種子> <張數>

讀 Coq 印出的 rules.out 與 quizzes.out，在隨機三角剖分（度數都至少 5）上搬電荷，
檢查總和是否為 120，以及每個正電荷頂點的兩步之內有沒有 633 種構形之一。
隨機圖由球面網格反覆翻轉邊得到，不是均勻抽樣；這是佐證，不是證明。
"""
import re,random,sys,collections
seed=int(sys.argv[1]);count=int(sys.argv[2]);random.seed(seed)
def parse(t):
    tok=re.findall(r'[A-Za-z]\w*|[()]',t);p=0
    def atom():
        nonlocal p
        x=tok[p];p+=1
        if x=='(':
            r=[]
            while tok[p]!=')':r.append(atom())
            p+=1;return r if len(r)>1 else r[0]
        return x
    r=[]
    while p<len(tok):r.append(atom())
    return r if len(r)>1 else r[0]
def split(f):
    s=open(f).read();s=s[s.index('[::')+3:s.rindex(']')];return s.split(';')
rg=lambda x:(int(x[2]),99 if x[3]=='9' else int(x[3]))
def part(e):
    L=[]
    while e!='Pnil':
        k=e[0];n={'Pcons':0,'Pcons6':1,'Pcons7':2,'Pcons8':3}[k]
        if n==0:L.append((rg(e[1]),rg(e[2]),()))
        else:L.append(((5+n,5+n),rg(e[1]),tuple(rg(x) for x in e[2:2+n])))
        e=e[-1]
    return L
rules=[part(parse(t)) for t in split('rules.out')]
qz=[]
for t in split('quizzes.out'):
    t=t.strip();a=t.index(',');qz.append(parse(t[a+1:t.rindex(')')]))
assert len(rules)==71 and len(qz)==633
# triangulation as rotation system
def geo(f):
    ph=(1+5**.5)/2;V=[(0,s,t*ph) for s in(1,-1) for t in(1,-1)];V+=[(a,b,0) for (_,a,b) in V[:4]]+[(b,0,a) for (_,a,b) in V[:4]]
    d=lambda a,b:sum((x-y)**2 for x,y in zip(a,b))
    F=[(i,j,k) for i in range(12) for j in range(i) for k in range(j) if all(abs(d(V[a],V[b])-4)<1e-6 for a,b in((i,j),(j,k),(i,k)))]
    P={};Fs=[]
    def g(p):
        q=tuple(round(x,6)+0.0 for x in p);return P.setdefault(q,len(P))
    det=lambda a,b,c:a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
    for a,b,c in F:
        A,B,C=V[a],V[b],V[c]
        if det(A,B,C)<0:B,C=C,B
        pt=lambda i,j:g(tuple((A[k]*(f-i-j)+B[k]*i+C[k]*j)/f for k in range(3)))
        for i in range(f):
            for j in range(f-i):
                Fs.append((pt(i,j),pt(i+1,j),pt(i,j+1)))
                if i+j<f-1:Fs.append((pt(i+1,j),pt(i+1,j+1),pt(i,j+1)))
    N=[{} for _ in P]
    for a,b,c in Fs:N[a][b]=c;N[b][c]=a;N[c][a]=b   # nxt around vertex
    return N
def rot(N):
    R=[]
    for d in N:
        s=next(iter(d));L=[s];x=d[s]
        while x!=s:L.append(x);x=d[x]
        assert len(L)==len(d);R.append(L)
    return R
def shuffle(N,k):
    n=len(N)
    for _ in range(k):
        a=random.randrange(n)
        if len(N[a])<6:continue
        b=random.choice(list(N[a]))
        if len(N[b])<6:continue
        c=N[a][b];d=N[b][a]
        if d in N[c]:continue
        # triangles a b c , b a d -> c d
        N[a][d]=c;N[b][c]=d;del N[a][b];del N[b][a]
        N[c][a]=d;N[c][d]=b;N[d][b]=c;N[d][c]=a
def charge(R,rs):
    deg=[len(r) for r in R];pos=[{v:i for i,v in enumerate(r)} for r in R]
    ch=[60-10*d for d in deg];by=collections.defaultdict(list)
    for r in rs:by[len(r)].append(r)
    ok=lambda v,q:q[0]<=deg[v]<=q[1]
    used=0
    for u,r in enumerate(R):
        n=len(r)
        for i in range(n):
            for p in by.get(n,()):
                for k,(s,h,fan) in enumerate(p):
                    v=r[(i+k)%n]
                    if not ok(v,s):break
                    if h!=(5,99) or fan:
                        j=pos[v][u];m=deg[v];rv=R[v]
                        # prev spoke is next after u
                        assert rv[(j+1)%m]==r[(i+k-1)%n]
                        if not ok(rv[(j+2)%m],h) or any(not ok(rv[(j+3+t)%m],q) for t,q in enumerate(fan)):break
                else:
                    ch[u]-=1;ch[r[(i+2)%n]]+=1;used+=1
    return ch,used
def finder(R):
    deg=[len(r) for r in R];pos=[{v:i for i,v in enumerate(r)} for r in R]
    e=lambda x:(x[1],x[0])
    def mk(sg):
        fi=lambda x:(x[0],R[x[0]][(pos[x[0]][x[1]]-sg)%deg[x[0]]])
        node=lambda x:e(fi(x))
        L=lambda x:node(e(node(x)));Rr=lambda x:node(e(x))
        def walk(x,q,out):
            if q=='Qask0':return True
            k=q[0]
            def chk(y,a):
                out.append(y[0]);return deg[y[0]]==int(a[2:])
            if k=='Qask1':return chk(x,q[1])
            if k=='QaskL':return chk(x,q[1]) and walk(L(x),q[2],out)
            if k=='QaskR':return chk(x,q[1]) and walk(Rr(x),q[2],out)
            if k=='QaskLR':return chk(x,q[1]) and walk(L(x),q[2],out) and walk(Rr(x),q[3],out)
            if k=='QaskLL':
                y=L(x);return chk(e(node(y)),q[1]) and walk(L(y),q[2],out)
            y=Rr(x);return chk(y,q[1]) and walk(Rr(y),q[2],out)
        return walk
    W=[mk(1),mk(-1)]
    def find(v):
        B={v}|set(R[v]);B2=set(B)
        for x in list(B):B2|=set(R[x])
        for idx,q in enumerate(qz):
            for x0 in B2:
                if deg[x0]!=int(q[1][1][2:]):continue
                for y0 in R[x0]:
                    if y0 in B2:
                        for w in W:
                            o=[]
                            if w((x0,y0),q[1],o) and w((y0,x0),q[2],o) and set(o)<=B2 and len(set(o))==len(o):return idx+1,o
        return None
    return find
if __name__=='__main__':
    R=rot(geo(1));c,_=charge(R,rules);assert c==[10]*12 and finder(R)(0)[0]==1  # 正二十面體
    st=collections.Counter();mx=0;dg=collections.Counter();cfs=collections.Counter();dg0=collections.Counter()
    for _ in range(count):
        f=random.choice([2,3,4,5]);N=geo(f);shuffle(N,random.choice([20,100,1000,8000]));R=rot(N)
        n=len(R);assert sum(map(len,R))==6*n-12
        c,u=charge(R,rules);assert sum(c)==120;st['tri']+=1;st['v']+=n;st['moves']+=u;mx=max(mx,max(c))
        fnd=finder(R);memo={}
        for v in range(n):
            dg0[len(R[v])]+=1
            if c[v]>0:
                st['pos']+=1;dg[len(R[v])]+=1;r=fnd(v);memo[v]=r
                if r:st['found']+=1;cfs[r[0]]+=1
                else:st['MISSING']+=1
        c1,_=charge(R,rules[:2]);assert sum(c1)==120
        for v in range(n):
            if c1[v]>0:
                st['r1pos']+=1
                if v not in memo:memo[v]=fnd(v)
                if not memo[v]:st['r1missing']+=1;st['r1miss_deg%d'%len(R[v])]+=1
    import json;print(json.dumps({'seed':seed,**st,'posdeg':dict(sorted(dg.items())),'maxdeg':max(dg0)}))
