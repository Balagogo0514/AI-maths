"""重算 docs/GRPO.md 的數字（只需要 numpy，約 3 秒，沒有用到真實的語言模型）。

用法：python3 tools/basics/grpo.py
"""
from itertools import product
from math import comb, exp, sqrt

import numpy as np

GOT = {}


def show(name, *v):
    GOT[name] = [float(x) for a in v for x in np.ravel(a)]
    print(name, *(f"{x:.4g}" for x in GOT[name]))


def softmax(z):
    e = np.exp(z - z.max(-1, keepdims=True))
    return e / e.sum(-1, keepdims=True)


# §2 一組 8 個回答，對 2 個
r = np.array([1, 1, 0, 0, 0, 0, 0, 0.])
show("8 對 2：平均、標準差、對與錯的優勢", r.mean(), r.std(), (1 - r.mean()) / r.std(), -r.mean() / r.std())

# §3 組平均當基準線：窮舉所有的組，期望值是真梯度的 (1 - 1/G)
pi, rew = softmax(np.array([0.3, -0.2, 0.5])), np.array([1, 0, 0.4])
true = pi * (rew - pi @ rew)  # 對 logit 的梯度


def expected(G, scale):
    total = np.zeros(3)
    for g in product(range(3), repeat=G):
        g = np.array(g)
        a = scale(rew[g])
        total += np.prod(pi[g]) * sum(a[i] * (np.eye(3)[g[i]] - pi) for i in range(G)) / G
    return total


show("組平均、扣掉自己的平均：期望值除以真梯度（G=4）", expected(4, lambda x: x - x.mean()) / true,
     expected(4, lambda x: (x - x.mean()) * 4 / 3) / true)

# 梯度雜訊：G=16，θ 是答對的 logit，單組估計的標準差除以平均
rng = np.random.default_rng(0)
for p in (0.1, 0.5, 0.9):
    x = (rng.random((200000, 16)) < p).astype(float)
    m = x.mean(1, keepdims=True)
    est = [((v - b) * (x - p)).mean(1) for v, b in ((x, 0), (x + 1, 0), (x, m))]
    show(f"p={p}：獎勵 0/1 不減、獎勵 1/2 不減、減組平均的雜訊比", [e.std() / e.mean() for e in est])

# §4 除以標準差：每題的平均推力
binom = lambda G, p: np.array([comb(G, k) * p**k * (1 - p)**(G - k) for k in range(G + 1)])
for p in (0.01, 0.05, 0.2, 0.5):
    f = np.arange(17) / 16
    s = np.sqrt(f * (1 - f))
    w = binom(16, p)
    show(f"p={p}：不除、除以標準差、倍數", w @ s**2, w @ s, (w @ s) / (w @ s**2))

# §5 有訊號的機率
for G in (4, 16, 64):
    show(f"G={G}：p=0.001、0.01、0.1、0.5、0.9、0.99 有對也有錯的機率", [1 - p**G - (1 - p)**G for p in (0.001, 0.01, 0.1, 0.5, 0.9, 0.99)])

# §6 長度：四種回答（對短、對長、錯短、錯長），期望值更新
kind, size = np.array([1, 1, 0, 0.]), np.array([200, 1000, 200, 1000.])
for name, scale in (("除以長度", 600 / size), ("不除", np.ones(4))):
    z = np.log([0.1, 0.1, 0.4, 0.4])
    for t in range(401):
        q = softmax(z)
        if t in (0, 100, 200, 400):
            show(f"{name} 第 {t} 步：答對率、答錯時偏長的比例、答對時偏長的比例、平均長度", q[0] + q[1], q[3] / (q[2] + q[3]), q[1] / (q[0] + q[1]), q @ size)
        a = (kind - q @ kind) * scale
        z = z + 0.1 * q * (a - q @ a)

# §7 截斷：每個 token 只變一點，整段的比值
show("1.01 的 1000 次方", 1.01**1000)
d = np.random.default_rng(1).normal(0, 0.05, (20000, 1000))
d -= 0.05**2 / 2
lr = d.sum(1)
show("每個 token 約變 5%：超出 0.8–1.2 的 token 比例、整段比值的第 5 與 95 百分位、幾何平均的範圍", (abs(np.exp(d[:2000]) - 1) > 0.2).mean(),
     np.exp(np.percentile(lr, [5, 95])), np.exp(np.percentile(lr / 1000, [5, 95])))
rho = softmax(np.array([1, 0, 0, 0.]))
ref = softmax(np.array([0, 0.5, 0, -0.5]))
k3 = ref / rho - 1 - np.log(ref / rho)
show("KL、估計式的平均、最小值、直接用 log 的最小值", rho @ np.log(rho / ref), rho @ k3, k3.min(), np.log(rho / ref).min())


# §8 玩具訓練：K 步都對才得 1 分，每步 4 個選項
def train(q0, G, steps, K=4, lr=0.5, runs=200, seed=0, std=True):
    rng = np.random.default_rng(seed)
    z = np.zeros((runs, K, 4))
    z[:, :, 0] = np.log(3 * q0 / (1 - q0))
    out = []
    for _ in range(steps + 1):
        q = softmax(z)
        out.append(q[:, :, 0].prod(1))
        u = rng.random((runs, G, K, 1))
        a = (u > np.cumsum(q, -1)[:, None]).sum(-1).clip(max=3)
        r = (a == 0).all(-1).astype(float)
        adv = r - r.mean(1, keepdims=True)
        if std:
            adv = adv / (r.std(1, keepdims=True) + 1e-6)
        z = z + lr * (adv[:, :, None, None] * (np.eye(4)[a] - q[:, None])).mean(1)
    return np.array(out)


CURVES = {}  # 畫圖用
for q0 in (0.25, 0.4, 0.6):
    c = CURVES[q0] = train(q0, 16, 400)
    show(f"每步 {q0}：起始答對率、第 50/100/200/400 步的平均答對率、最後仍低於 5% 的比例", q0**4, c[[50, 100, 200, 400]].mean(1), (c[400] < 0.05).mean())
for G in (4, 64):
    c = CURVES[G] = train(0.25, G, 400)
    show(f"每步 0.25、G={G}：第 50/100/200/400 步", c[[50, 100, 200, 400]].mean(1), (c[400] < 0.05).mean())

# §9 一步的功勞
show("每步 0.7：4、10、20 步時，某一步做對與做錯的平均得分差", [0.7**(K - 1) for K in (4, 10, 20)])

# §11 pass@k
base = lambda k: 1 - (1 - 0.3)**k
tuned = lambda k: 0.8 * (1 - (1 - 0.9)**k)
for k in (1, 2, 4, 5, 8, 64):
    show(f"pass@{k}：訓練前、訓練後", base(k), tuned(k))

WANT = {
    "8 對 2：平均、標準差、對與錯的優勢": [0.25, 0.433, 1.732, -0.577],
    "組平均、扣掉自己的平均：期望值除以真梯度（G=4）": [0.75] * 3 + [1] * 3,
    "p=0.1：獎勵 0/1 不減、獎勵 1/2 不減、減組平均的雜訊比": [0.75, 1.58, 0.67],
    "p=0.5：獎勵 0/1 不減、獎勵 1/2 不減、減組平均的雜訊比": [0.25, 0.75, 0.09],
    "p=0.9：獎勵 0/1 不減、獎勵 1/2 不減、減組平均的雜訊比": [0.08, 0.92, 0.67],
    "p=0.01：不除、除以標準差、倍數": [0.0093, 0.037, 3.98],
    "p=0.05：不除、除以標準差、倍數": [0.045, 0.155, 3.48],
    "p=0.2：不除、除以標準差、倍數": [0.150, 0.375, 2.50],
    "p=0.5：不除、除以標準差、倍數": [0.234, 0.484, 2.06],
    "G=4：p=0.001、0.01、0.1、0.5、0.9、0.99 有對也有錯的機率": [0.004, 0.039, 0.34, 0.875, 0.34, 0.039],
    "G=16：p=0.001、0.01、0.1、0.5、0.9、0.99 有對也有錯的機率": [0.016, 0.149, 0.81, 1, 0.81, 0.149],
    "G=64：p=0.001、0.01、0.1、0.5、0.9、0.99 有對也有錯的機率": [0.062, 0.474, 1, 1, 1, 0.474],
    "除以長度 第 400 步：答對率、答錯時偏長的比例、答對時偏長的比例、平均長度": [0.98, 0.78, 0.02, 222],
    "不除 第 400 步：答對率、答錯時偏長的比例、答對時偏長的比例、平均長度": [0.96, 0.5, 0.5, 600],
    "1.01 的 1000 次方": [20959],
    "每個 token 約變 5%：超出 0.8–1.2 的 token 比例、整段比值的第 5 與 95 百分位、幾何平均的範圍": [0.0001, 0.02, 3.9, 0.996, 1.001],
    "KL、估計式的平均、最小值、直接用 log 的最小值": [0.180, 0.180, 0.020, -0.80],
    "每步 0.25：起始答對率、第 50/100/200/400 步的平均答對率、最後仍低於 5% 的比例": [0.0039, 0.12, 0.78, 0.98, 0.99, 0],
    "每步 0.4：起始答對率、第 50/100/200/400 步的平均答對率、最後仍低於 5% 的比例": [0.026, 0.88, 0.97, 0.99, 1.0, 0],
    "每步 0.6：起始答對率、第 50/100/200/400 步的平均答對率、最後仍低於 5% 的比例": [0.13, 0.93, 0.98, 0.99, 1.0, 0],
    "每步 0.25、G=4：第 50/100/200/400 步": [0.01, 0.15, 0.66, 0.96, 0.02],
    "每步 0.25、G=64：第 50/100/200/400 步": [0.54, 0.96, 0.99, 1.0, 0],
    "每步 0.7：4、10、20 步時，某一步做對與做錯的平均得分差": [0.343, 0.040, 0.0011],
    "pass@1：訓練前、訓練後": [0.3, 0.72],
    "pass@4：訓練前、訓練後": [0.76, 0.80],
    "pass@5：訓練前、訓練後": [0.83, 0.80],
    "pass@64：訓練前、訓練後": [1, 0.8],
}
if __name__ == "__main__":
    bad = [k for k, w in WANT.items() if any(abs(a - b) > max(0.006, 0.01 * abs(b)) for a, b in zip(GOT[k], w))]
    print(f"與筆記的數字比對 {len(WANT)} 項：", "全部相符" if not bad else f"不符 {bad}")
    raise SystemExit(bool(bad))
