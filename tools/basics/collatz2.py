#!/usr/bin/env python3
"""重算冰雹猜想續篇（docs/Collatz-Connections.md，§3.0–§3.12）圖上的數字與主要表格。

用法： python3 tools/basics/collatz2.py [--json 檔案]
需要 numpy、sympy、mpmath。有任何一項不符就以非 0 結束。都是有限範圍的計算，不是證明。
T 是捷徑版：偶數 n/2，奇數 (3n+1)/2；「步數」用標準版。
"""
import json
import math
import random
import sys
from collections import Counter
from fractions import Fraction as Q
from functools import reduce
from itertools import product

import mpmath as mp
import numpy as np
from sympy import bernoulli, factorint
from sympy.functions.combinatorial.numbers import euler as euler_number

bad = 0
out = {}
A = math.log(2) / math.log(3)


def ck(name, got, want, tol=0):
    global bad
    if tol:
        ok = np.shape(got) == np.shape(want) and bool(np.all(np.abs(np.subtract(got, want, dtype=float)) <= tol))
    else:
        ok = got == want
    bad += not ok
    print("相符" if ok else "不符", name, str(got)[:150])


def T(n): return n // 2 if n % 2 == 0 else (3 * n + 1) // 2
def v2(n): return (n & -n).bit_length() - 1


def steps(n):
    k = 0
    while n != 1:
        if n % 2:
            n, k = 3 * n + 1, k + 1
        j = v2(n)
        n, k = n >> j, k + j
    return k


def ratio(n): return steps(n) / (10.428178 * math.log(n))


def parity(n, k):
    o = []
    for _ in range(k):
        o.append(n % 2)
        n = T(n)
    return o


def lucas(P, q, n):
    u = [0, 1]
    while len(u) <= n:
        u.append(P * u[-1] - q * u[-2])
    return u[:n + 1]


def basics():
    n, k = 27, 0
    while n >= 27:
        n, k = n // 2 if n % 2 == 0 else 3 * n + 1, k + 1
    ck("27 首次降到 27 以下", k, 96)
    ck("奇偶模式與餘數一一對應（k ≤ 14）", [len({tuple(parity(n, k)) for n in range(2 ** k)}) for k in (3, 10, 14)], [8, 1024, 16384])
    ck("1、−1、3 的奇偶序列", ["".join(map(str, parity(x, 10))) for x in (1, -1, 3)], ["1010101010", "1111111111", "1100010101"])
    ck("27 的奇偶序列", "".join(map(str, parity(27, 24))), "110111110101101110111101")
    M, n = 2 ** 60, 27
    e = parity(n, 60)
    s, tot = 0, 0
    for k in range(60):
        if e[k]:
            tot -= 2 ** k * pow(3, -(1 + s), M)
            s += 1
    ck("由奇偶序列反推 27（模 2^60）", tot % M, 27)
    out["mod8"] = [parity(n, 3) for n in range(8)]


def three():
    x, xs = 0, []
    for _ in range(6):
        xs.append(x)
        x = 3 * x + 1
    ck("0 反覆乘 3 加 1", xs, [0, 1, 4, 13, 40, 121])
    # 到 −1/2 的 3-進位距離：2x+1 含幾個 3
    v = [next(k for k in range(20) if (2 * x + 1) % 3 ** (k + 1)) for x in xs]
    ck("2x + 1 含幾個 3", v, [0, 1, 2, 3, 4, 5])
    tv = []
    for m in (3, 4, 5):
        # Syr^k mod 3^m 的穩態：x → (3x+1)/2^v，v 為幾何分布
        q, inv = 3 ** m, pow(2, -1, 3 ** m)
        per = 2 * 3 ** (m - 1)
        w = np.array([2.0 ** -j / (1 - 2.0 ** -per) for j in range(1, per + 1)])
        p = np.ones(q) / q
        for _ in range(40):
            r = np.zeros(q)
            for j in range(per):
                np.add.at(r, (3 * np.arange(q) + 1) * pow(inv, j + 1, q) % q, w[j] * p)
            p = r
        # 與「18、54、162 個非 3 倍數上的均勻分布」相比
        tv.append(sum(abs(v - (0 if i % 3 == 0 else 1.5 / q)) for i, v in enumerate(p)) / 2)
        if m == 3:
            out["mod27"] = p.tolist()
    ck("穩態與「非 3 倍數上的均勻分布」的 TV 距離（3³、3⁴、3⁵）", tv, [.35, .37, .39], .006)
    out["tv"] = tv
    rnd = random.Random(1)
    c = Counter()
    for _ in range(20000):
        n = rnd.getrandbits(400) | 1
        for _ in range(6):
            n = 3 * n + 1
            n >>= v2(n)
        c[n % 27] += 1
    ck("模 27：隨機起點走 6 步與穩態的 TV 距離 < 0.03", bool(sum(abs(c[i] / 20000 - p) for i, p in enumerate(out["mod27"])) / 2 < .03), True)


def mersenne():
    ck("T^j(2^k−1) = 3^j·2^(k−j) − 1（k < 40）", all(reduce(lambda x, _: T(x), range(j), 2 ** k - 1) == 3 ** j * 2 ** (k - j) - 1 for k in range(1, 40) for j in range(k + 1)), True)
    ck("v2(3^k − 1)（k < 200）", all(v2(3 ** k - 1) == (1 if k % 2 else v2(k) + 2) for k in range(1, 200)), True)
    ck("5、21、85、341、1365 的步數", [steps((4 ** i - 1) // 3) for i in range(2, 7)], [5, 7, 9, 11, 13])
    ck("k = 5、7、13、17、31、61、89 的步數", [steps(2 ** k - 1) for k in (5, 7, 13, 17, 31, 61, 89)], [106, 46, 158, 224, 450, 860, 1454])
    r = [ratio(2 ** k - 1) for k in range(2, 101)]
    ck("k = 31..100 的平均倍數", float(np.mean(r[29:])), 1.95, .006)
    ck("k = 61、64 的倍數", [r[59], r[62]], [1.95, 1.87], .006)
    out["mers"] = r


def fibonacci():
    a = [0, 1]
    while len(a) < 130:
        a.append(a[-1] + a[-2])
    g = {m: set() for m in range(1, 15)}
    for n in range(2 ** 15, 2 ** 15 + 2 ** 14):
        s, x = "", n
        for _ in range(14):
            s += "OE"[x % 2 == 0]
            x = x // 2 if x % 2 == 0 else 3 * x + 1
        for m in g:
            g[m].add(s[:m])
    ck("O/E 序列種類 = F(m+2)（m ≤ 14）", [len(g[m]) for m in g], [a[m + 2] for m in g])
    ck("從未出現 OO", any("OO" in s for s in g[14]), False)
    out["oe4"] = sorted(g[4])
    lev, sizes, eo = [1], [1], []
    seen = {1}
    for d in range(45):
        nx = []
        for n in lev:
            for m in [2 * n] + ([(n - 1) // 3] if n % 6 == 4 else []):
                if m > 4 or m not in seen:
                    seen.add(m) if m <= 4 else None
                    nx.append(m)
        e = sum(1 for n in lev if n % 2 == 0)
        eo.append(sum(1 for n in nx if n % 2) / max(e, 1))
        lev = nx
        sizes.append(len(lev))
    ck("反向樹第 0–21 層節點數", sizes[:22], [1, 1, 1, 1, 1, 2, 2, 4, 4, 6, 6, 8, 10, 14, 18, 24, 29, 36, 44, 58, 72, 91])
    ck("第 41 層奇數 ÷ 第 40 層偶數", eo[40], .3318, 3e-4)
    ck("第 30–44 層每步成長", (sizes[44] / sizes[30]) ** (1 / 14), 1.264, 6e-4)
    lam = (1 + math.sqrt(7 / 3)) / 2
    ck("λ 與 λ² = λ + 1/3", [lam, lam * lam - lam], [1.2638, 1 / 3], 5e-5)
    out["sizes"], out["fib"] = sizes, a[:50]
    L = [2, 1]
    P = [0, 1]
    while len(L) < 121:
        L.append(L[-1] + L[-2])
        P.append(2 * P[-1] + P[-2])
    avg = [float(np.mean([ratio(s[i]) for i in range(5, 121)])) for s in (a, L, P)]
    ck("當起點的平均倍數：Fibonacci、Lucas、Pell", avg, [1.03, 1.04, .956], .006)
    ck("F10 = 55、F60 的步數", [steps(a[10]), steps(a[60])], [112, 162])


def lucas_family():
    U = {pq: lucas(*pq, 25) for pq in ((3, 2), (5, 4), (5, 6), (1, -1), (2, -1))}
    ck("(3,2)、(5,4)、(5,6)、(1,−1)、(2,−1) 的前幾項", [U[k][1:7] for k in U], [[1, 3, 7, 15, 31, 63], [1, 5, 21, 85, 341, 1365], [1, 5, 19, 65, 211, 665], [1, 1, 2, 3, 5, 8], [1, 2, 5, 12, 29, 70]])
    ck("gcd(U_m, U_n) = U_gcd", all(math.gcd(U[k][m], U[k][n]) == U[k][math.gcd(m, n)] for k in ((3, 2), (5, 6), (1, -1), (2, -1)) for m in range(1, 25) for n in range(1, 25)), True)
    ps = ((2, 1), (3, 2), (8, 5), (19, 12), (65, 41), (84, 53))
    g = [abs(Q(2 ** k, 3 ** s) - 1) for k, s in ps]
    ck("2^k 與 3^s 差幾 %", [float(100 * x) for x in g], [33.33, 11.11, 5.35, 1.35, 1.15, .21], .006)
    out["gap"] = [float(x) for x in g]


def catalan():
    N, tail = [], {}
    for q in (3, 4):
        cur, alive = Counter({0: 1}), []
        for k in range(1, 61):
            nx, stop = Counter(), 0
            for s, c in cur.items():
                for t in (s, s + 1):
                    if q ** t < 2 ** k:
                        stop += c
                    else:
                        nx[t] += c
            cur = nx
            if q == 3:
                N.append(stop)
            elif k % 2:
                ck(f"零漂移 k = {k} 的個數 = Catalan", stop, math.comb(k - 1, k // 2) // (k // 2 + 1)) if k < 14 else None
            alive.append(float(Q(sum(cur.values()), 2 ** k)))
        tail[q] = alive
    ck("N_k（k = 1..13）", N[:13], [1, 1, 0, 1, 2, 0, 3, 7, 0, 12, 0, 30, 85])
    ck("Collatz 尾端 K = 10、20、40、60", [tail[3][k - 1] for k in (10, 20, 40, 60)], [.0625, .0261, .0058, .0019], 6e-5)
    ck("零漂移尾端 K = 11、21、41、60", [tail[4][k - 1] for k in (11, 21, 41, 60)], [.2256, .1682, .1224, .1026], 6e-5)
    C = [math.comb(2 * n, n) // (n + 1) for n in range(1000)]
    ck("C_n 為奇數的 n < 1000", [n for n, c in enumerate(C) if c % 2], [2 ** k - 1 for k in range(10)])
    ck("|2^k − 3^s| = 1 的解", [(k, s) for k in range(1, 300) for s in range(200) if abs(2 ** k - 3 ** s) == 1], [(1, 0), (1, 1), (2, 1), (3, 2)])
    cyc = set()
    for n in list(range(-60, 0)) + list(range(1, 61)):
        x = n
        for _ in range(400):
            x = T(x)
        c = [x]
        while T(c[-1]) != x:
            c.append(T(c[-1]))
        cyc.add((len(c), sum(v % 2 for v in c), min(c, key=abs)))
    ck("|n| ≤ 60 的循環（長度、奇數步、絕對值最小元）", sorted(cyc), [(1, 1, -1), (2, 1, 1), (3, 2, -5), (11, 7, -17)])
    out["Nk"], out["t3"], out["t4"], out["catpar"] = N[:13], tail[3], tail[4], [c % 2 for c in C[:32]]


def bernoulli_part():
    den = [int(bernoulli(2 * k).q) for k in range(1, 41)]
    ck("B_2k 分母 = (p−1) 整除 2k 的質數乘積（2k ≤ 80）", all(set(factorint(d)) == {p for p in factorint(math.factorial(82)) if 2 * k % (p - 1) == 0} and max(factorint(d).values()) == 1 for k, d in enumerate(den, 1)), True)
    ck("分母 B_2..B_12", den[:6], [6, 30, 42, 30, 66, 2730])
    ck("分母 ≡ 6（mod 12）", {d % 12 for d in den}, {6})
    out["bden"] = [sorted(factorint(d)) for d in den[:10]]


def cf(x, n):
    o = []
    for _ in range(n):
        a = int(mp.floor(x))
        o.append(a)
        x = 1 / (x - a)
    return o


def dens(a):
    q0, q1 = 0, 1
    o = [1]
    for x in a[1:]:
        q0, q1 = q1, x * q1 + q0
        o.append(q1)
    return o


def euler_part():
    def cyc(n):
        c = [n]
        while T(c[-1]) != n:
            c.append(T(c[-1]))
        return c
    r = []
    for n in (-1, 1, -5, -17):
        c = cyc(n)
        odd = [x for x in c if x % 2]
        pr = reduce(lambda a, x: a * (1 + Q(1, 3 * x)), odd, Q(1))
        ck(f"循環 {n}：2^k/3^s = 乘積", pr, Q(2 ** len(c), 3 ** len(odd)))
        r.append(str(pr))
    ck("四個循環的比值", r, ["2/3", "4/3", "8/9", "2048/2187"])
    b = []
    for k in range(1, 301):
        s = int(k * A)
        b.append(s / (3 * (k * math.log(2) - s * math.log(3))))
    ck("k ≤ 300：最小元上界的最大值", [max(b), 1 + int(np.argmax(b))], [6725, 233], 1)
    mp.mp.dps = 80
    a = cf(mp.log(2) / mp.log(3), 45)
    q = dens(a)
    ck("17087915 與 217976794617 是收斂分數分母", [x in q for x in (17087915, 217976794617)], [True, True])
    al = mp.log(2) / mp.log(3)
    c = al / (3 * mp.log(3) * mp.mpf(2) ** 68)
    K = 1 / mp.sqrt(2 * c)
    ck("k 的下界（假設驗證到 2^68）", float(K / 1e10), 2.78, .006)
    c71 = al / (3 * mp.log(3) * mp.mpf(2) ** 71)
    K71 = 1 / mp.sqrt(2 * c71)

    def none_ok(bound, cc):
        return not any(0 < al - mp.floor(al * qq) / qq < cc for qq in q if qq < bound)
    ck("範圍內沒有收斂分數滿足條件（2^68、2^71）", [none_ok(K, c), none_ok(K71, c71)], [True, True])
    ck("改用 2^71 的 k 下界", float(K71 / 1e10), 7.86, .02)
    x = np.linspace(-3, 5, 2000)
    g = {}
    for y in (1, 3, 6, 12):
        z = x + 1j * y
        g[y] = float(np.abs(z + (1 - (2 * z + 1) * np.cos(np.pi * z)) / 4).min())
    ck("|f| 在虛部 3、12 的最小值 ÷ 筆記", [g[3] / 9.3e3, g[12] / 7.1e16], [1, 1], .01)
    E = [abs(int(euler_number(2 * n))) for n in range(12)]
    ck("正割數", E[:7], [1, 1, 5, 61, 1385, 50521, 2702765])
    out["bound"], out["fgrow"] = b, [g[y] for y in (1, 3, 6, 12)]


def stirling():
    naive, real = [], []
    for k in range(1, 19):
        naive.append(sum(math.comb(k, s) / (2 ** k - 3 ** s) for s in range(1, k + 1) if 3 ** s < 2 ** k))
        cnt = 0
        for s in range(1, k + 1):
            if 3 ** s >= 2 ** k:
                break
        # 窮舉奇偶模式：c = Σ 3^(剩餘奇數步)·2^位置
        e = (np.arange(2 ** k)[:, None] >> np.arange(k)) & 1
        s = e.sum(1)
        rest = s[:, None] - np.cumsum(e, 1)
        c = (e * 3 ** rest * 2 ** np.arange(k)).sum(1)
        D = 2 ** k - 3 ** s
        m = (D > 0) & (s > 0)
        real.append(int(np.sum(c[m] % D[m] == 0)))
    ck("天真期望值 k = 8", naive[7], 5.10, .006)
    ck("實際整數解", real, [0 if k % 2 else 2 for k in range(1, 19)])
    H = -A * math.log2(A) - (1 - A) * math.log2(1 - A)
    ck("H(ln2/ln3)", H, .95, 5e-5)
    out["naive"], out["real"] = naive, real


def pell():
    mp.mp.dps = 80
    a = cf(mp.log(3, 2), 60)
    ck("log2 3 的部分商", a[:21], [1, 1, 1, 2, 2, 3, 1, 5, 2, 23, 2, 2, 1, 1, 55, 1, 4, 3, 1, 1, 15])
    ck("收斂分母", dens(a)[:10], [1, 1, 2, 5, 12, 41, 53, 306, 665, 15601])
    rate = [math.log(dens(s)[59]) / 60 for s in ([1] * 60, [1] + [2] * 59, a)]
    ck("成長率：黃金比、√2、log2 3（n = 59）", rate, [.468, .864, 1.135], 6e-4)
    ck("部分商幾何平均", math.exp(np.mean(np.log(a[1:]))), 2.604, 6e-4)
    P = lucas(2, -1, 300)
    ck("v2(P_n) = v2(n)", all(v2(P[n]) == v2(n) for n in range(1, 301)), True)
    ck("3 | P_n ⇔ 4 | n", all((P[n] % 3 == 0) == (n % 4 == 0) for n in range(1, 301)), True)
    out["cf"], out["rate"] = a[:21], rate


def motzkin():
    M = [1, 1]
    for n in range(2, 2001):
        M.append(((2 * n + 1) * M[-1] + (3 * n - 3) * M[-2]) // (n + 2))
    ck("M_0..M_9", M[:10], [1, 1, 2, 4, 9, 21, 51, 127, 323, 835])
    paths = [p for p in product((1, 0, -1), repeat=4) if sum(p) == 0 and min(np.cumsum(p)) >= 0]
    ck("長度 4 的路徑數、沒有水平步的", [len(paths), sum(0 not in p for p in paths)], [9, 2])
    ck("n = 2000 的比值", float(Q(M[2000], M[1999])), 2.99775, 1e-5)
    even = [n for n in range(2001) if M[n] % 2 == 0]

    def rule(n):
        return any((n + d) % 4 == 0 and (v2(n + d) % 2 == 0) for d in (1, 2))
    ck("偶數項的位置規則（n ≤ 2000）", even, [n for n in range(2001) if rule(n)])
    ck("偶數項比例", len(even) / 2001, 1 / 3, .002)
    out["mpaths"], out["mratio"], out["mpar"] = [list(p) for p in paths], [M[n] / M[n - 1] for n in range(1, 61)], [m % 2 for m in M[:32]]


def fermat():
    F = [2 ** 2 ** n + 1 for n in range(13)]
    ck("2^(2^n) − 1 = F_0…F_(n−1)", all(math.prod(F[:n]) == 2 ** 2 ** n - 1 for n in range(1, 13)), True)
    ck("(4^(2^n) − 1)/3 = F_1…F_n", all(math.prod(F[1:n + 1]) == (4 ** 2 ** n - 1) // 3 for n in range(1, 12)), True)

    def path(n, k):
        o = [n]
        for _ in range(k):
            o.append(T(o[-1]))
        return o
    ck("257 走 8 步", path(257, 8), [257, 386, 193, 290, 145, 218, 109, 164, 82])
    ck("255 走 8 步", path(255, 8), [255, 383, 575, 863, 1295, 1943, 2915, 4373, 6560])
    ck("F_2..F_9 的倍數", [ratio(f) for f in F[2:10]], [.41, 2.11, .86, 1.09, 1.04, .99, .93, .89], .006)
    out["p257"], out["p255"] = path(257, 8), path(255, 8)


if __name__ == "__main__":
    for part in (basics, three, mersenne, fibonacci, lucas_family, catalan, bernoulli_part, euler_part, stirling, pell, motzkin, fermat):
        part()
    if "--json" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"))
    print("\n全部相符" if not bad else f"\n{bad} 項不符")
    sys.exit(bool(bad))
