"""重算 docs/Hilbert-Space.md 的數字（需要 numpy，約 3 秒）。

用法：python3 tools/basics/hilbert.py
數字不符時以非 0 結束。無窮維的部分只能用有限次數與有限點數近似，不是證明。
"""
import math
import sys

import numpy as np

BAD = 0


def check(name, got, want, tol=5e-4):
    global BAD
    g, w = (list(v) if isinstance(v, (list, tuple)) else [v] for v in (got, want))
    ok = len(g) == len(w) and all(abs(float(a) - float(b)) <= tol for a, b in zip(g, w))
    BAD += not ok
    print("相符" if ok else "不符", name, [float(f"{float(v):.6g}") for v in g], "" if ok else f"筆記寫 {want}")


def small(name, got, bound):
    """誤差類的數字會隨電腦略有不同，只檢查夠不夠小。"""
    check(f"{name}：{got:.1e}，小於 {bound:g}", int(got < bound), 1, 0)


# §1 C^5 隨機 20000 組
rng = np.random.default_rng(1)
Z = rng.normal(size=(20000, 4, 5))
X, Y = Z[:, 0] + 1j * Z[:, 1], Z[:, 2] + 1j * Z[:, 3]
ip = (X.conj() * Y).sum(1)
nx, ny = np.linalg.norm(X, axis=1), np.linalg.norm(Y, axis=1)
check("Cauchy–Schwarz、三角不等式的最小餘裕",
      [(nx * ny - abs(ip)).min(), (nx + ny - np.linalg.norm(X + Y, axis=1)).min()], [0.267, 0.162])

# §3 投影：平面的例子、C^6 的 3 維子空間
v, u = np.array([4.0, 3.0]), np.array([1.0, 0.4]) / math.hypot(1, 0.4)
P = (u @ v) * u
check("平面投影 u、Px、殘差", [*u, *P, *(v - P)], [0.928, 0.371, 4.483, 1.793, -0.483, 1.207])
rng = np.random.default_rng(5)
orth = pyth = idem = 0.0
gap = 9.0
for _ in range(2000):
    Q = np.linalg.qr(rng.normal(size=(6, 3)) + 1j * rng.normal(size=(6, 3)))[0]
    w = rng.normal(size=6) + 1j * rng.normal(size=6)
    pw = Q @ (Q.conj().T @ w)
    res = w - pw
    orth = max(orth, abs(Q.conj().T @ res).max())
    pyth = max(pyth, abs(np.vdot(w, w) - np.vdot(pw, pw) - np.vdot(res, res)))
    other = rng.normal(size=(50, 3)) + 1j * rng.normal(size=(50, 3))
    gap = min(gap, (np.linalg.norm(w - other @ Q.T, axis=1) - np.linalg.norm(res)).min())
    M3 = Q @ Q.conj().T
    idem = max(idem, abs(M3 @ M3 - M3).max())
for name, e in (("殘差與子空間正交", orth), ("畢氏等式", pyth), ("P²=P", idem)):
    small(name, float(e), 1e-12)
check("沒有別的點更近", int(gap > 0), 1, 0)

# §4 f(x)=x 的部分和能量
M = 400000
x = (np.arange(M) + 0.5) * 2 * math.pi / M - math.pi
dx = 2 * math.pi / M
inner = lambda f, g: float((f * g).sum() * dx)
norm2 = inner(x, x)
check("‖x‖²", [norm2, 2 * math.pi**3 / 3], [20.6709] * 2, 1e-4)
# x 是奇函數，±k 兩項的能量相同，合起來等於 sin 係數的平方
sine = [inner(x, np.sin(k * x)) / math.sqrt(math.pi) for k in range(1, 201)]
energy = np.cumsum(np.square(sine))
check("部分和能量", [energy[N - 1] for N in (1, 2, 5, 10, 20, 50, 100, 200)],
      [12.566, 15.708, 18.392, 19.475, 20.058, 20.422, 20.546, 20.608], 6e-4)
check("N=200 的缺口與 4π/(N+0.5)", [norm2 - energy[199], 4 * math.pi / 200.5], [0.0627] * 2, 1e-4)
check("能量不超過 ‖x‖²（Bessel）", int(energy.max() <= norm2), 1, 0)
wave = [np.exp(1j * k * x) / math.sqrt(2 * math.pi) for k in range(-2, 3)]
G = np.array([[(p * q.conj()).sum() * dx for q in wave] for p in wave])
small("Gram 矩陣（複數基）", float(abs(G - np.eye(5)).max()), 1e-12)


# §4.1 實數三角基、方波、Gibbs、係數衰減
def basis(N):
    out = [np.full(M, 1 / math.sqrt(2 * math.pi))]
    for k in range(1, N + 1):
        out += [np.cos(k * x) / math.sqrt(math.pi), np.sin(k * x) / math.sqrt(math.pi)]
    return np.array(out)


B5 = basis(5)
small("Gram 矩陣（實數基）", float(abs(B5 @ B5.T * dx - np.eye(11)).max()), 1e-12)
square = np.sign(x)
B7 = basis(7)
rng = np.random.default_rng(1)
dist, away = [], []
for f in (x, square):
    c = B7 @ f * dx
    res = f - c @ B7
    small("殘差與 15 個基底正交", float(abs(B7 @ res * dx).max()), 1e-12)
    small("畢氏等式", abs(inner(f, f) - float(c @ c) - inner(res, res)), 1e-9)
    dist.append(math.sqrt(inner(res, res)))
    # 殘差與基底正交，所以改動係數 e 之後，距離平方剛好多出 |e|²
    e = rng.normal(size=(300, 15)) * 0.05
    away.append(np.sqrt(dist[-1]**2 + (e**2).sum(1)).min() - dist[-1])
check("到 7 階的距離：x、方波", dist, [1.2935, 0.5627], 6e-5)
check("擾動 300 次的最小差：x、方波", away, [0.0037, 0.0056], 6e-5)
c10 = rng.normal(size=21)
F10 = c10 @ basis(10)
small("函數長度與係數長度的差", abs(math.sqrt(inner(F10, F10)) - float(np.linalg.norm(c10))), 1e-9)
S, err, peak = np.zeros(M), {}, {}
en = 0.0
for k in range(1, 201):
    if k % 2:
        S += 4 / math.pi * np.sin(k * x) / k
    if k == 199:
        en = inner(S, S)
    if k in (5, 10, 20, 50, 100, 200):
        err[k], peak[k] = math.sqrt(inner(square - S, square - S)), S.max()
check("方波的 L2 誤差", list(err.values()), [0.649, 0.504, 0.357, 0.226, 0.160, 0.113], 6e-4)
check("部分和最大值", list(peak.values()), [1.188, 1.182, 1.180, 1.179, 1.179, 1.179], 6e-4)
check("√(8/(πN))，N=200", math.sqrt(8 / (200 * math.pi)), err[200], 1e-3)
check("方波能量到 k=199、2π", [en, 2 * math.pi], [6.2705, 6.2832], 1e-4)
decay = lambda f: [math.hypot(inner(f, np.cos(k * x)), inner(f, np.sin(k * x))) / math.sqrt(math.pi) for k in (5, 10, 20, 40)]
check("x 的係數", decay(x), [0.709, 0.354, 0.177, 0.089], 6e-4)
check("x² 的係數", decay(x**2), [0.284, 0.0709, 0.0177, 0.00443], 6e-4)
h = np.cumsum(1 / np.arange(1, 10**6 + 1))
check("Σ1/k、Σ1/k²", [h[99], h[9999], h[-1], (1 / np.arange(1.0, 10**6 + 1)**2).sum()], [5.19, 9.79, 14.39, 1.645], 6e-3)

# §5 多項式空間有洞：e^x 的泰勒部分和
s = np.linspace(0, 1, 200001)
taylor = lambda m: sum(s**k / math.factorial(k) for k in range(m + 1))
gap01 = lambda p, q: math.sqrt(np.trapezoid((p - q)**2, s))
got = [gap01(taylor(a), taylor(b)) for a, b in ((3, 6), (5, 10), (8, 16), (12, 24))]
check("柯西序列（除以筆記的數字）", np.divide(got, [1.7e-2, 4.4e-4, 7.0e-7, 3.3e-11]).tolist(), [1] * 4, 0.04)
best = []
for deg in (2, 4, 6, 8):
    V = np.polynomial.legendre.legvander(2 * s - 1, deg)
    best.append(gap01(V @ np.linalg.lstsq(V, np.exp(s), rcond=None)[0], np.exp(s)))
check("最佳多項式的距離（除以筆記的數字）", np.divide(best, [5.3e-3, 1.7e-5, 2.5e-8, 2.2e-11]).tolist(), [1] * 4, 0.04)

# §6 ℓ² 的基底向量兩兩相距 √2
I10 = np.eye(10)
D = [np.linalg.norm(I10[i] - I10[j]) for i in range(10) for j in range(i)]
check("兩兩距離的最小與最大", [min(D), max(D)], [math.sqrt(2)] * 2, 1e-12)

# §7 DFT 是酉矩陣
k64 = np.arange(64)
W = np.exp(-2j * math.pi * np.outer(k64, k64) / 64) / 8
a, b = (rng.normal(size=(2, 64)) + 1j * rng.normal(size=(2, 64)))
small("F†F-I", float(abs(W.conj().T @ W - np.eye(64)).max()), 1e-12)
small("內積不變", float(abs(np.vdot(W @ a, W @ b) - np.vdot(a, b))), 1e-11)

# §7.1 傅立葉變換：視窗 [-60,60]、2^16 點
N, L = 2**16, 60
dt = 2 * L / N
t = (np.arange(N) - N // 2) * dt
w = np.fft.fftshift(np.fft.fftfreq(N, dt)) * 2 * math.pi
dw = w[1] - w[0]
FT = lambda f: np.fft.fftshift(np.fft.fft(np.fft.ifftshift(f))) * dt / math.sqrt(2 * math.pi)
E = lambda f, step: float((abs(f)**2).sum() * step)
f = np.exp(-abs(t))
check("e^{-|t|}：兩邊能量、頻譜在 0 的值", [E(f, dt), E(FT(f), dw), FT(f)[N // 2].real], [1.0000011, 1.0000011, 0.797885], 1e-6)
worst = 0.0
for _ in range(5):
    p, q, r, o = rng.normal(size=4)
    f1, f2 = np.exp(-(t - p)**2 / 2 + 1j * q * t), np.exp(-(t - r)**2 + 1j * o * t)
    worst = max(worst, abs(np.vdot(FT(f1), FT(f2)) * dw - np.vdot(f1, f2) * dt))
small("五組複值高斯的內積不變", worst, 1e-9)
f = np.sinc(t / math.pi)
check("sin t/t：|f| 的積分", [abs(f[abs(t) <= T]).sum() * dt for T in (10, 20, 40, 60)], [5.12, 6.03, 6.93, 7.43], 6e-3)
check("sin t/t：能量", [E(f[abs(t) <= T], dt) for T in (10, 20, 40, 60)] + [E(FT(f), dw)], [3.0373, 3.0906, 3.1169, 3.1248, 3.1248], 1e-4)
H = []
for m in range(8):
    H.append(np.polynomial.hermite.hermval(t, [0] * m + [1]) * np.exp(-t**2 / 2) / math.sqrt(2.0**m * math.factorial(m) * math.sqrt(math.pi)))
small("Hermite 的 Gram 矩陣", float(abs(np.array(H) @ np.array(H).T * dt - np.eye(8)).max()), 1e-12)
grid = lambda f: np.interp(t, w, FT(f).real) + 1j * np.interp(t, w, FT(f).imag)
lam = [np.vdot(q, grid(q)) * dt for q in H]
small("特徵值與 (-i)^n 的差", float(max(abs(z - (-1j)**m) for m, z in enumerate(lam))), 3e-3)
f = np.exp(-(t - 1.3)**2 / 2) * (1 + 0.5 * t)
two = grid(grid(f))
mid = abs(t) < 12
check("𝓕² 與反射、𝓕⁴ 與恆等的誤差", [abs(two - np.interp(-t, t, f))[mid].max(), abs(grid(grid(two)) - f)[mid].max()], [1.9e-3, 3.6e-3], 1e-4)


def spread(f):
    g = abs(FT(f))**2
    return math.sqrt((t**2 * abs(f)**2).sum() / (abs(f)**2).sum() * (w**2 * g).sum() / g.sum())


check("高斯的寬度乘積", [spread(np.exp(-t**2 / (2 * q * q))) for q in (0.5, 1, 2)], [0.5] * 3, 1e-4)
check("e^{-|t|} 的寬度乘積", spread(np.exp(-abs(t))), 0.707, 2e-3)

print("不符", BAD) if BAD else print("全部相符")
sys.exit(bool(BAD))
