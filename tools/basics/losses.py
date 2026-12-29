"""重算 docs/Loss-Function.md 新增圖表中的數字（只需 numpy，約 1 秒）。

用法：python3 tools/basics/losses.py [--json 檔名]
數字不符時以非 0 結束。都是小型例子與數值計算，不是真實模型的訓練結果。
"""
import json
import sys

import numpy as np

np.seterr(all="ignore")
BAD = 0
OUT = {}


def check(name, got, want, tol=5e-4):
    global BAD
    g, w = np.atleast_1d(got).astype(float), np.atleast_1d(want).astype(float)
    ok = g.shape == w.shape and bool(np.all((g == w) | (np.abs(g - w) <= tol)))
    BAD += not ok
    print("相符" if ok else "不符", name, [float(f"{v:.5g}") for v in g], "" if ok else f"筆記寫 {want}")


def sig(z):
    return 1 / (1 + np.exp(-z))


def huber(r, d=1.0):
    a = np.abs(r)
    return np.where(a <= d, r * r / 2, d * (a - d / 2))


def regression():
    c = np.arange(0, 100.0001, 0.01)
    best = {k: [] for k in ("mse", "mae", "huber")}
    xs = [5, 10, 20, 50, 100]
    for o in xs:
        r = c[:, None] - np.array([1, 2, 3, 4, o], float)
        for k, v in (("mse", r * r), ("mae", np.abs(r)), ("huber", huber(r))):
            best[k].append(float(c[np.argmin(v.mean(1))]))
    check("離群值 5、10、20、50、100：MSE 最佳猜測", best["mse"], [3, 4, 6, 12, 22], 0.006)
    check("同上，MAE", best["mae"], [3] * 5, 0.006)
    check("同上，Huber", best["huber"], [3] * 5, 0.006)
    OUT["reg"] = {"o": xs, **best}


def bce_vs_mse():
    z = np.array([-10, -4, 0, 4.0])
    p = sig(z)
    check("y=1 時 BCE 對 z 的梯度", p - 1, [-1.0, -0.982, -0.5, -0.018])
    m = 2 * (p - 1) * p * (1 - p)
    check("y=1 時 sigmoid + MSE 的梯度", m[1:], [-0.0347, -0.25, -0.000636], 5e-5)
    check("z=-10 的 MSE 梯度", m[0], -9.08e-5, 1e-6)
    h = {}
    for k in ("bce", "mse"):
        q, tr = -4.0, []
        while sig(q) < 0.9 and len(tr) < 5000:
            tr.append(float(sig(q)))
            s = sig(q)
            q -= (s - 1) if k == "bce" else 2 * (s - 1) * s * (1 - s)
        tr.append(float(sig(q)))
        h[k] = tr
    check("從 z=-4、步長 1 走到機率 0.9 的步數", [len(h["bce"]) - 1, len(h["mse"]) - 1], [15, 70], 0)
    OUT["train"] = h


def stability():
    def first_inf(t):
        for k in range(1, 9000):
            z = t(k / 10)
            if np.isinf(-np.log(t(1) - t(1) / (t(1) + np.exp(-z)))):
                return k / 10

    def first_nan(t):
        for k in range(1, 9000):
            e = np.exp(np.array([k / 10, 0], t))
            if not np.isfinite(e / e.sum()).all():
                return k / 10

    a = [first_inf(np.float32), first_inf(np.float64)]
    b = [first_nan(np.float32), first_nan(np.float64)]
    check("手算 -log(1-sigmoid(z)) 開始變無限大（32、64 位元）", a, [16.7, 36.8], 0.05)
    check("手算 softmax 開始出錯的 logit（32、64 位元）", b, [88.8, 709.8], 0.05)
    z = np.arange(0, 45.01, 0.25)
    f32 = -np.log(np.float32(1) - np.float32(1) / (np.float32(1) + np.exp(-z.astype(np.float32))))
    OUT["stab"] = {"z": z, "f32": np.where(np.isinf(f32), -1, f32), "inf": a, "nan": b}


def focal():
    n_easy, n_hard, pe, ph = 10000, 10, 0.99, 0.2
    share = []
    for g in (0, 1, 2, 5):
        e = n_easy * (1 - pe) ** g * -np.log(pe)
        h = n_hard * (1 - ph) ** g * -np.log(ph)
        share.append(float(e / (e + h) * 100))
    check("簡單樣本占總損失的百分比（gamma=0、1、2、5）", share, [86.2, 7.24, 0.0975, 0.0], 0.06)
    OUT["focal"] = share


def kl():
    P = np.array([0.9, 0.1])
    K = lambda a, b: float(np.sum(a * np.log(a / b)))
    H = float(-np.sum(P * np.log(P)))
    check("H(P)", H, 0.3251)
    ce = []
    for q in (0.6, 0.85, 0.9):
        Q = np.array([q, 1 - q])
        ce.append(float(-np.sum(P * np.log(Q))))
        assert abs(ce[-1] - H - K(P, Q)) < 1e-12
    check("交叉熵（q=0.6、0.85、0.9）", ce, [0.5514, 0.3360, 0.3251])
    Q = np.array([0.6, 0.4])
    check("KL 兩個方向", [K(P, Q), K(Q, P)], [0.2263, 0.3112])
    OUT["kl"] = {"H": H, "ce": ce}


def smoothing():
    C, e = 10, 0.1
    a = 1 - e + e / C
    g = np.arange(0, 12.001, 0.001)
    lp = g - np.log(np.exp(g) + C - 1)
    lq = -np.log(np.exp(g) + C - 1)
    ls = -(a * lp + (1 - a) * lq)
    i = int(np.argmin(ls))
    check("label smoothing 最佳 logit 差距與最低損失", [g[i], ls[i]], [4.511, 0.500], 1e-3)
    check("差距 12 時的損失（one-hot、smoothing）", [-lp[-1], ls[-1]], [0.0000553, 1.0801], 5e-4)
    OUT["ls"] = [float(g[i]), float(ls[i])]


def metric():
    A, B = np.array([0.51, 0.51, 0.51, 0.1]), np.array([0.49, 0.49, 0.49, 0.9])
    check("平均交叉熵（甲、乙）", [-np.log(A).mean(), -np.log(B).mean()], [1.0807, 0.5613])
    check("準確率（甲、乙）", [(A > 0.5).mean(), (B > 0.5).mean()], [0.75, 0.25])
    y = np.r_[np.ones(10), np.zeros(990)]
    check("永遠猜「沒有」：準確率、召回率", [(y == 0).mean(), 0.0], [0.99, 0.0])


if __name__ == "__main__":
    for fn in (regression, bce_vs_mse, stability, focal, kl, smoothing, metric):
        print("==", fn.__name__)
        fn()
    if "--json" in sys.argv:
        with open(sys.argv[sys.argv.index("--json") + 1], "w") as fh:
            json.dump(OUT, fh, default=lambda v: v.tolist())
    print("全部相符" if not BAD else f"{BAD} 項不符")
    sys.exit(bool(BAD))
