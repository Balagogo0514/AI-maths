"""重算 docs/Moment-Generating-Function.md 的數字（只需要 numpy，約 1 秒）。

用法：python3 tools/basics/mgf.py
"""
from math import comb, erfc, exp, factorial, log, pi, sqrt

import numpy as np

GOT = {}


def show(name, *v):
    GOT[name] = [float(x) for a in v for x in np.ravel(a)]
    print(name, *(f"{x:.5g}" for x in GOT[name]))


rng = np.random.default_rng(0)

# §1 骰子
D = np.arange(1, 7)
M = lambda t: np.exp(np.multiply.outer(t, D)).mean(-1)
h = 1e-3
show("骰子：M(0)、一階、二階導數、變異數", M(0), (M(h) - M(-h)) / (2 * h), (M(h) - 2 * M(0) + M(-h)) / h**2, (M(h) - 2 * M(0) + M(-h)) / h**2 - 3.5**2)

# §3 相加變相乘：兩顆骰子的分布
p = np.ones(6) / 6
two = np.convolve(p, p)
t = 0.3
show("兩顆骰子：直接算 M(0.3)、單顆的平方", (np.exp(t * np.arange(2, 13)) * two).sum(), M(t)**2)

# §4 累積量：指數分布 n 個平均標準化後的偏度、超額峰度
for n in (1, 10, 100):
    x = (rng.gamma(n, size=2_000_000) - n) / sqrt(n)
    show(f"n={n}：模擬的偏度、超額峰度、公式 2/√n、6/n", (x**3).mean(), (x**4).mean() - 3, 2 / sqrt(n), 6 / n)

# §5 中央極限定理：標準化和的 log M(1) 趨近 1/2
K = lambda n, t=1: n * log((M(t / sqrt(35 / 12) / sqrt(n)) * exp(-3.5 * t / sqrt(35 / 12) / sqrt(n))))
show("骰子標準化和的 K(1)：n=1、10、100、極限", K(1), K(10), K(100), 0.5)

# §6 尾端：丟 100 次公平硬幣，至少 a 次正面
KL = lambda a, q: (a * log(a / q) if a else 0) + ((1 - a) * log((1 - a) / (1 - q)) if a < 1 else 0)


def tail(n, k, q=0.5):
    return sum(comb(n, i) * q**i * (1 - q)**(n - i) for i in range(k, n + 1))


for k in (60, 70, 80):
    a = k / 100
    show(f"100 次至少 {k} 次：精確、馬可夫、柴比雪夫、Hoeffding、Chernoff", tail(100, k), 0.5 / a, 25 / (k - 50)**2, exp(-200 * (a - .5)**2), exp(-100 * KL(a, .5)))
show("至少 70 次的最佳 t：公式、掃描", log(.7 / .3), min((100 * log((1 + exp(s)) / 2) - 70 * s, s) for s in np.linspace(0, 2, 20001))[1])

# 稀有事件：q=0.01，n=1000，至少 30 次
show("錯誤率 1%、1000 次至少 30 次：精確、Hoeffding、Chernoff", tail(1000, 30, .01), exp(-2000 * .02**2), exp(-1000 * KL(.03, .01)))

# §7 大偏差：-1/n log P(平均≥0.7) 趨近 KL
show("平均至少 0.7 的指數：n=10、100、1000、極限", [-log(tail(n, 7 * n // 10)) / n for n in (10, 100)], -(max(l := [log(comb(1000, i)) - 1000 * log(2) for i in range(700, 1001)]) + log(sum(exp(v - max(l)) for v in l))) / 1000, KL(.7, .5))

# §8 傾斜抽樣：P(100 次至少 80 次)
N = 100_000
plain = (rng.binomial(100, .5, N) >= 80).mean()
x = rng.binomial(100, .8, N)
w = (x >= 80) * np.exp(x * log(.5 / .8) + (100 - x) * log(.5 / .2))
show("至少 80 次，各抽 10 萬次：直接抽、傾斜抽、相對標準誤、精確", plain, w.mean(), w.std() / sqrt(N) / w.mean(), tail(100, 80))

# §9 最大值：m 個標準常態
for m in (10, 1000):
    z = np.concatenate([rng.normal(size=(200, m)).max(1) for _ in range(50)])
    show(f"{m} 個標準常態的最大值平均、界 √(2 ln m)", z.mean(), sqrt(2 * log(m)))

# §10 不存在的情形：對數常態與它的雙胞胎，前三階矩
zz = np.linspace(-14, 22, 720001)
g = np.exp(-zz**2 / 2) / sqrt(2 * pi)
dz = zz[1] - zz[0]
mom = lambda f, k: (f * np.exp(k * zz)).sum() * dz
twin = g * (1 + np.sin(2 * pi * zz))
show("對數常態：0 到 3 階矩", [mom(g, k) for k in range(4)])
show("雙胞胎：0 到 3 階矩", [mom(twin, k) for k in range(4)])
i = zz <= 0
show("小於 1 的機率：對數常態、雙胞胎", (g * i).sum() * dz, (twin * i).sum() * dz)

# §11 softmax：log-sum-exp 的導數
s = np.array([2., 1., 0.])
lse = lambda s: log(np.exp(s).sum())
P = np.exp(s - lse(s))
G = [(lse(s + 1e-5 * e) - lse(s - 1e-5 * e)) / 2e-5 for e in np.eye(3)]
show("分數 2、1、0：softmax、log-sum-exp 的導數", P, G)
# 風險：同樣平均，不同起伏；(1/θ) log E e^{θX}
R = lambda x, q, th: log((np.exp(th * np.array(x)) * q).sum()) / th
for th in (-1, 1):
    show(f"θ={th}：穩拿 1、一半 0 一半 2 的等值", R([1.], [1.], th), R([0., 2.], [.5, .5], th))

# §12 差分隱私：高斯機制 σ=4 重複 100 次，δ=1e-5
sg, T, dl = 4, 100, 1e-5
one = sqrt(2 * log(1.25 / dl)) / sg
al = np.linspace(1.001, 60, 200000)
rdp = (T * al / (2 * sg**2) + log(1 / dl) / (al - 1)).min()
rho = T / (2 * sg**2)
show("隱私：RDP 相加再換算、公式 ρ+2√(ρ ln 1/δ)", rdp, rho + 2 * sqrt(rho * log(1 / dl)))

WANT = {
    "骰子：M(0)、一階、二階導數、變異數": [1, 3.5, 15.17, 2.917],
    "兩顆骰子：直接算 M(0.3)、單顆的平方": [10.54, 10.54],
    "n=1：模擬的偏度、超額峰度、公式 2/√n、6/n": [2.00, 6.0, 2, 6],
    "n=10：模擬的偏度、超額峰度、公式 2/√n、6/n": [0.63, 0.60, 0.63, 0.6],
    "n=100：模擬的偏度、超額峰度、公式 2/√n、6/n": [0.20, 0.06, 0.2, 0.06],
    "骰子標準化和的 K(1)：n=1、10、100、極限": [0.456, 0.4948, 0.4995, 0.5],
    "100 次至少 60 次：精確、馬可夫、柴比雪夫、Hoeffding、Chernoff": [0.0284, 0.83, 0.25, 0.135, 0.134],
    "100 次至少 70 次：精確、馬可夫、柴比雪夫、Hoeffding、Chernoff": [3.93e-5, 0.71, 0.0625, 3.35e-4, 2.67e-4],
    "100 次至少 80 次：精確、馬可夫、柴比雪夫、Hoeffding、Chernoff": [5.58e-10, 0.625, 0.0278, 1.523e-8, 4.26e-9],
    "至少 70 次的最佳 t：公式、掃描": [0.847, 0.847],
    "錯誤率 1%、1000 次至少 30 次：精確、Hoeffding、Chernoff": [2.06e-7, 0.449, 1.92e-6],
    "平均至少 0.7 的指數：n=10、100、1000、極限": [0.176, 0.101, 0.0853, 0.0823],
    "至少 80 次，各抽 10 萬次：直接抽、傾斜抽、相對標準誤、精確": [0, 5.54e-10, 0.0072, 5.58e-10],
    "10 個標準常態的最大值平均、界 √(2 ln m)": [1.55, 2.15],
    "1000 個標準常態的最大值平均、界 √(2 ln m)": [3.24, 3.72],
    "對數常態：0 到 3 階矩": [1, 1.65, 7.39, 90.0],
    "雙胞胎：0 到 3 階矩": [1, 1.65, 7.39, 90.0],
    "小於 1 的機率：對數常態、雙胞胎": [0.5, 0.435],
    "分數 2、1、0：softmax、log-sum-exp 的導數": [0.665, 0.245, 0.090] * 2,
    "θ=-1：穩拿 1、一半 0 一半 2 的等值": [1, 0.566],
    "θ=1：穩拿 1、一半 0 一半 2 的等值": [1, 1.434],
    "隱私：RDP 相加再換算、公式 ρ+2√(ρ ln 1/δ)": [15.1, 15.1],
}
if __name__ == "__main__":
    # 模擬值的容許誤差放寬到 4%，其餘 0.7%
    tol = lambda k: 0.04 if "模擬" in k else 0.007
    bad = [k for k, w in WANT.items() if any(not abs(a - b) <= tol(k) * abs(b) for a, b in zip(GOT[k], w))]
    print(f"與筆記的數字比對 {len(WANT)} 項：", "全部相符" if not bad else f"不符 {bad}")
    raise SystemExit(bool(bad))
