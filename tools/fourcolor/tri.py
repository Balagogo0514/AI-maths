"""隨機三角剖分（discharge.py、five.py、listcolor.py、threecolor.py 與 grotzsch.py 共用）。

N[a] 是字典 {鄰居: 依方向轉一格的下一個鄰居}；rot(N) 轉成每個頂點依序排好的鄰居清單。
"""
import random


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


def shuffle(N, k, lo=5):
    """隨機嘗試翻轉 k 次邊，保持平面、沒有重邊、度數至少 lo。"""
    n = len(N)
    for _ in range(k):
        a = random.randrange(n)
        if len(N[a]) <= lo:
            continue
        b = random.choice(list(N[a]))
        if len(N[b]) <= lo:
            continue
        c, d = N[a][b], N[b][a]
        if c == d or d in N[c]:
            continue
        # 三角形 abc、bad：拿掉 ab，換成 cd
        N[a][d] = c
        N[b][c] = d
        del N[a][b]
        del N[b][a]
        N[c][a] = d
        N[c][d] = b
        N[d][b] = c
        N[d][c] = a
