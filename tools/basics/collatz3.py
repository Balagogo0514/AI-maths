#!/usr/bin/env python3
"""重算冰雹猜想續二（docs/Collatz-Functions.md，§3.13–§3.26）圖上的數字與主要表格。

用法： python3 tools/basics/collatz3.py [--json 檔案]
需要 numpy、sympy、mpmath。有任何一項不符就以非 0 結束。都是有限範圍的計算，不是證明。
標「抽樣」的項目用固定種子，容許誤差配合取樣雜訊。
"""
import json
import math
import sys
from fractions import Fraction as Q
from math import gcd

import mpmath as mp
import numpy as np
from sympy import bernoulli, primerange

bad = 0
out = {}
A = 1.5 / (.5 * math.log(4 / 3))
rng = np.random.default_rng(1)


def ck(name, got, want, tol=0):
    global bad
    if tol:
        ok = np.shape(got) == np.shape(want) and bool(np.all(np.abs(np.subtract(got, want, dtype=float)) <= tol))
    else:
        ok = got == want
    bad += not ok
    print("相符" if ok else "不符", name, str(got)[:160])


def walk(n, small, shortcut=False):
    """n（int64 陣列）走到 1 的步數；small 是已知步數的小表。"""
    x, s = n.copy(), np.zeros(len(n), int)
    live = np.arange(len(n))
    while len(live):
        v = x[live]
        done = v < len(small)
        s[live[done]] += small[v[done]]
        live, v = live[~done], v[~done]
        o = v % 2 == 1
        x[live] = np.where(o, (3 * v + 1) // 2, v // 2)
        s[live] += 1 if shortcut else np.where(o, 2, 1)
    return s


def table(N, shortcut=False):
    s = np.array([0, 0])
    while len(s) <= N:
        s = np.append(s, walk(np.arange(len(s), min(2 * len(s), N + 1)), s, shortcut))
    return s


ST = table(2 * 10 ** 6)
SM = [int((k * math.log(2)) / math.log(3)) for k in range(300)]
mu = np.ones(10 ** 6 + 1, int)
for p in primerange(2, 1001):
    mu[p::p] *= -1
    mu[p * p::p * p] = 0
_r = np.ones(10 ** 6 + 1, int)
for p in primerange(2, 1001):
    _r[p::p] *= p
mu = np.where((mu != 0) & (_r < np.arange(10 ** 6 + 1)), -mu, mu)


def syr(n):
    n = 3 * n + 1
    return n // (n & -n)


def levels(D):
    L = [np.array([1])]
    for _ in range(D):
        n = L[-1]
        L.append(np.concatenate([2 * n, (n[(n % 6 == 4) & (n > 4)] - 1) // 3]))
    return L


LV = levels(58)


def zeta():
    N = []
    for k in range(1, 19):
        e = (np.arange(2 ** k)[:, None] >> np.arange(k)) & 1
        s = e.sum(1)
        c = (e * 3 ** (s[:, None] - np.cumsum(e, 1)) * 2 ** np.arange(k)).sum(1)
        N.append(int((c % (2 ** k - 3 ** s) == 0).sum()))
    ck("N_k（k ≤ 18）", N, [2, 4, 5, 4, 2, 7, 2, 4, 5, 4, 13, 7, 2, 4, 5, 4, 2, 7])
    cyc = [1, 1, 2, 3, 11]
    ck("N_k = Σ（長度整除 k 的循環長度）", N, [sum(c for c in cyc if k % c == 0) for k in range(1, 19)])
    n = np.arange(1, 10 ** 6 + 1)
    d6, d2 = np.cumsum(np.where((n % 2 > 0) & (n % 3 > 0), 1 / n, 0)), np.cumsum(np.where(n % 2 == 0, 1 / n, 0))
    ck("對數密度的部分和（與 6 互質、偶數；10^6）", [d6[-1] / math.log(1e6), d2[-1] / math.log(1e6)], [.377, .496], 6e-4)
    out["Nz"] = N
    out["dens"] = [[10 ** (j / 4), d6[int(10 ** (j / 4)) - 1] / (j / 4 * math.log(10)), d2[int(10 ** (j / 4)) - 1] / (j / 4 * math.log(10))] for j in range(4, 25)]


def zeros():
    c = np.cumsum(ST.astype(float))
    N = np.unique(np.round(np.geomspace(2e4, 2e6, 3000)).astype(int))
    x = np.log(N)
    b = c[N] / N - A * (x - 1)
    r = b - np.polyval(np.polyfit(x, b, 1), x)
    ck("去趨勢後殘差標準差", float(r.std()), .149, .001)

    def amp(per):
        w = 2 * math.pi / per
        M = np.column_stack([np.cos(w * x), np.sin(w * x)])
        k = np.linalg.lstsq(M, r, rcond=None)[0]
        return float(np.hypot(*k))
    scan = [amp(p) for p in np.linspace(.2, 3.2, 601)]
    g = [float(mp.zetazero(i).imag) for i in range(1, 5)]
    z = [amp(2 * math.pi / v) for v in g]
    ck("ζ 零點頻率的振幅", z, [.018, .014, .009, .008], .0015)
    ck("掃描的中位數、95 百分位、最大", [float(np.median(scan)), float(np.percentile(scan, 95)), max(scan)], [.064, .122, .137], .012)
    ck("ln 2、ln 3/2、ln 3 週期的振幅", [amp(math.log(v)) for v in (2, 1.5, 3)], [.026, .018, .043], .002)
    bN = [float(c[2 ** k] / 2 ** k - A * (k * math.log(2) - 1)) for k in (14, 20)]
    ck("b_N 在 2^14、2^20", bN, [-1.19, -2.24], .006)
    out["amp"], out["scan"] = z, [float(np.median(scan)), float(np.percentile(scan, 95)), max(scan)]
    out["bN"] = [[int(v), float(c[v] / v - A * (math.log(v) - 1))] for v in np.geomspace(1e3, 2e6, 120).astype(int)]
    out["S"] = c
    t = [float(c[n] / n - A * (math.log(n) - 1)) for n in (10 ** 3, 10 ** 4, 10 ** 5, 10 ** 6)]
    ck("b_N 在 10^3..10^6", t, [-2.07, -.65, -2.09, -2.21], .006)


def dirichlet():
    E = {}
    for s in (2, 3):
        g = float(mp.zeta(s)) - np.cumsum([(1 / l.astype(float) ** s).sum() for l in LV])
        E[s] = g.tolist()
        want = {2: [.1001, .0243, .0138, .0108, .00955], 3: [7.10e-3, 4.30e-4, 2.03e-4, 1.65e-4, 1.60e-4]}[s]
        ck(f"缺口 E_d（s = {s}，d = 10、20、30、40、58）÷ 筆記", [g[d] / w for d, w in zip((10, 20, 30, 40, 58), want)], [1] * 5, .006)
    ck("27^-3 占 s = 3 缺口", 27 ** -3 / E[3][58], .32, .006)
    N, cur = [], {0: 1}
    for k in range(1, 201):
        nx, stop = {}, 0
        for s, v in cur.items():
            for t in (s, s + 1):
                if 3 ** t < 2 ** k:
                    stop += v
                else:
                    nx[t] = nx.get(t, 0) + v
        cur = nx
        N.append(float(Q(stop, 2 ** k)))
    ck("平均停止時間（理想化）", sum((k + 1) * v for k, v in enumerate(N)), 3.492, 6e-4)
    n = np.arange(2, 300001)
    x, t, live = n.copy(), np.zeros(len(n), int), np.arange(len(n))
    while len(live):
        v = x[live]
        x[live] = np.where(v % 2 == 1, (3 * v + 1) // 2, v // 2)
        t[live] += 1
        live = live[x[live] >= n[live]]
    ck("平均停止時間（2..3×10^5）", float(t.mean()), 3.4816, 6e-5)
    ck("steps(3)、steps(5)、steps(15)", [int(ST[v]) for v in (3, 5, 15)], [7, 5, 17])
    out["gap2"], out["stop"] = E[2], N[:13]
    out["stopreal"] = [float((t == k).mean()) for k in range(1, 14)]


def mobius():
    def m(n): return int(mu[n])
    Lyn = [sum(m(k // d) * 2 ** d for d in range(1, k + 1) if k % d == 0) // k for k in range(1, 31)]
    ck("原始循環數（Lyndon 字）", Lyn[:14], [2, 1, 2, 3, 6, 9, 18, 30, 56, 99, 186, 335, 630, 1161])
    P = [sum(m(k // d) * out["Nz"][d - 1] for d in range(1, k + 1) if k % d == 0) for k in range(1, 19)]
    ck("整數上恰好週期 k 的點數", P, [2, 2, 3] + [0] * 7 + [11] + [0] * 7)
    n = np.arange(1, 10 ** 6 + 1)
    x, t, live = n.copy(), np.zeros(len(n), int), np.arange(1, len(n))
    while len(live):
        v = x[live]
        x[live] = np.where(v % 2 == 1, (3 * v + 1) // 2, v // 2)
        t[live] += 1
        live = live[x[live] >= n[live]]
    s1 = np.cumsum(mu[1:] * (-1) ** (ST[1:10 ** 6 + 1] % 2))
    s2 = np.cumsum(np.where(n > 1, mu[1:] * (-1) ** (t % 2), 0))
    M = np.cumsum(mu[1:])
    at = [10 ** k - 1 for k in (3, 4, 5, 6)]
    ck("Mertens M(N)，N = 10^3..10^6", M[at].tolist(), [2, -23, -48, 212])
    ck("Σ μ(n)(−1)^steps(n)", s1[at].tolist(), [10, 103, 144, 926])
    ck("Σ μ(n)(−1)^σ(n)（n ≥ 2，σ 用捷徑版）", s2[at].tolist(), [-21, -134, -139, 65])
    out["lyn"], out["walk"] = Lyn, s1[::5000].tolist()
    out["walkall"] = [s1[at].tolist(), s2[at].tolist(), M[at].tolist()]
    im = syr(np.arange(1, 400001, 2))
    ck("像的無平方因子比例與預測", [float((mu[im] != 0).mean()), 6 / math.pi ** 2 / (3 / 4 * 8 / 9)], [.9120, .9119], 6e-5)
    ck("像被 5、7、11、13、17 整除的比例", [float((im % p == 0).mean()) for p in (5, 7, 11, 13, 17)], [1 / p for p in (5, 7, 11, 13, 17)], 5e-5)
    pr = np.ones(1200001, bool)
    pr[:2] = False
    for p in range(2, 1100):
        if pr[p]:
            pr[p * p::p] = False
    lg = np.log(np.maximum(im, 2))
    ck("像中的質數個數", int(pr[im].sum()), 52500)
    ck("預測 Σ 3/ln m（跳過 m = 1）", float((3 / lg[im > 1]).sum()), 52683.6, 3)
    ck("與 5..13、5..23 互質", [float(np.all([im % p > 0 for p in ps], 0).mean()) for ps in ((5, 7, 11, 13), (5, 7, 11, 13, 17, 19, 23))], [.5754, .4908], 6e-5)


def lambert():
    S = out.pop("S")
    N = np.arange(10 ** 4, 10 ** 5 + 1, 1000)
    b = float(np.mean(S[N] / N - A * (np.log(N) - 1)))
    ck("擬合的 b", b, -1.80, .006)
    w, naive = [], []
    for n in (10 ** 5, 2 * 10 ** 5, 5 * 10 ** 5, 10 ** 6):
        B = S[n]
        w.append(float(mp.exp(1 - b / A + mp.lambertw(B / A * math.exp(b / A - 1)))) / n - 1)
        naive.append(float(mp.exp(mp.lambertw(B / A))) / n - 1)
    ck("W 反解的誤差 %", [100 * v for v in w], [-.25, -.29, -.26, -.29], .006)
    ck("只解 N ln N 的誤差 %", [100 * v for v in naive], [-9.6, -9.2, -8.6, -8.2], .06)
    ck("樹的相鄰比：n^(n−1)/n! 在 300", math.exp(299 * math.log(300) - math.lgamma(301) - 298 * math.log(299) + math.lgamma(300)), 2.705, 6e-4)
    out["Wb"], out["Werr"], out["Nerr"] = b, w, naive


def gamma():
    def g(m, s):
        a, b = mp.mpf(3 * m + 1) / 6, mp.mpf(m) / 2
        return mp.exp(mp.loggamma(s + a) + mp.loggamma(b) - mp.loggamma(a) - mp.loggamma(s + b))
    mp.mp.dps = 40
    pr = Q(1)
    for j in range(50):
        pr *= 1 + Q(1, 3 * (1 + 2 * j))
    ck("m = 1、s = 50：Gamma 閉式 = 逐項乘積", float(abs(g(1, 50) - mp.mpf(pr.numerator) / pr.denominator)) < 1e-30, True)
    ck("m = 1：s = 10^3、10^6", [float(g(1, 1000)), float(g(1, 10 ** 6))], [4.1393, 13.0894], 6e-5)
    ck("√π / Γ(2/3)", float(mp.sqrt(mp.pi) / mp.gamma(mp.mpf(2) / 3)), 1.3089, 6e-5)
    m = 10 ** 6 + 1
    T = [[float(g(m, s)), (1 + 1 / (3 * m)) ** s] for s in (10 ** 3, 10 ** 6, 4 * 10 ** 6)]
    ck("m = 10^6+1：Gamma 乘積與粗上界", T, [[1.00033, 1.00033], [1.20094, 1.39561], [1.44225, 3.79366]], 6e-6)
    ck("m = 1001、s = 10^6", [float(g(1001, 10 ** 6)), 10 ** 6 * math.log10(1 + 1 / 3003)], [3.55, 144.6], .1)
    r = []
    for x in np.geomspace(.01, 4, 30):
        s = int(x * m)
        lo, hi = float(mp.log(g(m, s))), s * math.log1p(1 / (3 * m))
        r.append([s / m, math.exp(lo), math.exp(hi)])
    out["gam"], out["g1"] = r, [[s, float(g(1, s))] for s in (1, 2, 3, 5, 10, 20, 50, 100, 1000, 10 ** 4, 10 ** 5, 10 ** 6)]
    mp.mp.dps = 15


def euler_selberg():
    L = out["lyn"]
    c = [1] + [0] * 14
    for k, v in enumerate(L[:14], 1):
        for _ in range(v):
            for i in range(k, 15):
                c[i] += c[i - k]
    ck("Π(1 − z^k)^(−L_k) 的係數 = 2^n（n ≤ 14）", c, [2 ** n for n in range(15)])

    def lyn(k):
        o = []
        for x in range(2 ** k):
            w = f"{x:0{k}b}"
            if all(w < w[i:] + w[:i] for i in range(1, k)):
                o.append(w)
        return o
    ck("窮舉 Lyndon 字（k ≤ 10）", [len(lyn(k)) for k in range(1, 11)], L[:10])
    out["words"] = [lyn(k) for k in range(1, 5)]
    irr = []
    for d in range(1, 9):
        comp = set()
        for a in range(2, 2 ** (d // 2 + 1)):
            for b in range(2 ** (d - a.bit_length() + 1), 2 ** (d - a.bit_length() + 2)):
                r = 0
                for i in range(a.bit_length()):
                    if a >> i & 1:
                        r ^= b << i
                comp.add(r)
        irr.append(2 ** d - len(comp) if d > 1 else 2)
    ck("F2[x] 不可約多項式個數（次數 ≤ 8）", irr, L[:8])
    M = np.zeros((8, 8), int)
    for i in range(8):
        for b in (0, 1):
            M[i, (2 * i + b) % 8] += 1
    ck("de Bruijn 圖：tr(A^k) = 2^k（k ≤ 12）", [int(np.trace(np.linalg.matrix_power(M, k))) for k in range(1, 13)], [2 ** k for k in range(1, 13)])
    ck("L_k·k/2^k", [L[k - 1] * k / 2 ** k for k in (4, 8, 12, 16, 20, 24, 30)], [.75, .9375, .9814, .9961, .99901, .99974, .99997], 6e-5)
    ck("1/|1 − λ|", [float(1 / abs(1 - Q(3 ** s, 2 ** k))) for k, s in ((1, 0), (1, 1), (2, 1), (3, 2), (11, 7))], [2, 2, 4, 8, 14.73], .006)


def hecke():
    a = rng.integers(0, 10 ** 15, 60001)  # 範圍夠大，避免兩個不同的數碰巧相等

    def L(f, n):
        r = f(2 * n)
        i = n % 6 == 4
        r[i] += f((n[i] - 1) // 3)
        return r

    def R(f, n):
        return np.where(n % 6 == 4, f(np.where(n % 6 == 4, (n - 1) // 3, 0)), 0)

    def f0(i): return a[i].copy()
    res, rr = [], []
    for p, hi in ((2, 15000), (3, 10000), (5, 6000), (7, 4285)):
        n = np.arange(1, hi + 1)
        rr.append(float((R(lambda i: a[p * i], n) != R(lambda i: a[i], p * n)).mean())) if p < 7 else None
        res.append(float((L(lambda i: a[p * i].copy(), n) != L(f0, p * n)).mean()))
    ck("L 與 U_p 不交換的比例（p = 2、3、5、7）", res, [1 / 2, 1 / 6, 1 / 3, 1 / 6], 2e-4)
    ck("R 與 U_p 不交換的比例（p = 2、3、5）", rr, [1 / 2, 1 / 6, 1 / 3], 2e-4)

    def im(x, D):
        return sorted({Q(aa * x + b, D // aa) for aa in range(1, D + 1) if D % aa == 0 for b in range(D // aa) if gcd(gcd(aa, b), D // aa) == 1}, reverse=True)
    ck("T6 在 7 的 12 個像", [str(v) for v in im(7, 6)], ["42", "11", "21/2", "16/3", "5", "14/3", "2", "11/6", "5/3", "3/2", "4/3", "7/6"])
    ck("T2 在 6 的 3 個像", [str(v) for v in im(6, 2)], ["12", "7/2", "3"])
    out["hecke"], out["im7"] = res, [str(v) for v in im(7, 6)]


def ramanujan():
    Sd = [float(l.astype(float).sum()) for l in LV]
    r = [Sd[d + 1] / Sd[d] for d in range(58)]
    ck("S_{d+1}/S_d 在 d = 30..45 的最小、最大", [min(r[30:46]), max(r[30:46])], [2.08, 2.16], .006)
    c = [len(l) for l in LV]
    ck("層大小比（d = 50..53）", [c[d + 1] / c[d] for d in range(50, 54)], [1.2636, 1.2636, 1.2638, 1.2636], 1.5e-4)

    def cq(q, n): return sum(int(mu[q // d]) * d for d in range(1, q + 1) if q % d == 0 and n % d == 0)
    ck("[q | n] = Σ c_d(n)/q（q = 2^k，k ≤ 6）", all(sum(cq(2 ** j, n) for j in range(k + 1)) == (2 ** k if n % 2 ** k == 0 else 0) for k in range(7) for n in range(129)), True)
    out["Sd"], out["sizes"] = Sd, c
    out["cq"] = [[cq(q, n) for n in range(17)] for q in (1, 2, 4, 8)]


def mellin():
    def M(s): return (.5 ** s + 1.5 ** s) / 2
    lo, hi = .1, .9
    ck("M(0)、M(1)、M'(0)", [M(0), M(1), math.log(.75) / 2], [1, 1, -.14384], 1e-5)
    n = rng.integers(10 ** 6, 2 * 10 ** 6, 40000)
    x, m = n.copy(), n.copy()
    live = np.arange(len(n))
    while len(live):
        v = x[live]
        x[live] = np.where(v % 2 == 1, (3 * v + 1) // 2, v // 2)
        m[live] = np.maximum(m[live], x[live])
        live = live[x[live] > 1]
    q = m / n
    t = [float(k * (q >= k).mean()) for k in (2, 4, 8, 16, 32, 64, 128, 256)]
    ck("x·P(最大值/起點 ≥ x)，x = 2..32（抽樣）", t[:5], [.851, .808, .826, .826, .828], .06)
    ck("x·P 的平均（x = 2..256；抽樣）", float(np.mean(t)), .825, .05)
    F1 = [float((1 / l.astype(float)).sum()) for l in LV]
    ck("F_d(1) 在 d = 30..47 的平均、1/a", [float(np.mean(F1[30:48])), 1 / A], [.081, .0959], 6e-4)
    f = mp.findroot(lambda s: 2 ** -s + 3 ** s / 6 - 1, .4)
    ck("2^(−s) + 3^s/6 = 1 的另一根", float(f), .477, 6e-4)
    out["tail"], out["F1"] = t, F1


def fourier():
    q = 27
    n = rng.integers(10 ** 9, 2 * 10 ** 9, 10 ** 5) | 1
    w = np.array([2.0 ** -j / (1 - 2.0 ** -18) for j in range(1, 19)])
    inv = pow(2, -1, q)
    pi = np.ones(q) / q
    for _ in range(40):
        r = np.zeros(q)
        for j in range(18):
            np.add.at(r, (3 * np.arange(q) + 1) * pow(inv, j + 1, q) % q, w[j] * pi)
        pi = r
    unif = np.where(np.arange(q) % 3 == 0, 0, 1 / 18)
    ex, r = [], np.ones(q) / q
    for _ in range(3):
        t = np.zeros(q)
        for j in range(18):
            np.add.at(t, (3 * np.arange(q) + 1) * pow(inv, j + 1, q) % q, w[j] * r)
        r = t
        ex.append([float(abs(r - u).sum() / 2) for u in (unif, pi)])
    print('     理論值（起點模 27 均勻）', np.round(ex, 4).tolist())
    a, b = [], []
    for _ in range(6):
        n = syr(n)
        h = np.bincount(n % q, minlength=q) / len(n)
        a.append(float(abs(h - unif).sum() / 2))
        b.append(float(abs(h - pi).sum() / 2))
    ck("Syr^K 模 27：與均勻的 TV（K = 1..3；抽樣）", a[:3], [.166, .277, .346], .006)
    ck("Syr^K 模 27：與穩態的 TV（K = 1..3；抽樣）", b[:3], [.328, .204, .005], .006)
    ck("穩態在 ξ = 9 的係數", float(abs((pi * np.exp(2j * np.pi * 9 * np.arange(q) / q)).sum())), .577, 6e-4)
    n = np.arange(2 ** 14, 2 ** 18 + 1)
    r = ST[n] - A * np.log(n)
    r = r - r.mean()

    def amp(f): return float((1 if f == .5 else 2) * abs((r * np.exp(-2j * np.pi * f * n)).mean()))
    d = [amp(j / 16) for j in range(1, 9)]
    ck("steps(n) 的 dyadic 譜線", d, [5.37, 3.26, 3.51, 8.68, 4.88, 7.99, 2.60, 6.20], .01)
    bg = [amp(f) for f in rng.uniform(0, .5, 40)]
    print("     背景 40 個隨機頻率（中位數、最大）", np.round([np.median(bg), max(bg)], 3).tolist())
    ck("奇數、偶數的平均步數", [float(ST[n][n % 2 == 1].mean()), float(ST[n][n % 2 == 0].mean())], [125.55, 113.15], .01)
    out["tvu"], out["tvs"], out["dy"], out["bg"] = a, b, d, [float(np.median(bg)), max(bg)]
    out["spec"] = [amp(j / 256) for j in range(1, 129)]


def laplace():
    ts = table(10 ** 6, True)
    mean, var = [], []
    for N in (10 ** 3, 10 ** 4, 10 ** 5, 10 ** 6, 10 ** 7):
        s = walk(rng.integers(N, 2 * N + 1, 20000), ts, True)
        mean.append(float(s.mean()))
        var.append(float(s.var()))
    ck("平均步數（抽樣）", mean, [50.04, 65.68, 81.63, 97.60, 113.66], 1.2)
    ck("變異數 ÷ 筆記（抽樣）", [v / w for v, w in zip(var, (707, 868, 1100, 1335, 1530))], [1] * 5, .06)
    m, s2 = math.log(.75) / 2, (math.log(3) / 2) ** 2
    ck("1/|μ|、σ²、σ²/|μ|³", [1 / -m, s2, s2 / -m ** 3], [6.952, .30174, 101.4], .05)
    ck("ln λ", math.log((1 + math.sqrt(7 / 3)) / 2), .2341, 5e-5)
    out["lm"], out["lv"] = mean, var


def order(a, n):
    k, x = 1, a % n
    while x != 1:
        x, k = x * a % n, k + 1
    return k


def gauss():
    ck("2 模 3^m 的階（m ≤ 10）", [order(2, 3 ** m) for m in range(1, 11)], [2 * 3 ** (m - 1) for m in range(1, 11)])
    ck("3 模 2^k 的階（k = 3..18）", [order(3, 2 ** k) for k in range(3, 19)], [2 ** (k - 2) for k in range(3, 19)])
    t = np.array([m * (m + 1) // 2 for m in range(150, 1500)])
    r = ST[t] / (10.428 * np.log(t))
    ck("三角形數的平均倍數、標準差", [float(r.mean()), float(r.std())], [.976, .428], 6e-4)
    u = rng.integers(t.min(), t.max(), 200000)
    x = np.sort(t)[np.arange(200000) % 1350]
    x = np.maximum(2, x + rng.integers(-50, 51, 200000))
    q = ST[x] / (10.428 * np.log(x))
    ck("同樣大小的隨機整數（抽樣）", float(q.mean()), .989, .02)
    ck("二次 Gauss 和模長 = √p（p ≤ 101）", all(abs(abs(sum((1 if pow(n, (p - 1) // 2, p) == 1 else -1) * np.exp(2j * np.pi * n / p) for n in range(1, p))) - math.sqrt(p)) < 1e-9 for p in primerange(3, 102)), True)
    ck("|ω/3 + 2ω²/3|", abs(np.exp(2j * np.pi / 3) / 3 + 2 * np.exp(4j * np.pi / 3) / 3), 1 / math.sqrt(3), 1e-12)
    out["tri"] = [float(r.mean()), float(q.mean())]


def bernpoly():
    Bn = [Q(int(bernoulli(k).p), int(bernoulli(k).q)) for k in range(14)]
    Bn[1] = Q(-1, 2)

    def B(n, x): return sum(math.comb(n, k) * Bn[k] * x ** (n - k) for k in range(n + 1))
    xs = [Q(0), Q(1, 3), Q(2, 7), Q(5, 8), Q(1, 2), Q(9, 10)]
    ck("L B_n = 2^(−n) B_n（n ≤ 12）", all((B(n, x / 2) + B(n, (x + 1) / 2)) / 2 == B(n, x) / 2 ** n for n in range(1, 13) for x in xs), True)
    z = [float(8 * mp.zeta(-1, mp.mpf(r) / 8)) for r in range(1, 9)]
    ck("8·ζ(−1, r/8) = −4·B_2(r/8)", z, [float(-4 * B(2, Q(r, 8))) for r in range(1, 9)], 1e-12)
    ck("n ≡ 5（mod 8）的正規化和", z[4], .27083333, 1e-8)
    cnt = [sum((r + 2 ** k * j) ** p for j in range(M)) == Q(2 ** (k * p), p + 1) * (B(p + 1, M + Q(r, 2 ** k)) - B(p + 1, Q(r, 2 ** k))) for p in range(7) for k in range(1, 6) for r in range(2 ** k) for M in (1, 2, 5, 13)]
    ck("Faulhaber 同餘類和", [len(cnt), all(cnt)], [1736, True])
    out["z8"] = z


if __name__ == "__main__":
    for part in (zeta, zeros, dirichlet, mobius, lambert, gamma, euler_selberg, hecke, ramanujan, mellin, fourier, laplace, gauss, bernpoly):
        part()
    if "--json" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"))
    print("\n全部相符" if not bad else f"\n{bad} 項不符")
    sys.exit(bool(bad))
