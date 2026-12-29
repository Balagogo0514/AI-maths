"""重算 docs/Taylor.md 與 docs/Fourier-Series.md 新增圖示的數字。只需要 numpy。
用法： python3 tools/basics/series.py [--json 輸出檔]；數字不符以非 0 結束。
"""
import json
import math
import sys
from fractions import Fraction

import numpy as np

bad = 0
out = {}


def check(name, got, want, tol=0.0):
    global bad
    g, w = np.ravel(np.array(got, float)), np.ravel(np.array(want, float))
    ok = g.shape == w.shape and bool(np.all(abs(g - w) <= tol))
    bad += not ok
    print("相符" if ok else "不符", name, "" if ok else f"算出 {g.tolist()}，筆記寫 {w.tolist()}")


# ---------- 泰勒 ----------
def coeffs():
    """ln x 在 a = 1：0 到 3 階多項式，在 x = 1.5 的值。"""
    def P(n, x):
        return sum((-1) ** (k + 1) * (x - 1) ** k / k for k in range(1, n + 1))
    check("ln 1.5 與 0 到 3 階的值", [math.log(1.5)] + [P(n, 1.5) for n in range(4)], [.4055, 0, .5, .375, .4167], 5e-5)


def remainder():
    """e^x 在 0 展開：誤差隨距離縮小的倍數，以及拉格朗日上界。"""
    def R(n, x):  # 用尾項相加，避免相減失準
        return sum(x**k / math.factorial(k) for k in range(n + 1, n + 40))
    h = [2.0**-k for k in range(8)]
    out["rem"] = [[R(n, x) for x in h] for n in (1, 2, 3, 4)]
    check("距離由 1/64 減半到 1/128，誤差縮小幾倍（1 到 4 階）", [R(n, h[6]) / R(n, h[7]) for n in (1, 2, 3, 4)], [4, 8, 16, 32], .1)
    act = [R(n, 1.0) for n in range(1, 7)]
    up = [math.e / math.factorial(n + 1) for n in range(1, 7)]
    out["bound"] = [act, up]
    check("x = 1，1 到 6 階的實際誤差", act, [.718, .218, .0516, .00995, .00162, .000226], 5e-4)
    check("同上，拉格朗日上界", up, [1.359, .453, .113, .0227, .00378, .000539], 5e-4)
    xi = [math.log(a * math.factorial(n + 1)) for n, a in enumerate(act, 1)]
    out["xi"] = xi
    check("由實際誤差反推的 ξ 都在 0 與 1 之間", all(0 < v < 1 for v in xi), True)
    check("1 階與 6 階的 ξ", [xi[0], xi[5]], [.362, .131], 5e-4)


def terms():
    """e^x 級數各項的大小 x^n / n!。"""
    out["terms"] = {x: [x**n / math.factorial(n) for n in range(36)] for x in (1, 5, 10)}
    check("x = 5、10 的最大項與位置", [max(out["terms"][5]), int(np.argmax(out["terms"][5])), max(out["terms"][10]), int(np.argmax(out["terms"][10]))], [26.04, 4, 2755.7, 9], .05)
    # 加到第幾次方，誤差才小於 0.01
    r = []
    for x in (1, 5, 10):
        s, n = 1.0, 0
        while abs(math.exp(x) - s) >= .01:
            n += 1
            s += x**n / math.factorial(n)
        r.append(n)
    check("x = 1、5、10 各要加到幾次方，誤差才小於 0.01", r, [4, 16, 29])


def cancel():
    """e^(-20) 逐項相加：雙精度與精確分數比較。"""
    t, s, T, Q = 1.0, 1.0, Fraction(1), Fraction(1)
    size, fl, ex = [1.0], [1.0], [1.0]
    for n in range(1, 101):
        t *= -20 / n
        s += t
        T *= Fraction(-20, n)
        Q += T
        size.append(abs(t))
        fl.append(abs(s))
        ex.append(abs(float(Q)))
    out["cancel"] = [size, fl, ex]
    check("最大的一項", max(size), 4.31e7, 1e5)
    check("雙精度與精確算術的結果", [fl[-1], ex[-1], math.exp(-20)], [6.15e-9, 2.06e-9, 2.06e-9], 1e-11)
    check("最大項的捨入誤差量級（一半的最後一位）", max(size) * 2.0**-53, 4.8e-9, 1e-10)


def spiral():
    """e^(iπ) 的部分和：每一項轉 90 度，走到 −1。"""
    p, z, t = [0j], 0j, 1 + 0j
    for n in range(0, 16):
        z += t
        p.append(z)
        t *= 1j * math.pi / (n + 1)
    out["spiral"] = [[w.real, w.imag] for w in p]
    check("加 4、8、12 項後離 −1 多遠", [abs(p[k] + 1) for k in (4, 8, 12)], [3.566, .224, .0019], 5e-4)


# ---------- 傅立葉 ----------
X = (np.arange(200000) + .5) / 200000 * 2 * math.pi - math.pi


def mean_int(v):
    return float(v.mean() * 2 * math.pi)


def ortho():
    fs = [np.sin(X), np.sin(2 * X), np.sin(3 * X), np.cos(X), np.cos(2 * X), np.cos(3 * X)]
    G = np.array([[mean_int(a * b) for b in fs] for a in fs])
    out["gram"] = (G / math.pi).tolist()
    check("六個波兩兩相乘的積分 = π × 單位矩陣", G / math.pi, np.eye(6), 1e-9)
    v = np.sin(2 * X) * np.sin(3 * X)
    check("sin 2x · sin 3x 的正面積、負面積", [mean_int(np.maximum(v, 0)), mean_int(np.minimum(v, 0))], [1.278, -1.278], 5e-4)
    out["area"] = mean_int(np.maximum(v, 0))


def saw(N, x):
    return sum(2 * (-1) ** (n + 1) / n * np.sin(n * x) for n in range(1, N + 1))


def sawtooth():
    b = [mean_int(X * np.sin(n * X)) / math.pi for n in range(1, 9)]
    out["saw_b"] = b
    check("f(x) = x 的 b₁ 到 b₈", b, [2 * (-1) ** (n + 1) / n for n in range(1, 9)], 1e-6)
    check("x = π/2 = 1.571，取 1、4、20 項", [float(saw(N, math.pi / 2)) for N in (1, 4, 20)], [2, 1.333, 1.521], 5e-4)


def sq(m, x):
    return 4 / math.pi * sum(np.sin((2 * k + 1) * x) / (2 * k + 1) for k in range(m))


def gibbs():
    r = []
    for m in (5, 20, 80):
        x = np.linspace(1e-6, .8, 400001)
        v = sq(m, x)
        r.append([float(x[v.argmax()]), float(v.max())])
    out["gibbs"] = r
    check("5、20、80 個波：最高點位置", [a for a, _ in r], [.3142, .0785, .0196], 2e-4)
    check("5、20、80 個波：最高點高度", [b for _, b in r], [1.182, 1.179, 1.179], 6e-4)
    x = np.linspace(0, math.pi, 2000001)[1:]
    si = float((np.sin(x) / x).mean() * math.pi)
    check("極限高度 (2/π)∫₀^π sin t / t dt", 2 / math.pi * si, 1.17898, 1e-5)
    check("跳躍點上的值恆為 0", [float(sq(m, 0.0)) for m in (5, 20, 80)], [0, 0, 0])
    check("固定點 x = 0.5 的誤差（5、20、80 個波）", [abs(float(sq(m, .5)) - 1) for m in (5, 20, 80)], [.0159, .0148, .0010], 5e-5)


def parseval():
    tot = 2.0                                          # 方波：(1/π)∫1 dx
    e = [(4 / math.pi / n) ** 2 / tot * 100 for n in (1, 3, 5, 7, 9)]
    s = [(2 / n) ** 2 / (2 * math.pi**2 / 3) * 100 for n in range(1, 6)]
    out["pars"] = [e, s]
    check("方波：1、3、5、7、9 倍頻占的能量（%）", e, [81.06, 9.01, 3.24, 1.65, 1.00], .006)
    check("f(x) = x：1 到 5 倍頻占的能量（%）", s, [60.79, 15.20, 6.75, 3.80, 2.43], .006)
    check("前 5 個波合計（%）", [sum(e), sum(s)], [95.96, 88.97], .01)
    check("所有波加起來（各取 100 萬項，%）", [sum((4 / math.pi / n) ** 2 for n in range(1, 2000001, 2)) / 2 * 100, sum(4 / n**2 for n in range(1, 1000001)) / (2 * math.pi**2 / 3) * 100], [100, 100], 1e-3)


def kernel():
    def D(N, t):
        return np.sin((N + .5) * t) / np.sin(t / 2)
    t = X
    check("kernel 的總面積 ÷ 2π（N = 3、10、40）", [mean_int(D(N, t)) / (2 * math.pi) for N in (3, 10, 40)], [1, 1, 1], 1e-9)
    check("kernel 在 0 的高度（N = 3、10）", [1 + 2 * N for N in (3, 10)], [7, 21])
    a = [mean_int(abs(D(N, t))) / (2 * math.pi) for N in (3, 10, 40)]
    check("取絕對值後的面積 ÷ 2π 會變大", a, [1.778, 2.223, 2.770], 5e-4)
    # 方波右側 x = 1 附近，g(t) 乘高頻波的積分
    f = lambda x: np.where(np.mod(x, 2 * math.pi) < math.pi, 1.0, -1.0)
    u = (np.arange(400000) + .5) / 400000 * math.pi
    g = (f(1 - u) + f(1 + u) - 2) / (2 * np.sin(u / 2))
    r = [float((g * np.sin((N + .5) * u)).mean()) for N in (3, 10, 40)]
    out["osc"] = r
    s = [float(sum(4 / math.pi * math.sin(n) / n for n in range(1, N + 1, 2))) - 1 for N in (3, 10, 40)]
    check("兩種算法的 S_N(1) − 1 相同", r, s, 1e-4)
    check("S_N(1) − 1 的大小", [abs(v) for v in r], [.1313, .0649, .0124], 5e-5)


if __name__ == "__main__":
    for fn in (coeffs, remainder, terms, cancel, spiral, ortho, sawtooth, gibbs, parseval, kernel):
        fn()
    if "--json" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"))
    print("全部相符" if not bad else f"{bad} 項不符")
    sys.exit(bool(bad))
