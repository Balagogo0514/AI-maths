"""重算 docs/Brownian-Motion.md 的數字（需要 numpy、scipy、sympy，約 15 秒）。

用法：python3 tools/basics/brownian.py
數字不符時以非 0 結束。用到亂數的項目固定了種子，並以約 4 個標準誤為容許範圍。
"""
import sys
from math import asin, cosh, erf, exp, log, pi, sin, sinh, sqrt, tanh

import numpy as np
import sympy as sp
from scipy.integrate import quad
from scipy.linalg import eigh_tridiagonal
from scipy.optimize import brentq
from scipy.special import gammaln, ive
from scipy.stats import binom, norm
BAD = 0


def check(name, got, want, tol=5e-4):
    global BAD
    g, w = (list(v) if isinstance(v, (list, tuple)) else [v] for v in (got, want))
    ok = len(g) == len(w) and all(abs(float(a) - float(b)) <= tol for a, b in zip(g, w))
    BAD += not ok
    print("相符" if ok else "不符", name, [float(f"{float(v):.6g}") for v in g], "" if ok else f"筆記寫 {want}")


# §1 共變異數 min(s,t)
rng = np.random.default_rng(1)
z = rng.normal(size=(400000, 2))
Bs = z[:, 0] * sqrt(0.3)
check("E[B_0.3 B_0.8]", (Bs * (Bs + z[:, 1] * sqrt(0.5))).mean(), 0.298, 1e-3)

# §3 與 §6 同一條路徑越切越細
r0 = np.random.default_rng(0)
N = 2**20
inc = r0.normal(size=N) / sqrt(N)
B = np.r_[0, inc.cumsum()]
tv, qv = [], []
for m in (2**10, 2**14, 2**20):
    q = np.diff(B[::N // m])
    tv.append(abs(q).sum())
    qv.append((q * q).sum())
check("位移絕對值總和", tv, [25.9, 102, 818], 0.6)
check("位移平方總和", qv, [1.014, 0.998, 1.002], 6e-4)
end = B[-1]
check("∫B dB：左端與公式、中點與公式", [(B[:-1] * inc).sum(), (end**2 - 1) / 2, ((B[:-1] + B[1:]) / 2 * inc).sum(), end**2 / 2],
      [-0.0844, -0.0835, 0.4165, 0.4165], 6e-5)

# §4 熱方程：公式解與 100 萬個粒子
exact = (erf(1.5 / sqrt(2)) + erf(0.5 / sqrt(2))) / 2
mc = (abs(0.5 + r0.normal(size=10**6)) < 1).mean()
check("公式解", exact, 0.62466, 6e-6)
check("粒子（筆記 0.62532）", mc, exact, 0.002)
check("標準誤", sqrt(exact * (1 - exact) / 10**6), 0.0005, 5e-5)

# §5 從 [0,1] 離開：切 100 格解線性方程組
A = np.eye(101)
for i in range(1, 100):
    A[i, i - 1] = A[i, i + 1] = -0.5
right = np.zeros(101)
right[100] = 1
time = np.r_[0, np.full(99, 1e-4), 0]
check("x=0.3：從 1 離開、平均時間", [np.linalg.solve(A, right)[30], np.linalg.solve(A, time)[30]], [0.3, 0.21], 1e-9)

# §5 單位正方形的溫度：級數解與球面行走
series = sum(4 / (k * pi) * sin(k * pi / 2) * sinh(k * pi * 0.75) / sinh(k * pi) for k in range(1, 60, 2))
M = 400000
p = np.tile([0.5, 0.75], (M, 1))
top = 0
while len(p):
    D = np.stack([p[:, 0], 1 - p[:, 0], p[:, 1], 1 - p[:, 1]], 1)
    near = D.min(1)
    done = near < 1e-4
    top += int((D[done].argmin(1) == 3).sum())
    p, near = p[~done], near[~done]
    a = rng.uniform(0, 2 * pi, len(p))
    p = p + near[:, None] * np.stack([np.cos(a), np.sin(a)], 1)
check("級數解", series, 0.54053, 6e-6)
check("40 萬次亂走（筆記用 400 萬次，0.54042）", top / M, series, 0.0032)
check("400 萬次的標準誤", sqrt(series * (1 - series) / 4e6), 0.00025, 5e-6)

# §6 Itô 公式，f=x³，另一條路徑
rng = np.random.default_rng(1)
rng.normal(size=(400000, 2))
gbm = np.exp((0.1 - 0.125) * 4 + 0.5 * 2 * rng.normal(size=10**6))
inc = rng.normal(size=N) / sqrt(N)
b = np.r_[0, inc.cumsum()]
part = (3 * b[:-1]**2 * inc).sum()
check("B³、兩項相加、漏掉一項", [b[-1]**3, part + (3 * b[:-1]).sum() / N, part], [2.889, 2.885, 0.945], 6e-4)

# §7 反射原理、反正弦定律、三維回家的機率
n = 10000
k = np.arange(n + 1)
pm, S = binom.pmf(k, n, 0.5), 2 * k - n
check("碰到 1：連續、10000 步", [2 * norm.sf(1), pm[S >= 100].sum() + pm[S > 100].sum()], [0.31731, 0.31733], 6e-6)
w = np.array([[1 if c >> i & 1 else -1 for i in range(12)] for c in range(4096)]).cumsum(1)
check("鏡射等式：窮舉 12 步", (w.max(1) >= 4).sum(), (w[:, -1] >= 4).sum() + (w[:, -1] > 4).sum(), 0)
k = np.arange(5001)
half = lambda j: gammaln(2 * j + 1) - 2 * gammaln(j + 1) - 2 * j * log(2)
lead = np.exp(half(k) + half(5000 - k))
f = k / 5000
F = lambda v: 2 / pi * asin(sqrt(v))
check("領先時間：兩端、中間（10000 步）", [lead[(f <= 0.1) | (f >= 0.9)].sum(), lead[(f >= 0.45) & (f <= 0.55)].sum()], [0.410, 0.064], 6e-4)
check("領先時間：連續極限", [2 * F(0.1), F(0.55) - F(0.45)], [0.4097, 0.0638], 6e-5)
check("三維回到原點", 1 - 1 / quad(lambda v: ive(0, v / 3)**3, 0, np.inf, limit=500)[0], 0.3405, 6e-5)

# §8 往原點拉、幾何布朗運動
check("OU 時間 5 的變異數", 1 - exp(-10), 1.000)
check("幾何布朗：平均、中位數、低於起點（公式）", [exp(0.4), exp(-0.1), norm.cdf(0.1)], [1.492, 0.905, 0.540], 6e-4)
check("同上（100 萬次模擬）", [gbm.mean(), np.median(gbm), (gbm < 1).mean()], [1.492, 0.905, 0.540], 0.01)


# §8.1 Black–Scholes
def call(S, K, r, s, T):
    d1 = (log(S / K) + (r + s * s / 2) * T) / (s * sqrt(T))
    return S * norm.cdf(d1) - K * exp(-r * T) * norm.cdf(d1 - s * sqrt(T))


c = call(100, 100, 0.02, 0.2, 1)
check("一步的例子", [20 / 30, 2 / 3 * 100 - 60, 2 / 3 * 120 - 60, 2 / 3 * 90 - 60], [2 / 3, 6.67, 20, 0], 5e-3)
check("σ=0.1、0.2、0.4 的價格", [call(100, 100, 0.02, s, 1) for s in (0.1, 0.2, 0.4)], [5.02, 8.92, 16.70], 6e-3)
check("公式", c, 8.916, 6e-4)
pay = exp(-0.02) * np.maximum(100 * np.exp(0.2 * np.random.default_rng(0).normal(size=4 * 10**6)) - 100, 0)
check("400 萬次模擬、標準誤", [pay.mean(), pay.std() / 2000], [8.911, 0.007], 6e-4)
up = exp(0.2 / sqrt(1000))
q = (exp(0.02 / 1000) - 1 / up) / (up - 1 / up)
j = np.arange(1001)
check("切成 1000 步", exp(-0.02) * (binom.pmf(j, 1000, q) * np.maximum(100 * up**(2.0 * j - 1000) - 100, 0)).sum(), 8.914, 6e-4)
check("隱含波動率", brentq(lambda s: call(100, 100, 0.02, s, 1) - 10, 0.01, 2), 0.228, 6e-4)
check("每日標準差（%）、跌 20% 是幾個標準差", [20 / sqrt(252), 0.2 / (0.2 / sqrt(252))], [1.26, 16], 0.2)

# 把公式代回 Black–Scholes 方程與熱方程
X, T0, Y, W = sp.symbols("X T Y W", positive=True)
K0, R0, V0 = 100, sp.Rational(1, 50), sp.Rational(1, 5)
Phi = lambda v: (1 + sp.erf(v / sp.sqrt(2))) / 2


def price(S, tau):
    d1 = (sp.log(S / K0) + (R0 + V0**2 / 2) * tau) / (V0 * sp.sqrt(tau))
    return S * Phi(d1) - K0 * sp.exp(-R0 * tau) * Phi(d1 - V0 * sp.sqrt(tau))


V = price(X, 1 - T0)
bs = sp.diff(V, T0) + V0**2 * X**2 / 2 * sp.diff(V, X, 2) + R0 * X * sp.diff(V, X) - R0 * V
U = sp.exp(R0 * W) * price(sp.exp(Y - (R0 - V0**2 / 2) * W), W)
heat = sp.diff(U, W) - V0**2 / 2 * sp.diff(U, Y, 2)
bad = [abs(bs.subs({X: a, T0: sp.Rational(3, 10)}).evalf(20)) for a in (70, 100, 140)]
bad += [abs(heat.subs({Y: sp.Rational(a, 10), W: sp.Rational(7, 10)}).evalf(20)) for a in (42, 46, 50)]
check("代回兩個方程的殘差小於 1e-14", int(float(max(bad)) < 1e-14), 1, 0)


def hedge(n, mu, vol=0.2, M=40000):
    g = np.random.default_rng(1)
    dt, s = 1 / n, 0.2
    X = np.full(M, 100.0)
    h = np.full(M, norm.cdf((0.02 + s * s / 2) / s))
    cash = c - h * X
    for i in range(1, n + 1):
        X = X * np.exp((mu - vol**2 / 2) * dt + vol * sqrt(dt) * g.normal(size=M))
        cash *= exp(0.02 * dt)
        if i < n:
            left = 1 - i * dt
            new = norm.cdf((np.log(X / 100) + (0.02 + s * s / 2) * left) / (s * sqrt(left)))
            cash -= (new - h) * X
            h = new
    e = h * X + cash - np.maximum(X - 100, 0)
    return e.mean(), e.std()


check("對沖損益的標準差", [hedge(n, m)[1] for n in (4, 64, 256) for m in (0.1, -0.1)], [3.31, 3.19, 0.85, 0.82, 0.43, 0.42], 6e-3)
check("實際波動率 0.3：平均虧損、價差", [-hedge(256, 0.1, 0.3)[0], call(100, 100, 0.02, 0.3, 1) - c], [3.97, 3.91], 6e-3)

# §9 Feynman–Kac
a, t = sp.symbols("a t", positive=True)
u = sp.exp(-a**2 * sp.tanh(t) / 2) / sp.sqrt(sp.cosh(t))
rest = sp.diff(u, t) - sp.diff(u, a, 2) / 2 + a**2 / 2 * u
check("諧振子的公式代回方程", int(sp.simplify(rest.rewrite(sp.exp)) == 0), 1, 0)
g = np.random.default_rng(0)


def weigh(T, n, M, V, d=1):
    dt = T / n
    b = np.zeros((M, d))
    total = V(b).sum(1) / 2
    for i in range(n):
        b += g.normal(size=b.shape) * sqrt(dt)
        total += V(b).sum(1) * (1 if i < n - 1 else 0.5)
    w = np.exp(-total * dt)
    return w.mean(), w.std() / sqrt(M), w.sum()**2 / (w * w).sum() / M


harm = lambda b: b * b / 2
true = lambda T, d=1: cosh(T)**(-d / 2)
check("精確值：時間 1、2", [true(1), true(2)], [0.8050, 0.5156], 6e-5)
m1, m2 = weigh(1, 200, 200000, harm), weigh(2, 200, 200000, harm)
check("20 萬條路徑（筆記 0.8050、0.5149）", [m1[0], m2[0]], [true(1), true(2)], 0.0026)
check("時間 2 的標準誤", m2[1], 0.0006, 5e-5)
box = lambda b: (abs(b) < 1) * 1.0
keep = weigh(1, 400, 200000, box)[0]
b, alive = np.zeros(200000), np.ones(200000, bool)
for _ in range(400):
    alive &= g.uniform(size=200000) > box(b) / 400
    b += g.normal(size=200000) / 20
check("危險區：乘權重、真的移除（筆記 0.4381、0.4378）", [keep, alive.mean()], [0.4381, 0.4378], 0.005)
grid = np.linspace(-8, 8, 801)
h = grid[1] - grid[0]
for name, pot, want in (("諧振子", grid**2 / 2, [0.5000, 0.5000]), ("雙井", (grid**2 - 4)**2 / 16, [0.5719, 0.5724])):
    E, Q = eigh_tridiagonal(1 / h**2 + pot, np.full(800, -0.5 / h**2))
    coef = Q[400] * Q.sum(0)
    at = lambda T: (np.exp(-E * T) * coef).sum()
    check(f"{name}：時間 5 到 6 的衰減、特徵值", [log(at(5) / at(6)), E[0]], want, 6e-5)
got = [weigh(1, 100, 20000, harm, d) for d in (1, 10, 50)]
check("1、10、50 維的精確值", [true(1), true(1, 10), true(1, 50) * 1e5], [0.8050, 0.1143, 1.95], 6e-3)
check("路徑結果與精確值的比", [v[0] / true(1, d) for v, d in zip(got, (1, 10, 50))], [1] * 3, 0.08)
check("有效路徑比例", [v[2] for v in got], [0.96, 0.64, 0.12], 0.05)
print("不符", BAD) if BAD else print("全部相符")
sys.exit(bool(BAD))
