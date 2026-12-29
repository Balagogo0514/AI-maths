"""重算 docs/Logarithm.md 新增圖表中的數字（只用 Python 標準庫，不到 1 秒）。

用法：python3 tools/basics/logs.py
數字不符時以非 0 結束。數值相符不等於證明。
"""
import math
import sys

BAD = 0


def check(name, got, want, tol=5e-4):
    global BAD
    g = list(got) if isinstance(got, (list, tuple)) else [got]
    w = list(want) if isinstance(want, (list, tuple)) else [want]
    ok = len(g) == len(w) and all(abs(a - b) <= tol for a, b in zip(g, w))
    BAD += not ok
    print("相符" if ok else "不符", name, [float(f"{v:.6g}") for v in g], "" if ok else f"筆記寫 {want}")


def area(a, b, n=20000):
    """1/x 在 a 到 b 之間的面積（Simpson 法）。"""
    h = (b - a) / n
    return h / 3 * sum((1 if k in (0, n) else 4 if k % 2 else 2) / (a + k * h) for k in range(n + 1))


def halvings(n):
    k = 0
    while n > 1:
        n = (n + 1) // 2
        k += 1
    return k


# §2 反函數、§7 換底
check("2^3 與 log2 8", [2**3, math.log2(8)], [8, 3])
check("1000 用 2、e、10 當底", [math.log2(1000), math.log(1000), math.log10(1000)], [9.966, 6.908, 3])
check("log2 x / ln x（x = 5、10、1000）", [math.log2(x) / math.log(x) for x in (5, 10, 1000)], [1.4427] * 3, 5e-5)
# §9 單調性
check("log2 與 log(1/2) 在 2、8", [math.log(x, b) for b in (2, 0.5) for x in (2, 8)], [1, 3, -1, -3])
# §10.1 量級
check("每次剩一半，幾次剩一個（一千、一百萬、十億）", [halvings(10**k) for k in (3, 6, 9)], [10, 20, 30], 0)
# §10.4 面積與斜率
check("1/x 的面積：1 到 2、2 到 4、4 到 8、1 到 e", [area(1, 2), area(2, 4), area(4, 8), area(1, math.e)], [0.6931, 0.6931, 0.6931, 1], 5e-5)
check("x=1 的斜率（底 2、e、10）", [(math.log(1 + 1e-6, b) - math.log(1 - 1e-6, b)) / 2e-6 for b in (2, math.e, 10)], [1.443, 1, 0.434])
# §10.5 下溢
p, n = 1.0, 0
while p > 0:
    p *= 0.1
    n += 1
check("0.1 連乘到第幾次變成 0", n, 324, 0)
check("1000 個 ln 0.1 相加", math.fsum([math.log(0.1)] * 1000), -2302.585)
z = 0
while math.exp(-z) > 0:
    z += 1
check("exp(-z) 從哪個整數 z 起變成 0", z, 746, 0)
check("ln(e^-1000 + e^-1001)", -1000 + math.log1p(math.exp(-1)), -999.687)
# §12 常見錯誤
check("ln(2+N) 與 ln2+lnN（N = 1、2、8）", [f(n) for n in (1, 2, 8) for f in (lambda n: math.log(2 + n), lambda n: math.log(2) + math.log(n))], [1.099, 0.693, 1.386, 1.386, 2.303, 2.773])
check("x=-3：ln(x²) 與 2 ln|x|", [math.log(9), 2 * math.log(3)], [2.197, 2.197])

print("全部相符" if not BAD else f"{BAD} 項不符")
sys.exit(bool(BAD))
