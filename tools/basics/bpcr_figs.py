"""重算 docs/Backpropagation-Chain-Rule.md 新增圖表中的數字（需要 numpy，約 1 秒）。

用法：python3 tools/basics/bpcr_figs.py
數字不符時以非 0 結束。都是小例子，數值相符不等於證明。
"""
import sys
from itertools import product
from math import cosh, prod, sqrt, tanh

import numpy as np

BAD = 0


def check(name, got, want, tol=6e-4):
    global BAD
    g, w = np.ravel(np.asarray(got, float)), np.ravel(np.asarray(want, float))
    ok = g.shape == w.shape and bool(np.all(np.abs(g - w) <= tol))
    BAD += not ok
    print("相符" if ok else "不符", name, [float(f"{v:.4g}") for v in g], "" if ok else f"筆記寫 {want}")


# §4 數值微分的步子：同一個 2→3→1 網路，ReLU 與 tanh
x, y = np.array([1.0, 2.0]), 1.0
T = np.array([0.5, -1, 1, 0.5, 0, 1, 0, 0.5, -1, 1, -1, 0.5, 0.1])


def loss(t, act):
    a = act(t[:6].reshape(3, 2) @ x + t[6:9])
    return 0.5 * (t[9:12] @ a + t[12] - y) ** 2


def grad(t, act, slope):
    z = t[:6].reshape(3, 2) @ x + t[6:9]
    a = act(z)
    d2 = t[9:12] @ a + t[12] - y
    d1 = t[9:12] * d2 * slope(z)
    return np.concatenate([np.outer(d1, x).ravel(), d1, d2 * a, [d2]])


relu, srelu = lambda z: np.maximum(z, 0), lambda z: (z > 0) * 1.0
stanh = lambda z: 1 - np.tanh(z) ** 2
I = np.eye(13)


def err(eps, act, slope, central=True):
    g = grad(T, act, slope)
    if central:
        n = [(loss(T + eps * e, act) - loss(T - eps * e, act)) / 2 / eps for e in I]
    else:
        n = [(loss(T + eps * e, act) - loss(T, act)) / eps for e in I]
    return float(np.max(np.abs(np.array(n) - g)))


check("ReLU、步子 0.1、0.01：中心差分沒有截斷誤差", [err(e, relu, srelu) for e in (0.1, 0.01)], [0, 0], 1e-12)
check("ReLU、步子 1：越過轉折就錯", err(1, relu, srelu) > 0.1, 1)
FD = {c: {k: err(10.0**k, np.tanh, stanh, c) for k in range(-13, 0)} for c in (True, False)}
check("tanh、步子 0.1、0.01：中心、單邊", [FD[c][k] for c in (True, False) for k in (-1, -2)], [0.0145, 0.000146, 0.166, 0.0162], 5e-4)
check("tanh：中心最準在 1e-6 到 1e-5、單邊在 1e-9 到 1e-7", [-6 <= min(FD[True], key=FD[True].get) <= -5, -9 <= min(FD[False], key=FD[False].get) <= -7], [1, 1])
check("tanh：步子 1e-13 時兩種都變差（誤差大於 1e-4）", [FD[c][-13] > 1e-4 for c in (True, False)], [1, 1])

# §5 三個殘差塊，每塊斜率 0.5、-0.4、0.3
F = (0.5, -0.4, 0.3)
by = [0.0] * 4
for s in product((0, 1), repeat=3):
    by[sum(s)] += prod(f if k else 1 for f, k in zip(F, s))
check("經過 0、1、2、3 塊的貢獻", by, [1, 0.4, -0.17, -0.06], 1e-12)
check("相加 = 連乘 (1+f)", [sum(by), prod(1 + f for f in F)], [1.17, 1.17], 1e-12)

# 真的網路：10 塊、寬 8，h ← h + V tanh(U h)
r = np.random.default_rng(0)
UV = [(r.standard_normal((8, 8)) * 0.3, r.standard_normal((8, 8)) * 0.3) for _ in range(10)]
h0 = r.standard_normal(8)


def res(h):
    for U, V in UV:
        h = h + V @ np.tanh(U @ h)
    return 0.5 * h @ h


hs = [h0]
for U, V in UV:
    hs.append(hs[-1] + V @ np.tanh(U @ hs[-1]))
g = hs[-1]
for (U, V), h in zip(reversed(UV), reversed(hs[:-1])):
    g = g + U.T @ (stanh(U @ h) * (V.T @ g))
n = [(res(h0 + 1e-5 * e) - res(h0 - 1e-5 * e)) / 2e-5 for e in np.eye(8)]
check("10 塊殘差網路：兩條路相加 = 數值微分", np.max(np.abs(g - n)) / np.max(np.abs(g)), 0, 1e-8)

# §6 784→256→256→10 每一段的乘法次數
D = [784, 256, 256, 10]
m = [a * b for a, b in zip(D, D[1:])]
check("前向三層", m, [200704, 65536, 2560])
check("反向：權重梯度、往前傳、合計", [sum(m), m[1] + m[2], sum(m) + m[1] + m[2]], [268800, 68096, 336896])


# §6 checkpointing：100 層的 tanh 鏈，每 k 層存一個
def ckpt(k, N=100, w=1.05):
    live, peak, calls = {0: 0.7}, 1, 0

    def step(v):
        nonlocal calls
        calls += 1
        return tanh(w * v)

    v = 0.7
    for i in range(N):
        v = step(v)
        if (i + 1) % k == 0 and i + 1 < N:
            live[i + 1] = v
            peak = max(peak, len(live))
    g = 1.0
    for s in range((N - 1) // k * k, -1, -k):
        for i in range(s, min(s + k, N) - 1):
            live[i + 1] = step(live[i])
            peak = max(peak, len(live))
        for i in range(min(s + k, N) - 1, s - 1, -1):
            g *= w / cosh(w * live.pop(i)) ** 2
    return peak, calls, g


R = {k: ckpt(k) for k in (1, 2, 5, 10, 20, 50, 100)}
check("最多同時存幾個", [v[0] for v in R.values()], [100, 51, 24, 19, 24, 51, 100])
check("總共算幾次一層", [v[1] for v in R.values()], [100, 150, 180, 190, 195, 198, 199])
check("每種存法的梯度都一樣", [v[2] / R[1][2] for v in R.values()], [1] * 7, 1e-12)


# §7 ReLU、20 層、寬 128，權重變異數 c/n；20 個種子的中位數
def deep(c, seed, n=128, L=20):
    r = np.random.default_rng(seed)
    a, Ws, S = r.standard_normal(n), [], []
    for _ in range(L):
        W = r.standard_normal((n, n)) * sqrt(c / n)
        z = W @ a
        a = np.maximum(z, 0)
        Ws.append(W)
        S.append(z > 0)
    d = r.standard_normal(n) * S[-1]
    q = [np.linalg.norm(d)]
    for k in range(L - 2, -1, -1):
        d = (Ws[k + 1].T @ d) * S[k]
        q.append(np.linalg.norm(d))
    return np.array(q) / q[0]


Q = {c: np.median([deep(c, s) for s in range(20)], axis=0) for c in (1, 2, 4)}
check("變異數 1/n、2/n：第 1 層與第 20 層的比值", [Q[1][-1], Q[2][-1]], [0.00118, 0.851], 1e-3)
check("變異數 4/n", Q[4][-1], 616, 1)
check("每層乘 sqrt(c/2) 的估計", [0.5**9.5, 2**9.5], [0.00138, 724.1], 0.05)

# §8 從 w=0.3 開始，讓 round(w) 或 w 靠近 2
def train(use_round, w=0.3):
    for _ in range(50):
        g = 0.0 if use_round else 2 * (w - 2)  # round 的斜率幾乎到處是 0
        w -= 0.1 * g
    return w


check("走 50 步：round、不取整", [train(True), train(False)], [0.3, 2.0], 1e-3)

if __name__ == "__main__":
    print("全部相符" if not BAD else f"{BAD} 項不符")
    sys.exit(bool(BAD))
