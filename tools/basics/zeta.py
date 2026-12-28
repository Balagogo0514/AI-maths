"""黎曼 zeta 函數筆記的數字：級數、特殊值、Euler 乘積、質數定理、互質比例、前十個零點。
都是有限範圍的數值檢查或固定種子的抽樣，不是證明。
需要 numpy、mpmath。用法： python3 tools/basics/zeta.py [--json 輸出檔]
"""
import json, math, sys
import numpy as np
from mpmath import mp, mpc, mpf

bad = 0
out = {}
G = 0.5772156649015329


def check(name, got, want, tol=0):
    global bad
    ok = got == want if not tol else bool(np.all(np.abs(np.array(got, float) - np.array(want, float)) <= tol))
    bad += not ok
    print(("相符  " if ok else "不符  ") + name, got if ok else f"算出 {got}，筆記寫 {want}")


def sieve(n):
    s = np.ones(n + 1, bool)
    s[:2] = False
    for i in range(2, math.isqrt(n) + 1):
        if s[i]:
            s[i * i::i] = False
    return s


def series():
    n = np.arange(1, 10 ** 6 + 1, dtype=float)
    P = {s: np.cumsum(n ** -s) for s in (1, 2, 3)}
    N = (10, 100, 1000, 10 ** 4, 10 ** 6)
    check("級數部分和，s = 2", [round(float(P[2][k - 1]), 10) for k in N], [1.5497677312, 1.6349839002, 1.6439345667, 1.6448340718, 1.6449330668], 1e-10)
    check("級數部分和，s = 3", [round(float(P[3][k - 1]), 10) for k in N], [1.1975319857, 1.2020074007, 1.2020564037, 1.2020568982, 1.2020569032], 1e-10)
    K = (100, 10 ** 4, 10 ** 6)
    check("調和級數", [round(float(P[1][k - 1]), 4) for k in K], [5.1874, 9.7876, 14.3927])
    check("ln N + γ", [round(math.log(k) + G, 4) for k in K], [5.1824, 9.7876, 14.3927])
    ks = np.unique(np.geomspace(1, 10 ** 6, 200).astype(int))
    out["part"] = [[int(k)] + [float(P[s][k - 1]) for s in (1, 2, 3)] for k in ks]
    z = [float(mp.zeta(s)) for s in (2, 3)]
    out["gap"] = [[10 ** k] + [float(z[i] - P[i + 2][10 ** k - 1]) for i in (0, 1)] for k in range(5)]


def special():
    mp.dps = 25
    check("ζ(2)、ζ(4)、ζ(6)、ζ(8)、ζ(3)", [round(float(mp.zeta(k)), 10) for k in (2, 4, 6, 8, 3)], [1.6449340668, 1.0823232337, 1.017343062, 1.0040773562, 1.2020569032])
    check("  偶數點等於 π 冪除以 6、90、945、9450", all(abs(mp.zeta(k) - mp.pi ** k / d) < mpf(10) ** -23 for k, d in ((2, 6), (4, 90), (6, 945), (8, 9450))), True)
    check("ζ(0)、ζ(−1)、ζ(−3)、ζ(−2)", [round(float(mp.zeta(k)), 10) for k in (0, -1, -3, -2)], [-.5, -.0833333333, .0083333333, 0])
    check("(s−1)ζ(s)", [round(float(d * mp.zeta(1 + mpf(d))), 6) for d in (.1, .01, .001)], [1.058445, 1.005779, 1.000577])


def euler(p):
    p6 = p[p <= 10 ** 6].astype(float)
    q = np.cumprod(1 / (1 - p6 ** -2))
    at = lambda P: float(q[np.searchsorted(p6, P, "right") - 1])
    v = [at(P) for P in (10, 100, 1000, 10 ** 4, 10 ** 6)]
    z2 = math.pi ** 2 / 6
    check("Euler 乘積，s = 2", [round(x, 8) for x in v], [1.59505208, 1.6419452, 1.64472519, 1.64491792, 1.64493396])
    out["egap"] = [z2 - x for x in v]
    check("  與 ζ(2) 的差", [float("%.1e" % (z2 - x)) for x in v], [5.0e-2, 3.0e-3, 2.1e-4, 1.6e-5, 1.1e-7])
    check("  差除以 ζ(2)/(P ln P)", [round((z2 - x) * P * math.log(P) / z2, 2) for x, P in zip(v, (10, 100, 1000, 10 ** 4, 10 ** 6))], [.7, .84, .88, .9, .94])
    check("  質數個數；s = 3 的乘積", [len(p6), round(float(np.prod(1 / (1 - p6 ** -3))), 10)], [78498, 1.2020569032])
    S5 = [a * b * c for a in (2 ** i for i in range(20)) for b in (3 ** i for i in range(13)) for c in (5 ** i for i in range(9)) if a * b * c <= 10 ** 6]
    t = math.fsum(1 / k ** 2 for k in S5)
    check("只含 2、3、5 的整數：個數、倒數平方和、差", [len(S5), round(t, 8), float("%.0e" % (1.5625 - t))], [507, 1.5625, 5e-11])
    mp.dps = 25
    L = np.zeros(10 ** 6 + 1)
    for r in p6.astype(int):
        k = int(r)
        while k <= 10 ** 6:
            L[k] = math.log(r)
            k *= int(r)
    n = np.arange(1, 10 ** 6 + 1, dtype=float)
    check("log ζ(2)、乘積取對數", [round(math.log(z2), 10), round(float(-np.log1p(-p6 ** -2).sum()), 8)], [.4977003025, .49770023])
    check("−ζ′(2)/ζ(2)、ΣΛ(n)/n²", [round(float(-mp.zeta(2, derivative=1) / mp.zeta(2)), 10), round(float((L[1:] / n ** 2).sum()), 8)], [.5699609931, .56995999])


def pnt(s, p):
    X = np.unique(np.concatenate([np.geomspace(100, 10 ** 7, 400).astype(int), [10 ** k for k in range(2, 8)]]))
    pi = np.cumsum(s)
    lg = np.zeros(len(s))
    for r in p:
        k = int(r)
        while k < len(s):
            lg[k] = math.log(r)
            if r > 3163:
                break
            k *= int(r)
    psi = np.cumsum(lg)
    li = lambda x: float(mp.li(x))
    K = [10 ** k for k in (3, 4, 5, 6)]
    check("π(x)", [int(pi[k]) for k in K] + [int(pi[10 ** 7])], [168, 1229, 9592, 78498, 664579])
    check("x/ln x", [round(k / math.log(k), 1) for k in K], [144.8, 1085.7, 8685.9, 72382.4])
    check("li(x)", [round(li(k), 1) for k in K], [177.6, 1246.1, 9629.8, 78627.5])
    check("π(x) ln x / x", [round(float(pi[k]) * math.log(k) / k, 4) for k in K], [1.1605, 1.132, 1.1043, 1.0845])
    check("ψ(x)/x", [round(float(psi[k]) / k, 5) for k in K], [.99668, 1.00134, 1.00052, .99959])
    r = [float(pi[x]) * math.log(x) / x for x in np.geomspace(100, 10 ** 7, 400).astype(int)]
    check("π(x) ln x / x 在 400 點的最小、最大", [round(min(r), 4), round(max(r), 4)], [1.0712, 1.2482])
    out["pnt"] = [[int(x), float(pi[x]) * math.log(x) / x, float(pi[x]) / li(x), float(psi[x]) / x] for x in X[::2]]
    pf = p.astype(float)
    H, Q = np.cumsum(1 / pf), np.exp(np.cumsum(-np.log1p(-1 / pf)))
    M = 0.2614972128476428
    at = lambda A, x: float(A[np.searchsorted(p, x, "right") - 1])
    W = (100, 10 ** 4, 10 ** 6, 10 ** 7)
    check("Σ1/p", [round(at(H, x), 5) for x in W], [1.80282, 2.48306, 2.88733, 3.04145])
    check("ln ln x + M", [round(math.log(math.log(x)) + M, 5) for x in W], [1.78868, 2.48182, 2.88729, 3.04144])
    check("Π(1−1/p)⁻¹", [round(at(Q, x), 4) for x in W], [8.3114, 16.4245, 24.6074, 28.7078])
    check("e^γ ln x", [round(math.exp(G) * math.log(x), 4) for x in W], [8.2021, 16.4043, 24.6064, 28.7075])
    out["mert"] = [[int(x), at(H, x), math.log(math.log(x)) + M] for x in np.geomspace(3, 10 ** 7, 120)]


def coprime(p):
    r = np.random.default_rng(0)
    a = np.gcd(r.integers(1, 10 ** 6 + 1, 10 ** 6), r.integers(1, 10 ** 6 + 1, 10 ** 6)) == 1
    v = [float(a[:k].mean()) for k in (100, 1000, 10 ** 4, 10 ** 5, 10 ** 6)]
    c = 6 / math.pi ** 2
    check("互質比例（種子 0，取前 100、…、100 萬對）", [round(x, 4) for x in v], [.58, .61, .6179, .6099, .6075])
    check("  都在 4 倍標準誤內", all(abs(x - c) < 4 * math.sqrt(c * (1 - c) / k) for x, k in zip(v, (100, 1000, 10 ** 4, 10 ** 5, 10 ** 6))), True)
    f = np.ones(10 ** 6 + 1, bool)
    for q in p[p <= 1000]:
        f[int(q) ** 2::int(q) ** 2] = False
    check("1 到 100 萬無平方因子的比例；6/π²", [round(float(f[1:].mean()), 6), round(c, 6)], [.607926, .607927])
    g = [[int(math.gcd(i, j) == 1) for j in range(1, 31)] for i in range(1, 31)]
    out["grid"] = g
    check("30×30 方格中互質的格數", sum(map(sum, g)), 555)
    out["sf"] = [int(k) for k in range(1, 101) if f[k]]
    check("1 到 100 無平方因子的個數", len(out["sf"]), 61)


def zeros():
    mp.dps = 25
    z = [mp.zetazero(k) for k in range(1, 11)]
    check("前 10 個零點的虛部", [round(float(x.imag), 4) for x in z], [14.1347, 21.022, 25.0109, 30.4249, 32.9351, 37.5862, 40.9187, 43.3271, 48.0052, 49.7738])
    check("  ζ 在這些點都小於 10⁻¹⁵", all(abs(mp.zeta(x)) < 1e-15 for x in z), True)
    out["zeros"] = [float(x.imag) for x in z]
    mp.dps = 15
    out["half"] = [[t / 10, float(abs(mp.zeta(mpc(.5, t / 10))))] for t in range(501)]


if __name__ == "__main__":
    s = sieve(10 ** 7)
    p = np.flatnonzero(s)
    series(), special(), euler(p), pnt(s, p), coprime(p), zeros()
    if "--json" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"))
    print("全部相符" if not bad else f"{bad} 項不符")
    sys.exit(bool(bad))
