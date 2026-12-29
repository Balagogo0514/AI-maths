"""重算 docs/Harmonic-Analysis.md 後來新增六張圖的數字（需要 numpy，約 1 秒）。

用法：python3 tools/basics/harm_figs.py
數字不符時以非 0 結束。都是小例子的數值，相符不等於證明。
"""
import cmath
import sys
from itertools import product
from math import cos, pi, sqrt

import numpy as np

BAD = 0


def check(name, got, want, tol=5e-4):
    global BAD
    ok = np.allclose(got, want, rtol=0, atol=tol)
    BAD += not ok
    print("相符" if ok else "不符", name, np.round(got, 5).tolist(), "" if ok else f"筆記寫 {want}")


# §2.3 FFT：數乘法次數
MUL = 0


def fft(x):
    global MUL
    n = len(x)
    if n == 1:
        return x
    a, b = fft(x[::2]), fft(x[1::2])
    out = [0] * n
    for k in range(n // 2):
        t = cmath.exp(-2j * pi * k / n) * b[k]
        MUL += 1
        out[k], out[k + n // 2] = a[k] + t, a[k] - t
    return out


COUNT = []
for n in (8, 1024):
    x = np.random.default_rng(0).normal(size=n)
    MUL = 0
    y = fft(list(x))
    COUNT.append(MUL)
    check(f"N={n}：自己寫的 FFT 與 numpy 的最大差距", np.abs(np.array(y) - np.fft.fft(x)).max(), 0, 1e-9)
check("乘法次數 N=8、1024", COUNT, [12, 5120])
check("公式 N/2·log₂N，N=2²⁰，以及直接算 N²", [2 ** 19 * 20, 2 ** 40], [10485760, 1099511627776])

# §3.3 不確定性：高斯，|f|² 的標準差 s
x = np.linspace(-12, 12, 4801)
xi = np.linspace(-3, 3, 1201)
UNC = []
for s in (0.25, 0.5, 1):
    fx = np.exp(-x ** 2 / (4 * s * s))
    F = (np.cos(2 * pi * np.outer(xi, x)) * fx).sum(1) * (x[1] - x[0])
    w = F ** 2 / (F ** 2).sum()
    UNC.append(sqrt((w * xi ** 2).sum()))
check("頻率寬度", UNC, [0.3183, 0.1592, 0.0796])
check("兩個寬度的乘積都是 1/(4π)", np.array(UNC) * [0.25, 0.5, 1], [1 / (4 * pi)] * 3, 1e-6)

# §3.4 混疊
n = np.arange(11) / 10
check("10 Hz 取樣：7 Hz 與 3 Hz 餘弦波的差", np.abs(np.cos(14 * pi * n) - np.cos(6 * pi * n)).max(), 0, 1e-12)
check("6 Hz 取樣 3 Hz 正弦波", np.abs(np.sin(6 * pi * np.arange(7) / 6)).max(), 0, 1e-12)
check("8 Hz 取樣 3 Hz 正弦波，最大值", np.abs(np.sin(6 * pi * np.arange(9) / 8)).max(), 1)

# §5 圖：兩群各 4 個點，中間一條線
EDGE = [(a, b) for g in (0, 4) for a in range(g, g + 4) for b in range(a + 1, g + 4)] + [(3, 4)]
A = np.zeros((8, 8))
for a, b in EDGE:
    A[a, b] = A[b, a] = 1
LAM, U = np.linalg.eigh(np.diag(A.sum(1)) - A)
U = U * np.where(U[0] < 0, -1, 1)
check("特徵值", LAM, [0, 0.3542, 4, 4, 4, 4, 4, 5.6458])
check("特徵值 = 每條邊兩端差的平方和", [sum((U[a, k] - U[b, k]) ** 2 for a, b in EDGE) for k in range(8)], LAM, 1e-9)
check("第二個特徵向量剛好把兩群分成一正一負", np.sign(U[:, 1]), [1] * 4 + [-1] * 4)
check("最大的那個：兩端正負號不同的邊數", sum(U[a, 7] * U[b, 7] < -1e-12 for a, b in EDGE), 7)
At = A + np.eye(8)
G = At / np.sqrt(np.outer(At.sum(1), At.sum(1)))
h = np.array([1.0] * 4 + [0.0] * 4)
MIX = []
for _ in range(41):
    MIX.append((h[:4].mean(), h[4:].mean()))
    h = G @ h
MIX = np.array(MIX)
check("兩群的平均，第 0、5、10、20、40 層", MIX[[0, 5, 10, 20, 40]], [[1, 0], [0.813, 0.184], [0.699, 0.298], [0.580, 0.417], [0.512, 0.485]], 1e-3)

# §7.3 DCT：8×8 圖塊只留低頻
C = np.array([[sqrt((1 if k == 0 else 2) / 8) * cos(pi * k * (2 * m + 1) / 16) for m in range(8)] for k in range(8)])
check("DCT 矩陣正交", np.abs(C @ C.T - np.eye(8)).max(), 0, 1e-12)
yy, xx = np.mgrid[0:8, 0:8]
SMOOTH = 60 + 14.0 * xx + 9.0 * yy
EDGEB = np.where(xx + 0.5 * yy > 5, 215.0, 55.0)
KEEP = (1, 3, 5, 15)


def low(block, k):
    c = C @ block @ C.T
    return C.T @ (c * (xx + yy < k)) @ C


check("留下的係數個數", [int((xx + yy < k).sum()) for k in KEEP], [1, 6, 15, 64])
RMSE = [[sqrt(((low(b, k) - b) ** 2).mean()) for k in KEEP] for b in (SMOOTH, EDGEB)]
check("平滑圖塊的平均誤差", RMSE[0], [38.1, 4.1, 1.2, 0], 0.05)
check("有邊緣的圖塊", RMSE[1], [80.0, 41.1, 30.4, 0], 0.05)

# §8.2 q×q 平面：每個方向一條完整的線，最少幾格
def lines(q):
    out = [[frozenset((t, (m * t + c) % q) for t in range(q)) for c in range(q)] for m in range(q)]
    return out + [[frozenset((c, t) for t in range(q)) for c in range(q)]]


def smallest(q):
    return min(product(*lines(q)), key=lambda p: len(frozenset().union(*p)))


BEST = smallest(5)
check("最少格數 q=3、5", [len(frozenset().union(*smallest(3))), len(frozenset().union(*BEST))], [7, 17])
check("6 條線若完全不重疊", sum(len(p) for p in BEST), 30)

if __name__ == "__main__":
    print("全部相符" if not BAD else f"{BAD} 項不符")
    sys.exit(bool(BAD))
