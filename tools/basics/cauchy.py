"""重算 docs/Cauchy-Equation.md 新增圖表中的數字（只用 Python 標準庫，不到 1 秒）。

用法：python3 tools/basics/cauchy.py
數字不符時以非 0 結束。數值相符不等於證明。
"""
import math
import random
import sys
from fractions import Fraction

BAD = 0


def check(name, got, want, tol=5e-4):
    global BAD
    g = list(got) if isinstance(got, (list, tuple)) else [got]
    w = list(want) if isinstance(want, (list, tuple)) else [want]
    ok = len(g) == len(w) and all(abs(a - b) <= tol for a, b in zip(g, w))
    BAD += not ok
    print("相符" if ok else "不符", name, [float(f"{v:.6g}") for v in g], "" if ok else f"筆記寫 {want}")


# §7 兩個例子
check("3x：f(1)+f(2) 與 f(3)", [3 * 1 + 3 * 2, 3 * 3], [9, 9])
check("x²：f(1)+f(2)、f(3)、差 2xy", [1 + 4, 9, 2 * 1 * 2], [5, 9, 4])

# §4.1 分母不超過 N 時，0 到 1 之間有幾個有理點、最大的空隙多大
cnt, gap = [], []
for N in (1, 2, 5, 20):
    q = sorted({Fraction(a, b) for b in range(1, N + 1) for a in range(b + 1)})
    cnt.append(len(q))
    gap.append(float(max(y - x for x, y in zip(q, q[1:]))))
check("有理點個數（分母上限 1、2、5、20）", cnt, [2, 3, 11, 129], 0)
check("最大空隙", gap, [1, 0.5, 0.2, 0.05])

# §5.1 (3-2√2)^k = p-q√2，函數值是 p+q√2，兩者相乘永遠是 1
p, q, rows = 1, 0, []
for k in range(1, 6):
    p, q = 3 * p + 4 * q, 2 * p + 3 * q
    assert p * p - 2 * q * q == 1  # 整數等式，精確成立
    rows.append((p, q, 1 / (p + q * math.sqrt(2)), p + q * math.sqrt(2)))
check("第 3 個就是 99-70√2", rows[2][:2], [99, 70], 0)
check("輸入", [r[2] for r in rows], [0.17157, 0.02944, 0.00505, 0.00087, 0.00015], 1e-5)
check("輸出", [r[3] for r in rows], [5.828, 33.971, 197.995, 1153.999, 6726.0])

# §10 四種「把運算換成運算」的方程
rng = random.Random(0)
worst = 0
for _ in range(1000):
    x, y = rng.uniform(0.1, 5), rng.uniform(0.1, 5)
    for a, b in ((3 * (x + y), 3 * x + 3 * y), (2 ** (x + y), 2**x * 2**y), (math.log2(x * y), math.log2(x) + math.log2(y)), ((x * y) ** 2, x * x * y * y)):
        worst = max(worst, abs(a - b) / max(1, abs(a)))
check("四種方程各 1,000 組隨機數的最大相對誤差", worst, 0, 1e-12)
check("2^(2+3)=4×8；log2(4×8)=2+3；(2×3)²=4×9", [2**5, 4 * 8, math.log2(32), 2 + 3, 36, 4 * 9], [32, 32, 5, 5, 36, 36])

# §10.6 y'=2√|y|、y(0)=0：等到 a 才起飛的每一條都是解
worst = 0
for a in (0, 1, 2):
    Y = lambda t: max(t - a, 0) ** 2
    for i in range(1, 400):
        t = i / 100
        d = (Y(t + 1e-6) - Y(t - 1e-6)) / 2e-6
        worst = max(worst, abs(d - 2 * math.sqrt(Y(t))))
check("a=0、1、2 三條解代回方程的最大誤差", worst, 0, 1e-5)
check("x=3 時的值", [max(3 - a, 0) ** 2 for a in (0, 1, 2)], [9, 4, 1])

# §10.7 主值：兩邊挖掉的長度比 r 決定答案 ln2 - ln r
for e in (0.1, 1e-3, 1e-6):
    f = lambda r: math.log(e / 1) + math.log(2 / (r * e))
    check(f"左邊挖 {e}：右邊挖 0.5、1、2 倍", [f(r) for r in (0.5, 1, 2)], [1.386, 0.693, 0])

print("全部相符" if not BAD else f"{BAD} 項不符")
sys.exit(bool(BAD))
