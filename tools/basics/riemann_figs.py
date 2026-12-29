"""重算 docs/Riemannian-Geometry.md 新增圖表中的數字（只用 Python 標準庫，不到 1 秒）。

用法：python3 tools/basics/riemann_figs.py
數字不符時以非 0 結束。數值相符不等於證明。
"""
import sys
from math import acos, acosh, cos, cosh, degrees, exp, hypot, pi, radians, sin, sqrt

BAD = 0


def check(name, got, want, tol=5e-3):
    global BAD
    g = list(got) if isinstance(got, (list, tuple)) else [got]
    w = list(want) if isinstance(want, (list, tuple)) else [want]
    ok = len(g) == len(w) and all(abs(a - b) <= tol for a, b in zip(g, w))
    BAD += not ok
    print("相符" if ok else "不符", name, [float(f"{v:.6g}") for v in g], "" if ok else f"筆記寫 {want}")


def rk4(f, y, h, n):
    for _ in range(n):
        a = f(y)
        b = f([u + h / 2 * v for u, v in zip(y, a)])
        c = f([u + h / 2 * v for u, v in zip(y, b)])
        d = f([u + h * v for u, v in zip(y, c)])
        y = [u + h / 6 * (p + 2 * q + 2 * r + s) for u, p, q, r, s in zip(y, a, b, c, d)]
    return y


# §2 切平面：沿切線走 s，離球面多遠（精確值 sqrt(1+s²)-1，約 s²/2）
check("走 1、0.1、0.01 時離球面的距離", [hypot(1, s) - 1 for s in (1, 0.1, 0.01)], [0.414, 0.00499, 0.00005], 5e-4)

# §4 同樣 10 度經度的公里數
check("緯度 0、60、80 度的 10 度經度", [6371 * radians(10) * cos(radians(b)) for b in (0, 60, 80)], [1112, 556, 193], 0.5)

# §5 平面極座標的測地線方程，解出來是直線 x=1
r, th, _, _ = rk4(lambda y: [y[2], y[3], y[0] * y[3] ** 2, -2 * y[2] * y[3] / y[0]], [1, 0, 0, 1], 1e-3, 1700)
check("從 (1,0) 往上走 1.7 的 x、y", [r * cos(th), r * sin(th)], [1, 1.7], 1e-9)
check("這時的 r 與角度", [r, degrees(th)], [1.972, 59.53])

# §8.3 三邊都是 1.5 的三角形
S_, H_ = degrees(acos(cos(1.5) / (1 + cos(1.5)))), degrees(acos(cosh(1.5) / (1 + cosh(1.5))))
check("球面、雙曲的內角和", [3 * S_, 3 * H_], [258.6, 136.3], 0.06)

# §7.2 起初平行、相距 0.1 的兩條測地線，走 t 之後的距離：解 J''=-KJ
J = lambda K, t: rk4(lambda y: [y[1], -K * y[0]], [0.1, 0], t / 2000, 2000)[0]
check("走 1.5：K=1、0、-1", [J(k, 1.5) for k in (1, 0, -1)], [0.0071, 0.1, 0.235], 5e-4)
check("球面上在 π/2 相遇", J(1, pi / 2), 0, 1e-9)

# §7.4 沿緯線繞一圈：平行移動的方程用正交標架，逐步積分
def turn(t):
    a, b = rk4(lambda y: [cos(t) * y[1], -cos(t) * y[0]], [1, 0], 2 * pi / 4000, 4000)
    return degrees(acos(max(-1, min(1, a))))


check("離北極 30、60、90 度，實際夾角", [turn(radians(d)) for d in (30, 60, 90)], [48.2, 180, 0], 0.05)
check("公式 360(1-cosθ)", [360 * (1 - cos(radians(d))) for d in (30, 60, 90)], [48.2, 180, 360], 0.05)

# §8.3 上半平面 (-2,1) 到 (2,1)
def length(path, n=20000):
    q = 0
    for i in range(n):
        (x, y), (u, v) = path(i / n), path((i + 1) / n)
        q += hypot(u - x, v - y) / ((y + v) / 2)
    return q


R, a0 = sqrt(5), acos(2 / sqrt(5))
check("水平線的長度", length(lambda s: (-2 + 4 * s, 1)), 4)
check("半圓弧的長度", length(lambda s: (-R * cos(a0 + s * (pi - 2 * a0)), R * sin(a0 + s * (pi - 2 * a0)))), 2.887)
check("公式", acosh(1 + 16 / 2), 2.887)

# §8.5 平均值差 1 的兩個常態分布
def kl(s, n=40000):
    h = 24 * s / n
    p = lambda x: exp(-x * x / 2 / s / s) / s / sqrt(2 * pi)
    return sum(p(-12 * s + i * h) * ((-12 * s + i * h - 1) ** 2 - (-12 * s + i * h) ** 2) / 2 / s / s for i in range(n)) * h


check("σ=0.1、1、10 的 KL", [kl(s) for s in (0.1, 1, 10)], [50, 0.5, 0.005], 1e-6)
check("它等於半個 ds²", [0.5 / s / s for s in (0.1, 1, 10)], [50, 0.5, 0.005], 1e-9)

# §10 兩種「長度平方」在三個方向 (空間, 時間)
V = [(2, 1), (1, 1), (1, 2)]
check("正定 x²+t²", [x * x + t * t for x, t in V], [5, 2, 5])
check("時空 x²-t²", [x * x - t * t for x, t in V], [3, 0, -3])

print("全部相符" if not BAD else f"{BAD} 項不符")
sys.exit(bool(BAD))
