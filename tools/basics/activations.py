"""重算 docs/Activation-Function.md 新增圖表中的數字（只需 numpy，約數秒）。

用法：python3 tools/basics/activations.py [--json 檔名]
數字不符時以非 0 結束。都是隨機權重或小型網路的實驗，不是真實模型的訓練結果。
"""
import json
import math
import sys

import numpy as np

BAD = 0
OUT = {}


def check(name, got, want, tol=5e-4):
    global BAD
    g, w = np.atleast_1d(got).astype(float), np.atleast_1d(want).astype(float)
    ok = g.shape == w.shape and bool(np.all(np.abs(g - w) <= tol))
    BAD += not ok
    print("相符" if ok else "不符", name, [float(f"{v:.4g}") for v in g], "" if ok else f"筆記寫 {want}")


def sig(x):
    return 1 / (1 + np.exp(-x))


erf = np.vectorize(math.erf)
Phi = lambda x: (1 + erf(x / math.sqrt(2))) / 2
phi = lambda x: np.exp(-x * x / 2) / math.sqrt(2 * math.pi)
ACT = {
    "sigmoid": (sig, lambda x: sig(x) * (1 - sig(x))),
    "tanh": (np.tanh, lambda x: 1 - np.tanh(x) ** 2),
    "relu": (lambda x: np.maximum(x, 0), lambda x: (x > 0) * 1.0),
    "leaky": (lambda x: np.where(x > 0, x, 0.01 * x), lambda x: np.where(x > 0, 1, 0.01)),
    "elu": (lambda x: np.where(x > 0, x, np.expm1(np.minimum(x, 0))), lambda x: np.where(x > 0, 1, np.exp(np.minimum(x, 0)))),
    "swish": (lambda x: x * sig(x), lambda x: sig(x) + x * sig(x) * (1 - sig(x))),
    "gelu": (lambda x: x * Phi(x), lambda x: Phi(x) + x * phi(x)),
}


def nonlinear():
    X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], float)
    y = np.array([0, 1, 1, 0])
    best = 0
    for t in np.linspace(0, 2 * np.pi, 721):
        s = X @ [np.cos(t), np.sin(t)]
        for b in np.linspace(-2, 2, 401):
            best = max(best, int(((s > b) == y).sum()))
    r = ACT["relu"][0]
    net = r(X.sum(1)) - 2 * r(X.sum(1) - 1)
    check("XOR：一條直線最多答對幾題；兩個 ReLU 的輸出", [best, *net], [3, 0, 1, 1, 0], 1e-12)
    x = np.linspace(0, 2 * np.pi, 20001)
    err = []
    for n in (2, 4, 8, 16):
        k = np.linspace(0, 2 * np.pi, n + 1)
        v = np.sin(k)
        s = np.diff(v) / np.diff(k)
        # 一層 ReLU：每個神經元負責一個轉折
        f = v[0] + s[0] * r(x) + sum((s[i] - s[i - 1]) * r(x - k[i]) for i in range(1, n))
        err.append(float(np.abs(f - np.sin(x)).max()))
    check("n 個 ReLU 折線逼近 sin 的最大誤差（2、4、8、16）", err, [1.0, 0.2105, 0.0705, 0.0190], 5e-4)
    OUT["fold"] = err


def negative():
    names = ("relu", "leaky", "elu", "swish", "gelu")
    x = np.array([-3.0])
    check("x=-3 的斜率", [ACT[n][1](x)[0] for n in names], [0, 0.01, 0.0498, -0.0881, -0.0119], 5e-5)
    g = np.linspace(-6, 0, 600001)
    check("Swish、GELU 的最小值", [ACT["swish"][0](g).min(), (g[::100] * Phi(g[::100])).min()], [-0.278, -0.170])


def vanish():
    """20 層、寬 200 的隨機網路：誤差訊號往回傳的平均大小（相對最後一層）。"""
    L, n, R = 20, 200, 10
    res = {}
    for a, gain in (("sigmoid", 1), ("tanh", 1), ("relu", 2), ("gelu", 2)):
        acc = np.zeros(L + 1)
        for s in range(R):
            rng = np.random.default_rng(s)
            W = [rng.normal(0, math.sqrt(gain / n), (n, n)) for _ in range(L)]
            h, zs = rng.normal(size=n), []
            for w in W:
                zs.append(w @ h)
                h = ACT[a][0](zs[-1])
            d = rng.normal(size=n)
            nm = [np.linalg.norm(d)]
            for w, z in zip(W[::-1], zs[::-1]):
                d = w.T @ (d * ACT[a][1](z))
                nm.append(np.linalg.norm(d))
            acc += np.log10(np.array(nm) / nm[0])
        res[a] = list(acc / R)
    OUT["vanish"] = res
    check("傳回 20 層後剩多少（以 10 為底的對數）", [res[a][-1] for a in ("sigmoid", "tanh", "relu", "gelu")], [-12.59, -0.69, -0.10, -1.12], 0.006)
    check("0.25 的 20 次方（對數）", 20 * math.log10(0.25), -12.04, 0.005)


def dead():
    """單隱藏層網路配 sin，數出對全部資料都輸出 0 的神經元。"""
    x = np.linspace(-1, 1, 64)[:, None]
    y = np.sin(3 * x)
    out = {}
    for a in ("relu", "leaky"):
        rows = []
        for lr in (0.01, 0.1, 0.3, 1.0):
            dd, ls, d0 = [], [], []
            for s in range(20):
                rng = np.random.default_rng(s)
                n = 50
                W, b = rng.normal(0, 1.4, (1, n)), rng.normal(0, 0.5, n)
                V, c = rng.normal(0, math.sqrt(2 / n), (n, 1)), 0.0
                f, g = ACT[a]
                d0.append(float((x @ W + b <= 0).all(0).mean() * 100))
                for _ in range(1000):
                    z = x @ W + b
                    h = f(z)
                    e = np.clip(h @ V + c - y, -10, 10) * 2 / len(x)
                    d = (e @ V.T) * g(z)
                    V, c = V - lr * h.T @ e, c - lr * e.sum()
                    W, b = W - lr * x.T @ d, b - lr * d.sum(0)
                z = x @ W + b
                dd.append(float((z <= 0).all(0).mean() * 100))
                ls.append(float(((f(z) @ V + c - y) ** 2).mean()))
            rows.append([lr, float(np.mean(dd)), float(np.median(ls))])
        out[a] = rows
    OUT["dead"] = out
    check("訓練前就全程為負的神經元 %", np.mean(d0), 10.1, 0.05)
    check("ReLU 全程為負的神經元 %（步長 0.01、0.1、0.3、1）", [r[1] for r in out["relu"]], [11.5, 15.1, 93.4, 100], 0.05)
    check("Leaky ReLU 同上", [r[1] for r in out["leaky"]], [11.5, 15.0, 94.0, 91.7], 0.05)
    check("誤差中位數 ReLU（前三種步長）", [r[2] for r in out["relu"][:3]], [0.0138, 0.0005, 0.122])
    check("誤差中位數 Leaky（前三種步長）", [r[2] for r in out["leaky"][:3]], [0.0142, 0.0005, 0.118])


def stuck():
    """單一神經元 f(wx+b) 學 max(x,0)，從 w=1、b=-3 出發（所有輸入都落在負半軸）。"""
    x = np.linspace(-1, 1, 41)
    y = np.maximum(x, 0)
    res = {}
    for a in ("relu", "leaky", "elu", "swish", "gelu"):
        f, g = ACT[a]
        w, b, tr = 1.0, -3.0, []
        for _ in range(3001):
            z = w * x + b
            e = f(z) - y
            tr.append(float((e**2).mean()))
            d = 2 * e * g(z) / len(x)
            w, b = w - 0.1 * (d * x).sum(), b - 0.1 * d.sum()
        res[a] = {"loss": tr[::10], "b": float(b)}
    OUT["stuck"] = res
    check("開始的誤差", [res[a]["loss"][0] for a in res], [0.175, 0.1878, 1.522, 0.3057, 0.1887])
    check("3000 步後的誤差（ReLU、Leaky、ELU、Swish、GELU）", [res[a]["loss"][-1] for a in res], [0.175, 0.0028, 0.0208, 0.1783, 0.1752])
    check("3000 步後的 b（從 -3 出發）", [res[a]["b"] for a in res], [-3, -0.17, 0.25, -6.41, -3.93], 0.01)


def probs():
    def soft(z):
        e = np.exp(z - z.max())
        return e / e.sum()

    a, b = np.array([2, 1, 0.1]), np.array([4, 1, 0.1])
    check("sigmoid（2、1、0.1）與總和", [*sig(a), sig(a).sum()], [0.881, 0.731, 0.525, 2.137])
    check("softmax（2、1、0.1）", soft(a), [0.659, 0.242, 0.099])
    check("第一個分數改成 4：sigmoid", sig(b), [0.982, 0.731, 0.525])
    check("第一個分數改成 4：softmax", soft(b), [0.935, 0.047, 0.019])


if __name__ == "__main__":
    for fn in (nonlinear, negative, vanish, dead, stuck, probs):
        print("==", fn.__name__)
        fn()
    if "--json" in sys.argv:
        with open(sys.argv[sys.argv.index("--json") + 1], "w") as fh:
            json.dump(OUT, fh, default=lambda v: v.tolist())
    print("全部相符" if not BAD else f"{BAD} 項不符")
    sys.exit(bool(BAD))
