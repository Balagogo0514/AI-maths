"""重算 docs/Chain-Rule.md 新增圖表中的數字（只用 Python 標準庫，不到 1 秒）。

用法：python3 tools/basics/chain_figs.py
數字不符時以非 0 結束。數值相符不等於證明。
"""
import sys
from math import cos, exp, log10, pi, sin

BAD = 0


def check(name, got, want, tol=5e-4):
    global BAD
    g = list(got) if isinstance(got, (list, tuple)) else [got]
    w = list(want) if isinstance(want, (list, tuple)) else [want]
    ok = len(g) == len(w) and all(abs(a - b) <= tol for a, b in zip(g, w))
    BAD += not ok
    print("相符" if ok else "不符", name, [float(f"{v:.6g}") for v in g], "" if ok else f"筆記寫 {want}")


D = lambda f, x, h=1e-5: (f(x + h) - f(x - h)) / (2 * h)
D2 = lambda f, x, h=1e-4: (f(x + h) - 2 * f(x) + f(x - h)) / h**2

# §2 齒輪：36 齒帶 12 齒，同軸的 12 齒帶 24 齒
check("轉一圈時中間與最後轉幾圈", [36 / 12, 36 / 12 * 12 / 24], [3, 1.5])

# §5.1 割線
f = lambda x: x**4 / 9
check("走 1、0.5、0.1 的平均倍率", [(f(1.5 + h) - f(1.5)) / h for h in (1, 0.5, 0.1)], [3.778, 2.431, 1.657], 6e-4)
check("x=1.5 的導數", D(f, 1.5), 1.5, 1e-6)

# §4.1 x² sin(1/x)
g = lambda x: x * x * sin(1 / x) if x else 0
check("1/π 到 1/(5π) 的位置", [1 / (k * pi) for k in range(1, 6)], [0.318, 0.159, 0.106, 0.080, 0.064], 6e-4)
check("前 1,000 個位置的函數值，最大", max(abs(g(1 / (k * pi))) for k in range(1, 1001)), 0, 1e-12)
check("0 到 0.01 之間至少有幾個這種點（k=32 到 1000）", sum(1 / (k * pi) < 0.01 for k in range(1, 1001)), 969)
check("在 0 的差商都不超過 |t|", all(abs(g(t) / t) <= t for t in (0.1, 0.01, 0.001, 1e-6)), True)

# §5 (3x²+1)⁵ 在 x=1
h = lambda x: (3 * x * x + 1) ** 5
check("外層、內層、相乘", [5 * 4**4, 6, 5 * 4**4 * 6], [1280, 6, 7680])
check("數值微分", D(h, 1), 7680, 0.01)

# §5.3 sin(x²) 在 x=1
s = lambda x: sin(x * x)
check("兩項與總和", [-4 * sin(1), 2 * cos(1), -4 * sin(1) + 2 * cos(1)], [-3.366, 1.081, -2.285])
check("數值二階微分", D2(s, 1), -2.285, 1e-3)
full = lambda x: -4 * x * x * sin(x * x) + 2 * cos(x * x)
check("x=0 時：正確值、漏掉後項、數值", [full(0), 0, D2(s, 0)], [2, 0, 2], 1e-6)
check("0 到 1.5 之間公式與數值的最大差", max(abs(full(i / 100) - D2(s, i / 100)) for i in range(151)), 0, 1e-5)

# §6 倍率連乘
check("0.9、1.1 乘 50 次", [0.9**50, 1.1**50], [0.00515, 117.39], 0.006)
check("0.25 乘 50 次的次方", log10(0.25**50), -30.1, 0.01)

# §7 y=e^(-2x) 滿足 y'+2y=0
y = lambda x: exp(-2 * x)
check("x=0、0.5、1 的高度", [y(v) for v in (0, 0.5, 1)], [1, 0.368, 0.135])
check("同三點的斜率", [D(y, v) for v in (0, 0.5, 1)], [-2, -0.736, -0.271])

print("全部相符" if not BAD else f"{BAD} 項不符")
sys.exit(bool(BAD))
