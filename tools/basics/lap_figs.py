"""重算 docs/Laplace-Transform.md 新增圖表中的數字（需要 numpy，約 2 秒）。

用法：python3 tools/basics/lap_figs.py
數字不符時以非 0 結束。都是小例子，數值相符不等於證明。
"""
import sys

import numpy as np

BAD = 0


def check(name, got, want, tol=6e-4):
    global BAD
    g, w = np.ravel(np.asarray(got, float)), np.ravel(np.asarray(want, float))
    ok = g.shape == w.shape and bool(np.all(np.abs(g - w) <= tol))
    BAD += not ok
    print("相符" if ok else "不符", name, [float(f"{v:.4g}") for v in g], "" if ok else f"筆記寫 {want}")


def integral(y, x):
    return np.sum((y[1:] + y[:-1]) / 2 * np.diff(x))


# §1 e^t 乘上衰減因子 e^(−σt)：σ = 0.5、1、2
t = np.linspace(0, 60, 600001)
damped = lambda s, T: integral(np.exp((1 - s) * t[t <= T]), t[t <= T])
check("積到 T=5、10、20：σ=0.5", [damped(0.5, T) for T in (5, 10, 20)], [22.4, 294.8, 44050.9], 0.1)
check("σ=1（剛好打平）", [damped(1, T) for T in (5, 10, 20)], [5, 10, 20], 1e-6)
check("σ=2", [damped(2, T) for T in (5, 10, 20)], [0.993, 1, 1])

# §3 f = e^(−0.5t) cos 2t：|F| 在 σ = 1、0.3、0 三條直線上
F2 = lambda s: (s + 0.5) / ((s + 0.5) ** 2 + 4)
W = np.linspace(-6, 6, 1201)
CUT = {s: np.abs(F2(s + 1j * W)) for s in (1, 0.3, 0)}
f2 = np.exp(-0.5 * t) * np.cos(2 * t)
direct = lambda s, w: abs(integral(f2 * np.exp(-(s + 1j * w) * t), t))
check("三條線在 ω=2 的高度", [CUT[s][800] for s in (1, 0.3, 0)], [0.390, 0.660, 1.023])
check("同上，直接積分", [direct(s, 2) for s in (1, 0.3, 0)], [0.390, 0.660, 1.023])
check("虛軸上最高點的 ω", [abs(W[CUT[0].argmax()])], [2.0], 0.05)

# §4 y'' + 2ζy' + y = 0，y(0)=1，y'(0)=0：阻尼 ζ = 0.2、1、3
ZE = (0.2, 1, 3)
TT = np.linspace(0, 40, 40001)


def spring(z):
    p, q = np.roots([1, 2 * z, 1]).astype(complex)
    if abs(p - q) < 1e-6:
        return (1 + TT) * np.exp(-TT)
    return ((p * np.exp(q * TT) - q * np.exp(p * TT)) / (p - q)).real


Y = {z: spring(z) for z in ZE}
rts = {z: np.sort_complex(np.roots([1, 2 * z, 1]).astype(complex)) for z in ZE}
check("極點 ζ=0.2（實部、虛部）", [rts[0.2][1].real, rts[0.2][1].imag], [-0.2, 0.98])
check("極點 ζ=1、ζ=3", [*rts[1].real, *rts[3].real], [-1, -1, -5.828, -0.172])
SETTLE = {z: TT[np.nonzero(np.abs(Y[z]) > 0.05)[0][-1]] for z in ZE}
check("最後一次超過 5% 的時間", [SETTLE[z] for z in ZE], [13.7, 4.7, 17.6], 0.05)

scan = [(TT[np.nonzero(np.abs(spring(z)) > 0.05)[0][-1]], z) for z in np.arange(0.5, 1.01, 0.01)]
check("以 5% 為準，最快的 ζ 與時間", min(scan)[::-1], [0.70, 2.90], 5e-3)


def rk4(z, T=10, n=10000):
    g = lambda v: np.array([v[1], -2 * z * v[1] - v[0]])
    v, h = np.array([1.0, 0]), T / n
    for _ in range(n):
        a = g(v); b = g(v + h / 2 * a); c = g(v + h / 2 * b); d = g(v + h * c)
        v = v + h / 6 * (a + 2 * b + 2 * c + d)
    return v[0]


check("t=10 的位置，和數值積分比", [Y[z][10000] for z in ZE], [rk4(z) for z in ZE], 1e-9)

# §5 y'' + 3y' + 2y = 0，y(0)=1，y'(0)=0
s0 = 3.0
sol = 2 * np.exp(-t) - np.exp(-2 * t)
check("Y(3)：公式 (s+3)/((s+1)(s+2))、部分分式、直接積分", [6 / 20, 2 / 4 - 1 / 5, integral(sol * np.exp(-s0 * t), t)], [0.3] * 3, 1e-8)

# §6 卷積：現在（t=2）的值，是過去每一刻的輸入各自衰減後相加
tau = np.linspace(0, 2, 20001)
g_, f_ = np.exp(-2 * tau), np.exp(-(2 - tau))
check("t=2：疊加、公式 e^−2 − e^−4", [integral(f_ * g_, tau), np.exp(-2) - np.exp(-4)], [0.117, 0.117], 1e-4)

# §7 Bromwich：F = 1/(s+1)，沿 Re s = 0.5 截到 ±Wm
TB = np.linspace(-1, 4, 501)


def back(Wm, ts, c0=0.5):
    w = np.linspace(-Wm, Wm, int(400 * Wm) + 1)
    c = c0 + 1j * w
    return np.array([integral(np.exp(c * x) / (c + 1), w).real / (2 * np.pi) for x in ts])


REB = {w: back(w, TB) for w in (5, 40)}
check("t=1：W=5、W=40、精確值", [REB[5][200], REB[40][200], np.exp(-1)], [0.329, 0.377, 0.368], 5e-3)
check("t=0：W=40（跳躍的中點附近）", [REB[40][100]], [0.5], 0.02)
check("t=−0.5：W=5、W=40（應為 0）", [REB[5][50], REB[40][50]], [0, 0], 0.1)

check("積分線放在 Re s = −0.5、0.5、1.5，t=1 的結果（W=1000）", [back(1000, [1], c0)[0] for c0 in (-0.5, 0.5, 1.5)], [np.exp(-1)] * 3, 2e-3)

if __name__ == "__main__":
    print("全部相符" if not BAD else f"{BAD} 項不符")
    sys.exit(bool(BAD))
