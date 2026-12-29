"""重算 docs/Riemann-Hypothesis.md（零點、函數方程、§14 的有限範圍檢查）與 docs/KV-Cache.md §13、§14.2、§16。
需要 numpy、mpmath。用法： python3 tools/basics/check8.py
"""
import math
import sys

import mpmath as mp
import numpy as np

bad = 0


def check(name, got, want, tol=0):
    global bad
    g, w = np.ravel(np.array(got, float)), np.ravel(np.array(want, float))
    ok = g.shape == w.shape and bool(np.all(abs(g - w) <= tol))
    bad += not ok
    print("相符" if ok else "不符", name, "" if ok else f"算出 {g.tolist()}，筆記寫 {w.tolist()}")


def sieve(n):
    s = np.ones(n + 1, bool)
    s[:2] = False
    for p in range(2, math.isqrt(n) + 1):
        if s[p]:
            s[p * p::p] = False
    return s


def riemann():
    check("RH §5.2 前三個零點的虛部", [mp.zetazero(k).imag for k in (1, 2, 3)], [14.1347, 21.0220, 25.0109], 6e-5)
    check("RH §5.1 ζ(−2)、ζ(−4)、ζ(−6)", [mp.zeta(-k) for k in (2, 4, 6)], [0, 0, 0], 1e-15)
    check("RH §1.1 ζ(2)", mp.zeta(2), mp.pi**2 / 6, 1e-14)
    xi = lambda s: mp.pi ** (-s / 2) * mp.gamma(s / 2) * mp.zeta(s)
    s = mp.mpc(.3, 4)
    check("RH §4 函數方程兩邊的差（s = 0.3+4i）", abs(xi(s) - xi(1 - s)), 0, 1e-14)

    N = 2 * 10**6
    sigma = np.ones(N + 1, dtype=np.int64)
    for d in range(2, N + 1):
        sigma[d::d] += d
    n = np.arange(3, N + 1)
    r = sigma[3:] / (n * np.log(np.log(n)))
    top = r[5041 - 3:]
    e = math.exp(np.euler_gamma)
    check("RH §14.1 Robin 比值的最大值、位置、e^γ", [top.max(), 5041 + top.argmax(), e], [1.7558, 10080, 1.7811], 6e-5)
    check("RH §14.1 3 到 5040 之間違反 Robin 的個數", (r[:5040 - 2] >= e).sum(), 26)

    M = 10**6
    mu = np.ones(M + 1, dtype=np.int64)
    for p in np.flatnonzero(sieve(M)):
        mu[p::p] *= -1
        if p * p <= M:
            mu[p * p::p * p] = 0
    check("RH §14.1 M(10⁶)", mu[1:].sum(), 212)

    X = 10**7
    pi = np.cumsum(sieve(X))
    q = {x: abs(int(pi[x]) - float(mp.li(x))) / (math.sqrt(x) * math.log(x) / 8 / math.pi)
         for x in [*range(2657, X + 1, 997), M, X]}
    x = max(q, key=q.get)
    check("RH §14.2 Schoenfeld 比值的最大值與位置", [q[x], x], [.9645, 2657], 6e-5)
    check("RH §14.2 li(10⁷) − π(10⁷)", float(mp.li(X)) - int(pi[X]), 339.4, .05)


def kv():
    g = np.random.default_rng(0)
    v = [np.var((g.standard_normal((50000, d)) * g.standard_normal((50000, d))).sum(1)) / d for d in (16, 64, 256)]
    check("KV §13.1 點積的變異數 ÷ dₖ", v, [1, 1, 1], .03)

    d = 64
    w = 10000.0 ** (-2 * np.arange(d // 2) / d)

    def rot(x, p):
        c, s, a, b = np.cos(p * w), np.sin(p * w), x[::2], x[1::2]
        return np.stack([a * c - b * s, a * s + b * c], 1).ravel()

    q, k = g.standard_normal((2, d))
    check("KV §14.2 兩個位置一起平移，點積不變", max(abs(rot(q, i) @ rot(k, j) - rot(q, i + t) @ rot(k, j + t))
          for i, j, t in ((5, 2, 100), (40, 7, 3000))), 0, 1e-11)
    check("KV §14.2 點積等於 qᵀR(j−i)k", rot(q, 5) @ rot(k, 2) - q @ rot(k, 2 - 5), 0, 1e-12)
    wrong = abs(rot(q, 5) @ rot(k, 2) - q @ rot(k, 5 - 2))
    check("KV §14.2 寫成 R(i−j) 就不相等", wrong > 1, True)

    p = 768 * 64 * 12
    check("KV §16 投影參數（一組、三組）", [p, 3 * p], [589824, 1769472])
    check("KV §16 分數個數與 MB", [12 * 1024**2, 12 * 1024**2 * 4 / 1e6], [12582912, 50], .5)
    check("KV §16 一層的 cache（MB）", 2 * 12 * 1024 * 64 * 4 / 1e6, 6.3, .05)


if __name__ == "__main__":
    riemann()
    kv()
    print("全部相符" if not bad else f"{bad} 項不符")
    sys.exit(bool(bad))
