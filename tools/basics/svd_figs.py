"""重算 docs/SVD.md 新增圖表中的數字（需要 numpy，約 2 秒）。

用法：python3 tools/basics/svd_figs.py
數字不符時以非 0 結束。都是小例子，數值相符不等於證明。
"""
import sys

import numpy as np

BAD = 0


def check(name, got, want, tol=6e-4):
    global BAD
    g, w = np.ravel(np.asarray(got, float)), np.ravel(np.asarray(want, float))
    ok = g.shape == w.shape and bool(np.all(np.abs(g - w) <= tol))
    BAD += not ok
    print("相符" if ok else "不符", name, [float(f"{v:.4g}") for v in g], "" if ok else f"筆記寫 {want}")


# §3 沿每個方向的拉伸倍率：A = [[2, 1], [0, 1]]
A = np.array([[2.0, 1], [0, 1]])
deg = np.linspace(0, 180, 1801)
D = np.array([np.cos(np.radians(deg)), np.sin(np.radians(deg))])
stretch = np.linalg.norm(A @ D, axis=0)
sv = np.linalg.svd(A)[1]
check("拉伸最大、最小的角度", [deg[stretch.argmax()], deg[stretch.argmin()]], [31.7, 121.7], 0.05)
check("最大、最小倍率", [stretch.max(), stretch.min()], [2.288, 0.874])
check("奇異值相同", sv, [stretch.max(), stretch.min()], 1e-5)
check("AᵀA 的特徵值開根號", np.sqrt(np.linalg.eigvalsh(A.T @ A)[::-1]), sv, 1e-12)
check("A 的特徵向量在 0°、135°，倍率 2、1", [stretch[0], stretch[1350]], [2, 1], 1e-9)

# §4 字母 T（7×7 的 0/1 圖）剛好兩層
T7 = np.zeros((7, 7))
T7[1, 1:6] = 1
T7[2:6, 3] = 1
Ut, st, Vt = np.linalg.svd(T7)
L1, L2 = (st[i] * np.outer(Ut[:, i], Vt[i]) for i in (0, 1))
check("T 的奇異值", st, [2.5616, 1.5616, 0, 0, 0, 0, 0], 1e-4)
check("第 1 層：交叉點、橫條、直條、空白處", [L1[1, 3], L1[1, 1], L1[3, 3], L1[3, 1]], [1.59, 0.62, 0.62, 0.24], 5e-3)
check("第 2 層：同樣四格", [L2[1, 3], L2[1, 1], L2[3, 3], L2[3, 1]], [-0.59, 0.38, 0.38, -0.24], 5e-3)
check("兩層相加減原圖的最大差", np.abs(L1 + L2 - T7).max(), 0, 1e-12)
check("只留第 1 層的誤差", np.linalg.norm(T7 - L1), st[1], 1e-12)

# §5 條件數：右邊改一點，解跑多遠
rel = lambda a, b: np.linalg.norm(np.subtract(a, b)) / np.linalg.norm(b)
G, B = np.array([[1.0, 1], [1, -1]]), np.array([[1, 1], [1, 1.05]])
check("條件數", [np.linalg.cond(G), np.linalg.cond(B)], [1, 82.04], 5e-3)
g0, g1 = np.linalg.solve(G, [2, 0]), np.linalg.solve(G, [2, 0.05])
b0, b1 = np.linalg.solve(B, [2, 2.05]), np.linalg.solve(B, [2, 2.10])
check("好的一組：解", [*g0, *g1], [1, 1, 1.025, 0.975], 1e-9)
check("壞的一組：解", [*b0, *b1], [1, 1, 0, 2], 1e-9)
check("右邊的相對變化（%）", [100 * rel([2, 0.05], [2, 0]), 100 * rel([2, 2.10], [2, 2.05])], [2.5, 1.75], 5e-3)
check("解的相對變化（%）", [100 * rel(g1, g0), 100 * rel(b1, b0)], [2.5, 100], 1e-9)
LAM = 0.01
sb = np.linalg.svd(B)[1]
check("壞的一組的奇異值", sb, [2.0253, 0.0247], 1e-4)
check("最小奇異值的放大倍率：1/σ、σ/(σ²+λ)", [1 / sb[1], sb[1] / (sb[1] ** 2 + LAM)], [40.5, 2.3], 0.05)
check("最大奇異值的放大倍率", [1 / sb[0], sb[0] / (sb[0] ** 2 + LAM)], [0.494, 0.492], 6e-4)
check("BᵀB 的條件數，加 λ 之前與之後", [(sb[0] / sb[1]) ** 2, (sb[0] ** 2 + LAM) / (sb[1] ** 2 + LAM)], [6730, 388], 1)


# §6 解最小平方：SVD 與法方程的誤差（30×8，答案全是 1，沒有雜訊，每種條件數 30 次取中位數）
def solve_err(k, r, m=30, n=8):
    U = np.linalg.qr(r.standard_normal((m, n)))[0]
    W = np.linalg.qr(r.standard_normal((n, n)))[0]
    M = U @ np.diag(np.logspace(0, -k, n)) @ W
    x = np.ones(n)
    y = M @ x
    return rel(np.linalg.lstsq(M, y, rcond=None)[0], x), rel(np.linalg.solve(M.T @ M, M.T @ y), x)


rng = np.random.default_rng(0)
ERR = np.array([np.median([solve_err(k, rng) for _ in range(30)], axis=0) for k in range(1, 9)])
check("κ=10⁴ 時誤差的數量級（log10）", np.log10(ERR[3]), [-13.1, -8.9], 0.5)
check("κ=10⁸ 時誤差的數量級（log10）", np.log10(ERR[7]), [-9.2, -0.8], 0.5)
check("κ 每乘 10，誤差大約乘 10 與 100（log10 斜率）", [np.polyfit(range(2, 8), np.log10(ERR[1:7, i]), 1)[0] for i in (0, 1)], [1, 2], 0.15)

# §7.1 PCA：60 個點，真正的長軸在 30°
r1 = np.random.default_rng(1)
th = np.radians(30)
P = r1.standard_normal((60, 2)) @ np.diag([2, 0.6]) @ np.array([[np.cos(th), np.sin(th)], [-np.sin(th), np.cos(th)]])
P -= P.mean(0)
_, sp, Vp = np.linalg.svd(P, full_matrices=False)
check("第一主成分的角度", np.degrees(np.arctan2(Vp[0, 1], Vp[0, 0])) % 180, 32.2, 0.05)
check("變異數解釋比（%）", 100 * sp**2 / sum(sp**2), [92.8, 7.2], 0.05)
check("只看 x、只看 y 各占多少變異數（%）", 100 * P.var(0) / P.var(0).sum(), [68.5, 31.5], 0.05)
check("主成分上的座標互不相關", (P @ Vp.T)[:, 0] @ (P @ Vp.T)[:, 1], 0, 1e-9)

# §7.3 LSA：詞 × 文件（1 = 這份文件有這個詞；第 7 份同時談到車與寵物）
WORDS = ["車", "汽車", "引擎", "貓", "狗", "寵物"]
DOC = np.array([[1, 0, 1, 0, 0, 0, 1], [0, 1, 0, 0, 0, 0, 0], [1, 1, 1, 0, 0, 0, 0], [0, 0, 0, 1, 0, 1, 0], [0, 0, 0, 0, 1, 0, 0], [0, 0, 0, 1, 1, 0, 1.0]])
Ud, sd, _ = np.linalg.svd(DOC)
X2 = Ud[:, :2] * sd[:2] * np.sign(Ud[0, 0])
cos = lambda a, b: a @ b / np.linalg.norm(a) / np.linalg.norm(b)
PAIRS = ((0, 1), (3, 4), (0, 3))  # 車–汽車、貓–狗、車–貓
check("原始計數的相似度：從不同時出現，全是 0", [cos(DOC[i], DOC[j]) for i, j in PAIRS], [0, 0, 0], 1e-12)
check("壓到 2 維後的相似度", [cos(X2[i], X2[j]) for i, j in PAIRS], [0.82, 1.00, 0.18], 5e-3)
check("前兩個奇異值", sd[:2], [2.32, 1.95], 5e-3)

if __name__ == "__main__":
    print("全部相符" if not BAD else f"{BAD} 項不符")
    sys.exit(bool(BAD))
