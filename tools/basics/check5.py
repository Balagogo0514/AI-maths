# 重算 docs/NP.md、Game-Theory.md、Percolation.md、Riemannian-Geometry.md 標「已驗證」的敘述。需要 numpy、scipy；數字不符以非 0 結束。
import itertools as it, math, random, sys
import numpy as np
from scipy.ndimage import label
from scipy.optimize import brentq
bad = 0
def ck(name, got, want, tol=0):
    global bad
    g, w = (np.ravel(np.array(x, float)) for x in (got, want)); ok = g.shape == w.shape and bool(np.all(abs(g - w) <= tol)); bad += not ok
    print('相符' if ok else '不符', name, '' if ok else f'算出 {np.round(g, 6).tolist()}，筆記寫 {w.tolist()}')
r = random.Random(0)
# ── NP
C = [(1, 2, -3), (-1, 2, 3), (1, -2, 3)]; sat = lambda C, a: all(any(a[abs(l) - 1] == (l > 0) for l in c) for c in C)
ck('NP §2.1 真值表', [sat(C, a) for a in it.product((False, True), repeat=3)], [1, 0, 0, 1, 0, 1, 1, 1])
def vc(C, n):
    """建歸約圖，回傳有沒有大小 n+2m 的頂點覆蓋。"""
    V = [s * i for i in range(1, n + 1) for s in (1, -1)] + [(j, k) for j in range(len(C)) for k in range(3)]; ix = {v: i for i, v in enumerate(V)}
    E = [(i, -i) for i in range(1, n + 1)] + [((j, a), (j, b)) for j in range(len(C)) for a, b in ((0, 1), (0, 2), (1, 2))] + [((j, k), C[j][k]) for j in range(len(C)) for k in range(3)]
    E = [(1 << ix[a]) | (1 << ix[b]) for a, b in E]
    def go(k, S):
        e = next((e for e in E if not e & S), None)
        return e is None or k > 0 and any(go(k - 1, S | b) for b in (e & -e, e & (e - 1)))
    return go(n + 2 * len(C), 0)
ok = sats = 0
for _ in range(200):
    F = [tuple(r.choice((1, -1)) * v for v in r.choices((1, 2), k=3)) for _ in range(r.randint(4, 7))]
    s = any(sat(F, a) for a in it.product((False, True), repeat=2)); sats += s; ok += vc(F, 2) == s
ck('NP §2.2 歸約正確的公式數、其中可滿足的', [ok, sats], [200, 186])
W = [[0, 10, 15, 20], [10, 0, 35, 25], [15, 35, 0, 30], [20, 25, 30, 0]]
ck('NP §2.3 三條環路', sorted(sum(W[a][b] for a, b in zip((0,) + p, p + (0,))) for p in it.permutations((1, 2, 3)))[::2], [80, 95, 95])
ck('NP §2.4 和為 9 的子集數', sum(sum(c) == 9 for k in range(7) for c in it.combinations((3, 34, 4, 12, 5, 2), k)), 2)
ck('NP §11.7 2^√n 超過 n³ 的位置', brentq(lambda n: math.sqrt(n) - 3 * math.log2(n), 50, 5000), 853, 1)
ck('NP §11.7 n=100、10,000 時 log10', [math.log10(2) * 10, 6, math.log10(2) * 100, 12], [3.01, 6, 30.1, 12], .01)
ck('NP §5 隨機賦值滿足的子句比例', sum(sat([(1, 2, 3)], a) for a in it.product((False, True), repeat=3)) / 8, 7 / 8)
# ── 賽局
A = np.array([[0, -1, 1], [1, 0, -1], [-1, 1, 0.]])
x = np.array([.4, .3, .3]); y = np.array([.3, .4, .3]); lx, ly = np.log(x), np.log(y); sx = np.zeros(3); D = []; Av = []
sm = lambda z: np.exp(z - z.max()) / np.exp(z - z.max()).sum()
for t in range(1, 20001):
    x, y = sm(lx), sm(ly); sx += x; D.append(abs(x - 1/3).max()); Av.append(abs(sx / t - 1/3).max()); lx, ly = lx + .05 * A @ y, ly + .05 * A @ x
ck('賽局 §10.2 目前策略離均衡：第 1、1,000、5,000 步', [D[0], max(D[900:1000]), max(D[4900:5000])], [.067, .115, .521], 1e-3)
ck('賽局 §10.2 平均策略離均衡：第 100、1,000、20,000 步', [Av[99], Av[999], Av[19999]], [.038, .005, .003], 5e-4)
u = lambda b, v=(10, 4, 2), c=(200, 199, 0): (lambda o: (v[0] - (b[o[o.index(0) + 1]] if o.index(0) < 2 else 0)) * c[o.index(0)])(sorted(range(3), key=lambda i: -b[i]))
ck('賽局 §10.6 GSP：誠實出價 10 與改出 3', [u((10, 4, 2)), u((3, 4, 2))], [1200, 1592])
ok = 0
for _ in range(20000):
    v, b, o = r.random(), r.random(), max(r.random() for _ in range(3)); ok += (v - o if v > o else 0) >= (v - o if b > o else 0) - 1e-15
ck('賽局 §7 第二價格：誠實不吃虧的次數', ok, 20000)
G = {('進', '合'): (3, 3), ('進', '戰'): (-1, -1), ('不', '合'): (0, 5), ('不', '戰'): (0, 5)}
NE = [k for k in G if all(G[k][0] >= G[a, k[1]][0] for a in '進不') and all(G[k][1] >= G[k[0], b][1] for b in '合戰')]
ck('賽局 §5.1 兩個純策略均衡', [('進', '合') in NE, ('不', '戰') in NE, len(NE)], [1, 1, 2])
v = {0: 0, 1: 0, 2: 0, 4: 0, 3: 5, 5: 4, 6: 3, 7: 9}
ck('賽局 §8 圖中的 Shapley 值', [sum(v[sum(1 << j for j in o[:o.index(i) + 1])] - v[sum(1 << j for j in o[:o.index(i)])] for o in it.permutations(range(3))) / 6 for i in range(3)], [3.5, 3, 2.5], 1e-12)
ck('賽局 §6 門檻', brentq(lambda d: 3 / (1 - d) - 5 - d / (1 - d), .01, .9), .5, 1e-9)
# ── 滲流
def cross(p, L, n, g): 
    c = 0
    for _ in range(n):
        q, _k = label(g.random((L, L)) < p); c += len(np.intersect1d(q[0][q[0] > 0], q[-1][q[-1] > 0])) > 0
    return c / n
g = np.random.default_rng(0); T = {(L, p): cross(p, L, 400, g) for L in (16, 64, 256) for p in (.55, .5927, .63)}
print('     貫通比例', T)
ck('滲流 §4.3 臨界點的貫通比例', [T[L, .5927] for L in (16, 64, 256)], [.5] * 3, .08); ck('滲流 §4.3 L=256 在 0.55、0.63', [T[256, .55], T[256, .63]], [0, 1], .01)
M = {}
for L in (32, 64, 128, 256): M[L] = np.mean([np.bincount(label(g.random((L, L)) < .592746)[0].ravel())[1:].max() for _ in range(600)])
ck('滲流 §3.1 最大團的分形維數（模擬）', np.polyfit(np.log(list(M)), np.log(list(M.values())), 1)[0], 91 / 48, .03)
def dual(L):
    """(L+1)×L 的鍵滲流左右貫通：窮舉全部邊。"""
    R, K = L, L + 1; E = [((i, j), (i, j + 1)) for i in range(R) for j in range(K - 1)] + [((i, j), (i + 1, j)) for i in range(R - 1) for j in range(1, K - 1)]; c = 0
    for m in range(1 << len(E)):
        S = {(i, 0) for i in range(R)}; ch = True; e = [E[k] for k in range(len(E)) if m >> k & 1]
        while ch:
            ch = False
            for a, b in e:
                if (a in S) != (b in S): S |= {a, b}; ch = True
        c += any(i[1] == K - 1 for i in S)
    return c / (1 << len(E))
ck('滲流 §10.2 自對偶長方形的貫通機率（1、5、13 條邊）', [dual(1), dual(2), dual(3)], [.5, .5, .5])
d, be, nu, df, eta = 2, 5/36, 4/3, 91/48, 5/24
ck('滲流 §3.1 縮放關係（2D）', [d - be/nu, 1 + d/df, 2*df - d, 1/(nu*df)], [df, 187/91, 2 - eta, 36/91], 1e-12)
ck('滲流 §3.1 縮放關係（3D）', [3 - .418/.875, 1 + 3/2.523, 2*2.523 - 3, 1/(.875*2.523)], [2.523, 2.189, 2.046, .445], .01)
R = lambda p: 1 - (1 - p*p)**2; ps = brentq(lambda p: R(p) - p, .3, .9)
ck('滲流 §4.2 b=2 的固定點、斜率、ν', [ps, 4*ps - 4*ps**3, math.log(2) / math.log(4*ps - 4*ps**3)], [.618, 1.528, 1.635], 1e-3)
ck('滲流 §4.2 四格中有一列全滿', sum(.7**sum(a) * .3**(4 - sum(a)) for a in it.product((0, 1), repeat=4) if a[0] and a[1] or a[2] and a[3]), R(.7), 1e-12)
for z in (3, 4, 6):
    e = 1e-5; p = 1/(z-1) + e; s = brentq(lambda s: 1 - s - (1 - p + p*(1 - s)**(z-1)), 1e-7, .9); ck(f'滲流 §10.3 Bethe z={z} 的係數（格點）', p*(1 - (1 - s)**z)/e, 2*z/(z-2), 1e-2)
fin = lambda R0: brentq(lambda s: s - 1 + math.exp(-R0*s), 1e-6, 1)
ck('滲流 §6.2 R0=1.5、2、3 的最終比例', [fin(1.5), fin(2), fin(3)], [.583, .797, .941], 1e-3)
def sir(R0, N=2000):
    S, I = N - 1, 1
    while I:
        if r.random() < R0*S/N / (R0*S/N + 1): S -= 1; I += 1
        else: I -= 1
    return 1 - S/N
Z = [sir(2) for _ in range(2000)]; ck('滲流 §6.3 R0=2 小規模熄滅的比例、大爆發的平均規模', [np.mean([z < .1 for z in Z]), np.mean([z for z in Z if z >= .1])], [.5, .797], .025)
def er(N, k):
    p = list(range(N))
    def f(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for _ in range(int(k*N/2)): p[f(r.randrange(N))] = f(r.randrange(N))
    return np.bincount([f(i) for i in range(N)]).max() / N
ck('滲流 §7.1 ER 最大團（平均度 0.5、1.5、2）', [er(100000, k) for k in (.5, 1.5, 2)], [0, .583, .797], .01)
ck('滲流 §12.5 鍵滲流門檻：三角、正方、六角', [2*math.sin(math.pi/18), .5, 1 - 2*math.sin(math.pi/18)], [.3473, .5, .6527], 1e-4)
q = np.exp(g.exponential(size=10**6)); ck('滲流 §8.2 指數分布取 e 次方：P(X>10)、P(X>100)', [np.mean(q > 10), np.mean(q > 100)], [.1, .01], .001)
lg = lambda x: 1/(1 + math.exp(-x)); ck('滲流 §9.3 十步全對：單步 0.5、0.8、0.95', [.5**10, .8**10, .95**10], [.001, .107, .599], 1e-3)
# ── 黎曼
def geo(f, x, v, T, n=4000):
    """積分 d²x/dt² = f(x, v)，RK4。"""
    h = T/n; z = np.concatenate([x, v]); F = lambda z: np.concatenate([z[len(x):], f(z[:len(x)], z[len(x):])])
    for _ in range(n): a = F(z); b = F(z + h/2*a); c = F(z + h/2*b); e = F(z + h*c); z = z + h/6*(a + 2*b + 2*c + e)
    return z
S = lambda x, v: np.array([math.sin(x[0])*math.cos(x[0])*v[1]**2, -2/math.tan(x[0])*v[0]*v[1]])
xyz = lambda t, p: np.array([math.sin(t)*math.cos(p), math.sin(t)*math.sin(p), math.cos(t)])
z = geo(S, [math.pi/2, 0], [-math.sin(.7), math.cos(.7)], 2.); e1 = xyz(math.pi/2, 0); e2 = np.array([0, math.cos(.7), math.sin(.7)])
ck('黎曼 §6.2 測地線方程與大圓的差距', np.linalg.norm(xyz(z[0], z[1]) - (math.cos(2)*e1 + math.sin(2)*e2)), 0, 1e-9)
def gauss(E, G, u, h=1e-3):
    """ds² = E(u)du² + G(u)dv² 的高斯曲率。"""
    s = lambda u: math.sqrt(E(u)*G(u)); Gp = lambda u: (G(u + h) - G(u - h))/2/h; return -(Gp(u + h)/s(u + h) - Gp(u - h)/s(u - h))/2/h/2/s(u)
ck('黎曼 §8.5 曲率：球、半平面、常態分布', [gauss(lambda t: 1, lambda t: math.sin(t)**2, .8), gauss(lambda y: 1/y**2, lambda y: 1/y**2, 1.3), gauss(lambda s: 2/s**2, lambda s: 1/s**2, 1.3)], [1, -1, -.5], 1e-4)
def ang(A, B, C): 
    p, q = B - A*(A @ B), C - A*(A @ C); return math.acos(p @ q / np.linalg.norm(p) / np.linalg.norm(q))
ok = 0
for _ in range(1000):
    P = g.normal(size=(3, 3)); P /= np.linalg.norm(P, axis=1)[:, None]; a, b, c = P
    ar = 2*math.atan2(abs(np.linalg.det(P)), 1 + a@b + b@c + c@a); ok += abs(ang(a, b, c) + ang(b, c, a) + ang(c, a, b) - math.pi - ar) < 1e-6
ck('黎曼 §7.4 內角和 − π = 面積', ok, 1000)
def transport(P, v, n=4000):
    for a, b in zip(P, P[1:] + P[:1]):
        w = math.acos(a @ b); q = [(math.sin((1-t)*w)*a + math.sin(t*w)*b)/math.sin(w) for t in np.linspace(0, 1, n)]
        for x in q[1:]: v = v - x*(v @ x); v = v/np.linalg.norm(v)
    return v
v = transport(list(np.eye(3)), np.array([0, 1., 0])); ck('黎曼 §7.4 八分之一球面繞一圈轉的角度', math.degrees(math.acos(v @ [0, 1, 0])), 90, .01)
f = lambda la, lo: np.array([math.cos(math.radians(la))*math.cos(math.radians(lo)), math.cos(math.radians(la))*math.sin(math.radians(lo)), math.sin(math.radians(la))]); K = 6371
tp, ny = (25.03, 121.56), (40.71, -74.01 + 360); a, b = f(*tp), f(*ny); w = math.acos(a @ b); q = [(math.sin((1-t)*w)*a + math.sin(t*w)*b)/math.sin(w) for t in np.linspace(0, 1, 2001)]
st = np.array([f(tp[0] + t*(ny[0] - tp[0]), tp[1] + t*(ny[1] - tp[1])) for t in np.linspace(0, 1, 20001)])
ck('黎曼 §6.2 台北到紐約：大圓、地圖直線、最高緯度', [K*w, K*np.linalg.norm(np.diff(st, axis=0), axis=1).sum(), max(math.degrees(math.asin(x[2])) for x in q)], [12530, 15408, 78.5], 1)
kl = lambda m, s, m2, s2: math.log(s2/s) + (s*s + (m - m2)**2)/2/s2/s2 - .5
ck('黎曼 §8.5 2·KL 與 ds² 的比值', [2*kl(0, s, .001*s, s*1.001)/((.001*s)**2/s**2 + 2*(.001)**2) for s in (.5, 3)], [1, 1], .01)
print('全部相符' if not bad else f'{bad} 項不符'); sys.exit(bad > 0)
