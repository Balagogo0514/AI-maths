"""三個小構形的可約性（圖論 §8.12 的 84／240／732 表格）。不需要 Coq。"""
from itertools import product,combinations
def reduc(n,inn,E):
    ring=[(i,(i+1)%n) for i in range(n)]
    cols=[c for c in product(range(4),repeat=n) if all(c[a]!=c[b] for a,b in ring)]
    def ext(c):
        for x in product(range(4),repeat=inn):
            v=list(c)+list(x)
            if all(v[a]!=v[b] for a,b in E): return True
        return False
    good={c for c in cols if ext(c)};hist=[len(good)]
    def nc(k):  # noncrossing partitions of A segs 0..k-1 ; B seg i lies between A i and i+1
        def parts(L):
            if not L: yield [];return
            f,*r=L
            for m in range(len(r)+1):
                for s in combinations(r,m):
                    rest=[x for x in r if x not in s]
                    for p in parts(rest): yield [(f,)+s]+p
        def cross(p):
            for a,b in combinations(p,2):
                for x,y in combinations(a,2):
                    if len({x<z<y for z in b})>1:return True
            return False
        for p in parts(list(range(k))):
            if cross(p):continue
            bl={x:i for i,b in enumerate(p) for x in b}
            # B segs i,j joined iff no A block separates them
            def sep(i,j):
                return any(len({(i<x<=j) for x in b})>1 for b in p)
            B=[];
            for j in range(k):
                for b in B:
                    if not sep(b[0],j): b.append(j);break
                else:B.append([j])
            yield p,B
    NC={k:list(nc(k)) for k in range(0,n//2+1)}
    pair=[((0,1),(2,3)),((0,2),(1,3)),((0,3),(1,2))]
    def step(c):
        for P in pair:
            sw={};[sw.update({a:b,b:a}) for a,b in P]
            cl=[c[i] in P[0] for i in range(n)]
            if len(set(cl))==1:
                if tuple(sw[x] for x in c) in good:return True
                continue
            st=next(i for i in range(n) if cl[i] and not cl[i-1])
            segs=[];cur=None
            for t in range(n):
                i=(st+t)%n
                if cur is None or cl[i]!=cl[(i-1)%n]:cur=[];segs.append(cur)
                cur.append(i)
            A=segs[0::2];Bs=segs[1::2];k=len(A);allok=True
            for p,B in NC[k]:
                blocks=[[v for s in b for v in A[s]] for b in p]+[[v for s in b for v in Bs[s]] for b in B]
                f=False
                for m in range(1<<len(blocks)):
                    d=list(c)
                    for i,b in enumerate(blocks):
                        if m>>i&1:
                            for v in b:d[v]=sw[d[v]]
                    if tuple(d) in good:f=True;break
                if not f:allok=False;break
            if allok:return True
        return False
    while 1:
        new={c for c in cols if c not in good and step(c)}
        if not new:break
        good|=new;hist.append(len(good))
    return len(cols),hist
# Birkhoff diamond: ring 0..5, a=6 b=7 c=8 d=9
E=[(6,5),(6,0),(6,1),(6,7),(6,8),(7,1),(7,2),(7,8),(7,9),(8,4),(8,5),(8,9),(9,2),(9,3),(9,4)]
print("diamond",reduc(6,4,E))
print("single deg4",reduc(4,1,[(4,i) for i in range(4)]))
print("single deg5",reduc(5,1,[(5,i) for i in range(5)]))
