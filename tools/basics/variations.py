"""重算 docs/Calculus-of-Variations.md 的數字（只需要 numpy，約 1 秒）。

用法：python3 tools/basics/variations.py
"""
import numpy as np

GOT = {}
pi = np.pi


def show(name, *v):
    GOT[name] = [float(x) for a in v for x in np.ravel(a)]
    print(name, *(f"{x:.5g}" for x in GOT[name]))


trap = lambda y, x: float(((y[1:] + y[:-1]) / 2 * np.diff(x)).sum())

# §1 直線與擾動：長度
def length(e, x=np.linspace(0, 1, 20001)):
    return trap(np.sqrt(1 + (1 + e * pi * np.cos(pi * x))**2), x)


show("(0,0) 到 (1,1)：擾動 0、0.1、0.2、−0.2 的長度", [length(e) for e in (0, 0.1, 0.2, -0.2)])


# §3 最速降線：由 (0,0) 滑到 (π,2)，y 向下，g=1
def descent(X, Y):
    """折線的精確時間：每一段是等加速度，時間＝長度／平均速度。"""
    v = np.sqrt(2 * Y)
    return float((np.hypot(np.diff(X), np.diff(Y)) / ((v[1:] + v[:-1]) / 2)).sum())


th = np.linspace(0, pi, 20001)
cyc = lambda r, t: (r * (t - np.sin(t)), 2 * r * np.sin(t / 2)**2)  # 1 - cos t，避免相消誤差
s = np.linspace(0, 1, 20001)**3
R = (pi**2 + 4) / 4  # 過兩點、起點切線垂直的圓：圓心 (c,0)
c = (pi**2 + 4) / (2 * pi)
a = np.linspace(0, np.arctan2(2, c - pi), 20001)
CURVES = {"直線": (pi * s, 2 * s), "圓弧": (c - c * np.cos(a), c * np.sin(a)), "先垂直再水平": (np.r_[0 * s, pi * s[1:]], np.r_[2 * s, 2 + 0 * s[1:]]), "擺線": cyc(1, th)}
show("滑行時間：直線、圓弧、先垂直再水平、擺線", [descent(*C) for C in CURVES.values()])
show("路徑長：直線、擺線", np.hypot(pi, 2), np.hypot(*map(np.diff, CURVES["擺線"])).sum())
same = []
for t0 in (0, pi / 3, 2 * pi / 3):
    X, Y = cyc(1, t0 + (pi - t0) * np.linspace(0, 1, 20001)**2)
    same.append(descent(X, Y - Y[0]))
show("由擺線的三個高度出發，滑到底的時間", same)

# §4 簡諧振子：作用量的第二變分，最低的模態
second = lambda T, n=1: (n * pi / T)**2 - 1
show("時間 2、4 的最低模態係數", second(2), second(4))


def action(T, amp, n=4001):
    t = np.linspace(0, T, n)
    q = np.sin(t) + amp * np.sin(pi * t / T)
    d = np.cos(t) + amp * pi / T * np.cos(pi * t / T)
    return trap((d**2 - q**2) / 2, t)


for T in (2, 4):
    show(f"時間 {T}：擾動 0.5 後作用量多多少", action(T, 0.5) - action(T, 0))

# §5 圍最大面積：周長 1
show("周長 1 的面積：正三角形、正方形、圓", np.sqrt(3) / 36, 1 / 16, 1 / (4 * pi))
# 變異數 1 的熵
show("變異數 1 的熵：均勻、Laplace、高斯", np.log(np.sqrt(12)), 1 + np.log(np.sqrt(2)), 0.5 * np.log(2 * pi * np.e))

# §6 肥皂膜：兩個半徑 1 的圓環，距離 d
u = np.linspace(0.01, 5, 500000)  # u = d/(2a)，需要 a cosh(u) = 1
dist = 2 * u / np.cosh(u)
i = dist.argmax()
aa = 1 / np.cosh(u)
area = pi * aa**2 * (2 * u + np.sinh(2 * u))
j = np.argmax(area[:i] > 2 * pi)
show("肥皂膜：最遠距離、面積等於兩片圓盤的距離、距離 1 時的面積、兩片圓盤", dist[i], dist[j], np.interp(1, dist[:i], area[:i]), 2 * pi)

# §7 沒有最小值
x = np.linspace(-1, 1, 2000001)
bad = []
for e in (0.1, 0.01, 0.001):
    d = e / (e * e + x * x) / np.arctan(1 / e)
    bad.append(trap(x**2 * d**2, x))
show("Weierstrass 例子：ε=0.1、0.01、0.001", bad)

# §8 去雜訊
rng = np.random.default_rng(1)
N = 120
clean = np.where(np.arange(N) < 40, 0.0, np.where(np.arange(N) < 80, 1.0, 0.4))
noisy = clean + 0.15 * rng.normal(size=N)
D = np.diff(np.eye(N), axis=0)


def smooth(lam):
    return np.linalg.solve(np.eye(N) + lam * D.T @ D, noisy)


def tv(lam, rho=1.0):
    f, z, w = noisy.copy(), np.zeros(N - 1), np.zeros(N - 1)
    M = np.linalg.inv(np.eye(N) + rho * D.T @ D)
    for _ in range(3000):
        f = M @ (noisy + rho * D.T @ (z - w))
        v = D @ f + w
        z = np.sign(v) * np.maximum(abs(v) - lam / rho, 0)
        w = v - z
    return f


rms = lambda f: float(np.sqrt(np.mean((f - clean)**2)))
SM, TV = min((smooth(l) for l in (0.5, 1, 2, 4, 8, 16)), key=rms), min((tv(l) for l in (0.1, 0.2, 0.4, 0.8)), key=rms)
show("去雜訊的誤差：原始、平方懲罰、絕對值懲罰", rms(noisy), rms(SM), rms(TV))

# 熱方程讓能量下降
f = noisy.copy()
E = []
for k in range(201):
    if k in (0, 10, 200):
        E.append(((D @ f)**2).sum() / 2)
    f = f - 0.2 * D.T @ D @ f
show("沿熱方程走 0、10、200 步的能量", E)

# §9 控制：x'=u，代價 ∫(x²+u²)，T=1
t = np.linspace(0, 1, 20001)
cost = lambda x_, u_: trap(x_**2 + u_**2, t)
show("控制的代價：最佳、不動、固定力道歸零、tanh 1", cost(np.cosh(1 - t) / np.cosh(1), -np.sinh(1 - t) / np.cosh(1)), cost(1 + 0 * t, 0 * t), cost(1 - t, -1 + 0 * t), np.tanh(1))

# §10 Ritz：-u''=1，u(0)=u(1)=0；用 1、2、3 個正弦
mid = [sum(4 / (k * pi)**3 * np.sin(k * pi / 2) for k in range(1, 2 * m, 2)) for m in (1, 2, 3)]
en = [-sum(4 / (k * pi)**4 for k in range(1, 2 * m, 2)) for m in (1, 2, 3)]
show("Ritz：中點 1、2、3 項、正確", mid, 1 / 8)
show("Ritz：能量 1、2、3 項、正確", en, -1 / 24)
# 分數匹配：資料是 N(0, 2²)，模型 s(x) = -k x
z = 2 * rng.normal(size=400000)
ks = np.linspace(0, 1, 101)
J = np.array([0.5 * k * k * (z**2).mean() - k for k in ks])
show("分數匹配：最佳的 k、應該是", ks[J.argmin()], 1 / 4)

WANT = {
    "(0,0) 到 (1,1)：擾動 0、0.1、0.2、−0.2 的長度": [1.4142, 1.4231, 1.4509, 1.4509],
    "滑行時間：直線、圓弧、先垂直再水平、擺線": [3.72, 3.22, 3.57, 3.14],
    "路徑長：直線、擺線": [3.72, 4],
    "由擺線的三個高度出發，滑到底的時間": [3.1416] * 3,
    "時間 2、4 的最低模態係數": [1.467, -0.383],
    "時間 2：擾動 0.5 後作用量多多少": [0.183],
    "時間 4：擾動 0.5 後作用量多多少": [-0.096],
    "周長 1 的面積：正三角形、正方形、圓": [0.048, 0.0625, 0.0796],
    "變異數 1 的熵：均勻、Laplace、高斯": [1.24, 1.35, 1.42],
    "肥皂膜：最遠距離、面積等於兩片圓盤的距離、距離 1 時的面積、兩片圓盤": [1.3255, 1.0554, 5.99, 6.28],
    "Weierstrass 例子：ε=0.1、0.01、0.001": [0.063, 0.0064, 0.00064],
    "去雜訊的誤差：原始、平方懲罰、絕對值懲罰": [0.127, 0.0771, 0.0344],
    "沿熱方程走 0、10、200 步的能量": [2.40, 0.104, 0.021],
    "控制的代價：最佳、不動、固定力道歸零、tanh 1": [0.762, 1, 1.333, 0.762],
    "Ritz：中點 1、2、3 項、正確": [0.1290, 0.1242, 0.1253, 0.125],
    "Ritz：能量 1、2、3 項、正確": [-0.04106, -0.04157, -0.04164, -0.04167],
    "分數匹配：最佳的 k、應該是": [0.25, 0.25],
}
if __name__ == "__main__":
    bad = [k for k, w in WANT.items() if any(not abs(a - b) <= 0.007 * abs(b) for a, b in zip(GOT[k], w))]
    print(f"與筆記的數字比對 {len(WANT)} 項：", "全部相符" if not bad else f"不符 {bad}")
    raise SystemExit(bool(bad))
