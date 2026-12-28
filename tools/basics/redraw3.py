#!/usr/bin/env python3
"""重算 9 張零散重畫圖用到的數字（碎形、梯度下降、PDE、SVD、賽局、資訊論、複變、Transformer、激活函數）。

用法： python3 tools/basics/redraw3.py [--json 檔案]
需要 numpy、scipy。有任何一項不符就以非 0 結束。
都是特定例子的數值檢查，不是證明；Transformer 與激活函數兩段用的是隨機權重或玩具任務。
"""
import json
import math
import sys
from itertools import permutations
from multiprocessing import Pool

import numpy as np
from scipy.optimize import fsolve
from scipy.special import erf, sici

bad = 0
out = {}


def ck(name, got, want, tol):
    global bad
    g, w = np.atleast_1d(np.asarray(got, float)), np.atleast_1d(np.asarray(want, float))
    ok = g.shape == w.shape and bool(np.all(np.abs(g - w) <= tol))
    bad += not ok
    print("相符" if ok else "不符", name, np.round(g, 6).tolist())


def small(name, v, lim):
    global bad
    bad += not v < lim
    print("相符" if v < lim else "不符", f"{name} {v:.1e} < {lim:.0e}")


# ---------- 激活函數：擬合 x1·x2（放在最前面，讓子行程能載入） ----------
def adam(P, grad, steps=3000, lr=0.02):
    m, v = [np.zeros_like(p) for p in P], [np.zeros_like(p) for p in P]
    for t in range(1, steps + 1):
        for k, g in enumerate(grad(P)):
            m[k] = 0.9 * m[k] + 0.1 * g
            v[k] = 0.999 * v[k] + 0.001 * g * g
            P[k] -= lr * (m[k] / (1 - 0.9 ** t)) / (np.sqrt(v[k] / (1 - 0.999 ** t)) + 1e-8)
    return P


def sample():
    """與原本實驗同一個亂數順序：先注意力分數，再 6 個 logits，再 4,000 個點。"""
    r = np.random.default_rng(0)
    return r.standard_normal((2000, 64)), r.standard_normal((128, 64)), r.standard_normal(6), r.uniform(-1, 1, (4000, 2))


def fit(job):
    kind, m, seed = job
    a = sample()[3]
    t, n, r = a[:, 0] * a[:, 1], len(a), np.random.default_rng(seed)
    if kind == "relu":
        def f(P):
            h = a @ P[0] + P[1]
            return np.maximum(h, 0), h

        def grad(P):
            q, h = f(P)
            e = q @ P[2] - t
            d = e[:, None] * P[2] * (h > 0)
            return a.T @ d / n, d.mean(0), q.T @ e / n
        P = [r.standard_normal((2, m)) * 0.8, np.zeros(m), r.standard_normal(m) * 0.3]
    else:
        def f(P):
            u, w = a @ P[0], a @ P[1]
            s = 1 / (1 + np.exp(-u))
            return u * s * w, (u, w, s)

        def grad(P):
            q, (u, w, s) = f(P)
            e = q @ P[2] - t
            d = e[:, None] * P[2]
            return a.T @ (d * w * s * (1 + u * (1 - s))) / n, a.T @ (d * u * s) / n, q.T @ e / n
        P = [r.standard_normal((2, m)) * 0.5, r.standard_normal((2, m)) * 0.5, r.standard_normal(m) * 0.3]
    P = adam(P, grad)
    return float(np.mean((f(P)[0] @ P[2] - t) ** 2))


def gelu(x): return x * 0.5 * (1 + erf(x / math.sqrt(2)))
def silu(x): return x / (1 + np.exp(-x))


def softmax(s):
    e = np.exp(s - s.max(-1, keepdims=True))
    return e / e.sum(-1, keepdims=True)


def fractal():
    def g(v, p):
        x, r = v
        y, d = x, 1.0
        for _ in range(p):
            d *= r * (1 - 2 * y)
            y = r * y * (1 - y)
        return y - x, d + 1
    rs, guess = [3.0], [3.4495, 3.5441, 3.5644, 3.56876, 3.56969]
    for k, r0 in enumerate(guess, 1):
        x = 0.5
        for _ in range(200000):
            x = (r0 - 2e-5) * x * (1 - x)
        rs.append(float(fsolve(g, (x, r0), args=(2 ** k,), xtol=1e-13)[1]))
    ck("分岔點 r1..r6", rs, [3, 3.449490, 3.544090, 3.564407, 3.568759, 3.569692], 2e-6)
    ck("相鄰間距的比", [(rs[i] - rs[i - 1]) / (rs[i + 1] - rs[i]) for i in range(1, 5)], [4.751, 4.656, 4.668, 4.669], 2e-3)
    out["rs"] = rs
    r, x, pts = 3.5699456718695445, 0.5, np.empty(1 << 19)
    for _ in range(4096):
        x = r * x * (1 - x)
    for i in range(len(pts)):
        x = r * x * (1 - x)
        pts[i] = x
    k = np.arange(5, 17)
    cnt = [len(np.unique(np.floor(pts * 2.0 ** j))) for j in k]
    ck("r = 3.5699457 的吸引子：盒計數維度", np.polyfit(k, np.log2(cnt), 1)[0], 0.538, 0.02)
    out["cantor"] = sorted(set(np.round(pts[:4000], 5).tolist()))
    ck("週期 3 窗口的起點 1 + √8", 1 + math.sqrt(8), 3.828427, 1e-6)
    x = 0.5
    for _ in range(100000):
        x = 3.83 * x * (1 - x)
    y = x
    for _ in range(3):
        y = 3.83 * y * (1 - y)
    small("r = 3.83 走 3 步回到原處", abs(y - x), 1e-9)


def descent():
    def steps(e):
        x, y, n = 3.0, 1.5, 0
        while math.hypot(x, y) > 1e-6 and n < 5000:
            x, y, n = x * (1 - 2 * e), y * (1 - 8 * e), n + 1
        return n
    ck("走到 1e-6 的步數", [steps(e) for e in (.02, .1, .18, .2, .24)], [366, 67, 34, 30, 171], 0)
    ck("η = 0.18 每步的倍率", [1 - .36, 1 - 1.44], [.64, -.44], 1e-12)


def pde():
    n = 80
    u = np.zeros((n + 1, n + 1))
    u[0, 1:-1] = 1
    w = 2 / (1 + math.sin(math.pi / n))
    I, J = np.meshgrid(range(1, n), range(1, n), indexing="ij")
    col = [((I + J) % 2 == c) for c in (0, 1)]
    for _ in range(600):
        for c in col:
            i, j = I[c], J[c]
            u[i, j] += w * ((u[i - 1, j] + u[i + 1, j] + u[i, j - 1] + u[i, j + 1]) / 4 - u[i, j])
    ck("方形板、上邊 1 其餘 0：中心溫度", u[n // 2, n // 2], 0.25, 1e-9)
    ck("離上邊 1/4 處的溫度", u[n // 4, n // 2], 0.541, 2e-3)
    small("內部最大值小於邊界最大值：差", float(u[1:-1, 1:-1].max() - 1), 0)
    out["plate"] = np.round(u[::4, ::4], 4).tolist()
    h = 1e-3
    G = lambda x, t: np.exp(-x * x / (4 * t)) / np.sqrt(4 * math.pi * t)
    x = np.linspace(-3, 3, 61)
    small("熱方程殘差", np.max(np.abs((G(x, 1 + h) - G(x, 1 - h)) / (2 * h) - (G(x + h, 1) - 2 * G(x, 1) + G(x - h, 1)) / h ** 2)), 1e-5)
    B = lambda x, t: (np.exp(-(x - t) ** 2) + np.exp(-(x + t) ** 2)) / 2
    small("波方程殘差", np.max(np.abs((B(x, 1 + h) - 2 * B(x, 1) + B(x, 1 - h)) / h ** 2 - (B(x + h, 1) - 2 * B(x, 1) + B(x - h, 1)) / h ** 2)), 1e-4)
    ck("熱：t = 0.1、0.5、2 的高度", G(0, np.array([.1, .5, 2])), [.8921, .3989, .1995], 5e-5)


def svd():
    A = np.array([[2.0, 1.0], [0.0, 1.0]])
    U, s, Vt = np.linalg.svd(A)
    if np.linalg.det(Vt) < 0:
        Vt[1] *= -1
        U[:, 1] *= -1
    if Vt[0, 0] < 0:
        Vt, U = -Vt, -U
    ck("奇異值", s, [2.288, 0.874], 5e-4)
    ck("U、V 都是純旋轉", [np.linalg.det(U), np.linalg.det(Vt)], [1, 1], 1e-12)
    small("UΣVᵀ − A", np.max(np.abs(U * s @ Vt - A)), 1e-12)
    small("A v = σ u", np.max(np.abs(A @ Vt.T - U * s)), 1e-12)
    ck("面積倍率 σ1σ2 = |det A|", s[0] * s[1], 2, 1e-12)
    ck("旋轉角度（度）：Vᵀ、U", [math.degrees(math.atan2(Vt[1, 0], Vt[0, 0])), math.degrees(math.atan2(U[1, 0], U[0, 0]))], [-31.7, 13.3], 0.06)
    out["svd"] = [U.tolist(), s.tolist(), Vt.tolist()]


def shapley():
    v = {"": 0, "A": 0, "B": 0, "C": 0, "AB": 5, "AC": 4, "BC": 3, "ABC": 9}
    rows = []
    for o in permutations("ABC"):
        m, S_ = {}, ""
        for p in o:
            T = "".join(sorted(S_ + p))
            m[p] = v[T] - v[S_]
            S_ = T
        rows.append([m[p] for p in "ABC"])
    ck("六種順序的邊際貢獻", rows, [[0, 5, 4], [0, 5, 4], [5, 0, 4], [6, 0, 3], [4, 5, 0], [6, 3, 0]], 0)
    ck("Shapley 值", np.mean(rows, 0), [3.5, 3, 2.5], 1e-12)


def info():
    H = lambda p: -p * np.log2(p) - (1 - p) * np.log2(1 - p)
    ck("二元熵 p = 0.5、0.9、0.99", H(np.array([.5, .9, .99])), [1, .469, .0808], 5e-4)
    ck("容量 0、10、20、30 dB", np.log2(1 + 10 ** np.array([0, 1, 2, 3.])), [1, 3.459, 6.658, 9.967], 5e-4)
    ck("功率每加倍、容量加多少（10、1000 倍起）", [math.log2(21 / 11), math.log2(2001 / 1001)], [.933, .999], 5e-4)


def cx():
    N = 4096
    th = 2 * math.pi * np.arange(N) / N
    f = lambda z: 1 / ((z - 1) * (z - 2))
    c = np.fft.fft(f(1.5 * np.exp(1j * th))) / N
    # 1<|z|<2：1/(z−2) − 1/(z−1)
    L = lambda n: -1.0 if n < 0 else -0.5 ** (n + 1)
    small("Laurent 係數 = Fourier 係數 ÷ 1.5^n", max(abs(c[n] / 1.5 ** n - L(n)) for n in range(-10, 11)), 1e-13)
    for r in (.5, .8, .95):
        P = (1 - r * r) / (1 - 2 * r * np.cos(th) + r * r)
        k = np.fft.fft(P).real / N
        small(f"Poisson 核 r = {r}", max(abs(k[n] - r ** abs(n)) for n in range(-30, 31)), 1e-13)
    n = np.array([1, 5, 9, 15, 21, 31])
    ck("方波 2/(πn)", 2 / (math.pi * n), [.637, .127, .0707, .0424, .0303, .0205], 5e-4)
    tri = np.abs(np.fft.fft(np.abs((th + math.pi) % (2 * math.pi) - math.pi)) / N)
    ck("三角波係數", tri[n], [.637, .0255, .00786, .00283, .00144, .00066], 5e-4)
    pole = np.fft.fft(1 / (1 - .9 * np.cos(th))).real / N
    ck("有極點：相鄰比值", pole[9] / pole[8], (1 - math.sqrt(1 - .81)) / .9, 1e-10)
    ent = np.abs(np.fft.fft(np.exp(np.cos(th))) / N)
    small("整函數 n = 15", ent[15], 1e-15)
    out["decay"] = {"sq": (2 / (math.pi * np.arange(1, 32, 2))).tolist(), "tri": tri[1:32:2].tolist(), "pole": pole[1:32].tolist(), "ent": ent[1:14].tolist()}
    pk = []
    for m in (9, 49, 199, 999):
        # 第一個峰在 π/(m+1)
        x = math.pi / (m + 1)
        pk.append(sum(4 / (math.pi * k) * math.sin(k * x) for k in range(1, m + 1, 2)))
    ck("方波部分和的最大值", pk, [1.18233, 1.17911, 1.17899, 1.17898], 6e-5)
    ck("Gibbs 極限 (2/π)·Si(π)", 2 / math.pi * sici(math.pi)[0], 1.17898, 5e-6)
    h = np.fft.fft(1 / (1 - np.exp(1j * th) / 2)) / N
    small("圓盤內全純：負頻率", max(abs(h[-k]) for k in range(1, 40)), 1e-14)
    ck("圓盤內全純：c0..c4", h[:5].real, [1, .5, .25, .125, .0625], 1e-12)
    ser = sum(4 / (math.pi * k) * .7 ** k * math.sin(.9 * k) for k in range(1, 200, 2))
    M = 200000
    t = 2 * math.pi * (np.arange(M) + .5) / M
    poi = np.mean((1 - .49) / (1 - 1.4 * np.cos(.9 - t) + .49) * np.sign(np.sin(t)))
    ck("調和延拓：級數、Poisson 積分", [ser, poi], [2 / math.pi * math.atan(1.4 * math.sin(.9) / .51)] * 2, 1e-7)


def transformer():
    r = np.random.default_rng(0)
    n, d = 8, 16
    q, k, v = [r.standard_normal((d, d)) / math.sqrt(d) for _ in range(3)]
    X1, X2 = r.standard_normal((n, d)), r.standard_normal((n, d))
    W1, W2 = r.standard_normal((d, 4 * d)) / math.sqrt(d), r.standard_normal((4 * d, d)) / math.sqrt(4 * d)
    A = lambda X: softmax((X @ q) @ (X @ k).T / math.sqrt(d))
    F = A(X1)
    gap = lambda f: float(np.abs(f(X1 + X2) - f(X1) - f(X2)).max())
    rms = lambda X: X / np.sqrt((X ** 2).mean(-1, keepdims=True) + 1e-6)
    ck("可加性差距：注意力、FFN 加 GELU、RMSNorm", [gap(lambda X: A(X) @ (X @ v)), gap(lambda X: gelu(X @ W1) @ W2), gap(rms)], [2.11, .99, 1.6], .06)
    small("可加性差距：固定權重的注意力", gap(lambda X: F @ (X @ v)), 1e-13)
    small("可加性差距：沒有激活函數的 FFN", gap(lambda X: X @ W1 @ W2), 1e-13)

    def run(skip, ffn, seed, n=16, d=32):
        r = np.random.default_rng(seed)
        X, o = r.standard_normal((n, d)), []
        for layer in range(13):
            o.append(np.linalg.norm(X - X.mean(0)) / np.linalg.norm(X))
            if layer == 12:
                break
            q, k, v = [r.standard_normal((d, d)) / math.sqrt(d) for _ in range(3)]
            wo = r.standard_normal((d, d)) / math.sqrt(d)
            Y = softmax((X @ q) @ (X @ k).T / math.sqrt(d)) @ (X @ v) @ wo + (X if skip else 0)
            if ffn:
                a, b = r.standard_normal((d, 4 * d)) / math.sqrt(d), r.standard_normal((4 * d, d)) / math.sqrt(4 * d)
                Y = gelu(Y @ a) @ b + (Y if skip else 0)
            X = Y / np.sqrt((Y ** 2).mean())
        return o
    want = {"00": (.97, .73, .09, 0, 0), "10": (.97, .95, .87, .52, .09), "01": (.97, .75, .13, 0, 0), "11": (.97, .93, .77, .52, .09)}
    out["collapse"] = {}
    for key, w in want.items():
        c = np.mean([run(key[0] == "1", key[1] == "1", s) for s in range(5)], 0)
        out["collapse"][key] = c.tolist()
        ck(f"崩塌（殘差 {key[0]}、FFN {key[1]}）第 0/1/3/6/12 層", c[[0, 1, 3, 6, 12]], w, .0051)
    z, w = r.standard_normal(2000000), r.standard_normal(2000000)
    K = lambda a: float(((a - a.mean()) ** 4).mean() / a.var() ** 2)
    g, sw = gelu(z), silu(z) * w
    ck("恰好為 0 的比例：ReLU、GELU", [np.mean(z <= 0), np.mean(g == 0)], [.5, 0], 6e-4)
    ck("峰度：GELU、SwiGLU", [K(g), K(sw)], [6.1, 21.9], .06)
    ck("最大值：GELU、SwiGLU", [np.abs(g).max(), np.abs(sw).max()], [5.0, 13.8], .06)
    n, d = 64, 16
    Q, Kk, V = [np.where((t := r.standard_normal((n, d))) > 0, t + 1, np.exp(t)) for _ in range(3)]
    small("線性注意力：兩種乘法順序的差", np.abs((Q @ Kk.T) @ V - Q @ (Kk.T @ V)).max() / np.abs(V).max() / n / d, 1e-14)
    ck("乘法次數 n²d、nd²", [n * n * d, n * d * d], [65536, 16384], 0)
    D = 4096
    ck("FFN 占區塊的百分比：標準、11008 的 SwiGLU", [100 * 8 / 12, 100 * 3 * 11008 / (3 * 11008 + 4 * D)], [66.7, 66.8], .06)


def activation():
    x = np.linspace(-8, 8, 1600001)
    G, L = gelu(x), silu(x)
    i, j, m = G.argmin(), L.argmin(), np.abs(G - L).argmax()
    ck("最低點：GELU、SiLU", [G[i], x[i], L[j], x[j]], [-.170, -.75, -.279, -1.28], .006)
    ck("GELU 與 SiLU 的最大差、位置", [abs(G - L)[m], x[m]], [.19, 1.97], .006)
    sg = 1 / (1 + math.exp(2))
    ck("x = −2 的導數：GELU、SiLU", [.5 * (1 + erf(-2 / math.sqrt(2))) - 2 * math.exp(-2) / math.sqrt(2 * math.pi), sg * (1 - 2 * (1 - sg))], [-.085, -.091], 6e-4)
    q, K, z, _ = sample()
    r = []
    for s in (q @ K.T, q @ K.T / 8):
        p = softmax(s)
        r += [s.var(), p.max(1).mean(), -(p * np.log(p + 1e-300)).sum(1).mean()]
    ck("注意力沒有縮放：變異數、最大權重、熵", r[:3], [63.5, .756, .69], .06)
    ck("注意力有縮放：變異數、最大權重、熵", r[3:], [.99, .068, 4.37], .006)
    ck("softmax 最大機率：溫度 1、0.1", [softmax(z).max(), softmax(z / .1).max()], [.467, 1], 6e-4)
    jobs = [(k, m, s) for k, m in (("relu", 4), ("relu", 8), ("glu", 2), ("glu", 4)) for s in range(3)]
    with Pool(4) as p:
        e = np.array(p.map(fit, jobs)).reshape(4, 3).min(1)
    ck("擬合 x1·x2 的誤差（log10）：ReLU 4、8、SwiGLU 2", np.log10(e[:3]), [math.log10(v) for v in (2.8e-2, 3.0e-4, 6.6e-5)], .03)
    small("擬合 x1·x2：SwiGLU 4", e[3], 1e-6)
    out["fit"] = e.tolist()


if __name__ == "__main__":
    for part in (fractal, descent, pde, svd, shapley, info, cx, transformer, activation):
        part()
    if "--json" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"))
    print("\n全部相符" if not bad else f"\n{bad} 項不符")
    sys.exit(bool(bad))
