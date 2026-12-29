"""重算 docs/Real-Analysis.md 的數字（需要 numpy 與 sympy，約 5 秒）。

用法：python3 tools/basics/real_analysis.py
數字不符時以非 0 結束。這些是具體例子，不是定理的證明。
"""
import sys
from fractions import Fraction as Fr
from math import comb, pi

import numpy as np
import sympy as sp

BAD = 0


def check(name, got, want, tol=5e-4):
    global BAD
    g, w = (list(v) if isinstance(v, (list, tuple)) else [v] for v in (got, want))
    ok = len(g) == len(w) and all(abs(float(a) - float(b)) <= tol for a, b in zip(g, w))
    BAD += not ok
    print("相符" if ok else "不符", name, [float(f"{float(v):.6g}") for v in g], "" if ok else f"筆記寫 {want}")


x, y, t, r, d = sp.symbols("x y t r d", positive=True)
n = sp.symbols("n", positive=True, integer=True)

# §1 Dirichlet 函數的兩種 Riemann 和：每段的代表點取有理數或無理數
check("Dirichlet：全取有理點、全取無理點", [sum(Fr(v, 1000) for _ in range(1000)) for v in (1, 0)], [1, 0], 0)

# §2.2 第 k 個有理數用長 0.01/2^k 的區間蓋住
check("前 60 段總長", sum(Fr(1, 100) / 2**k for k in range(1, 61)), 0.01, 1e-12)

# §2.3 Cantor 集與胖 Cantor 集：真的把區間切出來再加總
def cantor(steps, gap):
    seg, out = [(Fr(0), Fr(1))], [Fr(1)]
    for m in range(1, steps + 1):
        new = []
        for a, b in seg:
            g = gap(m, b - a)
            new += [(a, (a + b - g) / 2), ((a + b + g) / 2, b)]
        seg = new
        out.append(sum(b - a for a, b in seg))
    return out


thin = cantor(12, lambda m, w: w / 3)
FAT = cantor(12, lambda m, w: Fr(1, 4**m))
check("Cantor 每步剩 (2/3)^n（到 12 步）", int(thin == [Fr(2, 3)**k for k in range(13)]), 1, 0)
check("Cantor 20 步後", (2 / 3)**20, 0.0003, 5e-5)
check("胖 Cantor 12 步後", FAT[12], 0.50012, 5e-6)
check("胖 Cantor 相鄰兩步的 L2 距離平方", [FAT[1] - FAT[2], FAT[11] - FAT[12]], [0.125, 0.00012], 5e-6)

# §4.1 x^2 的兩種切法
rows = []
for M in (10, 100, 1000):
    rows += [((np.arange(M) / M)**2).sum() / M, (1 - np.sqrt(np.arange(1, M + 1) / M)).sum() / M]
check("x^2：切 x、切 y", rows, [0.28500, 0.28949, 0.32835, 0.32854, 0.33283, 0.33284], 6e-6)


# §4.2 Thomae 函數的上和：每段的上確界是 1/（段內最小的分母）
def thomae(N):
    s = Fr(0)
    for i in range(N):
        q = 1
        while q * (i + 1) // N < -(-q * i // N):
            q += 1
        s += Fr(1, q * N)
    return s


check("Thomae 上和", [thomae(N) for N in (100, 1000, 10000)], [0.1308, 0.0374, 0.0111], 6e-5)

# §5 三個函數列的積分、罩住尖刺的最小函數
check("x^n 的積分是 1/(n+1)", int(sp.simplify(sp.integrate(x**n, (x, 0, 1)) - 1 / (n + 1)) == 0), 1, 0)
check("尖刺的積分是 1", int(sp.integrate(n, (x, 0, 1 / n))), 1, 0)
cut = n * n**-2 + sp.integrate(1 / sp.sqrt(x), (x, n**-2, 1))
check("min(n, 1/√x) 的積分是 2-1/n", int(sp.simplify(cut - (2 - 1 / n)) == 0), 1, 0)
check("罩住前 N 個尖刺", [sum(1 / (k + 1) for k in range(1, N + 1)) for N in (10, 10**3, 10**6)], [2.02, 6.49, 13.39], 6e-3)

# §6 打字機函數列
hit = [Fr(j, 2**k) <= Fr(1, 3) < Fr(j + 1, 2**k) for k in range(12) for j in range(2**k)]
check("打字機：函數個數、在 1/3 等於 1 的次數", [len(hit), sum(hit)], [4095, 12], 0)

# §7 兩個順序的重積分；|F| 用極座標
F = (x**2 - y**2) / (x**2 + y**2)**2
A, B = y / (x**2 + y**2), -x / (x**2 + y**2)
check("A、B 是 F 的反導函數", int(sp.simplify(sp.diff(A, y) - F) == 0 == sp.simplify(sp.diff(B, x) - F)), 1, 0)
check("先 y 後 x、先 x 後 y", [sp.integrate(A.subs(y, 1), (x, 0, 1)), sp.integrate(B.subs(x, 1), (y, 0, 1))], [pi / 4, -pi / 4], 1e-12)
polar = 2 * sp.integrate(sp.cos(2 * t), (t, 0, sp.pi / 4)) * sp.integrate(1 / r, (r, d, 1))
check("|F| 在圓環上的積分是 ln(1/δ)", int(sp.simplify(polar + sp.log(d)) == 0), 1, 0)

# §8 L1 與 L2 的對照
check("1/√x 的 L1、1/x 在 (1,∞) 的平方積分",
      [sp.limit(sp.integrate(1 / sp.sqrt(x), (x, d, 1)), d, 0), sp.integrate(x**-2, (x, 1, sp.oo))], [2, 1], 0)
check("兩個發散的對數", int(sp.integrate(1 / x, (x, d, 1)) == -sp.log(d) and sp.integrate(1 / x, (x, 1, d)) == sp.log(d)), 1, 0)

# §10.1 機率論：硬幣、混合型、Cantor 分布、賭局、Cauchy、Borel–Cantelli、條件期望
check("8 次投擲的 256 種結果各佔一段", len({tuple(k >> i & 1 for i in range(8)) for k in range(256)}), 256, 0)
tail = [Fr(sum(comb(N, k) for k in range(N + 1) if abs(10 * k - 5 * N) > N), 2**N) for N in (10, 100, 1000)]
check("比例偏離超過 0.1", tail[:2], [0.344, 0.035], 5e-4)
check("1000 次（乘 10^10）", tail[2] * 10**10, 1.8, 0.05)
check("混合型的期望值：兩種算法", [sp.integrate(sp.exp(-t), (t, 0, 1)), sp.integrate(t * sp.exp(-t), (t, 0, 1)) + sp.exp(-1)], [0.632] * 2, 5e-4)
check("Cantor 分布的平均與變異數", [sum(Fr(1, b**k) for k in range(1, 40)) for b in (3, 9)], [1 / 2, 1 / 8], 1e-12)
check("賭局：20 輪後的期望值、還沒輸光的機率（百萬分之幾）", [Fr(2**20, 2**20), Fr(10**6, 2**20)], [1, 1], 0.05)
check("Cauchy：|x|≤T 的部分是 ln(1+T²)/π", int(sp.simplify(sp.integrate(2 * x / (sp.pi * (1 + x**2)), (x, 0, d)) - sp.log(1 + d**2) / sp.pi) == 0), 1, 0)
a = b = 1.0
for k in range(10, 10001):
    a *= 1 - 1 / k
    b *= 1 - 1 / k**2
check("第 10 到 10000 次都沒發生：機率 1/n、1/n²", [a, b], [0.0009, 0.900], 1e-4)
E1 = lambda f: Fr(sum(f(v) for v in range(1, 7)), 6)
g = lambda v: 3 if v % 2 else 4
mean = E1(lambda v: v)
parts = [E1(lambda v: (v - mean)**2), E1(lambda v: (g(v) - mean)**2), E1(lambda v: (v - g(v))**2)]
check("骰子：總變異數 = 猜測的變異數 + 殘差", int(parts[0] == parts[1] + parts[2]), 1, 0)
check("三個變異數", parts, [Fr(35, 12), Fr(1, 4), Fr(8, 3)], 0)
check("殘差與奇、偶兩個函數正交", [E1(lambda v: (v - g(v)) * (v % 2 == p)) for p in (0, 1)], [0, 0], 0)

print("不符", BAD) if BAD else print("全部相符")
sys.exit(bool(BAD))
