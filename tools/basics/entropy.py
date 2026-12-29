"""重算 docs/Entropy.md 新增圖表中的數字（只需 numpy，約數秒）。

用法：python3 tools/basics/entropy.py [--json 檔名]
數字不符時以非 0 結束。都是小型例子與模擬，不是真實模型的結果。
"""
import json
import sys

import numpy as np

BAD = 0
OUT = {}


def check(name, got, want, tol=5e-4):
    global BAD
    g, w = np.atleast_1d(got).astype(float), np.atleast_1d(want).astype(float)
    ok = g.shape == w.shape and bool(np.all(np.abs(g - w) <= tol))
    BAD += not ok
    print("相符" if ok else "不符", name, [float(f"{v:.5g}") for v in g], "" if ok else f"筆記寫 {want}")


def H(p, base=np.e):
    p = np.asarray(p, float)
    p = p[p > 0]
    return float(-(p * np.log(p)).sum() / np.log(base))


def basics():
    check("資訊量（bit）：1/2、1/8、1/1000", -np.log2([1 / 2, 1 / 8, 1 / 1000]), [1, 3, 9.966])
    check("硬幣 1/2 與八面骰 1/8 同時：1/16", -np.log2(1 / 16), 4)
    p = [0.5, 0.25, 0.125, 0.125]
    a, b, c = H([0.75, 0.25], 2), 0.75 * H([2 / 3, 1 / 3], 2), 0.25 * H([0.5, 0.5], 2)
    check("分組：先分群、A 群內、B 群內、直接算", [a, b, c, H(p, 2)], [0.811, 0.689, 0.25, 1.75])
    check("三種分布（bit）", [H([1], 2), H([0.5] * 2, 2), H([1 / 3] * 3, 2)], [0, 1, 1.585])
    check("8 個等機率；其中一個 0.93、其餘 0.01", [H([1 / 8] * 8, 2), H([0.93] + [0.01] * 7, 2)], [3, 0.562])


def tree():
    """16 封信、8 封垃圾；比較三個特徵。每格是（垃圾, 正常）。"""
    F = {"含可疑連結": [(7, 1), (1, 7)], "星期幾是單數": [(5, 3), (3, 5)], "信件編號": [(1, 0)] * 8 + [(0, 1)] * 8}
    ig, ratio = [], []
    for v in F.values():
        n = np.array([sum(c) for c in v]) / 16
        rest = sum(w * H(np.array(c) / sum(c), 2) for w, c in zip(n, v))
        ig.append(1 - rest)
        ratio.append((1 - rest) / H(n, 2))
    check("資訊增益（連結、單數日、編號）", ig, [0.456, 0.046, 1])
    check("增益率", ratio, [0.456, 0.046, 0.25])
    OUT["tree"] = {"ig": ig, "ratio": ratio}


def bandit():
    """5 個動作、期望獎勵 0.2/0.4/0.6/0.8/1，雜訊標準差 1；softmax 策略用 REINFORCE 學。"""
    mu = np.array([0.2, 0.4, 0.6, 0.8, 1.0])
    R, T = 2000, 3000
    out = {}
    for beta in (0.0, 0.05, 0.2, 1.0):
        rng = np.random.default_rng(0)
        th = np.zeros((R, 5))
        hs = []
        for t in range(T):
            p = np.exp(th - th.max(1, keepdims=True))
            p /= p.sum(1, keepdims=True)
            lp = np.log(p + 1e-300)
            h = -(p * lp).sum(1)
            if t % 10 == 0:
                hs.append(float(h.mean()))
            a = (p.cumsum(1) > rng.random((R, 1))).argmax(1)
            r = mu[a] + rng.normal(size=R)
            g = -p * r[:, None]
            g[np.arange(R), a] += r
            th += 0.2 * (g + beta * -p * (lp + h[:, None]))
        p = np.exp(th - th.max(1, keepdims=True))
        p /= p.sum(1, keepdims=True)
        out[beta] = {"h": hs, "best": float((p.argmax(1) == 4).mean() * 100), "reward": float((p @ mu).mean()), "end": float(-(p * np.log(p + 1e-300)).sum(1).mean())}
    OUT["bandit"] = out
    v = list(out.values())
    check("最後最常選最佳動作的比例 %（熵獎勵 0、0.05、0.2、1）", [x["best"] for x in v], [87.7, 95.4, 84.1, 49.3], 0.05)
    check("最後的平均獎勵", [x["reward"] for x in v], [0.973, 0.987, 0.911, 0.678])
    check("最後的策略熵（nat）", [x["end"] for x in v], [0.032, 0.070, 0.696, 1.512])


def confident():
    p = [0.98, 0.01, 0.01]
    check("[.98,.01,.01] 的熵（nat）", H(p), 0.112)
    check("答案是第一類／第二類時的損失", [-np.log(0.98), -np.log(0.01)], [0.020, 4.605])
    check("[.4,.35,.25]：熵、答對的損失", [H([0.4, 0.35, 0.25]), -np.log(0.4)], [1.081, 0.916])
    q = [[0.97, 0.01, 0.01, 0.01], [0.5, 0.3, 0.1, 0.1], [0.25] * 4]
    check("困惑度 e^H", [np.exp(H(v)) for v in q], [1.18, 3.22, 4], 0.006)


def maxent():
    k = np.arange(1, 7)
    lo, hi = -5, 5
    for _ in range(200):
        m = (lo + hi) / 2
        p = np.exp(m * k)
        p /= p.sum()
        lo, hi = (m, hi) if p @ k < 4.5 else (lo, m)
    check("平均 4.5 的最大熵骰子", p, [0.0543, 0.0788, 0.1142, 0.1654, 0.2398, 0.3475], 6e-5)
    alt = {"只有 4、5": [0, 0, 0, 0.5, 0.5, 0], "只有 3、6": [0, 0, 0.5, 0, 0, 0.5]}
    assert all(abs(np.dot(v, k) - 4.5) < 1e-12 for v in alt.values())
    # 隨機找平均同為 4.5 的分布，沒有一個熵更大
    rng = np.random.default_rng(0)
    best = 0
    A = np.vstack([np.ones(6), k])
    N = np.linalg.svd(A)[2][2:]
    for _ in range(200000):
        q = p + (rng.normal(size=4) * rng.choice([0.01, 0.05, 0.1])) @ N
        if q.min() >= 0:
            best = max(best, H(q))
    check("熵（nat）：最大熵解、4 與 5 各半、公平骰子", [H(p), H([0.5, 0.5]), H([1 / 6] * 6)], [1.614, 0.693, 1.792])
    check("隨機找到的最大值沒有超過", best <= H(p) + 1e-12, 1)
    print("    隨機找到的最大值", best)
    OUT["maxent"] = list(p)


if __name__ == "__main__":
    for fn in (basics, tree, bandit, confident, maxent):
        print("==", fn.__name__)
        fn()
    if "--json" in sys.argv:
        with open(sys.argv[sys.argv.index("--json") + 1], "w") as fh:
            json.dump(OUT, fh, default=lambda v: v.tolist())
    print("全部相符" if not BAD else f"{BAD} 項不符")
    sys.exit(bool(BAD))
