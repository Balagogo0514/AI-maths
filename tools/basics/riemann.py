"""重算 docs/Riemann-Hypothesis.md 四張圖的數字：對稱、質數計數的誤差、零點的波、Robin 比值、零點間距。
需要 numpy、mpmath。用法： python3 tools/basics/riemann.py [--json 輸出檔]
"""
import io
import json
import math
import multiprocessing
import os
import sys
from contextlib import redirect_stdout

import mpmath as mp
import numpy as np

bad = 0
out = {}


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


def strip():
    """在前三個零點的高度，水平走過臨界帶。"""
    sig = np.linspace(0, 1, 101)
    out["sigma"] = sig.tolist()
    out["strip"] = [[float(abs(mp.zeta(mp.mpc(a, mp.zetazero(k).imag)))) for a in sig] for k in (1, 2, 3)]
    check("水平走過帶子，最小值的位置", [sig[int(np.argmin(r))] for r in out["strip"]], [.5] * 3, 1e-9)
    # 對稱：ζ(s)=0 時 ζ(1−s)、ζ(s̄) 也是 0；用 |ξ| 在四個角相等來檢查
    xi = lambda s: abs(s * (s - 1) * mp.pi ** (-s / 2) * mp.gamma(s / 2) * mp.zeta(s))
    v = [xi(mp.mpc(a, b)) for a in (.8, .2) for b in (14, -14)]
    check("四個對稱點的 |ξ| 相等（相對差）", [abs(x / v[0] - 1) for x in v], [0] * 4, 1e-12)


def count():
    X = 10**8
    s = sieve(X)
    pi = np.cumsum(s, dtype=np.int32)
    ks = (4, 5, 6, 7, 8)
    P, L = [int(pi[10**k]) for k in ks], [round(float(mp.li(10**k))) for k in ks]
    out["pi"], out["li"] = P, L
    check("π(10ᵏ)，k = 4 到 8", P, [1229, 9592, 78498, 664579, 5761455])
    check("li(10ᵏ) 四捨五入", L, [1246, 9630, 78628, 664918, 5762209])
    x = np.unique(np.logspace(math.log10(2657), 8, 400).astype(int))
    e = np.array([abs(float(mp.li(int(t))) - int(pi[t])) for t in x])
    b = np.sqrt(x) * np.log(x) / (8 * math.pi)
    out["err"] = [x.tolist(), e.tolist(), b.tolist()]
    check("取樣點全部低於 RH 的上界", bool((e < b).all()), True)
    check("x = 10⁸ 的誤差、上界", [e[-1], b[-1]], [754, 7329], 1)
    return s


def waves(s):
    N = 10**4
    th = np.zeros(N + 1)
    for p in np.flatnonzero(s[:N + 1]):
        q = int(p)
        while q <= N:
            th[q] = math.log(p)
            q *= int(p)
    psi = np.cumsum(th)
    x = np.logspace(1, 4, 900)
    g = np.array([float(mp.zetazero(k).imag) for k in range(1, 101)])
    w = -2 * np.real(np.exp(1j * np.outer(g, np.log(x))) / (.5 + 1j * g)[:, None])   # −2Re(x^ρ/ρ) ÷ √x
    real = (psi[np.floor(x).astype(int)] - x) / np.sqrt(x)
    rest = -(math.log(2 * math.pi) + .5 * np.log(1 - x**-2.0)) / np.sqrt(x)
    out["wx"], out["w3"], out["real"], out["sum"] = x.tolist(), w[:3].tolist(), real.tolist(), (w.sum(0) + rest).tolist()
    check("前三個波的高度（2/|ρ|）", 2 / abs(.5 + 1j * g[:3]), [.1414, .0951, .0799], 6e-5)
    r = [float(np.corrcoef(real, w[:k].sum(0) + rest)[0, 1]) for k in (3, 10, 100)]
    out["corr"] = r
    check("前 3、10、100 個波與真正誤差的相關係數", r, [.774, .850, .957], 6e-4)
    check("(ψ(x) − x)/√x 在 10 到 10⁴ 的最大絕對值", abs(real).max(), .946, 6e-4)


def robin():
    N = 2 * 10**6
    sig = np.ones(N + 1, dtype=np.int64)
    for d in range(2, N + 1):
        sig[d::d] += d
    n = np.arange(3, N + 1)
    r = sig[3:] / (n * np.log(np.log(n)))
    e = math.exp(np.euler_gamma)
    v = n[r >= e]
    out["viol"] = [v.tolist(), r[r >= e].tolist()]
    edges = np.unique(np.logspace(1, math.log10(N), 140).astype(int))
    pts = [a + int(np.argmax(r[a - 3:b - 3])) for a, b in zip(edges, edges[1:])]
    out["robin"] = [pts, [float(r[p - 3]) for p in pts]]
    check("違反 Robin 的個數與最大的一個", [len(v), v.max()], [26, 5040])
    check("5041 以上的最大比值與位置", [r[5041 - 3:].max(), 5041 + r[5041 - 3:].argmax()], [1.7558, 10080], 6e-5)


def zeros(T=10000.0):
    """用 Riemann–Siegel 公式（主和加第一修正項）掃描 Z(t) 變號，得到高度 T 以內線上的零點。"""
    def theta(t):
        return t / 2 * np.log(t / (2 * np.pi)) - t / 2 - np.pi / 8 + 1 / (48 * t) + 7 / (5760 * t**3)

    def Z(t):
        a = np.sqrt(t / (2 * np.pi))
        m = np.floor(a).astype(int)
        z = np.zeros_like(t)
        th = theta(t)
        for n in range(1, m.max() + 1):
            z += np.where(n <= m, 2 / math.sqrt(n) * np.cos(th - t * math.log(n)), 0)
        p = a - m
        c0 = np.cos(2 * np.pi * (p * p - p - 1 / 16)) / np.cos(2 * np.pi * p)
        return z + (-1.0) ** (m - 1) * a**-.5 * c0

    t = np.arange(10, T, .01) + .0012345
    z = np.concatenate([Z(c) for c in np.array_split(t, 40)])
    i = np.flatnonzero(np.sign(z[:-1]) != np.sign(z[1:]))
    lo, hi, zl = t[i], t[i + 1], z[i]
    for _ in range(30):
        mid = (lo + hi) / 2
        zm = Z(mid)
        same = np.sign(zm) == np.sign(zl)
        lo, hi = np.where(same, mid, lo), np.where(same, hi, mid)
    return (lo + hi) / 2


def spacing():
    g = zeros()
    check("高度 10,000 以內：線上找到的零點數、整條帶子的零點數", [len(g), int(mp.nzeros(10000))], [10142, 10142])
    ks = (100, 1000, 5000, 10000)
    check("抽 4 個零點與 mpmath 比（容許 0.002）", [g[k - 1] - float(mp.zetazero(k).imag) for k in ks], [0] * 4, .002)
    u = g / (2 * math.pi) * np.log(g / (2 * math.pi * math.e))   # 拉平成平均間距 1
    d = np.diff(u)
    h, _ = np.histogram(d, bins=np.arange(0, 3.01, .1))
    out["gap"] = (h / len(d) / .1).tolist()
    gue = lambda s: 32 / math.pi**2 * s * s * np.exp(-4 * s * s / math.pi)
    c = np.arange(.05, 3, .1)
    H = h / len(d) / .1
    check("平均間距", d.mean(), 1, .001)
    check("間距小於 0.2 的比例（%）：零點、隨機點", [100 * (d < .2).mean(), 100 * (1 - math.exp(-.2))], [.42, 18.13], .006)
    check("與 GUE 曲線、與隨機點曲線的平均差", [abs(H - gue(c)).mean(), abs(H - np.exp(-c)).mean()], [.028, .274], 6e-4)


def part(k):
    f = io.StringIO()
    with redirect_stdout(f):
        (strip, lambda: waves(count()), robin, spacing)[k]()
    return f.getvalue(), bad, out


if __name__ == "__main__":
    data = {}
    with multiprocessing.Pool(min(4, os.cpu_count())) as pool:
        for text, b, o in pool.imap(part, range(4), chunksize=1):
            print(text, end="")
            total = data.setdefault("_bad", 0) + b
            data.update(o)
            data["_bad"] = total
    bad = data.pop("_bad")
    if "--json" in sys.argv:
        json.dump(data, open(sys.argv[sys.argv.index("--json") + 1], "w"), default=lambda v: v.item())
    print("全部相符" if not bad else f"{bad} 項不符")
    sys.exit(bool(bad))
