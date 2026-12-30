"""重算 docs/Branching-Process.md 的數字（只需要 numpy，約 1 秒）。

用法：python3 tools/basics/branching.py
"""
from math import exp, factorial, lgamma, log, pi, sqrt

import numpy as np

GOT = {}


def show(name, *v):
    GOT[name] = [float(x) for a in v for x in np.ravel(a)]
    print(name, *(f"{x:.5g}" for x in GOT[name]))


rng = np.random.default_rng(0)


def extinct(f, n=100000):
    s = 0.0
    for _ in range(n):
        t = f(s)
        if abs(t - s) < 1e-15:
            break
        s = t
    return s


def run(m, gens, N):
    """N 棵 Poisson(m) 的樹，回傳每一代的人數。"""
    z = np.ones(N, dtype=np.int64)
    out = [z]
    for _ in range(gens):
        z = rng.poisson(m * z)
        out.append(z)
    return np.array(out)


# §1 三種命運
for m in (0.8, 1.0, 1.5):
    z = run(m, 20, 100000)
    show(f"m={m}、20 代：模擬的平均人數、m^20、還活著的比例", z[-1].mean(), m**20, (z[-1] > 0).mean())

# §2 滅絕機率
G = np.array([.25, .25, .5])
show("0、1、2 個孩子機率 1/4、1/4、1/2：平均、滅絕機率", 1.25, extinct(lambda s: G[0] + G[1] * s + G[2] * s * s))
P = lambda m: extinct(lambda s: exp(m * (s - 1)))
show("Poisson 滅絕機率：m=1.1、1.5、2、3", [P(m) for m in (1.1, 1.5, 2, 3)])
z = run(1.5, 60, 200000)
show("m=1.5 模擬滅絕的比例", (z[-1] == 0).mean())
s = 0
it = []
for _ in range(5):
    s = exp(1.5 * (s - 1))
    it.append(s)
show("m=1.5：第 1 到 5 代前滅絕的機率", it)

# §3 變異數
sig2 = 1.5
z = run(1.5, 8, 400000)
show("m=1.5、第 8 代的變異數：模擬、公式", z[-1].var(), sig2 * 1.5**7 * (1.5**8 - 1) / .5)

# §4 臨界：n 代後存活的機率（精確迭代），乘 n σ²/2
for n in (10, 100, 1000):
    s = 0.0
    for _ in range(n):
        s = exp(s - 1)
    show(f"臨界、{n} 代：存活機率、2/n、存活者的平均人數", 1 - s, 2 / n, 1 / (1 - s))

# §5 總人數
Bo = lambda m, n: exp(-m * n + (n - 1) * log(m * n) - lgamma(n + 1))
show("m=0.8：總人數平均（公式和、1/(1-m)）", sum(n * Bo(.8, n) for n in range(1, 3000)), 5)
show("總人數機率 m=1：1、2、3 人", [Bo(1, n) for n in (1, 2, 3)])
show("m=1 總人數至少 100、10000 的機率、√(2/πn)", [1 - sum(Bo(1, k) for k in range(1, n)) for n in (100, 10000)], [sqrt(2 / pi / n) for n in (100, 10000)])

# §6 超級傳播：平均都是 2，負二項 k
NB = lambda R, k: extinct(lambda s: (1 + R / k * (1 - s))**-k)
show("平均 2：Poisson、k=1、0.5、0.1 的滅絕機率", P(2), NB(2, 1), NB(2, .5), NB(2, .1))
R, k = 2, .1
x = np.sort(rng.negative_binomial(k, k / (k + R), 1_000_000))[::-1]
show("k=0.1：前 20% 的人造成的傳染比例（模擬）、沒有傳給任何人的比例", x[:200000].sum() / x.sum(), (1 + R / k)**-k)
show("同時進來 5 個人，平均 2：k=0.1、Poisson 的滅絕機率", NB(2, .1)**5, P(2)**5)


# §7 隨機圖的最大群（並查集）
def giant(n, c, r):
    M = r.poisson(c * n / 2)
    a, b = r.integers(0, n, (2, M))
    lab = np.arange(n)
    while True:
        la, lb = lab[a], lab[b]
        d = la != lb
        if not d.any():
            break
        hi, lo = np.maximum(la[d], lb[d]), np.minimum(la[d], lb[d])
        np.minimum.at(lab, hi, lo)
        while True:
            nl = lab[lab]
            if (nl == lab).all():
                break
            lab = nl
    return np.bincount(lab).max() / n


CS = (0.5, 1.0, 1.5, 2.0, 3.0)
GI = [np.mean([giant(20000, c, rng) for _ in range(5)]) for c in CS]
show("2 萬點的隨機圖，平均連線 0.5、1、1.5、2、3：最大群比例（模擬）", GI)
show("不滅絕的機率", [1 - P(c) if c > 1 else 0 for c in CS])

# §8 族譜條件化：滅絕的超臨界樹 = 次臨界樹
q = P(2)
show("m=2 且滅絕：等同的平均", 2 * q)

# §9 深網路：每層把梯度乘上隨機倍率，平均 1
L = 50
w = np.exp(rng.normal(-.02, .2, (200000, L))).prod(1)  # 平均 1、對數平均 -0.02
show("50 層、每層平均倍率 1（模擬）：平均、中位數", w.mean(), np.median(w))
# 自動修正：每個錯誤平均引出 m 個新錯誤，總工作量
show("每件工作平均生出 0.5、0.9、0.99 件：總件數", [1 / (1 - m) for m in (.5, .9, .99)])
z = np.ones(200000, dtype=np.int64)
t = z.copy()
while z.any():
    z = rng.poisson(.9 * z)
    t += z
tot = [t.mean(), np.median(t), np.quantile(t, .99)]
show("m=0.9 模擬的總件數：平均、中位數、第 99 百分位", tot)

WANT = {
    "m=0.8、20 代：模擬的平均人數、m^20、還活著的比例": [0.012, 0.0115, 0.0039],
    "m=1.0、20 代：模擬的平均人數、m^20、還活著的比例": [1.0, 1, 0.089],
    "m=1.5、20 代：模擬的平均人數、m^20、還活著的比例": [3322, 3325, 0.58],
    "0、1、2 個孩子機率 1/4、1/4、1/2：平均、滅絕機率": [1.25, 0.5],
    "Poisson 滅絕機率：m=1.1、1.5、2、3": [0.824, 0.417, 0.203, 0.0595],
    "m=1.5 模擬滅絕的比例": [0.417],
    "m=1.5：第 1 到 5 代前滅絕的機率": [0.223, 0.312, 0.356, 0.381, 0.395],
    "m=1.5、第 8 代的變異數：模擬、公式": [1265, 1262],
    "臨界、10 代：存活機率、2/n、存活者的平均人數": [0.158, 0.2, 6.3],
    "臨界、100 代：存活機率、2/n、存活者的平均人數": [0.0194, 0.02, 51.7],
    "臨界、1000 代：存活機率、2/n、存活者的平均人數": [0.00199, 0.002, 502],
    "m=0.8：總人數平均（公式和、1/(1-m)）": [5, 5],
    "總人數機率 m=1：1、2、3 人": [0.368, 0.135, 0.0747],
    "m=1 總人數至少 100、10000 的機率、√(2/πn)": [0.0800, 0.00798, 0.0798, 0.00798],
    "平均 2：Poisson、k=1、0.5、0.1 的滅絕機率": [0.203, 0.5, 0.640, 0.890],
    "k=0.1：前 20% 的人造成的傳染比例（模擬）、沒有傳給任何人的比例": [0.97, 0.74],
    "同時進來 5 個人，平均 2：k=0.1、Poisson 的滅絕機率": [0.56, 0.000346],
    "2 萬點的隨機圖，平均連線 0.5、1、1.5、2、3：最大群比例（模擬）": [0.001, 0.04, 0.58, 0.79, 0.94],
    "不滅絕的機率": [0, 0, 0.583, 0.797, 0.940],
    "m=2 且滅絕：等同的平均": [0.406],
    "50 層、每層平均倍率 1（模擬）：平均、中位數": [1.0, 0.37],
    "每件工作平均生出 0.5、0.9、0.99 件：總件數": [2, 10, 100],
    "m=0.9 模擬的總件數：平均、中位數、第 99 百分位": [9.9, 2, 139],
}
if __name__ == "__main__":
    # 模擬值的容許誤差放寬到 8%，其餘 0.7%
    tol = lambda k: 0.08 if "模擬" in k else 0.007
    bad = [k for k, w in WANT.items() if any(not abs(a - b) <= tol(k) * abs(b) for a, b in zip(GOT[k], w))]
    print(f"與筆記的數字比對 {len(WANT)} 項：", "全部相符" if not bad else f"不符 {bad}")
    raise SystemExit(bool(bad))
