"""重算 docs/Boltzmann-Equation.md 新增圖表中的數字（只用 Python 標準庫，約 1 秒）。

用法：python3 tools/basics/boltz_figs.py
數字不符時以非 0 結束。數值相符不等於證明。
"""
import sys
from itertools import product
from math import cos, exp, hypot, pi, sin, sqrt

BAD = 0
KB, NA = 1.380649e-23, 6.02214076e23


def check(name, got, want, tol=6e-4):
    global BAD
    g = list(got) if isinstance(got, (list, tuple)) else [got]
    w = list(want) if isinstance(want, (list, tuple)) else [want]
    ok = len(g) == len(w) and all(abs(a - b) <= tol for a, b in zip(g, w))
    BAD += not ok
    print("相符" if ok else "不符", name, [float(f"{v:.6g}") for v in g], "" if ok else f"筆記寫 {want}")


def integ(f, lo, hi, n=20000):
    d = (hi - lo) / n
    return sum(f(lo + (i + 0.5) * d) for i in range(n)) * d


G = lambda v, u, T: exp(-(v - u) ** 2 / 2 / T) / sqrt(2 * pi * T)

# §2 三個速度矩（一維，m = k = 1）
f = lambda v: 2 * G(v, 1.5, 1)
n = integ(f, -10, 13)
u = integ(lambda v: v * f(v), -10, 13) / n
check("面積、中心、寬度平方", [n, u, integ(lambda v: (v - u) ** 2 * f(v), -10, 13) / n], [2, 1.5, 1], 1e-6)

# §3.1 相空間的一小塊：x 0 到 1、v 0.5 到 1.5，經過時間 3
def area(P):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))) / 2


box = [(0, 0.5), (1, 0.5), (1, 1.5), (0, 1.5)]
g, t = 0.2, 3
free = [(x + v * t, v) for x, v in box]
drag = [(x + v * (1 - exp(-g * t)) / g, v * exp(-g * t)) for x, v in box]
check("原來、自由飛行、有阻力的面積", [area(box), area(free), area(drag)], [1, 1, 0.549])
check("密度放大", 1 / area(drag), 1.822)

# §4.1 一次彈性碰撞：以平均速度為圓心，轉 100 度
a, b = (3, 1), (-1, -1)
c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
R = hypot(a[0] - c[0], a[1] - c[1])
w = 100 * pi / 180
dx, dy = a[0] - c[0], a[1] - c[1]
d = (dx * cos(w) - dy * sin(w), dx * sin(w) + dy * cos(w))
p, q = (c[0] + d[0], c[1] + d[1]), (c[0] - d[0], c[1] - d[1])
sq = lambda *V: sum(x * x + y * y for x, y in V)
check("圓的半徑", R, 2.236)
check("碰撞前後的總動量", [p[0] + q[0], p[1] + q[1]], [a[0] + b[0], a[1] + b[1]], 1e-12)
check("碰撞前後的速度平方和", [sq(a, b), sq(p, q)], [12, 12], 1e-12)

# §6 最常見的速率 sqrt(2kT/m)，公尺／秒
vp = lambda T, M: sqrt(2 * KB * T * NA / (M * 1e-3))
check("氮 300 K、氮 1000 K、氦 300 K", [vp(300, 28.0134), vp(1000, 28.0134), vp(300, 4.0026)], [422, 770, 1116], 0.6)
def frac(T, M, v0):
    s = vp(T, M)
    return integ(lambda x: 4 / sqrt(pi) * x * x * exp(-x * x), v0 / s, v0 / s + 12)
check("超過 1,000 公尺／秒的比例（%）", [100 * frac(*z, 1000) for z in ((300, 28.0134), (1000, 28.0134), (300, 4.0026))], [1.05, 33.8, 65.8], 0.06)

# §8 BGK：兩團 ±1.5、各自變異數 0.25，拉向同樣動量與能量的高斯
f0 = lambda v: (G(v, 1.5, 0.25) + G(v, -1.5, 0.25)) / 2
check("變異數（平衡態要用同一個）", integ(lambda v: v * v * f0(v), -12, 12), 2.5, 1e-6)
ft = lambda v, s: G(v, 0, 2.5) + (f0(v) - G(v, 0, 2.5)) * exp(-s)
check("t=0、τ、3τ 剩下的差距", [integ(lambda v: abs(ft(v, s) - G(v, 0, 2.5)), -12, 12) / integ(lambda v: abs(f0(v) - G(v, 0, 2.5)), -12, 12) for s in (0, 1, 3)], [1, 0.368, 0.050])
check("過程中變異數不變", [integ(lambda v: v * v * ft(v, s), -14, 14) for s in (1, 3)], [2.5, 2.5], 1e-5)

# §10 平均自由徑：硬球、直徑 0.37 奈米（直徑與高空的壓力、溫度是記憶）
lam = lambda T, P: KB * T / (sqrt(2) * pi * (3.7e-10) ** 2 * P)
check("地面（奈米）", lam(300, 101325) * 1e9, 67.2, 0.1)
check("100 公里高空（公尺）", lam(195, 0.032), 0.138)
check("Knudsen 數：0.1 微米、地面", lam(300, 101325) / 1e-7, 0.67, 5e-3)

# §11.2 三個神經元的波茲曼機
W = {(0, 1): 2, (1, 2): -1, (0, 2): 0.5}
B = [-0.5, 0, 0]
E = lambda s: -sum(w * s[i] * s[j] for (i, j), w in W.items()) - sum(x * y for x, y in zip(B, s))
S = list(product((0, 1), repeat=3))
Z = sum(exp(-E(s)) for s in S)
check("八種狀態的能量", [E(s) for s in S], [-0.0, -0.0, -0.0, 1.0, 0.5, 0.0, -1.5, -1.0])
check("八種狀態的機率", [exp(-E(s)) / Z for s in S], [0.082, 0.082, 0.082, 0.03, 0.05, 0.082, 0.368, 0.223])

# §11.3 模擬退火：直接推算機率分布，不抽樣
L = 61
En = [-exp(-(((x - 15) / 8) ** 2)) - 1.6 * exp(-(((x - 44) / 6) ** 2)) for x in range(L)]
top = max(range(15, 45), key=lambda x: En[x])


def anneal(steps, T0=1.0, T1=0.02):
    pr = [0.0] * L
    pr[10] = 1.0
    for k in range(steps):
        T = T0 * (T1 / T0) ** (k / max(1, steps - 1))
        up = [min(1, exp(-(En[x + 1] - En[x]) / T)) / 2 for x in range(L - 1)] + [0]
        dn = [0] + [min(1, exp(-(En[x - 1] - En[x]) / T)) / 2 for x in range(1, L)]
        nx = [pr[x] * (1 - up[x] - dn[x]) for x in range(L)]
        for x in range(L - 1):
            nx[x + 1] += pr[x] * up[x]
            nx[x] += pr[x + 1] * dn[x + 1]
        pr = nx
    return sum(pr[top + 1:])


check("左谷、山頂、右谷的高度", [En[15], En[top], En[44]], [-1, -0.033, -1.6], 6e-4)
check("只往下走", anneal(2000, 1e-3, 1e-3), 0, 1e-9)
check("降溫 300、3,000、30,000 步", [anneal(k) for k in (300, 3000, 30000)], [0.014, 0.287, 0.771])

print("全部相符" if not BAD else f"{BAD} 項不符")
sys.exit(bool(BAD))
