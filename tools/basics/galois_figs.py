"""重算 docs/Galois-Theory.md 新增圖表中的內容（只用 Python 標準庫，不到 1 秒）。

用法：python3 tools/basics/galois_figs.py
結果不符時以非 0 結束。根是數值近似，用來核對圖，不是證明。
"""
import cmath
import sys
from itertools import combinations, permutations
from math import cos, gcd, isqrt, pi, sqrt

BAD = 0


def check(name, got, want, tol=None):
    global BAD
    if tol is None:
        ok = got == want
    else:
        ok = len(got) == len(want) and all(abs(a - b) <= tol for a, b in zip(got, want))
        got = [round(v, 5) if isinstance(v, float) else v for v in got]
    BAD += not ok
    print("相符" if ok else "不符", name, got, "" if ok else f"筆記寫 {want}")


def roots(c):
    """Durand–Kerner：首一多項式（高次在前）的全部根。"""
    n = len(c) - 1
    z = [(0.4 + 0.9j) ** k for k in range(n)]
    for _ in range(500):
        for i in range(n):
            v, d = 0, 1
            for a in c:
                v = v * z[i] + a
            for j in range(n):
                if j != i:
                    d *= z[i] - z[j]
            z[i] -= v / d
    return z


# §1.5 x³-2：根是正三角形；S3 的子群
w, c2 = cmath.exp(2j * pi / 3), 2 ** (1 / 3)
R = [c2, c2 * w, c2 * w * w]
check("x³-2 三個根代回的最大誤差", [max(abs(r**3 - 2) for r in R)], [0], 1e-12)
mul = lambda a, b: tuple(a[i] for i in b)


def gen(S, n):
    G = {tuple(range(n))}
    new = set(G)
    while new:
        new = {mul(a, b) for a in new for b in S} - G
        G |= new
    return frozenset(G)


S3 = list(permutations(range(3)))
subs = {gen(c, 3) for k in (1, 2) for c in combinations(S3, k)}
inv = lambda a: tuple(sorted(range(len(a)), key=a.__getitem__))
normal = lambda H: all(mul(mul(g, h), inv(g)) in H for g in S3 for h in H)
check("S3 的子群（階, 是否正規）", sorted((len(H), normal(H)) for H in subs), [(1, True), (2, False), (2, False), (2, False), (3, True), (6, True)])

# §1.8 x³-3x+1：r → r²-2 把三個根輪一圈
r = [2 * cos(2 * pi / 9)]
for _ in range(3):
    r.append(r[-1] ** 2 - 2)
check("從 1.532 出發連做三次 r²-2", r, [1.532, 0.347, -1.879, 1.532], 5e-4)
check("它們都是根", [max(abs(x**3 - 3 * x + 1) for x in r)], [0], 1e-12)
D = lambda p, q: -4 * p**3 - 27 * q * q
check("判別式", [D(-3, 1), isqrt(81) ** 2, D(0, -2)], [81, 81, -108])

# §1.9 正 n 邊形
phi = lambda n: sum(gcd(k, n) == 1 for k in range(1, n + 1))
P = [phi(n) for n in range(3, 21)]
check("φ(3) 到 φ(20)", P, [2, 2, 4, 2, 6, 4, 6, 4, 10, 4, 12, 6, 8, 8, 16, 6, 18, 8])
check("可作圖的 n（3 到 20）", [n for n in range(3, 21) if bin(phi(n)).count("1") == 1], [3, 4, 5, 6, 8, 10, 12, 15, 16, 17, 20])

# §2.6 A5 的共軛類
sgn = lambda p: sum(p[i] > p[j] for i, j in combinations(range(5), 2)) % 2
A5 = [p for p in permutations(range(5)) if not sgn(p)]
cl = sorted(len(c) for c in {frozenset(mul(mul(g, h), inv(g)) for g in A5) for h in A5})
check("A5 共軛類大小", cl, [1, 12, 12, 15, 20])
sums = sorted({1 + sum(c) for k in range(5) for c in combinations(cl[1:], k)})
check("含單位元的所有可能大小", sums, [1, 13, 16, 21, 25, 28, 33, 36, 40, 45, 48, 60])
check("其中整除 60 的", [s for s in sums if 60 % s == 0], [1, 60])

# §2.8 兩個五次方程的根
z = roots([1, 0, 0, 0, -6, 3])
check("x⁵-6x+3 的實根", sorted(x.real for x in z if abs(x.imag) < 1e-9), [-1.671, 0.506, 1.402], 5e-4)
check("x⁵-6x+3 的共軛複根", [v for x in z if x.imag > 1e-9 for v in (x.real, x.imag)], [-0.118, 1.587], 5e-4)
check("x⁵-2 五個根的絕對值", [abs(x) for x in roots([1, 0, 0, 0, 0, -2])], [1.1487] * 5, 5e-5)

# §2.9 卡爾達諾：x³-6x-9=0
p, q = -6, -9
inner = q * q / 4 + p**3 / 27
s = sqrt(inner)
A, B = -q / 2 + s, -q / 2 - s
check("根號內、平方根、A、B", [inner, s, A, B], [12.25, 3.5, 8, 1], 1e-12)
x = A ** (1 / 3) + B ** (1 / 3)
check("x 與代回的值", [x, x**3 - 6 * x - 9], [3, 0], 1e-9)

print("全部相符" if not BAD else f"{BAD} 項不符")
sys.exit(bool(BAD))
